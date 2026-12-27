"""Blender entry point for the Omega Strain level importer."""
from array import array
from collections import Counter
from pathlib import Path
from math import isfinite
import json
import re
import struct
from time import perf_counter

import bpy
from bpy.props import BoolProperty, StringProperty
from mathutils import Matrix, Vector

from .background import CLASSES as WORLD_CLASSES, DOME, IMAGE, MASK, apply_background, bake, default_world
from .disc import additive_blend, fixed_opacity, fog_presets, load, records
from .environment import CLASSES, PRESETS, SKY, SKY_INDEX, apply_level_fog, label
from .fog import GROUP, make_fog
from .glow import SOURCE, halo_shader
from . import live_glow
from .shots import CLASSES as SHOT_CLASSES, MISSION
from .sky import FILL, follow_camera, solid_fill, tint_shader

MODEL_NAME = re.compile(rb'([\w-]+)\.vum\x00', re.IGNORECASE)
FORMAT_ERRORS = (AssertionError, IndexError, KeyError, ValueError, struct.error)


def make_collection(name, parent, created):
    collection = bpy.data.collections.new(name)
    created.append(collection)
    if parent is not None:
        parent.children.link(collection)
    return collection


def make_material(name, texture, additive, created, sky_tint=None, fog=None, opacity=None):
    w, h, rgba = texture
    image = bpy.data.images.new(name, width=w, height=h, alpha=True)
    created.append(image)
    if additive is not None or opacity is not None: image.alpha_mode = 'CHANNEL_PACKED'
    stride = w * 4
    image.pixels.foreach_set(array('f', (v/255 for y in reversed(range(h)) for v in rgba[y*stride:(y+1)*stride])))
    image.pack()
    if sky_tint: image.colorspace_settings.name = 'Non-Color'
    material = bpy.data.materials.new(name)
    created.append(material)
    nodes = material.node_tree.nodes
    nodes.clear()
    link = material.node_tree.links.new
    tex = nodes.new('ShaderNodeTexImage'); tex.image = image
    color = nodes.new('ShaderNodeVertexColor'); color.layer_name = 'Disc vertex color'
    emission = nodes.new('ShaderNodeEmission')
    if sky_tint:
        tint = nodes.new('ShaderNodeGroup'); tint.node_tree = sky_tint
        link(tex.outputs['Color'], tint.inputs['Texture']); link(color.outputs['Color'], tint.inputs['Shade'])
        link(tint.outputs[0], emission.inputs[0])
    elif fog is not None:
        shader = nodes.new('ShaderNodeGroup'); shader.node_tree = fog
        link(tex.outputs['Color'], shader.inputs['Texture'])
        link(color.outputs['Color'], shader.inputs['Shade'])
        link(shader.outputs['Color'], emission.inputs[0])
    else:
        mul = nodes.new('ShaderNodeMixRGB'); mul.blend_type = 'MULTIPLY'; mul.inputs[0].default_value = 1
        link(tex.outputs['Color'], mul.inputs[1]); link(color.outputs['Color'], mul.inputs[2])
        link(mul.outputs[0], emission.inputs[0])
    surface = emission.outputs[0]
    if additive is not None or (opacity < 1 if opacity is not None else any(a != 255 for a in rgba[3::4])):
        transparent = nodes.new('ShaderNodeBsdfTransparent')
        if additive is not None:
            strength, source_alpha = additive
            if source_alpha: link(tex.outputs['Alpha'], emission.inputs['Strength'])
            else: emission.inputs['Strength'].default_value = strength
            mix = nodes.new('ShaderNodeAddShader'); mix.label = 'GS additive (Blender approximation)'
            link(transparent.outputs[0], mix.inputs[0]); link(surface, mix.inputs[1])
        else:
            mix = nodes.new('ShaderNodeMixShader')
            if opacity is None: link(tex.outputs['Alpha'], mix.inputs[0])
            else:
                mix.label = 'GS fixed source-over (Blender approximation)'
                mix.inputs[0].default_value = opacity
            link(transparent.outputs[0], mix.inputs[1]); link(surface, mix.inputs[2])
        surface = mix.outputs[0]
    link(surface, nodes.new('ShaderNodeOutputMaterial').inputs[0])
    return material


def make_mesh(name, group, material, created, sky_asset=False):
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
    created.append(mesh)
    mesh.update(); mesh.materials.append(material)
    uv_layer = mesh.uv_layers.new(name='Disc UV')
    color_layer = mesh.color_attributes.new(name='Disc vertex color', type='FLOAT_COLOR' if sky_asset else 'BYTE_COLOR', domain='CORNER')
    for polygon, (uv, colors) in zip(mesh.polygons, attrs):
        for i, coord, rgb in zip(polygon.loop_indices, uv, colors):
            uv_layer.data[i].uv = coord
            if sky_asset: color_layer.data[i].color = (*[v/128 for v in rgb], 1)
            else: color_layer.data[i].color_srgb = (*[min(1, v/128) for v in rgb], 1)
    return mesh


