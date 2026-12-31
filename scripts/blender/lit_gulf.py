"""What the rooms of the Gulf have in common (lit_fahidi.py and its furniture): the pots and cups coffee is served with,
rosewater and incense, water jars, baskets of palm leaf, brass lanterns, dhows and date palms. `P` is what a piece is added
to (a Build), `R` a Room where it also gives light or smoke.
"""
import math

from mathutils import Matrix, Vector

from lit_kit import FLOOR_Y, M, X
from lit_parts import shine
from lit_rooms import BRASS, IRON
from lit_set import horn

TEAK = M('timber', '#8f5f3e', 0.85)
DARK = M('timber', '#5e3b27', 0.85)
CLAY = M('plain', '#b9754a', 0.9)


def dallah(P, T, k=1.0, m=BRASS, seg=16):
    """The coffee pot of the Gulf: a full belly on a wide foot, a narrow waist, a beak like a new moon, a tall lid."""
    T = T.at(scale=k)
    P.lathe(m, T, [(0.0, 0.0), (0.23, 0.0), (0.245, 0.02), (0.225, 0.05), (0.27, 0.11), (0.315, 0.22), (0.29, 0.34), (0.20, 0.46), (0.15, 0.55), (0.145, 0.60), (0.165, 0.615), (0.15, 0.63), (0.185, 0.72), (0.225, 0.80), (0.23, 0.82), (0.215, 0.835)], seg=seg)
    P.lathe(m, T, [(0.225, 0.82), (0.21, 0.86), (0.13, 0.94), (0.06, 0.985), (0.035, 1.02), (0.055, 1.05), (0.03, 1.08), (0.045, 1.105), (0.0, 1.20)], seg=max(8, seg - 4))
    beak = [(0.10, 0.60, 0), (0.24, 0.66, 0), (0.42, 0.80, 0), (0.55, 0.79, 0)]
    horn(P, m, T, beak, (0.10, 0.10, 0.065, 0.012), 8, 6)
    P.tube(m, T, [(-0.19, 0.76, 0), (-0.33, 0.80, 0), (-0.41, 0.70, 0), (-0.38, 0.50, 0), (-0.35, 0.34, 0), (-0.27, 0.26, 0)], 0.024, 6)
    return T


def finjan(P, T, x, y, z, m=None):
    P.lathe(m or M('plain', '#f4efe2', 0.25), T, [(0.0, 0.0), (0.03, 0.0), (0.036, 0.012), (0.058, 0.06), (0.066, 0.092), (0.058, 0.09), (0.03, 0.03), (0.0, 0.026)], x, y, z, 9)


def sprinkler(P, T, x, y, z, k=1.0, m=BRASS):
    """A rosewater sprinkler: a round belly and a long thin neck."""
    P.lathe(m, T, [(0.0, 0.0), (0.12, 0.0), (0.13, 0.015), (0.05, 0.06), (0.045, 0.09), (0.12, 0.15), (0.155, 0.24), (0.13, 0.33), (0.05, 0.40), (0.03, 0.46), (0.05, 0.48), (0.028, 0.50), (0.02, 0.78), (0.045, 0.82), (0.05, 0.86), (0.0, 0.90)], x, y, z, 12, k)


def burner(R, T, x, y, z, k=1.0, smoke=1.0):
    """An incense burner: a square foot, a flared bowl, embers in it."""
    P = R.P
    P.block(TEAK, T, x - 0.15 * k, x + 0.15 * k, y, y + 0.05 * k, z - 0.15 * k, z + 0.15 * k, 0.01, 'x')
    P.lathe(BRASS, T, [(0.17, 0.05), (0.06, 0.16), (0.055, 0.22), (0.13, 0.30), (0.20, 0.42), (0.19, 0.42), (0.12, 0.33), (0.0, 0.33)], x, y, z, 4, k, 20, (math.pi / 4, 2 * math.pi + math.pi / 4))
    for i in range(5):
        P.ball(M('glow', ('#ff7a30', '#c23a12', '#ff9a48')[i % 3], emit=1.6), T, x + 0.07 * k * math.cos(i * 2.4), y + 0.36 * k, z + 0.07 * k * math.sin(i * 2.4), 0.035 * k, 5, 3)
    if smoke:
        R.steam(T, (x, y + 0.45 * k, z), 3.4 * smoke, 0.55, 0.55, '#dfe3e6')


