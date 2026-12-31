"""The small pieces: the four rewards of Play for It on their gilt stands, and the four signs of The Club.

One bench and one light for all of them. Deep colours (emerald, crimson, night blue) and gold: nothing here is a sheet
of white. Rendered by render.py like the scenes: points, stamps, season, purse, ratings, seasons, tournaments, clubs.
"""
import math
import os
import random

import bmesh
import bpy
import numpy as np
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


def perforated(w, h, nx, ny, r):
    """A postage stamp's edge: round bites out of each side, whole teeth at the corners."""
    out = []
    for (ax, ay), (bx, by), n in (((-1, -1), (1, -1), nx), ((1, -1), (1, 1), ny), ((1, 1), (-1, 1), nx), ((-1, 1), (-1, -1), ny)):
        a, b = Vector((ax * w / 2, ay * h / 2)), Vector((bx * w / 2, by * h / 2))
        d = (b - a).normalized()
        inw = Vector((-d.y, d.x))
        L = (b - a).length
        out.append(tuple(a))
        for i in range(n):
            c = a + d * (L * (i + 0.5) / n)
            for k in range(9):
                t = math.pi * k / 8
                q = c - d * r * math.cos(t) + inw * r * math.sin(t)
                out.append((q.x, q.y))
    return out


def arch(d, x, y, w, h, t):
    """A window with a round, slightly pointed head: x is its middle, y its sill."""
    r = w / 2
    pts = [(x - r, y), (x - r, y - h + r)]
    for i in range(13):
        a = math.pi * (1 - i / 12)
        pts.append((x + r * math.cos(a), y - h + r - r * math.sin(a) * 1.16 - (r * 0.18 if i == 6 else 0)))
    pts += [(x + r, y - h + r), (x + r, y)]
    d.line(pts + [pts[0]], fill=255, width=int(t), joint='curve')


def rays(d, w, h, cx, cy, n, t, r0):
    for i in range(n):
        a = 2 * math.pi * i / n
        d.line([(cx + math.cos(a) * r0, cy + math.sin(a) * r0), (cx + math.cos(a) * w * 2, cy + math.sin(a) * w * 2)], fill=105, width=int(t))


def frame(d, w, h):
    d.rectangle([w * 0.045, h * 0.036, w * 0.955, h * 0.964], outline=255, width=int(w * 0.012))
    d.rectangle([w * 0.072, h * 0.058, w * 0.928, h * 0.942], outline=255, width=int(w * 0.005))


def palace(d, w, h):
    """Jaipur: the Palace of Winds, tier on tier of little windows."""
    rays(d, w, h, w * 0.5, h * 0.30, 72, w * 0.004, w * 0.30)
    d.rectangle([w * 0.072, h * 0.80, w * 0.928, h * 0.942], fill=0)
    frame(d, w, h)
    y, tiers = h * 0.80, ((9, 0.150), (9, 0.125), (7, 0.115), (5, 0.105), (3, 0.100))
    for k, (n, th) in enumerate(tiers):
        W, H = w * 0.0865 * n, h * th
        x0 = w / 2 - W / 2
        d.rectangle([x0, y - H, x0 + W, y], fill=0)
        d.line([(x0 - w * 0.012, y), (x0 + W + w * 0.012, y)], fill=255, width=int(w * 0.011))
        for i in range(n):
            x = x0 + W * (i + 0.5) / n
            arch(d, x, y - H * 0.14, w * 0.054, H * 0.66, w * 0.0075)
            d.line([(x, y - H * 0.14), (x, y - H * 0.55)], fill=255, width=int(w * 0.004))
        up = tiers[k + 1][0] if k < 4 else 0
        for i in range(n):                               # little domes over the windows that stand clear of the next tier
            if abs(i - (n - 1) / 2) > up / 2 - 0.6 or not up:
                x = x0 + W * (i + 0.5) / n
                q = w * 0.030
                d.pieslice([x - q, y - H - q * 0.95, x + q, y - H + q * 0.95], 180, 360, fill=255)
                d.line([(x, y - H - q * 0.9), (x, y - H - q * 1.75)], fill=255, width=int(w * 0.006))
        y -= H
    for i in range(3):
        d.line([(w * (0.12 + 0.05 * i), h * (0.835 + 0.026 * i)), (w * (0.88 - 0.05 * i), h * (0.835 + 0.026 * i))], fill=255, width=int(w * 0.006))


