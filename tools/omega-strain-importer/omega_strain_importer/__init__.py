"""Blender entry point for the Omega Strain level importer."""
from array import array
from pathlib import Path
from math import isfinite
import re
import struct

import bpy
from bpy.props import BoolProperty, StringProperty
from mathutils import Matrix, Vector

from .disc import load, records

MODEL_NAME = re.compile(rb'([\w-]+)\.vum\x00', re.IGNORECASE)
ADDITIVE = 0x8000000068
FORMAT_ERRORS = (AssertionError, IndexError, KeyError, ValueError, struct.error)


def make_collection(name, parent=None):
    collection = bpy.data.collections.new(name)
    if parent is not None:
        parent.children.link(collection)
    return collection


def make_material(name, texture, additive):
    w, h, rgba = texture
    image = bpy.data.images.new(name, width=w, height=h, alpha=True)
    stride = w * 4
    image.pixels.foreach_set(array('f', (v/255 for y in reversed(range(h)) for v in rgba[y*stride:(y+1)*stride])))
    image.pack()
    material = bpy.data.materials.new(name)
    nodes = material.node_tree.nodes
    nodes.clear()
    link = material.node_tree.links.new
    tex = nodes.new('ShaderNodeTexImage'); tex.image = image
    color = nodes.new('ShaderNodeVertexColor'); color.layer_name = 'Disc vertex color'
    mul = nodes.new('ShaderNodeMixRGB'); mul.blend_type = 'MULTIPLY'; mul.inputs[0].default_value = 1
    link(tex.outputs['Color'], mul.inputs[1]); link(color.outputs['Color'], mul.inputs[2])
    emission = nodes.new('ShaderNodeEmission'); link(mul.outputs[0], emission.inputs[0])
    surface = emission.outputs[0]
    if additive or any(a != 255 for a in rgba[3::4]):
        transparent = nodes.new('ShaderNodeBsdfTransparent')
        if additive:
            mix = nodes.new('ShaderNodeAddShader')
            link(transparent.outputs[0], mix.inputs[0]); link(surface, mix.inputs[1])
        else:
            mix = nodes.new('ShaderNodeMixShader')
            link(tex.outputs['Alpha'], mix.inputs[0]); link(transparent.outputs[0], mix.inputs[1]); link(surface, mix.inputs[2])
        surface = mix.outputs[0]
    link(surface, nodes.new('ShaderNodeOutputMaterial').inputs[0])
    return material


def make_mesh(name, group, material):
    vertices, faces, attrs, indices = [], [], [], {}
    for points, uv, colors in group:
        a, b, c = map(Vector, points)
        if (b-a).cross(c-a).length_squared < 1e-12:
            continue
        ids = []
        for point in points:
            if point not in indices:
                indices[point] = len(vertices)
                vertices.append(point)
            ids.append(indices[point])
        faces.append(ids); attrs.append((uv, colors))
    if not faces:
        return None
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(vertices, [], faces)
    if mesh.validate():
        bpy.data.meshes.remove(mesh)
        raise ValueError('Invalid render mesh')
    mesh.update(); mesh.materials.append(material)
    uv_layer = mesh.uv_layers.new(name='Disc UV')
    color_layer = mesh.color_attributes.new(name='Disc vertex color', type='BYTE_COLOR', domain='CORNER')
    for polygon, (uv, colors) in zip(mesh.polygons, attrs):
        for i, coord, rgb in zip(polygon.loop_indices, uv, colors):
            uv_layer.data[i].uv = coord
            color_layer.data[i].color_srgb = (*[min(1, v/128) for v in rgb], 1)
    return mesh


