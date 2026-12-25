"""The Tokyo room's own furniture (see lit_set.py): a chair of black lacquer on runners, its back a gate with a lattice of
hemp leaves in cypress; a round table with a sea in gold on it; green tea from an iron kettle, sweets, a square cup of
cypress for the dice; and a six-sided lantern of paper and lattice under a small roof.
"""
import math

import numpy as np
from mathutils import Vector

import tokyo_art
from lit_kit import FLOOR_Y, M, X, Build
from lit_parts import tassel
from lit_rooms import round_
from lit_set import AT, SIDE_D, SIDE_T, beam, corners, curve, disc, horn, printed, quilt
from lit_tokyo import hemp, lattice

ART = tokyo_art.layout()[2]
LACQUER = M('plain', '#100c0f', 0.12)
SEAL = M('plain', '#a3201a', 0.15)               # red lacquer
LEAF = M('plain', '#d8ab50', 0.28, 1.0)          # gilding
CYPRESS = M('timber', '#ecd5ac', 0.9)
WORN = M('timber', '#b28a5a', 0.8)
SILK = M('cloth', '#d2382c', fine=1.6)
INDIGO = M('cloth', '#3a4c8c', fine=1.6)
CORD = M('plain', '#c8342a', 0.8)
IRON = M('plain', '#232124', 0.5, 0.4)
BRONZE = M('plain', '#7a5630', 0.4, 1.0)
CANE = M('plain', '#b88a4c', 0.7)
CHINA = M('plain', '#f3f0e6', 0.12)
BLUE = M('plain', '#27407e', 0.12)
TEA = M('plain', '#8a9a2c', 0.08)


def bloom(B, V, x, y, z, r=0.04, m=LEAF):
    """A gilt cover over a joint, six petals round a boss, facing +z."""
    T = V.at(x, y, z, pitch=math.pi / 2)
    B.lathe(m, T, [(r * 0.80, 0.0), (r * 0.78, r * 0.14), (r * 0.42, r * 0.20), (r * 0.36, r * 0.42), (0.0, r * 0.52)], seg=10, hard=60)
    for i in range(6):
        a = math.tau * i / 6
        B.ball(m, V, x + r * 0.74 * math.cos(a), y + r * 0.74 * math.sin(a), z + r * 0.06, r * 0.34, 6, 3, 1.0)


def cusped(L, y, deep):
    """The lower edge of an apron `L` long: brackets at its ends, a shallow arch between them that dips to a point."""
    half = [(0.0, -1.0), (0.03, -0.86), (0.065, -0.52), (0.095, -0.36), (0.125, -0.42), (0.150, -0.46), (0.175, -0.36), (0.215, -0.22), (0.28, -0.15), (0.37, -0.13), (0.44, -0.18), (0.48, -0.26), (0.5, -0.34)]
    pts = half + [(1 - u, v) for u, v in half[:-1]][::-1]
    return [(L * u, y + deep * v) for u, v in pts]


