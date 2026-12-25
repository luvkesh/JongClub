"""The tea house's own furniture (see lit_set.py): a rosewood chair with a round of marble in its back and a square tea
table to go with it, as tea houses in Hong Kong have had since they were new; on the tables white porcelain with a green
line, a steamer of prawn dumplings, egg tarts, a sprig of blossom; and over the big table a brass lamp of opal glass.
"""
import math

import numpy as np
from mathutils import Vector

import teahouse_art
from lit_kit import FLOOR_Y, M, X, Build
from lit_parts import blooms
from lit_rooms import BRASS, cyma, round_
from lit_set import AT, SIDE_D, SIDE_T, Bench, along, between, corners, curve, disc, dyed, nail, rrect, soft, sweep, turned

ART = teahouse_art.layout()[1]
ROSE = dyed('timber', '#6c3a24', 0.8)
ROSE2 = dyed('timber', '#4a2616', 0.85)
MARBLE = M('pale', '#fffbf4')
SEAT = dyed('cloth', '#2c6b50', 0.85)
PIPE = M('plain', '#b98a3e', 0.5)
PEARL = M('plain', '#efe6d6', 0.16)
WHITE = M('plain', '#f7f4ea', 0.1)
GREEN = M('plain', '#1f6a4c', 0.12)
CELADON = M('plain', '#a9cbb0', 0.1)
TEA = M('plain', '#8a4a16', 0.08)
BAMBOO = M('plain', '#cf9f55', 0.55)
BAMBOO2 = M('plain', '#a87434', 0.6)
LACQUER = M('plain', '#8c1a14', 0.14)
BLACK = M('plain', '#1c0f0b', 0.16)
GOLD = M('plain', '#e3b158', 0.3, 1.0)


def bars(B, m, T, lines, w=0.017, d=0.02, b=0.005):
    """Fretwork: a square bar along each line (x0, y0, x1, y1), which runs straight up or across."""
    for x0, y0, x1, y1 in lines:
        if abs(x1 - x0) > abs(y1 - y0):
            B.block(m, T, min(x0, x1), max(x0, x1), y0 - w, y0 + w, -d, d, b, 'x', 'x-x+')
        else:
            B.block(m, T, x0 - w, x0 + w, min(y0, y1), max(y0, y1), -d, d, b, 'y', 'y-y+')


def square_leg(B, F, x, z, top, w, foot=0.03):
    """A square leg that ends in a hoof turned in toward the middle."""
    sx, sz = (1 if x < 0 else -1), (1 if z < 0 else -1)
    rows = [(0.0, 1.10, 1.0), (0.03, 1.26, 1.0), (0.07, 1.22, 0.72), (0.13, 1.0, 0.24), (0.20, 0.92, 0.0), (top * 0.55, 0.92, 0.0), (top, 1.04, 0.0)]
    sweep(B, ROSE, F, rrect(w, w, w * 0.2, 2), [(Vector((x + sx * foot * o, y, z + sz * foot * o)), Vector((1, 0, 0)), Vector((0, 0, -1)), (k, k)) for y, k, o in rows])


