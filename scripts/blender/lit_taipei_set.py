"""The garden court's own furniture (see lit_set.py): a chair of red lacquer whose back is a full moon behind cracked ice and
plum blossom; a round table tiled like the walls of old houses, on a glazed drum; bubble tea, pineapple cakes, sugared haws,
a small clay pot, a bamboo steamer for the dice; and a great paper lantern with a branch of plum painted round it.
"""
import math
import random

import numpy as np
from mathutils import Vector

import taipei_art
from lit_kit import FLOOR_Y, M, X, Build
from lit_parts import ring, screen, tassel
from lit_rooms import round_
from lit_set import AT, SIDE_D, SIDE_T, beam, board, corners, curve, disc, horn, printed, quilt
from lit_taipei import ice

ART = taipei_art.layout()[2]
LACQUER = M('plain', '#981c14', 0.17)
DEEP = M('plain', '#5c100c', 0.24)
BLACK = M('plain', '#140d0c', 0.13)
LEAF = M('plain', '#d8ab50', 0.28, 1.0)          # gilding
BRASS = M('plain', '#c79a4c', 0.24, 1.0)
MOON = M('plain', '#e6d3a2', 0.5)
PEONY = M('cloth', '#a8262a', fine=1.6)
WINE = M('cloth', '#74191c', fine=1.6)
CORD = M('plain', '#1f7a58', 0.75)
SILK = M('plain', '#c02a22', 0.7)
JADE = M('plain', '#1f7352', 0.13)
CHINA = M('plain', '#f3f0e6', 0.12)
CLAY = M('plain', '#6e3522', 0.42)
TEA = M('plain', '#b8701e', 0.08)
BAMBOO = M('timber', '#dcbc80', 0.8)
CANE = M('timber', '#a87c48', 0.8)


def plum(B, V, x, y, z, r=0.05, m=LEAF, turn=0.3):
    """A gilt plum blossom over a joint, five petals round a boss, facing +z."""
    T = V.at(x, y, z, pitch=math.pi / 2)
    for i in range(5):
        a = math.tau * i / 5 + turn
        c, t = Vector((math.cos(a), 0, math.sin(a))), Vector((-math.sin(a), 0, math.cos(a)))
        o = c * r * 0.56 + Vector((0, r * 0.13, 0))
        rim = [c * r * (0.56 + 0.47 * math.cos(q)) + t * r * 0.45 * math.sin(q) + Vector((0, r * 0.24, 0)) for q in (math.tau * j / 7 for j in range(7))]
        for p, q in zip(rim, rim[1:] + rim[:1]):             # a hollow petal, and its edge
            B.poly(m, T, [tuple(o), tuple(p), tuple(q)], [(0, 1, 0), tuple((o - p) * 0.7 / r + Vector((0, 1, 0))), tuple((o - q) * 0.7 / r + Vector((0, 1, 0)))])
            e, f = p - o, q - o
            B.poly(m, T, [(p.x, 0, p.z), (q.x, 0, q.z), tuple(q), tuple(p)], [(e.x, 0, e.z), (f.x, 0, f.z), (f.x, 0, f.z), (e.x, 0, e.z)])
    B.ball(m, T, 0, r * 0.26, 0, r * 0.17, 7, 4)


def clip(poly, r, n=40):
    """What of a convex piece lies inside a circle about the middle."""
    for i in range(n):
        a = math.tau * (i + 0.5) / n
        c, s, k = math.cos(a), math.sin(a), r * math.cos(math.pi / n)
        f = lambda p: p[0] * c + p[1] * s - k
        out = []
        for p, q in zip(poly, poly[1:] + poly[:1]):
            fp, fq = f(p), f(q)
            if fp <= 0:
                out.append(p)
            if (fp < 0) != (fq < 0) and abs(fp - fq) > 1e-9:
                t = fp / (fp - fq)
                out.append((p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t))
        poly = out
        if len(poly) < 3:
            return []
    return [p for i, p in enumerate(poly) if math.dist(p, poly[i - 1]) > 1e-4]


def clouds(y, deep):
    """The lower line of an apron whose ends curl like clouds."""
    half = [(0.0, -1.0), (0.028, -0.98), (0.055, -0.84), (0.062, -0.62), (0.052, -0.46), (0.085, -0.36), (0.125, -0.44), (0.165, -0.46), (0.195, -0.34), (0.20, -0.20), (0.245, -0.12), (0.34, -0.09), (0.44, -0.10), (0.475, -0.18), (0.5, -0.30)]
    return [(u, y + deep * v) for u, v in half + [(1 - u, v) for u, v in half[:-1]][::-1]]


def cloud(B, m, bead, V, x, y, k, z0, z1):
    """A cloud's head, three curls over a straight foot, cut from a board; it stands up from (x, y)."""
    pts = []
    for cx, cy, r, a, b in ((-0.74, 0.14, 0.30, 215, 58), (0.0, 0.34, 0.50, 160, 20), (0.74, 0.14, 0.30, 122, -35)):
        pts += [(cx + r * math.cos(math.radians(a + (b - a) * i / 6)), cy + r * math.sin(math.radians(a + (b - a) * i / 6))) for i in range(7)]
    pts = [(x + k * u, y + k * v) for u, v in pts]
    mid = (x, y + 0.25 * k)
    for z, n in ((z1, (0, 0, 1)), (z0, (0, 0, -1))):
        for p, q in zip(pts, pts[1:] + pts[:1]):
            B.poly(m, V, [(*mid, z), (*p, z), (*q, z)], n)
        B.tube(bead, V, [(*p, z) for p in pts], 0.0072, 4, closed=True)
    for p, q in zip(pts, pts[1:]):
        e = Vector((-(q[1] - p[1]), q[0] - p[0], 0))
        e = e if e.dot(Vector((p[0] - mid[0], p[1] - mid[1], 0))) > 0 else -e
        B.poly(m, V, [(*p, z0), (*q, z0), (*q, z1), (*p, z1)], tuple(e.normalized()))


