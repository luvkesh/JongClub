"""The Majlis's own furniture (see lit_set.py): a low armchair of carved teak with a pierced back, a woven seat and a row of
turned bobbins under each arm; a round tray of beaten brass on a folding stand; coffee, dates and rosewater; and a wide shade
of coiled palm leaf with a brass light in it.
"""
import math

import numpy as np
from mathutils import Vector

import fahidi_art
from lit_gulf import dallah, finjan, sprinkler
from lit_kit import FLOOR_Y, M, X, Build
from lit_parts import reveal, ring, screen, shine, star_cross
from lit_rooms import BRASS, round_
from lit_set import AT, SIDE_D, SIDE_T, Bench, along, corners, curve, disc, horn, nail, printed, quilt, rrect, sweep, turned
from arches import bezier

ART = fahidi_art.layout()[1]
TEAK = M('timber', '#8a5836', 0.75)
DEEP = M('timber', '#643e27', 0.8)
SHADE = M('timber', '#4a2d1d', 0.85)
RED = M('cloth', '#b2282a', fine=1.2)
WINE = M('plain', '#5a161a', 0.95)
CORD = M('plain', '#e2d3b2', 0.95)
INK = M('plain', '#2a1f1b', 0.95)
PALM = ('#dcbd86', '#d2b077', '#e2c794')
DYES = dict(r='#9c2a26', k='#33241d', g='#2f6b4a', o='#cf6f2a', p='#74305c')
WHITE = M('plain', '#f6f1e4', 0.14)
MADDER = M('plain', '#8e2420', 0.14)
GILT = M('plain', '#c79a3f', 0.22, 1.0)
COFFEE = M('plain', '#a9792c', 0.1)
WORN = M('plain', '#9a6c2c', 0.5, 1.0)          # brass gone dark in the grooves
STAR = 2.4                                        # one star of the carved gypsum, as it is scanned


def carved(tint, size, rough=0.9, metal=0.0):
    """Carving in teak or brass, a star every `size` units."""
    return M('gypsum', tint, rough, metal, fine=STAR / size)


CARVED, CHASED = '#865230', '#e8bd68'


def chips(B, m, F, a, b, y0, y1, n, deep=0.020):
    """A strip from `a` to `b` in plan, facing `n`, cut with a row of diamonds as a carver does it with a chisel."""
    a, b, n = Vector(a), Vector(b), Vector(n).normalized()
    k = max(1, round((b - a).length / (y1 - y0)))
    c, j = B.chart(m.dens), B.jit()
    ym, w = (y0 + y1) / 2, (b - a).length / k
    at = lambda u, y, d=0.0: tuple(Vector((a.x + (b.x - a.x) * u / k, y, a.y + (b.y - a.y) * u / k)) - n * d)
    for i in range(k):
        L, R, D, U, C = (i, ym), (i + 1, ym), (i + 0.5, y0), (i + 0.5, y1), (i + 0.5, ym)
        for tri in ((L, (i, y0), D), (D, (i + 1, y0), R), (R, (i + 1, y1), U), (U, (i, y1), L), (L, D, C), (D, R, C), (R, U, C), (U, L, C)):
            P = [Vector(at(u, y, deep if (u, y) == C else 0.0)) for u, y in tri]
            q = (P[1] - P[0]).cross(P[2] - P[0]).normalized()
            uv = [(u * w, y) for u, y in tri]
            B.poly(m, F, P, tuple(q if q.dot(n) > 0 else -q), [(u + j[0], v + j[1]) for u, v in uv], c, uv)


def ogee(w, rise, n=9):
    """The line of a crest: flat at its ends, drawn up to a point."""
    h = w / 2
    left = bezier((-h, 0.0), (-h * 0.56, rise * 0.04), (-h * 0.30, rise * 0.20), (-h * 0.145, rise * 0.56), n) + bezier((-h * 0.145, rise * 0.56), (-h * 0.07, rise * 0.74), (-h * 0.02, rise * 0.84), (0.0, rise), 5)[1:]
    return left + [(-x, y) for x, y in left[:-1]][::-1]


