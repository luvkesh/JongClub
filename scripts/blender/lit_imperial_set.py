"""The Forbidden City's own furniture (see lit_set.py): the emperor's armchair, whose rail is two golden dragons that look out
over its arms; a table of carved cinnabar lacquer; tea in imperial yellow, tangerines, court cakes, a jade sceptre;
and a palace lantern of painted silk with six dragons under its eaves.
"""
import math
import random

from mathutils import Vector

import imperial_art
from lit_kit import FLOOR_Y, M, X, Build
from lit_rooms import round_
from lit_set import AT, SIDE_D, SIDE_T, beam, board, curve, disc, horn, printed
from lit_set import corners as rounded
from lit_taipei_set import cloud
from palace_things import TAU, both, corners, flame, frame_at, head, prism, serpent, tassel6

ART = imperial_art.layout()[2]
OX = M('plain', '#5a130c', 0.17)                 # lacquer the colour of ox blood
RED = M('plain', '#9c1d12', 0.18)                # and of cinnabar
GILT = M('plain', '#cf9b3c', 0.34)               # leaf over carved wood
GOLD = M('plain', '#dcae52', 0.25, 1.0)          # small gilt bronze
PEARL = M('plain', '#f6efdc', 0.12)
YELLOW = M('plain', '#e2aa26', 0.10)             # the glaze that only the emperor's table might have
CHINA = M('plain', '#f6f2e8', 0.10)
TEA = M('plain', '#b06a1a', 0.06)
BLUE = M('plain', '#1f3a78', 0.62)               # silk
CORD = M('plain', '#23427f', 0.7)
JADE = M('plain', '#5f9f7c', 0.10)
LEAFG = M('plain', '#3f7a3c', 0.5)
SILK = M('plain', '#c02a1c', 0.7)


def on(B, m, region, F, a, b, u0, u1, y0, y1, o=0.0, lean=0.0):
    """A picture on an upright board that runs from a to b in plan; it faces away from the middle of the piece, `o` before it."""
    a, b = Vector(a), Vector(b)
    t = (b - a).normalized()
    n = Vector((t.y, -t.x))
    n = n if n.dot((a + b) / 2) > 0 else -n
    n = -n if o < -0.5 else n
    o = o + 1.0 if o < -0.5 else o
    r = Vector((n.y, -n.x))                                                # to the right, as one looks at it
    p, q = a.lerp(b, u0) + n * o, a.lerp(b, u1) + n * o
    if (q - p).dot(r) < 0:
        p, q = q, p
    k0, c0, k1, c1 = region
    B.poly(m, F, [(p.x, y0, p.y), (q.x, y0, q.y), (q.x, y1, q.y), (p.x, y1, p.y)], (n.x, 0, n.y), [(k0, c0), (k1, c0), (k1, c1), (k0, c1)])


def apron(B, F, a, b, top, deep, name='strip', wide=0.46):
    """The board under a seat or a table: its lower line curls at both ends and hangs straight between, with a painted panel."""
    half = [(0.0, -1.0), (0.022, -0.98), (0.050, -0.80), (0.075, -0.60), (0.110, -0.48), (0.150, -0.47), (0.180, -0.58), (0.200, -0.72), (0.235, -0.82), (0.30, -0.84), (0.42, -0.84)]
    edge = [(u, top + deep * v) for u, v in half + [(1 - u, v) for u, v in half[::-1]]]
    board(B, OX, GILT, F, a, b, edge, top)
    L = math.dist(a, b)
    h = deep * 0.84 - 0.022
    w = h * 230 / 78
    n = max(1, int(L * 0.56 / w))
    for i in range(n):
        c = 0.5 + (i - (n - 1) / 2) * w / L
        on(B, M('art', '#ffffff', 0.32), ART[name], F, a, b, c - w / L / 2, c + w / L / 2, top - h - 0.006, top - 0.006, -0.009)


def studs(B, F, path, y, step, o=0.0, r=0.017):
    """Gilt lozenges along a sunk band."""
    for (x0, z0), (x1, z1) in zip(path, path[1:] + path[:1]):
        L = math.hypot(x1 - x0, z1 - z0)
        n = int(L / step)
        if n < 1:
            continue
        t = Vector(((x1 - x0) / L, 0, (z1 - z0) / L))
        q = Vector((t.z, 0, -t.x))
        q = q if q.x * (x0 + x1) + q.z * (z0 + z1) > 0 else -q
        for i in range(n):
            c = Vector((x0, y, z0)) + t * (L * (i + 0.5) / n) + q * o
            up = Vector((0, 1, 0))
            pts = [c - t * r * 1.5, c - up * r, c + t * r * 1.5, c + up * r]
            for p_, q_ in zip(pts, pts[1:] + pts[:1]):
                B.poly(GILT, F, [tuple(p_), tuple(q_), tuple(c + q * r * 0.45)], tuple(q + ((p_ + q_) / 2 - c) * 16))


def cabriole(B, F, x, z, top, k=1.0, foot=0.112):
    """A leg that swells under the seat, draws in and turns out again over the floor frame, with gilt leaves on its knee."""
    sx, sz = (1 if x > 0 else -1), (1 if z > 0 else -1)
    d = lambda v: (x + sx * v * k, z + sz * v * k)
    ys = [top, top - 0.13 * (top - foot) / 0.7, top - 0.36 * (top - foot) / 0.7, top - 0.56 * (top - foot) / 0.7, foot + 0.05, foot]
    pts = [(*d(o), y) for o, y in zip((0.0, 0.034, 0.010, -0.022, 0.008, 0.016), ys)]
    beam(B, OX, F, curve([(a, y, c) for a, c, y in pts], 10), 0.098 * k, 0.098 * k, 0.020 * k,
         size=lambda t: 1.18 - 0.50 * min(1.0, t / 0.62) + 0.42 * max(0.0, (t - 0.70) / 0.30) ** 1.4)
    e = Vector((sx, 0, sz)).normalized()
    s = e.cross(Vector((0, 1, 0)))
    r = 0.098 * k * 0.62
    c = Vector((x, top - 0.045 * k, z)) + e * (0.048 * k * 1.41 + r)                    # leaves that lie on the knee and follow it down
    for a, L, w, o in ((-0.75, 0.095, 0.046, -0.10), (0.75, 0.095, 0.046, -0.10), (0.0, 0.185, 0.056, -0.20)):
        flame(B, F, c + s * a * 0.02 * k, Vector((0, -1, 0)) * math.cos(a) + s * math.sin(a) * 0.8 + e * o, s * math.cos(a) + Vector((0, 1, 0)) * math.sin(a), e, L * k, w * k, GILT)
    B.ball(GILT, F, d(0.055)[0], foot + 0.040 * k, d(0.055)[1], 0.030 * k, 7, 4)


