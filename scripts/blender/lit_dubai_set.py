"""The desert pavilion's own furniture (see lit_set.py): a cedar chair whose back is a keel arch filled with a lattice of
stars; an eight-sided table on arches, its top inlaid with a wheel of mother of pearl; tea with milk and cardamom from a tall
brass pot, honeyed dumplings, a bar of pistachio chocolate broken open; and a drop of beaten brass pierced with stars.
"""
import math
import random

import numpy as np
from mathutils import Vector

import dubai_art
from lit_dubai import keel
from lit_gulf import pierced
from lit_kit import FLOOR_Y, M, X, Build
from lit_parts import tassel
from lit_rooms import round_
from lit_set import AT, SIDE_D, SIDE_T, Bench, beam, board, corners, curve, disc, horn, printed, quilt, turned

ART = dubai_art.layout()[2]
CEDAR = M('timber', '#8e5232', 0.62)
DEEP = M('timber', '#6a3a24', 0.7)
SHADE = M('timber', '#3a2016', 0.9)
GOLD = M('plain', '#d8ab50', 0.26, 1.0)
BRASS = M('plain', '#c79a4c', 0.24, 1.0)
WORN = M('plain', '#8f6426', 0.5, 1.0)
IVORY = M('plain', '#eee2c8', 0.22)
PEARL = M('plain', '#cfdfda', 0.14)
TEAL = M('plain', '#0f5c62', 0.24)
RUST = M('plain', '#a4462a', 0.26)
VELVET = M('plain', '#0d4d55', 0.95)
SAFFRON = M('plain', '#c9771c', 0.95)
CORD = M('plain', '#e0a23a', 0.7)
CHINA = M('plain', '#f7f2e6', 0.12)
KARAK = M('plain', '#b9753c', 0.08)


def inside(p, poly):
    hit = False
    for (x0, y0), (x1, y1) in zip(poly, poly[1:] + poly[:1]):
        if (y0 > p[1]) != (y1 > p[1]) and p[0] < x0 + (p[1] - y0) * (x1 - x0) / (y1 - y0):
            hit = not hit
    return hit


def trimmed(a, b, poly):
    """The parts of a straight bar from `a` to `b` that lie inside an outline."""
    cuts = [0.0, 1.0]
    d = (b[0] - a[0], b[1] - a[1])
    for p, q in zip(poly, poly[1:] + poly[:1]):
        e = (q[0] - p[0], q[1] - p[1])
        k = d[0] * e[1] - d[1] * e[0]
        if abs(k) > 1e-12:
            t = ((p[0] - a[0]) * e[1] - (p[1] - a[1]) * e[0]) / k
            u = ((p[0] - a[0]) * d[1] - (p[1] - a[1]) * d[0]) / k
            if 0 < t < 1 and 0 <= u <= 1:
                cuts.append(t)
    cuts.sort()
    at = lambda t: (a[0] + d[0] * t, a[1] + d[1] * t)
    return [(at(s), at(t)) for s, t in zip(cuts, cuts[1:]) if t - s > 1e-3 and inside(at((s + t) / 2), poly)]


def stars(B, m, V, poly, s, cx, cy, w, deep, stud):
    """A lattice of eight-pointed stars, `s` from one to the next, cut to an outline: square rods, a gilt stud where stars meet."""
    a = s / (2 * math.sqrt(2))
    v = a * (math.sqrt(2) - 1)
    tips = [(s / 2 * math.cos(i * math.pi / 4), s / 2 * math.sin(i * math.pi / 4)) for i in range(8)]
    dents = [(math.hypot(a, v) * math.cos((i + 0.5) * math.pi / 4), math.hypot(a, v) * math.sin((i + 0.5) * math.pi / 4)) for i in range(8)]
    seen = set()
    for i in range(-4, 5):
        for j in range(-6, 7):
            ox, oy = cx + i * s, cy + j * s
            for k in range(8):
                for q in (dents[k], dents[k - 1]):
                    p = (ox + tips[k][0], oy + tips[k][1])
                    for (x0, y0), (x1, y1) in trimmed(p, (ox + q[0], oy + q[1]), poly):
                        n = Vector((-(y1 - y0), x1 - x0)).normalized() * w / 2
                        c = [(x0 + n.x, y0 + n.y), (x1 + n.x, y1 + n.y), (x1 - n.x, y1 - n.y), (x0 - n.x, y0 - n.y)]
                        for z, d in ((deep / 2, 1), (-deep / 2, -1)):
                            B.poly(m, V, [(*r, z) for r in c], (0, 0, d))
                        for e, f, d in ((0, 1, 1), (2, 3, -1)):
                            B.poly(m, V, [(*c[e], -deep / 2), (*c[f], -deep / 2), (*c[f], deep / 2), (*c[e], deep / 2)], (n.x * d, n.y * d, 0))
                p = (round(ox + tips[k][0], 3), round(oy + tips[k][1], 3))
                if k % 2 == 0 and p not in seen and inside(p, poly):
                    seen.add(p)
                    B.ball(stud, V, *p, 0, w * 0.86, 7, 5)