def jar(P, T, k=1.0, m=CLAY, stand=False, seg=16):
    """A water jar of bare clay."""
    y = FLOOR_Y
    if stand:
        for i in range(3):
            a = 2 * math.pi * i / 3 + 0.4
            P.tube(DARK, T, [(0.46 * k * math.cos(a), y, 0.46 * k * math.sin(a)), (0.38 * k * math.cos(a), y + 0.75 * k, 0.38 * k * math.sin(a))], 0.035, 6)
        P.tube(DARK, T.at(0, y + 0.62 * k, 0), [(0.41 * k * math.cos(a), 0, 0.41 * k * math.sin(a)) for a in (2 * math.pi * i / 14 for i in range(14))], 0.034, 6, closed=True)
        y += 0.42 * k
    P.lathe(m, T, [(0.0, 0.0), (0.15, 0.0), (0.24, 0.06), (0.44, 0.36), (0.53, 0.70), (0.47, 1.0), (0.29, 1.22), (0.20, 1.32), (0.19, 1.46), (0.26, 1.58), (0.27, 1.61), (0.22, 1.60), (0.15, 1.46), (0.15, 1.3)], 0, y, 0, seg, k, 50)
    for h, r in ((0.93, 0.505), (1.0, 0.475), (1.36, 0.2)):
        P.tube(m, T.at(0, y + h * k, 0), [(r * k * math.cos(a), 0, r * k * math.sin(a)) for a in (2 * math.pi * i / seg for i in range(seg))], 0.016 * k, 4, closed=True)


def basket(P, T, x, y, z, r, h, k=0):
    """A round basket of coiled palm leaf, dyed in bands."""
    dyes = ('#d8bb82', '#7a2a5a', '#d8bb82', '#c8702a', '#2f7a4c', '#d8bb82')
    prof = lambda t: r * (0.82 + 0.26 * math.sin(math.pi * (0.15 + 0.62 * t)))
    n = 9
    for i in range(n):
        t0, t1 = i / n, (i + 1) / n
        m = M('plain', dyes[(i + k) % 6], 0.95)
        rr = prof((t0 + t1) / 2)
        P.lathe(m, T, [(rr - 0.02, y + h * t0), (rr + 0.022, y + h * (t0 + t1) / 2), (rr - 0.02, y + h * t1)], x, 0, z, 18, 1.0, 70)
    P.lathe(M('plain', '#4a3420', 1.0), T, [(prof(1) - 0.02, y + h - 0.03), (0.0, y + h - 0.06)], x, 0, z, 14)