def chair():
    B = Build('corner', 31)
    F = X()
    W = 0.572
    line = curve([(0, y, z) for y, z in ((0.07, 0.500), (0.50, 0.455), (0.98, 0.470), (1.35, 0.515), (1.80, 0.595), (2.20, 0.690))], 11)
    ys, zs = [p.y for p in line], [p.z for p in line]
    back = lambda y: float(np.interp(y, ys, zs))
    for sx in (-1, 1):
        # it stands on two runners, as a chair must on straw, their ends turned up and shod in gold
        x = sx * 0.585
        run = curve([(x, 0.118, -0.76), (x, 0.060, -0.60), (x, 0.046, -0.30), (x, 0.046, 0.30), (x, 0.060, 0.66), (x, 0.118, 0.82)], 13)
        beam(B, LACQUER, F, run, 0.100, 0.088)
        for q in (run[:2], run[-2:]):
            beam(B, LEAF, F, q, 0.110, 0.098, 0.02)
        beam(B, LACQUER, F, curve([(x, 0.07, -0.470), (sx * 0.576, 0.36, -0.452), (sx * 0.588, 0.68, -0.482), (sx * 0.602, 0.94, -0.512)], 7), 0.090, 0.090)
        beam(B, LACQUER, F, [(sx * float(np.interp(p.y, (0, 0.9, 2.2), (0.585, W, W))), p.y, p.z) for p in line], 0.090, 0.100, size=lambda t: 1.0 - 0.12 * t)
        # a rail low down on each side, and the end of the one that crosses, wedged and capped
        beam(B, LACQUER, F, [(sx * 0.580, 0.335, z) for z in (-0.41, -0.2, 0.2, 0.42)], 0.044, 0.072, 0.012)
        B.block(LEAF, F, *sorted((sx * 0.602, sx * 0.640)), 0.306, 0.364, -0.032, 0.032, 0.010, 'x', 'x-' if sx > 0 else 'x+')
    beam(B, LACQUER, F, [(x, 0.335, 0.0) for x in (-0.602, -0.3, 0.3, 0.602)], 0.052, 0.062, 0.012, (0, 0, 1))

    # The seat: a moulded frame with a line of gold in it, and aprons whose lower edge is cut in cusps.
    plan = [(0.572, 0.505), (-0.572, 0.505), (-0.640, -0.560), (0.640, -0.560)]
    path = [tuple(p) for p in corners(plan, 0.045, 3)][::-1]
    B.run(LACQUER, F, [(-0.07, 0.866), (-0.012, 0.866)] + round_(-0.012, 0.878, 0.012, -90, 0, 3) + [(0.0, 0.916)], path, closed=True)
    B.run(LEAF, F, [(0.0, 0.916)] + round_(0.0, 0.925, 0.009, -90, 90, 4) + [(0.0, 0.934)], path, closed=True)
    B.run(LACQUER, F, [(0.0, 0.934), (0.0, 0.980)] + round_(-0.018, 0.980, 0.018, 0, 90, 3) + [(-0.11, 0.998)], path, closed=True)
    for a, b, g in (((0.525, 0.492), (-0.525, 0.492), 0), ((-0.590, 0.400), (-0.622, -0.460), 1), ((-0.545, -0.548), (0.545, -0.548), 0), ((0.622, -0.460), (0.590, 0.400), 1)):
        a, b = Vector(a), Vector(b)
        L, t = (b - a).length, (b - a).normalized()
        n = Vector((t.y, -t.x))
        n = n if n.dot((a + b) / 2) > 0 else -n
        edge = cusped(L, 0.868, 0.185 if g else 0.200)
        at = lambda d, o: a + t * d + n * o
        for o, s in ((-0.012, 1), (-0.040, -1)):
            for (d0, e0), (d1, e1) in zip(edge, edge[1:]):
                p, q = at(d0, o), at(d1, o)
                B.poly(LACQUER, F, [(p.x, e0, p.y), (q.x, e1, q.y), (q.x, 0.870, q.y), (p.x, 0.870, p.y)], (n.x * s, 0, n.y * s))
        for (d0, e0), (d1, e1) in zip(edge, edge[1:]):
            p, q, u, v = at(d0, -0.012), at(d1, -0.012), at(d1, -0.040), at(d0, -0.040)
            B.poly(LACQUER, F, [(p.x, e0, p.y), (q.x, e1, q.y), (u.x, e1, u.y), (v.x, e0, v.y)], (0, -1, 0))
        B.tube(LEAF, F, [(at(d, -0.010).x, e + 0.012, at(d, -0.010).y) for d, e in edge], 0.0062, 4)
    seat = corners([(-0.535, 0.440), (0.535, 0.440), (0.606, -0.545), (-0.606, -0.545)], 0.09, 4)
    dome = [(0.0, 0.225), (0.3, 0.22), (0.55, 0.208), (0.75, 0.186), (0.88, 0.158), (0.95, 0.130), (0.985, 0.100), (1.0, 0.072), (0.995, 0.03), (0.985, 0.0)]
    printed(B, F, seat, dome, 0.998, ART['hemp'])
    B.tube(CORD, F, [(p.x, 1.070, p.y) for p in seat], 0.0135, 5, closed=True)
    # tied to the posts with silk
    for sx in (-1, 1):
        B.tube(CORD, F, [(sx * W + 0.066 * math.cos(q), 1.075, back(1.075) + 0.070 * math.sin(q)) for q in (math.tau * i / 12 for i in range(12))], 0.013, 5, closed=True)
        tassel(B, CORD, F, sx * (W + 0.012), 1.055, back(1.05) + 0.084, 0.62)

    # The back: cypress in a net of hemp leaves over red silk, framed in lacquer; the cushion leans on its other side.
    y0, y1 = 1.27, 1.985
    lean = math.atan2(back(y1) - back(y0), y1 - y0)
    T = F.at(0, (y0 + y1) / 2, (back(y0) + back(y1)) / 2, pitch=lean)
    h, w, bar = (y1 - y0) / 2 / math.cos(lean), W - 0.040, 0.058
    for V, front in ((T, False), (T.at(yaw=math.pi), True)):
        B.frame(LACQUER, V, -w, w, -h, h, [(0.0, 0.0), (0.0, 0.036), (bar - 0.010, 0.036), (bar, 0.028), (bar, 0.008)])
        B.quad(SILK if not front else LACQUER, V, (-w + bar, -h + bar, 0.008), (w - bar, -h + bar, 0.008), (w - bar, h - bar, 0.008), (-w + bar, h - bar, 0.008), 'x', (0, 0, 1))
        if front:
            continue
        lattice(B, CYPRESS, V, hemp(-w + bar, w - bar, -h + bar, h - bar, 0.30), 0.009, 0.0165, 0.020)
        B.frame(LEAF, V, -w + bar - 0.004, w - bar + 0.004, -h + bar - 0.004, h - bar + 0.004, [(0.0, 0.030), (0.0, 0.034), (0.010, 0.034), (0.010, 0.008)])
        # in the middle a disc of lacquer with the crest of the house
        U = V.at(0, 0, 0, pitch=math.pi / 2)
        B.lathe(LEAF, U, [(0.190, 0.008), (0.190, 0.040), (0.182, 0.046), (0.172, 0.044)], seg=36, hard=60)
        B.lathe(LACQUER, U, [(0.172, 0.042), (0.0, 0.042)], seg=36)
        u0, v0, u1, v1 = ART['crest0']
        B.poly(M('paint', '#ffffff', 0.3), V, [(-0.160, -0.160, 0.0435), (0.160, -0.160, 0.0435), (0.160, 0.160, 0.0435), (-0.160, 0.160, 0.0435)], (0, 0, 1), [(u0, v0), (u1, v0), (u1, v1), (u0, v1)])
    for x in (-0.24, 0.24):
        beam(B, LACQUER, F, [(x, y, back(y)) for y in (0.99, 1.13, 1.28)], 0.042, 0.040, 0.008)
    # Over it the gate: a red tie, and a black beam that sweeps up at its ends.
    lean = (0, 0.20, 1)
    beam(B, SEAL, F, [(x, 2.052, back(2.052)) for x in (-0.700, -0.35, 0.0, 0.35, 0.700)], 0.066, 0.078, 0.014, lean)
    top = curve([(x, y, back(2.2) + 0.004) for x, y in ((-0.880, 2.360), (-0.620, 2.262), (-0.30, 2.218), (0.0, 2.210), (0.30, 2.218), (0.620, 2.262), (0.880, 2.360))], 18)
    swell = lambda t: 1.0 + 0.16 * abs(2 * t - 1) ** 3
    beam(B, LACQUER, F, top, 0.124, 0.112, 0.022, lean, swell)
    for q, k in ((top[:2], 1.22), (top[-2:], 1.22)):
        beam(B, LEAF, F, q, 0.124, 0.112, 0.024, lean, lambda t, k=k: k)
    for sx in (-1, 1):
        beam(B, LEAF, F, [(sx * x, 2.052, back(2.052)) for x in (0.668, 0.706)], 0.074, 0.086, 0.014, lean)
        for V, s in ((F.at(0, 0, 0, yaw=0.0), 1), (F.at(0, 0, 0, yaw=math.pi), -1)):
            for y, r in ((2.052, 0.036), (1.985, 0.0), (1.27, 0.030)):
                if r:
                    bloom(B, V.at(s * sx * W, y, s * back(y), pitch=0.20 * s), 0, 0, 0.050 if y < 2 else 0.052, r)
    U = F.at(0, 1.64, back(1.64) - 0.060, pitch=-0.150, yaw=math.pi)
    quilt(B, U, 0.94, 0.66, ART['seas'], 0.085, INDIGO, CORD)
    return B