def chair():
    B = Build('corner', 41)
    F = X()
    H, W, lean = 1.0, 0.555, 0.165
    back = 0.455
    # legs: the front ones square and tapered in brass shoes, the back ones run up into the arch
    for s in (-1, 1):
        beam(B, CEDAR, F, curve([(s * 0.590, 0.93, -0.510), (s * 0.592, 0.50, -0.522), (s * 0.578, 0.095, -0.500)], 5), 0.094, 0.094, 0.016, size=lambda t: 1.0 - 0.30 * t)
        beam(B, GOLD, F, [(s * 0.578, 0.098, -0.500), (s * 0.576, 0.0, -0.496)], 0.072, 0.072, 0.012, size=lambda t: 1.0 - 0.10 * t)
        beam(B, CEDAR, F, curve([(s * W, 0.98, back), (s * 0.560, 0.55, 0.478), (s * 0.560, 0.095, 0.565)], 6), 0.090, 0.090, 0.016, size=lambda t: 1.0 - 0.26 * t)
        beam(B, GOLD, F, [(s * 0.560, 0.098, 0.564), (s * 0.560, 0.0, 0.590)], 0.072, 0.072, 0.012, size=lambda t: 1.0 - 0.10 * t)
        bits = [(1, [0.021, 0.021], CEDAR), (0.5, [0.021, 0.036, 0.021], GOLD), (2.4, [0.021, 0.030, 0.034, 0.030, 0.021], CEDAR), (0.5, [0.021, 0.036, 0.021], GOLD), (1, [0.021, 0.021], CEDAR)]
        turned(B, F, [(s * 0.580, 0.285, -0.47), (s * 0.565, 0.285, 0.49)], bits, 8)
    turned(B, F, [(-0.565, 0.285, 0.01), (0.565, 0.285, 0.01)], bits, 8)

    # the seat: a frame with a gilt line, aprons cut in keel arches, a stuffed cushion with a star in its middle
    plan = [(0.590, 0.500), (-0.590, 0.500), (-0.645, -0.565), (0.645, -0.565)]
    path = [tuple(p) for p in corners(plan, 0.04, 3)][::-1]
    B.run(CEDAR, F, [(-0.07, 0.872), (-0.010, 0.872)] + round_(-0.010, 0.882, 0.010, -90, 0, 2) + [(0.0, 0.915)], path, closed=True)
    B.run(GOLD, F, [(0.0, 0.915)] + round_(0.0, 0.926, 0.011, -90, 90, 4) + [(0.0, 0.937)], path, closed=True)
    B.run(CEDAR, F, [(0.0, 0.937), (0.0, 0.982)] + round_(-0.016, 0.982, 0.016, 0, 90, 2) + [(-0.11, 0.998)], path, closed=True)

    def arches(n, y, deep):
        """The lower edge of an apron: `n` keel arches side by side, small feet between them."""
        one = keel(0, 0, 0.86, 0.0, 1.0, 4)
        out = [(0.0, y - deep)]
        for i in range(n):
            out += [((i + 0.5 + px) / n, y - deep * 0.94 + deep * 0.82 * py) for px, py in one]
        return out + [(1.0, y - deep)]
    for a, b, n in (((0.545, 0.488), (-0.545, 0.488), 2), ((-0.606, 0.420), (-0.632, -0.470), 2), ((-0.550, -0.552), (0.550, -0.552), 3), ((0.632, -0.470), (0.606, 0.420), 2)):
        board(B, CEDAR, GOLD, F, a, b, arches(n, 0.874, 0.235), 0.874)
    seat = corners([(-0.550, 0.420), (0.550, 0.420), (0.610, -0.548), (-0.610, -0.548)], 0.09, 4)
    dome = [(0.0, 0.225), (0.3, 0.22), (0.55, 0.208), (0.75, 0.186), (0.88, 0.158), (0.95, 0.130), (0.985, 0.100), (1.0, 0.072), (0.995, 0.03), (0.985, 0.0)]
    printed(B, F, seat, dome, 0.998, ART['cush0'])
    B.tube(VELVET, F, [(p.x, 1.072, p.y) for p in seat], 0.0135, 5, closed=True)

    # the back: T lies in its plane, y up from the seat's frame
    T = F.at(0, H, back, pitch=lean)
    line = keel(0, 0.0, 2 * W, 0.66, 0.70, 6)
    beam(B, CEDAR, T, [(x, y, 0) for x, y in line], 0.092, 0.096, 0.016, (0, 0, 1), size=lambda t: 1.0)
    r = 0.049
    for z, d in ((0.047, 1), (-0.047, -1)):                          # a strip of ivory let into its face, back and front
        for o0, o1 in ((-0.011, 0.011),):
            for (ax, ay), (bx, by) in zip(line, line[1:]):
                n = Vector((-(by - ay), bx - ax)).normalized()
                B.poly(IVORY, T, [(ax + n.x * o0, ay + n.y * o0, z + 0.0012 * d), (bx + n.x * o0, by + n.y * o0, z + 0.0012 * d), (bx + n.x * o1, by + n.y * o1, z + 0.0012 * d), (ax + n.x * o1, ay + n.y * o1, z + 0.0012 * d)], (0, 0, d))
    # a rail, a carved panel under it, the lattice over it
    q = 0.285
    beam(B, CEDAR, T, [(x, q, 0) for x in (-0.53, -0.18, 0.18, 0.53)], 0.060, 0.074, 0.012, (0, 1, 0))
    beam(B, CEDAR, T, [(x, 0.055, 0) for x in (-0.53, -0.18, 0.18, 0.53)], 0.052, 0.066, 0.012, (0, 1, 0))
    for z, d in ((0.020, 1), (-0.020, -1)):
        B.quad(DEEP, T, (-0.52, 0.07, z), (0.52, 0.07, z), (0.52, 0.27, z), (-0.52, 0.27, z), 'x', (0, 0, d))
        for i in range(5):                                           # stars of ivory and gold in it
            cx, cy = (i - 2) * 0.198, 0.170
            pts = [(cx + (0.074 if k % 2 == 0 else 0.0567) * math.cos(k * math.pi / 8), cy + (0.074 if k % 2 == 0 else 0.0567) * math.sin(k * math.pi / 8)) for k in range(16)]
            for k in range(0, 16, 2):
                B.poly(IVORY if i % 2 == 0 else GOLD, T, [(cx, cy, z + 0.002 * d), (*pts[k - 1], z + 0.002 * d), (*pts[k], z + 0.002 * d), (*pts[(k + 1) % 16], z + 0.002 * d)], (0, 0, d))
            B.ball(GOLD if i % 2 == 0 else TEAL, T, cx, cy, z + 0.002 * d, 0.020, 7, 4, 0.5)
    field = [(-W + 0.03, q)] + [(x * (1 - 0.03 / W), y - 0.02) for x, y in line[1:-1]] + [(W - 0.03, q)]
    stars(B, CEDAR, T, field, 0.268, 0.0, q + 0.268, 0.026, 0.036, GOLD)
    # its point: a gilt bud on a collar
    U = T.at(0, 0.66 + 0.70 + 0.030, 0)
    B.lathe(GOLD, U, [(0.060, -0.012), (0.066, 0.0), (0.050, 0.014), (0.026, 0.024), (0.034, 0.040), (0.047, 0.062), (0.042, 0.088), (0.020, 0.118), (0.0, 0.150)], seg=12, hard=50)
    # a cushion to lean on
    y = 0.440
    U = T.at(0, y, -0.070, yaw=math.pi)
    quilt(B, U, 0.80, 0.56, ART['cush1'], 0.095, VELVET, CORD)
    return B


