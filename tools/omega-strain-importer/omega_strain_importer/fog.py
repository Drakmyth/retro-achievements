"""Reciprocal-depth fog at the disc-selected stage of material shading."""
import bpy

GROUP = 'omega_strain_material_fog'


def make_fog(created):
    tree = bpy.data.node_groups.new('Omega Strain — material fog', 'ShaderNodeTree')
    created.append(tree)
    tree[GROUP] = True
    for name, direction in (('Texture', 'INPUT'), ('Shade', 'INPUT'), ('Color', 'OUTPUT')):
        tree.interface.new_socket(name=name, in_out=direction, socket_type='NodeSocketColor')
    nodes, link = tree.nodes, tree.links.new

    def connect(value, socket):
        if isinstance(value, bpy.types.NodeSocket): link(value, socket)
        else: socket.default_value = value

    def value(name):
        node = nodes.new('ShaderNodeValue'); node.name = node.label = name
        return node.outputs[0]

    def math(op, a, b=0, c=0, clamp=False):
        node = nodes.new('ShaderNodeMath'); node.operation = op; node.use_clamp = clamp
        for v, socket in zip((a, b, c), node.inputs): connect(v, socket)
        return node.outputs[0]

    def mix(weight, a, b, multiply=False):
        node = nodes.new('ShaderNodeMixRGB')
        if multiply: node.blend_type = 'MULTIPLY'
        for v, socket in zip((weight, a, b), node.inputs): connect(v, socket)
        return node.outputs[0]

    def transfer(color, encode):
        split = nodes.new('ShaderNodeSeparateColor'); join = nodes.new('ShaderNodeCombineColor')
        link(color, split.inputs[0])
        for channel in range(3):
            v = split.outputs[channel]
            if encode:
                low = math('MULTIPLY', v, 12.92)
                high = math('MULTIPLY_ADD', math('POWER', v, 1/2.4), 1.055, -.055)
                use = math('GREATER_THAN', v, .0031308)
            else:
                low = math('DIVIDE', v, 12.92)
                high = math('POWER', math('MULTIPLY_ADD', v, 1/1.055, .055/1.055), 2.4)
                use = math('GREATER_THAN', v, .04045)
            result = math('MULTIPLY_ADD', math('SUBTRACT', high, low), use, low)
            link(result, join.inputs[channel])
        return join.outputs[0]

    source = nodes.new('NodeGroupInput')
    texture, shade = source.outputs['Texture'], source.outputs['Shade']
    depth = nodes.new('ShaderNodeCameraData').outputs['View Z Depth']
    retained = math('MULTIPLY_ADD', math('DIVIDE', 1, depth), value('Reciprocal scale'), value('Reciprocal offset'), clamp=True)
    weight = math('MULTIPLY', math('SUBTRACT', 1, retained), value('Enabled'))
    color = nodes.new('ShaderNodeRGB'); color.name = color.label = 'Disc fog color'
    # Multiplication distributes over the blend. For the pre-texture path,
    # modulate the fog endpoint by the texture and normalize GS shade (RGB/128).
    fog_shade = mix(1, color.outputs[0], (255/128, 255/128, 255/128, 1), multiply=True)
    textured_fog = mix(1, transfer(texture, True), fog_shade, multiply=True)
    endpoint = mix(value('Before texture'), color.outputs[0], textured_fog)
    original = mix(1, texture, shade, multiply=True)
    surface = transfer(mix(weight, transfer(original, True), endpoint), False)
    output = nodes.new('NodeGroupOutput')
    link(mix(math('GREATER_THAN', weight, 0), original, surface), output.inputs[0])
    return tree


def configure(tree, preset):
    tree.nodes['Enabled'].outputs[0].default_value = float(preset is not None)
    if preset is None:
        for key in ('preset_label', 'preset_id'):
            if key in tree: del tree[key]
        return
    near, far = preset['near'], preset['far']
    tree.nodes['Reciprocal scale'].outputs[0].default_value = near*far/(far-near)
    tree.nodes['Reciprocal offset'].outputs[0].default_value = -near/(far-near)
    tree.nodes['Before texture'].outputs[0].default_value = float(preset['before_texture'])
    tree.nodes['Disc fog color'].outputs[0].default_value = (*preset['color'], 1)
