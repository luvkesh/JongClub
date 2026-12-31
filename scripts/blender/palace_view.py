"""What lies before the emperor's hall on a winter's morning: the great court under fresh snow, the gate at its far end with two
eaves of golden tiles, galleries and towers all round it, and people crossing it on the swept way in the middle.

Everything is built roof tile by roof tile and drawn once by Cycles, all round, as somebody at the table sees it; the haze is
laid on afterwards by how far off each thing is.

    python3 palace_view.py render middle|left|right OUT.npz [pixels a degree] [samples] [LOOK.jpg]
    python3 palace_view.py window OUT.npz [pixels a unit] [samples] [LOOK.jpg]        a plum tree in the snow, behind a window

Units are the room's own (about 0.47 m): x to the right of whoever looks out through the doors, y up, -z ahead.
"""
import math
import random
import sys

import bpy
import numpy as np

from kyoto_view import Shape, box, noise2, rgb, shaded, shot, stand, step, veil

EYE = 3.7
SUN = (-62.0, 31.0)                            # left of straight ahead, and up
SPAN = dict(middle=(-17, 17, -9, 16), left=(-43, -17, -9, 16), right=(17, 43, -9, 16))
G = -13.0                                      # the ground of the court
HALF, END = 176.0, 400.0                       # half its width, and how far off the gate stands
F = np.float32
TILE, SNOW, RED, BLUE, GREEN, GOLD, MARBLE, DARK, WALL, STONE = range(10)


def flat(S, pts, k, m):
    S.add(pts, [[tuple(range(len(pts)))]], k, m)


# ------------------------------------------------------------ a palace roof

def profile(b, deep, rise):
    """How high the slope is, `b` in from the eave: nearly flat there, steep under the ridge."""
    t = np.clip(b / deep, 0, 1)
    return rise * (0.50 * t + 0.50 * t ** 2.1)


def slope(S, put, A, reach, prof, lift, pitch=0.95, rows=9, seed=1, bare=0.0):
    """One side of a roof: half-round tiles running down it in rows, snow in the furrows between them. `put(a, b, y)`: the place
    `a` along the eave and `b` in from it; `reach(a)`: how far in a row goes there."""
    n = max(2, round(2 * A / pitch))
    pitch = 2 * A / n
    per = 6
    a = -A + np.arange(n * per + 1) * pitch / per
    hump = np.maximum(0, np.sin(np.pi * (np.arange(n * per + 1) % per) / per)) ** 0.8
    j = np.linspace(0, 1, rows + 1)
    R = np.maximum(reach(a), 0.02)
    b = R[:, None] * j[None]
    near = np.clip(1 - (A - np.abs(a)) / (0.34 * A if A < 30 else 11.0), 0, 1)
    y = prof(b) + (near ** 2.6)[:, None] * lift * np.clip(1 - b / 14.0, 0, 1) ** 2 + 0.24 * hump[:, None]
    P = put(np.repeat(a[:, None], rows + 1, 1), b, y)
    fall = noise2(P[..., 0] / 7 + seed, P[..., 2] / 7 + b / 5, seed + 3, 4)
    k = np.clip(1.10 + 1.25 * fall - 0.95 * hump[:, None] - bare - 0.5 * np.exp(-b / 0.9), 0, 1)
    m = rows + 1
    p, q = np.meshgrid(np.arange(n * per), np.arange(rows), indexing='ij')
    f = np.stack([p * m + q, (p + 1) * m + q, (p + 1) * m + q + 1, p * m + q + 1], -1).reshape(-1, 4)
    S.add(P.reshape(-1, 3), [f], k.ravel(), TILE)


