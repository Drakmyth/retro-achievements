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
from omega_strain_importer.environment import PRESETS, apply_fog

level = Path(sys.argv[sys.argv.index('--') + 1])
bpy.ops.wm.read_factory_settings(use_empty=True)
register()
assert bpy.ops.import_scene.omega_strain_level(directory=str(level)) == {'FINISHED'}
root, = bpy.context.scene.collection.children
terrain = root.children['Terrain']
props = root.children['Placed props']
assert terrain.children
skies = root.children['Sky assets']
if level.name in {'TORONTO1', 'TOKYO', 'ZURICH'}:
    assert len(terrain.children) >= 100
    assert len(props.children) >= 20
    assert any(not item.hide_render for item in skies.children)
if level.name == 'TORONTO1':
    assert not skies.children['SKB_SKYBOX_00'].hide_render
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
if level.name == 'MINSK':
    assert 'Props not imported: 0 without render faces, 21 skipped' in report
    assert 'INSIDEGLOW.TDX (×21)' in report
for folder,name in (('UKRAINE','INVIS_WALL'),('YEMEN2','GOBJ_INVISBARRIER')):
    if level.name == folder:
        assert 'Props not imported: 1 without render faces, 0 skipped' in report
        assert f'Non-rendering props: {name} ×1' in report
assert json.loads(root[PRESETS])
if level.name == 'TOKYO':
    presets = json.loads(root[PRESETS]); first = presets[0]
    assert len(presets) == 5 and (first['near'], first['far']) == (150, 200)
    assert tuple(round(channel * 255) for channel in first['color']) == (32, 34, 36)
    scene = bpy.context.scene; layer = bpy.context.view_layer
    scene.render.engine = 'CYCLES'
    passes = layer.use_pass_z, layer.use_pass_object_index
    assert scene.compositing_node_group is None
    assert bpy.ops.scene.omega_strain_apply_fog(collection=root.name, preset=0) == {'FINISHED'}
    tree = scene.compositing_node_group
    assert tree.nodes['Fog start'].inputs[1].default_value == 150
    assert bpy.ops.scene.omega_strain_apply_fog(collection=root.name, preset=1) == {'FINISHED'}
    assert tree.nodes['Fog start'].inputs[1].default_value == 200
    assert bpy.ops.scene.omega_strain_remove_fog() == {'FINISHED'}
    assert scene.compositing_node_group is None
    assert (layer.use_pass_z, layer.use_pass_object_index) == passes
    user_tree = bpy.data.node_groups.new('Existing setup', 'CompositorNodeTree')
    scene.compositing_node_group = user_tree
    try:
        apply_fog(scene, layer, first)
    except ValueError:
        assert scene.compositing_node_group == user_tree and not user_tree.nodes
    else:
        raise AssertionError('Fog replaced the existing compositor')
print(report)
unregister()