def chair():
    B = Build('corner', 37)
    F = X()
    rnd = random.Random(12)
    W, C, R, IN = 0.575, 1.655, 0.665, 0.565
    lean = 0.175
    line = curve([(0, y, z) for y, z in ((0.0, 0.545), (0.45, 0.468), (0.98, 0.470), (1.20, 0.509), (1.41, 0.546))], 8)
    ys, zs = [p.y for p in line], [p.z for p in line]
    back = lambda y: float(np.interp(y, ys, zs))
    for sx in (-1, 1):
        # legs that swell at the foot and turn in, like a horse's hoof
        beam(B, LACQUER, F, curve([(sx * 0.582, 0.92, -0.508), (sx * 0.600, 0.62, -0.522), (sx * 0.590, 0.30, -0.508), (sx * 0.552, 0.08, -0.470), (sx * 0.540, 0.0, -0.458)], 9), 0.090, 0.090, 0.022,
             size=lambda t: 1.0 - 0.10 * math.sin(math.pi * min(1.0, t / 0.8)) + 0.26 * max(0.0, (t - 0.66) / 0.34) ** 1.5)
        beam(B, LACQUER, F, [(sx * float(np.interp(p.y, (0, 0.9, 1.5), (0.592, W, W))), p.y, p.z) for p in line], 0.088, 0.096, 0.022, size=lambda t: 1.0 - 0.20 * max(0.0, t - 0.6) / 0.4)
        beam(B, LACQUER, F, [(sx * 0.590, y, z) for y, z in ((0.300, -0.47), (0.326, -0.2), (0.326, 0.2), (0.300, 0.46))], 0.040, 0.056, 0.012)
    beam(B, LACQUER, F, [(x, 0.215, -0.490) for x in (-0.56, -0.2, 0.2, 0.56)], 0.066, 0.052, 0.012, (0, 0, 1))
    B.quad(LEAF, F, (-0.530, 0.2415, -0.470), (0.530, 0.2415, -0.470), (0.530, 0.2415, -0.510), (-0.530, 0.2415, -0.510), None, (0, 1, 0))
    beam(B, LACQUER, F, [(x, 0.400, 0.476) for x in (-0.56, -0.2, 0.2, 0.56)], 0.040, 0.056, 0.012, (0, 0, 1))

    # The seat's frame with a gilt line, and aprons that curl like clouds.
    plan = [(0.572, 0.505), (-0.572, 0.505), (-0.640, -0.560), (0.640, -0.560)]
    path = [tuple(p) for p in corners(plan, 0.045, 3)][::-1]
    B.run(LACQUER, F, [(-0.07, 0.866), (-0.012, 0.866)] + round_(-0.012, 0.878, 0.012, -90, 0, 3) + [(0.0, 0.914)], path, closed=True)
    B.run(LEAF, F, [(0.0, 0.914)] + round_(0.0, 0.924, 0.010, -90, 90, 4) + [(0.0, 0.934)], path, closed=True)
    B.run(LACQUER, F, [(0.0, 0.934), (0.0, 0.980)] + round_(-0.018, 0.980, 0.018, 0, 90, 3) + [(-0.11, 0.998)], path, closed=True)
    for a, b, d in (((0.525, 0.492), (-0.525, 0.492), 0.215), ((-0.590, 0.400), (-0.622, -0.460), 0.200), ((-0.540, -0.548), (0.540, -0.548), 0.215), ((0.622, -0.460), (0.590, 0.400), 0.200)):
        board(B, LACQUER, LEAF, F, a, b, clouds(0.870, d), 0.870)
    seat = corners([(-0.535, 0.440), (0.535, 0.440), (0.606, -0.545), (-0.606, -0.545)], 0.09, 4)
    dome = [(0.0, 0.225), (0.3, 0.22), (0.55, 0.208), (0.75, 0.186), (0.88, 0.158), (0.95, 0.130), (0.985, 0.100), (1.0, 0.072), (0.995, 0.03), (0.985, 0.0)]
    printed(B, F, seat, dome, 0.998, ART['hakka'])
    B.tube(CORD, F, [(p.x, 1.070, p.y) for p in seat], 0.0135, 5, closed=True)

    # The back: a full moon in silk, cracked ice before it, plum blossom on the ice.
    T = F.at(0, C, 0.470 + (C - 0.98) * math.tan(lean), pitch=lean)
    U = T.at(pitch=math.pi / 2)
    d, seg = 0.044, 52
    B.lathe(LACQUER, U, [(IN + 0.014, -d), (R - 0.014, -d), (R, -d + 0.014), (R, d - 0.014), (R - 0.014, d), (IN + 0.014, d), (IN, d - 0.014), (IN, -d + 0.014), (IN + 0.014, -d)], seg=seg, hard=40)
    for z in (-d, d):
        for r in (IN + 0.026, R - 0.026):
            B.tube(LEAF, T, [(r * math.cos(t), r * math.sin(t), z) for t in (math.tau * i / seg for i in range(seg))], 0.0066, 4, closed=True)
    for z, s in ((0.004, 1), (-0.004, -1)):
        n = 26
        for r0, r1 in ((0.0, 0.20), (0.20, 0.38), (0.38, 0.50), (0.50, IN + 0.002)):
            for i in range(n):
                a, b = math.tau * i / n, math.tau * (i + 1) / n
                p = [(r1 * math.cos(a), r1 * math.sin(a), z), (r1 * math.cos(b), r1 * math.sin(b), z)] + ([(r0 * math.cos(b), r0 * math.sin(b), z), (r0 * math.cos(a), r0 * math.sin(a), z)] if r0 else [(0, 0, z)])
                B.poly(MOON, T, p, (0, 0, s), [(q[0], q[1]) for q in p])
    cells = []
    for _, cell in ice(-0.60, 0.60, -0.60, 0.60, 0.235, rnd):
        c = clip([tuple(p) for p in cell], IN + 0.012)
        if len(c) > 2:
            cells.append(((sum(p[0] for p in c) / len(c), sum(p[1] for p in c) / len(c)), c))
    screen(B, LACQUER, T, cells, 0.032, 0.026, 0.024, 0.0)
    joints = {}
    for _, c in cells:
        for p in c:
            if math.hypot(*p) < IN - 0.075:
                joints[(round(p[0], 3), round(p[1], 3))] = 1
    put = []
    for p in sorted(joints, key=lambda p: rnd.random()):
        if all(math.dist(p, q) > 0.235 for q in put):
            put.append(p)
    for i, p in enumerate(put):
        plum(B, T, *p, 0.031, (0.072, 0.060, 0.066)[i % 3], LEAF, i * 1.3)
    # boards in the corners under the ring
    for s in (-1, 1):
        arc = [(s * R * math.cos(t), R * math.sin(t)) for t in (math.radians(-34 - 7 * i) for i in range(8))]
        pts = arc + [(arc[-1][0], -(C - 0.985) / math.cos(lean)), (s * 0.535, -(C - 0.985) / math.cos(lean))]
        for z, n in ((0.018, 1), (-0.018, -1)):
            mid = (s * 0.505, -0.600)
            for p, q in zip(pts, pts[1:] + pts[:1]):
                B.poly(DEEP, T, [(*mid, z), (*p, z), (*q, z)], (0, 0, n))
        plum(B, T, s * 0.492, -0.565, 0.018, 0.040)
    cloud(B, LACQUER, LEAF, T, 0.0, R - 0.012, 0.150, -0.026, 0.026)
    plum(B, T, 0.0, R + 0.040, 0.026, 0.046)
    U = F.at(0, 1.55, 0.470 + (1.55 - 0.98) * math.tan(lean) - 0.060, pitch=-lean, yaw=math.pi)
    quilt(B, U, 0.80, 0.60, ART['hakka'], 0.095, PEONY, CORD)
    return B


