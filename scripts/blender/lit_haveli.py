"""A haveli in Jaipur at dusk (see lit_rooms.py). You face three cusped arches of white marble that open on a courtyard:
a fountain, a pink pavilion with its lamps lit, the fort on its hill. On your left a divan lies under a jali window, on
your right a swing hangs before another; a peacock spreads its fan over the door behind you, with music on one side of
it; and the ceiling is set with mirrors that give back every flame.
"""
import math

from mathutils import Matrix, Vector

import haveli_art
from arches import cusped, offset
from lit_kit import FLOOR_Y, T8, M, X
from lit_parts import (FLAME, blooms, bolster, column, combs, diya, garland, hole, hundi, niche, petals, pillow, reveal, rgb,
                       ring, screen, shine, slab, star_cross, tassel)
from lit_rooms import BRASS, AGED, VASES, Room, cyma, round_

A, B = 18.0, 21.567                      # how far the four long sides and the four cut corners stand from the table
W, C = 12.5, 3.889                       # half the width of each
BAY = 8.1                                # from the middle of one arch to the next
WIDE, SPRING, RISE = haveli_art.ARCH['w'], 3.6, haveli_art.ARCH['rise']
HALF, HIGH = haveli_art.ARCH['half'], haveli_art.ARCH['high']
TOP = SPRING + HIGH                      # the top of the panels over the arches
FRIEZE = TOP + 1.0
DECK = -1.35                             # the arcades stand one step above the floor
ART = haveli_art.layout()[1]

MARBLE = M('pale', '#fff7ec')
SHADE = M('pale', '#efe2d0')
VEIN = M('pale', '#d8c3a4')              # a yellower stone for sills and steps
PINK = M('plaster', '#ee8c84', 1.0)
IVORY = M('plaster', '#fff0d8', 0.9)
SAND = M('pale', '#e6a184', 2.2)
SAND2 = M('pale', '#c98468', 2.4)
MIRROR = M('sheesh', '#ffffff')
GILT = M('plain', '#dcae5a', 0.34, 1.0)
TEAK = M('walnut', '#b08a72', 0.9)
DARK = M('walnut', '#6d5145', 0.9)
WHITE = M('cloth', '#fff8ea')
WINE = M('cloth', '#d2424e')
TEAL = M('cloth', '#2f9a96')
SAFFRON = M('cloth', '#ffb23c')
CLAY = M('plain', '#b8623c', 0.85)
POT = M('art', rough=0.14)
JEWELS = ('#e0243c', '#1fb27a', '#2f6ae8', '#ffab2e', '#b43be0', '#18a8c0')
MARIGOLD = ('#f29a1c', '#f7b531', '#e8781a')


def side(k):
    """Side k: 0 is the arcade you face, then clockwise seen from above; odd ones are the cut corners."""
    yaw = k * math.pi / 4
    n = Vector((math.sin(yaw), 0, math.cos(yaw)))
    return X(Matrix.Translation(-n * (B if k % 2 else A)) @ Matrix.Rotation(yaw, 4, 'Y'))


CORNICE = ([(0.0, FRIEZE), (0.07, FRIEZE), (0.07, FRIEZE + 0.05)] + round_(0.07, FRIEZE + 0.1, 0.05, -90, 90, 4) + [(0.05, FRIEZE + 0.18)] + cyma(0.05, FRIEZE + 0.18, 0.34, 0.34, 8)
           + [(0.45, FRIEZE + 0.54), (0.45, FRIEZE + 0.62)] + round_(0.45, FRIEZE + 0.68, 0.06, -90, 90, 4) + [(0.45, FRIEZE + 0.76), (0.56, FRIEZE + 0.8), (0.56, FRIEZE + 0.98), (0.40, FRIEZE + 1.02)])
SHELF = FRIEZE + 1.02                    # where the vault begins
CROWN = 13.2


