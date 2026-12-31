"""The Tokyo parlour's own furniture (see lit_set.py), as the coffee houses of the 1960s had it: a chair of bent walnut in
wine-red velvet, a walnut table on four tapered legs with the evening paper on its rack; from the counter coffee, melon
soda with ice cream, custard pudding and egg sandwiches; and over the big table a square lamp of walnut and milk glass.
"""
import math

import numpy as np
from mathutils import Vector

import janso_art
from lit_kit import FLOOR_Y, M, X, Build
from lit_parts import blooms
from lit_rooms import BRASS, cyma, round_
from lit_set import AT, SIDE_D, SIDE_T, Bench, along, corners, curve, disc, dyed, rrect, soft, sweep, turned

ART = janso_art.layout()[2]
WALNUT = dyed('timber', '#744429', 0.75)
WALNUT2 = dyed('timber', '#4a2a19', 0.8)
VELVET = dyed('cloth', '#741c2a')
FELT = dyed('cloth', '#1f5a41')
CORD = M('plain', '#b98a3e', 0.5)
CHROME = M('plain', '#dfe3e2', 0.14, 1.0)
CHINA = M('plain', '#f8f4e9', 0.1)
GREEN = M('plain', '#2c6a4c', 0.12)
COFFEE = M('plain', '#2b1409', 0.06)
CREAM = M('plain', '#fdf4dc', 0.42)
CHERRY = M('plain', '#c8142a', 0.08)
STALK = M('plain', '#7a5a2a', 0.6)
ENAMEL = M('plain', '#a91f1c', 0.1)
BLACK = M('plain', '#15120f', 0.2)
GOLD = M('plain', '#e3b158', 0.3, 1.0)


def chair():
    B = Build('corner', 21)
    F = X()
    # One bent bar is both back legs and the back itself.
    half = [(-0.60, 0.0, 0.665), (-0.570, 0.50, 0.555), (-0.550, 0.95, 0.480), (-0.565, 1.40, 0.505), (-0.575, 1.84, 0.568), (-0.505, 2.22, 0.642), (-0.295, 2.45, 0.690)]
    hoop = curve(half + [(0.0, 2.515, 0.704)] + [(-x, y, z) for x, y, z in half[::-1]], 84)
    turned(B, F, hoop, [(1.0, [0.050 + 0.008 * math.sin(math.pi * i / 84) - 0.016 * abs(2 * i / 84 - 1) ** 6 for i in range(85)], WALNUT)], 10)
    left = hoop[:43]
    ys = [p.y for p in left]
    back = lambda y: float(np.interp(y, ys, [p.z for p in left]))
    wide = lambda y: float(np.interp(y, ys, [-p.x for p in left])) - 0.034

    # The pad inside it: soft ribs to lean on, plain behind.
    y0, y1, pitch = 1.30, 2.475, 0.205

    def pad(front):
        def fn(u, v):
            y = y0 + (y1 - y0) * math.sin(math.pi / 2 * v)
            x = (u * 2 - 1) * wide(y)
            e = max(0.0, (1 - abs(u * 2 - 1) ** 5) * (1 - v ** 12) * (1 - (1 - v) ** 14)) ** 0.5
            if not front:
                return x, y, back(y) + 0.008 + 0.036 * e
            rib = abs(math.cos(math.pi * x / pitch)) ** 0.42
            return x, y, back(y) - 0.006 - (0.016 + 0.094 * rib) * e
        return fn
    B.grid(VELVET, F, pad(True), 44, 15, 1.1, 1.2, (0, 0, -1))
    B.grid(VELVET, F, pad(False), 10, 10, 1.1, 1.2, (0, 0, 1))
    edge = [y0 + (y1 - y0) * math.sin(math.pi / 2 * i / 14) for i in range(15)]
    for dz in (-0.020, 0.016):
        B.tube(CORD, F, [(-wide(y), y, back(y) + dz) for y in edge] + [(wide(y), y, back(y) + dz) for y in edge[-2::-1]], 0.0095, 5)
    a = 0.553
    B.block(WALNUT, F, -a, a, 1.215, 1.300, back(1.25) - 0.036, back(1.25) + 0.036, 0.016, 'x', 'x-x+')

    # The seat, round at its front corners: a walnut rail with a line of brass let into it, and a full cushion.
    plan = lambda k, r: corners([(-0.545 - k, 0.455 + k), (0.545 + k, 0.455 + k), (0.665 + k, -0.575 - k), (-0.665 - k, -0.575 - k)], r, 7)
    flat = lambda P: [(p.x, p.y) for p in P]
    B.run(WALNUT, F, [(-0.06, 0.845), (-0.016, 0.845)] + round_(-0.014, 0.861, 0.016, -90, 0, 3) + [(0.002, 0.925), (-0.001, 0.929)], flat(plan(0, 0.20)), closed=True)
    B.run(BRASS, F, [(-0.001, 0.929), (-0.001, 0.941)], flat(plan(0, 0.20)), closed=True)
    B.run(WALNUT, F, [(-0.001, 0.941), (0.002, 0.945), (0.002, 1.000)] + round_(-0.012, 1.004, 0.014, 0, 90, 3) + [(-0.09, 1.018)], flat(plan(0, 0.20)), closed=True)
    soft(B, VELVET, F, plan(-0.012, 0.20), [(0.0, 0.140), (0.30, 0.138), (0.55, 0.132), (0.74, 0.122), (0.87, 0.106), (0.945, 0.084), (0.985, 0.058), (0.998, 0.034), (0.99, 0.012), (0.97, 0.0)], 1.012)
    B.tube(CORD, F, [(p.x, 1.052, p.y) for p in plan(-0.008, 0.20)], 0.0105, 5, closed=True)

    # Tapered front legs shod in brass, and rails that tie the four together.
    foot, top = lambda s: Vector((s * 0.635, 0.0, -0.575)), lambda s: Vector((s * 0.555, 0.88, -0.455))
    for s in (-1, 1):
        turned(B, F, [foot(s), top(s)], [(0.11, [0.029, 0.032], BRASS), (0.77, [0.032, 0.040, 0.049, 0.054], WALNUT)], 12)
        p, q = foot(s).lerp(top(s), 0.46), Vector((s * wide(0.40), 0.40, back(0.40)))
        q.x += s * 0.034
        B.tube(WALNUT, F, [p.lerp(q, t) for t in (0, 0.5, 1)], 0.020, 7)
    B.tube(WALNUT, F, [(-0.582, 0.402, 0.02), (0.582, 0.402, 0.02)], 0.020, 7)
    return B