def side():
    B = Build('corner', 33)
    F = X()
    T, seg = SIDE_T, 48
    B.lathe(LACQUER, F, [(0.90, T - 0.075), (1.10, T - 0.072), (1.155, T - 0.056), (1.172, T - 0.030), (1.172, T - 0.004), (1.160, T + 0.018), (1.138, T + 0.024), (1.118, T + 0.016), (1.108, T), (0.0, T)], seg=seg, hard=50)
    B.lathe(LEAF, F, [(1.171, T - 0.036), (1.179, T - 0.028), (1.171, T - 0.020)], seg=seg)
    # A sea in gold on it, and cranes.
    u0, v0, u1, v1 = ART['lacquer']
    c = B.chart(1.0)
    rings = (0.0, 0.55, 1.098)
    for r0, r1 in zip(rings, rings[1:]):
        for i in range(seg):
            a, b = math.tau * i / seg, math.tau * (i + 1) / seg
            P = [(r1 * math.cos(a), T + 0.0016, r1 * math.sin(a)), (r1 * math.cos(b), T + 0.0016, r1 * math.sin(b))] + ([(r0 * math.cos(b), T + 0.0016, r0 * math.sin(b)), (r0 * math.cos(a), T + 0.0016, r0 * math.sin(a))] if r0 else [(0, T + 0.0016, 0)])
            uv = [(u0 + (u1 - u0) * (0.5 + 0.5 * p[0] / 1.105), v0 + (v1 - v0) * (0.5 - 0.5 * p[2] / 1.105)) for p in P]
            B.poly(M('paint', '#ffffff', 0.2), F, P, (0, 1, 0), uv, c, [(p[0], p[2]) for p in P])
    # The drum under it, red between two lines of gold, and a moulding that the legs grow out of.
    B.lathe(SEAL, F, [(0.880, T - 0.190), (0.880, T - 0.074)], seg=seg)
    for y in (T - 0.176, T - 0.088):
        B.lathe(LEAF, F, [(0.880, y - 0.006), (0.887, y), (0.880, y + 0.006)], seg=seg)
    for i in range(15):
        a = math.tau * (i + 0.5) / 15
        bloom(B, F.at(0.882 * math.cos(a), T - 0.132, 0.882 * math.sin(a), yaw=math.pi / 2 - a), 0, 0, 0, 0.030)
    B.lathe(LACQUER, F, [(0.92, T - 0.262), (0.955, T - 0.256), (0.970, T - 0.236), (0.955, T - 0.214), (0.900, T - 0.200), (0.880, T - 0.188)], seg=seg)
    # Five cat's legs, and between them an apron cut in cusps.
    n, m = 5, 9
    R = 0.930
    edge = cusped(1.0, 0.0, 0.225)
    lo = lambda t: float(np.interp(t, [u for u, _ in edge], [v for _, v in edge]))
    us = sorted({round(u, 4) for u, _ in edge} | {round(j / m, 4) for j in range(m + 1)})
    for i in range(n):
        a0 = math.tau * i / n + math.pi / 10
        U = F.at(0, 0, 0, yaw=-a0)
        leg = curve([(0.930, T - 0.235, 0), (0.985, T - 0.330, 0), (0.965, T - 0.470, 0), (0.865, 0.400, 0), (0.840, 0.230, 0), (0.905, 0.100, 0), (0.968, 0.062, 0)], 14)
        beam(B, LACQUER, U, leg, 0.150, 0.092, 0.030, (0, 0, 1), lambda t: 1.0 - 0.56 * math.sin(min(1.0, t * 1.12) * math.pi / 2) ** 1.4)
        B.ball(LEAF, U, 0.962, 0.068, 0, 0.046, 10, 7)
        bloom(B, U.at(0.985 + 0.048, T - 0.325, 0, yaw=math.pi / 2), 0, 0, 0, 0.042)
        for r, s in ((R, 1), (R - 0.030, -1)):
            for t0, t1 in zip(us, us[1:]):
                a, b = a0 + math.tau / n * t0, a0 + math.tau / n * t1
                P = [(r * math.cos(a), T - 0.250 + lo(t0), r * math.sin(a)), (r * math.cos(b), T - 0.250 + lo(t1), r * math.sin(b)), (r * math.cos(b), T - 0.246, r * math.sin(b)), (r * math.cos(a), T - 0.246, r * math.sin(a))]
                B.poly(LACQUER, F, P, [(s * math.cos(v), 0, s * math.sin(v)) for v in (a, b, b, a)])
        B.tube(LEAF, F, [((R + 0.002) * math.cos(a0 + math.tau / n * t), T - 0.250 + lo(t) + 0.012, (R + 0.002) * math.sin(a0 + math.tau / n * t)) for t in us], 0.0068, 4)
    B.lathe(LACQUER, F, [(0.80, 0.0), (0.975, 0.0)] + round_(0.985, 0.014, 0.014, -90, 90, 4) + [(0.86, 0.030), (0.80, 0.030)], seg=seg)
    for y, r in ((0.0301, 0.905),):
        B.lathe(LEAF, F, [(r + 0.006, y), (r - 0.006, y)], seg=seg)
    # The tray for the player's gold: black outside, a gilt edge, indigo silk within.
    V = F.at(AT['purse'][0], T + 0.002, AT['purse'][1])
    w, d, h = 0.80, 0.68, 0.092
    out = [tuple(p) for p in corners([(w / 2, d / 2), (-w / 2, d / 2), (-w / 2, -d / 2), (w / 2, -d / 2)], 0.075, 4)][::-1]
    B.run(LACQUER, V, [(-0.02, 0.0), (-0.004, 0.0), (0.012, 0.020), (0.014, h - 0.012)], out, closed=True)
    B.run(LEAF, V, [(0.014, h - 0.012)] + round_(-0.006, h - 0.012, 0.020, 0, 180, 5) + [(-0.026, h - 0.016)], out, closed=True)
    B.run(SEAL, V, [(-0.026, h - 0.016), (-0.040, 0.016)], out, closed=True)
    inn = [((abs(x) - 0.038) * (1 if x > 0 else -1), (abs(z) - 0.038) * (1 if z > 0 else -1)) for x, z in out]
    B.poly(INDIGO, V, [(x, 0.016, z) for x, z in inn], (0, 1, 0), [(x + 1.3, z + 0.6) for x, z in inn])
    return B


