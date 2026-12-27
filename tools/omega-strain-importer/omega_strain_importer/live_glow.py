"""Debounce authored halo previews on Blender's main thread."""
import bpy
from bpy.app.handlers import persistent
from bpy.props import BoolProperty

from .glow import OVERLAY, clear, refresh
from .shots import MISSION

SETTING = 'omega_strain_live_halos'
OWN_LOCK = 'omega_strain_halo_render_lock'
DELAY = 0.18
_signature = None
_building = False
_rendering = False


def root_for(scene):
    roots = [item for item in scene.collection.children if MISSION in item]
    return roots[0] if len(roots) == 1 else None


def camera_key(scene, graph):
    camera = scene.camera
    if camera is None:
        return None
    camera = camera.evaluated_get(graph)
    lens = camera.data
    frame = scene.render
    return (scene.session_uid, camera.original.session_uid, tuple(map(tuple, camera.matrix_world)),
            lens.type, lens.lens, lens.sensor_width, lens.sensor_height, lens.sensor_fit,
            lens.shift_x, lens.shift_y, lens.clip_start, lens.clip_end,
            frame.resolution_x, frame.resolution_y, frame.pixel_aspect_x, frame.pixel_aspect_y)


def rebuild(scene, layer, root):
    global _building, _signature
    _building = True
    try:
        layer.update()
        _signature = camera_key(scene, layer.depsgraph)
        refresh(scene, layer, root)
        layer.update()
    finally:
        _building = False


def tick():
    scene = bpy.context.scene
    if not _rendering and scene and getattr(scene, SETTING) and (root := root_for(scene)):
        rebuild(scene, bpy.context.view_layer, root)
    return None


def cancel():
    if bpy.app.timers.is_registered(tick):
        bpy.app.timers.unregister(tick)


def schedule():
    if not bpy.app.background and not _rendering:
        cancel()
        bpy.app.timers.register(tick, first_interval=DELAY)


def release(scene):
    if scene.get(OWN_LOCK):
        scene.render.use_lock_interface = False
        del scene[OWN_LOCK]
    if root := root_for(scene):
        clear(root)


def toggle(scene, _context):
    if getattr(scene, SETTING):
        # Render callbacks change overlay geometry while the render job runs.
        if not bpy.app.background and not scene.render.use_lock_interface:
            scene.render.use_lock_interface = True
            scene[OWN_LOCK] = True
        schedule()
    else:
        cancel()
        release(scene)


@persistent
def changed(scene, graph):
    if _building or _rendering or bpy.app.background or not getattr(scene, SETTING):
        return
    if scene != bpy.context.scene or root_for(scene) is None:
        return
    if camera_key(scene, graph) != _signature or any(
        isinstance(update.id, (bpy.types.Object, bpy.types.Mesh, bpy.types.Collection))
        and not update.id.get(OVERLAY) for update in graph.updates
    ):
        schedule()


@persistent
def loaded(_dummy):
    global _signature, _rendering
    _signature = None
    _rendering = False
    if bpy.context.scene and getattr(bpy.context.scene, SETTING):
        toggle(bpy.context.scene, bpy.context)


@persistent
def before_render(scene):
    global _rendering
    if getattr(scene, SETTING) and (root := root_for(scene)):
        _rendering = True
        cancel()
        if not bpy.app.background and not scene.render.use_lock_interface:
            print('Omega Strain: enable Lock Interface for the final halo check.')
            return
        layer = bpy.context.view_layer if bpy.context.scene == scene else scene.view_layers[0]
        rebuild(scene, layer, root)


@persistent
def after_render(_scene):
    global _rendering
    _rendering = False


HANDLERS = ((bpy.app.handlers.depsgraph_update_post, changed), (bpy.app.handlers.load_post, loaded),
            (bpy.app.handlers.render_pre, before_render), (bpy.app.handlers.render_complete, after_render),
            (bpy.app.handlers.render_cancel, after_render))


def register():
    setattr(bpy.types.Scene, SETTING, BoolProperty(name='Live Lamp Halos', update=toggle,
            description='Update disc-authored lamp halos for the active camera and before rendering'))
    for handlers, callback in HANDLERS:
        handlers.append(callback)
    schedule()


def unregister():
    cancel()
    for handlers, callback in HANDLERS:
        handlers.remove(callback)
    for scene in bpy.data.scenes:
        if getattr(scene, SETTING):
            release(scene)
    delattr(bpy.types.Scene, SETTING)
