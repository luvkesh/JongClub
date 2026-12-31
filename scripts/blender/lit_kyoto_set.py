"""The tea pavilion's own furniture (see lit_set.py): chairs after the ones the abbots of Kyoto preach from, bent and folded in
vermilion lacquer, gold maple leaves falling down their backs; round tables of black lacquer on a sheaf of smoked bamboo tied
with red cord; a pot painted with maples, a bowl of green tea and its whisk, sweets cut like leaves; and an open paper umbrella
for a lamp, lit from within.
"""
import math
import random

from mathutils import Vector

import kyoto_art
from lit_kit import FLOOR_Y, M, X, Build
from lit_parts import tassel
from lit_rooms import round_
from lit_set import AT, SIDE_D, SIDE_T, beam, corners, curve, disc, dyed, horn, nail, printed

ART = kyoto_art.layout()[2]
SHU = M('plain', '#a32416', 0.17)                # vermilion lacquer
LACQ = M('plain', '#120d0c', 0.12)
GOLD = M('plain', '#dcae56', 0.26, 1.0)
GILT = M('plain', '#d2a044', 0.38)               # gold leaf on black: it glows, where metal so flat would only mirror the dark
CORD = M('plain', '#b52a1c', 0.8)
CEDAR = dyed('timber', '#b98a58', 0.85, fine=1.6)
SMOKED = [M('plain', c, 0.34) for c in ('#5e3a20', '#7a5130', '#48290f', '#8a6540', '#6a4426')]
CANE = M('plain', '#c39a58', 0.5)
RAKU = M('plain', '#1d1816', 0.34)
CHINA = M('plain', '#efe7d6', 0.16)
MATCHA = M('plain', '#8aa63a', 0.75)
LOBES = ((-128, .42), (-84, .72), (-42, .93), (0, 1.0), (42, .93), (84, .72), (128, .42))


def maple(x, y, r, a=0.0, thin=1.0):
    """The outline of a leaf of seven points about (x, y), its tip toward +y turned by `a`."""
    q = []
    for i, (d, l) in enumerate(LOBES):
        t = math.radians(d)
        w, m = (.125 * l + .02) * thin, .50 * l
        q += [(m * math.sin(t) - w * math.cos(t), m * math.cos(t) + w * math.sin(t)), (l * math.sin(t), l * math.cos(t)), (m * math.sin(t) + w * math.cos(t), m * math.cos(t) - w * math.sin(t))]
        if i < 6:
            n = math.radians((d + LOBES[i + 1][0]) / 2)
            q.append((.25 * math.sin(n), .25 * math.cos(n)))
    q.append((0, -.07))
    c, s = math.cos(a), math.sin(a)
    return [(x + r * (u * c - v * s), y + r * (u * s + v * c)) for u, v in q]


def inlay(B, m, V, x, y, r, a, z, stalk=True):
    """A leaf of gold laid on a flat place that faces +z: a fan from its middle, so that it needs no cutting."""
    q = maple(x, y, r, a)
    for p, w in zip(q, q[1:] + q[:1]):
        P = [(x, y, z + r * 0.05), (*p, z), (*w, z)]
        k = (p[0] - x) * (w[1] - y) - (p[1] - y) * (w[0] - x)
        B.poly(m, V, P if k > 0 else [P[0], P[2], P[1]], (0, 0, 1))
    if stalk:
        s, c = math.sin(a), math.cos(a)
        ex, ey = x + r * 0.72 * s, y - r * 0.72 * c
        h = r * 0.035
        B.quad(m, V, (x - h * c, y - h * s, z + 0.001), (ex - h * c, ey - h * s, z + 0.001), (ex + h * c, ey + h * s, z + 0.001), (x + h * c, y + h * s, z + 0.001), None, (0, 0, 1))


# ------------------------------------------------------------ a chair

