"""Run with Blender in background mode to verify the halo preview lifecycle."""
from pathlib import Path
import sys

import bpy
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
from omega_strain_importer import register, unregister
from omega_strain_importer.glow import OVERLAY, SOURCE, clear, refresh
from omega_strain_importer.live_glow import SETTING, tick
from omega_strain_importer.shots import MISSION

if bpy.app.background:
    bpy.ops.wm.read_factory_settings(use_empty=True)
else:
    bpy.data.batch_remove(ids=list(bpy.data.objects))
scene, layer = bpy.context.scene, bpy.context.view_layer
root = bpy.data.collections.new('Mission')
root[MISSION] = 'FIXTURE'
scene.collection.children.link(root)
camera = bpy.data.objects.new('Fixture camera', bpy.data.cameras.new('Fixture camera'))
scene.collection.objects.link(camera)
scene.camera = camera


def add_blocker():
    mesh = bpy.data.meshes.new('Blocker')
    mesh.from_pydata([(-3,-3,-10), (3,-3,-10), (3,3,-10), (-3,3,-10)], [], [(0,1,2,3)])
    obj = bpy.data.objects.new('Blocker', mesh)
    scene.collection.objects.link(obj)
    return obj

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

blocker = add_blocker()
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

register()
setattr(scene, SETTING, True)
scene.render.engine = 'CYCLES'
scene.render.resolution_x = scene.render.resolution_y = 16
scene.cycles.samples = 1


def overlay():
    return next((item for item in root.children if item.get(OVERLAY)), None)


if bpy.app.background:
    assert overlay() is None
    bpy.ops.render.render()
    assert overlay() is not None
    scene.camera.location.x = 100
    bpy.ops.render.render()
    assert overlay() is None
    unregister()
    assert not bpy.app.timers.is_registered(tick)
    print('Render hook updated halos for both camera positions')
else:
    def steps():
        assert overlay() is not None
        uid = overlay().session_uid
        yield
        assert overlay().session_uid == uid  # Generated geometry must not trigger a rebuild loop.
        scene.camera.location.x = 100
        yield
        assert overlay() is None
        scene.camera.location.x = 0
        yield
        assert overlay() is not None
        blocker = add_blocker()
        yield
        assert overlay() is None
        bpy.data.objects.remove(blocker, do_unlink=True)
        yield
        assert overlay() is not None
        assert scene.render.use_lock_interface
        scene.camera.location.x = 100
        bpy.context.preferences.view.render_display_type = 'NONE'
        assert bpy.ops.render.render('INVOKE_DEFAULT') == {'RUNNING_MODAL'}
        yield
        while bpy.app.is_job_running('RENDER'):
            yield
        assert overlay() is None
        setattr(scene, SETTING, False)
        assert overlay() is None and not scene.render.use_lock_interface
        unregister()
        assert not bpy.app.timers.is_registered(tick)
        print('Live halo timer, idle stability, camera and occluder updates passed', flush=True)

    import os
    import traceback
    checks = steps()

    def check():
        try:
            next(checks)
        except StopIteration:
            bpy.ops.wm.quit_blender()
            return None
        except Exception:
            traceback.print_exc()
            os._exit(1)
        return 0.65

    bpy.app.timers.register(check, first_interval=0.8)