def lantern(R, T, k=1.0, drop=1.2, power=26, colors=('#ffab48', '#d8301c', '#2f86b0', '#2f9a5a'), sway=None):
    """A brass lantern with panes of coloured glass, hung by a chain from `drop` over its middle."""
    P = R.P

    def make():
        n = 6
        ring_ = lambda r, y, o=0.0: [(r * k * math.cos(2 * math.pi * (i + o) / n), y * k, r * k * math.sin(2 * math.pi * (i + o) / n)) for i in range(n)]
        lo, hi = ring_(0.24, -0.34), ring_(0.34, 0.30)
        shine(P, T, [(0.24, -0.34, 0.45), (0.262, -0.20, 1.25), (0.284, -0.05, 1.9), (0.302, 0.05, 1.3), (0.314, 0.125, 0.75)], 0, 0, 0, n, k, colors[0])
        for i in range(n):
            j = (i + 1) % n
            a, b, c, d = (Vector(p) for p in (lo[i], lo[j], hi[j], hi[i]))
            out = (a + b + c + d) / 4
            out.y = 0
            q = [a.lerp(d, 0.73), b.lerp(c, 0.73)]
            for f in range(3):                                       # the small coloured lights over each pane
                p0, p1 = q[0].lerp(q[1], f / 3), q[0].lerp(q[1], (f + 1) / 3)
                r0, r1 = d.lerp(c, f / 3), d.lerp(c, (f + 1) / 3)
                P.poly(M('glow', colors[1 + (i * 3 + f) % 3], emit=0.75), T, [p0, p1, r1, r0], tuple(out))
                if f:
                    P.tube(BRASS, T, [p0, r0], 0.010 * k, 3)
            P.tube(BRASS, T, [a, d], 0.022 * k, 5)
            P.tube(BRASS, T, [q[0], q[1]], 0.016 * k, 4)
            m = (a + b) / 2
            for u, v in ((a.lerp(b, 0.03), b.lerp(q[1], 0.52)), (b.lerp(a, 0.03), a.lerp(q[0], 0.52)), (a.lerp(q[0], 0.48), q[1].lerp(q[0], 0.03)), (b.lerp(q[1], 0.48), q[0].lerp(q[1], 0.03))):
                P.tube(BRASS, T, [u * 1.004, v * 1.004], 0.0075 * k, 3)
        for r in (lo, hi):
            P.tube(BRASS, T, r, 0.026 * k, 5, closed=True)
        P.lathe(BRASS, T, [(0.0, -0.62), (0.03, -0.58), (0.05, -0.52), (0.03, -0.47), (0.12, -0.42), (0.25, -0.35)], seg=12, k=k)
        P.lathe(BRASS, T, [(0.42, 0.29), (0.43, 0.32), (0.36, 0.36), (0.30, 0.46), (0.28, 0.56), (0.18, 0.68), (0.07, 0.75), (0.05, 0.82), (0.07, 0.86), (0.0, 0.90)], seg=12, k=k)
        P.tube(IRON, T, [(0, 0.88 * k, 0), (0, drop, 0)], 0.018, 4)
    if sway:
        with R.moving(kind='swing', at=tuple(round(v, 4) for v in T((0, drop, 0))), axis=(1, 0, 0), amp=0.022, beat=sway):
            make()
    else:
        make()
    if power:
        R.lamp(T, (0, -0.02, 0), '#ffbe72', power, 0.16 * k, True)
        R.halo(T, (0, 0, 0), 1.7 * k, '#ffb768', 0.3)


def pierced(R, T, k=1.0, drop=1.2, power=26, sway=None, m=BRASS, light='#ffc06a', rows=((-0.30, 8), (-0.135, 11), (0.045, 12), (0.21, 10), (0.36, 7)), size=0.078, seg=16):
    """A lantern of beaten brass, shaped like a drop and pierced with stars, hung by a chain from `drop` over its middle."""
    P = R.P
    prof = [(0.0, -0.62), (0.04, -0.59), (0.055, -0.55), (0.035, -0.51), (0.12, -0.475), (0.27, -0.385), (0.385, -0.24), (0.432, -0.07), (0.425, 0.08), (0.37, 0.22), (0.285, 0.34), (0.20, 0.44), (0.135, 0.54), (0.10, 0.64), (0.125, 0.665), (0.10, 0.69), (0.06, 0.76), (0.035, 0.86), (0.0, 0.88)]

    def at(y):
        """How wide it is at a height, and which way its side looks there."""
        for (r0, y0), (r1, y1) in zip(prof, prof[1:]):
            if y0 <= y <= y1 and y1 > y0:
                n = Vector((y1 - y0, r0 - r1)).normalized()
                return r0 + (r1 - r0) * (y - y0) / (y1 - y0), n
        return 0.0, Vector((1, 0))

    def make():
        P.lathe(m, T, prof, seg=seg, k=k, hard=40)
        for y in (-0.385, 0.34):
            r = at(y)[0]
            P.lathe(m, T, [(r - 0.01, y - 0.022), (r + 0.022, y - 0.012), (r + 0.022, y + 0.012), (r - 0.01, y + 0.022)], seg=seg, k=k, hard=60)
        for j, (y, n) in enumerate(rows):
            r, nn = at(y)
            s = min(size, r * 0.215)                                # room for the brass between them
            for i in range(n):
                a = 2 * math.pi * (i + 0.5 * (j % 2)) / n
                out = Vector((nn.x * math.cos(a), nn.y, nn.x * math.sin(a)))
                c = Vector((r * math.cos(a), y, r * math.sin(a))) + out * 0.012
                u = Vector((-math.sin(a), 0, math.cos(a)))
                v = out.cross(u)
                for e in (0, 1):                                     # an eight-pointed star is two squares, one turned by an eighth
                    P.poly(M('glow', '#ffcf86', emit=2.6), T, [(c + (u * math.cos(b) + v * math.sin(b)) * s) * k for b in (math.pi * (f / 2 + e / 4) for f in range(4))], tuple(out))
        P.tube(m, T, [(0, 0.86 * k, 0), (0, drop, 0)], 0.016 + 0.004 * k, 4)
    if sway:
        with R.moving(kind='swing', at=tuple(round(v, 4) for v in T((0, drop, 0))), axis=(1, 0, 0), amp=0.022, beat=sway):
            make()
    else:
        make()
    if power:
        R.lamp(T, (0, 0.0, 0), light, power, 0.42 * k, True)
        R.halo(T, (0, 0, 0), 2.0 * k, '#ffb768', 0.3)


