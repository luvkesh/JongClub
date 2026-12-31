"""What stands on the club's tables in the website's scenes. Each function returns the empties that carry its pieces."""
import math
import os
import random
import sys

import bpy
import bmesh
import numpy as np
from mathutils import Euler, Matrix, Vector
from PIL import Image, ImageDraw, ImageFilter, ImageFont

from bench import *   # noqa: F401,F403
from bench import MM, ROOT, _made

DRAWN = os.environ.get('DRAWN', '/tmp/s4/drawn')    # pictures drawn here for the pieces
os.makedirs(DRAWN, exist_ok=True)
sys.path.insert(0, os.path.join(ROOT, 'scripts', 'tiles'))
SANS = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'


def flat_uv(ob, x0, y0, w, h):
    """Unwraps a piece as it lies: its x and y over a picture `w` by `h` whose lower left corner is x0, y0."""
    me = ob.data
    uv = me.uv_layers.get('UV') or me.uv_layers.new(name='UV')
    co = np.empty(len(me.vertices) * 3, np.float32)
    me.vertices.foreach_get('co', co)
    co = co.reshape(-1, 3)
    ix = np.empty(len(me.loops), np.int32)
    me.loops.foreach_get('vertex_index', ix)
    uv.data.foreach_set('uv', ((co[ix, :2] - (x0, y0)) / (w, h)).astype(np.float32).ravel())


def inked(m, path, socket='Base Color', extend='EXTEND', coord='UV', grey=False):
    """Prints a picture on a stuff by its own unwrapping."""
    N, L = m.node_tree.nodes, m.node_tree.links
    t = N.new('ShaderNodeTexImage')
    t.image = bpy.data.images.load(path, check_existing=True)
    t.image.colorspace_settings.name = 'Non-Color' if grey else 'sRGB'
    t.extension, t.interpolation = extend, 'Cubic'
    tc = N.new('ShaderNodeTexCoord')
    L.new(tc.outputs[coord], t.inputs['Vector'])
    if socket:
        L.new(t.outputs['Color'], N['Principled BSDF'].inputs[socket])
    return t


# ------------------------------------------------------------ the laptop

KEYS = [
    (0.55, [('esc', 1.5)] + [(f'F{i}', 1) for i in range(1, 13)] + [('', 1)]),
    (1, [(c, 1) for c in '`1234567890-='] + [('delete', 1.5)]),
    (1, [('tab', 1.5)] + [(c, 1) for c in 'QWERTYUIOP[]'] + [('\\', 1)]),
    (1, [('caps', 1.75)] + [(c, 1) for c in "ASDFGHJKL;'"] + [('return', 1.75)]),
    (1, [('shift', 2.25)] + [(c, 1) for c in 'ZXCVBNM,./'] + [('shift', 2.25)]),
    (1, [('fn', 1), ('ctrl', 1), ('alt', 1), ('cmd', 1.25), (' ', 5), ('cmd', 1.25), ('alt', 1), ('<', 1), ('^v', 1), ('>', 1)]),
]


def keyboard(z, y0, pitch=19 * MM, gap=2.4 * MM):
    """The keys and what is printed on them. `z` is the height of the deck, `y0` the front edge of the space bar's row."""
    wide = 14.5 * pitch
    rows = sum(h for h, _ in KEYS) * pitch
    px = 9 / MM                      # nine pixels a millimetre
    im = Image.new('L', (int(wide * px), int(rows * px)), 0)
    d = ImageDraw.Draw(im)
    big, small = ImageFont.truetype(SANS, int(5.0 * 9)), ImageFont.truetype(SANS, int(2.7 * 9))
    cap = stuff('keycap', '#0d0e10', 0.42, coat=0.0)
    obs, y = [], y0 + rows
    for h, keys in KEYS:
        kh = h * pitch
        y -= kh
        x = -wide / 2
        for name, w in keys:
            kw = w * pitch
            bits = [(x, y, kw, kh, name)]
            if name == '^v':
                bits = [(x, y + kh / 2 - 0.35 * MM, kw, kh / 2 + 0.35 * MM, '^'), (x, y, kw, kh / 2 + 0.35 * MM, 'v')]
            for bx, by, bw, bh, label in bits:
                a, b = bw - gap, bh - gap
                k = slab('key', rounded(a, b, 1.5 * MM, 4), 0, 1.25 * MM, cap, 0.35 * MM, 3, 0)
                k.location = (bx + bw / 2, by + bh / 2, z - 0.35 * MM)
                obs.append(k)
                cx, cy = (bx + bw / 2 + wide / 2) * px, im.height - (by + bh / 2 - y0) * px
                f = big if len(label) == 1 and h == 1 and bh > kh * 0.8 else small
                if label.strip():
                    d.text((cx, cy), {'^': '▲', 'v': '▼', '<': '◀', '>': '▶'}.get(label, label), 235, f, 'mm')
            x += kw
    path = os.path.join(DRAWN, 'keys.png')
    im.save(path)
    # One picture runs over all the caps; the letters let the light under them through.
    t = inked(cap, path, None, grey=True)
    N, L = cap.node_tree.nodes, cap.node_tree.links
    b = N['Principled BSDF']
    mix = N.new('ShaderNodeMix')
    mix.data_type = 'RGBA'
    mix.inputs[6].default_value, mix.inputs[7].default_value = rgb('#0d0e10'), rgb('#cfd4d6')
    L.new(t.outputs['Color'], mix.inputs[0])
    L.new(mix.outputs[2], b.inputs['Base Color'])
    b.inputs['Emission Color'].default_value = rgb('#fff1d6')
    k = N.new('ShaderNodeMath')
    k.operation = 'MULTIPLY'
    k.inputs[1].default_value = 0.55
    L.new(t.outputs['Color'], k.inputs[0])
    L.new(k.outputs[0], b.inputs['Emission Strength'])
    bpy.context.view_layer.update()
    for o in obs:
        flat_uv(o, -wide / 2 - o.location.x, y0 - o.location.y, wide, rows)
    return obs, (wide, rows)


def hollow(name, outline, hole, z, mat):
    """A flat sheet with one window in it."""
    bm = bmesh.new()
    for loop in (outline, hole):
        vs = [bm.verts.new((x, y, z)) for x, y in loop]
        for a, b in zip(vs, vs[1:] + vs[:1]):
            bm.edges.new((a, b))
    bmesh.ops.triangle_fill(bm, use_beauty=True, use_dissolve=False, edges=bm.edges[:], normal=(0, 0, 1))
    me = bpy.data.meshes.new(name)
    bm.normal_update()
    for f in bm.faces:
        if f.normal.z < 0:
            f.normal_flip()
    bm.to_mesh(me)
    bm.free()
    me.materials.append(mat)
    return link(bpy.data.objects.new(name, me))


SCREEN = (301 * MM, 188.1 * MM)                 # 16 to 10