def import_level(directory, scene):
    directory = Path(directory)
    placement = (directory/'DATA.POP').read_bytes()
    ter, gob, snd, sky, pnt = (placement.index(tag) for tag in (b'TER:', b'GOB:', b'SND:', b'SKY:', b'PNT:'))
    if not ter < gob < snd < sky < pnt:
        raise ValueError('Unsupported DATA.POP section order')
    names = lambda start, end: [m[1].decode().upper() for m in MODEL_NAME.finditer(placement, start, end)]
    terrain = list(dict.fromkeys(names(ter, gob)))
    if not terrain:
        raise ValueError('No terrain entries in DATA.POP')
    archives = {key: records((directory/key).read_bytes()) for key in ('DATA.HOG', 'TEX.HOG', 'OBJECTS.HOG')}
    root = make_collection(f'Omega Strain — {directory.name}', scene.collection)
    ground = make_collection('Terrain', root); props = make_collection('Placed props', root)
    skies = make_collection('Sky assets', root)
    warnings, materials, states, prototypes = [], {}, {}, {}
    counts = dict(terrain=0, props=0, skies=0, triangles=0)
    empty_terrain = 0

    def assemble(name, prop=False):
        parts, images, _, _ = load(directory, name, prop=prop, archives=archives, blend_states=states)
        meshes = []
        for i, tex, group in parts:
            if not group: continue
            additive = states.get((name, i)) == ADDITIVE
            key = (tex, images[tex], additive)
            if key not in materials: materials[key] = make_material(tex, images[tex], additive)
            mesh = make_mesh(f'{name} {i:02d} {tex}', group, materials[key])
            if mesh is not None: meshes.append(mesh)
        return meshes

    def insert(name, parent, matrix=None, static_prop=False):
        nonlocal empty_terrain
        try:
            if static_prop:
                if name not in prototypes: prototypes[name] = assemble(name, prop=True)
                meshes = prototypes[name]
            else:
                meshes = assemble(name)
        except FORMAT_ERRORS as error:
            warnings.append(f'{name}: {type(error).__name__}: {error or "unsupported packet or texture layout"}')
            if static_prop: prototypes[name] = []
            return None
        if not meshes:
            if parent == ground: empty_terrain += 1
            return None
        collection = make_collection(name, parent)
        for mesh in meshes:
            obj = bpy.data.objects.new(mesh.name, mesh); collection.objects.link(obj)
            if matrix is not None: obj.matrix_world = matrix
            counts['triangles'] += len(mesh.polygons)
        return collection

    for name in terrain:
        counts['terrain'] += insert(name, ground) is not None
    active_sky = False
    for hit in MODEL_NAME.finditer(placement, sky, pnt):
        name = hit[1].decode().upper()
        flags = ((hit.end()+3)&~3)+12
        base_sky = placement[flags:flags+4] == b'\x01\xff\xff\xff'
        collection = insert(name, skies, Matrix.Scale(8, 4))
        if collection is not None:
            counts['skies'] += 1
            visible = base_sky and not active_sky
            active_sky |= visible
            collection.hide_render = collection.hide_viewport = not visible
            if visible and scene.camera:
                for obj in collection.objects:
                    obj.constraints.new('COPY_LOCATION').target = scene.camera
    if not active_sky and names(sky, pnt):warnings.append('No base sky asset could be shown')
    for hit in MODEL_NAME.finditer(placement, gob, snd):
        name = hit[1].decode().upper()
        if name+'.HOG' not in archives['OBJECTS.HOG']:
            warnings.append(f'{name}: no standalone object archive'); continue
        offset = (hit.end()+3)&~3
        scripted = placement[offset:offset+15] == b'ScriptElevator\0'
        if scripted: offset += 12  # The 16-byte script-name field replaces the four-byte flags field.
        if offset+52 > snd:
            warnings.append(f'{name}: truncated placement'); continue
        x,y,z,*v = struct.unpack_from('<12f', placement, offset+4)
        rot = Matrix((v[:3],v[3:6],v[6:])).transposed()
        axes=rot.col
        if (not all(map(isfinite,(x,y,z,*v))) or min(axis.length for axis in axes)<1e-6
                or any(abs(axes[i].normalized().dot(axes[j].normalized()))>1e-4 for i,j in ((0,1),(0,2),(1,2)))):
            warnings.append(f'{name}: unsupported placement transform'); continue
        matrix = rot.to_4x4(); matrix.translation = Vector((x,y,z))
        counts['props'] += insert(name, props, matrix, static_prop=True) is not None
    report = bpy.data.texts.new(f'{directory.name} import report')
    headline = ', '.join(f'{n:,} {key}' for key,n in counts.items())
    report.write(headline + f'\n{len(materials)} packed materials; {empty_terrain} terrain entries without render faces\n\n'
                 'Static render import. Dynamic lighting, reflection passes, animated actors, and sky compositing are not reproduced.\n'
                 + '\n'.join(sorted(set(warnings))))
    return counts, report, len(set(warnings))


class ImportOmegaLevel(bpy.types.Operator):
    bl_idname = 'import_scene.omega_strain_level'
    bl_label = 'Import Omega Strain Level'
    bl_options = {'UNDO'}
    directory: StringProperty(name='Level folder', subtype='DIR_PATH', options={'SKIP_SAVE'})
    filter_folder: BoolProperty(default=True, options={'HIDDEN'})

    def invoke(self, context, _event):
        context.window_manager.fileselect_add(self)
        return {'RUNNING_MODAL'}

    def execute(self, context):
        try:
            if not self.directory: raise ValueError('Select the folder containing the level’s DATA.HOG')
            counts, report, issues = import_level(bpy.path.abspath(self.directory), context.scene)
        except (OSError, *FORMAT_ERRORS) as error:
            self.report({'ERROR'}, str(error) or 'Unsupported level data'); return {'CANCELLED'}
        self.report({'WARNING'} if issues else {'INFO'}, f"Imported {counts['terrain']} sections and {counts['props']} props. See {report.name} in the Text Editor.")
        return {'FINISHED'}


def menu(self, _context):
    self.layout.operator(ImportOmegaLevel.bl_idname, text='Omega Strain Level (Folder)')


def register():
    bpy.utils.register_class(ImportOmegaLevel)
    bpy.types.TOPBAR_MT_file_import.append(menu)


def unregister():
    bpy.types.TOPBAR_MT_file_import.remove(menu)
    bpy.utils.unregister_class(ImportOmegaLevel)
