"""Portable screenshot recipes for a single imported mission."""
import json
from pathlib import Path

import bpy
from bpy.props import BoolProperty
from bpy_extras.io_utils import ExportHelper, ImportHelper
from mathutils import Matrix

from .background import DOME, WORLD, apply_background
from .environment import PRESETS, apply_level_fog
from .fog import GROUP, configure
from .sky import FOLLOW, fit_camera

MISSION = 'omega_strain_mission'
LENS = ('type', 'lens', 'ortho_scale', 'sensor_width', 'sensor_height', 'sensor_fit', 'shift_x', 'shift_y', 'clip_start', 'clip_end')
FRAME = ('engine', 'resolution_x', 'resolution_y', 'resolution_percentage', 'pixel_aspect_x', 'pixel_aspect_y')
CROP = ('use_border', 'use_crop_to_border', 'border_min_x', 'border_max_x', 'border_min_y', 'border_max_y')
COLOR = ('view_transform', 'look', 'exposure', 'gamma')


def level(scene):
    roots = [root for root in scene.collection.children if MISSION in root]
    if len(roots) != 1:
        raise ValueError('Reimport one mission with this version of the importer')
    return roots[0]


def fields(obj, names):
    return {name: getattr(obj, name) for name in names}


def matrix(obj):
    return [list(row) for row in obj.matrix_world]


def capture(scene, selected=()):
    root = level(scene)
    camera = scene.camera
    if camera is None:
        raise ValueError('Set an active camera')
    fog = root.get(GROUP)
    preset = list(fog['preset_id']) if fog and 'preset_id' in fog else None
    poses = {obj.name: matrix(obj) for obj in selected if root.all_objects.get(obj.name) == obj and obj.type == 'MESH'}
    return dict(version=1, mission=root[MISSION], camera=dict(matrix=matrix(camera), **fields(camera.data, LENS)),
                render=fields(scene.render, FRAME + CROP), color=fields(scene.view_settings, COLOR),
                samples=scene.cycles.samples, fog=preset, world_sky=bool(scene.world and scene.world.get(WORLD)),
                follow_sky=bool(DOME in root and any(FOLLOW in o.constraints for o in root[DOME].all_objects)), poses=poses)


def apply(scene, layer, shot):
    root = level(scene)
    if shot['version'] != 1 or shot['mission'] != root[MISSION]:
        raise ValueError('Shot version or imported mission does not match')
    objects = root.all_objects
    poses = [(objects.get(name), Matrix(value)) for name, value in shot['poses'].items()]
    if any(obj is None for obj, _ in poses):
        raise ValueError('A posed object is missing; use a clean import with original names')
    fog = root.get(GROUP)
    preset = None
    if shot['fog'] is not None:
        preset = next((p for p in json.loads(root.get(PRESETS, '[]')) if [p['group'], p['record']] == shot['fog']), None)
        if not fog or preset is None: raise ValueError('The recorded fog preset is not available')
    if shot['world_sky'] and not (scene.world and scene.world.get(WORLD)):
        apply_background(scene, root, [])
    elif not shot['world_sky'] and scene.world and scene.world.get(WORLD):
        if bpy.ops.scene.omega_strain_remove_world() != {'FINISHED'}:
            raise ValueError('Could not restore the imported sky dome')
    # Use an independent camera; do not replace the user's camera settings.
    camera = bpy.data.objects.new('Omega Strain Shot', bpy.data.cameras.new('Omega Strain Shot'))
    scene.collection.objects.link(camera)
    scene.camera = camera
    camera.matrix_world = Matrix(shot['camera']['matrix'])
    for obj, data, keys in ((camera.data, shot['camera'], LENS), (scene.render, shot['render'], FRAME+CROP),
                            (scene.view_settings, shot['color'], COLOR)):
        for key in keys: setattr(obj, key, data[key])
    if DOME in root:
        dome = root[DOME].all_objects
        if shot['follow_sky']:
            fit_camera(dome, camera)
            camera.data.clip_end = shot['camera']['clip_end']
        else:
            for obj in dome:
                if FOLLOW in obj.constraints: obj.constraints.remove(obj.constraints[FOLLOW])
    scene.cycles.samples = shot['samples']
    if preset: apply_level_fog(scene, layer, root, preset)
    elif fog: configure(fog, None)
    for obj, value in poses: obj.matrix_world = value


class SaveShot(bpy.types.Operator, ExportHelper):
    bl_idname = 'scene.omega_strain_save_shot'
    bl_label = 'Save Screenshot Recipe'
    filename_ext = '.json'
    include_poses: BoolProperty(name='Include Selected Mesh Transforms', default=False)

    def execute(self, context):
        try:
            shot = capture(context.scene, context.selected_objects if self.include_poses else ())
            Path(self.filepath).write_text(json.dumps(shot, indent=2)+'\n', encoding='utf-8')
        except (OSError, ValueError) as error:
            self.report({'ERROR'}, str(error)); return {'CANCELLED'}
        return {'FINISHED'}


class LoadShot(bpy.types.Operator, ImportHelper):
    bl_idname = 'scene.omega_strain_load_shot'
    bl_label = 'Apply Screenshot Recipe'
    bl_options = {'UNDO'}
    filename_ext = '.json'

    def execute(self, context):
        try:
            apply(context.scene, context.view_layer, json.loads(Path(self.filepath).read_text(encoding='utf-8')))
        except (OSError, ValueError, TypeError, KeyError) as error:
            self.report({'ERROR'}, str(error)); return {'CANCELLED'}
        return {'FINISHED'}


CLASSES = SaveShot, LoadShot