# ------------------------------------------------------------ on the tables

def cup(B, F, x, y, z, over=False, m=CHINA, band=BLUE):
    """A cup for green tea, like the four the game puts at the seats, or one turned over to dry."""
    k = 2.2
    T = F.at(x, y + (0.0486 * k if over else 0), z, pitch=math.pi if over else 0)
    B.lathe(m, T, [(0.0, 0.004), (0.018, 0.003), (0.0215, 0), (0.0245, 0.0045), (0.0340, 0.0110), (0.0400, 0.0200)], seg=16, k=k, hard=60)
    B.lathe(band, T, [(0.0400, 0.0200), (0.0428, 0.0290), (0.0440, 0.0355)], seg=16, k=k, hard=70)
    B.lathe(m, T, [(0.0440, 0.0355), (0.0450, 0.0465), (0.0444, 0.0484), (0.0430, 0.0478)] + ([] if over else [(0.0425, 0.036)]), seg=16, k=k, hard=60)
    if not over:
        disc(B, T, TEA, 0, 0.0426 * k, 0.0372 * k, 16)


def kettle(B, T):
    """An iron kettle, its shoulder set with knobs, a bronze lid, the handle bound in cane. Its spout points along +x."""
    body = [(0.0, 0.0), (0.16, 0.0), (0.175, 0.012), (0.235, 0.055), (0.272, 0.125), (0.280, 0.190), (0.262, 0.255), (0.205, 0.310), (0.130, 0.338), (0.124, 0.350)]
    B.lathe(IRON, T, body, seg=28, hard=70)
    for row, (r, y, n) in enumerate(((0.268, 0.245, 26), (0.279, 0.207, 26), (0.280, 0.168, 26), (0.273, 0.130, 26))):
        for i in range(n):
            a = math.tau * (i + 0.5 * (row % 2)) / n
            B.ball(IRON, T, r * math.cos(a), y, r * math.sin(a), 0.0125, 5, 3)
    B.lathe(BRONZE, T, [(0.128, 0.346), (0.120, 0.358), (0.060, 0.374), (0.020, 0.380), (0.018, 0.394), (0.032, 0.406), (0.028, 0.424), (0.0, 0.432)], seg=20)
    horn(B, IRON, T, [(0.235, 0.190, 0), (0.330, 0.235, 0), (0.372, 0.318, 0), (0.425, 0.340, 0)], (0.056, 0.040, 0.030, 0.022), 9, 9)
    for s in (-1, 1):
        B.lathe(IRON, T.at(s * 0.205, 0.300, 0), [(0.030, 0.0), (0.030, 0.020), (0.016, 0.044), (0.0, 0.050)], seg=8)
    hoop = [(0.205 * math.cos(t) * (1.0 if t in (0, math.pi) else 1.06), 0.325 + 0.285 * math.sin(t) ** 0.8, 0) for t in (math.pi * i / 14 for i in range(15))]
    B.tube(IRON, T, hoop, 0.0125, 6)
    B.tube(CANE, T, hoop[4:11], 0.0205, 7, caps=True)