def chair():
    B = Build('corner', 47)
    F = X()
    XL = 0.555
    for sx in (-1, 1):
        # Two legs cross on each side. The one from behind passes the seat and swings forward to carry the arm.
        far = [(sx * XL, 0.075, 0.640), (sx * XL, 0.300, 0.290), (sx * XL, 0.500, 0.020), (sx * XL, 0.720, -0.250), (sx * 0.560, 0.900, -0.455), (sx * 0.590, 1.080, -0.470), (sx * 0.650, 1.240, -0.360), (sx * 0.695, 1.395, -0.265)]
        near = [(sx * (XL - 0.085), 0.075, -0.560), (sx * (XL - 0.085), 0.300, -0.270), (sx * (XL - 0.085), 0.500, 0.000), (sx * (XL - 0.085), 0.720, 0.250), (sx * (XL - 0.085), 0.930, 0.480)]
        horn(B, SHU, F, far, (0.046, 0.043, 0.047, 0.043, 0.045, 0.038, 0.034, 0.036), 9, 19)
        horn(B, SHU, F, near, (0.046, 0.043, 0.047, 0.043, 0.044), 9, 10)
        for p, q in ((far[0], far[1]), (near[0], near[1])):               # shoes of brass
            p, q = Vector(p), Vector(q)
            horn(B, GOLD, F, [tuple(p), tuple(p + (q - p) * 0.40)], (0.0515, 0.0505), 9, 2)
        T = F.at(sx * (XL + 0.050), 0.500, 0.010, roll=-sx * math.pi / 2)  # the pin they turn on, under a chrysanthemum
        B.lathe(GOLD, T, [(0.074, -0.012), (0.074, 0.006), (0.060, 0.016), (0.030, 0.020), (0.026, 0.034), (0.0, 0.040)], seg=16, hard=50)
        for i in range(12):
            a = math.tau * i / 12
            B.ball(GOLD, T, 0.060 * math.cos(a), 0.010, 0.060 * math.sin(a), 0.015, 5, 3)
        for y, z, d in ((0.900, -0.455, 0.0), (1.080, -0.470, 0.0)):       # bands where the wood was bent
            horn(B, GOLD, F, [(sx * (0.560 if y < 1 else 0.590), y - 0.018, z + 0.016 * (y < 1)), (sx * (0.560 if y < 1 else 0.592), y + 0.018, z - 0.010 * (y < 1))], (0.0505, 0.0505) if y < 1 else (0.0425, 0.0425), 9, 2)
    # what joins the two sides: a bar at each pair of feet, the pin, the rails of the seat
    B.block(SHU, F, -0.640, 0.640, 0.012, 0.090, 0.585, 0.695, 0.020, 'x', 'x-x+')
    B.block(SHU, F, -0.560, 0.560, 0.012, 0.090, -0.615, -0.505, 0.020, 'x', 'x-x+')
    for x, z0, z1 in ((0.640, 0.579, 0.701), (0.560, -0.621, -0.499)):
        for s in (-1, 1):
            B.block(GOLD, F, *sorted((s * (x - 0.075), s * (x + 0.012))), 0.006, 0.097, z0, z1, 0.022, 'x', '')
    horn(B, GOLD, F, [(-XL, 0.500, 0.010), (XL, 0.500, 0.010)], (0.020, 0.020), 8, 2)
    B.block(SHU, F, -0.600, 0.600, 0.868, 0.950, -0.520, -0.400, 0.026, 'x', 'x-x+')
    B.block(SHU, F, -0.545, 0.545, 0.880, 0.962, 0.420, 0.530, 0.026, 'x', 'x-x+')
    for s in (-1, 1):
        B.block(GOLD, F, *sorted((s * 0.500, s * 0.606)), 0.862, 0.956, -0.526, -0.394, 0.028, 'x', '')
        B.block(SHU, F, *sorted((s * 0.460, s * 0.520)), 0.888, 0.946, -0.42, 0.44, 0.016, 'z', 'z-z+')
    # leaves of gold along the front rail
    V = F.at(0, 0, -0.5215, yaw=math.pi)
    for x, a, r in ((-0.30, 0.5, 0.034), (-0.12, -0.8, 0.028), (0.05, 2.4, 0.036), (0.24, 0.2, 0.029), (0.38, -1.7, 0.024)):
        inlay(B, GILT, V, x, 0.910, r, a, 0.0)
    seat = corners([(-0.520, 0.425), (0.520, 0.425), (0.555, -0.545), (-0.555, -0.545)], 0.10, 4)
    dome = [(0.0, 0.190), (0.3, 0.186), (0.55, 0.176), (0.75, 0.158), (0.88, 0.134), (0.95, 0.110), (0.985, 0.084), (1.0, 0.058), (0.992, 0.028), (0.975, 0.006)]
    printed(B, F, seat, dome, 0.940, ART['shibori'])
    B.tube(GOLD, F, [(p[0] * 1.004, 0.998, p[1] * 1.004) for p in seat], 0.011, 5, closed=True)

    # The rail: one bent length from the end of one arm round behind the back to the end of the other.
    half = [(0.0, 2.235, 0.745), (0.270, 2.205, 0.722), (0.478, 2.080, 0.640), (0.606, 1.880, 0.500), (0.680, 1.650, 0.300), (0.708, 1.480, 0.050), (0.700, 1.410, -0.180), (0.715, 1.395, -0.330), (0.775, 1.390, -0.425)]
    rail = [(-x, y, z) for x, y, z in half[:0:-1]] + half
    horn(B, SHU, F, rail, (0.052, 0.046, 0.046, 0.047, 0.048, 0.050, 0.053, 0.056, 0.058, 0.056, 0.053, 0.050, 0.048, 0.047, 0.046, 0.046, 0.052), 10, 41)
    for s in (-1, 1):
        a, b = Vector((s * 0.735, 1.394, -0.370)), Vector((s * 0.783, 1.389, -0.436))
        horn(B, GOLD, F, [tuple(a), tuple(b)], (0.0555, 0.0610), 10, 2)
        B.ball(GOLD, F, *b, 0.061, 10, 7)
        for k in (0.478,):                                                # and where its lengths are joined
            horn(B, GOLD, F, [(s * 0.446, 2.106, 0.658), (s * 0.508, 2.052, 0.620)], (0.0565, 0.0560), 10, 2)

    # The splat: black, bent to the sitter's back, leaves of gold coming down it on both sides.
    prof = curve([(0, 0.940, 0.475), (0, 1.250, 0.560), (0, 1.650, 0.620), (0, 2.000, 0.690), (0, 2.215, 0.742)], 11)
    wide = lambda t: 0.178 + 0.030 * (2 * t - 1) ** 2 + 0.030 * max(0.0, t - 0.86) / 0.14
    fr = []
    for i, p in enumerate(prof):
        t = (prof[min(i + 1, len(prof) - 1)] - prof[max(i - 1, 0)]).normalized()
        fr.append((p, t, Vector((0, -t.z, t.y))))                         # along it, and out behind it
    for s, th in ((1, 0.020), (-1, 0.016)):
        for i in range(len(fr) - 1):
            (p, _, n), (q, _, k) = fr[i], fr[i + 1]
            wa, wb = wide(i / (len(fr) - 1)), wide((i + 1) / (len(fr) - 1))
            P = [p + n * th * s + Vector((-wa, 0, 0)), p + n * th * s + Vector((wa, 0, 0)), q + k * th * s + Vector((wb, 0, 0)), q + k * th * s + Vector((-wb, 0, 0))]
            B.poly(LACQ, F, [tuple(v) for v in P], [tuple(n * s)] * 2 + [tuple(k * s)] * 2)
    for s in (-1, 1):
        B.tube(SHU, F, [tuple(p + Vector((s * wide(i / (len(fr) - 1)), 0, 0))) for i, (p, _, n) in enumerate(fr)], 0.026, 7)
    for back, leaves in ((True, ((-0.05, 2.03, 0.135, 0.35), (0.07, 1.80, 0.105, -0.9), (-0.075, 1.62, 0.088, 1.7), (0.045, 1.445, 0.110, -2.6), (-0.055, 1.24, 0.074, 0.9), (0.075, 1.12, 0.056, -0.4))),
                         (False, ((0.04, 1.98, 0.120, -0.5), (-0.06, 1.76, 0.090, 1.2)))):
        for x, y, R_, a in leaves:
            i = min(range(len(fr)), key=lambda j: abs(fr[j][0].y - y))
            p, t, n = fr[i]
            lean = math.atan2(t.z, t.y)
            T = F.at(0, p.y, p.z, pitch=lean)
            T = T.at(0, y - p.y, 0.0225) if back else T.at(0, y - p.y, -0.0185, yaw=math.pi)
            inlay(B, GILT, T, x, 0.0, R_, a, 0.0)
    # Thin bars either side of it, spreading like the ribs of a fan.
    for s in (-1, 1):
        for x0, z0, x1, y1, z1 in ((0.290, 0.482, 0.300, 2.190, 0.712), (0.385, 0.476, 0.452, 2.095, 0.650), (0.480, 0.462, 0.570, 1.935, 0.545)):
            horn(B, SHU, F, [(s * x0, 0.950, z0), (s * (x0 * 0.55 + x1 * 0.45), 1.42, z0 + 0.085), (s * x1, y1, z1)], (0.0165, 0.0135, 0.0165), 6, 7)
            B.ball(GOLD, F, s * (x0 * 0.55 + x1 * 0.45), 1.42, z0 + 0.085, 0.021, 7, 5)
    # a crest of gold where the back is highest
    T = F.at(0, 2.236, 0.745 + 0.050, pitch=0.24)
    B.lathe(GOLD, T.at(0, 0, 0, pitch=math.pi / 2), [(0.066, -0.010), (0.066, 0.010), (0.056, 0.018), (0.0, 0.020)], seg=22, hard=50)
    inlay(B, SHU, T, 0.0, -0.006, 0.046, 0.0, 0.0215, False)
    return B


