"""Opt-in compositor fog using environment presets stored with each import."""
import json

import bpy
from bpy.props import IntProperty, StringProperty

PRESETS = 'omega_strain_fog_presets'
SKY = 'omega_strain_sky'
SKY_INDEX = 32767
FOG = 'omega_strain_fog'


def label(preset):
    rgb = ', '.join(str(round(c * 255)) for c in preset['color'])
    return f"{preset['group']}:{preset['record']:04X} | {preset['near']:g}–{preset['far']:g} | RGB {rgb}"


def linear(value):
    return value / 12.92 if value <= .04045 else ((value + .055) / 1.055) ** 2.4


def socket(sockets, identifier):
    return next(item for item in sockets if item.identifier == identifier)


def apply_fog(scene, layer, preset):
    if scene.render.engine != 'CYCLES':
        raise ValueError('Select Cycles to apply fog without affecting the sky')
    if any(obj.pass_index == SKY_INDEX and not obj.get(SKY) for obj in scene.objects):
        raise ValueError(f'Object Index {SKY_INDEX} is already in use; fog was not applied')
    tree = scene.compositing_node_group
    if tree is not None:
        if not tree.get(FOG):
            raise ValueError('Scene already has a compositor setup; it was not changed')
        tree.nodes['Fog start'].inputs[1].default_value = preset['near']
        tree.nodes['Fog range'].inputs[1].default_value = preset['far'] - preset['near']
        socket(tree.nodes['Fog color'].inputs, 'B_Color').default_value = (*map(linear, preset['color']), 1)
        tree['preset_label'] = label(preset)
        return

    tree = bpy.data.node_groups.new('Omega Strain — fog approximation', 'CompositorNodeTree')
    tree[FOG] = True
    tree['render_layer'] = layer.name
    tree['original_passes'] = [int(layer.use_pass_z), int(layer.use_pass_object_index)]
    tree['preset_label'] = label(preset)
    layer.use_pass_z = layer.use_pass_object_index = True
    scene.compositing_node_group = tree
    tree.interface.new_socket(name='Image', in_out='OUTPUT', socket_type='NodeSocketColor')
    nodes, link = tree.nodes, tree.links.new
    source = nodes.new('CompositorNodeRLayers'); source.location = (-680, 0); source.layer = layer.name

    def math(operation, name, location):
        node = nodes.new('ShaderNodeMath'); node.operation = operation
        node.name = node.label = name; node.location = location
        return node

    begin = math('SUBTRACT', 'Fog start', (-460, 80))
    link(source.outputs['Depth'], begin.inputs[0]); begin.inputs[1].default_value = preset['near']
    ramp = math('DIVIDE', 'Fog range', (-250, 80)); ramp.use_clamp = True
    link(begin.outputs[0], ramp.inputs[0]); ramp.inputs[1].default_value = preset['far'] - preset['near']
    sky = math('LESS_THAN', 'Exclude imported sky', (-460, -140)); sky.inputs[1].default_value = SKY_INDEX - .5
    link(source.outputs['Object Index'], sky.inputs[0])
    world = math('LESS_THAN', 'Exclude world background', (-460, -340)); world.inputs[1].default_value = 100000
    link(source.outputs['Depth'], world.inputs[0])
    mask = math('MULTIPLY', 'Geometry only', (-250, -150))
    link(sky.outputs[0], mask.inputs[0]); link(world.outputs[0], mask.inputs[1])
    weight = math('MULTIPLY', 'Fog weight', (-20, 60))
    link(ramp.outputs[0], weight.inputs[0]); link(mask.outputs[0], weight.inputs[1])
    mix = nodes.new('ShaderNodeMix'); mix.data_type = 'RGBA'; mix.location = (220, 70)
    mix.name = mix.label = 'Fog color'
    link(weight.outputs[0], socket(mix.inputs, 'Factor_Float'))
    link(source.outputs['Image'], socket(mix.inputs, 'A_Color'))
    socket(mix.inputs, 'B_Color').default_value = (*map(linear, preset['color']), 1)
    output = nodes.new('NodeGroupOutput'); output.location = (470, 70)
    link(socket(mix.outputs, 'Result_Color'), output.inputs['Image'])


class ApplyFog(bpy.types.Operator):
    bl_idname = 'scene.omega_strain_apply_fog'
    bl_label = 'Apply Omega Strain Fog'
    bl_options = {'UNDO'}
    collection: StringProperty(options={'HIDDEN', 'SKIP_SAVE'})
    preset: IntProperty(min=0, options={'HIDDEN', 'SKIP_SAVE'})

    def execute(self, context):
        root = context.scene.collection.children.get(self.collection)
        if root is None or PRESETS not in root:
            self.report({'ERROR'}, 'Select a level imported into this scene'); return {'CANCELLED'}
        presets = json.loads(root[PRESETS])
        if self.preset >= len(presets):
            self.report({'ERROR'}, 'Fog preset not found'); return {'CANCELLED'}
        try:
            apply_fog(context.scene, context.view_layer, presets[self.preset])
        except ValueError as error:
            self.report({'ERROR'}, str(error)); return {'CANCELLED'}
        return {'FINISHED'}


class RemoveFog(bpy.types.Operator):
    bl_idname = 'scene.omega_strain_remove_fog'
    bl_label = 'Remove Fog Approximation'
    bl_options = {'UNDO'}

    @classmethod
    def poll(cls, context):
        tree = context.scene.compositing_node_group
        return tree is not None and tree.get(FOG, False)

    def execute(self, context):
        scene = context.scene
        tree = scene.compositing_node_group
        if layer := scene.view_layers.get(tree['render_layer']):
            layer.use_pass_z, layer.use_pass_object_index = map(bool, tree['original_passes'])
        scene.compositing_node_group = None
        if not tree.users: bpy.data.node_groups.remove(tree)
        return {'FINISHED'}


class FogPanel(bpy.types.Panel):
    bl_idname = 'VIEW3D_PT_omega_strain_fog'
    bl_label = 'Environment Fog'
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = 'Omega Strain'

    def draw(self, context):
        layout = self.layout
        layout.label(text='Cycles render approximation')
        tree = context.scene.compositing_node_group
        if tree and tree.get(FOG):
            layout.label(text=tree['preset_label'])
            layout.operator(RemoveFog.bl_idname)
        found = False
        for root in context.scene.collection.children:
            if PRESETS not in root: continue
            found = True
            box = layout.box(); box.label(text=root.name)
            for i,preset in enumerate(json.loads(root[PRESETS])):
                button = box.operator(ApplyFog.bl_idname, text=label(preset))
                button.collection = root.name; button.preset = i
        if not found: layout.label(text='Import a level to see its fog presets')


CLASSES = (ApplyFog, RemoveFog, FogPanel)
