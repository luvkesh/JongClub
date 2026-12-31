"""Renders the website's scenes with Cycles.

    MATDIR=... TEXDIR=... TILES=... python render.py SCENE OUT.exr [layer=front|room|all] [k=1] [samples=48] [part=x0,y0,x1,y1]

A scene comes as two layers, so that the page can move them apart a little and set a film between them: `room`, the club
in soft focus, and `front`, what stands on the table, with the window of a screen left open. `part` renders only that
piece (in the scene's own pixels), to look at closely. Beside the light itself (OpenEXR, linear; finish.py develops it)
it writes OUT.json: where a film, the steam and the labels belong, in the scene's own pixels (samples=0 writes only that).
"""
import json
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy                                  # noqa: E402
from bpy_extras.object_utils import world_to_camera_view   # noqa: E402
from mathutils import Vector                # noqa: E402

import bench                                # noqa: E402
import minis                                # noqa: E402
import objects                              # noqa: E402
import shots                                # noqa: E402
import tokens                               # noqa: E402


def main(name, out, layer='front', k=1.0, samples=48, part=None, seed=0):
    t = time.time()
    spec = {**shots.SCENES, **objects.SCENES, **minis.SCENES, **tokens.SCENES}[name]()
    sc = bpy.context.scene
    W, H = spec['size']
    r = sc.render
    r.resolution_x, r.resolution_y, r.resolution_percentage = round(W * k), round(H * k), 100
    r.film_transparent = True
    c = sc.cycles
    c.film_transparent_glass = True
    c.samples, c.seed = samples, seed
    c.use_adaptive_sampling, c.adaptive_threshold = True, 0.012
    c.use_denoising, c.denoising_input_passes = True, 'RGB_ALBEDO_NORMAL'
    c.max_bounces, c.diffuse_bounces, c.glossy_bounces, c.transmission_bounces = 8, 4, 5, 6
    c.sample_clamp_indirect, c.sample_clamp_direct = 6, 0
    c.caustics_reflective = c.caustics_refractive = False
    s = r.image_settings
    s.file_format, s.color_mode, s.color_depth, s.exr_codec = 'OPEN_EXR', 'RGBA', '16', 'ZIP'
    if part:
        r.use_border = r.use_crop_to_border = True
        r.border_min_x, r.border_max_x = part[0] / W, part[2] / W
        r.border_min_y, r.border_max_y = 1 - part[3] / H, 1 - part[1] / H
    r.filepath = os.path.abspath(out)
    if layer == 'front':
        for o in bench.ROOM:
            o.visible_camera = False
    elif layer == 'room':
        for o in sc.objects:
            if o not in bench.ROOM and o is not sc.camera:
                o.hide_render = True
        sc.camera.data.dof.aperture_fstop = spec.get('soft', 0.25)
    bpy.context.view_layer.update()
    cam = sc.camera
    px = lambda p: (lambda v: (round(v.x * W, 2), round((1 - v.y) * H, 2)))(world_to_camera_view(sc, cam, Vector(p)))
    info = dict(size=[W, H])
    if 'screen' in spec:
        lid, quad = spec['screen']
        info['screen'] = [px(lid.matrix_world @ Vector(q)) for q in quad]
    info['steam'] = []
    for ob, at, rad in spec.get('steam', []):
        p = ob.matrix_world @ at
        a, b = px(p), px(p + Vector((0, 0, 1)))
        side = cam.matrix_world.to_3x3() @ Vector((rad * ob.scale.x, 0, 0))
        info['steam'].append(dict(at=a, unit=round(a[1] - b[1], 2), r=round(px(p + side)[0] - a[0], 2)))
    info['marks'] = {n: px(ob.matrix_world @ Vector(p) if ob else p) for n, (ob, p) in spec.get('marks', {}).items()}
    json.dump(info, open(os.path.splitext(out)[0] + '.json', 'w'), indent=1)
    print('built in %.1f s' % (time.time() - t), info, flush=True)
    if not samples:                                       # only where things are
        return
    bpy.ops.render.render(write_still=True)
    print('lit in %.1f s' % (time.time() - t), flush=True)


if __name__ == '__main__':
    a = sys.argv[1:]
    o = dict(v.split('=', 1) for v in a[2:])
    main(a[0], a[1], o.get('layer', 'front'), float(o.get('k', 1)), int(o.get('samples', 48)),
         [float(v) for v in o['part'].split(',')] if 'part' in o else None, int(o.get('seed', 0)))