def pagoda(d, w, h):
    """Tokyo: a pagoda under the moon."""
    d.ellipse([w * 0.56, h * 0.10, w * 0.84, h * 0.10 + w * 0.28], fill=255)
    for i in range(9):                                     # a slope of mist
        d.arc([w * (-0.5 + 0.11 * i), h * (0.70 + 0.012 * i), w * (0.9 + 0.11 * i), h * (1.25 + 0.012 * i)], 200, 340, fill=110, width=int(w * 0.005))
    cx, y = w * 0.43, h * 0.875
    for k in range(5):
        W, H = w * (0.40 - 0.052 * k), h * (0.105 - 0.004 * k)
        d.rectangle([cx - W * 0.36, y - H, cx + W * 0.36, y], fill=0, outline=255, width=int(w * 0.007))
        for q in (-0.2, 0, 0.2):
            d.line([(cx + W * q, y), (cx + W * q, y - H * 0.7)], fill=255, width=int(w * 0.005))
        t = y - H
        eave = [(cx - W * 0.74, t + h * 0.004), (cx - W * 0.60, t - h * 0.004), (cx - W * 0.30, t - h * 0.026), (cx, t - h * 0.034), (cx + W * 0.30, t - h * 0.026), (cx + W * 0.60, t - h * 0.004), (cx + W * 0.74, t + h * 0.004),
                (cx + W * 0.60, t + h * 0.014), (cx - W * 0.60, t + h * 0.014)]
        d.polygon(eave, fill=255)
        y = t - h * 0.026
    d.line([(cx, y), (cx, y - h * 0.10)], fill=255, width=int(w * 0.010))
    for i in range(4):
        d.line([(cx - w * 0.020, y - h * (0.025 + 0.018 * i)), (cx + w * 0.020, y - h * (0.025 + 0.018 * i))], fill=255, width=int(w * 0.006))
    d.rectangle([w * 0.072, h * 0.875, w * 0.928, h * 0.888], fill=255)
    frame(d, w, h)


def skyline(d, w, h):
    """Dubai: the tall spire, a wind tower and a dhow."""
    for i in range(11):
        y = h * (0.80 + 0.013 * i)
        d.line([(w * 0.08, y), (w * 0.92, y)], fill=120, width=int(w * 0.004))
    base = h * 0.79
    for x, ww, hh in ((0.18, 0.09, 0.20), (0.29, 0.07, 0.31), (0.72, 0.08, 0.27), (0.82, 0.09, 0.17)):
        d.rectangle([w * (x - ww / 2), base - h * hh, w * (x + ww / 2), base], fill=0, outline=255, width=int(w * 0.007))
        for k in range(1, int(hh * 30)):
            d.line([(w * (x - ww / 2), base - h * k / 30), (w * (x + ww / 2), base - h * k / 30)], fill=170, width=int(w * 0.003))
    for a, b, c in ((0.090, 0.0, 0.26), (0.066, 0.26, 0.43), (0.044, 0.43, 0.56), (0.024, 0.56, 0.66), (0.010, 0.66, 0.74)):
        d.rectangle([w * (0.5 - a), base - h * c, w * (0.5 + a), base - h * b], fill=255)
        d.line([(w * 0.5, base - h * b), (w * 0.5, base - h * c)], fill=0, width=int(w * 0.006))
    q = [(0.36, 0.905), (0.40, 0.935), (0.60, 0.935), (0.68, 0.895)]
    d.rectangle([w * 0.33, h * 0.80, w * 0.70, h * 0.925], fill=0)
    d.polygon([(w * x, h * y) for x, y in q], fill=255)
    d.polygon([(w * 0.50, h * 0.805), (w * 0.62, h * 0.890), (w * 0.43, h * 0.890)], fill=255)
    frame(d, w, h)