# ------------------------------------------------------------ a table

def side():
    B = Build('corner', 53)
    F = X()
    T, seg = SIDE_T, 46
    r = random.Random(8)
    # A deep tray of black lacquer, its rim rubbed through to the red beneath.
    B.lathe(LACQ, F, [(0.62, T - 0.088), (0.98, T - 0.086), (1.080, T - 0.070), (1.140, T - 0.030), (1.166, T + 0.018)], seg=seg, hard=50)
    B.lathe(M('plain', '#8e2014', 0.2), F, [(1.166, T + 0.018)] + round_(1.158, T + 0.024, 0.0105, -30, 200, 5), seg=seg, hard=70)
    B.lathe(LACQ, F, [(1.148, T + 0.020), (1.128, T + 0.004), (1.108, T), (0.0, T)], seg=seg, hard=50)
    B.lathe(GOLD, F, [(1.110, T + 0.0012), (1.101, T + 0.0012)], seg=seg)
    u0, v0, u1, v1 = ART['makie']
    c = B.chart(1.0)
    rings = (0.0, 0.55, 1.098)
    for r0, r1 in zip(rings, rings[1:]):
        for i in range(seg):
            a, b = math.tau * i / seg, math.tau * (i + 1) / seg
            P = [(r1 * math.cos(a), T + 0.0016, r1 * math.sin(a)), (r1 * math.cos(b), T + 0.0016, r1 * math.sin(b))] + ([(r0 * math.cos(b), T + 0.0016, r0 * math.sin(b)), (r0 * math.cos(a), T + 0.0016, r0 * math.sin(a))] if r0 else [(0, T + 0.0016, 0)])
            uv = [(u0 + (u1 - u0) * (0.5 + 0.5 * p[0] / 1.105), v0 + (v1 - v0) * (0.5 - 0.5 * p[2] / 1.105)) for p in P]
            B.poly(M('paint', '#ffffff', 0.2), F, P, (0, 1, 0), uv, c, [(p[0], p[2]) for p in P])
    # A sheaf of bamboo black with a hundred years of hearth smoke: every stem straight, all of them leaning one way.
    n, turn, top = 20, 1.92, T - 0.088
    for i in range(n):
        a = math.tau * i / n
        p, q = Vector((0.735 * math.cos(a), 0.022, 0.735 * math.sin(a))), Vector((0.850 * math.cos(a + turn), top, 0.850 * math.sin(a + turn)))
        t = q - p
        L = t.length
        t = t.normalized()
        U = F.at(p.x, p.y, p.z, yaw=math.atan2(t.x, t.z), pitch=math.acos(t.y))
        m = SMOKED[i * 7 % 5]
        k, prof = 0.036 * r.uniform(0.90, 1.12), []
        h = r.uniform(0.10, 0.30)
        prof.append((k, 0.0))
        while h < L - 0.05:
            prof += [(k, h - 0.018), (k * 1.18, h - 0.002), (k * 1.06, h + 0.008), (k, h + 0.030)]
            h += r.uniform(0.42, 0.56)
        prof.append((k * 0.98, L))
        B.lathe(m, U, prof, seg=6, hard=80)
    waist = 0.795 * math.cos(turn / 2) + 0.052
    ym = T * 0.47
    for j in range(5):
        B.tube(CORD, F, [((waist + 0.004 * (j % 2)) * math.cos(t), ym + (j - 2) * 0.034, (waist + 0.004 * (j % 2)) * math.sin(t)) for t in (math.tau * i / 26 for i in range(26))], 0.0185, 5, closed=True)
    for a in (0.6, 0.6 + math.pi):                                         # the knot, and what is left of the cord
        V = F.at(0, 0, 0, yaw=math.pi / 2 - a).at(0, ym, waist + 0.030)
        B.ball(CORD, V, 0, 0, 0, 0.046, 9, 6)
        for s in (-1, 1):
            B.tube(CORD, V, curve([(0, 0, 0), (s * 0.090, 0.070, 0.012), (s * 0.135, 0.0, 0.016), (s * 0.075, -0.045, 0.012), (0, 0, 0.006)], 12), 0.0125, 5)
            B.tube(CORD, V, curve([(s * 0.012, 0, 0.004), (s * 0.040, -0.12, 0.020), (s * 0.052, -0.23, 0.030)], 6), 0.0115, 5)
            tassel(B, CORD, V, s * 0.053, -0.235, 0.031, 0.80)
    for y, R_, k in ((0.028, 0.735, 0.030), (top - 0.018, 0.838, 0.026)):
        B.tube(SMOKED[1], F, [(R_ * math.cos(t), y, R_ * math.sin(t)) for t in (math.tau * i / 44 for i in range(44))], k, 7, closed=True)
    # The tray for the player's gold: vermilion with black silk in it.
    V = F.at(AT['purse'][0], T + 0.002, AT['purse'][1])
    w, d, h = 0.80, 0.68, 0.090
    out = [tuple(p) for p in corners([(w / 2, d / 2), (-w / 2, d / 2), (-w / 2, -d / 2), (w / 2, -d / 2)], 0.10, 4)][::-1]
    B.run(SHU, V, [(-0.02, 0.0), (-0.004, 0.0), (0.014, 0.022), (0.016, h - 0.012)], out, closed=True)
    B.run(GOLD, V, [(0.016, h - 0.012)] + round_(-0.004, h - 0.012, 0.020, 0, 180, 5) + [(-0.024, h - 0.016)], out, closed=True)
    B.run(SHU, V, [(-0.024, h - 0.016), (-0.040, 0.016)], out, closed=True)
    inn = [((abs(x) - 0.038) * (1 if x > 0 else -1), (abs(z) - 0.038) * (1 if z > 0 else -1)) for x, z in out]
    B.poly(M('plain', '#24252f', 0.95), V, [(x, 0.016, z) for x, z in inn], (0, 1, 0))
    return B