def side():
    """The table: four leaves of walnut whose grain runs round it, a line of brass, an edge soft to the elbow."""
    B = Build('corner', 33)
    F = X()
    T, H = SIDE_T, 0.98
    up = lambda y: F.at(0, y, 0, pitch=-math.pi / 2)        # its x and y lie on a level y, its z points up
    path = [(p.x, p.y) for p in corners([(-H, H), (H, H), (H, -H), (-H, -H)], 0.15, 6)]
    B.run(WALNUT, F, [(-0.12, T - 0.088), (-0.030, T - 0.088)] + round_(-0.026, T - 0.062, 0.026, -90, 0, 4) + round_(-0.022, T - 0.022, 0.022, 0, 90, 4), path, closed=True)
    # A band round the edge, then brass, then the four leaves, cut small enough to carry the shade of what stands on them.
    n, a = len(path), 0.80
    ring = lambda k: [(x * k, z * k) for x, z in path]
    out, inn = ring((H - 0.022) / H), []
    for x, z in path:                                        # the same way out, on the square inside
        inn.append((max(-a, min(a, x * 0.90)), max(-a, min(a, z * 0.90))))
    for i in range(n):
        j = (i + 1) % n
        P = [(out[i][0], T, out[i][1]), (out[j][0], T, out[j][1]), (inn[j][0], T, inn[j][1]), (inn[i][0], T, inn[i][1])]
        if (Vector(P[0]) - Vector(P[1])).length + (Vector(P[2]) - Vector(P[3])).length > 1e-6:
            cross = abs(out[i][0]) > abs(out[i][1])
            B.poly(WALNUT2, F, P, (0, 1, 0), [((p[0], p[2]) if cross else (p[2], p[0])) for p in P])
    B.frame(BRASS, up(T + 0.0004), -a, a, -a, a, [(0.0, 0.0), (0.013, 0.0)])
    b, m = a - 0.013, 6
    for k in range(4):
        W = F.at(0, 0, 0, yaw=k * math.pi / 2)
        for i in range(m):
            z0, z1 = b * i / m, b * (i + 1) / m
            c = max(1, i + 1)
            for j in range(c):
                x = lambda t, z: -z + 2 * z * t / c
                P = [(x(j, z1), T, z1), (x(j + 1, z1), T, z1), (x(j + 1, z0), T, z0), (x(j, z0), T, z0)][: 4 if i else 3]
                B.poly(WALNUT, W, P, (0, 1, 0), [(p[0] * 0.8 + 1.3, p[2] * 0.8 + 0.4) for p in P])
    # a slim apron, legs that lean out in brass shoes
    B.run(WALNUT2, F, [(-0.05, T - 0.235)] + round_(-0.006, T - 0.229, 0.006, -90, 0, 2) + [(0.0, T - 0.088)], [(-0.72, 0.72), (0.72, 0.72), (0.72, -0.72), (-0.72, -0.72)], closed=True)
    at = lambda y: 0.905 - 0.155 * y / (T - 0.09)
    for sx in (-1, 1):
        for sz in (-1, 1):
            turned(B, F, [(sx * at(0), 0, sz * at(0)), (sx * at(T - 0.09), T - 0.09, sz * at(T - 0.09))], [(0.15, [0.034, 0.039], BRASS), (0.94, [0.039, 0.050, 0.060, 0.068], WALNUT)], 14)
    # the rack: two rails, brass rods, and on it the week's comics under a folded newspaper
    y = 0.44
    q = at(y)
    for s in (-1, 1):
        B.tube(WALNUT, F, [(s * q, y, z) for z in (-q, 0, q)], 0.025, 8)
        B.tube(BRASS, F, [(x, y, s * q) for x in (-q, 0, q)], 0.012, 6)
    for i in range(7):
        z = -0.66 + 0.22 * i
        B.tube(BRASS, F, [(-q, y, z), (0, y, z), (q, y, z)], 0.0095, 5)
    y += 0.0095
    for w, d, t, dye, turn in ((0.56, 0.80, 0.105, '#e6b9b4', 0.32), (0.56, 0.80, 0.09, '#b9cfae', 0.18)):      # comics are printed on tinted paper
        V = F.at(0.20, y, 0.08, yaw=turn)
        B.block(M('plain', dye, 0.95), V, -w / 2, w / 2, 0.004, t - 0.004, -d / 2, d / 2, 0.003, 'z')
        for h0, h1 in ((0.0, 0.005), (t - 0.005, t)):
            B.block(M('plain', '#d8402c' if turn > 0.3 else '#2c5a9a', 0.3), V, -w / 2 - 0.004, w / 2, h0, h1, -d / 2, d / 2, 0.0, 'z')
        y += t
    V = F.at(0.20, y, 0.08, yaw=0.42)
    for i in range(3):
        B.block(M('plain', '#dcd3ba', 0.95), V.at(0.008 * i, 0.017 * i, 0, yaw=0.03 * i), -0.36, 0.36, 0.0, 0.016, -0.28, 0.28, 0.005, 'x', 'y-')
    u0, v0, u1, v1 = ART['paper']
    B.poly(M('art', rough=0.95), V.at(0.016, 0.0516, 0, yaw=0.06), [(-0.352, 0, 0.272), (0.352, 0, 0.272), (0.352, 0, -0.272), (-0.352, 0, -0.272)], (0, 1, 0), [(u0, v0), (u1, v0), (u1, v1), (u0, v1)])
    # the box for the player's gold: black lacquer lined with the table's own green cloth
    V = F.at(AT['purse'][0] - 0.01, T, AT['purse'][1])
    box = lambda k, r=0.07: [(p.x, p.y) for p in corners([(-0.42 - k, 0.36 + k), (0.42 + k, 0.36 + k), (0.42 + k, -0.36 - k), (-0.42 - k, -0.36 - k)], r, 5)]
    B.run(BLACK, V, [(-0.01, 0.0), (0.0, 0.004), (0.0, 0.058)] + round_(-0.007, 0.060, 0.007, 0, 90, 3), box(0), closed=True)
    B.run(GOLD, V, [(-0.007, 0.0672), (-0.013, 0.0672)], box(0), closed=True)
    B.run(BLACK, V, [(-0.013, 0.067), (-0.021, 0.060), (-0.021, 0.012)], box(0), closed=True)
    P = box(-0.021)
    for k0, k1 in ((0.0, 0.5), (0.5, 1.0)):
        for c, d in zip(P, P[1:] + P[:1]):
            Q = [(c[0] * k1, 0.0125, c[1] * k1), (d[0] * k1, 0.0125, d[1] * k1)] + ([(d[0] * k0, 0.0125, d[1] * k0), (c[0] * k0, 0.0125, c[1] * k0)] if k0 else [(0, 0.0125, 0)])
            B.poly(FELT, V, Q, (0, 1, 0), [(p[0] + 1.1, p[2] + 0.4) for p in Q])
    return B


