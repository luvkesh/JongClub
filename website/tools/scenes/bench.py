"""A workbench for the website's scenes: stuffs, shapes and lights in Blender's own axes (z up).

One unit is a third of a mahjong tile's width in the game's own measure: a tile is 0.3 by 0.4 by 0.22 and is about
26 mm wide in the hand, so a unit is 87 mm and everything on the table is built at that scale. The club round it was
built for tiles larger than life; `club()` brings it in at the size it would have beside them.
"""
import math
import os
import sys

import bpy
import numpy as np
from mathutils import Euler, Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'scripts', 'blender'))

MAT = os.environ.get('MATDIR', '/tmp/acg/mat')     # ambientCG's pictures (CC0), as scripts/blender/scans.py reads them
TEX = os.environ.get('TEXDIR', '/tmp/s4/tex')      # what scans.py, room_art.py and rugs.py wrote
TILES = os.environ.get('TILES', '/tmp/s4/dump')    # perf/tiles3d/capture.cjs DIR dump-carved SET KINDS
MM = 1 / 87.0


def rgb(h, a=1.0):
    h = h.lstrip('#')
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return (*[x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c], a)


# ------------------------------------------------------------ stuffs

_made = {}
ROOM = []                                          # what club() brought in: the room, with its lamps


def stuff(name, color='#808080', rough=0.5, metal=0.0, coat=0.0, coat_rough=0.05, spec=0.5, sheen=0.0, sheen_tint=None,
          sss=0.0, sss_radius=(1, 0.8, 0.6), sss_scale=0.02, emit=None, power=0.0, glass=0.0, ior=1.5):
    """A plain stuff. The same name gives the same one back."""
    if name in _made:
        return _made[name]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    v = {'Base Color': rgb(color), 'Roughness': rough, 'Metallic': metal, 'Coat Weight': coat, 'Coat Roughness': coat_rough,
         'Specular IOR Level': spec, 'Sheen Weight': sheen, 'Subsurface Weight': sss, 'Subsurface Radius': sss_radius,
         'Subsurface Scale': sss_scale, 'Transmission Weight': glass, 'IOR': ior}
    if sheen_tint:
        v['Sheen Tint'] = rgb(sheen_tint)
    if emit:
        v['Emission Color'], v['Emission Strength'] = rgb(emit), power
    for k, x in v.items():
        b.inputs[k].default_value = x
    _made[name] = m
    return m


def node(m, kind, **inputs):
    n = m.node_tree.nodes.new(kind)
    for k, v in inputs.items():
        n.inputs[k.replace('_', ' ')].default_value = v
    return n


def picture(m, path, grey=False, scale=1.0, box=True, turn=0.0, blend=0.25, coord='Object'):
    """A tiling picture laid on from all sides (or by the shape's own unwrapping): `scale` repeats a unit."""
    N, L = m.node_tree.nodes, m.node_tree.links
    tc = N.get('where') or N.new('ShaderNodeTexCoord')
    tc.name = 'where'
    mp = N.new('ShaderNodeMapping')
    mp.inputs['Scale'].default_value = (scale,) * 3 if isinstance(scale, (int, float)) else scale
    mp.inputs['Rotation'].default_value = (0, 0, turn) if isinstance(turn, (int, float)) else turn
    L.new(tc.outputs[coord if box else 'UV'], mp.inputs['Vector'])
    t = N.new('ShaderNodeTexImage')
    t.image = bpy.data.images.load(path, check_existing=True)
    t.image.colorspace_settings.name = 'Non-Color' if grey else 'sRGB'
    if box:
        t.projection, t.projection_blend = 'BOX', blend
    L.new(mp.outputs['Vector'], t.inputs['Vector'])
    return t


def scan(name, part):
    import glob
    f = glob.glob(os.path.join(MAT, f'{name}_1K*_{part}.jpg')) or glob.glob(os.path.join(MAT, f'{name}_*_{part}.jpg'))
    if not f:
        raise FileNotFoundError(f'{name} {part} in {MAT}')
    return f[0]