def falcon(R, T, pad):
    """A falcon under her hood, on a perch padded with `pad`. Now and then she turns her head."""
    P = R.P
    y = FLOOR_Y
    P.lathe(TEAK, T, [(0.0, 0.0), (0.42, 0.0), (0.44, 0.06), (0.24, 0.14), (0.10, 0.24), (0.07, 0.5), (0.10, 0.9), (0.15, 1.02), (0.10, 1.14), (0.07, 1.4), (0.085, 2.0), (0.16, 2.16), (0.24, 2.30)], 0, y, 0, 14)
    P.lathe(pad, T, [(0.24, 2.28), (0.33, 2.34), (0.34, 2.46), (0.26, 2.55), (0.0, 2.58)], 0, y, 0, 16)
    P.tube(BRASS, T.at(0, y + 2.3, 0), [(0.25 * math.cos(a), 0, 0.25 * math.sin(a)) for a in (2 * math.pi * i / 14 for i in range(14))], 0.02, 5, closed=True)
    y += 2.58
    egg = lambda x_, y_, z_, a, b, c, pitch=0.0, yaw=0.0, roll=0.0: X(T.at(x_, y_, z_, yaw, pitch, roll).m @ Matrix.Diagonal((a, b, c, 1.0)))
    pale, slate, edge = M('plain', '#eadcc2', 0.85), M('plain', '#4a4a4c', 0.7), M('plain', '#6e6a66', 0.75)
    P.ball(pale, egg(0, y + 0.50, 0.0, 0.215, 0.40, 0.225, -0.26), 0, 0, 0, 1, 14, 9)
    for s in (-1, 1):                                                # wings, folded over the back
        P.ball(slate, egg(s * 0.165, y + 0.50, -0.09, 0.085, 0.42, 0.20, -0.34, 0, -s * 0.06), 0, 0, 0, 1, 10, 8)
        P.poly(slate, T, [(s * 0.20, y + 0.34, -0.10), (s * 0.12, y + 0.36, -0.26), (s * 0.03, y - 0.22, -0.40), (s * 0.08, y - 0.20, -0.36)], (s, 0.0, -0.4))
        P.poly(slate, T, [(s * 0.20, y + 0.34, -0.10), (s * 0.12, y + 0.36, -0.26), (s * 0.03, y - 0.22, -0.40), (s * 0.08, y - 0.20, -0.36)], (-s, 0.0, 0.4))
        P.ball(pale, egg(s * 0.10, y + 0.17, 0.03, 0.075, 0.15, 0.085, 0.1), 0, 0, 0, 1, 8, 6)
        for k in (-0.5, 0.0, 0.5):
            P.tube(M('plain', '#d8a83c', 0.5), T, [(s * 0.10, y + 0.05, 0.02), (s * 0.10 + k * 0.07, y + 0.035, 0.12), (s * 0.10 + k * 0.10, y - 0.01, 0.18)], 0.017, 5)
        P.tube(M('plain', '#7a4a2a', 0.7), T, [(s * 0.10, y + 0.06, -0.01), (s * 0.13, y - 0.18, 0.24), (s * 0.05, y - 0.52, 0.27)], 0.012, 4)
    for i in range(7):                                               # bars across her breast
        for j in range(5 + i % 2):
            a = (j - (4 + i % 2) / 2) * 0.30
            U = egg(0, y + 0.50, 0.0, 0.215, 0.40, 0.225, -0.26)
            b = 0.62 - i * 0.20
            p = Vector((math.sin(a) * math.cos(b), math.sin(b), math.cos(a) * math.cos(b))) * 1.02
            q = [p + Vector((dx, dy, 0)) for dx, dy in ((-0.055, 0.0), (0.0, -0.045), (0.055, 0.0), (0.0, 0.03))]
            P.poly(M('plain', '#5a4636', 0.85), U, q, tuple(p))
    P.block(slate, T.at(0, y - 0.10, -0.33, pitch=-0.42), -0.085, 0.085, -0.44, 0.20, -0.02, 0.02, 0.01, 'y')
    P.block(pale, T.at(0, y - 0.10, -0.33, pitch=-0.42), -0.086, 0.086, -0.46, -0.42, -0.021, 0.021, 0.004, 'y')
    with R.moving(kind='swing', at=tuple(round(v, 4) for v in T((0, y + 0.95, 0.04))), axis=(0, 1, 0), amp=0.62, beat=11.0):
        hood = M('plain', '#8a1f1c', 0.45)
        P.ball(hood, egg(0, y + 0.965, 0.075, 0.135, 0.135, 0.15), 0, 0, 0, 1, 14, 9)
        P.tube(M('plain', '#d9a441', 0.35, 1.0), T, [(0.137 * math.cos(a), y + 0.955 + 0.03 * math.sin(a), 0.075 + 0.152 * math.sin(a)) for a in (2 * math.pi * i / 16 for i in range(16))], 0.009, 4, closed=True)
        horn(P, M('plain', '#3a3a3c', 0.35), T, [(0, y + 0.955, 0.20), (0, y + 0.945, 0.27), (0, y + 0.875, 0.285)], (0.045, 0.034, 0.004), 7, 5)
        for s in (-1, 0, 1):                                         # the plume
            P.poly(M('plain', ('#2f7a5a', '#e8dcc0', '#c8702a')[s + 1], 0.8), T, [(0, y + 1.09, 0.06), (s * 0.05 + 0.03, y + 1.20, 0.03), (s * 0.09, y + 1.30, 0.0), (s * 0.05 - 0.03, y + 1.20, 0.03)], (0, 0, 1))
    # her keeper's glove and bag on the floor beside her
    P.lathe(M('plain', '#cda77c', 0.9), T, [(0.0, 0.0), (0.30, 0.0), (0.36, 0.10), (0.33, 0.30), (0.22, 0.42), (0.24, 0.46), (0.0, 0.40)], 0.95, FLOOR_Y, 0.25, 14)


