"""Camera-specific preview of disc-authored GOB type 4 coronas."""
import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector

from .environment import SKY

SOURCE = 'omega_strain_corona_radius'
OVERLAY = 'omega_strain_corona_overlay'


def halo_shader(material):
    nodes = material.node_tree.nodes
    links = material.node_tree.links
    tex = next(node for node in nodes if node.type == 'TEX_IMAGE')
    for node in tuple(nodes):
        if node != tex:
            nodes.remove(node)
    tex.image.alpha_mode = 'CHANNEL_PACKED'
    tex.extension = 'CLIP'
    info = nodes.new('ShaderNodeObjectInfo')
    strength = nodes.new('ShaderNodeMath'); strength.operation = 'MULTIPLY'
    # The retail pass modulates RGB and source alpha separately in GS byte space.
    strength.inputs[1].default_value = (76*98/128**2)**2.2
    weight = nodes.new('ShaderNodeMath'); weight.operation = 'MULTIPLY'
    links.new(info.outputs['Alpha'], strength.inputs[0])
    links.new(strength.outputs[0], weight.inputs[0])
    links.new(tex.outputs['Alpha'], weight.inputs[1])
    emission = nodes.new('ShaderNodeEmission')
    links.new(tex.outputs['Color'], emission.inputs['Color'])
    links.new(weight.outputs[0], emission.inputs['Strength'])
    add = nodes.new('ShaderNodeAddShader')
    links.new(emission.outputs[0], add.inputs[0])
    links.new(nodes.new('ShaderNodeBsdfTransparent').outputs[0], add.inputs[1])
    links.new(add.outputs[0], nodes.new('ShaderNodeOutputMaterial').inputs[0])


def clear(root):
    for collection in tuple(root.children):
        if not collection.get(OVERLAY):
            continue
        for obj in tuple(collection.objects):
            mesh = obj.data
            bpy.data.objects.remove(obj, do_unlink=True)
            bpy.data.meshes.remove(mesh)
        bpy.data.collections.remove(collection)


def refresh(scene, layer, root):
    """Replace only our overlay. Use camera rays instead of GS depth/readback."""
    clear(root)
    camera = scene.camera
    if camera is None or camera.data.type != 'PERSP':
        return 0
    sources = [obj for obj in root.all_objects if SOURCE in obj]
    if not sources:
        return 0
    layer.update()
    graph = layer.depsgraph
    transform = camera.evaluated_get(graph).matrix_world.normalized()
    inverse = transform.inverted()
    eye = transform.translation
    axes = transform.to_3x3()
    plane = camera.data.clip_start * 1.01
    collection = None
    count = 0
    for source in sources:
        # Imported source objects are unparented and excluded from evaluation.
        center = source.location
        local = inverse @ center
        depth = -local.z
        if not plane < depth < camera.data.clip_end:
            continue
        radius = source[SOURCE]
        half = radius * 1.7  # Approximate expansion from source bounds to the final GS sprite.
        a, b = (world_to_camera_view(scene, camera, center + axes @ Vector((s*half, s*half, 0)))
                for s in (-1, 1))
        if b.x <= 0 or a.x >= 1 or b.y <= 0 or a.y >= 1:
            continue
        visible = 0
        # Sample the smaller source footprint, not the halo's full extent.
        for x, y in ((0, 0), (-1, -1), (-1, 1), (1, -1), (1, 1)):
            delta = center + axes @ Vector((x*radius/6, y*radius/6, 0)) - eye
            hit, _, _, _, obj, _ = scene.ray_cast(graph, eye, delta.normalized(),
                                                  distance=max(0, delta.length - 0.05))
            visible += not hit or obj.get(SKY, False)
        if not visible:
            continue
        if collection is None:
            collection = bpy.data.collections.new('Authored lamp halos — camera preview')
            collection[OVERLAY] = True
            root.children.link(collection)
        scale = plane / depth
        positions = [transform @ Vector(((local.x+x*half)*scale, (local.y+y*half)*scale, -plane))
                     for x,y in ((-1,-1), (1,-1), (1,1), (-1,1))]
        mesh = bpy.data.meshes.new(source.name + ' halo')
        mesh.from_pydata(positions, [], [(0, 1, 2, 3)])
        uv = mesh.uv_layers.new()
        for loop, coord in zip(uv.uv, ((0,0), (1,0), (1,1), (0,1))):
            loop.vector = coord
        mesh.materials.append(source.data.materials[0])
        obj = bpy.data.objects.new(mesh.name, mesh)
        obj.color[3] = visible / 5
        obj.visible_diffuse = obj.visible_glossy = obj.visible_transmission = False
        obj.visible_volume_scatter = obj.visible_shadow = False
        collection.objects.link(obj)
        count += 1
    return count


class RefreshHalos(bpy.types.Operator):
    bl_idname = 'scene.omega_strain_refresh_halos'
    bl_label = 'Refresh Lamp Halos'
    bl_description = 'Build preview halos for the active camera; refresh after changing the shot'
    bl_options = {'REGISTER', 'UNDO'}

    def execute(self, context):
        from .shots import level
        try:
            root = level(context.scene)
        except ValueError as error:
            self.report({'WARNING'}, str(error))
            return {'CANCELLED'}
        count = refresh(context.scene, context.view_layer, root)
        self.report({'INFO'}, f'{count} visible lamp halos')
        return {'FINISHED'}


class ClearHalos(bpy.types.Operator):
    bl_idname = 'scene.omega_strain_clear_halos'
    bl_label = 'Clear Lamp Halos'
    bl_options = {'REGISTER', 'UNDO'}

    def execute(self, context):
        from .shots import level
        try:
            clear(level(context.scene))
        except ValueError as error:
            self.report({'WARNING'}, str(error))
            return {'CANCELLED'}
        return {'FINISHED'}


CLASSES = (RefreshHalos, ClearHalos)
