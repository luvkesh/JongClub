"""The haveli's own furniture (see lit_set.py): a chair turned and lacquered the way they do it in Sankheda, with a
block-printed cushion; an eight-sided table of inlaid marble on a pierced teak stand; brass trays with tea in Jaipur's
blue pottery, laddus and marigolds; and the ring of glass bells that hangs over the table.
"""
import math
import random

import numpy as np
from mathutils import Vector

import haveli_art
from lit_kit import FLOOR_Y, M, X, Build
from lit_parts import FLAME, blooms, hundi, little, petals, reveal, ring
from lit_rooms import BRASS, cyma, round_
from lit_set import AT, SIDE_D, SIDE_T, along, between, corners, curve, nail

ART = haveli_art.layout()[1]
RED = M('plain', '#7d1320', 0.2)
WINE = M('plain', '#430a13', 0.2)
AMBER = M('plain', '#c9641c', 0.22)
GREEN = M('plain', '#17594a', 0.22)
GOLD = M('plain', '#e3b158', 0.3, 1.0)
MARBLE = M('pale', '#fff9f0')
EDGE = M('pale', '#f2e6d6')
INLAY = M('paint', '#ffffff', 0.16)
TEAK = M('walnut', '#b58f74', 0.9)
TEAK2 = M('walnut', '#7f6150', 0.95)
VELVET = M('cloth', '#8e1f33', 1.0)
DARK = M('plain', '#0d1512', 0.16)
POTTERY = M('art', rough=0.12)
WHITE = M('plain', '#f6f3e9', 0.12)
COBALT = M('plain', '#1f3f9e', 0.1)
TURQUOISE = M('plain', '#1f9aa6', 0.1)
CHAI = M('plain', '#a9683a', 0.12)
MARIGOLD = ('#f29a1c', '#f7b531', '#e8781a')


class Bench:
    """Enough of a Room for the parts of lit_parts.py: the game lights furniture itself, so lamps are left out."""

    def __init__(self, B):
        self.P = self.S = B
        self.rnd = random.Random(3)

    def lamp(self, *a):
        pass

    def halo(self, *a):
        pass


def turned(B, F, path, bits, seg=12):
    """Turned work along a line, straight or bent. Each bit is (length, radii at even steps along it, finish)."""
    P = [Vector(p) for p in path]
    run = [0.0]
    for a, b in zip(P, P[1:]):
        run.append(run[-1] + (b - a).length)
    k = run[-1] / sum(b[0] for b in bits)

    def at(s):
        i = max(0, min(len(P) - 2, int(np.searchsorted(run, s, 'right')) - 1))
        t = (s - run[i]) / max(1e-9, run[i + 1] - run[i])
        a = (P[i] - P[i - 1]).normalized() if i else (P[1] - P[0]).normalized()
        b = (P[i + 1] - P[i]).normalized()
        c = (P[i + 2] - P[i + 1]).normalized() if i < len(P) - 2 else b
        return P[i].lerp(P[i + 1], t), (a.lerp(b, min(1, 0.5 + t)) if t < 0.5 else b.lerp(c, t - 0.5)).normalized()
    s0 = 0.0
    for ln, radii, m in bits:
        ln *= k
        n = len(radii) - 1
        rows = []
        for i, r in enumerate(radii):
            o, t = at(s0 + ln * i / n)
            u = t.cross(Vector((0, 0, 1)) if abs(t.z) < 0.8 else Vector((1, 0, 0))).normalized()
            v = t.cross(u)
            lean = (radii[min(i + 1, n)] - radii[max(i - 1, 0)]) / (ln / n * (min(i + 1, n) - max(i - 1, 0)))
            rows.append([(o + (u * math.cos(a) + v * math.sin(a)) * r, u * math.cos(a) + v * math.sin(a) - t * lean) for a in (2 * math.pi * j / seg for j in range(seg))])
        for p, q in zip(rows, rows[1:]):
            for j in range(seg):
                e = (j + 1) % seg
                B.poly(m, F, [p[j][0], p[e][0], q[e][0], q[j][0]], [p[j][1], p[e][1], q[e][1], q[j][1]])
        s0 += ln


def bead(w, r, m, k=0.62):
    return (w, [r * k, r, r * k], m)


def bands(r, m=GOLD, a=AMBER, b=GREEN):
    """The turner's cluster of rings: gold, colour, gold, colour, gold."""
    return [bead(0.018, r * 1.1, m), bead(0.034, r * 1.22, a), bead(0.018, r * 1.12, m), bead(0.034, r * 1.22, b), bead(0.018, r * 1.1, m)]


