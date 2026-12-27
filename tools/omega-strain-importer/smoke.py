"""Run: blender -b --python-exit-code 1 --python smoke.py -- E:/GAMEDATA/ZURICH."""
import json
import re
import struct
import sys
from pathlib import Path
import bpy

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).parent))
from omega_strain_importer import register, unregister
from omega_strain_importer.background import DOME, IMAGE, MASK, WORLD
from omega_strain_importer.environment import PRESETS, apply_fog
from omega_strain_importer.fog import GROUP
from omega_strain_importer.glow import SOURCE
from omega_strain_importer.sky import FILL, FOLLOW

level = Path(sys.argv[sys.argv.index('--') + 1])
bpy.ops.wm.read_factory_settings(use_empty=True)
register()
scene = bpy.context.scene
if level.name == 'KYRGSTAN': scene.render.engine = 'CYCLES'
if level.name == 'TORONTO1':
    old_world = scene.world
    old_compositor = bpy.data.node_groups.new('Existing compositor', 'CompositorNodeTree')
    scene.compositing_node_group = old_compositor
assert bpy.ops.import_scene.omega_strain_level(directory=str(level)) == {'FINISHED'}
root, = bpy.context.scene.collection.children
terrain = root.children['Terrain']
props = root.children['Placed props']
assert terrain.children
skies = root.children['Sky assets']
if level.name in {'TORONTO1', 'TOKYO', 'ZURICH'}:
    assert len(terrain.children) >= 100
    assert len(props.children) >= 20
    assert root[DOME] in tuple(skies.children)
    assert not root[DOME].hide_render or bpy.context.scene.world.get(WORLD)
if level.name == 'KYRGSTAN':
    assert scene.world.get(WORLD) and root[MASK].packed_file
    assert scene.compositing_node_group is None
    assert root[GROUP]['preset_label'] == '15:12A1 | 120–250 | RGB 1, 1, 3'
if level.name == 'TORONTO1':
    assert scene.world == old_world and scene.compositing_node_group == old_compositor
    assert IMAGE not in root and root[DOME] == skies.children['SKB_SKYBOX_00']
    assert props.children['DOOR_SUBGATE'].objects[0].matrix_world.to_scale().length < 1.6
    assert any(obj.matrix_world.determinant() < 0 for item in props.children if item.name.startswith('LGT_DOWN_GLOW') for obj in item.objects)
if level.name == 'MINSK':
    placement = (level / 'DATA.POP').read_bytes()
    match = re.compile(rb'GATESMALL\.vum\0', re.I).search(placement, placement.index(b'GOB:'), placement.index(b'SND:'))
    x,y,z,*axes = struct.unpack_from('<12f', placement, ((match.end()+3)&~3)+4)
    expected = [(*axes[i::3], pos) for i,pos in enumerate((x,y,z))] + [(0,0,0,1)]
    bpy.context.view_layer.update()
    gate = props.children['GATESMALL']
    for obj in (obj for obj in gate.objects if obj.type == 'MESH'):
        assert max(abs(a-b) for row,target in zip(obj.matrix_world,expected) for a,b in zip(row,target)) < 1e-5
assert all(obj.data.uv_layers and obj.data.color_attributes for obj in root.all_objects if obj.type == 'MESH')
assert all(img.packed_file for img in bpy.data.images)
report = bpy.data.texts[f'{level.name} import report'].as_string()
halos = [obj for obj in root.all_objects if SOURCE in obj]
expected_halos = {'TOKYO': 176, 'ZURICH': 148, 'KYRGSTAN': 17, 'TORONTO3': 0}
if level.name in expected_halos:
    assert len(halos) == expected_halos[level.name], (level.name, len(halos))
assert all(obj.users_collection[0].hide_render for obj in halos)
if level.name == 'MINSK':
    assert 'Props not imported: 0 without render faces, 21 skipped' in report
    assert 'INSIDEGLOW.TDX (×21)' in report
for folder,name in (('UKRAINE','INVIS_WALL'),('YEMEN2','GOBJ_INVISBARRIER')):
    if level.name == folder:
        assert 'Props not imported: 1 without render faces, 0 skipped' in report
        assert f'Non-rendering props: {name} ×1' in report
assert json.loads(root[PRESETS])
def material_strength(name):
    material = bpy.data.materials[name]
    nodes = material.node_tree.nodes
    return next(node for node in nodes if node.type == 'EMISSION').inputs['Strength'].default_value, any(node.type == 'ADD_SHADER' for node in nodes)