def laptop(opened=108, power=9.0, glow='#9fc4ae', metal='#46484a'):
    """A laptop in dark metal with its lid open. Its glass is an open window in the picture (a holdout): the film of
    the lesson runs behind it on the page. Returns the empty and the window's four corners, top left first, clockwise."""
    W, D, T, foot = 312 * MM, 221 * MM, 11 * MM, 1.4 * MM
    alu = worn(stuff('alu', metal, 0.36, 1.0), amount=0.07)
    dark = stuff('trim_black', '#08090a', 0.5)
    out = []
    # the deck: rolled edges, a window for the keys, the pad set into it
    kx, y0 = 14.5 * 19 * MM, -D / 2 + 100 * MM
    rows = sum(h for h, _ in KEYS) * 19 * MM
    e = 1.3 * MM
    body = slab('deck', rounded(W, D, 11 * MM, 12), foot, foot + T, alu, e, 5, 4.5 * MM)
    bm = bmesh.new()
    bm.from_mesh(body.data)
    top = max(bm.faces, key=lambda f: f.calc_center_median().z)
    bmesh.ops.delete(bm, geom=[top], context='FACES_ONLY')
    bm.to_mesh(body.data)
    bm.free()
    out.append(body)
    z = foot + T
    g = 1.2 * MM
    hole = rounded(kx + 2 * g - 2.4 * MM, rows + 2 * g - 2.4 * MM, 2.2 * MM, 5, 0, y0 + rows / 2)
    out.append(hollow('decktop', rounded(W - 2 * e, D - 2 * e, 11 * MM - e, 12), hole, z, alu))
    out.append(sweep('well', hole, [(0.0, 0.0), (0.0, -1.6 * MM)], dark, z))
    bed = stuff('keybed', '#050505', 0.6, emit='#ffe2b4', power=0.10)
    out.append(sheet('keybed', kx + 2 * g, rows + 2 * g, bed, (0, y0 + rows / 2, z - 1.5 * MM)))
    keys, _ = keyboard(z, y0)
    out += keys
    pad = stuff('pad', metal, 0.24, 1.0)
    pw, ph = 128 * MM, 80 * MM
    py = -D / 2 + 7.5 * MM + ph / 2
    out.append(slab('padline', rounded(pw + 0.7 * MM, ph + 0.7 * MM, 4.3 * MM, 6, 0, py), z - 0.2 * MM, z + 0.03 * MM, dark))
    out.append(slab('pad', rounded(pw, ph, 4 * MM, 6, 0, py), z - 0.2 * MM, z + 0.09 * MM, pad, 0.05 * MM, 2, 0))
    for sx in (-1, 1):
        for sy in (-1, 1):
            f = lathe('foot', [(0, 0), (6 * MM, 0), (6 * MM, foot), (0, foot)], dark, 24)
            f.location = (sx * (W / 2 - 22 * MM), sy * (D / 2 - 20 * MM), 0)
            out.append(f)
    # the lid turns about the hinge at the back
    hy, hz = D / 2 - 5.5 * MM, z + 0.6 * MM
    out.append(tube('hinge', [(-112 * MM, hy, hz - 0.4 * MM), (112 * MM, hy, hz - 0.4 * MM)], 3.4 * MM, dark, 20))
    H, sw, sh = 213 * MM, *SCREEN
    lean = math.radians(opened - 90)
    lid = link(bpy.data.objects.new('lid', None))
    lid.location, lid.rotation_euler = (0, hy, hz), (math.pi / 2 - lean, 0, 0)
    shell = slab('shell', rounded(W, H, (11 * MM, 11 * MM, 5 * MM, 5 * MM), 12, 0, H / 2), -4.6 * MM, 0, alu, 0.9 * MM, 4, 2.2 * MM)
    glass = stuff('bezel', '#020203', 0.06, coat=1.0, coat_rough=0.02, spec=0.6)
    ring_ = 1.6 * MM
    face = rounded(W - 2 * ring_, H - 2 * ring_, (9.6 * MM, 9.6 * MM, 3.6 * MM, 3.6 * MM), 12, 0, H / 2)
    cy = 15 * MM + sh / 2                            # a broader chin than brow
    win = rounded(sw, sh, 1.4 * MM, 6, 0, cy)
    front = hollow('bezel', face, win, 0.45 * MM, glass)
    side = sweep('bezelside', face, [(0.0, 0.0), (0.0, 0.45 * MM)], stuff('gasket', '#0a0a0b', 0.55))
    gap = stuff('screen_gap', '#000000', 0.9)
    deep = sweep('bezelwell', win, [(0.0, 0.45 * MM), (0.0, 0.1 * MM)], gap)
    m = bpy.data.materials.new('window')
    m.use_nodes = True
    N, L = m.node_tree.nodes, m.node_tree.links
    L.new(N.new('ShaderNodeHoldout').outputs[0], N['Material Output'].inputs[0])
    pane = sheet('window', sw + 0.6 * MM, sh + 0.6 * MM, m, (0, cy, 0.1 * MM))
    pane.visible_shadow = pane.visible_diffuse = pane.visible_glossy = False
    eye = lathe('eye', [(0, 0.47 * MM), (1.1 * MM, 0.47 * MM)], stuff('eye', '#0b1016', 0.04, coat=1.0), 20)
    eye.location = (0, H - ring_ - 4.4 * MM, 0)
    for o in (shell, front, side, deep, pane, eye):
        o.parent = lid
    out.append(lid)
    # what the screen gives off: the film's own green, on the keys and whatever stands before it
    if power:
        d = bpy.data.lights.new('screenlight', 'AREA')
        d.energy, d.color, d.shape, d.size, d.size_y = power, rgb(glow)[:3], 'RECTANGLE', sw * 0.95, sh * 0.95
        o = link(bpy.data.objects.new('screenlight', d))
        o.parent = lid
        o.location, o.rotation_euler = (0, cy, 2 * MM), (0, math.pi, 0)
        o.visible_camera = o.visible_glossy = False
    root = group('laptop', out)
    quad = [(-sw / 2, cy + sh / 2, 0.45 * MM), (sw / 2, cy + sh / 2, 0.45 * MM), (sw / 2, cy - sh / 2, 0.45 * MM), (-sw / 2, cy - sh / 2, 0.45 * MM)]
    return root, (lid, quad)


# ------------------------------------------------------------ porcelain and tea

def wrap_plum(path, w=4096, h=1024, base='#f1e7d4', turns=2, high=0.80):
    """The plum bough of the club's own tile, painted round a bowl, each time a little higher or lower."""
    import art as A
    from kit import Plate
    P = Plate()
    A.plum(P, False)
    m = P.masks()
    some = np.any(list(m.values()), 0)
    ys, xs = np.where(some.any(1))[0], np.where(some.any(0))[0]
    cut = (xs[0], ys[0], xs[-1] + 1, ys[-1] + 1)
    im = Image.new('RGB', (w, h), base)
    INK = {'ink': '#33211b', 'red': '#b41f2c', 'green': '#2f6b4c', 'blue': '#1f3f86'}
    k = h * high / (cut[3] - cut[1])
    bw, bh = int((cut[2] - cut[0]) * k), int((cut[3] - cut[1]) * k)
    for i in range(turns):
        for name, a in m.items():
            mk = Image.fromarray((a * 255).astype(np.uint8)).crop(cut).resize((bw, bh), Image.LANCZOS)
            x = int((i + 0.5) * w / turns - bw / 2)
            im.paste(Image.new('RGB', (bw, bh), INK.get(name, '#222222')), (x, int(h * (0.10 + 0.02 * (i % 2)))), mk)
    im.save(path)
    return path


def arc_(x0, y0, x1, y1, p, n):
    """The wall of a bowl from its foot (x0, y0) to its lip (x1, y1): it leaves the foot nearly level and rises to
    nearly upright, one bend all the way. `p` below 1 makes it fuller."""
    out = []
    for i in range(n + 1):
        a = math.pi / 2 * i / n
        out.append((x0 + (x1 - x0) * math.sin(a) ** (2 * p * 0.86), y0 + (y1 - y0) * (1 - math.cos(a)) ** (1 / (1.9 * p) * 0.98)))
    return out


def bowl(r=44 * MM, tea='#7c3208', saucer=True, look='plum', full=0.80):
    """A tea bowl of thin porcelain on its foot, gilt at the lip, with a saucer. Tea stands in it to `full` of its depth.
    Returns the empty and where the tea's surface is, for the steam."""
    k = r / 0.0464
    cream, line = china('#f1e7d4'), gold()
    side = china('#f1e7d4', f'china_{look}')
    if look == 'plum' and not side.get('drawn'):
        inked(side, wrap_plum(os.path.join(DRAWN, 'plum-wrap.png')), extend='REPEAT')
        side['drawn'] = 1
    # out from the middle of the foot, up the wall, over the lip and down inside
    foot = [(0.0, 0.0036), (0.0195, 0.0036), (0.0202, 0.0004), (0.0212, 0.0), (0.0236, 0.0), (0.0244, 0.0008), (0.0247, 0.0052)]
    wall_ = arc_(0.0247, 0.0052, 0.0462, 0.0468, 0.62, 28)[1:]
    lip = [(0.04635, 0.0482), (0.04625, 0.0490), (0.04585, 0.0494), (0.04535, 0.0491), (0.0451, 0.0484)]
    inner = arc_(0.0, 0.0072, 0.0451, 0.0484, 0.55, 34)[::-1][1:]
    prof = foot + wall_ + lip + inner
    n0, n1, n2 = len(foot) - 1, len(foot) - 1 + len(wall_), len(foot) + len(wall_) + len(lip) - 1
    slots = [0] * n0 + [1] * (n1 - n0) + [2] * (n2 - n1) + [0] * (len(prof) - 1 - n2)
    slots[n0] = 2
    z0, z1 = 0.0052 * k, 0.0468 * k
    cup = lathe('bowl', [(x * k, y * k) for x, y in prof], [cream, side, line], 192, slots=slots, uvv=lambda _, z: (z - z0) / (z1 - z0))
    # the tea: its edge climbs the wall a hair, and it is paler where it is shallow
    h = (0.0072 + (0.0484 - 0.0072) * full)
    ri = float(np.interp(h, [y for _, y in reversed(inner)], [x for x, _ in reversed(inner)]))
    liquor = stuff('tea', tea, 0.02, coat=1.0, coat_rough=0.0, spec=0.6)
    if not liquor.get('drawn'):
        N, L = liquor.node_tree.nodes, liquor.node_tree.links
        at = N.new('ShaderNodeAttribute')
        at.attribute_name = 'rim'
        ramp = N.new('ShaderNodeValToRGB')
        el = ramp.color_ramp.elements
        el[0].position, el[0].color = 0.0, rgb(tea)
        el[1].position, el[1].color = 1.0, rgb('#e09a45')
        mid = el.new(0.72)
        mid.color = rgb('#9c4712')
        L.new(at.outputs['Fac'], ramp.inputs[0])
        L.new(ramp.outputs[0], N['Principled BSDF'].inputs['Base Color'])
        liquor['drawn'] = 1
    ripple(liquor, 26, 0.015, 0.002, 1)
    rows = [0, 0.3, 0.6, 0.8, 0.9, 0.95, 0.975, 0.99, 1.0]
    surf = lathe('tea', [(ri * k * t * 1.004, (h + 0.0007 * max(0, (t - 0.93) / 0.07) ** 2) * k) for t in rows], liquor, 128)
    a = surf.data.attributes.new('rim', 'FLOAT', 'POINT')
    co = np.empty(len(surf.data.vertices) * 3, np.float32)
    surf.data.vertices.foreach_get('co', co)
    co = co.reshape(-1, 3)
    a.data.foreach_set('value', (np.hypot(co[:, 0], co[:, 1]) / (ri * k)).astype(np.float32))
    parts = [cup, surf]
    lift = 0.0
    if saucer:
        s = [(0.0, 0.0022), (0.030, 0.0022), (0.0315, 0.0), (0.0355, 0.0), (0.0370, 0.0022), (0.0520, 0.0058), (0.0700, 0.0118), (0.0738, 0.0138), (0.0746, 0.0146), (0.0742, 0.0153),
             (0.0730, 0.0152), (0.0690, 0.0137), (0.0510, 0.0080), (0.0360, 0.0056), (0.0300, 0.0052), (0.0275, 0.0060), (0.0260, 0.0050), (0.0, 0.0050)]
        sl = [0] * (len(s) - 1)
        for i in (7, 8, 9, 10):
            sl[i] = 1
        d = lathe('saucer', [(x * k, y * k) for x, y in s], [cream, line], 192, slots=sl)
        ring_ = lathe('saucerline', [(0.0660 * k, 0.01295 * k), (0.0652 * k, 0.01270 * k)], line, 192)
        lift = 0.0046 * k
        for o in parts:
            o.location.z += lift
        parts += [d, ring_]
    root = group('teabowl', parts)
    return root, (Vector((0, 0, lift + h * k)), ri * k)


