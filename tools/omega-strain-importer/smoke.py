"""Run: blender -b --python-exit-code 1 --python smoke.py -- E:/GAMEDATA/ZURICH."""
import sys
from pathlib import Path
import bpy

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).parent))
from omega_strain_importer import register, unregister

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
assert all(obj.data.uv_layers and obj.data.color_attributes for obj in root.all_objects)
assert all(img.packed_file for img in bpy.data.images)
report = bpy.data.texts[f'{level.name} import report'].as_string()
print(report)
unregister()
