"""The four objects over the numbers (variations, destinations, tile sets, rooms) and the six finishing touches of the
Atelier in their gilt dishes. Tiles, portrait and room are the game's own; the globe's land is Natural Earth (land.png).
Rendered by render.py like the scenes: num-variations ... num-rooms, det-frame ... det-sound; or on one sheet to look at:
    python tokens.py SHEET.png [size=160] [samples=16] [names=num-rooms,det-frame]
"""
import math
import os

import bpy
import numpy as np
from mathutils import Matrix, Vector
from PIL import Image, ImageDraw, ImageFilter

import bench
import minis as M
import objects as O
import things as T
from bench import group, lathe, link, mesh, rgb, rounded, sheet, spline, stuff, sweep, tube, turned

HERE = os.path.dirname(os.path.abspath(__file__))
SITE = os.path.join(HERE, '..', '..')
rad = math.radians


# ---------------------------------------------------------------- stuffs

def glowing(name, color, power):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    N, L = m.node_tree.nodes, m.node_tree.links
    N.clear()
    e, o = N.new('ShaderNodeEmission'), N.new('ShaderNodeOutputMaterial')
    e.inputs[0].default_value, e.inputs[1].default_value = rgb(color), power
    L.new(e.outputs[0], o.inputs[0])
    return m


def painted(name, path, rough=0.35, coat=0.8, own=0.0):
    """A picture under varnish; `own` lets it give a little light of its own."""
    m = stuff(name, '#ffffff', rough, coat=coat, coat_rough=0.04, spec=0.4)
    N, L = m.node_tree.nodes, m.node_tree.links
    t, uv = N.new('ShaderNodeTexImage'), N.new('ShaderNodeUVMap')
    t.image = bpy.data.images.load(path)
    L.new(uv.outputs[0], t.inputs[0])
    b = N['Principled BSDF']
    L.new(t.outputs['Color'], b.inputs['Base Color'])
    if own:
        L.new(t.outputs['Color'], b.inputs['Emission Color'])
        b.inputs['Emission Strength'].default_value = own
    return m


# ---------------------------------------------------------------- the numbers

def variations():
    """Five families of tiles, fanned in a gilt holder."""
    S = M.begin()
    g = T.gold()
    R, lean = 0.86, rad(6)
    for i, kind in enumerate((M.char(5), M.dots(7), M.bamboo(1), M.RED, M.ORCHID)):
        a = rad((i - 2) * 19.5)
        o = S.tile(kind)
        o.rotation_euler = (Matrix.Rotation(math.pi / 2 - lean, 3, 'X') @ Matrix.Rotation(-a, 3, 'Z')).to_euler()
        o.location = (R * math.sin(a), abs(i - 2) * 0.232, R * math.cos(a))
    arc = lambda r, y, k=50: [(r * math.sin(rad(-k + 2 * k * i / 60)), y, r * math.cos(rad(-k + 2 * k * i / 60))) for i in range(61)]
    q = R - M.H / 2 - 0.030
    for y in (-0.135, 0.60):
        tube('holder', arc(q, y), 0.026, g, 20)
        for s in (-1, 1):
            e = arc(q, y)[0 if s < 0 else -1]
            lathe('bead', turned([(0, -0.045, 1), (0.045, 0), (0, 0.045, 1)], 8), g, 32, e)
    for s in (-1, 0, 1):
        x, z = q * math.sin(rad(34 * s)), q * math.cos(rad(34 * s))
        tube('bar', [(x, -0.135, z), (x, 0.60, z)], 0.018, g, 14)
    lathe('foot', turned([(0, 0.0, 1), (0.34, 0, 1), (0.36, 0.018), (0.345, 0.045), (0.27, 0.062), (0.15, 0.085), (0.075, 0.14), (0.055, 0.24), (0.062, 0.36), (0.085, 0.42), (0.062, 0.47), (0.0, 0.485, 1)], 7), g, 128, (0, 0.23, 0.125))
    return M.fit(9, 0, 0.98, (480, 480))