# ------------------------------------------------------------ the plum branch

def petal_mesh(n=9, cup=0.32, frill=0.05, seed=0, notch=0.0):
    """One petal: base at the origin, tip along +y, one unit long, its hollow side up."""
    r = random.Random(seed)
    V, F = [], []
    ph, tw = r.uniform(0, 6.28), r.uniform(-0.12, 0.12)
    # A round petal on a narrow claw: rings of a disc drawn in toward the base.
    for j in range(n + 1):
        t = math.sin(math.pi / 2 * j / n)                       # closer together toward the tip, where it is round
        w = 0.535 * math.sqrt(max(0.0, 1 - ((t - 0.56) / 0.44) ** 2)) if t > 0.56 else 0.535 * (0.10 + 0.90 * math.sin(math.pi / 2 * t / 0.56) ** 1.25)
        for i in range(n + 1):
            s = 2 * i / n - 1
            x = s * w
            y = t - notch * max(0, 1 - abs(s) * 4) * t ** 6
            z = cup * (1.5 * x * x + 0.50 * t * t - 0.16 * t) + frill * math.sin(ph + s * 4.3 + 2 * t) * t * t * (0.35 + abs(s)) + tw * s * t * 0.3
            V.append((x, y, z))
    for j in range(n):
        for i in range(n):
            a = j * (n + 1) + i
            F.append((a, a + 1, a + n + 2, a + n + 1))
    return V, F


def bloom_stuff(name='petal', pale='#ffd0dc', deep='#f0548a', heart='#c21c52'):
    """Petals the light comes through: paler at the edge, deeper at the heart, veined a little."""
    if name in _made:
        return _made[name]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    N, L = m.node_tree.nodes, m.node_tree.links
    b = N['Principled BSDF']
    uv = N.new('ShaderNodeUVMap')
    sep = N.new('ShaderNodeSeparateXYZ')
    L.new(uv.outputs[0], sep.inputs[0])
    ramp = N.new('ShaderNodeValToRGB')
    e = ramp.color_ramp.elements
    e[0].position, e[0].color = 0.05, rgb(heart)
    e[1].position, e[1].color = 1.0, rgb(pale)
    q = e.new(0.38)
    q.color = rgb(deep)
    L.new(sep.outputs['Y'], ramp.inputs[0])
    vein = N.new('ShaderNodeTexWave')
    vein.bands_direction = 'X'
    vein.inputs['Scale'].default_value, vein.inputs['Distortion'].default_value = 3.2, 2.0
    vein.inputs['Detail'].default_value = 2
    L.new(uv.outputs[0], vein.inputs['Vector'])
    mul = N.new('ShaderNodeMix')
    mul.data_type, mul.blend_type = 'RGBA', 'MULTIPLY'
    mul.inputs[0].default_value = 0.10
    L.new(ramp.outputs[0], mul.inputs[6])
    L.new(vein.outputs['Color'], mul.inputs[7])
    info = N.new('ShaderNodeObjectInfo')
    hsv = N.new('ShaderNodeHueSaturation')
    mr = N.new('ShaderNodeMapRange')
    mr.inputs['To Min'].default_value, mr.inputs['To Max'].default_value = 0.82, 1.08
    L.new(info.outputs['Random'], mr.inputs['Value'])
    L.new(mr.outputs[0], hsv.inputs['Saturation'])
    L.new(mul.outputs[2], hsv.inputs['Color'])
    L.new(hsv.outputs[0], b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = 0.55
    b.inputs['Sheen Weight'].default_value = 0.25
    tr = N.new('ShaderNodeBsdfTranslucent')
    L.new(hsv.outputs[0], tr.inputs[0])
    mix = N.new('ShaderNodeMixShader')
    mix.inputs[0].default_value = 0.42
    L.new(b.outputs[0], mix.inputs[1])
    L.new(tr.outputs[0], mix.inputs[2])
    L.new(mix.outputs[0], N['Material Output'].inputs[0])
    _made[name] = m
    return m


def blossom(r, seed, stuffs, opened=1.0):
    """A plum blossom facing +z, `r` from heart to tip: two turns of petals, stamens with their dust, a green heart, and
    the russet cup behind."""
    petal, thread, dust, cup_ = stuffs
    rnd = random.Random(seed)
    V, F, UV, S = [], [], [], []

    def add(vs, fs, slot, uv=None):
        o = len(V)
        V.extend(vs)
        F.extend(tuple(i + o for i in f) for f in fs)
        UV.extend(uv or [(0, 0)] * len(vs))
        S.extend([slot] * len(fs))
    for ring_, (count, k, tilt) in enumerate(((5, 1.0, 0.16), (5, 0.70, 0.52))[:2 if rnd.random() < 0.12 else 1]):
        for i in range(count):
            pv, pf = petal_mesh(9, rnd.uniform(0.30, 0.52), rnd.uniform(0.02, 0.06), rnd.random() * 1e6)
            a = 2 * math.pi * (i + 0.5 * ring_) / count + rnd.uniform(-0.09, 0.09)
            M = Matrix.Rotation(a, 3, 'Z') @ Matrix.Rotation(tilt * (2.0 - opened) + rnd.uniform(-0.12, 0.12), 3, 'X')
            s = r * k * rnd.uniform(0.92, 1.04)
            vs = [M @ (Vector((x * 1.02, y + 0.05, z)) * s) + Vector((0, 0, 0.02 * r * ring_)) for x, y, z in pv]
            add(vs, pf, 0, [(x / 1.2 + 0.5, y) for x, y, z in pv])
    for i in range(24):
        a, out = 2 * math.pi * i / 24 + rnd.uniform(-0.1, 0.1), rnd.uniform(0.16, 0.44)
        top = Vector((math.cos(a) * out, math.sin(a) * out, rnd.uniform(0.34, 0.50))) * r
        base = Vector((math.cos(a) * 0.05, math.sin(a) * 0.05, 0.04)) * r
        u = (top - base).cross(Vector((0, 0, 1))).normalized() * 0.0075 * r
        v = (top - base).cross(u).normalized() * 0.0075 * r
        add([base + u, base + v, base - u - v, top + u, top + v, top - u - v], [(0, 1, 4, 3), (1, 2, 5, 4), (2, 0, 3, 5)], 1)
        q = 0.026 * r
        o = [Vector(p) * q + top for p in ((1, 0, 0), (0, 1, 0), (-1, 0, 0), (0, -1, 0), (0, 0, 1.3), (0, 0, -1))]
        add(o, [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4), (1, 0, 5), (2, 1, 5), (3, 2, 5), (0, 3, 5)], 2)
    for i in range(5):
        a = 2 * math.pi * (i + 0.5) / 5
        pv, pf = petal_mesh(4, 0.5, 0, i)
        M = Matrix.Rotation(a, 3, 'Z') @ Matrix.Rotation(0.25, 3, 'X')
        add([M @ (Vector((x, y, z)) * r * 0.36) - Vector((0, 0, 0.05 * r)) for x, y, z in pv], pf, 3)
    return mesh('blossom', V, F, list(stuffs), True, UV, S)