def dhow(P, T, k=1.0):
    """A model of a dhow under sail, on its stand."""
    T = T.at(scale=k)
    n, m = 10, 5
    deck = lambda t: 0.62 + 0.42 * (2 * t - 1) ** 2 + 0.22 * max(0.0, t - 0.6)
    beam = lambda t: 0.36 * math.sin(math.pi * min(1.0, 0.16 + 0.86 * t)) ** 0.7 * (1 - t ** 7)
    for s in (-1, 1):
        def hull(u, v):
            x = -1.15 + 2.5 * u - 0.55 * (1 - v) * max(0.0, u - 0.62) / 0.38
            return (x, 0.18 + (deck(u) - 0.18) * v, s * beam(u) * math.sin(math.pi / 2 * min(1.0, 0.12 + 0.9 * v)) ** 0.8)
        P.grid(TEAK, T, hull, n, m, 2.5, 0.6, (0, 0, s))
        horn(P, M('plain', '#efe2c4', 0.6), T, [Vector(hull(i / 6, 1.0)) for i in range(7)], (0.022, 0.022), 5, 12)
    P.grid(DARK, T, lambda u, v: (-1.1 + 2.3 * u, deck(u) - 0.10, (v * 2 - 1) * beam(u) * 0.94), 8, 2, 2.3, 0.6, (0, 1, 0))
    P.block(TEAK, T, -1.1, -0.62, 0.72, 1.02, -0.27, 0.27, 0.02, 'x')
    P.tube(DARK, T, [(0.05, 0.6, 0), (0.18, 2.75, 0)], 0.026, 6)
    P.tube(DARK, T, [(-0.95, 1.15, 0.03), (1.05, 2.72, 0.03)], 0.018, 5)
    sail = lambda u, v: (lambda a, b, c: tuple(a[i] * (1 - v) + (b[i] * (1 - u) + c[i] * u) * v + (0.0, 0.0, 0.34 * math.sin(math.pi * v) * (0.35 + 0.65 * u))[i] for i in range(3)))((1.05, 2.70, 0.03), (-0.95, 1.13, 0.03), (0.95, 0.98, 0.05))
    for s in (1, -1):
        P.grid(M('cloth', '#fbf0d8', fine=2.0), T, lambda u, v: (lambda p: (p[0], p[1], p[2] + 0.006 * s))(sail(u, v)), 7, 7, 1.8, 1.8, (0, 0, s))
    for x in (-0.55, 0.6):
        P.block(DARK, T, x - 0.04, x + 0.04, 0.0, 0.34, -0.26, 0.26, 0.01, 'z')
    P.block(DARK, T, -0.85, 0.85, 0.0, 0.06, -0.3, 0.3, 0.015, 'x')