def side():
    B = Build('corner', 39)
    F = X()
    T, seg = SIDE_T, 48
    # The top: tiles in a bed of lime, a brass rim, red lacquer under it.
    B.lathe(LACQUER, F, [(0.60, T - 0.115), (1.02, T - 0.112), (1.10, T - 0.098), (1.138, T - 0.074), (1.148, T - 0.046), (1.148, T - 0.030)], seg=seg, hard=50)
    B.lathe(BRASS, F, [(1.148, T - 0.030), (1.164, T - 0.026), (1.170, T - 0.008), (1.164, T + 0.012), (1.146, T + 0.020), (1.126, T + 0.015), (1.114, T + 0.004), (1.110, T - 0.004)], seg=seg, hard=60)
    B.lathe(M('plain', '#c9bda4', 0.8), F, [(1.112, T - 0.0035), (0.7, T - 0.0035), (0.0, T - 0.0035)], seg=seg)
    s, m = 0.372, M('art', '#ffffff', 0.16)
    u0, v0, u1, v1 = ART['tile4']
    for i in range(-3, 3):
        for j in range(-3, 3):
            x0, z0, g = s * i, s * j, 0.0045
            c = clip([(x0 + g, z0 + g), (x0 + s - g, z0 + g), (x0 + s - g, z0 + s - g), (x0 + g, z0 + s - g)], 1.106, 48)
            if len(c) > 2:
                B.poly(m, F, [(x, T + 0.0012, z) for x, z in c], (0, 1, 0), [(u0 + (u1 - u0) * (x - x0) / s, v1 + (v0 - v1) * (z - z0) / s) for x, z in c])
    # A drum of green glaze: two rows of studs, a band of flowers between.
    B.lathe(JADE, F, [(0.56, 0.0), (0.640, 0.0), (0.655, 0.018), (0.655, 0.050), (0.640, 0.070), (0.655, 0.110), (0.712, 0.220), (0.752, 0.330), (0.774, 0.418)], seg=seg, hard=50)
    B.lathe(JADE, F, [(0.774, 0.702), (0.752, 0.790), (0.700, 0.915), (0.640, 1.010), (0.622, 1.040), (0.640, 1.066)], seg=seg, hard=50)
    band, n = [(0.774, 0.418), (0.787, 0.500), (0.790, 0.560), (0.787, 0.620), (0.774, 0.702)], 24
    u0, v0, u1, v1 = ART['ridge']
    for k in range(2):
        for i in range(n):
            a, b = (math.pi * (k + i / n), math.pi * (k + (i + 1) / n))
            for (r0, h0), (r1, h1) in zip(band, band[1:]):
                P = [(r0 * math.cos(a), h0, r0 * math.sin(a)), (r0 * math.cos(b), h0, r0 * math.sin(b)), (r1 * math.cos(b), h1, r1 * math.sin(b)), (r1 * math.cos(a), h1, r1 * math.sin(a))]
                f = lambda h: v0 + (v1 - v0) * (0.03 + 0.94 * (h - 0.418) / 0.284)
                g = lambda t: u1 + (u0 - u1) * t
                B.poly(m, F, P, [(math.cos(t), (0.56 - h) * 0.9, math.sin(t)) for t, h in ((a, h0), (b, h0), (b, h1), (a, h1))], [(g(i / n), f(h0)), (g((i + 1) / n), f(h0)), (g((i + 1) / n), f(h1)), (g(i / n), f(h1))])
    for r, h in ((0.7755, 0.414), (0.7755, 0.706)):
        B.lathe(LEAF, F, [(r - 0.004, h - 0.010), (r + 0.007, h), (r - 0.004, h + 0.010)], seg=seg)
    for r, h in ((0.724, 0.250), (0.722, 0.868)):
        for i in range(22):
            a = math.tau * (i + 0.5) / 22
            B.ball(CHINA, F, r * math.cos(a), h, r * math.sin(a), 0.030, 7, 4)
    B.lathe(LACQUER, F, [(0.640, 1.066), (0.700, 1.072), (0.706, 1.084), (0.690, 1.092)], seg=seg)
    # The tray for the player's gold: black outside, a gilt edge, dark red silk within.
    V = F.at(AT['purse'][0], T + 0.002, AT['purse'][1])
    w, d, h = 0.80, 0.68, 0.092
    out = [tuple(p) for p in corners([(w / 2, d / 2), (-w / 2, d / 2), (-w / 2, -d / 2), (w / 2, -d / 2)], 0.075, 4)][::-1]
    B.run(BLACK, V, [(-0.02, 0.0), (-0.004, 0.0), (0.012, 0.020), (0.014, h - 0.012)], out, closed=True)
    B.run(LEAF, V, [(0.014, h - 0.012)] + round_(-0.006, h - 0.012, 0.020, 0, 180, 5) + [(-0.026, h - 0.016)], out, closed=True)
    B.run(BLACK, V, [(-0.026, h - 0.016), (-0.040, 0.016)], out, closed=True)
    inn = [((abs(x) - 0.038) * (1 if x > 0 else -1), (abs(z) - 0.038) * (1 if z > 0 else -1)) for x, z in out]
    B.poly(WINE, V, [(x, 0.016, z) for x, z in inn], (0, 1, 0), [(x + 1.3, z + 0.6) for x, z in inn])
    return B


