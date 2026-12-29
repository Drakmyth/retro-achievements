"""Render a disc character's static bust in Blender without loading a level.

Usage: blender -b --python render_portrait.py -- DISC LEVEL LOOK OUTPUT
"""
import argparse
from pathlib import Path
import sys

import bpy
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
from omega_strain_importer import disc, make_material, make_mesh
from omega_strain_importer.skm import triangles

PARTS = ("HEAD", "HAIR", "HAT-", "EYE-", "NECK", "MOUT", "SHIR", "JACK")


def render(disc_root, level, look, output, angle=0.0):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene

    def archive(folder, filename):
        return disc.records((disc_root / folder / filename).read_bytes())

    meshes = archive("COMMON", "MORPH.HOG") | archive(level, "NPCSKM.HOG")
    textures = archive(level, "NPCTEX.HOG")
    names = archive(level, "SKL.HOG")[look + ".SKL"].decode("ascii").splitlines()
    created = []
    top = None
    for part, surface in zip(names[4::2], names[5::2]):
        part, surface = part.strip().upper(), surface.strip().upper()
        if part[1:5] not in PARTS:
            continue
        material = make_material(part, disc.texture(textures[surface + ".TDX"]), None, created)
        mesh = make_mesh(part, triangles(meshes[part + ".SKM"]), material, created)
        if mesh is None:
            continue
        scene.collection.objects.link(bpy.data.objects.new(part, mesh))
        height = max(v.co.z for v in mesh.vertices)
        top = height if top is None else max(top, height)
    if top is None:
        raise ValueError(f"No portrait geometry in {look}")

    cam = bpy.data.objects.new("Portrait camera", bpy.data.cameras.new("Portrait camera"))
    scene.collection.objects.link(cam)
    scene.camera = cam
    focus = Vector((0, .10, top - .62))
    direction = Vector((angle, 6, .1))
    cam.location = focus + direction
    cam.rotation_euler = (-direction).to_track_quat("-Z", "Y").to_euler()
    cam.data.type = "ORTHO"
    cam.data.ortho_scale = 1.55
    scene.render.engine = "CYCLES"
    scene.cycles.samples = 24
    scene.render.resolution_x = scene.render.resolution_y = 256
    scene.render.resolution_percentage = 100
    scene.render.film_transparent = True
    scene.render.image_settings.color_mode = "RGBA"
    scene.view_settings.view_transform = "Standard"
    scene.view_settings.exposure = 0
    scene.render.filepath = str(output.resolve())
    bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("disc_root", type=Path)
    parser.add_argument("level")
    parser.add_argument("look")
    parser.add_argument("output", type=Path)
    parser.add_argument("--angle", type=float, default=0)
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:])
    render(**vars(args))