def destinations(lon0=80, face=17):
    """The world in lapis enamel and gold leaf, India to the front, on a walnut foot."""
    O.light(0.62, 60, low=2.2)
    g = T.gold()
    r = 0.60
    n, k = 288, 144
    lon, lat = np.meshgrid(np.linspace(-180, 180, n + 1), np.linspace(-90, 90, k + 1))
    land = Image.open(os.path.join(HERE, 'land.png')).convert('L')
    a = np.asarray(land.resize((n + 1, k + 1), Image.LANCZOS), np.float32)[::-1] / 255
    q = r + 0.006 * a
    x, y = np.radians(lon - lon0), np.radians(lat)
    P = np.stack([np.cos(y) * np.sin(x) * q, -np.cos(y) * np.cos(x) * q, np.sin(y) * q], -1)
    ix = np.arange((n + 1) * (k + 1)).reshape(k + 1, n + 1)
    F = np.stack([ix[:-1, :-1], ix[:-1, 1:], ix[1:, 1:], ix[1:, :-1]], -1).reshape(-1, 4)
    # gold leaf with a fine gold line every fifteen degrees
    im = land.convert('L').resize((4096, 2048), Image.LANCZOS)
    d = ImageDraw.Draw(im)
    for i in range(24):
        d.line([(i / 24 * 4096, 170), (i / 24 * 4096, 2048 - 170)], fill=255, width=4)
    for i in range(1, 12):
        d.line([(0, i / 12 * 2048), (4096, i / 12 * 2048)], fill=255, width=4)
    p = os.path.join(T.DRAWN, 'globe.png')
    im.filter(ImageFilter.GaussianBlur(1.4)).save(p)
    m = stuff('globe', '#0a2668', 0.16, 0.0, coat=1.0, coat_rough=0.03, spec=0.6)
    N, L = m.node_tree.nodes, m.node_tree.links
    b = N['Principled BSDF']
    t, uv, mix, bp, ro = (N.new('ShaderNode' + s) for s in ('TexImage', 'UVMap', 'Mix', 'Bump', 'MapRange'))
    t.image = bpy.data.images.load(p)
    t.image.colorspace_settings.name = 'Non-Color'
    mix.data_type = 'RGBA'
    mix.inputs[6].default_value, mix.inputs[7].default_value = rgb('#0b2f86'), rgb('#efb84e')
    bp.inputs['Strength'].default_value, bp.inputs['Distance'].default_value = 0.8, 0.010
    ro.inputs['To Min'].default_value, ro.inputs['To Max'].default_value = 0.14, 0.27
    L.new(uv.outputs[0], t.inputs[0])
    L.new(t.outputs['Color'], mix.inputs[0])
    L.new(mix.outputs[2], b.inputs['Base Color'])
    L.new(t.outputs['Color'], b.inputs['Metallic'])
    L.new(t.outputs['Color'], ro.inputs['Value'])
    L.new(ro.outputs[0], b.inputs['Roughness'])
    L.new(t.outputs['Color'], bp.inputs['Height'])
    L.new(bp.outputs[0], b.inputs['Normal'])
    ball = mesh('ball', P.reshape(-1, 3), F, m, True, np.stack([(lon + 180) / 360, (lat + 90) / 180], -1).reshape(-1, 2))
    parts = [ball]
    # the places the World Tour visits on this side of the world
    red = O.enamel('pinhead', '#b3122a')
    for lo, la in ((75.8, 26.9), (72.8, 19.0), (55.3, 25.2), (103.8, 1.4), (114.2, 22.3), (121.5, 25.0), (139.7, 35.7), (105.8, 21.0), (88.4, 22.6), (121.5, 31.2)):
        u, v = rad(lo - lon0), rad(la)
        w = Vector((math.cos(v) * math.sin(u), -math.cos(v) * math.cos(u), math.sin(v)))
        parts.append(lathe('pin', turned([(0, -0.024, 1), (0.024, 0), (0, 0.024, 1)], 6), red, 24, w * (r + 0.026)))
    axis = Matrix.Rotation(rad(23.4), 3, 'Y')
    globe = group('globe', parts)
    globe.rotation_euler = (axis @ Matrix.Rotation(rad(face), 3, 'X')).to_euler()
    # the meridian: a flat brass band all the way round, its two knobs on the axis
    Rm = 0.69
    way = axis @ Vector((0, 0, 1))
    n2, V, F2 = 180, [], []
    for i in range(n2):
        o = Vector((math.sin(2 * math.pi * i / n2), 0, math.cos(2 * math.pi * i / n2)))
        for dy, dr in ((-0.044, 0), (-0.040, 0.024), (0.040, 0.024), (0.044, 0), (0.040, -0.024), (-0.040, -0.024)):
            V.append(o * (Rm + dr) + Vector((0, dy, 0)))
    for i in range(n2):
        for j in range(6):
            j2, i2 = (j + 1) % 6, (i + 1) % n2
            F2.append((i * 6 + j, i * 6 + j2, i2 * 6 + j2, i2 * 6 + j))
    mesh('meridian', V, F2, g, True, angle=30)
    for s in (1, -1):
        o = lathe('pole', turned([(0, -0.055, 1), (0.026, -0.05, 1), (0.026, 0.045), (0.048, 0.052), (0.050, 0.070), (0.028, 0.084), (0.036, 0.104), (0.020, 0.126), (0, 0.131, 1)], 5), g, 40, way * s * (Rm - 0.05))
        o.rotation_euler = (way * s).to_track_quat('Z', 'Y').to_euler()
    z0 = -1.0
    lathe('stem', turned([(0.0, 0.0, 1), (0.14, 0.0, 1), (0.135, 0.028), (0.066, 0.052), (0.040, 0.092), (0.056, 0.122), (0.074, 0.138), (0.056, 0.156), (0.050, 0.200, 1), (0, 0.200, 1)], 6), g, 64, (0, 0, z0 + 0.110))
    lathe('base', turned([(0, 0, 1), (0.40, 0, 1), (0.415, 0.014), (0.410, 0.038), (0.375, 0.058, 1), (0.365, 0.063, 1), (0.355, 0.082), (0.28, 0.104), (0.16, 0.114, 1), (0, 0.114, 1)], 7), stuff('walnut_foot', '#5a2c16', 0.26, coat=0.8, coat_rough=0.06), 128, (0, 0, z0))
    lathe('band', turned([(0.366, 0.0, 1), (0.390, 0.006), (0.390, 0.018), (0.366, 0.024, 1)], 4), g, 128, (0, 0, z0 + 0.048))
    return M.fit(7, 0, 0.98, (480, 480))