def chair():
    B = Build('corner', 21)
    F = X()
    line = curve([(0, y, z) for y, z in ((0.0, 0.62), (0.5, 0.53), (0.95, 0.475), (1.25, 0.485), (1.8, 0.56), (2.36, 0.67))], 20)
    ys, zs = [p.y for p in line], [p.z for p in line]
    back = lambda y: float(np.interp(y, ys, zs))
    for sx in (-1, 1):
        post = [(sx * 0.56, p.y, p.z) for p in line]
        turned(B, F, post, [(0.09, [0.036, 0.044, 0.044], BRASS), (0.34, [0.036, 0.05, 0.054], RED), *bands(0.05), (0.26, [0.05, 0.056, 0.05], WINE), bead(0.05, 0.068, GOLD), (0.16, [0.06, 0.063, 0.06], RED), bead(0.05, 0.068, GOLD),
                            (0.22, [0.044, 0.05, 0.046], WINE), *bands(0.046), (0.40, [0.044, 0.05, 0.043], RED), *bands(0.043), (0.24, [0.04, 0.047, 0.044], WINE), bead(0.04, 0.058, GOLD), (0.06, [0.036, 0.042, 0.036], RED)], 9)
        # a gilt lotus bud on top
        T = F.at(sx * 0.56, line[-1].y, line[-1].z, pitch=-0.16)
        B.lathe(GOLD, T, [(0.036, 0.0), (0.05, 0.012), (0.036, 0.026), (0.062, 0.06), (0.07, 0.095), (0.055, 0.135), (0.024, 0.17), (0.012, 0.19), (0.016, 0.2), (0.0, 0.215)], seg=9)
        petals(B, GOLD, T, 0, 0.026, 0, 0.05, 0.1, 8, 0.25, 1.0, k=2)
        # the front legs swell like a vase
        turned(B, F, [(sx * 0.6, 0, -0.5), (sx * 0.6, 0.87, -0.5)], [(0.085, [0.034, 0.045, 0.043], BRASS), (0.20, [0.036, 0.05, 0.057], RED), *bands(0.055), (0.30, [0.05, 0.078, 0.088, 0.082, 0.06, 0.046], WINE), *bands(0.05), (0.07, [0.052, 0.062, 0.066], RED)], 11)
        B.block(RED, F, sx * 0.6 - 0.07, sx * 0.6 + 0.07, 0.86, 1.035, -0.57, -0.43, 0.014, 'y')
        B.lathe(GOLD, F.at(sx * 0.6, 0.947, -0.57, pitch=-math.pi / 2), [(0.05, 0.0), (0.05, 0.008), (0.03, 0.016), (0.018, 0.012), (0.0, 0.022)], seg=12)
        # stretchers
        turned(B, F, [(sx * 0.6, 0.34, -0.46), (sx * 0.57, 0.38, back(0.38) - 0.04)], [(0.3, [0.018, 0.024, 0.026], RED), *bands(0.026), (0.3, [0.026, 0.024, 0.018], RED)], 6)
    turned(B, F, [(-0.58, 0.36, 0.02), (0.58, 0.36, 0.02)], [(0.34, [0.018, 0.026, 0.026], RED), *bands(0.026), (0.12, [0.024, 0.032, 0.024], WINE), *bands(0.026), (0.34, [0.026, 0.026, 0.018], RED)], 6)
    # The back: two turned rails with a row of spindles between them, a gilt-edged crest over it.
    lo, hi = 1.36, 2.2
    for y, r in ((lo, 0.034), (hi, 0.036)):
        turned(B, F, [(-0.53, y, back(y)), (0.53, y, back(y))], [(0.06, [r * 0.8, r], GOLD), (0.30, [r, r * 1.1, r], RED), *bands(r), (0.22, [r, r * 1.12, r], WINE), *bands(r), (0.30, [r, r * 1.1, r], RED), (0.06, [r, r * 0.8], GOLD)], 8)
    n = 7
    for i in range(n):
        x = -0.45 + 0.9 * i / (n - 1)
        c = (WINE, RED)[i % 2]
        turned(B, F, [(x, lo + 0.02, back(lo + 0.02)), (x, (lo + hi) / 2, back((lo + hi) / 2)), (x, hi - 0.02, back(hi - 0.02))],
               [(0.05, [0.012, 0.014], GOLD), (0.20, [0.013, 0.019, 0.022, 0.017], c), bead(0.018, 0.024, GOLD), bead(0.03, 0.029, GREEN if i % 2 else AMBER), bead(0.018, 0.024, GOLD), (0.20, [0.017, 0.022, 0.019, 0.013], c), (0.05, [0.014, 0.012], GOLD)], 6)
    T = F.at(0, 2.235, back(2.235), pitch=0.17)
    crest = lambda x: 0.045 + 0.17 * max(0.0, math.cos(math.pi * x)) ** 1.6 + 0.022 * abs(math.sin(math.pi * 7 * (x + 0.5)))
    arch = [(-0.5, 0.0)] + [(x, crest(x)) for x in (-0.5 + i / 42 for i in range(43))] + [(0.5, 0.0)]
    for s, z in ((1, 0.024), (-1, -0.024)):
        B.face(RED, T, arch[::s], z, n=(0, 0, s))
    for a, b in zip(arch, arch[1:]):
        d = Vector((b[0] - a[0], b[1] - a[1])).normalized()
        q = (-d.y, d.x, 0)
        B.poly(GOLD, T, [(*a, 0.03), (*b, 0.03), (*b, -0.03), (*a, -0.03)], q)
        for s in (1, -1):
            B.poly(GOLD, T, [(*a, 0.03 * s), (*b, 0.03 * s), (b[0] - q[0] * 0.022, b[1] - q[1] * 0.022, 0.03 * s), (a[0] - q[0] * 0.022, a[1] - q[1] * 0.022, 0.03 * s)], (0, 0, s))
    B.quad(GOLD, T, (0.5, 0, -0.03), (-0.5, 0, -0.03), (-0.5, 0, 0.03), (0.5, 0, 0.03), 'x', (0, -1, 0))
    for s in (1, -1):                                                   # a gilt flower in the middle, a bud to each side
        for x, y, r in ((0, 0.127, 0.07), (-0.2, 0.085, 0.042), (0.2, 0.085, 0.042)):
            for i in range(8):
                a = math.pi / 4 * i
                P = [(x + r * 0.22 * math.cos(a), y + r * 0.22 * math.sin(a)), (x + r * 0.7 * math.cos(a - 0.3), y + r * 0.7 * math.sin(a - 0.3)), (x + r * math.cos(a), y + r * math.sin(a)), (x + r * 0.7 * math.cos(a + 0.3), y + r * 0.7 * math.sin(a + 0.3))]
                B.poly(GOLD if x == 0 else AMBER, T, [(*p, s * (0.034 if k in (1, 3) else 0.026)) for k, p in enumerate(P)], (0, 0, s))
            B.ball(GREEN if x == 0 else GOLD, T, x, y, s * 0.026, r * 0.24, 8, 5)
    # The seat: a lacquered rail edged in gold, a corded cushion in block print, and another against the back.
    rail = [(-0.05, 0.86), (-0.012, 0.86)] + round_(-0.012, 0.876, 0.016, -90, 90, 4) + [(-0.01, 0.895), (-0.01, 0.99)] + round_(-0.012, 1.012, 0.02, -90, 90, 4) + [(-0.06, 1.03)]
    sides = {'back': ((-0.56, 0.45), (0.56, 0.45), 0.07, 0.07), 'right': ((0.56, 0.45), (0.655, -0.555), 0.08, 0.075), 'front': ((0.655, -0.555), (-0.655, -0.555), 0.14, 0.14), 'left': ((-0.655, -0.555), (-0.56, 0.45), 0.075, 0.08)}
    for a, b, ga, gb in sides.values():
        w = between(a, b, ga, gb)
        B.run(RED, F, rail[4:-6], w)
        B.run(GOLD, F, rail[:5], w)
        B.run(GOLD, F, rail[-6:], w)
        pts = along([w[0], w[-1]], 0.115)
        for i, (p, t) in enumerate(pts[1:-1]):
            o = (-t.y, 0, t.x)
            nail(B, F, (p.x + o[0] * -0.01, 0.942, p.y + o[2] * -0.01), o, 0.024 if i % 2 else 0.014)
    seat = corners([(-0.57, 0.46), (0.57, 0.46), (0.66, -0.565), (-0.66, -0.565)], 0.1, 5)
    dome = [(0.0, 0.205), (0.3, 0.2), (0.55, 0.19), (0.75, 0.172), (0.88, 0.148), (0.95, 0.122), (0.985, 0.095), (1.0, 0.07), (0.995, 0.03), (0.985, 0.0)]
    printed(B, F, seat, dome, 1.032, 'madder')
    edge = corners([(-0.568, 0.458), (0.568, 0.458), (0.658, -0.563), (-0.658, -0.563)], 0.1, 5)
    B.tube(GOLD, F, [(p.x, 1.1, p.y) for p in edge], 0.0135, 6, closed=True)
    T = F.at(0, 1.72, back(1.72) - 0.055, pitch=-0.115, yaw=math.pi)
    quilt(B, T, 0.88, 0.6, 'indigo', 0.075)
    return B