def wheel(B, F, y, r, ap):
    """Mother of pearl, ivory and lacquer let into cedar: a star in the middle, petals round it, points round those, and a
    course of triangles along the eight sides. `ap` is how far the sides stand off the middle."""
    def put(m, *pts):
        B.poly(m, F, [(q * math.cos(a), y, q * math.sin(a)) for q, a in pts], (0, 1, 0))
    e = math.pi / 8
    g = 0.008                                                        # the line of cedar between two pieces
    for k in range(8):
        a = k * math.pi / 4
        put(GOLD, (0, a), (0.092 * r, a - e), (0.158 * r, a), (0.092 * r, a + e))
        put(PEARL, (0.104 * r, a + e), (0.176 * r, a + 0.06), (0.300 * r, a + e * 0.52), (0.372 * r, a + e), (0.300 * r, a + e * 1.48), (0.176 * r, a + 2 * e - 0.06))
        put(TEAL, (0.190 * r, a), (0.300 * r, a - e * 0.44), (0.392 * r, a), (0.300 * r, a + e * 0.44))
        put(RUST, (0.402 * r, a), (0.330 * r, a + e * 0.55), (0.388 * r, a + e), (0.500 * r, a + e * 0.5))
        put(RUST, (0.402 * r, a), (0.330 * r, a - e * 0.55), (0.388 * r, a - e), (0.500 * r, a - e * 0.5))
        for s in (-1, 1):
            put(IVORY, (0.418 * r, a), (0.512 * r, a + s * e * 0.5), (0.655 * r, a + s * e * 0.36), (0.565 * r, a + s * 0.02))
        put(TEAL, (0.405 * r, a + e), (0.516 * r, a + e * 1.46), (0.645 * r, a + e * 1.40), (0.700 * r, a + e), (0.645 * r, a + e * 0.60), (0.516 * r, a + e * 0.54))
        put(PEARL, (0.580 * r, a), (0.672 * r, a + e * 0.27), (0.800 * r, a), (0.672 * r, a - e * 0.27))
        # along the side between two corners (corners lie at a): triangles, a gold line on either side of them
        side = lambda t, d: (math.hypot(d, t), a + e + math.atan2(t, d))
        half = lambda d: d * math.tan(e)
        d0, d1 = ap - 0.150, ap - 0.045
        n = 7
        for i in range(n):
            t0, t1 = [half(d0) * (2 * j / n - 1) for j in (i, i + 1)]
            u0, u1 = [half(d1) * (2 * j / n - 1) for j in (i, i + 1)]
            put(IVORY, side(t0 + g, d0 + g), side(t1 - g, d0 + g), side((u0 + u1) / 2, d1 - g))
            if i < n - 1:
                w = half(d1) * 2 / n
                put(TEAL if i % 2 else RUST, side(u0 + w / 2 + g, d1 - g), side(t1, d0 + g), side(u1 + w / 2 - g, d1 - g))
        for d, w in ((ap - 0.172, 0.011), (ap - 0.030, 0.011)):
            put(GOLD, side(-half(d - w), d - w), side(half(d - w), d - w), side(half(d + w), d + w), side(-half(d + w), d + w))