# ------------------------------------------------------------ from the counter

def saucer(B, F, k=1.0, line=GREEN):
    B.lathe(CHINA, F, [(0.0, 0.004), (0.085, 0.004), (0.09, 0.0), (0.105, 0.002), (0.17, 0.020), (0.208, 0.034), (0.210, 0.039), (0.17, 0.029), (0.105, 0.014), (0.0, 0.014)], seg=32, k=k, hard=60)
    B.lathe(line, F, [(0.200, 0.0368), (0.191, 0.0346)], seg=32, k=k, hard=80)


def coffee(B, V, x, z, turn, y=0.0, spoon=True):
    """A cup with a green line and a gold rim on its saucer, a spoon beside it."""
    T = V.at(x, y, z, yaw=turn)
    saucer(B, T)
    C = T.at(0, 0.014, 0)
    B.lathe(CHINA, C, [(0.0, 0.0), (0.056, 0.0), (0.058, 0.010), (0.070, 0.018), (0.104, 0.052), (0.119, 0.100), (0.124, 0.142)], seg=28, hard=70)
    B.lathe(GREEN, C, [(0.1212, 0.112), (0.1226, 0.121)], seg=28, hard=80)
    B.lathe(GOLD, C, [(0.1240, 0.1415), (0.1225, 0.1455), (0.1195, 0.1435)], seg=28, hard=80)
    B.lathe(CHINA, C, [(0.1195, 0.1435), (0.113, 0.098)], seg=28, hard=80)
    for r0, r1, m in ((0.0, 0.06, COFFEE), (0.06, 0.104, COFFEE), (0.104, 0.1165, M('plain', '#7a4418', 0.12))):
        disc(B, C, m, r0, r1, 0.121, 28)
    B.tube(CHINA, C, curve([(0.112, 0.112, 0), (0.160, 0.122, 0), (0.186, 0.090, 0), (0.160, 0.052, 0), (0.098, 0.040, 0)], 10), 0.0105, 6)
    if spoon:
        spoon_(B, T.at(0.02, 0.034, 0.155, yaw=0.12))