def printed(B, F, outline, rings, y0, name):
    """A cushion of printed cotton: the picture lies flat over its top and hangs down its sides."""
    u0, v0, u1, v1 = ART[name]
    n = len(outline)
    mid = Vector((sum(p[0] for p in outline) / n, sum(p[1] for p in outline) / n))
    off = [Vector(p) - mid for p in outline]
    wide = max(abs(o.x) for o in off) * 1.12, max(abs(o.y) for o in off) * 1.12
    pt = lambda i, k: Vector((mid.x + off[i].x * rings[k][0], y0 + rings[k][1], mid.y + off[i].y * rings[k][0]))
    drop = lambda k: rings[k][0] if k == 0 or rings[k][1] > 0.13 else 0.93 + (0.13 - rings[k][1]) * 1.2
    uv = lambda i, k: (u0 + (u1 - u0) * (0.5 + 0.5 * off[i].x * drop(k) / wide[0]), v0 + (v1 - v0) * (0.5 - 0.5 * off[i].y * drop(k) / wide[1]))
    G = [[pt(i, k) for i in range(n)] for k in range(len(rings))]

    def nrm(i, k):
        if k == 0:
            return Vector((0, 1, 0))
        q = (G[k][(i + 1) % n] - G[k][i - 1]).cross(G[min(k + 1, len(rings) - 1)][i] - G[max(k - 1, 0)][i])
        return (q if q.dot(Vector((off[i].x, 0.5, off[i].y))) > 0 else -q).normalized()
    m = M('art', rough=0.92)
    for k in range(len(rings) - 1):
        for i in range(n):
            j = (i + 1) % n
            ix = [(i, k), (j, k), (j, k + 1), (i, k + 1)] if k else [(i, 0), (j, 1), (i, 1)]
            B.poly(m, F, [G[b][a] for a, b in ix], [nrm(a, b) for a, b in ix], [uv(a, b) for a, b in ix])


