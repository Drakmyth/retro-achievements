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
assert bpy.ops.import_scene.omega_strain_level(filepath=str(level / 'DATA.HOG')) == {'FINISHED'}
root, = bpy.context.scene.collection.children
terrain = root.children['Terrain']
props = root.children['Placed props']
assert len(terrain.children) >= 100
assert len(props.children) >= 20
assert len(root.children['Sky assets (first sky shown)'].children) >= 1
assert all(obj.data.uv_layers and obj.data.color_attributes for obj in root.all_objects)
assert all(img.packed_file for img in bpy.data.images)
report = bpy.data.texts[f'{level.name} import report'].as_string()
print(report)
unregister()
