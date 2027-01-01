"""The small pieces: the four signs of The Club.

One bench and one light for all of them. Deep colours (emerald, crimson, night blue) and gold: nothing here is a sheet
of white. Rendered by render.py: ratings, seasons, tournaments, clubs.
"""
import math
import os
import random

import bpy
from mathutils import Matrix, Vector
from PIL import Image, ImageDraw, ImageFilter

import bench
import things as T
from bench import area, camera, group, lathe, link, mesh, rgb, ripple, rounded, slab, spline, stuff, sweep, tube, turned

DRAWN = T.DRAWN


# ---------------------------------------------------------------- stuffs and drawings

def baize():
    m = stuff('baize', '#0c4a30', 0.92, sheen=0.6, sheen_tint='#2f8f66')
    return ripple(m, 260, 0.25, 0.004)


def enamel(name, color):
    """Coloured glass fused over metal: deep, wet, and a little darker where it pools."""
    return stuff(name, color, 0.22, 0.35, coat=1.0, coat_rough=0.03, spec=0.6)


def silk(name, color, sheen):
    m = stuff(name, color, 0.42, 0.0, coat=0.12, coat_rough=0.35, sheen=0.8, sheen_tint=sheen)
    return ripple(m, 420, 0.12, 0.002)


def drawing(name, w, h, draw, blur=1.2):
    """A white drawing on black, drawn at twice the size and reduced."""
    im = Image.new('L', (w * 2, h * 2), 0)
    draw(ImageDraw.Draw(im), w * 2, h * 2)
    im = im.filter(ImageFilter.GaussianBlur(blur)).resize((w, h), Image.LANCZOS)
    p = os.path.join(DRAWN, name + '.png')
    im.save(p)
    return p


def clover(d, cx, cy, r, t):
    """The club's mark: four rings, each through the middle."""
    for x, y in ((0, -1), (1, 0), (0, 1), (-1, 0)):
        q = r * 0.52
        d.ellipse([cx + x * q - q * 1.02, cy + y * q - q * 1.02, cx + x * q + q * 1.02, cy + y * q + q * 1.02], outline=255, width=int(t))


def struck():
    """The face of a Jong Points coin."""
    m = stuff('points_face', '#eebb52', 0.24, 1.0)
    if m.get('drawn'):
        return m

    def draw(d, w, h):
        d.rectangle([0, 0, w, h], fill=70)
        c = w / 2
        clover(d, c, c, w * 0.30, w * 0.030)
        d.ellipse([w * 0.085, h * 0.085, w * 0.915, h * 0.915], outline=230, width=int(w * 0.012))
        for i in range(60):
            a = 2 * math.pi * i / 60
            x, y, q = c + math.cos(a) * w * 0.455, c + math.sin(a) * w * 0.455, w * 0.0125
            d.ellipse([x - q, y - q, x + q, y + q], fill=255)
    f = drawing('points', 1024, 1024, draw, 4)
    N, L = m.node_tree.nodes, m.node_tree.links
    t, uv, bp, ramp = N.new('ShaderNodeTexImage'), N.new('ShaderNodeUVMap'), N.new('ShaderNodeBump'), N.new('ShaderNodeValToRGB')
    t.image = bpy.data.images.load(f)
    t.image.colorspace_settings.name = 'Non-Color'
    bp.inputs['Strength'].default_value, bp.inputs['Distance'].default_value = 1.0, 0.022
    ramp.color_ramp.elements[0].position, ramp.color_ramp.elements[0].color = 0.22, rgb('#b07a1e')
    ramp.color_ramp.elements[1].position, ramp.color_ramp.elements[1].color = 0.8, rgb('#f6cb64')
    L.new(uv.outputs[0], t.inputs[0])
    L.new(t.outputs['Color'], bp.inputs['Height'])
    L.new(bp.outputs[0], N['Principled BSDF'].inputs['Normal'])
    L.new(t.outputs['Color'], ramp.inputs[0])
    L.new(ramp.outputs[0], N['Principled BSDF'].inputs['Base Color'])
    m['drawn'] = 1
    return m