def spoon_(B, T, L=0.30):
    """Lying along x, its bowl at the far end."""
    B.tube(CHROME, T, curve([(-L * 0.55, 0.012, 0), (-L * 0.2, 0.010, 0), (L * 0.18, 0.004, 0), (L * 0.28, 0.0, 0)], 6), 0.0065, 5, caps=True)
    B.ball(CHROME, T.at(L * 0.38, 0.003, 0), 0, 0, 0, 0.034, 9, 5, 0.22)


def cherry(B, T, y, r=0.036):
    B.ball(CHERRY, T, 0, y + r * 0.85, 0, r, 12, 8, 0.94)
    B.tube(STALK, T, curve([(0, y + r * 1.6, 0), (0.012, y + r * 3.2, 0.004), (0.045, y + r * 4.7, 0.010)], 6), 0.0036, 4)


def soda(B, V, x, z):
    """Melon soda in a tall footed glass, vanilla ice cream melting on top of it, a cherry, a striped straw and a long spoon."""
    T = V.at(x, 0, z)
    B.lathe(CHINA, T, [(0.0, 0.0), (0.175, 0.0), (0.185, 0.006), (0.185, 0.014), (0.176, 0.018), (0.0, 0.018)], seg=28, hard=50)      # a paper coaster
    B.lathe(M('plain', '#d8402c', 0.6), T, [(0.165, 0.0186), (0.150, 0.0186)], seg=28)
    clear, pale = M('plain', '#cfe9d6', 0.04), M('plain', '#e4f6ea', 0.04)
    B.lathe(clear, T, [(0.0, 0.020), (0.092, 0.020), (0.098, 0.026), (0.092, 0.034), (0.040, 0.046), (0.026, 0.066), (0.034, 0.086)], seg=26, hard=60)
    prof = [(0.034, 0.086, '#0c7a3a'), (0.064, 0.108, '#0f8f43'), (0.080, 0.160, '#17a34e'), (0.088, 0.240, '#25b75c'), (0.099, 0.330, '#44c974'), (0.106, 0.386, '#7fdca0')]
    for (r0, h0, c0), (r1, h1, _) in zip(prof, prof[1:]):
        B.lathe(M('plain', c0, 0.05), T, [(r0, h0), (r1, h1)], seg=26, hard=80)
    B.lathe(pale, T, [(0.106, 0.386), (0.112, 0.428), (0.1135, 0.436), (0.110, 0.440), (0.107, 0.436), (0.101, 0.392)], seg=26, hard=70)
    disc(B, T, M('plain', '#b9efc4', 0.25), 0.0, 0.103, 0.394, 26)                       # froth
    rnd = np.random.default_rng(4)
    for _ in range(26):                                                                    # bubbles that cling to the glass
        a, h = rnd.uniform(0, 6.283), rnd.uniform(0.14, 0.37)
        r = float(np.interp(h, [p[1] for p in prof], [p[0] for p in prof])) + 0.0005
        B.ball(M('plain', '#c8f5d4', 0.05), T, r * math.cos(a), h, r * math.sin(a), rnd.uniform(0.0028, 0.0055), 5, 3)
    n = 22                                                                                 # the ice cream: a scoop with a torn skirt
    rows = []
    for i in range(9):
        t = math.pi * (0.03 + 0.62 * i / 8)
        rows.append([(lambda q, a: (q * math.cos(a), 0.448 + 0.082 * math.cos(t) + 0.004 * math.sin(5 * a + i), q * math.sin(a)))(0.086 * math.sin(t) * (1 + (0.02 + 0.10 * (i / 8) ** 4) * math.sin(7 * a + 1.3 * i * 0.3)), 2 * math.pi * j / n) for j in range(n)])
    for p, q in zip(rows, rows[1:]):
        for j in range(n):
            e = (j + 1) % n
            P = [p[j], p[e], q[e], q[j]]
            B.poly(CREAM, T, P, [tuple(Vector((v[0], v[1] - 0.448, v[2])).normalized()) for v in P])
    B.poly(CREAM, T, rows[0], (0, 1, 0))
    cherry(B, T.at(0.012, 0, -0.012), 0.520)
    d = Vector((0.052, 0.0, 0.040))
    for i in range(8):                                                                     # the straw, red and white
        h0, h1 = 0.40 + 0.034 * i, 0.40 + 0.034 * (i + 1)
        q = lambda h: tuple(d + Vector((0.12, 0, 0.09)) * (h - 0.40) * 1.6 + Vector((0, h, 0)))
        B.tube(M('plain', '#d8402c' if i % 2 else '#fbf7ee', 0.35), T, [q(h0), q(h1)], 0.0085, 7, caps=i == 7)
    B.tube(CHROME, T, [(-0.070, 0.40, 0.045), (-0.120, 0.62, 0.085)], 0.0055, 5, caps=True)
    B.ball(CHROME, T.at(-0.124, 0.640, 0.088, roll=0.25), 0, 0, 0, 0.026, 8, 5, 1.25)