def chair():
    B = Build('corner', 21)
    F = X()
    line = curve([(0, y, z) for y, z in ((0.0, 0.62), (0.5, 0.53), (0.95, 0.475), (1.25, 0.485), (1.8, 0.565), (2.38, 0.67))], 18)
    ys, zs = [p.y for p in line], [p.z for p in line]
    back = lambda y: float(np.interp(y, ys, zs))
    for sx in (-1, 1):
        fr = []
        for i, p in enumerate(line):
            t = (line[min(i + 1, 18)] - line[max(i - 1, 0)]).normalized()
            k = float(np.interp(p.y, (0, 0.9, 1.3, 2.38), (0.92, 1.0, 1.0, 0.80)))
            fr.append((Vector((sx * 0.55, p.y, p.z)), Vector((1, 0, 0)), Vector((1, 0, 0)).cross(t), (k, k)))
        sweep(B, ROSE, F, rrect(0.092, 0.092, 0.022, 2), fr)
        square_leg(B, F, sx * 0.6, -0.5, 1.0, 0.094)
        a, b = Vector((sx * 0.6, 0.30, -0.46)), Vector((sx * 0.555, 0.30, back(0.30) - 0.04))          # low rails from leg to leg
        sweep(B, ROSE, F, rrect(0.05, 0.064, 0.012, 2), [(a.lerp(b, t), Vector((1, 0, 0)), Vector((0, 1, 0)), (1, 1)) for t in (0, 0.5, 1)], False)
    B.block(ROSE, F, -0.56, 0.56, 0.17, 0.235, -0.527, -0.475, 0.012, 'x', 'x-x+')
    B.block(ROSE, F, -0.52, 0.52, 0.27, 0.335, back(0.3) - 0.027, back(0.3) + 0.027, 0.012, 'x', 'x-x+')
    # Under the seat, a narrow apron and a key in each corner.
    for T, w in ((F.at(0, 0, -0.505), 0.552), (F.at(0.58, 0, -0.02, yaw=math.pi / 2 + 0.045), 0.43), (F.at(-0.58, 0, -0.02, yaw=-math.pi / 2 - 0.045), 0.43)):
        B.block(ROSE, T, -w, w, 0.80, 0.885, -0.018, 0.018, 0.008, 'x', 'x-x+')
        for s in (-1, 1):
            q = lambda *v: tuple(s * (w - p) if i % 2 == 0 else 0.80 - p for i, p in enumerate(v))
            bars(B, ROSE2, T, [q(0.0, 0.17, 0.10, 0.17), q(0.10, 0.187, 0.10, 0.05), q(0.10, 0.067, 0.20, 0.067), q(0.20, 0.084, 0.20, 0.0)], 0.0125, 0.013, 0.003)
    # The back: two rails, a round of marble in a ring, and a lattice that holds it.
    T = F.at(0, 1.76, 0.5625, pitch=0.166)
    lo, hi, R = -0.465, 0.445, 0.318
    for y, h in ((lo, 0.036), (hi, 0.030)):
        B.block(ROSE, T, -0.515, 0.515, y - h, y + h, -0.034, 0.034, 0.012, 'x', 'x-x+')
    bars(B, ROSE, T, [(s * 0.52, y, s * math.sqrt(R * R - y * y), y) for s in (-1, 1) for y in (-0.15, 0.15)] + [(x, a, x, b * math.sqrt(R * R - x * x)) for x in (-0.15, 0.15) for a, b in ((lo, -1), (hi, 1))]
         + [(s * 0.52, v * 0.29, s * 0.15, v * 0.29) for s in (-1, 1) for v in (-1, 1)] + [(s * 0.35, v * 0.15, s * 0.35, lo if v < 0 else hi) for s in (-1, 1) for v in (-1, 1)])
    n = 40
    B.tube(ROSE2, T, [(R * math.cos(2 * math.pi * i / n), R * math.sin(2 * math.pi * i / n), 0) for i in range(n)], 0.044, 8, closed=True)
    circle = [(math.cos(2 * math.pi * i / n), math.sin(2 * math.pi * i / n)) for i in range(n)]
    for s in (-1, 1):
        for r0, r1 in ((0.0, 0.17), (0.17, 0.288)):
            for (a, b), (c, d) in zip(circle, circle[1:] + circle[:1]):
                P = [(a * r1, b * r1, s * 0.019), (c * r1, d * r1, s * 0.019)] + ([(c * r0, d * r0, s * 0.019), (a * r0, b * r0, s * 0.019)] if r0 else [(0, 0, s * 0.019)])
                B.poly(MARBLE, T, P, (0, 0, s), [(p[0] * 2.6 + 1.1, p[1] * 2.6 + 3.2) for p in P])
        B.tube(BRASS, T, [(0.281 * a, 0.281 * b, s * 0.021) for a, b in circle], 0.0065, 5, closed=True)
    # The crest: flat in the middle, falling away to the posts and lifting again at its ends.
    fr = []
    for i in range(33):
        x = -0.72 + 1.44 * i / 32
        a = abs(x)
        f = lambda a: 0.082 * (0.5 + 0.5 * math.cos(math.pi * min(1.0, max(0.0, (a - 0.13) / 0.2)))) + 0.055 * max(0.0, (a - 0.42) / 0.3) ** 2
        slope = (f(a + 0.004) - f(max(0.0, a - 0.004))) / 0.008 * (1 if x >= 0 else -1)
        t = Vector((1, slope, 0)).normalized()
        up = Vector((0, 1, 0.17)).normalized()
        n_ = t.cross(up).normalized()
        k = 1.0 - 0.30 * max(0.0, (a - 0.5) / 0.22) ** 2 + 0.18 * max(0.0, 1 - a / 0.3)
        fr.append((Vector((x, 2.395 + f(a), back(2.38) + 0.006 + 0.05 * (a / 0.72) ** 2)), n_.cross(t).normalized(), n_, (k, 1.0)))
    sweep(B, ROSE, F, rrect(0.112, 0.092, 0.034, 3), fr)
    # Mother-of-pearl let into it, a plum blossom between two leaves, on both sides.
    for s in (-1, 1):
        Q = F.at(0, 2.478, back(2.38) + 0.006 + s * 0.0475 + 0.014, pitch=0.166)
        for i in range(5):
            a = 2 * math.pi * i / 5 + math.pi / 2
            P = [(0.034 * math.cos(a) + 0.017 * math.cos(b), 0.034 * math.sin(a) + 0.017 * math.sin(b), 0) for b in (2 * math.pi * j / 7 for j in range(7))]
            B.poly(PEARL, Q, P, (0, 0, s))
        for e in (-1, 1):
            B.poly(PEARL, Q, [(e * 0.07, 0.0, 0), (e * 0.10, 0.018, 0), (e * 0.145, 0.004, 0), (e * 0.10, -0.012, 0)], (0, 0, s))
        B.poly(GOLD, Q, [(0.011 * math.cos(a), 0.011 * math.sin(a), s * 0.001) for a in (2 * math.pi * j / 6 for j in range(6))], (0, 0, s))
    # The seat: a rounded rail, and a thin cushion of green damask with a cord round it.
    rail = [(-0.05, 0.872), (-0.016, 0.872)] + round_(-0.012, 0.905, 0.032, -80, 90, 6) + [(-0.022, 0.945), (-0.022, 0.957), (-0.008, 0.965), (-0.008, 1.005)] + round_(-0.022, 1.012, 0.014, 0, 90, 3) + [(-0.09, 1.026)]
    B.run(ROSE, F, rail, between((-0.56, 0.45), (0.56, 0.45), 0.07, 0.07))
    B.run(ROSE, F, rail, between((0.56, 0.45), (0.655, -0.555), 0.08, 0.3)[:3] + [(0.655, -0.555), (0.0, -0.555), (-0.655, -0.555)] + between((-0.655, -0.555), (-0.56, 0.45), 0.3, 0.08)[2:])
    seat = corners([(-0.52, 0.425), (0.52, 0.425), (0.615, -0.52), (-0.615, -0.52)], 0.09, 5)
    soft(B, SEAT, F, seat, [(0.0, 0.118), (0.35, 0.116), (0.62, 0.110), (0.80, 0.100), (0.91, 0.084), (0.97, 0.062), (0.995, 0.040), (0.99, 0.014), (0.97, 0.0)], 1.024)
    B.tube(PIPE, F, [(p.x, 1.066, p.y) for p in corners([(-0.522, 0.427), (0.522, 0.427), (0.617, -0.522), (-0.617, -0.522)], 0.09, 4)], 0.0115, 6, closed=True)
    return B