def side():
    B = Build('corner', 43)
    F = X()
    T, ap = SIDE_T, 1.085
    R = ap / math.cos(math.pi / 8)                                   # its corners lie along the axes, so a tray fits between them
    turn = [k * math.pi / 4 for k in range(8)]
    B.poly(DEEP, F, [((R - 0.012) * math.cos(a), T - 0.003, (R - 0.012) * math.sin(a)) for a in turn], (0, 1, 0))
    wheel(B, F, T, 1.18, ap - 0.012)
    arc = (0.0, 2 * math.pi)
    B.lathe(GOLD, F, [(R - 0.016, T - 0.003), (R - 0.010, T + 0.012), (R + 0.004, T + 0.016), (R + 0.014, T + 0.006), (R + 0.014, T - 0.018), (R + 0.004, T - 0.026)], seg=8, hard=50, arc=arc)
    B.lathe(CEDAR, F, [(R - 0.20, T - 0.150), (R - 0.105, T - 0.140), (R - 0.040, T - 0.100), (R - 0.004, T - 0.060), (R + 0.004, T - 0.026)], seg=8, hard=30, arc=arc)
    q, top = 0.860, T - 0.145                                        # the body: how far its sides stand off the middle
    half = q * math.tan(math.pi / 8)
    for k in range(8):
        a = (k + 0.5) * math.pi / 4
        E = F.at(q * math.cos(a), 0, q * math.sin(a), yaw=math.pi / 2 - a)
        w = half * 1.36
        out = keel(0, 0.0, w, 0.46, 0.27, 4)
        B.face(CEDAR, E, [(-half, 0.0), *out, (half, 0.0), (half, top), (-half, top)], 0.0, grain='y')
        for (x0, y0), (x1, y1) in zip(out, out[1:]):                 # how thick the board is
            n = (y1 - y0, -(x1 - x0), 0)
            B.quad(DEEP, E, (x0, y0, 0.0), (x1, y1, 0.0), (x1, y1, -0.055), (x0, y0, -0.055), None, n)
        B.tube(IVORY, E, [(x * 1.075, 0.02 + y * 1.032, 0.002) for x, y in out], 0.0085, 4)
        for s in (-1, 1):                                            # leaves of pearl in the corners over the arch
            B.poly(PEARL, E, [(s * 0.115, 0.755, 0.003), (s * 0.235, 0.735, 0.003), (s * 0.285, 0.600, 0.003), (s * 0.275, 0.780, 0.003), (s * 0.20, 0.800, 0.003)], (0, 0, 1))
        n = 6
        for i in range(n):                                           # a course of diamonds under the top
            x = half * 0.94 * (2 * (i + 0.5) / n - 1)
            u = half * 0.94 / n
            B.poly((PEARL, TEAL)[i % 2], E, [(x - u * 0.86, 0.912, 0.003), (x, 0.912 - 0.062, 0.003), (x + u * 0.86, 0.912, 0.003), (x, 0.912 + 0.062, 0.003)], (0, 0, 1))
        for y in (0.832, 0.992):
            B.quad(GOLD, E, (-half, y - 0.007, 0.003), (half, y - 0.007, 0.003), (half, y + 0.007, 0.003), (-half, y + 0.007, 0.003), 'x', (0, 0, 1))
        c = (q / math.cos(math.pi / 8) + 0.004)
        b = k * math.pi / 4
        B.tube(GOLD, F, [(c * math.cos(b), 0.0, c * math.sin(b)), (c * math.cos(b), top, c * math.sin(b))], 0.013, 6)
    B.lathe(SHADE, F, [(q - 0.10, 0.0), (q - 0.10, top)], seg=8, hard=50, arc=arc)
    B.poly(SHADE, F, [(q * 0.9 * math.cos(a), 0.012, q * 0.9 * math.sin(a)) for a in turn], (0, 1, 0))
    # The tray for the player's gold: cedar outside, a gilt edge, petrol velvet within.
    V = F.at(AT['purse'][0], T + 0.002, AT['purse'][1])
    w, d, h = 0.80, 0.68, 0.092
    out = [tuple(p) for p in corners([(w / 2, d / 2), (-w / 2, d / 2), (-w / 2, -d / 2), (w / 2, -d / 2)], 0.075, 4)][::-1]
    B.run(CEDAR, V, [(-0.02, 0.0), (-0.004, 0.0), (0.012, 0.020), (0.014, h - 0.012)], out, closed=True)
    B.run(GOLD, V, [(0.014, h - 0.012)] + round_(-0.006, h - 0.012, 0.020, 0, 180, 5) + [(-0.026, h - 0.016)], out, closed=True)
    B.run(DEEP, V, [(-0.026, h - 0.016), (-0.040, 0.016)], out, closed=True)
    inn = [((abs(x) - 0.038) * (1 if x > 0 else -1), (abs(z) - 0.038) * (1 if z > 0 else -1)) for x, z in out]
    B.poly(VELVET, V, [(x, 0.016, z) for x, z in inn], (0, 1, 0))
    return B