# ------------------------------------------------------------ on the tables

def cup(B, F, x, y, z, over=False):
    """A small porcelain cup with a red line under its lip, like the four the game puts at the seats, or one turned over."""
    k = 2.2
    T = F.at(x, y + (0.0486 * k if over else 0), z, pitch=math.pi if over else 0)
    B.lathe(CHINA, T, [(0.0, 0.004), (0.018, 0.003), (0.0215, 0), (0.0245, 0.0045), (0.0340, 0.0110), (0.0400, 0.0200), (0.0436, 0.0330)], seg=16, k=k, hard=60)
    B.lathe(LACQUER, T, [(0.0436, 0.0330), (0.0444, 0.0390)], seg=16, k=k, hard=70)
    B.lathe(CHINA, T, [(0.0444, 0.0390), (0.0450, 0.0465), (0.0444, 0.0484), (0.0430, 0.0478)] + ([] if over else [(0.0425, 0.036)]), seg=16, k=k, hard=60)
    if not over:
        disc(B, T, TEA, 0, 0.0426 * k, 0.0372 * k, 16)


def teapot(B, T):
    """A round pot of dark clay, hardly larger than an orange. Its spout points along +x."""
    B.lathe(CLAY, T, [(0.0, 0.0), (0.105, 0.0), (0.112, 0.010), (0.150, 0.045), (0.184, 0.100), (0.190, 0.145), (0.176, 0.195), (0.138, 0.236), (0.104, 0.250)], seg=26, hard=70)
    B.lathe(CLAY.stain(0.86), T, [(0.110, 0.246), (0.112, 0.256), (0.098, 0.268), (0.060, 0.286), (0.024, 0.294), (0.018, 0.304), (0.032, 0.316), (0.034, 0.330), (0.020, 0.342), (0.0, 0.345)], seg=20, hard=70)
    horn(B, CLAY, T, [(0.150, 0.100, 0), (0.235, 0.130, 0), (0.275, 0.200, 0), (0.320, 0.246, 0)], (0.046, 0.032, 0.022, 0.017), 9, 9)
    loop = curve([(-0.168, 0.200, 0), (-0.250, 0.238, 0), (-0.300, 0.190, 0), (-0.276, 0.120, 0), (-0.176, 0.085, 0)], 11)
    B.tube(CLAY, T, loop, 0.0165, 7)