def points_coin(r=0.40, h=0.085):
    """A Jong Points coin, face up, standing on its own foot at z = 0. Returns one empty."""
    g, f = T.gold(), struck()
    out = [lathe('pcoin', turned([(0.90 * r, h * 0.80, 1), (0.915 * r, h * 0.98), (0.955 * r, h), (0.99 * r, h * 0.95), (r, h * 0.84), (r, h * 0.16), (0.99 * r, h * 0.05), (0.955 * r, 0), (0.915 * r, h * 0.02), (0.90 * r, h * 0.20, 1)], 5), g, 128)]
    for z, up in ((h * 0.80, 1), (h * 0.20, 0)):
        c = [(math.cos(2 * math.pi * i / 96) * r * 0.905, math.sin(2 * math.pi * i / 96) * r * 0.905, z) for i in range(96)]
        o = mesh('pface', c, [tuple(range(96)) if up else tuple(reversed(range(96)))], f, False, [(x / r / 2 + 0.5, y / r / 2 + 0.5) for x, y, _ in c])
        out.append(o)
    # milled edge
    n, V, F = 120, [], []
    for i in range(n * 2):
        a, q = math.pi * i / n, r * (1.004 if i % 2 else 0.992)
        V += [(math.cos(a) * q, math.sin(a) * q, h * 0.22), (math.cos(a) * q, math.sin(a) * q, h * 0.78)]
    for i in range(n * 2):
        j = (i + 1) % (n * 2)
        F.append((2 * i, 2 * j, 2 * j + 1, 2 * i + 1))
    out.append(mesh('pedge', V, F, g, False))
    return group('pointscoin', out)


def again(e):
    """Another of the same: shares the meshes."""
    c = link(e.copy())
    for o in e.children:
        q = link(o.copy())
        q.parent = c
    return c


def stand(r=1.0):
    g = T.gold()
    base = lathe('stand', turned([(0, 0, 1), (0.965 * r, 0, 1), (1.0 * r, 0.018), (1.012 * r, 0.045), (1.0 * r, 0.085), (0.975 * r, 0.125), (0.965 * r, 0.150), (0.950 * r, 0.162), (0.930 * r, 0.156), (0.922 * r, 0.140, 1)], 7), g, 192)
    top = lathe('baize', [(0, 0.142), (0.925 * r, 0.142)], baize(), 128)
    return group('stand', [base, top]), 0.142


def gold():
    """Polished gold, a shade yellower than the club's fittings: it is seen small."""
    return stuff('gold_small', '#f2bd52', 0.19, 1.0)


T.gold = gold