def bud(r, seed, stuffs):
    petal, _, _, cup_ = stuffs
    a = lathe('bud', [(0, -0.2 * r), (0.55 * r, 0.0), (0.92 * r, 0.42 * r), (0.96 * r, 0.8 * r), (0.72 * r, 1.25 * r), (0.32 * r, 1.55 * r), (0, 1.62 * r)], [petal, cup_], 20, slots=[1, 0, 0, 0, 0, 0],
              uvv=lambda _, z: 0.32 + 0.4 * z / (1.6 * r))
    c = lathe('budcup', [(0, -0.3 * r), (0.5 * r, -0.12 * r), (0.9 * r, 0.22 * r), (0.98 * r, 0.5 * r)], cup_, 20)
    c.parent = a
    return a


def branch(path, thick=0.075, seed=3, twigs=9, spread=1.0, size=0.155, density=1.0, look=(0, -1, 0.1), rise=0.45, white=False):
    """An old plum bough along `path`, with the straight young shoots plum trees throw, in flower. Flowers sit close on the
    wood, singly and in pairs, and turn a little toward `look`; `rise` is how much the shoots reach upward."""
    rnd = random.Random(seed)
    bark = scanned('bough', 'Bark006', 0.9, '#2c1a14', (0.5, 0.95), 1.2, 0.9)
    young = stuff('shoot', '#5a2a22', 0.5)
    petal = bloom_stuff('petal_white', '#fff8f4', '#ffe2e0', '#d9607c') if white else bloom_stuff()
    stuffs = (petal, stuff('stamen', '#ffe9dc', 0.5), stuff('pollen', '#e9b23a', 0.6), stuff('calyx', '#7a2030', 0.55, sss=0.1))
    main = spline(path, 9)
    n = len(main)
    # knuckles where shoots were lost
    main = [p + Vector((rnd.gauss(0, 1), rnd.gauss(0, 1), rnd.gauss(0, 1))) * thick * 0.16 for p in main]
    tp = [max(0.22, 1 - 0.80 * i / n) * (1 + 0.16 * math.sin(i * 1.7) * rnd.random()) for i in range(n)]
    obs = [tube('bough', main, thick, bark, 20, taper=tp)]
    lines = [(main, thick, tp, True)]
    for k in range(twigs):
        i = int(n * (0.10 + 0.86 * (k + rnd.random() * 0.6) / twigs))
        i = min(n - 2, i)
        t = (main[i + 1] - main[i]).normalized()
        side = t.cross(Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-1, 1)))).normalized()
        d = (t * rnd.uniform(0.45, 1.0) + side * rnd.uniform(0.35, 0.8) + Vector((0, 0, rise * rnd.uniform(-0.5, 1.5)))).normalized()
        ln = rnd.uniform(0.7, 1.7) * spread
        q, pts = main[i], [main[i]]
        bend = Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-0.2, 0.9))) * 0.22
        for s in range(1, 9):
            d = (d + bend / 8 + Vector((rnd.gauss(0, 0.05), rnd.gauss(0, 0.05), rnd.gauss(0, 0.05)))).normalized()
            q = q + d * ln / 8
            pts.append(q)
        th = thick * tp[i] * rnd.uniform(0.32, 0.5)
        tt = [1 - 0.7 * s / 8 for s in range(9)]
        obs.append(tube('shoot', spline(pts, 3), th, young, 12, taper=[float(np.interp(s, np.linspace(0, 1, 9), tt)) for s in np.linspace(0, 1, 25)]))
        lines.append((pts, th, tt, False))
    kinds = [blossom(size, 100 * seed + i, stuffs, rnd.uniform(0.75, 1.1)) for i in range(7)]
    buds = [bud(size * 0.30, i, stuffs) for i in range(3)]
    flowers = []

    def put(src, at, way, k):
        o = src.copy()
        link(o)
        for c in src.children:
            cc = c.copy()
            link(cc)
            cc.parent = o
            flowers.append(cc)
        o.location = at
        o.rotation_euler = (Vector(way).to_track_quat('Z', 'Y').to_matrix() @ Matrix.Rotation(rnd.uniform(0, 6.28), 3, 'Z')).to_euler()
        o.scale = (k,) * 3
        flowers.append(o)
    look = Vector(look).normalized()
    for pts, th, tt, old in lines:
        run = [0.0]
        for p0, p1 in zip(pts, pts[1:]):
            run.append(run[-1] + (p1 - p0).length)
        at_ = lambda d: next((i for i in range(1, len(run)) if run[i] >= d), len(run) - 1)
        d = size * rnd.uniform(0.9, 1.6) * (2.2 if old else 1.0)
        while d < run[-1] - size * 0.3:
            i = at_(d)
            f = (d - run[i - 1]) / max(1e-6, run[i] - run[i - 1])
            p, t = pts[i - 1].lerp(pts[i], f), (pts[i] - pts[i - 1]).normalized()
            late = d / run[-1]
            for side in range(2 if rnd.random() < 0.34 else 1):
                w = t.cross(Vector((rnd.gauss(0, 1), rnd.gauss(0, 1), rnd.gauss(0, 1)))).normalized()
                w = (w + look * rnd.uniform(0.35, 1.0)).normalized()
                w = (w - t * w.dot(t) * 0.8 + t * 0.15).normalized()
                r_ = th * tt[min(i, len(tt) - 1)]
                if rnd.random() < (0.12 if old else 0.10 + 0.5 * late ** 3):
                    put(rnd.choice(buds), p + w * (r_ + size * 0.05), w, rnd.uniform(0.7, 1.1))
                else:
                    put(rnd.choice(kinds), p + w * (r_ + size * 0.10), w, rnd.uniform(0.74, 1.06) * (1 - 0.18 * late))
            d += size * rnd.uniform(1.25, 2.5) * (2.6 if old else 1.0) / density
        if not old:
            put(rnd.choice(buds), pts[-1], (pts[-1] - pts[-2]), 0.8)
    for src in kinds + buds:
        for c in list(src.children):
            bpy.data.objects.remove(c)
        bpy.data.objects.remove(src)
    root = group('branch', obs + [f for f in flowers if f.parent is None])
    return root


def fallen(spots, seed=1, size=0.155):
    """Petals, and a whole flower where `spots` says so, dropped on the table: (x, y, z, kind) with kind 0 a petal, 1 a flower.
    None in the list leaves that one out."""
    rnd = random.Random(seed)
    stuffs = (bloom_stuff(), stuff('stamen', '#ffe9dc', 0.5), stuff('pollen', '#e9b23a', 0.6), stuff('calyx', '#7a2030', 0.55, sss=0.1))
    out = []
    for i, spot_ in enumerate(spots):
        if not spot_:                                       # one taken away, the others stay as they fell
            [rnd.random() for _ in range(3)]
            continue
        x, y, z, kind = spot_
        if kind:
            o = blossom(size, 900 + seed + i, stuffs, 1.0)
            o.location = (x, y, z + size * 0.16)
            o.rotation_euler = Euler((rnd.uniform(0.1, 0.35), rnd.uniform(-0.3, 0.3), rnd.uniform(0, 6.28)))
        else:
            V, F = petal_mesh(9, rnd.uniform(0.35, 0.6), rnd.uniform(0.03, 0.07), seed * 31 + i)
            o = mesh('petal', V, F, stuffs[0], True, [(a / 1.2 + 0.5, b) for a, b, _ in V])
            lo = min(v[2] for v in V)
            o.scale = (size * rnd.uniform(0.9, 1.1),) * 3
            o.location = (x, y, z - lo * size + 0.002)
            o.rotation_euler = Euler((rnd.uniform(-0.12, 0.12), rnd.uniform(-0.12, 0.12), rnd.uniform(0, 6.28)))
        out.append(o)
    return group('fallen', out)


def four(r, n=20, waist=0.80):
    """The club's quatrefoil: four round lobes."""
    pts = []
    for q in range(4):
        a0 = q * math.pi / 2
        c = Vector((math.cos(a0), math.sin(a0))) * r * 0.5
        for i in range(n + 1):
            a = a0 - math.pi * waist * 0.75 + 2 * math.pi * waist * 0.75 * i / n
            pts.append((c.x + math.cos(a) * r * 0.5, c.y + math.sin(a) * r * 0.5))
    return pts


