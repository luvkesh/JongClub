"""An old tea house of Tokyo on a wet night, a tatami room at the mouth of an alley of neon (see lit_rooms.py). The paper
screens before you stand open on the veranda, the rain and the alley, whose great sign says Mahjong Alley; the colours of
its other signs fall through the paper on either side. On your left are the alcove with its scroll, the staggered shelves
and a robe on its stand; on your right two carp in neon over a low bench, and barrels of sake; behind you eight doors of
black lacquer painted in gold with a sea under the moon.
"""
import math

from mathutils import Vector

import tokyo_art as art_
from arches import bezier
from lit_kit import FLOOR_Y, M, X
from lit_parts import pictures, rgb, slab
from lit_rooms import BRASS, Room, round_, side
from lit_set import horn

A = 18.4                                 # how far the four walls stand from the table
LINTEL, RAIL, HEAD, CEIL = 5.6, 6.1, 7.95, 9.2   # the head of the screens, the rail over it, the top of the pierced panels
GAP = 5.29                               # half the width of what stands open
POSTS = (5.5, 12.0)
DECK, EDGE = -1.72, -20.5                # the veranda
G = -2.35                                # the ground of the alley
FRONT, MOUTH, END = -31.0, 4.4, -68.0    # the far side of the street, half the width of the alley there, and where it ends
PLACES = {**art_.layout()[2], **art_.layout(art_.shine())[2]}
SKY = art_.SKY
pic = pictures(PLACES)

CEDAR = M('timber', '#d8bf98', 0.95)     # boards and battens
POST = M('timber', '#b08a5c', 0.75)
LATH = M('timber', '#7d5c3a', 0.8)       # the grids of the screens
DARK = M('timber', '#5e4630', 0.75)      # beams
BLUE = M('plaster', '#46588c', 1.0)      # walls of ultramarine clay
CHAR = M('timber', '#3a302b', 0.95)      # charred cedar
MATTING = M('tatami', '#ffffff', 1.0)
LACQUER = M('plain', '#0e0b0e', 0.13)
SEAL = M('plain', '#a02018', 0.2)        # red lacquer
LEAF = M('plain', '#cfa24a', 0.34, 1.0)  # gilding
GILT = M('plain', '#c4933c', 0.42)       # broad sheets of gold leaf: as metal they would only mirror the dark of the room
BRONZE = M('plain', '#6a4c2c', 0.42, 1.0)
IRON = M('plain', '#1f1d1f', 0.55, 0.5)
WASHI = M('plain', '#efe6d0', 0.95)
CHINA = M('plain', '#f3f0e6', 0.12)
HEDGE = M('cloth', '#253c33', fine=2.4)
PINK, CYAN, VIOLET, AMBER = art_.PINK, art_.CYAN, art_.VIOLET, art_.AMBER


def hemp(x0, x1, y0, y1, s):
    """The bars of a hemp-leaf lattice of triangles `s` wide: ((x, y), (x, y)) for each, cut to the panel."""
    h = s * math.sqrt(3) / 2
    ny = max(1, round((y1 - y0) / h))
    h = (y1 - y0) / ny
    nx = max(1, round((x1 - x0) / s))
    s = (x1 - x0) / nx
    out = set()

    def put(a, b):
        a, b = sorted((tuple(round(v, 4) for v in a), tuple(round(v, 4) for v in b)))
        for _ in range(2):                                     # cut at the panel's sides
            for k, lim in ((x0, 1), (x1, -1)):
                if (a[0] - k) * lim < -1e-6 and (b[0] - k) * lim < -1e-6:
                    return
                if (a[0] - k) * lim < -1e-6:
                    t = (k - a[0]) / (b[0] - a[0])
                    a = (k, a[1] + (b[1] - a[1]) * t)
                if (b[0] - k) * lim < -1e-6:
                    t = (k - a[0]) / (b[0] - a[0])
                    b = (k, a[1] + (b[1] - a[1]) * t)
        if math.dist(a, b) > 1e-3:
            out.add((a, b))
    for j in range(ny):
        for i in range(-1, nx + 1):
            o = (j % 2) * s / 2
            a, b = (x0 + i * s + o, y0 + j * h), (x0 + (i + 1) * s + o, y0 + j * h)
            c = (x0 + (i + 0.5) * s + o, y0 + (j + 1) * h)
            d = (c[0] + s, c[1])
            for t in ((a, b, c), (b, d, c)):
                g = tuple(sum(p[k] for p in t) / 3 for k in (0, 1))
                for p, q in ((t[0], t[1]), (t[1], t[2]), (t[2], t[0])):
                    if not (abs(p[1] - q[1]) < 1e-6 and (abs(p[1] - y0) < 1e-6 or abs(p[1] - y1) < 1e-6)):
                        put(p, q)
                    put(p, g)
    return sorted(out)


def lattice(B, m, V, bars, z, w=0.05, deep=0.06):
    """Thin bars set into a panel, each with its face and its two sides."""
    for a, b in bars:
        d = Vector((b[0] - a[0], b[1] - a[1]))
        n = Vector((-d.y, d.x)).normalized()
        o = n * w / 2
        p = [(a[0] + o.x, a[1] + o.y), (b[0] + o.x, b[1] + o.y), (b[0] - o.x, b[1] - o.y), (a[0] - o.x, a[1] - o.y)]
        B.poly(m, V, [(*q, z + deep) for q in p], (0, 0, 1))
        for i, j, s in ((0, 1, 1), (2, 3, -1)):
            B.poly(m, V, [(*p[i], z), (*p[j], z), (*p[j], z + deep), (*p[i], z + deep)], (n.x * s, n.y * s, 0))