# ------------------------------------------------------------ on the tables

def bowl(B, F, x, y, z, tea=True, m=RAKU, k=1.0):
    """A tea bowl, thrown thick and not quite round; froth in it."""
    T = F.at(x, y, z, scale=k)
    B.lathe(m, T, [(0.0, 0.006), (0.052, 0.006), (0.058, 0.0), (0.066, 0.0), (0.070, 0.014), (0.118, 0.026), (0.146, 0.058), (0.150, 0.110), (0.144, 0.158), (0.147, 0.176), (0.140, 0.184), (0.131, 0.176)], seg=20, hard=60)
    B.lathe(m, T, [(0.131, 0.176), (0.128, 0.120), (0.120, 0.080)] + ([] if tea else [(0.06, 0.044), (0.0, 0.040)]), seg=20, hard=70)
    if tea:
        disc(B, T, MATCHA, 0, 0.127, 0.100, 20)
        B.lathe(M('plain', '#b9cc7a', 0.8), T, [(0.127, 0.1015), (0.104, 0.1025)], seg=20)


def whisk(B, T):
    """The bamboo whisk, eighty tines split out of one stem, standing on its handle."""
    B.lathe(CANE, T, [(0.040, 0.0), (0.040, 0.078), (0.043, 0.084), (0.041, 0.092)], seg=12, hard=60)
    B.lathe(M('plain', '#2a2320', 0.8), T, [(0.0425, 0.092), (0.0435, 0.100), (0.0425, 0.106)], seg=12)
    B.lathe(M('plain', '#dcbb7e', 0.7), T, [(0.041, 0.106), (0.058, 0.136), (0.068, 0.170), (0.064, 0.198), (0.050, 0.208), (0.040, 0.198)], seg=18, hard=70)
    for i in range(18):
        a = math.tau * i / 18
        c, s = math.cos(a), math.sin(a)
        B.quad(M('plain', '#a8834a', 0.8), T, *[(r_ * c - e * s, y, r_ * s + e * c) for r_, y, e in ((0.0432, 0.108, 0.0022), (0.0692, 0.170, 0.0030), (0.0692, 0.170, -0.0030), (0.0432, 0.108, -0.0022))][::-1], None, (c, 0.2, s))


def caddy(B, T):
    """A tea caddy like a jujube, black, a branch of gold on its shoulder."""
    B.lathe(LACQ, T, [(0.0, 0.0), (0.062, 0.0), (0.082, 0.020), (0.098, 0.066), (0.103, 0.112)], seg=22, hard=60)
    B.lathe(GOLD, T, [(0.1035, 0.112), (0.1045, 0.115), (0.1035, 0.118)], seg=22)
    B.lathe(LACQ, T, [(0.103, 0.118), (0.100, 0.152), (0.080, 0.182), (0.045, 0.196), (0.0, 0.200)], seg=22, hard=60)
    for a, y, r, t in ((0.5, 0.075, 0.028, 0.6), (1.1, 0.130, 0.024, -0.5), (1.6, 0.070, 0.020, 2.0), (3.5, 0.085, 0.027, 0.3), (4.2, 0.125, 0.021, -1.0)):
        inlay(B, GILT, T.at(0.1035 * math.cos(a), y, 0.1035 * math.sin(a), yaw=math.pi / 2 - a), 0, 0, r, t, 0.001, False)