def stamp(name, color, draw, w=0.86, h=1.12):
    g = T.gold()
    m = enamel('enamel_' + name, color)
    if not m.get('drawn'):
        T.gilded(m, drawing('stamp-' + name, 900, round(900 * h / w), draw), '#eab74f', 'EXTEND', 0.24)
        m['drawn'] = 1
    body = slab('stampbody', perforated(w, h, 11, 14, w / 11 * 0.27), 0, 0.030, g, 0.006, 3)
    fw, fh = w * 0.845, h * 0.88
    field = slab('stampfield', rounded(fw, fh, 0.012, 3), 0.028, 0.040, m, 0.004, 2)
    T.flat_uv(field, -fw / 2, -fh / 2, fw, fh)
    return group('stamp_' + name, [body, field])


def stamps():
    """World Tour stamps: three cities in enamel, each let into a gold plate with a stamp's edge."""
    light()
    S, z = stand()
    for name, col, draw, at, yaw, roll in (('tokyo', '#0b4a38', pagoda, (-0.34, 0.30, z + 0.60), 10, 15), ('dubai', '#12285a', skyline, (0.38, 0.24, z + 0.59), -8, -13), ('jaipur', '#8c1420', palace, (0.02, -0.18, z + 0.575), 0, 1.5)):
        o = stamp(name, col, draw)
        o.location = at
        o.rotation_euler = (Matrix.Rotation(math.radians(yaw), 3, 'Z') @ Matrix.Rotation(math.radians(80), 3, 'X') @ Matrix.Rotation(math.radians(roll), 3, 'Z')).to_euler()
    # a gold foot each stands in
    foot = slab('slot', rounded(1.02, 0.16, 0.08, 10), 0, 0.055, T.gold(), 0.02, 4)
    foot.location = (0.02, -0.17, z)
    return pose()


def blossom_mark(path):
    import art as A
    from kit import Plate
    P = Plate()
    A.plum(P, False)
    a = np.any(list(P.masks().values()), 0)
    ys, xs = np.where(a.any(1))[0], np.where(a.any(0))[0]
    return Image.fromarray((a[ys[0]:ys[-1] + 1, xs[0]:xs[-1] + 1] * 255).astype(np.uint8))