def tokyo(seed=31):
    R = Room(seed)
    S, P, rnd = R.S, R.P, R.rnd
    F = X()

    def shine(B, V, name, *a, emit=1.0, **kw):
        """A picture that is lit from behind."""
        pic(B, V, name, *a, slot='view', emit=emit, **kw)

    glow = lambda c, k=1.0: M('glow', c, emit=k)

    # ---------------------------------------------------------------- joinery

    def posts(V, xs, y1=None):
        for x in xs:
            S.block(POST, V, x - 0.21, x + 0.21, FLOOR_Y, y1 or CEIL - 0.3, -0.21, 0.21, 0.03, 'y', 'y-y+z-')

    def nail(V, x, y, z, k=1.0):
        """A gilt cover over a nail, cut like a flower."""
        T = V.at(x, y, z, pitch=math.pi / 2)
        P.lathe(LEAF, T, [(0.150 * k, 0.0), (0.150 * k, 0.018), (0.10 * k, 0.03), (0.055 * k, 0.03), (0.045 * k, 0.055), (0.0, 0.065)], seg=12, hard=60)
        for i in range(6):
            a = math.tau * i / 6
            P.ball(LEAF, V, x + 0.125 * k * math.cos(a), y + 0.125 * k * math.sin(a), z + 0.02, 0.042 * k, 6, 4, 1.0)

    def rails(V, spans, low=True, xs=()):
        """What runs round the room: the head of the doors, the long rail over it with its gilt nail covers, the wall above
        and the moulding under the ceiling."""
        for a, b in spans:
            S.block(POST, V, a, b, LINTEL, LINTEL + 0.20, -0.17, 0.17, 0.02, 'x', 'x-x+z-')
            if low:
                S.block(POST, V, a, b, FLOOR_Y, FLOOR_Y + 0.075, -0.17, 0.17, 0.02, 'x', 'x-x+z-y-')
        S.bar(POST, V, [(0.0, RAIL - 0.36), (0.25, RAIL - 0.34)] + round_(0.25, RAIL - 0.30, 0.04, -90, 0, 3) + [(0.24, RAIL), (0.17, RAIL + 0.04), (0.0, RAIL + 0.05)], -A, A, 0.0, (1.0, 1.0))
        for x in xs:
            nail(V, x, RAIL - 0.16, 0.285)
        S.bar(DARK, V, [(0.0, CEIL - 0.42), (0.10, CEIL - 0.42), (0.10, CEIL - 0.30), (0.20, CEIL - 0.28), (0.20, CEIL - 0.08), (0.27, CEIL - 0.06), (0.27, CEIL)], -A, A, 0.0, (1.0, 1.0))

    def wall(V, spans, y0=FLOOR_Y, y1=None, m=BLUE):
        for a, b in spans:
            S.sheet(m, V, a, b, y0, y1 or CEIL - 0.36, 0.0)

    def skirting(V, spans):
        for a, b in spans:
            S.block(POST, V, a, b, FLOOR_Y, FLOOR_Y + 0.26, 0.0, 0.07, 0.02, 'x', 'z-y-x-x+')

    def shoji(V, x0, x1, name, at, z=0.0, emit=0.9, m=LATH):
        """One paper screen: a board at its foot, then a grid of laths over paper with the night's colours behind it."""
        y0, y1 = FLOOR_Y + 0.075, LINTEL
        f, foot = 0.14, 1.12
        S.frame(m, V, x0, x1, y0, y1, [(0.0, z - 0.03), (0.0, z + 0.05), (f, z + 0.05), (f, z - 0.01)])
        a, b, c, d = x0 + f, x1 - f, y0 + foot, y1 - f
        S.block(m, V, a, b, c - 0.10, c, z - 0.01, z + 0.05, 0.01, 'x', 'x-x+z-')
        S.quad(CEDAR, V, (a, y0 + f, z + 0.005), (b, y0 + f, z + 0.005), (b, c - 0.10, z + 0.005), (a, c - 0.10, z + 0.005), 'x', (0, 0, 1))
        shine(P, V, name, a, b, c, d, z - 0.012, emit=emit, at=at)
        cols, rows = 4, 8
        bars = [((a + (b - a) * i / cols, c), (a + (b - a) * i / cols, d)) for i in range(1, cols)] + [((a, c + (d - c) * i / rows), (b, c + (d - c) * i / rows)) for i in range(1, rows)]
        lattice(P, m, V, bars, z - 0.01, 0.042, 0.045)

    def fusuma(V, x0, x1, z=0.0, paper=WASHI, pull=1):
        """A sliding door covered with paper in a rim of black lacquer, its round pull sunk toward one side."""
        y0, y1 = FLOOR_Y + 0.075, LINTEL
        S.frame(LACQUER, V, x0, x1, y0, y1, [(0.0, z - 0.03), (0.0, z + 0.06), (0.10, z + 0.06), (0.11, z + 0.02)])
        c = S.face(paper, V, [(x0 + 0.1, y0 + 0.1), (x1 - 0.1, y0 + 0.1), (x1 - 0.1, y1 - 0.1), (x0 + 0.1, y1 - 0.1)], z + 0.02)
        x = x1 - 0.48 if pull > 0 else x0 + 0.48
        P.lathe(LEAF, V.at(x, 1.35, z + 0.02, pitch=math.pi / 2), [(0.17, 0.0), (0.17, 0.02), (0.145, 0.025), (0.13, 0.008), (0.0, 0.006)], seg=18, hard=60)
        return c

    # ---------------------------------------------------------------- paper lamps, cushions, small things

    def paper_lamp(V, x, z, w=0.62, h=2.5, y=FLOOR_Y, power=34, color='#ffd9a0'):
        """A square standing lamp: four thin posts of lacquer, paper between them, the light low inside."""
        T = V.at(x, y, z)
        for sx in (-1, 1):
            for sz in (-1, 1):
                P.block(LACQUER, T, sx * w / 2 - 0.028, sx * w / 2 + 0.028, 0.0, h, sz * w / 2 - 0.028, sz * w / 2 + 0.028, 0.0, 'y', 'y-')
        n = 6
        for k in range(4):
            U = T.at(yaw=k * math.pi / 2)
            for i in range(n):
                a, b = 0.42 + (h - 0.60) * i / n, 0.42 + (h - 0.60) * (i + 1) / n
                e = lambda t: 0.62 + 1.15 * math.exp(-((t - 0.42) / 0.30) ** 2)
                P.poly(glow(color, 0.92 * e((i + 0.5) / n)), U, [(-w / 2 + 0.02, a, w / 2 - 0.02), (w / 2 - 0.02, a, w / 2 - 0.02), (w / 2 - 0.02, b, w / 2 - 0.02), (-w / 2 + 0.02, b, w / 2 - 0.02)], (0, 0, 1))
            for y_ in (0.40, 0.42 + (h - 0.60) / 3, 0.42 + (h - 0.60) * 2 / 3, h - 0.18):
                P.block(LACQUER, U, -w / 2, w / 2, y_ - 0.016, y_ + 0.016, w / 2 - 0.022, w / 2 + 0.012, 0.0, 'x', 'z-x-x+')
            P.block(LACQUER, U, -0.012, 0.012, 0.42, h - 0.18, w / 2 - 0.022, w / 2 + 0.004, 0.0, 'y', 'z-y-y+')
        P.block(LACQUER, T, -w / 2, w / 2, 0.30, 0.36, -w / 2, w / 2, 0.0, 'x', '')
        R.lamp(T, (0, h * 0.5, 0), color, power, w * 0.7)
        R.halo(T, (0, h * 0.55, 0), h * 1.25, '#ffc47a')

    def zabuton(T, name, w=1.36, h=0.26, tint='#22305c'):
        """A square floor cushion, a printed cloth on its top, tufted in the middle."""
        y = FLOOR_Y
        u0, v0, u1, v1 = PLACES[name]
        n = 10
        up = lambda a, b: h * (0.52 + 0.48 * max(0.0, (1 - abs(a) ** 5) * (1 - abs(b) ** 5)) ** 0.6) - 0.06 * math.exp(-(a * a + b * b) * 26)
        pinch = lambda a, b: 1 - 0.045 * (1 - abs(a)) * abs(b) ** 3
        at = lambda a, b: (a * w / 2 * pinch(a, b), y + up(a, b), b * w / 2 * pinch(b, a))
        c = P.chart(1.0)
        e = 0.03
        for i in range(n):
            for j in range(n):
                q = [(-1 + 2 * p / n, -1 + 2 * k / n) for p, k in ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))]
                nr = [Vector((-(up(a + e, b) - up(a - e, b)) / (e * w), 1, -(up(a, b + e) - up(a, b - e)) / (e * w))).normalized() for a, b in q]
                P.poly(M('art', rough=0.9), T, [at(*p) for p in q], [tuple(v) for v in nr], [(u0 + (u1 - u0) * (a + 1) / 2, v0 + (v1 - v0) * (1 - b) / 2) for a, b in q], c, [(a * w / 2, b * w / 2) for a, b in q])
        P.block(M('cloth', tint, fine=2.4), T, -w / 2 + 0.03, w / 2 - 0.03, y, y + h * 0.54, -w / 2 + 0.03, w / 2 - 0.03, 0.05, 'x', 'y-y+')
        P.ball(M('cloth', '#d8c08a', fine=2.4), T, 0, y + up(0, 0) + 0.01, 0, 0.045, 8, 5, 0.6)

    def tokkuri(T, x, y, z, k=1.0, m=CHINA, band='#28407e'):
        """A flask of warm sake."""
        P.lathe(m, T, [(0.0, 0.0), (0.085, 0.0), (0.135, 0.06), (0.150, 0.15), (0.125, 0.25), (0.055, 0.32), (0.045, 0.38), (0.075, 0.43), (0.05, 0.42), (0.0, 0.36)], x, y, z, 14, k, 50)
        P.lathe(M('plain', band, 0.15), T, [(0.1505, 0.135), (0.1515, 0.15), (0.1475, 0.17)], x, y, z, 14, k, 60)

    def ochoko(T, x, y, z, k=1.0):
        P.lathe(CHINA, T, [(0.0, 0.0), (0.045, 0.0), (0.05, 0.02), (0.082, 0.075), (0.085, 0.10), (0.077, 0.098), (0.045, 0.03), (0.0, 0.025)], x, y, z, 12, k, 50)
        P.lathe(M('plain', '#28407e', 0.15), T, [(0.0835, 0.082), (0.0865, 0.092)], x, y, z, 12, k)

    def chabudai(T, r=1.1, h=0.66, seats=('hemp', 'rings', 'seas')):
        """A low round table in red lacquer, what is left of an evening on it, cushions round it."""
        y = FLOOR_Y
        P.lathe(SEAL, T, [(0.0, h - 0.075), (r - 0.05, h - 0.075), (r, h - 0.045), (r, h - 0.015), (r - 0.02, h), (0.0, h)], 0, y, 0, 36, 1.0, 50)
        P.lathe(LEAF, T, [(r * 0.90, h + 0.0015), (r * 0.915, h + 0.0015)][::-1], 0, y, 0, 36)
        P.lathe(LACQUER, T, [(r * 0.72, h - 0.16), (r * 0.74, h - 0.075)], 0, y, 0, 24)
        for i in range(4):
            a = math.pi / 4 + i * math.pi / 2
            U = T.at(r * 0.66 * math.cos(a), y, r * 0.66 * math.sin(a), yaw=-a)
            horn(P, SEAL, U, [(0, h - 0.08, 0), (0.05, h * 0.55, 0), (0.02, h * 0.20, 0), (0.10, 0.0, 0)], (0.085, 0.045), 7, 6)
        t = y + h
        tokkuri(T, 0.18, t, -0.12, 1.15)
        tokkuri(T, 0.46, t, 0.08, 1.15, M('plain', '#3a4a44', 0.3), '#a8804a')
        for x, z in ((-0.12, 0.28), (0.62, 0.38), (-0.50, -0.30)):
            ochoko(T, x, t, z, 1.15)
        P.lathe(LACQUER, T, [(0.0, 0.0), (0.24, 0.0), (0.30, 0.045), (0.31, 0.07), (0.285, 0.065), (0.23, 0.02), (0.0, 0.018)], -0.34, t, 0.10, 20)
        for i in range(7):                                    # skewers on a dish
            a = -0.5 + i * 0.16
            P.tube(M('plain', '#c89a5a', 0.7), T, [(-0.55 + 0.02 * i, t + 0.055, 0.02 + 0.05 * i), (-0.10 + 0.02 * i, t + 0.075, -0.05 + 0.055 * i)], 0.009, 4)
            for q in range(3):
                P.ball(M('plain', ('#8a4a1e', '#5a2e14', '#7a6a2a')[(i + q) % 3], 0.35), T, -0.42 + 0.10 * q + 0.02 * i, t + 0.075, -0.0 + 0.05 * i - 0.012 * q, 0.036, 6, 4)
        for i, s in enumerate(seats):
            a = (2.5, 0.35, 4.35)[i]
            zabuton(T.at((r + 0.95) * math.cos(a), 0, (r + 0.95) * math.sin(a), yaw=-a + math.pi / 2 + (0.06, -0.1, 0.05)[i]), s, tint=('#1d2f66', '#8e1f24', '#1a1d33')[i])

    # ---------------------------------------------------------------- before you: the screens and the veranda

    def front():
        V = side(0, A)
        posts(V, (-5.5, 5.5, -12.0, 12.0, -A + 0.15, A - 0.15))
        rails(V, [(-A, A)], True, (-12.0, -5.5, 5.5, 12.0))
        # the paper: one picture runs behind the four screens of each side
        for s, name in ((-1, 'paper0'), (1, 'paper1')):
            lo, hi = sorted((s * 18.19, s * 5.71))
            for q, (a, b) in enumerate(((5.71, 8.77), (8.73, 11.79), (12.21, 15.22), (15.18, 18.19))):
                x0, x1 = sorted((s * a, s * b))
                shoji(V, x0, x1, name, ((x0 - lo) / (hi - lo), 0.0, (x1 - lo) / (hi - lo), 1.0), 0.03 if q % 2 else -0.05)
        # over the opening a panel pierced like hemp leaves; upright laths over the screens
        y0, y1 = RAIL + 0.10, HEAD
        for x0, x1 in ((-5.29, 5.29), (-11.79, -5.71), (5.71, 11.79), (-18.04, -12.21), (12.21, 18.04)):
            S.frame(POST, V, x0, x1, y0, y1, [(0.0, -0.10), (0.0, 0.10), (0.12, 0.10), (0.12, -0.10)])
            a, b, c, d = x0 + 0.12, x1 - 0.12, y0 + 0.12, y1 - 0.12
            if b < 6:
                lattice(P, LATH, V, hemp(a, b, c, d, 0.86), -0.03, 0.05, 0.07)
                shine(P, V, 'paper1', a, b, c, d, -0.06, emit=0.50, at=(0.0, 0.50, 1.0, 0.86))
            else:
                n = round((b - a) / 0.24)
                lattice(P, LATH, V, [((a + (b - a) * i / n, c), (a + (b - a) * i / n, d)) for i in range(1, n)] + [((a, c + (d - c) * t), (b, c + (d - c) * t)) for t in (0.30, 0.70)], -0.03, 0.075, 0.07)
                k = 0 if a < 0 else 1
                shine(P, V, 'paper%d' % k, a, b, c, d, -0.06, emit=0.42, at=((0.0, 0.5, 0.5, 0.92) if a < -9 or 0 < a < 9 else (0.5, 0.5, 1.0, 0.92)))
        S.block(POST, V, -A, A, HEAD, HEAD + 0.16, -0.12, 0.13, 0.02, 'x', 'x-x+z-')
        S.sheet(BLUE, V, -A, A, HEAD + 0.16, CEIL - 0.36, 0.0)
        # the veranda: five long boards wet at their edge, posts, the eave and its rafters
        W = M('timber', '#7c5334', 0.42)
        n = 5
        for i in range(n):
            z0, z1 = -A - 0.17 + (EDGE + A + 0.17) * i / n, -A - 0.17 + (EDGE + A + 0.17) * (i + 1) / n
            S.quad(W, F, (-13, DECK, z0 - 0.012), (13, DECK, z0 - 0.012), (13, DECK, z1 + 0.012), (-13, DECK, z1 + 0.012), 'x', (0, 1, 0))
        S.quad(M('plain', '#0a0708', 1.0), F, (-13, DECK - 0.03, -A - 0.1), (13, DECK - 0.03, -A - 0.1), (13, DECK - 0.03, EDGE + 0.05), (-13, DECK - 0.03, EDGE + 0.05), 'x', (0, 1, 0))
        S.quad(LATH, F, (-13, FLOOR_Y, -A - 0.17), (13, FLOOR_Y, -A - 0.17), (13, DECK, -A - 0.17), (-13, DECK, -A - 0.17), 'x', (0, 0, -1))
        S.block(POST, F, -13, 13, DECK - 0.30, DECK - 0.002, EDGE - 0.10, EDGE, 0.02, 'x', 'x-x+y-')
        for x in (-5.62, 5.62):
            S.block(POST, F, x - 0.16, x + 0.16, DECK, 6.35, EDGE + 0.22, EDGE + 0.54, 0.03, 'y', 'y-y+')
        S.block(DARK, F, -13, 13, 6.05, 6.45, EDGE + 0.20, EDGE + 0.56, 0.03, 'x', 'x-x+y+')
        S.quad(M('timber', '#6a4a32', 1.0), F, (-13, 7.25, -A - 0.15), (13, 7.25, -A - 0.15), (13, 5.98, EDGE - 1.25), (-13, 5.98, EDGE - 1.25), 'x', (0, -1, 0.35))
        for i in range(27):
            x = -13 + i
            P.poly(DARK, F, [(x - 0.07, 7.12, -A - 0.15), (x + 0.07, 7.12, -A - 0.15), (x + 0.07, 5.86, EDGE - 1.2), (x - 0.07, 5.86, EDGE - 1.2)], (0, -1, 0.35))
            for s in (-1, 1):
                P.poly(DARK, F, [(x + s * 0.07, 7.12, -A - 0.15), (x + s * 0.07, 5.86, EDGE - 1.2), (x + s * 0.07, 6.0, EDGE - 1.2), (x + s * 0.07, 7.26, -A - 0.15)], (s, 0, 0))
        S.block(DARK, F, -13, 13, 5.84, 6.12, EDGE - 1.32, EDGE - 1.18, 0.02, 'x', 'x-x+')
        # the lanterns of the house
        for x, b in ((-4.62, 5.3), (4.62, 6.1)):
            with R.moving(kind='swing', at=(x, 5.95, EDGE + 0.35), axis=(1.0, 0.0, 0.25), amp=0.035, beat=b):
                lantern(F.at(x, 4.55, EDGE + 0.35))

    def lantern(T, r=0.50, h=1.36, power=16):
        """A red paper lantern on bamboo hoops, mahjong written round it."""
        n = 9
        prof = [(r * (0.52 + 0.48 * math.sin(math.pi * (0.13 + 0.74 * i / n)) ** 0.62), -h / 2 + h * i / n) for i in range(n + 1)]
        u0, v0, u1, v1 = PLACES['lantern']
        P.lathe(M('view', emit=1.25), T, prof, seg=22, region=(u1, v0, u0, v1))
        for s in (-1, 1):
            y = s * h / 2
            P.lathe(LACQUER, T, [(0.0, y - 0.07), (r * 0.60, y - 0.07), (r * 0.62, y - 0.05), (r * 0.62, y + 0.05), (r * 0.60, y + 0.07), (0.0, y + 0.07)], seg=16)
        P.tube(LACQUER, T, [(0, h / 2, 0), (0, 1.36, 0)], 0.018, 4)
        P.tube(SEAL, T, [(0, -h / 2 - 0.05, 0), (0.01, -h / 2 - 0.42, 0)], 0.035, 5)
        R.lamp(T, (0, 0, 0), '#ff6a3c', power, r)
        R.halo(T, (0, 0, 0.1), 3.1, '#ff5a34')

    # ---------------------------------------------------------------- the street and the alley

    def outside():
        with R.moving(kind='far'):
            r, wide, foot, top = SKY
            n = 24
            u = PLACES['sky']
            for i in range(n):
                a, b = (-wide + 2 * wide * j / n for j in (i, i + 1))
                pa, pb = ((r * math.sin(math.radians(t)), -r * math.cos(math.radians(t))) for t in (a, b))
                q = lambda t: u[0] + (u[2] - u[0]) * t
                P.poly(M('view', emit=0.95), F, [(pa[0], foot, pa[1]), (pb[0], foot, pb[1]), (pb[0], top, pb[1]), (pa[0], top, pa[1])], (-(pa[0] + pb[0]), 0, -(pa[1] + pb[1])), [(q(i / n), u[1]), (q((i + 1) / n), u[1]), (q((i + 1) / n), u[3]), (q(i / n), u[3])])
            P.quad(M('street', '#16171d', 0.3), F, (-52, G, EDGE + 0.05), (52, G, EDGE + 0.05), (52, G, END - 2), (-52, G, END - 2), None, (0, 1, 0))

            def front_of(name, x0, x1, V, over, top_, wall_, emit=1.05, at=(0, 0, 1, 1)):
                """A shop with its lit front, the floors above it, an awning between."""
                h = 4.55
                shine(P, V, name, x0, x1, G, G + h, 0.0, emit=emit, at=at)
                P.block(glow(wall_, 0.9), V, x0, x1, G + h, G + h + 0.42, 0.0, 0.62, 0.0, 'x', 'z-')
                if over:
                    f, fat = over
                    shine(P, V, f, x0, x1, G + h + 0.42, top_, 0.0, emit=0.55, at=fat)
                    P.quad(glow(wall_, 0.5), V, (x0, top_, 0.0), (x1, top_, 0.0), (x1, top_ + 0.6, 0.0), (x0, top_ + 0.6, 0.0), None, (0, 0, 1))
            V = F.at(0, 0, FRONT)
            row = [('shop1', 'facade0', 11.2, '#3a1a14'), ('shop0', 'facade1', 13.0, '#241610'), ('shop3', 'facade2', 9.6, '#1c1420'), ('shop4', 'facade0', 12.4, '#1c2422')]
            x = -MOUTH
            for i, (shop, f, t, c) in enumerate(row):
                w = 6.75
                front_of(shop, x - w, x, V, (f, (0, 0.1, 0.7, 0.95)), t, c)
                x -= w + 0.12
            x = MOUTH
            for i, (shop, f, t, c) in enumerate((('shop5', 'facade2', 12.0, '#0f2420'), ('shop2', 'facade1', 10.4, '#1c1038'), ('shop0', 'facade0', 13.4, '#241610'), ('shop3', 'facade2', 9.8, '#1c1420'))):
                w = 6.75
                front_of(shop, x, x + w, V, (f, (0.2, 0.1, 0.9, 0.95)), t, c)
                x += w + 0.12
            # the two sides of the alley
            for s, shops in ((-1, ('shop3', 'shop0', 'shop2', 'shop1')), (1, ('shop0', 'shop4', 'shop1', 'shop3'))):
                L = 8.8
                for i, shop in enumerate(shops):
                    T = F.at(s * MOUTH, 0, FRONT - 0.05 - L * (i + 0.5), yaw=-s * math.pi / 2)
                    front_of(shop, -L / 2, L / 2 - 0.1, T, ('facade%d' % ((i + (s > 0)) % 3), (0, 0.1, 0.8, 0.95)), 9.0 + (i * 5 % 4), '#1a1218')
            # the tower at its end, and the great screen on it
            T = F.at(0, 0, END)
            shine(P, T, 'facade2', -12, 12, G, 17, 0.0, emit=0.35)
            P.block(glow('#0c0d14', 1.0), T, -3.55, 3.55, -0.62, 4.34, 0.0, 0.5, 0.0, 'x', 'z-')
            shine(P, T, 'cat', -3.35, 3.35, -0.45, 3.93 + 0.24, 0.51, emit=1.35)
            R.halo(T, (0, 1.8, 0.8), 11.0, '#5a4ad8')

            def sign(name, x, y, z, w, glow_=None, size=1.0, emit=1.15, arm=None):
                """A lit sign hung out into the alley, to be read from either side."""
                u0, v0, u1, v1 = PLACES[name]
                h = w * ((v1 - v0) * SHINE_H) / ((u1 - u0) * art_.W)
                Q = F.at(x, y, z)
                P.block(glow('#15161d', 0.8), Q, -w / 2 - 0.05, w / 2 + 0.05, -0.05, h + 0.05, -0.15, 0.15, 0.0, 'y', 'z-z+')
                shine(P, Q, name, -w / 2, w / 2, 0.0, h, 0.155, emit=emit)
                shine(P, Q.at(yaw=math.pi), name, -w / 2, w / 2, 0.0, h, 0.155, emit=emit)
                if arm:
                    for yy in (0.12 * h, 0.88 * h):
                        P.block(glow('#22242c', 0.9), Q, *sorted((math.copysign(w / 2, arm), arm)), yy - 0.04, yy + 0.04, -0.04, 0.04, 0.0, 'x', '')
                if glow_:
                    R.halo(Q, (0, h / 2, 0.3), max(w, h) * 1.7 * size, glow_)
                signs.append((x, y, y + h, z, w / 2, INK[name], 1.0))
            # beside the arch, on the faces of the houses
            sign('karaoke', 6.15, 1.95, FRONT + 0.85, 1.36, '#ff2a78', 0.9)
            sign('yakitori', -6.2, 2.45, FRONT + 0.85, 1.62, '#ff5a24', 0.9)
            sign('bar', -9.0, 1.9, FRONT + 0.7, 1.3, '#38a8ff', 0.8)
            sign('open24', 9.4, 2.0, FRONT + 0.7, 1.3, '#ff5ab4', 0.8)
            # hung out over the alley, one behind another
            sign('sushi', -3.52, 0.10, FRONT - 2.4, 1.34, '#3a8cff', 0.9, arm=-0.9)
            sign('hotel', 3.55, -0.25, FRONT - 2.9, 1.26, '#6a4ae8', 0.9, arm=0.85)
            sign('fortune', -2.72, 0.35, FRONT - 7.8, 1.22, '#a45aff', 0.8, arm=-1.7)
            sign('jazz', 2.78, -0.05, FRONT - 8.4, 1.20, '#2fe0a8', 0.8, arm=1.65)
            sign('stand', -2.62, -0.35, FRONT - 14.6, 1.20, '#ff3a2a', 0.8, arm=-1.8)
            sign('sakaba', 2.70, 0.75, FRONT - 15.2, 1.40, '#ffb048', 0.8, arm=1.7)
            sign('tempura', 2.62, -0.30, FRONT - 22.5, 1.25, None, arm=1.8)
            sign('coffee', -2.70, 0.10, FRONT - 22.0, 1.35, None, arm=-1.7)
            # the arch
            w, h = 10.4, 10.4 * 210 / 1000
            Q = F.at(0, 3.86, FRONT + 0.45)
            P.block(glow('#1a0a10', 1.0), Q, -w / 2 - 0.06, w / 2 + 0.06, -0.06, h + 0.06, -0.22, 0.22, 0.0, 'x', 'z-z+')
            shine(P, Q, 'arch', -w / 2, w / 2, 0.0, h, 0.23, emit=1.42)
            shine(P, Q.at(yaw=math.pi), 'arch', -w / 2, w / 2, 0.0, h, 0.23, emit=1.2)
            for s in (-1, 1):
                P.block(glow('#5a1222', 0.8), F, s * 4.72 - 0.16, s * 4.72 + 0.16, G, 3.86, FRONT + 0.29, FRONT + 0.61, 0.0, 'y', 'y-')
                P.quad(glow('#ff5a78', 1.6), F, (s * 4.72 - 0.05, G + 0.5, FRONT + 0.62), (s * 4.72 + 0.05, G + 0.5, FRONT + 0.62), (s * 4.72 + 0.05, 3.6, FRONT + 0.62), (s * 4.72 - 0.05, 3.6, FRONT + 0.62), None, (0, 0, 1))
            for x in (-3.0, 0.0, 3.0):
                R.halo(Q, (x, h / 2, 0.4), 5.6, '#e02a4e')
            signs.append((0.0, 3.86, 3.86 + h, FRONT + 0.6, w / 2, '#ff4a62', 0.85))
            signs.append((0.0, -0.45, 4.17, END + 0.5, 3.35, '#9a6af0', 0.9))
            for x, c in ((-MOUTH - 3.4, '#ffb45c'), (MOUTH + 3.4, '#ffd08a')):
                signs.append((x, G + 0.4, G + 3.6, FRONT, 3.2, c, 0.40))
            # a machine that sells drinks, at the corner
            Q = F.at(MOUTH + 5.6, G, FRONT + 0.5)
            shine(P, Q, 'vend', -0.95, 0.95, 0.0, 3.55, 0.42, emit=1.1)
            P.block(glow('#7a1a16', 0.8), Q, -0.97, 0.97, 0.0, 3.57, -0.4, 0.41, 0.0, 'y', 'z+z-y-')
            R.halo(Q, (0, 2.0, 0.7), 4.6, '#c8d8e8')
        R.steam(F, (-7.2, 0.3, FRONT + 0.4), 3.4, 1.0, 0.55, '#d8a890')
        R.steam(F, (-9.6, 0.2, FRONT + 0.4), 2.8, 0.8, 0.40, '#d8a890')
        # who goes by: made where they set out, under the lamps of that corner
        for name, x, z, go, beat, k, flip in (('walk0', -23, -26.6, 23, 37, 1.0, False), ('walk1', 23, -28.6, 27, 43, 1.02, True), ('walk2', -23, -24.6, 25, 61, 0.98, False)):
            with R.moving(kind='pass', along=(-2 * x, 0, 0), go=go, beat=beat):
                h = 3.72 * k
                w = h * 170 / 310
                u0, v0, u1, v1 = PLACES[name]
                uv = [(u1, v0), (u0, v0), (u0, v1), (u1, v1)] if flip else [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]
                P.poly(M('paint', rough=0.7), F, [(x - w / 2, G, z), (x + w / 2, G, z), (x + w / 2, G + h, z), (x - w / 2, G + h, z)], (0, 0.35, 1), uv)
                R.lamp(F, (x * 0.94, 2.6, z + 3.4), ('#ff9ac0', '#a8c8ff', '#ffc890')[int(name[-1])], 150, 0.8)
        with R.moving(kind='pass', along=(62, 0, 0), go=6.5, beat=71, wait=24):
            pic(P, F, 'taxi', -36, -26, G, G + 10 * 146 / 340, -29.4, 0.4, slot='paint', nrm=(0, 0.4, 1))
            R.lamp(F, (-31, 3.2, -25.0), '#ffe6d8', 900, 1.2)
        R.rain(-15, 15, G, 8.5, EDGE - 1.6, -44)

    # ---------------------------------------------------------------- on your left: the alcove, the shelves, the robe

    def left():
        V = side(2, A)
        xs = (-10.2, 8.7)
        posts(V, (*xs, -A + 0.15, A - 0.15))
        rails(V, [(-A, -10.2), (8.7, A)], False, (*xs, -1.25))
        wall(V, [(-A, A)], RAIL)
        # doors of paper, gold mist across them; the robe stands in front
        for i, (a, b) in enumerate(((-18.0, -14.15), (-14.25, -10.4))):
            c = fusuma(V, a, b, 0.04 if i else -0.05, M('plain', '#ded3b8', 0.95), 1 if i else -1)
            for y, u, v in ((4.3, 0.05, 0.75), (3.5, 0.40, 1.0), (0.1, 0.0, 0.6), (-0.6, 0.3, 1.0)):
                x0, x1 = a + 0.13 + (b - a - 0.26) * u, a + 0.13 + (b - a - 0.26) * v
                e = 0.14
                pts = [(x1 - e + e * math.sin(t), y + e - e * math.cos(t)) for t in (math.pi * q / 8 for q in range(9))] + [(x0 + e - e * math.sin(t), y + e + e * math.cos(t)) for t in (math.pi * q / 8 for q in range(9))]
                P.poly(GILT, V, [(a_, b_, 0.068 if i else -0.022) for a_, b_ in pts], (0, 0, 1))
        S.block(POST, V, -A, -10.2, FLOOR_Y, FLOOR_Y + 0.075, -0.17, 0.17, 0.02, 'x', 'x-x+z-y-')
        robe(V.at(-14.2, 0, 1.75))
        # the staggered shelves, over low cupboards
        x0, x1, deep = -9.99, -1.45, 1.9
        back = M('plain', '#b98c3e', 0.5)
        box(V, x0, x1, FLOOR_Y, RAIL - 0.3, deep, back)
        cupboard(V, x0, x1, FLOOR_Y + 0.02, FLOOR_Y + 1.55, -deep, -0.45, 4)
        cupboard(V, x0, x1, 4.55, RAIL - 0.32, -deep, -0.55, 4)
        mid = (x0 + x1) / 2
        for a, b, y in ((x0, mid + 1.1, 2.55), (mid - 1.1, x1, 1.55)):
            S.block(POST, V, a, b, y, y + 0.11, -deep, -0.45, 0.02, 'x', 'z-' + ('x-' if a == x0 else 'x+'))
        for x in (mid - 1.02, mid + 1.02):
            P.block(LACQUER, V, x - 0.05, x + 0.05, 1.66, 2.55, -1.25, -1.05, 0.0, 'y', 'y-y+')
        horn(P, LACQUER, V, [(mid + 1.05, 2.67, -0.9), (mid + 1.02, 2.80, -0.7), (mid + 1.12, 2.92, -0.55)], (0.05, 0.02), 6, 5)
        bowl = lambda T, m, k=1.0: P.lathe(m, T, [(0.0, 0.0), (0.12, 0.0), (0.13, 0.04), (0.24, 0.14), (0.29, 0.30), (0.27, 0.30), (0.20, 0.10), (0.0, 0.07)], seg=18, k=k)
        T = V.at(-8.3, 2.66, -1.15)
        R.vase(T, 'meiping', M('plain', '#1e3a5a', 0.1), 0, 0, 0, 1.25)
        for i, (x, c) in enumerate(((-6.9, '#2a1c18'), (-6.0, '#6a2a1c'))):
            bowl(V.at(x, 2.66, -1.05), M('plain', c, 0.25), 1.1)
        T = V.at(-2.6, 1.66, -1.1)
        P.block(LACQUER, T, -0.62, 0.62, 0.0, 0.56, -0.42, 0.42, 0.03, 'x', 'y-')
        P.block(LACQUER, T, -0.64, 0.64, 0.58, 0.74, -0.44, 0.44, 0.03, 'x', 'y-')
        pic(P, T, 'fan', -0.52, 0.52, 0.06, 0.52, 0.426, 0.3, slot='paint')
        # an old set of tiles set out on the shelf, white and bamboo
        for i in range(6):
            U = V.at(-4.9 + i * 0.30, 1.66, -1.0, yaw=0.0)
            P.block(M('plain', '#f6f3e8', 0.18), U, -0.13, 0.13, 0.0, 0.36, 0.0, 0.14, 0.02, 'y', 'y-z-')
            P.block(M('plain', '#c89a4c', 0.35), U, -0.13, 0.13, 0.0, 0.36, -0.09, 0.0, 0.02, 'y', 'y-z+')
        P.lathe(BRONZE, V.at(-5.7, FLOOR_Y + 1.57, -1.1), [(0.0, 0.0), (0.20, 0.0), (0.16, 0.06), (0.30, 0.20), (0.36, 0.40), (0.28, 0.56), (0.30, 0.62), (0.24, 0.62), (0.0, 0.44)], seg=20)
        for a in range(3):
            horn(P, BRONZE, V.at(-5.7, FLOOR_Y + 1.57, -1.1, yaw=a * math.tau / 3), [(0.22, 0.16, 0), (0.34, 0.05, 0), (0.30, -0.02, 0)], (0.06, 0.03), 6, 4)
        R.area(V, ((x0 + x1) / 2, 4.5, -0.75), ((x0 + x1) / 2, 0.0, -1.4), '#ffcf8c', 120, x1 - x0 - 0.6, 0.12)
        P.quad(glow('#ffdca6', 2.4), V, (x0 + 0.25, 4.535, -0.80), (x1 - 0.25, 4.535, -0.80), (x1 - 0.25, 4.535, -0.66), (x0 + 0.25, 4.535, -0.66), None, (0, -1, 0))
        # the post between them: a trunk with its bark off, not quite straight
        prof = [(0.265 + 0.02 * math.sin(i * 1.9) + 0.012 * math.sin(i * 4.1), FLOOR_Y + (CEIL - 0.3 - FLOOR_Y) * i / 16) for i in range(17)]
        S.lathe(M('timber', '#a8794c', 0.5), V, prof, -1.25, 0, 0.0, 18, 1.0, 60)
        alcove(V, -0.98, 8.49)
        # a round window with the night's colours in its paper
        moon(V, 13.6, 2.45, 2.75)
        skirting(V, [(8.91, A - 0.3)])

    def box(V, x0, x1, y0, y1, deep, back, floor_=POST):
        """A recess: its back, its sides, its top."""
        S.quad(back, V, (x0, y0, -deep), (x1, y0, -deep), (x1, y1, -deep), (x0, y1, -deep), None, (0, 0, 1))
        for x, s in ((x0, 1), (x1, -1)):
            S.quad(BLUE, V, (x, y0, -deep), (x, y0, 0.0), (x, y1, 0.0), (x, y1, -deep), 'y', (s, 0, 0))
        S.quad(CEDAR, V, (x0, y1, -deep), (x1, y1, -deep), (x1, y1, 0.0), (x0, y1, 0.0), 'x', (0, -1, 0))
        S.quad(floor_, V, (x0, y0 + 0.02, -deep), (x1, y0 + 0.02, -deep), (x1, y0 + 0.02, 0.0), (x0, y0 + 0.02, 0.0), 'x', (0, 1, 0))
        S.block(POST, V, x0, x1, y1, RAIL, -0.17, 0.17, 0.02, 'x', 'x-x+z-')

    def cupboard(V, x0, x1, y0, y1, z0, z1, n):
        """Small sliding doors of gold paper in black rims."""
        S.block(POST, V, x0, x1, y1 - 0.09, y1, z0, z1 + 0.05, 0.02, 'x', 'z-x-x+')
        S.block(POST, V, x0, x1, y0, y0 + 0.09, z0, z1 + 0.05, 0.02, 'x', 'z-x-x+')
        w = (x1 - x0) / n
        for i in range(n):
            a, b, z = x0 + i * w, x0 + (i + 1) * w, z1 - (0.06 if i % 2 else 0.0)
            S.frame(LACQUER, V, a, b, y0 + 0.09, y1 - 0.09, [(0.0, z - 0.04), (0.0, z), (0.06, z), (0.06, z - 0.02)])
            S.quad(GILT, V, (a + 0.06, y0 + 0.15, z - 0.02), (b - 0.06, y0 + 0.15, z - 0.02), (b - 0.06, y1 - 0.15, z - 0.02), (a + 0.06, y1 - 0.15, z - 0.02), None, (0, 0, 1))
            x = b - 0.26 if i % 2 == 0 else a + 0.26
            P.lathe(LACQUER, V.at(x, (y0 + y1) / 2, z - 0.02, pitch=math.pi / 2), [(0.09, 0.0), (0.09, 0.014), (0.07, 0.016), (0.06, 0.004), (0.0, 0.004)], seg=12)

    def alcove(V, x0, x1):
        """The tokonoma: a raised floor edged in lacquer, a scroll in the light from above, a branch of plum, incense."""
        deep, floor_, top = 2.15, FLOOR_Y + 0.42, 7.9
        m = (x0 + x1) / 2
        gilt = M('plaster', '#cdb27a', 1.0)
        S.quad(gilt, V, (x0, floor_, -deep), (x1, floor_, -deep), (x1, top, -deep), (x0, top, -deep), None, (0, 0, 1))
        for x, s in ((x0, 1), (x1, -1)):
            S.quad(gilt, V, (x, floor_, -deep), (x, floor_, 0.0), (x, top, 0.0), (x, top, -deep), 'y', (s, 0, 0))
        S.quad(CEDAR, V, (x0, top, -deep), (x1, top, -deep), (x1, top, 0.0), (x0, top, 0.0), 'x', (0, -1, 0))
        S.quad(MATTING, V, (x0, floor_ + 0.01, -deep), (x1, floor_ + 0.01, -deep), (x1, floor_ + 0.01, -0.2), (x0, floor_ + 0.01, -0.2), 'x', (0, 1, 0))
        S.block(LACQUER, V, x0, x1, FLOOR_Y, floor_ + 0.02, -0.22, 0.12, 0.05, 'x', 'x-x+y-z-')
        # the scroll on its rods, a hair off the wall
        w = 2.78
        h = w * 560 / 240
        y1 = 6.35
        n = 10
        bow = lambda t: -deep + 0.05 + 0.035 * math.sin(t * 3.0) ** 2
        u0, v0, u1, v1 = PLACES['scroll']
        for i in range(n):
            a, b = i / n, (i + 1) / n
            P.poly(M('art', rough=0.9), V, [(m - w / 2, y1 - h * b, bow(b)), (m + w / 2, y1 - h * b, bow(b)), (m + w / 2, y1 - h * a, bow(a)), (m - w / 2, y1 - h * a, bow(a))], (0, 0, 1), [(u0, v1 + (v0 - v1) * b), (u1, v1 + (v0 - v1) * b), (u1, v1 + (v0 - v1) * a), (u0, v1 + (v0 - v1) * a)])
        for y, r_, e in ((y1, 0.05, 0.05), (y1 - h, 0.085, 0.16)):
            P.tube(LACQUER, V, [(m - w / 2 - e, y, -deep + 0.10), (m + w / 2 + e, y, -deep + 0.10)], r_, 10, caps=True)
        P.tube(M('cloth', '#8e2a2a', fine=2.4), V, [(m - 0.55, y1 + 0.04, -deep + 0.10), (m, y1 + 0.42, -deep + 0.05), (m + 0.55, y1 + 0.04, -deep + 0.10)], 0.018, 4)
        # plum in a tall bronze
        T = V.at(x1 - 1.75, floor_ + 0.01, -1.12)
        P.block(LACQUER, T, -0.52, 0.52, 0.0, 0.10, -0.42, 0.42, 0.02, 'x', 'y-')
        P.lathe(BRONZE, T, [(0.0, 0.10), (0.24, 0.10), (0.26, 0.14), (0.17, 0.26), (0.20, 0.55), (0.34, 0.95), (0.36, 1.15), (0.24, 1.42), (0.13, 1.62), (0.13, 1.84), (0.24, 1.98), (0.21, 1.98), (0.10, 1.80), (0.0, 1.78)], seg=22, hard=50)
        for yaw, k, flip in ((0.18, 1.0, False), (-0.55, 0.72, True)):
            b0, c0, b1, c1 = PLACES['plum']
            if flip:
                b0, b1 = b1, b0
            pw, ph = 2.75 * k, 2.75 * k * 380 / 300
            U = T.at(0, 1.80, 0.0, yaw=yaw)
            x_ = -pw * 0.47 if not flip else -pw * 0.53
            P.poly(M('paint', rough=0.8), U, [(x_, 0.0, 0.0), (x_ + pw, 0.0, 0.0), (x_ + pw, ph, 0.0), (x_, ph, 0.0)], (0, 0.2, 1), [(b0, c0), (b1, c0), (b1, c1), (b0, c1)])
        # incense on a stand
        T = V.at(x0 + 1.7, floor_ + 0.01, -1.05)
        P.block(SEAL, T, -0.42, 0.42, 0.10, 0.17, -0.32, 0.32, 0.02, 'x', '')
        for sx in (-1, 1):
            for sz in (-1, 1):
                P.block(SEAL, T, sx * 0.36 - 0.03, sx * 0.36 + 0.03, 0.0, 0.11, sz * 0.26 - 0.03, sz * 0.26 + 0.03, 0.0, 'y', 'y-y+')
        P.lathe(M('plain', '#7fa69a', 0.14), T, [(0.0, 0.17), (0.14, 0.17), (0.17, 0.21), (0.27, 0.30), (0.29, 0.44), (0.24, 0.52), (0.27, 0.55), (0.23, 0.55), (0.20, 0.47), (0.0, 0.46)], seg=20)
        P.lathe(LEAF, T, [(0.24, 0.555), (0.20, 0.62), (0.10, 0.67), (0.05, 0.68), (0.06, 0.72), (0.0, 0.76)], seg=16)
        R.steam(T, (0.0, 0.72, 0.0), 1.9, 0.26, 0.45, '#cfc4b8')
        # its light, hidden behind the lintel
        R.area(V, (m, 7.4, -0.42), (m, 1.6, -deep), '#ffdca8', 330, x1 - x0 - 1.2, 0.14)

    def moon(V, cx, cy, r):
        """A round window: a rim of lacquer, a lattice of bamboo, paper with the alley's light on it and leaves moving there."""
        n = 48
        ring = [(cx + r * math.cos(math.tau * i / n), cy + r * math.sin(math.tau * i / n)) for i in range(n)]
        lo = [(-A, FLOOR_Y), (-A, RAIL)]
        # the wall round it
        S.face(BLUE, V, [(8.7, FLOOR_Y), (A, FLOOR_Y), (A, RAIL), (8.7, RAIL)], 0.0, [ring])
        for k0, k1, z0, z1, nr in ((1.0, 1.0, 0.09, -0.16, -1), (1.075, 1.0, 0.09, 0.09, 0), (1.075, 1.075, 0.0, 0.09, 1)):
            c = S.chart()
            for i in range(n):
                a, b = math.tau * i / n, math.tau * (i + 1) / n
                p = lambda t, k, z: (cx + r * k * math.cos(t), cy + r * k * math.sin(t), z)
                q = [p(a, k0, z0), p(b, k0, z0), p(b, k1, z1), p(a, k1, z1)]
                no = [(0, 0, 1)] * 4 if nr == 0 else [(nr * math.cos(t), nr * math.sin(t), 0) for t in (a, b, b, a)]
                L = r * math.tau / n
                d = max(0.075 * r, abs(z1 - z0)) if nr == 0 else abs(z1 - z0)
                S.poly(LACQUER, V, q, no, None, c, [(i * L, 0), ((i + 1) * L, 0), ((i + 1) * L, d), (i * L, d)])
        u0, v0, u1, v1 = PLACES['paper1']
        a0, a1 = u0 + (u1 - u0) * 0.0, u0 + (u1 - u0) * 0.53
        P.poly(M('view', emit=0.85), V, [(x, y, -0.15) for x, y in ring], (0, 0, 1), [(a0 + (a1 - a0) * (0.5 + 0.5 * (x - cx) / r), v0 + (v1 - v0) * (0.5 + 0.5 * (y - cy) / r)) for x, y in ring])
        cane = M('plain', '#7a5a34', 0.4)
        for d in (-1.8, -1.55, -0.62, -0.37, 0.56, 0.81, 1.74):
            e = math.sqrt(r * r - d * d)
            P.tube(cane, V, [(cx + d, cy - e, -0.09), (cx + d, cy + e, -0.09)], 0.042, 5)
        for d in (-1.35, -0.1, 1.15):
            e = math.sqrt(r * r - d * d)
            P.tube(cane, V, [(cx - e, cy + d, -0.045), (cx + e, cy + d, -0.045)], 0.036, 5)
        R.area(V, (cx, cy, 0.12), (cx, cy - 1.5, 9), '#7ab8ff', 60, 3.6, 3.6)
        R.area(V, (cx + 1.2, cy, 0.12), (cx, cy - 1.5, 9), PINK, 34, 2.0, 3.6)

    def robe(T):
        """A robe spread on a stand of black lacquer with gilt ends."""
        w = 4.5
        h = w * 590 / 560
        top = 3.95
        for s in (-1, 1):
            P.block(LACQUER, T, s * 2.66 - 0.06, s * 2.66 + 0.06, FLOOR_Y + 0.14, top + 0.22, -0.06, 0.06, 0.02, 'y', 'y-')
            P.block(LACQUER, T, s * 2.66 - 0.08, s * 2.66 + 0.08, FLOOR_Y, FLOOR_Y + 0.15, -0.55, 0.55, 0.03, 'z', 'y-')
            P.ball(LEAF, T, s * 2.66, top + 0.27, 0, 0.09, 10, 7)
        for y in (top + 0.02, 0.4):
            P.tube(LACQUER, T, [(-3.05, y, 0), (3.05, y, 0)], 0.062, 8, caps=True)
            for s in (-1, 1):
                P.lathe(LEAF, T.at(s * 3.05, y, 0, roll=-s * math.pi / 2), [(0.075, -0.10), (0.082, 0.0), (0.05, 0.05), (0.0, 0.06)], seg=10)
        u0, v0, u1, v1 = PLACES['robe']
        n, m = 16, 8
        fold = lambda a, b: 0.075 + 0.055 * math.sin(a * 21 + 0.7 * math.sin(b * 3)) * (0.25 + 0.75 * b) + 0.03 * math.sin(a * 9 + 2)
        e = 0.01
        for back in (0, 1):
            c = P.chart(1.0)
            for i in range(n):
                for j in range(m):
                    q = [((i + p) / n, (j + k) / m) for p, k in ((0, 1), (1, 1), (1, 0), (0, 0))]
                    pts = [(-w / 2 + w * a, top + 0.10 - h * b, (fold(a, b) if not back else fold(a, b) - 0.02)) for a, b in q]
                    nr = [(-(fold(a + e, b) - fold(a - e, b)) / (2 * e * w) * (-1 if back else 1), 0.05, -1 if back else 1) for a, b in q]
                    P.poly(M('paint', rough=0.75), T, pts, nr, [(u0 + (u1 - u0) * a, v1 + (v0 - v1) * b) for a, b in q], c, [(a * w, -b * h) for a, b in q])

    # ---------------------------------------------------------------- on your right: the carp, the bench, the sake

    def right():
        V = side(6, A)
        posts(V, (-11.6, 2.2, 10.4, -A + 0.15, A - 0.15))
        rails(V, [], False, (-11.6, 2.2, 10.4))
        wall(V, [(-A, A)], RAIL)
        wall(V, [(-A, -11.6), (10.4, A)], FLOOR_Y, RAIL)
        skirting(V, [(-A + 0.3, -11.82), (10.62, A - 0.3)])
        # charred boards, and two carp in light on them
        x0, x1 = -11.39, 1.99
        n = 26
        w = (x1 - x0) / n
        plan = []
        for i in range(n):
            a = x0 + i * w
            plan += [(a, 0.0), (a + 0.02, 0.05), (a + w - 0.02, 0.05)]
        S.post(CHAR, V, plan + [(x1, 0.0)], FLOOR_Y, RAIL - 0.3)
        cx = (x0 + x1) / 2
        W, H = 7.2, 7.2 * 380 / 560
        y = 0.75
        P.block(M('plain', '#101116', 0.35), V, cx - W / 2, cx + W / 2, y, y + H, 0.05, 0.17, 0.03, 'x', 'z-z+')
        shine(P, V, 'carp', cx - W / 2, cx + W / 2, y, y + H, 0.172, emit=1.25)
        for s, c, p in ((-1, '#ff4a7a', 130), (1, '#ff6a3a', 130)):
            R.area(V, (cx + s * 1.9, y + H / 2, 0.24), (cx + s * 1.9, y, 9), c, p, 2.8, 4.0)
        R.area(V, (cx, y + H / 2, 0.24), (cx, y - 1, 9), '#4a78ff', 90, 6.0, 4.4)
        R.halo(V, (cx, y + H / 2, 0.5), 9.0, '#6a2a5a')
        # a long low platform with cushions on it, and trays
        S.block(LACQUER, V, x0 + 0.3, x1 - 0.3, FLOOR_Y + 0.40, FLOOR_Y + 0.60, 0.10, 2.35, 0.05, 'x', 'z-')
        P.block(LEAF, V, x0 + 0.3, x1 - 0.3, FLOOR_Y + 0.485, FLOOR_Y + 0.515, 2.345, 2.358, 0.0, 'x', 'z-y-y+x-x+')
        for x in (x0 + 0.9, cx, x1 - 0.9):
            S.block(LACQUER, V, x - 0.5, x + 0.5, FLOOR_Y, FLOOR_Y + 0.40, 0.35, 2.05, 0.04, 'x', 'y-y+')
        S.quad(MATTING, V, (x0 + 0.42, FLOOR_Y + 0.612, 0.2), (x1 - 0.42, FLOOR_Y + 0.612, 0.2), (x1 - 0.42, FLOOR_Y + 0.612, 2.22), (x0 + 0.42, FLOOR_Y + 0.612, 2.22), 'x', (0, 1, 0))
        for i, (x, s) in enumerate(((-9.7, 'rings'), (-6.6, 'hemp'), (-2.8, 'seas'), (0.3, 'rings'))):
            zabuton(V.at(x, 0.612, 1.25, yaw=(0.05, -0.04, 0.06, -0.05)[i]), s, 1.5, 0.28, ('#8e1f24', '#1d2f66', '#1a1d33', '#8e1f24')[i])
        T = V.at(-4.7, FLOOR_Y + 0.612, 1.25)
        P.block(SEAL, T, -0.62, 0.62, 0.16, 0.22, -0.46, 0.46, 0.02, 'x', '')
        for sx in (-1, 1):
            P.block(SEAL, T, sx * 0.52 - 0.03, sx * 0.52 + 0.03, 0.0, 0.17, -0.40, 0.40, 0.0, 'z', 'y-y+')
        tokkuri(T, -0.28, 0.22, -0.08, 1.2)
        ochoko(T, 0.06, 0.22, 0.12, 1.2)
        ochoko(T, 0.36, 0.22, -0.10, 1.2)
        # a recess for the sake: three rows of barrels, bottles on two shelves over them
        a, b, deep = 2.41, 10.19, 2.0
        box(V, a, b, FLOOR_Y, RAIL - 0.3, deep, M('timber', '#5a3a26', 0.9))
        r, h = 0.86, 1.62
        for row, xs in enumerate(((-2.75, -0.92, 0.92, 2.75),)):
            for i, x in enumerate(xs):
                barrel((a + b) / 2 + x, FLOOR_Y + 0.05 + row * (h + 0.04), -1.02, r, h, i % 3, V, (i * 0.13 - 0.2))
        for i, x in enumerate((-1.84, 0.0, 1.84)):
            barrel((a + b) / 2 + x, FLOOR_Y + 0.05 + h + 0.03, -1.06, r, h, (i + 1) % 3, V, 0.1 - i * 0.12)
        S.block(POST, V, a, b, 2.62, 2.74, -deep, -0.55, 0.02, 'x', 'z-x-x+')
        S.block(POST, V, a, b, 4.20, 4.32, -deep, -0.55, 0.02, 'x', 'z-x-x+')
        for y, k in ((2.74, 1.0), (4.32, 0.96)):
            x = a + 0.38
            while x < b - 0.3:
                bottle(V.at(x, y, -1.05 + rnd.uniform(-0.05, 0.05)), k * rnd.uniform(0.95, 1.05))
                x += rnd.uniform(0.46, 0.56)
        for y in (2.60, 4.18, RAIL - 0.32):
            P.quad(glow('#ffd69c', 2.2), V, (a + 0.2, y, -0.72), (b - 0.2, y, -0.72), (b - 0.2, y, -0.62), (a + 0.2, y, -0.62), None, (0, -1, 0))
            R.area(V, ((a + b) / 2, y - 0.02, -0.70), ((a + b) / 2, y - 3, -1.3), '#ffcd8a', 75, b - a - 0.6, 0.10)
        steps(V.at(14.4, 0, 0.0))

    def barrel(x, y, z, r, h, k, V, yaw=0.0):
        """A cask of sake wrapped in straw and bound with rope."""
        T = V.at(x, y, z, yaw=yaw)
        u0, v0, u1, v1 = PLACES[f'barrel{k}']
        prof = [(r * (0.95 + 0.05 * math.sin(math.pi * i / 6)), 0.10 + (h - 0.20) * i / 6) for i in range(7)]
        P.lathe(M('art', rough=0.95), T, prof, seg=24, region=(u1, v0, u0, v1))
        straw = M('plain', '#c9a96a', 0.95)
        P.lathe(straw, T, [(0.0, h + 0.02), (r * 0.62, h + 0.015), (r * 0.90, h - 0.03), (r * 0.955, h - 0.10)][::-1], seg=24)
        P.lathe(straw, T, [(r * 0.95, 0.10), (r * 0.90, 0.03), (r * 0.7, 0.0)][::-1], seg=24)
        rope = M('plain', '#e6d6ae', 0.95)
        for y_ in (0.10, 0.17, h - 0.17, h - 0.10):
            P.tube(rope, T, [(r * 0.985 * math.cos(t), y_, r * 0.985 * math.sin(t)) for t in (math.tau * i / 24 for i in range(24))], 0.032, 5, closed=True)
        for i in range(8):
            t = math.tau * i / 8
            P.tube(rope, T, [(r * 0.98 * math.cos(t), h - 0.10, r * 0.98 * math.sin(t)), (r * 0.62 * math.cos(t), h + 0.035, r * 0.62 * math.sin(t)), (0.0, h + 0.045, 0.0)], 0.022, 4)

    def bottle(T, k=1.0):
        """A great bottle of sake with a brushed label."""
        c = rnd.choice(('#17361f', '#0d2a34', '#3a1f0c', '#17361f', '#c8ccc4', '#101418'))
        P.lathe(M('plain', c, 0.07), T, [(0.0, 0.0), (0.185, 0.0), (0.195, 0.02), (0.195, 0.66), (0.17, 0.78), (0.075, 0.96), (0.068, 1.16)], seg=12, k=k, hard=50)
        P.lathe(M('plain', rnd.choice(('#c8241e', '#e8dfc8', '#1c2f6e', '#d9b05c')), 0.3), T, [(0.085, 1.14), (0.085, 1.26), (0.0, 1.27)], seg=10, k=k)
        i = rnd.randrange(8)
        u0, v0, u1, v1 = PLACES['bottles']
        q = (u1 - u0) / 8
        P.lathe(M('art', rough=0.8), T, [(0.199, 0.10), (0.199, 0.56)], seg=8, k=k, region=(u0 + q * (i + 1), v0, u0 + q * i, v1), arc=(math.radians(28), math.radians(152)))

    def steps(V):
        """A chest that is also a stair, dolls and boxes on its treads."""
        w, d, rise, n = 1.24, 1.55, 1.16, 5
        wood = M('timber', '#7a4a2a', 0.55)
        x0 = -w * n / 2
        for i in range(n):
            a = x0 + i * w
            top = FLOOR_Y + 0.12 + rise * (i + 1)
            S.quad(wood, V, (a, FLOOR_Y + 0.12, d), (a + w, FLOOR_Y + 0.12, d), (a + w, top, d), (a, top, d), 'x', (0, 0, 1))
            S.quad(wood, V, (a, top - (rise if i else rise), 0.0), (a, top - (rise if i else rise), d), (a, top, d), (a, top, 0.0), 'y', (-1, 0, 0))
            S.block(POST, V, a - 0.05, a + w, top - 0.07, top + 0.02, 0.0, d + 0.05, 0.02, 'x', 'z-')
            for r in range(i + 1):
                y0 = FLOOR_Y + 0.12 + rise * r + 0.08
                y1 = y0 + rise - 0.15
                kinds = 2 if (i + r) % 3 == 0 else 1
                for q in range(kinds):
                    c0, c1 = y0 + (y1 - y0) * q / kinds + (0.03 if q else 0), y0 + (y1 - y0) * (q + 1) / kinds
                    P.frame(M('timber', '#5e3820', 0.5), V, a + 0.07, a + w - 0.05, c0, c1, [(0.0, d), (0.0, d + 0.03), (0.05, d + 0.03), (0.06, d + 0.012)])
                    mx, my = (a + a + w) / 2 + 0.01, (c0 + c1) / 2
                    P.lathe(IRON, V.at(mx, my, d + 0.012, pitch=math.pi / 2), [(0.10, 0.0), (0.09, 0.02), (0.03, 0.03), (0.0, 0.04)], seg=10)
                    P.tube(IRON, V, [(mx - 0.09, my, d + 0.04), (mx - 0.07, my - 0.09, d + 0.06), (mx + 0.07, my - 0.09, d + 0.06), (mx + 0.09, my, d + 0.04)], 0.016, 5)
                for cx_, cy_ in ((a + 0.10, y0 + 0.04), (a + w - 0.09, y0 + 0.04), (a + 0.10, y1 - 0.04), (a + w - 0.09, y1 - 0.04)):
                    P.block(IRON, V, cx_ - 0.055, cx_ + 0.055, cy_ - 0.055, cy_ + 0.055, d + 0.012, d + 0.036, 0.0, 'x', 'z-')
        S.quad(wood, V, (x0 + n * w, FLOOR_Y, 0.0), (x0 + n * w, FLOOR_Y, d), (x0 + n * w, FLOOR_Y + 0.12 + rise * n, d), (x0 + n * w, FLOOR_Y + 0.12 + rise * n, 0.0), 'y', (1, 0, 0))
        S.block(POST, V, x0 - 0.05, x0 + n * w + 0.05, FLOOR_Y, FLOOR_Y + 0.13, 0.0, d + 0.06, 0.02, 'x', 'z-y-')
        at = lambda i, z=0.75: V.at(x0 + (i + 0.5) * w, FLOOR_Y + 0.14 + rise * (i + 1), z)
        daruma(at(0), 0.50)
        T = at(1)
        P.block(LACQUER, T, -0.40, 0.40, 0.0, 0.34, -0.36, 0.36, 0.03, 'x', 'y-')
        P.block(SEAL, T, -0.42, 0.42, 0.35, 0.50, -0.38, 0.38, 0.03, 'x', 'y-')
        P.tube(M('cloth', '#d8a83a', fine=2.4), T, [(-0.42, 0.25, 0.385), (0.0, 0.27, 0.40), (0.42, 0.25, 0.385)], 0.028, 5)
        for s in (-1, 1):
            P.tube(M('cloth', '#d8a83a', fine=2.4), T, [(0, 0.27, 0.40), (s * 0.16, 0.36, 0.42), (s * 0.20, 0.24, 0.42), (0, 0.26, 0.41)], 0.022, 5)
            P.tube(M('cloth', '#d8a83a', fine=2.4), T, [(0, 0.27, 0.40), (s * 0.08, 0.08, 0.41)], 0.022, 5)
        beckoner(at(2, 0.8), 0.92)
        R.vase(at(3, 0.7), 'moon', M('plain', '#e9e4d6', 0.12), 0, 0, 0, 1.0)
        T = at(4, 0.75)
        P.lathe(IRON, T, [(0.0, 0.0), (0.26, 0.0), (0.42, 0.10), (0.47, 0.30), (0.36, 0.52), (0.18, 0.60), (0.0, 0.61)], seg=20)
        P.lathe(BRONZE, T, [(0.17, 0.61), (0.16, 0.64), (0.05, 0.67), (0.04, 0.71), (0.0, 0.74)], seg=14)
        horn(P, IRON, T, [(0.40, 0.34, 0), (0.58, 0.44, 0), (0.64, 0.56, 0)], (0.085, 0.045), 7, 6)
        P.tube(IRON, T, [(-0.30, 0.56, 0), (-0.30, 0.90, 0), (0.0, 1.05, 0), (0.30, 0.90, 0), (0.30, 0.56, 0)], 0.03, 6)

    def daruma(T, k=0.5):
        """The round doll of good luck, one eye painted in for a wish still open."""
        P.lathe(M('plain', '#c0201a', 0.28), T, [(0.0, 0.0), (0.62 * k, 0.02 * k), (0.95 * k, 0.40 * k), (1.0 * k, 0.85 * k), (0.86 * k, 1.35 * k), (0.52 * k, 1.75 * k), (0.0, 1.90 * k)], seg=22, hard=80)
        U = T.at(0, 1.05 * k, 0.66 * k, pitch=-0.20)
        P.ball(M('plain', '#f0dfc4', 0.5), U.at(scale=1.0), 0, 0, 0, 0.44 * k, 16, 8, 0.86)
        for s in (-1, 1):
            P.ball(M('plain', '#ffffff', 0.3), U, s * 0.18 * k, 0.06 * k, 0.35 * k, 0.115 * k, 10, 6)
            if s < 0:
                P.ball(M('plain', '#101010', 0.2), U, s * 0.18 * k, 0.06 * k, 0.435 * k, 0.05 * k, 8, 5)
            horn(P, M('plain', '#15110f', 0.6), U, [(s * 0.06 * k, 0.21 * k, 0.40 * k), (s * 0.20 * k, 0.27 * k, 0.36 * k), (s * 0.36 * k, 0.17 * k, 0.27 * k)], (0.035 * k, 0.02 * k), 5, 5)
            horn(P, M('plain', '#15110f', 0.6), U, [(s * 0.05 * k, -0.13 * k, 0.42 * k), (s * 0.20 * k, -0.20 * k, 0.36 * k), (s * 0.30 * k, -0.10 * k, 0.32 * k)], (0.03 * k, 0.015 * k), 5, 5)
            P.tube(LEAF, T, [(s * 0.55 * k, 0.35 * k, 0.80 * k), (s * 0.74 * k, 0.75 * k, 0.70 * k), (s * 0.62 * k, 1.10 * k, 0.66 * k)], 0.022 * k, 4)

    def beckoner(T, k=1.0):
        """The cat that beckons guests in."""
        Q = T.at(scale=k)
        P.lathe(CHINA, Q, [(0.24, 0.0), (0.30, 0.07), (0.31, 0.23), (0.25, 0.43), (0.18, 0.55)], seg=14)
        P.ball(CHINA, Q, 0, 0.73, 0.02, 0.25, 14, 9, 0.88)
        for s in (-1, 1):
            P.lathe(CHINA, Q.at(s * 0.15, 0.89, 0.02, roll=-s * 0.35), [(0.085, 0.0), (0.05, 0.10), (0.0, 0.17)], seg=6)
            P.lathe(M('plain', '#e0584a', 0.5), Q.at(s * 0.15, 0.89, 0.055, roll=-s * 0.35), [(0.05, 0.0), (0.025, 0.07), (0.0, 0.12)], seg=5)
            P.ball(M('plain', '#1a1614', 0.3), Q, s * 0.09, 0.76, 0.245, 0.026, 6, 4)
            P.ball(CHINA, Q, s * 0.17, 0.05, 0.26, 0.09, 8, 5, 0.7)
        P.ball(M('plain', '#e0584a', 0.4), Q, 0, 0.71, 0.268, 0.022, 6, 4)
        P.tube(M('plain', '#c0201a', 0.4), Q, [(0.20 * math.cos(t), 0.55, 0.20 * math.sin(t) + 0.01) for t in (math.tau * i / 16 for i in range(16))], 0.028, 5, closed=True)
        P.ball(LEAF, Q, 0, 0.50, 0.23, 0.048, 8, 6)
        horn(P, CHINA, Q, [(0.24, 0.36, 0.06), (0.36, 0.56, 0.10), (0.35, 0.82, 0.12), (0.30, 0.94, 0.17)], (0.085, 0.080), 8, 7)
        P.block(LEAF, Q, -0.14, 0.10, 0.12, 0.44, 0.27, 0.31, 0.02, 'y', 'z-')

    # ---------------------------------------------------------------- behind you: a sea of gold

    def behind():
        V = side(4, A)
        posts(V, (-11.75, 11.75, -A + 0.15, A - 0.15))
        rails(V, [(-A, A)], True, (-11.75, 0.0, 11.75))
        wall(V, [(-A, A)], RAIL)
        y0, y1 = FLOOR_Y + 0.075, LINTEL
        n, x0 = 8, -11.52
        w = 2 * 11.52 / n
        u0, v0, u1, v1 = PLACES['mural']
        for i in range(n):
            a, b = x0 + i * w, x0 + (i + 1) * w
            z = 0.05 if i in (1, 2, 5, 6) else -0.04
            S.frame(M('plain', '#1a1416', 0.16), V, a, b, y0, y1, [(0.0, z - 0.03), (0.0, z + 0.06), (0.075, z + 0.06), (0.085, z + 0.02)])
            for s, yy in ((0, y0), (1, y1)):
                P.block(LEAF, V, a, b, *( (yy + 0.02, yy + 0.045) if s == 0 else (yy - 0.045, yy - 0.02)), z + 0.055, z + 0.067, 0.0, 'x', 'z-x-x+')
            q = 0.085
            c = S.face(LACQUER, V, [(a + q, y0 + q), (b - q, y0 + q), (b - q, y1 - q), (a + q, y1 - q)], z + 0.02)
            t = lambda x: u0 + (u1 - u0) * (x - x0) / (n * w)
            R.paint(V, c, (t(a + q), v0, t(b - q), v1), a + q, b - q, y0 + q, y1 - q, z + 0.02, m=M('paint', rough=0.16))
            if i in (3, 4):
                x = b - 0.44 if i == 3 else a + 0.44
                P.lathe(LEAF, V.at(x, 1.35, z + 0.026, pitch=math.pi / 2), [(0.18, 0.0), (0.18, 0.022), (0.15, 0.028), (0.13, 0.008), (0.0, 0.006)], seg=20, hard=60)
        # on either side blue wall, a chest, what stands on it
        wall(V, [(-A, -11.75), (11.75, A)], FLOOR_Y, RAIL)
        skirting(V, [(-A + 0.3, -11.97), (11.97, A - 0.3)])
        for s in (-1, 1):
            cx = s * 15.0
            y = FLOOR_Y + 1.55
            S.block(LACQUER, V, cx - 1.75, cx + 1.75, FLOOR_Y + 0.16, y, 0.12, 1.55, 0.04, 'x', 'z-y-')
            for q in range(2):
                a, b = cx - 1.70 + q * 1.74, cx - 1.70 + q * 1.74 + 1.66
                P.frame(LEAF, V, a, b, FLOOR_Y + 0.25, y - 0.10, [(0.0, 1.552), (0.0, 1.562), (0.035, 1.562), (0.035, 1.552)])
                P.lathe(LEAF, V.at((a + b) / 2, FLOOR_Y + 0.86, 1.555, pitch=math.pi / 2), [(0.20, 0.0), (0.19, 0.02), (0.05, 0.03), (0.0, 0.05)], seg=16)
            for x in (cx - 1.62, cx + 1.62):
                S.block(LACQUER, V, x - 0.09, x + 0.09, FLOOR_Y, FLOOR_Y + 0.17, 0.2, 1.45, 0.02, 'z', 'y-y+')
        helmet(V.at(-15.0, FLOOR_Y + 1.55, 0.85))
        T = V.at(15.0, FLOOR_Y + 1.55, 0.72)
        P.block(LACQUER, T, -0.10, 0.10, 0.0, 0.10, -0.5, 0.5, 0.02, 'z', 'y-')
        U = T.at(0, 0.06, 0.18, pitch=-0.12)
        fw, fh = 2.9, 2.9 * 170 / 300
        pic(P, U, 'fan', -fw / 2, fw / 2, 0.0, fh, 0.0, 0.5, True, slot='paint')
        # a long hanging over each, and a lamp to light it
        for s, name in ((-1, 'lacquer'), (1, 'lacquer')):
            U = V.at(s * 15.0, 4.25, 0.06, pitch=math.pi / 2)
            if s > 0:
                P.lathe(LACQUER, U, [(1.24, -0.06), (1.27, -0.02), (1.27, 0.04), (1.22, 0.06), (0.0, 0.05)], seg=40, hard=60)
                pic(P, V.at(s * 15.0, 4.25, 0.115), name, -1.21, 1.21, -1.21, 1.21, 0.0, 0.2, slot='paint')
        for s in (-1, 1):
            paper_lamp(V, s * 12.55, 0.72, 0.56, 3.0, power=42)
            R.area(V, (s * 15.0, 6.9, 1.7), (s * 15.0, 1.6, 0.2), '#ffdcae', 90, 1.6, 0.3)
        R.area(V, (0, CEIL - 0.45, 4.2), (0, 1.6, 0.0), '#ffdcae', 520, 20.0, 0.5)

    def helmet(T):
        """A helmet on its stand: a bowl of ribbed plates, the guard laced in red round the neck, a gold crescent before it."""
        steel = M('plain', '#26242a', 0.26, 0.85)
        P.block(M('timber', '#6a4022', 0.6), T, -0.62, 0.62, 0.0, 0.30, -0.42, 0.42, 0.03, 'x', 'y-')
        P.lathe(M('timber', '#6a4022', 0.6), T, [(0.16, 0.30), (0.10, 0.45), (0.10, 0.80), (0.30, 0.95)], seg=12)
        y, r = 1.10, 0.62
        n, m = 32, 7
        for i in range(n):
            a, b = math.tau * i / n, math.tau * (i + 1) / n
            c = P.chart(1.0)
            for j in range(m):
                p0, p1 = math.pi / 2 * j / m, math.pi / 2 * (j + 1) / m
                f = lambda t, p, k: (r * k * math.cos(p) ** 0.86 * math.sin(t), y + r * 0.98 * k * math.sin(p) ** 0.92, r * 1.10 * k * math.cos(p) ** 0.86 * math.cos(t))
                q = [f(a, p0, 1.0), f(b, p0, 0.965), f(b, p1, 0.965), f(a, p1, 1.0)]
                h = (a + b) / 2
                P.poly(steel, T, q, [(math.sin(v) * math.cos(p), math.sin(p), math.cos(v) * math.cos(p)) for v, p in ((a - 0.1, p0), (b - 0.1, p0), (b - 0.1, p1), (a - 0.1, p1))], None, c, [(0, j), (0.2, j), (0.2, j + 1), (0, j + 1)])
        P.lathe(LEAF, T, [(0.16, y + r * 0.96), (0.15, y + r * 1.03), (0.07, y + r * 1.06), (0.05, y + r * 1.0)], seg=16)
        P.lathe(LEAF, T, [(r * 1.02, y - 0.02), (r * 1.05, y + 0.02), (r * 1.02, y + 0.07)], seg=32)
        for j in range(4):                                    # the neck guard, open before the face
            r0, r1, y0, y1 = 0.68 + 0.13 * j, 0.83 + 0.13 * j, y + 0.02 - 0.17 * j, y - 0.17 - 0.17 * j
            a0, a1 = math.radians(56), math.radians(304)
            k = 26
            for i in range(k):
                a, b = a0 + (a1 - a0) * i / k, a0 + (a1 - a0) * (i + 1) / k
                e = lambda t, q, yy: (q * math.sin(t), yy, q * 1.04 * math.cos(t))
                nr = lambda t: (math.sin(t), 0.75, math.cos(t))
                P.poly(LACQUER, T, [e(a, r1, y1), e(b, r1, y1), e(b, r0, y0), e(a, r0, y0)], [nr(a), nr(b), nr(b), nr(a)])
                P.poly(LACQUER, T, [e(a, r1, y1), e(b, r1, y1), e(b, r0, y0), e(a, r0, y0)], [(-v[0], -v[1], -v[2]) for v in (nr(a), nr(b), nr(b), nr(a))])
                if i % 2 == 0:                                # its lacing
                    o = lambda t, q, yy: (q * 1.012 * math.sin(t), yy + 0.012, q * 1.04 * 1.012 * math.cos(t))
                    P.poly(M('cloth', '#b3261e', fine=2.4), T, [o(a, r1, y1 + 0.03), o(b, r1, y1 + 0.03), o(b, r0, y0 - 0.02), o(a, r0, y0 - 0.02)], [nr(a), nr(b), nr(b), nr(a)])
        for s in (-1, 1):                                     # turned-back wings and the crescent
            P.poly(SEAL, T, [(s * 0.60, y - 0.02, 0.34), (s * 0.92, y - 0.06, 0.20), (s * 0.98, y + 0.30, 0.30), (s * 0.66, y + 0.28, 0.42)], (s * 0.3, 0.1, 1))
            P.poly(SEAL, T, [(s * 0.60, y - 0.02, 0.335), (s * 0.92, y - 0.06, 0.195), (s * 0.98, y + 0.30, 0.295), (s * 0.66, y + 0.28, 0.415)], (-s * 0.3, -0.1, -1))
            horn(P, LEAF, T, [(0.0, y + 0.13, 0.74), (s * 0.40, y + 0.22, 0.72), (s * 0.74, y + 0.62, 0.70), (s * 0.72, y + 1.14, 0.68)], (0.085, 0.006), 6, 12)
        k = 12                                                # the peak over the brow, lacquered, with a gold rim
        for i in range(k):
            a, b = (math.radians(-54 + 108 * j / k) for j in (i, i + 1))
            e = lambda t, q, yy: (q * math.sin(t), yy, q * 1.10 * math.cos(t))
            for up, m_ in ((1, LACQUER), (-1, LACQUER)):
                P.poly(m_, T, [e(a, r * 0.98, y + 0.02), e(b, r * 0.98, y + 0.02), e(b, r * 1.34, y - 0.10), e(a, r * 1.34, y - 0.10)], [(up * 0.3 * math.sin(t), up, up * 0.3 * math.cos(t)) for t in (a, b, b, a)])
            P.poly(LEAF, T, [e(a, r * 1.34, y - 0.115), e(b, r * 1.34, y - 0.115), e(b, r * 1.34, y - 0.085), e(a, r * 1.34, y - 0.085)], [(math.sin(t), 0, math.cos(t)) for t in (a, b, b, a)])
        P.lathe(LEAF, T.at(0, y + 0.13, 0.78, pitch=math.pi / 2), [(0.12, 0.0), (0.11, 0.03), (0.0, 0.05)], seg=14)

    # ---------------------------------------------------------------- the corners you see first

    def gold_screen():
        """Six leaves of gold and irises, standing in folds across the corner on your left."""
        h, w, n = 3.95, 1.42, 6
        fold = math.radians(24)
        T = F.at(-14.55, 0, -14.75, yaw=math.radians(40))
        u0, v0, u1, v1 = PLACES['irises']
        x, z = -n * w * math.cos(fold) / 2, -w * math.sin(fold) / 2
        for i in range(n):
            turn = -fold if i % 2 == 0 else fold
            U = T.at(x, FLOOR_Y + 0.02, z, yaw=turn)
            x, z = x + w * math.cos(turn), z - w * math.sin(turn)
            q = 0.07
            P.frame(LACQUER, U, 0.0, w, 0.0, h, [(0.0, -0.05), (0.0, 0.04), (q, 0.04), (q, 0.02)])
            P.quad(M('timber', '#2c1c14', 0.5), U, (0, 0, -0.05), (w, 0, -0.05), (w, h, -0.05), (0, h, -0.05), 'y', (0, 0, -1))
            rows, cols = 7, 3                                 # gold leaf goes on in squares, no two quite alike
            for k in range(rows):
                y0, y1 = q + (h - 2 * q) * k / rows, q + (h - 2 * q) * (k + 1) / rows
                for g in range(cols):
                    a, b = q + (w - 2 * q) * g / cols, q + (w - 2 * q) * (g + 1) / cols
                    t = rnd.uniform(0.90, 1.08)
                    P.quad(M('plain', tuple(min(1.0, c * t) for c in rgb('#d3a048')), 0.40), U, (a, y0, 0.02), (b, y0, 0.02), (b, y1, 0.02), (a, y1, 0.02), None, (0, 0, 1))
                a0, a1 = u0 + (u1 - u0) * (i + q / w) / n, u0 + (u1 - u0) * (i + 1 - q / w) / n
                b0, b1 = v0 + (v1 - v0) * y0 / h, v0 + (v1 - v0) * y1 / h
                P.poly(M('paint', rough=0.5), U, [(q, y0, 0.032), (w - q, y0, 0.032), (w - q, y1, 0.032), (q, y1, 0.032)], (0, 0, 1), [(a0, b0), (a1, b0), (a1, b1), (a0, b1)])
            for y in (0.03, h - 0.17):
                for a in (0.0, w - 0.14):
                    P.block(LEAF, U, a, a + 0.14, y, y + 0.14, 0.035, 0.05, 0.0, 'x', 'z-')
        paper_lamp(F, -10.4, -15.4, 0.62, 2.7, power=46)
        R.lamp(T, (0.0, 2.7, 4.4), '#ffdcaa', 78, 0.5)

    def tree():
        """A small old pine on a tall stand, dark against the paper on your right."""
        T = F.at(13.9, FLOOR_Y, -15.7)
        h = 1.72
        S.block(LACQUER, T, -0.95, 0.95, h - 0.12, h, -0.72, 0.72, 0.04, 'x', '')
        for sx in (-1, 1):
            for sz in (-1, 1):
                horn(P, LACQUER, T, [(sx * 0.80, h - 0.10, sz * 0.58), (sx * 0.86, h * 0.55, sz * 0.62), (sx * 0.80, h * 0.18, sz * 0.58), (sx * 0.95, 0.0, sz * 0.68)], (0.085, 0.05), 6, 8)
        P.block(LACQUER, T, -0.78, 0.78, 0.42, 0.48, -0.56, 0.56, 0.02, 'x', '')
        Q = T.at(0, h, 0)
        pot = M('plain', '#28406e', 0.14)
        P.block(pot, Q, -0.98, 0.98, 0.07, 0.42, -0.60, 0.60, 0.05, 'x', 'y+y-')
        P.block(pot, Q, -1.05, 1.05, 0.38, 0.47, -0.67, 0.67, 0.03, 'x', 'y-')
        P.quad(M('cloth', '#4d6a35', fine=3.0), Q, (-1.0, 0.475, 0.62), (1.0, 0.475, 0.62), (1.0, 0.475, -0.62), (-1.0, 0.475, -0.62), None, (0, 1, 0))
        for i in range(7):
            P.ball(M('cloth', ('#4d6a35', '#5c7a3e')[i % 2], fine=3.0), Q, -0.75 + 0.26 * i, 0.44, 0.22 * math.sin(i * 2.2), 0.24, 10, 5, 0.42)
        bark = M('timber', '#5c4030', 1.0)
        trunk = [(-0.10, 0.45, 0.0), (0.22, 0.95, 0.05), (-0.22, 1.45, -0.05), (0.20, 2.00, 0.02), (0.04, 2.55, 0.0), (0.20, 2.95, 0.0)]
        horn(P, bark, Q, trunk, (0.24, 0.05), 9, 22)
        pads = []
        for (x, y, z), r_ in (((-1.55, 1.55, 0.25), 0.80), ((1.50, 1.95, -0.10), 0.86), ((-1.05, 2.35, -0.25), 0.66), ((0.95, 2.75, 0.20), 0.62), ((0.20, 3.25, 0.0), 0.68), ((-0.35, 1.90, 0.45), 0.46)):
            k = min(range(len(trunk)), key=lambda i: abs(trunk[i][1] - (y - 0.30)))
            a = Vector(trunk[k])
            b = Vector((x, y - 0.06, z))
            horn(P, bark, Q, [tuple(a), tuple(a.lerp(b, 0.45) + Vector((0, 0.16, 0))), tuple(b)], (0.085, 0.03), 6, 8)
            pads.append((x, y, z, r_))
        u0, v0, u1, v1 = PLACES['pine']
        for x, y, z, r_ in sorted(pads, key=lambda p: p[2]):
            for i in range(5):                                # each pad: cards of needles, leaning back
                a = (i - 2) * 0.42
                U = Q.at(x + 0.10 * (i - 2) * r_, y + 0.02 * i, z + (0.18 - 0.09 * i) * r_, yaw=a * 0.8, pitch=-0.35 + 0.12 * (i % 3))
                f = i % 2
                P.poly(M('paint', rough=0.9), U, [(-r_, -0.26 * r_, 0), (r_, -0.26 * r_, 0), (r_, 1.10 * r_, 0), (-r_, 1.10 * r_, 0)], (0.0, 0.8, 0.6), [((u1 if f else u0), v0), ((u0 if f else u1), v0), ((u0 if f else u1), v1), ((u1 if f else u0), v1)])
        paper_lamp(F, 16.7, -13.4, 0.60, 2.5, power=40)

    # ---------------------------------------------------------------- overhead

    def ceiling():
        n = 38
        w = 2 * A / n
        for i in range(n):
            a = -A + i * w
            t = rnd.uniform(0.86, 1.10)
            S.quad(M('timber', tuple(min(1.0, v * t) for v in rgb('#dcc6a2')), 0.95, dens=0.55), F, (a, CEIL, -A), (a + w, CEIL, -A), (a + w, CEIL, A), (a, CEIL, A), 'y', (0, -1, 0))
            if i:
                P.block(POST, F, a - 0.035, a + 0.035, CEIL - 0.09, CEIL, -A, A, 0.0, 'z', 'y+z-z+')
        # a square of coffers over the table: black laths, gold ground, flowers
        h, m, y = 7.35, 6, CEIL - 0.16
        T = F.at(0, y, 0, pitch=math.pi / 2)                  # looking up: x to the right, y toward the front of the room, z down
        S.frame(LACQUER, T, -h, h, -h, h, [(0.0, -0.16), (0.0, 0.16), (0.34, 0.16), (0.34, 0.0)])
        a = h - 0.34
        s = 2 * a / m
        chart = S.face(M('plain', '#b98a38', 0.42), T, [(-a, -a), (a, -a), (a, a), (-a, a)], 0.0)
        for i in range(1, m):
            c = -a + i * s
            S.block(LACQUER, T, c - 0.08, c + 0.08, -a, a, 0.0, 0.14, 0.02, 'y', 'z-y-y+')
            S.block(LACQUER, T, -a, a, c - 0.08, c + 0.08, 0.0, 0.142, 0.02, 'x', 'z-x-x+')
        for i in range(m + 1):
            for j in range(m + 1):
                P.block(LEAF, T, -a + i * s - 0.15, -a + i * s + 0.15, -a + j * s - 0.15, -a + j * s + 0.15, 0.142, 0.158, 0.0, 'x', 'z-')
        for i in range(m):
            for j in range(m):
                k = (i * 2 + j * 3 + (i * j) % 2) % 6
                x0, y0 = -a + i * s + 0.20, -a + j * s + 0.20
                R.paint(T, chart, PLACES[f'crest{k}'], x0, x0 + s - 0.40, y0, y0 + s - 0.40, 0.0, flip=(i + j) % 2 == 1)

    # ---------------------------------------------------------------- light

    def lamps():
        V = side(0, A)
        # what the alley sends in: through the opening, and through the paper on either side
        R.area(V, (-2.6, 2.4, -0.6), (-3.4, -1.6, 9), '#ff5a8a', 190, 4.8, 6.0)
        R.area(V, (2.6, 2.4, -0.6), (3.4, -1.6, 9), '#5aa8ff', 230, 4.8, 6.0)
        R.area(V, (0, 5.2, -2.2), (0, -1.6, 5), '#ff9a7a', 70, 9.0, 0.6)
        for s, cs in ((-1, (('#ff5a9a', 15.6), ('#6ac0ff', 12.0), ('#ff9a5a', 8.2))), (1, (('#6ad0ff', 7.0), ('#ff5a78', 10.6), ('#ff5ab0', 16.0)))):
            for c, x in cs:
                R.area(V, (s * x, 2.4, 0.16), (s * x * 0.86, -0.6, 9), c, 62, 3.4, 5.2)
        # wet boards and faces under the eave
        R.area(F, (0, 4.6, FRONT + 6.0), (0, 2.0, -A), '#ff6a8a', 520, 12.0, 4.0)
        # paper lamps cannot fill so tall a room: a soft light over the table, as if from all of them
        R.lamp(F, (0, 7.8, 0), '#ffe2b8', 520, 2.4)
        R.area(F, (0, 8.4, 9.0), (0, 2.4, -A), '#ffe9d2', 420, 16.0, 1.6)
        R.area(F, (0, 5.9, -9.5), (0, CEIL, -11.0), '#ffe6cc', 230, 22.0, 5.0)
        R.area(F, (0, 5.9, 9.5), (0, CEIL, 11.0), '#ffe6cc', 230, 22.0, 5.0)

    signs = []
    front()
    left()
    right()
    behind()
    ceiling()
    gold_screen()
    tree()
    chabudai(F.at(9.6, 0, -15.2, yaw=0.4))
    outside()
    lamps()
    return dict(room=R, sheets=dict(art='tokyo-art', view='tokyo-view'), floor=('#9a8a54', '#9a8a54', 0), pendant=('#ffdcaa', 620), exposure=1.15, balance=(1.0, 1.0, 1.04),
                shell=(20.5, FLOOR_Y, CEIL), sky=(SKY[0], round(math.radians(SKY[1]), 4), *SKY[2:]), signs=signs, reach=120)


SHINE_H = art_.layout(art_.shine())[1]
INK = dict(karaoke=PINK, yakitori='#ff5a24', bar=CYAN, open24='#ff5ab4', sushi='#6aa8ff', hotel='#7a5af0', fortune='#b06aff', jazz='#46f0c0', stand='#ff3a2a', sakaba=AMBER, tempura='#f4d8a8', coffee='#c89050', tea='#7af06a', koi='#ff5a3a')