def chair():
    B = Build('corner', 21)
    F = X()
    line = curve([(0, y, z) for y, z in ((0.0, 0.60), (0.5, 0.52), (0.95, 0.475), (1.25, 0.485), (1.8, 0.56), (2.26, 0.645))], 10)
    ys, zs = [p.y for p in line], [p.z for p in line]
    back = lambda y: float(np.interp(y, ys, zs))
    W, A = 0.59, 1.50                                   # where the posts stand, and the height of the arms
    for sx in (-1, 1):
        fr = []
        for i, p in enumerate(line):
            t = (line[min(i + 1, 10)] - line[max(i - 1, 0)]).normalized()
            k = float(np.interp(p.y, (0, 0.8, 1.3, 2.3), (0.76, 1.0, 1.0, 0.86)))
            fr.append((Vector((sx * W, p.y, p.z)), Vector((1, 0, 0)), Vector((1, 0, 0)).cross(t), (k, k)))
        sweep(B, TEAK, F, rrect(0.112, 0.118, 0.02, 2), fr)
        T = F.at(sx * W, line[-1].y, line[-1].z, pitch=0.16)
        B.lathe(BRASS, T, [(0.056, -0.006), (0.060, 0.010), (0.046, 0.026), (0.030, 0.040), (0.030, 0.052), (0.052, 0.078), (0.060, 0.108), (0.050, 0.142), (0.026, 0.168), (0.014, 0.186), (0.016, 0.196), (0.0, 0.212)], seg=10)
        # the front leg: square below, turned where it carries the arm
        x, z = sx * 0.62, -0.52
        turned(B, F, [(x, 0, z), (x, 0.87, z)], [(0.10, [0.036, 0.050, 0.046], BRASS), (0.16, [0.040, 0.046, 0.058], TEAK), (0.05, [0.066, 0.072, 0.066], DEEP), (0.30, [0.052, 0.074, 0.080, 0.070, 0.054], TEAK), (0.05, [0.066, 0.072, 0.066], DEEP), (0.08, [0.056, 0.064], TEAK)], 10)
        B.block(TEAK, F, x - 0.071, x + 0.071, 0.86, 1.045, z - 0.071, z + 0.071, 0.014, 'y')
        for n, V in ((0, F.at(x, 0.952, z - 0.0712, yaw=math.pi)), (1, F.at(x + sx * 0.0712, 0.952, z, yaw=sx * math.pi / 2))):
            B.lathe(BRASS, V.at(pitch=math.pi / 2), [(0.044, 0.0), (0.044, 0.007), (0.030, 0.013), (0.022, 0.010), (0.012, 0.020), (0.0, 0.022)], seg=12)
        turned(B, F, [(x, 1.045, z), (x, A - 0.035, z)], [(0.06, [0.050, 0.044], DEEP), (0.10, [0.036, 0.050, 0.036], TEAK), (0.20, [0.034, 0.052, 0.058, 0.046, 0.034], TEAK), (0.05, [0.046, 0.050, 0.046], BRASS), (0.06, [0.036, 0.046], TEAK)], 10)
        # The arm: broad, dipping a little to where the hand rests, its end rolled over a boss of brass.
        run = curve([(sx * (W + 0.012), A + 0.055, back(A) - 0.045), (sx * 0.625, A + 0.012, 0.22), (sx * 0.64, A - 0.004, -0.12), (sx * 0.638, A + 0.004, -0.44), (sx * 0.632, A - 0.004, -0.60)], 10)
        fr = []
        for i, p in enumerate(run):
            t = (run[min(i + 1, 10)] - run[max(i - 1, 0)]).normalized()
            a = t.cross(Vector((0, 1, 0))).normalized()
            k = 0.80 + 0.28 * math.sin(math.pi / 2 * i / 10)
            fr.append((p, a, a.cross(t), (k, 1.0)))
        sweep(B, TEAK, F, rrect(0.136, 0.062, 0.022, 2), fr)
        V = F.at(sx * 0.632, A - 0.045, -0.615, roll=math.pi / 2)
        B.lathe(TEAK, V, [(0.0, -0.0735), (0.066, -0.0735), (0.076, -0.062), (0.076, 0.062), (0.066, 0.0735), (0.0, 0.0735)], seg=18, hard=50)
        for s in (-1, 1):
            B.lathe(BRASS, F.at(sx * 0.632 + s * 0.0735, A - 0.045, -0.615, roll=-s * math.pi / 2), [(0.044, 0.0), (0.044, 0.006), (0.030, 0.012), (0.018, 0.010), (0.0, 0.022)], seg=12)
        # bobbins between the seat and the arm
        for i in range(5):
            t = (i + 1) / 6
            zz = -0.45 + 0.86 * t
            x0 = sx * (0.645 - 0.075 * t)
            turned(B, F, [(x0, 1.03, zz), (x0 + sx * 0.01, float(np.interp(-zz, [-p.z for p in run], [p.y for p in run])) - 0.026, zz)],
                   [(0.05, [0.015, 0.013], TEAK), (0.10, [0.016, 0.028, 0.016], TEAK), (0.03, [0.013, 0.013], TEAK), (0.13, [0.018, 0.034, 0.018], DEEP), (0.03, [0.013, 0.013], TEAK), (0.10, [0.016, 0.028, 0.016], TEAK), (0.05, [0.013, 0.015], TEAK)], 6)
        # the low rail that ties front to back
        B.tube(TEAK, F, [(sx * 0.62, 0.335, -0.49), (sx * 0.605, 0.345, 0.0), (sx * W, 0.355, back(0.355) - 0.03)], 0.026, 7)
    B.tube(TEAK, F, [(-0.605, 0.345, 0.0), (0.0, 0.345, 0.0), (0.605, 0.345, 0.0)], 0.024, 7)

    # The back: a field cut through in stars and crosses, held in a moulded frame. The cushion leans on its front.
    y0, y1 = 1.30, 2.06
    lean = math.atan2(back(y1) - back(y0), y1 - y0)
    T = F.at(0, (y0 + y1) / 2, (back(y0) + back(y1)) / 2, pitch=lean)
    h = (y1 - y0) / 2 / math.cos(lean)
    w = W - 0.045
    bar = 0.075
    inner = lambda x, y: abs(x) < w and abs(y) < h - bar + 0.02
    s = 0.232
    for V, thick in ((T, 0.032), (T.at(yaw=math.pi), 0.0)):
        cells = [(mid, cell) for mid, cell in star_cross(-2.5 * s, 2.5 * s, -1.5 * s, 1.5 * s, s) if inner(*mid)]
        if thick:
            screen(B, TEAK, V, cells, 0.016, thick, 0.034, 0.005)
        else:
            for _, cell in cells:
                q = ring(cell, -0.017)
                for i in range(len(cell)):
                    j = (i + 1) % len(cell)
                    B.poly(SHADE, V, [(*cell[i], 0.016), (*cell[j], 0.016), (*q[j], 0.016), (*q[i], 0.016)], (0, 0, 1))
        B.frame(DEEP if thick else TEAK, V, -w, w, -h, h, [(0.0, 0.034), (bar - 0.016, 0.034), (bar - 0.004, 0.026), (bar, 0.012)])
        for y, d in ((-h, -1), (h, 1)):
            B.quad(TEAK, V, (-w, y, 0.0), (w, y, 0.0), (w, y, 0.034), (-w, y, 0.034), 'x', (0, d, 0))
        for sx in (-1, 1):                              # a nail in each corner of the frame, and three between
            for y in (-h + 0.035, 0.0, h - 0.035):
                nail(B, V, (sx * (w - 0.036), y, 0.034), (0, 0, 1), 0.014)
        for x in (-0.27, 0.0, 0.27):
            for y in (-h + 0.035, h - 0.035):
                nail(B, V, (x, y, 0.034), (0, 0, 1), 0.014)
    # bobbins under it, down to the seat
    for i in range(7):
        x = -0.45 + 0.15 * i
        turned(B, F, [(x, 1.02, back(1.02) - 0.004), (x, y0 + 0.02, back(y0 + 0.02))], [(0.05, [0.014, 0.013], TEAK), (0.12, [0.015, 0.027, 0.015], DEEP if i % 2 else TEAK), (0.05, [0.013, 0.014], TEAK)], 7)

    # The crest: drawn up to a point like the door of the room, with a star cut in it and a line of brass along its edge.
    T = F.at(0, 2.055, back(2.055), pitch=0.185)
    rise = 0.40
    top = [(x, 0.105 + y) for x, y in ogee(2 * W - 0.10, rise)]
    out = [(top[0][0], 0.0), *top, (top[-1][0], 0.0)]
    ln = out[1:-1]
    for s_ in (1, -1):
        z = 0.034 * s_
        inn = [(0.92 * x, 0.030 + (y - 0.0) * 0.80) for x, y in [(top[0][0], 0.0)] + top + [(top[-1][0], 0.0)]]
        B.face(TEAK, T, out[::s_], z, holes=[inn[::s_]], n=(0, 0, s_))
        for a, b in zip(inn, inn[1:] + inn[:1]):
            q = (a[1] - b[1], b[0] - a[0])
            B.poly(DEEP, T, [(*a, z), (*b, z), (*b, z - 0.014 * s_), (*a, z - 0.014 * s_)], (-q[0], -q[1], 0))
        c = 0.30                                        # one great star in the middle, smaller towards the ends
        B.poly(carved(CARVED, c), T, [(*p, z - 0.013 * s_) for p in inn[::s_]], (0, 0, s_), [(p[0] * s_ + c / 2 + 8 * c, p[1] - 0.158 + c / 2 + 8 * c) for p in inn[::s_]])
        B.tube(BRASS, T, [(x * 0.985, y - 0.012, z) for x, y in ln], 0.0075, 5)
        for p, _ in along([(x * 0.955, y - 0.043) for x, y in ln], 0.092):
            nail(B, T, (p.x, p.y, z), (0, 0, s_), 0.0115)
    for a, b in zip(out, out[1:]):
        d = Vector((b[0] - a[0], b[1] - a[1])).normalized()
        B.poly(TEAK, T, [(*a, 0.034), (*b, 0.034), (*b, -0.034), (*a, -0.034)], (-d.y, d.x, 0))
    B.quad(TEAK, T, (top[0][0], 0, -0.034), (top[-1][0], 0, -0.034), (top[-1][0], 0, 0.034), (top[0][0], 0, 0.034), 'x', (0, -1, 0))
    B.lathe(BRASS, T.at(0, 0.105 + rise - 0.012, 0), [(0.012, 0.0), (0.030, 0.014), (0.036, 0.034), (0.026, 0.056), (0.010, 0.070), (0.014, 0.080), (0.0, 0.100)], seg=10)

    # The seat: a rail cut with a band of stars between two lines of nails, and under it an apron that ends in points.
    plan = {'back': ((W, 0.47), (-W, 0.47)), 'left': ((-W, 0.47), (-0.655, -0.555)), 'front': ((-0.655, -0.555), (0.655, -0.555)), 'right': ((0.655, -0.555), (W, 0.47))}
    for name, (a, b) in plan.items():
        a, b = Vector(a), Vector(b)
        t = (b - a).normalized()
        L = (b - a).length
        n = Vector((t.y, -t.x))
        n = n if n.dot((a + b) / 2) > 0 else -n
        a, b = a + t * 0.055, b - t * 0.055
        L -= 0.11
        N = (n.x, 0, n.y)
        at = lambda d, o=0.0: a + t * d + n * o
        B.run(TEAK, F, [(-0.05, 0.858), (-0.006, 0.858)] + round_(-0.006, 0.868, 0.010, -90, 90, 3) + [(-0.004, 0.878), (-0.004, 0.886)], [tuple(at(d)) for d in (0, 0.1, L / 2, L - 0.1, L)])
        chips(B, TEAK, F, at(0, -0.004), at(L, -0.004), 0.886, 0.998, N)
        B.run(TEAK, F, [(-0.004, 0.998)] + round_(-0.004, 1.014, 0.016, -90, 90, 4) + [(-0.06, 1.030)], [tuple(at(d)) for d in (0, 0.1, L / 2, L - 0.1, L)])
        # the apron: a board whose lower edge runs in two curves to a point and up again
        E = 0.155
        low = [(0.0, 0.86 - E)] + [(L * u, 0.86 - E + (E - 0.028) * v) for u, v in ((0.045, 0.30), (0.10, 0.60), (0.18, 0.83), (0.28, 0.95), (0.38, 1.0))]
        half = low + [(L * 0.44, 0.86 - 0.035), (L * 0.475, 0.86 - 0.052), (L * 0.5, 0.86 - 0.085)]
        edge = half + [(L - d, y) for d, y in half[:-1]][::-1]
        for o, nn in ((-0.018, 1), (-0.046, -1)):
            for (d0, e0), (d1, e1) in zip(edge, edge[1:]):
                p, q = at(d0, o), at(d1, o)
                B.poly(TEAK, F, [(p.x, e0, p.y), (q.x, e1, q.y), (q.x, 0.862, q.y), (p.x, 0.862, p.y)], (n.x * nn, 0, n.y * nn), [(d0 + 0.7, e0), (d1 + 0.7, e1), (d1 + 0.7, 0.862), (d0 + 0.7, 0.862)])
        for (d0, e0), (d1, e1) in zip(edge, edge[1:]):
            p, q, u, v = at(d0, -0.018), at(d1, -0.018), at(d1, -0.046), at(d0, -0.046)
            B.poly(DEEP, F, [(p.x, e0, p.y), (q.x, e1, q.y), (u.x, e1, u.y), (v.x, e0, v.y)], (0, -1, 0))
        for p, _ in along([tuple(at(0.03)), tuple(at(L - 0.03))], 0.096):
            nail(B, F, (p.x + n.x * 0.010, 1.014, p.y + n.y * 0.010), N, 0.0125)
    seat = corners([(-0.560, 0.44), (0.560, 0.44), (0.625, -0.565), (-0.625, -0.565)], 0.09, 4)
    dome = [(0.0, 0.205), (0.3, 0.2), (0.55, 0.19), (0.75, 0.172), (0.88, 0.148), (0.95, 0.122), (0.985, 0.095), (1.0, 0.07), (0.995, 0.03), (0.985, 0.0)]
    printed(B, F, seat, dome, 1.032, ART['cush0'])
    B.tube(CORD, F, [(p.x, 1.100, p.y) for p in seat], 0.0125, 5, closed=True)
    T = F.at(0, 1.66, back(1.66) - 0.060, pitch=-0.135, yaw=math.pi)
    quilt(B, T, 0.92, 0.66, ART['cush1'], 0.085, WINE, CORD)
    for sx in (-1, 1):                                  # a knot of wool at each upper corner of the cushion
        U = T.at(sx * 0.46, 0.33, 0.0)
        B.ball(INK, U, 0, 0, 0, 0.026, 7, 5)
        for i in range(5):
            a = i * 1.26
            horn(B, RED if i % 2 else INK, U, [(0, 0, 0), (sx * 0.03 + 0.012 * math.cos(a), -0.035, 0.018 + 0.012 * math.sin(a)), (sx * 0.04 + 0.022 * math.cos(a), -0.120, 0.016 + 0.018 * math.sin(a))], (0.011, 0.012, 0.007), 4, 3)
    return B