def tilesets():
    """Five sets, five materials, on a lacquered step."""
    O.light(0.62, 60, low=2.2)
    h = 0.235
    bench.box('step', (1.13, 0.34, h), (0, 0.33, 0), O.enamel('steplacquer', '#0b1a14'), 0.014)
    for z in (0.022, h - 0.030):
        sweep('steprim', rounded(1.134, 0.344, 0.016, 4), [(0.0, 0.0), (0.006, 0.003), (0.006, 0.010), (0.0, 0.013)], T.gold(), z).location = (0, 0.33, 0)
    for name, kind, x, y, z, yaw in (('jade', M.GREEN, -0.355, 0.33, h, 8), ('noyer', M.RED, 0.0, 0.33, h, 0), ('obsidian', M.dots(5), 0.355, 0.33, h, -8), ('cinnabar', M.PLUM, -0.190, -0.02, 0, 9), ('amethyst', M.bamboo(5), 0.190, -0.02, 0, -9)):
        M.put(M.Set(name).tile(kind), x, y, z, yaw=rad(yaw), lean=rad(4))
    return M.fit(12, 0, 0.98, (480, 480))


def cusped(w, spring, rise, n=9, bulge=0.40, foot=0.0, m=14):
    """A Rajput arch: straight jambs from `foot` up to `spring`, then a pointed curve scalloped into n cusps."""
    half = []
    for i in range(n + 1):                                 # the pointed curve, left foot to right
        t = i / n * 2 - 1
        x = t * w / 2
        half.append(Vector((x, spring + rise * (1 - abs(t) ** 2.25) ** 0.62 + 0.10 * rise * max(0, 1 - abs(t) * 5))))
    out = [(-w / 2, foot)]
    for a, b in zip(half[:-1], half[1:]):
        c, u = (a + b) / 2, (b - a)
        nrm = Vector((-u.y, u.x)).normalized()
        L_ = u.length
        s = L_ * bulge                                     # how far each scallop swells
        R = (L_ * L_ / 4 + s * s) / (2 * s)
        o = c - nrm * (R - s)
        a0, a1 = math.atan2(a.y - o.y, a.x - o.x), math.atan2(b.y - o.y, b.x - o.x)
        if a1 > a0:
            a1 -= 2 * math.pi
        for i in range(m + (b is half[-1])):
            q = a0 + (a1 - a0) * i / m
            out.append((o.x + R * math.cos(q), o.y + R * math.sin(q)))
    return out + [(w / 2, foot)]