def date_palm(P, T, frond, h, n=20, size=3.6, trunk=0.30, seed=0):
    """A date palm: a trunk rough with the feet of old leaves, a crown of long ones, dates under it. `frond` is where the
    picture of a leaf lies on the room's sheet, its foot at the left."""
    rows = 22
    prof = []
    for i in range(rows + 1):
        y = h * i / rows
        prof += [(trunk * (1.16 - 0.22 * i / rows), y), (trunk * (0.92 - 0.18 * i / rows), y + h / rows * 0.82)] if i < rows else [(trunk * 0.95, y)]
    P.lathe(M('plain', '#8a6a48', 0.95), T, prof, seg=9, hard=60)
    P.ball(M('plain', '#7a6a40', 0.95), T, 0, h, 0, trunk * 1.5, 9, 6, 1.2)
    u0, v0, u1, v1 = frond
    for i in range(n):
        t = (i + 0.5) / n
        az, up = i * 2.39996 + seed, 1.32 - 1.75 * t ** 0.9
        L = size * (0.86 + 0.18 * math.sin(i * 1.9))
        k = 6
        d, p, pts = up, Vector((0.0, h, 0.0)), []
        for j in range(k + 1):
            pts.append(p.copy())
            p = p + Vector((math.cos(d), math.sin(d), 0)) * L / k
            d -= (0.30 - 0.06 * t) * (0.6 + 0.8 * j / k)
        ca, sa = math.cos(az), math.sin(az)
        wide = L * 0.145
        G = []
        for j, q in enumerate(pts):
            e = (pts[min(j + 1, k)] - pts[max(j - 1, 0)]).normalized()
            nn = Vector((-e.y, e.x, 0))
            G.append([(lambda v: Vector((v.x * ca - v.z * sa, v.y, v.x * sa + v.z * ca)))(q + Vector((0, 0, s * wide)) + nn * (0.26 * wide if s else -0.10 * wide)) for s in (-1, 0, 1)] + [(lambda v: Vector((v.x * ca - v.z * sa, v.y, v.x * sa + v.z * ca)))(nn)])
        for j in range(k):
            for s in (0, 1):
                a, b, c, d_ = G[j][s], G[j + 1][s], G[j + 1][s + 1], G[j][s + 1]
                uv = [(u0 + (u1 - u0) * x, v0 + (v1 - v0) * y) for x, y in ((j / k, s / 2), ((j + 1) / k, s / 2), ((j + 1) / k, (s + 1) / 2), (j / k, (s + 1) / 2))]
                m = M('paint', '#ffffff', 0.7)
                n0, n1 = G[j][3], G[j + 1][3]
                P.poly(m, T, [a, b, c, d_], [tuple(n0), tuple(n1), tuple(n1), tuple(n0)], uv)
                P.poly(m, T, [a, b, c, d_], [tuple(-n0), tuple(-n1), tuple(-n1), tuple(-n0)], uv)
    for i in range(4):
        a = i * 1.7 + seed + 0.4
        P.tube(M('plain', '#d99a34', 0.7), T, [(0, h - 0.1, 0), (0.42 * math.cos(a), h - 0.25, 0.42 * math.sin(a)), (0.62 * math.cos(a), h - 0.8, 0.62 * math.sin(a))], 0.03, 4)
        for j in range(14):
            P.ball(M('plain', ('#b8581c', '#d8842c', '#8a3a14')[j % 3], 0.5), T, 0.62 * math.cos(a) + 0.16 * math.cos(j * 2.4), h - 0.72 - 0.045 * j, 0.62 * math.sin(a) + 0.16 * math.sin(j * 2.4), 0.07, 5, 3)
