"""Run with Blender in background mode from the importer directory."""
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

import bpy

sys.path.insert(0, str(Path(__file__).resolve().parent))
from omega_strain_importer.fog import configure, make_fog

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.engine = 'CYCLES'
scene.cycles.samples = 8
scene.render.resolution_x = scene.render.resolution_y = 20
scene.render.resolution_percentage = 100
scene.view_settings.view_transform = 'Standard'
camera = bpy.data.objects.new('Camera', bpy.data.cameras.new('Camera'))
scene.collection.objects.link(camera)
scene.camera = camera
bpy.ops.mesh.primitive_plane_add(size=2000)
plane = bpy.context.object
material = bpy.data.materials.new('Fog test')
plane.data.materials.append(material)
material.node_tree.nodes.clear()
nodes, link = material.node_tree.nodes, material.node_tree.links.new
fog = nodes.new('ShaderNodeGroup'); fog.node_tree = make_fog([])
texture_byte, fog_byte = 64, 32
texture_linear = ((texture_byte/255 + .055)/1.055)**2.4
fog.inputs['Texture'].default_value = (texture_linear,)*3 + (1,)
fog.inputs['Shade'].default_value = (1, 1, 1, 1)
emission = nodes.new('ShaderNodeEmission')
link(fog.outputs[0], emission.inputs['Color'])
link(emission.outputs[0], nodes.new('ShaderNodeOutputMaterial').inputs[0])
preset = dict(near=150, far=200, color=(fog_byte/255,)*3)

with TemporaryDirectory() as folder:
    scene.render.filepath = str(Path(folder)/'fog.png')
    for before_texture in (False, True):
        configure(fog.node_tree, dict(preset, before_texture=before_texture))
        endpoint = fog_byte * (texture_byte/128 if before_texture else 1)
        for depth, retention in ((100, 1), (175, 3/7), (225, 0)):
            plane.location.z = -depth
            bpy.ops.render.render(write_still=True)
            image = bpy.data.images.load(scene.render.filepath)
            rgb = [v*255 for v in image.pixels[840:843]]
            bpy.data.images.remove(image)
            expected = retention*texture_byte + (1-retention)*endpoint
            assert max(abs(v-expected) for v in rgb) <= 1.5, (before_texture, depth, rgb, expected)
