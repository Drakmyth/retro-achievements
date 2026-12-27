"""Numerical fixed source-over fixture. Run with Blender in background mode."""
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

import bpy

sys.path.insert(0, str(Path(__file__).resolve().parent))
from omega_strain_importer import make_material
from omega_strain_importer.fog import configure, make_fog

bpy.ops.wm.read_factory_settings(use_empty=True)
s = bpy.context.scene
s.render.engine = 'CYCLES'; s.cycles.samples = 128; s.view_settings.view_transform = 'Standard'
s.render.resolution_x = 160; s.render.resolution_y = 40; s.render.resolution_percentage = 100
cam = bpy.data.objects.new('Camera', bpy.data.cameras.new('Camera'))
s.collection.objects.link(cam); s.camera = cam
cam.data.type = 'ORTHO'; cam.data.ortho_scale = 4


def patch(name, x, z, rgba, opacity, fog=None):
    bpy.ops.mesh.primitive_plane_add(size=.99, location=(x,0,z))
    plane = bpy.context.object
    mat = make_material(name, (1,1,bytes(rgba)), None, [], fog=fog, opacity=opacity)
    shade = plane.data.color_attributes.new(name='Disc vertex color', type='FLOAT_COLOR', domain='CORNER')
    for loop in shade.data: loop.color = (1,1,1,1)
    plane.data.materials.append(mat)


def linear(b): return ((b/255+.055)/1.055)**2.4

fog = make_fog([]); configure(fog, dict(near=1,far=4,color=(96/255,)*3,before_texture=False))
# At depth 2 the reciprocal ramp has two-thirds fog, so 192 becomes 128 before blending.
for i, (fix, alpha) in enumerate(((0,255),(51,0),(64,64),(128,0))):
    x = i-1.5
    patch(f'background {i}',x,-3,(64,64,64,255),None)
    patch(f'foreground {i}',x,-2,(192,192,192,alpha),fix/128,fog)
with TemporaryDirectory() as folder:
    s.render.filepath = str(Path(folder)/'fixture.png'); bpy.ops.render.render(write_still=True)
    image = bpy.data.images.load(s.render.filepath)
    for i, fix in enumerate((0,51,64,128)):
        index = (20*160+20+40*i)*4
        expected = 255*(1.055*((1-fix/128)*linear(64)+(fix/128)*linear(128))**(1/2.4)-.055)
        rgb = tuple(round(value*255) for value in image.pixels[index:index+3])
        assert max(abs(v-expected) for v in rgb) <= 1.5, (fix,rgb,expected)
        print(f'FIX {fix}/128: {rgb}, expected {expected:.1f}')
    bpy.data.images.remove(image)