def quilt(B, T, w, h, name, puff):
    """A flat back cushion facing +z, corded in gold, plain behind."""
    u0, v0, u1, v1 = ART[name]

    def at(u, v, s):
        a, b = u * 2 - 1, v * 2 - 1
        k = max(0.0, (1 - abs(a) ** 5) * (1 - abs(b) ** 5)) ** 0.5
        return Vector((a * w / 2, b * h / 2, puff * k if s > 0 else -0.02 * k))
    for s, q, m in ((1, 10, M('art', rough=0.92)), (-1, 5, M('plain', '#26345e', 0.95))):
        G = [[at(i / q, j / q, s) for i in range(q + 1)] for j in range(q + 1)]
        N = [[(G[j][min(i + 1, q)] - G[j][max(i - 1, 0)]).cross(G[min(j + 1, q)][i] - G[max(j - 1, 0)][i]) * s for i in range(q + 1)] for j in range(q + 1)]
        for j in range(q):
            for i in range(q):
                ix = ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))
                uv = [(u0 + (u1 - u0) * (0.02 + 0.96 * a / q), v0 + (v1 - v0) * (0.02 + 0.96 * b / q)) for a, b in ix]
                B.poly(m, T, [G[b][a] for a, b in ix], [N[b][a] for a, b in ix], uv)
    B.tube(GOLD, T, [(x, y, 0) for x, y in ((p[0], p[1]) for p in corners([(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)], 0.03, 3))], 0.013, 6, closed=True)


def octagon(r, y=0.0):
    """Corners of an eight-sided plan whose sides face the four walls, `r` from the middle to a corner."""
    return [(r * math.cos(math.pi / 4 * (i + 0.5)), y, r * math.sin(math.pi / 4 * (i + 0.5))) for i in range(8)]


def side():
    B = Build('corner', 33)
    F = X()
    T, R = SIDE_T, 1.2
    up = F.at(0, T, 0, pitch=-math.pi / 2)                 # its x and y lie on the table, its z points up
    # The marble: a moulded edge, and enough corners on top to carry the shade of what stands there.
    sq = [(x, z) for x, _, z in octagon(1.0)][::-1]
    ap = math.cos(math.pi / 8)
    prof = [(-0.12, T - 0.115), (-0.05, T - 0.115)] + cyma(-0.05, T - 0.115, 0.035, 0.035, 5) + round_(-0.03, T - 0.035, 0.032, -70, 90, 7)
    B.run(EDGE, F, prof, [(x * R, z * R) for x, z in sq], closed=True)
    turns, steps = 32, (0.0, 0.2, 0.4, 0.6, 0.8, 0.975)

    def rim(a, k):
        """A place on the top: `k` of the way out along the angle `a`."""
        f = (a + math.pi / 8) % (math.pi / 4) - math.pi / 8
        r = R * ap / math.cos(f) * k - (0.0 if k < 0.9 else 0.004)
        return r * math.cos(a), r * math.sin(a), 0.0
    for i in range(turns):
        a, b = 2 * math.pi * i / turns, 2 * math.pi * (i + 1) / turns
        for k0, k1 in zip(steps, steps[1:]):
            P = [rim(a, k1), rim(b, k1)] + ([rim(b, k0), rim(a, k0)] if k0 else [(0, 0, 0)])
            B.poly(MARBLE, up, P, (0, 0, 1), [(p[0] + 5.3, p[1] + 2.9) for p in P])
    # The inlay: a star in the middle, a scroll along each side between two fine lines.
    lay = lambda name, P, uv: B.poly(INLAY, up, P, (0, 0, 1), [(ART[name][0] + (ART[name][2] - ART[name][0]) * u, ART[name][1] + (ART[name][3] - ART[name][1]) * v) for u, v in uv])
    s = 0.40
    lay('star', [(-s, -s, 0.0015), (s, -s, 0.0015), (s, s, 0.0015), (-s, s, 0.0015)], [(0, 0), (1, 0), (1, 1), (0, 1)])
    for i in range(8):
        a = math.pi / 4 * i
        ca, sa = math.cos(a), math.sin(a)
        put = lambda r, t, z=0.0015: (r * ca - t * sa, r * sa + t * ca, z)
        for r0, r1, m in ((0.885, 0.895, DARK), (1.052, 1.064, DARK), (0.862, 0.868, GOLD)):
            h0, h1 = r0 * math.tan(math.pi / 8), r1 * math.tan(math.pi / 8)
            B.poly(m, up, [put(r0, -h0), put(r1, -h1), put(r1, h1), put(r0, h0)], (0, 0, 1))
        h = 0.895 * math.tan(math.pi / 8) - 0.02
        lay('vine', [put(0.905, h), put(0.905, -h), put(1.042, -h), put(1.042, h)], [(0, 1), (1, 1), (1, 0), (0, 0)])
        # a small star of green stone in each corner between two scrolls
        b = a + math.pi / 8
        r = 0.974 / ap
        c = Vector((r * math.cos(b), r * math.sin(b), 0.0015))
        for q in range(2):
            B.poly(GREEN if q else GOLD, up, [c + Vector((math.cos(b + math.pi / 2 * j + q * math.pi / 4), math.sin(b + math.pi / 2 * j + q * math.pi / 4), q * 0.0004)) * (0.036 - 0.004 * q) for j in range(4)], (0, 0, 1))
    # The stand: eight pierced sides under a carved band, each a cusped arch, on brass feet.
    r = 0.9
    w = r * math.sin(math.pi / 8)
    top = T - 0.115
    B.run(TEAK, F, [(-0.08, 0.05), (0.03, 0.05), (0.045, 0.065), (0.045, 0.1), (0.02, 0.135), (0.0, 0.15)], [(x * r, z * r) for x, z in sq], closed=True)
    B.run(TEAK, F, [(0.0, top - 0.2), (0.025, top - 0.18), (0.03, top - 0.15), (0.03, top - 0.06), (0.09, top - 0.005), (0.09, top)], [(x * r, z * r) for x, z in sq], closed=True)
    B.run(BRASS, F, round_(0.03, top - 0.165, 0.011, -90, 90, 4), [(x * r, z * r) for x, z in sq], closed=True)
    for i in range(8):
        a = math.pi / 4 * i
        E = F.at(r * ap * math.sin(a), 0, r * ap * math.cos(a), yaw=a)
        door = little(0, 0.15, w * 1.42, 0.5, 0.27, n=5)
        B.face(TEAK, E, [(-w, 0.14), (w, 0.14), (w, top - 0.19), (-w, top - 0.19)], holes=[ring(door, 0.022)], grain='y')
        reveal(B, TEAK, E, door, 0.0, -0.07, 0.022, closed=True, em=GOLD)
        B.face(TEAK2, E, [(-w * 0.95, 0.14), (-w * 0.95, top), (w * 0.95, top), (w * 0.95, 0.14)], -0.07, holes=[door], n=(0, 0, -1), grain='y')
        for q in (-1, 1):                                    # a brass boss in each upper corner
            B.lathe(BRASS, E.at(q * w * 0.72, top - 0.27, 0.0, pitch=math.pi / 2), [(0.028, 0.0), (0.028, 0.006), (0.016, 0.014), (0.0, 0.02)], seg=7)
        x, z = r * 0.97 * math.sin(a + math.pi / 8), r * 0.97 * math.cos(a + math.pi / 8)
        B.lathe(BRASS, F, [(0.0, 0.0), (0.035, 0.0), (0.05, 0.02), (0.045, 0.042), (0.028, 0.055)], x, 0, z, 8)
        turned(B, F, [(x, 0.14, z), (x, top - 0.19, z)], [(0.1, [0.03, 0.026], BRASS), (0.7, [0.026, 0.033, 0.026], TEAK2), (0.1, [0.026, 0.03], BRASS)], 8)
    thali(B, F.at(AT['purse'][0] - 0.01, T, AT['purse'][1]), 0.86, 0.74, 0.07)
    return B


