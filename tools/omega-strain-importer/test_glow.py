"""Run with Blender in background mode to verify the halo preview lifecycle."""
from pathlib import Path
import sys

import bpy
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
from omega_strain_importer.glow import OVERLAY, SOURCE, clear, refresh

bpy.ops.wm.read_factory_settings(use_empty=True)
scene, layer = bpy.context.scene, bpy.context.view_layer
root = bpy.data.collections.new('Mission')
scene.collection.children.link(root)
bpy.ops.object.camera_add()
scene.camera = bpy.context.object
scene.camera.rotation_euler = (0, 0, 0)
scene.camera.location = (0, 0, 0)

sources = bpy.data.collections.new('Hidden sources')
root.children.link(sources)
sources.hide_render = sources.hide_viewport = True
mesh = bpy.data.meshes.new('Source mesh')
mesh.materials.append(bpy.data.materials.new('Source material'))
source = bpy.data.objects.new('Authored source', mesh)
source[SOURCE] = 2.0
source.location = (0, 0, -20)
sources.objects.link(source)

assert refresh(scene, layer, root) == 1
preview, = [c for c in root.children if c.get(OVERLAY)]
obj, = preview.objects
assert obj.color[3] == 1 and len(obj.data.polygons) == 1
center = sum((v.co for v in obj.data.vertices), Vector()) / 4
assert abs(center.x) < 1e-6 and abs(center.y) < 1e-6
mesh_count = len(bpy.data.meshes)
assert refresh(scene, layer, root) == 1 and len(bpy.data.meshes) == mesh_count

bpy.ops.mesh.primitive_cube_add(location=(0, 0, -10), scale=(3, 3, 1))
blocker = bpy.context.object
assert refresh(scene, layer, root) == 0
assert not any(c.get(OVERLAY) for c in root.children)
bpy.data.objects.remove(blocker, do_unlink=True)
source.location.x = 100
assert refresh(scene, layer, root) == 0
source.location.x = 0
assert refresh(scene, layer, root) == 1
clear(root)
assert source.name in sources.objects and sources.hide_render
assert not any(c.get(OVERLAY) for c in root.children)
print('Authored halo visibility, replacement, and cleanup passed')