def chair():
    B = Build('corner', 41)
    F = X()
    # A frame on the floor, on four gilt feet; legs over it.
    plan = [(0.600, 0.530), (-0.600, 0.530), (-0.668, -0.600), (0.668, -0.600)]
    path = [tuple(p) for p in rounded(plan, 0.05, 2)][::-1]
    B.run(OX, F, [(-0.072, 0.040), (0.0, 0.040), (0.0, 0.094)], path, closed=True)
    B.run(GILT, F, [(0.0, 0.094), (0.005, 0.102), (-0.004, 0.112)], path, closed=True)
    B.run(OX, F, [(-0.004, 0.112), (-0.072, 0.112), (-0.072, 0.040)], path, closed=True)
    for x, z in ((0.615, -0.548), (-0.615, -0.548), (0.552, 0.480), (-0.552, 0.480)):
        B.block(GILT, F, x - 0.048, x + 0.048, 0.0, 0.041, z - 0.044, z + 0.044, 0.006, 'x', 'y-y+')
        cabriole(B, F, x, z, 0.80)
    # The seat: moulded, a gilt line round it, a sunk band of lozenges under it, aprons with painted panels.
    plan = [(0.572, 0.505), (-0.572, 0.505), (-0.640, -0.560), (0.640, -0.560)]
    path = [tuple(p) for p in rounded(plan, 0.045, 2)][::-1]
    B.run(OX, F, [(-0.030, 0.780), (-0.030, 0.866), (-0.012, 0.876)] + round_(-0.012, 0.888, 0.012, -90, 0, 2) + [(0.0, 0.912)], path, closed=True)
    B.run(GILT, F, [(0.0, 0.912)] + round_(0.0, 0.924, 0.011, -90, 90, 3) + [(0.0, 0.936)], path, closed=True)
    B.run(OX, F, [(0.0, 0.936), (0.0, 0.980)] + round_(-0.018, 0.980, 0.018, 0, 90, 2) + [(-0.11, 0.998)], path, closed=True)
    studs(B, F, path, 0.828, 0.085, -0.029)
    for a, b in (((0.545, 0.500), (-0.545, 0.500)), ((-0.592, 0.420), (-0.630, -0.480)), ((-0.560, -0.558), (0.560, -0.558)), ((0.630, -0.480), (0.592, 0.420))):
        apron(B, F, a, b, 0.792, 0.205)
    seat = rounded([(-0.535, 0.440), (0.535, 0.440), (0.606, -0.545), (-0.606, -0.545)], 0.09, 4)
    dome = [(0.0, 0.225), (0.3, 0.22), (0.55, 0.208), (0.75, 0.186), (0.88, 0.158), (0.95, 0.130), (0.985, 0.100), (1.0, 0.072), (0.995, 0.03), (0.985, 0.0)]
    printed(B, F, seat, dome, 0.998, ART['roundel'])
    B.tube(CORD, F, [(p.x, 1.070, p.y) for p in seat], 0.0135, 5, closed=True)

    # The back: a tall board, a golden dragon rising from the sea on either face, a pearl in flames over it.
    lean = 0.10
    T = F.at(0, 1.0, 0.455, pitch=lean)
    u0, v0, u1, v1 = ART['splat']
    w, h = 0.236, 1.085
    for s in (-1, 1):
        z = 0.018 * s
        B.poly(M('art', '#ffffff', 0.30), T, [(-s * w, 0.025, z), (s * w, 0.025, z), (s * w, 0.025 + h, z), (-s * w, 0.025 + h, z)], (0, 0, s), [(u0, v0), (u1, v0), (u1, v1), (u0, v1)])
        arch = [(w, h + 0.02), (0.21, h + 0.065), (0.12, h + 0.118), (0.0, h + 0.138), (-0.12, h + 0.118), (-0.21, h + 0.065), (-w, h + 0.02)]
        B.poly(OX, T, [(x, y, z) for x, y in arch], (0, 0, s))
        for d in (-1, 1):
            flame(B, T, (0, h + 0.050, z * 1.05), (d, 0.10, 0), (0, d, 0), (0, 0, s), 0.19, 0.055, GILT)
    beam(B, GILT, T, [(-0.262, -0.01, 0), (-0.262, 0.55, 0), (-0.262, h + 0.01, 0), (-0.226, h + 0.085, 0), (-0.128, h + 0.144, 0), (0, h + 0.166, 0), (0.128, h + 0.144, 0), (0.226, h + 0.085, 0), (0.262, h + 0.01, 0), (0.262, 0.55, 0), (0.262, -0.01, 0)],
         0.060, 0.050, 0.014, (0, 0, 1))
    cloud(B, GILT, GOLD, T, 0.0, h + 0.176, 0.112, -0.024, 0.024)
    y = h + 0.292
    B.ball(PEARL, T, 0, y, 0, 0.047, 10, 7)
    for i in range(5):
        a = math.radians(-76 + 38 * i)
        d = Vector((math.sin(a), math.cos(a), 0))
        for s in (-1, 1):
            flame(B, T, d * 0.036 + Vector((0, y, 0.006 * s)), d, (d.y * s, -d.x * s, 0), (0, 0, s), 0.125 + 0.035 * (i == 2), 0.062, GILT)

    # The rail: two dragons, their tails crossed behind the board, their heads over the arms.
    k = 0.250
    for s in (-1, 1):
        lift = 0.014 * s
        way = curve([(s * x, y + (lift if x < 0.3 else 0), z + (lift if x < 0.3 else 0)) for x, y, z in (
            (-0.175, 2.150, 0.640), (0.020, 2.050, 0.645), (0.225, 1.985, 0.610), (0.440, 1.890, 0.522), (0.606, 1.775, 0.352), (0.674, 1.668, 0.130), (0.672, 1.598, -0.110), (0.660, 1.570, -0.310), (0.676, 1.578, -0.440))], 30)
        n = len(way) - 1
        R = [0.014 + 0.050 * min(1.0, i / n * 1.9) ** 0.8 - 0.008 * max(0.0, (i / n - 0.75) / 0.25) for i in range(n + 1)]
        side = [Vector((p.x, 0, p.z)).normalized() + Vector((0, 0.55, 0)) for p in way]
        fr = serpent(B, F, way, [tuple(v) for v in side], R, GILT, seg=8, fin=0.75, hide=ART['scales'])
        c, t, a, b = fr[-1]
        fwd = Vector((s * 0.22, -0.02, -1)).normalized()
        head(B, frame_at(F, c + fwd * 0.42 * k, fwd, (0, 1, 0), k), GILT, fine=False, hide=ART['scales'])
        c, t, a, b = fr[0]                                                 # its tail: a tuft of three blades
        for q in (-1, 0, 1):
            for e in (-1, 1):
                d = -t * math.cos(q * 0.5) + b.cross(t) * math.sin(q * 0.5)
                flame(B, F, c, d, d.cross(b) * e, b * e, 0.150 - 0.03 * abs(q), 0.050, GILT)
        # posts under it, in gilt collars
        for foot, mid, top, r in (((0.606, 0.985, -0.478), ((0.640, 1.150, -0.512), (0.628, 1.360, -0.420)), (0.664, 1.545, -0.350), 0.029),
                                  ((0.624, 0.985, -0.030), ((0.638, 1.200, -0.030), (0.655, 1.420, -0.026)), (0.673, 1.590, -0.020), 0.024),
                                  ((0.548, 0.985, 0.440), ((0.548, 1.250, 0.440), (0.550, 1.550, 0.438)), (0.556, 1.800, 0.424), 0.029)):
            pts = [(s * x, y, z) for x, y, z in (foot, *mid, top)]
            horn(B, OX, F, pts, (r * 1.15, r, r * 0.94, r * 0.90), 7, 7)
            B.lathe(GILT, F, [(r * 1.1, 0.0), (r * 1.62, 0.012), (r * 1.1, 0.030)], s * foot[0], 0.996, foot[2], 8)
        # painted panels under the arms, and beside the board
        for a_, b_, name, y1 in (((s * 0.612, -0.450), (s * 0.556, 0.412), 'strip', 1.296), ((s * 0.525, 0.452), (s * 0.290, 0.470), 'skirt', 1.268)):
            for o in (0.010, -1.0 + 0.010):
                on(B, M('art', '#ffffff', 0.32), ART[name], F, a_, b_, 0.0, 1.0, 1.004, y1, o)
            B.tube(GILT, F, [(a_[0], y1 + 0.004, a_[1]), ((a_[0] + b_[0]) / 2, y1 + 0.004, (a_[1] + b_[1]) / 2), (b_[0], y1 + 0.004, b_[1])], 0.017, 6)
    return B