# ------------------------------------------------------------ on the tables

def cup(B, F, x, y, z, over=False):
    """A small porcelain cup with a petrol band and a gilt lip, or one turned over."""
    k = 2.2
    T = F.at(x, y + (0.0486 * k if over else 0), z, pitch=math.pi if over else 0)
    B.lathe(CHINA, T, [(0.0, 0.004), (0.018, 0.003), (0.0215, 0), (0.0245, 0.0045), (0.0340, 0.0110), (0.0385, 0.0175)], seg=16, k=k, hard=60)
    B.lathe(TEAL, T, [(0.0385, 0.0175), (0.0432, 0.0310)], seg=16, k=k, hard=70)
    B.lathe(CHINA, T, [(0.0432, 0.0310), (0.0447, 0.0420)], seg=16, k=k, hard=70)
    B.lathe(GOLD, T, [(0.0447, 0.0420), (0.0450, 0.0465), (0.0444, 0.0484), (0.0430, 0.0478), (0.0428, 0.0440)], seg=16, k=k, hard=60)
    if not over:
        B.lathe(CHINA, T, [(0.0428, 0.0440), (0.0425, 0.036)], seg=16, k=k, hard=60)
        disc(B, T, KARAK, 0, 0.0426 * k, 0.0372 * k, 16)


POT_AT, POT_TURN, POT_TIP = (AT['service'][0] + 0.10, AT['service'][1] - 0.02), -math.pi / 2 + 0.55, (0.345, 0.395)


def pot(B, T):
    """A tall pot of polished brass: a belly beaten into fourteen lobes, a waist, a pointed lid like a dome. Its spout points
    along +x."""
    B.lathe(GOLD, T, [(0.0, 0.0), (0.112, 0.0), (0.122, 0.010), (0.112, 0.024), (0.094, 0.034)], seg=28, hard=50)
    lobes, prof = 14, [(0.094, 0.034), (0.142, 0.062), (0.178, 0.105), (0.190, 0.155), (0.178, 0.205), (0.146, 0.250), (0.108, 0.285)]
    c = B.chart(1.0)

    def at(a, j):
        r, h = prof[j]
        f = abs(math.sin(a * lobes / 2)) ** 0.55
        k = 0.075 * math.sin(math.pi * j / (len(prof) - 1)) ** 0.7
        return Vector((r * (1 - k + k * f) * math.cos(a), h, r * (1 - k + k * f) * math.sin(a)))
    n = lobes * 4
    turn = [2 * math.pi * i / n for i in range(n)]
    for i in range(n):
        for j in range(len(prof) - 1):
            ix = ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))
            N = []
            for a, b in ix:
                t = 2 * math.pi * a / n
                u, v = at(t + 0.03, b) - at(t - 0.03, b), at(t, min(b + 1, len(prof) - 1)) - at(t, max(b - 1, 0))
                N.append(tuple(v.cross(u).normalized()))
            B.poly(GOLD, T, [tuple(at(2 * math.pi * a / n, b)) for a, b in ix], N, chart=c)
    B.lathe(GOLD, T, [(0.108, 0.285), (0.122, 0.292), (0.124, 0.302), (0.108, 0.310), (0.094, 0.335), (0.092, 0.365), (0.106, 0.395), (0.118, 0.404), (0.118, 0.414)], seg=28, hard=50)
    B.lathe(WORN, T, [(0.0925, 0.338), (0.0915, 0.350), (0.0925, 0.362)], seg=28)
    B.lathe(GOLD, T, [(0.114, 0.412), (0.112, 0.424), (0.096, 0.448), (0.062, 0.478), (0.036, 0.505), (0.020, 0.528), (0.030, 0.538), (0.020, 0.550), (0.012, 0.565), (0.0, 0.600)], seg=24, hard=50)
    horn(B, GOLD, T, [(0.150, 0.130, 0), (0.235, 0.150, 0), (0.262, 0.250, 0), (0.300, 0.345, 0), (0.345, 0.395, 0)], (0.046, 0.034, 0.024, 0.018, 0.015), 9, 11)
    B.tube(GOLD, T, curve([(-0.100, 0.372, 0), (-0.190, 0.420, 0), (-0.268, 0.360, 0), (-0.250, 0.230, 0), (-0.160, 0.130, 0)], 12), 0.0150, 7)
    B.ball(GOLD, T, -0.268, 0.366, 0, 0.026, 8, 5)