def stitches(path, n):
    """The same closed line in `n` even stitches."""
    P = [Vector(p) for p in path] + [Vector(path[0])]
    return [(p.x, p.y) for p, _ in along([tuple(q) for q in path], sum((b - a).length for a, b in zip(P, P[1:])) / n, True)]


def coil(B, F, path, y0, y1, k, dye, rows, seg=3, face=1):
    """The side of a basket: `rows` coils of palm leaf one on another along a closed `path`, scaled from 1 to `k` on the
    way up, seen from outside or, with `face` -1, from inside. `dye(row, stitch)` names what a stitch is dyed with."""
    n = len(path)
    r = (y1 - y0) / rows / 2
    for i in range(rows):
        t = (i + 0.5) / rows
        c, y = 1 + (k - 1) * t, y0 + (y1 - y0) * t
        for j in range(n):
            a, b = Vector(path[j]), Vector(path[(j + 1) % n])
            d = (b - a).normalized()
            o = Vector((-d.y, d.x))
            o = o * (face if o.dot(a) > 0 else -face)
            col = dye(i, j)
            m = M('plain', DYES[col] if col else PALM[(i * 7 + j * 3) % 3], 0.92)
            for e in range(seg):
                p, q = (math.pi * (x / seg - 0.5) for x in (e, e + 1))
                at = lambda s, u: (s.x * c + o.x * r * 1.15 * math.cos(u), y + r * math.sin(u), s.y * c + o.y * r * 1.15 * math.cos(u))
                nn = lambda u: (o.x * math.cos(u), math.sin(u), o.y * math.cos(u))
                B.poly(m, F, [at(a, p), at(b, p), at(b, q), at(a, q)], [nn(p), nn(p), nn(q), nn(q)])


