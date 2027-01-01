"""Renders the website's small pieces and the picture that goes with a link, with Cycles.

    MATDIR=... TEXDIR=... TILES=... python render.py NAME OUT.exr [layer=front|all] [k=1] [samples=48] [part=x0,y0,x1,y1]

NAME is one of SCENES in minis.py (mini-solitaire ...), objects.py (ratings ...) or shots.py (share). `front` leaves out the club
behind it. `part` renders only that piece of the picture (in its own pixels), to look at closely. What is written is the light
itself (OpenEXR, linear); publish.py develops it.
"""
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy                                  # noqa: E402

import bench                                # noqa: E402
import minis                                # noqa: E402
import objects                              # noqa: E402
import shots                                # noqa: E402


def main(name, out, layer='front', k=1.0, samples=48, part=None, seed=0):
    t = time.time()
    spec = {**shots.SCENES, **objects.SCENES, **minis.SCENES}[name]()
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
    print('built in %.1f s' % (time.time() - t), flush=True)
    bpy.ops.render.render(write_still=True)
    print('lit in %.1f s' % (time.time() - t), flush=True)


if __name__ == '__main__':
    a = sys.argv[1:]
    o = dict(v.split('=', 1) for v in a[2:])
    main(a[0], a[1], o.get('layer', 'front'), float(o.get('k', 1)), int(o.get('samples', 48)),
         [float(v) for v in o['part'].split(',')] if 'part' in o else None, int(o.get('seed', 0)))