def salver(B, V, r, m=GOLD):
    """A round brass tray, its floor chased with rings and a chain of leaves."""
    B.lathe(m, V, [(r * 0.90, 0.0), (r * 0.95, 0.004), (r, 0.026)] + round_(r * 0.996, 0.034, 0.008, -60, 180, 5) + [(r * 0.965, 0.020), (r * 0.94, 0.0165)], seg=44, hard=60)
    u0, v0, u1, v1 = ART['salver']
    n, c, q = 36, B.chart(1.0), M('art', '#ffffff', 0.30, 0.92)
    f = lambda k, a: ((u0 + u1) / 2 + (u1 - u0) * 0.485 * k * math.cos(a), (v0 + v1) / 2 - (v1 - v0) * 0.485 * k * math.sin(a))
    for k0, k1 in ((0.0, 0.5), (0.5, 1.0)):
        for i in range(n):
            a, b = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n
            p = [(k1, a), (k1, b)] + ([(k0, b), (k0, a)] if k0 else [(0.0, a)])
            B.poly(q, V, [(k * r * 0.94 * math.cos(t), 0.0165, k * r * 0.94 * math.sin(t)) for k, t in p], (0, 1, 0), [f(*e) for e in p], c)


def glass(B, F, turn=0.0):
    """Tea with milk in a waisted glass with a gilt lip, on a small saucer."""
    B.lathe(GOLD, F, [(0.0, 0.0), (0.085, 0.0), (0.135, 0.016), (0.148, 0.024), (0.143, 0.027), (0.085, 0.012), (0.0, 0.012)], seg=24, hard=60)
    clear, k = M('plain', '#d9c9ae', 0.04), 1.0
    B.lathe(clear, F, [(0.0, 0.012), (0.052, 0.012), (0.056, 0.022), (0.052, 0.036)], seg=18, k=k)
    B.lathe(M('plain', '#c08349', 0.05), F, [(0.052, 0.036), (0.068, 0.062), (0.074, 0.095), (0.064, 0.140), (0.060, 0.165), (0.068, 0.205)], seg=18, k=k)
    B.lathe(clear, F, [(0.068, 0.205), (0.074, 0.225)], seg=18, k=k)
    B.lathe(GOLD, F, [(0.074, 0.225), (0.0765, 0.236), (0.074, 0.240), (0.071, 0.236), (0.068, 0.212)], seg=18, k=k, hard=60)
    disc(B, F, M('plain', '#cf9a62', 0.12), 0.0, 0.0685, 0.2085, 18)
    for a, b in ((0.02, 0.4), (-0.03, 2.2)):                         # a pod of cardamom, two threads of saffron
        B.ball(M('plain', '#6f7d3a', 0.6), F.at(a, 0.210, 0.012, yaw=b + turn), 0, 0, 0, 0.011, 6, 4, 0.7)
        B.tube(M('plain', '#c2411a', 0.7), F, [(a * 0.4, 0.2105, -0.03), (a, 0.2105, -0.042), (a * 1.7, 0.2105, -0.036)], 0.0022, 3)