def light(power=1.0, front=46, low=1.0):
    """A shop window at night: one big soft lamp, a long strip that runs down the gold, a warm edge behind. What the gold
    mirrors is a bright ceiling that falls away to a dark floor; that ceiling lights nothing by itself."""
    sc = bench.bare()
    nt = sc.world.node_tree
    N, L = nt.nodes, nt.links
    bg = N['Background']
    tc, sep, ramp, lp, mix = (N.new('ShaderNode' + k) for k in ('TexCoord', 'SeparateXYZ', 'ValToRGB', 'LightPath', 'Mix'))
    L.new(tc.outputs['Generated'], sep.inputs[0])
    half = N.new('ShaderNodeMapRange')
    half.inputs['From Min'].default_value = -1.0
    L.new(sep.outputs['Z'], half.inputs['Value'])
    L.new(half.outputs[0], ramp.inputs[0])
    e = ramp.color_ramp.elements
    stops = ((0.0, (0.008, 0.016, 0.012)), (0.42, (0.030, 0.034, 0.026)), (0.56, (0.17, 0.145, 0.105)), (0.68, (0.50, 0.45, 0.36)), (0.84, (0.95, 0.90, 0.80)), (1.0, (0.55, 0.52, 0.47)))
    stops = [(p, [v * (low if p < 0.5 else 1 + (low - 1) * 0.22 if p < 0.6 else 1) for v in c]) for p, c in stops]      # `low` lifts the floor
    e[0].position, e[0].color = stops[0][0], (*stops[0][1], 1)
    e[1].position, e[1].color = stops[-1][0], (*stops[-1][1], 1)
    for p, c in stops[1:-1]:
        e.new(p).color = (*c, 1)
    mix.data_type = 'RGBA'
    mix.inputs[6].default_value = (0.047, 0.041, 0.030, 1)
    L.new(lp.outputs['Is Glossy Ray'], mix.inputs[0])
    L.new(ramp.outputs[0], mix.inputs[7])
    L.new(mix.outputs[2], bg.inputs[0])
    bg.inputs[1].default_value = 1.0
    area('key', (-3.4, -4.2, 5.4), (0, 0, 0.55), (2.6, 2.6), 470 * power, (1, 0.965, 0.90))
    area('strip', (3.6, -3.2, 2.4), (0, 0, 0.6), (0.5, 4.2), 180 * power, (1, 0.94, 0.84))
    area('back', (2.2, 4.2, 3.6), (0, 0, 0.6), (2.4, 1.6), 400 * power, (1, 0.86, 0.66))
    area('back2', (-3.6, 3.0, 2.0), (0, 0, 0.6), (0.7, 3.0), 170 * power, (0.80, 0.95, 0.86))
    area('front', (0.2, -6.5, 1.1), (0, 0, 0.6), (3.2, 0.7), front * power, (1, 0.965, 0.90), seen=False)      # fills, and is not mirrored
    return sc


def pose():
    camera((0.0, -8.6, 3.55), (0.0, 0.0, 0.60), 139)
    return dict(size=(640, 640))


# ---------------------------------------------------------------- Play for It

def points():
    """Jong Points: coins in heaps and one on its edge."""
    light()
    S, z = stand()
    c = points_coin()
    c.location, c.rotation_euler = (0.36, 0.28, z + 0.405), (math.radians(80), 0, math.radians(5))
    rnd = random.Random(3)
    for x, y, n in ((-0.44, 0.12, 6), (0.02, -0.44, 3)):
        for i in range(n):
            o = again(c)
            o.location = (x + rnd.gauss(0, 0.012), y + rnd.gauss(0, 0.012), z + i * 0.087)
            o.rotation_euler = (0, 0, rnd.uniform(0, 6.28))
    for x, y, a in ((0.62, -0.42, 0.3),):
        o = again(c)
        o.location, o.rotation_euler = (x, y, z), (0, 0, a)
        o.scale = (0.72,) * 3
    return pose()


def arch(d, x, y, w, h, t):
    """A window with a round, slightly pointed head: x is its middle, y its sill."""
    r = w / 2
    pts = [(x - r, y), (x - r, y - h + r)]
    for i in range(13):
        a = math.pi * (1 - i / 12)
        pts.append((x + r * math.cos(a), y - h + r - r * math.sin(a) * 1.16 - (r * 0.18 if i == 6 else 0)))
    pts += [(x + r, y - h + r), (x + r, y)]
    d.line(pts + [pts[0]], fill=255, width=int(t), joint='curve')