def side():
    B = Build('corner', 43)
    F = X()
    T, H = SIDE_T, 1.06
    square = lambda e, r=0.05, n=2: [tuple(p) for p in rounded([(e, e), (-e, e), (-e, -e), (e, -e)], r, n)][::-1]
    # Four panels of cinnabar lacquer, carved with peonies, in gilt beading.
    u0, v0, u1, v1 = ART['tihong']
    B.quad(GILT, F, (-H + 0.075, T - 0.0015, H - 0.075), (H - 0.075, T - 0.0015, H - 0.075), (H - 0.075, T - 0.0015, -H + 0.075), (-H + 0.075, T - 0.0015, -H + 0.075), None, (0, 1, 0))
    a, b = 0.012, H - 0.092
    for sx in (-1, 1):
        for sz in (-1, 1):
            x0, x1, z0, z1 = min(sx * a, sx * b), max(sx * a, sx * b), min(sz * a, sz * b), max(sz * a, sz * b)
            B.poly(M('art', '#ffffff', 0.30), F, [(x0, T + 0.0012, z1), (x1, T + 0.0012, z1), (x1, T + 0.0012, z0), (x0, T + 0.0012, z0)], (0, 1, 0), [(u0, v0), (u1, v0), (u1, v1), (u0, v1)])
    p = square(H, 0.11, 3)
    B.run(OX, F, [(-0.080, T - 0.002)] + round_(-0.020, T - 0.014, 0.014, 90, 0, 3)[:0] + [(-0.080, T + 0.006), (-0.026, T + 0.006), (-0.012, T + 0.001), (-0.006, T - 0.012)][::-1], p, closed=True)
    B.run(GILT, F, [(-0.012, T - 0.040), (0.004, T - 0.034), (0.008, T - 0.024), (0.004, T - 0.015), (-0.006, T - 0.012)], p, closed=True)
    B.run(OX, F, [(-0.030, T - 0.096), (-0.018, T - 0.090), (-0.006, T - 0.074), (-0.012, T - 0.040)], p, closed=True)
    B.run(OX, F, [(-0.070, T - 0.215), (-0.070, T - 0.108), (-0.030, T - 0.096)], p, closed=True)
    studs(B, F, p, T - 0.150, 0.118, -0.069, 0.024)
    e = H - 0.045
    for c, d in (((e - 0.07, e), (-e + 0.07, e)), ((-e, e - 0.07), (-e, -e + 0.07)), ((-e + 0.07, -e), (e - 0.07, -e)), ((e, -e + 0.07), (e, e - 0.07))):
        apron(B, F, c, d, T - 0.196, 0.262)
    q = square(H - 0.055, 0.06)
    B.run(OX, F, [(-0.090, 0.046), (0.0, 0.046), (0.0, 0.116)], q, closed=True)
    B.run(GILT, F, [(0.0, 0.116), (0.006, 0.126), (-0.004, 0.136)], q, closed=True)
    B.run(OX, F, [(-0.004, 0.136), (-0.090, 0.136), (-0.090, 0.046)], q, closed=True)
    for sx in (-1, 1):
        for sz in (-1, 1):
            x, z = sx * (H - 0.120), sz * (H - 0.120)
            B.block(GILT, F, x - 0.06, x + 0.06, 0.0, 0.047, z - 0.06, z + 0.06, 0.008, 'x', 'y-y+')
            cabriole(B, F, x, z, T - 0.190, 1.28, 0.136)
    # The tray for the player's gold: cinnabar with a gilt edge, blue silk within.
    V = F.at(AT['purse'][0], T + 0.003, AT['purse'][1])
    w, d, h = 0.80, 0.68, 0.092
    out = [tuple(v) for v in rounded([(w / 2, d / 2), (-w / 2, d / 2), (-w / 2, -d / 2), (w / 2, -d / 2)], 0.075, 4)][::-1]
    B.run(RED, V, [(-0.02, 0.0), (-0.004, 0.0), (0.012, 0.020), (0.014, h - 0.012)], out, closed=True)
    B.run(GOLD, V, [(0.014, h - 0.012)] + round_(-0.006, h - 0.012, 0.020, 0, 180, 5) + [(-0.026, h - 0.016)], out, closed=True)
    B.run(RED, V, [(-0.026, h - 0.016), (-0.040, 0.016)], out, closed=True)
    inn = [((abs(x) - 0.038) * (1 if x > 0 else -1), (abs(z) - 0.038) * (1 if z > 0 else -1)) for x, z in out]
    B.poly(BLUE, V, [(x, 0.016, z) for x, z in inn], (0, 1, 0))
    return B


# ------------------------------------------------------------ on the tables

def swap(region, a=0.0, b=1.0):
    """A picture to wrap round turned work, the way it reads from outside; from `a` to `b` of its height."""
    u0, v0, u1, v1 = region
    return (u1, v0 + (v1 - v0) * a, u0, v0 + (v1 - v0) * b)