def sandwiches(B, F):
    """Egg sandwiches without their crusts, a sprig of parsley."""
    B.lathe(CHINA, F, [(0.0, 0.0), (0.16, 0.0), (0.172, 0.010), (0.24, 0.026), (0.282, 0.042), (0.280, 0.048), (0.235, 0.036), (0.17, 0.020), (0.0, 0.018)], seg=40, hard=60)
    B.lathe(GREEN, F, [(0.268, 0.0452), (0.256, 0.0420)], seg=40, hard=80)
    bread, egg = M('plain', '#fbf2df', 0.9), M('plain', '#f4c63e', 0.4)
    for i in range(4):
        T = F.at(-0.105 + 0.088 * i, 0.021, -0.012 + 0.012 * (i % 2), yaw=0.10 * (i - 1.5), roll=-0.20)
        w, d, h = 0.030, 0.100, 0.150
        for a, b in ((-0.040, -0.014), (0.014, 0.040)):
            B.block(bread, T, a, b, 0.0, h, -d, d, 0.007, 'z', 'y-')
        B.block(egg, T, -0.0145, 0.0145, 0.006, h - 0.007, -d + 0.005, d - 0.005, 0.004, 'z', 'y-')
        rnd = np.random.default_rng(i)
        for _ in range(9):                                                                 # crumbs of egg at the cut
            B.ball(M('plain', '#fdf0c4' if rnd.random() < 0.4 else '#f4c63e', 0.4), T, rnd.uniform(-0.010, 0.010), h - 0.006, rnd.uniform(-d + 0.01, d - 0.01), rnd.uniform(0.005, 0.009), 5, 3)
    Q = F.at(0.185, 0.030, 0.085)
    rnd = np.random.default_rng(8)
    for i in range(26):
        a, r, h = 2.39996 * i, 0.046 * math.sqrt((i + 0.5) / 26), 0.020 + 0.040 * (1 - i / 26)
        B.ball(M('plain', ('#2f7a34', '#3f9142', '#25642c')[i % 3], 0.7), Q, r * math.cos(a), h, r * math.sin(a), 0.0125 + 0.004 * rnd.random(), 5, 4)


def pudding(B, F):
    """Custard pudding in a silver dish: caramel over its shoulders, whipped cream, a cherry."""
    B.lathe(CHROME, F, [(0.0, 0.0), (0.105, 0.0), (0.112, 0.006), (0.104, 0.014), (0.040, 0.024), (0.026, 0.044), (0.030, 0.062), (0.070, 0.076), (0.160, 0.096), (0.205, 0.124), (0.212, 0.132), (0.204, 0.134), (0.155, 0.108), (0.0, 0.098)], seg=40, hard=50)
    y, n = 0.100, 36
    custard, caramel = M('plain', '#f2c55e', 0.3), M('plain', '#5e2208', 0.05)
    prof = [(0.126, 0.0), (0.124, 0.012), (0.106, 0.120), (0.100, 0.130), (0.086, 0.134)]
    drip = lambda j: 0.5 + 0.28 * math.sin(5 * 2 * math.pi * j / n + 0.6) + 0.16 * math.sin(9 * 2 * math.pi * j / n)
    for j in range(n):
        a, b = 2 * math.pi * j / n, 2 * math.pi * (j + 1) / n
        at = lambda t, r, h: (r * math.cos(t), y + h, r * math.sin(t))
        N = [(math.cos(a), 0.2, math.sin(a)), (math.cos(b), 0.2, math.sin(b))]
        ha, hb = 0.120 - 0.085 * max(0.0, drip(j)), 0.120 - 0.085 * max(0.0, drip(j + 1))
        r = lambda h: 0.124 - 0.018 * (h - 0.012) / 0.108
        B.poly(custard, F, [at(a, 0.126, 0.0), at(b, 0.126, 0.0), at(b, r(hb), hb), at(a, r(ha), ha)], [N[0], N[1], N[1], N[0]])
        B.poly(caramel, F, [at(a, r(ha) + 0.0015, ha), at(b, r(hb) + 0.0015, hb), at(b, 0.1075, 0.120), at(a, 0.1075, 0.120)], [N[0], N[1], N[1], N[0]])
        for (r0, h0), (r1, h1) in ((prof[2], prof[3]), (prof[3], prof[4]), (prof[4], (0.0, 0.135))):
            P = [at(a, r0 + 0.0015, h0), at(b, r0 + 0.0015, h0)] + ([at(b, r1, h1), at(a, r1, h1)] if r1 else [at(a, 0.0, h1)])
            m = 1.0 if r1 else 0.0
            B.poly(caramel, F, P, [tuple(Vector((math.cos(t) * k * 0.8, 1, math.sin(t) * k * 0.8)).normalized()) for t, k in ((a, m), (b, m), (b, m * 0.5), (a, m * 0.5))][:len(P)])
    disc(B, F, M('plain', '#7a3410', 0.06), 0.127, 0.158, y + 0.010, 36)                 # a pool of it in the dish
    for i in range(4):                                                                     # cream, piped
        B.lathe(M('plain', '#fffaf0', 0.5), F, [(0.052 - 0.012 * i, 0.0), (0.056 - 0.012 * i, 0.009), (0.046 - 0.012 * i, 0.019)], 0, y + 0.133 + 0.015 * i, 0, 14, hard=80)
    cherry(B, F, y + 0.188, 0.034)
    spoon_(B, F.at(0.05, 0.142, 0.185, yaw=-0.25), 0.34)