def side():
    """The tea table: marble in a rosewood frame, a waist, an apron with a key in every corner, a lattice for a shelf."""
    B = Build('corner', 33)
    F = X()
    T, H = SIDE_T, 0.98
    up = lambda y: F.at(0, y, 0, pitch=-math.pi / 2)        # its x and y lie on a level y, its z points up
    sq = lambda h: [(-h, h), (h, h), (h, -h), (-h, -h)]
    B.run(ROSE, F, [(-0.10, T - 0.10), (-0.045, T - 0.10)] + cyma(-0.045, T - 0.10, 0.028, 0.03, 4) + round_(-0.03, T - 0.034, 0.034, -75, 90, 7), sq(H), closed=True)
    B.frame(ROSE, up(T), -H, H, -H, H, [(0.026, 0.0), (0.165, 0.0), (0.172, -0.007)])
    B.frame(BRASS, up(T - 0.002), -H, H, -H, H, [(0.172, 0.0), (0.183, 0.0)])
    n, h = 8, H - 0.183                                      # enough corners to carry the shade of what stands on it
    for i in range(n):
        for j in range(n):
            q = lambda a, b: (-h + 2 * h * a / n, -h + 2 * h * b / n, 0)
            P = [q(i, j), q(i + 1, j), q(i + 1, j + 1), q(i, j + 1)]
            B.poly(MARBLE, up(T - 0.004), P, (0, 0, 1), [(p[0] * 1.2 + 2.1, p[1] * 1.2 + 1.7) for p in P])
    B.run(ROSE2, F, [(-0.02, T - 0.165), (-0.02, T - 0.10)], sq(H - 0.12), closed=True)
    B.run(ROSE, F, [(-0.04, T - 0.31), (-0.004, T - 0.31), (0.0, T - 0.302), (0.0, T - 0.205)] + cyma(0.0, T - 0.205, -0.018, 0.034, 4) + [(-0.03, T - 0.165)], sq(H - 0.055), closed=True)
    for k in range(4):
        W = F.at(0, 0, 0, yaw=k * math.pi / 2).at(0, 0, H - 0.088)
        w, y = H - 0.15, T - 0.31
        for s in (-1, 1):
            q = lambda *v: tuple(s * (w - p) if i % 2 == 0 else y - p for i, p in enumerate(v))
            bars(B, ROSE, W, [q(0.0, 0.215, 0.10, 0.215), q(0.10, 0.23, 0.10, 0.13), q(0.0, 0.13, 0.115, 0.13), q(0.19, 0.145, 0.19, 0.0), q(0.10, 0.145, 0.205, 0.145), q(0.19, 0.07, 0.30, 0.07), q(0.30, 0.085, 0.30, 0.0)], 0.0145, 0.015, 0.004)
    for sx in (-1, 1):
        for sz in (-1, 1):
            square_leg(B, F, sx * (H - 0.105), sz * (H - 0.105), T - 0.17, 0.125, 0.04)
    # the shelf
    s, y = H - 0.14, 0.33
    for k in range(4):
        W = F.at(0, 0, 0, yaw=k * math.pi / 2)
        B.block(ROSE, W, -s, s, y - 0.032, y + 0.032, s - 0.06, s, 0.012, 'x', 'x-x+')
    m = 6
    for i in range(1, m):
        a = -s + 2 * s * i / m
        B.block(ROSE2, F, -s + 0.05, s - 0.05, y - 0.012, y + 0.014, a - 0.016, a + 0.016, 0.004, 'x', 'x-x+')
        B.block(ROSE2, F, a - 0.016, a + 0.016, y - 0.014, y + 0.012, -s + 0.05, s - 0.05, 0.004, 'z', 'z-z+')
    # on it a folded newspaper and a tin of tea
    V = F.at(0.16, y + 0.014, 0.12, yaw=0.35)
    for i in range(3):
        B.block(M('plain', '#e6dcc2', 0.9), V.at(0.01 * i, 0.022 * i, 0, yaw=0.05 * i), -0.30, 0.30, 0.0, 0.021, -0.40, 0.40, 0.006, 'x', 'y-')
    u0, v0, u1, v1 = ART['paper']
    B.poly(M('art', rough=0.9), V.at(0.02, 0.0668, 0, yaw=0.10), [(-0.29, 0, 0.39), (0.29, 0, 0.39), (0.29, 0, -0.39), (-0.29, 0, -0.39)], (0, 1, 0), [(u0, v0), (u1, v0), (u1, v1), (u0, v1)])
    canister(B, F.at(-0.42, y + 0.014, -0.36), 0.17, 0.40, '#8e2018', 'tea0')
    # the player's gold lies on red lacquer
    B_ = F.at(AT['purse'][0] - 0.01, T, AT['purse'][1])
    path = [(p.x, p.y) for p in corners([(-0.43, 0.37), (0.43, 0.37), (0.43, -0.37), (-0.43, -0.37)], 0.10, 5)]
    B.run(BLACK, B_, [(-0.04, 0.0), (-0.032, 0.003), (-0.010, 0.024), (0.0, 0.058)], path, closed=True)
    B.run(GOLD, B_, round_(-0.003, 0.062, 0.007, -30, 210, 6), path, closed=True)
    B.run(LACQUER, B_, [(-0.010, 0.062), (-0.020, 0.028), (-0.045, 0.012)], path, closed=True)
    for k0, k1 in ((0.0, 0.5), (0.5, 0.92)):
        for a, b in zip(path, path[1:] + path[:1]):
            P = [(a[0] * k1, 0.0126, a[1] * k1), (b[0] * k1, 0.0126, b[1] * k1)] + ([(b[0] * k0, 0.0126, b[1] * k0), (a[0] * k0, 0.0126, a[1] * k0)] if k0 else [(0, 0.0126, 0)])
            B.poly(LACQUER, B_, P, (0, 1, 0))
    return B