def teapot(B, T):
    """Imperial yellow, a green and a purple dragon after two pearls round it. Its spout points along +x."""
    art = M('art', '#ffffff', 0.10)
    B.lathe(GOLD, T, [(0.0, 0.0), (0.108, 0.0), (0.112, 0.008), (0.104, 0.022)], seg=26)
    B.lathe(art, T, [(0.104, 0.022), (0.150, 0.048), (0.185, 0.100), (0.193, 0.150), (0.182, 0.200), (0.150, 0.240)], seg=30, hard=70, region=swap(ART['bowl'], 0.02, 0.98))
    B.lathe(YELLOW, T, [(0.150, 0.240), (0.110, 0.258), (0.100, 0.262)], seg=26, hard=70)
    B.lathe(GOLD, T, [(0.106, 0.258), (0.112, 0.266), (0.104, 0.274)], seg=26)
    B.lathe(YELLOW.stain(0.95), T, [(0.104, 0.272), (0.080, 0.290), (0.045, 0.304), (0.024, 0.310)], seg=22, hard=70)
    B.lathe(GOLD, T, [(0.026, 0.308), (0.032, 0.316), (0.016, 0.324)], seg=12)
    B.ball(PEARL, T, 0, 0.346, 0, 0.027, 10, 7)
    horn(B, YELLOW, T, [(0.160, 0.098, 0), (0.240, 0.124, 0), (0.276, 0.196, 0), (0.322, 0.262, 0)], (0.046, 0.032, 0.022, 0.016), 9, 9)
    horn(B, GOLD, T, [(0.308, 0.240, 0), (0.322, 0.262, 0), (0.328, 0.272, 0)], (0.0195, 0.0190, 0.0185), 9, 2)
    B.tube(GOLD, T, curve([(-0.166, 0.214, 0), (-0.246, 0.262, 0), (-0.306, 0.206, 0), (-0.282, 0.128, 0), (-0.180, 0.092, 0)], 12), 0.0155, 7)


POT_AT, POT_TURN, POT_TIP = (AT['service'][0] + 0.10, AT['service'][1] - 0.02), -math.pi / 2 + 0.55, (0.326, 0.268)


def bowl(B, F, x, y, z, lid=False):
    """A tea bowl of the same service on a gilt saucer; `lid`: covered."""
    T = F.at(x, y, z)
    B.lathe(GOLD, T, [(0.0, 0.004), (0.050, 0.003), (0.090, 0.012), (0.128, 0.020), (0.131, 0.025), (0.124, 0.026), (0.080, 0.016), (0.0, 0.014)][1:], seg=22, hard=50)
    B.lathe(M('art', '#ffffff', 0.10), T, [(0.044, 0.017), (0.052, 0.024), (0.078, 0.046), (0.096, 0.082), (0.104, 0.112)], seg=26, hard=70, region=swap(ART['bowl'], 0.02, 0.98))
    B.lathe(GOLD, T, [(0.104, 0.112), (0.107, 0.116), (0.103, 0.119)], seg=26)
    if lid:
        B.lathe(YELLOW, T, [(0.096, 0.114), (0.082, 0.138), (0.050, 0.156), (0.028, 0.162)], seg=22, hard=70)
        B.lathe(GOLD, T, [(0.026, 0.160), (0.026, 0.168), (0.040, 0.182), (0.036, 0.186), (0.0, 0.178)], seg=14)
    else:
        B.lathe(CHINA, T, [(0.103, 0.118), (0.096, 0.100), (0.093, 0.092)], seg=22)
        disc(B, T, TEA, 0, 0.094, 0.094, 22)


def tangerine(B, F, x, y, z, r=0.080, turn=0.0, tip=0.0):
    """A tangerine with its stalk, and a leaf still on it: gold on the tree, for luck."""
    T = F.at(x, y, z, yaw=turn, pitch=tip)
    n0 = len(B.tint)
    prof = [(0.0, 0.05), (0.55, 0.10), (0.88, 0.40), (1.0, 0.84), (0.92, 1.28), (0.66, 1.58), (0.34, 1.68), (0.14, 1.63), (0.0, 1.58)]
    B.lathe(M('plain', '#ea7f16', 0.36), T, [(a * r, b * r) for a, b in prof], seg=14, hard=80)
    back = T.m.inverted()
    for i in range(n0, len(B.tint)):
        h = (back @ Vector(B.pos[i])).y / r
        k = 0.74 + 0.26 * min(1.0, h / 0.9)
        B.tint[i] = tuple(v * k for v in B.tint[i])
    B.lathe(M('plain', '#6a7a2c', 0.6), T, [(r * 0.16, r * 1.60), (r * 0.10, r * 1.68), (r * 0.05, r * 1.70), (r * 0.05, r * 1.92), (0.0, r * 1.92)], seg=6)
    for e in (-1, 1):
        flame(B, T, (0, r * 1.84, 0), (0.86, 0.10, 0.20), (0.2 * e, 0, -0.9 * e), (0, e, 0), r * 1.65, r * 0.80, LEAFG)


def fruit(B, F):
    """Tangerines heaped on a stem dish with two dragons round its foot."""
    B.lathe(GOLD, F, [(0.0, 0.0), (0.108, 0.0), (0.112, 0.010), (0.100, 0.016)], seg=24)
    B.lathe(M('art', '#ffffff', 0.10), F, [(0.100, 0.016), (0.070, 0.040), (0.056, 0.090), (0.070, 0.130), (0.140, 0.152)], seg=24, hard=60, region=swap(ART['bowl'], 0.05, 0.95))
    B.lathe(YELLOW, F, [(0.140, 0.152), (0.225, 0.176)], seg=30)
    B.lathe(GOLD, F, [(0.225, 0.176), (0.232, 0.182), (0.224, 0.187)], seg=30)
    B.lathe(CHINA, F, [(0.224, 0.187), (0.13, 0.166), (0.0, 0.160)], seg=30, hard=60)
    for i in range(5):
        a = TAU * i / 5 + 0.4
        tangerine(B, F, 0.124 * math.sin(a), 0.166, 0.124 * math.cos(a), 0.074 + 0.004 * (i % 2), a * 2.3, 0.22 * (-1) ** i)
    tangerine(B, F, 0.004, 0.262, 0.0, 0.080, 2.5, 0.10)