POT_AT, POT_TURN, POT_TIP = (AT['service'][0] + 0.10, AT['service'][1] - 0.02), -math.pi / 2 + 0.55, (0.320, 0.246)


def bubble_tea(B, F, straw=PEONY, turn=0.4):
    """Milk tea with pearls: dark at the foot, pale at the top, a wide straw through the lid."""
    T = F.at(yaw=turn)
    bands = [(0.0, 0.078), (0.05, 0.0835), (0.13, 0.092), (0.22, 0.101), (0.30, 0.109)]
    for (h0, r0), (h1, r1), c in zip(bands, bands[1:], ('#a5713f', '#bd8a56', '#d2a673', '#e2c096')):
        B.lathe(M('plain', c, 0.10), T, [(r0, h0 + 0.006), (r1, h1 + 0.006)], seg=20)
    B.lathe(M('plain', '#a5713f', 0.1), T, [(0.0, 0.0), (0.070, 0.0), (0.078, 0.006)], seg=20)
    dark = M('plain', '#1c0e0a', 0.10)
    for i in range(30):
        a, row = i * 2.39996, i % 3
        r = 0.0765 + 0.0045 * row
        B.ball(dark, T, r * math.cos(a), 0.022 + 0.026 * row, r * math.sin(a), 0.0150, 6, 4)
    B.lathe(CHINA, T, [(0.109, 0.300), (0.1155, 0.306), (0.1155, 0.318), (0.108, 0.322), (0.0, 0.322)], seg=20, hard=50)
    for i in range(5):                                        # a flower printed on the lid
        a = math.tau * i / 5
        disc(B, T.at(0.052 * math.cos(a), 0, 0.052 * math.sin(a)), LACQUER, 0.0, 0.022, 0.3228, 9)
    B.tube(straw, T, [(-0.012, 0.300, 0.0), (0.046, 0.455, 0.012)], 0.0165, 9, caps=True)


def cakes(B, F):
    """Pineapple cakes on a blue and white plate, one cut open."""
    blue = M('plain', '#234a92', 0.13)
    B.lathe(CHINA, F, [(0.0, 0.0), (0.12, 0.0), (0.13, 0.010), (0.235, 0.034)], seg=32, hard=60)
    B.lathe(blue, F, [(0.235, 0.034), (0.262, 0.044), (0.265, 0.050), (0.258, 0.050), (0.232, 0.041)], seg=32, hard=60)
    B.lathe(CHINA, F, [(0.232, 0.041), (0.13, 0.020), (0.0, 0.017)], seg=32, hard=60)
    crust = M('plain', '#d99c46', 0.62)
    for x, y, z, t in ((-0.090, 0.022, 0.052, 0.10), (0.052, 0.022, 0.075, -0.16), (-0.070, 0.022, -0.074, -0.12), (0.0, 0.098, 0.0, 0.5)):
        B.block(crust, F.at(x, y, z, yaw=t), -0.068, 0.068, 0.0, 0.074, -0.052, 0.052, 0.014, 'x', 'y-')
    T = F.at(0.082, 0.022, -0.066, yaw=0.3)
    B.block(crust, T, -0.026, 0.050, 0.0, 0.074, -0.052, 0.052, 0.014, 'x', 'y-x-')
    B.quad(crust.stain(1.0), T, (-0.026, 0.0, -0.052), (-0.026, 0.0, 0.052), (-0.026, 0.074, 0.052), (-0.026, 0.074, -0.052), None, (-1, 0, 0))
    B.quad(M('plain', '#c05c10', 0.16), T, (-0.0265, 0.017, -0.036), (-0.0265, 0.017, 0.036), (-0.0265, 0.057, 0.036), (-0.0265, 0.057, -0.036), None, (-1, 0, 0))


def haws(B, F):
    """Three sticks of haws in sugar, laid on a long dish."""
    dish = [tuple(p) for p in corners([(0.27, 0.15), (-0.27, 0.15), (-0.27, -0.15), (0.27, -0.15)], 0.07, 4)][::-1]
    B.run(CHINA, F, [(-0.05, 0.0), (-0.035, 0.0), (0.0, 0.034), (-0.006, 0.040), (-0.012, 0.036), (-0.040, 0.014)], dish, closed=True)
    inn = [((abs(x) - 0.040) * (1 if x > 0 else -1), (abs(z) - 0.040) * (1 if z > 0 else -1)) for x, z in dish]
    B.poly(CHINA, F, [(x, 0.014, z) for x, z in inn], (0, 1, 0))
    red = M('plain', '#b8101a', 0.05)
    for j, (z, y, t) in enumerate(((-0.072, 0.056, 0.05), (0.070, 0.056, -0.04), (0.0, 0.112, 0.14))):
        T = F.at(0.0, y, z, yaw=t)
        B.tube(BAMBOO, T, [(-0.215, 0, 0), (0.335, 0, 0)], 0.0065, 5, caps=True)
        for i in range(5):
            B.ball(red, T, -0.165 + 0.078 * i, 0, 0, 0.0415, 10, 7, 0.95)
            B.lathe(M('plain', '#5a3a18', 0.8), T.at(-0.165 + 0.078 * i, 0.034, 0.012), [(0.011, 0.0), (0.007, 0.010), (0.0, 0.010)], seg=6)