def season():
    """The season's track: twenty places on an emerald board, eight already won. No paper, no white."""
    light()
    S, z = stand()
    g = T.gold()
    w, h = 1.56, 1.16
    m = T.lacquer('#0b4030', 'lac_board')
    if not m.get('drawn'):
        spray = blossom_mark(None)

        def draw(d, W, H):
            im = d._image
            bh = int(H * 0.255)
            q = spray.resize((int(spray.width * bh / spray.height), bh), Image.LANCZOS)
            im.paste(255, (int(W * 0.945 - q.width), int(H * 0.045)), q)
            d.rectangle([W * 0.030, H * 0.040, W * 0.970, H * 0.960], outline=255, width=int(W * 0.0045))
            clover(d, W * 0.125, H * 0.165, W * 0.058, W * 0.0062)
            for i in range(3):                              # a heading, as a jeweller would engrave one
                d.line([(W * 0.215, H * (0.125 + 0.042 * i)), (W * (0.56 - 0.07 * i), H * (0.125 + 0.042 * i))], fill=255, width=int(W * (0.007 if i == 0 else 0.0035)))
        T.gilded(m, drawing('season', 1400, round(1400 * h / w), draw), '#e9b54c', 'EXTEND', 0.25)
        m['drawn'] = 1
    board = slab('board', rounded(w, h, 0.055, 8), 0, 0.055, m, 0.014, 4)
    T.flat_uv(board, -w / 2, -h / 2, w, h)
    rim = sweep('boardrim', rounded(w + 0.012, h + 0.012, 0.060, 8), [(-0.022, 0.054), (-0.016, 0.072), (0.004, 0.078), (0.022, 0.066), (0.028, 0.030), (0.020, -0.006), (-0.004, -0.012)], g)
    parts = [board, rim]
    ruby, jade_, sapphire = enamel('ruby', '#a50f24'), enamel('jadeite', '#1d8f62'), enamel('sapphire', '#1c3f9a')
    empty = stuff('well', '#04140e', 0.35, coat=0.6)
    for i in range(20):
        r, c = divmod(i, 5)
        x, y = -w / 2 + w * (0.135 + 0.1825 * c), h / 2 - h * (0.395 + 0.153 * r)
        big = i + 1 in (5, 10, 20)
        q = 0.078 if big else 0.060
        ring = lathe('setring', turned([(q * 0.80, 0.0, 1), (q * 0.82, 0.020), (q * 0.94, 0.030), (q * 1.06, 0.020), (q * 1.10, 0.0, 1)], 4), g, 48)
        parts.append(ring)
        ring.location = (x, y, 0.054)
        if big:
            stone = lathe('stone', turned([(0, 0.058), (q * 0.42, 0.050), (q * 0.72, 0.028), (q * 0.82, 0.006, 1)], 6), {5: ruby, 10: sapphire, 20: jade_}[i + 1], 48)
        elif i < 8:
            stone = lathe('stone', turned([(0, 0.040), (q * 0.45, 0.035), (q * 0.76, 0.018), (q * 0.84, 0.002, 1)], 6), g, 48)
        else:
            stone = lathe('stone', [(0, 0.003), (q * 0.84, 0.003)], empty, 32)
        stone.location = (x, y, 0.054)
        parts.append(stone)
    for x in (-0.46, 0.46):                                 # the rings it turns on
        o = tube('binder', [(x, h / 2 - 0.045 + 0.075 * math.cos(2 * math.pi * i / 40), 0.03 + 0.085 * math.sin(2 * math.pi * i / 40)) for i in range(40)], 0.0135, g, 12, True)
        parts.append(o)
    B = group('board_', parts)
    B.location = (0.0, -0.10, z + h / 2 * math.cos(math.radians(15)) + 0.035)
    B.rotation_euler = (math.radians(75), 0, math.radians(-7))
    prop = tube('prop', [(0.02, 0.10, z + 1.02), (0.10, 0.66, z + 0.02)], 0.026, g, 14)
    ledge = slab('ledge_', rounded(1.36, 0.17, 0.05, 8), 0, 0.05, g, 0.016, 4)
    ledge.location, ledge.rotation_euler = (0.0, -0.17, z), (0, 0, math.radians(-7))
    return pose()


