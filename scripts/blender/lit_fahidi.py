"""A majlis in the old town of Dubai at noon (see lit_rooms.py). You face the door of a house built of reef stone: beyond it
lie a sunlit yard, a palm, the gate, the Creek with its boats. The sun comes in through the door, between the turned bars of
the windows and through the pierced gypsum over them. On your left is the seat under the wind tower, where the breeze comes
down; on your right the coffee hearth with its row of pots; behind you the carved door, and overhead mats of palm leaf on
poles of mangrove. There is no writing anywhere.
"""
import math
from functools import partial

from mathutils import Matrix, Vector

import fahidi_art
import lit_gulf
from arches import bezier, offset
from lit_gulf import CLAY, DARK, TEAK
from lit_kit import FLOOR_Y, M, X
from lit_parts import niche, pictures, pillow, reveal, ring, screen, slab, star_cross, tassel
from lit_rooms import AGED, BRASS, IRON, Room, round_, side
from lit_set import horn

A, THICK = 18.4, 1.3                     # how far the walls stand from the table, and how thick they are
FRIEZE, OVER = 7.42, 8.62                # the band of carved gypsum round the room
PLATE, CEIL = 8.94, 9.34                 # the timber the poles lie on, and the mats over them
DOOR, SPRING, RISE = 7.4, 3.7, 2.95      # the way out to the yard
WINDOWS, HALF, SILL, HEAD = (8.75, 12.35), 1.25, -0.35, 3.2
DAIS, SEAT = -1.15, 10.4                 # the floor and the width of the seat under the wind tower
YARD, GATE = -1.75, -38.0
SUN = Vector((0.30, -0.57, 0.765)).normalized()
SKY = fahidi_art.SKY
ART = fahidi_art.layout()[1]

PLASTER = M('plaster', '#f6e7cd', 1.05)
CORAL = M('coral', '#fff3de', 1.0)
POLE = M('timber', '#a07a55', 1.5)
MAT = M('mat', '#ecd3a6', 1.0, dens=0.5)
RED = M('cloth', '#b2282a', fine=1.6)
WINE = M('cloth', '#7d1a1e', fine=1.6)
BLACK = M('cloth', '#3a302c', fine=1.6)
GREEN = M('cloth', '#2f6a4a', fine=1.6)
SANDY = M('plain', '#cda77c', 0.9)
ROPE = M('plain', '#b39468', 0.95)
SEA = '#3f8f96'
STAR = 2.4                               # one star of the carved gypsum, as it is scanned


def carved(tint, size, rough=1.0):
    """Carving with a star every `size` units."""
    return M('gypsum', tint, rough, fine=STAR / size)


def arch(cx, y0, w, spring, rise, n=9):
    """A pointed opening: its left foot, up over the point, its right foot."""
    h = w / 2
    q = bezier((-h, 0), (-h, rise * 0.54), (-h * 0.58, rise * 0.86), (0, rise), n)
    over = q + [(-x, y) for x, y in q[:-1]][::-1]
    feet = y0 < spring - 1e-6
    return ([(cx - h, y0)] if feet else []) + [(cx + x, spring + y) for x, y in over] + ([(cx + h, y0)] if feet else [])


def rect(x0, x1, y0, y1):
    return [(x0, y0), (x0, y1), (x1, y1), (x1, y0)]