def canister(B, F, r, h, color, label):
    """A tin of tea with its paper label."""
    m = M('plain', color, 0.28, 0.2)
    B.lathe(m, F, [(r * 0.95, 0.0), (r, 0.01), (r, h * 0.80), (r * 0.92, h * 0.85), (r * 0.62, h * 0.88), (r * 0.62, h * 0.98), (r * 0.55, h), (0.0, h * 1.01)], seg=20)
    B.lathe(GOLD, F, [(r * 0.625, h * 0.885), (r * 0.655, h * 0.905), (r * 0.625, h * 0.925)], seg=20)
    u0, v0, u1, v1 = ART[label]
    n, q = 8, r * 1.006
    for j in range(n):
        a0, a1 = (math.radians(-90 - 55 * (1 - 2 * t)) for t in (j / n, (j + 1) / n))
        N = [(math.cos(a), 0, math.sin(a)) for a in (a0, a1, a1, a0)]
        B.poly(M('art', rough=0.5), F, [(q * c, y, q * s) for (c, _, s), y in zip(N, (h * 0.12, h * 0.12, h * 0.74, h * 0.74))], N,
               [(u1 - (u1 - u0) * j / n, v0), (u1 - (u1 - u0) * (j + 1) / n, v0), (u1 - (u1 - u0) * (j + 1) / n, v1), (u1 - (u1 - u0) * j / n, v1)])


