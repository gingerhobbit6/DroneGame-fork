"""Dedicated segmented person template; intentionally outside the aircraft catalogue.

blender --background --factory-startup --disable-autoexec --python-exit-code 1
--python tools/blender/soldier_build.py -- --render
"""
import argparse
import json
from pathlib import Path
import sys
import bpy

sys.path.insert(0, str(Path(__file__).resolve().parent))
from soldier_geometry import build_soldier
from soldier_surface import make_materials, prepare_surfaces, combine_segments
from drone_studio import aim, asset_bounds, studio

REPO = Path(__file__).resolve().parents[2]


def render_proofs(root, camera, parts, destination):
    scene = bpy.context.scene
    manpack = next(part for part in parts if part.name == 'soldier_manpack')
    scene.render.resolution_x, scene.render.resolution_y = 1200, 1500
    camera.data.ortho_scale = 2.30
    for name, position, packed in [
        ('soldier-regular-studio', (2.1, -3.2, 1.9), False),
        ('soldier-manpack-studio', (2.1, 3.2, 1.9), True),
        ('soldier-regular-front', (0, -4, 1.1), False),
        ('soldier-manpack-rear', (0, 4, 1.1), True),
    ]:
        manpack.hide_render = not packed
        camera.location = position
        aim(camera, (0, 0, .96))
        scene.render.filepath = str(destination / f'{name}.png')
        bpy.ops.render.render(write_still=True)
    manpack.hide_render = False


def build(render=False):
    source = REPO / 'art' / 'soldier'
    public = REPO / 'frontend' / 'public' / 'assets' / 'soldier'
    destination = REPO / 'output' / 'people'
    for folder in [source, public, destination]:
        folder.mkdir(parents=True, exist_ok=True)
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.object.delete(use_global=False)
    bpy.data.orphans_purge(do_recursive=True)
    scene = bpy.context.scene
    scene.unit_settings.system = 'METRIC'
    scene.unit_settings.scale_length = 1
    root = bpy.data.objects.new('Original segmented soldier', None)
    bpy.context.collection.objects.link(root)
    root['provenance'] = 'Original illustrative adult soldier; no downloaded geometry or imagery.'
    groups = build_soldier(make_materials(), root)
    materials = prepare_surfaces(groups)
    bounds = asset_bounds(root)
    camera = studio('soldier', bounds, grounded=True)
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(source / 'soldier.blend'))
    parts = combine_segments(groups, root, materials)
    bpy.context.view_layer.update()
    bpy.ops.object.select_all(action='DESELECT')
    root.select_set(True)
    for part in parts:
        part.select_set(True)
    bpy.context.view_layer.objects.active = root
    path = public / 'soldier.glb'
    # Neutral skin vertex colours are tinted per instance in the game. The editable
    # source uses a display skin tint for the proof render. No image resources needed.
    bpy.ops.export_scene.gltf(
        filepath=str(path), export_format='GLB', use_selection=True, export_yup=True,
        export_apply=True, export_extras=True, export_animations=False,
        export_cameras=False, export_lights=False, export_materials='NONE',
        export_vertex_color='ACTIVE', export_all_vertex_colors=False,
        export_active_vertex_color_when_no_material=True,
    )
    segments = []
    for part in parts:
        part.data.calc_loop_triangles()
        segments.append({'name': part.name, 'triangles': len(part.data.loop_triangles),
                         'pivot': list(part['pivot_gltf']), 'optional': bool(part['optional'])})
    triangles = sum(part['triangles'] for part in segments)
    if triangles > 20000 or path.stat().st_size > 4 * 1024 * 1024:
        raise ValueError('Soldier template exceeds the agreed near-detail budget')
    body_points = [part.matrix_world @ vertex.co for part in parts
                   if not part['optional'] for vertex in part.data.vertices]
    body_height = max(point.z for point in body_points) - min(point.z for point in body_points)
    manifest = {
        'name': 'Original soldier visual prototype', 'generator': f'Blender {bpy.app.version_string}',
        'category': 'person-template', 'units': 'metres', 'up': '+Y', 'forward': '+Z',
        'targetBodyHeight': 1.75, 'bodyHeight': body_height,
        'triangles': triangles, 'bytes': path.stat().st_size,
        'parts': segments, 'skinTint': 'Per instance, shared with existing people rendering',
        'detailLimit': 128, 'detailDistanceMetres': 120, 'textures': 'Vertex colours only',
        'provenance': 'Original geometry and procedural vertex colours. No reference photographs are distributed.',
        'limitations': 'Illustrative uniform and radio, rigid pose segments, no engineering or anatomical scan. Manpack is cosmetic.',
    }
    (public / 'manifest.json').write_text(json.dumps(manifest, indent=2) + '\n', encoding='utf-8')
    if render:
        render_proofs(root, camera, parts, destination)
    print('SOLDIER_BUILD ' + json.dumps(manifest), flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--render', action='store_true')
    arguments = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    build(parser.parse_args(arguments).render)