def cakes(B, F):
    """What the court ate with its tea: gold pea cakes stamped with a flower, white rolls with a red scroll."""
    p = [tuple(v) for v in rounded([(0.27, 0.19), (-0.27, 0.19), (-0.27, -0.19), (0.27, -0.19)], 0.09, 4)][::-1]
    B.run(YELLOW, F, [(-0.06, 0.0), (-0.040, 0.0), (0.0, 0.034)], p, closed=True)
    B.run(GOLD, F, [(0.0, 0.034), (0.004, 0.040), (-0.006, 0.043)], p, closed=True)
    B.run(CHINA, F, [(-0.006, 0.043), (-0.050, 0.016)], p, closed=True)
    inn = [((abs(x) - 0.048) * (1 if x > 0 else -1), (abs(z) - 0.048) * (1 if z > 0 else -1)) for x, z in p]
    B.poly(CHINA, F, [(x, 0.016, z) for x, z in inn], (0, 1, 0))
    gold, red = M('plain', '#e6b23c', 0.44), M('plain', '#a8281c', 0.5)
    for i, (x, y, z) in enumerate(((-0.145, 0.017, -0.062), (-0.030, 0.017, -0.070), (-0.150, 0.017, 0.056), (-0.036, 0.017, 0.050), (-0.090, 0.077, -0.004))):
        V = F.at(x, y, z, yaw=(0.05, -0.08, -0.04, 0.10, 0.6)[i])
        B.block(gold, V, -0.049, 0.049, 0.0, 0.058, -0.049, 0.049, 0.010, 'x', 'y-')
        for q in range(5):
            a = TAU * q / 5
            disc(B, V.at(0.017 * math.cos(a), 0, 0.017 * math.sin(a)), gold.stain(0.80), 0.0, 0.0125, 0.0588, 6)
        disc(B, V, red, 0.0, 0.0085, 0.0594, 6)
    for i, (x, y, z, t) in enumerate(((0.105, 0.017, -0.075, 0.10), (0.105, 0.017, 0.050, -0.08), (0.108, 0.080, -0.012, 0.35))):
        V = F.at(x, y + 0.036, z, yaw=t)
        for s in (-1, 1):                                                  # a roll with two scrolls
            U = V.at(0, 0, s * 0.031, pitch=math.pi / 2)
            B.lathe(CHINA, V.at(-0.075, 0, s * 0.031, roll=-math.pi / 2), [(0.034, 0.0), (0.036, 0.006), (0.036, 0.144), (0.034, 0.150)], seg=11, hard=50)
            for e in (-1, 1):
                E = V.at(e * 0.0752, 0, s * 0.031, yaw=e * math.pi / 2)
                B.poly(CHINA, E, [(0.034 * math.cos(q), 0.034 * math.sin(q), 0) for q in (TAU * j / 11 for j in range(11))], (0, 0, 1))
                sp = [((0.004 + 0.0036 * q) * math.cos(q * 1.25), (0.004 + 0.0036 * q) * math.sin(q * 1.25)) for q in range(8)]
                for (a, b), (c, d) in zip(sp, sp[1:]):
                    l = math.hypot(c - a, d - b) or 1
                    nx, ny = -(d - b) / l * 0.0036, (c - a) / l * 0.0036
                    B.poly(red, E, [(a - nx, b - ny, 0.0008), (c - nx, d - ny, 0.0008), (c + nx, d + ny, 0.0008), (a + nx, b + ny, 0.0008)], (0, 0, 1))


def ruyi(B, F):
    """A sceptre of green jade, "as you wish": a curved stem, a head like a cloud, gilt mounts and a tassel."""
    path = curve([(-0.33, 0.034, 0.02), (-0.20, 0.060, -0.012), (0.0, 0.070, 0.006), (0.18, 0.066, 0.012), (0.27, 0.092, 0.0)], 14)
    horn(B, JADE, F, [tuple(p) for p in path], (0.030, 0.022, 0.026, 0.021, 0.020), 8, 14)
    for t in (3, 7, 11):
        p = path[t]
        B.lathe(GOLD, F.at(p.x, p.y, p.z, roll=-math.pi / 2), [(0.024, -0.008), (0.030, 0.0), (0.024, 0.008)], seg=10)
    V = F.at(0.30, 0.095, 0.0, yaw=-math.pi / 2, pitch=-math.pi / 2 + 0.30)
    cloud(B, JADE, GOLD, V, 0.0, -0.02, 0.125, -0.016, 0.016)
    B.ball(M('plain', '#b8342a', 0.12), V, 0, 0.028, 0.016, 0.022, 9, 5, 0.7)
    B.tube(SILK, F, curve([(-0.33, 0.034, 0.02), (-0.37, 0.020, 0.05), (-0.36, 0.012, 0.10), (-0.31, 0.012, 0.13)], 7), 0.006, 5)
    B.ball(GOLD, F, -0.30, 0.016, 0.135, 0.016, 7, 4)
    horn(B, SILK, F, [(-0.29, 0.016, 0.14), (-0.22, 0.018, 0.165), (-0.14, 0.014, 0.170)], (0.012, 0.022, 0.026), 7, 4)


def ware():
    """What stands on the four tables: on a lacquer tray the yellow pot and two bowls; a box of cloisonné for the dice; covered
    bowls beside a jade sceptre. Tangerines for luck, or court cakes."""
    B = Build('corner', 9)
    for q in range(4):
        a = q * math.pi / 2
        c = (math.sin(a) + math.cos(a)) * SIDE_D, (math.cos(a) - math.sin(a)) * SIDE_D
        F = X().at(c[0], FLOOR_Y + SIDE_T + 0.0035, c[1], yaw=a)
        S = F.at(AT['side'][0], 0, AT['side'][1], yaw=0.25)
        (cakes if q % 2 else fruit)(B, S)
        V = F.at(AT['service'][0], 0, AT['service'][1])
        if q == 2:
            V = F.at(AT['dice'][0] - 0.02, 0, AT['dice'][1])
            r = 0.430
            B.lathe(GOLD, V, [(r * 0.96, 0.0), (r * 1.005, 0.004), (r * 1.010, 0.014), (r, 0.020)], seg=44)
            for i in range(4):
                B.lathe(M('art', '#ffffff', 0.14), V, [(r, 0.020), (r + 0.004, 0.085), (r, 0.150)], seg=11, hard=60, arc=(TAU * i / 4, TAU * (i + 1) / 4), region=swap(ART['cloi'], 0.10, 0.80))
            B.lathe(GOLD, V, [(r, 0.150), (r + 0.006, 0.158), (r - 0.006, 0.168), (r - 0.034, 0.166), (r - 0.040, 0.156)], seg=44, hard=50)
            B.lathe(RED, V, [(r - 0.040, 0.156), (r - 0.040, 0.014)], seg=44)
            disc(B, V, BLUE, 0.0, r - 0.040, 0.0150, 44)
            continue
        r = 0.46 if q == 1 else 0.30
        B.lathe(RED, V, [(r * 0.90, 0.0), (r * 0.95, 0.004), (r, 0.028)], seg=40)
        B.lathe(GOLD, V, [(r, 0.028)] + round_(r - 0.004, 0.036, 0.009, -60, 180, 5) + [(r - 0.014, 0.030)], seg=40)
        B.lathe(RED, V, [(r - 0.014, 0.030), (r - 0.030, 0.016), (0.0, 0.016)], seg=40)
        B.lathe(GOLD, V, [(r * 0.86, 0.0166), (r * 0.845, 0.0166)], seg=40)
        if q == 1:
            teapot(B, F.at(POT_AT[0], 0.016, POT_AT[1], yaw=POT_TURN))
            for dz in (-0.165, 0.165):
                bowl(B, V, -0.27, 0.016, dz)
        else:
            for i in range(2):
                bowl(B, V, -0.115 + 0.23 * i, 0.016, 0.07 - 0.14 * i, True)
            ruyi(B, F.at(0.14, 0, -0.74, yaw=0.12 if q else -0.10))
    return B


# ------------------------------------------------------------ over the table