POT_K = 0.92
POT_AT, POT_TURN, POT_TIP = (AT['service'][0] + 0.10, AT['service'][1] - 0.02), -math.pi / 2 + 0.55, (0.425 * POT_K, 0.340 * POT_K)


def sweets(B, F):
    """Three sweets of the season on a black tray: a cherry blossom, a rabbit bun, a green dome with a leaf on it."""
    B.block(LACQUER, F, -0.31, 0.31, 0.030, 0.052, -0.19, 0.19, 0.010, 'x', '')
    for s in (-1, 1):
        B.block(LACQUER, F, s * 0.22 - 0.018, s * 0.22 + 0.018, 0.0, 0.032, -0.15, 0.15, 0.0, 'z', 'y+y-')
    B.frame(LEAF, F.at(0, 0.0523, 0, pitch=-math.pi / 2), -0.292, 0.292, -0.172, 0.172, [(0.0, 0.0), (0.0, 0.0008), (0.007, 0.0008), (0.007, 0.0)])
    y = 0.052
    pink, deep, white, green, yolk = (M('plain', c, 0.6) for c in ('#f2a7bb', '#d8587e', '#f7f1e8', '#8fae55', '#e6b93e'))
    for i in range(5):                                       # blossom
        a = math.tau * i / 5 + 0.3
        B.ball(pink, F, -0.195 + 0.048 * math.cos(a), y + 0.036, 0.035 + 0.048 * math.sin(a), 0.047, 10, 6, 0.80)
        B.tube(deep, F, [(-0.195 + q * math.cos(a), y + 0.074 - 0.55 * max(0, q - 0.045), 0.035 + q * math.sin(a)) for q in (0.016, 0.045, 0.070)], 0.0035, 4)
    B.ball(yolk, F, -0.195, y + 0.070, 0.035, 0.018, 8, 5)
    T = F.at(0.0, y, -0.03, yaw=0.5)                        # rabbit
    B.ball(white, T, 0, 0.055, 0, 0.082, 16, 9, 0.72)
    B.ball(white, T, 0, 0.056, 0.048, 0.056, 12, 7, 0.86)
    for s in (-1, 1):
        horn(B, pink, T, [(s * 0.020, 0.098, 0.030), (s * 0.030, 0.118, 0.0), (s * 0.036, 0.112, -0.052)], (0.013, 0.007), 6, 5)
        B.ball(M('plain', '#b02a2a', 0.3), T, s * 0.030, 0.068, 0.096, 0.0075, 6, 4)
    B.ball(green, F, 0.195, y + 0.034, 0.03, 0.078, 16, 8, 0.74)   # green tea
    leaf = M('plain', '#3f6a30', 0.45)
    for s in (-1, 1):
        B.poly(leaf, F, [(0.150, y + 0.094, 0.05), (0.195, y + 0.0965 - 0.004 * (s > 0), 0.03 + s * 0.026), (0.240, y + 0.092, 0.012), (0.195, y + 0.099, 0.030)][::s], (0, 1, 0))
    B.tube(CANE, F, [(-0.24, y + 0.008, 0.148), (0.05, y + 0.008, 0.158)], 0.006, 5, caps=True)