POT_AT, POT_TURN, POT_TIP = (AT['service'][0] + 0.10, AT['service'][1] - 0.02), -math.pi / 2 + 0.55, (0.402, 0.300)


def pot(B, T):
    """A pot from the kilns below Kiyomizu: cream under a clear glaze, maples blown across it in red and gold, a hoop of cane to
    lift it by. Its spout points along +x."""
    body = [(0.0, 0.0), (0.120, 0.0), (0.128, 0.012), (0.185, 0.042), (0.232, 0.100), (0.243, 0.158), (0.226, 0.216), (0.172, 0.262), (0.112, 0.282), (0.104, 0.292)]
    B.lathe(CHINA, T, body, seg=28, hard=70)
    B.lathe(CHINA, T, [(0.110, 0.288), (0.112, 0.298), (0.090, 0.312), (0.044, 0.326), (0.016, 0.330), (0.014, 0.342)], seg=22, hard=60)
    B.ball(GOLD, T, 0, 0.352, 0, 0.022, 10, 7)
    B.lathe(GOLD, T, [(0.1130, 0.2975), (0.1145, 0.3005), (0.1100, 0.3035)], seg=22)
    horn(B, CHINA, T, [(0.195, 0.150, 0), (0.285, 0.180, 0), (0.338, 0.250, 0), (0.402, 0.300, 0)], (0.052, 0.038, 0.027, 0.021), 9, 9)
    B.lathe(GOLD, T.at(0.400, 0.2985, 0, roll=-0.90), [(0.0225, -0.008), (0.0240, 0.0), (0.0190, 0.004)], seg=10)
    r = random.Random(2)
    hue = (M('plain', '#b22a1a', 0.2), M('plain', '#d2571f', 0.2), GOLD, M('plain', '#8c1f1f', 0.2), M('plain', '#d9962c', 0.2))
    for i in range(26):
        a = 0.45 + (math.tau - 0.9) * (i * 0.618034 % 1.0)
        y = r.uniform(0.060, 0.245)
        R_ = [p for p in zip(body, body[1:]) if p[0][1] <= y <= p[1][1]][0]
        k = (y - R_[0][1]) / max(1e-6, R_[1][1] - R_[0][1])
        rr = R_[0][0] + (R_[1][0] - R_[0][0]) * k
        lean = math.atan2(R_[1][0] - R_[0][0], R_[1][1] - R_[0][1])
        U = T.at(rr * math.cos(a), y, rr * math.sin(a), yaw=math.pi / 2 - a).at(pitch=lean)
        inlay(B, hue[i % 5], U, 0, 0, r.uniform(0.018, 0.036), r.uniform(0, 6.28), 0.0025, False)
    for s in (-1, 1):
        B.ball(CHINA, T, 0, 0.262, s * 0.176, 0.026, 8, 6)
    hoop = [(0, 0.262 + 0.262 * math.sin(t) ** 0.82, 0.180 * math.cos(t) * (1.0 if t in (0, math.pi) else 1.08)) for t in (math.pi * i / 14 for i in range(15))]
    B.tube(CANE, T, hoop, 0.0135, 7)
    for i in (3, 7, 11):
        B.ball(M('plain', '#9c7436', 0.5), T, *hoop[i], 0.0175, 7, 5)


def cup(B, F, x, y, z, over=False):
    k = 2.1
    T = F.at(x, y + (0.0486 * k if over else 0), z, pitch=math.pi if over else 0)
    B.lathe(CHINA, T, [(0.0, 0.004), (0.020, 0.003), (0.0225, 0), (0.0255, 0.0045), (0.0350, 0.0110), (0.0400, 0.0240), (0.0415, 0.0400), (0.0425, 0.0465)], seg=16, k=k, hard=60)
    B.lathe(GOLD, T, [(0.0425, 0.0465), (0.0430, 0.0480), (0.0415, 0.0486)], seg=16, k=k)
    if not over:
        B.lathe(CHINA, T, [(0.0415, 0.0486), (0.0400, 0.034)], seg=16, k=k)
        disc(B, T, M('plain', '#8f9a35', 0.06), 0, 0.0402 * k, 0.0360 * k, 16)
    for a, t in ((0.6, 0.4), (2.3, -0.8), (4.4, 1.9)):
        inlay(B, M('plain', '#b22a1a', 0.2), T.at(0.0412 * k * math.cos(a), 0.030 * k, 0.0412 * k * math.sin(a), yaw=math.pi / 2 - a), 0, 0, 0.022, t, 0.0022, False)


