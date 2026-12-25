"""A Tokyo mahjong parlour on a wet night, two floors above the street (see lit_rooms.py). Rain runs down the wide steel
windows; beyond them hang the signs of the quarter, and the loop line goes by on its viaduct. Square green lamps burn low
over the other tables, where hands lie as they were left. On your left the chart of scoring hands over a green bench and a
wall of comics; on your right the counter with its coffee siphons; behind you the door of starred glass to the stairs.
"""
import math

from mathutils import Vector

import janso_art as art_
from lit_kit import FLOOR_Y, M, X
from lit_parts import blooms, pictures, rgb
from lit_rooms import BRASS, Room, cyma, round_, side

A = 18.4                                 # how far the four walls stand from the table
SILL, BAR, HEAD = 0.95, 5.75, 7.25       # the windows: their sill, the bar under the small upper lights, their head
SOFFIT, CEIL = 8.7, 9.75                 # the lowered edge of the ceiling, and its middle
ENDS = 13.9                              # from here to the corners the front wall is closed
PLACES = {**art_.layout()[2], **art_.layout(art_.SHINE)[2]}
SKY = art_.SKY
pic = pictures(PLACES)

WOOD = M('timber', '#8d5c38', 0.85)
TRIM = M('timber', '#5c3822', 0.8)       # rails and frames
DARK = M('timber', '#3c2416', 0.75)
CLAY = M('plaster', '#cdb482', 1.0)      # walls of clay and chopped straw
WHITE = M('plaster', '#efe6d2', 1.0)
STONE = M('pale', '#8f9a8a', 1.0)
STEEL = M('plain', '#33423c', 0.42, 0.3)
CHROME = M('plain', '#dfe3e2', 0.12, 1.0)
VINYL = M('plain', '#1c4a36', 0.36)
VELVET = M('cloth', '#8a2430', fine=2.6)
ENAMEL = M('plain', '#1d6a4a', 0.15)
MILK = M('plain', '#f6f1e2', 0.25)
CHINA = M('plain', '#f4f1e6', 0.12)
BLACK = M('plain', '#17191b', 0.4)
RED = M('plain', '#b3261e', 0.22)
GILT = M('plain', '#e2b552', 0.24, 1.0)  # an old kettle
PAPER = M('plain', '#ece2c8', 0.9)


