"""Bake opaque disc sky domes into camera-only World backgrounds."""
from array import array
from math import cos, floor, pi, sin

import bpy
from bpy.props import StringProperty
from mathutils import Vector
from mathutils.bvhtree import BVHTree

from .sky import solid_fill

IMAGE = 'omega_strain_world_image'
MASK = 'omega_strain_world_mask'
DOME = 'omega_strain_world_dome'
WORLD = 'omega_strain_camera_world'
WIDTH, HEIGHT = 1024, 512


def sample(texture, uv, shade):
    width, height, rgba = texture
    x, y = uv[0]*width-.5, (1-uv[1])*height-.5
    ix, iy = floor(x), floor(y)
    fx, fy = x-ix, y-iy
    offsets = [4*((iy+dy)%height*width+(ix+dx)%width) for dy,dx in ((0,0),(0,1),(1,0),(1,1))]
    weights = ((1-fx)*(1-fy), fx*(1-fy), (1-fx)*fy, fx*fy)
    return [min(255, floor(sum(rgba[o+c]*w for o,w in zip(offsets,weights))*shade[c]/128+.000001))/255
            for c in range(3)]


def bake(name, parts, fill, created):
    """Yield periodically so building a sky does not block interactive import."""
    vertices, indices, triangles, faces = [], {}, [], []
    for texture, group in parts:
        alpha = texture[2][3::4]
        if alpha.count(255) != len(alpha):
            return None, None, 'Base sky uses texture transparency; retained the dome'
        fill_color = solid_fill(texture, group)
        flat = tuple(c/255 for c in fill_color) if fill_color is not None else None
        for points, uv, shades in group:
            for point in points:
                if point not in indices:
                    indices[point] = len(vertices); vertices.append(point)
            triangles.append(tuple(indices[p] for p in points))
            if flat is not None:
                faces.append((flat, None)); continue
            a,b,c = map(Vector, points)
            ab,ac = b-a,c-a
            d0,d1,d2 = ab.dot(ab),ab.dot(ac),ac.dot(ac)
            det = d0*d2-d1*d1
            # Degenerate triangles are not hit by ray_cast.
            q = (ab*d2-ac*d1)/det if det>0 else ab
            r = (ac*d0-ab*d1)/det if det>0 else ac
            faces.append((None, (texture, uv, shades, a, q, r)))
    tree = BVHTree.FromPolygons(vertices, triangles, all_triangles=True)
    zero = Vector((0,0,0))
    horizontal = [(cos(pi-2*pi*(x+.5)/WIDTH), sin(pi-2*pi*(x+.5)/WIDTH)) for x in range(WIDTH)]
    pixels, coverage = array('f'), bytearray()
    fallback = tuple(c/255 for c in fill) if fill is not None else None
    for y in range(HEIGHT):
        if y%8 == 0: yield f'Baking sky background: {y}/{HEIGHT} rows'
        lat = pi*((y+.5)/HEIGHT-.5)
        ring, z = cos(lat), sin(lat)
        for x, v in horizontal:
            point, _, index, _ = tree.ray_cast(zero, (x*ring,v*ring,z))
            if index is None:
                rgb = fallback or (0,0,0)
            else:
                rgb, face = faces[index]
                if face is not None:
                    texture,uv,shades,a,axis_q,axis_r = face
                    ap = point-a
                    q,r = ap.dot(axis_q),ap.dot(axis_r)
                    weights = (1-q-r,q,r)
                    coord = tuple(sum(v*w for v,w in zip(channel,weights)) for channel in zip(*uv))
                    shade = tuple(sum(v*w for v,w in zip(channel,weights)) for channel in zip(*shades))
                    rgb = sample(texture, coord, shade)
            pixels.extend((*rgb,1))
            if fallback is None: coverage.append(index is not None)
    if coverage and not any(coverage):
        return None, None, 'Base sky does not enclose the camera; retained the dome'
    image = bpy.data.images.new(f'{name} — camera sky', width=WIDTH, height=HEIGHT, alpha=False)
    created.append(image); image.pixels.foreach_set(pixels); image.pack()
    mask = None
    if 0 in coverage:
        mask = bpy.data.images.new(f'{name} — sky coverage', width=WIDTH, height=HEIGHT, alpha=False)
        created.append(mask)
        mask.colorspace_settings.name = 'Non-Color'
        mask.pixels.foreach_set(array('f', (q for c in coverage for q in (c,c,c,1)))); mask.pack()
    return image, mask, None