def sweets(B, F):
    """Sweets of the season on a board of cedar: two leaves of bean paste turning from green to red, a chestnut, a persimmon."""
    B.block(CEDAR, F, -0.33, 0.33, 0.030, 0.054, -0.20, 0.20, 0.008, 'x', '')
    for s in (-1, 1):
        B.block(CEDAR, F, s * 0.24 - 0.016, s * 0.24 + 0.016, 0.0, 0.032, -0.17, 0.17, 0.0, 'z', 'y+y-')
    y = 0.054
    U = F.at(-0.02, y + 0.001, 0.01, pitch=-math.pi / 2)
    B.quad(M('plain', '#f3ecdd', 0.95), U, (-0.27, -0.165, 0), (0.25, -0.165, 0), (0.27, 0.160, 0), (-0.25, 0.160, 0), None, (0, 0, 1))
    for x, z, a, c0, c1 in ((-0.175, 0.045, 0.35, '#e2a22c', '#c8401c'), (0.000, -0.055, -0.55, '#d9641f', '#a92318')):
        inner, outer = (M('plain', c, 0.62) for c in (c0, c1))
        V = U.at(x, -z, 0.0)
        q = maple(0, 0, 0.118, a, 1.55)
        for p, w in zip(q, q[1:] + q[:1]):
            mid = lambda v: (v[0] * 0.55, v[1] * 0.55, 0.046)
            n = Vector((p[0] + w[0], p[1] + w[1], 0)).normalized()
            B.poly(outer, V, [(*p, 0.026), (*w, 0.026), mid(w), mid(p)], [(n.x * 0.3, n.y * 0.3, 1)] * 4)
            B.poly(outer, V, [(*p, 0.0), (*w, 0.0), (*w, 0.026), (*p, 0.026)], tuple(Vector((w[1] - p[1], p[0] - w[0], 0)).normalized()))
            B.poly(inner, V, [(0, 0, 0.050), mid(p), mid(w)], (0, 0, 1))
    B.ball(M('plain', '#7a4420', 0.35), F, 0.165, y + 0.046, 0.055, 0.056, 14, 8, 0.86)       # chestnut
    B.ball(M('plain', '#d9b679', 0.8), F, 0.165, y + 0.022, 0.055, 0.050, 12, 6, 0.6)
    B.ball(M('plain', '#dd6a1c', 0.3), F, 0.200, y + 0.046, -0.085, 0.060, 16, 8, 0.78)       # persimmon
    for i in range(4):
        V = F.at(0.200, y + 0.091, -0.085, yaw=math.tau * i / 4 + 0.4)
        B.poly(M('plain', '#5e6b2c', 0.7), V, [(0, 0.004, 0), (0.018, 0.0, 0.020), (0, -0.004, 0.040), (-0.018, 0.0, 0.020)], (0, 1, 0.1))
    B.tube(CANE, F, [(-0.25, y + 0.008, 0.155), (0.06, y + 0.008, 0.166)], 0.006, 5, caps=True)


def dango(B, F):
    """Rice dumplings on skewers under a glaze of soy and sugar, on a dish of dark clay."""
    B.lathe(M('plain', '#3c3a36', 0.42), F, [(0.0, 0.0), (0.120, 0.0), (0.130, 0.012), (0.235, 0.030), (0.272, 0.052), (0.276, 0.060), (0.266, 0.062), (0.225, 0.042), (0.120, 0.026), (0.0, 0.024)], seg=26, hard=60)
    glaze, char = M('plain', '#b4691f', 0.10), M('plain', '#7c3d12', 0.14)
    for j, (z, a) in enumerate(((-0.095, 0.12), (0.0, -0.05), (0.095, 0.08))):
        V = F.at(0.0, 0.030, z, yaw=a)
        for i in range(4):
            B.ball(glaze, V, -0.135 + 0.082 * i, 0.044, 0, 0.0445, 12, 7, 0.92)
            B.ball(char, V, -0.135 + 0.082 * i, 0.0655, 0.006, 0.0255, 8, 4, 0.9)
        B.tube(CANE, V, [(-0.19, 0.046, 0), (0.335, 0.052, 0)], 0.0058, 5, caps=True)