def beans(B, F, rnd):
    """Green soy beans in their pods, in a blue bowl."""
    B.lathe(BLUE, F, [(0.0, 0.0), (0.095, 0.0), (0.105, 0.014), (0.190, 0.062), (0.248, 0.122), (0.255, 0.130)], seg=26, hard=50)
    B.lathe(CHINA, F, [(0.255, 0.130), (0.249, 0.135), (0.240, 0.130), (0.180, 0.072), (0.090, 0.034), (0.0, 0.030)], seg=26, hard=60)
    for i in range(19):
        a, q = 2.39996 * i, 0.165 * math.sqrt((i + 0.5) / 19)
        y = 0.105 + 0.075 * (1 - (q / 0.18) ** 2) + 0.012 * (i % 2)
        U = F.at(q * math.cos(a), y, q * math.sin(a), yaw=rnd.uniform(0, 6.28), roll=rnd.uniform(-0.35, 0.35))
        c = M('plain', ('#6f9a38', '#86ad45', '#5f8a30')[i % 3], 0.5)
        horn(B, c, U, [(-0.078, 0.004, 0.0), (-0.030, 0.0, 0.010), (0.030, 0.0, 0.010), (0.080, 0.008, -0.004)], (0.006, 0.022, 0.017, 0.023, 0.017, 0.022, 0.004), 7, 10)


def crane(B, F, k=1.0, m=SEAL):
    """A crane folded out of red paper."""
    T = F.at(scale=k)
    under = M('plain', '#e2b04a', 0.5)

    def sheet(*pts):
        P = [Vector(p) for p in pts]
        n = (P[1] - P[0]).cross(P[2] - P[0]).normalized()
        n = n if n.y > 0 or abs(n.y) < 1e-4 and n.z > 0 else -n
        B.poly(m, T, P, tuple(n))
        B.poly(under if abs(n.y) > 0.5 else m, T, [p - n * 0.0015 for p in P], tuple(-n))
    L, Rr, top, low = (-0.055, 0.060, 0), (0.055, 0.060, 0), (0.0, 0.118, 0), (0.0, 0.0, 0)
    for s in (-1, 1):
        w = (0.0, 0.030, s * 0.050)
        sheet(L, w, top)
        sheet(Rr, w, top)
        sheet(L, low, w)
        sheet(Rr, low, w)
        sheet((-0.050, 0.085, s * 0.012), (0.050, 0.085, s * 0.012), (0.012, 0.145, s * 0.235))       # wing
    sheet((0.045, 0.045, 0.012), (0.060, 0.070, -0.012), (0.150, 0.205, 0))
    sheet((0.150, 0.205, 0.0), (0.140, 0.182, 0.006), (0.205, 0.165, 0.0))
    sheet((-0.045, 0.045, 0.012), (-0.060, 0.070, -0.012), (-0.165, 0.215, 0))


def ware():
    """What stands on the four tables: a red tray with the kettle and two cups of green tea; a square cup of cypress for the
    dice; cups turned over beside a bowl of incense, and beside a paper crane. Sweets, or beans in their pods."""
    import random
    B = Build('corner', 9)
    rnd = random.Random(5)
    for q in range(4):
        a = q * math.pi / 2
        c = (math.sin(a) + math.cos(a)) * SIDE_D, (math.cos(a) - math.sin(a)) * SIDE_D
        F = X().at(c[0], FLOOR_Y + SIDE_T + 0.002, c[1], yaw=a)
        S = F.at(AT['side'][0], 0, AT['side'][1], yaw=0.35)
        (beans(B, S, rnd) if q % 2 else sweets(B, S))
        if q == 1:
            V = F.at(AT['service'][0], 0, AT['service'][1])
            r = 0.46
            B.lathe(SEAL, V, [(r * 0.90, 0.0), (r * 0.95, 0.004), (r * 1.0, 0.028)], seg=40)
            B.lathe(LEAF, V, [(r * 1.0, 0.028)] + round_(r * 0.992, 0.036, 0.009, -60, 180, 5) + [(r * 0.970, 0.030)], seg=40)
            B.lathe(SEAL, V, [(r * 0.970, 0.030), (r * 0.935, 0.016), (0.0, 0.016)], seg=40)
            B.lathe(LEAF, V, [(r * 0.86, 0.0165), (r * 0.845, 0.0165)], seg=40)
            kettle(B, F.at(POT_AT[0], 0.016, POT_AT[1], yaw=POT_TURN, scale=POT_K))
            for dz in (-0.17, 0.17):
                cup(B, V, -0.29, 0.016, dz)
        elif q == 2:
            # A square measure of cypress, dovetailed at its corners, lined with red felt.
            V = F.at(AT['dice'][0] - 0.02, 0, AT['dice'][1])
            o, i_, h = 0.425, 0.378, 0.150
            B.frame(CYPRESS, V.at(pitch=-math.pi / 2), -o, o, -o, o, [(0.0, 0.0), (0.0, h - 0.006), (0.006, h), (o - i_ - 0.006, h), (o - i_, h - 0.006), (o - i_, 0.014)])
            B.quad(M('cloth', '#d8463a', fine=1.6), V, (-i_, 0.015, i_), (i_, 0.015, i_), (i_, 0.015, -i_), (-i_, 0.015, -i_), 'x', (0, 1, 0))
            for k in range(4):
                U = V.at(yaw=k * math.pi / 2)
                for s in (-1, 1):
                    for j in range(3):                       # the joint: end grain and side by turns
                        if (j + (s > 0)) % 2:
                            continue
                        y0 = 0.004 + (h - 0.010) * j / 3
                        B.quad(WORN, U, *[(s * x_, y_, o + 0.0009) for x_, y_ in ((o - 0.047, y0), (o - 0.002, y0), (o - 0.002, y0 + (h - 0.010) / 3), (o - 0.047, y0 + (h - 0.010) / 3))][::s], 'x', (0, 0, 1))
        else:
            V = F.at(AT['service'][0], 0, AT['service'][1])
            B.block(M('tatami', '#ffffff', 1.0), V, -0.30, 0.30, 0.0, 0.016, -0.30, 0.30, 0.006, 'x', 'y-')
            for s in (-1, 1):
                B.block(INDIGO, V, s * 0.283 - 0.020, s * 0.283 + 0.020, 0.0, 0.0185, -0.302, 0.302, 0.006, 'z', 'y-')
            for i in range(3):
                t = math.tau * i / 3 + 0.4
                cup(B, V, 0.135 * math.cos(t), 0.016, 0.135 * math.sin(t), True)
            E = F.at(-0.05, 0, -0.76)
            if q:
                crane(B, E.at(yaw=0.7), 1.25)
            else:
                glaze = M('plain', '#7fa69a', 0.14)
                B.lathe(glaze, E, [(0.0, 0.0), (0.075, 0.0), (0.088, 0.012), (0.150, 0.060), (0.165, 0.120), (0.140, 0.160), (0.150, 0.172), (0.128, 0.172), (0.118, 0.150), (0.0, 0.146)], seg=22)
                for j in range(3):
                    x = 0.04 * math.cos(j * 2.1), 0.04 * math.sin(j * 2.1)
                    B.tube(M('plain', '#6a4a2c', 0.9), E, [(x[0], 0.14, x[1]), (x[0] * 2.0, 0.42 - 0.05 * j, x[1] * 2.0)], 0.0045, 4)
                    B.ball(M('glow', '#ff6a2a', emit=1.6), E, x[0] * 2.0, 0.42 - 0.05 * j, x[1] * 2.0, 0.007, 5, 3)
    return B