def cup(B, F, x, y, z, over=False):
    """A tea bowl like the four the game puts at the seats (fineCup in sideTables.ts), or one turned over to dry."""
    k = 2.2
    T = F.at(x, y + (0.0486 * k if over else 0), z, pitch=math.pi if over else 0)
    prof = [(0.0, 0.004), (0.02, 0.003), (0.0215, 0), (0.0245, 0.0065), (0.028, 0.0085), (0.0375, 0.0165), (0.0428, 0.0275), (0.0448, 0.0385), (0.0453, 0.0415), (0.0464, 0.0475)]
    for (a, b), m in zip(zip(prof, prof[1:]), (WHITE, WHITE, WHITE, GREEN, WHITE, WHITE, WHITE, GREEN, WHITE)):
        B.lathe(m, T, [a, b], seg=16, k=k, hard=70)
    if not over:
        B.lathe(WHITE, T, [(0.0464, 0.0475), (0.0452, 0.0484), (0.0436, 0.037)], seg=16, k=k, hard=70)
        disc(B, T, TEA, 0, 0.0434 * k, 0.0372 * k, 16)


POT_AT, POT_TURN, POT_TIP = (AT['service'][0] + 0.10, AT['service'][1]), -math.pi / 2 + 0.5, (0.500, 0.372)


def teapot(B, F):
    """White porcelain, full and round, with two green lines, a green knob, and a handle of split cane."""
    B.lathe(WHITE, F, [(0.0, 0.0), (0.135, 0.0), (0.15, 0.006), (0.152, 0.020), (0.20, 0.045), (0.262, 0.098), (0.290, 0.160), (0.286, 0.215), (0.252, 0.268), (0.196, 0.302), (0.160, 0.314)], seg=40, hard=70)
    for r0, y0, r1, y1 in ((0.1525, 0.0205, 0.170, 0.0295), (0.2665, 0.2495, 0.2560, 0.2650), (0.2470, 0.2735, 0.2410, 0.2775)):
        B.lathe(GREEN, F, [(r0 + 0.001, y0), (r1 + 0.001, y1)], seg=40, hard=80)
    B.lathe(WHITE, F, [(0.160, 0.314), (0.166, 0.322), (0.158, 0.332), (0.13, 0.352), (0.085, 0.372), (0.04, 0.383), (0.024, 0.386)], seg=36, hard=60)
    B.lathe(GREEN, F, [(0.161, 0.3305), (0.1455, 0.3425)], seg=36, hard=80)
    B.lathe(GREEN, F, [(0.024, 0.385), (0.018, 0.398), (0.034, 0.414), (0.037, 0.432), (0.024, 0.450), (0.0, 0.456)], seg=16, hard=70)
    # a spray of green leaves and a red bud painted on each side
    for s in (-1, 1):
        for i in range(9):
            a, y, t, l = s * (math.pi / 2) + (i - 4) * 0.13, 0.150 + 0.026 * math.sin(i * 1.7), (0.7 if i % 2 else -0.6), 0.030
            at = lambda da, dy: (lambda r: (r * math.cos(a + da), y + dy, r * math.sin(a + da)))(float(np.interp(y + dy, (0.045, 0.098, 0.160, 0.215, 0.268), (0.20, 0.262, 0.290, 0.286, 0.252))) + 0.0022)
            c, d = math.cos(t), math.sin(t)
            P = [at(u * c / 0.29 - v * d / 0.29, u * d + v * c) for u, v in ((-l, 0), (0, -l * 0.34), (l, 0), (0, l * 0.34))]
            B.poly(M('plain', '#c23a2e', 0.12) if i in (2, 6) else GREEN, F, P, (math.cos(a), 0.0, math.sin(a)))
    turned(B, F, curve([(0.250, 0.115, 0), (0.335, 0.150, 0), (0.412, 0.245, 0), (0.448, 0.330, 0), (*POT_TIP, 0)], 12), [(0.94, [0.070, 0.060, 0.047, 0.038, 0.032, 0.029, 0.031], WHITE), (0.04, [0.032, 0.036, 0.033], GREEN)], 12)
    # the handle goes over the top, bound in cane
    hoop = curve([(-0.215, 0.300, 0), (-0.235, 0.420, 0), (-0.160, 0.580, 0), (0.0, 0.640, 0), (0.160, 0.580, 0), (0.235, 0.420, 0), (0.215, 0.300, 0)], 26)
    B.tube(BAMBOO, F, hoop, 0.0165, 8)
    for i in range(5, 22):
        d = (hoop[min(i + 1, 26)] - hoop[i - 1]).normalized() * 0.010
        B.tube(BAMBOO2, F, [hoop[i] - d, hoop[i] + d], 0.0205, 8)
    for s in (-1, 1):
        B.ball(WHITE, F, s * 0.216, 0.292, 0, 0.030, 10, 7)