def fahidi(seed=23):
    R = Room(seed)
    S, P, rnd = R.S, R.P, R.rnd
    F = X()
    pic = pictures(ART)
    dallah, finjan, sprinkler, jar, basket, dhow = (partial(f, P) for f in (lit_gulf.dallah, lit_gulf.finjan, lit_gulf.sprinkler, lit_gulf.jar, lit_gulf.basket, lit_gulf.dhow))
    burner, lantern, date_palm = partial(lit_gulf.burner, R), partial(lit_gulf.lantern, R), lambda T, *a: lit_gulf.date_palm(P, T, ART['frond'], *a)

    def stars(B, V, x0, x1, y0, y1, z, size, tint='#fff4e2', rough=1.0, nrm=(0, 0, 1)):
        """A carved field, a star in its middle."""
        n = max(1, round((x1 - x0) / size))
        s = (x1 - x0) / n
        ym = (y0 + y1) / 2
        u0 = 0.0
        v = lambda y: y - ym + s / 2 + 8 * s
        B.poly(carved(tint, s, rough), V, [(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], nrm, [(u0, v(y0)), (u0 + n * s, v(y0)), (u0 + n * s, v(y1)), (u0, v(y1))])

    # ---------------------------------------------------------------- walls

    def wall_(V, outline, holes=(), bare=()):
        """Plaster smoothed by hand, left open at `bare` on the reef stone the house is built of."""
        S.face(PLASTER, V, outline, 0.0, [*holes, *(rect(*b) for b in bare)])
        for x0, x1, y0, y1 in bare:
            S.frame(PLASTER, V, x0, x1, y0, y1, [(0.0, 0.0), (0.04, -0.007), (0.08, -0.032), (0.105, -0.075), (0.11, -0.13)])
            S.quad(CORAL, V, (x0 + 0.09, y0 + 0.09, -0.11), (x1 - 0.09, y0 + 0.09, -0.11), (x1 - 0.09, y1 - 0.09, -0.11), (x0 + 0.09, y1 - 0.09, -0.11), 'x', (0, 0, 1))

    def crown(V):
        """The band of stars between two rounded edges, the timber over it, and the wall behind the poles' ends."""
        y0, y1 = FRIEZE + 0.09, OVER - 0.09
        s = y1 - y0
        n = round(2 * A / s)
        S.poly(carved('#fff4e2', s), V, [(-A, y0, 0.0), (A, y0, 0.0), (A, y1, 0.0), (-A, y1, 0.0)], (0, 0, 1), [(0, 0), (n * s, 0), (n * s, s), (0, s)])
        for y in (FRIEZE, OVER - 0.13):
            S.bar(PLASTER, V, [(0.0, y - 0.01)] + round_(0.0, y + 0.065, 0.075, -80, 80, 6) + [(0.0, y + 0.14)], -A, A, 0.0, (1.0, 1.0))
        S.run(DARK, V, [(0.0, OVER), (0.17, OVER)] + round_(0.17, OVER + 0.05, 0.05, -90, 0, 3) + round_(0.17, PLATE - 0.05, 0.05, 0, 90, 3) + [(-0.3, PLATE)], [(-A, 0.0), (A, 0.0)], (1.0, 1.0))
        S.quad(PLASTER, V, (-A - 0.3, PLATE - 0.02, -0.28), (A + 0.3, PLATE - 0.02, -0.28), (A + 0.3, CEIL + 0.05, -0.28), (-A - 0.3, CEIL + 0.05, -0.28), 'x', (0, 0, 1))

    def foot(V, *spans):
        """The wall's thicker foot."""
        for a, b in spans:
            S.bar(PLASTER, V, [(0.13, FLOOR_Y), (0.13, -0.92), (0.115, -0.84), (0.07, -0.78), (0.0, -0.76)], a, b)

    def recess(V, cx, y0, w, spring, rise, deep=0.62, back=None):
        """A niche with a pointed head; returns the wall's hole."""
        out = arch(cx, y0, w, spring, rise)
        niche(R, V, out, 0.0, deep, PLASTER, back or PLASTER, 0.06)
        return ring(out, 0.06)

    # ---------------------------------------------------------------- seats and cushions

    def seats(V, x0, x1, z=0.0, y=FLOOR_Y, deep=2.2, start=0, tall=1.12, rests=True, B=None, h=0.6):
        """A mattress along the wall, a sadu band down its front, cushions to lean on, and square rests for the arms."""
        slab(B or S, RED, V, x0, x1, y, y + h, z + 0.02, z + deep, 0.09, 4, 'y-')
        n = max(1, round((x1 - x0) / 2.2))
        w = (x1 - x0 - 0.2) / n
        for i in range(n):
            a = x0 + 0.1 + i * w
            pic(P, V, 'sadu0', a, a + w, y + 0.08, y + 0.08 + 0.43, z + deep + 0.012, 0.95)
        n = max(1, round((x1 - x0 - 0.1) / 1.34))
        step = (x1 - x0) / n
        for i in range(n):
            x = x0 + (i + 0.5) * step
            k = (i + start) % 4
            face = ART[('cush0', 'cush1', 'cush2')[k if k < 3 else 0]] if k < 3 else None
            q = rnd.uniform(-0.05, 0.05)
            pillow(R, V.at(x, y + h + tall / 2 - 0.05, z + 0.34, pitch=-0.2 + q * 0.6, roll=q), min(1.28, step * 1.02), tall, M('art', rough=0.95) if face else (BLACK if (i + start) % 8 < 4 else GREEN), face, 0.2, 6)
        if rests:
            m = max(0, round((x1 - x0) / 4.4) - 1)
            for i in range(m):
                x = x0 + (x1 - x0) * (i + 1) / (m + 1)
                rest(V, x, y + h, z + 1.12)

    def rest(V, x, y, z):
        """A square cushion to put an arm on."""
        slab(P, WINE, V, x - 0.3, x + 0.3, y, y + 0.52, z - 0.55, z + 0.55, 0.08, 3, 'y-')
        pic(P, V, 'cush1', x - 0.22, x + 0.22, y + 0.05, y + 0.47, z + 0.558, 0.95)
        T = V.at(x, y + 0.527, z, pitch=-math.pi / 2)
        pic(P, T.at(roll=math.pi / 2), 'sadu2', -0.46, 0.46, -0.2, 0.2, 0.0, 0.95, at=(0, 0, 0.3, 1))

    # ---------------------------------------------------------------- brass, clay and basketwork

    def tray_table(T, r=0.95, h=0.62, y=FLOOR_Y, laid=True):
        """A round brass tray on a folding stand of teak, with what a guest is given first."""
        for i in range(4):
            a = math.pi / 4 + i * math.pi / 2
            P.block(TEAK, T.at(0, y, 0, yaw=a), -0.05, 0.05, 0.0, h - 0.02, r * 0.55, r * 0.65, 0.015, 'y')
            P.block(TEAK, T.at(0, y, 0, yaw=a), -r * 0.42, r * 0.42, h * 0.62, h * 0.72, r * 0.40, r * 0.45, 0.01, 'x')
        P.lathe(BRASS, T, [(0.0, h - 0.02), (r * 0.9, h - 0.02), (r * 0.97, h + 0.01), (r, h + 0.07), (r * 0.985, h + 0.075), (r * 0.94, h + 0.02), (r * 0.62, h + 0.012), (r * 0.60, h + 0.02), (r * 0.58, h + 0.012), (0.0, h + 0.012)], 0, y, 0, 30, 1.0, 50)
        if laid:
            t = y + h + 0.012
            dallah(T.at(-0.30, t, -0.22, yaw=-0.7), 0.78)
            for i in range(4):
                finjan(T, 0.12 + 0.17 * (i % 2), t, -0.42 + 0.19 * (i // 2) + 0.05 * (i % 2))
            P.lathe(TEAK, T, [(0.0, 0.0), (0.18, 0.0), (0.27, 0.07), (0.30, 0.12), (0.28, 0.12), (0.2, 0.05), (0.0, 0.04)], 0.30, t, 0.30, 16)
            for i in range(19):                                          # dates
                a, q = 2.39996 * i, 0.23 * math.sqrt(i / 19)
                U = T.at(0.30 + q * math.cos(a), t + 0.115 + 0.055 * (1 - q / 0.23), 0.30 + q * math.sin(a), yaw=a * 1.7, pitch=math.pi / 2 - 0.2)
                P.ball(M('plain', ('#4a2414', '#5e2f18', '#7a4220')[i % 3], 0.35), U, 0, 0, 0, 0.034, 6, 4, 1.7)
            sprinkler(T, -0.40, t, 0.38, 0.62)

    def tray(V, i, x, y, r, z=0.0):
        """A palm-leaf tray on the wall, a little hollow."""
        u0, v0, u1, v1 = ART[f'tray{i}']
        n, c = 20, P.chart(1.0)
        put = lambda q, t: (x + r * q * math.cos(t), y + r * q * math.sin(t), z + 0.05 + 0.12 * q ** 3)
        uv = lambda q, t: (u0 + (u1 - u0) * (0.5 + 0.485 * q * math.cos(t)), v0 + (v1 - v0) * (0.5 + 0.485 * q * math.sin(t)))
        m = M('art', rough=0.95)
        for q0, q1 in ((0.0, 0.55), (0.55, 1.0)):
            for k in range(n):
                a, b = 2 * math.pi * k / n, 2 * math.pi * (k + 1) / n
                pts = [(q0, a), (q1, a), (q1, b), (q0, b)] if q0 else [(0.0, a), (q1, a), (q1, b)]
                P.poly(m, V, [put(*p) for p in pts], [(-0.5 * p[0] * math.cos(p[1]), -0.5 * p[0] * math.sin(p[1]), 1) for p in pts], [uv(*p) for p in pts], c, [(p[0] * r * math.cos(p[1]), p[0] * r * math.sin(p[1])) for p in pts])
        P.tube(M('plain', '#c9a468', 0.95), V, [(x + r * 1.0 * math.cos(2 * math.pi * k / n), y + r * 1.0 * math.sin(2 * math.pi * k / n), z + 0.15) for k in range(n)], 0.028, 5, closed=True)

    def chest(V, x, w=2.3, h=1.5, deep=1.25, z=0.1):
        """A mandoos: a dowry chest covered with brass stars and nails, on turned feet."""
        y = FLOOR_Y + 0.22
        S.block(M('timber', '#6e3324', 0.7), V, x - w, x + w, y, y + h - 0.3, z, z + deep, 0.02, 'x', 'z-')
        S.block(M('timber', '#6e3324', 0.7), V, x - w - 0.06, x + w + 0.06, y + h - 0.27, y + h, z - 0.02, z + deep + 0.06, 0.05, 'x', 'z-')
        n = 2
        for i in range(n):
            a = x - w + 0.06 + (2 * w - 0.12) * i / n
            pic(P, V, 'nails', a, a + (2 * w - 0.12) / n, y + 0.05, y + h - 0.34, z + deep + 0.008, 0.3, slot='paint')
        for sx in (-1, 1):
            for zz in (0.18, deep - 0.05):
                P.lathe(TEAK, V, [(0.07, 0.0), (0.12, 0.07), (0.08, 0.16), (0.12, 0.23)], x + sx * (w - 0.22), FLOOR_Y, z + zz, 9)
            P.block(BRASS, V, x + sx * (w + 0.05) - 0.03, x + sx * (w + 0.05) + 0.03, y + h * 0.42, y + h * 0.62, z + 0.3, z + deep - 0.3, 0.01, 'z')
        P.lathe(BRASS, V.at(x, y + h - 0.42, z + deep + 0.02, pitch=math.pi / 2), [(0.17, 0.0), (0.17, 0.03), (0.10, 0.06), (0.0, 0.07)], seg=14)
        P.tube(BRASS, V, [(x + 0.11 * math.sin(t), y + h - 0.55 + 0.13 * math.cos(t), z + deep + 0.10) for t in (2 * math.pi * i / 12 for i in range(12))], 0.022, 5, closed=True)
        return y + h

    # ---------------------------------------------------------------- ahead: the door to the yard

    def front():
        V = side(0, A)
        door = arch(0, FLOOR_Y, DOOR, SPRING, RISE)
        holes, bare = [], []
        for s in (-1, 1):
            for x in WINDOWS:
                c = s * x
                win = rect(c - HALF, c + HALF, SILL, HEAD)
                holes.append(ring(win, 0.05))
                reveal(S, PLASTER, V, win, 0.0, -THICK, 0.05, closed=True)
                window(V, c)
                lun = arch(c, 4.0, 2 * HALF, 4.8, 1.75, 7)
                holes.append(ring(lun, 0.05))
                reveal(S, PLASTER, V, lun, 0.0, -THICK, 0.05, closed=True)
                inside = lambda x_, y_, c=c: abs(x_ - c) < HALF + 0.3 and 3.7 < y_ < 4.8 + 1.95 * (1 - (abs(x_ - c) / (HALF + 0.35)) ** 2.2)
                screen(P, M('plaster', '#fff2dc', 1.0), V, star_cross(c - 1.5, c + 1.5, 3.86, 6.62, 0.6), -0.42, 0.12, 0.075, 0.012, inside)
                S.block(DARK, V, c - HALF - 0.32, c + HALF + 0.32, HEAD + 0.05, HEAD + 0.30, -0.12, 0.05, 0.03, 'x', 'z-')
            x = s * 6.68
            holes.append(recess(V, x, 1.15, 0.92, 2.85, 0.85))
            things(V.at(x, 1.15, -0.30), s)
            bare.append((*sorted((s * 14.35, s * 17.95)), -0.55, 7.0))
            bare.append((*sorted((s * 4.75, s * 7.15)), 5.15, 7.0))
        big = offset(door, 0.09)
        wall_(V, [(-A, FLOOR_Y), *big, (A, FLOOR_Y), (A, FRIEZE), (-A, FRIEZE)], holes, bare)
        reveal(S, PLASTER, V, door, 0.0, -THICK, 0.09)
        # a raised rim of plaster round the arch, cut with a line of small stars
        rim(V, door)
        S.quad(M('coral', '#f2dfc0', 0.9), V, (-DOOR / 2, FLOOR_Y + 0.004, 0.02), (DOOR / 2, FLOOR_Y + 0.004, 0.02), (DOOR / 2, FLOOR_Y + 0.004, -THICK), (-DOOR / 2, FLOOR_Y + 0.004, -THICK), 'x', (0, 1, 0))
        crown(V)
        for s in (-1, 1):
            leaves(V, s)
            a, b = sorted((s * 6.02, s * 14.1))
            seats(V, a, b, 0.12, deep=1.95, start=1 if s > 0 else 0, tall=0.98)
            foot(V, sorted((s * 14.1, s * A)))
        for i, (x, y, r) in enumerate(((-15.55, 5.0, 1.02), (-16.75, 3.05, 0.86))):
            tray(V, (0, 1)[i], x, y, r, -0.1)
        for i, (x, y, r) in enumerate(((16.75, 5.1, 0.90), (15.5, 3.15, 1.05))):
            tray(V, (3, 4)[i], x, y, r, -0.1)

    def rim(V, out):
        a, b = offset(out, 0.24), offset(out, 0.86)
        c, j = S.chart(), S.jit()
        s = 0.62
        m = carved('#fff4e2', s)
        run = 0.0
        for i in range(len(out) - 1):
            l = (math.dist(a[i], a[i + 1]) + math.dist(b[i], b[i + 1])) / 2
            pts = [(*a[i], 0.05), (*b[i], 0.05), (*b[i + 1], 0.05), (*a[i + 1], 0.05)]
            S.poly(m, V, pts, (0, 0, 1), [(run, 0), (run, s), (run + l, s), (run + l, 0)], c, [p[:2] for p in pts])
            run += l
        for d, w in ((0.17, 0.08), (0.86, 0.08)):
            q0, q1, q2 = offset(out, d), offset(out, d + w / 2), offset(out, d + w)
            c = S.chart()
            for i in range(len(out) - 1):
                f = lambda o: ((o[i + 1][1] - o[i][1]), -(o[i + 1][0] - o[i][0]))
                n = Vector((*f(q1), 0)).normalized()
                for u, v, zu, zv, e in ((q0, q1, 0.0, 0.085, 1), (q1, q2, 0.085, 0.0, -1)):
                    pts = [(*u[i], zu), (*v[i], zv), (*v[i + 1], zv), (*u[i + 1], zu)]
                    k0, k1 = (0.8, 0.1) if e > 0 else (0.1, 0.8)
                    S.poly(PLASTER, V, pts, [tuple(n * e * k0 + Vector((0, 0, 1))), tuple(n * e * k1 + Vector((0, 0, 1))), tuple(n * e * k1 + Vector((0, 0, 1))), tuple(n * e * k0 + Vector((0, 0, 1)))], None, c, [p[:2] for p in pts])

    def window(V, c):
        """Turned bars in a teak frame, set back in the wall; the shutters stand open to the yard."""
        z = -0.78
        x0, x1 = c - HALF, c + HALF
        S.frame(TEAK, V, x0, x1, SILL, HEAD, [(0.0, z), (0.05, z + 0.03), (0.13, z + 0.03), (0.16, z), (0.16, z - 0.16)])
        for y in (1.28,):
            P.block(TEAK, V, x0 + 0.12, x1 - 0.12, y - 0.06, y + 0.06, z - 0.14, z + 0.0, 0.015, 'x', 'x-x+')
        n = 7
        for i in range(n):
            x = x0 + 0.16 + (x1 - x0 - 0.32) * (i + 0.5) / n
            for a, b in ((SILL + 0.16, 1.22), (1.34, HEAD - 0.16)):
                h = b - a
                P.lathe(TEAK, V, [(0.030, 0.0), (0.030, 0.10 * h), (0.055, 0.14 * h), (0.030, 0.18 * h), (0.026, 0.42 * h), (0.062, 0.5 * h), (0.026, 0.58 * h), (0.030, 0.82 * h), (0.055, 0.86 * h), (0.030, 0.90 * h), (0.030, h)], x, a, z - 0.07, 7, tall=True)
        for s in (-1, 1):                                                # shutters
            T = V.at(c + s * HALF, 0, -THICK, yaw=-s * 0.22)
            a, b = sorted((0.0, s * 0.07))
            P.block(TEAK, T, a, b, SILL, HEAD, -HALF + 0.03, -0.02, 0.012, 'y')
            for q in range(3):
                y = SILL + 0.18 + q * 1.13
                P.block(DARK, T, a - 0.02, b + 0.02, y, y + 0.95, -HALF + 0.20, -0.18, 0.012, 'y')

    def things(T, s):
        if s > 0:
            dallah(T.at(0.02, 0, 0, yaw=-0.5), 1.0)
        else:
            sprinkler(T, -0.16, 0, -0.02, 1.15)
            sprinkler(T, 0.18, 0, 0.06, 0.9, AGED)

    def leaves(V, s):
        """The door's leaves, folded back on the wall: carved stars between rows of brass."""
        w, h = 1.86, 6.05
        x0 = 3.98 if s > 0 else -3.98 - w
        T = V.at(x0, FLOOR_Y + 0.05, 0.05)
        S.block(DARK, T, 0.02, w - 0.02, 0.0, h, 0.0, 0.13, 0.015, 'y', 'z-')
        S.block(TEAK, T, 0.0, w, 0.0, h, 0.15, 0.29, 0.02, 'y', 'z-')
        rows = 5
        b = 0.24
        ch = (h - b * (rows + 1)) / rows
        for r in range(rows):
            y = b + r * (ch + b)
            for q in range(2):
                a = 0.13 + q * (w - 0.26 + 0.12) / 2
                e = a + (w - 0.26 - 0.12) / 2
                P.frame(DARK, T, a, e, y, y + ch, [(0.0, 0.29), (0.0, 0.33), (0.035, 0.345), (0.07, 0.325), (0.075, 0.30)])
                stars(S, T, a + 0.07, e - 0.07, y + 0.07, y + ch - 0.07, 0.302, e - a - 0.14, '#9a5f3a', 0.75)
        for r in range(rows + 1):
            y = b / 2 + r * (ch + b)
            for q in range(6):
                P.lathe(BRASS, T.at(0.15 + (w - 0.30) * q / 5, y, 0.29, pitch=math.pi / 2), [(0.058, 0.0), (0.05, 0.03), (0.026, 0.052), (0.0, 0.058)], seg=9, hard=70)
        x = 0.24 if s < 0 else w - 0.24
        P.lathe(BRASS, T.at(w / 2, 2.45, 0.29, pitch=math.pi / 2), [(0.15, 0.0), (0.15, 0.02), (0.07, 0.05), (0.05, 0.11), (0.0, 0.13)], seg=14)
        P.tube(BRASS, T, [(w / 2 + 0.15 * math.sin(t), 2.31 + 0.15 * math.cos(t), 0.38) for t in (2 * math.pi * i / 14 for i in range(14))], 0.022, 6, closed=True)

    # ---------------------------------------------------------------- in the front corners

    def corners():
        lit_gulf.falcon(R, F.at(-15.7, 0, -15.0, yaw=0.62), GREEN)
        jar(F.at(-13.2 - 3.4, 0, -13.4), 1.15, CLAY, True)
        # on the right: two jars, a tall lantern standing on the floor
        jar(F.at(16.6, 0, -15.6), 1.55, CLAY)
        jar(F.at(15.0, 0, -16.6), 1.15, SANDY)
        T = F.at(16.4, FLOOR_Y + 0.62 * 1.35, -13.3)
        lantern(T, 1.35, 0.95 * 1.35, 30)
        # behind you: a dhow on a chest, baskets of dates and spice
        T = F.at(-15.6, 0, 15.6, yaw=math.pi * 0.75)
        P.lathe(TEAK, T, [(0.0, 0.0), (0.7, 0.0), (0.72, 0.08), (0.2, 0.2), (0.14, 0.5), (0.2, 1.0), (0.14, 1.3), (0.9, 1.5), (0.95, 1.56), (0.93, 1.62), (0.0, 1.62)], 0, FLOOR_Y, 0, 20)
        dhow(T.at(0, FLOOR_Y + 1.62, 0), 1.25)
        for i, (x, z, r, h) in enumerate(((15.9, 15.9, 0.85, 1.25), (14.5, 16.7, 0.62, 0.9), (16.9, 14.3, 0.58, 0.8))):
            basket(F, x, FLOOR_Y, z, r, h, i * 2)

    # ---------------------------------------------------------------- on the left: the seat under the wind tower

    def tower_seat():
        V = side(2, A)
        out = arch(0, DAIS, SEAT, 3.35, 3.3, 11)
        holes = [ring(out, 0.09)]
        for x in (-8.0, 8.0):
            holes.append(recess(V, x, 1.3, 1.5, 3.3, 1.2))
        for x in (-12.0, 12.0):
            holes.append(recess(V, x, 1.3, 1.5, 3.3, 1.2))
        bare = [(-11.0, -9.0, 1.0, 6.9), (9.0, 11.0, 1.0, 6.9), (-17.9, -13.2, 1.0, 6.9), (13.2, 17.9, 1.0, 6.9)]
        wall_(V, [(-A, FLOOR_Y), (A, FLOOR_Y), (A, FRIEZE), (-A, FRIEZE)], holes, bare)
        reveal(S, PLASTER, V, out, 0.0, -THICK, 0.09, closed=True)
        rim(V, out)
        crown(V)
        # what stands in the niches
        for i, x in enumerate((-12.0, -8.0, 8.0, 12.0)):
            T = V.at(x, 1.3, -0.32)
            if i == 0:
                P.lathe(CLAY, T, [(0.0, 0.0), (0.16, 0.0), (0.34, 0.24), (0.38, 0.48), (0.26, 0.74), (0.13, 0.86), (0.12, 1.0), (0.18, 1.08), (0.12, 1.04)], seg=16)
            elif i == 1:
                dallah(T.at(-0.26, 0, 0, yaw=0.3), 1.05)
                dallah(T.at(0.34, 0, 0.05, yaw=-0.4), 0.72, AGED)
            elif i == 2:
                basket(T, 0, 0, 0, 0.44, 0.66, 1)
            else:
                P.lathe(M('plain', '#3f8f96', 0.2), T, [(0.0, 0.0), (0.15, 0.0), (0.30, 0.2), (0.34, 0.5), (0.24, 0.8), (0.11, 0.95), (0.10, 1.2), (0.16, 1.28), (0.1, 1.24)], seg=16)
        # the chamber itself: three walls, the floor of the dais, the crossed blades that bring the wind down
        w, z0, z1, top = SEAT / 2 + 0.7, -THICK, -THICK - 5.4, 15.0
        S.quad(M('mat', '#e6cfa4', 1.0, fine=1.4), V, (-w, DAIS + 0.008, -0.30), (w, DAIS + 0.008, -0.30), (w, DAIS + 0.008, z1), (-w, DAIS + 0.008, z1), 'x', (0, 1, 0))
        S.run(M('coral', '#f2dfc0', 0.9), V, [(0.12, FLOOR_Y), (0.12, DAIS - 0.04), (0.105, DAIS + 0.005), (0.06, DAIS + 0.024), (-0.30, DAIS + 0.024), (-0.31, DAIS + 0.008)], [(-SEAT / 2, 0.0), (SEAT / 2, 0.0)])
        nich = [arch(x, 1.7, 1.2, 3.0, 0.95) for x in (-2.9, 0.0, 2.9)]
        U = V.at(0, 0, z1)
        S.face(PLASTER, U, [(-w, DAIS), (w, DAIS), (w, top), (-w, top)], 0.0, [ring(q, 0.05) for q in nich])
        for i, q in enumerate(nich):
            niche(R, U, q, 0.0, 0.55, PLASTER, PLASTER, 0.05)
            T = U.at((-2.9, 0.0, 2.9)[i], 1.7, -0.27)
            if i == 1:
                lantern(T.at(0, 0.62, 0), 0.95, 0.9, 8)
            else:
                P.lathe(CLAY if i else SANDY, T, [(0.0, 0.0), (0.14, 0.0), (0.29, 0.2), (0.33, 0.42), (0.22, 0.64), (0.11, 0.74), (0.10, 0.88), (0.15, 0.94), (0.1, 0.92)], seg=14)
        for s in (-1, 1):
            E = V.at(s * w, 0, (z0 + z1) / 2, yaw=-s * math.pi / 2)
            S.quad(PLASTER, E, (-2.7, DAIS, 0), (2.7, DAIS, 0), (2.7, top, 0), (-2.7, top, 0), 'x', (0, 0, 1))
        S.quad(PLASTER, V, (-w, 6.9, z0), (w, 6.9, z0), (w, top, z0), (-w, top, z0), 'x', (0, 0, -1))
        S.quad(PLASTER, V, (-w, top, z0), (w, top, z0), (w, top, z1), (-w, top, z1), 'x', (0, -1, 0))
        diag = math.hypot(2 * w, 5.4)
        for s in (-1, 1):
            U = V.at(0, 0, (z0 + z1) / 2, yaw=s * math.atan2(5.4, 2 * w))
            S.block(PLASTER, U, -diag / 2, diag / 2, 5.5, top, -0.13, 0.13, 0.06, 'x', 'x-x+y+')
            for y in (5.95,):
                P.tube(POLE, U, [(-diag / 2, y, 0.0), (diag / 2, y, 0.0)], 0.16, 8)
        # seats on three sides, a rug, a tray with coffee and dates
        seats(V, -w + 0.05, w - 0.05, z1 + 0.05, DAIS, 2.0, 1, rests=False, h=0.5)
        for s in (-1, 1):
            E = V.at(s * w, 0, 0, yaw=-s * math.pi / 2)
            seats(E, *((1.5, 4.6) if s < 0 else (-4.6, -1.5)), 0.05, DAIS, 1.7, 2 if s > 0 else 0, rests=False, h=0.5)
        T = V.at(0, DAIS + 0.02, (z0 + z1) / 2 + 1.05, pitch=-math.pi / 2)
        u0, v0, u1, v1 = ART['kilim']
        S.poly(M('art', rough=0.95), T, [(-2.35, -1.62, 0), (2.35, -1.62, 0), (2.35, 1.62, 0), (-2.35, 1.62, 0)], (0, 0, 1), [(u0, v0), (u1, v0), (u1, v1), (u0, v1)])
        tray_table(V.at(0.0, 0, z0 - 1.65), 1.0, 0.6, DAIS + 0.022)
        burner(V.at(2.55, 0, z0 - 1.2), 0, DAIS + 0.01, 0, 1.25)
        lantern(V.at(-0.0, 4.35, (z0 + z1) / 2), 1.05, 1.3, 16, sway=6.4)
        # the light and the breeze that come down
        R.area(V, (0, top - 0.3, (z0 + z1) / 2), (0, 0, (z0 + z1) / 2), '#fff1d8', 4200, 2 * w - 0.4, 5.0)
        down = V.d((0.0, -6.6, 0.9))
        R.shaft(V, (-w + 0.3, 5.6, z0 - 0.15), (2 * w - 0.6, 0, 0), (0, 0, z1 - z0 + 0.4), tuple(down), 0.45, '#fff0d6')
        # seats along the wall on either side
        for s in (-1, 1):
            a, b = sorted((s * 6.45, s * 14.2))
            seats(V, a, b, 0.12, start=2 if s > 0 else 3)
            foot(V, sorted((s * 14.2, s * A)))
        for i, (x, y, r) in enumerate(((-15.6, 4.6, 0.95), (15.5, 4.7, 0.95))):
            tray(V, (5, 0)[i], x, y, r, -0.1)

    # ---------------------------------------------------------------- on the right: the coffee hearth

    def hearth():
        V = side(6, A)
        holes = []
        for x in (-11.9, 11.9):
            holes.append(recess(V, x, 1.3, 1.5, 3.3, 1.2))
        bare = [(-17.9, -13.2, 1.0, 6.9), (13.2, 17.9, 1.0, 6.9)]
        wall_(V, [(-A, FLOOR_Y), (A, FLOOR_Y), (A, FRIEZE), (-A, FRIEZE)], holes, bare)
        crown(V)
        # the wall of shelves: built out in plaster, stepped at its top, carved wherever nothing stands
        W, D = 4.7, 0.95
        steps = [(-W, 5.5), (-W + 0.8, 5.5), (-W + 0.8, 6.15), (-W + 1.6, 6.15), (-W + 1.6, 6.8), (W - 1.6, 6.8), (W - 1.6, 6.15), (W - 0.8, 6.15), (W - 0.8, 5.5), (W, 5.5)]
        low = [rect(-W + 0.55, W - 0.55, -0.1, 1.45)]
        mid = [arch(-W + 1.15 + (2 * W - 2.3) * i / 6, 2.25, 0.98, 3.1, 0.62, 6) for i in range(7)]
        T = V.at(0, 0, D)
        fire = arch(0, FLOOR_Y, 3.4, -1.05, 0.62, 7)
        S.face(PLASTER, T, [(-W, FLOOR_Y), (W, FLOOR_Y), *steps[::-1]], 0.0, [ring(q, 0.05) for q in (*low, *mid)])
        for a, b in zip(steps, steps[1:]):                                # its steps, seen from above and from the side
            if a[1] == b[1]:
                S.quad(PLASTER, V, (a[0], a[1], D), (b[0], b[1], D), (b[0], b[1], 0), (a[0], a[1], 0), 'x', (0, 1, 0))
            else:
                n = -1 if a[1] < b[1] else 1
                S.quad(PLASTER, V, (a[0], min(a[1], b[1]), 0), (a[0], min(a[1], b[1]), D), (a[0], max(a[1], b[1]), D), (a[0], max(a[1], b[1]), 0), 'y', (n, 0, 0))
        for s in (-1, 1):
            S.quad(PLASTER, V, (s * W, FLOOR_Y, 0), (s * W, FLOOR_Y, D), (s * W, 5.5, D), (s * W, 5.5, 0), 'y', (s, 0, 0))
        for q in (*low, *mid):
            niche(R, T, q, 0.0, 0.78, PLASTER, PLASTER, 0.05)
        for x0, x1, y0, y1, k in ((-W + 0.12, W - 0.12, 1.62, 2.12, 0.5), (-W + 0.12, W - 0.12, 4.0, 5.3, 1.3), (-W + 1.75, W - 1.75, 5.5, 6.6, 1.1)):
            stars(S, T, x0, x1, y0, y1, 0.012, k)
            S.frame(PLASTER, T, x0 - 0.05, x1 + 0.05, y0 - 0.05, y1 + 0.05, [(0.0, 0.0), (0.02, 0.05), (0.05, 0.06), (0.08, 0.04), (0.09, 0.0)])
        for i in range(6):                                                # the pots, large to small
            x = -W + 1.35 + (2 * W - 2.7) * i / 5
            dallah(T.at(x, -0.1, -0.36, yaw=-0.35), 1.22 - 0.09 * abs(i - 1.5), BRASS if i % 3 != 2 else AGED, 14)
        for i in range(7):
            x = -W + 1.15 + (2 * W - 2.3) * i / 6
            U = T.at(x, 2.25, -0.34)
            if i % 3 == 0:
                sprinkler(U, 0, 0, 0, 1.15)
            elif i % 3 == 1:
                for j in range(3):
                    finjan(U, 0, 0.055 * j, 0)
                    finjan(U, 0.18, 0.055 * j, 0.06)
                    finjan(U, -0.18, 0.055 * j, 0.06)
            else:
                P.lathe(CLAY if i == 2 else M('plain', '#3f8f96', 0.2), U, [(0.0, 0.0), (0.12, 0.0), (0.24, 0.16), (0.27, 0.34), (0.18, 0.52), (0.09, 0.60), (0.09, 0.70), (0.14, 0.76), (0.09, 0.74)], seg=12)
        # the hearth before it: a low trough of stone with coals and burning wood
        z0, z1, w = D, D + 2.5, 2.7
        y = FLOOR_Y + 0.42
        rimm = M('coral', '#f2dfc0', 0.9)
        for a, b, c, d in ((-w, w, z1 - 0.32, z1), (-w, w, z0, z0 + 0.25), (-w, -w + 0.32, z0 + 0.25, z1 - 0.32), (w - 0.32, w, z0 + 0.25, z1 - 0.32)):
            S.block(rimm, V, a, b, FLOOR_Y, y, c, d, 0.05, 'x' if b - a > 1 else 'z', 'y-')
        P.grid(M('plain', '#8f867c', 1.0), V, lambda u, v: (-w + 0.3 + (2 * w - 0.6) * u, FLOOR_Y + 0.22 + 0.09 * math.sin(math.pi * u) * math.sin(math.pi * v), z0 + 0.22 + (z1 - z0 - 0.5) * v), 8, 4, 4.8, 2.0, (0, 1, 0))
        cz = (z0 + z1) / 2
        for i in range(58):
            a, q = 2.39996 * i, math.sqrt((i + 0.5) / 58)
            x, z = 1.55 * q * math.cos(a), cz + 0.62 * q * math.sin(a)
            hot = 1 - q
            P.ball(M('glow', ('#ff8a34', '#ff5a1c', '#d83a10', '#7a1c08')[min(3, int(q * 3.4 + rnd.random()))], emit=0.5 + 2.0 * hot * rnd.uniform(0.6, 1.0)), V, x, FLOOR_Y + 0.33 + 0.10 * hot, z, rnd.uniform(0.07, 0.12), 6, 4, 0.8)
        for x, a, r in ((-0.5, 0.35, 0.085), (0.45, -0.5, 0.075), (0.0, 1.2, 0.07)):
            U = V.at(x, FLOOR_Y + 0.52, cz, yaw=a, pitch=0.06)
            horn(P, M('plain', '#2e2018', 0.95), U, [(-0.85, 0, 0), (0.0, 0.05, 0.03), (0.85, 0.02, -0.03)], (r, r * 0.9, r * 0.6), 7, 4)
        for x, h in ((-0.35, 0.95), (0.12, 1.15), (0.5, 0.85)):
            q = V((x, FLOOR_Y + 0.42, cz))
            R.flames.append((q.x, q.y, q.z, h))
        R.lamp(V, (0, FLOOR_Y + 0.95, cz), '#ff8a3c', 130, 0.45, True)
        R.halo(V, (0, FLOOR_Y + 0.75, cz), 4.2, '#ff8a3c', 1.0)
        for x, k, m, yaw in ((-1.75, 1.35, AGED, 0.3), (1.8, 1.15, BRASS, 2.7), (-1.2, 0.95, BRASS, 0.8)):
            dallah(V.at(x, FLOOR_Y + 0.26, cz + 0.35 * (1 if x > 0 else -1), yaw=yaw), k, m)
        R.steam(V, (-1.4, FLOOR_Y + 1.6, cz - 0.3), 1.6, 0.4, 0.5, '#e4e6e8')
        # the roasting pan and its stirrer, the mortar, a sack of beans, on a mat before the fire
        U = V.at(3.75, FLOOR_Y, D + 1.5)
        P.lathe(IRON, U, [(0.0, 0.0), (0.36, 0.0), (0.44, 0.06), (0.46, 0.12), (0.43, 0.12), (0.36, 0.05), (0.0, 0.03)], seg=20)
        P.tube(IRON, U, [(0.42, 0.1, 0.0), (1.0, 0.22, 0.25), (1.35, 0.2, 0.35)], 0.028, 6)
        for i in range(30):
            a, q = 2.39996 * i, 0.33 * math.sqrt(i / 30)
            P.ball(M('plain', '#5a3420', 0.5), U, q * math.cos(a), 0.06, q * math.sin(a), 0.035, 5, 3, 0.7)
        U = V.at(-3.8, FLOOR_Y, D + 1.3)
        P.lathe(BRASS, U, [(0.0, 0.0), (0.24, 0.0), (0.26, 0.05), (0.14, 0.14), (0.20, 0.28), (0.27, 0.62), (0.30, 0.66), (0.24, 0.62), (0.1, 0.3)], seg=16)
        P.lathe(BRASS, U.at(0.05, 0.25, 0.0, roll=-0.28), [(0.0, 0.0), (0.05, 0.03), (0.035, 0.3), (0.03, 0.75), (0.06, 0.82), (0.0, 0.88)], seg=10)
        P.lathe(M('cloth', '#d9c19a', fine=1.2), V.at(-3.55, FLOOR_Y, D + 2.5), [(0.0, 0.0), (0.42, 0.0), (0.52, 0.18), (0.50, 0.50), (0.42, 0.66), (0.47, 0.76), (0.44, 0.80), (0.36, 0.70)], seg=16)
        P.lathe(M('plain', '#6b4128', 0.7), V.at(-3.55, FLOOR_Y, D + 2.5), [(0.42, 0.64), (0.2, 0.73), (0.0, 0.76)], seg=14)
        # a chest under a hanging on one side, seats on the other
        for s in (-1, 1):
            if s < 0:
                top = chest(V, -8.3, 2.5, 1.55)
                hanging(V, -8.3, 4.6, 6.55)
                U = V.at(-8.3, top, 0.75)
                P.lathe(BRASS, U, [(0.0, 0.0), (0.55, 0.0), (0.64, 0.05), (0.66, 0.05), (0.56, 0.02), (0.0, 0.02)], -1.2, 0, 0.0, 24)
                dallah(U.at(-1.35, 0.02, 0, yaw=-0.3), 0.8)
                for i in range(3):
                    finjan(U, -0.92 + 0.16 * (i % 2), 0.02, -0.12 + 0.14 * i)
                burner(U, 1.5, 0, 0.0, 1.1, 0.8)
                sprinkler(U, 0.75, 0, 0.1, 1.0)
                sprinkler(U, 0.42, 0, -0.1, 0.8, AGED)
            else:
                seats(V, 5.1, 14.2, 0.12, start=1)
                hanging(V, 8.3, 4.6, 6.55)
            foot(V, *([(-A, -4.7)] if s < 0 else [(14.2, A)]))
        for x, m in ((-11.9, 0), (11.9, 1)):
            T = V.at(x, 1.3, -0.32)
            if m:
                basket(T, 0, 0, 0, 0.42, 0.6, 3)
            else:
                dallah(T.at(0, 0, 0, yaw=-0.4), 1.15)
        seats(V, -14.2, -11.0, 0.12, start=2, rests=False)
        for i, (x, y, r) in enumerate(((-15.5, 4.7, 0.95), (15.6, 4.5, 0.95))):
            tray(V, (2, 3)[i], x, y, r, -0.1)

    def hanging(V, x, w, top):
        """A length of sadu hung on the wall by a pole, its fringe below."""
        k = w / 10.24
        P.tube(TEAK, V, [(x - w / 2 - 0.3, top, 0.16), (x + w / 2 + 0.3, top, 0.16)], 0.05, 8, caps=True)
        rows = (('sadu1', 200), ('sadu2', 128), ('sadu0', 200), ('sadu2', 128), ('sadu1', 200))
        y = top - 0.02
        for name, px in rows:
            h = px / 1024 * w * 0.82
            u0, v0, u1, v1 = ART[name]
            G = lambda a: 0.10 + 0.018 * math.sin(a * 9.0)
            n = 8
            for i in range(n):
                a, b = i / n, (i + 1) / n
                S.poly(M('art', rough=0.95), V, [(x - w / 2 + w * a, y - h, G(a)), (x - w / 2 + w * b, y - h, G(b)), (x - w / 2 + w * b, y, G(b)), (x - w / 2 + w * a, y, G(a))], (0, 0, 1),
                       [(u0 + (u1 - u0) * a, v0), (u0 + (u1 - u0) * b, v0), (u0 + (u1 - u0) * b, v1), (u0 + (u1 - u0) * a, v1)])
            y -= h
        for i in range(26):
            a = x - w / 2 + 0.06 + (w - 0.12) * i / 25
            tassel(P, (RED, M('cloth', '#e8dcc0'), BLACK)[i % 3], V, a, y - 0.04, 0.12, 0.8)

    # ---------------------------------------------------------------- behind you: the carved door

    def behind():
        V = side(4, A)
        w, top = 2.75, 3.75
        out = arch(0, FLOOR_Y, 2 * w + 0.5, top + 0.25, 2.55, 9)
        wall_(V, [(-A, FLOOR_Y), *offset(out, 0.09), (A, FLOOR_Y), (A, FRIEZE), (-A, FRIEZE)], [], [(-17.9, -14.6, 1.0, 6.9), (14.6, 17.9, 1.0, 6.9)])
        reveal(S, PLASTER, V, out, 0.0, -0.75, 0.09)
        rim(V, out)
        crown(V)
        z = -0.62
        # over the door a fan of carved gypsum, the light behind it
        S.face(PLASTER, V, [(-w - 0.25, top), *arch(0, top + 0.25, 2 * w + 0.5, top + 0.25, 2.55, 9), (w + 0.25, top)], z)
        stars(S, V, -1.35, 1.35, top + 0.45, top + 1.8, z + 0.012, 1.35)
        S.block(TEAK, V, -w - 0.25, w + 0.25, top - 0.02, top + 0.26, z - 0.1, z + 0.14, 0.03, 'x', 'x-x+z-')
        for s in (-1, 1):
            a, b = sorted((s * w, s * (w + 0.25)))
            S.block(TEAK, V, a, b, FLOOR_Y, top, z - 0.1, z + 0.14, 0.03, 'y', 'z-y-y+')
            x0 = 0.06 if s > 0 else -w
            T = V.at(x0, FLOOR_Y + 0.04, z - 0.06)
            lw, h = w - 0.06, top - FLOOR_Y - 0.06
            S.block(TEAK, T, 0, lw, 0, h, 0.0, 0.10, 0.02, 'y', 'z-')
            rows, bb = 4, 0.26
            ch = (h - bb * (rows + 1)) / rows
            for r in range(rows):
                y = bb + r * (ch + bb)
                for q in range(2):
                    a = 0.14 + q * (lw - 0.28 + 0.14) / 2
                    e = a + (lw - 0.28 - 0.14) / 2
                    P.frame(DARK, T, a, e, y, y + ch, [(0.0, 0.10), (0.0, 0.14), (0.04, 0.16), (0.08, 0.135), (0.09, 0.11)])
                    stars(S, T, a + 0.08, e - 0.08, y + 0.08, y + ch - 0.08, 0.112, e - a - 0.16, '#9a5f3a', 0.75)
            for r in range(rows + 1):
                y = bb / 2 + r * (ch + bb)
                for q in range(8):
                    P.lathe(BRASS, T.at(0.16 + (lw - 0.32) * q / 7, y, 0.10, pitch=math.pi / 2), [(0.062, 0.0), (0.054, 0.03), (0.028, 0.055), (0.0, 0.062)], seg=9, hard=70)
            U = V.at(s * 0.42, 1.0, z + 0.04)
            P.lathe(BRASS, U.at(pitch=math.pi / 2), [(0.17, 0.0), (0.17, 0.02), (0.08, 0.05), (0.06, 0.12), (0.0, 0.14)], seg=16)
            P.tube(BRASS, U, [(0.17 * math.sin(t), -0.15 + 0.17 * math.cos(t), 0.10) for t in (2 * math.pi * i / 16 for i in range(16))], 0.024, 6, closed=True)
        # the carved post the leaves close on
        S.block(TEAK, V, -0.13, 0.13, FLOOR_Y, top, z, z + 0.17, 0.03, 'y', 'z-y-y+')
        for i in range(7):
            P.lathe(TEAK, V.at(0, FLOOR_Y + 0.5 + i * 0.72, z + 0.17, pitch=math.pi / 2), [(0.12, 0.0), (0.10, 0.03), (0.05, 0.04), (0.04, 0.07), (0.0, 0.08)], seg=12)
        for s in (-1, 1):
            a, b = sorted((s * 4.35, s * 14.3))
            seats(V, a, b, 0.12, start=0 if s > 0 else 2)
            foot(V, sorted((s * 14.3, s * A)), sorted((s * 3.35, s * 4.35)))
            name, x, pw, ph = ('dhow', -8.6, 4.4, 4.4 * 380 / 560) if s < 0 else ('falcon', 8.2, 2.5, 2.5 * 380 / 300)
            R.picture(V, x - pw / 2, x + pw / 2, 2.2, 2.2 + ph, ART[name], 0.24, 0.0, 0.0, False, DARK)
            for i, (dx, y, r) in enumerate(((3.6, 3.4, 0.88), (4.9, 4.8, 0.66)) if s < 0 else ((-2.6, 3.0, 0.72), (2.7, 4.2, 0.92), (4.4, 3.0, 0.7))):
                tray(V, (4, 1, 5, 0, 2)[i + (2 if s > 0 else 0)], x + (dx if s > 0 else -dx if i else dx), y, r)
            lantern(V.at(s * 3.75, 4.5, 0.62), 0.9, 0.95, 20)
            P.tube(IRON, V, [(s * 3.75, 5.45, 0.0), (s * 3.75, 5.55, 0.4), (s * 3.75, 5.45, 0.62)], 0.025, 5)

    # ---------------------------------------------------------------- overhead

    def ceiling():
        S.quad(MAT, F, (-A - 0.3, CEIL, -A - 0.3), (A + 0.3, CEIL, -A - 0.3), (A + 0.3, CEIL, A + 0.3), (-A - 0.3, CEIL, A + 0.3), 'x', (0, -1, 0))
        n = 38
        for i in range(n):
            x = -A + 0.5 + (2 * A - 1.0) * i / (n - 1)
            r = rnd.uniform(0.165, 0.20)
            a, b = rnd.uniform(0, 6), rnd.uniform(0.02, 0.05)
            pts = [(x + b * math.sin(a + t * 1.7), PLATE + r + 0.01 + 0.02 * math.sin(a * 2 + t), -A - 0.25 + (2 * A + 0.5) * t / 14) for t in range(15)]
            P.tube(M('timber', '#%02x%02x%02x' % tuple(int(v * rnd.uniform(0.88, 1.1)) for v in (150, 112, 78)), 1.5), F, pts, r, 7)
            for z in (-A + 0.02, A - 0.02):                              # lashed to the plate
                P.tube(ROPE, F.at(x, PLATE + r, z + (0.10 if z < 0 else -0.10)), [((r + 0.03) * math.cos(t), (r + 0.03) * math.sin(t) - 0.02, 0.05 * math.sin(2 * t)) for t in (2 * math.pi * k / 8 for k in range(8))], 0.028, 4, closed=True)
        for z in (-6.1, 6.1):
            S.block(DARK, F, -A, A, 8.32, PLATE + 0.02, z - 0.3, z + 0.3, 0.06, 'x', 'x-x+')
            for s in (-1, 1):                                            # carved brackets under its ends
                T = F.at(s * A, 0, z, yaw=-s * math.pi / 2)
                S.block(DARK, T, -0.3, 0.3, 7.5, 8.32, 0.0, 0.34, 0.05, 'x', 'z-y+')
                S.block(DARK, T, -0.3, 0.3, 7.9, 8.32, 0.34, 0.85, 0.05, 'x', 'z-y+')
        for x, z, b in ((-9.2, -6.1, 5.4), (9.2, -6.1, 6.2), (-9.2, 6.1, 5.9), (9.2, 6.1, 5.1)):
            lantern(F.at(x, 6.35, z), 1.15, 1.97, 24, sway=b)

    # ---------------------------------------------------------------- the yard, the gate, the Creek

    cuts_ = []

    def cut(T, name, x0, x1, y0, y1, z=0.0, nrm=(0, 0, 1), tint='#ffffff', back=False):
        """A picture cut out along its own edge; they are all set down at the end, the far ones first."""
        cuts_.append((T((0, 0, z)).length, len(cuts_), (T, name, x0, x1, y0, y1, z), nrm, tint, back))

    def set_cuts():
        for _, _, (T, name, x0, x1, y0, y1, z), nrm, tint, back in sorted(cuts_, key=lambda c: (-c[0], c[1])):
            pic(P, T, name, x0, x1, y0, y1, z, 0.9, slot='paint', nrm=nrm, tint=tint, back=back)

    def climber(V, root, top, tongues):
        """Bougainvillea grown up a wall and hanging back over it: a trunk that forks, a leafy head along the wall's top,
        and long sprays that fall to different lengths, each given by its place and its reach."""
        for dx, k in ((-1.7, 1.0), (0.4, 0.8), (1.9, 0.7)):
            horn(P, M('plain', '#6b5238', 0.95), V, [(root, YARD, 0.16), (root + 0.12 * dx, YARD + 2.4, 0.22), (root + 0.45 * dx, YARD + 4.6, 0.20), (root + dx, top - 0.2, 0.24)], (0.11 * k, 0.05 * k), 6, 8)
        lo, hi = tongues[0][0] - 0.5, tongues[-1][0] + 0.5
        n = round((hi - lo) / 0.62)
        for i in range(n):
            x = lo + (hi - lo) * (i + 0.5) / n
            for q in range(2):
                e = 0.5 + 0.5 * math.sin(math.pi * (i + 0.5) / n)
                name = 'green' if (i + q) % 3 == 0 else 'bough' if (i + q) % 3 == 1 else 'trail'
                w, h = (1.0, 0.68) if name == 'green' else (0.82, 0.74) if name == 'bough' else (1.15, 0.50)
                cut(V.at(x + rnd.uniform(-0.3, 0.3), top + (0.05 + 0.75 * q) * e + rnd.uniform(-0.1, 0.2), 0.42 + 0.16 * q + 0.011 * i, roll=rnd.uniform(-0.5, 0.5) + (math.pi if rnd.random() < 0.5 and name == 'trail' else 0)), name, -w, w, -h, h, nrm=(rnd.uniform(-0.5, 0.1), 0.75, 1.0))
        for i, (x, reach) in enumerate(tongues):
            m = 2 if reach > 2.0 else 1
            for q in range(m + 1):
                ln = reach * (1.0, 0.72, 0.5)[q]
                T = V.at(x + (0.0, -0.32, 0.30)[q], top + 0.15, 0.36 + 0.05 * q + 0.013 * i, roll=-math.pi / 2 + rnd.uniform(-0.16, 0.16))
                cut(T, 'trail', 0.0, ln, -0.21 * ln - 0.16, 0.21 * ln + 0.16, nrm=(rnd.uniform(-0.5, 0.0), 0.45, 1.0))

    def tower(x, z, w, top, foot_=0.0, tint='#ecd6b2'):
        """A wind tower: four slots on each face of its head, poles through its corners."""
        m = M('plaster', tint, 1.0, dens=0.3)
        T = F.at(x, 0, z)
        P.block(m, T, -w / 2, w / 2, foot_, top, -w / 2, w / 2, 0.06, 'x', 'y-z-')
        h = w * 1.15
        n = 4
        for i in range(n):
            a = -w / 2 + w * (0.10 + 0.8 * i / n + 0.03)
            b = a + w * 0.8 / n - 0.06 * w
            P.poly(M('plain', '#5a3d28', 1.0), T, [(a, top - 0.35 - h, w / 2 + 0.012), (b, top - 0.35 - h, w / 2 + 0.012), (b, top - 0.35, w / 2 + 0.012), (a, top - 0.35, w / 2 + 0.012)], (0, 0, 1))
        for y in (top - 0.10, top - 0.55 - h):
            P.block(m, T, -w / 2 - 0.1, w / 2 + 0.1, y - 0.12, y + 0.10, -w / 2, w / 2 + 0.1, 0.03, 'x', 'z-')
        for y in (top - 0.35 - h * 0.35, top - 0.35 - h * 0.75):
            for s in (-1, 1):
                P.tube(DARK, T, [(s * w * 0.40, y, w / 2 + 0.05), (s * (w * 0.5 + 0.7), y, w / 2 + 0.05)], 0.07, 5)
        for i in range(5):
            a = -w / 2 + w * (i + 0.5) / 5
            P.poly(m, T, [(a - w * 0.08, top, w / 2), (a + w * 0.08, top, w / 2), (a, top + w * 0.16, w / 2)], (0, 0, 1))

    def yard():
        G = YARD
        sand = M('plaster', '#e8cfa4', 1.1, dens=0.4)
        S.quad(sand, F, (-46, G, GATE), (46, G, GATE), (46, G, -A - THICK), (-46, G, -A - THICK), 'x', (0, 1, 0))
        S.quad(M('coral', '#f6e4c6', 1.0, dens=0.6), F, (-2.4, G + 0.02, GATE - 6), (2.4, G + 0.02, GATE - 6), (2.4, G + 0.02, -A - THICK - 0.6), (-2.4, G + 0.02, -A - THICK - 0.6), 'y', (0, 1, 0))
        S.quad(sand, F, (-30, G - 0.02, GATE - 7), (30, G - 0.02, GATE - 7), (30, G - 0.02, GATE), (-30, G - 0.02, GATE), 'x', (0, 1, 0))
        S.block(M('coral', '#f2dfc0', 0.9), F, -DOOR / 2 - 0.4, DOOR / 2 + 0.4, G, FLOOR_Y + 0.004, -A - THICK - 0.7, -A - THICK, 0.05, 'x', 'z+y-')
        # the far wall and its gate, the sea-green leaves folded back on it
        V = F.at(0, 0, GATE)
        gate = arch(0, G, 4.8, 2.35, 2.1, 8)
        top = 5.15
        line = [(46, G), (46, top)]
        for i in range(24, -25, -1):
            x = i * 1.5
            line += [(x + 0.36, top), (x + 0.36, top + 0.34), (x + 0.14, top + 0.62), (x, top + 0.78), (x - 0.14, top + 0.62), (x - 0.36, top + 0.34), (x - 0.36, top)]
        line += [(-46, top), (-46, G)]
        big = offset(gate, 0.05)
        S.face(M('plaster', '#f4dfb9', 1.05, dens=0.42), V, [*line, *big], 0.0)
        reveal(S, M('plaster', '#f4dfb9', 1.05, dens=0.5), V, gate, 0.0, -1.0, 0.05)
        S.bar(M('plaster', '#fbeccb', 1.05, dens=0.4), V, [(0.0, top - 0.42), (0.12, top - 0.38), (0.12, top - 0.22), (0.0, top - 0.18)], -46, 46)
        for s in (-1, 1):
            leaf_ = M('plain', '#3d97a0', 0.55)
            x0 = 2.55 if s > 0 else -2.55 - 2.2
            T = V.at(x0, G + 0.05, 0.04)
            P.block(leaf_, T, 0, 2.2, 0, 4.1, 0.0, 0.14, 0.02, 'y', 'z-')
            for r in range(4):
                for q in range(2):
                    P.block(M('plain', '#2c7f8a', 0.55), T, 0.16 + q * 1.0, 0.16 + q * 1.0 + 0.88, 0.18 + r * 0.98, 0.18 + r * 0.98 + 0.80, 0.14, 0.17, 0.012, 'y', 'z-')
            for r in range(5):
                for q in range(5):
                    P.ball(BRASS, T, 0.16 + q * 0.47, 0.09 + r * 0.98, 0.16, 0.045, 5, 3)
        # a bench by the gate, jars in its shade
        P.block(M('plaster', '#f0dab4', 1.0), V, 5.0, 9.6, G, G + 0.95, 0.0, 1.5, 0.08, 'x', 'z-y-')
        for x, k in ((5.5, 1.0), (6.6, 0.8), (-5.6, 1.35), (-7.1, 1.0)):
            jar(V.at(x, G - FLOOR_Y + (0.95 if x > 0 else 0.0), 0.85), k, CLAY if k != 1.0 else SANDY, seg=12)
        # bougainvillea over the wall, rooted to the right of the gate, more of it far to the left
        climber(V, 8.9, top, [(4.3, 1.7), (5.1, 2.9), (6.0, 2.2), (6.9, 3.5), (7.9, 2.6), (8.8, 1.7), (9.9, 2.8), (11.2, 1.8), (12.4, 1.1)])
        climber(V, -15.6, top, [(-18.6, 1.4), (-17.4, 2.6), (-16.2, 3.4), (-15.0, 2.2), (-13.8, 2.9), (-12.7, 1.3)])
        # palms, houses, wind towers beyond the wall
        date_palm(F.at(-3.9, G, -31.0), 6.7, 24, 3.6, 0.30, 0.3)
        date_palm(F.at(14.6, G, -33.5), 8.6, 18, 3.5, 0.28, 1.2)
        date_palm(F.at(-15.5, G, -28.0), 6.6, 18, 3.3, 0.28, 2.0)
        tower(6.9, -54.0, 4.6, 10.0, 0.0)
        tower(-17.4, -52.0, 4.6, 9.2, 0.0, '#e6cba4')
        tower(20.4, -58.0, 5.0, 10.6, 0.0, '#e6cba4')
        P.block(M('plaster', '#eed8b2', 1.0), F, 2.6, 21.5, G - 9, 6.7, -66, -55.8, 0.08, 'x', 'y-z-')
        P.block(M('plaster', '#e4caa2', 1.0), F, -30.0, -8.4, G - 9, 6.2, -64, -53.8, 0.08, 'x', 'y-z-')
        # what passes: a ferry on the Creek, gulls over it
        with R.moving(kind='pass', along=(64, 0, 0), go=30, beat=47):
            pic(P, F.at(-32, 0, -66.0), 'abra', -5.6, 5.6, -0.6, 4.65, 0.0, 0.9, slot='paint', nrm=(0, 0.5, 1))
        with R.moving(kind='pass', along=(-88, 6.0, 0), go=21, beat=38):
            for x, y, k in ((44, 7.2, 0.9), (46.5, 8.1, 0.75), (48.4, 6.9, 0.8)):
                pic(P, F.at(x, y, -62.0), 'gull', -k, k, -k / 2, k / 2, 0.0, 0.9, slot='paint', nrm=(0, 0.6, 1))
        cut(F.at(-21.0, 0, -68.0), 'boat', -12.5, 12.5, -5.0, 12.8, nrm=(0, 0.4, 1))
        sky()

    def sky():
        r, wide, foot_, top = SKY
        n = 24
        for i in range(n):
            a, b = (-wide + 2 * wide * j / n for j in (i, i + 1))
            pa, pb = ((r * math.sin(math.radians(t)), -r * math.cos(math.radians(t))) for t in (a, b))
            u0, u1 = i / n, (i + 1) / n
            P.poly(M('view', emit=1.12), F, [(pa[0], foot_, pa[1]), (pb[0], foot_, pb[1]), (pb[0], top, pb[1]), (pa[0], top, pa[1])], (-(pa[0] + pb[0]), 0, -(pa[1] + pb[1])), [(u0, 0), (u1, 0), (u1, 1), (u0, 1)])

    # ---------------------------------------------------------------- light

    def daylight():
        R.sun(SUN, '#ffe4b8', 11.0, 0.6)
        V = side(0, A)
        cool = '#dcebfa'
        R.area(V, (0, 2.4, -THICK - 0.05), (0, 1.6, 10), cool, 900, DOOR - 0.4, 8.0)
        for s in (-1, 1):
            for x in WINDOWS:
                R.area(V, (s * x, 1.4, -THICK - 0.05), (s * x, 0.8, 10), cool, 190, 2 * HALF, 3.4)
                R.area(V, (s * x, 5.1, -THICK - 0.05), (s * x, 4.0, 10), cool, 110, 2 * HALF, 2.2)
        R.area(F, (0, 46, -46), (0, 0, -40), '#cfe3f6', 42000, 150, 60)
        R.lamp(F, (0, 7.6, 2.0), '#fff3e2', 700, 2.6)
        R.area(F, (0, 7.4, 7.0), (0, 2.6, -A), '#e9f0f6', 1100, 20.0, 2.0)

    front()
    tower_seat()
    hearth()
    behind()
    corners()
    ceiling()
    with R.moving(kind='far'):
        yard()
        set_cuts()
    daylight()
    return dict(room=R, sheets=dict(art='al-fahidi-majlis-art', view='al-fahidi-majlis-view'), floor=('#c9b28c', '#6b1f20', 7.5), pendant=('#ffe0b0', 620), exposure=0.92, balance=(1.0, 1.0, 1.04), fire='#ff8a3c',
                shell=(20.0, FLOOR_Y, CEIL), sky=(SKY[0], round(math.radians(SKY[1]), 4), *SKY[2:]), reach=120)