def janso(seed=23):
    R = Room(seed)
    S, P, rnd = R.S, R.P, R.rnd
    F = X()

    def shine(B, V, name, *a, emit=1.0, **kw):
        """A picture that is lit from behind."""
        pic(B, V, name, *a, slot='view', emit=emit, **kw)

    # ---------------------------------------------------------------- the walls

    def boards(V, x0, x1, top=2.25, ends=(None, None)):
        """Upright boards with a groove between each two, a skirting below and a rail above."""
        S.bar(DARK, V, [(0.15, FLOOR_Y), (0.15, FLOOR_Y + 0.36), (0.11, FLOOR_Y + 0.42), (0.0, FLOOR_Y + 0.44)], x0, x1, 0.0, ends)
        n = max(1, round((x1 - x0) / 0.84))
        w = (x1 - x0) / n
        plan = [(x0, 0.03)]
        for i in range(n):
            a = x0 + i * w
            plan += [(a + 0.022, 0.06), (a + w - 0.022, 0.06), (a + w, 0.03)]
        S.post(WOOD, V, plan, FLOOR_Y + 0.42, top)
        S.bar(TRIM, V, [(0.0, top - 0.02), (0.14, top - 0.02)] + round_(0.12, top + 0.08, 0.05, -60, 90, 5) + [(0.08, top + 0.15), (0.0, top + 0.16)], x0, x1, 0.0, ends)

    def wall(V, x0, x1, holes=(), top=2.25):
        """A blind wall: boards as high as a man's shoulder, clay above them, a moulding under the ceiling."""
        spans, x = [], x0
        for a, b, *_ in sorted(holes):
            spans.append((x, a))
            x = b
        spans.append((x, x1))
        e = lambda a, b: (1.0 if a <= -A + 0.01 else None, 1.0 if b >= A - 0.01 else None)
        for a, b in spans:
            boards(V, a, b, top, e(a, b))
        S.sheet(CLAY, V, x0, x1, top + 0.14, SOFFIT, 0.0, [h[:4] for h in holes])
        S.bar(TRIM, V, [(0.0, SOFFIT - 0.34), (0.05, SOFFIT - 0.34)] + cyma(0.05, SOFFIT - 0.32, 0.13, 0.18, 6) + [(0.18, SOFFIT - 0.1), (0.22, SOFFIT - 0.08), (0.22, SOFFIT)], x0, x1, 0.0, e(x0, x1))

    def pier(V, x, w=0.42, deep=0.36, y0=FLOOR_Y, back=0.0):
        """A squared post cased in boards, with a line of brass up each edge."""
        S.block(WOOD, V, x - w, x + w, y0, SOFFIT, back, deep, 0.045, 'y', 'y-y+z-')
        S.block(DARK, V, x - w - 0.03, x + w + 0.03, y0, y0 + 0.44, back, deep + 0.03, 0.03, 'x', 'y-z-')
        for s in (-1, 1):
            P.block(BRASS, V, x + s * (w - 0.10) - 0.014, x + s * (w - 0.10) + 0.014, y0 + 0.5, SOFFIT - 0.4, deep - 0.01, deep + 0.012, 0.0, 'y', 'z-y-y+')

    def globe(V, x, y, z=0.0, power=30, r=0.26):
        """A lamp of milk glass on a brass arm."""
        P.lathe(BRASS, V.at(x, y, z, pitch=math.pi / 2), [(0.15, 0.0), (0.14, 0.04), (0.05, 0.08)], seg=12)
        P.tube(BRASS, V, [(x, y, z + 0.05), (x, y + 0.02, z + 0.36), (x, y - 0.10, z + 0.42)], 0.03, 6)
        P.lathe(BRASS, V, [(0.05, 0.10), (0.15, 0.06), (0.16, 0.0)][::-1], x, y - 0.18, z + 0.42, 12)
        n = 6
        for k in range(n):
            t0, t1 = math.pi * k / n, math.pi * (k + 1) / n
            P.lathe(M('glow', '#ffdfae', emit=1.35 + 0.6 * math.sin((t0 + t1) / 2)), V, [(max(0.0, r * math.sin(t)), -r * 1.15 * math.cos(t)) for t in (t0, t1)], x, y - 0.18 - r, z + 0.42, 14)
        R.lamp(V, (x, y - 0.18 - r, z + 0.46), '#ffd49a', power, r)
        R.halo(V, (x, y - 0.18 - r, z + 0.46), r * 5.4, '#ffd092')

    # ---------------------------------------------------------------- the front: windows, and the night behind them

    def pot(T, r, h, color, kind, tall):
        """A plant in a glazed pot: a snake plant, a rubber plant or a trailing one."""
        P.lathe(M('plain', color, 0.16), T, [(r * 0.72, 0.0), (r * 0.78, 0.02), (r * 0.96, h * 0.7), (r, h * 0.9), (r * 1.04, h), (r * 0.9, h), (r * 0.86, h * 0.86), (0.0, h * 0.84)], seg=14)
        for i in range(dict(snake=13, rubber=16, trail=34)[kind]):
            a = 2.39996 * i
            q = math.sqrt((i + 0.4) / dict(snake=13, rubber=16, trail=34)[kind])
            d = Vector((math.cos(a), 0, math.sin(a)))
            g = rnd.uniform(0.8, 1.2)
            if kind == 'snake':                          # stiff blades, pale at their edges
                L = tall * rnd.uniform(0.62, 1.0) * (1.1 - 0.4 * q)
                b, w = d * r * 0.55 * q, 0.075
                s = Vector((-d.z, 0, d.x))
                for m, k, o in ((M('leaf', '#c9c46a', 0.5), 1.0, 0.0), (M('leaf', tuple(v * g for v in rgb('#3f6b40')), 0.5), 0.62, 0.006)):
                    p0, p1, p2 = (b + d * (L * 0.16 * t * t) + Vector((0, h * 0.8 + L * t, 0)) + d * o for t in (0.0, 0.55, 1.0))
                    for f in (1, -1):
                        P.poly(m, T, [tuple(p0 - s * w * 0.7 * k), tuple(p0 + s * w * 0.7 * k), tuple(p1 + s * w * k), tuple(p1 - s * w * k)], tuple(d * f))
                        P.poly(m, T, [tuple(p1 - s * w * k), tuple(p1 + s * w * k), tuple(p2)], tuple(d * f))
            else:
                if kind == 'rubber':
                    y = h + tall * (0.12 + 0.85 * i / 16)
                    c, L, W, fall = '#2c5a34', 0.52, 0.15, 0.22
                    o = Vector((0, y, 0))
                else:
                    c, L, W, fall = '#5c9448', 0.24, 0.085, 0.5
                    y = h * 1.04 - (tall * q if d.z > -0.2 else 0.0) + (0.16 * (1 - q))
                    o = Vector((d.x * r * (0.5 + 0.75 * min(1, q * 1.3)), y, d.z * r * (0.5 + 0.75 * min(1, q * 1.3))))
                s = Vector((-d.z, 0, d.x))
                tip = o + d * L - Vector((0, L * fall, 0))
                mid = o + d * L * 0.5 + Vector((0, L * 0.10, 0))
                P.poly(M('leaf', tuple(v * g for v in rgb(c)), 0.35), T, [tuple(o), tuple(mid + s * W), tuple(tip), tuple(mid - s * W)], tuple(d * 0.45 + Vector((0, 1, 0))))
        if kind == 'rubber':
            P.tube(M('plain', '#5a4632', 0.9), T, [(0, h * 0.8, 0), (0.02, h + tall * 0.5, 0.01), (0, h + tall, 0)], 0.03, 5)

    def lucky_cat(T, k=1.0):
        """The cat that beckons guests in."""
        Q = T.at(scale=k)
        P.block(M('plain', '#a8261c', 0.6), Q, -0.34, 0.34, 0.0, 0.07, -0.28, 0.28, 0.02, 'x', 'y-')
        P.lathe(CHINA, Q, [(0.24, 0.07), (0.30, 0.14), (0.31, 0.30), (0.25, 0.50), (0.18, 0.62)], seg=14)
        P.ball(CHINA, Q, 0, 0.80, 0.02, 0.25, 14, 9, 0.88)
        for s in (-1, 1):
            P.lathe(CHINA, Q.at(s * 0.15, 0.96, 0.02, roll=-s * 0.35), [(0.085, 0.0), (0.05, 0.10), (0.0, 0.17)], seg=6)
            P.lathe(M('plain', '#e0584a', 0.5), Q.at(s * 0.15, 0.96, 0.055, roll=-s * 0.35), [(0.05, 0.0), (0.025, 0.07), (0.0, 0.12)], seg=5)
            P.ball(M('plain', '#15110e', 0.15), Q, s * 0.095, 0.83, 0.248, 0.030, 7, 5, 1.3)
            P.ball(CHINA, Q, s * 0.15, 0.11, 0.24, 0.085, 8, 5, 0.7)
            for j in (-1, 1):
                P.tube(M('plain', '#2a201a', 0.6), Q, [(s * 0.13, 0.755, 0.235), (s * 0.24, 0.755 + j * 0.022, 0.215)], 0.005, 3)
        P.ball(M('plain', '#d8483a', 0.5), Q, 0, 0.775, 0.268, 0.022, 6, 4)
        P.tube(M('plain', '#c22a20', 0.5), Q, [(0.205 * math.cos(a), 0.615, 0.03 + 0.205 * math.sin(a)) for a in (2 * math.pi * i / 14 for i in range(14))], 0.032, 6, closed=True)
        P.ball(GILT, Q, 0, 0.585, 0.245, 0.05, 8, 6)
        P.tube(CHINA, Q, [(0.24, 0.44, 0.04), (0.36, 0.62, 0.08), (0.355, 0.92, 0.10)], 0.075, 8, caps=True)       # the paw it raises
        P.ball(CHINA, Q, 0.352, 0.955, 0.115, 0.088, 8, 6)
        with_coin = Q.at(-0.12, 0.30, 0.30, pitch=math.pi / 2 - 0.2)
        P.lathe(GILT, with_coin, [(0.13, 0.0), (0.13, 0.025), (0.0, 0.03)], seg=12)
        P.tube(CHINA, Q, [(-0.24, 0.42, 0.06), (-0.30, 0.34, 0.20), (-0.17, 0.30, 0.31)], 0.06, 7, caps=True)

    def sleeper(T):
        """A real one, asleep on a cushion."""
        coat, ginger, black = (M('cloth', c) for c in ('#f3ece0', '#d08a48', '#3a332e'))
        P.block(M('cloth', '#3f5f86'), T, -0.72, 0.72, 0.0, 0.17, -0.46, 0.46, 0.08, 'x', 'y-')
        P.ball(coat, T, 0.0, 0.33, 0.0, 0.36, 14, 8, 0.66)                       # its back, curled round
        for i in range(9):
            a = 0.35 + i * 0.42
            m = (coat, ginger, coat, coat, black, black, coat, ginger, coat)[i]
            P.ball(m, T, 0.36 * math.cos(a), 0.295 - 0.004 * i, 0.27 * math.sin(a), 0.185, 10, 6, 0.86)
        P.ball(coat, T, 0.40, 0.33, 0.20, 0.155, 11, 7, 0.88)                    # its head on its paws
        P.ball(ginger, T, 0.36, 0.385, 0.17, 0.12, 9, 6, 0.8)
        P.ball(M('plain', '#e8a0a0', 0.6), T, 0.475, 0.315, 0.335, 0.017, 5, 4)
        for s, m in ((-1, ginger), (1, black)):
            P.lathe(m, T.at(0.385 + s * 0.085, 0.43, 0.185, roll=-s * 0.35), [(0.055, 0.0), (0.03, 0.06), (0.0, 0.10)], seg=5)
            P.tube(M('plain', '#5a4238', 0.8), T, [(0.40 + s * 0.045 - 0.035, 0.352, 0.342), (0.40 + s * 0.045, 0.342, 0.352), (0.40 + s * 0.045 + 0.035, 0.352, 0.342)], 0.006, 3)
        P.tube(ginger, T, [(-0.30, 0.24, 0.22), (-0.05, 0.22, 0.42), (0.26, 0.21, 0.42), (0.40, 0.20, 0.36)], 0.062, 7, caps=True)

    def front():
        V = side(0, A)
        a0, a1 = -ENDS + 0.42, ENDS - 0.42
        S.sheet(CLAY, V, a0 - 0.42, a1 + 0.42, HEAD, SOFFIT, -0.02)
        S.bar(TRIM, V, [(0.0, HEAD - 0.02), (0.36, HEAD - 0.02), (0.36, HEAD + 0.52), (0.30, HEAD + 0.58), (0.0, HEAD + 0.58)], a0 - 0.4, a1 + 0.4, 0.0)          # hides the blinds' rollers
        S.bar(TRIM, V, [(0.0, SOFFIT - 0.34), (0.05, SOFFIT - 0.34)] + cyma(0.05, SOFFIT - 0.32, 0.13, 0.18, 6) + [(0.18, SOFFIT - 0.1), (0.22, SOFFIT - 0.08), (0.22, SOFFIT)], -A, A, 0.0, (1.0, 1.0))
        boards(V, -ENDS + 0.4, ENDS - 0.4, 0.62)
        S.block(STONE, V, -ENDS + 0.38, ENDS - 0.38, 0.78, SILL, -0.42, 0.62, 0.04, 'x', 'y-z-x-x+')
        for x in (-9.3, 0.0, 9.3):                                              # warm air from under the sill
            w = 2.7
            S.block(DARK, V, x - w, x + w, FLOOR_Y + 0.62, 0.36, 0.05, 0.12, 0.02, 'x', 'z-')
            for j in range(9):
                y = FLOOR_Y + 0.78 + j * 0.165
                P.poly(BRASS, V, [(x - w + 0.14, y, 0.16), (x + w - 0.14, y, 0.16), (x + w - 0.14, y + 0.12, 0.125), (x - w + 0.14, y + 0.12, 0.125)], (0, 0.3, 1))
        for x in (-ENDS, -4.9, 4.9, ENDS):
            pier(V, x, 0.42, 0.40, back=-0.45)
        z0, z1 = -0.30, -0.14
        for a, b, n in ((-ENDS + 0.42, -5.32, 3), (-4.48, 4.48, 3), (5.32, ENDS - 0.42, 3)):
            w = (b - a) / n
            for y, t in ((SILL + 0.05, 0.07), (BAR, 0.075), (HEAD - 0.05, 0.07)):
                P.block(STEEL, V, a, b, y - t, y + t, z0, z1, 0.012, 'x', 'x-x+z-')
            for i in range(n + 1):
                x = a + i * w
                P.block(STEEL, V, max(a, x - 0.07), min(b, x + 0.07), SILL + 0.1, HEAD - 0.1, z0, z1, 0.012, 'y', 'y-y+z-')
                if i < n:                                                       # each light's own leaf, one before the other
                    q = 0.02 if i % 2 else -0.03
                    P.frame(STEEL, V, x + 0.07, x + w - 0.07, SILL + 0.12, BAR - 0.075, [(0.0, z1 - 0.09 + q), (0.0, z1 - 0.03 + q), (0.075, z1 - 0.03 + q), (0.075, z1 - 0.09 + q)])
                    P.block(BRASS, V, x + w - 0.17, x + w - 0.12, 2.6, 2.95, z1 - 0.03 + q, z1 + 0.03 + q, 0.01, 'y', 'z-')
            R.wet(V, (a, SILL + 0.1, z0 + 0.05), (b - a, 0, 0), (0, HEAD - SILL - 0.16, 0))
        slat = M('plain', '#efe4c6', 0.5)
        for a, b, foot in ((-ENDS + 0.5, -5.4, 6.1), (-4.4, 4.4, 6.75), (5.4, ENDS - 0.5, 5.35)):   # blinds, not all let down as far
            for i in range(round((HEAD - 0.1 - foot) / 0.115) + 1):
                y = foot + i * 0.115
                P.poly(slat, V, [(a, y, 0.13), (b, y, 0.13), (b, y + 0.055, 0.0), (a, y + 0.055, 0.0)], (0, 0.6, 1))
            P.block(slat, V, a, b, foot - 0.09, foot - 0.04, 0.03, 0.12, 0.01, 'x', '')
            for x in (a + 0.8, (a + b) / 2, b - 0.8):
                P.tube(slat, V, [(x, foot - 0.06, 0.13), (x, HEAD, 0.13)], 0.008, 3)
        # on the sill
        sill = V.at(0, SILL, 0.18)
        pot(sill.at(-12.5, 0, 0), 0.30, 0.46, '#2f5f8e', 'snake', 1.55)
        pot(sill.at(-11.5, 0, 0.04), 0.24, 0.34, '#e4dcc6', 'trail', 0.55)
        pot(sill.at(-6.1, 0, 0), 0.27, 0.40, '#a8442c', 'rubber', 1.3)
        lucky_cat(sill.at(-7.6, 0, 0.05), 1.15)
        sleeper(sill.at(2.7, 0, 0.0))
        pot(sill.at(-3.6, 0, 0.02), 0.26, 0.38, '#3f7a5c', 'trail', 0.5)
        pot(sill.at(6.3, 0, 0.0), 0.28, 0.42, '#d9c9a0', 'snake', 1.25)
        pot(sill.at(12.6, 0, 0.0), 0.30, 0.44, '#2f5f8e', 'rubber', 1.5)
        for i in range(5):                                                      # magazines
            P.block(M('plain', ('#b8301f', '#e8dcc0', '#2f5f8e', '#e2a83a', '#4f8a5c')[i], 0.5), sill.at(8.6, 0.05 * i, 0.02, yaw=rnd.uniform(-0.18, 0.18)), -0.42, 0.42, 0.0, 0.045, -0.30, 0.30, 0.0, 'x', 'y-')
        # the closed ends of the wall: a tank of goldfish under the day's results; a drinks machine by a poster
        wall(V, -A, -ENDS - 0.42)
        wall(V, ENDS + 0.42, A)
        x = -(A + ENDS + 0.42) / 2 + 0.12
        R.picture(V, x - 1.72, x + 1.72, 3.55, 5.99, PLACES['score'], 0.15, 0.0, 0.0, True, TRIM, 60)
        P.block(TRIM, V, x - 1.7, x + 1.7, 3.30, 3.38, 0.05, 0.30, 0.02, 'x', 'z-')
        for i, c in enumerate(('#f6f1e2', '#f0a698', '#f3d98a')):
            P.block(M('plain', c, 0.9), V, x - 1.2 + i * 0.42, x - 0.94 + i * 0.42, 3.38, 3.43, 0.16, 0.21, 0.01, 'x', 'y-')
        tank(V.at(x, 0, 0.12))
        vending(V.at(16.35, 0, 0.12))
        R.picture(V, 15.2, 17.5, 3.62, 6.93, PLACES['soda'], 0.10, 0.0, 0.0, False, TRIM)

    def tank(T, w=3.1, h=1.55, d=1.05):
        """Goldfish: a glass tank on a walnut stand, lit from above."""
        y = 0.62
        S.block(WOOD, T, -w / 2 - 0.12, w / 2 + 0.12, FLOOR_Y + 0.12, y - 0.10, 0.02, d + 0.24, 0.03, 'x', 'z-y+')
        S.block(DARK, T, -w / 2, w / 2, FLOOR_Y, FLOOR_Y + 0.12, 0.05, d + 0.14, 0.0, 'x', 'z-y+y-')
        S.block(TRIM, T, -w / 2 - 0.18, w / 2 + 0.18, y - 0.10, y, 0.0, d + 0.30, 0.03, 'x', 'z-')
        for i in range(3):
            a = -w / 2 + i * (w + 0.06) / 3
            S.frame(TRIM, T, a + 0.04, a + w / 3 - 0.02, FLOOR_Y + 0.28, y - 0.24, [(0.0, d + 0.24), (0.0, d + 0.27), (0.05, d + 0.28), (0.10, d + 0.245)])
            P.lathe(BRASS, T.at(a + w / 3 - 0.16, -0.5, d + 0.27, pitch=math.pi / 2), [(0.03, 0.0), (0.05, 0.05), (0.0, 0.07)], seg=8)
        G = T.at(0, y, 0.15)
        steps = ((0.10, '#0f5a62', 0.55), (0.5, '#1f8f8e', 0.85), (0.86, '#5fd0c2', 1.15), (1.0, '#c8fff0', 1.5))
        for (v0, c0, k0), (v1, c1, k1) in zip(steps, steps[1:]):               # the water, brighter toward the lamp
            for q, n in ((((-w / 2, 0.02), (w / 2, 0.02)), (0, 0, 1)), (((-w / 2, d - 0.03), (-w / 2, 0.02)), (1, 0, 0)), (((w / 2, 0.02), (w / 2, d - 0.03)), (-1, 0, 0))):
                (xa, za), (xb, zb) = q
                i0 = len(P.tint)
                P.poly(M('glow', c0, emit=k0), G, [(xa, h * v0, za), (xb, h * v0, zb), (xb, h * v1, zb), (xa, h * v1, za)], n)
                for i in range(i0, len(P.tint)):
                    if P.pos[i][1] > G((0, h * (v0 + v1) / 2, 0)).y:
                        P.tint[i], P.fin[i] = rgb(c1), (1.0, 0.0, k1)
        P.poly(M('glow', '#b8a878', emit=0.55), G, [(-w / 2, 0.14, d - 0.03), (w / 2, 0.14, d - 0.03), (w / 2, 0.20, 0.02), (-w / 2, 0.20, 0.02)], (0, 1, 0.1))   # gravel
        P.poly(M('glow', '#8a7a52', emit=0.45), G, [(-w / 2, 0.0, d - 0.02), (w / 2, 0.0, d - 0.02), (w / 2, 0.15, d - 0.02), (-w / 2, 0.15, d - 0.02)], (0, 0, 1))
        for i in range(24):                                                     # weed
            x, z = -w / 2 + 0.16 + (w - 0.32) * ((i * 0.37) % 1.0), 0.12 + 0.34 * ((i * 0.61) % 1.0)
            if abs(x) < 0.55:
                x += 0.8 * (1 if x > 0 else -1)
            L = rnd.uniform(0.5, 1.15)
            c = rnd.choice(('#2f9a58', '#5cc06a', '#1f7a4c'))
            b = rnd.uniform(-0.16, 0.16)
            pts = [(x + b * math.sin(3 * t), 0.17 + L * t, z) for t in (0, 0.35, 0.7, 1.0)]
            for (xa, ya, _), (xb, yb, _), q0, q1 in zip(pts, pts[1:], (0.05, 0.055, 0.04), (0.055, 0.04, 0.004)):
                P.poly(M('glow', c, emit=0.7), G, [(xa - q0, ya, z), (xa + q0, ya, z), (xb + q1, yb, z), (xb - q1, yb, z)], (0, 0, 1))
        for x, k in ((-0.2, 0.26), (0.25, 0.19), (0.02, 0.15)):                 # stones
            P.ball(M('glow', '#6a7468', emit=0.5), G, x, 0.18, 0.26, k, 9, 5, 0.7)
        for i, (x, y_, r, beat, c, k) in enumerate(((-0.86, 0.62, 0.36, 15.0, '#ff7a2a', 1.0), (0.82, 0.92, 0.38, -18.0, '#ff5a2a', 1.12), (-0.05, 1.12, 0.36, 21.0, '#fff0dc', 0.92), (0.72, 0.48, 0.34, 13.0, '#ff9a3a', 0.84), (-0.95, 1.18, 0.34, -16.5, '#e8402a', 0.86))):
            z = d * 0.48
            at = G((x, y_, z))
            with R.moving(kind='spin', at=tuple(round(v, 3) for v in at), axis=(0, 1, 0), beat=beat):
                s = 1 if beat > 0 else -1
                a = i * 1.3
                U = G.at(x + r * math.cos(a), y_, z + r * math.sin(a), yaw=-a - s * math.pi / 2, scale=k)      # it swims along +x of its own
                body = M('glow', c, emit=1.0)
                P.ball(body, U.at(pitch=0.0), 0, 0, 0, 0.095, 9, 6, 0.95)
                P.ball(body, U, 0.075, 0.005, 0, 0.07, 8, 5, 0.9)
                P.ball(body, U, -0.08, 0.0, 0, 0.055, 7, 5, 0.9)
                for f in (1, -1):
                    P.poly(M('glow', c, emit=0.8), U, [(-0.10, 0.0, 0.004 * f), (-0.27, 0.11, 0.004 * f), (-0.22, 0.0, 0.004 * f), (-0.27, -0.10, 0.004 * f)], (0, 0, f))
                    P.poly(M('glow', c, emit=0.85), U, [(0.05, 0.08, 0.003 * f), (-0.02, 0.17, 0.003 * f), (-0.08, 0.06, 0.003 * f)], (0, 0, f))
                    P.ball(M('glow', '#140c08', emit=1.0), U, 0.115, 0.025, 0.045 * f, 0.014, 5, 4)
        for i in range(9):                                                      # air, in a string of beads
            P.ball(M('glow', '#e8fffa', emit=1.1), G, 1.28 + 0.03 * math.sin(i * 2.1), 0.24 + i * 0.135, 0.22, 0.016 + 0.002 * i, 5, 3)
        for x in (-w / 2, w / 2):
            P.block(CHROME, G, x - 0.03, x + 0.03, 0.0, h + 0.05, d - 0.03, d + 0.03, 0.0, 'y', 'y-')
        for yy in (0.0, h + 0.02):
            P.block(CHROME, G, -w / 2 - 0.03, w / 2 + 0.03, yy, yy + 0.05, d - 0.03, d + 0.03, 0.0, 'x', '')
        P.block(BLACK, G, -w / 2 - 0.03, w / 2 + 0.03, h + 0.07, h + 0.24, 0.0, d + 0.03, 0.02, 'x', '')
        R.area(G, (0, h * 0.55, d + 0.06), (0, h * 0.4, d + 4), '#8cf0e0', 42, w, h)
        R.halo(G, (0, h * 0.6, d), 3.6, '#2f8f86')

    def vending(T, w=2.36, h=4.4, d=1.55):
        """The drinks machine, humming to itself."""
        S.block(RED, T, -w / 2, w / 2, FLOOR_Y + 0.12, FLOOR_Y + h, 0.0, d, 0.05, 'y', 'z-y-')
        P.block(BLACK, T, -w / 2 + 0.06, w / 2 - 0.06, FLOOR_Y, FLOOR_Y + 0.12, 0.05, d - 0.06, 0.0, 'x', 'z-y+y-')
        shine(P, T, 'vend', -w / 2 + 0.07, w / 2 - 0.07, FLOOR_Y + 0.18, FLOOR_Y + h - 0.07, d + 0.012, emit=1.15)
        P.block(CHROME, T, -w / 2 + 0.10, w / 2 - 0.10, FLOOR_Y + 1.76, FLOOR_Y + 1.80, d + 0.01, d + 0.05, 0.0, 'x', 'z-')
        R.area(T, (0, FLOOR_Y + 3.1, d + 0.1), (0, FLOOR_Y + 1.6, d + 5), '#e6f2ff', 85, 2.0, 2.2)
        R.halo(T, (0, FLOOR_Y + 3.0, d + 0.1), 4.4, '#5f7f9a')
        T = T.at(1.72, 0, 0.62)                                                  # a bin for the tins
        P.lathe(M('plain', '#3f6f9a', 0.5), T, [(0.0, 0.0), (0.30, 0.0), (0.36, 1.35), (0.39, 1.38), (0.34, 1.38), (0.30, 0.9), (0.0, 0.85)], 0, FLOOR_Y, 0, 16)

    # ---------------------------------------------------------------- the other tables

    def seat(T):
        """A cafe's chair: walnut legs, seat and back in wine-red velvet."""
        y = FLOOR_Y + 0.92
        P.block(VELVET, T, -0.60, 0.60, y - 0.10, y + 0.12, -0.56, 0.58, 0.09, 'x', 'y-')
        P.block(TRIM, T, -0.56, 0.56, y - 0.24, y - 0.08, -0.50, 0.52, 0.02, 'x', 'y+')
        for sx in (-1, 1):
            P.block(TRIM, T, sx * 0.48 - 0.05, sx * 0.48 + 0.05, FLOOR_Y, y - 0.2, 0.40, 0.50, 0.012, 'y', 'y-y+')
            U = T.at(sx * 0.48, FLOOR_Y, -0.46, pitch=-0.10)
            P.block(TRIM, U, -0.05, 0.05, 0.0, 2.10, -0.05, 0.05, 0.012, 'y', 'y-')
        U = T.at(0, y, -0.50, pitch=-0.12)
        P.block(VELVET, U, -0.58, 0.58, 0.26, 1.22, -0.10, 0.13, 0.10, 'y', '')
        for s in (-1, 1):
            for j in (0, 1):
                P.ball(BRASS, U, s * 0.22, 0.55 + 0.38 * j, 0.125, 0.026, 6, 4)

    def other(x, z, k, yaw=0.0):
        """Another table under its own lamp, left in the middle of a hand."""
        T = F.at(x, 0, z, yaw=yaw)
        h, top = 1.72, -0.02
        for i in range(4):
            U = T.at(yaw=i * math.pi / 2)
            S.block(WOOD, U, -h - 0.26, h + 0.26, top - 0.34, top + 0.05, h, h + 0.26, 0.05, 'x', 'x-x+')
            P.block(TRIM, U, h - 0.02, h + 0.22, FLOOR_Y, top - 0.3, h - 0.02, h + 0.22, 0.03, 'y', 'y-y+')
        P.block(DARK, T, -h, h, top - 0.62, top - 0.05, -h, h, 0.0, 'x', 'y+')
        pic(S, T.at(0, top, 0, pitch=-math.pi / 2), 'mat', -h, h, -h, h, 0.0, 0.95)
        pic(P, T.at(0, top + 0.012, 0, pitch=-math.pi / 2), f'pond{k % 2}', -h, h, -h, h, 0.0, 0.5, slot='paint')
        t = 0.152
        for i in range(4):
            U = T.at(0, top, 0, yaw=i * math.pi / 2)
            # what is left of the wall, two high; the hand behind it, its faces to its owner
            a, b = ((-8.5, 8.5), (-8.5, 8.5), (-3.5, 8.5), (-8.5, 2.5))[(i + k) % 4]
            u0, u1 = (a + 8.5) / 17, (b + 8.5) / 17
            zz, dd, hh = 1.16, t * 1.36, 0.23
            Q = U.at(0, hh, zz + dd, pitch=-math.pi / 2)
            pic(P, Q, 'bricks', a * t, b * t, 0.0, dd, 0.0, 0.25, at=(u0, 0.52, u1, 1.0))
            pic(P, U, 'bricks', a * t, b * t, 0.0, hh, zz + dd, 0.3, at=(u0, 0.0, u1, 0.48))
            pic(P, U.at(yaw=math.pi), 'bricks', -b * t, -a * t, 0.0, hh, -zz, 0.3, at=(u0, 0.0, u1, 0.48))
            for q, e in ((a, -1), (b, 1)):
                P.poly(M('plain', '#e8dcc0', 0.3), U, [(q * t, 0, zz), (q * t, 0, zz + dd), (q * t, hh, zz + dd), (q * t, hh, zz)], (e, 0, 0))
            zz, w = 1.48, 6.5 * t
            pic(P, U, f'held{(i + k) % 2}', -w, w, 0.0, t * 1.36, zz + 0.115, 0.3)
            pic(P, U.at(yaw=math.pi), 'bricks', -w, w, 0.0, t * 1.36, -zz, 0.3, at=(0, 0.52, 13 / 17, 0.98))
            P.poly(M('plain', '#f2ead6', 0.25), U, [(-w, t * 1.36, zz + 0.115), (w, t * 1.36, zz + 0.115), (w, t * 1.36, zz), (-w, t * 1.36, zz)], (0, 1, 0))
            seat(T.at(yaw=i * math.pi / 2 + rnd.uniform(-0.1, 0.1)).at(rnd.uniform(-0.12, 0.12), 0, 2.98, yaw=math.pi + rnd.uniform(-0.16, 0.16)))
        for sx, sz, c in ((-1, 1, True), (1, -1, False)):                       # a cup at the corner
            cup(T, sx * (h - 0.28), top + 0.02, sz * (h - 0.28), c)
        square_lamp(T)

    def square_lamp(T, y=4.62, r=1.12, power=330):
        """Green enamel outside, white within, on two chains from the ceiling."""
        r1, h, q = 0.56, 0.62, 0.05
        for i in range(4):
            U = T.at(0, y, 0, yaw=i * math.pi / 2)
            P.poly(ENAMEL, U, [(-r, 0, r), (r, 0, r), (r1, h, r1), (-r1, h, r1)], (0, r - r1, h))
            P.poly(M('glow', '#fff3da', emit=1.25), U, [(-r + q, 0.02, r - q), (r - q, 0.02, r - q), (r1 - q, h - 0.05, r1 - q), (-r1 + q, h - 0.05, r1 - q)], (0, -(r - r1), -h))
            P.block(ENAMEL, U, -r - 0.02, r + 0.02, -0.07, 0.02, r - 0.03, r + 0.02, 0.01, 'x', 'x-x+')
        P.block(ENAMEL, T, -r1, r1, y + h - 0.01, y + h + 0.05, -r1, r1, 0.02, 'x', 'y-')
        P.poly(M('glow', '#ffffff', emit=2.4), T, [(-r1 * 0.95, y + 0.30, -r1 * 0.95), (r1 * 0.95, y + 0.30, -r1 * 0.95), (r1 * 0.95, y + 0.30, r1 * 0.95), (-r1 * 0.95, y + 0.30, r1 * 0.95)], (0, -1, 0))
        P.lathe(BRASS, T, [(0.13, 0.0), (0.13, 0.12), (0.05, 0.18)], 0, y + h + 0.05, 0, 10)
        for s in (-1, 1):
            P.tube(BRASS, T, [(s * 0.40, y + h, 0), (s * 0.40, CEIL, 0)], 0.018, 4)
        P.tube(BLACK, T, [(0, y + h + 0.2, 0), (0.10, y + h + 1.4, 0), (0, CEIL, 0)], 0.016, 4)
        P.tube(BRASS, T, [(r * 0.62, y + 0.1, r * 0.62), (r * 0.62, y - 0.42, r * 0.62)], 0.008, 3)
        P.ball(BRASS, T, r * 0.62, y - 0.46, r * 0.62, 0.035, 6, 4)
        R.area(T, (0, y - 0.09, 0), (0, y - 3, 0), '#fff0d2', power, 2 * r - 0.2, 2 * r - 0.2)
        R.halo(T, (0, y + 0.02, 0), 3.4, '#cdbb92')
        R.shaft(T, (-r * 0.9, y - 0.1, -r * 0.9), (2 * r * 0.9, 0, 0), (0, 0, 2 * r * 0.9), (0, -(y + 1.6), 0), 0.55, '#fff0d2')

    def cup(T, x, y, z, coffee=True, m=CHINA):
        P.lathe(m, T, [(0.0, 0.0), (0.09, 0.0), (0.17, 0.02), (0.185, 0.03), (0.09, 0.015)], x, y, z, 12)
        P.lathe(m, T, [(0.055, 0.02), (0.065, 0.03), (0.095, 0.10), (0.105, 0.17), (0.097, 0.17), (0.088, 0.10)], x, y, z, 10, hard=60)
        P.lathe(M('plain', '#2a1408' if coffee else '#7f8f3a', 0.06), T, [(0.0, 0.142), (0.092, 0.142)][::-1], x, y, z, 10)
        P.tube(m, T, [(x + 0.095, y + 0.13, z), (x + 0.15, y + 0.12, z), (x + 0.14, y + 0.06, z), (x + 0.085, y + 0.06, z)], 0.011, 4)

    # ---------------------------------------------------------------- the left wall: the chart, the bench, the comics

    def bench(V, x0, x1):
        """A long seat built in along the wall, its back padded in channels."""
        d, y = 1.95, FLOOR_Y + 0.86
        S.block(DARK, V, x0, x1, FLOOR_Y, FLOOR_Y + 0.30, 0.1, d - 0.24, 0.0, 'x', 'z-y+y-')
        S.block(WOOD, V, x0 - 0.05, x1 + 0.05, FLOOR_Y + 0.30, y - 0.02, 0.1, d - 0.06, 0.03, 'x', 'z-y+')
        n = max(1, round((x1 - x0) / 1.9))
        w = (x1 - x0) / n
        for i in range(n):
            S.block(VINYL, V, x0 + i * w + 0.012, x0 + (i + 1) * w - 0.012, y - 0.04, y + 0.24, 0.40, d, 0.10, 'x', 'z-')
        c = round((x1 - x0) / 0.34)

        def pad(u, v):
            q = u * c
            lift = abs(math.sin(math.pi * q)) ** 0.5
            t = v * 1.35
            fade = min(1.0, (1.35 - t) / 0.12) ** 0.5
            return x0 + u * (x1 - x0), y + 0.16 + t, 0.40 - 0.13 * t - 0.08 * (1 - lift) * fade - 0.10 * (1 - fade)
        S.grid(VINYL, V, pad, c * 4, 5, x1 - x0, 1.35, (0, 0, 1))
        S.block(TRIM, V, x0 - 0.05, x1 + 0.05, y + 1.44, y + 1.56, 0.06, 0.42, 0.03, 'x', 'z-')

    def shelves(V, x0, x1, y0, rows, tall=1.04, d=0.92, first=0):
        """Comics by the yard."""
        S.block(WOOD, V, x0 - 0.10, x0, y0, y0 + rows * tall + 0.1, 0.0, d, 0.02, 'y', 'z-y-')
        S.block(WOOD, V, x1, x1 + 0.10, y0, y0 + rows * tall + 0.1, 0.0, d, 0.02, 'y', 'z-y-')
        n = max(1, round((x1 - x0) / 4.6))
        w = (x1 - x0) / n
        for j in range(rows + 1):
            S.block(TRIM if j in (0, rows) else WOOD, V, x0 - (0.14 if j == rows else 0), x1 + (0.14 if j == rows else 0), y0 + j * tall - 0.03, y0 + j * tall + 0.06, 0.0, d + (0.05 if j == rows else 0), 0.015, 'x', 'z-' + ('' if j == rows else 'x-x+'))
            if j == rows:
                break
            for i in range(n):
                a, b = x0 + i * w, x0 + (i + 1) * w
                hh = min(tall - 0.16, (b - a - 0.1) * 96 / 560)
                k = (first + i + j * 2) % 2
                cut_ = ((i * 5 + j * 3) % 4) * 0.06
                q = V.at(0, y0 + j * tall + 0.06, 0)
                pic(P, q, f'manga{k}', a + 0.05, b - 0.05 - (b - a) * cut_, 0.0, hh, d - 0.14, 0.45, at=(0, 0, 1 - cut_, 1))
                P.poly(M('plain', '#d9cba8', 0.9), q, [(a + 0.05, hh, d - 0.14), (b - 0.05 - (b - a) * cut_, hh, d - 0.14), (b - 0.05 - (b - a) * cut_, hh, 0.15), (a + 0.05, hh, 0.15)], (0, 1, 0))
                if i:
                    P.block(WOOD, V, a - 0.03, a + 0.03, y0 + j * tall + 0.06, y0 + (j + 1) * tall - 0.03, 0.0, d - 0.04, 0.0, 'y', 'z-y-y+')

    def left():
        V = side(2, A)
        wall(V, -A, A)
        for x in (-4.9, 4.9):
            pier(V, x)
        R.picture(V, 7.5, 14.7, 2.98, 6.98, PLACES['yaku'], 0.17, 0.0, 0.0, True, TRIM, 70)
        bench(V, 6.0, 16.1)
        T = V.at(11.0, 0, 3.35)                                                 # a low table before it
        S.block(WOOD, T, -1.7, 1.7, -0.62, -0.50, -0.62, 0.62, 0.03, 'x', '')
        for sx in (-1, 1):
            for sz in (-1, 1):
                P.lathe(TRIM, T, [(0.04, 0.0), (0.08, 0.98)], sx * 1.5, FLOOR_Y, sz * 0.45, 7)
        pic(P, T.at(-0.62, -0.486, 0.02, yaw=0.22, pitch=-math.pi / 2), 'paper', -0.52, 0.52, -0.38, 0.38, 0.0, 0.9)
        cup(T, 0.55, -0.50, 0.22, False)
        P.lathe(M('plain', '#7a4a2a', 0.35), T, [(0.10, 0.0), (0.26, 0.10), (0.31, 0.19), (0.29, 0.19), (0.24, 0.10), (0.0, 0.05)], 1.05, -0.50, -0.12, 14)
        for i in range(7):                                                      # rice crackers
            a = i * 0.95
            P.lathe(M('plain', ('#c98a48', '#b8743a', '#4a5a34')[i % 3], 0.8), T.at(1.05 + 0.12 * math.cos(a), -0.36 + 0.012 * i, -0.12 + 0.12 * math.sin(a), pitch=0.3 * math.sin(a), roll=0.3 * math.cos(a)), [(0.10, 0.0), (0.10, 0.025), (0.0, 0.032)], seg=9)
        globe(V, 6.1, 5.2)
        globe(V, 16.15, 5.2)
        # between the piers: sparrows in the snow over a long chest of comics, with the television on it
        R.picture(V, -3.6, 3.6, 3.45, 6.575, PLACES['sparrows'], 0.22, 0.0, 0.0, True, DARK, 80)
        shelves(V, -4.2, 4.2, FLOOR_Y + 0.16, 2, 1.06, 1.35)
        S.block(DARK, V, -4.2, 4.2, FLOOR_Y, FLOOR_Y + 0.16, 0.05, 1.22, 0.0, 'x', 'z-y+y-')
        television(V.at(2.35, FLOOR_Y + 2.34, 0.72, yaw=0.12))
        telephone(V.at(-2.9, FLOOR_Y + 2.34, 0.75, yaw=-0.1))
        blossom(V.at(-0.55, FLOOR_Y + 2.34, 0.70))
        # and past the second one: shelves to the ceiling, the names of the great hands on slips of wood above
        shelves(V, -16.4, -6.4, FLOOR_Y + 0.16, 5, 1.02, 0.9, 1)
        S.block(DARK, V, -16.4, -6.4, FLOOR_Y, FLOOR_Y + 0.16, 0.05, 0.78, 0.0, 'x', 'z-y+y-')
        P.tube(BRASS, V, [(-16.2, 7.98, 0.10), (-6.6, 7.98, 0.10)], 0.03, 6)
        for i in range(12):
            x = -15.7 + i * 0.782
            pic(S, V, f'fuda{i}', x - 0.32, x + 0.32, 5.70, 7.83, 0.10, 0.75)
            P.block(WOOD, V, x - 0.32, x + 0.32, 5.70, 7.83, 0.03, 0.095, 0.0, 'y', 'z-z+')
            P.tube(M('plain', '#b3261e', 0.7), V, [(x - 0.03, 7.74, 0.115), (x, 7.98, 0.14), (x + 0.03, 7.74, 0.115)], 0.011, 4)
        T = V.at(-11.2, 0, 3.0, yaw=0.5)                                        # an armchair to read in, and its lamp
        armchair(T)
        floor_lamp(V.at(-14.2, 0, 2.6))

    def blossom(T):
        """A narrow blue vase with winter camellias."""
        P.lathe(M('plain', '#28508a', 0.10), T, [(0.13, 0.0), (0.15, 0.03), (0.22, 0.25), (0.20, 0.45), (0.09, 0.62), (0.075, 0.74), (0.11, 0.80), (0.06, 0.78)], seg=14, hard=60)
        for i in range(4):
            a = 1.7 * i + 0.3
            p = (0.34 * math.cos(a), 1.12 + 0.24 * (i % 2), 0.22 * math.sin(a))
            P.tube(M('plain', '#4a3a28', 0.9), T, [(0, 0.76, 0), (p[0] * 0.5, 1.0, p[2] * 0.4), p], 0.016, 4)
            blooms(R, T, *p, 0.075, 7, ('#d8344a', '#e8566a'), 0.06, '#2f6a3c', fine=(5, 3))

    def television(T):
        """A set of the day on its short legs, tomorrow's weather on it."""
        w, h, d = 1.95, 1.52, 1.1
        S.block(WOOD, T, -w / 2, w / 2, 0.16, 0.16 + h, -d / 2, d / 2, 0.06, 'x', '')
        for sx in (-1, 1):
            for sz in (-0.36, 0.40):
                P.lathe(BLACK, T, [(0.035, 0.0), (0.05, 0.17)], sx * (w / 2 - 0.18), 0.0, sz, 7)
        x0, x1, y0, y1, z = -w / 2 + 0.13, w / 2 - 0.50, 0.32, h + 0.02, d / 2
        P.frame(M('plain', '#c9c4b4', 0.3, 0.6), T, x0 - 0.06, x1 + 0.06, y0 - 0.06, y1 + 0.06, [(0.0, z), (0.0, z + 0.05), (0.05, z + 0.05), (0.08, z + 0.01)])
        n = 5

        def bulge(u, v):
            return z + 0.015 + 0.05 * (1 - (2 * u - 1) ** 2) * (1 - (2 * v - 1) ** 2)
        a0, b0, a1, b1 = PLACES['tv']
        for i in range(n):                                                       # the tube's face swells toward you
            for j in range(n):
                q = [(i / n, j / n), ((i + 1) / n, j / n), ((i + 1) / n, (j + 1) / n), (i / n, (j + 1) / n)]
                P.poly(M('view', emit=1.1), T, [(x0 + (x1 - x0) * u, y0 + (y1 - y0) * v, bulge(u, v)) for u, v in q], (0, 0, 1), [(a0 + (a1 - a0) * u, b0 + (b1 - b0) * v) for u, v in q])
        for y in (1.42, 1.12):
            P.lathe(CHROME, T.at(w / 2 - 0.24, y, z, pitch=math.pi / 2), [(0.11, 0.0), (0.10, 0.05), (0.05, 0.06), (0.045, 0.11), (0.0, 0.115)], seg=12)
        for i in range(6):
            P.block(BLACK, T, w / 2 - 0.38, w / 2 - 0.10, 0.40 + i * 0.07, 0.43 + i * 0.07, z, z + 0.012, 0.0, 'x', 'z-')
        for s in (-1, 1):
            P.tube(CHROME, T, [(0.0, h + 0.16, -0.2), (s * 0.62, h + 1.02, -0.3)], 0.010, 4)
        R.area(T, ((x0 + x1) / 2, 0.95, z + 0.12), ((x0 + x1) / 2, 0.8, z + 4), '#8fc4ff', 16, 1.2, 1.0)
        R.halo(T, ((x0 + x1) / 2, 0.95, z + 0.1), 2.4, '#3f6f9a')

    def telephone(T):
        """The house's pink telephone, by a saucer of coins."""
        pink = M('plain', '#e88a94', 0.22)
        P.block(pink, T, -0.42, 0.42, 0.0, 0.34, -0.36, 0.40, 0.07, 'x', 'y-')
        U = T.at(0, 0.34, 0.02, pitch=0.42)
        P.block(pink, U, -0.34, 0.34, -0.10, 0.16, -0.24, 0.30, 0.06, 'x', 'y-')
        P.lathe(CHROME, U, [(0.23, 0.155), (0.23, 0.185), (0.20, 0.195)], 0, 0, 0.05, 18)
        P.lathe(M('plain', '#f4f1e6', 0.3), U, [(0.20, 0.19), (0.07, 0.195), (0.065, 0.21), (0.0, 0.212)], 0, 0, 0.05, 18)
        for i in range(10):
            a = 0.6 + i * 0.5
            P.lathe(BLACK, U, [(0.026, 0.199), (0.0, 0.2)], 0.135 * math.cos(a), 0, 0.05 + 0.135 * math.sin(a), 7)
        P.tube(BLACK, T, [(-0.42, 0.62, -0.18), (-0.30, 0.70, -0.20), (0.30, 0.70, -0.20), (0.42, 0.62, -0.18)], 0.055, 8, caps=True)
        for s in (-1, 1):
            P.lathe(BLACK, T, [(0.0, 0.0), (0.115, 0.02), (0.10, 0.12), (0.05, 0.16)], s * 0.42, 0.48, -0.17, 10)
        P.tube(BLACK, T, [(-0.42, 0.5, -0.2), (-0.62, 0.12, -0.1), (-0.60, 0.03, 0.1), (-0.42, 0.10, 0.25)], 0.018, 4)
        P.lathe(CHINA, T, [(0.0, 0.01), (0.15, 0.01), (0.18, 0.05), (0.16, 0.05), (0.0, 0.025)], 0.72, 0.0, 0.18, 12)
        for i in range(5):
            P.lathe(M('plain', '#b87a4a', 0.3, 1.0), T, [(0.045, 0.0), (0.045, 0.012), (0.0, 0.013)], 0.72 + 0.05 * math.cos(i * 1.3), 0.03 + 0.008 * i, 0.18 + 0.05 * math.sin(i * 1.3), 8)

    def armchair(T):
        """Low, broad, in the bench's green."""
        y = FLOOR_Y
        S.block(VINYL, T, -0.78, 0.78, y + 0.50, y + 0.92, -0.62, 0.86, 0.12, 'x', 'y-')
        U = T.at(0, y + 0.66, -0.66, pitch=-0.20)
        S.block(VINYL, U, -0.92, 0.92, 0.0, 1.62, -0.16, 0.20, 0.15, 'x', 'y-')
        for s in (-1, 1):
            P.block(TRIM, T, s * 0.96 - 0.09, s * 0.96 + 0.09, y + 1.24, y + 1.36, -0.72, 0.92, 0.05, 'z', '')
            for z in (-0.52, 0.72):
                P.block(TRIM, T, s * 0.96 - 0.05, s * 0.96 + 0.05, y, y + 1.26, z - 0.06, z + 0.06, 0.02, 'y', 'y-y+')
            P.block(TRIM, T, -0.96, 0.96, y + 0.40, y + 0.50, (0.72 if s > 0 else -0.52) - 0.04, (0.72 if s > 0 else -0.52) + 0.04, 0.0, 'x', 'x-x+')

    def floor_lamp(T):
        P.lathe(BRASS, T, [(0.0, 0.0), (0.42, 0.0), (0.42, 0.05), (0.10, 0.12), (0.04, 0.2), (0.035, 3.6)], 0, FLOOR_Y, 0, 14, tall=True)
        R.shade(T, 0, FLOOR_Y + 3.35, 0, 0.72, 0.46, 0.80, '#ffd6a0', 20, 1.3)
        R.lamp(T, (0, FLOOR_Y + 3.75, 0), '#ffd09a', 42, 0.3)
        R.halo(T, (0, FLOOR_Y + 3.75, 0), 3.0, '#ffc98a')

    # ---------------------------------------------------------------- the right wall: the counter and the kitchen

    def siphon(T, k, lit=True):
        """Coffee by vapour: two globes of glass over a small blue flame."""
        P.lathe(TRIM, T, [(0.26, 0.0), (0.27, 0.03), (0.25, 0.06), (0.0, 0.06)], seg=12)
        P.tube(CHROME, T, [(0.0, 0.05, -0.20), (0.0, 0.95, -0.20), (0.0, 1.0, -0.06)], 0.024, 6)
        glass = M('plain', '#bcc8c4', 0.04, 0.35)
        brew = M('plain', '#3a1a08', 0.06)
        P.lathe(brew if k % 2 else glass, T, [(0.0, 0.40), (0.11, 0.43), (0.165, 0.54), (0.16, 0.60)], 0, 0, 0, 14)
        P.lathe(glass, T, [(0.16, 0.60), (0.12, 0.70), (0.055, 0.76), (0.05, 0.84)], 0, 0, 0, 14)
        P.lathe(glass if k % 2 else brew, T, [(0.05, 0.86), (0.13, 0.92), (0.165, 1.02), (0.165, 1.14)], 0, 0, 0, 14)
        P.lathe(glass, T, [(0.165, 1.14), (0.168, 1.34), (0.150, 1.34), (0.150, 1.15), (0.0, 1.14)], 0, 0, 0, 14)
        P.lathe(BLACK, T, [(0.057, 0.70), (0.075, 0.74), (0.07, 0.86), (0.05, 0.88)], 0, 0, 0, 10)
        P.lathe(M('plain', '#8a9a98', 0.1, 0.5), T, [(0.10, 0.06), (0.115, 0.12), (0.09, 0.20), (0.03, 0.22), (0.02, 0.25)], 0, 0, 0, 10)
        if lit:
            P.ball(M('glow', '#7fb0ff', emit=3.0), T, 0, 0.31, 0, 0.032, 7, 5, 1.9)
            R.halo(T, (0, 0.33, 0.05), 0.75, '#5a8cff', 0.6)
            R.steam(T, (0, 1.3, 0), 1.0, 0.24, 0.55)

    def pendant(V, x, y, z):
        """Amber glass, small, on a cord."""
        P.tube(BLACK, V, [(x, y + 0.42, z), (x, SOFFIT, z)], 0.014, 4)
        P.lathe(BRASS, V, [(0.05, 0.50), (0.10, 0.44), (0.12, 0.36)][::-1], x, y, z, 10)
        prof = [(0.13, 0.36, 1.1), (0.24, 0.26, 1.7), (0.33, 0.10, 2.0), (0.36, -0.06, 1.5)]
        for (r0, y0, k0), (r1, y1, k1) in zip(prof, prof[1:]):
            P.lathe(M('glow', '#ffb14a', emit=(k0 + k1) / 2), V, [(r1, y1), (r0, y0)], x, y, z, 16)
        P.lathe(M('glow', '#ffe6b0', emit=2.6), V, [(0.0, 0.0), (0.34, -0.02)][::-1], x, y, z, 16)
        P.tube(BRASS, V.at(x, y - 0.06, z), [(0.36 * math.cos(a), 0, 0.36 * math.sin(a)) for a in (2 * math.pi * i / 16 for i in range(16))], 0.014, 4, closed=True)
        R.lamp(V, (x, y - 0.1, z), '#ffcb84', 62, 0.25)
        R.halo(V, (x, y + 0.02, z), 2.1, '#ffb65e')

    def stool(T):
        P.lathe(VINYL, T, [(0.40, 1.36), (0.45, 1.42), (0.45, 1.54), (0.38, 1.61), (0.0, 1.62)], 0, FLOOR_Y, 0, 16, hard=60)
        P.lathe(CHROME, T, [(0.0, 0.0), (0.40, 0.0), (0.41, 0.03), (0.30, 0.08), (0.06, 0.12), (0.055, 1.3), (0.36, 1.35), (0.45, 1.37), (0.45, 1.43)], 0, FLOOR_Y, 0, 16, tall=True)
        P.tube(CHROME, T, [(0.31 * math.cos(a), FLOOR_Y + 0.5, 0.31 * math.sin(a)) for a in (2 * math.pi * i / 14 for i in range(14))], 0.022, 5, closed=True)

    def right():
        V = side(6, A)
        dw, dh = 1.75, 3.9
        wall(V, -A, A, [(-dw, dw, FLOOR_Y, dh)])
        for x in (-4.9, 4.9):
            pier(V, x)
        # the counter: a long top of black stone over upright slats, a rail for the feet, four stools
        a, b = -15.6, -6.1
        S.block(DARK, V, a + 0.1, b - 0.1, FLOOR_Y, FLOOR_Y + 0.22, 2.30, 3.06, 0.0, 'x', 'z-y+y-')
        S.block(DARK, V, a, b, FLOOR_Y + 0.2, 0.36, 2.2, 3.14, 0.0, 'x', 'z-y+y-')
        n = 56
        for i in range(n):
            x = a + (b - a) * (i + 0.5) / n
            P.block(WOOD, V, x - 0.062, x + 0.062, FLOOR_Y + 0.24, 0.34, 3.14, 3.22, 0.018, 'y', 'z-y-y+')
        S.block(M('pale', '#2c3431', 0.6), V, a - 0.1, b + 0.12, 0.36, 0.50, 2.05, 3.46, 0.045, 'x', '')
        P.tube(BRASS, V, [(a + 0.2, FLOOR_Y + 0.42, 3.42), (b - 0.2, FLOOR_Y + 0.42, 3.42)], 0.045, 8)
        for i in range(4):
            stool(V.at(-14.2 + i * 2.3, 0, 4.15))
        # what is on it
        for i, x in enumerate((-14.9, -14.05, -13.2)):
            siphon(V.at(x, 0.50, 2.75), i, i != 2)
        cup(V, -12.45, 0.50, 2.95)
        cup(V, -10.4, 0.50, 3.05)
        melon(V.at(-9.55, 0.50, 2.95))
        for i in range(3):                                                      # cakes under glass
            P.lathe(M('plain', ('#f6ead0', '#f2c24a', '#5a2c18')[i], 0.6), V, [(0.17, 0.0), (0.17, 0.14), (0.0, 0.15)], -11.55 + 0.36 * (i - 1), 0.66, 2.8, 12)
            P.ball(M('plain', '#d8242e', 0.2), V, -11.55 + 0.36 * (i - 1), 0.85, 2.8, 0.04, 7, 5)
        P.lathe(CHINA, V, [(0.16, 0.0), (0.05, 0.06), (0.05, 0.13), (0.60, 0.15), (0.62, 0.17), (0.0, 0.165)], -11.55, 0.50, 2.8, 20)
        till(V.at(-7.4, 0.50, 2.75))
        for x in (-13.8, -10.85, -7.9):
            pendant(V, x, 4.35, 2.9)
        # behind it: shelves of glasses, tins and bottles, a mirror between them, the house's name above
        S.block(M('plain', '#a8b4ae', 0.05, 1.0), V, a, b, 1.0, 4.05, 0.05, 0.07, 0.0, 'x', 'z-')
        S.block(WOOD, V, a, b, FLOOR_Y + 0.1, 0.62, 0.0, 1.05, 0.03, 'x', 'z-y-')
        S.block(TRIM, V, a - 0.08, b + 0.08, 0.62, 0.74, 0.0, 1.12, 0.03, 'x', 'z-y-')
        for y in (1.86, 2.98, 4.05):
            S.block(TRIM, V, a, b, y - 0.08, y, 0.0, 0.62, 0.018, 'x', 'z-')
        for x in (a, (2 * a + b) / 3, (a + 2 * b) / 3, b):
            S.block(TRIM, V, x - 0.06, x + 0.06, 0.74, 4.05, 0.0, 0.64, 0.018, 'y', 'z-y-y+')
        P.block(M('glow', '#ffd9a0', emit=2.6), V, a + 0.1, b - 0.1, 3.90, 3.94, 0.52, 0.58, 0.0, 'x', 'x-x+')
        R.area(V, ((a + b) / 2, 3.86, 0.50), ((a + b) / 2, 1.5, 0.16), '#ffd9a0', 70, b - a, 0.08)
        crockery(V, a, b)
        S.block(DARK, V, a + 0.6, b - 0.6, 6.86, 8.02, 0.0, 0.10, 0.03, 'x', 'z-')
        m = (a + b) / 2
        R.picture(V, m - 2.75, m + 2.75, 6.87, 8.015, PLACES['board'], 0.12, 0.10, 0.0, False, DARK)
        for i in range(12):
            x = a + 0.62 + i * (b - a - 1.24) / 11
            pic(S, V, f'menu{i}', x - 0.29, x + 0.29, 4.42, 6.48, 0.03 + 0.012 * (i % 2), 0.9)
        # the kitchen's door with its short curtain, light behind it
        S.frame(TRIM, V, -dw - 0.26, dw + 0.26, FLOOR_Y - 0.3, dh + 0.26, [(0.0, 0.0), (0.0, 0.10), (0.05, 0.14), (0.20, 0.14), (0.26, 0.08), (0.26, -1.5)], sides='ltr')
        tile = M('glaze', '#dfe8dc')
        S.poly(tile, V, [(-dw - 1.2, FLOOR_Y, -2.6), (dw + 1.2, FLOOR_Y, -2.6), (dw + 1.2, dh + 0.4, -2.6), (-dw - 1.2, dh + 0.4, -2.6)], (0, 0, 1), [(0, 0), (7.6, 0), (7.6, 8), (0, 8)])
        for s in (-1, 1):
            P.quad(WHITE, V, (s * (dw + 1.2), FLOOR_Y, -2.6), (s * (dw + 1.2), FLOOR_Y, -1.4), (s * (dw + 1.2), dh + 0.4, -1.4), (s * (dw + 1.2), dh + 0.4, -2.6), None, (-s, 0, 0))
            P.quad(WHITE, V, (s * dw, FLOOR_Y, -1.45), (s * (dw + 1.2), FLOOR_Y, -1.45), (s * (dw + 1.2), dh + 0.4, -1.45), (s * dw, dh + 0.4, -1.45), None, (0, 0, -1))
        P.quad(WHITE, V, (-dw - 1.2, dh + 0.4, -2.6), (dw + 1.2, dh + 0.4, -2.6), (dw + 1.2, dh + 0.4, 0), (-dw - 1.2, dh + 0.4, 0), None, (0, -1, 0))
        P.block(CHROME, V, -dw - 1.1, dw + 1.1, 1.75, 1.82, -2.58, -2.1, 0.01, 'x', 'z-')
        for i, (r, h, c) in enumerate(((0.34, 0.42, GILT), (0.28, 0.34, CHROME), (0.36, 0.30, M('plain', '#b8452e', 0.2)), (0.30, 0.5, CHROME))):
            P.lathe(c, V, [(0.0, 0.0), (r, 0.0), (r, h), (r * 0.94, h + 0.04), (0.0, h + 0.07)], -1.35 + i * 0.92, 1.82, -2.34, 14)
        P.block(CHROME, V, -dw - 1.1, dw + 1.1, FLOOR_Y, -0.1, -2.58, -1.7, 0.03, 'x', 'z-')
        R.lamp(V, (0, dh - 0.4, -1.9), '#ffe2b4', 60, 0.3)
        P.tube(M('plain', '#c9994e', 0.6), V, [(-dw + 0.02, dh - 0.10, 0.02), (dw - 0.02, dh - 0.10, 0.02)], 0.045, 7)
        with R.moving(kind='swing', at=tuple(round(v, 3) for v in V((0, dh - 0.10, 0.02))), axis=(0, 0, 1), amp=0.05, beat=6.3):
            pic(P, V, 'noren', -dw + 0.06, dw - 0.06, dh - 0.06 - (2 * dw - 0.12) * 200 / 390, dh - 0.06, 0.04, 0.95, slot='paint', back=True)
        fridge(V.at(3.35, 0, 0.1))
        clock(V, -3.3, 5.6, 0.92)
        pic(S, V, 'calendar', -3.86, -2.74, 2.72, 4.36, 0.03, 0.9)
        # past the pier: coats on their hooks, umbrellas, two posters
        R.picture(V, 6.6, 9.1, 3.1, 6.7, PLACES['express'], 0.10, 0.0, 0.0, False, TRIM)
        globe(V, 10.3, 5.6)
        S.block(TRIM, V, 11.4, 17.4, 3.55, 3.85, 0.0, 0.12, 0.03, 'x', 'z-')
        for i in range(8):
            x = 11.9 + i * 0.72
            P.tube(BRASS, V, [(x, 3.70, 0.10), (x, 3.62, 0.28), (x, 3.74, 0.36)], 0.028, 5)
            P.ball(BRASS, V, x, 3.77, 0.37, 0.05, 7, 5)
        for x, c, l in ((12.62, '#b79a66', 3.3), (14.06, '#2c3a4c', 3.0), (15.5, '#6a2f2c', 2.7)):
            coat(V.at(x, 3.66, 0.34), c, l)
        T = V.at(16.7, 0, 0.75)
        P.lathe(M('plain', '#3a5a72', 0.2), T, [(0.0, 0.0), (0.34, 0.0), (0.36, 0.05), (0.38, 1.1), (0.42, 1.14), (0.36, 1.14), (0.34, 0.2), (0.0, 0.1)], 0, FLOOR_Y, 0, 16)
        for i, c in enumerate(('#1d2430', '#b3261e', '#d8dedc', '#2f5f4a')):
            t = 1.57 * i + 0.4
            q = lambda r, y: (r * math.cos(t), FLOOR_Y + y, r * math.sin(t))
            P.tube(M('plain', c, 0.35), T, [q(0.10, 0.25), q(0.22, 1.0), q(0.27, 1.75)], 0.075, 7)
            P.tube(BRASS if i % 2 else TRIM, T, [q(0.27, 1.75), q(0.31, 2.15), q(0.41, 2.24), q(0.46, 2.10)], 0.026, 5)
        S.block(DARK, V, 11.4, 15.9, -0.72, -0.60, 0.2, 1.3, 0.03, 'x', '')     # a bench to take one's shoes off
        for x in (11.7, 15.6):
            P.block(DARK, V, x - 0.08, x + 0.08, FLOOR_Y, -0.72, 0.3, 1.2, 0.01, 'y', 'y-y+')

    def coat(T, c, l):
        """A wet coat on its hook."""
        m = M('cloth', c)
        n = 10

        def fn(u, v):
            a = math.pi * u
            r = (0.16 + 0.30 * min(1.0, v * 3.2)) * (1 + 0.10 * math.sin(a * 7 + 1.2) * v)
            return 0.95 * r * math.cos(a) * (1.18 if v < 0.35 else 1.0), -0.04 - l * v, 0.16 + 0.42 * r * math.sin(a) - 0.12
        P.grid(m, T, fn, n * 2, 7, 1.4, l, (0, 0, 1))
        for s in (-1, 1):
            P.tube(m, T, [(s * 0.34, -0.30, 0.02), (s * 0.50, -0.95, 0.06), (s * 0.47, -1.72, 0.10)], 0.115, 7, caps=True)
        P.tube(m, T, [(0.14 * math.cos(a), -0.03, 0.10 * math.sin(a) + 0.03) for a in (2 * math.pi * i / 10 for i in range(10))], 0.06, 6, closed=True)
        for i in range(4):
            P.ball(M('plain', '#2a1c12', 0.3), T, 0.05, -0.62 - i * 0.42, 0.245, 0.03, 6, 4)

    def clock(V, x, y, r):
        S.lathe(TRIM, V.at(x, y, 0, pitch=math.pi / 2), [(r + 0.08, 0.0), (r + 0.10, 0.08), (r, 0.18), (r - 0.10, 0.18), (r - 0.13, 0.12)], seg=32)
        u0, v0, u1, v1 = PLACES['clock']
        ring = [(math.cos(2 * math.pi * i / 32), math.sin(2 * math.pi * i / 32)) for i in range(32)]
        q = r - 0.10
        P.poly(M('art', rough=0.25), V, [(x + q * a, y + q * b, 0.125) for a, b in ring], (0, 0, 1), [((u0 + u1) / 2 + (u1 - u0) * 0.497 * a, (v0 + v1) / 2 + (v1 - v0) * 0.497 * b) for a, b in ring])

    def fridge(T, w=1.9, h=4.0, d=1.25):
        """A cold case of soda with a glass door."""
        S.block(MILK, T, -w / 2, w / 2, FLOOR_Y, FLOOR_Y + h, 0.0, d, 0.07, 'y', 'z-y-')
        shine(P, T, 'fridge', -w / 2 + 0.17, w / 2 - 0.17, FLOOR_Y + 0.62, FLOOR_Y + h - 0.62, d + 0.01, emit=1.05)
        P.frame(CHROME, T, -w / 2 + 0.11, w / 2 - 0.11, FLOOR_Y + 0.56, FLOOR_Y + h - 0.56, [(0.0, d), (0.0, d + 0.05), (0.06, d + 0.05), (0.07, d + 0.01)])
        P.block(CHROME, T, w / 2 - 0.15, w / 2 - 0.10, FLOOR_Y + 1.7, FLOOR_Y + 2.5, d + 0.05, d + 0.12, 0.01, 'y')
        P.block(M('glow', '#e6483a', emit=0.95), T, -w / 2 + 0.16, w / 2 - 0.16, FLOOR_Y + h - 0.46, FLOOR_Y + h - 0.13, d, d + 0.03, 0.0, 'x', 'z-')
        R.area(T, (0, FLOOR_Y + 2.0, d + 0.1), (0, FLOOR_Y + 1.4, d + 4), '#e2f2ff', 34, 1.4, 2.6)

    def melon(T):
        """The green one with ice cream on it."""
        P.lathe(M('plain', '#dfe8e2', 0.05, 0.4), T, [(0.0, 0.0), (0.13, 0.0), (0.12, 0.03), (0.03, 0.06), (0.03, 0.12)], seg=12)
        P.lathe(M('glow', '#38c862', emit=0.85), T, [(0.05, 0.12), (0.10, 0.22), (0.13, 0.48)], seg=14)
        P.lathe(M('plain', '#e2f2e6', 0.05, 0.3), T, [(0.13, 0.48), (0.137, 0.56), (0.125, 0.56), (0.12, 0.49)], seg=14)
        P.ball(M('plain', '#fbf0d4', 0.7), T, 0.0, 0.55, 0.0, 0.112, 10, 7)
        P.ball(M('plain', '#d8202c', 0.12), T, 0.05, 0.68, 0.03, 0.038, 8, 6)
        for s, c in ((-1, '#e8413a'), (1, '#f7f2e6')):
            P.tube(M('plain', c, 0.4), T, [(0.05 * s, 0.45, -0.05), (0.13 * s, 0.86, -0.12)], 0.014, 5)

    def till(T):
        """An old cash register."""
        m = M('plain', '#8a6a3a', 0.35, 0.8)
        P.block(TRIM, T, -0.52, 0.52, 0.0, 0.26, -0.44, 0.48, 0.03, 'x', 'y-')
        P.block(m, T, -0.46, 0.46, 0.26, 0.62, -0.40, 0.18, 0.05, 'x', 'y-')
        P.block(m, T, -0.40, 0.40, 0.60, 1.06, -0.32, -0.04, 0.05, 'x', 'y-')
        P.block(M('glow', '#fff0c8', emit=0.75), T, -0.30, 0.30, 0.76, 0.96, -0.05, -0.03, 0.0, 'x', 'z-')
        U = T.at(0, 0.44, 0.20, pitch=0.5)
        for i in range(6):
            for j in range(4):
                P.lathe(CHINA if j else RED, U, [(0.034, 0.0), (0.034, 0.05), (0.0, 0.055)], -0.30 + i * 0.12, 0.0, -0.10 + j * 0.10, 7)
        P.tube(CHROME, T, [(0.50, 0.42, 0.0), (0.62, 0.50, 0.10), (0.62, 0.72, 0.18)], 0.02, 5)
        P.ball(M('plain', '#1a1412', 0.2), T, 0.62, 0.76, 0.19, 0.05, 7, 5)

    def crockery(V, a, b):
        """Cups, glasses, tins of coffee and bottles of soda on three shelves."""
        for y, kinds in ((0.74, 'tcg'), (1.86, 'cbc'), (2.98, 'gtb')):
            for k, kind in enumerate(kinds):
                x0, x1 = a + 0.2 + k * (b - a) / 3, a + (k + 1) * (b - a) / 3 - 0.2
                x = x0
                while x < x1 - 0.2:
                    if kind == 'c':
                        c = rnd.choice(('#f4f1e6', '#f4f1e6', '#2f5f8e', '#a8442c', '#e8c878'))
                        cup(V, x + 0.18, y, 0.34, False, M('plain', c, 0.14))
                        x += 0.44
                    elif kind == 'g':
                        P.lathe(M('plain', '#cfdcd8', 0.05, 0.45), V, [(0.09, 0.0), (0.095, 0.02), (0.115, 0.46), (0.10, 0.46), (0.08, 0.06)], x + 0.13, y, rnd.choice((0.30, 0.38)), 10)
                        x += 0.30
                    elif kind == 't':
                        c = rnd.choice(('#7a2a1c', '#2c4a3a', '#c9a04a', '#3a2a1e', '#d8cba8'))
                        r = rnd.uniform(0.17, 0.21)
                        P.lathe(M('plain', c, 0.3, 0.2), V, [(r, 0.0), (r, 0.60), (r * 0.94, 0.62), (r * 0.94, 0.70), (0.0, 0.70)], x + r, y, 0.33, 12)
                        P.lathe(PAPER, V, [(r + 0.004, 0.15), (r + 0.004, 0.45)], x + r, y, 0.33, 6, arc=(math.radians(20), math.radians(160)))
                        x += 2 * r + 0.06
                    else:                                                      # soda in its own bottles, green as the sea
                        c = rnd.choice(('#7fd0c0', '#5ab89a', '#9adcd0', '#c8782a', '#2f8a4a'))
                        P.lathe(M('plain', c, 0.06, 0.15), V, [(0.09, 0.0), (0.10, 0.03), (0.10, 0.40), (0.055, 0.56), (0.055, 0.62), (0.075, 0.70), (0.05, 0.80), (0.055, 0.86), (0.0, 0.87)], x + 0.12, y, 0.33, 9)
                        P.lathe(M('plain', rnd.choice(('#f2e8cc', '#2a62b8', '#c22a26')), 0.6), V, [(0.104, 0.14), (0.104, 0.32)], x + 0.12, y, 0.33, 6, arc=(math.radians(15), math.radians(165)))
                        x += 0.28

    # ---------------------------------------------------------------- behind you: the way in

    def behind():
        V = side(4, A)
        dw, dh = 2.5, 4.5
        wall(V, -A, A, [(-dw, dw, FLOOR_Y, dh)])
        for x in (-4.9, 4.9):
            pier(V, x)
        S.frame(TRIM, V, -dw - 0.30, dw + 0.30, FLOOR_Y - 0.3, dh + 0.30, [(0.0, 0.0), (0.0, 0.12), (0.06, 0.18), (0.24, 0.18), (0.30, 0.10), (0.30, -0.5)], sides='ltr')
        S.block(DARK, V, -dw, dw, FLOOR_Y, FLOOR_Y + 0.05, -0.5, 0.0, 0.0, 'x', 'y-x-x+z-')
        for s in (-1, 1):                                                       # two sliding leaves, one before the other
            z = -0.14 if s < 0 else -0.27
            a, b = (-dw, 0.06) if s < 0 else (-0.06, dw)
            for x0, x1, y0, y1 in ((a, a + 0.17, FLOOR_Y + 0.05, dh), (b - 0.17, b, FLOOR_Y + 0.05, dh), (a + 0.17, b - 0.17, FLOOR_Y + 0.05, FLOOR_Y + 0.34), (a + 0.17, b - 0.17, dh - 0.18, dh), (a + 0.17, b - 0.17, 0.02, 0.18)):
                P.block(TRIM, V, x0, x1, y0, y1, z - 0.09, z, 0.012, None, 'z-')
            S.quad(WOOD, V, (a + 0.17, FLOOR_Y + 0.34, z - 0.05), (b - 0.17, FLOOR_Y + 0.34, z - 0.05), (b - 0.17, 0.02, z - 0.05), (a + 0.17, 0.02, z - 0.05), 'y', (0, 0, 1))
            m = (a + b) / 2
            for x0, x1 in ((a + 0.17, m - 0.035), (m + 0.035, b - 0.17)):
                shine(P, V, 'panes', x0, x1, 0.18, dh - 0.18, z - 0.05, emit=0.95, at=(0, 0, 0.62, 1) if x0 < m - 0.5 else (0.38, 0, 1, 1))
            P.block(TRIM, V, m - 0.035, m + 0.035, 0.18, dh - 0.18, z - 0.075, z - 0.015, 0.0, 'y', 'z-y-y+')
            P.block(TRIM, V, a + 0.17, b - 0.17, 2.18, 2.25, z - 0.075, z - 0.015, 0.0, 'x', 'z-x-x+')
            P.lathe(BRASS, V.at(-0.22 if s < 0 else 0.28, 0.9, z, pitch=math.pi / 2), [(0.09, 0.0), (0.09, 0.012), (0.06, 0.012), (0.055, 0.0)], seg=14)
        R.area(V, (0, 2.3, 0.06), (0, 1.6, 6), '#ffd9a0', 70, 4.4, 3.8)
        # the parlour's own sign over the door, promises and prices beside it
        P.block(BLACK, V, -1.62, 1.62, 5.48, 6.74, 0.0, 0.30, 0.03, 'x', 'z-')
        shine(P, V, 'records', -1.56, 1.56, 5.52, 6.70, 0.305)
        R.lamp(V, (0, 6.1, 0.7), '#ff7ac0', 16, 0.4)
        R.halo(V, (0, 6.1, 0.4), 4.2, '#a03a78')
        R.picture(V, -9.0, -6.0, 3.0, 6.3, PLACES['promise'], 0.12, 0.0, 0.0, True, TRIM, 60)
        bench(V, -16.6, -6.0)
        globe(V, -11.6, 5.4)
        sideboard(V.at(11.0, 0, 0))
        for s in (-1, 1):
            globe(V, s * 3.65, 4.6)

    def sideboard(V):
        """A low chest by the door, cases of tiles on it, scrolls of light on the wall."""
        S.block(WOOD, V, -4.6, 4.6, FLOOR_Y + 0.30, 0.10, 0.08, 1.35, 0.03, 'x', 'z-')
        S.block(DARK, V, -4.5, 4.5, FLOOR_Y, FLOOR_Y + 0.30, 0.12, 1.22, 0.0, 'x', 'z-y+y-')
        S.block(TRIM, V, -4.72, 4.72, 0.10, 0.22, 0.02, 1.44, 0.03, 'x', 'z-y-')
        for i in range(5):
            a = -4.6 + i * 1.84
            S.frame(TRIM, V, a + 0.08, a + 1.76, FLOOR_Y + 0.42, -0.02, [(0.0, 1.35), (0.0, 1.385), (0.06, 1.395), (0.12, 1.355)])
            P.lathe(BRASS, V.at(a + (1.62 if i % 2 == 0 else 0.22), -0.62, 1.36, pitch=math.pi / 2), [(0.03, 0.0), (0.05, 0.05), (0.0, 0.07)], seg=8)
        for i, (x, c) in enumerate(((-3.6, '#5a2a1c'), (-3.45, '#24302a'), (2.9, '#4a2a18'))):     # tiles in their cases
            y = 0.22 + (0.40 if i == 1 else 0.0)
            P.block(M('plain', c, 0.45), V.at(x, y, 0.75, yaw=0.08 * (i - 1)), -0.70, 0.70, 0.0, 0.38, -0.42, 0.42, 0.05, 'x', 'y-')
            for s in (-1, 1):
                P.block(BRASS, V.at(x, y, 0.75, yaw=0.08 * (i - 1)), s * 0.42 - 0.05, s * 0.42 + 0.05, 0.15, 0.25, 0.42, 0.44, 0.0, 'x', 'z-')
        lucky_cat(V.at(0.9, 0.22, 0.75, yaw=-0.12), 1.35)
        pot(V.at(4.0, 0.22, 0.75), 0.30, 0.44, '#2f5f8e', 'rubber', 1.6)
        R.picture(V, -1.9, 3.5, 3.0, 6.0, PLACES['yaku'], 0.14, 0.0, 0.0, True, TRIM, 90)

    # ---------------------------------------------------------------- above, and the stove

    def ceiling():
        """Boards let down round the walls with light behind their edge, and a grid of timber in the middle."""
        C = F.at(0, 0, 0, pitch=math.pi / 2)                                    # x to the right, y toward the back, z down
        inner = 13.4
        for i in range(4):
            U = F.at(yaw=i * math.pi / 2)
            k = 0.0
            S.poly(WOOD, U, [(-A - k, SOFFIT, -A), (A + k, SOFFIT, -A), (inner, SOFFIT, -inner), (-inner, SOFFIT, -inner)], (0, -1, 0), [(x, z) for x, z in ((-A, 0), (A, 0), (inner, A - inner), (-inner, A - inner))])
            for j in range(1, 6):                                               # the joints between its boards
                q = A - j * (A - inner) / 6
                P.quad(DARK, U, (-q, SOFFIT - 0.004, -q - 0.012), (q, SOFFIT - 0.004, -q - 0.012), (q, SOFFIT - 0.004, -q + 0.012), (-q, SOFFIT - 0.004, -q + 0.012), 'x', (0, -1, 0))
            S.run(TRIM, U, [(0.0, SOFFIT + 0.34), (-0.12, SOFFIT + 0.34), (-0.12, SOFFIT + 0.02), (-0.06, SOFFIT - 0.05), (0.02, SOFFIT - 0.05)][::-1], [(-inner - 0.12, -inner), (inner + 0.12, -inner)], (None, None))
            P.block(M('glow', '#ffd49a', emit=2.2), U, -inner + 0.1, inner - 0.1, SOFFIT + 0.10, SOFFIT + 0.16, -inner - 0.42, -inner - 0.34, 0.0, 'x', 'x-x+y-')
            R.area(U, (0, SOFFIT + 0.2, -inner - 0.30), (0, CEIL, -inner + 2.4), '#ffcf92', 72, 2 * inner, 0.12)
            S.quad(WHITE, U, (-A, SOFFIT, -inner - 0.9), (A, SOFFIT, -inner - 0.9), (A, CEIL, -inner - 0.9), (-A, CEIL, -inner - 0.9), 'x', (0, 0, 1))
        S.quad(WHITE, F, (-inner - 0.9, CEIL, -inner - 0.9), (inner + 0.9, CEIL, -inner - 0.9), (inner + 0.9, CEIL, inner + 0.9), (-inner - 0.9, CEIL, inner + 0.9), 'x', (0, -1, 0))
        n = 6
        for i in range(n + 1):
            q = -inner + 2 * inner * i / n
            for U in (F, F.at(yaw=math.pi / 2)):
                low = CEIL - (0.26 if U is F else 0.24)
                S.block(TRIM, U, -inner, inner, low, CEIL, q - 0.10, q + 0.10, 0.02, 'x', 'y+x-x+')
        # an air-conditioner of the day, and pierced panels where the smoke of other years went out
        for x, z in ((-6.7, 6.7), (6.7, -6.7), (-6.7, -6.7), (6.7, 6.7)):
            P.frame(TRIM, C, x - 0.9, x + 0.9, z - 0.9, z + 0.9, [(0.0, -CEIL + 0.02), (0.0, -CEIL + 0.10), (0.10, -CEIL + 0.10), (0.12, -CEIL + 0.02)])

    def stove(x, z):
        """A round iron stove with a gilt kettle steaming on it, a rail of wire round about."""
        T = F.at(x, 0, z)
        P.lathe(M('plain', '#8a8f8c', 0.35, 0.8), T, [(0.0, 0.0), (1.02, 0.0), (1.06, 0.03), (1.0, 0.08), (0.0, 0.08)], 0, FLOOR_Y, 0, 26)
        for i in range(3):
            a = 2 * math.pi * i / 3 + 0.5
            P.lathe(BLACK, T, [(0.05, 0.0), (0.07, 0.26)], 0.50 * math.cos(a), FLOOR_Y + 0.08, 0.50 * math.sin(a), 7)
        iron = M('plain', '#1d1b1a', 0.42, 0.5)
        P.lathe(iron, T, [(0.0, 0.30), (0.52, 0.30), (0.62, 0.38), (0.66, 0.52), (0.62, 0.70), (0.55, 0.78)], 0, FLOOR_Y, 0, 24)
        P.lathe(CHROME, T, [(0.55, 0.78), (0.58, 0.80), (0.55, 0.83)], 0, FLOOR_Y, 0, 24)
        for y0, y1, r0, r1, k in ((0.83, 0.98, 0.50, 0.50, 2.6), (0.98, 1.16, 0.50, 0.48, 1.9), (1.16, 1.34, 0.48, 0.42, 1.2)):   # the mantle, red with heat
            P.lathe(M('glow', '#ff5a1c', emit=k), T, [(r0, y0), (r1, y1)], 0, FLOOR_Y, 0, 22)
        for i in range(18):
            a = 2 * math.pi * i / 18
            P.tube(CHROME, T, [(0.56 * math.cos(a), FLOOR_Y + 0.82, 0.56 * math.sin(a)), (0.555 * math.cos(a), FLOOR_Y + 1.36, 0.555 * math.sin(a))], 0.012, 4)
        P.lathe(iron, T, [(0.42, 1.33), (0.60, 1.36), (0.64, 1.42), (0.60, 1.50), (0.50, 1.54), (0.0, 1.55)], 0, FLOOR_Y, 0, 24)
        K = T.at(0, FLOOR_Y + 1.55, 0, yaw=0.7)                                 # the kettle
        P.lathe(GILT, K, [(0.0, 0.0), (0.38, 0.0), (0.42, 0.04), (0.43, 0.22), (0.40, 0.40), (0.30, 0.50), (0.20, 0.53)], seg=22, hard=60)
        P.lathe(GILT, K, [(0.20, 0.53), (0.20, 0.55), (0.10, 0.60), (0.0, 0.61)], seg=16, hard=60)
        P.ball(BLACK, K, 0, 0.65, 0, 0.05, 8, 5)
        P.tube(GILT, K, [(0.38, 0.14, 0), (0.55, 0.26, 0), (0.66, 0.48, 0)], 0.065, 8)
        P.tube(GILT, K, [(-0.30, 0.42, 0), (-0.27, 0.78, 0), (-0.12, 0.95, 0), (0.12, 0.95, 0), (0.27, 0.78, 0), (0.30, 0.42, 0)], 0.024, 6)
        P.tube(BLACK, K, [(-0.16, 0.935, 0), (0.16, 0.935, 0)], 0.04, 7, caps=True)
        R.steam(K, (0.70, 0.55, 0), 2.4, 0.55, 0.95)
        for y in (0.35, 1.0, 1.62):
            P.tube(CHROME, T, [(1.0 * math.cos(a), FLOOR_Y + y, 1.0 * math.sin(a)) for a in (2 * math.pi * i / 26 for i in range(26))], 0.018, 4, closed=True)
        for i in range(26):
            a = 2 * math.pi * i / 26
            P.tube(CHROME, T, [(1.0 * math.cos(a), FLOOR_Y + 0.05, 1.0 * math.sin(a)), (1.0 * math.cos(a), FLOOR_Y + 1.62, 1.0 * math.sin(a))], 0.011, 3)
        R.lamp(T, (0, FLOOR_Y + 1.1, 0), '#ff7a34', 60, 0.45, True)
        R.halo(T, (0, FLOOR_Y + 1.1, 0), 2.8, '#ff6a24', 0.35)

    # ---------------------------------------------------------------- the night outside

    def outside():
        dim = lambda c, k=1.0: M('glow', c, emit=k)
        with R.moving(kind='far'):
            r, wide, foot, top = SKY
            n = 24
            u = PLACES['sky']
            for i in range(n):
                a, b = (-wide + 2 * wide * j / n for j in (i, i + 1))
                pa, pb = ((r * math.sin(math.radians(t)), -r * math.cos(math.radians(t))) for t in (a, b))
                q = lambda t: u[0] + (u[2] - u[0]) * t
                P.poly(M('view', emit=0.95), F, [(pa[0], foot, pa[1]), (pb[0], foot, pb[1]), (pb[0], top, pb[1]), (pa[0], top, pa[1])], (-(pa[0] + pb[0]), 0, -(pa[1] + pb[1])), [(q(i / n), u[1]), (q((i + 1) / n), u[1]), (q((i + 1) / n), u[3]), (q(i / n), u[3])])
            G = -14.0

            def block(name, x0, x1, z, top, floors, at=(0, 0, 1, 1), emit=0.85, wall='#12151f', deep=9.0):
                """A building: its lit front from the sheet, dark sides, a kerb round the roof."""
                shine(P, F, name, x0, x1, top - floors, top, z, emit=emit, at=at)
                P.quad(dim(wall, 0.9), F, (x0, G, z), (x1, G, z), (x1, top - floors, z), (x0, top - floors, z), None, (0, 0, 1))
                for x, s in ((x0, -1), (x1, 1)):
                    P.quad(dim(wall, 0.7), F, (x, G, z), (x, G, z - deep), (x, top, z - deep), (x, top, z), None, (s, 0, 0))
                P.block(dim('#2a2f3c', 0.9), F, x0 - 0.15, x1 + 0.15, top, top + 0.35, z - deep, z + 0.15, 0.0, 'x', 'z-y-')

            def sign(name, x, y, z, w, h, yaw=0.0, glow=None, size=1.0, emit=1.12):
                """A lit sign hung out from a wall, to be read from either side."""
                T = F.at(x, y, z, yaw=yaw)
                P.block(dim('#171a22', 0.8), T, -w / 2 - 0.06, w / 2 + 0.06, -0.06, h + 0.06, -0.16, 0.16, 0.0, 'y', 'z-z+')
                shine(P, T, name, -w / 2, w / 2, 0.0, h, 0.165, emit=emit)
                shine(P, T.at(yaw=math.pi), name, -w / 2, w / 2, 0.0, h, 0.165, emit=emit)
                if glow:
                    R.halo(T, (0, h / 2, 0.3), max(w, h) * 1.75 * size, glow)
            # beyond the line: the backs of the next streets
            for name, x0, x1, z, t, f, at in (('facade1', -44, -31, -66, 5.2, 19, (0, 0, 1, 1)), ('facade0', -30, -16, -70, 8.6, 20, (0, 0, 1, 1)), ('facade2', -13.5, -1.0, -64, 2.6, 15, (0, 0, 1, 1)), ('facade1', 1.5, 12.5, -72, 2.7, 17, (0, 0, 1, 1)),
                                              ('facade0', 15.5, 29, -66, 4.4, 19, (0, 0, 1, 1)), ('facade2', 31, 46, -70, 7.8, 17, (0, 0, 1, 1))):
                block(name, x0, x1, z, t, f, at, 0.62)
            sign('sushi', -14.9, 0.4, -63.5, 2.6, 6.7, 0.1, '#2f5fb0', 0.9, 0.95)
            sign('books', 13.9, 0.0, -64.5, 2.3, 6.4, -0.1, '#a8702c', 0.9, 0.95)
            sign('photo', 30.0, -1.0, -65, 2.3, 7.9, -0.1, None, 1.0, 0.8)
            # the viaduct: a parapet, masts with their wires
            z = -46.5
            P.quad(dim('#3a3d48', 0.8), F, (-150, -3.0, z + 2.4), (150, -3.0, z + 2.4), (150, -1.05, z + 2.4), (-150, -1.05, z + 2.4), None, (0, 0, 1))
            P.quad(dim('#555a66', 0.9), F, (-150, -1.05, z + 2.4), (150, -1.05, z + 2.4), (150, -1.05, z + 2.0), (-150, -1.05, z + 2.0), None, (0, 1, 0))
            P.quad(dim('#14161e', 0.8), F, (-150, G, z + 2.3), (150, G, z + 2.3), (150, -3.0, z + 2.3), (-150, -3.0, z + 2.3), None, (0, 0, 1))
            for i in range(-5, 6):
                x = i * 11.5 + 3.4
                for zz in (z + 2.6, z - 2.8):
                    P.block(dim('#262a34', 0.9), F, x - 0.12, x + 0.12, -1.0, 6.4, zz - 0.12, zz + 0.12, 0.0, 'y', 'y-')
                P.block(dim('#262a34', 0.9), F, x - 0.10, x + 0.10, 5.6, 5.85, z - 2.8, z + 2.6, 0.0, 'z', '')
            for y in (4.7, 5.5):
                P.tube(dim('#1c202a', 1.0), F, [(-130, y, z), (130, y, z)], 0.035, 3)
            # over the road: houses on either side of the view, their signs, and one great one on a roof
            block('facade1', -34.0, -21.5, -33, 9.5, 21)
            block('facade2', -21.0, -10.6, -31, 1.7, 12, wall='#161a26')
            shine(P, F, 'cider', -21.4, -11.2, 2.75, 6.87, -30.6, emit=1.15)
            P.block(dim('#1a1e28', 0.8), F, -21.5, -11.1, 2.65, 6.97, -31.0, -30.62, 0.0, 'x', 'z+')
            for x in (-20.6, -17.8, -15.0, -12.2):
                P.tube(dim('#262a34', 0.8), F, [(x, 1.7, -30.8), (x, 2.75, -30.8)], 0.08, 4)
                P.tube(dim('#262a34', 0.8), F, [(x, 1.7, -33.2), (x, 4.8, -31.0)], 0.06, 4)
            R.halo(F, (-16.3, 4.8, -30.2), 13.5, '#7a2f4a')
            block('facade0', 9.8, 22.6, -31.5, 9.8, 20.5)
            block('facade2', 23.0, 38.0, -34, 7.0, 17)
            sign('cafe', -10.0, -0.9, -27.5, 1.65, 4.5, 0.42, '#8a7a5a', 0.8)
            sign('mahjong', 9.4, 0.5, -27.0, 2.05, 5.75, -0.40, '#b0283c', 1.0)
            sign('noodles', 15.6, 0.2, -28.6, 1.45, 5.0, -0.35, '#8a6a1c', 0.8)
            sign('curry', -22.0, 1.0, -29.5, 1.5, 4.55, 0.40, None)
            sign('chemist', 13.0, 5.4, -30.9, 1.7, 1.7, 0.0, '#2f8a4a', 0.9)
            sign('pool', 20.6, 1.2, -29.8, 1.7, 4.65, -0.4, '#2f8a5c', 0.8)
            sign('bath', -9.2, 5.1, -30.5, 1.5, 1.5, 0.30, '#2f5a9a', 0.9)
            # a pole at the kerb and all that hangs from it
            x, zz = 4.4, -24.5
            pole = dim('#1b1d24', 0.9)
            P.tube(pole, F, [(x, G, zz), (x, 8.8, zz)], 0.17, 7)
            for y, w in ((7.9, 1.5), (7.1, 1.3)):
                P.block(pole, F, x - w, x + w, y - 0.07, y + 0.07, zz + 0.12, zz + 0.26, 0.0, 'x', '')
                for i in range(4):
                    P.lathe(dim('#4a4e5a', 0.9), F, [(0.05, 0.0), (0.07, 0.08), (0.05, 0.16), (0.07, 0.24)], x - w + 0.15 + i * (2 * w - 0.3) / 3, y + 0.07, zz + 0.19, 6)
            for s in (-1, 1):
                P.lathe(dim('#30333e', 0.9), F, [(0.0, 0.0), (0.34, 0.02), (0.36, 0.9), (0.30, 0.98), (0.0, 1.0)], x + s * 0.52, 5.5, zz + 0.05, 12)
            for y, w, k in ((8.05, 1.35, 4), (7.25, 1.15, 4), (5.15, 0.0, 2)):
                for i in range(k):
                    xx = x - w + (2 * w * i / (k - 1) if w else 0.0)
                    yy = y + 0.12 - (0.0 if w else 0.28 * i)
                    for s in (-1, 1):
                        P.tube(pole, F, [(xx, yy, zz + 0.19), (xx + s * 13, yy - 1.1 - 0.05 * i, zz + 0.4), (xx + s * 26, yy - 1.2, zz + 0.5), (xx + s * 40, yy - 0.1, zz + 0.6)], 0.028, 3)
            P.tube(pole, F, [(x, 4.4, zz + 0.1), (x + 0.5, 4.7, zz + 0.8), (x + 0.9, 4.65, zz + 1.6)], 0.05, 5)    # the street's lamp
            P.lathe(dim('#fff0c4', 2.4), F, [(0.0, -0.10), (0.24, 0.0)][::-1], x + 0.95, 4.6, zz + 1.7, 12)
            P.lathe(pole, F, [(0.26, 0.0), (0.14, 0.14), (0.0, 0.18)], x + 0.95, 4.6, zz + 1.7, 12)
            R.halo(F, (x + 0.95, 4.5, zz + 1.8), 4.6, '#b89a5c')
        # the loop line, three carriages of it
        with R.moving(kind='pass', along=(236, 0, 0), go=13, beat=47):
            h = 4.35
            w = h * 960 / 176
            T = F.at(-82, -1.35, z)
            for i in range(3):
                shine(P, T, 'train', -(i + 1) * w - 0.7 * i, -i * w - 0.7 * i, 0.0, h, 0.0, emit=1.2)
            P.block(dim('#0c0e12', 1.0), T, -3 * w - 1.4, 0.0, 0.5, h - 0.7, -0.4, -0.06, 0.0, 'x', '')
        R.rain(-30, 30, -6, 11, -20.2, -43)

    # ---------------------------------------------------------------- light

    def lamps():
        V = side(0, A)
        # what the signs send in through the wet glass
        for x, w, c, p in ((-9.4, 7.6, '#ff5a78', 230), (0.0, 8.4, '#6f9cff', 190), (9.4, 7.6, '#ff8a4a', 210)):
            R.area(V, (x, 4.2, -0.55), (x * 0.8, 1.0, 10), c, p, w, 5.4)
        for x, c in ((-12.0, '#ff3a6a'), (11.4, '#ff3a4e'), (7.0, '#4ad8ff')):
            R.area(V, (x, 5.0, -0.9), (x, -1.0, 7), c, 70, 1.6, 3.0)

    front()
    left()
    right()
    behind()
    ceiling()
    for k, (x, z, yaw) in enumerate(((-7.7, -11.3, 0.0), (7.7, -11.3, 0.0), (-8.6, 11.0, 0.0), (8.6, 11.0, 0.0))):
        other(x, z, k, yaw)
    stove(12.55, -14.9)
    outside()
    lamps()
    return dict(room=R, sheets=dict(art='tokyo-janso-art', view='tokyo-janso-view'), floor=('#46564a', '#46564a', 0), pendant=('#fff0d6', 620), exposure=1.25, balance=(0.98, 1.0, 1.06),
                shell=(20.5, FLOOR_Y, CEIL), sky=(SKY[0], round(math.radians(SKY[1]), 4), *SKY[2:]), plan=round(art_.CELL * art_.PLAN / 2, 4), reach=120)