def thali(B, F, w, d, h):
    """A brass tray lined with velvet, its corners rounded and its lip beaded."""
    path = [(p.x, p.y) for p in corners([(-w / 2, d / 2), (w / 2, d / 2), (w / 2, -d / 2), (-w / 2, -d / 2)], 0.13, 5)]
    B.run(BRASS, F, [(-0.035, 0.0), (-0.03, 0.003), (-0.012, 0.03), (0.0, h - 0.012)] + round_(-0.004, h - 0.004, 0.009, -20, 200, 6) + [(-0.022, 0.03), (-0.045, 0.012)], path, closed=True)
    mid = (0.0, 0.0126, 0.0)
    for k0, k1, y in ((0.0, 0.5, 0.0126), (0.5, 0.925, 0.0126)):
        for a, b in zip(path, path[1:] + path[:1]):
            P = [(a[0] * k1, y, a[1] * k1), (b[0] * k1, y, b[1] * k1)] + ([(b[0] * k0, y, b[1] * k0), (a[0] * k0, y, a[1] * k0)] if k0 else [mid])
            B.poly(VELVET, F, P, (0, 1, 0), [(p[0] * 1.6 + 1.3, p[2] * 1.6 + 0.6) for p in P])


def disc(B, F, m, r0, r1, y, n=36, uvk=1.6):
    for i in range(n):
        a, b = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n
        P = [(r1 * math.cos(a), y, r1 * math.sin(a)), (r1 * math.cos(b), y, r1 * math.sin(b))] + ([(r0 * math.cos(b), y, r0 * math.sin(b)), (r0 * math.cos(a), y, r0 * math.sin(a))] if r0 else [(0, y, 0)])
        B.poly(m, F, P, (0, 1, 0), [(p[0] * uvk + 0.7, p[2] * uvk + 2.2) for p in P])


