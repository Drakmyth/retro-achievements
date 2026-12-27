"""Material fog controls and compatibility with older compositor-based imports."""
import json

import bpy
from bpy.props import IntProperty, StringProperty

from .background import IMAGE, WORLD, ApplyWorld, RemoveWorld
from .fog import GROUP, configure
from .sky import FILL, fit_camera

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


def set_fog_color(tree, rgb):
    socket(tree.nodes['Fog color'].inputs, 'B_Color').default_value = (*map(linear, rgb), 1)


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
        set_fog_color(tree, preset['color'])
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
    set_fog_color(tree, preset['color'])
    output = nodes.new('NodeGroupOutput'); output.location = (470, 70)
    link(socket(mix.outputs, 'Result_Color'), output.inputs['Image'])


def apply_level_fog(scene, layer, root, preset):
    if GROUP in root:
        tree = root[GROUP]
        configure(tree, preset)
        tree['preset_label'] = label(preset)
        tree['preset_id'] = [preset['group'], preset['record']]
        return
    apply_fog(scene, layer, preset)
    tree = scene.compositing_node_group
    tree['disc_color'] = preset['color']
    tree['horizon_enabled'] = False
    if FILL in root: tree[FILL] = list(root[FILL])
    elif FILL in tree: del tree[FILL]


class ApplyFog(bpy.types.Operator):
    bl_idname = 'scene.omega_strain_apply_fog'
    bl_label = 'Apply Omega Strain Fog'
    bl_options = {'UNDO'}
    collection: StringProperty(options={'HIDDEN', 'SKIP_SAVE'})
    preset: IntProperty(min=-1, options={'HIDDEN', 'SKIP_SAVE'})

    def execute(self, context):
        root = context.scene.collection.children.get(self.collection)
        if root is None or PRESETS not in root:
            self.report({'ERROR'}, 'Select a level imported into this scene'); return {'CANCELLED'}
        if self.preset == -1 and GROUP in root:
            configure(root[GROUP], None)
            return {'FINISHED'}
        presets = json.loads(root[PRESETS])
        if self.preset >= len(presets):
            self.report({'ERROR'}, 'Fog preset not found'); return {'CANCELLED'}
        preset = presets[self.preset]
        try:
            apply_level_fog(context.scene, context.view_layer, root, preset)
        except ValueError as error:
            self.report({'ERROR'}, str(error)); return {'CANCELLED'}
        return {'FINISHED'}


class FitSky(bpy.types.Operator):
    bl_idname = 'scene.omega_strain_fit_sky'
    bl_label = 'Fit Sky to Active Camera'
    bl_description = 'Center the imported sky on the active camera and extend its far clip if needed'
    bl_options = {'UNDO'}
    collection: StringProperty(options={'HIDDEN', 'SKIP_SAVE'})

    def execute(self, context):
        scene = context.scene
        root = scene.collection.children.get(self.collection)
        sky = [obj for obj in root.all_objects if obj.get(SKY)] if root is not None else []
        if not sky or scene.camera is None:
            self.report({'ERROR'}, 'Set an active camera and import a level with a sky'); return {'CANCELLED'}
        fit_camera(sky, scene.camera)
        self.report({'INFO'}, f'Sky fits inside camera far clip ({scene.camera.data.clip_end:g})')
        return {'FINISHED'}


class ToggleHorizon(bpy.types.Operator):
    bl_idname = 'scene.omega_strain_toggle_horizon'
    bl_label = 'Toggle Horizon Match Approximation'
    bl_options = {'UNDO'}

    @classmethod
    def poll(cls, context):
        tree = context.scene.compositing_node_group
        return tree is not None and tree.get(FOG, False) and FILL in tree

    def execute(self, context):
        tree = context.scene.compositing_node_group
        enabled = not tree['horizon_enabled']
        set_fog_color(tree, [c/255 for c in tree[FILL]] if enabled else tree['disc_color'])
        tree['horizon_enabled'] = enabled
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
        layout.label(text='Material fog (legacy compositor on old imports)')
        row = layout.row(align=True)
        row.operator('scene.omega_strain_save_shot', text='Save Shot')
        row.operator('scene.omega_strain_load_shot', text='Apply Shot')
        row = self.layout.row(align=True)
        row.operator('scene.omega_strain_refresh_halos')
        row.operator('scene.omega_strain_clear_halos', text='Clear')
        tree = context.scene.compositing_node_group
        if tree and tree.get(FOG):
            layout.label(text=tree['preset_label'])
            if FILL in tree:
                text = 'Restore Disc Fog Color' if tree['horizon_enabled'] else 'Match Fog to Sky (Approximation)'
                layout.operator(ToggleHorizon.bl_idname, text=text)
            layout.operator(RemoveFog.bl_idname)
        world_active = bool(context.scene.world and context.scene.world.get(WORLD))
        if world_active: layout.operator(RemoveWorld.bl_idname)
        found = False
        for root in context.scene.collection.children:
            if PRESETS not in root and IMAGE not in root: continue
            found = True
            box = layout.box(); box.label(text=root.name)
            if IMAGE in root and not world_active:
                box.operator(ApplyWorld.bl_idname).collection = root.name
            box.operator(FitSky.bl_idname).collection = root.name
            if GROUP in root and 'preset_label' in root[GROUP]:
                box.label(text=root[GROUP]['preset_label'])
                button = box.operator(ApplyFog.bl_idname, text='Disable Material Fog')
                button.collection = root.name; button.preset = -1
            for i,preset in enumerate(json.loads(root.get(PRESETS, '[]'))):
                button = box.operator(ApplyFog.bl_idname, text=label(preset))
                button.collection = root.name; button.preset = i
        if not found: layout.label(text='Import a level to see its fog presets')


CLASSES = (ApplyFog, RemoveFog, FitSky, ToggleHorizon, FogPanel)