def pouch(R=0.56, seg=288, rows=150):
    """A potli: a drawstring purse of crimson silk, gathered at the neck, its border worked in gold thread."""
    m = silk('silk_red', '#8a0f22', '#ff7a6a')
    if not m.get('drawn'):
        spray = blossom_mark(None)

        def draw(d, W, H):
            for y, t in ((0.30, 0.012), (0.36, 0.005), (0.655, 0.006), (0.715, 0.014)):
                d.rectangle([0, H * (y - t / 2), W, H * (y + t / 2)], fill=255)
            n = 24
            for i in range(n):                              # a lotus border between two lines
                x = W * (i + 0.5) / n
                for k in (-1, 0, 1):
                    a = k * 0.62
                    p = [(x, H * 0.352)]
                    for q in range(9):
                        t = q / 8
                        L, B = H * 0.046, W / n * 0.13
                        px, py = B * math.sin(math.pi * t), -L * t
                        p.append((x + px * math.cos(a) - py * math.sin(a), H * 0.352 + px * math.sin(a) + py * math.cos(a)))
                    for q in range(9):
                        t = 1 - q / 8
                        px, py = -W / n * 0.13 * math.sin(math.pi * t), -H * 0.046 * t
                        p.append((x + px * math.cos(a) - py * math.sin(a), H * 0.352 + px * math.sin(a) + py * math.cos(a)))
                    d.polygon(p, fill=255)
            for i in range(10):                             # small flowers over the body
                for r in range(3):
                    x, y = W * (i + 0.5 * (r % 2) + 0.25) / 10, H * (0.43 + 0.085 * r)
                    q = W * 0.0052
                    for k in range(5):
                        a = 2 * math.pi * k / 5 - 1.57
                        d.ellipse([x + math.cos(a) * q * 1.5 - q, y + math.sin(a) * q * 1.5 - q, x + math.cos(a) * q * 1.5 + q, y + math.sin(a) * q * 1.5 + q], fill=255)
            d._image.paste(0, (0, 0, 1, 1))
        T.gilded(m, drawing('pouch', 2400, 1200, draw), '#e8b348', 'REPEAT', 0.34)
        m['drawn'] = 1
    prof = turned([(0, 0.012, 1), (0.30, 0.0), (0.72, 0.045), (0.96, 0.22), (1.0, 0.48), (0.90, 0.80), (0.66, 1.08), (0.40, 1.28), (0.255, 1.40), (0.235, 1.47), (0.30, 1.56), (0.47, 1.68), (0.60, 1.78), (0.615, 1.815)], 11)
    prof = [prof[round(i * (len(prof) - 1) / (rows - 1))] for i in range(rows)]
    V, UV, F = [], [], []
    rnd = random.Random(5)
    wob = [(k, rnd.uniform(0, 6.28), rnd.uniform(0.3, 1)) for k in (2, 3, 5)]
    for j, (r, y) in enumerate(prof):
        t = y / 1.815
        pl = 0.010 + 0.105 * max(0.0, (t - 0.40) / 0.36) ** 1.5 if t < 0.76 else 0.115 + 0.035 * (t - 0.76) / 0.24
        for i in range(seg + 1):
            a = 2 * math.pi * i / seg
            f = 0.62 * math.cos(17 * a + 0.8 * math.sin(3 * a)) + 0.38 * math.cos(29 * a + 1.1)
            s = sum(q * math.cos(k * a + p) for k, p, q in wob) * 0.010 * math.sin(math.pi * min(1, t * 1.2))
            q = r * (1 + pl * f + s)
            V.append((q * R * math.cos(a), q * R * math.sin(a), y * R + (0.020 * f * R if t > 0.86 else 0)))
            UV.append((i / seg, t))
    for j in range(rows - 1):
        for i in range(seg):
            n = seg + 1
            F.append((j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i))
    ob = mesh('pouch', V, F, m, True, UV)
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(ob.data)
    bm.free()
    so = ob.modifiers.new('cloth', 'SOLIDIFY')
    so.thickness, so.offset = 0.010, -1
    return ob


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


def purse():
    """Buying Jong Points: a silk purse with a few coins out of it."""
    light()
    S, z = stand()
    P = pouch()
    P.location, P.rotation_euler = (-0.06, 0.16, z), (0, 0, 0.35)
    g = T.gold()
    y = 1.43 * 0.56 + z
    ring_ = [(-0.06 + 0.150 * math.cos(a), 0.16 + 0.150 * math.sin(a), y + 0.008 * math.sin(3 * a)) for a in (2 * math.pi * i / 90 for i in range(91))]
    for dz in (-0.018, 0.016):
        cord('cord', [(x, yy, zz + dz) for x, yy, zz in ring_], 0.0135, g, 22)
    for pts, k in (([(0.02, 0.02, y), (0.16, -0.12, y - 0.02), (0.30, -0.27, y - 0.16), (0.36, -0.34, y - 0.33)], 1.35), ([(-0.02, 0.01, y), (0.02, -0.16, y - 0.01), (0.06, -0.36, y - 0.17), (0.075, -0.435, y - 0.40)], 1.35)):
        cord('tie', spline(pts, 16), 0.0105, g, 12)
        tassel(pts[-1], k)
    c = points_coin(0.30, 0.066)
    c.location, c.rotation_euler = (0.53, -0.18, z + 0.31), (math.radians(74), 0, math.radians(3))
    for x, yy, i, a in ((-0.56, -0.42, 0, 0.4), (-0.55, -0.43, 1, 1.4), (-0.30, -0.66, 0, 2.2), (0.56, -0.47, 0, 0.9), (0.20, -0.70, 0, 0.1)):
        o = again(c)
        o.location, o.rotation_euler = (x, yy, z + i * 0.068), (0, 0, a)
    return pose()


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


SCENES = {f.__name__: f for f in (points, stamps, season, purse, ratings, seasons, tournaments, clubs)}