def carnation(R, B, F):
    """One red carnation in a slim glass."""
    glass = M('plain', '#a8d4cc', 0.05)
    B.lathe(glass, F, [(0.0, 0.0), (0.046, 0.0), (0.050, 0.008), (0.040, 0.030), (0.028, 0.090), (0.026, 0.170), (0.036, 0.214), (0.031, 0.214), (0.021, 0.170)], seg=18, hard=70)
    stem = curve([(0, 0.06, 0), (0.006, 0.24, 0.004), (0.030, 0.40, 0.016)], 8)
    B.tube(M('plain', '#5a8a4e', 0.6), F, stem, 0.0055, 5)
    for a, h in ((0.6, 0.27), (3.4, 0.31)):
        p = Vector((0.010, h, 0.006))
        d = Vector((math.cos(a), 0.5, math.sin(a)))
        s = Vector((-math.sin(a), 0, math.cos(a))) * 0.007
        B.poly(M('leaf', '#5a8a4e', 0.6), F, [tuple(p - s), tuple(p + d * 0.05 + s), tuple(p + d * 0.10)], (0, 1, 0.2))
        B.poly(M('leaf', '#5a8a4e', 0.6), F, [tuple(p + s), tuple(p + d * 0.05 - s), tuple(p + d * 0.10)], (0, 1, 0.2))
    T = F.at(0.030, 0.42, 0.016, roll=-0.3)
    B.lathe(M('plain', '#6f9a5c', 0.6), T, [(0.007, -0.032), (0.015, -0.020), (0.016, 0.0)], seg=8)
    n = 18
    for ring in range(4):                                                                  # frilled petals, one row in another
        r1, h1 = 0.066 - 0.013 * ring, 0.012 + 0.016 * ring
        for j in range(n):
            a, b = 2 * math.pi * (j + 0.5 * (ring % 2)) / n, 2 * math.pi * (j + 1 + 0.5 * (ring % 2)) / n
            k = lambda q: (1 + 0.10 * (1 if q % 2 else -1), 0.010 * (1 if q % 2 else -1))
            (ka, ya), (kb, yb) = k(j), k(j + 1)
            for f in (1, -1):
                B.poly(M('plain', ('#d3202c', '#c01826', '#e0343c', '#b81422')[ring], 0.75), T,
                       [(0.012 * math.cos(a), 0.0, 0.012 * math.sin(a)), (0.012 * math.cos(b), 0.0, 0.012 * math.sin(b)), (r1 * kb * math.cos(b), h1 + yb, r1 * kb * math.sin(b)), (r1 * ka * math.cos(a), h1 + ya, r1 * ka * math.sin(a))],
                       (0.4 * math.cos(a), f * 1.0, 0.4 * math.sin(a)))


POT_AT, POT_TURN, POT_TIP = (0.625, 0.10), -math.pi / 2 + 0.5, (0.502, 0.400)


def pot(B, F):
    """A red enamel coffee pot with a swan's neck, as it stands on every drip counter."""
    B.lathe(BLACK, F, [(0.0, 0.0), (0.212, 0.0), (0.218, 0.006), (0.216, 0.014)], seg=40, hard=60)
    B.lathe(ENAMEL, F, [(0.216, 0.014), (0.222, 0.040), (0.218, 0.090), (0.196, 0.190), (0.172, 0.268), (0.160, 0.300), (0.158, 0.318)], seg=40, hard=70)
    B.lathe(CHROME, F, [(0.158, 0.318), (0.165, 0.323), (0.165, 0.331), (0.157, 0.336)], seg=40, hard=80)
    B.lathe(ENAMEL, F, [(0.157, 0.336), (0.146, 0.352), (0.108, 0.372), (0.056, 0.384), (0.022, 0.387)], seg=36, hard=60)
    B.lathe(BLACK, F, [(0.014, 0.385), (0.014, 0.400), (0.034, 0.412), (0.038, 0.430), (0.026, 0.446), (0.0, 0.450)], seg=16, hard=70)
    turned(B, F, curve([(0.170, 0.070, 0), (0.262, 0.074, 0), (0.332, 0.130, 0), (0.366, 0.235, 0), (0.405, 0.345, 0), (0.462, 0.396, 0), (*POT_TIP, 0)], 18), [(1.0, [0.052, 0.044, 0.036, 0.031, 0.028, 0.026, 0.0245, 0.023, 0.0225, 0.022, 0.023], ENAMEL)], 12)
    B.tube(BLACK, F, curve([(-0.168, 0.300, 0), (-0.262, 0.340, 0), (-0.345, 0.300, 0), (-0.352, 0.190, 0), (-0.286, 0.098, 0), (-0.212, 0.070, 0)], 18), 0.0205, 8)
    for s in (-1, 1):                                                                       # the maker's mark, a small gold ring
        a = s * (math.pi / 2 + 0.25)
        T = F.at(0.2085 * math.cos(a), 0.145, -0.2085 * math.sin(a), yaw=a + math.pi / 2, pitch=0.0)
        B.tube(GOLD, T, [(0.026 * math.cos(t), 0.026 * math.sin(t), 0.004) for t in (2 * math.pi * i / 16 for i in range(16))], 0.0028, 4, closed=True)