def cup(B, F, x, y, z, over=False):
    """A tea bowl like the four the game puts at the seats (fineCup in sideTables.ts), or one turned over to dry."""
    k = 2.2
    T = F.at(x, y + (0.0486 * k if over else 0), z, pitch=math.pi if over else 0)
    prof = [(0.0, 0.004), (0.02, 0.003), (0.0215, 0), (0.0245, 0.0065), (0.028, 0.0085), (0.0375, 0.0165), (0.0428, 0.0275), (0.0448, 0.0385), (0.0453, 0.0415), (0.0464, 0.0475)]
    for (a, b), m in zip(zip(prof, prof[1:]), (WHITE, WHITE, WHITE, COBALT, TURQUOISE, TURQUOISE, WHITE, COBALT, WHITE)):
        B.lathe(m, T, [a, b], seg=14, k=k, hard=70)
    if not over:
        B.lathe(WHITE, T, [(0.0464, 0.0475), (0.0452, 0.0484), (0.0436, 0.037)], seg=14, k=k, hard=70)
        disc(B, T, CHAI, 0, 0.0434 * k, 0.0372 * k, 14)


POT_AT, POT_TURN, POT_TIP = (AT['service'][0] + 0.10, AT['service'][1] + 0.0), -math.pi / 2 + 0.5, (0.505, 0.365)


def teapot(B, F):
    """Blue pottery: painted flowers round its belly, a lid of petals, spout and handle in cobalt."""
    B.lathe(COBALT, F, [(0.0, 0.0), (0.125, 0.0), (0.14, 0.006), (0.145, 0.022), (0.155, 0.03)], seg=32, hard=60)
    B.lathe(POTTERY, F, [(0.155, 0.03), (0.225, 0.062), (0.275, 0.11), (0.298, 0.165), (0.294, 0.215), (0.262, 0.265), (0.205, 0.3), (0.168, 0.312)], seg=36, region=ART['pottery'], hard=80)
    B.lathe(COBALT, F, [(0.168, 0.312), (0.172, 0.322), (0.16, 0.33)], seg=32, hard=60)
    B.lathe(WHITE, F, [(0.16, 0.33), (0.14, 0.348), (0.095, 0.372), (0.05, 0.386), (0.026, 0.39)], seg=32, hard=80)
    for r, y, w, m in ((0.15, 0.339, 0.065, TURQUOISE), (0.098, 0.3705, 0.05, COBALT)):
        n = 12
        for i in range(n):                                    # painted petals on the lid, all pointing out from its knob
            a = 2 * math.pi * (i + (0.5 if m is COBALT else 0)) / n
            c, d = Vector((math.cos(a), 0, math.sin(a))), Vector((-math.sin(a), 0, math.cos(a)))
            f = r * math.pi / n * 0.86
            P = [c * r + Vector((0, y + 0.0025, 0)), c * (r - w * 0.45) + d * f + Vector((0, y + 0.02, 0)), c * (r - w) + Vector((0, y + 0.0315, 0)), c * (r - w * 0.45) - d * f + Vector((0, y + 0.02, 0))]
            B.poly(m, F, [tuple(p) for p in P], tuple(c * 0.5 + Vector((0, 1, 0))))
    B.lathe(COBALT, F, [(0.026, 0.388), (0.02, 0.402), (0.036, 0.422), (0.038, 0.44), (0.024, 0.456), (0.0, 0.462)], seg=14, hard=70)
    spout = curve([(0.262, 0.12, 0), (0.345, 0.155, 0), (0.42, 0.25, 0), (0.455, 0.33, 0), (*POT_TIP, 0)], 12)
    turned(B, F, spout, [(0.9, [0.07, 0.06, 0.047, 0.038, 0.032, 0.029, 0.031], COBALT), (0.06, [0.031, 0.036, 0.034], TURQUOISE)], 12)
    turned(B, F, curve([(-0.225, 0.285, 0), (-0.33, 0.33, 0), (-0.43, 0.29, 0), (-0.43, 0.19, 0), (-0.35, 0.115, 0), (-0.258, 0.1, 0)], 16), [(1.0, [0.022, 0.026, 0.028, 0.029, 0.029, 0.028, 0.026, 0.024, 0.022], COBALT)], 10)


def jar(B, F):
    """A lidded jar of the same ware, for cardamom."""
    B.lathe(COBALT, F, [(0.0, 0.0), (0.098, 0.0), (0.108, 0.006), (0.106, 0.018)], seg=28, hard=60)
    B.lathe(POTTERY, F, [(0.106, 0.018), (0.148, 0.075), (0.162, 0.14), (0.156, 0.2), (0.128, 0.245), (0.112, 0.258)], seg=32, region=ART['pottery'], hard=80)
    B.lathe(TURQUOISE, F, [(0.112, 0.258), (0.122, 0.266), (0.12, 0.278)], seg=28, hard=60)
    B.lathe(COBALT, F, [(0.12, 0.278), (0.104, 0.3), (0.062, 0.322), (0.024, 0.33)], seg=28, hard=80)
    B.lathe(GOLD, F, [(0.024, 0.328), (0.014, 0.342), (0.026, 0.358), (0.024, 0.374), (0.0, 0.386)], seg=12, hard=70)