def scanned(name, source, scale=0.3, tint=None, rough=(0.0, 1.0), bump=1.0, keep=1.0, turn=0.0, **kw):
    """A stuff from a scan: its colour (dyed by `tint`, which its average then has), polish and relief."""
    if name in _made:
        return _made[name]
    m = stuff(name, **kw)
    N, L = m.node_tree.nodes, m.node_tree.links
    b = N['Principled BSDF']
    c = picture(m, scan(source, 'Color'), scale=scale, turn=turn)
    col = c.outputs['Color']
    if tint:
        im = c.image
        a = np.empty(im.size[0] * im.size[1] * 4, np.float32)
        im.pixels.foreach_get(a)
        a = a.reshape(-1, 4)[::7, :3]
        a = np.where(a <= 0.04045, a / 12.92, ((a + 0.055) / 1.055) ** 2.4)
        mean = float((a @ np.array([0.2126, 0.7152, 0.0722])).mean())
        grey = N.new('ShaderNodeRGBToBW')
        L.new(col, grey.inputs[0])
        k = N.new('ShaderNodeMath')
        k.operation = 'MULTIPLY_ADD'
        L.new(grey.outputs[0], k.inputs[0])
        k.inputs[1].default_value = keep / mean
        k.inputs[2].default_value = 1 - keep
        mul = N.new('ShaderNodeVectorMath')
        mul.operation = 'SCALE'
        mul.inputs[0].default_value = rgb(tint)[:3]
        L.new(k.outputs[0], mul.inputs['Scale'])
        col = mul.outputs[0]
    L.new(col, b.inputs['Base Color'])
    r = picture(m, scan(source, 'Roughness'), True, scale, turn=turn)
    mr = N.new('ShaderNodeMapRange')
    mr.inputs['To Min'].default_value, mr.inputs['To Max'].default_value = rough
    L.new(r.outputs['Color'], mr.inputs['Value'])
    L.new(mr.outputs['Result'], b.inputs['Roughness'])
    if bump:
        # Laid on from all sides a normal picture would need turning; its height does not.
        try:
            f, up = scan(source, 'Displacement'), False
        except FileNotFoundError:
            f, up = scan(source, 'Roughness'), True       # the pores of a wood are its rough places
        h = picture(m, f, True, scale, turn=turn)
        bp = N.new('ShaderNodeBump')
        bp.invert = up
        bp.inputs['Strength'].default_value = min(1.0, bump)
        bp.inputs['Distance'].default_value = 0.01 * bump
        L.new(h.outputs['Color'], bp.inputs['Height'])
        L.new(bp.outputs['Normal'], b.inputs['Normal'])
    return m


def worn(m, source='SurfaceImperfections008', scale=0.35, amount=0.12, part='Opacity'):
    """What hands and cloths leave on polish: the roughness wanders a little."""
    N, L = m.node_tree.nodes, m.node_tree.links
    b = N['Principled BSDF']
    t = picture(m, scan(source, part), True, scale)
    r = b.inputs['Roughness'].default_value
    mr = N.new('ShaderNodeMapRange')
    mr.inputs['To Min'].default_value, mr.inputs['To Max'].default_value = max(0.02, r - amount * 0.4), r + amount
    L.new(t.outputs['Color'], mr.inputs['Value'])
    L.new(mr.outputs['Result'], b.inputs['Roughness'])
    if b.inputs['Coat Weight'].default_value:
        c = b.inputs['Coat Roughness'].default_value
        mc = N.new('ShaderNodeMapRange')
        mc.inputs['To Min'].default_value, mc.inputs['To Max'].default_value = max(0.01, c - amount * 0.2), c + amount * 0.6
        L.new(t.outputs['Color'], mc.inputs['Value'])
        L.new(mc.outputs['Result'], b.inputs['Coat Roughness'])
    return m


def ripple(m, scale=40, strength=0.05, distance=0.002, detail=3):
    """Hand work: a surface that is not quite flat, seen only in what it mirrors."""
    N, L = m.node_tree.nodes, m.node_tree.links
    b = N['Principled BSDF']
    tc = N.get('where') or N.new('ShaderNodeTexCoord')
    tc.name = 'where'
    n = N.new('ShaderNodeTexNoise')
    n.inputs['Scale'].default_value, n.inputs['Detail'].default_value = scale, detail
    L.new(tc.outputs['Object'], n.inputs['Vector'])
    bp = N.new('ShaderNodeBump')
    bp.inputs['Strength'].default_value, bp.inputs['Distance'].default_value = strength, distance
    L.new(n.outputs['Fac'], bp.inputs['Height'])
    if b.inputs['Normal'].is_linked:
        L.new(b.inputs['Normal'].links[0].from_socket, bp.inputs['Normal'])
    L.new(bp.outputs['Normal'], b.inputs['Normal'])
    return m