def book(w=152 * MM, h=216 * MM, t=24 * MM, cloth='#0f3d2a', name='book'):
    """A cloth-bound book lying on its back cover, gilt on its edges and blocked in gold: the rules of the house."""
    skin = stuffed(cloth, name)
    leaf = gold()
    b, over = 2.6 * MM, 3.2 * MM
    out = [slab('back', rounded(w, h, 1.2 * MM, 3), 0, b, skin, 0.7 * MM, 3, 0.7 * MM),
           slab('front', rounded(w, h, 1.2 * MM, 3), t - b, t, skin, 0.7 * MM, 3, 0.7 * MM)]
    # the leaves, hollowed a little at the fore edge, their edges gilt
    n = 12
    V, F = [], []
    x0, x1, y0, y1 = -w / 2 + 1.5 * MM, w / 2 - over, -h / 2 + over, h / 2 - over
    for i in range(n + 1):
        z = b + (t - 2 * b) * i / n
        dip = 3.0 * MM * math.sin(math.pi * i / n)
        for x, y in ((x0, y0), (x1 - dip, y0), (x1 - dip, y1), (x0, y1)):
            V.append((x, y, z))
    for i in range(n):
        for j in range(3):
            a = i * 4 + j
            F.append((a, a + 1, a + 5, a + 4))
    out.append(mesh('leaves', V, F, gilt_edge(), True, angle=40))
    # the rounded spine
    prof, m = [], 14
    for i in range(m + 1):
        a = -math.pi / 2 + math.pi * i / m
        prof.append((-w / 2 + 2 * MM - math.cos(a) * 7 * MM, t / 2 + math.sin(a) * t / 2))
    V, F = [], []
    for y in (-h / 2, h / 2):
        V += [(x, y, z) for x, z in prof]
    for i in range(m):
        F.append((i + m + 1, i + m + 2, i + 1, i))
    out.append(mesh('spine', V, F, skin, True))
    # gold on the front board
    z = t + 0.12 * MM
    for a, wide in ((7 * MM, 1.1 * MM), (10 * MM, 0.45 * MM)):
        o = rounded(w - 2 * a, h - 2 * a, 3 * MM, 5)
        out.append(sweep('blocking', o, [(0.0, 0.0), (-wide, 0.0)], leaf, z))
    for r, wide in ((25 * MM, 1.0 * MM), (20 * MM, 0.5 * MM), (8 * MM, 0.8 * MM)):
        out.append(sweep('medallion', four(r), [(0.0, 0.0), (-wide, 0.0)], leaf, z))
    for y in (-h / 2 + 36 * MM, h / 2 - 36 * MM):
        out.append(sheet('rule', 60 * MM, 0.7 * MM, leaf, (0, y, z)))
    return group(name, out)


def stuffed(cloth, name):
    """Book cloth: a fine weave."""
    m = scanned(f'cloth_{name}', 'Fabric030', 0.10, cloth, (0.55, 0.95), 0.7, 0.8)
    return m


def gilt_edge():
    """The edges of many leaves, gilt: gold with the leaves' fine lines in it."""
    m = stuff('gilt_edge', '#d9a441', 0.34, 1.0)
    if m.get('drawn'):
        return m
    N, L = m.node_tree.nodes, m.node_tree.links
    tc, mp, no, bu = N.new('ShaderNodeTexCoord'), N.new('ShaderNodeMapping'), N.new('ShaderNodeTexNoise'), N.new('ShaderNodeBump')
    mp.inputs['Scale'].default_value = (2, 2, 420)
    no.inputs['Scale'].default_value, no.inputs['Detail'].default_value = 1.0, 2
    bu.inputs['Strength'].default_value, bu.inputs['Distance'].default_value = 0.35, 0.002
    L.new(tc.outputs['Object'], mp.inputs[0])
    L.new(mp.outputs[0], no.inputs['Vector'])
    L.new(no.outputs[0], bu.inputs['Height'])
    L.new(bu.outputs[0], N['Principled BSDF'].inputs['Normal'])
    m['drawn'] = 1
    return m


# ------------------------------------------------------------ the tablet, and what it stands on

TABLET = (264 * MM, 264 * MM * 820 / 1180)       # 1180 to 820, the shape the game takes on a tablet


def shine(sw, sh, face, power):
    """What a lit screen throws on polished things near it: the film's own picture, seen only in what mirrors it."""
    m = bpy.data.materials.new('shine')
    m.use_nodes = True
    N, L = m.node_tree.nodes, m.node_tree.links
    em, t = N.new('ShaderNodeEmission'), N.new('ShaderNodeTexImage')
    t.image = bpy.data.images.load(face)
    em.inputs[1].default_value = power
    L.new(t.outputs[0], em.inputs[0])
    L.new(em.outputs[0], N['Material Output'].inputs[0])
    m.cycles.emission_sampling = 'NONE'
    o = mesh('shine', [(-sw / 2, -sh / 2, 0), (sw / 2, -sh / 2, 0), (sw / 2, sh / 2, 0), (-sw / 2, sh / 2, 0)], [(0, 1, 2, 3)], m, False, [(0, 0), (1, 0), (1, 1), (0, 1)])
    o.visible_camera = o.visible_diffuse = o.visible_shadow = False
    return o


def tablet(lean=14, power=7.0, glow='#a9c2a2', metal='#c9a15c', film=None):
    """A tablet in a champagne gold case, held in a walnut ledge with a brass back stay. Its glass is an open window, as
    the laptop's is. Returns the empty and the window's four corners."""
    sw, sh = TABLET
    rim, r = 8.4 * MM, 19 * MM
    W, H, T = sw + 2 * rim, sh + 2 * rim, 6.4 * MM
    alu = worn(stuff('case_gold', metal, 0.24, 1.0), amount=0.08)
    glass = stuff('bezel', '#020203', 0.06, coat=1.0, coat_rough=0.02, spec=0.6)
    lid = link(bpy.data.objects.new('slate', None))
    parts = [slab('case', rounded(W, H, r, 16, 0, H / 2), -T, 0, alu, 1.5 * MM, 6, 2.4 * MM)]
    e = 1.5 * MM
    face = rounded(W - 2 * e, H - 2 * e, r - e, 16, 0, H / 2)
    win = rounded(sw, sh, 6.5 * MM, 12, 0, H / 2)
    parts.append(hollow('bezel', face, win, 0.35 * MM, glass))
    parts.append(sweep('bezelside', face, [(0.0, 0.0), (0.0, 0.35 * MM)], stuff('gasket', '#0a0a0b', 0.55)))
    parts.append(sweep('bezelwell', win, [(0.0, 0.35 * MM), (0.0, 0.05 * MM)], stuff('screen_gap', '#000000', 0.9)))
    m = bpy.data.materials.new('window')
    m.use_nodes = True
    N, L = m.node_tree.nodes, m.node_tree.links
    L.new(N.new('ShaderNodeHoldout').outputs[0], N['Material Output'].inputs[0])
    pane = sheet('window', sw + 0.6 * MM, sh + 0.6 * MM, m, (0, H / 2, 0.05 * MM))
    pane.visible_shadow = pane.visible_diffuse = pane.visible_glossy = False
    parts.append(pane)
    eye = lathe('eye', [(0, 0.37 * MM), (1.2 * MM, 0.37 * MM)], stuff('eye', '#0b1016', 0.04, coat=1.0), 20)
    eye.location = (0, H - rim / 2, 0)
    parts.append(eye)
    for x in (-62 * MM, -44 * MM):                    # the volume keys on its upper edge
        parts.append(slab('key_v', rounded(12 * MM, 1.8 * MM, 0.9 * MM, 6), 0, 0.5 * MM, alu, 0.15 * MM, 2, 0))
        parts[-1].location, parts[-1].rotation_euler = (x, H, -T / 2), (-math.pi / 2, 0, 0)
    for o in parts:
        o.parent = lid
    if power:
        d = bpy.data.lights.new('screenlight', 'AREA')
        d.energy, d.color, d.shape, d.size, d.size_y = power, rgb(glow)[:3], 'RECTANGLE', sw * 0.95, sh * 0.95
        o = link(bpy.data.objects.new('screenlight', d))
        o.parent = lid
        o.location, o.rotation_euler = (0, H / 2, 2 * MM), (0, math.pi, 0)
        o.visible_camera = o.visible_glossy = False
    if film:
        o = shine(sw, sh, film, 1.0)
        o.parent, o.location = lid, (0, H / 2, 0.2 * MM)
    # the ledge: walnut with a brass line let in, on brass feet. Its lip holds the case by the rim and stays below the glass,
    # so nothing covers the foot of the screen.
    a = math.radians(lean)
    lid.location, lid.rotation_euler = (0, 0, 17 * MM), (math.pi / 2 - a, 0, 0)
    wood, metal_ = walnut(), brass()
    d_, h_ = 46 * MM, 14 * MM
    LW = W * 0.72
    base = box('ledge', (LW, d_, h_), (0, 6 * MM, 5 * MM + h_ / 2), wood, 2.2 * MM, 4)
    line = box('ledgeline', (LW - 9 * MM, 0.5 * MM, 2.2 * MM), (0, 6 * MM - d_ / 2, 5 * MM + h_ * 0.55), metal_, 0.1 * MM, 1)
    lip = box('ledgelip', (LW * 0.94, 3.2 * MM, 5 * MM), (0, -8.5 * MM, 5 * MM + h_ + 2.2 * MM), metal_, 0.8 * MM, 3)
    feet = [lathe('ledgefoot', turned([(0, 0), (7 * MM, 0), (8.4 * MM, 2 * MM), (7 * MM, 4.6 * MM), (5 * MM, 5.4 * MM), (0, 5.4 * MM)], 5), metal_, 40) for _ in range(4)]
    for f, (x, y) in zip(feet, ((-1, -1), (1, -1), (-1, 1), (1, 1))):
        f.location = (x * (LW / 2 - 13 * MM), 6 * MM + y * (d_ / 2 - 11 * MM), 0)
    top = Vector((0, 0, 17 * MM)) + Matrix.Rotation(math.pi / 2 - a, 3, 'X') @ Vector((0, H * 0.62, -T))
    stay = tube('stay', [top, (0, top.y + 70 * MM, 2.6 * MM)], 2.6 * MM, metal_, 14)
    root = group('tablet', [lid, base, line, lip, stay, *feet])
    z = 0.35 * MM
    quad = [(-sw / 2, H / 2 + sh / 2, z), (sw / 2, H / 2 + sh / 2, z), (sw / 2, H / 2 - sh / 2, z), (-sw / 2, H / 2 - sh / 2, z)]
    return root, (lid, quad)