def laddus(B, F, R):
    """Laddus heaped in a brass bowl: little balls of fried gram, their grains catching the light, silver leaf on the top."""
    B.lathe(BRASS, F, [(0.0, 0.0), (0.085, 0.0), (0.095, 0.012), (0.075, 0.03), (0.15, 0.052), (0.2, 0.09), (0.213, 0.098), (0.206, 0.104), (0.19, 0.092), (0.14, 0.062), (0.0, 0.05)], seg=32, hard=50)
    r = 0.064
    heap = [(0.0, 0.055 + r, 0.0)] + [(0.121 * math.cos(math.pi / 3 * i), 0.066 + r, 0.121 * math.sin(math.pi / 3 * i)) for i in range(6)]
    heap += [(0.07 * math.cos(2 * math.pi / 3 * i + 0.5), 0.162 + r, 0.07 * math.sin(2 * math.pi / 3 * i + 0.5)) for i in range(3)] + [(0.0, 0.26 + r, 0.0)]
    for x, y, z in heap:
        n, m, a0 = 11, 7, R.rnd.uniform(0, 1)
        at = lambda i, j: Vector((math.sin(math.pi * j / m) * math.cos(2 * math.pi * i / n + a0), -math.cos(math.pi * j / m), math.sin(math.pi * j / m) * math.sin(2 * math.pi * i / n + a0)))
        for j in range(1, m):
            for i in range(n):
                P = [at(i, j), at(i + 1, j), at(i + 1, j + 1), at(i, j + 1)] if j < m - 1 else [at(i, j), at(i + 1, j), at(i, m)]
                g = R.rnd.uniform(0.92, 1.06)
                d = Vector((R.rnd.uniform(-1, 1), R.rnd.uniform(-1, 1), R.rnd.uniform(-1, 1))) * 0.3
                B.poly(M('plain', (min(1, 0.94 * g), 0.56 * g, 0.13 * g), 0.7), F, [tuple(p * r + Vector((x, y, z))) for p in P], [tuple(p + d) for p in P])
    leaf = [(math.cos(2 * math.pi * i / 7) * w, math.sin(2 * math.pi * i / 7) * w) for i, w in enumerate((0.034, 0.026, 0.037, 0.024, 0.032, 0.028, 0.03))]
    drape = lambda u, v: (u, 0.26 + r + math.sqrt(max(0.0, (r + 0.0015) ** 2 - u * u - v * v)), v)
    for p, q in zip(leaf, leaf[1:] + leaf[:1]):
        B.poly(M('plain', '#f1f1f4', 0.22, 1.0), F, [drape(0, 0), drape(*p), drape(*q)], (0, 1, 0))


def ware():
    """What stands on the four tables: a brass salver with the teapot and two cups, a velvet-lined bowl for the dice, and
    on the other two a lotus stand of cups turned over, with marigolds round a little lamp. Sweets or cardamom on each."""
    B = Build('corner', 9)
    R = Bench(B)
    etched = M('plain', '#b98a3e', 0.52, 1.0)
    for q in range(4):
        a = q * math.pi / 2
        c = (math.sin(a) + math.cos(a)) * SIDE_D, (math.cos(a) - math.sin(a)) * SIDE_D
        F = X().at(c[0], FLOOR_Y + SIDE_T, c[1], yaw=a)
        S = F.at(AT['side'][0], 0, AT['side'][1])
        (jar(B, S) if q % 2 else laddus(B, S, R))
        if q == 1:
            V = F.at(AT['service'][0], 0, AT['service'][1])
            r = 0.52
            B.lathe(BRASS, V, [(r * 0.55, 0.0), (r * 0.62, 0.004), (r * 0.66, 0.022), (r * 0.92, 0.036), (r * 0.985, 0.062)] + round_(r * 0.985, 0.069, 0.009, -60, 180, 6) + [(r * 0.955, 0.052), (r * 0.93, 0.05)], seg=48)
            for r0, r1, m in ((0.0, 0.30, BRASS), (0.30, 0.42, etched), (0.42, 0.62, BRASS), (0.62, 0.84, etched), (0.84, 0.935, BRASS)):
                disc(B, V, m, r0 * r, r1 * r, 0.05, 48)
            teapot(B, F.at(POT_AT[0], 0.05, POT_AT[1], yaw=POT_TURN))
            for dz in (-0.17, 0.17):
                cup(B, V, -0.32, 0.05, dz)
        elif q == 2:
            V = F.at(AT['dice'][0], 0, AT['dice'][1])
            k = 1.45
            B.lathe(TEAK2, V, [(0.27 * k, 0.0), (0.29 * k, 0.004), (0.3 * k, 0.012), (0.322 * k, 0.034), (0.336 * k, 0.062)], seg=48)
            petals(B, BRASS, V, 0, 0.002, 0, 0.285 * k, 0.045, 24, 0.95, 1.0, k=2)
            B.lathe(BRASS, V, round_(0.331 * k, 0.07, 0.012, -40, 200, 7), seg=48)
            B.lathe(TEAK2, V, [(0.322 * k, 0.066), (0.3 * k, 0.024), (0.296 * k, 0.016)], seg=48)
            for r0, r1 in ((0, 0.15 * k), (0.15 * k, 0.297 * k)):
                disc(B, V, VELVET, r0, r1, 0.0155)
            B.lathe(GOLD, V, [(0.272 * k, 0.0168), (0.266 * k, 0.0168)], seg=48)
        else:
            V = F.at(AT['service'][0], 0, AT['service'][1])
            B.lathe(BRASS, V, [(0.2, 0.0), (0.21, 0.006), (0.18, 0.016), (0.235, 0.026)] + round_(0.272, 0.034, 0.0075, -80, 90, 5) + [(0.26, 0.04)], seg=36)
            petals(B, BRASS, V, 0, 0.004, 0, 0.2, 0.034, 20, 1.3, 1.0, k=2)
            disc(B, V, etched, 0.0, 0.17, 0.0398)
            disc(B, V, BRASS, 0.17, 0.262, 0.0398)
            for i in range(3):
                t = 2 * math.pi * i / 3
                cup(B, V, 0.13 * math.cos(t), 0.04, 0.13 * math.sin(t), True)
            # marigolds round a flame
            E = F.at(-0.03, 0, -0.84)
            for i in range(11):
                t = 2 * math.pi * i / 11
                blooms(R, E, 0.118 * math.cos(t), 0.02, 0.118 * math.sin(t), 0.024, 5, MARIGOLD, 0.021, '#3d6a34', 0.8, fine=(5, 3))
            B.lathe(BRASS, E, [(0.0, 0.0), (0.05, 0.0), (0.06, 0.012), (0.085, 0.05), (0.078, 0.048), (0.05, 0.028), (0.0, 0.026)], seg=16)
            B.ball(M('glow', FLAME, emit=6.0), E, 0, 0.086, 0, 0.015, 8, 6, 2.4)
    return B