def steamer(B, F, r=0.235):
    """An open bamboo steamer: three prawn dumplings, pleated, on a leaf of paper."""
    for h in (0.0, 0.115):
        B.lathe(BAMBOO, F, [(r * 0.985, h), (r, h + 0.006), (r, h + 0.098), (r * 0.985, h + 0.104), (r * 0.93, h + 0.104), (r * 0.92, h + 0.05)], seg=40, hard=50)
        for y in (0.024, 0.080):
            B.lathe(BAMBOO2, F, [(r + 0.0005, h + y - 0.009), (r + 0.007, h + y), (r + 0.0005, h + y + 0.009)], seg=40)
        for i in range(4):                                     # pegs
            a = math.pi / 2 * i + 0.5
            B.ball(BAMBOO2, F, (r + 0.004) * math.cos(a), h + 0.052, (r + 0.004) * math.sin(a), 0.008, 5, 4)
    disc(B, F, M('plain', '#e9dfc4', 0.9), 0.0, r * 0.93, 0.160, 40)
    wrap = M('plain', '#f6ebe2', 0.22)
    for k in range(3):
        a = 2 * math.pi * k / 3 + 0.4
        T = F.at(0.108 * math.cos(a), 0.161, 0.108 * math.sin(a), yaw=-a + 0.5)
        n, m = 18, 5

        def at(i, j):
            """Half a moon, its edge gathered in pleats along the top."""
            t, u = math.pi * i / n, j / m
            x = -0.098 * math.cos(t)
            w = 0.050 * math.sin(t) ** 0.7 * math.cos(math.pi / 2 * u) ** 0.8
            y = 0.074 * math.sin(t) ** 0.6 * math.sin(math.pi / 2 * u)
            pleat = 0.017 * math.cos(i * math.pi) * u * (1 - u) * math.sin(t)
            return x, y, w + pleat
        for s in (-1, 1):
            G = [[Vector((p[0], p[1], s * p[2])) for p in (at(i, j) for i in range(n + 1))] for j in range(m + 1)]
            for j in range(m):
                for i in range(n):
                    P = [G[j][i], G[j][i + 1], G[j + 1][i + 1], G[j + 1][i]]
                    N = [Vector((p.x * 3, 0.03 + p.y, p.z * 6 + s * 0.02)) + Vector((0.09 * (1 if (i + (q in (1, 2))) % 2 else -1) * (p.y / 0.074), 0, 0)) for q, p in enumerate(P)]
                    B.poly(wrap, T, [tuple(p) for p in P], [tuple(v) for v in N])


def tarts(B, F):
    """Egg tarts on a white plate with a green line."""
    B.lathe(WHITE, F, [(0.0, 0.0), (0.10, 0.0), (0.115, 0.010), (0.20, 0.030), (0.225, 0.040), (0.222, 0.046), (0.19, 0.036), (0.12, 0.018), (0.0, 0.016)], seg=40, hard=60)
    B.lathe(GREEN, F, [(0.212, 0.0432), (0.200, 0.0396)], seg=40, hard=80)
    crust, egg, gloss = M('plain', '#cf8d3c', 0.65), M('plain', '#f7bf32', 0.14), M('plain', '#e9a020', 0.2)
    for i in range(3):
        a = 2 * math.pi * i / 3 + 0.9
        T = F.at(0.105 * math.cos(a), 0.021, 0.105 * math.sin(a))
        n = 24
        ring = lambda r, y, w: [(r * (1 + w * math.cos(12 * 2 * math.pi * j / n)) * math.cos(2 * math.pi * j / n), y, r * (1 + w * math.cos(12 * 2 * math.pi * j / n)) * math.sin(2 * math.pi * j / n)) for j in range(n)]
        rows = [(ring(0.058, 0.0, 0.03), crust), (ring(0.084, 0.048, 0.035), crust), (ring(0.080, 0.052, 0.02), crust), (ring(0.070, 0.041, 0.0), crust), (ring(0.045, 0.0425, 0.0), gloss), (ring(0.0, 0.0445, 0.0), egg)]
        for (p, _), (q, m) in zip(rows, rows[1:]):
            for j in range(n):
                e = (j + 1) % n
                pts = [p[j], p[e], q[e], q[j]] if q[j] != q[e] else [p[j], p[e], q[j]]
                mid = Vector(pts[0]).lerp(Vector(pts[2]), 0.5)
                out = Vector((mid.x, 0, mid.z)).normalized() if m is crust and rows[1][0] is q else Vector((0, 1, 0))
                B.poly(m, T, pts, tuple(out))