def rooms(view=None):
    """A gilt haveli arch, and through it the club's newest room as it is in the game."""
    O.light(0.62, 60, low=2.2)
    g = T.gold()
    view = view or os.environ.get('ROOM_VIEW') or os.path.join(SITE, 'rooms', 'room-jaipur-1800.jpg')
    hole = cusped(0.98, 0.86, 0.44)
    out = list(reversed(hole))
    obs = []
    # the arch itself: rose stone with gold along every scallop
    stone = stuff('rose', '#8e2a2a', 0.34, coat=0.5, coat_rough=0.10, spec=0.5)
    cu = bpy.data.curves.new('arch', 'CURVE')
    cu.dimensions, cu.fill_mode, cu.extrude, cu.bevel_depth, cu.bevel_resolution = '2D', 'BOTH', 0.075, 0.014, 3
    top = cusped(1.36, 0.92, 0.56, 9, 0.12)
    for P in (top, hole):
        sp = cu.splines.new('POLY')
        sp.points.add(len(P) - 1)
        for i, (x, y) in enumerate(P):
            sp.points[i].co = (x, y, 0, 1)
        sp.use_cyclic_u = True
    cu.materials.append(stone)
    obs.append(link(bpy.data.objects.new('arch', cu)))
    line = lambda P, r, z: tube('line', [(x, y, z) for x, y in P], r, g, 14)
    obs += [line(hole, 0.016, 0.092), line(top, 0.022, 0.080), line(cusped(1.17, 0.89, 0.50, 9, 0.30), 0.007, 0.092)]
    # gold flowers in the shoulders
    for sx in (-1, 1):
        for i in range(8):
            a = 2 * math.pi * i / 8
            b = lathe('petal', turned([(0, -0.012, 1), (0.024, 0), (0, 0.012, 1)], 5), g, 20, (sx * 0.595 + 0.040 * math.cos(a), 0.60 + 0.040 * math.sin(a), 0.092))
            obs.append(b)
        obs.append(lathe('heart', turned([(0, -0.012, 1), (0.022, 0), (0, 0.016, 1)], 5), O.enamel('heart_red', '#b3122a'), 24, (sx * 0.595, 0.60, 0.096)))
    # the view
    im = Image.open(view).convert('RGB')
    h = round(im.height * 0.86)                             # not the near edge of the table
    w = round(h * 1.02 / 1.36)
    cx = round(im.width * float(os.environ.get('ROOM_AT', 0.5)))
    p = os.path.join(T.DRAWN, 'roomview.png')
    im.crop((cx - w // 2, 0, cx - w // 2 + w, h)).save(p)
    m = painted('roomview', p, 0.5, 0.0)
    N, L = m.node_tree.nodes, m.node_tree.links
    e = N.new('ShaderNodeEmission')
    e.inputs[1].default_value = 1.45
    L.new(next(n for n in N if n.type == 'TEX_IMAGE').outputs['Color'], e.inputs[0])
    L.new(e.outputs[0], N['Material Output'].inputs[0])
    obs.append(sheet('view', 1.02, 1.36, m, (0, 0.66, -0.06)))
    A = group('archway', obs, turn=(math.pi / 2, 0, 0))
    A.location = (0, 0, 0.10)
    # two steps
    st = O.enamel('step', '#0f4a34')
    for i, (w_, d_, z) in enumerate(((1.66, 0.62, 0.0), (1.52, 0.46, 0.055))):
        bench.box('step', (w_, d_, 0.055), (0, -0.04, z), st, 0.012)
        sweep('steprim', rounded(w_ + 0.004, d_ + 0.004, 0.012, 3), [(0.0, 0.040), (0.007, 0.043), (0.007, 0.050), (0.0, 0.053)], g, z).location = (0, -0.04, 0)
    return M.fit(6, 0, 0.98, (480, 480))


# ---------------------------------------------------------------- the finishing touches

def medal(power=0.62, front=60, low=1.6):
    """A gilt dish, dark inside, facing you."""
    O.light(power, front, low=low)
    g = T.gold()
    lac = stuff('dishlacquer', '#0a1511', 0.42, coat=0.35, coat_rough=0.22, spec=0.4)
    a = lathe('ring', turned([(0.905, -0.045, 1), (0.912, 0.018), (0.930, 0.030, 1), (0.944, 0.030, 1), (0.955, 0.058), (0.985, 0.066), (1.0, 0.035), (0.996, -0.03), (0.985, -0.06, 1), (0.90, -0.06, 1)], 6), g, 192)
    b = lathe('dish', turned([(0, -0.15, 1), (0.40, -0.145), (0.70, -0.115), (0.86, -0.060), (0.910, -0.02, 1)], 10), lac, 160)
    c = lathe('fine', turned([(0.836, -0.066, 1), (0.841, -0.052), (0.847, -0.052), (0.852, -0.060, 1)], 3), g, 160)
    e = group('medal', [a, b, c], turn=(math.pi / 2, 0, 0))
    return e


def facing(obs, at=(0, 0, 0), turn=0.0, tip=0.0, yaw=0.0, k=1.0):
    """Things laid out flat (x, y), stood up to face you."""
    e = group('facing', obs)
    e.rotation_euler = (Matrix.Rotation(yaw, 3, 'Z') @ Matrix.Rotation(math.pi / 2 - tip, 3, 'X') @ Matrix.Rotation(turn, 3, 'Z')).to_euler()
    e.location, e.scale = at, (k,) * 3
    return e


def dish_view():
    return M.fit(8, 0, 0.985, (360, 360))


def ellipse(a, b, n=160):
    return [(a * math.cos(2 * math.pi * i / n), b * math.sin(2 * math.pi * i / n)) for i in range(n)]


def jade_stone(name='cabochon'):
    return stuff(name, '#0f8a55', 0.14, 0.0, coat=1.0, coat_rough=0.03, spec=0.7)


def frame():
    """A portrait frame with Mei's own card portrait in it."""
    medal()
    g = T.gold()
    im = Image.open(os.path.join(SITE, 'cast', 'mei.webp')).convert('RGB').crop((128, 22, 446, 446))
    p = os.path.join(T.DRAWN, 'mei_oval.png')
    im.resize((636, 848), Image.LANCZOS).save(p)
    a, b = 0.435, 0.58
    E = ellipse(a, b)
    pic = mesh('portrait', [(x, y, 0.0) for x, y in E], [tuple(range(len(E)))], painted('mei', p, 0.4, 0.6, 0.30), False, [(x / a / 2 + 0.5, y / b / 2 + 0.5) for x, y in E])
    obs = [pic, sweep('moulding', E, [(-0.004, 0.0), (0.0, 0.030), (0.014, 0.036), (0.022, 0.022), (0.034, 0.030), (0.052, 0.068), (0.082, 0.080), (0.108, 0.062), (0.118, 0.026), (0.132, 0.026), (0.142, 0.010), (0.142, -0.04)], g)]
    n = 56
    for i in range(n):                                     # a string of beads inside the moulding
        t = 2 * math.pi * i / n
        obs.append(lathe('bead', turned([(0, -0.012, 1), (0.0125, 0), (0, 0.012, 1)], 4), g, 14, ((a + 0.027) * math.cos(t), (b + 0.027) * math.sin(t), 0.036)))
    for t in (90, 0, 180, 270):
        x, y = (a + 0.083) * math.cos(rad(t)), (b + 0.083) * math.sin(rad(t))
        big = 1.35 if t == 90 else 1.0
        obs.append(lathe('bezel', turned([(0, 0.0, 1), (0.066, 0.0, 1), (0.072, 0.012), (0.066, 0.030), (0.054, 0.034, 1), (0, 0.034, 1)], 4), g, 40, (x, y, 0.062)))
        c = lathe('stone', turned([(0, 0.044), (0.030, 0.036), (0.048, 0.016), (0.053, 0, 1)], 6), jade_stone(), 40, (x, y, 0.094))
        for o in obs[-1:] + [c]:
            o.scale = (big,) * 3
        obs.append(c)
    facing(obs, (0, -0.02, 0), tip=rad(2))
    return dish_view()


def avatar():
    """Evening dress: a silk bow tie and the club's cufflinks."""
    medal()
    m = O.silk('tie_silk', '#8c1026', '#ff8f7a')
    nu, nv = 64, 48
    V, F = [], []

    def lobe(s):
        o = len(V)
        for side in (1, -1):
            for i in range(nu + 1):
                u = i / nu
                h = 0.085 + 0.235 * (1 - (1 - u) ** 1.7) ** 0.9 - 0.012 * math.sin(math.pi * u)
                for j in range(nv + 1):
                    v = j / nv * 2 - 1
                    x = s * (0.045 + 0.60 * u + 0.030 * (1 - v * v) * u ** 3)
                    pinch = (1 - u) ** 1.6
                    fold = pinch * 0.034 * math.cos(v * 7.5) + 0.010 * (1 - u) * math.cos(v * 15 + 1)
                    puff = (0.045 + 0.075 * math.sin(math.pi * min(1, u * 1.12)) ** 0.8) * max(0.0, 1 - v ** 4) ** 0.5
                    V.append((x, v * h, side * (puff + fold * max(0.0, 1 - v ** 4))))
        w = nv + 1
        f = lambda k, i, j: o + k * (nu + 1) * w + i * w + j
        for i in range(nu):
            for j in range(nv):
                a = (f(0, i, j), f(0, i + 1, j), f(0, i + 1, j + 1), f(0, i, j + 1))
                b = (f(1, i, j), f(1, i, j + 1), f(1, i + 1, j + 1), f(1, i + 1, j))
                F.append(a if s > 0 else a[::-1])
                F.append(b if s > 0 else b[::-1])
        for j in range(nv):                                 # the end, sewn shut
            a = (f(0, nu, j), f(1, nu, j), f(1, nu, j + 1), f(0, nu, j + 1))
            F.append(a if s > 0 else a[::-1])
    for s in (1, -1):
        lobe(s)
    tie = mesh('tie', V, F, m, True)
    K, G = [], []
    a, b = 40, 28
    for i in range(b + 1):
        t = -math.pi / 2 + math.pi * i / b
        for j in range(a):
            q = 2 * math.pi * j / a
            c, s_ = math.cos(q), math.sin(q)
            e = lambda v, p: math.copysign(abs(v) ** p, v)
            x = 0.098 * e(math.cos(t), 0.55) * e(c, 0.75)
            z = 0.135 * e(math.cos(t), 0.55) * e(s_, 0.75)
            y = 0.128 * e(math.sin(t), 0.55)
            K.append((x + 0.008 * math.sin(y * 24), y, z + 0.008 * math.cos(x * 60) * (z > 0)))
    for i in range(b):
        for j in range(a):
            j2 = (j + 1) % a
            G.append((i * a + j, i * a + j2, (i + 1) * a + j2, (i + 1) * a + j))
    knot = mesh('knot', K, G, m, True)
    facing([tie, knot], (0, -0.16, 0.13), turn=rad(5), tip=rad(6))
    for x, z, y in ((-0.20, -0.46, 0.25), (0.20, -0.52, -0.2)):
        c = O.points_coin(0.150, 0.050)
        c.rotation_euler = (rad(84), 0, y)
        c.location = (x, -0.10, z)
    return dish_view()


def silk(path, w=2048, h=760):
    """Crimson silk with a plum branch in gold: across is along the fan, up is away from the rivet."""
    k = 2
    im = Image.new('RGB', (w * k, h * k), '#a01222')
    px = np.asarray(im, np.float32)
    v = np.linspace(1, 0, h * k)[:, None, None]
    im = Image.fromarray(np.clip(px * (0.62 + 0.50 * v), 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(im)
    gold, pale = '#f0be58', '#ffe6ab'
    rnd = np.random.default_rng(4)

    def branch(pts, w0, w1):
        q = spline([(x * k, y * k, 0) for x, y in pts], 26)
        for i, c in enumerate(q):
            r = (w0 + (w1 - w0) * i / len(q)) * k * (0.9 + 0.2 * rnd.random())
            d.ellipse([c[0] - r, c[1] - r, c[0] + r, c[1] + r], fill=gold)

    def blossom(x, y, r):
        x, y, r = x * k, y * k, r * k
        t0 = rnd.uniform(0, 6)
        for i in range(5):
            t = t0 + i * 2 * math.pi / 5
            cx, cy, q = x + 0.62 * r * math.cos(t), y + 0.62 * r * math.sin(t), 0.50 * r
            d.ellipse([cx - q, cy - q, cx + q, cy + q], fill=pale)
        d.ellipse([x - 0.30 * r, y - 0.30 * r, x + 0.30 * r, y + 0.30 * r], fill='#c8872a')

    branch([(130, 560), (420, 470), (700, 520), (1010, 400), (1330, 430), (1660, 270), (1910, 300)], 24, 7)
    branch([(560, 500), (650, 330), (820, 210)], 13, 5)
    branch([(1190, 420), (1290, 560), (1480, 600)], 12, 5)
    branch([(1500, 350), (1500, 210), (1600, 110)], 10, 4)
    for x, y, r in ((420, 440, 74), (640, 330, 66), (830, 200, 78), (1010, 372, 86), (1330, 560, 70), (1490, 600, 54), (1510, 205, 76), (1665, 262, 64), (1910, 300, 60), (230, 545, 50), (1230, 280, 40)):
        blossom(x, y, r)
    im.resize((w, h), Image.LANCZOS).save(path)
    return path


def accessory():
    """A red silk fan on gold ribs, and gold-rimmed glasses before it."""
    medal()
    g = T.gold()
    n, r0, r1, half = 22, 0.40, 1.02, rad(71)
    dip = lambda i: 0.020 if i % 2 else -0.020
    at = lambda i, r, z=0.0: Vector((r * math.sin(-half + 2 * half * i / n), r * math.cos(-half + 2 * half * i / n), dip(i) + z))
    m = painted('silkfan', silk(os.path.join(T.DRAWN, 'silkfan.png')), 0.42, 0.25)
    m.node_tree.nodes['Principled BSDF'].inputs['Sheen Weight'].default_value = 0.4
    row = (0.0, 0.33, 0.66, 1.0)
    V = [at(i, r0 + (r1 - r0) * q) for i in range(n + 1) for q in row]
    uv = [(i / n, q) for i in range(n + 1) for q in row]
    F = [(i * 4 + j, i * 4 + j + 1, i * 4 + j + 5, i * 4 + j + 4) for i in range(n) for j in range(3)]
    ob = [mesh('leaf', V, F, m, False, uv)]
    ob.append(tube('hem', [at(i, r1) for i in range(n + 1)], 0.017, g, 12))
    ob.append(tube('hem', [at(i, r0) for i in range(n + 1)], 0.009, g, 10))
    for i in range(1, n, 2):
        c, e = at(i, 0.0, 0.004) * 1, at(i, r0 + 0.02, 0.004)
        ob.append(tube('rib', [Vector((c.x, c.y, 0.012)), e], 0.013, g, 8))
    for i in (0, n):
        ob.append(tube('guard', [Vector((0, 0, 0.02)), at(i, r1 * 0.55, 0.012), at(i, r1 + 0.012, 0.012)], 0.026, g, 12))
    ob.append(lathe('rivet', turned([(0, 0.0, 1), (0.060, 0.0, 1), (0.062, 0.030), (0.044, 0.052), (0, 0.062, 1)], 5), g, 40, (0, 0, 0.01)))
    # a jade bead and a silk tassel on a cord from the rivet
    cord = stuff('cord', '#7d0d18', 0.7, sheen=0.5)
    ob.append(tube('cord', spline([(0, 0, 0.03), (0.030, -0.07, 0.05), (0.020, -0.14, 0.05), (0.015, -0.20, 0.05)], 10), 0.010, cord, 8))
    ob.append(lathe('bead', turned([(0, -0.048, 1), (0.034, -0.034), (0.048, 0), (0.034, 0.034), (0, 0.048, 1)], 6), jade_stone('beadjade'), 32, (0.015, -0.225, 0.05)))
    ob.append(lathe('cap', turned([(0, -0.022, 1), (0.030, -0.020, 1), (0.034, 0.0), (0.024, 0.018), (0, 0.022, 1)], 4), g, 28, (0.015, -0.290, 0.05)))
    ob[-1].rotation_euler = (-math.pi / 2, 0, 0)
    rnd = np.random.default_rng(8)
    for i in range(70):
        t, q = rnd.uniform(0, 2 * math.pi), 0.026 * math.sqrt(rnd.random())
        x, z = q * math.cos(t), q * math.sin(t)
        ob.append(tube('thread', [(0.015 + x, -0.300, 0.05 + z), (0.015 + 1.5 * x, -0.40, 0.05 + 1.3 * z), (0.018 + 1.7 * x + rnd.normal(0, 0.004), -0.50 - 0.02 * rnd.random(), 0.05 + 1.3 * z)], 0.0042, cord, 4))
    facing(ob, (0.03, -0.12, -0.27), turn=rad(-7), tip=rad(6), k=0.86)
    return dish_view()


def win():
    """A winning tile, and the gold that runs round it."""
    medal()
    S = M.Set()
    o = S.tile(M.GREEN)
    o.scale = (1.95,) * 3
    o.rotation_euler = (Matrix.Rotation(rad(-16), 3, 'Z') @ Matrix.Rotation(math.pi / 2 - rad(8), 3, 'X') @ Matrix.Rotation(rad(-7), 3, 'Z')).to_euler()
    o.location = (0, -0.26, 0)
    lit = glowing('trail', '#ffc861', 2.4)
    for tx, ty, a0, R, r in ((62, 24, 0.4, 0.70, 0.030), (70, -34, 2.6, 0.66, 0.024), (30, 8, 4.4, 0.74, 0.016)):
        T_ = Matrix.Rotation(rad(ty), 3, 'Y') @ Matrix.Rotation(rad(tx), 3, 'X') @ Matrix.Rotation(a0, 3, 'Z')
        n = 150
        P = [T_ @ Vector((R * math.cos(t), 0.42 * math.sin(t), 0.05 * math.sin(2 * t))) + Vector((0, -0.30, 0)) for t in (1.78 * math.pi * i / n for i in range(n + 1))]
        tube('trail', P, r, lit, 12, taper=[0.12 + 0.88 * (i / n) ** 0.9 for i in range(n + 1)])
        lathe('spark', turned([(0, -0.034, 1), (0.034, 0), (0, 0.034, 1)], 5), glowing('sparkhead', '#fff0c4', 5.0), 20, P[-1])
    rnd = np.random.default_rng(5)
    for i in range(26):
        a, q = rnd.uniform(0, 2 * math.pi), rnd.uniform(0.42, 0.78)
        s = 0.008 + 0.016 * rnd.random() ** 2
        p = (q * math.cos(a), -0.12 - 0.3 * rnd.random(), q * math.sin(a))
        lathe('dust', turned([(0, -s, 1), (s, 0), (0, s, 1)], 3), glowing('dust', '#ffd98a', 3.4), 12, p)
    return dish_view()


def flame_mesh(at, h=0.34, r=0.085):
    """A flame: blue at the foot, bright at the heart, amber to the tip, soft at the edge."""
    m = bpy.data.materials.new('flame_')
    m.use_nodes = True
    N, L = m.node_tree.nodes, m.node_tree.links
    N.clear()
    o, e, tr, mix, lw, ramp, tc, sep, cut, dim = (N.new('ShaderNode' + s) for s in ('OutputMaterial', 'Emission', 'BsdfTransparent', 'MixShader', 'LayerWeight', 'ValToRGB', 'TexCoord', 'SeparateXYZ', 'MapRange', 'MapRange'))
    lw.inputs[0].default_value = 0.5
    c = ramp.color_ramp.elements
    c[0].position, c[0].color = 0.0, (0.10, 0.12, 0.60, 1)
    c[1].position, c[1].color = 1.0, (0.90, 0.13, 0.01, 1)
    for p, q in ((0.10, (0.90, 0.34, 0.05, 1)), (0.30, (1.0, 0.66, 0.16, 1)), (0.60, (1.0, 0.47, 0.05, 1))):
        c.new(p).color = q
    L.new(tc.outputs['Generated'], sep.inputs[0])
    L.new(sep.outputs['Z'], ramp.inputs[0])
    L.new(ramp.outputs[0], e.inputs[0])
    dim.inputs['From Min'].default_value, dim.inputs['From Max'].default_value = 0.0, 0.75      # hotter in the middle than at the edge
    dim.inputs['To Min'].default_value, dim.inputs['To Max'].default_value = 0.95, 0.42
    L.new(lw.outputs['Facing'], dim.inputs['Value'])
    L.new(dim.outputs[0], e.inputs[1])
    cut.inputs['From Min'].default_value, cut.inputs['From Max'].default_value = 0.62, 1.0
    L.new(lw.outputs['Facing'], cut.inputs['Value'])
    for a, b in ((cut.outputs[0], mix.inputs[0]), (e.outputs[0], mix.inputs[1]), (tr.outputs[0], mix.inputs[2]), (mix.outputs[0], o.inputs[0])):
        L.new(a, b)
    f = lathe('flame_', turned([(0, 0, 1), (r * 0.72, h * 0.10), (r, h * 0.27), (r * 0.78, h * 0.52), (r * 0.34, h * 0.80), (0, h, 1)], 12), m, 48, at)
    f.visible_shadow = False
    d = bpy.data.lights.new('flamelight', 'POINT')
    d.energy, d.color, d.shadow_soft_size = 14, (1, 0.55, 0.20), 0.05
    q = link(bpy.data.objects.new('flamelight', d))
    q.location = Vector(at) + Vector((0, -0.05, h * 0.5))
    return f


def effect():
    """Candlelight: a brass diya with its flame, and marigolds round it."""
    medal(0.5)
    g = T.gold()
    # the bowl, drawn out to a lip on one side
    prof = turned([(0, 0, 1), (0.16, 0.0, 1), (0.17, 0.015), (0.115, 0.055), (0.20, 0.085), (0.33, 0.165), (0.395, 0.262), (0.405, 0.290), (0.385, 0.296), (0.365, 0.262), (0.29, 0.185), (0.15, 0.125), (0, 0.112, 1)], 7)
    bowl = lathe('diya', prof, g, 144)
    for v in bowl.data.vertices:
        a = math.atan2(v.co.y, v.co.x)
        lip = math.exp(-((math.remainder(a, 2 * math.pi)) / 0.42) ** 2) * max(0, min(1, (v.co.z - 0.06) / 0.2))
        v.co.x += lip * 0.17
        v.co.z += lip * 0.030
        v.co.y *= 1 - 0.30 * lip
    oil = lathe('ghee', [(0, 0.222), (0.325, 0.222)], stuff('ghee', '#a8660f', 0.06, coat=1.0, coat_rough=0.02), 96)
    d = group('diya_', [bowl, oil], (-0.02, -0.34, -0.36), (0, 0, rad(-28)))
    bpy.context.view_layer.update()
    tip = d.matrix_world @ Vector((0.475, 0, 0.300))
    tube('wick', spline([d.matrix_world @ Vector((0.20, 0, 0.225)), d.matrix_world @ Vector((0.38, 0, 0.275)), tip, tip + Vector((0.02, 0, 0.05))], 8), 0.021, stuff('cotton', '#e8d3a8', 0.9), 12)
    flame_mesh(tip + Vector((0.02, 0, 0.012)), 0.46, 0.105)
    for x, z, k, c in ((-0.46, -0.44, 0.165, '#ff8c0a'), (-0.655, -0.20, 0.125, '#ffb014'), (0.40, -0.54, 0.150, '#ffab12'), (-0.02, -0.665, 0.150, '#fb6a08')):
        marigold((x, -0.30, z), k, c)
    return dish_view()


def marigold(at, r, color):
    """A marigold's head: a full dome of small ruffled petals, the way they are strung for a doorway."""
    rnd = np.random.default_rng(int(abs(at[0] * 1000)) + 3)
    m = bpy.data.materials.get('mari' + color) or stuff('mari' + color, color, 0.62, sheen=0.5, sheen_tint='#ffe08a', sss=0.35, sss_radius=(1, 0.45, 0.10), sss_scale=0.03)
    V, F = [], []
    n = 150
    for i in range(n):
        z = 1 - 1.12 * (i + 0.5) / n
        t = i * math.pi * (3 - math.sqrt(5)) + rnd.normal(0, 0.10)
        q = math.sqrt(max(0, 1 - z * z))
        d = Vector((q * math.cos(t), q * math.sin(t), z * 0.72 + 0.10)).normalized()
        side = d.cross(Vector((0, 0, 1))).normalized() if q > 0.05 else Vector((1, 0, 0))
        side = (Matrix.Rotation(rnd.normal(0, 0.5), 3, d) @ side)
        lift = d.cross(side)
        L_, w = r * (0.42 + 0.10 * rnd.random()), r * (0.20 + 0.05 * rnd.random())
        o = len(V)
        for u, k in ((0.0, 0.35), (0.5, 0.85), (0.85, 1.0), (1.0, 0.72)):
            c = d * (r * 0.58 + L_ * u) + lift * (0.10 * r * u * u)
            for j in (-1, -0.5, 0, 0.5, 1):
                V.append(c + side * (w * k * j) + d * (-abs(j) * 0.05 * r) + lift * (0.035 * r * u * math.sin(j * 9 + i)))
        for a_ in range(3):
            for j in range(4):
                F.append((o + a_ * 5 + j, o + (a_ + 1) * 5 + j, o + (a_ + 1) * 5 + j + 1, o + a_ * 5 + j + 1))
    ob = mesh('marigold', V, F, m, True)
    ob.location = at
    ob.rotation_euler = (rad(58), 0, 0)
    return ob


def sound():
    """A brass bell, rung."""
    medal()
    g = T.gold()
    prof = turned([(0, 0.0, 1), (0.385, 0.0, 1), (0.405, 0.022), (0.385, 0.060), (0.330, 0.125), (0.285, 0.240), (0.262, 0.400), (0.235, 0.520), (0.170, 0.605), (0.075, 0.645), (0.050, 0.660, 1), (0.050, 0.690, 1), (0, 0.690, 1)], 9)
    obs = [lathe('bell', prof, g, 160)]
    for z, r in ((0.130, 0.327), (0.168, 0.309), (0.470, 0.249)):
        obs.append(tube('band', [(r * 1.005 * math.cos(a), r * 1.005 * math.sin(a), z) for a in (2 * math.pi * i / 120 for i in range(120))], 0.011, g, 12, True))
    obs.append(tube('loop', [(0.075 * math.cos(a), 0, 0.755 + 0.075 * math.sin(a)) for a in (2 * math.pi * i / 60 for i in range(60))], 0.023, g, 16, True))
    obs.append(lathe('clapper', turned([(0, -0.115, 1), (0.062, -0.085), (0.075, -0.045), (0.050, 0.0), (0.02, 0.02, 1)], 6), g, 40))
    e = group('bell_', obs)
    e.rotation_euler = (0, rad(13), 0)
    e.location = (-0.075, -0.42, -0.36)
    lit = glowing('ring_', '#ffcf73', 1.5)
    for s in (-1, 1):
        for i, r in enumerate((0.52, 0.63, 0.74)):
            w = rad(30 - 2 * i)
            tube('wave', [(s * r * math.cos(t) * 1.0, -0.13, r * math.sin(t) - 0.02) for t in (-w + 2 * w * j / 40 for j in range(41))], 0.016 - 0.003 * i, lit, 10, taper=[0.25 + 0.75 * math.sin(math.pi * j / 40) for j in range(41)])
    return dish_view()


SCENES = {**{f'num-{f.__name__}': f for f in (variations, destinations, tilesets, rooms)},
          'det-frame': frame, 'det-avatar': avatar, 'det-accessory': accessory, 'det-winAnimation': win, 'det-tableEffect': effect, 'det-sound': sound}


if __name__ == '__main__':
    import sys
    M.look(SCENES, sys.argv[1:])
