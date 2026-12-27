"""Headless screenshot replay and optional fitting inputs; run inside Blender."""
import argparse
import json
from pathlib import Path
import sys

import bpy
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
from omega_strain_importer import register
from omega_strain_importer.live_glow import SETTING
from omega_strain_importer.shots import apply, level


def optics(scene):
    camera = scene.camera
    if camera.data.type != 'PERSP': raise ValueError('Fitting requires a perspective camera')
    frame = camera.data.view_frame(scene=scene)
    left, right = min(v.x/-v.z for v in frame), max(v.x/-v.z for v in frame)
    bottom, top = min(v.y/-v.z for v in frame), max(v.y/-v.z for v in frame)
    w, h = (getattr(scene.render, f'resolution_{axis}') for axis in ('x', 'y'))
    fx, fy = w/(right-left), h/(top-bottom)
    return (w,h), (fx,fy,-left*fx,top*fy), (left,right,bottom,top)


def pick(scene, picks, path):
    _, (fx,fy,cx,cy), _ = optics(scene)
    camera = scene.camera; deps = bpy.context.evaluated_depsgraph_get()
    root = level(scene); skies = root.children['Sky assets'].all_objects
    rows = []
    for mark in json.loads(picks.read_text(encoding='utf-8')):
        u,v = mark.pop('seed_pixel')
        ray = camera.matrix_world.to_3x3() @ Vector(((u-cx)/fx,(cy-v)/fy,-1))
        hit, point, _, _, obj, _ = scene.ray_cast(deps,camera.matrix_world.translation,ray.normalized(),distance=camera.data.clip_end)
        if not hit or skies.get(obj.name) is not None:
            raise ValueError(f"No usable geometry at landmark {mark['label']}")
        rows.append(dict(mark,world=list(point),object=obj.name))
    path.write_text(json.dumps(rows,indent=2)+'\n',encoding='utf-8')


def export_geometry(scene, path):
    size, intrinsics, (left,right,bottom,top) = optics(scene)
    camera = scene.camera; inverse = camera.matrix_world.inverted()
    points = set()
    root = level(scene)
    for collection in (root.children['Terrain'], root.children['Placed props']):
        for obj in collection.all_objects:
            if obj.type != 'MESH' or obj.hide_render: continue
            local = inverse @ obj.matrix_world
            uv = obj.data.uv_layers.get('Disc UV')
            if uv is None: continue
            visible = {}
            for vertex in obj.data.vertices:
                x, y, z = local @ vertex.co
                if not camera.data.clip_start < -z < camera.data.clip_end: continue
                if not left-.2 < x/-z < right+.2 or not bottom-.2 < y/-z < top+.2: continue
                visible[vertex.index] = tuple(round(v,5) for v in obj.matrix_world @ vertex.co)
            for loop in obj.data.loops:
                if loop.vertex_index in visible:
                    points.add(visible[loop.vertex_index] + tuple(round(v,5) for v in uv.data[loop.index].uv))
    path.write_text(json.dumps(dict(mission=root['omega_strain_mission'], optics={k:getattr(camera.data,k) for k in ('lens','shift_x','shift_y','sensor_fit','sensor_width','sensor_height')}, size=size, intrinsics=intrinsics, points=sorted(points)), separators=(',', ':')))


parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('disc', type=Path, help='Mounted GAMEDATA directory')
parser.add_argument('shots', type=Path, nargs='+')
parser.add_argument('--output', type=Path, required=True)
parser.add_argument('--geometry', action='store_true', help='Also export in-frustum vertices and seed camera intrinsics')
parser.add_argument('--pick', type=Path, help='Ray-cast marked seed pixels for one shot')
parser.add_argument('--no-render', action='store_true')
parser.add_argument('--halos', action='store_true', help='Render the authored lamp halo preview')
args = parser.parse_args(sys.argv[sys.argv.index('--')+1:])
args.output.mkdir(parents=True, exist_ok=True)
if len({p.stem for p in args.shots}) != len(args.shots): parser.error('Shot filenames must be distinct')
if args.pick and len(args.shots)!=1: parser.error('--pick requires one shot')
for index, path in enumerate(args.shots):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    if index == 0: register()
    shot = json.loads(path.read_text(encoding='utf-8')); mission = shot['mission']
    if not mission.isascii() or not mission.isalnum(): raise ValueError('Invalid mission name')
    scene = bpy.context.scene
    if bpy.ops.import_scene.omega_strain_level(directory=str((args.disc/mission).resolve())) != {'FINISHED'}:
        raise ValueError(f'Mission import failed: {mission}')
    apply(scene, bpy.context.view_layer, shot)
    bpy.context.view_layer.update()
    if args.pick: pick(scene,args.pick,args.output/f'{path.stem}.landmarks.json')
    if args.geometry: export_geometry(scene, args.output/f'{path.stem}.geometry.json')
    if not args.no_render:
        setattr(scene, SETTING, args.halos)
        scene.render.image_settings.file_format = 'PNG'
        scene.render.filepath = str((args.output/f'{path.stem}.png').resolve())
        bpy.ops.render.render(write_still=True)