def ware():
    """What stands on the four tables: a round tray with the teapot and two cups; a celadon dish lined in green damask
    for the dice; on the other two a stand of cups turned over and a sprig of peach blossom. Dumplings or tarts on each."""
    B = Build('corner', 9)
    R = Bench(B)
    for q in range(4):
        a = q * math.pi / 2
        c = (math.sin(a) + math.cos(a)) * SIDE_D, (math.cos(a) - math.sin(a)) * SIDE_D
        F = X().at(c[0], FLOOR_Y + SIDE_T, c[1], yaw=a)
        S = F.at(AT['side'][0], 0, AT['side'][1])
        (steamer if q % 2 == 0 else tarts)(B, S)
        if q == 1:
            V = F.at(AT['service'][0], 0, AT['service'][1])
            r = 0.52
            B.lathe(BLACK, V, [(r * 0.80, 0.0), (r * 0.86, 0.004), (r * 0.94, 0.014), (r * 0.99, 0.050)], seg=48)
            B.lathe(GOLD, V, round_(r * 0.985, 0.054, 0.007, -30, 210, 6), seg=48)
            B.lathe(LACQUER, V, [(r * 0.972, 0.052), (r * 0.94, 0.034), (r * 0.92, 0.030)], seg=48)
            for r0, r1 in ((0.0, 0.36), (0.36, 0.70), (0.70, 0.92)):
                disc(B, V, LACQUER, r0 * r, r1 * r, 0.03, 48)
            B.lathe(GOLD, V, [(0.80 * r, 0.0306), (0.785 * r, 0.0306)], seg=48)
            teapot(B, F.at(POT_AT[0], 0.030, POT_AT[1], yaw=POT_TURN))
            for dz in (-0.17, 0.17):
                cup(B, V, -0.32, 0.030, dz)
        elif q == 2:
            V = F.at(AT['dice'][0], 0, AT['dice'][1])
            k = 1.45
            B.lathe(CELADON, V, [(0.26 * k, 0.0), (0.275 * k, 0.004), (0.29 * k, 0.012), (0.318 * k, 0.038), (0.334 * k, 0.066)] + round_(0.329 * k, 0.070, 0.0075, 0, 180, 5) + [(0.318 * k, 0.062), (0.303 * k, 0.028), (0.296 * k, 0.016)], seg=56, hard=60)
            for r0, r1 in ((0, 0.15 * k), (0.15 * k, 0.297 * k)):
                disc(B, V, SEAT, r0, r1, 0.0155)
            B.lathe(GOLD, V, [(0.272 * k, 0.0168), (0.266 * k, 0.0168)], seg=48)
        else:
            V = F.at(AT['service'][0], 0, AT['service'][1])
            B.lathe(BAMBOO, V, [(0.262, 0.0), (0.272, 0.004), (0.272, 0.026), (0.266, 0.032), (0.255, 0.032), (0.252, 0.026)], seg=40, hard=50)
            B.lathe(BAMBOO2, V, [(0.2725, 0.008), (0.278, 0.015), (0.2725, 0.022)], seg=40)
            for i in range(9):                                 # split cane, laid side by side
                z = -0.225 + 0.05 * (i + 0.5)
                h = math.sqrt(max(0.0, 0.252 ** 2 - z * z))
                B.block(BAMBOO, V, -h, h, 0.006, 0.028, z - 0.0235, z + 0.0235, 0.007, 'x', 'x-x+y-')
            for i in range(3):
                t = 2 * math.pi * i / 3
                cup(B, V, 0.13 * math.cos(t), 0.028, 0.13 * math.sin(t), True)
            # peach blossom in a small blue jar
            E = F.at(-0.03, 0, -0.84)
            B.lathe(M('plain', '#2c62a4', 0.1), E, [(0.0, 0.0), (0.045, 0.0), (0.052, 0.006), (0.082, 0.052), (0.086, 0.080), (0.066, 0.120), (0.034, 0.145), (0.032, 0.168), (0.044, 0.180), (0.036, 0.182), (0.026, 0.165)], seg=24, hard=70)
            for y, w in ((0.026, 0.0705), (0.106, 0.0765)):
                B.lathe(WHITE, E, [(w, y - 0.004), (w + 0.0015, y), (w, y + 0.004)], seg=24)
            for i, (lean, turn, tall) in enumerate(((0.10, 0.4, 0.42), (0.16, 2.6, 0.34), (0.07, 4.4, 0.30))):
                P = [(0.0, 0.15, 0.0), (lean * 0.45 * math.cos(turn), 0.15 + tall * 0.45, lean * 0.45 * math.sin(turn)), (lean * math.cos(turn + 0.5), 0.15 + tall, lean * math.sin(turn + 0.5))]
                B.tube(M('plain', '#4c3526', 0.9), E, curve(P, 6), 0.0055, 5)
                for j in range(6):
                    p = curve(P, 12)[4 + j + (j > 3) * 2] + Vector((R.rnd.uniform(-0.022, 0.022), R.rnd.uniform(-0.01, 0.02), R.rnd.uniform(-0.022, 0.022)))
                    blooms(R, E, *p, 0.011, 2, ('#f29ab4', '#f7c4d2', '#e8648c'), 0.021, None, 0.9, fine=(6, 4))
    return B