def haveli(seed=31):
    R = Room(seed)
    S, P, D, rnd = R.S, R.P, R.D, R.rnd
    lit = lambda c, rough=0.4, metal=0.0: M('paint', c, rough, metal)
    PAINT = lit('#ffffff')

    arch0 = cusped(WIDE, RISE)

    def spandrels(V, xs, limit, m=MARBLE):
        """The marble over the arches, with its inlay; returns the outlines of the openings."""
        out = []
        for cx in xs:
            o = [(cx + x, SPRING + y) for x, y in arch0]
            out.append(o)
            x0, x1 = max(-limit, cx - HALF), min(limit, cx + HALF)
            if cx == xs[0]:
                x0 = -limit
            if cx == xs[-1]:
                x1 = limit
            big = offset(o, 0.07)
            big[0], big[-1] = (big[0][0], SPRING), (big[-1][0], SPRING)
            c = S.face(m, V, [(x0, SPRING), *big, (x1, SPRING), (x1, TOP), (x0, TOP)])
            mid = len(big) // 2
            for s in (-1, 1):
                a, b = sorted((cx, cx + s * HALF))
                b2 = min(b, limit) if s > 0 else b
                part = (big[mid:] + [(b, SPRING), (b, TOP), (cx, TOP)]) if s > 0 else ([(a, SPRING)] + big[:mid + 1] + [(cx, TOP), (a, TOP)])
                R.paint(V, c, ART['spandrel'], a, b, SPRING, TOP, flip=s < 0, outline=part, m=PAINT)
            reveal(S, M('sheesh', '#ffffff', dens=1.0), V, o, 0.0, -1.2, 0.07, em=GILT, uvk=1.5)
        return out

    def upper(V, half, n):
        """The painted frieze and the cornice over it."""
        c = S.face(MARBLE, V, [(-half, TOP), (half, TOP), (half, FRIEZE), (-half, FRIEZE)])
        w = min(half, n * HALF / 2)
        for i in range(n):
            a = -w + 2 * w * i / n
            R.paint(V, c, ART['frieze'], a, a + 2 * w / n, TOP, FRIEZE, m=PAINT)
        S.run(SHADE, V, CORNICE, [(-half, 0.0), (half, 0.0)], ('oct', 'oct'))
        # a row of carved petals under the shelf, and a line of small flames along it
        k = max(3, round(2 * half / 0.56))
        for i in range(k):
            x = -half + 0.2 + (2 * half - 0.4) * (i + 0.5) / k
            w2 = (half - 0.2) / k * 0.92
            y0, y1 = FRIEZE + 0.24, FRIEZE + 0.56
            q = lambda u, v: (x + u * w2 * (math.sin(math.pi * (0.35 + 0.65 * (1 - v))) ** 0.8 if v > 0 else 0.0), y0 + (y1 - y0) * v, 0.10 + 0.34 * v ** 1.6 + 0.045 * (1 - u * u) * math.sin(math.pi * v))
            for v in range(3):
                for u in (-1, 0):
                    P.poly(GILT if i % 2 else MARBLE, V, [q(u, v / 3), q(u + 1, v / 3), q(u + 1, (v + 1) / 3), q(u, (v + 1) / 3)], [(u * .5, -.5, 1), ((u + 1) * .5, -.5, 1), ((u + 1) * .5, -.4, 1), (u * .5, -.4, 1)])

    def dado(V, a, b, z, y0, y1, n, m=MARBLE, plants=('iris', 'poppy', 'lily', 'tulip'), start=0):
        """Marble slabs with a flowering plant inlaid in each, a scroll above and a plain skirting."""
        c = S.face(m, V, [(a, y0), (b, y0), (b, y1), (a, y1)], z)
        w = (b - a) / n
        top = y1 - 0.34
        for i in range(n):
            x0, x1 = a + i * w + 0.1, a + (i + 1) * w - 0.1
            h = min(top - y0 - 0.52, (x1 - x0 - 0.16) * 4 / 3)
            q = h * 0.375
            m_ = (x0 + x1) / 2
            R.paint(V, c, ART[plants[(i + start) % len(plants)]], m_ - q, m_ + q, y0 + 0.44, y0 + 0.44 + h, z, m=PAINT)
            for (p, q0, r, t) in ((x0, x1, y0 + 0.36, 0.028), (x0, x1, top - 0.03, 0.028)):
                R.paint(V, c, gold, p, q0, r, r + t, z, m=LEAF)
            for p in (x0, x1 - 0.028):
                R.paint(V, c, gold, p, p + 0.028, y0 + 0.36, top, z, m=LEAF)
        k = max(1, round((b - a) / 2.9))
        for i in range(k):
            R.paint(V, c, ART['vine'], a + (b - a) * i / k, a + (b - a) * (i + 1) / k, y1 - 0.31, y1 - 0.02, z, m=PAINT)
        S.bar(SHADE, V, [(0.0, y1 - 0.02), (0.05, y1 - 0.02)] + round_(0.05, y1 + 0.035, 0.055, -90, 90, 5) + [(0.0, y1 + 0.09)], a, b, z)
        S.bar(SHADE, V, [(0.09, y0), (0.09, y0 + 0.2)] + [(0.09 - p, q) for p, q in cyma(0, y0 + 0.2, 0.09, 0.12, 5)], a, b, z)

    gx0, gy0, gx1, gy1 = ART['runner']                       # a patch of plain gold leaf on the sheet, for lines
    gold = (gx0 + (gx1 - gx0) * 0.1, gy0 + (gy1 - gy0) * 0.02, gx0 + (gx1 - gx0) * 0.12, gy0 + (gy1 - gy0) * 0.05)
    LEAF = PAINT

    def lines(V, c, x0, x1, y0, y1, z, w=0.03):
        for r in ((x0, x1, y0, y0 + w), (x0, x1, y1 - w, y1), (x0, x0 + w, y0, y1), (x1 - w, x1, y0, y1)):
            R.paint(V, c, gold, *r, z, m=LEAF)

    # ---------------------------------------------------------------- the three open arcades

    def arcade(k, lamps=('#ffc98a',) * 3):
        V = side(k)
        spandrels(V, (-BAY, 0.0, BAY), W)
        upper(V, W, 6)
        for s in (-1, 1):
            # four columns under each pier, on one plinth and under one slab
            x = s * HALF
            S.block(SHADE, V, x - 0.68, x + 0.68, DECK, DECK + 0.42, -1.34, 0.06, 0.05, 'x', 'y-')
            S.block(MARBLE, V, x - 0.63, x + 0.63, SPRING - 0.3, SPRING, -1.27, 0.03, 0.04, 'x', 'y+')
            for dx in (-0.33, 0.33):
                for z in (-0.33, -0.95):
                    column(R, MARBLE, V, x + dx, z, DECK + 0.42, SPRING - 0.3)
            # and the wall's end, its edge toward the arch a half round
            a, b = sorted((s * (BAY + WIDE / 2), s * W))
            c = S.face(MARBLE, V, [(a, DECK), (b, DECK), (b, SPRING), (a, SPRING)])
            m_ = (a + b) / 2
            for i in range(2):
                R.paint(V, c, ART['vine'], m_ - 0.2, m_ + 0.2, DECK + 0.75 + i * 1.95, DECK + 0.75 + (i + 1) * 1.95, m=PAINT, turn=True)
            lines(V, c, a + 0.12, b - 0.12, DECK + 0.62, SPRING - 0.2, 0.0)
            e = s * (BAY + WIDE / 2)
            S.quad(MARBLE, V, (e, DECK, 0), (e, DECK, -1.27), (e, SPRING, -1.27), (e, SPRING, 0), 'y', (-s, 0, 0))
            S.block(SHADE, V, a - (0.05 if s > 0 else 0), b + (0 if s > 0 else 0.05), DECK, DECK + 0.42, -1.3, 0.06, 0.04, 'x', 'y-z-' + ('x+' if s > 0 else 'x-'))
        # the step up, in the yellower stone
        S.run(VEIN, V, [(0.16, FLOOR_Y), (0.16, DECK - 0.09)] + round_(0.16, DECK - 0.045, 0.045, -90, 90, 4) + [(-0.2, DECK)], [(-W, 0.0), (W, 0.0)], ('oct', 'oct'))
        for i, cx in enumerate((-BAY, 0.0, BAY)):
            y = 5.95 if k == 0 and i == 1 else 4.9
            hundi(R, V, cx, y, -0.62, 0.34 if y > 5 else 0.42, SPRING + RISE - y, glass=lamps[i], power=60)
        return V

    def alcove(k, fill):
        """The covered walk behind an arcade: pink walls painted in white and gold, a jali window in the middle."""
        V = arcade(k, ('#ffb074', '#ffc98a', '#ffb074'))
        z, top = -4.9, 7.7
        S.quad(MARBLE, V, (-W, DECK, -0.2), (W, DECK, -0.2), (W, DECK, z), (-W, DECK, z), 'x', (0, 1, 0))
        win = hole(0.0, -0.3, 4.7, 3.2, 2.5, 4, 0.22)
        big = ring(win, 0.42)
        c = S.face(PINK, V, [(-W, 1.2), (W, 1.2), (W, top), (-W, top)], z, [ring(win, 0.4)] if False else [clip_low(big, 1.2)])
        for s in (-1, 1):
            x = s * BAY
            R.paint(V, c, ART['guldasta'], x - 1.62, x + 1.62, 1.45, 1.45 + 3.24 * 820 / 470, z, m=PAINT)
            for i, (a, b) in enumerate(((s * 3.6, s * 5.7), (s * 10.3, s * 12.3))):     # sprigs between
                a, b = sorted((a, b))
                for j in range(3):
                    y = 1.45 + j * 1.9
                    R.paint(V, c, ART['jaal'], a, b, y, y + (b - a), z, m=PAINT)
        for i in range(6):
            a = -W + 0.35 + (2 * W - 0.7) * i / 6
            R.paint(V, c, ART['frieze'], a, a + (2 * W - 0.7) / 6, top - 0.95, top - 0.02, z, m=PAINT)
        for s in (-1, 1):
            a, b = sorted((s * 2.92, s * W))
            dado(V, a, b, z, DECK, 1.2, 5, start=1 if s > 0 else 0)
        # under the window
        dado(V, -2.92, 2.92, z, DECK, -0.62, 1, plants=('star',))
        # the window: a marble frame, a pierced screen, the blue of the evening behind it
        fr = ring(win, 0.4)
        f2 = S.face(MARBLE, V, ring(win, 0.42), z + 0.06, [ring(win, 0.04)])
        reveal(S, MARBLE, V, ring(win, 0.42)[::-1], z + 0.06, z, 0.0, closed=True)
        reveal(S, MARBLE, V, win, z + 0.06, z - 0.5, 0.04, closed=True)
        inside = lambda x, y: abs(x) < 2.75 and y > -0.7 and (y < 3.6 or (abs(x) / 2.7) ** 2.0 + ((y - 3.2) / 3.0) ** 2 < 1.12)
        screen(P, MARBLE, V, star_cross(-2.7, 2.7, -0.75, 6.15, 0.9), z - 0.2, 0.16, 0.085, 0.022, inside)
        P.poly(M('view', emit=0.9), V, [(-3.4, -1.2, z - 2.0), (3.4, -1.2, z - 2.0), (3.4, 6.6, z - 2.0), (-3.4, 6.6, z - 2.0)], (0, 0, 1), [(0.10, 0.46), (0.17, 0.46), (0.17, 0.80), (0.10, 0.80)])
        R.area(V, (0, 2.8, z - 0.9), (0, 2.2, 4), '#9aa0e0', 90, 4.4, 6.0)
        # the ceiling and the ends
        c = S.face(IVORY, V.at(0, top, 0, pitch=math.pi / 2), [(-W, 0.2), (W, 0.2), (W, -z), (-W, -z)], n=(0, 0, 1)) if False else None
        S.quad(IVORY, V, (-W, top, -1.1), (W, top, -1.1), (W, top, z), (-W, top, z), 'x', (0, -1, 0))
        for s in (-1, 1):
            E = V.at(s * W, 0, (z - 1.25) / 2, yaw=-s * math.pi / 2)
            h = (-z - 1.25) / 2
            c = S.face(PINK, E, [(-h, 1.2), (h, 1.2), (h, top), (-h, top)])
            for j in range(3):
                R.paint(E, c, ART['jaal'], -1.05, 1.05, 1.5 + j * 1.95, 1.5 + j * 1.95 + 2.1, m=PAINT)
            dado(E, -h, h, 0.0, DECK, 1.2, 2, start=2)
        fill(V, z)
        return V

    def clip_low(poly, y):
        """The part of an opening above the height `y`, for the wall that begins there."""
        out = [p for p in poly if p[1] > y + 1e-6]
        # its two feet
        i = max(range(len(out)), key=lambda n: 0)
        xs = [p[0] for p in out if p[1] < y + 2.6]
        x0, x1 = min(p[0] for p in out), max(p[0] for p in out)
        k = next(n for n in range(len(poly)) if poly[n][1] <= y + 1e-6 < poly[(n + 1) % len(poly)][1])
        seq = [poly[(k + 1 + n) % len(poly)] for n in range(len(poly))]
        seq = [p for p in seq if p[1] > y + 1e-6]
        return [(seq[0][0], y)] + seq + [(seq[-1][0], y)]

    # ---------------------------------------------------------------- on the right: the swing

    def swing(V, z):
        zz, hang, y = z / 2 - 0.55, 7.7, -0.55
        w, d = 2.05, 0.92
        for s in (-1, 1):                               # the rosettes the chains hang from
            P.lathe(GILT, V, [(0.0, -0.16), (0.07, -0.14), (0.1, -0.06), (0.3, -0.03), (0.34, 0.0)], s * w, hang, zz, 16)
        with R.moving(kind='swing', at=tuple(round(v, 4) for v in V((0, hang, zz))), axis=tuple(round(v, 4) for v in V.d((1, 0, 0))), amp=0.05, beat=5.6):
            for s in (-1, 1):
                for q in (-1, 1):                       # chains of bells and rods: a pair at each end that meet above
                    a, b = Vector((s * w, hang - 0.1, zz)), Vector((s * w, y + 0.12, zz + q * (d - 0.12)))
                    n = 11
                    for i in range(n):
                        p, r = a.lerp(b, i / n), a.lerp(b, (i + 0.86) / n)
                        P.tube(BRASS, V, [p, r], 0.026, 6)
                        P.ball(BRASS, V, *a.lerp(b, (i + 0.93) / n), 0.062, 8, 5)
                    for t in (0.36, 0.62):              # a bird and a bell on the way down
                        c = a.lerp(b, t)
                        P.ball(GILT, V, c.x, c.y, c.z, 0.12, 10, 6, 1.25)
                        P.lathe(GILT, V, [(0.13, -0.24), (0.11, -0.12), (0.06, -0.03), (0.0, 0.0)], c.x, c.y - 0.1, c.z, 10)
            # the seat: a carved frame, turned rails, a low back
            P.block(TEAK, V, -w - 0.14, w + 0.14, y - 0.09, y + 0.09, zz - d, zz + d, 0.04, 'x')
            P.block(DARK, V, -w - 0.05, w + 0.05, y - 0.22, y - 0.09, zz - d + 0.1, zz + d - 0.1, 0.03, 'x', 'y+')
            for i in range(17):
                P.lathe(GILT, V, [(0.0, -0.16), (0.035, -0.12), (0.05, -0.06), (0.03, 0.0)], -w + 2 * w * i / 16, y - 0.2, zz + d - 0.12, 7)
            slab(P, WHITE, V, -w + 0.02, w - 0.02, y + 0.09, y + 0.4, zz - d + 0.12, zz + d - 0.05, 0.12)
            for x0, x1, zc in ((-w, w, zz - d + 0.1),):
                P.block(TEAK, V, x0, x1, y + 1.08, y + 1.22, zc - 0.06, zc + 0.06, 0.035, 'x')
                P.block(TEAK, V, x0, x1, y + 0.36, y + 0.46, zc - 0.05, zc + 0.05, 0.02, 'x')
                for i in range(18):
                    P.lathe(TEAK if i % 3 else GILT, V, [(0.028, 0.0), (0.05, 0.12), (0.028, 0.26), (0.045, 0.33), (0.028, 0.4), (0.05, 0.52), (0.028, 0.64)], x0 + 0.14 + (x1 - x0 - 0.28) * i / 17, y + 0.45, zc, 8, hard=60)
            for s in (-1, 1):
                for q in (-1, 1):
                    P.lathe(TEAK, V, [(0.07, 0.0), (0.08, 0.1), (0.05, 0.25), (0.075, 0.5), (0.05, 0.72), (0.07, 0.8), (0.07, 0.86), (0.03, 0.9), (0.055, 0.98), (0.0, 1.06)], s * w, y + 0.08, zz + q * (d - 0.12), 12, hard=60)
                P.block(TEAK, V, s * w - 0.05, s * w + 0.05, y + 0.74, y + 0.84, zz - d + 0.12, zz + d - 0.12, 0.03, 'z')
                for i in range(7):
                    P.lathe(TEAK, V, [(0.025, 0.0), (0.042, 0.1), (0.025, 0.22), (0.042, 0.33)], s * w, y + 0.42, zz - d + 0.3 + (2 * d - 0.6) * i / 6, 8, hard=60)
                bolster(R, V.at(s * (w - 0.42), y + 0.68, zz + 0.05, yaw=math.pi / 2), 1.4, 0.27, WINE if s < 0 else TEAL, None, SAFFRON)
            for x, h, t, name in ((-0.75, 0.86, 0.1, 'indigo'), (0.05, 0.94, -0.06, 'marigold'), (0.82, 0.86, 0.12, 'madder')):
                pillow(R, V.at(x, y + 0.36 + h / 2, zz - d + 0.42, pitch=-0.3, roll=t), h, h, M('art', rough=0.95), ART[name], 0.17)
        R.area(V, (0, 5.6, zz + 1.4), (0, 0.4, zz), '#ffcf96', 60, 1.0, 1.0)
        for s in (-1, 1):
            pot_plant(V, s * BAY, z + 1.45, s)

    def pot_plant(V, x, z, s):
        """A big blue-pottery jar with a palm in it."""
        T = V.at(x, DECK - FLOOR_Y, z)
        R.palm(T, 3.5, POT, 9, 0.5, ART['pottery'])

    # ---------------------------------------------------------------- on the left: the divan

    def divan(V, z):
        d0, w, h = z + 0.12, 3.6, 0.62
        y = DECK + h
        S.block(TEAK, V, -w, w, DECK, y - 0.02, d0, d0 + 2.3, 0.04, 'x', 'z-y-')
        for i in range(8):                              # its front: carved panels touched with gold
            a = -w + 0.1 + (2 * w - 0.2) * i / 8
            P.frame(GILT, V, a + 0.06, a + (2 * w - 0.2) / 8 - 0.06, DECK + 0.1, y - 0.12, [(0.0, d0 + 2.3), (0.0, d0 + 2.325), (0.025, d0 + 2.33), (0.05, d0 + 2.3)])
        slab(S, WHITE, V, -w + 0.03, w - 0.03, y - 0.02, y + 0.4, d0 + 0.05, d0 + 2.27, 0.15)
        # a madder spread over the front edge
        for i in range(3):
            pass
        for x, m, e in ((-2.3, WINE, SAFFRON), (0.0, TEAL, SAFFRON), (2.3, WINE, SAFFRON)):
            bolster(R, V.at(x, y + 0.72, d0 + 0.42), 1.95, 0.34, m, None, e)
        for s in (-1, 1):
            bolster(R, V.at(s * (w - 0.42), y + 0.66, d0 + 1.35, yaw=math.pi / 2), 1.5, 0.28, SAFFRON, None, WINE)
        for x, t, name in ((-1.15, 0.08, 'indigo'), (1.2, -0.1, 'madder'), (-2.95, 0.12, 'marigold'), (2.9, -0.08, 'indigo')):
            pillow(R, V.at(x, y + 0.86, d0 + 0.92, pitch=-0.34, roll=t), 0.95, 0.95, M('art', rough=0.95), ART[name], 0.18)
        # a brass tray on the spread, with tea and marigolds
        T = V.at(0.1, y + 0.4, d0 + 1.55)
        P.lathe(BRASS, T, [(0.0, 0.0), (0.48, 0.0), (0.56, 0.05), (0.58, 0.05), (0.5, 0.02), (0.0, 0.02)], seg=26)
        P.lathe(BRASS, T, [(0.09, 0.0), (0.1, 0.03), (0.19, 0.12), (0.2, 0.22), (0.14, 0.33), (0.06, 0.39), (0.075, 0.45), (0.04, 0.5), (0.0, 0.56)], -0.12, 0.02, 0.0, 16)
        P.tube(BRASS, T, [(0.05, 0.16, 0.0), (0.16, 0.2, 0.0), (0.2, 0.34, 0.0), (0.25, 0.38, 0.0)], 0.022, 6)
        P.tube(BRASS, T, [(-0.27, 0.32, 0.0), (-0.4, 0.3, 0.0), (-0.42, 0.18, 0.0), (-0.31, 0.12, 0.0)], 0.02, 6)
        for a in (0.4, 1.2, 2.1):
            P.lathe(CLAY, T, [(0.05, 0.0), (0.055, 0.02), (0.075, 0.13), (0.07, 0.13), (0.05, 0.03)], 0.34 * math.cos(a), 0.02, 0.34 * math.sin(a), 10)
        R.area(V, (0, 5.6, d0 + 3.2), (0, 0.2, d0 + 1.2), '#ffcf96', 70, 1.6, 0.8)
        for s in (-1, 1):
            pot_plant(V, s * BAY, z + 1.45, s)

    # ---------------------------------------------------------------- ahead: the courtyard

    def courtyard():
        V = arcade(0, ('#ffb074', '#ffcf96', '#ffb074'))
        S.quad(MARBLE, V, (-W, DECK, -0.2), (W, DECK, -0.2), (W, DECK, -4.6), (-W, DECK, -4.6), 'x', (0, 1, 0))
        # low pierced rails in the side arches
        for s in (-1, 1):
            a, b = sorted((s * (HALF + 0.6), s * (BAY + WIDE / 2)))
            screen(P, MARBLE, V, combs(a + 0.2, b - 0.2, DECK + 0.26, DECK + 1.1, 0.34), -0.6, 0.12, 0.07, 0.018, lambda x, y: a + 0.12 < x < b - 0.12 and DECK + 0.1 < y < DECK + 1.3)
            S.block(SHADE, V, a, b, DECK + 1.16, DECK + 1.36, -0.82, -0.5, 0.05, 'x', 'x-x+')
            S.block(SHADE, V, a, b, DECK, DECK + 0.2, -0.8, -0.52, 0.03, 'x', 'x-x+y-')
            for i in range(3):
                x = a + (b - a) * (i + 0.5) / 3
                if i != 1:
                    diya(R, V, x, DECK + 1.36, -0.66, 1.25, CLAY, 3.0, 0.8)
                else:
                    blooms(R, V, x, DECK + 1.5, -0.66, 0.2, 26, MARIGOLD, 0.075, '#3d6a34')
        for s in (-1, 1):                               # brass urns of marigolds beside the middle arch
            T = V.at(s * 2.72, 0, 0.75)
            urn(T, 1.0)
        far = M('pale', '#e8ad92', 2.0, dens=0.45)
        with R.moving(kind='far'):
            yard(V)

    def urn(T, k):
        P.lathe(BRASS, T, [(0.0, 0.0), (0.3, 0.0), (0.33, 0.05), (0.2, 0.14), (0.12, 0.26), (0.16, 0.34), (0.36, 0.52), (0.5, 0.78), (0.52, 0.98), (0.42, 1.16), (0.3, 1.26), (0.3, 1.34), (0.46, 1.44), (0.44, 1.46), (0.28, 1.4), (0.26, 1.3)], 0, FLOOR_Y, 0, 24, k, 50)
        petals(P, GILT, T, 0, FLOOR_Y + 0.36 * k, 0, 0.17 * k, 0.34 * k, 12, 0.55, 1.05)
        for a in range(2):
            t = math.pi * a
            P.tube(BRASS, T, [(0.47 * k * math.cos(t), FLOOR_Y + 0.95 * k, 0), (0.68 * k * math.cos(t), FLOOR_Y + 1.08 * k, 0), (0.62 * k * math.cos(t), FLOOR_Y + 1.3 * k, 0), (0.34 * k * math.cos(t), FLOOR_Y + 1.28 * k, 0)], 0.035 * k, 7)
        blooms(R, T, 0, FLOOR_Y + 1.46 * k, 0, 0.46 * k, 64, MARIGOLD + ('#c8302a',), 0.11 * k, '#3f6f35', 0.85)

    def yard(V):
        """Outside: steps, a paved garden court, a channel and a fountain, a pink pavilion, the hill and the sky."""
        G = -2.6                                        # the ground of the court
        sand = M('pale', '#e9ae94', 2.4, dens=0.35)
        rose = M('plaster', '#e88f78', 1.0, dens=0.42)
        rose2 = M('plaster', '#c9705c', 1.0, dens=0.42)
        cream = M('plaster', '#ffe6cc', 1.0, dens=0.4)
        white = M('pale', '#f4e8dc', 1.4, dens=0.5)
        for i in range(3):                              # steps down, the width of the arcade
            y = DECK - 0.32 * i
            S.block(white, V, -W - 1, W + 1, y - 0.42, y, -5.2 - 0.62 * i, -4.5, 0.04, 'x', 'z+y-')
        beds = [(s * a, s * b) for s in (-1, 1) for a, b in ((3.1, 9.4),)]
        S.quad(sand, V, (-19, G, -5), (19, G, -5), (19, G, -21), (-19, G, -21), 'x', (0, 1, 0))
        for a, b in beds:                               # two beds of roses
            a, b = sorted((a, b))
            S.quad(M('plain', '#2c3a1e', 1.0, dens=0.3), V, (a, G + 0.05, -8.3), (b, G + 0.05, -8.3), (b, G + 0.05, -17.2), (a, G + 0.05, -17.2), None, (0, 1, 0))
            S.frame(white, V.at(0, G, 0, pitch=-math.pi / 2), a - 0.2, b + 0.2, 8.1, 17.4, [(0.0, 0.0), (0.0, 0.16), (0.2, 0.16), (0.2, 0.0)])
            for i in range(7):
                for j in range(9):
                    x, z = a + 0.45 + (b - a - 0.9) * i / 6 + rnd.uniform(-.12, .12), -8.8 - 7.9 * j / 8 + rnd.uniform(-.14, .14)
                    blooms(R, V, x, G + 0.32, z, 0.36, 8, (('#e2566e', '#f0a0a8', '#fbe6da'), MARIGOLD)[(i + j) % 2], 0.105, '#35602f', 0.7, fine=(5, 3))
        # the channel, and the pool with its fountain
        for x0, x1 in ((-1.35, -0.85), (0.85, 1.35)):
            S.block(white, V, x0, x1, G, G + 0.2, -19.4, -6.6, 0.04, 'z', 'y-')
        water = M('water', '#0d2a3c', 0.06)
        P.quad(water, V, (-0.86, G + 0.1, -6.7), (0.86, G + 0.1, -6.7), (0.86, G + 0.1, -19.4), (-0.86, G + 0.1, -19.4), None, (0, 1, 0))
        O = V.at(0, G, -12.8)
        S.lathe(white, O, [(3.35, 0.0), (3.35, 0.34), (3.42, 0.4), (3.42, 0.46), (2.95, 0.46), (2.95, 0.1)], seg=8)
        P.poly(water, O, [(2.98 * math.cos(math.pi * i / 4), 0.32, 2.98 * math.sin(math.pi * i / 4)) for i in range(8)], (0, 1, 0))
        P.lathe(white, O, [(0.5, 0.0), (0.42, 0.3), (0.2, 0.5), (0.17, 0.9), (0.24, 1.02), (0.8, 1.2), (1.25, 1.42), (1.3, 1.5), (1.2, 1.48), (0.3, 1.3), (0.14, 1.36), (0.12, 1.8), (0.16, 1.9), (0.5, 2.0), (0.66, 2.12), (0.6, 2.12), (0.12, 2.02), (0.06, 2.3), (0.0, 2.34)], seg=20)
        petals(P, white, O, 0, 1.12, 0, 0.62, 0.34, 14, 1.3, 1.0)
        q = O((0, 2.34, 0))
        R.waters.append((q.x, q.y, q.z, 1.15, 2.0, 1.95))    # a jet: where, how high it rises, how far down it falls, how far out
        for i in range(8):
            a = math.pi / 4 * (i + 0.5)
            diya(R, O, 3.18 * math.cos(a), 0.46, 3.18 * math.sin(a), 1.7, CLAY, 6.0, 1.3)
        for i in range(9):                              # a flame at every step of the channel
            for s in (-1, 1):
                diya(R, V, s * 1.12, G + 0.2, -7.1 - 1.15 * i if i < 3 else -15.0 - 0.75 * (i - 3), 1.6, CLAY, 4.0 if i % 2 else 0, 1.1)
        # cypresses in line with the beds
        for s in (-1, 1):
            for z, h in ((-8.0, 3.9), (-17.6, 4.6)):
                for x in (2.35, 10.2):
                    cypress(V.at(s * x, G, z), h)
        pavilion(V.at(0, G, -20.6))
        # walls to either side, bougainvillea over them
        for s in (-1, 1):
            E = V.at(s * 16.6, G, -13.0, yaw=-s * math.pi / 2)
            S.face(rose, E, [(-8.2, 0), (8.2, 0), (8.2, 4.2), (-8.2, 4.2)], holes=[hole(x, 0.5, 1.9, 2.2, 0.95, 3, 0.1) for x in (-6.0, -3.0, 0.0, 3.0, 6.0)])
            for x in (-6.0, -3.0, 0.0, 3.0, 6.0):
                niche(R, E, hole(x, 0.5, 1.9, 2.2, 0.95, 3, 0.1), 0.0, 0.5, cream, rose2, 0.03)
                diya(R, E, x, 0.5, 0.05, 2.0, CLAY, 9.0 if x in (-3.0, 3.0) else 0, 1.5)
            merlons(E, -8.2, 8.2, 4.2, cream, rose)
            for i in range(5):
                bougainvillea(E.at(-7.4 + i * 3.7 + rnd.uniform(-.4, .4), 4.3, 0.2), 1.5)
        for s in (-1, 1):                               # and hanging by the arcade's own outer edge
            bougainvillea(V.at(s * (BAY + 3.7), 6.6, -1.9), 1.5, 90)
            bougainvillea(V.at(s * (HALF + 0.05), 7.1, -1.8), 1.0, 60)
        # the evening: one wide picture far behind (sixteen below the table's top to twenty-seven above it)
        n, r = 26, 80.0
        for i in range(n):
            a0, a1 = (math.radians(-62 + 124 * j / n) for j in (i, i + 1))
            pt = lambda a, y: (r * math.sin(a), y, -r * math.cos(a) + A)
            P.poly(M('view', emit=1.0), V, [pt(a0, -16.0), pt(a1, -16.0), pt(a1, 27.0), pt(a0, 27.0)], (0, 0, 1), [(i / n, 0), ((i + 1) / n, 0), ((i + 1) / n, 1), (i / n, 1)])
        # the light of the sky on all of it, and through the arches
        R.area(V, (0, 17, -14), (0, 0, -12), '#9a8cd0', 1900, 34, 20)
        R.area(V, (0, 6, -36), (0, 1.0, -8), '#ff9f78', 900, 30, 9)
        for x, w in ((0.0, 6.4), (-BAY, 6.2), (BAY, 6.2)):
            R.area(V, (x, 3.2, -1.5), (x, 2.0, 7), '#b3a4e0', 120, w, 6.6)

    def merlons(E, x0, x1, y, m, m2, k=0.62):
        n = round((x1 - x0) / k)
        S.block(m, E, x0, x1, y, y + 0.14, -0.3, 0.12, 0.02, 'x', 'z-')
        for i in range(n):
            c = x0 + (x1 - x0) * (i + 0.5) / n
            w = (x1 - x0) / n * 0.42
            P.poly(m2, E, [(c - w, y + 0.14, 0.04), (c + w, y + 0.14, 0.04), (c + w * 1.05, y + 0.42, 0.04), (c + w * 0.5, y + 0.62, 0.04), (c, y + 0.78, 0.04), (c - w * 0.5, y + 0.62, 0.04), (c - w * 1.05, y + 0.42, 0.04)], (0, 0, 1))

    def cypress(T, h):
        g0 = M('plain', '#16321c', 1.0)
        P.lathe(g0, T, [(0.1, 0.0), (0.1, 0.3), (0.42, 0.5), (0.52, h * 0.3), (0.44, h * 0.6), (0.24, h * 0.86), (0.0, h)], seg=9, hard=80)
        for i in range(150):
            t = (i + 0.5) / 150
            y = 0.4 + (h - 0.45) * t
            r = 0.1 + 0.46 * math.sin(math.pi * min(1.0, 0.16 + 0.84 * (1 - t) ** 0.85)) ** 0.8 * (1 - t * 0.55)
            a = i * 2.39996
            o = Vector((math.cos(a), 0, math.sin(a)))
            s = Vector((-math.sin(a), 0, math.cos(a)))
            p = o * r + Vector((0, y, 0))
            L = rnd.uniform(0.28, 0.42)
            g = rnd.uniform(0.75, 1.35)
            P.poly(M('leaf', (0.13 * g, 0.27 * g, 0.13 * g), 0.8), T, [tuple(p - s * 0.07), tuple(p + s * 0.07), tuple(p + o * 0.1 + Vector((0, L, 0)))], tuple(o + Vector((0, 0.3, 0))))

    def bougainvillea(T, r, n=60):
        """A fall of magenta: loose bracts and a few leaves, thinning downward."""
        for i in range(n * 3):
            t = rnd.random()
            a = rnd.uniform(0, 2 * math.pi)
            q = r * math.sqrt(rnd.random()) * (1 - 0.45 * t)
            p = Vector((q * math.cos(a), 0.45 * r * (1 - q / r) - t * r * 1.5, abs(q * math.sin(a)) * 0.55))
            u = Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-.3, 1))).normalized()
            v = u.cross(Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-1, 1)))).normalized()
            L = rnd.uniform(0.10, 0.17)
            c = (0.17, 0.33, 0.13) if i % 4 == 0 else rnd.choice(((0.78, 0.12, 0.42), (0.88, 0.2, 0.5), (0.66, 0.08, 0.38), (0.95, 0.42, 0.62)))
            P.poly(M('leaf', c, 0.8), T, [tuple(p), tuple(p + (u + v) * L * 0.6), tuple(p + u * L * 1.4), tuple(p + (u - v) * L * 0.6)], (0, 0.4, 1))

    def dome(T, r, m, seg=16, tall=1.15):
        prof = [(r * 0.94, 0.0), (r * 1.04, r * 0.14), (r * 1.06, r * 0.34), (r * 0.98, r * 0.58), (r * 0.78, r * 0.82 * tall), (r * 0.46, r * 1.02 * tall), (r * 0.18, r * 1.16 * tall), (0.0, r * 1.28 * tall)]
        P.lathe(m, T, prof, seg=seg, hard=80)
        petals(P, m, T, 0, r * 1.0 * tall, 0, r * 0.5, r * 0.18, 10, 0.4, 1.0)
        P.lathe(GILT, T, [(0.09 * r, 0.0), (0.05 * r, 0.12 * r), (0.12 * r, 0.24 * r), (0.04 * r, 0.36 * r), (0.09 * r, 0.46 * r), (0.0, 0.75 * r)], 0, r * 1.24 * tall, 0, 8)

    def chhatri(T, r, m, roof, posts=6):
        """A little domed kiosk on slender posts, a lamp under it."""
        P.lathe(m, T, [(r * 1.2, 0.0), (r * 1.2, r * 0.2), (0.0, r * 0.2)], seg=posts)
        for i in range(posts):
            a = 2 * math.pi * i / posts
            P.lathe(m, T, [(r * 0.11, 0.0), (r * 0.08, r * 0.3), (r * 0.08, r * 1.3), (r * 0.14, r * 1.5)], r * math.cos(a), r * 0.2, r * math.sin(a), 7)
        P.lathe(m, T, [(r * 0.9, r * 1.68), (r * 1.18, r * 1.68), (r * 1.6, r * 1.6), (r * 1.6, r * 1.66), (r * 1.1, r * 1.9), (r * 0.9, r * 1.96)], seg=posts * 2)
        dome(T.at(0, r * 1.94, 0), r * 0.94, roof, 12)
        P.ball(M('glow', FLAME, emit=6.0), T, 0, r * 0.75, 0, r * 0.13, 7, 5, 1.6)
        R.halo(T, (0, r * 0.8, r * 0.3), r * 3.0, '#ffb45a', 0.4)

    def pavilion(T):
        rose = M('plaster', '#ec937c', 1.0, dens=0.5)
        cream = M('plaster', '#ffe9d2', 1.0, dens=0.45)
        white = M('pale', '#f4e8dc', 1.4, dens=0.5)
        S.block(white, T, -8.6, 8.6, 0.0, 0.75, -4.6, 0.6, 0.05, 'x', 'y-z-')
        for i in range(2):
            S.block(white, T, -2.6, 2.6, 0.0, 0.5 - 0.25 * i, 0.5, 0.95 + 0.35 * i, 0.03, 'x', 'y-z-')
        xs = [-6.4, -3.2, 0.0, 3.2, 6.4]
        holes_ = [hole(x, 0.75, 2.45, 2.3, 1.15, 4, 0.12) for x in xs]
        top = 4.2
        c = S.face(rose, T, [(-8.2, 0.75), (8.2, 0.75), (8.2, top), (-8.2, top)], holes=[ring(h, 0.03) for h in holes_])
        for x, h in zip(xs, holes_):
            reveal(S, cream, T, h, 0.0, -0.5, 0.03)
            for s in (-1, 1):
                a, b = sorted((x, x + s * 1.6))
                R.paint(T, c, ART['spandrel'], a, b, 2.55, 2.55 + 1.6 * 585 / 608, flip=s < 0, m=PAINT) if False else None
            for y, w in ((top - 0.55, 1.6),):
                R.paint(T, c, ART['frieze'], x - w, x + w, y, y + 0.5, m=PAINT)
        for i in range(6):
            x = -8.0 + 3.2 * i
            R.paint(T, c, ART['vine'], x - 0.14, x + 0.14, 1.0, 2.9, m=PAINT, turn=True)
        # inside: a lamplit wall and floor
        S.quad(cream, T, (-8.2, 0.76, -0.4), (8.2, 0.76, -0.4), (8.2, 0.76, -4.2), (-8.2, 0.76, -4.2), 'x', (0, 1, 0))
        c = S.face(rose, T, [(-8.2, 0.76), (8.2, 0.76), (8.2, top), (-8.2, top)], -4.2)
        for x in xs:
            R.paint(T, c, ART['guldasta'], x - 0.95, x + 0.95, 1.0, 1.0 + 1.9 * 820 / 470, -4.2, m=PAINT)
            R.lamp(T, (x, 3.0, -1.9), '#ffb868', 95, 0.25)
            P.ball(M('glow', '#ffcf8c', emit=5.0), T, x, 3.0, -1.9, 0.2, 8, 6, 1.4)
            R.halo(T, (x, 3.0, -1.6), 1.7, '#ffb866', 0.2)
        # a deep sloping eave, the parapet, domes
        S.quad(cream, T, (-8.9, top - 0.18, 1.05), (8.9, top - 0.18, 1.05), (8.3, top + 0.42, 0.0), (-8.3, top + 0.42, 0.0), 'x', (0, 0.8, 0.6))
        S.quad(rose, T, (-8.9, top - 0.24, 1.05), (8.9, top - 0.24, 1.05), (8.3, top - 0.02, 0.0), (-8.3, top - 0.02, 0.0), 'x', (0, -1, 0.1))
        S.quad(white, T, (-8.9, top - 0.24, 1.06), (8.9, top - 0.24, 1.06), (8.9, top - 0.17, 1.06), (-8.9, top - 0.17, 1.06), 'x', (0, 0, 1))
        for i in range(26):
            x = -8.1 + 16.2 * i / 25
            P.poly(cream, T, [(x - 0.05, top - 0.75, 0.02), (x + 0.05, top - 0.75, 0.02), (x + 0.05, top - 0.2, 0.75), (x - 0.05, top - 0.2, 0.75)], (0, -0.4, 1))
        S.quad(rose, T, (-8.2, top + 0.4, 0.0), (8.2, top + 0.4, 0.0), (8.2, top + 0.85, 0.0), (-8.2, top + 0.85, 0.0), 'x', (0, 0, 1))
        merlons(T, -8.2, 8.2, top + 0.85, cream, rose)
        for s in (-1, 1):
            chhatri(T.at(s * 6.9, top + 0.8, -1.4), 0.78, rose, white)
            chhatri(T.at(s * 3.6, top + 0.8, -1.4), 0.55, rose, white)

    # ---------------------------------------------------------------- the lamp niches in the near corners

    def lamp_wall(k):
        """Chini-khana: rows of little arched niches, each with a flame, a flask or a jar in it."""
        V = side(k)
        upper(V, C, 2)
        cols, rows = 3, 4
        y0, y1 = 1.2, TOP
        cw, rh = 2 * (C - 0.35) / cols, (y1 - y0 - 0.25) / rows
        outs = []
        for j in range(rows):
            for i in range(cols):
                x = -C + 0.35 + cw * (i + 0.5)
                y = y0 + 0.2 + rh * j
                outs.append((i, j, x, y, hole(x, y + 0.12, cw * 0.66, y + rh * 0.50, rh * 0.36, 3, 0.085)))
        c = S.face(MARBLE, V, [(-C, y0), (C, y0), (C, y1), (-C, y1)], holes=[ring(o, 0.035) for *_, o in outs])
        for i, j, x, y, o in outs:
            niche(R, V, o, 0.0, 0.62, MARBLE, M('sheesh', '#ffffff') if (i + j) % 2 == 0 else IVORY, 0.035)
            lines(V, c, x - cw / 2 + 0.06, x + cw / 2 - 0.06, y + 0.02, y + rh - 0.03, 0.0, 0.026)
            b = y + 0.12
            if (i + j) % 2 == 0:
                diya(R, V, x, b, -0.28, 1.5, BRASS, 13.0, 1.25)
            else:
                glass(V, x, b, -0.3, rh * 0.5, JEWELS[(i + 2 * j + k) % len(JEWELS)])
        dado(V, -C, C, 0.0, FLOOR_Y, 1.2, 3, start=k)
        # a low table and cushions under the lamps
        T = V.at(0, 0, 1.15)
        chowki(T, 0.8)
        for q, m, e in ((-1.95, 'madder', SAFFRON), (1.95, 'indigo', SAFFRON)):
            K = V.at(q, FLOOR_Y, 0.95)
            slab(P, WINE if q < 0 else TEAL, K, -0.72, 0.72, 0.0, 0.3, -0.62, 0.62, 0.12)
            pillow(R, K.at(0, 0.3 + 0.42, -0.42, pitch=-0.25), 0.9, 0.86, M('art', rough=0.95), ART[m], 0.17)

    def glass(V, x, y, z, h, color):
        """A cup of coloured glass on a brass foot with a wick burning in it."""
        P.lathe(BRASS, V, [(0.0, 0.0), (0.17, 0.0), (0.15, 0.03), (0.05, 0.08), (0.04, 0.2), (0.09, 0.26), (0.0, 0.27)], x, y, z, 12, h)
        shine(P, V, [(a, b, 0.5 + 3.4 * math.exp(-((b - 0.52) / 0.2) ** 2)) for a, b in ((0.08, 0.25), (0.2, 0.36), (0.26, 0.52), (0.25, 0.68), (0.2, 0.82), (0.24, 0.93))], x, y, z, 14, h, color, 0.16)
        P.ball(M('glow', '#ffe2a8', emit=6.0), V, x, y + h * 0.9, z, 0.05, 6, 5, 1.6)
        R.halo(V, (x, y + h * 0.55, z + 0.1), 1.2, color, 0.5)
        R.lamp(V, (x, y + h * 1.02, z + 0.02), blend_warm(color), 9.0, 0.08, True)

    def blend_warm(c):
        return '#%02x%02x%02x' % tuple(int(255 * (0.55 * a + 0.45 * b)) for a, b in zip(rgb(c), rgb('#ffbe72')))

    def samai(T, h=3.2, n=7):
        """A tall brass lamp: a turned stem, a wide pan at its foot, a crown of wicks and a bird on top."""
        P.lathe(BRASS, T, [(0.0, 0.0), (0.52, 0.0), (0.55, 0.05), (0.46, 0.12), (0.2, 0.2), (0.13, 0.32), (0.2, 0.42), (0.1, 0.52), (0.075, 0.8), (0.13, 0.9), (0.075, 1.0), (0.065, h * 0.55), (0.12, h * 0.55 + 0.1), (0.065, h * 0.55 + 0.2),
                           (0.06, h - 0.28), (0.12, h - 0.2), (0.08, h - 0.12), (0.2, h - 0.08), (0.44, h + 0.02), (0.47, h + 0.09), (0.42, h + 0.05), (0.06, h + 0.0), (0.05, h + 0.3), (0.09, h + 0.36), (0.0, h + 0.46)], 0, FLOOR_Y, 0, 20, hard=50)
        P.ball(BRASS, T, 0, FLOOR_Y + h + 0.56, 0, 0.1, 9, 6, 1.2)
        P.lathe(BRASS, T.at(0, FLOOR_Y + h + 0.66, 0.02, pitch=0.5), [(0.045, 0.0), (0.035, 0.12), (0.05, 0.17), (0.0, 0.24)], seg=8)
        for i in range(n):
            a = 2 * math.pi * i / n + 0.2
            x, z = 0.43 * math.cos(a), 0.43 * math.sin(a)
            P.ball(M('glow', FLAME, emit=7.0), T, x, FLOOR_Y + h + 0.17, z, 0.036, 6, 5, 2.3)
        R.halo(T, (0, FLOOR_Y + h + 0.2, 0.3), 2.2, '#ffb45a', 0.8)
        R.lamp(T, (0, FLOOR_Y + h + 0.42, 0.25), '#ffab54', 34, 0.3, True)

    def music(T):
        """A sitar on its stand and a pair of tablas before a cushion."""
        slab(P, WINE, T, -1.75, 1.75, FLOOR_Y, FLOOR_Y + 0.2, 0.25, 1.55, 0.07)
        bolster(R, T.at(0.55, FLOOR_Y + 0.46, 0.55), 1.9, 0.27, SAFFRON, None, WINE)
        L = T.at(-1.15, FLOOR_Y + 0.5, 0.75, pitch=-0.2, roll=0.16)
        rose, bone = M('walnut', '#c8775a', 0.5), M('plain', '#efe3c8', 0.4)
        P.ball(rose, L, 0, 0.22, -0.05, 0.46, 18, 12)
        P.lathe(M('walnut', '#ffdcae', 0.7), L.at(0, 0.24, 0.27, pitch=math.pi / 2), [(0.0, 0.06), (0.24, 0.05), (0.38, 0.0), (0.4, -0.05)][::-1], seg=20)
        P.block(rose, L, -0.085, 0.085, 0.5, 3.55, 0.14, 0.27, 0.03, 'y')
        P.block(bone, L, -0.092, 0.092, 0.5, 3.55, 0.262, 0.276, 0.004, 'y', 'z-')
        P.block(rose, L, -0.062, 0.062, 0.52, 3.53, 0.27, 0.284, 0.004, 'y', 'z-')
        for i in range(17):
            y = 0.72 + 2.45 * (i / 16) ** 0.86
            P.tube(BRASS, L, [(-0.1, y, 0.27), (-0.05, y, 0.318), (0.05, y, 0.318), (0.1, y, 0.27)], 0.011, 4)
        for i in range(5):
            P.tube(M('plain', '#e8dcc0', 0.3, 1.0), L, [(-0.045 + 0.0225 * i, 0.12, 0.345), (-0.045 + 0.0225 * i, 3.4, 0.325)], 0.004, 3)
        P.block(bone, L, -0.09, 0.09, 0.1, 0.16, 0.28, 0.35, 0.01, 'x')
        for i in range(6):
            s = 1 if i % 2 else -1
            P.tube(bone, L, [(s * 0.06, 3.0 + 0.09 * i, 0.2), (s * 0.24, 3.0 + 0.09 * i, 0.2)], 0.018, 6)
            P.ball(bone, L, s * 0.26, 3.0 + 0.09 * i, 0.2, 0.034, 8, 5)
        P.ball(rose, L, 0, 3.05, -0.1, 0.2, 12, 8)
        for x, r, hh, m in ((0.15, 0.33, 0.62, rose), (0.95, 0.4, 0.56, BRASS)):
            y = FLOOR_Y + 0.2
            P.tube(TEAL if m is rose else WINE, T.at(x, y + 0.06, 1.2), [(r * 0.9 * math.cos(a), 0, r * 0.9 * math.sin(a)) for a in (2 * math.pi * i / 14 for i in range(14))], 0.09, 7, closed=True)
            prof = [(r * 0.8, 0.05), (r * 1.12, hh * 0.35), (r * 1.1, hh * 0.6), (r, hh)] if m is rose else [(r * 0.45, 0.05), (r * 0.95, hh * 0.3), (r * 1.08, hh * 0.62), (r, hh)]
            P.lathe(m, T, prof, x, y, 1.2, 20)
            P.lathe(M('plain', '#e9dcc0', 0.8), T, [(r * 1.03, hh - 0.07), (r * 1.03, hh), (r * 0.98, hh + 0.015), (r * 0.42, hh + 0.015)], x, y, 1.2, 20)
            P.lathe(M('plain', '#17130f', 0.6), T, [(r * 0.42, hh + 0.018), (0.0, hh + 0.022)], x, y, 1.2, 16)
            for i in range(16):
                a = 2 * math.pi * i / 16
                P.tube(M('plain', '#e9dcc0', 0.8), T, [(x + r * 1.05 * math.cos(a), y + hh - 0.05, 1.2 + r * 1.05 * math.sin(a)), (x + r * 1.13 * math.cos(a), y + hh * 0.5, 1.2 + r * 1.13 * math.sin(a))], 0.011, 3)

    def chowki(T, r=0.95):
        """An eight-sided table inlaid like the walls, with a brass bowl of floating flowers."""
        h = 0.95
        S.lathe(MARBLE, T, [(r * 1.0, h - 0.12), (r * 1.06, h - 0.08), (r * 1.06, h - 0.03), (r * 1.02, h)], 0, FLOOR_Y, 0, 8)
        oct_ = [(r * 1.02 * math.cos(math.pi / 4 * i), r * 1.02 * math.sin(math.pi / 4 * i)) for i in range(8)]
        U = T.at(0, FLOOR_Y + h, 0, pitch=-math.pi / 2)
        c = S.face(MARBLE, U, oct_, 0.0)
        R.paint(U, c, ART['star'], -r * 0.8, r * 0.8, -r * 0.8, r * 0.8, 0.0, m=PAINT)
        for i in range(8):
            a = math.pi / 4 * (i + 0.5)
            E = T.at(r * 0.9 * math.cos(a), FLOOR_Y, r * 0.9 * math.sin(a), yaw=math.pi / 2 - a)
            w = r * 0.375
            S.face(TEAK, E, [(-w, 0), (w, 0), (w, h - 0.1), (-w, h - 0.1)], holes=[hole(0, 0.06, w * 1.35, h * 0.42, h * 0.32, 3, 0.05)])
        P.lathe(BRASS, T, [(0.0, 0.0), (0.16, 0.0), (0.13, 0.04), (0.3, 0.12), (0.42, 0.28), (0.45, 0.3), (0.42, 0.28), (0.0, 0.24)], 0, FLOOR_Y + h, 0, 20)
        for i in range(7):
            a, q = i * 2.4, 0.05 + 0.27 * math.sqrt(i / 7)
            P.ball(M('plain', MARIGOLD[i % 3] if i % 2 else '#e2566e', 0.85), T, q * math.cos(a), FLOOR_Y + h + 0.27, q * math.sin(a), 0.085, 8, 5, 0.6)
        diya(R, T, 0.02, FLOOR_Y + h + 0.24, 0.05, 0.9, BRASS, 5.0, 0.9)

    def chest(T, w):
        """A low chest with brass corners, a bowl of flowers and two flames on it."""
        h = 1.05
        y = FLOOR_Y + 0.14
        S.block(TEAK, T, -w, w, y, y + h, 0.0, 1.05, 0.035, 'x', 'z-')
        for i in range(3):
            a = -w + 0.16 + (2 * w - 0.32) * i / 3
            P.frame(DARK, T, a + 0.05, a + (2 * w - 0.32) / 3 - 0.05, y + 0.14, y + h - 0.14, [(0.0, 1.05), (0.0, 1.085), (0.05, 1.095), (0.1, 1.05)])
            m_ = a + (2 * w - 0.32) / 6
            P.lathe(BRASS, T.at(m_, y + h / 2, 1.05, pitch=math.pi / 2), [(0.17, 0.0), (0.17, 0.02), (0.1, 0.035), (0.05, 0.08), (0.0, 0.09)], seg=16)
        for sx in (-1, 1):
            for yy in (y + 0.02, y + h - 0.16):
                P.block(BRASS, T, sx * w - (0.16 if sx > 0 else 0.012), sx * w + (0.012 if sx > 0 else 0.16), yy, yy + 0.14, 0.9, 1.062, 0.008, 'x')
            P.lathe(BRASS, T, [(0.0, 0.0), (0.09, 0.0), (0.13, 0.07), (0.08, 0.15)], sx * (w - 0.2), FLOOR_Y, 0.88, 12)
        t = y + h
        P.lathe(BRASS, T, [(0.0, 0.0), (0.2, 0.0), (0.16, 0.05), (0.34, 0.16), (0.5, 0.36), (0.53, 0.38), (0.5, 0.36), (0.3, 0.18)], 0, t, 0.52, 22)
        blooms(R, T, 0, t + 0.3, 0.52, 0.42, 46, ('#d8465e', '#f0a0a8', '#fbe6da'), 0.105, '#3d6a34', 0.6)
        for s in (-1, 1):
            diya(R, T, s * 1.35, t, 0.55, 1.5, BRASS, 6.0, 1.1)

    # ---------------------------------------------------------------- the painted cloths in the far corners

    def cloth_wall(k):
        V = side(k)
        upper(V, C, 2)
        c = S.face(PINK, V, [(-C, 1.2), (C, 1.2), (C, TOP), (-C, TOP)])
        lines(V, c, -C + 0.2, C - 0.2, 1.42, TOP - 0.15, 0.0, 0.035)
        w, h = 1.72, 1.72 * 820 / 470
        y = 4.45
        P.tube(TEAK, V, [(-w - 0.3, y + h + 0.1, 0.12), (w + 0.3, y + h + 0.1, 0.12)], 0.055, 10, caps=True)
        for s in (-1, 1):
            P.ball(GILT, V, s * (w + 0.34), y + h + 0.1, 0.12, 0.1, 10, 6)
            P.tube(GILT, V, [(s * 1.1, y + h + 0.1, 0.12), (0, y + h + 0.52, 0.06)], 0.012, 4)
            tassel(P, SAFFRON, V, s * (w + 0.32), y + h - 0.05, 0.12, 1.3)
        u0, v0, u1, v1 = ART['pichwai']

        def fn(u, v):
            return ((u * 2 - 1) * w, y - h + 2 * h * v, 0.07 + 0.022 * math.sin(u * 17 + v * 2.0) * (1 - v) ** 0.6)
        n, m = 14, 8
        G = [[Vector(fn(i / n, j / m)) for i in range(n + 1)] for j in range(m + 1)]
        cc = S.chart()
        for j in range(m):
            for i in range(n):
                ix = ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))
                S.poly(M('art', rough=0.95), V, [G[b][a] for a, b in ix], (0, 0, 1), [(u0 + (u1 - u0) * a / n, v0 + (v1 - v0) * b / m) for a, b in ix], cc, [(a / n * 2 * w, b / m * 2 * h) for a, b in ix])
        P.tube(TEAK, V, [(-w - 0.06, y - h - 0.02, 0.1), (w + 0.06, y - h - 0.02, 0.1)], 0.045, 8, caps=True)
        R.area(V, (0, TOP + 0.6, 1.35), (0, y - 0.4, 0.0), '#ffdcae', 95, 2.6, 0.12)
        dado(V, -C, C, 0.0, FLOOR_Y, 1.2, 3, start=k)
        if k == 3:
            music(V.at(0.2, 0, 0.1))
        else:
            chowki(V.at(0, 0, 1.2), 0.85)
            for q in (-1, 1):
                samai(V.at(q * 2.45, 0, 0.95), 2.7 + 0.0 * q)

    # ---------------------------------------------------------------- behind you: the door under the peacock

    def door_wall():
        V = side(4)
        spandrels(V, (-BAY, 0.0, BAY), W)
        upper(V, W, 6)
        for s in (-1, 1):
            for a, b in ((HALF - 0.6, HALF + 0.6), (BAY + WIDE / 2, W)):
                a, b = sorted((s * a, s * b))
                c = S.face(MARBLE, V, [(a, FLOOR_Y), (b, FLOOR_Y), (b, SPRING), (a, SPRING)])
                m_ = (a + b) / 2
                for i in range(2):
                    R.paint(V, c, ART['vine'], m_ - 0.2, m_ + 0.2, FLOOR_Y + 0.8 + i * 2.05, FLOOR_Y + 0.8 + (i + 1) * 2.05, m=PAINT, turn=True)
                lines(V, c, a + 0.12, b - 0.12, FLOOR_Y + 0.66, SPRING - 0.2, 0.0)
                S.block(SHADE, V, a - 0.04, b + 0.04, FLOOR_Y, FLOOR_Y + 0.45, -0.05, 0.07, 0.03, 'x', 'z-y-')
                for x, n in ((a, -1), (b, 1)):
                    if abs(x) < W - 0.01:
                        S.quad(MARBLE, V, (x, FLOOR_Y, 0), (x, FLOOR_Y, -1.2), (x, SPRING, -1.2), (x, SPRING, 0), 'y', (n, 0, 0))
            # a blind arch either side: a vase of flowers on the pink, a chest, a hanging lamp
            x = s * BAY
            z = -1.2
            h = [(x + p, SPRING + q) for p, q in arch0]
            c = S.face(PINK, V, [(x - WIDE / 2, 1.2), *h, (x + WIDE / 2, 1.2)], z)
            R.paint(V, c, ART['guldasta'], x - 1.4, x + 1.4, 1.42, 1.42 + 2.8 * 820 / 470, z, m=PAINT)
            for q in (-1, 1):
                a, b = sorted((x + q * 1.62, x + q * 3.3))
                for j in range(2):
                    R.paint(V, c, ART['jaal'], a, b, 1.5 + j * 1.62, 1.5 + j * 1.62 + 1.68, z, m=PAINT)
            dado(V, x - WIDE / 2, x + WIDE / 2, z, FLOOR_Y, 1.2, 4, start=2 if s > 0 else 0)
            chest(V.at(x, 0, z + 0.05), 2.2)
            hundi(R, V, x, 5.15, -0.3, 0.38, SPRING + RISE - 5.15, glass='#ffb074', power=30)
        # the peacock fills the arch over the door
        z, lin_ = -1.2, SPRING - 0.55
        h = [(p, SPRING + q) for p, q in arch0]
        c = S.face(M('plaster', '#2f6f72', 0.9), V, [(-WIDE / 2, lin_), *h, (WIDE / 2, lin_)], z)
        k = WIDE / 1140 * 0.97
        ph = 560 * k
        R.paint(V, c, ART['peacock'], -600 * k, 600 * k, SPRING - 0.1, SPRING - 0.1 + ph, z + 0.01, m=PAINT)
        S.block(MARBLE, V, -WIDE / 2, WIDE / 2, lin_, lin_ + 0.5, z, z + 0.42, 0.04, 'x', 'x-x+z-')
        cc = S.face(MARBLE, V, [(-WIDE / 2, lin_ + 0.02), (WIDE / 2, lin_ + 0.02), (WIDE / 2, lin_ + 0.48), (-WIDE / 2, lin_ + 0.48)], z + 0.425)
        for i in range(2):
            R.paint(V, cc, ART['vine'], -WIDE / 2 + i * WIDE / 2, -WIDE / 2 + (i + 1) * WIDE / 2, lin_ + 0.07, lin_ + 0.43, z + 0.425, m=PAINT)
        # jambs, and two leaves of teak with gold flowers and brass studs
        dw = 2.35
        for s in (-1, 1):
            a, b = sorted((s * dw, s * WIDE / 2))
            c = S.face(MARBLE, V, [(a, FLOOR_Y), (b, FLOOR_Y), (b, lin_), (a, lin_)], z + 0.2)
            m_ = (a + b) / 2
            for name, y0, hh in (('iris' if s < 0 else 'lily', FLOOR_Y + 0.55, 1.05), ('tulip' if s < 0 else 'poppy', FLOOR_Y + 1.95, 1.05), ('star', FLOOR_Y + 3.3, 0.7)):
                q = hh * (0.375 if name != 'star' else 0.5)
                R.paint(V, c, ART[name], m_ - q, m_ + q, y0, y0 + hh, z + 0.2, m=PAINT)
            lines(V, c, a + 0.1, b - 0.1, FLOOR_Y + 0.4, lin_ - 0.12, z + 0.2)
            S.quad(MARBLE, V, (s * dw, FLOOR_Y, z + 0.2), (s * dw, FLOOR_Y, z - 0.1), (s * dw, lin_, z - 0.1), (s * dw, lin_, z + 0.2), 'y', (-s, 0, 0))
            a, b = sorted((s * 0.01, s * dw))
            zd = z - 0.02
            cols, rows = 2, 4
            iw, ih = (b - a - 0.12) / cols, (lin_ - FLOOR_Y - 0.1) / rows
            cells = [(a + 0.06 + i * iw + 0.09, a + 0.06 + (i + 1) * iw - 0.09, FLOOR_Y + 0.05 + j * ih + 0.09, FLOOR_Y + 0.05 + (j + 1) * ih - 0.09) for i in range(cols) for j in range(rows)]
            S.sheet(TEAK, V, a, b, FLOOR_Y, lin_, zd, cells, 'y')
            for (x0, x1, y0, y1) in cells:
                S.frame(DARK, V, x0, x1, y0, y1, [(0.0, zd), (0.0, zd + 0.045), (0.05, zd + 0.06), (0.1, zd - 0.03)])
                c = S.face(TEAK, V, [(x0 + 0.09, y0 + 0.09), (x1 - 0.09, y0 + 0.09), (x1 - 0.09, y1 - 0.09), (x0 + 0.09, y1 - 0.09)], zd - 0.03)
                q = min(x1 - x0, y1 - y0) / 2 - 0.12
                mx, my = (x0 + x1) / 2, (y0 + y1) / 2
                R.paint(V, c, ART['door'], mx - q, mx + q, my - q, my + q, zd - 0.03, m=PAINT)
            for i in range(cols + 1):
                for j in range(rows + 1):
                    P.lathe(BRASS, V.at(a + 0.06 + i * iw + (0.03 if i == 0 else -0.03 if i == cols else 0), min(lin_ - 0.06, FLOOR_Y + 0.05 + j * ih + (0.02 if j == 0 else 0)), zd, pitch=math.pi / 2), [(0.075, 0.0), (0.07, 0.03), (0.04, 0.065), (0.0, 0.08)], seg=10, hard=70)
            x = s * 0.24
            P.lathe(BRASS, V.at(x, 1.0, zd, pitch=math.pi / 2), [(0.17, 0.0), (0.17, 0.02), (0.09, 0.05), (0.06, 0.12), (0.0, 0.14)], seg=16)
            P.tube(BRASS, V, [(x + 0.17 * math.sin(t), 0.86 + 0.17 * math.cos(t), zd + 0.09) for t in (2 * math.pi * i / 16 for i in range(16))], 0.024, 6, closed=True)
            T = V.at(s * 3.35, 0, 0.62)
            urn(T, 1.15)
        # marigolds strung across the door
        for a, b, sag in ((-2.9, 0.0, 0.55), (0.0, 2.9, 0.55)):
            garland(R, V, (a, lin_ - 0.02, z + 0.5), (b, lin_ - 0.02, z + 0.5), sag, MARIGOLD, 0.075, 0.12)
        for x in (-2.9, 0.0, 2.9):
            garland(R, V, (x, lin_ - 0.02, z + 0.5), (x, lin_ - (1.5 if x else 0.95), z + 0.5), 0.0, MARIGOLD, 0.075, 0.12)
        R.area(V, (0, SPRING + 0.2, 0.55), (0, SPRING + 1.9, z), '#ffd9a4', 48, 5.6, 0.12)
        hundi(R, V, 0.0, 5.85, -0.2, 0.3, 1.0, glass='#ffcf96', power=26)

    # ---------------------------------------------------------------- the vault of mirrors

    def vault():
        """Eight curved panels of mirror work between gilt ribs, up to a flat crown with a lotus of marble petals."""
        outer, inner = [], []
        inset = 0.40
        rot = lambda v, k: (v[0] * math.cos(k) - v[1] * math.sin(k), v[0] * math.sin(k) + v[1] * math.cos(k))
        a, b = A - inset, B - inset
        # the corner where a long side (z = -a) meets a cut corner (the diagonal at distance b)
        x = b * math.sqrt(2) - a
        base = [(-x, -a), (x, -a), (a, -x), (a, x), (x, a), (-x, a), (-a, x), (-a, -x)]
        r = 10.6
        t = r * T8
        up = [(-t, -r), (t, -r), (r, -t), (r, t), (t, r), (-t, r), (-r, t), (-r, -t)]
        n = 9
        ring_ = lambda q: [tuple(o * (1 - math.sin(q * math.pi / 2) ** 1.0 * 0 - (1 - math.cos(q * math.pi / 2))) + i * (1 - math.cos(q * math.pi / 2)) for o, i in zip(p, w)) for p, w in zip(base, up)]
        h = lambda q: SHELF + (CROWN - SHELF) * math.sin(q * math.pi / 2)
        F = X()
        for e in range(8):
            p0, p1 = base[e], base[(e + 1) % 8]
            long_ = math.dist(p0, p1)
            c, j = S.chart(0.8), S.jit()
            arc = 0.0
            for i in range(n):
                q0, q1 = i / n, (i + 1) / n
                R0, R1 = ring_(q0), ring_(q1)
                A0, A1, B0, B1 = R0[e], R0[(e + 1) % 8], R1[e], R1[(e + 1) % 8]
                mid0, mid1 = ((A0[0] + A1[0]) / 2, (A0[1] + A1[1]) / 2), ((B0[0] + B1[0]) / 2, (B0[1] + B1[1]) / 2)
                d = math.hypot(mid1[0] - mid0[0], mid1[1] - mid0[1], h(q1) - h(q0))
                m0 = math.hypot(*mid0)

                def nn(q):
                    g = Vector((-mid0[0] / m0, 0, -mid0[1] / m0))
                    s, u = math.sin(q * math.pi / 2), math.cos(q * math.pi / 2)
                    return tuple(g * u * 0.9 + Vector((0, -s - 0.15, 0)))
                w0, w1 = math.dist(A0, A1), math.dist(B0, B1)
                uv = [(-w0 / 2, arc), (w0 / 2, arc), (w1 / 2, arc + d), (-w1 / 2, arc + d)]
                k = 0.86
                S.poly(MIRROR, F, [(A0[0], h(q0), A0[1]), (A1[0], h(q0), A1[1]), (B1[0], h(q1), B1[1]), (B0[0], h(q1), B0[1])], [nn(q0), nn(q0), nn(q1), nn(q1)],
                       [(u * k + 0.0, v * k) for u, v in uv], c, [(u + long_, v) for u, v in uv])
                arc += d
            # gilt ribs up the corners, and two more on each long side
            for s in ((0.0,) if e % 2 else (0.0, 1 / 3, 2 / 3)):
                pts = []
                for i in range(n * 1 + 1):
                    G = ring_(i / n)
                    a0, a1 = G[e], G[(e + 1) % 8]
                    pts.append((a0[0] + (a1[0] - a0[0]) * s, h(i / n), a0[1] + (a1[1] - a0[1]) * s))
                P.tube(GILT, F, pts, 0.13 if s == 0 else 0.085, 7)
        # the crown
        cc, j = S.chart(0.8), S.jit()
        for i in range(8):
            q = [(0, 0), up[i], up[(i + 1) % 8]]
            S.poly(MIRROR, F, [(p[0], CROWN, p[1]) for p in q], (0, -1, 0), [(p[0] * 0.86, p[1] * 0.86) for p in q], cc, [(p[0] + 20, p[1] + 20) for p in q])
        P.tube(GILT, F, [(p[0], CROWN - 0.03, p[1]) for p in up], 0.17, 8, closed=True)
        for r_, w, l, m, y in ((3.9, 24, 1.5, GILT, 0.05), (3.1, 24, 1.7, M('plaster', '#f7a99a', 0.8), 0.12), (2.1, 16, 1.6, IVORY, 0.2), (1.2, 16, 1.2, GILT, 0.3)):
            for i in range(w):
                a = 2 * math.pi * (i + (0.5 if m is IVORY else 0)) / w
                ca, sa = math.cos(a), math.sin(a)
                wd = math.pi * r_ / w * 1.02
                def at(u, v):
                    ww = wd * math.sin(math.pi * (0.2 + 0.8 * v)) ** 0.7 if v < 1 else 0.0
                    o = r_ - l * 0.5 + l * v
                    return (ca * o - sa * u * ww, CROWN - y - 0.16 * math.sin(math.pi * min(1.0, v + 0.1)) * (1 - 0.5 * u * u), sa * o + ca * u * ww)
                for v in range(3):
                    for u in (-1, 0):
                        P.poly(m, F, [at(u, v / 3), at(u + 1, v / 3), at(u + 1, (v + 1) / 3), at(u, (v + 1) / 3)], [(-sa * uu * 0.6, -1, ca * uu * 0.6) for uu in (u, u + 1, u + 1, u)])
        P.lathe(GILT, F, [(0.0, -0.75), (0.1, -0.7), (0.16, -0.55), (0.3, -0.48), (0.42, -0.38), (0.7, -0.33), (0.8, -0.2), (0.75, -0.1)], 0, CROWN, 0, 20)
        # hidden along the shelf: the glow that wakes the mirrors
        for k in range(8):
            V = side(k)
            half = (C if k % 2 else W) - 0.6
            R.area(V, (0, SHELF + 0.12, 0.35), (0, SHELF + 4.0, 3.2), '#ffc07a', 70 if k % 2 == 0 else 26, half * 2, 0.1)

    courtyard()
    alcove(2, divan)
    alcove(6, swing)
    for k in (1, 7):
        lamp_wall(k)
    for k in (3, 5):
        cloth_wall(k)
    door_wall()
    vault()
    R.lamp(X(), (0, 9.6, 0), '#ffe2bc', 950, 2.4)              # what the lamps over the table give the room
    # slim columns stand in the eight corners, where the walls meet
    for k in range(0, 8, 2):
        V = side(k)
        for s in (-1, 1):
            P.lathe(MARBLE, V, [(0.2, FLOOR_Y), (0.21, FLOOR_Y + 0.3), (0.16, FLOOR_Y + 0.38), (0.15, 1.0), (0.14, 6.6), (0.19, 6.75), (0.24, 7.1), (0.24, FRIEZE)], s * W, 0, 0.02, 12)
            for y in (FLOOR_Y + 0.42, 1.2, 6.62):
                P.lathe(GILT, V, [(0.15, 0.0), (0.2, 0.03), (0.2, 0.07), (0.15, 0.1)], s * W, y, 0.02, 12)
    return dict(room=R, sheets=dict(art='jaipur-art', view='jaipur-view'), floor=('#d8cdbd', '#6a2226', 7.5), pendant=('#ffd9a4', 1300), exposure=1.1, fire='#ff9a44')