def bar(S, p, q, w, h, k, m, up=0.0, n=1):
    """A beam from p to q, w wide and h high above the line between them, sagging as the slope under it does."""
    p, q = np.array(p, F), np.array(q, F)
    d = q - p
    side = np.array([-d[2], 0, d[0]])
    side /= np.linalg.norm(side) + 1e-9
    for i in range(n):
        a, b = p + d * i / n, p + d * (i + 1) / n
        a[1] -= up * 4 * (i / n) * (1 - i / n)
        b[1] -= up * 4 * ((i + 1) / n) * (1 - (i + 1) / n)
        v = [a - side * w / 2, a + side * w / 2, b + side * w / 2, b - side * w / 2]
        v += [x + np.array([0, h, 0]) for x in v]
        S.add(v, [[(4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]], k, m)


def finial(S, x, y, z, s, k=1.0):
    """The dragon that bites the end of the ridge: its tail curls up. `s`: which way it looks along x."""
    out = [(0, 0), (2.6, 0), (2.9, 1.3), (2.2, 2.4), (1.9, 3.4), (2.5, 4.4), (1.7, 5.5), (0.4, 5.6), (-0.3, 4.7), (0.4, 4.2), (0.9, 4.7), (0.8, 3.6), (0.1, 2.4)]
    n = len(out)
    V = [(x - s * a * k, y + b * k, z + d) for d in (-0.45 * k, 0.45 * k) for a, b in out]
    S.add(V, [[tuple(range(n))]], 0.15, TILE)
    S.f.append(np.array([tuple(range(n, 2 * n))]) + S.n - 2 * n)
    S.m.append(np.full(1, TILE))
    S.f.append(np.array([(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]) + S.n - 2 * n)
    S.m.append(np.full(n, TILE))


def roof(S, T, W, D, y0, rise, gable=None, cap=None, lift=1.6, seed=1, crown=1.0, bare=0.0, pitch=0.95):
    """A golden roof over a plan of half W by half D. `gable`: how deep the skirt at its ends goes before a gable stands up on
    it (none: the ends are slopes too). `cap`: only a skirt this deep, round a storey that stands on through it."""
    deep = min(D, W)
    prof = lambda b: profile(b, deep if cap is None else cap * 1.9, rise if cap is None else rise * 1.9)
    for s in (1, -1):                                                     # the long sides
        def put(a, b, y, s=s):
            return T(np.stack([a * s, y0 + y, (D - b) * s], -1))
        top = (lambda a: np.minimum(cap, W - np.abs(a))) if cap else (lambda a: np.where(np.abs(a) <= W - gable, D, W - np.abs(a))) if gable else (lambda a: np.minimum(D, W - np.abs(a)))
        slope(S, put, W, top, prof, lift, pitch, seed=seed + s, bare=bare)
    for s in (1, -1):                                                     # the ends
        def put(a, b, y, s=s):
            return T(np.stack([(W - b) * s, y0 + y, -a * s], -1))
        top = lambda a: np.minimum(cap or gable or D, D - np.abs(a))
        slope(S, put, D, top, prof, lift, pitch, seed=seed + 5 + s, bare=bare)
    P = lambda *v: tuple(T(np.array(v, F)))
    y = lambda b: y0 + float(prof(np.array(b)))
    for sx in (1, -1):                                                    # what covers the edges where two slopes meet
        for sz in (1, -1):
            e = cap or gable or D
            pts = [(b, y(b) + lift * max(0, 1 - b / 14.0) ** 2) for b in np.linspace(-0.3, e, 9)]
            for (b0, h0), (b1, h1) in zip(pts, pts[1:]):
                bar(S, P(sx * (W - b0), h0 + 0.1, sz * (D - b0)), P(sx * (W - b1), h1 + 0.1, sz * (D - b1)), 0.9, 0.95, 0.35, TILE)
            for i in range(5):                                            # the little beasts that sit on it
                b = 0.9 + 1.05 * i
                h = y(b) + lift * max(0, 1 - b / 14.0) ** 2
                x_, z_ = sx * (W - b), sz * (D - b)
                S.tube([P(x_, h + 0.9, z_), P(x_, h + 1.5, z_), P(x_, h + 2.0, z_)], [0.34, 0.28, 0.10], 5, 0.1, TILE)
            if gable:                                                     # and down the gable's own edge
                pts = [(b, y(b)) for b in np.linspace(gable, D, 7)]
                for (b0, h0), (b1, h1) in zip(pts, pts[1:]):
                    bar(S, P(sx * (W - gable), h0 + 0.2, sz * (D - b0)), P(sx * (W - gable), h1 + 0.2, sz * (D - b1)), 1.2, 1.0, 0.3, TILE)
    if cap:
        return
    L = W - (gable or D)
    h = y(D)
    bar(S, P(-L, h - 0.4, 0), P(L, h - 0.4, 0), 1.3 * crown, 2.0 * crown, 0.10, TILE)
    bar(S, P(-L, h - 0.4 + 2.0 * crown, 0), P(L, h - 0.4 + 2.0 * crown, 0), 1.7 * crown, 0.32 * crown, 1.0, SNOW)
    for s in (1, -1):
        out = [(0, 0), (2.6, 0), (2.9, 1.3), (2.2, 2.4), (1.9, 3.4), (2.5, 4.4), (1.7, 5.5), (0.4, 5.6), (-0.3, 4.7), (0.4, 4.2), (0.9, 4.7), (0.8, 3.6), (0.1, 2.4)]
        k, n = 0.95 * crown, len(out)
        V = [P(s * (L + 0.8 * k - a * k), h - 0.4 + b * k, d) for d in (-0.5 * k, 0.5 * k) for a, b in out]
        S.add(V, [[tuple(range(n)), tuple(range(n, 2 * n))], [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]], 0.1, TILE)
        if gable:                                                         # the gable: red boards with gold on them
            q = [P(s * (W - gable - 0.5), y(b), sz * (D - b)) for sz in (1, -1) for b in (np.linspace(gable, D, 8) if sz > 0 else np.linspace(D, gable, 8))]
            flat(S, q, 0.6, RED)
            c = (y(gable) + h) / 2 - 0.5
            for a in range(6):
                t = 2 * math.pi * a / 6
                flat(S, [P(s * (W - gable - 0.3), c + 1.6 * math.sin(t + e) * f, 1.6 * math.cos(t + e) * f) for e, f in ((-0.5, 0.3), (-0.25, 1.0), (0.25, 1.0), (0.5, 0.3))], 0.7, GOLD)


# ------------------------------------------------------------ under the eaves

def brackets(S, T, W, D, y0, y1, out, step_=2.05):
    """The rows of carved brackets between the wall and the eave, blue and green by turns, with a line of white on each."""
    for sx, sz, A, B in ((1, 1, W, D), (-1, 1, W, D), (1, -1, D, W), (-1, -1, D, W)):
        n = max(2, round(2 * A / step_))
        for i in range(n + 1):
            a = -A + 2 * A * i / n
            for q in range(3):
                h0, h1 = y0 + (y1 - y0) * q / 3, y0 + (y1 - y0) * (q + 0.86) / 3
                o, w = out * (q + 1) / 3.2, 0.42 + 0.20 * q
                c = [(a - w, h0, B), (a + w, h0, B), (a + w * 1.15, h1, B + o), (a - w * 1.15, h1, B + o), (a - w * 1.15, h1, B), (a + w * 1.15, h1, B)]
                if sz > 0:
                    V = [T(np.array((x * sx, y, z * sx), F)) for x, y, z in c]
                else:
                    V = [T(np.array((z * sx, y, -x * sx), F)) for x, y, z in c]
                S.add(V, [[(0, 1, 2, 3), (3, 2, 5, 4)], [(0, 3, 4), (1, 5, 2)]], 0.35 + 0.35 * q, BLUE if (i + q) % 2 else GREEN)


def storey(S, T, W, D, y0, h, nx, nz, seed=0, open_=(), k=1.0):
    """One storey: red columns, lattice doors between them, painted beams above."""
    rnd = random.Random(seed)
    P = lambda x, y, z: tuple(T(np.array((x, y, z), F)))
    v = [P(x, y, z) for x in (-W + 0.6, W - 0.6) for y in (y0, y0 + h) for z in (-D + 0.6, D - 0.6)]
    S.add(v, [[(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (0, 2, 6, 4), (1, 5, 7, 3)]], 0.35, DARK)
    for sx, sz, A, B, n in ((1, 1, W, D, nx), (-1, 1, W, D, nx), (1, -1, D, W, nz), (-1, -1, D, W, nz)):
        L = (lambda a, y, b: P(a * sx, y, b * sx)) if sz > 0 else (lambda a, y, b: P(b * sx, y, -a * sx))
        for i in range(n + 1):
            a = -A + 2 * A * i / n
            S.tube([L(a, y0, B), L(a, y0 + h, B)], [0.62 * k, 0.56 * k], 10, 0.75, RED)
            S.tube([L(a, y0, B), L(a, y0 + 0.4, B)], [0.95 * k, 0.85 * k], 10, 0.6, MARBLE)
        for i in range(n):                                                # between two columns
            a0, a1 = -A + 2 * A * i / n + 0.6 * k, -A + 2 * A * (i + 1) / n - 0.6 * k
            mid = n % 2 and i == n // 2
            for e0, e1, m, q, z in ((0.80, 1.0, BLUE if i % 2 else GREEN, 0.5, 0.10), (0.835, 0.965, GREEN if i % 2 else BLUE, 0.8, 0.16)):
                w = (a1 - a0) * (0.0 if m == (BLUE if i % 2 else GREEN) and q == 0.5 else 0.30)
                flat(S, [L(a0 + w, y0 + h * e0, B + z), L(a1 - w, y0 + h * e0, B + z), L(a1 - w, y0 + h * e1, B + z), L(a0 + w, y0 + h * e1, B + z)], q, m)
            for e in (0.795, 0.90, 1.0):
                flat(S, [L(a0, y0 + h * e - 0.05, B + 0.2), L(a1, y0 + h * e - 0.05, B + 0.2), L(a1, y0 + h * e + 0.05, B + 0.2), L(a0, y0 + h * e + 0.05, B + 0.2)], 0.6, GOLD)
            if i in open_ and sx > 0 and sz > 0:
                continue
            leaves = 4
            for j in range(leaves):
                b0, b1 = a0 + (a1 - a0) * j / leaves + 0.08, a0 + (a1 - a0) * (j + 1) / leaves - 0.08
                flat(S, [L(b0, y0, B - 0.4), L(b1, y0, B - 0.4), L(b1, y0 + h * 0.79, B - 0.4), L(b0, y0 + h * 0.79, B - 0.4)], rnd.uniform(0.45, 0.6), RED)
                flat(S, [L(b0 + 0.18, y0 + h * 0.30, B - 0.36), L(b1 - 0.18, y0 + h * 0.30, B - 0.36), L(b1 - 0.18, y0 + h * 0.75, B - 0.36), L(b0 + 0.18, y0 + h * 0.75, B - 0.36)], 0.75, DARK)
                m = max(2, round((b1 - b0 - 0.36) / 0.55))
                for q in range(m + 1):                                    # its lattice
                    x = b0 + 0.18 + (b1 - b0 - 0.36) * q / m
                    flat(S, [L(x - 0.07, y0 + h * 0.30, B - 0.32), L(x + 0.07, y0 + h * 0.30, B - 0.32), L(x + 0.07, y0 + h * 0.75, B - 0.32), L(x - 0.07, y0 + h * 0.75, B - 0.32)], 0.7, RED)
                for q in range(8):
                    y = y0 + h * (0.30 + 0.45 * q / 7)
                    flat(S, [L(b0 + 0.1, y - 0.07, B - 0.32), L(b1 - 0.1, y - 0.07, B - 0.32), L(b1 - 0.1, y + 0.07, B - 0.32), L(b0 + 0.1, y + 0.07, B - 0.32)], 0.7, RED)
                flat(S, [L(b0 + 0.25, y0 + h * 0.05, B - 0.34), L(b1 - 0.25, y0 + h * 0.05, B - 0.34), L(b1 - 0.25, y0 + h * 0.26, B - 0.34), L(b0 + 0.25, y0 + h * 0.26, B - 0.34)], 0.5, GOLD)


def rail(S, p, q, y, step_=3.2, h=2.3):
    """A balustrade of white marble from p to q (x, z), snow lying on its rail and on the heads of its posts."""
    p, q = np.array(p, F), np.array(q, F)
    L = float(np.linalg.norm(q - p))
    n = max(1, round(L / step_))
    d = (q - p) / L
    s = np.array([-d[1], d[0]])
    at = lambda a, b, y_: (p[0] + d[0] * a + s[0] * b, y_, p[1] + d[1] * a + s[1] * b)
    w = L / n
    for i in range(n + 1):
        a = w * i
        S.tube([at(a, 0, y), at(a, 0, y + h * 0.80)], [0.42, 0.40], 4, 0.7, MARBLE)
        S.tube([at(a, 0, y + h * 0.80), at(a, 0, y + h * 0.88), at(a, 0, y + h * 1.12), at(a, 0, y + h * 1.25)], [0.25, 0.40, 0.42, 0.12], 7, 0.8, MARBLE)
        S.tube([at(a, 0, y + h * 1.17), at(a, 0, y + h * 1.34)], [0.42, 0.10], 7, 1.0, SNOW)
        if i == n:
            continue
        for e0, e1, k in ((0.0, 0.42, 0.55), (0.60, 0.74, 0.75)):
            for b in (-0.16, 0.16):
                flat(S, [at(a + 0.3, b, y + h * e0), at(a + w - 0.3, b, y + h * e0), at(a + w - 0.3, b, y + h * e1), at(a + 0.3, b, y + h * e1)], k, MARBLE)
            flat(S, [at(a + 0.3, -0.16, y + h * e1), at(a + w - 0.3, -0.16, y + h * e1), at(a + w - 0.3, 0.16, y + h * e1), at(a + 0.3, 0.16, y + h * e1)], k, MARBLE)
        S.tube([at(a + w / 2, 0, y + h * 0.42), at(a + w / 2, 0, y + h * 0.60)], [0.16, 0.26], 5, 0.7, MARBLE)
        c = [at(a + 0.25 + (w - 0.5) * t, b * 0.24, y + h * 0.74 + 0.14 + 0.10 * math.sin(3.1 * t + i)) for t in (0, 0.33, 0.67, 1) for b in (-1, 1)]
        S.add(c + [(x, y + h * 0.73, z) for x, _, z in c], [[(0, 2, 3, 1), (2, 4, 5, 3), (4, 6, 7, 5), (8, 10, 2, 0), (10, 12, 4, 2), (12, 14, 6, 4), (1, 3, 11, 9), (3, 5, 13, 11), (5, 7, 15, 13)]], 1.0, SNOW)


def terrace(S, x0, x1, z0, z1, y0, y1, gaps=(), sides='nesw'):
    """A terrace of marble, moulded at its foot and its head, with a balustrade round it but for the `gaps` on its near side."""
    box(S, x0, x1, y0, y1, z0, z1, 0.55, MARBLE)
    for e0, e1, d in ((0.0, 0.16, 0.7), (0.16, 0.24, 0.35), (0.84, 1.0, 0.6)):
        box(S, x0 - d, x1 + d, y0 + (y1 - y0) * e0, y0 + (y1 - y0) * e1, z0 - d, z1 + d, 0.8, MARBLE)
    flat(S, [(x0, y1 + 0.12, z0), (x0, y1 + 0.12, z1), (x1, y1 + 0.12, z1), (x1, y1 + 0.12, z0)][::-1], 1.0, SNOW)
    edge = [x0] + [v for g in gaps for v in g] + [x1]
    for a, b in zip(edge[::2], edge[1::2]):
        rail(S, (a, z1), (b, z1), y1)
    if 'w' in sides:
        rail(S, (x0, z0), (x0, z1), y1)
    if 'e' in sides:
        rail(S, (x1, z1), (x1, z0), y1)


def stairs(S, x0, x1, z, y0, y1, run=0.72, n=14):
    """Steps down from z toward us, a balustrade at either side."""
    for i in range(n):
        y = y1 - (y1 - y0) * (i + 1) / n
        a = z + run * i
        flat(S, [(x0, y, a), (x1, y, a), (x1, y, a + run), (x0, y, a + run)][::-1], 0.8, MARBLE)
        flat(S, [(x0, y - (y1 - y0) / n, a + run), (x1, y - (y1 - y0) / n, a + run), (x1, y, a + run), (x0, y, a + run)], 0.45, MARBLE)
    for x in (x0, x1):
        for i in range(5):
            t = i / 4
            a, y = z + run * n * t, y1 - (y1 - y0) * t
            S.tube([(x, y, a), (x, y + 2.0, a), (x, y + 2.7, a)], [0.42, 0.38, 0.12], 6, 0.7, MARBLE)
        q = [(x, y1 + 0.2, z), (x, y0 + 0.2, z + run * n), (x, y0 + 1.6, z + run * n), (x, y1 + 1.6, z)]
        flat(S, q, 0.65, MARBLE)
        flat(S, [(a + d, b, c) for d in (-0.25,) for a, b, c in (q[3], q[2])] + [(a + 0.25, b, c) for a, b, c in (q[2], q[3])], 1.0, SNOW)


# ------------------------------------------------------------ the buildings

def placed(x=0.0, y=0.0, z=0.0, turn=0.0, k=1.0):
    c, s = math.cos(turn), math.sin(turn)

    def T(p):
        p = np.asarray(p, F) * k
        return np.stack([x + p[..., 0] * c + p[..., 2] * s, y + p[..., 1], z - p[..., 0] * s + p[..., 2] * c], -1)
    return T


def gate(S, x, y, z, turn=0.0, W=43.0, D=16.0, nx=9, nz=4, h1=15.0, two=True, gable=8.0, seed=1, open_=(3, 4, 5), k=1.0):
    """A great gate: columns, brackets, an eave, a second storey's strip of wall, and the roof."""
    T = placed(x, y, z, turn, k)
    storey(S, T, W, D, 0, h1, nx, nz, seed, open_)
    brackets(S, T, W, D, h1, h1 + 2.7, 3.2)
    y1 = h1 + 2.3
    if two:
        out, cap = 6.4, 10.6
        roof(S, T, W + out, D + out, y1, 6.0, cap=cap, seed=seed + 20)
        W2, D2 = W + out - cap, D + out - cap
        y2 = y1 + 5.2
        storey(S, T, W2, D2, y2, 4.4, nx, nz, seed + 1, tuple(range(nx)))
        brackets(S, T, W2, D2, y2 + 4.4, y2 + 7.0, 3.2)
        roof(S, T, W2 + 6.6, D2 + 6.6, y2 + 6.7, 14.5, gable=gable, seed=seed + 40, crown=1.25)
    else:
        roof(S, T, W + 5.4, D + 5.4, y1, 10.0 + 0.10 * D, gable=gable, seed=seed + 20)


def gallery(S, x0, z0, x1, z1, y, h=9.5, D=7.0, seed=3, bare=0.0):
    """A long low building from (x0, z0) to (x1, z1), its front to the right of the way there."""
    L = math.hypot(x1 - x0, z1 - z0)
    T = placed((x0 + x1) / 2, y, (z0 + z1) / 2, math.atan2(-(z1 - z0), x1 - x0))
    storey(S, T, L / 2, D, 0, h, max(2, round(L / 8.4)), 2, seed, (), 0.8)
    brackets(S, T, L / 2, D, h, h + 1.3, 1.6, 2.6)
    roof(S, T, L / 2 + 3.0, D + 3.4, h + 1.0, 7.6, gable=3.4, seed=seed + 9, lift=0.6, crown=0.8, bare=bare)


def person(S, x, z, y, coat, turn=0.0, hat=0, k=1.0, broom=False):
    """Somebody in a winter robe with long sleeves."""
    T = placed(x, y, z, turn, k)
    P = lambda *v: tuple(T(np.array(v, F)))
    S.tube([P(0, 0.05, 0), P(0, 0.4, 0), P(0, 1.5, 0.04), P(0, 2.55, 0.02), P(0, 2.85, 0)], [0.74, 0.70, 0.46, 0.50, 0.20], 10, coat, 10)
    for s in (-1, 1):
        S.tube([P(0.42 * s, 2.65, 0), P(0.66 * s, 2.0, 0.12), P(0.30 * s, 1.72, 0.46)], [0.20, 0.24, 0.22], 6, coat, 10)
    S.tube([P(0, 2.82, 0.02), P(0, 2.95, 0.03), P(0, 3.2, 0.05), P(0, 3.42, 0.03)], [0.16, 0.27, 0.27, 0.12], 8, 0.62, 11)
    if hat == 0:                                                          # a fur brim turned up round a red crown
        S.tube([P(0, 3.24, 0.02), P(0, 3.30, 0.02), P(0, 3.50, 0.02), P(0, 3.52, 0.02)], [0.30, 0.42, 0.42, 0.28], 9, 0.05, DARK)
        S.tube([P(0, 3.50, 0.02), P(0, 3.72, 0.02)], [0.32, 0.04], 8, 0.9, RED)
    else:
        S.tube([P(0, 3.22, 0.02), P(0, 3.62, 0.02)], [0.62, 0.04], 10, 0.9, RED)
    if broom:
        S.tube([P(0.3, 1.8, 0.5), P(0.5, 0.1, 1.9)], [0.05, 0.05], 4, 0.5, STONE)
        S.tube([P(0.48, 0.35, 1.65), P(0.55, 0.05, 2.1)], [0.12, 0.55], 6, 0.7, STONE)


def vat(S, x, z, y, k=1.0):
    """One of the great gilt vats that kept water against fire."""
    P = lambda *v: (x + v[0] * k, y + v[1] * k, z + v[2] * k)
    S.tube([P(0, 0, 0), P(0, 0.5, 0)], [1.5, 1.4], 14, 0.5, MARBLE)
    S.tube([P(0, 0.5, 0), P(0, 1.1, 0), P(0, 2.2, 0), P(0, 2.7, 0), P(0, 2.9, 0)], [0.9, 1.45, 1.75, 1.55, 1.70], 16, 0.6, GOLD)
    S.tube([P(0, 2.8, 0), P(0, 2.98, 0)], [1.55, 0.6], 12, 1.0, SNOW)


def lion(S, x, z, y, s=1, k=1.0):
    """A bronze lion on a marble stand, sitting."""
    P = lambda *v: (x + v[0] * k, y + v[1] * k, z + v[2] * k)
    box(S, x - 1.9 * k, x + 1.9 * k, y, y + 2.6 * k, z - 2.4 * k, z + 2.4 * k, 0.6, MARBLE)
    S.tube([P(0, 2.6, 1.1), P(0, 3.4, 0.9), P(0, 4.9, -0.2), P(0, 5.6, -0.7)], [1.2, 1.35, 1.0, 0.8], 10, 0.35, GOLD)
    S.tube([P(0, 5.3, -1.0), P(0, 6.1, -1.0), P(0, 6.8, -0.9)], [1.0, 1.25, 0.5], 10, 0.45, GOLD)
    for a in (-0.6, 0.6):
        S.tube([P(a, 2.6, -1.5), P(a, 4.6, -0.9)], [0.45, 0.42], 7, 0.4, GOLD)


def court():
    """Everything out there, as one mesh, and the people as another."""
    S = Shape()
    # the gate at the far end on its terrace, three flights of steps before it
    top, z1 = G + 7.4, -(END - 34.0)
    terrace(S, -70, 70, -(END + 30), z1, G, top, gaps=((-31, -21), (-9, 9), (21, 31)))
    for a, b in ((-31, -21), (-9, 9), (21, 31)):
        stairs(S, a, b, z1, G, top)
    gate(S, 0, top, -END, W=43.0, D=16.0)
    # a smaller gate to either side of it, and the galleries between them
    for s in (-1, 1):
        gate(S, s * 112, G + 2.2, -END - 2, W=17.0, D=10.0, nx=5, nz=2, h1=11.5, two=False, gable=5.0, seed=7 + s, open_=(1, 2, 3))
        gallery(S, *((-94, -END - 2, -50, -END - 2) if s < 0 else (50, -END - 2, 94, -END - 2)), G + 2.0, seed=11 + s)
        gallery(S, *((-HALF - 4, -END - 2, -130, -END - 2) if s < 0 else (130, -END - 2, HALF + 4, -END - 2)), G + 2.0, seed=21 + s)
        # a tower at the corner, the long gallery down the side, and half way along it a great hall
        gate(S, s * (HALF + 10), G + 2.2, -END + 4, W=13.0, D=13.0, nx=3, nz=3, h1=15.0, gable=6.0, seed=31 + s, open_=())
        a, b = -END + 18, -262
        gallery(S, *((-HALF, b, -HALF, a) if s < 0 else (HALF, a, HALF, b)), G + 2.0, seed=41 + s)
        gallery(S, *((-HALF, -66, -HALF, -178) if s < 0 else (HALF, -178, HALF, -66)), G + 2.0, seed=51 + s)
        box(S, *((-HALF - 24, -HALF + 14) if s < 0 else (HALF - 14, HALF + 24)), G, G + 5.0, -264, -176, 0.6, MARBLE)
        x = s * (HALF - 14)
        rail(S, *((( x, -264), (x, -226)) if s < 0 else ((x, -226), (x, -264))), G + 5.0)
        rail(S, *((( x, -214), (x, -176)) if s < 0 else ((x, -214), (x, -176))), G + 5.0)
        gate(S, s * (HALF + 5), G + 5.0, -220, turn=-s * math.pi / 2, W=36.0, D=14.0, nx=9, nz=3, h1=13.0, gable=None, seed=61 + s, open_=())
    # beyond it the towers of the southern gate, high on their wall
    box(S, -190, 190, G, G + 27, -690, -650, 0.55, WALL)
    for s in (-1, 1):
        box(S, s * 150 - 22, s * 150 + 22, G, G + 27, -650, -470, 0.55, WALL)
        for z in (-660, -490):
            gate(S, s * 150, G + 27, z, W=17.0, D=17.0, nx=5, nz=5, h1=12.0, gable=8.0, seed=71 + s, open_=())
    gate(S, 0, G + 27, -668, W=60.0, D=22.0, nx=9, nz=5, h1=17.0, gable=None, seed=81, open_=())
    # vats along the galleries, lamps of stone by the way
    for s in (-1, 1):
        for z in (-330, -300, -270, -160, -130, -100):
            vat(S, s * (HALF - 20), z, G, 1.25)
        for x in (38, 58):
            vat(S, s * x, z1 + 16, G, 1.25)
        lion(S, s * 14.5, z1 + 17, G, s, 1.25)
    # snow swept to the sides of the way
    for s in (-1, 1):
        n, m = 700, 12
        zz = np.linspace(-350, -60, n)
        big = 0.95 + 1.5 * noise2(zz / 11 + 5 * s, np.zeros(n) + 3.3, 14, 4)
        wide = 3.1 + 2.0 * noise2(zz / 17 + 9 * s, np.zeros(n) + 7.7, 15, 4)
        mid = 11.6 + 1.7 * noise2(zz / 23 + 2 * s, np.zeros(n) + 1.2, 16, 4)
        u = np.linspace(-1, 1, m)
        X = mid[:, None] + wide[:, None] * u[None]
        Y = G - 0.15 + np.clip(big, 0.25, 2.2)[:, None] * (1 - u[None] ** 2) ** 0.8 * (1 + 0.9 * noise2(X / 1.3, np.repeat(zz[:, None], m, 1) / 1.3, 17, 4))
        i, j = np.meshgrid(np.arange(n - 1), np.arange(m - 1), indexing='ij')
        q = np.stack([i * m + j, i * m + j + 1, (i + 1) * m + j + 1, (i + 1) * m + j], -1).reshape(-1, 4)
        S.add(np.stack([X * s, Y, np.repeat(zz[:, None], m, 1)], -1).reshape(-1, 3), [q if s > 0 else q[:, ::-1]], 0.8, SNOW)
    P = Shape()
    coats = dict(blue=0.05, ink=0.25, plum=0.45, gold=0.70, moss=0.95)
    for x, z, c, t, hat, br in ((-3.2, -150, 'blue', 0.2, 0, False), (-0.6, -152, 'plum', 0.1, 0, False), (3.4, -205, 'ink', math.pi, 0, False), (1.0, -207, 'blue', math.pi, 1, False),
                                (-3.6, -209, 'ink', math.pi, 0, False), (6.4, -122, 'moss', 1.2, 1, True), (-8.5, -235, 'moss', -1.4, 1, True), (-42, -262, 'blue', 1.6, 0, False), (-45, -264, 'ink', 1.6, 0, False),
                                (2.0, -300, 'plum', 0.0, 0, False), (-2.2, -302, 'gold', 0.0, 0, False), (0.0, -306, 'plum', 0.0, 0, False), (4.6, -304, 'ink', 0.1, 0, False), (55, -185, 'plum', -0.8, 0, False),
                                (78, -240, 'blue', -1.2, 0, False), (82, -243, 'ink', -1.2, 0, False), (-92, -198, 'moss', 0.5, 1, True), (-27, -330, 'ink', 0.0, 0, False), (27, -330, 'ink', 0.0, 0, False)):
        person(P, x, z, G, coats[c], t, hat, 1.12, br)
    for s in (-1, 1):                                                     # guards by the steps, a pennant on each spear
        for x in (12, 18, 33, 45, 57):
            person(P, s * x, z1 + 9.5, G, coats['plum'], 0.0, 0, 1.12)
            P.tube([(s * x + 0.9, G, z1 + 9.9), (s * x + 0.9, G + 7.4, z1 + 9.9)], [0.06, 0.05], 4, 0.4, RED)
            P.add([(s * x + 0.9, G + 7.2, z1 + 9.9), (s * x + 3.3, G + 6.6, z1 + 10.2), (s * x + 0.9, G + 5.6, z1 + 9.9)], [[(0, 1, 2)]], 0.9, GOLD)
    return S, P


# ------------------------------------------------------------ colours

def coats():
    m = shaded('coats', '#1c2f5c', '#1c2f5c')
    N, L = m.node_tree.nodes, m.node_tree.links
    k = next(n for n in N if n.type == 'ATTRIBUTE')
    r = N.new('ShaderNodeValToRGB')
    r.color_ramp.interpolation = 'CONSTANT'
    for i, (at, c) in enumerate(((0.0, '#22417c'), (0.15, '#2a2b30'), (0.35, '#6e2436'), (0.6, '#c8952e'), (0.85, '#53583e'))):
        e = r.color_ramp.elements[i] if i < 2 else r.color_ramp.elements.new(1.0)
        e.position, e.color = at, (*rgb(c), 1)
    L.new(k.outputs['Fac'], r.inputs[0])
    for n in N:
        if n.type == 'BSDF_DIFFUSE':
            L.new(r.outputs[0], n.inputs[0])
    return m


def ground():
    """The court's floor: snow, trodden a little, and great slabs of stone where the way is swept."""
    m = bpy.data.materials.new('court')
    m.use_nodes = True
    N, L = m.node_tree.nodes, m.node_tree.links
    N.remove(N['Principled BSDF'])

    def math_(op, *v):
        q = N.new('ShaderNodeMath')
        q.operation = op
        for i, x in enumerate(v):
            if isinstance(x, (int, float)):
                q.inputs[i].default_value = x
            else:
                L.new(x, q.inputs[i])
        return q.outputs[0]

    def noise(scale, detail=5.0, stretch=(1, 1, 1)):
        t = N.new('ShaderNodeTexNoise')
        t.inputs['Scale'].default_value, t.inputs['Detail'].default_value = scale, detail
        v = N.new('ShaderNodeMapping')
        v.inputs['Scale'].default_value = stretch
        L.new(geo.outputs['Position'], v.inputs[0])
        L.new(v.outputs[0], t.inputs['Vector'])
        return t.outputs[0]
    geo, xyz = N.new('ShaderNodeNewGeometry'), N.new('ShaderNodeSeparateXYZ')
    L.new(geo.outputs['Position'], xyz.inputs[0])
    x, y = xyz.outputs[0], xyz.outputs[1]
    ragged = math_('MULTIPLY', math_('SUBTRACT', noise(0.16, 6.0), 0.5), 5.0)
    across = math_('ADD', math_('ABSOLUTE', x), ragged)
    way = math_('SMOOTH_MIN', math_('MAXIMUM', math_('MULTIPLY', math_('SUBTRACT', 10.4, across), 0.9), 0.0), 1.0, 0.1)
    # trodden paths that cross it
    line = math_('ABSOLUTE', math_('ADD', math_('ADD', y, -262.0), math_('MULTIPLY', noise(0.02, 2.0), 26.0)))
    cross = math_('MULTIPLY', math_('MAXIMUM', math_('SUBTRACT', 1.0, math_('DIVIDE', line, 3.4)), 0.0), 0.62)
    dots = math_('GREATER_THAN', noise(1.4, 2.0), 0.52)
    trod = math_('MULTIPLY', cross, dots)
    swept = math_('MAXIMUM', math_('MULTIPLY', way, math_('SMOOTH_MIN', math_('MULTIPLY', math_('SUBTRACT', noise(0.35, 6.0, (1, 0.35, 1)), 0.30), 5.0), 1.0, 0.1)), trod)
    brick = N.new('ShaderNodeTexBrick')
    brick.inputs['Color1'].default_value, brick.inputs['Color2'].default_value, brick.inputs['Mortar'].default_value = ((*rgb(c), 1) for c in ('#a79f92', '#8d867b', '#dfe4ea'))
    brick.inputs['Scale'].default_value, brick.inputs['Mortar Size'].default_value = 1.0, 0.05
    brick.inputs['Brick Width'].default_value, brick.inputs['Row Height'].default_value = 3.4, 2.1
    L.new(geo.outputs['Position'], brick.inputs['Vector'])
    mix = N.new('ShaderNodeMix')
    mix.data_type = 'RGBA'
    L.new(swept, mix.inputs[0])
    mix.inputs[6].default_value = (*rgb('#e6eaf1'), 1)
    L.new(brick.outputs[0], mix.inputs[7])
    d, b = N.new('ShaderNodeBsdfDiffuse'), N.new('ShaderNodeBump')
    b.inputs['Strength'].default_value, b.inputs['Distance'].default_value = 1.0, 0.9
    L.new(math_('ADD', math_('MULTIPLY', noise(0.10, 4.0, (1, 0.5, 1)), 1.6), math_('MULTIPLY', noise(0.9, 3.0), 0.22)), b.inputs['Height'])
    L.new(mix.outputs[2], d.inputs[0])
    L.new(b.outputs[0], d.inputs['Normal'])
    L.new(d.outputs[0], N['Material Output'].inputs[0])
    return m


def scene(side, px, samples):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    from mathutils import Vector
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'
    sc.cycles.device = 'CPU'
    sc.cycles.samples = samples
    sc.cycles.use_adaptive_sampling = True
    sc.cycles.adaptive_threshold = 0.02
    sc.cycles.max_bounces, sc.cycles.diffuse_bounces = 6, 5
    az0, az1, el0, el1 = SPAN[side]
    sc.render.resolution_x, sc.render.resolution_y = round((az1 - az0) * px), round((el1 - el0) * px)
    cam = bpy.data.objects.new('eye', bpy.data.cameras.new('eye'))
    cam.data.type = 'PANO'
    cam.data.panorama_type = 'EQUIRECTANGULAR'
    cam.data.longitude_min, cam.data.longitude_max = math.radians(az0), math.radians(az1)
    cam.data.latitude_min, cam.data.latitude_max = math.radians(el0), math.radians(el1)
    cam.data.clip_end = 20000
    cam.location, cam.rotation_euler = (0, 0, EYE), (math.pi / 2, 0, 0)
    sc.collection.objects.link(cam)
    sc.camera = cam
    a, e = (math.radians(v) for v in SUN)
    sun = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN'))
    sun.data.energy, sun.data.angle, sun.data.color = 5.0, math.radians(0.7), rgb('#ffe0b0')
    sun.rotation_euler = Vector((math.sin(a) * math.cos(e), math.cos(a) * math.cos(e), math.sin(e))).to_track_quat('Z', 'Y').to_euler()
    sc.collection.objects.link(sun)
    w = bpy.data.worlds.new('sky')
    sc.world = w
    w.use_nodes = True
    w.node_tree.nodes['Background'].inputs[0].default_value = (*rgb('#a9c6ea'), 1)
    w.node_tree.nodes['Background'].inputs[1].default_value = 0.62
    return sc


def build(sc):
    mats = [shaded('tile', '#d98a0a', '#f1f4fa', rough=0.22), shaded('snow', '#e3e8f0', '#eef1f7'), shaded('red', '#4a0f0a', '#a92a17'), shaded('blue', '#0f2a5c', '#2a5fa8'), shaded('green', '#0f4a3c', '#2f8a68'),
            shaded('gold', '#7c5a20', '#dcae4c', rough=0.3), shaded('marble', '#b9b4aa', '#efece5'), shaded('dark', '#120d0c', '#2a1a16'), shaded('wall', '#8a2416', '#a8301c'), shaded('stone', '#6a6056', '#a89a86'),
            coats(), shaded('skin', '#9a6a4c', '#d8a884')]
    S, P = court()
    for n, q in (('court', S), ('people', P)):
        stand(sc, q.mesh(n, mats), 0, 0, 0, 1.0, 0.0)
    Q = Shape()
    flat(Q, [(-900, G, -60), (-900, G, -1400), (900, G, -1400), (900, G, -60)][::-1], 0.5, 0)
    stand(sc, Q.mesh('floor', [ground()]), 0, 0, 0, 1.0, 0.0)


def render(side, out, px=6.0, samples=32):
    import os
    import tempfile
    import time
    t = time.time()
    sc = scene(side, px, samples)
    if os.environ.get('THREADS'):
        sc.render.threads_mode, sc.render.threads = 'FIXED', int(os.environ['THREADS'])
    build(sc)
    sc.render.film_transparent = True
    print('built in', round(time.time() - t), 's:', sum(len(o.data.polygons) for o in sc.collection.objects if o.type == 'MESH'), 'faces')
    t, d = time.time(), tempfile.mkdtemp()
    sc.cycles.use_denoising = True
    sc.cycles.denoising_input_passes, sc.cycles.denoising_prefilter = 'RGB_ALBEDO_NORMAL', 'ACCURATE'
    lit = shot(sc, os.path.join(d, 'lit.exr'))
    print('lit in', round(time.time() - t), 's')
    sc.view_layers[0].material_override = veil()
    sc.cycles.use_denoising = False
    sc.cycles.samples, sc.cycles.max_bounces = max(8, samples // 3), 0
    sc.world.node_tree.nodes['Background'].inputs[1].default_value = 0.0
    haze = shot(sc, os.path.join(d, 'haze.exr'))
    np.savez(out, lit=lit.astype(np.float16), haze=haze[..., :2].astype(np.float16), span=np.array(SPAN[side]))


PLUM = (12.0, 10.6)                            # how wide and high the picture of the plum tree is, and that of the wall behind it
WALLS = (18.0, 12.5)


def plum(seed=5):
    """An old plum tree in blossom after the snow: a bent trunk, branches that change their minds at every joint, straight young
    shoots, red flowers all along them, and snow lying on whatever is level enough to hold it."""
    from kyoto_view import smooth
    rng = np.random.default_rng(seed)
    S = Shape()
    twigs = []

    def bough(pts, r0, r1, depth=0):
        P = smooth(pts, 4)
        n = len(P)
        r = np.interp(np.linspace(0, 1, n), [0, 1], [r0, r1]) * (1 + 0.14 * np.sin(np.arange(n) * 1.9 + seed) * np.sin(np.arange(n) * 0.7))
        S.tube(P, r, 9, np.clip(0.45 + rng.normal(0, 0.2, n * 9), 0, 1), 0)
        d = np.gradient(P, axis=0)
        d /= np.linalg.norm(d, axis=1, keepdims=True) + 1e-9
        level = np.clip(1.35 - np.abs(d[:, 1]) * 1.55, 0, 1) * (0.75 + 0.5 * rng.random(n))
        if level.max() > 0.15:
            S.tube(P + np.array([0, 1, 0]) * (r * 0.62)[:, None], np.maximum(r * 1.08 * level + 0.028 * level, 0.002), 8, 0.9, 2)
        twigs.append((P, r0))
        return P
    trunk = bough([(4.0, -0.6, 0), (3.5, 1.3, 0.2), (2.5, 2.2, 0.0), (2.3, 3.6, -0.3), (1.2, 4.6, -0.2), (0.9, 5.7, 0.1), (-0.2, 6.5, 0.2)], 0.46, 0.17)
    arms = [[(2.4, 2.9, 0), (0.8, 3.0, 0.7), (-0.6, 2.5, 0.8), (-2.1, 3.1, 0.6), (-3.4, 2.8, 0.7), (-4.7, 3.5, 0.5)],
            [(1.6, 4.3, -0.2), (2.9, 5.4, -0.6), (3.2, 6.6, -0.5), (4.5, 7.3, -0.4), (4.7, 8.6, -0.3)],
            [(0.9, 5.4, 0.1), (-0.8, 5.2, -0.3), (-2.0, 5.9, -0.3), (-3.6, 5.7, 0.0), (-4.6, 6.6, 0.2), (-5.5, 6.5, 0.1)],
            [(-0.2, 6.5, 0.2), (-1.1, 7.6, 0.1), (-2.3, 7.9, -0.1), (-2.9, 9.0, 0.0)], [(-0.1, 6.4, 0.2), (0.9, 7.5, 0.0), (0.9, 8.6, -0.1), (1.8, 9.5, 0.0)],
            [(3.3, 1.6, 0.1), (4.5, 2.6, 0.3), (5.0, 3.9, 0.2), (5.6, 4.6, 0.1)]]
    for a in arms:
        P = bough(a, 0.17, 0.05)
        for i in range(rng.integers(5, 8)):
            t = rng.uniform(0.15, 0.95)
            p = P[int(t * (len(P) - 1))]
            up = rng.uniform(0.5, 1.45)
            s = rng.choice((-1, 1))
            L = rng.uniform(0.9, 2.1)
            q = p + np.array([s * L * math.cos(up), L * math.sin(up), rng.uniform(-0.4, 0.5)])
            bough([p, p * 0.5 + q * 0.5 + rng.normal(0, 0.10, 3), q], 0.045, 0.014, 1)
    at, out, k = [], [], []
    for P, r0 in twigs:
        n = int(len(P) * (2.6 if r0 < 0.1 else 1.0))
        for _ in range(n):
            i = rng.integers(0, len(P))
            v = rng.normal(size=3)
            v /= np.linalg.norm(v)
            at.append(P[i] + v * (0.05 + (0.06 if r0 < 0.1 else r0 * 0.8)))
            out.append(v + np.array([0, 0.25, 0.9]))
            k.append(np.clip(rng.normal(0.5, 0.25), 0, 1))
    at, out, k = np.array(at, F), np.array(out, F), np.array(k, F)
    petals = np.array([(r * math.sin(a), r * math.cos(a), c) for j in range(5) for a, r, c in ((2 * math.pi * j / 5 - 0.62, 0.30, 0.02), (2 * math.pi * j / 5 - 0.36, 0.95, 0.16), (2 * math.pi * j / 5, 1.04, 0.20), (2 * math.pi * j / 5 + 0.36, 0.95, 0.16))], F)
    S.leaves(at, out, 0.165 * rng.uniform(0.75, 1.2, len(at)), k, 1, petals, rng)
    n = out / np.linalg.norm(out, axis=1, keepdims=True)
    heart = np.array([(0.24 * math.sin(a), 0.24 * math.cos(a), 0.10) for a in np.arange(6) * math.pi / 3], F)
    S.leaves(at + n * 0.012, out, 0.165, np.full(len(at), 0.5, F), 3, heart, rng)
    return S


def rock(S, x, z, h, w, seed):
    """A stone from Lake Tai, all ridges and hollows, snow wherever it can lie."""
    n, m = 84, 72
    t, a = np.linspace(0, 1, n), np.arange(m) * 2 * math.pi / m
    A, T = np.meshgrid(a, t)
    c_, s_ = np.cos(A), np.sin(A)
    ridge = lambda k, e: 1 - np.abs(2.6 * noise2(c_ * k + 9 + T * 1.3 * k, s_ * k + T * h * 0.42 * k + seed * 2.7, e + seed, 3))
    body = 0.62 + 0.30 * np.sin(T * 6.3 + seed * 1.7) + 0.16 * np.sin(T * 14.0 + seed)
    r = w * np.maximum(body * (0.52 + 0.62 * ridge(1.15, 40)) + 0.17 * ridge(3.2, 60), 0.10) * np.clip(1.02 - T ** 5, 0, 1) ** 0.6
    sway = 0.42 * w * np.sin(T * 3.4 + seed)
    V = np.stack([x + c_ * r + sway, -1.8 + T * h + 0.12 * ridge(2.0, 80), z + s_ * r * 0.7], -1)
    i, j = np.meshgrid(np.arange(n - 1), np.arange(m), indexing='ij')
    j1 = (j + 1) % m
    q = np.stack([i * m + j, (i + 1) * m + j, (i + 1) * m + j1, i * m + j1], -1).reshape(-1, 4)
    P = V.reshape(-1, 3)
    N = np.cross(P[q[:, 1]] - P[q[:, 0]], P[q[:, 3]] - P[q[:, 0]])
    up = N[:, 1] / (np.linalg.norm(N, axis=1) + 1e-9)
    lie = up > 0.66
    S.add(P, [q], np.clip(0.15 + 0.75 * ridge(3.2, 60), 0, 1).ravel(), 5)
    S.add(P + np.array([0, 0.07, 0]), [q[lie]], 0.9, 2)


def window(out, px=60, samples=64):
    """What stands behind the window of the warm chamber."""
    import os
    import tempfile
    from mathutils import Vector
    sc = scene('middle', 1, samples)
    if os.environ.get('THREADS'):
        sc.render.threads_mode, sc.render.threads = 'FIXED', int(os.environ['THREADS'])
    bpy.data.objects['sun'].rotation_euler = Vector((-0.55, -0.62, 0.62)).to_track_quat('Z', 'Y').to_euler()     # over the hall's own roof
    mats = [shaded('bark', '#1c1412', '#4a362c'), shaded('flower', '#a8102c', '#f0506a', 0.35), shaded('snow', '#e6ebf3', '#f2f5fa'), shaded('heart', '#e0b040', '#f0d070'), shaded('red wall', '#8a2214', '#b0341e'), shaded('rock', '#5a6266', '#a8aca8')]
    tree = plum().mesh('tree', mats)
    tree.polygons.foreach_set('use_smooth', np.ones(len(tree.polygons), bool))
    o = stand(sc, tree, 0, -1.6, -6.0, 1.0, 0.0)
    S = Shape()
    S.add([(-40, -1.8, 6), (40, -1.8, 6), (40, -1.4, -17), (-40, -1.4, -17)], [[(0, 1, 2, 3)]], 0.4, 2)
    flat(S, [(-40, -2, -16), (40, -2, -16), (40, 2.5, -16), (-40, 2.5, -16)], [0.35, 0.45, 0.7, 0.6], 4)
    rock(S, -5.4, -11.0, 5.2, 1.3, 1), rock(S, -7.6, -12.5, 3.0, 1.1, 4), rock(S, 7.2, -12.0, 2.6, 1.2, 2)
    walls = [S.mesh('walls', mats)]
    Q = Shape()
    T = placed(0, 2.45, -16.0)
    box(Q, -40, 40, 1.9, 2.6, -16.2, -15.7, 0.5, GREEN), box(Q, -40, 40, 2.2, 2.34, -16.2, -15.6, 0.5, GOLD)
    roof(Q, T, 40.0, 1.3, 0.0, 1.15, gable=1.0, seed=91, lift=0.0, crown=0.36, pitch=0.52)
    H, J = Shape(), Shape()                                                # halls far behind it, whole, and drawn small
    gate(H, 0, 0, 0, W=30.0, D=13.0, nx=9, nz=2, h1=12.0, gable=7.0, seed=92, open_=())
    gate(J, 0, 0, 0, W=15.0, D=12.0, nx=5, nz=2, h1=12.0, gable=6.0, seed=95, open_=())
    tiles = [shaded('tile', '#d98a0a', '#f1f4fa', rough=0.22), shaded('snow2', '#e3e8f0', '#eef1f7'), shaded('red', '#4a0f0a', '#a92a17'), shaded('blue', '#0f2a5c', '#2a5fa8'), shaded('green', '#0f4a3c', '#2f8a68'), shaded('gold', '#7c5a20', '#dcae4c', rough=0.3), shaded('marble', '#b9b4aa', '#efece5'), shaded('dark', '#120d0c', '#2a1a16')]
    back = [stand(sc, walls[0], 0, 0, 0, 1.0, 0.0), stand(sc, Q.mesh('coping', tiles), 0, 0, 0, 1.0, 0.0)]
    back += [stand(sc, H.mesh('hall', tiles), -3.6, -0.9, -60, 0.155, 0.0), stand(sc, J.mesh('tower', tiles), 6.3, 0.2, -80, 0.115, 0.0)]
    cam = sc.camera
    cam.data.type, cam.data.clip_start, cam.data.clip_end = 'ORTHO', 0.1, 300
    sc.cycles.use_denoising = True
    sc.cycles.denoising_input_passes, sc.cycles.denoising_prefilter = 'RGB_ALBEDO_NORMAL', 'ACCURATE'
    sc.render.film_transparent = True
    got = {}
    for name, (w, h), ghosts in (('tree', PLUM, back), ('wall', WALLS, [o])):
        for q in back + [o]:
            q.visible_camera = q not in ghosts
        cam.data.ortho_scale = w
        cam.location = Vector((0, 40, h / 2 - 1.6 if name == 'tree' else h / 2 - 1.9))
        cam.location.y, cam.rotation_euler = -40, (math.pi / 2, 0, 0)
        sc.render.resolution_x, sc.render.resolution_y = round(w * px), round(h * px)
        got[name] = shot(sc, os.path.join(tempfile.mkdtemp(), 'w.exr'))
    c = got['wall']
    sky = heaven(np.linspace(-20, 20, c.shape[1]), np.linspace(24, 6, c.shape[0])).astype(F)
    c[..., :3] += sky * (1 - np.clip(c[..., 3:4], 0, 1))
    np.savez(out, tree=got['tree'].astype(np.float16), wall=c.astype(np.float16))


STOPS = [(0, '#f3e6d2'), (2.5, '#e6e4e0'), (6, '#bcd0e4'), (12, '#86b1de'), (22, '#5c93d2'), (40, '#3f78bf'), (90, '#2459a0')]
_SKY = {}


def heaven(az, el):
    """The winter sky over it: long clouds breaking up after the snow. The clouds are marched once, coarsely, and enlarged."""
    import skies as S
    if not _SKY:
        a, e = np.arange(-60, 60.01, 0.16), np.arange(0.0, 40.01, 0.16)
        cl = S.Clouds(seed=11, base=1900.0, top=2700.0, cover=0.52, size=7600.0, patch=26000.0, thick=0.0075, rise=0.42, drift=(900.0, 2500.0))
        _SKY['v'] = (a, e, S.sky(a, e, SUN, cl, STOPS, '#ffe6c4', 0.9, haze=30000.0, light=1.15, shade='#a9bdd8', side=(SUN[0], 24.0)))
    a, e, c = _SKY['v']
    x, y = np.interp(az, a, np.arange(len(a))), np.interp(np.maximum(el, 0), e, np.arange(len(e)))
    i, j = np.minimum(x.astype(int), len(a) - 2), np.minimum(y.astype(int), len(e) - 2)
    u, v = (x - i)[None, :, None], (y - j)[:, None, None]
    return (c[j][:, i] * (1 - u) + c[j][:, i + 1] * u) * (1 - v) + (c[j + 1][:, i] * (1 - u) + c[j + 1][:, i + 1] * u) * v


def finish(npz):
    """The sky behind it, a thin cold haze before it: colours (linear), the top row first."""
    z = np.load(npz)
    lit, haze = z['lit'].astype(F), z['haze'].astype(F)
    az0, az1, el0, el1 = z['span']
    h, w = lit.shape[:2]
    az, el = az0 + (np.arange(w) + 0.5) * (az1 - az0) / w, el1 - (np.arange(h) + 0.5) * (el1 - el0) / h
    sky = heaven(az, el).astype(F)
    a = np.clip(lit[..., 3:4], 0, 1)
    cover = np.clip(a, 1e-3, 1)
    thick = np.clip(haze[..., :1] / cover, 0, 1) ** 1.45
    air = np.array(rgb('#d3dfee'), F) * 0.95
    c = lit[..., :3] / cover
    c = c * (1 - thick) + air * thick
    return c * a + sky * (1 - a)


if __name__ == '__main__':
    a = sys.argv[1:]
    jpg = a.pop() if a[-1].endswith('.jpg') else None
    if a[0] == 'render':
        render(a[1], a[2], *([float(a[3])] if len(a) > 3 else []), *([int(a[4])] if len(a) > 4 else []))
    if a[0] == 'window':
        window(a[1], *([int(a[2])] if len(a) > 2 else []), *([int(a[3])] if len(a) > 3 else []))
    if jpg:
        from PIL import Image
        import skies as S
        if a[0] == 'window':
            z = np.load(a[1])
            c, t = z['wall'].astype(F)[..., :3], z['tree'].astype(F)
            y, x = c.shape[0] - t.shape[0] - round(0.3 * c.shape[1] / WALLS[0]), (c.shape[1] - t.shape[1]) // 2
            c[y:y + t.shape[0], x:x + t.shape[1]] = t[..., :3] + c[y:y + t.shape[0], x:x + t.shape[1]] * (1 - np.clip(t[..., 3:4], 0, 1))
        else:
            c = finish(a[2] if a[0] == 'render' else a[1])
        Image.fromarray((S.srgb(S.soft(np.clip(c, 0, None))) * 255).astype('u1')).save(jpg, quality=92)