def lamp():
    """A palace lantern in two tiers: six panes of silk with a flower of the year on each, dragons under the eaves with a tassel
    in every mouth. The hall is high and it hangs high, so that the throne shows under it."""
    B = Build('corner', 5)
    F = X()
    rnd = random.Random(31)
    # Little of the hall's light comes up here: its lacquer and leaf are brighter than those on the floor, its posts lit from within.
    WOOD, DARK, GILT, POST = M('plain', '#c02a18', 0.22), M('plain', '#7a1c10', 0.25), M('plain', '#f4c262', 0.34), M('glow', '#8e2414', emit=0.42)
    Y, R, H = 1.56, 0.86, 1.06                                              # the middle of the silk, how far out it lies, its height
    n6 = lambda r: corners(6, 0, r)
    half = R * math.tan(math.pi / 6)
    glow = lambda c, e: M('glow', c, emit=round(e, 3))
    ink, leaf_ = '#5a3a1c', '#4f8a3c'

    for i in range(6):
        V = F.at(yaw=TAU * i / 6).at(0, Y, R)
        w, h = half - 0.030, H / 2
        nx, ny = 6, 8
        back = V.m.inverted()
        for x in range(nx):                                                # the silk, lightest where the candles stand
            for y in range(ny):
                f = lambda a, b: (-w + 2 * w * a / nx, -h + 2 * h * b / ny)
                p, q = f(x, y), f(x + 1, y + 1)
                n0 = len(B.tint)
                B.poly(M('glow', '#ffffff', emit=1.42), V, [(p[0], p[1], 0), (q[0], p[1], 0), (q[0], q[1], 0), (p[0], q[1], 0)], (0, 0, 1))
                for g in range(n0, len(B.tint)):
                    v_ = back @ Vector(B.pos[g])
                    e = math.exp(-((v_.x / w) ** 2 * 0.60 + (v_.y / h + 0.15) ** 2 * 0.80))
                    B.tint[g] = tuple(u + (t - u) * e for u, t in zip((0.70, 0.46, 0.21), (1.0, 0.90, 0.66)))
        z = [0.004]

        def shape(pts, c, e=0.9):
            z[0] += 0.00012
            pts = [(max(-w, min(w, x)), max(-h, min(h, y))) for x, y in pts]
            B.poly(glow(c, e), V, [(x, y, z[0]) for x, y in pts], (0, 0, 1))

        def stroke(pts, w0, w1, c, e=0.8, n=8):
            pts = [(p.x, p.y) for p in curve([(x, y, 0) for x, y in pts], n)]
            m = len(pts) - 1
            for j in range(m):
                (a, b), (c_, d) = pts[j], pts[j + 1]
                l = math.hypot(c_ - a, d - b) or 1
                ux, uy = -(d - b) / l, (c_ - a) / l
                u, v = (w0 + (w1 - w0) * j / m) / 2, (w0 + (w1 - w0) * (j + 1) / m) / 2
                shape([(a - ux * u, b - uy * u), (c_ - ux * v, d - uy * v), (c_ + ux * v, d + uy * v), (a + ux * u, b + uy * u)], c, e)

        def petal(x, y, a, L, wd, c, e=0.95, sharp=0.35):
            d, s = (math.cos(a), math.sin(a)), (-math.sin(a), math.cos(a))
            row = ((0, 0.12), (0.25, 0.42), (0.55, 0.5), (0.82, 0.36), (1.0, 0.5 * sharp * 0.3))
            pts = [(x + d[0] * L * t + s[0] * wd * k, y + d[1] * L * t + s[1] * wd * k) for t, k in row]
            shape(pts + [(x + d[0] * L * t - s[0] * wd * k, y + d[1] * L * t - s[1] * wd * k) for t, k in row[::-1]], c, e)

        def round__(x, y, r, c, e=1.0, k=1.0, n=9):
            shape([(x + r * math.cos(TAU * j / n), y + r * k * math.sin(TAU * j / n)) for j in range(n)], c, e)

        def plum_(x, y, r, c):
            for j in range(5):
                a = TAU * j / 5 + x * 9
                round__(x + 0.55 * r * math.cos(a), y + 0.55 * r * math.sin(a), 0.48 * r, c, 0.95 - 0.12 * (j % 2), n=8)
            round__(x, y, 0.22 * r, '#ffd24a', 1.4, n=6)

        if i == 0:                                                         # winter: plum blossom, and the moon
            round__(0.17, 0.26, 0.135, '#fff6dc', 1.62, n=18)
            stroke([(-w, -0.42), (-0.24, -0.20), (-0.06, -0.10), (0.06, 0.10), (0.02, 0.30), (0.10, 0.44)], 0.062, 0.014, ink, 0.55, 12)
            for a, b in (((-0.16, -0.15), (-0.26, 0.24)), ((0.0, -0.02), (0.32, 0.02)), ((0.05, 0.16), (-0.12, 0.40)), ((-0.24, -0.20), (0.10, -0.36))):
                stroke([a, ((a[0] + b[0]) / 2 + 0.03, (a[1] + b[1]) / 2 - 0.02), b], 0.022, 0.008, ink, 0.55, 4)
                for t in (0.45, 0.72, 1.0):
                    plum_(a[0] + (b[0] - a[0]) * t + rnd.uniform(-0.02, 0.02), a[1] + (b[1] - a[1]) * t + rnd.uniform(-0.02, 0.02), rnd.uniform(0.045, 0.070), ('#d8203c', '#f0607e')[rnd.random() < 0.4])
        elif i == 1:                                                       # spring: an orchid by a rock
            shape([(-0.40, -h), (-0.36, -0.36), (-0.24, -0.28), (-0.12, -0.34), (-0.04, -0.44), (0.0, -h)], '#7a8a80', 0.55)
            for a, L, b in ((-0.75, 0.62, 0.5), (-0.45, 0.80, 0.42), (-0.15, 0.86, 0.3), (0.12, 0.82, -0.3), (0.42, 0.76, -0.42), (0.78, 0.60, -0.5)):
                x0, y0 = 0.02 + a * 0.06, -0.42
                stroke([(x0, y0), (x0 + a * L * 0.30, y0 + L * 0.52), (x0 + a * L * 0.72, y0 + L * (0.80 - abs(a) * 0.2)), (x0 + a * L * 1.05, y0 + L * (0.86 - abs(a) * 0.55))], 0.030, 0.004, leaf_, 0.62, 8)
            for x, y in ((-0.13, 0.16), (0.10, 0.30), (0.20, 0.02), (-0.24, -0.04)):
                stroke([(0.02, -0.40), (x * 0.6, y - 0.22), (x, y)], 0.010, 0.006, '#7a8a3a', 0.7, 5)
                for a in (0.3, 1.57, 2.84, 3.9, 5.5):
                    petal(x, y, a, 0.090, 0.036, '#a45cc0' if a < 3 else '#c890d8', 0.95)
                petal(x, y, -1.57, 0.055, 0.044, '#fff0d8', 1.3)
        elif i == 2:                                                       # summer: bamboo, two birds
            for x, wd, t in ((-0.20, 0.050, 0.03), (0.06, 0.040, -0.02), (0.24, 0.032, 0.02)):
                y = -h
                while y < h - 0.02:
                    y1 = min(h, y + 0.205)
                    stroke([(x + t * (y + h), y + 0.008), (x + t * (y1 + h), y1 - 0.008)], wd, wd, '#5f9a48', 0.72, 1)
                    y = y1
            for j in range(15):
                x, y = rnd.uniform(-0.30, 0.30), rnd.uniform(-0.30, 0.44)
                for a in (-1.2, -1.75, -2.25)[: 2 + j % 2]:
                    petal(x, y, a + rnd.uniform(-0.15, 0.15), rnd.uniform(0.13, 0.20), 0.036, ('#3f7a34', '#6fae50')[j % 2], 0.62, 0.05)
            for x, y, s in ((-0.02, 0.20, 1), (0.16, 0.31, -1)):
                petal(x, y, 0.4 if s > 0 else 2.74, 0.10, 0.060, '#3a6ea8', 0.8)
                petal(x - 0.02 * s, y + 0.01, 2.6 if s > 0 else 0.5, 0.12, 0.044, '#24487e', 0.7)
                round__(x + 0.085 * s, y + 0.052, 0.026, '#3a6ea8', 0.8)
        elif i == 3:                                                       # autumn: chrysanthemums
            for x, y, r, c in ((-0.10, 0.14, 0.170, ('#f0a81c', '#ffd050')), (0.17, -0.08, 0.140, ('#d84a28', '#f48a4a')), (0.16, 0.33, 0.105, ('#f6ead0', '#fffaf0'))):
                stroke([(x, y), (x * 0.5, y - 0.26), (-0.02, -h)], 0.018, 0.022, '#5a7a30', 0.6, 5)
                for ring_, k in ((1.0, 17), (0.72, 13), (0.44, 9)):
                    for j in range(k):
                        petal(x, y, TAU * (j + ring_) / k, r * ring_, r * 0.20, c[0] if ring_ > 0.8 or j % 2 else c[1], 0.92 + 0.2 * (1 - ring_), 0.6)
                round__(x, y, r * 0.12, '#b8641a', 0.9, n=6)
            for x, y, a in ((-0.20, -0.20, 2.6), (0.04, -0.26, 0.5), (-0.10, -0.36, 3.4), (0.14, -0.40, 0.2), (-0.26, -0.06, 2.2)):
                for d in (-0.6, 0, 0.6):
                    petal(x, y, a + d, 0.14, 0.062, leaf_, 0.60, 0.5)
        elif i == 4:                                                       # a lotus over its leaves
            for x, y, r in ((-0.16, -0.32, 0.21), (0.21, -0.40, 0.19), (0.24, 0.02, 0.13)):
                round__(x, y, r, '#3f8a5a', 0.58, 0.42, 18)
                for j in range(9):
                    a = TAU * j / 9
                    stroke([(x, y), (x + r * 0.9 * math.cos(a), y + r * 0.38 * math.sin(a))], 0.007, 0.004, '#8ac890', 0.7, 1)
            stroke([(-0.06, 0.06), (-0.03, -0.20), (-0.08, -h)], 0.020, 0.022, '#5a8a40', 0.6, 5)
            for a, L, c in ((0.15, 0.20, '#e8809a'), (2.99, 0.20, '#e8809a'), (0.55, 0.24, '#f0a0b2'), (2.59, 0.24, '#f0a0b2'), (0.98, 0.26, '#f8c0c8'), (2.16, 0.26, '#f8c0c8'), (1.57, 0.27, '#fff0ec')):
                petal(-0.06, 0.05, a, L, 0.115, c, 1.0, 0.2)
            stroke([(0.20, 0.36), (0.16, 0.10), (0.10, -h)], 0.014, 0.018, '#5a8a40', 0.6, 5)
            petal(0.20, 0.32, 1.45, 0.15, 0.085, '#e8708e', 0.95, 0.1)
            stroke([(-0.30, 0.30), (-0.22, 0.38), (-0.14, 0.33)], 0.016, 0.004, '#c02a1c', 0.9, 4)
        else:                                                              # a peony, and a butterfly
            for a, L in ((0.3, 0.26), (1.0, 0.22), (2.3, 0.26), (3.4, 0.28), (4.3, 0.26), (5.3, 0.28)):
                for d in (-0.35, 0, 0.35):
                    petal(-0.02 + 0.10 * math.cos(a), -0.10 + 0.10 * math.sin(a), a + d, L, 0.085, leaf_ if d else '#6fae50', 0.60, 0.3)
            stroke([(-0.02, -0.16), (0.03, -0.36), (-0.02, -h)], 0.026, 0.030, '#7a5a2c', 0.55, 4)
            for ring_, k, c in ((0.215, 11, '#c82848'), (0.170, 9, '#e04a68'), (0.120, 7, '#f07c92'), (0.070, 5, '#ffb0ba')):
                for j in range(k):
                    a = TAU * (j + ring_ * 5) / k
                    round__(-0.02 + ring_ * 0.62 * math.cos(a), -0.08 + ring_ * 0.62 * math.sin(a), ring_ * 0.46, c, 0.95 - 0.10 * (j % 2), n=9)
            round__(-0.02, -0.08, 0.026, '#ffd24a', 1.4)
            for s in (-1, 1):
                petal(0.17, 0.33, 0.9 if s > 0 else 2.2, 0.13, 0.090, '#f0a81c', 1.0, 0.8)
                petal(0.17, 0.33, -0.5 if s > 0 else 3.64, 0.09, 0.066, '#d8601c', 0.95, 0.8)
            stroke([(0.17, 0.29), (0.17, 0.38)], 0.012, 0.010, ink, 0.6, 1)

    # posts, sills and eaves
    for x, z, a in n6(R + 0.012):
        B.lathe(POST, F, [(0.052, Y - H / 2 - 0.05), (0.052, Y + H / 2 + 0.05)], x, 0, z, 6)
        for h in (Y - H / 2 + 0.06, Y, Y + H / 2 - 0.06):
            B.lathe(GILT, F, [(0.054, h - 0.018), (0.064, h), (0.054, h + 0.018)], x, 0, z, 6)
    lo, hi = Y - H / 2, Y + H / 2
    prism(B, WOOD, F, [(R - 0.06, lo - 0.120), (R + 0.075, lo - 0.120), (R + 0.075, lo + 0.030), (R - 0.01, lo + 0.034)])
    prism(B, GILT, F, [(R + 0.075, lo - 0.066), (R + 0.088, lo - 0.045), (R + 0.075, lo - 0.024)])
    prism(B, WOOD, F, [(R - 0.01, hi - 0.034), (R + 0.075, hi - 0.030), (R + 0.075, hi + 0.075), (R + 0.26, hi + 0.180), (R + 0.26, hi + 0.240)])
    prism(B, GILT, F, [(R + 0.075, hi + 0.012), (R + 0.088, hi + 0.032), (R + 0.075, hi + 0.052)])
    prism(B, GILT, F, [(R + 0.26, hi + 0.184), (R + 0.276, hi + 0.210), (R + 0.26, hi + 0.236)])
    prism(B, DARK, F, [(R + 0.26, hi + 0.240), (R - 0.06, hi + 0.360), (R - 0.26, hi + 0.400)])
    # the upper tier: lit silk with the sign for long life, a roof, a knob
    r2, y2 = R - 0.32, hi + 0.40
    for i in range(6):
        V = F.at(yaw=TAU * i / 6).at(0, y2 + 0.19, r2)
        w = r2 * math.tan(math.pi / 6)
        B.quad(M('glow', '#ffcf86', emit=1.02), V, (-w, -0.15, 0), (w, -0.15, 0), (w, 0.15, 0), (-w, 0.15, 0), None, (0, 0, 1))
        for x0, x1, y0, y1 in ((-0.115, 0.115, 0.090, 0.106), (-0.115, 0.115, -0.106, -0.090), (-0.115, -0.099, -0.09, 0.09), (0.099, 0.115, -0.09, 0.09), (-0.070, 0.070, 0.044, 0.058), (-0.070, 0.070, -0.058, -0.044),
                               (-0.007, 0.007, -0.09, 0.09), (-0.070, 0.070, -0.007, 0.007), (-0.070, -0.056, -0.058, -0.007), (0.056, 0.070, 0.007, 0.058)):
            B.quad(M('glow', '#b8281a', emit=0.72), V, (x0, y0, 0.004), (x1, y0, 0.004), (x1, y1, 0.004), (x0, y1, 0.004), None, (0, 0, 1))
    for x, z, a in n6(r2 + 0.008):
        B.lathe(POST, F, [(0.030, y2), (0.030, y2 + 0.38)], x, 0, z, 5)
    prism(B, WOOD, F, [(r2 - 0.02, y2 - 0.02), (r2 + 0.045, y2 - 0.02), (r2 + 0.045, y2 + 0.040), (r2 - 0.01, y2 + 0.044)])
    prism(B, WOOD, F, [(r2 - 0.01, y2 + 0.336), (r2 + 0.045, y2 + 0.340), (r2 + 0.15, y2 + 0.400), (r2 + 0.15, y2 + 0.430)])
    prism(B, GILT, F, [(r2 + 0.15, y2 + 0.396), (r2 + 0.164, y2 + 0.416), (r2 + 0.15, y2 + 0.436)])
    prism(B, DARK, F, [(r2 + 0.15, y2 + 0.434), (r2 - 0.12, y2 + 0.540), (0.16, y2 + 0.660)])
    B.lathe(GILT, F, [(0.17, y2 + 0.650), (0.20, y2 + 0.690), (0.10, y2 + 0.740), (0.14, y2 + 0.800), (0.06, y2 + 0.880), (0.030, y2 + 0.900)], seg=12, hard=60)
    B.lathe(GOLD, F, [(0.030, y2 + 0.880), (0.030, 3.72)], seg=6)
    # six dragons look out from under the eaves, a tassel in every mouth; smaller scrolls over the upper roof
    for x, z, a in n6(R + 0.24):
        d = Vector((math.sin(a), 0, math.cos(a)))
        p = Vector((x, hi + 0.225, z))
        horn(B, GILT, F, [tuple(p - d * 0.20 + Vector((0, 0.05, 0))), tuple(p + Vector((0, 0.055, 0))), tuple(p + d * 0.10 + Vector((0, 0.10, 0)))], [0.050, 0.058, 0.052], 7, 4)
        head(B, frame_at(F, p + d * 0.20 + Vector((0, 0.115, 0)), d + Vector((0, 0.05, 0)), (0, 1, 0), 0.265), GILT, fine=False)
        q = p + d * 0.325
        B.lathe(GOLD, F, [(0.007, -0.20), (0.007, 0.055)], q.x, q.y, q.z, 4)
        B.ball(M('plain', '#2f7a5a', 0.12), F, q.x, q.y - 0.165, q.z, 0.036, 8, 5)
        tassel6(B, F, q.x, q.y - 0.19, q.z, 1.18, SILK)
    for x, z, a in n6(r2 + 0.14):
        d = Vector((math.sin(a), 0, math.cos(a)))
        p = Vector((x, y2 + 0.42, z))
        horn(B, GILT, F, [tuple(p - d * 0.05), tuple(p + d * 0.12 + Vector((0, 0.02, 0))), tuple(p + d * 0.18 + Vector((0, 0.13, 0))), tuple(p + d * 0.11 + Vector((0, 0.19, 0)))], [0.028, 0.026, 0.020, 0.010], 5, 6)
    # below: a gilt drum, the light that falls on the table, a great tassel under a jade ring
    prism(B, DARK, F, [(0.40, lo - 0.262), (0.47, lo - 0.235), (R - 0.18, lo - 0.150), (R - 0.06, lo - 0.120)])
    prism(B, GILT, F, [(0.385, lo - 0.272), (0.420, lo - 0.278), (0.470, lo - 0.246), (0.48, lo - 0.230)])
    prism(B, GILT, F, [(R - 0.18, lo - 0.158), (R - 0.10, lo - 0.150), (R - 0.05, lo - 0.118)])
    for x, z, a in n6(R - 0.02):
        tassel6(B, F, x, lo - 0.110, z, 0.80, SILK)
    B.lathe(M('glow', '#ffe2b0', emit=1.7), F, [(0.0, lo - 0.266), (0.42, lo - 0.266)], seg=18)
    y = lo - 0.275
    B.lathe(GOLD, F, [(0.0, y - 0.070), (0.070, y - 0.050), (0.095, y - 0.005), (0.060, y + 0.030)], seg=16)
    B.tube(JADE, F, [(0.080 * math.cos(t), y - 0.150 + 0.080 * math.sin(t), 0) for t in (TAU * i / 16 for i in range(16))], 0.023, 7, closed=True)
    B.ball(GOLD, F, 0, y - 0.266, 0, 0.042, 10, 6)
    B.lathe(GOLD, F, [(0.058, y - 0.352), (0.072, y - 0.338), (0.030, y - 0.296)], seg=14)
    B.lathe(SILK, F, [(0.0, y - 0.700), (0.098, y - 0.700), (0.092, y - 0.54), (0.060, y - 0.350)], seg=18, hard=50)
    return B


SET = dict(chair=chair, side=side, ware=ware, lamp=lamp)
# What the game must know of each: joinery throws shadows, and where the tea pours from (furniture.ts).
SAYS = dict(chair=dict(solid=True), lamp=dict(high=1.45), ware=dict(spout=[round(v, 3) for v in (POT_AT[0] + POT_TIP[0] * math.cos(POT_TURN), FLOOR_Y + SIDE_T + 0.0195 + POT_TIP[1], POT_AT[1] - POT_TIP[0] * math.sin(POT_TURN))]))