def bound(B, F, path, y, r, dyes=('r', None, None, 'k', None, None)):
    """The rim of a basket, bound over and over."""
    n = len(path)
    for j in range(n):
        a, b = Vector(path[j]), Vector(path[(j + 1) % n])
        col = dyes[j % len(dyes)]
        B.tube(M('plain', DYES[col] if col else PALM[j % 3], 0.92), F, [(a.x, y, a.y), (b.x, y, b.y)], r, 5)


def teeth(i, j):
    """Triangles in two dyes, two coils high."""
    q = j % 6
    return None if i not in (1, 2) or not (q < 5 if i == 1 else 1 <= q < 4) else 'rk'[(j // 6) % 2]


def hoop(B, m, F, r0, r1, y, turns, size, seg=48):
    """A ring chased with `turns` stars."""
    for i in range(seg):
        a, b = 2 * math.pi * i / seg, 2 * math.pi * (i + 1) / seg
        u0, u1 = turns * size * i / seg, turns * size * (i + 1) / seg
        B.poly(m, F, [(r1 * math.cos(a), y, r1 * math.sin(a)), (r1 * math.cos(b), y, r1 * math.sin(b)), (r0 * math.cos(b), y, r0 * math.sin(b)), (r0 * math.cos(a), y, r0 * math.sin(a))], (0, 1, 0), [(u0, 0), (u1, 0), (u1, size), (u0, size)])


def side():
    B = Build('corner', 33)
    F = X()
    T, R = SIDE_T, 1.2
    seg = 48
    # The tray: a star chased in its middle and a band of them near the rim, its lip turned over a wire.

    y = T
    c = 0.62
    for i in range(seg):
        a, b = 2 * math.pi * i / seg, 2 * math.pi * (i + 1) / seg
        P = [(0, y, 0), (0.31 * math.cos(a), y, 0.31 * math.sin(a)), (0.31 * math.cos(b), y, 0.31 * math.sin(b))]
        B.poly(carved(CHASED, c, 0.42, 1.0), F, P, (0, 1, 0), [(p[0] + c / 2 + 2 * c, p[2] + c / 2 + 2 * c) for p in P])
    for r0, r1, m in ((0.31, 0.325, WORN), (0.325, 0.345, BRASS), (0.345, 0.360, WORN), (0.590, 0.602, WORN), (0.84, 0.852, WORN), (0.852, 0.872, BRASS), (1.032, 1.052, BRASS), (1.052, 1.064, WORN)):
        disc(B, F, m, r0, r1, y, seg)
    hoop(B, carved(CHASED, 0.16, 0.42, 1.0), F, 0.872, 1.032, y, 37, 0.16, seg)
    hoop(B, carved(CHASED, 0.23, 0.42, 1.0), F, 0.360, 0.590, y, 13, 0.23, seg)
    hoop(B, carved(CHASED, 0.238, 0.42, 1.0), F, 0.602, 0.840, y, 19, 0.238, seg)
    B.lathe(BRASS, F, [(1.064, T), (1.085, T + 0.004), (1.115, T + 0.030), (1.150, T + 0.052), (1.172, T + 0.058)] + round_(1.178, T + 0.058, 0.014, 110, -110, 4) + [(1.150, T + 0.036), (1.100, T - 0.010), (1.050, T - 0.028), (0.0, T - 0.030)], seg=seg, hard=60)
    # The stand: eight leaves of teak hinged into a zigzag, each cut to a pointed arch with a star let into it.
    top = T - 0.030
    pts = [((0.90 if i % 2 else 0.63) * math.cos(math.pi / 4 * i + math.pi / 8), (0.90 if i % 2 else 0.63) * math.sin(math.pi / 4 * i + math.pi / 8)) for i in range(8)]
    for i in range(8):
        a, b = Vector(pts[i]), Vector(pts[(i + 1) % 8])
        L = (b - a).length
        mid = (a + b) / 2
        t = (b - a) / L
        o = Vector((t.y, -t.x))
        o = o if o.dot(mid) > 0 else -o
        V = F.at(mid.x, 0, mid.y, yaw=math.atan2(o.x, o.y))
        h = L / 2 - 0.028
        door = [(-0.175, 0.055), (-0.175, 0.44)] + [(x, 0.44 + v) for x, v in bezier((-0.175, 0.0), (-0.175, 0.125), (-0.10, 0.195), (0.0, 0.250), 7)[1:]]
        door = door + [(-x, v) for x, v in door[:-1]][::-1]
        star = star_at(0.0, 0.840, 0.093)
        for s, V_ in ((1, V.at(0, 0, 0.022)), (-1, V.at(0, 0, -0.022, yaw=math.pi))):
            outline = [(-h, 0.055), *door, (h, 0.055), (h, top - 0.15), (-h, top - 0.15)]
            B.face(TEAK, V_, outline, 0.0, holes=[star], grain='y')
            chips(B, TEAK, V_, (-h, 0.002), (h, 0.002), top - 0.142, top - 0.024, (0, 0, 1))
            for y_, w_ in ((top - 0.150, 0.010), (top - 0.013, 0.013)):
                B.run(DEEP, V_, [(0.0, y_ - w_), (0.009, y_ - w_ * 0.5), (0.009, y_ + w_ * 0.5), (0.0, y_ + w_)], [(-h, 0.0), (h, 0.0)])
        for a_, b_ in zip(door, door[1:]):
            q = Vector((b_[1] - a_[1], a_[0] - b_[0]))
            c_ = Vector((0, 0.40)) - Vector(a_)
            q = q if q.dot(c_) > 0 else -q
            B.poly(DEEP, V, [(*a_, 0.022), (*b_, 0.022), (*b_, -0.022), (*a_, -0.022)], (q.x, q.y, 0))
        for a_, b_ in zip(star, star[1:] + star[:1]):
            q = Vector((0.0, 0.840)) - (Vector(a_) + Vector(b_)) / 2
            B.poly(DEEP, V, [(*a_, 0.022), (*b_, 0.022), (*b_, -0.022), (*a_, -0.022)], (q.x, q.y, 0))
        # the post at the fold, on a brass foot
        x, z = pts[i]
        far = i % 2
        k = 1.0 if far else 0.86
        turned(B, F, [(x, 0, z), (x, top, z)], [(0.045, [0.030 * k, 0.046 * k, 0.040 * k], BRASS), (0.12, [0.032 * k, 0.040 * k], TEAK), (0.03, [0.048 * k, 0.048 * k], DEEP), (0.30, [0.036 * k, 0.041 * k], TEAK), (0.05, [0.047 * k, 0.047 * k], BRASS), (0.30, [0.041 * k, 0.036 * k], TEAK), (0.03, [0.048 * k, 0.048 * k], DEEP), (0.16, [0.038 * k, 0.040 * k], TEAK)], 8)
    # The basket for the player's gold: palm leaf coiled into a low box, lined with red wool.
    V = F.at(AT['purse'][0] - 0.01, T, AT['purse'][1])
    w, d, h = 0.86, 0.74, 0.085
    path = stitches([(p.x, p.y) for p in corners([(-w / 2 + 0.03, d / 2 - 0.03), (w / 2 - 0.03, d / 2 - 0.03), (w / 2 - 0.03, -d / 2 + 0.03), (-w / 2 + 0.03, -d / 2 + 0.03)], 0.15, 7)], 72)
    coil(B, V, path, 0.0, h, 1.03, teeth, 4, 2)
    inside = [(x * 0.958, z * 0.952) for x, z in path]
    coil(B, V, inside, 0.012, h, 1.03, lambda i, j: None, 3, 1, -1)
    bound(B, V, [(x * 1.005, z * 1.004) for x, z in path], h + 0.004, 0.0175)
    for k0, k1 in ((0.0, 0.5), (0.5, 1.0)):
        for a, b in zip(inside, inside[1:] + inside[:1]):
            P = [(a[0] * k1, 0.0135, a[1] * k1), (b[0] * k1, 0.0135, b[1] * k1)] + ([(b[0] * k0, 0.0135, b[1] * k0), (a[0] * k0, 0.0135, a[1] * k0)] if k0 else [(0, 0.0135, 0)])
            B.poly(RED, V, P, (0, 1, 0), [(p[0] * 1.6 + 1.3, p[2] * 1.6 + 0.6) for p in P])
    return B


def star_at(x, y, r):
    """An eight-pointed star, two squares laid over each other."""
    k = r * 0.7654
    return [(x + (r if i % 2 == 0 else k) * math.sin(math.pi / 8 * i), y + (r if i % 2 == 0 else k) * math.cos(math.pi / 8 * i)) for i in range(16)]


def cup(B, F, x, y, z, over=False):
    """A coffee cup like the four the game puts at the seats (fineCup in sideTables.ts), or one turned over to dry."""
    k = 2.2
    T = F.at(x, y + (0.0486 * k if over else 0), z, pitch=math.pi if over else 0)
    prof = [(0.0, 0.004), (0.02, 0.003), (0.0215, 0), (0.0245, 0.0065), (0.028, 0.0085), (0.0375, 0.0165), (0.0428, 0.0275), (0.0448, 0.0385), (0.0453, 0.0415), (0.0464, 0.0475)]
    for (a, b), m in zip(zip(prof, prof[1:]), (WHITE, WHITE, WHITE, GILT, MADDER, MADDER, WHITE, GILT, WHITE)):
        B.lathe(m, T, [a, b], seg=14, k=k, hard=70)
    if not over:
        B.lathe(WHITE, T, [(0.0464, 0.0475), (0.0452, 0.0484), (0.0436, 0.037)], seg=14, k=k, hard=70)
        disc(B, T, COFFEE, 0, 0.0434 * k, 0.0372 * k, 14)


POT_K = 0.60
POT_AT, POT_TURN, POT_TIP = (AT['service'][0] + 0.13, AT['service'][1] - 0.01), -math.pi / 2 + 0.55, (0.55 * POT_K, 0.79 * POT_K)


def dates(B, F, R):
    """Dates heaped in a bowl of turned teak, each with its own fold and shine."""
    B.lathe(TEAK, F, [(0.0, 0.0), (0.085, 0.0), (0.098, 0.010), (0.080, 0.026), (0.150, 0.052), (0.205, 0.095), (0.222, 0.128)] + round_(0.216, 0.130, 0.007, 0, 180, 4) + [(0.190, 0.092), (0.130, 0.064), (0.0, 0.058)], seg=28, hard=50)
    B.lathe(BRASS, F, [(0.2115, 0.105), (0.2195, 0.108), (0.2215, 0.116), (0.2185, 0.118)], seg=28)
    rnd = R.rnd
    for i in range(30):
        t = (i + 0.5) / 30
        a, q = 2.39996 * i, 0.176 * math.sqrt(t)
        y = 0.100 + 0.105 * (1 - (q / 0.18) ** 2)
        U = F.at(q * math.cos(a), y, q * math.sin(a), yaw=rnd.uniform(0, 6.28), pitch=math.pi / 2 + rnd.uniform(-0.35, 0.35), roll=rnd.uniform(-0.3, 0.3))
        c = ('#4b2413', '#5d2e17', '#6f3a1c', '#3d1c10')[i % 4]
        prof = [(0.0, -0.052), (0.014, -0.047), (0.024, -0.030), (0.0275, 0.0), (0.0255, 0.026), (0.016, 0.045), (0.0, 0.050)]
        B.lathe(M('plain', c, 0.32), U, prof, seg=7, hard=80)


def cover(B, F, r=0.27, h=0.30):
    """The tall lid of palm leaf that keeps flies off the bread, dyed in climbing steps, on its flat tray."""
    n = 36
    path = [(math.cos(2 * math.pi * i / n), math.sin(2 * math.pi * i / n)) for i in range(n)]
    B.lathe(M('plain', PALM[0], 0.95), F, [(0.0, 0.0), (r * 1.10, 0.0), (r * 1.17, 0.012), (r * 1.14, 0.026), (r * 1.06, 0.020), (0.0, 0.018)], seg=n)
    rows = 15
    for i in range(rows):
        t = (i + 0.5) / rows
        rr = r * (1 - t) ** 0.86 * 0.97 + 0.020
        y = 0.022 + h * t
        q = h / rows / 2 * 1.18
        for j in range(n):
            a, b = 2 * math.pi * j / n, 2 * math.pi * (j + 1) / n
            z = (j + i) % 9
            u = (j - i) % 9
            col = 'k' if i in (0, rows - 1) else ('r' if z < 2 else 'g' if u == 0 and i > 2 else 'p' if z == 4 and i % 4 < 2 else None)
            m = M('plain', DYES[col] if col else PALM[(i * 5 + j) % 3], 0.92)
            lo, md, hi = rr - 0.004 + q * 0.5, rr + q * 0.62, rr - 0.004 - q * 0.5
            put = lambda c, rad, yy: (rad * math.cos(c), yy, rad * math.sin(c))
            nn = lambda c, k: (math.cos(c), k, math.sin(c))
            B.poly(m, F, [put(a, lo, y - q), put(b, lo, y - q), put(b, md, y), put(a, md, y)], [nn(a, -0.3), nn(b, -0.3), nn(b, 0.55), nn(a, 0.55)])
            B.poly(m, F, [put(a, md, y), put(b, md, y), put(b, hi, y + q), put(a, hi, y + q)], [nn(a, 0.55), nn(b, 0.55), nn(b, 1.3), nn(a, 1.3)])
    B.lathe(M('plain', DYES['r'], 0.9), F, [(0.030, h + 0.012), (0.022, h + 0.030), (0.034, h + 0.046), (0.032, h + 0.064), (0.0, h + 0.076)], seg=10)


def ware():
    """What stands on the four tables: a brass salver with the coffee pot and two cups; a coiled basket lined with wool for
    the dice; cups turned over beside an incense burner, and beside a rosewater sprinkler. Dates, or bread under its lid."""
    B = Build('corner', 9)
    R = Bench(B)
    n = 48
    for q in range(4):
        a = q * math.pi / 2
        c = (math.sin(a) + math.cos(a)) * SIDE_D, (math.cos(a) - math.sin(a)) * SIDE_D
        F = X().at(c[0], FLOOR_Y + SIDE_T, c[1], yaw=a)
        S = F.at(AT['side'][0], 0, AT['side'][1])
        (cover(B, S) if q % 2 else dates(B, S, R))
        if q == 1:
            V = F.at(AT['service'][0], 0, AT['service'][1])
            r = 0.50
            B.lathe(BRASS, V, [(r * 0.90, 0.0), (r * 0.94, 0.004), (r * 1.0, 0.030)] + round_(r * 1.0, 0.037, 0.009, -60, 180, 6) + [(r * 0.955, 0.020), (r * 0.93, 0.018)], seg=48)
            for r0, r1, m in ((0.0, 0.62, BRASS), (0.62, 0.65, WORN), (0.90, 0.935, BRASS)):
                disc(B, V, m, r0 * r, r1 * r, 0.018, 48)
            hoop(B, carved(CHASED, 0.125, 0.42, 1.0), V, 0.65 * r, 0.90 * r, 0.018, 20, 0.125)
            dallah(B, F.at(POT_AT[0], 0.018, POT_AT[1], yaw=POT_TURN), POT_K, M('plain', '#dcb262', 0.36, 1.0), seg=28)
            for dz in (-0.17, 0.17):
                cup(B, V, -0.32, 0.018, dz)
        elif q == 2:
            V = F.at(AT['dice'][0], 0, AT['dice'][1])
            k = 1.45
            rim = [(math.cos(2 * math.pi * i / 72) * k, math.sin(2 * math.pi * i / 72) * k) for i in range(72)]
            coil(B, V, [(x * 0.300, z * 0.300) for x, z in rim], 0.0, 0.092, 1.10, teeth, 4, 2)
            coil(B, V, [(x * 0.293, z * 0.293) for x, z in rim], 0.012, 0.092, 1.10, lambda i, j: None, 3, 1, -1)
            bound(B, V, [(x * 0.328, z * 0.328) for x, z in rim], 0.096, 0.0175)
            for r0, r1 in ((0, 0.15 * k), (0.15 * k, 0.299 * k)):
                disc(B, V, RED, r0, r1, 0.0155)
            B.lathe(CORD, V, [(0.272 * k, 0.0168), (0.266 * k, 0.0168)], seg=48)
        else:
            V = F.at(AT['service'][0], 0, AT['service'][1])
            # a flat mat of coiled palm leaf, dyed in a wheel
            for i, (r0, r1) in enumerate(((0.0, 0.06), (0.06, 0.12), (0.12, 0.18), (0.18, 0.235), (0.235, 0.28))):
                for j in range(n // 2):
                    p, e = 2 * math.pi * j / (n // 2), 2 * math.pi * (j + 1) / (n // 2)
                    col = {1: 'r', 3: 'k' if j % 4 < 2 else 'r'}.get(i) if (j + i) % 4 < 2 or i == 1 else None
                    P = [(r1 * math.cos(p), 0.016, r1 * math.sin(p)), (r1 * math.cos(e), 0.016, r1 * math.sin(e))] + ([(r0 * math.cos(e), 0.016, r0 * math.sin(e)), (r0 * math.cos(p), 0.016, r0 * math.sin(p))] if r0 else [(0, 0.016, 0)])
                    B.poly(M('plain', DYES[col] if col else PALM[(i + j) % 3], 0.95), V, P, (0, 1, 0))
            B.lathe(M('plain', PALM[1], 0.95), V, [(0.272, 0.0)] + round_(0.280, 0.009, 0.009, -90, 90, 4) + [(0.274, 0.017)], seg=n // 2)
            for i in range(3):
                t = 2 * math.pi * i / 3
                cup(B, V, 0.13 * math.cos(t), 0.016, 0.13 * math.sin(t), True)
            E = F.at(-0.03, 0, -0.80)
            if q:
                sprinkler(B, E, 0, 0, 0, 0.62)
            else:
                censer(B, E)
    return B


def censer(B, F):
    """An incense burner of teak sheathed in brass: four legs drawn in to a waist, a flared bowl, embers under the ash."""
    k = 0.5
    square = (math.pi / 4, 2 * math.pi + math.pi / 4)
    B.lathe(TEAK, F, [(0.25, 0.0), (0.27, 0.02), (0.25, 0.05), (0.13, 0.17)], 0, 0, 0, 4, k, 20, square)
    B.lathe(BRASS, F, [(0.13, 0.17), (0.145, 0.185), (0.13, 0.20)], 0, 0, 0, 4, k, 20, square)
    B.lathe(TEAK, F, [(0.13, 0.20), (0.19, 0.31), (0.29, 0.44)], 0, 0, 0, 4, k, 20, square)
    B.lathe(BRASS, F, [(0.29, 0.44), (0.305, 0.455), (0.305, 0.475), (0.27, 0.475), (0.16, 0.38)], 0, 0, 0, 4, k, 20, square)
    B.lathe(M('plain', '#8d8780', 1.0), F, [(0.19, 0.405), (0.0, 0.425)], 0, 0, 0, 4, k, 20, square)
    for i in range(6):
        t = i * 2.4
        B.ball(M('glow', ('#ff7a30', '#c23a12', '#ff9a48')[i % 3], emit=1.7), F, 0.028 * math.cos(t) * (i > 0) * 1.5, 0.430 * k + 0.004, 0.028 * math.sin(t) * (i > 0) * 1.5, 0.017, 6, 4)
    for sx in (-1, 1):                                   # nails up the corners
        for s in (0, 1):
            V = F.at(yaw=s * math.pi / 2)
            for x, y, z in ((0.058, 0.02, 0.0915), (0.0, 0.02, 0.0915), (0.042, 0.168, 0.0815)):
                nail(B, V, (x, y, sx * z), (0, 0, sx), 0.006)


def lamp():
    """A wide shade of coiled palm leaf, dyed in steps, wool tassels round its rim and a brass light under its middle. Its
    origin is where the game hangs a lamp: the light comes from just under it."""
    B = Build('corner', 5)
    F = X()
    n, rows, r0, r1, y0, y1 = 80, 17, 1.62, 0.26, -0.02, 0.92
    prof = lambda t: (r0 + (r1 - r0) * t, y0 + (y1 - y0) * (0.62 * t + 0.38 * t ** 2.2))
    for i in range(rows):
        (ra, ya), (rb, yb) = prof(i / rows), prof((i + 1) / rows)
        d = Vector((ra - rb, yb - ya)).normalized()
        o = Vector((d.y, d.x))                           # out of the shade, and up
        rm, ym = (ra + rb) / 2 + o.x * 0.030, (ya + yb) / 2 + o.y * 0.030
        for j in range(n):
            a, b = 2 * math.pi * j / n, 2 * math.pi * (j + 1) / n
            z = (j + i) % 10
            u = (j - i) % 10
            if i in (0, 8, rows - 1):
                col = 'k'
            elif i < 8:
                col = 'r' if z in (0, 1) or u in (0, 1) else ('o' if min(abs(z - 5.5), abs(u - 5.5)) < 1 and i in (3, 4, 5) and (z + u) % 10 in (0, 1) else None)
            else:
                col = 'g' if z in (0, 1) else ('p' if u == 5 else None)
            m = M('plain', DYES[col] if col else PALM[(i * 5 + j * 2) % 3], 0.92)
            put = lambda c, r, y: (r * math.cos(c), y, r * math.sin(c))
            nn = lambda c, k: (math.cos(c) * (o.x + k * -d.x), o.y + k * d.y, math.sin(c) * (o.x + k * -d.x))
            B.poly(m, F, [put(a, ra, ya), put(b, ra, ya), put(b, rm, ym), put(a, rm, ym)], [nn(a, -0.7), nn(b, -0.7), nn(b, 0), nn(a, 0)])
            B.poly(m, F, [put(a, rm, ym), put(b, rm, ym), put(b, rb, yb), put(a, rb, yb)], [nn(a, 0), nn(b, 0), nn(b, 0.7), nn(a, 0.7)])
            # its inside: the light in the leaf, stronger near the lamp, and in each stitch its own dye
            t = (i + 0.5) / rows
            q = (0.50 + 1.25 * t ** 1.6) * (0.94, 1.0, 0.90)[(i * 5 + j * 2) % 3] * (0.86 if i % 2 else 1.0)
            c = {None: '#ffb35c', 'r': '#e0401c', 'k': '#6a2c14', 'o': '#ff8420', 'g': '#8a9a34', 'p': '#a03a34'}[col]
            B.poly(M('glow', c, emit=q), F, [put(a, ra - 0.010, ya - 0.004), put(b, ra - 0.010, ya - 0.004), put(b, rb - 0.010, yb - 0.010), put(a, rb - 0.010, yb - 0.010)], (-math.cos((a + b) / 2) * o.x, -o.y, -math.sin((a + b) / 2) * o.x))
    B.lathe(M('glow', '#ffc67e', emit=1.7), F, [(0.0, y1 - 0.03), (r1, y1 - 0.02)], seg=24)
    rim = [((r0 + 0.004) * math.cos(t), y0 - 0.004, (r0 + 0.004) * math.sin(t)) for t in (2 * math.pi * i / 64 for i in range(64))]
    B.tube(M('plain', DYES['r'], 0.95), F, rim, 0.034, 6, closed=True)
    # tassels
    k = 32
    for i in range(k):
        a = 2 * math.pi * (i + 0.5) / k
        x, z = (r0 + 0.012) * math.cos(a), (r0 + 0.012) * math.sin(a)
        c = M('plain', (DYES['r'], DYES['k'], DYES['o'], DYES['k'])[i % 4], 0.95)
        L = 0.36 if i % 2 else 0.27
        B.tube(CORD, F, [(x, y0 - 0.03, z), (x, y0 - 0.09, z)], 0.008, 3)
        B.ball(c, F, x, y0 - 0.105, z, 0.030, 7, 4)
        B.lathe(CORD, F, [(0.022, y0 - 0.126), (0.026, y0 - 0.144)], x, 0, z, 6)
        B.lathe(c, F, [(0.018, y0 - 0.140), (0.030, y0 - 0.170), (0.034, y0 - L + 0.03), (0.037, y0 - L), (0.0, y0 - L + 0.012)], x, 0, z, 7)
    # The light: a globe of amber glass in a cage of brass, just showing under the rim.
    shine(B, F, [(0.05, -0.40, 0.7), (0.17, -0.355, 1.5), (0.255, -0.24, 2.4), (0.285, -0.10, 3.0), (0.255, 0.04, 2.6), (0.17, 0.155, 1.7), (0.09, 0.20, 1.0)], 0, 0, 0, 24, 1.0, '#ffc67e')
    for i in range(10):
        a = 2 * math.pi * i / 10
        B.tube(BRASS, F, [(q * math.cos(a), y, q * math.sin(a)) for q, y in ((0.055, -0.415), (0.18, -0.372), (0.270, -0.25), (0.302, -0.10), (0.270, 0.05), (0.18, 0.172), (0.09, 0.215))], 0.0095, 5)
    for q, y in ((0.302, -0.10), (0.240, -0.295)):
        B.tube(BRASS, F, [(q * math.cos(t), y, q * math.sin(t)) for t in (2 * math.pi * i / 32 for i in range(32))], 0.012, 5, closed=True)
    B.lathe(BRASS, F, [(0.0, -0.53), (0.016, -0.515), (0.028, -0.485), (0.014, -0.46), (0.05, -0.435), (0.075, -0.405), (0.055, -0.395)], seg=16)
    B.lathe(BRASS, F, [(0.10, 0.205), (0.115, 0.22), (0.10, 0.26), (0.04, 0.32), (0.026, 0.40), (0.026, 1.05)], seg=16)
    # Four plaited ropes from the shade to a brass ring, and one to the pole they all hang from.
    for i in range(4):
        a = math.pi / 2 * i + math.pi / 4
        ca, sa = math.cos(a), math.sin(a)
        B.tube(CORD, F, [(0.98 * ca, prof(0.47)[1] + 0.03, 0.98 * sa), (0.50 * ca, 1.18, 0.50 * sa), (0.05 * ca, 1.86, 0.05 * sa)], 0.017, 5)
        B.lathe(BRASS, F.at(0.98 * ca, prof(0.47)[1] + 0.024, 0.98 * sa), [(0.036, 0.0), (0.036, 0.008), (0.018, 0.018), (0.0, 0.020)], seg=8)
    B.lathe(BRASS, F, [(0.0, 1.78), (0.05, 1.80), (0.085, 1.86), (0.07, 1.92), (0.03, 1.96), (0.026, 2.02), (0.0, 2.03)], seg=14)
    B.lathe(BRASS, F, [(r1 + 0.012, y1 - 0.02), (r1 - 0.02, y1 + 0.03), (0.13, y1 + 0.055), (0.05, y1 + 0.10), (0.026, y1 + 0.13)], seg=24)
    B.tube(CORD, F, [(0, 2.0, 0), (0, 3.72, 0)], 0.026, 7)
    return B


SET = dict(chair=chair, side=side, ware=ware, lamp=lamp)
# What the game must know of each: turned work throws shadows, and where the coffee pours from (furniture.ts).
SAYS = dict(chair=dict(solid=True), ware=dict(spout=[round(v, 3) for v in (POT_AT[0] + POT_TIP[0] * math.cos(POT_TURN), FLOOR_Y + SIDE_T + 0.018 + POT_TIP[1], POT_AT[1] - POT_TIP[0] * math.sin(POT_TURN))]))
