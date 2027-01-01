"""What stands on the club's tables in the website's scenes. Each function returns the empties that carry its pieces."""
import math
import os
import random
import sys

import bpy
import numpy as np
from mathutils import Euler, Matrix, Vector

from bench import *   # noqa: F401,F403
from bench import MM, ROOT, _made

DRAWN = os.environ.get('DRAWN', '/tmp/s4/drawn')    # pictures drawn here for the pieces
os.makedirs(DRAWN, exist_ok=True)
sys.path.insert(0, os.path.join(ROOT, 'scripts', 'tiles'))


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


# ------------------------------------------------------------ the tablet, and what it stands on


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