def trophy(h=0.168):
    """The Season Finals cup: gold, two scrolled handles, on a stepped foot of green marble with a brass plate."""
    g, stone = gold(), verde()
    k = h / 0.168
    foot = lathe('plinth', turned([(0, 0, 1), (0.041, 0, 1), (0.041, 0.012, 1), (0.0385, 0.0145), (0.0335, 0.016, 1), (0.0335, 0.033, 1), (0.0315, 0.0352, 1), (0, 0.0352, 1)], 5), stone, 96)
    ring_ = lathe('plinthring', turned([(0.0336, 0.0225, 1), (0.0347, 0.0232), (0.0347, 0.0263), (0.0336, 0.027, 1)], 4), g, 96)
    prof = turned([(0, 0.0352, 1), (0.0225, 0.0352, 1), (0.0235, 0.0372), (0.0222, 0.0396), (0.0150, 0.0425), (0.0085, 0.0480), (0.0060, 0.0555), (0.0062, 0.0610), (0.0105, 0.0640, 1), (0.0120, 0.0665), (0.0105, 0.0690, 1),
                   (0.0070, 0.0712), (0.0098, 0.0745), (0.0190, 0.0800), (0.0285, 0.0905), (0.0335, 0.1040), (0.0352, 0.1200), (0.0362, 0.1370), (0.0398, 0.1500), (0.0412, 0.1530), (0.0408, 0.1547), (0.0392, 0.1540),
                   (0.0348, 0.1370), (0.0336, 0.1200), (0.0315, 0.1045), (0.0262, 0.0920), (0.0150, 0.0840), (0, 0.0820)], 7)
    cup = lathe('cup', prof, g, 160)
    band = [lathe('cupband', turned([(a, z0, 1), (a + 0.0012, z0 + 0.0008), (a + 0.0012, z0 + 0.0022), (a, z0 + 0.003, 1)], 4), g, 128) for a, z0 in ((0.0350, 0.1185), (0.0355, 0.1255))]
    out = [foot, ring_, cup, *band]
    for sx in (-1, 1):
        p = [(0.0345, 0.137), (0.047, 0.1445), (0.0590, 0.1400), (0.0625, 0.1265), (0.0565, 0.1120), (0.0445, 0.1010), (0.0335, 0.0955), (0.0290, 0.0925)]
        out.append(tube('handle', spline([(sx * x, 0, z) for x, z in p], 9), 0.0026, g, 16, taper=[0.9 + 0.35 * math.sin(math.pi * i / 63) for i in range(64)]))
        q = [(0.0345, 0.137), (0.0365, 0.1480), (0.0440, 0.1530), (0.0495, 0.1490), (0.0475, 0.1440)]
        out.append(tube('curl', spline([(sx * x, 0, z) for x, z in q], 8), 0.0016, g, 12))
        out.append(lathe('bead', turned([(0, -0.0032, 1), (0.0032, 0), (0, 0.0032, 1)], 6), g, 20, (sx * 0.0290, 0, 0.0925)))
    # laurel round the bowl
    lv, lf = [], []
    for sx in (-1, 1):
        for i in range(9):
            a = -math.pi / 2 + sx * (0.12 + i * 0.135)
            z = 0.0975 + 0.0165 * (i / 8) ** 0.8
            rr = float(np.interp(z, [0.0905, 0.1040, 0.1200], [0.0285, 0.0335, 0.0352])) + 0.0006
            for up in (1, -1):
                c = Vector((math.cos(a) * rr, math.sin(a) * rr, z))
                t = Vector((-math.sin(a) * sx, math.cos(a) * sx, 0.35 + up * 0.75)).normalized()
                n = Vector((math.cos(a), math.sin(a), 0.1)).normalized()
                s = t.cross(n).normalized()
                o = len(lv)
                L_ = 0.0072 * (1 - 0.03 * i)
                for u, w_, hh in ((0, 0, 0.0002), (0.35, 0.0016, 0.0003), (0.35, -0.0016, 0.0003), (0.5, 0, 0.0014), (0.72, 0.0012, 0.0003), (0.72, -0.0012, 0.0003), (1.0, 0, 0.0002)):
                    lv.append(c + t * u * L_ + s * w_ + n * hh)
                lf += [(o, o + 1, o + 3), (o, o + 3, o + 2), (o + 1, o + 4, o + 3), (o + 2, o + 3, o + 5), (o + 3, o + 4, o + 6), (o + 3, o + 6, o + 5)]
    leaves = mesh('laurel', lv, lf, g, True)
    out.append(leaves)
    # everything above is in metres
    e = group('trophy', out)
    e.scale = (1000 * MM * k,) * 3
    root = link(bpy.data.objects.new('trophy_at', None))
    e.parent = root
    return root


def verde(name='verde', scale=0.55, color='#1a5a41', polish=(0.10, 0.26), coat=0.35):
    """The green marble of the club's mantel, polished."""
    return scanned(name, 'Marble016', scale, color, polish, 0.0, 1.0, coat=coat, coat_rough=0.06)


# ------------------------------------------------------------ tea, gold and dice

def art_mask(path, draw, w, h, spots, line=None):
    """A drawing of the club's tiles as one white mask on black, set down at each of `spots`: (x, y, height, mirrored),
    in parts of the picture. `line` lists bands drawn right across: (y, thickness)."""
    from kit import Plate
    from PIL import ImageDraw, ImageOps
    P = Plate()
    draw(P)
    a = np.any(list(P.masks().values()), 0)
    ys, xs = np.where(a.any(1))[0], np.where(a.any(0))[0]
    a = Image.fromarray((a[ys[0]:ys[-1] + 1, xs[0]:xs[-1] + 1] * 255).astype(np.uint8))
    im = Image.new('L', (w, h), 0)
    for x, y, k, flip in spots:
        bh = int(h * k)
        q = a.resize((max(1, int(a.width * bh / a.height)), bh), Image.LANCZOS)
        if flip:
            q = ImageOps.mirror(q)
        im.paste(255, (int(x * w - q.width / 2), int(y * h - bh / 2)), q)
    d = ImageDraw.Draw(im)
    for y, t in line or ():
        d.rectangle([0, int((y - t / 2) * h), w, int((y + t / 2) * h)], fill=255)
    im.save(path)
    return path


def gilded(m, mask, leaf='#e2a945', extend='REPEAT', rough=0.26):
    """Gold leaf laid on a stuff where the mask is white, a hair proud of it."""
    N, L = m.node_tree.nodes, m.node_tree.links
    b = N['Principled BSDF']
    t, uv = N.new('ShaderNodeTexImage'), N.new('ShaderNodeUVMap')
    t.image, t.extension = bpy.data.images.load(mask), extend
    t.image.colorspace_settings.name = 'Non-Color'
    L.new(uv.outputs[0], t.inputs[0])

    def blend(socket, to, colour=False):
        i = b.inputs[socket]
        mx = N.new('ShaderNodeMix')
        mx.data_type = 'RGBA' if colour else 'FLOAT'
        A, B, out = (6, 7, 2) if colour else (2, 3, 0)
        if i.is_linked:
            L.new(i.links[0].from_socket, mx.inputs[A])
        else:
            mx.inputs[A].default_value = i.default_value
        mx.inputs[B].default_value = to
        L.new(t.outputs['Color'], mx.inputs[0])
        L.new(mx.outputs[out], i)
    blend('Base Color', rgb(leaf), True)
    blend('Metallic', 1.0)
    blend('Roughness', rough)
    blend('Coat Weight', 0.25)
    bp = N.new('ShaderNodeBump')
    bp.inputs['Strength'].default_value, bp.inputs['Distance'].default_value = 0.35, 0.004
    L.new(t.outputs['Color'], bp.inputs['Height'])
    if b.inputs['Normal'].is_linked:
        L.new(b.inputs['Normal'].links[0].from_socket, bp.inputs['Normal'])
    L.new(bp.outputs[0], b.inputs['Normal'])
    return m