def ware():
    """What stands on the four tables: on a black tray the clay pot and two cups; a steamer of bamboo for the dice; cups turned
    over, beside bubble tea. Pineapple cakes, or sugared haws."""
    B = Build('corner', 9)
    for q in range(4):
        a = q * math.pi / 2
        c = (math.sin(a) + math.cos(a)) * SIDE_D, (math.cos(a) - math.sin(a)) * SIDE_D
        F = X().at(c[0], FLOOR_Y + SIDE_T + 0.0035, c[1], yaw=a)
        S = F.at(AT['side'][0], 0, AT['side'][1], yaw=0.35)
        (haws if q % 2 else cakes)(B, S)
        if q == 1:
            V = F.at(AT['service'][0], 0, AT['service'][1])
            r = 0.46
            B.lathe(BLACK, V, [(r * 0.90, 0.0), (r * 0.95, 0.004), (r * 1.0, 0.028)], seg=40)
            B.lathe(LEAF, V, [(r * 1.0, 0.028)] + round_(r * 0.992, 0.036, 0.009, -60, 180, 5) + [(r * 0.970, 0.030)], seg=40)
            B.lathe(BLACK, V, [(r * 0.970, 0.030), (r * 0.935, 0.016), (0.0, 0.016)], seg=40)
            B.lathe(LEAF, V, [(r * 0.86, 0.0165), (r * 0.845, 0.0165)], seg=40)
            teapot(B, F.at(POT_AT[0], 0.016, POT_AT[1], yaw=POT_TURN))
            for dz in (-0.17, 0.17):
                cup(B, V, -0.29, 0.016, dz)
        elif q == 2:
            V = F.at(AT['dice'][0] - 0.02, 0, AT['dice'][1])
            r = 0.435
            B.lathe(BAMBOO, V, [(r * 0.97, 0.0), (r, 0.012), (r, 0.150), (r - 0.010, 0.158), (r - 0.040, 0.158), (r - 0.046, 0.150), (r - 0.046, 0.014)], seg=44, hard=40)
            for h in (0.036, 0.118):
                B.lathe(CANE, V, [(r * 1.001, h - 0.017), (r + 0.009, h - 0.013), (r + 0.009, h + 0.013), (r * 1.001, h + 0.017)], seg=44, hard=50)
            for i in range(4):                               # where the hoops are laced
                a_ = math.tau * i / 4 + 0.5
                U = V.at((r + 0.010) * math.cos(a_), 0, (r + 0.010) * math.sin(a_), yaw=math.pi / 2 - a_)
                for j in range(3):
                    B.block(BAMBOO, U, -0.030 + 0.024 * j, -0.018 + 0.024 * j, 0.016, 0.138, -0.004, 0.006, 0.002, 'y', 'z-')
            B.lathe(PEONY, V, [(r - 0.045, 0.015), (0.25, 0.015), (0.0, 0.015)], seg=44)
        else:
            V = F.at(AT['service'][0], 0, AT['service'][1])
            r = 0.255
            B.lathe(BLACK, V, [(r * 0.90, 0.0), (r * 0.97, 0.004), (r, 0.018)], seg=32)
            B.lathe(LEAF, V, [(r, 0.018)] + round_(r * 0.988, 0.022, 0.006, -60, 180, 4) + [(r * 0.965, 0.018), (r * 0.95, 0.012)], seg=32)
            B.lathe(BLACK, V, [(r * 0.95, 0.012), (0.0, 0.012)], seg=32)
            for i in range(3):
                t = math.tau * i / 3 + 0.4
                cup(B, V, 0.125 * math.cos(t), 0.012, 0.125 * math.sin(t), True)
            bubble_tea(B, F.at(-0.05, 0, -0.76), M('plain', ('#d8486e', '#2f8f68')[q > 0], 0.3), 0.4 + q)
    return B