def ware():
    """What stands on the four tables: on a silver tray the coffee pot and two cups; a turned dish lined with green felt for
    the dice; and what the players ordered: sandwiches and melon soda, a pudding and a cup of coffee."""
    B = Build('corner', 9)
    R = Bench(B)
    for q in range(4):
        a = q * math.pi / 2
        c = (math.sin(a) + math.cos(a)) * SIDE_D, (math.cos(a) - math.sin(a)) * SIDE_D
        F = X().at(c[0], FLOOR_Y + SIDE_T, c[1], yaw=a)
        S = F.at(AT['side'][0], 0, AT['side'][1])
        (sandwiches if q % 2 == 0 else pudding)(B, S)
        V = F.at(AT['service'][0], 0, AT['service'][1])
        if q == 1:
            T = F.at(0.445, 0, 0.12)
            edge = lambda k: [(p.x, p.y) for p in corners([(-0.435 - k, 0.465 + k), (0.435 + k, 0.465 + k), (0.435 + k, -0.465 - k), (-0.435 - k, -0.465 - k)], 0.14, 6)]
            B.run(CHROME, T, [(-0.075, 0.0), (-0.055, 0.003), (-0.018, 0.018), (0.0, 0.040)] + round_(0.004, 0.045, 0.0065, -40, 200, 6) + [(-0.022, 0.026), (-0.060, 0.0195)], edge(0), closed=True)
            P = edge(-0.060)
            for k0, k1 in ((0.0, 0.5), (0.5, 1.0)):
                for c0, d0 in zip(P, P[1:] + P[:1]):
                    Q = [(c0[0] * k1, 0.0195, c0[1] * k1), (d0[0] * k1, 0.0195, d0[1] * k1)] + ([(d0[0] * k0, 0.0195, d0[1] * k0), (c0[0] * k0, 0.0195, c0[1] * k0)] if k0 else [(0, 0.0195, 0)])
                    B.poly(M('plain', '#c9cfce', 0.24, 1.0), T, Q, (0, 1, 0))
            for k in (-0.095, -0.108):
                B.tube(CHROME, T, [(x, 0.0200, z) for x, z in edge(k)], 0.0022, 4, closed=True)
            pot(B, F.at(POT_AT[0], 0.0195, POT_AT[1], yaw=POT_TURN))
            for x, z, t in ((0.232, -0.115, 0.5), (0.236, 0.345, -0.4)):
                coffee(B, F, x, z, t, 0.0195, False)
        elif q == 2:
            V = F.at(AT['dice'][0], 0, AT['dice'][1])
            k = 1.45
            B.lathe(WALNUT, V, [(0.262 * k, 0.0), (0.282 * k, 0.004), (0.300 * k, 0.016), (0.324 * k, 0.040), (0.337 * k, 0.066)], seg=56, hard=60)
            B.lathe(BRASS, V, round_(0.3315 * k, 0.070, 0.009, -30, 210, 7), seg=56)
            B.lathe(WALNUT, V, [(0.324 * k, 0.067), (0.306 * k, 0.030), (0.296 * k, 0.016)], seg=56, hard=60)
            for r0, r1 in ((0, 0.15 * k), (0.15 * k, 0.297 * k)):
                disc(B, V, FELT, r0, r1, 0.0155)
            B.lathe(GOLD, V, [(0.272 * k, 0.0168), (0.266 * k, 0.0168)], seg=48)
        else:
            if q == 0:
                soda(B, V, 0.0, 0.02)
            else:
                coffee(B, V, 0.02, 0.04, 0.7)
                # sugar and milk beside it
                T = V.at(0.18, 0, 0.36)
                B.lathe(CHROME, T, [(0.0, 0.0), (0.060, 0.0), (0.072, 0.010), (0.080, 0.050), (0.074, 0.088), (0.078, 0.092), (0.066, 0.108), (0.030, 0.120), (0.010, 0.122), (0.010, 0.130), (0.016, 0.138), (0.0, 0.146)], seg=26, hard=50)
                T = V.at(-0.06, 0, 0.40, yaw=0.8)
                B.lathe(CHROME, T, [(0.0, 0.0), (0.042, 0.0), (0.050, 0.008), (0.052, 0.040), (0.040, 0.070), (0.044, 0.090), (0.039, 0.090), (0.036, 0.074)], seg=20, hard=50)
                disc(B, T, M('plain', '#fffaf0', 0.2), 0, 0.0368, 0.076, 20)
                B.tube(CHROME, T, curve([(-0.040, 0.082, 0), (-0.078, 0.074, 0), (-0.080, 0.036, 0), (-0.050, 0.020, 0)], 8), 0.0055, 5)
            carnation(R, B, F.at(-0.03, 0, -0.84))
    return B