def lamp():
    """Brass and opal glass: a round globe in a fitter, and five bells on curled arms about it. Its origin is where the
    game hangs a lamp: the light comes from just under it."""
    B = Build('corner', 5)
    F = X()

    def opal(T, prof, seg, k0, k1):
        """White glass with a light in it: brightest where it is nearest the bulb."""
        n = len(prof) - 1
        for i, (a, b) in enumerate(zip(prof, prof[1:])):
            t = i / max(1, n - 1)
            B.lathe(M('glow', '#ffe8c2', emit=k0 + (k1 - k0) * t), T, [a, b], seg=seg)
    r = 0.62
    ball = [(r * math.sin(math.pi * t), 0.62 - r * math.cos(math.pi * t)) for t in (i / 18 for i in range(16))]
    opal(F, ball[:9], 44, 2.0, 2.5)
    opal(F, ball[8:], 44, 2.4, 1.5)
    top = ball[-1]
    B.lathe(BRASS, F, [(top[0] + 0.10, top[1] - 0.075), (top[0] + 0.125, top[1] - 0.05), (top[0] + 0.115, top[1] + 0.02), (top[0] + 0.05, top[1] + 0.07), (0.16, top[1] + 0.10), (0.12, top[1] + 0.17), (0.20, top[1] + 0.24), (0.215, top[1] + 0.31), (0.13, top[1] + 0.39), (0.075, top[1] + 0.43), (0.06, top[1] + 0.56), (0.12, top[1] + 0.62), (0.13, top[1] + 0.67), (0.05, top[1] + 0.74), (0.034, top[1] + 0.80), (0.034, 5.45), (0.10, 5.50), (0.30, 5.68), (0.36, 5.82), (0.36, 5.9)], seg=28, hard=40)
    y = top[1] + 0.275
    for i in range(5):
        a = 2 * math.pi * i / 5 + math.pi / 10
        T = F.at(0, 0, 0, yaw=a)                              # its x points out along the arm
        arm = curve([(0.18, y, 0), (0.55, y - 0.18, 0), (1.05, y + 0.02, 0), (1.42, y + 0.30, 0), (1.66, y + 0.16, 0), (1.62, y - 0.10, 0)], 22)
        turned(B, T, arm, [(1.0, [0.036 - 0.010 * k / 24 for k in range(25)], BRASS)], 9)
        c = [(1.05 + (0.24 - 0.19 * t) * math.cos(4.6 * t + 1.2), y - 0.24 + (0.24 - 0.19 * t) * math.sin(4.6 * t + 1.2), 0) for t in (k / 14 for k in range(15))]
        B.tube(BRASS, T, [(1.05, y + 0.02, 0)] + c, 0.019, 7)
        B.ball(BRASS, T, *c[-1], 0.036, 9, 7)
        for t in (5, 12):                                      # two collars
            d = (arm[t + 1] - arm[t - 1]).normalized() * 0.022
            B.tube(BRASS, T, [arm[t] - d, arm[t] + d], 0.047, 10, caps=True)
        E = T.at(1.62, y - 0.10, 0)
        B.lathe(BRASS, E, [(0.0, 0.05), (0.05, 0.03), (0.06, -0.02), (0.13, -0.05), (0.135, -0.10), (0.11, -0.115)], seg=18, hard=50)
        # the bell: its lip turned out in soft waves
        n = 30
        prof = [(0.105, -0.10, 0.0, 1.5), (0.165, -0.17, 0.0, 1.8), (0.205, -0.28, 0.0, 2.2), (0.225, -0.39, 0.02, 2.4), (0.275, -0.48, 0.05, 2.2), (0.345, -0.53, 0.09, 1.8)]
        rows = [[(q * (1 + w * math.cos(10 * 2 * math.pi * j / n)) * math.cos(2 * math.pi * j / n), h + w * 0.10 * math.cos(10 * 2 * math.pi * j / n), q * (1 + w * math.cos(10 * 2 * math.pi * j / n)) * math.sin(2 * math.pi * j / n)) for j in range(n)] for q, h, w, _ in prof]
        for (p, u), g in zip(zip(rows, rows[1:]), prof[1:]):
            for j in range(n):
                e = (j + 1) % n
                mid = Vector(p[j]).lerp(Vector(u[e]), 0.5)
                for s in (1, -1):
                    B.poly(M('glow', '#ffe8c2', emit=g[3] * (1.0 if s > 0 else 1.35)), E, [p[j], p[e], u[e], u[j]], (s * mid.x, s * 0.05, s * mid.z))
        B.ball(M('glow', '#fff2d8', emit=4.0), E, 0, -0.32, 0, 0.085, 12, 9)
    return B


SET = dict(chair=chair, side=side, ware=ware, lamp=lamp)
SAYS = dict(chair=dict(solid=True), ware=dict(spout=[round(v, 3) for v in (POT_AT[0] + POT_TIP[0] * math.cos(POT_TURN), FLOOR_Y + SIDE_T + 0.030 + POT_TIP[1], POT_AT[1] - POT_TIP[0] * math.sin(POT_TURN))]))