def cord(name, pts, r, mat, twist=26):
    """Two strands laid round each other along a line."""
    P = [Vector(p) for p in pts]
    out = []
    for k in (0, math.pi):
        q = []
        for i, p in enumerate(P):
            d = (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized()
            u = d.cross(Vector((0.3, 0.2, 1))).normalized()
            v = d.cross(u)
            a = twist * 2 * math.pi * i / len(P) + k
            q.append(p + (u * math.cos(a) + v * math.sin(a)) * r * 0.9)
        out.append(tube(name, q, r, mat, 10))
    return out


def tassel(at, k=1.0, silk_=None):
    g = T.gold()
    th = silk_ or stuff('thread', '#e3ae48', 0.42, 0.75, sheen=0.4)
    out = [lathe('tassel', turned([(0, 0.0, 1), (0.018, -0.004), (0.030, -0.022), (0.026, -0.044), (0.019, -0.052), (0.031, -0.062), (0.035, -0.078), (0.030, -0.092, 1)], 5), g, 40)]
    n, V, F = 60, [], []
    for i in range(n):                                     # a skirt of threads
        for z, r in ((-0.088, 0.026), (-0.14, 0.036), (-0.20, 0.039), (-0.255, 0.040)):
            q = r * (1.0 if i % 2 else 0.84)
            a = 2 * math.pi * i / n
            V.append((q * math.cos(a), q * math.sin(a), z))
    for i in range(n):
        for j in range(3):
            i2 = (i + 1) % n
            F.append((i * 4 + j, i2 * 4 + j, i2 * 4 + j + 1, i * 4 + j + 1))
    F.append(tuple(i * 4 + 3 for i in range(n)))
    out.append(mesh('skirt', V, F, th, True, angle=30))
    e = group('tassel_', out, at)
    e.scale = (k,) * 3
    return e


# ---------------------------------------------------------------- The Club's four signs

def sign(dist=112):
    camera((0.0, -8.6, 1.35), (0.0, 0.0, 0.0), dist)
    return dict(size=(512, 512))


def heater(w, h, n=26, tip=0.10):
    """A shield: a shallow dip along the top, straight shoulders, then in to a point that is a little rounded."""
    P = [Vector(p) for p in ((-w / 2, h * 0.10), (-w * 0.50, -h * 0.20), (-w * 0.24, -h * 0.44), (0, -h * 0.56))]
    bez = lambda t: P[0] * (1 - t) ** 3 + P[1] * 3 * t * (1 - t) ** 2 + P[2] * 3 * t * t * (1 - t) + P[3] * t ** 3
    out = [(-w / 2, h * (0.40 - 0.30 * i / 6)) for i in range(6)]
    out += [tuple(bez((1 - tip) * i / n)) for i in range(n + 1)]
    a = Vector(out[-1])
    for i in range(1, 5):                                   # half the round of the tip; the other half is its mirror
        t = i / 8
        out.append(tuple(a * (1 - t) ** 2 + P[3] * 2 * t * (1 - t) + Vector((-a.x, a.y)) * t * t))
    right = [(-x, y) for x, y in reversed(out[:-1])]
    top = []
    for i in range(1, 24):
        t = i / 24
        x = w / 2 - w * t
        top.append((x, h * 0.40 + h * 0.055 * (math.cos(2 * math.pi * t) * 0.5 - 0.5) + h * 0.075 * math.exp(-((t - 0.5) / 0.13) ** 2)))
    return out + right + top


def star(r, q, z):
    """A five-pointed star with a ridge down every point."""
    V, F = [(0, 0, z)], []
    for i in range(10):
        a = math.pi / 2 + math.pi * i / 5
        k = r if i % 2 == 0 else q
        V.append((k * math.cos(a), k * math.sin(a), 0))
    for i in range(10):
        F.append((0, 1 + i, 1 + (i + 1) % 10))
    ob = mesh('star', V, F, T.gold(), False)
    b = ob.modifiers.new('b', 'BEVEL')
    b.width, b.segments = 0.006, 2
    return ob


def ratings():
    light(0.9, low=4)
    g = T.gold()
    w, h = 1.42, 1.66
    P = heater(w, h)
    rim = slab('shield', P, -0.05, 0.07, g, 0.045, 6)
    s = 0.86
    field = slab('shieldfield', [(x * s, y * s) for x, y in P], 0.05, 0.10, enamel('shield_green', '#0a5a40'), 0.03, 6)
    line = sweep('shieldline', [(x * s * 0.90, y * s * 0.90) for x, y in P], [(-0.010, 0.098), (-0.006, 0.110), (0.006, 0.110), (0.010, 0.098)], g)
    st = star(0.36, 0.15, 0.13)
    st.location = (0, 0.10, 0.098)
    leaves = []
    for sx in (-1, 1):                                     # two sprigs of laurel under the star
        for i in range(6):
            a = math.radians(-78 + 23 * i)
            r = 0.43
            x, y = sx * r * math.cos(a), 0.08 + r * math.sin(a)
            lf = slab('leaf', [(0.105 * math.cos(t) * (1 if math.cos(t) > 0 else 0.8), 0.040 * math.sin(t) * (1 - 0.45 * max(0, math.cos(t)))) for t in (2 * math.pi * k / 24 for k in range(24))], 0, 0.028, g, 0.014, 3)
            lf.location = (x, y, 0.10)
            lf.rotation_euler = (0, 0, (a + math.pi / 2 + 0.45) if sx > 0 else (math.pi / 2 - a - 0.45 + 0))
            leaves.append(lf)
    e = group('ratings', [rim, field, line, st, *leaves])
    e.rotation_euler = (math.radians(90), 0, math.radians(-17))
    e.location = (0, 0, 0.115)
    return sign(176)


def seasons():
    """A silk lantern, lit."""
    light(0.62, low=3)
    g = T.gold()
    m = silk('silk_lantern', '#9c0d1a', '#ff6a4a')
    b = m.node_tree.nodes['Principled BSDF']
    N, L = m.node_tree.nodes, m.node_tree.links
    # the candle inside: brightest at its height, seen through the silk
    tc, sep, rm = N.new('ShaderNodeTexCoord'), N.new('ShaderNodeSeparateXYZ'), N.new('ShaderNodeValToRGB')
    L.new(tc.outputs['Generated'], sep.inputs[0])
    L.new(sep.outputs['Z'], rm.inputs[0])
    e0, e1 = rm.color_ramp.elements
    e0.position, e0.color = 0.05, (0.10, 0.10, 0.10, 1)
    e1.position, e1.color = 0.42, (1, 1, 1, 1)
    e2 = rm.color_ramp.elements.new(0.95)
    e2.color = (0.10, 0.10, 0.10, 1)
    mul = N.new('ShaderNodeMath')
    mul.operation = 'MULTIPLY'
    mul.inputs[1].default_value = 0.42
    L.new(rm.outputs[0], mul.inputs[0])
    b.inputs['Emission Color'].default_value = rgb('#ff5a1c')
    L.new(mul.outputs[0], b.inputs['Emission Strength'])
    R, H, ribs, seg, rows = 0.70, 1.06, 14, 336, 80
    prof = lambda t: 0.40 + 0.60 * math.sin(math.pi * (0.10 + 0.80 * t)) ** 0.85
    V, F = [], []
    for j in range(rows + 1):
        t = j / rows
        for i in range(seg):
            a = 2 * math.pi * i / seg
            s = 1 - 0.060 * (abs(math.sin(ribs * a / 2)) ** 0.8) * math.sin(math.pi * t) ** 0.4
            r = R * prof(t) * s
            V.append((r * math.cos(a), r * math.sin(a), H * (t - 0.5)))
    for j in range(rows):
        for i in range(seg):
            k = (i + 1) % seg
            F.append((j * seg + i, j * seg + k, (j + 1) * seg + k, (j + 1) * seg + i))
    out = [mesh('lantern', V, F, m, True)]
    for i in range(ribs):
        a = 2 * math.pi * i / ribs
        out.append(tube('rib', [(R * prof(t) * 1.004 * math.cos(a), R * prof(t) * 1.004 * math.sin(a), H * (t - 0.5)) for t in (k / 30 for k in range(31))], 0.0085, g, 8))
    r0 = R * prof(0)
    for s in (1, -1):
        out.append(lathe('cap', [(r, s * (H / 2 + z)) for r, z in turned([(r0 * 1.02, -0.012, 1), (r0 * 1.10, 0.004), (r0 * 1.10, 0.040), (r0 * 1.02, 0.060, 1), (r0 * 0.80, 0.066, 1), (r0 * 0.74, 0.110), (r0 * 0.60, 0.128, 1), (0, 0.128, 1)], 5)], g, 96))
    out.append(tube('hook', [(0, 0.085 * math.sin(a) * 0.9, H / 2 + 0.205 - 0.085 * math.cos(a)) for a in (2 * math.pi * i / 40 for i in range(40))], 0.016, g, 12, True))
    ts = tassel((0, 0, -H / 2 - 0.135), 1.7, silk('silk_thread', '#a30f1e', '#ff8a5a'))
    e = group('lantern_', [*out, ts])
    e.location, e.rotation_euler = (0, 0, 0.16), (0, 0, 0.12)
    return sign(150)


def tournaments():
    light(0.9, low=5)
    C = T.trophy(0.160)
    C.location, C.rotation_euler = (0, 0, -0.80), (0, 0, math.radians(-16))
    return sign(160)


def key():
    """The club's key: its four rings for a bow."""
    g = T.gold()
    out = []
    for x, y in ((0, 1), (1, 0), (0, -1), (-1, 0)):
        q = 0.165
        out.append(tube('bow', [(x * q + 0.172 * math.cos(a), 0.52 + y * q + 0.172 * math.sin(a), 0) for a in (2 * math.pi * i / 72 for i in range(72))], 0.034, g, 18, True))
    gem = lathe('gem', turned([(0, 0.062), (0.040, 0.052), (0.062, 0.026), (0.068, 0, 1)], 6), enamel('ruby', '#a50f24'), 48)
    gem.location = (0, 0.52, 0.018)
    set_ = lathe('gemset', turned([(0, -0.03, 1), (0.078, -0.03, 1), (0.086, 0.0), (0.076, 0.026, 1), (0.064, 0.026, 1)], 4), g, 48)
    set_.location = (0, 0.52, 0)
    shaft = lathe('shaft', turned([(0, 0.0, 1), (0.034, 0.004), (0.046, 0.03), (0.046, 0.08), (0.060, 0.095), (0.060, 0.115), (0.046, 0.13), (0.044, 0.72), (0.058, 0.735), (0.074, 0.765), (0.058, 0.795), (0.050, 0.81), (0.066, 0.835), (0.052, 0.86), (0.052, 0.93, 1)], 5), g, 64)
    shaft.rotation_euler = (math.radians(-90), 0, 0)
    shaft.location = (0, -0.76, 0)
    bits = [slab('bit', rounded(w, h, 0.012, 3), -0.028, 0.028, g, 0.010, 3) for w, h in ((0.225, 0.075), (0.225, 0.075), (0.170, 0.060), (0.10, 0.27))]
    for o, (x, y) in zip(bits, ((0.140, -0.62), (0.140, -0.44), (0.115, -0.53), (0.080, -0.53))):
        o.location = (x, y, 0)
    return group('key', [*out, gem, set_, shaft, *bits])


def clubs():
    """The key to your own club: the club's four rings for a bow, and a crimson tassel."""
    light(1.4, 80, low=3)
    e = key()
    e.rotation_euler = (Matrix.Rotation(math.radians(-14), 3, 'Z') @ Matrix.Rotation(math.radians(84), 3, 'X') @ Matrix.Rotation(math.radians(-34), 3, 'Z')).to_euler()
    e.location = (-0.02, 0, -0.01)
    bpy.context.view_layer.update()
    p = e.matrix_world @ Vector((-0.20, 0.42, 0.0))
    red = silk('silk_thread', '#a30f1e', '#ff8a5a')
    cord('ribbon', spline([p + Vector((0.02, 0.05, 0.02)), p + Vector((-0.02, -0.06, -0.06)), p + Vector((-0.05, -0.07, -0.26)), p + Vector((-0.05, -0.07, -0.44))], 14), 0.0115, red, 9)
    tassel(tuple(p + Vector((-0.05, -0.07, -0.43))), 1.75, red)
    return sign(188)


SCENES = {f.__name__: f for f in (ratings, seasons, tournaments, clubs)}