def lamp():
    """A great paper lantern, a branch of plum in flower painted round it; gilt caps, small tassels round the upper one and a
    large one below. Its origin is where the game hangs a lamp; the paper bellies out above that."""
    B = Build('corner', 5)
    F = X()
    R, H, Y = 1.17, 0.80, 0.44
    ribs = 24
    TOP = 0.88
    r_of = lambda h: R * (1 - abs(h / H) ** 2.5) ** (1 / 2.1)

    def at(a, h, lift=0.0):
        """On the paper: `a` round it, `h` up from its middle. The paper sinks a little between two ribs."""
        k = (a / math.tau * ribs) % 1.0
        r = r_of(h) - 0.022 * (1 - (2 * k - 1) ** 2) + lift
        return (r * math.cos(a), Y + h, r * math.sin(a))
    n = 22
    steps = [H * math.sin(math.radians(TOP * 90 * (2 * j / n - 1))) for j in range(n + 1)]
    for i in range(ribs):
        for j in range(n):
            for p in range(2):
                a0, a1 = math.tau * (i + p / 2) / ribs, math.tau * (i + (p + 1) / 2) / ribs
                h0, h1 = steps[j], steps[j + 1]
                h = (h0 + h1) / 2 / H
                e = math.exp(-((h + 0.14) / 0.50) ** 2)
                c = tuple(p + (q - p) * e for p, q in zip((0.90, 0.46, 0.17), (1.0, 0.80, 0.46)))
                m = (math.cos((a0 + a1) / 2), h * 0.9, math.sin((a0 + a1) / 2))
                B.poly(M('glow', c, emit=round(0.72 + 0.86 * e, 3)), F, [at(a0, h0), at(a1, h0), at(a1, h1), at(a0, h1)], m)
        # a rib of split bamboo shows through
        a = math.tau * i / ribs
        for h0, h1 in zip(steps, steps[1:]):
            w = 0.006 / r_of((h0 + h1) / 2)
            B.poly(M('glow', '#c98a48', emit=0.85), F, [at(a - w, h0, 0.004), at(a + w, h0, 0.004), at(a + w, h1, 0.004), at(a - w, h1, 0.004)], (math.cos(a), 0, math.sin(a)))

    # what is painted on it
    def stroke(pts, w0, w1, c, e, lift=0.010):
        pts = [(p.x, p.y) for p in curve([(a, h, 0) for a, h in pts], max(8, round(9 * abs(pts[-1][0] - pts[0][0]) * ribs / math.tau)))]
        n = len(pts)
        for i in range(n - 1):
            (a, h), (b, k) = pts[i], pts[i + 1]
            s = r_of((h + k) / 2)
            dx, dy = (b - a) * s, k - h
            l = math.hypot(dx, dy) or 1.0
            nx, ny = -dy / l, dx / l
            u, v = (w0 + (w1 - w0) * i / (n - 1)) / 2, (w0 + (w1 - w0) * (i + 1) / (n - 1)) / 2
            q = [(a - nx * u / s, h - ny * u), (b - nx * v / s, k - ny * v), (b + nx * v / s, k + ny * v), (a + nx * u / s, h + ny * u)]
            B.poly(M('glow', c, emit=e), F, [at(x, y, lift) for x, y in q], (math.cos(a), 0.1, math.sin(a)))

    def dab(a, h, pts, c, e, lift):
        s = r_of(h)
        B.poly(M('glow', c, emit=e), F, [at(a + x / s, h + y, lift) for x, y in pts], (math.cos(a), h / H * 0.6, math.sin(a)))

    def flower(a, h, r, c, turn, e=1.0):
        for i in range(5):
            t = turn + math.tau * i / 5
            o = (0.56 * r * math.cos(t), 0.56 * r * math.sin(t))
            dab(a, h, [(o[0] + 0.50 * r * math.cos(t + q), o[1] + 0.50 * r * math.sin(t + q)) for q in (math.tau * j / 9 for j in range(9))], c, e * (1.0 if i % 2 else 0.90), 0.016 + 0.0008 * i)
        dab(a, h, [(0.26 * r * math.cos(q), 0.26 * r * math.sin(q)) for q in (math.tau * j / 7 for j in range(7))], '#ffd24a', 1.5, 0.021)
        for i in range(5):
            t = turn + math.tau * (i + 0.5) / 5
            dab(a, h, [(0.52 * r * math.cos(t) + 0.055 * r * math.cos(q), 0.52 * r * math.sin(t) + 0.055 * r * math.sin(q)) for q in (0, 2.1, 4.2)], '#ffd24a', 1.5, 0.0215)
    rnd = random.Random(21)
    for g in range(3):                                       # three branches follow one another round it
        o = math.tau * g / 3
        main = [(o + 0.10 + 1.62 * t, -0.42 + 0.72 * t + 0.10 * math.sin(5.2 * t + g)) for t in (i / 14 for i in range(15))]
        stroke(main, 0.066, 0.016, '#54241a', 0.62)
        for t, da, dh, w in ((0.22, 0.30, 0.40, 0.030), (0.42, 0.34, -0.26, 0.026), (0.58, 0.22, 0.30, 0.022), (0.76, 0.30, -0.22, 0.018)):
            i = int(t * 14)
            a, h = main[i]
            twig = [(a + da * q, h + dh * q ** 1.25 * (0.9 + 0.1 * g)) for q in (j / 6 for j in range(7))]
            stroke(twig, w, 0.008, '#54241a', 0.62)
            for q in (3, 5, 6):
                x, y = twig[q]
                c = ('#e02a48', '#ff6f8e', '#fff2ea')[(q + g + i) % 3]
                flower(x + rnd.uniform(-0.03, 0.03), y + rnd.uniform(-0.03, 0.03), rnd.uniform(0.070, 0.108) if q != 6 else 0.055, c, rnd.uniform(0, 6), 1.0 if c != '#fff2ea' else 1.5)
        for i in (3, 7, 10, 13):
            c = ('#e02a48', '#fff2ea', '#ff6f8e', '#e02a48')[(i + g) % 4]
            flower(main[i][0], main[i][1] + rnd.uniform(-0.05, 0.05), rnd.uniform(0.085, 0.122), c, rnd.uniform(0, 6), 1.0 if c != '#fff2ea' else 1.5)
        for i in range(5):                                   # petals in the wind
            a, h = o + 1.25 + 0.17 * i, -0.30 - 0.055 * (i % 3) + 0.02 * i
            t = rnd.uniform(0, 3)
            dab(a, h, [(0.030 * math.cos(q) * math.cos(t) - 0.016 * math.sin(q) * math.sin(t), 0.030 * math.cos(q) * math.sin(t) + 0.016 * math.sin(q) * math.cos(t)) for q in (math.tau * j / 7 for j in range(7))], '#ff6f8e', 1.0, 0.009)

    # the caps
    for s in (-1, 1):
        h = steps[-1] * s
        r = r_of(h)
        V = F.at(0, Y + h, 0) if s > 0 else F.at(0, Y + h, 0, pitch=math.pi)
        B.lathe(LACQUER, V, [(r + 0.012, -0.050), (r + 0.030, -0.010), (r + 0.004, 0.034), (r - 0.05, 0.074)], seg=36, hard=60)
        B.lathe(LEAF, V, [(r + 0.012, -0.066), (r + 0.026, -0.056), (r + 0.016, -0.042)], seg=36)
        B.lathe(LEAF, V, [(r - 0.05, 0.074), (r - 0.036, 0.088), (r - 0.05, 0.102), (r - 0.09, 0.102), (r - 0.13, 0.090)], seg=36, hard=60)
        for i in range(18):                                  # cusps that lie on the paper
            a = math.tau * i / 18
            c, q = math.cos(a), math.sin(a)
            n = Vector((c, 0.7, q)).normalized()
            t = Vector((-q, 0, c))
            u = t.cross(n).normalized()
            u = u if u.y < 0 else -u
            o = Vector((c * (r + 0.026), -0.052, q * (r + 0.026)))
            g = math.pi * (r + 0.03) / 18
            pts = [o + t * g * x + u * 0.10 * y for x, y in ((-0.98, 0.0), (0.98, 0.0), (0.92, 0.38), (0.50, 0.66), (0.0, 1.0), (-0.50, 0.66), (-0.92, 0.38))]
            B.poly(LEAF, V, [tuple(p + n * 0.006) for p in pts], tuple(n))
    # A lit ring inside the lower cap: the light that falls on the table.
    lo = steps[0]
    B.lathe(M('glow', '#ffe2b0', emit=1.7), F, [(0.0, Y + lo - 0.060), (r_of(lo) - 0.13, Y + lo - 0.060)], seg=24)
    # arms over the upper cap, a tassel at the end of each
    y = Y + steps[-1]
    for i in range(6):
        V = F.at(0, 0, 0, yaw=-math.tau * (i + 0.5) / 6)
        horn(B, LEAF, V, [(0.30, y + 0.095, 0), (0.52, y + 0.235, 0), (0.80, y + 0.170, 0), (1.03, y + 0.200, 0), (1.09, y + 0.270, 0), (1.04, y + 0.325, 0)], (0.034, 0.028, 0.022, 0.014), 7, 14)
        B.ball(LEAF, V, 1.035, y + 0.326, 0, 0.031, 8, 5)
        horn(B, LEAF, V, [(0.62, y + 0.225, 0), (0.70, y + 0.290, 0), (0.66, y + 0.345, 0), (0.605, y + 0.320, 0)], (0.017, 0.010), 6, 8)
        x = 1.0
        B.tube(SILK, V, [(x, y + 0.190, 0), (x, y - 0.02, 0)], 0.009, 4)
        B.ball(JADE, V, x, y + 0.085, 0, 0.040, 9, 6)
        B.ball(LEAF, V, x, y + 0.038, 0, 0.020, 7, 4)
        tassel(B, SILK, V, x, y - 0.012, 0, 0.98)
    B.lathe(LEAF, F, [(r_of(steps[-1]) - 0.10, y + 0.096), (0.20, y + 0.130), (0.120, y + 0.190), (0.085, y + 0.270), (0.115, y + 0.320), (0.070, y + 0.385), (0.032, y + 0.420), (0.0, y + 0.430)], seg=24, hard=60)
    B.tube(SILK, F, [(0, y + 0.40, 0), (0, 3.72, 0)], 0.030, 7)
    B.lathe(LEAF, F, [(0.0, 3.28), (0.085, 3.30), (0.15, 3.36), (0.17, 3.44), (0.17, 3.50)], seg=18)
    # below: a jade ring between two gilt beads, and the great tassel
    y = Y + lo - 0.09
    B.lathe(LEAF, F, [(0.0, y - 0.07), (0.060, y - 0.05), (0.080, y - 0.01), (0.070, y + 0.03), (0.030, y + 0.05)], seg=16)
    B.tube(JADE, F, [(0.075 * math.cos(t), y - 0.150 + 0.075 * math.sin(t), 0) for t in (math.tau * i / 16 for i in range(16))], 0.022, 7, closed=True)
    B.ball(LEAF, F, 0, y - 0.262, 0, 0.044, 10, 6)
    B.lathe(SILK, F, [(0.030, y - 0.285), (0.062, y - 0.315), (0.076, y - 0.360), (0.066, y - 0.385)][::-1], seg=14)
    B.lathe(LEAF, F, [(0.066, y - 0.400), (0.074, y - 0.392), (0.066, y - 0.384)], seg=14)
    B.lathe(SILK, F, [(0.0, y - 0.800), (0.100, y - 0.800), (0.094, y - 0.62), (0.070, y - 0.400)], seg=18, hard=50)
    return B


SET = dict(chair=chair, side=side, ware=ware, lamp=lamp)
# What the game must know of each: joinery throws shadows, and where the tea pours from (furniture.ts).
SAYS = dict(chair=dict(solid=True), ware=dict(spout=[round(v, 3) for v in (POT_AT[0] + POT_TIP[0] * math.cos(POT_TURN), FLOOR_Y + SIDE_T + 0.0195 + POT_TIP[1], POT_AT[1] - POT_TIP[0] * math.sin(POT_TURN))]))