def chocolate(B, F, rnd):
    """A bar of chocolate filled with pistachio and crisp threads of kunafa, broken open on a white plate."""
    B.lathe(CHINA, F, [(0.0, 0.0), (0.13, 0.0), (0.14, 0.010), (0.245, 0.032)], seg=32, hard=60)
    B.lathe(GOLD, F, [(0.245, 0.032), (0.264, 0.040), (0.267, 0.046), (0.260, 0.047), (0.242, 0.039)], seg=32, hard=60)
    B.lathe(CHINA, F, [(0.242, 0.039), (0.14, 0.018), (0.0, 0.015)], seg=32, hard=60)
    brown, green = M('plain', '#4a2413', 0.26), M('plain', '#8d9b38', 0.62)

    def piece(U, cut):
        w, h, d = 0.074, 0.070, 0.052
        B.block(brown, U, -w, w, 0.0, h, -d, d, 0.010, 'x', 'y-' + ('x+' if cut else ''))
        for s in (-1, 1):                                            # two squares to a piece, a splash of green and gold on them
            B.block(brown, U, s * 0.037 - 0.030, s * 0.037 + 0.030, h - 0.002, h + 0.009, -d + 0.011, d - 0.011, 0.006, 'x', 'y-')
            for _ in range(2):
                x, z, a = s * 0.037 + rnd.uniform(-0.016, 0.016), rnd.uniform(-0.024, 0.024), rnd.uniform(0, 3.1)
                L = 0.020
                B.tube(M('plain', rnd.choice(('#9fae42', '#e0b455')), 0.5), U, [(x - L * math.cos(a), h + 0.0095, z - L * math.sin(a)), (x + 0.006, h + 0.0100, z), (x + L * math.cos(a), h + 0.0095, z + L * math.sin(a))], 0.0032, 4)
        if cut:
            B.quad(brown, U, (w, 0, d), (w, 0, -d), (w, h, -d), (w, h, d), None, (1, 0, 0))
            e, f = 0.011, w + 0.0012
            B.quad(green, U, (f, e, d - e), (f, e, -d + e), (f, h - e, -d + e), (f, h - e, d - e), None, (1, 0, 0))
            for _ in range(16):                                      # the threads stick out of the break
                y, z, a = rnd.uniform(e + 0.006, h - e - 0.006), rnd.uniform(-d + 0.018, d - 0.018), rnd.uniform(-0.9, 0.9)
                L = 0.013
                B.tube(M('plain', rnd.choice(('#d9b45a', '#a7ad4a', '#c79a3e')), 0.6), U, [(f, y - L * math.sin(a), z - L * math.cos(a)), (f + rnd.uniform(0.004, 0.016), y + L * math.sin(a), z + L * math.cos(a))], 0.0028, 3)
    piece(F.at(-0.070, 0.017, 0.062, yaw=0.12), False)
    piece(F.at(-0.052, 0.017, -0.066, yaw=-0.10), False)
    piece(F.at(0.105, 0.017, 0.010, yaw=0.62), True)
    piece(F.at(-0.055, 0.098, 0.002, yaw=1.05), True)


def dumplings(B, F, rnd):
    """Luqaimat: small dumplings fried crisp, date syrup over them and a dust of sesame, in a footed brass bowl."""
    B.lathe(BRASS, F, [(0.0, 0.0), (0.090, 0.0), (0.098, 0.010), (0.062, 0.030), (0.055, 0.045), (0.120, 0.066), (0.200, 0.110), (0.226, 0.150), (0.232, 0.158), (0.224, 0.160), (0.196, 0.122), (0.10, 0.080), (0.0, 0.078)], seg=32, hard=60)
    for i in range(17):
        ring_ = 0 if i < 10 else 1 if i < 16 else 2
        n, r, y = ((10, 0.150, 0.158), (6, 0.085, 0.214), (1, 0.0, 0.262))[ring_]
        a = 2 * math.pi * (i - (0, 10, 16)[ring_]) / n + 0.4 * ring_
        c = (r * math.cos(a), y + rnd.uniform(-0.004, 0.004), r * math.sin(a))
        B.ball(M('plain', rnd.choice(('#c57a2a', '#b3661e', '#cf8b38')), 0.14), F, *c, 0.046, 9, 6, 0.94)
        B.ball(M('plain', '#4e1f0c', 0.06), F.at(c[0], c[1] + 0.014, c[2]), 0, 0, 0, 0.0425, 8, 4, 0.82)
        for _ in range(4):
            t, u = rnd.uniform(0, 6.3), rnd.uniform(0.0, 0.8)
            p = Vector((math.sin(u) * math.cos(t), math.cos(u), math.sin(u) * math.sin(t))) * 0.0475
            B.ball(M('plain', '#f1e3c0', 0.6), F, c[0] + p.x, c[1] + p.y * 0.96 + 0.002, c[2] + p.z, 0.0042, 4, 3)