def lamp():
    """Walnut and milk glass, square as the table: four panes in a lattice round it, one below, on four brass rods. Its
    origin is where the game hangs a lamp: the light comes from just under it."""
    B = Build('corner', 5)
    F = X()
    H, h0, h1 = 1.62, 0.02, 0.86
    glass = lambda k: M('glow', '#ffeccb', emit=k)
    b = 0.070                                                # half a corner post
    for sx in (-1, 1):
        for sz in (-1, 1):
            B.block(WALNUT, F, sx * (H - b) - b, sx * (H - b) + b, h0 - 0.06, h1 + 0.05, sz * (H - b) - b, sz * (H - b) + b, 0.020, 'y')
            B.lathe(BRASS, F, [(0.0, h0 - 0.115), (0.020, h0 - 0.108), (0.032, h0 - 0.084), (0.018, h0 - 0.066), (0.030, h0 - 0.058)], sx * (H - b), 0, sz * (H - b), 12)
    for k in range(4):
        W = F.at(0, 0, 0, yaw=k * math.pi / 2).at(0, 0, H - b)
        w = H - 2 * b
        for y0, y1, z in ((h0 - 0.03, h0 + 0.075, 0.052), (h1 - 0.085, h1 + 0.02, 0.052)):
            B.block(WALNUT, W, -w, w, y0, y1, -z, z, 0.014, 'x', 'x-x+')
        a, c = h0 + 0.075, h1 - 0.085
        # milk glass, brighter toward the bulbs behind its middle
        n, m = 10, 3
        for i in range(n):
            for j in range(m):
                q = lambda u, v: (-w + 2 * w * u / n, a + (c - a) * v / m, -0.012)
                x = abs((i + 0.5) / n * 2 - 1)
                B.poly(glass(2.05 - 0.75 * x ** 2 - 0.25 * abs(j - 1)), W, [q(i, j), q(i + 1, j), q(i + 1, j + 1), q(i, j + 1)], (0, 0, 1))
        # the lattice: two long bars, uprights in threes, a small square where they meet in the middle
        t = 0.0125
        for y in (a + (c - a) * 0.30, a + (c - a) * 0.70):
            B.block(WALNUT2, W, -w, w, y - t, y + t, 0.0, 0.030, 0.004, 'x', 'x-x+z-')
        for i in range(-4, 5):
            for dx in ((-0.045, 0.045) if i % 2 == 0 else (0.0,)):
                x = i * w / 4.5 + dx
                if abs(x) < w - 0.05:
                    B.block(WALNUT2, W, x - t, x + t, a, c, 0.0, 0.026, 0.004, 'y', 'y-y+z-')
    # a moulding, and a lid that rises a little to the middle
    B.run(WALNUT, F, [(-0.10, h1 + 0.02), (-0.02, h1 + 0.02)] + cyma(-0.02, h1 + 0.03, 0.085, 0.085, 6) + [(0.075, h1 + 0.13), (0.05, h1 + 0.145), (-0.45, h1 + 0.235)], [(-H, H), (H, H), (H, -H), (-H, -H)], closed=True)
    B.block(WALNUT, F, -H + 0.45, H - 0.45, h1 + 0.225, h1 + 0.265, -H + 0.45, H - 0.45, 0.012, 'x', 'y-')
    # the pane below, nine lights in walnut bars with a boss of brass where they cross
    w, n = H - 2 * b, 9
    for i in range(n):
        for j in range(n):
            q = lambda u, v: (-w + 2 * w * u / n, h0, -w + 2 * w * v / n)
            d = math.hypot((i + 0.5) / n * 2 - 1, (j + 0.5) / n * 2 - 1)
            B.poly(glass(2.75 - 0.85 * min(1.2, d) ** 2), F, [q(i, j), q(i + 1, j), q(i + 1, j + 1), q(i, j + 1)], (0, -1, 0))
    for s in (-1, 1):
        x = s * w / 3
        B.block(WALNUT2, F, x - 0.022, x + 0.022, h0 - 0.036, h0 + 0.002, -w, w, 0.006, 'z', 'z-z+y+')
        B.block(WALNUT2, F, -w, w, h0 - 0.034, h0 + 0.002, x - 0.022, x + 0.022, 0.006, 'x', 'x-x+y+')
        for t in (-1, 1):
            B.lathe(BRASS, F, [(0.0, -0.030), (0.020, -0.026), (0.034, -0.012), (0.036, 0.0)], x, h0 - 0.034, t * w / 3, 14)
    # four rods up to a plate on the ceiling
    top = 4.05
    for sx in (-1, 1):
        for sz in (-1, 1):
            x, z = sx * 0.92, sz * 0.92
            B.tube(BRASS, F, [(x, h1 + 0.25, z), (x, 2.4, z), (x, top - 0.10, z)], 0.0175, 7)
            for y in (h1 + 0.262, top - 0.13):
                B.lathe(BRASS, F, [(0.046, 0.0), (0.050, 0.010), (0.030, 0.030), (0.018, 0.036)] if y < 2 else [(0.018, -0.006), (0.030, 0.0), (0.050, 0.020), (0.046, 0.030)], x, y, z, 12)
    B.block(WALNUT, F, -1.12, 1.12, top - 0.10, top, -1.12, 1.12, 0.03, 'x', 'y+')
    return B


SET = dict(chair=chair, side=side, ware=ware, lamp=lamp)
SAYS = dict(ware=dict(spout=[round(v, 3) for v in (POT_AT[0] + POT_TIP[0] * math.cos(POT_TURN), FLOOR_Y + SIDE_T + 0.0195 + POT_TIP[1], POT_AT[1] - POT_TIP[0] * math.sin(POT_TURN))]))