def ware():
    """What stands on the four tables: a red tray with the pot and two cups; a tray of bent cedar for the dice; a bowl of green
    tea with its whisk and caddy; a small basket with a branch of maple. Sweets, or dumplings."""
    B = Build('corner', 9)
    r = random.Random(6)
    for q in range(4):
        a = q * math.pi / 2
        c = (math.sin(a) + math.cos(a)) * SIDE_D, (math.cos(a) - math.sin(a)) * SIDE_D
        F = X().at(c[0], FLOOR_Y + SIDE_T + 0.002, c[1], yaw=a)
        S = F.at(AT['side'][0], 0, AT['side'][1], yaw=0.35)
        (dango if q % 2 else sweets)(B, S)
        V = F.at(AT['service'][0], 0, AT['service'][1])
        if q == 1:
            R_ = 0.46
            B.lathe(SHU, V, [(R_ * 0.90, 0.0), (R_ * 0.95, 0.004), (R_ * 1.0, 0.030)], seg=40)
            B.lathe(LACQ, V, [(R_ * 1.0, 0.030)] + round_(R_ * 0.992, 0.038, 0.009, -60, 180, 5) + [(R_ * 0.970, 0.032)], seg=40)
            B.lathe(SHU, V, [(R_ * 0.970, 0.032), (R_ * 0.935, 0.016), (0.0, 0.016)], seg=40)
            pot(B, F.at(POT_AT[0], 0.016, POT_AT[1], yaw=POT_TURN))
            for dz in (-0.17, 0.17):
                cup(B, V, -0.29, 0.016, dz)
        elif q == 2:
            # Bent cedar, sewn with a strip of cherry bark, felt the colour of moss in it.
            D = F.at(AT['dice'][0] - 0.02, 0, AT['dice'][1])
            o, h = 0.425, 0.135
            B.lathe(CEDAR, D, [(o - 0.012, 0.0), (o, 0.010), (o, h - 0.006), (o - 0.006, h), (o - 0.020, h), (o - 0.026, h - 0.006), (o - 0.026, 0.016)], seg=40, hard=50)
            B.lathe(M('plain', '#4c5a34', 0.95), D, [(o - 0.024, 0.016), (0.0, 0.016)], seg=40)
            for i in range(5):
                t = 2.3 + 0.020 * i
                B.block(M('plain', '#5a2c1c', 0.6), D.at(o * math.cos(t), 0, o * math.sin(t), yaw=math.pi / 2 - t), -0.0045, 0.0045, 0.022 + 0.006 * (i % 2), h - 0.022, -0.002, 0.0035, 0.001, 'y', 'z-')
        elif q == 0:
            bowl(B, V, -0.10, 0.0, 0.10)
            whisk(B, V.at(0.17, 0.0, 0.17))
            caddy(B, V.at(0.13, 0.0, -0.13))
            U = V.at(-0.02, 0.196, 0.22, yaw=0.5)                          # the scoop, across the caddy's lid
            B.tube(CANE, V, curve([(0.20, 0.205, -0.30), (0.13, 0.208, -0.13), (0.075, 0.205, 0.02), (0.060, 0.215, 0.055)], 8), 0.0075, 5, caps=True)
        else:
            # A basket woven for one branch.
            weave = [M('plain', c, 0.6) for c in ('#7d5a34', '#5d3f22')]
            T = V.at(0.02, 0, 0.02)
            prof = [(0.105, 0.0), (0.128, 0.030), (0.140, 0.075), (0.130, 0.125), (0.100, 0.170), (0.084, 0.200), (0.092, 0.225)]
            for k in range(11):
                y = 0.012 + 0.020 * k
                rr = [p[0] + (n_[0] - p[0]) * (y - p[1]) / (n_[1] - p[1]) for p, n_ in zip(prof, prof[1:]) if p[1] <= y <= n_[1]][0]
                B.tube(weave[k % 2], T, [((rr + 0.0045 * (-1) ** (i + k)) * math.cos(math.tau * i / 22), y, (rr + 0.0045 * (-1) ** (i + k)) * math.sin(math.tau * i / 22)) for i in range(22)], 0.0112, 5, closed=True)
            B.lathe(M('plain', '#2c1d12', 0.9), T, [(0.082, 0.205), (0.0, 0.200)], seg=14)
            B.tube(weave[0], T, [(0.112 * math.cos(t), 0.205 + 0.235 * math.sin(t), 0) for t in (math.pi * i / 12 for i in range(13))], 0.010, 6)
            for yaw, w, h, n_ in ((0.5, 0.33, 0.62, 'eda'), (2.2, 0.28, 0.52, 'eda2')):
                u0, v0, u1, v1 = ART[n_]
                W = T.at(0, 0.185, 0, yaw=yaw)
                for i in range(2):
                    for j in range(3):
                        g = [(-w + w * (i + di), h * (j + dj) / 3) for di, dj in ((0, 0), (1, 0), (1, 1), (0, 1))]
                        B.poly(M('paint', '#ffffff', 0.7), W, [(x, y_, 0.10 * (y_ / h) ** 2) for x, y_ in g], (0, 0.35, 1), [(u0 + (u1 - u0) * (0.5 + 0.5 * x / w), v0 + (v1 - v0) * y_ / h) for x, y_ in g])
            for s in range(2):
                bowl(B, V, -0.33 + 0.02 * s, 0.0, -0.18 + 0.36 * s, False, (M('plain', '#6e2f1f', 0.36), RAKU)[s], 0.86)
    return B


# ------------------------------------------------------------ a lamp