def ware():
    """What stands on the four tables: a chased brass tray with the pot and two cups; a deep brass bowl lined with velvet for the
    dice; cups turned over beside a glass of tea. Pistachio chocolate, or dumplings in date syrup."""
    B = Build('corner', 9)
    rnd = random.Random(15)
    for q in range(4):
        a = q * math.pi / 2
        c = (math.sin(a) + math.cos(a)) * SIDE_D, (math.cos(a) - math.sin(a)) * SIDE_D
        F = X().at(c[0], FLOOR_Y + SIDE_T + 0.0015, c[1], yaw=a)
        S = F.at(AT['side'][0], 0, AT['side'][1], yaw=0.35)
        (dumplings if q % 2 else chocolate)(B, S, rnd)
        if q == 1:
            V = F.at(AT['service'][0], 0, AT['service'][1])
            salver(B, V, 0.455)
            pot(B, F.at(POT_AT[0], 0.0165, POT_AT[1], yaw=POT_TURN))
            for dz in (-0.17, 0.17):
                cup(B, V, -0.29, 0.0165, dz)
        elif q == 2:
            V = F.at(AT['dice'][0] - 0.02, 0, AT['dice'][1])
            r = 0.430
            B.lathe(GOLD, V, [(r * 0.62, 0.0), (r * 0.66, 0.004), (r * 0.70, 0.016), (r * 0.90, 0.050), (r * 0.985, 0.100), (r * 0.995, 0.135)], seg=48, hard=50)
            for i in range(24):                                      # dimples beaten round its side
                t = 2 * math.pi * i / 24
                B.ball(GOLD, V, r * 0.962 * math.cos(t), 0.092, r * 0.962 * math.sin(t), 0.021, 7, 5)
            B.lathe(GOLD, V, [(r * 0.995, 0.135)] + round_(r * 0.985, 0.142, 0.011, -40, 180, 6) + [(r * 0.945, 0.130)], seg=48, hard=60)
            B.lathe(SAFFRON, V, [(r * 0.945, 0.132), (r * 0.925, 0.060), (r * 0.895, 0.026), (r * 0.86, 0.016), (0.20, 0.0150), (0.0, 0.0150)], seg=48)
        else:
            V = F.at(AT['service'][0], 0, AT['service'][1])
            salver(B, V, 0.265)
            for i in range(3):
                t = math.tau * i / 3 + 0.4
                cup(B, V, 0.125 * math.cos(t), 0.0165, 0.125 * math.sin(t), True)
            glass(B, F.at(-0.05, 0, -0.76), q)
    return B


def lamp():
    """A great drop of beaten brass, pierced all over with stars and hung by three chains; a silk tassel under it. Its origin is
    where the game hangs a lamp."""
    B = Build('corner', 5)
    F = X()
    k, y = 1.72, 0.20
    rows = ((-0.425, 7), (-0.345, 11), (-0.245, 14), (-0.135, 16), (-0.02, 17), (0.095, 16), (0.200, 14), (0.295, 11), (0.375, 8))
    pierced(Bench(B), F.at(0, y, 0), k, 0.86 * k, 0, None, GOLD, rows=rows, size=0.050, seg=32)
    for i in range(8):                                               # drops round its widest part
        a = 2 * math.pi * i / 8
        r = 0.448 * k
        T = F.at(r * math.cos(a), y - 0.075 * k, r * math.sin(a))
        B.tube(BRASS, T, [(0, 0.035, 0), (0, -0.045, 0)], 0.006, 4)
        B.lathe(M('glow', '#4fd0cf', emit=0.55), T, [(0.0, -0.150), (0.020, -0.120), (0.030, -0.092), (0.020, -0.062), (0.0, -0.045)], seg=8)
    top = y + 0.80 * k
    ring_ = 3.72
    for i in range(3):                                               # chains from its neck to the ring over it
        a = 2 * math.pi * i / 3 + 0.4
        B.tube(BRASS, F, [(0.17 * math.cos(a), y + 0.66 * k, 0.17 * math.sin(a)), (0.05 * math.cos(a), top + 0.75, 0.05 * math.sin(a))], 0.010, 5)
    B.lathe(GOLD, F, [(0.0, top + 0.70), (0.055, top + 0.72), (0.075, top + 0.76), (0.055, top + 0.80), (0.0, top + 0.84)], seg=14, hard=60)
    B.tube(CORD, F, [(0, top + 0.80, 0), (0, ring_, 0)], 0.022, 6)
    B.lathe(GOLD, F, [(0.20, ring_), (0.17, ring_ - 0.05), (0.06, ring_ - 0.10), (0.03, ring_ - 0.16)], seg=16, hard=60)
    tassel(B, SAFFRON, F, 0, y - 0.60 * k, 0, 1.0)
    return B


SET = dict(chair=chair, side=side, ware=ware, lamp=lamp)

SAYS = dict(chair=dict(solid=True), ware=dict(spout=[round(v, 3) for v in (POT_AT[0] + POT_TIP[0] * math.cos(POT_TURN), FLOOR_Y + SIDE_T + 0.018 + POT_TIP[1], POT_AT[1] - POT_TIP[0] * math.sin(POT_TURN))]))