walnut = lambda: scanned('walnut', 'Wood066', 0.23, '#4a2a17', (0.12, 0.62), 0.25, 0.9, coat=0.55, coat_rough=0.12)
rosewood = lambda: scanned('rosewood', 'Wood067', 0.26, '#2c140c', (0.3, 0.6), 0.2, 0.9, coat=0.45, coat_rough=0.24)
hide = lambda c='#12382a', n='hide': scanned(n, 'Leather033C', 0.42, c, (0.28, 0.75), 0.5, 0.75, coat=0.12, coat_rough=0.3)
brass = lambda: worn(ripple(stuff('brass', '#c99a4e', 0.2, 1.0), 14, 0.04), amount=0.14)
gold = lambda: worn(ripple(stuff('gold', '#e8b551', 0.15, 1.0), 22, 0.05), amount=0.12)
steel = lambda: worn(stuff('steel', '#8d8f92', 0.32, 1.0), amount=0.08)
china = lambda c='#f3ede1', n='china': worn(stuff(n, c, 0.1, coat=0.6, coat_rough=0.03, sss=0.18, sss_radius=(1, 0.86, 0.72), sss_scale=0.05), amount=0.05)
lacquer = lambda c='#6d120e', n='lacquer': worn(ripple(stuff(n, c, 0.22, coat=1.0, coat_rough=0.03), 6, 0.03), amount=0.05)
jade = lambda c='#1d5a43', n='jade': worn(stuff(n, c, 0.14, coat=0.8, coat_rough=0.03, sss=0.35, sss_radius=(0.35, 1.0, 0.6), sss_scale=0.06), amount=0.05)


# ------------------------------------------------------------ shapes

def link(ob, col=None):
    (col or bpy.context.scene.collection).objects.link(ob)
    return ob


def mesh(name, verts, faces, mats, smooth=True, uv=None, slot=None, angle=None):
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(v) for v in verts], [], [tuple(f) for f in faces])
    for m in (mats if isinstance(mats, (list, tuple)) else [mats]):
        me.materials.append(m)
    if smooth:
        me.polygons.foreach_set('use_smooth', np.ones(len(me.polygons), bool))
        if angle:
            me.set_sharp_from_angle(angle=math.radians(angle))
    if slot is not None:
        me.polygons.foreach_set('material_index', np.asarray(slot, np.int32))
    if uv is not None:
        lay = me.uv_layers.new(name='UV')
        ix = np.empty(len(me.loops), np.int32)
        me.loops.foreach_get('vertex_index', ix)
        lay.data.foreach_set('uv', np.asarray(uv, np.float32)[ix].ravel())
    me.update()
    return link(bpy.data.objects.new(name, me))


def lathe(name, prof, mat, seg=128, at=(0, 0, 0), hard=50, slots=None, uvv=None):
    """Turned work: `prof` is (radius, height) from one end to the other. `slots` gives each stretch its stuff; the
    unwrapping runs round it (u) and along the profile (v)."""
    prof = [(max(0.0, r), z) for r, z in prof]
    s = [0.0]
    for a, b in zip(prof, prof[1:]):
        s.append(s[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))
    V, UV, F, S = [], [], [], []
    for (r, z), t in zip(prof, s):
        for i in range(seg + 1):
            a = 2 * math.pi * i / seg
            V.append((r * math.cos(a), r * math.sin(a), z))
            UV.append((i / seg, (uvv(r, z) if uvv else t / s[-1])))
    n = seg + 1
    for k in range(len(prof) - 1):
        for i in range(seg):
            q = [k * n + i, k * n + i + 1, (k + 1) * n + i + 1, (k + 1) * n + i]
            if prof[k][0] == 0:
                q = [q[0], q[2], q[3]]
            elif prof[k + 1][0] == 0:
                q = q[:3]
            F.append(q)
            S.append(slots[k] if slots else 0)
    ob = mesh(name, V, F, mat, uv=UV, slot=S)
    # One seam only, and no crease in it.
    import bmesh
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(ob.data)
    bm.free()
    ob.data.set_sharp_from_angle(angle=math.radians(hard))
    ob.location = at
    return ob