if level.name == 'TORONTO1':
    assert material_strength('M_fbeam_glow') == (0.5, True)
if level.name == 'TOKYO':
    assert material_strength('BlueBeamGlow') == (0.25, True)
    assert material_strength('gh_PSign') == (1, False)
    assert material_strength('gh_BuildingSign01') == (1, False)
    lamp = bpy.data.objects['TOKYO_STREETS_D05 03 telephone_light_map'].active_material
    assert not any(node.type == 'ADD_SHADER' for node in lamp.node_tree.nodes)
    source_alpha = bpy.data.objects['TOKYO_STREETS_A12 26 telephone_light_map'].active_material
    assert source_alpha != lamp
    nodes = source_alpha.node_tree.nodes
    assert any(node.type == 'ADD_SHADER' for node in nodes)
    strength = next(node for node in nodes if node.type == 'EMISSION').inputs['Strength']
    assert strength.links[0].from_socket.name == 'Alpha'
    assert strength.links[0].from_node.image.alpha_mode == 'CHANNEL_PACKED'
if level.name == 'MYANMAR':
    assert 'Additive materials' not in report
    assert root[GROUP].nodes['Enabled'].outputs[0].default_value == 1
    assert root[GROUP].nodes['Before texture'].outputs[0].default_value == 0
if level.name == 'TOKYO':
    assert root[IMAGE].packed_file
    scene = bpy.context.scene
    if scene.world and scene.world.get(WORLD):
        assert root[DOME].hide_render
        assert bpy.ops.scene.omega_strain_remove_world() == {'FINISHED'}
        assert not root[DOME].hide_render
    previous = scene.world
    assert bpy.ops.scene.omega_strain_apply_world(collection=root.name) == {'FINISHED'}
    assert scene.world.get(WORLD) and root[DOME].hide_render
    assert bpy.ops.scene.omega_strain_remove_world() == {'FINISHED'}
    assert scene.world == previous and not root[DOME].hide_render
    presets = json.loads(root[PRESETS]); first = presets[0]
    assert len(presets) == 5 and (first['near'], first['far']) == (150, 200)
    assert tuple(round(channel * 255) for channel in first['color']) == (32, 34, 36)
    scene = bpy.context.scene; layer = bpy.context.view_layer
    scene.render.engine = 'CYCLES'
    passes = layer.use_pass_z, layer.use_pass_object_index
    assert scene.compositing_node_group is None
    assert tuple(root[FILL]) == (38, 39, 41)
    fill = next(obj for obj in skies.children['SKB_SKYBOX01_STREET'].objects if 'Fill' in obj.name)
    assert abs(fill.data.color_attributes[0].data[0].color[0] - 140/128) < 1e-6
    cam = bpy.data.objects.new('Review camera', bpy.data.cameras.new('Review camera'))
    scene.collection.objects.link(cam); scene.camera = cam; cam.data.clip_end = 600
    assert bpy.ops.scene.omega_strain_fit_sky(collection=root.name) == {'FINISHED'}
    assert cam.data.clip_end > 600 and fill.constraints[FOLLOW].target == cam
    assert bpy.ops.scene.omega_strain_apply_fog(collection=root.name, preset=0) == {'FINISHED'}
    tree = root[GROUP]
    assert tree.nodes['Before texture'].outputs[0].default_value == 1
    assert tree.nodes['Reciprocal scale'].outputs[0].default_value == 600
    assert scene.compositing_node_group is None
    user_tree = bpy.data.node_groups.new('Existing setup', 'CompositorNodeTree')
    scene.compositing_node_group = user_tree
    assert bpy.ops.scene.omega_strain_apply_fog(collection=root.name, preset=1) == {'FINISHED'}
    assert tree.nodes['Reciprocal scale'].outputs[0].default_value == 1000
    assert bpy.ops.scene.omega_strain_apply_fog(collection=root.name, preset=-1) == {'FINISHED'}
    assert tree.nodes['Enabled'].outputs[0].default_value == 0
    assert scene.compositing_node_group == user_tree
    assert (layer.use_pass_z, layer.use_pass_object_index) == passes
    try:
        apply_fog(scene, layer, first)
    except ValueError:
        assert scene.compositing_node_group == user_tree and not user_tree.nodes
    else:
        raise AssertionError('Fog replaced the existing compositor')
print(report)
unregister()