def default_world(world):
    if world is None: return True
    if not world.node_tree or len(world.node_tree.nodes) != 2: return False
    node = next((n for n in world.node_tree.nodes if n.type == 'BACKGROUND'), None)
    return (node is not None and not any(socket.is_linked for socket in node.inputs)
            and node.inputs['Strength'].default_value == 1
            and all(abs(c-.050876)<1e-5 for c in node.inputs['Color'].default_value[:3]))


def apply_background(scene, root, created=None):
    previous = scene.world
    if previous and previous.get(WORLD):
        raise ValueError('Remove the current Omega Strain World sky first')
    world = previous.copy() if previous else bpy.data.worlds.new('World')
    if created is not None: created.append(world)
    world.name = f'{root.name} — camera sky'
    world[WORLD] = True; world[DOME] = root[DOME]
    if previous: world['previous_world'] = previous
    dome = root[DOME]
    world['dome_visibility'] = [int(dome.hide_render), int(dome.hide_viewport)]
    tree = world.node_tree
    outputs = [node for node in tree.nodes if node.type == 'OUTPUT_WORLD' and node.is_active_output]
    if not outputs: outputs = [tree.nodes.new('ShaderNodeOutputWorld')]
    rays = tree.nodes.new('ShaderNodeLightPath')
    environment = tree.nodes.new('ShaderNodeTexEnvironment'); environment.image = root[IMAGE]
    background = tree.nodes.new('ShaderNodeBackground')
    link = tree.links.new
    rays.location = (-620, 210); environment.location = (-620, 0)
    background.location = (-280, 0)
    link(environment.outputs['Color'], background.inputs['Color'])
    factor = rays.outputs['Is Camera Ray']
    if MASK in root:
        coverage = tree.nodes.new('ShaderNodeTexEnvironment'); coverage.image = root[MASK]
        coverage.interpolation = 'Closest'; environment.interpolation = 'Closest'
        coverage.location = (-620, -250)
        mask = tree.nodes.new('ShaderNodeMath'); mask.operation = 'MULTIPLY'; mask.location = (-280, 220)
        link(factor, mask.inputs[0]); link(coverage.outputs['Color'], mask.inputs[1]); factor = mask.outputs[0]
    for i,output in enumerate(outputs):
        surface = output.inputs['Surface']
        old = surface.links[0].from_socket if previous is not None and surface.is_linked else None
        mixer = tree.nodes.new('ShaderNodeMixShader'); mixer.location = (-40, 180-220*i)
        output.location = (180, 180-220*i)
        link(factor, mixer.inputs[0]); link(background.outputs[0], mixer.inputs[2])
        if old is not None: link(old, mixer.inputs[1])
        link(mixer.outputs[0], surface)
    scene.world = world
    dome.hide_render = dome.hide_viewport = True


class ApplyWorld(bpy.types.Operator):
    bl_idname = 'scene.omega_strain_apply_world'
    bl_label = 'Use World Sky'
    bl_options = {'UNDO'}
    collection: StringProperty(options={'HIDDEN', 'SKIP_SAVE'})

    def execute(self, context):
        root = context.scene.collection.children.get(self.collection)
        if root is None or IMAGE not in root:
            self.report({'ERROR'}, 'This level has no baked World sky'); return {'CANCELLED'}
        try: apply_background(context.scene, root)
        except ValueError as error:
            self.report({'ERROR'}, str(error)); return {'CANCELLED'}
        return {'FINISHED'}


class RemoveWorld(bpy.types.Operator):
    bl_idname = 'scene.omega_strain_remove_world'
    bl_label = 'Restore Sky Dome and Previous World'
    bl_options = {'UNDO'}

    @classmethod
    def poll(cls, context):
        return bool(context.scene.world and context.scene.world.get(WORLD))

    def execute(self, context):
        world = context.scene.world
        dome = world.get(DOME)
        if dome is not None:
            dome.hide_render, dome.hide_viewport = map(bool, world['dome_visibility'])
        context.scene.world = world.get('previous_world')
        if not world.users: bpy.data.worlds.remove(world)
        return {'FINISHED'}


CLASSES = (ApplyWorld, RemoveWorld)