def lamp():
    """A great glass bell in a ring of eight smaller ones, ruby, emerald, sapphire and amber, all on gilt chains. Its
    origin is where the game hangs a lamp: the light comes from just under it."""
    B = Build('corner', 5)
    R = Bench(B)
    F = X()
    hundi(R, F, 0, 0.42, 0, 0.66, 2.35, '#ffdcae', 0, 2.3, seg=30)
    r, y = 1.62, 0.98
    B.lathe(GOLD, F, [(r + 0.02, y - 0.06), (r + 0.045, y - 0.05), (r + 0.045, y + 0.05), (r + 0.02, y + 0.06), (r - 0.02, y + 0.06), (r - 0.045, y + 0.05), (r - 0.045, y - 0.05), (r - 0.02, y - 0.06), (r + 0.02, y - 0.06)], seg=64)
    petals(B, GOLD, F, 0, y + 0.05, 0, r, 0.15, 40, 0.3, 0.95, k=3)
    for e in (-0.02, 0.02):
        B.tube(RED if e < 0 else GREEN, F, [((r + 0.047) * math.cos(t), y + e, (r + 0.047) * math.sin(t)) for t in (2 * math.pi * i / 48 for i in range(48))], 0.011, 4, closed=True)
    glass = ('#ff3b4e', '#35d49a', '#5b8dff', '#ffb648')
    for i in range(8):
        a = math.pi / 4 * i + math.pi / 8
        x, z = r * math.cos(a), r * math.sin(a)
        hundi(R, F, x, y - 0.62, z, 0.22, 0.56, glass[i % 4], 0, 2.0, seg=12, rod=3)
        B.lathe(GOLD, F, [(0.0, -0.10), (0.02, -0.09), (0.035, -0.06), (0.05, 0.0), (0.035, 0.05), (0.0, 0.07)], x, y, z, 10)
        # chains up to the crown, and a swag of beads to the next bell
        b = a + math.pi / 4
        top = Vector((0.13 * math.cos(a), 2.62, 0.13 * math.sin(a)))
        foot = Vector((x, y + 0.06, z))
        n = 20
        for k in range(n):
            t = (k + 0.5) / n
            p = foot.lerp(top, t) - Vector((0, 0.16 * math.sin(math.pi * t), 0))
            B.ball(GOLD, F, *p, 0.023, 4, 3, 1.5)
        for k in range(1, 9):
            t = k / 9
            c = a + (b - a) * t
            p = Vector((r * math.cos(c), y - 0.07 - 0.26 * math.sin(math.pi * t), r * math.sin(c)))
            B.ball(M('plain', '#fff3dc', 0.12) if k % 2 else GOLD, F, *p, 0.028 if k % 2 else 0.018, 6 if k % 2 else 4, 4 if k % 2 else 3)
    # The crown and its stem.
    B.lathe(GOLD, F, [(0.0, 2.5), (0.06, 2.52), (0.13, 2.58), (0.17, 2.66), (0.13, 2.72), (0.07, 2.76), (0.1, 2.82), (0.06, 2.9), (0.03, 2.94), (0.024, 11.5)], seg=16, hard=50)
    petals(B, GOLD, F, 0, 2.62, 0, 0.13, 0.26, 12, 0.7, 1.1)
    return B


SET = dict(chair=chair, side=side, ware=ware, lamp=lamp)
# What the game must know of each: lacquer and gilding throw shadows, and where the teapot pours from (furniture.ts).
SAYS = dict(chair=dict(solid=True), ware=dict(spout=[round(v, 3) for v in (POT_AT[0] + POT_TIP[0] * math.cos(POT_TURN), FLOOR_Y + SIDE_T + 0.05 + POT_TIP[1], POT_AT[1] - POT_TIP[0] * math.sin(POT_TURN))]))