def tray(w=430 * MM, d=300 * MM, h=30 * MM, coat='#140807'):
    """A black lacquer tray, its floor painted with a plum bough in gold, its rim gilt, on four small feet."""
    import art as A
    r, t = 26 * MM, 9 * MM
    lac = lacquer(coat, 'lac_tray')
    floor = lacquer(coat, 'lac_floor')
    if not floor.get('drawn'):
        gilded(floor, art_mask(os.path.join(DRAWN, 'tray-floor.png'), lambda P: A.plum(P, False), 2048, 1428, [(0.155, 0.70, 0.46, False)]), extend='EXTEND')
        floor['drawn'] = 1
    leaf = gold()
    o = rounded(w - 2 * t, d - 2 * t, r - t, 10)
    base = slab('trayfloor', o, 5 * MM, 9 * MM, floor, 0.4 * MM, 1, 0)
    flat_uv(base, -w / 2 + t, -d / 2 + t, w - 2 * t, d - 2 * t)
    prof = [(0.0, 9 * MM), (0.6 * MM, 12 * MM), (2.6 * MM, h - 5 * MM), (3.4 * MM, h - 1.4 * MM), (4.4 * MM, h - 0.2 * MM), (6.2 * MM, h - 0.2 * MM), (7.4 * MM, h - 1.6 * MM), (8.6 * MM, h - 7 * MM), (6.6 * MM, 12 * MM), (4.4 * MM, 6 * MM), (1.0 * MM, 4.4 * MM), (0, 4.4 * MM)]
    wall = sweep('traywall', o, prof[:4] + [], lac)
    out = [base, wall, sweep('trayout', o, prof[6:], lac), sweep('trayrim', o, prof[3:7], leaf)]
    out.append(sweep('trayline', rounded(w - 2 * t - 16 * MM, d - 2 * t - 16 * MM, r - t - 6 * MM, 8), [(0, 0), (-0.9 * MM, 0)], leaf, 9.08 * MM))
    for x in (-1, 1):
        for y in (-1, 1):
            f = lathe('trayfoot', [(0, 0), (9 * MM, 0), (10 * MM, 1.6 * MM), (8 * MM, 4.6 * MM), (0, 4.6 * MM)], leaf, 32)
            f.location = (x * (w / 2 - 40 * MM), y * (d / 2 - 40 * MM), 0)
            out.append(f)
    return group('tray', out), 9 * MM


def teapot(glaze='#164836', k=1.0):
    """The game's own pot, turned finely: a round, squat body in jade glaze, gilt at the foot, the shoulder and the lid."""
    j, g = jade(glaze, 'pot_glaze'), gold()
    s = 0.62 * k                                             # the game's units, brought to this table's size
    body = turned([(0, 0, 1), (0.070, 0, 1), (0.074, 0.006), (0.086, 0.0085), (0.118, 0.026), (0.139, 0.060), (0.1375, 0.092), (0.118, 0.120), (0.088, 0.1355), (0.0715, 0.1405, 1), (0.0715, 0.144, 1), (0.066, 0.1445, 1), (0.066, 0.134, 1), (0, 0.134, 1)], 8)
    lid = turned([(0.0, 0.139, 1), (0.0655, 0.139, 1), (0.0690, 0.1445), (0.0700, 0.1475), (0.0665, 0.1515), (0.0480, 0.1600), (0.0240, 0.1665), (0.0100, 0.1690, 1), (0.0068, 0.1725), (0.0072, 0.1755), (0.0140, 0.1810), (0.0165, 0.1880), (0.0135, 0.1950), (0.0060, 0.1985), (0, 0.1990, 1)], 8)
    out = [lathe('pot', body, j, 160), lathe('lid', lid, j, 128)]
    for prof in ([(0.0695, 0.0002, 1), (0.0752, 0.0008), (0.0762, 0.0040), (0.0752, 0.0072), (0.0830, 0.0084, 1)], [(0.1015, 0.1300, 1), (0.1034, 0.1306), (0.0990, 0.1332), (0.0967, 0.1325, 1)],
                 [(0.0685, 0.1462, 1), (0.0709, 0.1468), (0.0704, 0.1492), (0.0676, 0.1509, 1)]):
        out.append(lathe('potgilt', turned(prof, 5), g, 128))
    knob = lathe('knobgilt', turned([(0.0100, 0.1686, 1), (0.0080, 0.1705), (0.0072, 0.1738), (0.0076, 0.1760, 1)], 4), g, 48)
    out.append(knob)
    n = 30
    sp = spline([(0.108, 0, 0.046), (0.150, 0, 0.052), (0.182, 0, 0.078), (0.203, 0, 0.116), (0.226, 0, 0.142)], 10)
    out.append(tube('spout', sp, 0.0165, j, 28, taper=[float(np.interp(i / (len(sp) - 1), [0, 0.25, 0.6, 0.92, 1], [1.95, 1.35, 0.92, 0.72, 0.80])) for i in range(len(sp))]))
    out.append(lathe('spoutgilt', [(0.0100, -0.002), (0.0134, -0.002), (0.0140, 0.0), (0.0132, 0.0018), (0.0104, 0.0018), (0.0098, 0.0)], g, 40))
    out[-1].location = sp[-1]
    out[-1].rotation_euler = (sp[-1] - sp[-2]).to_track_quat('Z', 'Y').to_euler()
    ear = spline([(-0.113, 0, 0.124), (-0.150, 0, 0.143), (-0.190, 0, 0.130), (-0.208, 0, 0.094), (-0.194, 0, 0.055), (-0.160, 0, 0.035), (-0.125, 0, 0.036)], 9)
    out.append(tube('ear', ear, 0.0105, j, 24, taper=[1.15 - 0.35 * math.sin(math.pi * i / (len(ear) - 1)) for i in range(len(ear))]))
    e = group('pot_', out)
    e.scale = (s * 7.6,) * 3
    root = link(bpy.data.objects.new('teapot', None))
    e.parent = root
    tip = Vector(sp[-1]) * e.scale.x
    return root, tip


def jar(coat='#8a1410', k=1.0):
    """A tea jar in red lacquer with chrysanthemums in gold leaf and gilt mounts."""
    import art as A
    m = lacquer(coat, 'lac_jar')
    if not m.get('drawn'):
        spots = [((i + 0.5) / 4, 0.47, 0.62, i % 2 == 1) for i in range(4)]
        gilded(m, art_mask(os.path.join(DRAWN, 'jar-wrap.png'), lambda P: A.chrysanthemum(P, False), 4096, 1100, spots, [(0.055, 0.022), (0.945, 0.022), (0.10, 0.008), (0.90, 0.008)]))
        m['drawn'] = 1
    g, lid_ = gold(), lacquer(coat, 'lac_lid')
    z0, z1 = 0.006, 0.072
    out = [lathe('jar', turned([(0.026, 0.006, 1), (0.0355, 0.0135), (0.0425, 0.0290), (0.0440, 0.0445), (0.0405, 0.0600), (0.0310, 0.0715), (0.0285, 0.0735, 1)], 9), m, 160, uvv=lambda r, z: (z - z0) / (z1 - z0))]
    out.append(lathe('jarfoot', turned([(0, 0, 1), (0.0255, 0, 1), (0.0275, 0.0012), (0.0282, 0.0036), (0.0268, 0.0062), (0.0258, 0.0068, 1)], 5), g, 96))
    out.append(lathe('jarneck', turned([(0.0282, 0.0730, 1), (0.0302, 0.0740), (0.0308, 0.0760), (0.0300, 0.0778), (0.0280, 0.0785, 1)], 5), g, 96))
    out.append(lathe('jarlid', turned([(0.0296, 0.0784, 1), (0.0306, 0.0800), (0.0290, 0.0830), (0.0205, 0.0885), (0.0110, 0.0910), (0.0062, 0.0914, 1)], 8), lid_, 128))
    out.append(lathe('jarknob', turned([(0.0075, 0.0910, 1), (0.0052, 0.0926), (0.0045, 0.0945), (0.0070, 0.0968), (0.0084, 0.1003), (0.0070, 0.1038), (0.0032, 0.1060), (0, 0.1066, 1)], 7), g, 64))
    e = group('jar_', out)
    e.scale = (1000 * MM * k,) * 3
    root = link(bpy.data.objects.new('teajar', None))
    e.parent = root
    return root