def lamp():
    """An open umbrella of oiled paper: crimson, with the broad pale ring they call a snake's eye, its forty ribs drawn dark on
    the light inside it. Below, the struts that hold it open, wound with coloured silk."""
    B = Build('corner', 5)
    F = X()
    n, R_ = 40, 1.72
    fall = lambda t: (0.075 + (R_ - 0.075) * t, 1.02 - 0.62 * t - 0.30 * t ** 3.2)          # from the crown to the edge
    red, pale = '#e2331a', '#ffdca4'
    marks = [0.0, 0.10, 0.18, 0.30, 0.42, 0.52, 0.62, 0.72, 0.82, 0.92, 1.0]
    # The light stands low in the middle: the paper is brightest over it, and between the ribs.
    lit = lambda t, k: (1.62 - 0.98 * t ** 1.15) * (1.06 if k else 0.80)

    def paper(m, P, n_, dim):
        at = len(B.fin)
        B.poly(m, F, P, n_)
        for j in range(at, len(B.fin)):
            x, y, z = B.pos[j]
            t = (math.hypot(x, z) - 0.075) / (R_ - 0.075)
            w = math.atan2(z, x) / math.tau * n % 1.0
            B.fin[j] = (*B.fin[j][:2], lit(min(1.0, max(0.0, t)), 0.25 < w < 0.75) * dim)
    for i in range(n):
        a0 = math.tau * i / n
        for h in (0, 1):
            b0, b1 = math.tau * (i + h / 2) / n, math.tau * (i + (h + 1) / 2) / n
            am = (b0 + b1) / 2
            for t0, t1 in zip(marks, marks[1:]):
                (r0, y0), (r1, y1) = fall(t0), fall(t1)
                ring = 0.42 <= t0 < 0.72
                P = [(r1 * math.cos(b0), y1, r1 * math.sin(b0)), (r0 * math.cos(b0), y0, r0 * math.sin(b0)), (r0 * math.cos(b1), y0, r0 * math.sin(b1)), (r1 * math.cos(b1), y1, r1 * math.sin(b1))]
                s = Vector((math.cos(am) * (y0 - y1), r1 - r0, math.sin(am) * (y0 - y1))).normalized()
                g = M('glow', pale if ring else red, emit=1.0)
                if t0 < 0.10:
                    B.poly(M('plain', '#1a0f0d', 0.3), F, P, tuple(s))
                else:
                    paper(g, P, tuple(s), 0.84 if ring else 0.98)
                paper(g, [(x, y - 0.012, z) for x, y, z in P][::-1], tuple(-s), 1.0)
        # a rib over the paper, thin as a brush line, and the split bamboo under it
        c, s = math.cos(a0), math.sin(a0)
        for t0, t1 in zip(marks[1:-1:2], marks[3::2] + [1.0]):
            (r0, y0), (r1, y1) = fall(t0), fall(t1)
            k = 0.0075
            q = [(r1 * c - k * s, y1 + 0.005, r1 * s + k * c), (r0 * c - k * s, y0 + 0.005, r0 * s + k * c), (r0 * c + k * s, y0 + 0.005, r0 * s - k * c), (r1 * c + k * s, y1 + 0.005, r1 * s - k * c)]
            nn = Vector((c * (y0 - y1), r1 - r0, s * (y0 - y1))).normalized()
            B.poly(M('glow', '#6e160b', emit=0.62), F, q[::-1], tuple(nn))
            d = 0.030
            u = [(x, y - 0.016, z) for x, y, z in q]
            v = [(x, y - 0.016 - d, z) for x, y, z in q]
            B.poly(CANE, F, [v[0], v[1], v[2], v[3]], tuple(-nn))
            B.poly(CANE, F, [u[0], u[1], v[1], v[0]], (-s, 0, c))
            B.poly(CANE, F, [u[3], u[2], v[2], v[3]], (s, 0, -c))
        r1, y1 = fall(1.0)
        B.ball(LACQ, F, r1 * c, y1 - 0.012, r1 * s, 0.020, 6, 4)
        # its strut
        (rm, ym) = fall(0.56)
        p, q = Vector((0.105 * c, -0.060, 0.105 * s)), Vector((rm * c, ym - 0.046, rm * s))
        o = Vector((-s, 0, c)) * 0.0062
        up = Vector((0, 0.020, 0))
        for e_, nn in ((o, (-s, 0, c)), (-o, (s, 0, -c))):
            B.poly(CANE, F, [tuple(p + e_), tuple(q + e_), tuple(q + e_ + up), tuple(p + e_ + up)], nn)
        B.poly(CANE, F, [tuple(p - o), tuple(p + o), tuple(q + o), tuple(q - o)], (0, -1, 0))
    edge = fall(1.0)
    B.tube(M('plain', '#5a1a10', 0.5), F, [(edge[0] * math.cos(t), edge[1] - 0.004, edge[0] * math.sin(t)) for t in (math.tau * i / n for i in range(n))], 0.011, 5, closed=True)
    for j, (t, c) in enumerate(((0.30, '#d9a441'), (0.36, '#e9dcc0'), (0.42, '#2f6f6a'), (0.48, '#d9a441'), (0.54, '#b52a1c'))):
        # silk wound from strut to strut
        k = t / 0.56
        r_, y_ = 0.105 + (fall(0.56)[0] - 0.105) * k, -0.060 + (fall(0.56)[1] - 0.046 + 0.060) * k
        B.tube(M('plain', c, 0.7), F, [(r_ * math.cos(a), y_ - 0.004 + 0.012 * (i % 2), r_ * math.sin(a)) for i, a in enumerate(math.tau * i / (2 * n) for i in range(2 * n))], 0.0085, 4, closed=True)
    # The crown: lacquered paper tied down with cord; the shaft, black, a gold ferrule, silk under it.
    B.lathe(LACQ, F, [(0.215, 0.965), (0.175, 1.010), (0.095, 1.045), (0.060, 1.085), (0.055, 1.150), (0.0, 1.160)], seg=20, hard=60)
    for y, k in ((1.030, 0.118), (1.052, 0.094)):
        B.tube(GOLD, F, [(k * math.cos(t), y, k * math.sin(t)) for t in (math.tau * i / 20 for i in range(20))], 0.010, 5, closed=True)
    B.lathe(LACQ, F, [(0.112, -0.100), (0.122, -0.085), (0.122, -0.040), (0.105, -0.020), (0.042, 0.010)], seg=20, hard=50)
    B.lathe(GOLD, F, [(0.1225, -0.074), (0.1270, -0.066), (0.1225, -0.058)], seg=20)
    B.lathe(LACQ, F, [(0.0, -0.110), (0.112, -0.100)], seg=20)
    horn(B, LACQ, F, [(0, -0.50, 0), (0, -0.09, 0)], (0.036, 0.040), 12, 2)
    B.lathe(GOLD, F, [(0.0, -0.640), (0.020, -0.632), (0.034, -0.600), (0.026, -0.570), (0.046, -0.545), (0.046, -0.500), (0.038, -0.490)], seg=14, hard=60)
    tassel(B, CORD, F, 0, -0.650, 0, 1.25)
    B.tube(CORD, F, [(0, 1.14, 0), (0, 3.72, 0)], 0.028, 7)
    B.lathe(GOLD, F, [(0.0, 3.28), (0.085, 3.30), (0.15, 3.36), (0.17, 3.44), (0.17, 3.50)], seg=18)
    return B


SET = dict(chair=chair, side=side, ware=ware, lamp=lamp)
# What the game must know of each: joinery throws shadows, and where the tea pours from (furniture.ts).
SAYS = dict(chair=dict(solid=True), ware=dict(spout=[round(v, 3) for v in (POT_AT[0] + POT_TIP[0] * math.cos(POT_TURN), FLOOR_Y + SIDE_T + 0.018 + POT_TIP[1], POT_AT[1] - POT_TIP[0] * math.sin(POT_TURN))]))