def import_steps(directory, scene, layer, created):
    directory = Path(directory)
    auto_environment = (not any(obj.type != 'CAMERA' for obj in scene.objects)
                        and scene.compositing_node_group is None and default_world(scene.world))
    placement = (directory/'DATA.POP').read_bytes()
    ter, gob, snd, sky, pnt = (placement.index(tag) for tag in (b'TER:', b'GOB:', b'SND:', b'SKY:', b'PNT:'))
    if not ter < gob < snd < sky < pnt:
        raise ValueError('Unsupported DATA.POP section order')
    names = lambda start, end: [m[1].decode().upper() for m in MODEL_NAME.finditer(placement, start, end)]
    terrain = list(dict.fromkeys(names(ter, gob)))
    if not terrain:
        raise ValueError('No terrain entries in DATA.POP')
    sky_entries = list(MODEL_NAME.finditer(placement, sky, pnt))
    prop_entries = list(MODEL_NAME.finditer(placement, gob, snd))
    archives = {}
    total = 4 + len(terrain) + len(sky_entries) + len(prop_entries)
    done = 0
    for key in ('DATA.HOG', 'TEX.HOG', 'OBJECTS.HOG'):
        yield done / total, f'Reading {key}'
        archives[key] = records((directory/key).read_bytes())
        done += 1
    # Keep unfinished geometry out of the viewport and dependency graph.
    root = make_collection(f'Omega Strain — {directory.name}', None, created)
    root[MISSION] = directory.name.upper()
    ground = make_collection('Terrain', root, created); props = make_collection('Placed props', root, created)
    skies = make_collection('Sky assets', root, created)
    warnings, materials, states, prototypes = [], {}, {}, {}
    try:
        presets = fog_presets(placement, pnt)
    except FORMAT_ERRORS as error:
        warnings.append(f'Environment presets unavailable: {error}')
        presets = []
    fog = make_fog(created) if presets else None
    if presets:
        root[PRESETS] = json.dumps(presets)
        root[GROUP] = fog
    failed_prototypes, empty_props = {}, Counter()
    counts = dict(terrain=0, props=0, skies=0, triangles=0)
    empty_terrain = 0
    halos = 0

    sky_tint = None
    fills, bake_parts = {}, {}
    base_name = None

    def assemble(name, prop=False, sky_asset=False, corona=False):
        nonlocal sky_tint
        parts, images, _, _ = load(directory, name, prop=prop, archives=archives, blend_states=states)
        meshes = []
        if sky_asset and sky_tint is None: sky_tint = tint_shader(created)
        for i, tex, group in parts:
            if not group: continue
            state = states.get((name, i))
            additive = additive_blend(state)
            opacity = fixed_opacity(state)
            if state is not None and state & 255 == 0x64 and opacity is None:
                warnings.append(f'Unsupported fixed source-over strength {(state >> 32) & 255}/128')
            fogged = fog is not None and not sky_asset and (opacity is not None or state is not None and state & 255 == 0x44)
            key = (tex, images[tex], additive, opacity, sky_asset, fogged, corona)
            if key not in materials:
                materials[key] = make_material(tex, images[tex], additive, created,
                                               sky_tint if sky_asset else None, fog if fogged else None, opacity)
                if corona: halo_shader(materials[key])
            mesh = make_mesh(f'{name} {i:02d} {tex}', group, materials[key], created, sky_asset)
            if mesh is not None:
                meshes.append(mesh)
                if sky_asset:
                    blended = additive is not None or opacity is not None
                    bake_parts.setdefault(name, []).append((images[tex], group, blended))
                    if not blended and (fill := solid_fill(images[tex], group)) is not None:
                        fills.setdefault(name, set()).add(fill)
        return meshes

    def insert(name, parent, matrix=None, static_prop=False, sheared=False, corona=False):
        nonlocal empty_terrain
        key = (name, corona)
        if static_prop and key in failed_prototypes:
            warnings.append(failed_prototypes[key]); return None
        try:
            if static_prop:
                if key not in prototypes: prototypes[key] = assemble(name, prop=True, corona=corona)
                meshes = prototypes[key]
            else:
                meshes = assemble(name, sky_asset=parent == skies)
        except FORMAT_ERRORS as error:
            issue = f'{name}: {type(error).__name__}: {error or "unsupported packet or texture layout"}'
            warnings.append(issue)
            if static_prop: failed_prototypes[key] = issue
            return None
        if not meshes:
            if parent == ground: empty_terrain += 1
            if static_prop: empty_props[name] += 1
            return None
        collection = make_collection(name, parent, created)
        anchor = None
        if corona:
            collection.hide_render = collection.hide_viewport = True
        if sheared and not corona:
            # Object transforms decompose into location, rotation and scale;
            # the parent inverse can store the complete affine placement.
            anchor = bpy.data.objects.new(f'{name} placement', None)
            created.append(anchor); collection.objects.link(anchor)
            anchor.location = matrix.translation
            matrix = matrix.copy(); matrix.translation = (0, 0, 0)
        for mesh in meshes:
            obj = bpy.data.objects.new(mesh.name, mesh); created.append(obj); collection.objects.link(obj)
            if anchor is not None:
                obj.parent = anchor
                obj.matrix_parent_inverse = matrix
            elif matrix is not None: obj.matrix_world = matrix
            if corona and len(meshes) == 1:
                xs = [vertex.co.x for vertex in mesh.vertices]
                radius = (max(xs)-min(xs))/2
                if radius > 0: obj[SOURCE] = radius
            counts['triangles'] += len(mesh.polygons)
        return collection

    for i, name in enumerate(terrain, 1):
        yield done / total, f'Terrain {i}/{len(terrain)}: {name}'
        done += 1
        counts['terrain'] += insert(name, ground) is not None
    active_sky = False
    for i, hit in enumerate(sky_entries, 1):
        name = hit[1].decode().upper()
        yield done / total, f'Sky {i}/{len(sky_entries)}: {name}'
        done += 1
        flags = ((hit.end()+3)&~3)+12
        base_sky = placement[flags:flags+4] == b'\x01\xff\xff\xff'
        collection = insert(name, skies, Matrix.Scale(8, 4))
        if collection is not None:
            counts['skies'] += 1
            visible = base_sky and not active_sky
            active_sky |= visible
            collection.hide_render = collection.hide_viewport = not visible
            for obj in collection.objects:
                obj[SKY] = True; obj.pass_index = SKY_INDEX
            if visible:
                base_name = name
                root[DOME] = collection
                if len(fills.get(name, ())) == 1: root[FILL] = next(iter(fills[name]))
                if scene.camera:
                    for obj in collection.objects: follow_camera(obj, scene.camera)
    if not active_sky and names(sky, pnt):warnings.append('No base sky asset could be shown')
    for i, hit in enumerate(prop_entries, 1):
        name = hit[1].decode().upper()
        yield done / total, f'Props {i}/{len(prop_entries)}: {name}'
        done += 1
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
                or abs(rot.normalized().determinant())<1e-6):
            warnings.append(f'{name}: unsupported placement transform'); continue
        sheared = any(abs(axes[i].normalized().dot(axes[j].normalized()))>1e-4 for i,j in ((0,1),(0,2),(1,2)))
        matrix = rot.to_4x4(); matrix.translation = Vector((x,y,z))
        kind, = struct.unpack_from('<I', placement, hit.start()-12)
        collection = insert(name, props, matrix, static_prop=True, sheared=sheared, corona=kind == 4)
        if collection is not None:
            counts['props'] += 1
            if kind == 4:
                if any(SOURCE in obj for obj in collection.objects): halos += 1
                else: warnings.append(f'{name}: unsupported authored halo geometry')
            elif kind == 6:
                warnings.append(f'{name}: alternate glow placement retained as a static mesh')
    sky_status = 'No supported base sky for World conversion'
    if base_name is not None:
        parts = bake_parts[base_name]
        if any(blended for _,_,blended in parts):
            sky_status = 'Base sky uses framebuffer blending; retained the dome'
        else:
            job = bake(directory.name, [(texture, group) for texture,group,_ in parts], root.get(FILL), created)
            try:
                while True: yield done / total, next(job)
            except StopIteration as finished:
                image, mask, reason = finished.value
            if image is not None: root[IMAGE] = image
            if mask is not None: root[MASK] = mask
            sky_status = reason or ('Camera-only World sky applied' if auto_environment else 'World sky ready; apply it from the sidebar')
    distinct = {(p['near'],p['far'],tuple(p['color']),p['before_texture']) for p in presets}
    auto_fog = len(distinct) == 1
    report = bpy.data.texts.new(f'{directory.name} import report')
    created.append(report)
    headline = ', '.join(f'{n:,} {key}' for key,n in counts.items())
    empty_count = sum(empty_props.values())
    skipped_props = len(prop_entries) - counts['props'] - empty_count
    prop_details = ', '.join(f'{name} ×{n}' for name,n in sorted(empty_props.items()))
    additive_counts = Counter(blend for _,_,blend,_,_,_,_ in materials if blend is not None)
    additive_details = ', '.join(f'{"source alpha" if source_alpha else f"fixed {factor:g}"}: {n}'
                                 for (factor,source_alpha),n in sorted(additive_counts.items(), key=lambda item:(item[0][1],item[0][0])))
    fixed_counts = Counter(opacity for _,_,_,opacity,_,_,_ in materials if opacity is not None)
    fixed_details = ', '.join(f'{opacity:g}: {n}' for opacity,n in sorted(fixed_counts.items()))
    report.write(headline + f'\n{len(materials)} packed materials; {empty_terrain} terrain entries without render faces\n'
                 f'Disc entries: {len(terrain)} terrain, {len(prop_entries)} props, {len(sky_entries)} skies\n'
                 f'Props not imported: {empty_count} without render faces, {skipped_props} skipped\n'
                 + (f'Non-rendering props: {prop_details}\n' if prop_details else '')
                 + (f'\nAdditive materials (Blender approximation): {additive_details}\n' if additive_details else '')
                 + (f'\nFixed source-over materials (Blender approximation): {fixed_details}\n' if fixed_details else '')
                 + f'\nAuthored lamp halo sources: {halos} (Live Lamp Halos for the active camera)\n'
                 + f'\nSky background: {sky_status}\n'
                 + ('\nEnvironment fog presets (group:record | distance | color):\n'
                    + '\n'.join(map(label, presets)) + '\n' if presets else '')
                 + '\nStatic render import. Dynamic lighting, reflection passes, animated actors, and sky compositing are not reproduced.\n'
                 + '\n'.join(f'{issue} (×{n})' if n>1 else issue for issue,n in sorted(Counter(warnings).items())))
    scene.collection.children.link(root)
    if auto_environment and IMAGE in root: apply_background(scene, root, created)
    if auto_fog:
        apply_level_fog(scene, layer, root, presets[0])
        report.write('\nFog: applied the single distinct material fog preset')
    elif presets: report.write('\nFog: active area is unknown; choose a disc preset in the sidebar')
    if halos and auto_environment and not bpy.app.background and live_glow.SETTING not in scene:
        setattr(scene, live_glow.SETTING, True)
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
        if not self.directory:
            self.report({'ERROR'}, 'Select the folder containing the level’s DATA.HOG')
            return {'CANCELLED'}
        self.created = []
        self.steps = import_steps(bpy.path.abspath(self.directory), context.scene, context.view_layer, self.created)
        self.timer = None
        if bpy.app.background or not self.options.is_invoke:
            return self.advance(context, float('inf'))
        wm = context.window_manager
        self.timer = wm.event_timer_add(.02, window=context.window)
        self.workspace = context.workspace
        wm.progress_begin(0, 100)
        self.workspace.status_text_set('Importing Omega Strain level… (Esc to cancel)')
        wm.modal_handler_add(self)
        return {'RUNNING_MODAL'}

    def modal(self, context, event):
        if event.type == 'ESC':
            self.cancel(context)
            self.report({'INFO'}, 'Level import canceled')
            return {'CANCELLED'}
        if event.type == 'TIMER':
            return self.advance(context, perf_counter() + .012)
        return {'RUNNING_MODAL'}

    def advance(self, context, deadline):
        try:
            while True:
                fraction, phase = next(self.steps)
                if self.timer and perf_counter() >= deadline:
                    context.window_manager.progress_update(fraction * 100)
                    self.workspace.status_text_set(f'{fraction:.0%} · {phase} · Esc to cancel')
                    return {'RUNNING_MODAL'}
        except StopIteration as finished:
            counts, report, issues = finished.value
            self.finish(context)
            self.created.clear()
            self.report({'WARNING'} if issues else {'INFO'}, f"Imported {counts['terrain']} sections and {counts['props']} props. See {report.name} in the Text Editor.")
            return {'FINISHED'}
        except Exception as error:
            self.cancel(context)
            if not isinstance(error, (OSError, *FORMAT_ERRORS)):
                raise
            self.report({'ERROR'}, str(error) or 'Unsupported level data')
            return {'CANCELLED'}

    def finish(self, context):
        self.steps.close()
        if self.timer:
            wm = context.window_manager
            wm.event_timer_remove(self.timer)
            wm.progress_end()
            self.workspace.status_text_set(None)
            self.timer = None

    def cancel(self, context):
        self.finish(context)
        if self.created:
            bpy.data.batch_remove(ids=self.created)
            self.created.clear()


def menu(self, _context):
    self.layout.operator(ImportOmegaLevel.bl_idname, text='Omega Strain Level (Folder)')


def register():
    for cls in (ImportOmegaLevel, *WORLD_CLASSES, *SHOT_CLASSES, *CLASSES): bpy.utils.register_class(cls)
    bpy.types.TOPBAR_MT_file_import.append(menu)
    live_glow.register()


def unregister():
    live_glow.unregister()
    bpy.types.TOPBAR_MT_file_import.remove(menu)
    for cls in reversed((ImportOmegaLevel, *WORLD_CLASSES, *SHOT_CLASSES, *CLASSES)): bpy.utils.unregister_class(cls)