def coin(r=14.5 * MM, h=2.6 * MM):
    """A club coin: round, with the square hole of the old ones, and the four winds round it."""
    g = gold()
    face = stuff('coin_face', '#e8b551', 0.22, 1.0)
    if not face.get('drawn'):
        from kit import Plate
        from PIL import ImageDraw, ImageFilter
        S = 1024
        im = Image.new('L', (S, S), 70)
        d = ImageDraw.Draw(im)
        for i, ch in enumerate('東南西北'):
            P = Plate()
            P.glyph('ink', ch, (10, 20, 90, 100), 'kai700')
            a = P.im['ink']
            a = a.crop(a.getbbox()).resize((232, 232), Image.LANCZOS)
            x, y = ((0.5, 0.215), (0.785, 0.5), (0.5, 0.785), (0.215, 0.5))[i]
            im.paste(255, (int(x * S - 116), int(y * S - 116)), a)
        im = im.filter(ImageFilter.GaussianBlur(3))
        f = os.path.join(DRAWN, 'coin.png')
        im.save(f)
        N, L = face.node_tree.nodes, face.node_tree.links
        t, uv, bp = N.new('ShaderNodeTexImage'), N.new('ShaderNodeUVMap'), N.new('ShaderNodeBump')
        t.image = bpy.data.images.load(f)
        t.image.colorspace_settings.name = 'Non-Color'
        bp.inputs['Strength'].default_value, bp.inputs['Distance'].default_value = 1.0, 0.012
        L.new(uv.outputs[0], t.inputs[0])
        L.new(t.outputs['Color'], bp.inputs['Height'])
        L.new(bp.outputs[0], N['Principled BSDF'].inputs['Normal'])
        # old gold is darker where the cloth does not reach
        ramp = N.new('ShaderNodeValToRGB')
        ramp.color_ramp.elements[0].position, ramp.color_ramp.elements[0].color = 0.22, rgb('#b98425')
        ramp.color_ramp.elements[1].position, ramp.color_ramp.elements[1].color = 0.8, rgb('#f4c85f')
        L.new(t.outputs['Color'], ramp.inputs[0])
        L.new(ramp.outputs[0], N['Principled BSDF'].inputs['Base Color'])
        face['drawn'] = 1
    q = 0.21 * r
    hole = rounded(2 * q, 2 * q, 0.12 * q, 3)
    ring_ = [(math.cos(2 * math.pi * i / 96) * r * 0.90, math.sin(2 * math.pi * i / 96) * r * 0.90) for i in range(96)]
    out = []
    for z, sgn in ((h * 0.80, 1), (h * 0.20, -1)):
        f = hollow('coinface', ring_, rounded(2.5 * q, 2.5 * q, 0.15 * q, 3), z, face)
        flat_uv(f, -r, -r, 2 * r, 2 * r)
        if sgn < 0:
            f.data.flip_normals()
        out.append(f)
    circle = [(math.cos(2 * math.pi * i / 128) * r, math.sin(2 * math.pi * i / 128) * r) for i in range(128)]
    out.append(sweep('coinrim', circle, [(-0.10 * r, h * 0.20), (-0.085 * r, h * 0.02), (-0.03 * r, 0), (0, h * 0.10), (0, h * 0.90), (-0.03 * r, h), (-0.085 * r, h * 0.98), (-0.10 * r, h * 0.80)], g))
    out.append(sweep('coinhole', hole, [(0.25 * q, h * 0.80), (0.18 * q, h), (0.03 * q, h), (0, h * 0.94), (0, h * 0.06), (0.03 * q, 0), (0.18 * q, 0), (0.25 * q, h * 0.20)], g))
    bm = bmesh.new()
    me = bpy.data.meshes.new('coin')
    for m_ in (g, face):
        me.materials.append(m_)
    # one mesh, so that a heap of them is cheap
    import itertools
    V, F, U, M, k = [], [], [], [], 0
    for o in out:
        d_ = o.data
        lay = d_.uv_layers.active
        for p in d_.polygons:
            F.append(tuple(k + i for i in range(len(p.vertices))))
            for li in p.loop_indices:
                V.append(tuple(d_.vertices[d_.loops[li].vertex_index].co))
                U.append(tuple(lay.data[li].uv) if lay else (0, 0))
            k += len(p.vertices)
            M.append(1 if o.name.startswith('coinface') else 0)
        bpy.data.objects.remove(o)
    bm.free()
    bpy.data.meshes.remove(me)
    ob = mesh('coin', V, F, [g, face], True, U, M)
    b2 = bmesh.new()
    b2.from_mesh(ob.data)
    bmesh.ops.remove_doubles(b2, verts=b2.verts, dist=1e-5)
    b2.to_mesh(ob.data)
    b2.free()
    ob.data.set_sharp_from_angle(angle=math.radians(40))
    return ob


def ingot(k=1.0):
    """A yuanbao: a boat of gold, its ends turned up, a dome amidships (the ovals are the game's own)."""
    O = [(0, 0, 0, 0), (0.034, 0.02, 0, 0), (0.041, 0.026, 0.004, 0.002), (0.056, 0.037, 0.02, 0.012), (0.071, 0.044, 0.035, 0.032), (0.079, 0.0465, 0.042, 0.046), (0.0785, 0.045, 0.0455, 0.049),
         (0.074, 0.0415, 0.044, 0.045), (0.062, 0.036, 0.036, 0.022), (0.043, 0.031, 0.033, 0.006), (0.0365, 0.029, 0.0365, 0.001), (0.031, 0.0255, 0.049, 0), (0.018, 0.015, 0.0575, 0), (0, 0, 0.06, 0)]
    a = np.array(O)
    t = np.linspace(0, len(O) - 1, (len(O) - 1) * 6 + 1)
    from scipy.interpolate import PchipInterpolator
    a = PchipInterpolator(np.arange(len(O)), a)(t)
    n = 96
    V, F = [], []
    for A_, B_, y, rise in a:
        for i in range(n):
            c, s = math.cos(2 * math.pi * i / n), math.sin(2 * math.pi * i / n)
            V.append((A_ * c, B_ * s, y + 0.62 * rise * abs(c) ** 2.2))
    for j in range(len(a) - 1):
        for i in range(n):
            i2 = (i + 1) % n
            F.append((j * n + i, j * n + i2, (j + 1) * n + i2, (j + 1) * n + i))
    ob = mesh('ingot', V, F, gold(), True)
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(ob.data)
    bm.free()
    ob.scale = (4.3 * k,) * 3
    return ob


SIDES = {'+x': 2, '-x': 5, '+z': 1, '-z': 6, '-y': 3, '+y': 4}


def die(edge=23 * MM, n=72, ink=('#122242', '#b0161a')):
    """A die cut from the tiles' own stuff: soft corners, round pits for pips, one and four in red."""
    bone = stuff('die_bone', '#f6f1e8', 0.16, coat=0.7, coat_rough=0.05, sss=0.15, sss_radius=(1, 0.86, 0.7), sss_scale=0.05)
    paints = [stuff('pip_dark', ink[0], 0.3, coat=0.4), stuff('pip_red', ink[1], 0.3, coat=0.4)]
    AX = {'+x': ((1, 0, 0), (0, 1, 0), (0, 0, 1)), '-x': ((-1, 0, 0), (0, -1, 0), (0, 0, 1)), '+y': ((0, 1, 0), (-1, 0, 0), (0, 0, 1)), '-y': ((0, -1, 0), (1, 0, 0), (0, 0, 1)),
          '+z': ((0, 0, 1), (1, 0, 0), (0, 1, 0)), '-z': ((0, 0, -1), (1, 0, 0), (0, -1, 0))}
    PIPS = {1: [(0, 0)], 2: [(-1, -1), (1, 1)], 3: [(-1, -1), (0, 0), (1, 1)], 4: [(-1, -1), (-1, 1), (1, -1), (1, 1)], 5: [(-1, -1), (-1, 1), (1, -1), (1, 1), (0, 0)], 6: [(-1, -1), (-1, 0), (-1, 1), (1, -1), (1, 0), (1, 1)]}
    r = 0.38
    V, F, S = [], [], []
    for side, (z, x, y) in AX.items():
        z, x, y = (np.array(v, float) for v in (z, x, y))
        v = SIDES[side]
        rp = 0.30 if v == 1 else 0.165
        # finer where the pits are
        g = np.linspace(-1, 1, n + 1)
        o = len(V)
        spots = [(a * 0.43, b * 0.43) for a, b in PIPS[v]]
        for j in range(n + 1):
            for i in range(n + 1):
                a, b = g[i], g[j]
                p = z + x * a + y * b
                inner = np.clip(p, -(1 - r), 1 - r)
                q = p - inner
                q = inner + q / max(1e-9, np.linalg.norm(q)) * r if np.linalg.norm(q) > 1e-9 else p
                d = min(math.hypot(a - s, b - t) for s, t in spots) / rp
                if d < 1.12:
                    q = q - z * (0.40 * rp * math.sqrt(max(0, 1 - min(d, 1) ** 2)) + 0.012 * max(0, 1 - abs(d - 1) / 0.12))
                V.append(tuple(q * edge / 2))
        for j in range(n):
            for i in range(n):
                k = o + j * (n + 1) + i
                a, b = (g[i] + g[i + 1]) / 2, (g[j] + g[j + 1]) / 2
                d = min(math.hypot(a - s, b - t) for s, t in spots) / rp
                F.append((k, k + 1, k + n + 2, k + n + 1))
                S.append(0 if d > 0.985 else (2 if v in (1, 4) else 1))
    ob = mesh('die', V, F, [bone, *paints], True, slot=S)
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
    bm.to_mesh(ob.data)
    bm.free()
    return ob


def dish(r=58 * MM, lining='#12382a'):
    """A brass dish lined with leather, to roll dice in."""
    k = r / 0.058
    g = brass()
    prof = turned([(0, 0, 1), (0.040, 0, 1), (0.046, 0.0015), (0.0545, 0.0100), (0.0578, 0.0165), (0.0588, 0.0180), (0.0580, 0.0190), (0.0566, 0.0180), (0.0530, 0.0110), (0.0470, 0.0040), (0.0440, 0.0030, 1), (0, 0.0030, 1)], 6)
    out = [lathe('dish', [(x * k, z * k) for x, z in prof], g, 160)]
    out.append(lathe('lining', [(0, 0.0044 * k), (0.0425 * k, 0.0044 * k), (0.0436 * k, 0.0038 * k), (0.0440 * k, 0.0030 * k)], hide(lining, 'hide_dish'), 96))
    return group('dish', out), 0.0044 * k