def lamp():
    """A six-sided lantern: lattice before lit paper, a star of it underneath, a roof turned up at its corners, silk at each.
    Its origin is where the game hangs a lamp: the light comes from just under it."""
    B = Build('corner', 5)
    F = X()
    R, y0, y1 = 1.34, -0.40, 0.50
    n = 6
    r = R * math.cos(math.pi / n)
    wood = M('timber', '#8a5c34', 0.8)
    P = [(math.cos(math.tau * i / n), math.sin(math.tau * i / n)) for i in range(n)]
    for i in range(n):
        a = math.tau * (i + 0.5) / n
        V = F.at(r * math.cos(a), 0, r * math.sin(a), yaw=math.pi / 2 - a)
        w = R / 2
        # paper, brightest where the light stands behind it
        nx, ny = 6, 5
        for p in range(nx):
            for q in range(ny):
                xa, xb, ya, yb = -w + 2 * w * p / nx, -w + 2 * w * (p + 1) / nx, y0 + (y1 - y0) * q / ny, y0 + (y1 - y0) * (q + 1) / ny
                e = 0.80 + 0.75 * math.exp(-(((xa + xb) / 2 / 0.52) ** 2 + (((ya + yb) / 2 - 0.02) / 0.42) ** 2))
                B.poly(M('glow', '#ffd9a2', emit=e), V, [(xa, ya, -0.03), (xb, ya, -0.03), (xb, yb, -0.03), (xa, yb, -0.03)], (0, 0, 1))
        lattice(B, wood, V, hemp(-w + 0.05, w - 0.05, y0 + 0.06, y1 - 0.06, 0.30), -0.024, 0.017, 0.022)
        for y, h in ((y0 + 0.03, 0.075), (y1 - 0.02, 0.085)):
            B.block(LACQUER, V, -w, w, y - h / 2, y + h / 2, -0.045, 0.030, 0.010, 'x', 'x-x+')
        B.quad(LEAF, V, (-w, y1 - 0.030, 0.0308), (w, y1 - 0.030, 0.0308), (w, y1 - 0.012, 0.0308), (-w, y1 - 0.012, 0.0308), None, (0, 0, 1))
        # the roof: hollow like a tent, its corners turned up
        m = 6
        fall = lambda t, u: (R * 1.20 * (1 - t), y1 + 0.03 + 0.70 * t ** 1.75 + 0.10 * (1 - t) ** 3 * (2 * abs(u - 0.5)) ** 4)
        a0, a1 = math.tau * i / n, math.tau * (i + 1) / n
        k = 6
        for s, inside in ((LACQUER, False), (M('glow', '#7a4a20', emit=0.8), True)):
            for p in range(k):
                for q in range(m):
                    co = []
                    for t, u in ((q / m, p / k), (q / m, (p + 1) / k), ((q + 1) / m, (p + 1) / k), ((q + 1) / m, p / k)):
                        t = 0.97 * t
                        rr, y = fall(t, u)
                        e0, e1 = Vector((math.cos(a0), math.sin(a0))), Vector((math.cos(a1), math.sin(a1)))
                        o = (e0 * (1 - u) + e1 * u) * rr
                        co.append((o.x, y - (0.022 if inside else 0.0), o.y))
                    mid = Vector((math.cos((a0 + a1) / 2), 0, math.sin((a0 + a1) / 2)))
                    slope = (co[3][1] - co[0][1]) / max(1e-6, math.dist((co[0][0], co[0][2]), (co[3][0], co[3][2])))
                    nn = (mid * slope + Vector((0, 1, 0))).normalized() * (-1 if inside else 1)
                    if inside and q > 1:
                        continue
                    B.poly(s, F, co, tuple(nn))
        ln = [(lambda rr, y: ((math.cos(a0) * (1 - u) + math.cos(a1) * u) * rr, y - 0.010, (math.sin(a0) * (1 - u) + math.sin(a1) * u) * rr))(*fall(0, u)) for u in (j / 8 for j in range(9))]
        B.tube(LEAF, F, ln, 0.017, 6)
        # a rib down each corner of the roof, and what hangs from its end
        x, z = P[i]
        rib = [(x * fall(0.97 * t, 0)[0], fall(0.97 * t, 0)[1] + 0.012, z * fall(0.97 * t, 0)[0]) for t in (j / 9 for j in range(10))]
        B.tube(LACQUER, F, rib, 0.030, 6)
        e = rib[0]
        B.ball(LEAF, F, e[0], e[1] + 0.004, e[2], 0.050, 9, 6)
        B.tube(CORD, F, [(e[0], e[1], e[2]), (e[0], e[1] - 0.30, e[2])], 0.011, 4)
        B.ball(LEAF, F, e[0], e[1] - 0.31, e[2], 0.032, 8, 5)
        tassel(B, CORD, F, e[0], e[1] - 0.345, e[2], 1.05)
        # the posts at its corners
        B.block(LACQUER, F.at(x * (R - 0.012), 0, z * (R - 0.012), yaw=-math.tau * i / n), -0.045, 0.045, y0 - 0.055, y1 + 0.05, -0.045, 0.045, 0.012, 'y', '')
        for y in (y0 - 0.075, ):
            B.ball(LEAF, F, x * (R - 0.012), y, z * (R - 0.012), 0.038, 8, 5)
        # Underneath: paper, and six leaves of the star on it.
        e0, e1 = P[i], P[(i + 1) % n]
        g = R - 0.05
        yy = y0 + 0.012
        q0 = [(0, yy, 0), (e0[0] * g * 0.5, yy, e0[1] * g * 0.5), (e1[0] * g * 0.5, yy, e1[1] * g * 0.5)]
        B.poly(M('glow', '#ffdcaa', emit=1.75), F, q0, (0, -1, 0))
        B.poly(M('glow', '#ffd59c', emit=1.05), F, [q0[1], (e0[0] * g, yy, e0[1] * g), (e1[0] * g, yy, e1[1] * g), q0[2]], (0, -1, 0))
    D = F.at(0, y0 + 0.010, 0, pitch=math.pi / 2)
    s = (R - 0.06) / 2
    bars = set()
    h = s * math.sqrt(3) / 2
    put = lambda a, b: bars.add(tuple(sorted((tuple(round(v, 4) for v in a), tuple(round(v, 4) for v in b)))))
    inside = lambda p: all(p[0] * math.cos(math.tau * (i + 0.5) / 6) + p[1] * math.sin(math.tau * (i + 0.5) / 6) <= (R - 0.06) * math.cos(math.pi / 6) + 1e-6 for i in range(6))
    for i in range(-3, 3):
        for j in range(-3, 3):
            o = ((i + j / 2) * s, j * h)
            for tri in ((o, (o[0] + s, o[1]), (o[0] + s / 2, o[1] + h)), ((o[0] + s, o[1]), (o[0] + 1.5 * s, o[1] + h), (o[0] + s / 2, o[1] + h))):
                if not all(inside(p) for p in tri):
                    continue
                g = tuple(sum(p[k] for p in tri) / 3 for k in (0, 1))
                for a, b in ((0, 1), (1, 2), (2, 0)):
                    put(tri[a], tri[b])
                    put(tri[a], g)
    lattice(B, wood, D, sorted(bars), 0.0, 0.022, 0.026)
    # a finial, and the silk rope it hangs by
    y = y1 + 0.03 + 0.70 * 0.97 ** 1.75
    B.lathe(LEAF, F, [(0.075, y - 0.03), (0.085, y), (0.060, y + 0.03), (0.075, y + 0.075), (0.090, y + 0.125), (0.060, y + 0.185), (0.026, y + 0.225), (0.032, y + 0.255), (0.0, y + 0.285)], seg=18)
    B.tube(CORD, F, [(0, y + 0.25, 0), (0, 3.72, 0)], 0.030, 7)
    B.lathe(LEAF, F, [(0.0, 3.28), (0.085, 3.30), (0.15, 3.36), (0.17, 3.44), (0.17, 3.50)], seg=18)
    return B


SET = dict(chair=chair, side=side, ware=ware, lamp=lamp)
# What the game must know of each: joinery throws shadows, and where the tea pours from (furniture.ts).
SAYS = dict(chair=dict(solid=True), ware=dict(spout=[round(v, 3) for v in (POT_AT[0] + POT_TIP[0] * math.cos(POT_TURN), FLOOR_Y + SIDE_T + 0.018 + POT_TIP[1], POT_AT[1] - POT_TIP[0] * math.sin(POT_TURN))]))