def spline(pts, n):
    """A smooth line through `pts`, n steps to each stretch."""
    P = [Vector(p) for p in pts]
    out = []
    for k in range(len(P) - 1):
        a, b, c, d = P[max(k - 1, 0)], P[k], P[k + 1], P[min(k + 2, len(P) - 1)]
        for i in range(n):
            t = i / n
            out.append(0.5 * ((2 * b) + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return out + [P[-1]]


def turned(pts, n=6):
    """A turned profile drawn through a few points: (radius, height), or (radius, height, 1) where it has a corner. From
    one corner straight to the next it runs straight."""
    out, run = [], []
    for i, p in enumerate(pts):
        run.append((p[0], p[1], 0))
        if (len(p) > 2 and i) or i == len(pts) - 1:
            out += [(q.x, q.y) for q in (spline(run, n) if len(run) > 2 else [Vector(q) for q in run])][1 if out else 0:]
            run = [(p[0], p[1], 0)]
    return out


def tube(name, pts, r, mat, seg=16, closed=False, taper=None):
    """A bar along a line; `taper` gives its thickness at each point."""
    cu = bpy.data.curves.new(name, 'CURVE')
    cu.dimensions, cu.bevel_depth, cu.bevel_resolution, cu.use_fill_caps = '3D', r, max(1, seg // 4), True
    sp = cu.splines.new('POLY')
    sp.points.add(len(pts) - 1)
    for i, p in enumerate(pts):
        sp.points[i].co = (*p, 1)
        sp.points[i].radius = taper[i] if taper else 1
    sp.use_cyclic_u, sp.use_smooth = closed, True
    cu.materials.append(mat)
    return link(bpy.data.objects.new(name, cu))


def rounded(w, h, r, n=10, cx=0.0, cy=0.0):
    """The outline of a rectangle with round corners, anticlockwise. `r` may be one radius or four (++, -+, --, +-)."""
    r = (r,) * 4 if isinstance(r, (int, float)) else r
    out = []
    for (sx, sy, a0), q in zip(((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)), r):
        for i in range(n + 1):
            a = math.radians(a0 + 90 * i / n)
            out.append((cx + sx * (w / 2 - q) + q * math.cos(a), cy + sy * (h / 2 - q) + q * math.sin(a)))
    return out


def slab(name, outline, z0, z1, mat, edge=0.0, steps=5, edge0=None):
    """A sheet cut to `outline` from z0 to z1, its edges rolled over: `edge` above, `edge0` below."""
    e0 = edge if edge0 is None else edge0
    P = np.array(outline, float)
    nx = np.roll(P, -1, 0) - np.roll(P, 1, 0)
    nrm = np.stack([nx[:, 1], -nx[:, 0]], 1)
    nrm /= np.maximum(1e-9, np.linalg.norm(nrm, axis=1, keepdims=True))
    rows = []
    for i in range(steps + 1 if e0 else 1):
        a = math.pi / 2 * i / max(1, steps)
        rows.append((e0 * (1 - math.sin(a)), z0 + e0 * (1 - math.cos(a))) if e0 else (0.0, z0))
    for i in range(steps + 1 if edge else 1):
        a = math.pi / 2 * i / max(1, steps)
        rows.append((edge * (1 - math.cos(a)), z1 - edge * (1 - math.sin(a))) if edge else (0.0, z1))
    n = len(P)
    V, F = [], []
    for d, z in rows:
        V += [(p[0], p[1], z) for p in P - nrm * d]
    for k in range(len(rows) - 1):
        for i in range(n):
            j = (i + 1) % n
            F.append((k * n + i, k * n + j, (k + 1) * n + j, (k + 1) * n + i))
    F.append(tuple(range((len(rows) - 1) * n, len(rows) * n)))
    F.append(tuple(reversed(range(n))))
    ob = mesh(name, V, F, mat, angle=35)
    return ob


def box(name, size, at, mat, edge=0.01, steps=3):
    w, d, h = size
    ob = slab(name, rounded(w, d, min(edge, w / 2.01, d / 2.01), steps), 0, h, mat, min(edge, h / 2.01), steps)
    ob.location = at
    return ob


def sheet(name, w, h, mat, at=(0, 0, 0), turn=(0, 0, 0), r=0.0, n=8):
    """A flat piece facing up its own z, unwrapped 0 to 1."""
    if r:
        P = rounded(w, h, r, n)
        ob = mesh(name, [(x, y, 0) for x, y in P], [tuple(range(len(P)))], mat, False, [(x / w + 0.5, y / h + 0.5) for x, y in P])
    else:
        ob = mesh(name, [(-w / 2, -h / 2, 0), (w / 2, -h / 2, 0), (w / 2, h / 2, 0), (-w / 2, h / 2, 0)], [(0, 1, 2, 3)], mat, False, [(0, 0), (1, 0), (1, 1), (0, 1)])
    ob.location, ob.rotation_euler = at, turn
    return ob


def sweep(name, outline, prof, mat, z=0.0, closed=True):
    """A moulding round `outline`: `prof` is (how far out, height). Corners are mitred."""
    P = np.array(outline, float)
    n = len(P)
    a, b = P - np.roll(P, 1, 0), np.roll(P, -1, 0) - P
    if not closed:
        a[0], b[-1] = b[0], a[-1]
    a /= np.linalg.norm(a, axis=1, keepdims=True)
    b /= np.linalg.norm(b, axis=1, keepdims=True)
    na, nb = np.stack([a[:, 1], -a[:, 0]], 1), np.stack([b[:, 1], -b[:, 0]], 1)
    m = na + nb
    m /= np.maximum(1e-9, (m * na).sum(1, keepdims=True))
    V, F = [], []
    for d, h in prof:
        V += [(p[0], p[1], z + h) for p in P + m * d]
    for k in range(len(prof) - 1):
        for i in range(n if closed else n - 1):
            j = (i + 1) % n
            F.append((k * n + i, k * n + j, (k + 1) * n + j, (k + 1) * n + i))
    return mesh(name, V, F, mat, angle=32)


def group(name, obs, at=(0, 0, 0), turn=(0, 0, 0), scale=1.0):
    e = link(bpy.data.objects.new(name, None))
    for o in obs:
        if o.parent is None:
            o.parent = e
    e.location, e.rotation_euler, e.scale = at, turn, (scale,) * 3
    return e


def kids(e):
    out = []
    for o in e.children:
        out += [o, *kids(o)]
    return out


# ------------------------------------------------------------ light and lens

def aim(o, at, to, up='Y'):
    o.location = at
    o.rotation_euler = (Vector(to) - Vector(at)).to_track_quat('-Z', up).to_euler()
    return o


def area(name, at, to, size, power, color=(1, 0.93, 0.84), only=None, shape='RECTANGLE', seen=True):
    d = bpy.data.lights.new(name, 'AREA')
    d.energy, d.color, d.shape = power, color, shape
    d.size, d.size_y = size if isinstance(size, tuple) else (size, size)
    o = aim(link(bpy.data.objects.new(name, d)), at, to)
    o.visible_camera = False
    o.visible_glossy = seen
    if only:
        o.light_linking.receiver_collection = only
    return o


def spot(name, at, to, power, wide=40, soft=0.6, r=0.1, color=(1, 0.88, 0.7), only=None):
    d = bpy.data.lights.new(name, 'SPOT')
    d.energy, d.color, d.spot_size, d.spot_blend, d.shadow_soft_size = power, color, math.radians(wide), soft, r
    o = aim(link(bpy.data.objects.new(name, d)), at, to)
    if only:
        o.light_linking.receiver_collection = only
    return o


def camera(at, to, lens=50, fstop=None, focus=None, roll=0.0, sensor=36.0):
    c = bpy.data.cameras.new('cam')
    c.lens, c.sensor_width, c.clip_start, c.clip_end = lens, sensor, 0.02, 2000
    o = aim(link(bpy.data.objects.new('cam', c)), at, to)
    if roll:
        o.rotation_euler = (o.rotation_euler.to_matrix() @ Matrix.Rotation(roll, 3, 'Z')).to_euler()
    if fstop:
        c.dof.use_dof, c.dof.aperture_fstop = True, fstop
        c.dof.focus_distance = ((Vector(focus) if focus else Vector(to)) - Vector(at)).dot((Vector(to) - Vector(at)).normalized())
        c.dof.aperture_blades = 0
    bpy.context.scene.camera = o
    return o


def clear(ob, stuffs, lo, hi):
    """Takes away the part of a merged piece of the room that lies between two corners, of the stuffs named (or all)."""
    import bmesh
    me = ob.data
    ids = [i for i, m in enumerate(me.materials) if stuffs is None or m.name in stuffs]
    bm = bmesh.new()
    bm.from_mesh(me)
    gone = [f for f in bm.faces if f.material_index in ids and all(a <= c <= b for a, c, b in zip(lo, f.calc_center_median(), hi))]
    bmesh.ops.delete(bm, geom=gone, context='FACES')
    bm.to_mesh(me)
    bm.free()


def city(count=520, size=0.04, power=16):
    """The lit windows and the lamps along the bridge in the view beyond the bay, as bright as lights are, so that a lens
    draws each one as a round of light. In the room's own plan."""
    from PIL import Image, ImageFilter
    im = Image.open(os.path.join(TEX, 'club-view.webp')).convert('RGB')
    w, h = im.size
    a = np.asarray(im, np.float32) / 255
    soft = np.asarray(im.filter(ImageFilter.GaussianBlur(5)), np.float32) / 255
    d = (a - soft).max(-1)
    d[:int(h * 0.45)] = 0                                # not the stars, nor the moon
    d[int(h * 0.74):] = 0
    top = np.asarray(Image.fromarray(d).filter(ImageFilter.MaxFilter(3)))
    ys, xs = np.where((d >= top) & (d > 0.16))
    rnd = np.random.default_rng(4)
    order = np.argsort(-d[ys, xs] * rnd.uniform(0.3, 1, len(ys)))[:count]
    for side in (-1, 1):
        V, F, C = [], [], []
        for y, x in zip(ys[order], xs[order]):
            u, v = x / w, 1 - y / h
            p = (u - 0.5) * 54
            out = 33.0 - 6.0 * (p / 27) ** 2 - 0.3
            z = -9 + 27 * v
            s = size * rnd.uniform(0.7, 1.3)
            o = len(V)
            V += [(side * out, p - s, z - s), (side * out, p + s, z - s), (side * out, p + s, z + s), (side * out, p - s, z + s)]
            F.append((o, o + 1, o + 2, o + 3))
            c = np.array([(1, 0.62, 0.28), (1, 0.80, 0.52), (0.62, 0.80, 1), (1, 0.45, 0.22)][rnd.choice(4, p=[0.45, 0.30, 0.17, 0.08])])
            C += [(*(c * rnd.uniform(0.25, 1.6)), 1)] * 4
        m = bpy.data.materials.new('citylights')
        m.use_nodes = True
        N, L = m.node_tree.nodes, m.node_tree.links
        at, em = N.new('ShaderNodeAttribute'), N.new('ShaderNodeEmission')
        at.attribute_name = 'lamp'
        em.inputs[1].default_value = power
        L.new(at.outputs['Color'], em.inputs[0])
        L.new(em.outputs[0], N['Material Output'].inputs[0])
        m.cycles.emission_sampling = 'NONE'              # seen, but not asked to light the room
        ob = mesh('city', V, F, m, False)
        ob.data.attributes.new('lamp', 'FLOAT_COLOR', 'POINT').data.foreach_set('color', np.asarray(C, np.float32).ravel())


def club(scale=3.2, at=(0, 0, 0), turn=0.0, table=False, power=1.0, lights=False, without=()):
    """The Private Club round the things on the bench, `scale` times its own size. `at` is the spot on its floor plan,
    in its own units with y up as in the game, that comes to the bench's origin; `turn` swings the room round it.
    `lights` gives the city beyond the windows its own; `without` lists what to take out of the way (see clear)."""
    import lit_build as LB
    global _made
    _made.clear()
    sc, spec, ob, luv, info = LB.build('private-club', TEX)
    for name, *what in without:
        clear(bpy.data.objects[name], *what)
    if lights:
        city()
    root = link(bpy.data.objects.new('club', None))
    for o in list(bpy.data.objects):
        if o is root:
            continue
        o.parent = root
        if o.type == 'LIGHT':
            o.data.energy *= scale * scale * power
            if o.data.type in ('POINT', 'SPOT'):
                o.data.shadow_soft_size *= scale
    if not table:
        for o in list(bpy.data.objects):
            if o.name.startswith(('felt', 't_', 'wood', 'trim', 'brass', 'pendant')) or o.name in ('table',):
                o.hide_render = True
    p = LB.bl(at)
    R = Matrix.Rotation(turn, 4, 'Z')
    root.matrix_world = R @ Matrix.Scale(scale, 4) @ Matrix.Translation(-p)
    ROOM[:] = [o for o in bpy.data.objects if o is not root]
    return sc, spec, root


def bare():
    """An empty studio."""
    global _made
    import lit_build as LB
    _made.clear()
    ROOM.clear()
    return LB.reset()


def tiles(name='classic-ivory'):
    import carved_tile
    return carved_tile.CarvedSet(os.path.join(TILES, name))


STAND = lambda yaw=0.0, lean=0.0: Euler((math.pi / 2 - lean, 0, yaw))
