"""PS2 sky shading and explicit render-camera fitting."""
from math import sqrt

import bpy

FOLLOW = 'Omega Strain sky camera'
FILL = 'omega_strain_sky_fill'


def tint_shader(created):
    tree = bpy.data.node_groups.new('Omega Strain — GS sky tint', 'ShaderNodeTree')
    created.append(tree)
    for name, direction in (('Texture', 'INPUT'), ('Shade', 'INPUT'), ('Color', 'OUTPUT')):
        tree.interface.new_socket(name=name, in_out=direction, socket_type='NodeSocketColor')
    nodes, link = tree.nodes, tree.links.new
    source = nodes.new('NodeGroupInput'); source.location = (-900, 0)
    encode = nodes.new('ShaderNodeMixRGB'); encode.blend_type = 'MULTIPLY'; encode.use_clamp = True
    encode.location = (-720, 0); encode.inputs[0].default_value = 1
    link(source.outputs['Texture'], encode.inputs[1]); link(source.outputs['Shade'], encode.inputs[2])
    split = nodes.new('ShaderNodeSeparateColor'); split.location = (-520, 0)
    join = nodes.new('ShaderNodeCombineColor'); join.location = (770, 0)
    link(encode.outputs[0], split.inputs[0])

    def math(op, a, b, x, y):
        node = nodes.new('ShaderNodeMath'); node.operation = op; node.location = (x, y); node.hide = True
        for i,value in enumerate((a,b)):
            if isinstance(value, bpy.types.NodeSocket): link(value, node.inputs[i])
            else: node.inputs[i].default_value = value
        return node.outputs[0]

    for i in range(3):
        y = -250*i
        byte = math('MULTIPLY', split.outputs[i], 255, -330, y)
        byte = math('FLOOR', byte, 0, -160, y)
        value = math('DIVIDE', byte, 255, 10, y)
        low = math('DIVIDE', value, 12.92, 180, y)
        high = math('ADD', value, .055, 180, y-55)
        high = math('DIVIDE', high, 1.055, 350, y-55)
        high = math('POWER', high, 2.4, 520, y-55)
        factor = math('GREATER_THAN', value, .04045, 180, y-110)
        mix = nodes.new('ShaderNodeMix'); mix.data_type = 'FLOAT'; mix.location = (590, y)
        for socket, item in ((0,factor),(2,low),(3,high)): link(item, mix.inputs[socket])
        link(mix.outputs[0], join.inputs[i])
    end = nodes.new('NodeGroupOutput'); end.location = (970, 0)
    link(join.outputs[0], end.inputs['Color'])
    return tree


def solid_fill(texture, faces):
    width,height,rgba = texture
    pixel = rgba[:4]
    if pixel[3] != 255 or rgba.count(pixel) != width*height:
        return None
    shades = {color for _,_,colors in faces for color in colors}
    if len(shades) != 1:
        return None
    return tuple(min(255, c*t//128) for c,t in zip(pixel, shades.pop()))


def follow_camera(obj, camera):
    constraint = obj.constraints.get(FOLLOW)
    if constraint is None:
        constraint = obj.constraints.new('COPY_LOCATION'); constraint.name = FOLLOW
    constraint.target = camera


def fit_camera(objects, camera):
    radius = 0
    for obj in objects:
        extent = max(sum((v*s)**2 for v,s in zip(corner,obj.scale)) for corner in obj.bound_box)
        radius = max(radius, sqrt(extent))
        follow_camera(obj, camera)
    camera.data.clip_end = max(camera.data.clip_end, radius*1.05)
