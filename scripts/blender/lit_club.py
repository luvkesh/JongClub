"""The Private Club (see lit_rooms.py)."""
import math
import random

from mathutils import Matrix, Vector

from lit_kit import FLOOR_Y, T8, M, X, Build
from lit_rooms import *   # noqa: F401,F403  its finishes, mouldings and furniture
from lit_rooms import Room, bench, console, lotus, round_, stool, wall

# ------------------------------------------------------------ the Private Club

# Places on the art sheet (scripts/blender/room_art.py): u0, v0, u1, v1, v running up.
def _px(x0, y0, x1, y1, w=2048, h=1024):
    return (x0 / w, 1 - y1 / h, x1 / w, 1 - y0 / h)


ART = {
    'mountains': _px(0, 0, 1024, 683), 'blue': _px(0, 684, 1024, 1024),
    'peacock': _px(1024, 0, 1365, 496), 'plum': _px(1365, 0, 1706, 496), 'orchid': _px(1706, 0, 2047, 496),
    'chrysanthemum': _px(1024, 512, 1365, 1008), 'bamboo': _px(1365, 512, 1706, 1008), 'dial': _px(1706, 512, 1962, 768),
}


def club(seed=11):
    """The Private Club: a walnut library over the bay at night. You face the fireplace, with a bookcase on
    each side of it; tall windows left and right; a bar and a leather sofa behind you, either side of the door."""
    R = Room(seed)
    S, P, rnd = R.S, R.P, R.rnd
    china = M('art', rough=0.12)
    glaze = [M('plain', c, 0.12) for c in ('#8fb8a0', '#7a1712', '#ece4d4', '#1c3a34', '#c08a3a')]

    def pot(X, x, y, z, h, blue=None):
        kind = rnd.choice(('meiping', 'jar', 'bottle', 'moon', 'gu'))
        if blue or (blue is None and rnd.random() < 0.45):
            R.vase(X, kind, china, x, y, z, h, ART['blue'])
        else:
            R.vase(X, kind, rnd.choice(glaze), x, y, z, h)

    def silk_wall(X, spans, y0=1.45, y1=9.3):
        """Damask above the dado, edged with a brass fillet."""
        for a, b in spans:
            S.poly(SILK, X, [(a, y0, 0.01), (b, y0, 0.01), (b, y1, 0.01), (a, y1, 0.01)], (0, 0, 1), [(a, y0), (b, y0), (b, y1), (a, y1)])
            S.frame(BRASS, X, a, b, y0 + 0.02, y1, [(0.0, 0.01), (0.0, 0.05), (0.03, 0.07), (0.06, 0.05), (0.06, 0.01)])

    def bookcase(X, w=6.3, fill=None, back=None):
        """A built-in case the width of the wall: cupboards below, three bays of lit shelves above."""
        D, E = 1.5, 1.12
        base = [(-HW, 0.0), (-w, 0.0), (-w, D), (w, D), (w, 0.0), (HW, 0.0)]
        S.run(DEEP, X, SKIRT, base[1:-1], (None, None))
        # Cupboard doors, two to a bay, with a turned brass knob each.
        bays = ((-w, -2.1), (-2.1, 2.1), (2.1, w))
        S.sheet(WOOD, X, -w, w, FLOOR_Y + 0.5, 1.15, D, [(a + 0.16 + 0.0, b - 0.16, FLOOR_Y + 0.8, 1.02) for a, b in bays])
        for a, b in bays:
            m = (a + b) / 2
            for c, d in ((a + 0.16, m - 0.01), (m + 0.01, b - 0.16)):
                R.panels(X, c, d, FLOOR_Y + 0.8, 1.02, 1, D - 0.02, 0.2, 0.75)
                kx = d - 0.12 if c < m - 0.5 else c + 0.12
                P.lathe(BRASS, X.at(kx, -0.1, D - 0.02, pitch=math.pi / 2), [(0.07, 0.0), (0.03, 0.02), (0.03, 0.05), (0.075, 0.09), (0.06, 0.14), (0.0, 0.16)], seg=12)
        for s in (-1, 1):
            S.quad(WOOD, X, (s * w, FLOOR_Y, 0), (s * w, FLOOR_Y, D), (s * w, 1.15, D), (s * w, 1.15, 0), 'y', (s, 0, 0))
        S.run(DEEP, X, [(0.0, 1.13), (0.05, 1.13)] + round_(0.05, 1.2, 0.07, -90, 90, 5) + [(0.0, 1.29), (-D, 1.29)], base[1:-1], (None, None))
        # The uprights: fluted fronts, plain sides.
        xs = (-w + 0.22, -2.1, 2.1, w - 0.22)
        for q in xs:
            h = 0.22
            fl = [(q - h, E)] + [v for i in range(3) for v in [(q - h + 0.05 + i * 0.117, E)] + [(q - h + 0.05 + i * 0.117 + 0.1 * t, E - 0.04 * math.sin(math.pi * t)) for t in (0.25, 0.5, 0.75)] + [(q - h + 0.15 + i * 0.117, E)]] + [(q + h, E)]
            S.post(WOOD, X, fl, 1.29, 8.72)
            for s in (-1, 1):
                S.quad(WOOD, X, (q + s * h, 1.29, 0.0), (q + s * h, 1.29, E), (q + s * h, 9.3, E), (q + s * h, 9.3, 0.0), 'y', (s, 0, 0))
            S.block(DEEP, X, q - h - 0.05, q + h + 0.05, 8.72, 8.86, E - 0.3, E + 0.06, 0.03, 'x', 'z-')
            S.quad(WOOD, X, (q - h, 8.86, E), (q + h, 8.86, E), (q + h, 9.3, E), (q - h, 9.3, E), 'y', (0, 0, 1))
        S.sheet(back or DEEP, X, -w + 0.44, w - 0.44, 1.29, 9.1, 0.04, [(-2.32, -1.88, 1.29, 9.1), (1.88, 2.32, 1.29, 9.1)], 'y')
        rise = (8.86 - 1.29) / 5
        for bi in range(3):
            a, b = xs[bi] + 0.22, xs[bi + 1] - 0.22
            S.block(DEEP, X, a, b, 8.78, 9.3, E - 0.22, E - 0.02, 0.02, 'x', 'x-x+y+z-')
            S.quad(DEEP, X, (a, 9.0, 0), (b, 9.0, 0), (b, 9.0, E - 0.2), (a, 9.0, E - 0.2), None, (0, -1, 0))
            for i in range(5):
                y = 1.29 + i * rise
                if i:
                    S.block(WOOD, X, a, b, y - 0.11, y, 0.0, E - 0.12, 0.02, 'x', 'x-x+z-')
                    P.quad(BRASS, X, (a, y - 0.085, E - 0.115), (b, y - 0.085, E - 0.115), (b, y - 0.03, E - 0.115), (a, y - 0.03, E - 0.115), None, (0, 0, 1))
                top = y + rise - (0.11 if i < 4 else 0.0)
                zl = E - 0.3
                P.block(LED, X, a + 0.06, b - 0.06, top - 0.03, top, zl, zl + 0.05, 0.0, 'x', 'y+')
                R.area(X, ((a + b) / 2, top - 0.05, zl), ((a + b) / 2, y + 0.2, 0.2), '#ffd6a0', 15, (b - a) * 0.94, 0.05)
                (fill or shelf)(X, a, b, y, rise - 0.13, bi, i)
        return [(-HW, 0.0), (-w, 0.0), (-w, E), (w, E), (w, 0.0), (HW, 0.0)]

    def shelf(X, a, b, y, room, bay, row):
        """Books, with porcelain and brass between them."""
        front, deep = 0.92, 0.78
        w = b - a
        kind = (bay * 3 + row * 2 + (0 if X.m[0][3] < 0 else 1)) % 5
        if kind == 0:
            pot(X, (a + b) / 2, y, 0.55, room * 0.8)
            R.books(X, a + 0.05, a + w * 0.34, y, front, deep, room * 0.92)
            R.books(X, a + w * 0.66, b - 0.05, y, front, deep, room * 0.92)
        elif kind == 1:
            R.books(X, a + 0.05, a + w * 0.7, y, front, deep, room * 0.94)
            pot(X, a + w * 0.86, y, 0.55, room * 0.74)
        elif kind == 2:
            R.books(X, a + 0.05, b - 0.05, y, front, deep, room * 0.94)
        elif kind == 3:
            t = R.stack(X, a + 0.62, y, 0.5, rnd.randint(3, 5))
            P.ball(BRASS, X, a + 0.62, t + 0.17, 0.5, 0.17, 14, 8)
            R.books(X, a + 1.3, b - 0.05, y, front, deep, room * 0.92)
        else:
            R.books(X, a + 0.05, a + w * 0.42, y, front, deep, room * 0.94)
            pot(X, a + w * 0.56, y, 0.55, room * 0.7)
            R.books(X, a + w * 0.7, b - 0.05, y, front, deep, room * 0.94)

    # ---- the fireplace
    W = wall(0)
    bx, bz = 4.2, 0.75
    plan = [(-HW, 0.0), (-bx, 0.0), (-bx, bz), (bx, bz), (bx, 0.0), (HW, 0.0)]
    R.pilasters(W)
    R.crown(W, plan)
    for s in (-1, 1):
        a, b = sorted((s * bx, s * P8))
        R.dado(W, [(a, b, 1)])
        S.bar(DEEP, W, SKIRT, a, b)
        S.bar(DEEP, W, DADO, a, b)
        R.panels(W, a, b, 1.42, 9.3, 1, 0.0, 0.26, 1.0)
        S.quad(WOOD, W, (s * bx, FLOOR_Y, 0), (s * bx, FLOOR_Y, bz), (s * bx, 9.3, bz), (s * bx, 9.3, 0), 'y', (s, 0, 0))
        R.sconce(W, s * (bx + P8) / 2, 5.3, 0.0, 2, 36)
    V = W.at(0, 0, bz)
    ox, oy = 2.15, 1.55                      # the hearth's opening
    S.sheet(WOOD, V, -bx, bx, FLOOR_Y, 9.3, 0.0, [(-3.35, 3.35, FLOOR_Y, 2.7), (-3.5, 3.5, 3.25, 8.95)])
    for s in (-1, 1):
        a, b = sorted((s * 3.45, s * bx))
        S.bar(DEEP, V, SKIRT, a, b)
    # The marble chimneypiece: jambs on plinths, a lintel with a lotus tablet, and the shelf.
    for s in (-1, 1):
        a, b = sorted((s * ox, s * 3.25))
        S.block(MARBLE, V, a - 0.05, b + 0.05, FLOOR_Y, FLOOR_Y + 0.55, 0.0, 0.62, 0.03, 'y', 'z-y-')
        S.block(MARBLE, V, a, b, FLOOR_Y + 0.55, 1.75, 0.0, 0.52, 0.03, 'y', 'z-y-y+')
        S.frame(MARBLE, V, a + 0.14, b - 0.14, FLOOR_Y + 0.75, 1.55, [(0.0, 0.52), (0.0, 0.56), (0.05, 0.59), (0.1, 0.56), (0.12, 0.45), (0.16, 0.45)])
        S.block(NERO, V, a + 0.28, b - 0.28, FLOOR_Y + 0.89, 1.41, 0.4, 0.5, 0.02, 'y', 'z-')
    S.block(MARBLE, V, -3.25, 3.25, 1.75, 2.62, 0.0, 0.52, 0.03, 'x', 'z-')
    S.block(MARBLE, V, -1.15, 1.15, 1.84, 2.54, 0.5, 0.6, 0.03, 'x', 'z-')
    S.run(MARBLE, V, [(0.0, 2.6), (0.05, 2.6)] + cyma(0.05, 2.62, 0.2, 0.2, 7) + [(0.32, 2.83), (0.32, 2.88)] + round_(0.32, 2.94, 0.06, -90, 90, 4) + [(-0.6, 3.0)],
          [(-3.3, 0.0), (-3.3, 0.55), (3.3, 0.55), (3.3, 0.0)], (None, None))
    lotus(P, BRASS, V.at(0, 1.97, 0.605), 0.5)
    for s in (-1, 1):
        lotus(P, BRASS, V.at(s * 2.7, 2.0, 0.525), 0.34)
        R.fret(V, s * 1.75 - 0.42, s * 1.75 + 0.42, 2.03, 2.33, 0.525)
    # Inside: brass trim, a brick hearth, the grate and its logs.
    S.frame(BRASS, V, -ox, ox, FLOOR_Y - 0.3, oy + 0.2, [(0.0, 0.5), (0.0, 0.54), (0.06, 0.56), (0.12, 0.52), (0.14, 0.4)], sides='ltr')
    soot = M('plain', '#2b211b', 0.95)
    dz = -1.5
    S.quad(soot, V, (-ox, FLOOR_Y, 0.4), (-1.5, FLOOR_Y, dz), (-1.5, oy + 0.2, dz), (-ox, oy + 0.2, 0.4))
    S.quad(soot, V, (1.5, FLOOR_Y, dz), (ox, FLOOR_Y, 0.4), (ox, oy + 0.2, 0.4), (1.5, oy + 0.2, dz))
    S.quad(soot, V, (-1.5, FLOOR_Y, dz), (1.5, FLOOR_Y, dz), (1.5, oy + 0.2, dz), (-1.5, oy + 0.2, dz))
    S.quad(soot, V, (-ox, oy + 0.2, 0.4), (-1.5, oy + 0.2, dz), (1.5, oy + 0.2, dz), (ox, oy + 0.2, 0.4), None, (0, -1, 0))
    for r in range(11):
        for i in range(-4, 5):
            c = (i + (0.5 if r % 2 else 0)) * 0.36
            a, b = max(-1.49, c - 0.168), min(1.49, c + 0.168)
            y = FLOOR_Y + 0.05 + r * 0.27
            if b - a > 0.05 and y < oy:
                t = rnd.uniform(0.75, 1.25)
                P.block(M('plain', (0.33 * t, 0.17 * t, 0.115 * t), 0.95), V, a, b, y, y + 0.235, dz, dz + rnd.uniform(0.03, 0.055), 0.0, 'x', 'z-')
    S.quad(NERO, V, (-ox, FLOOR_Y + 0.13, 0.5), (ox, FLOOR_Y + 0.13, 0.5), (1.5, FLOOR_Y + 0.13, dz), (-1.5, FLOOR_Y + 0.13, dz), None, (0, 1, 0))
    S.block(NERO, V, -3.7, 3.7, FLOOR_Y, FLOOR_Y + 0.13, 0.5, 2.5, 0.03, 'x', 'y-z-')
    for i in range(9):
        x = -1.2 + 0.3 * i
        P.tube(IRON, V, [(x, FLOOR_Y + 0.42, -1.1), (x, FLOOR_Y + 0.42, -0.05), (x * 1.05, FLOOR_Y + 0.75, 0.08)], 0.035, 6)
    for y, z in ((FLOOR_Y + 0.42, -0.08), (FLOOR_Y + 0.72, 0.06)):
        P.tube(BRASS, V, [(-1.4, y, z), (1.4, y, z)], 0.045, 8)
    for s in (-1, 1):
        P.lathe(BRASS, V, [(0.13, 0.0), (0.14, 0.05), (0.06, 0.12), (0.05, 0.5), (0.1, 0.6), (0.05, 0.7), (0.05, 1.0), (0.12, 1.12), (0.13, 1.22), (0.06, 1.34), (0.0, 1.38)], s * 1.45, FLOOR_Y + 0.13, 0.08, 12)
    bark = M('walnut', '#4a3a30', 1.4)
    for (x0, y0, z0), (x1, y1, z1), r in (((-1.0, 0.72, -0.3), (1.05, 0.7, -0.35), 0.17), ((-0.95, 0.7, -0.75), (0.9, 0.74, -0.7), 0.18), ((-0.8, 1.02, -0.62), (0.75, 0.98, -0.42), 0.16), ((-0.45, 1.26, -0.4), (0.62, 1.22, -0.68), 0.13)):
        P.tube(bark, V, [(x0 + (x1 - x0) * t, FLOOR_Y + y0 + (y1 - y0) * t + 0.02 * math.sin(9 * t + r * 40), z0 + (z1 - z0) * t) for t in (i / 5 for i in range(6))], r, 9, caps=True)
    ember = [(-0.5, 0.56, -0.5), (0.0, 0.55, -0.55), (0.45, 0.56, -0.45), (-0.2, 0.86, -0.55), (0.25, 0.88, -0.5)]
    for (x, y, z) in ember:
        P.ball(M('glow', '#ff5a14', emit=3.2), V, x, FLOOR_Y + y, z, 0.13, 8, 5, 0.5)
    for (x, y, z, h) in ((-0.55, 0.78, -0.42, 1.25), (0.0, 0.95, -0.5, 1.75), (0.5, 0.8, -0.45, 1.35)):
        q = V((x, FLOOR_Y + y, z))
        R.flames.append((q.x, q.y, q.z, h))
    R.lamp(V, (-0.4, FLOOR_Y + 1.35, -0.25), '#ff7a28', 95, 0.35, True)
    R.lamp(V, (0.4, FLOOR_Y + 1.5, -0.25), '#ff7a28', 95, 0.35, True)
    R.area(V, (0, FLOOR_Y + 1.5, 0.5), (0, FLOOR_Y + 0.9, 8), '#ff8a38', 420, 3.6, 2.4, True)
    R.halo(V, (0, FLOOR_Y + 1.3, 0.2), 5.0, '#ff7a2a')
    # A brass fender round the hearth, logs on one side, the fire irons on the other.
    for y in (0.24, 0.52):
        P.tube(BRASS, V, [(-3.45, FLOOR_Y + y, 0.7), (-3.45, FLOOR_Y + y, 2.2), (-3.25, FLOOR_Y + y, 2.38), (3.25, FLOOR_Y + y, 2.38), (3.45, FLOOR_Y + y, 2.2), (3.45, FLOOR_Y + y, 0.7)], 0.035, 7)
    for i in range(24):
        x = -3.22 + 6.44 * i / 23
        P.tube(BRASS, V, [(x, FLOOR_Y + 0.13, 2.38), (x, FLOOR_Y + 0.52, 2.38)], 0.014, 4)
    # Over the mantel: the mountains in a gilt frame, set in their own panel.
    S.frame(DEEP, V, -3.5, 3.5, 3.25, 8.95, [(d * 1.3, h * 1.3) for d, h in BOLECTION])
    S.quad(FIELD, V, (-3.28, 3.47, -0.065), (0, 3.47, -0.065), (0, 8.73, -0.065), (-3.28, 8.73, -0.065), 'y', (0, 0, 1))
    S.quad(FIELD, V, (0, 3.47, -0.065), (3.28, 3.47, -0.065), (3.28, 8.73, -0.065), (0, 8.73, -0.065), 'y', (0, 0, 1))
    R.picture(V, -2.62, 2.62, 4.2, 7.7, ART['mountains'], 0.36, -0.065, power=110)
    # On the mantel.
    for s in (-1, 1):
        R.vase(V, 'jar', china, s * 2.55, 3.0, 0.42, 1.0, ART['blue'])
        for i, h in ((0, 0.75), (1, 0.55)):
            x = s * (1.55 + 0.32 * i)
            P.lathe(BRASS, V, [(0.13, 0.0), (0.14, 0.03), (0.05, 0.07), (0.03, 0.12), (0.055, h * 0.4), (0.03, h * 0.5), (0.03, h - 0.06), (0.08, h - 0.02), (0.08, h)], x, 3.0, 0.45, 12)
            P.lathe(CREAM, V, [(0.04, h), (0.04, h + 0.34), (0.0, h + 0.35)], x, 3.0, 0.45, 8)
            P.ball(M('glow', '#ffc873', emit=7.0), V, x, 3.0 + h + 0.44, 0.45, 0.035, 6, 5, 2.2)
            R.halo(V, (x, 3.0 + h + 0.44, 0.5), 0.55, '#ffbf6a')
            R.lamp(V, (x, 3.0 + h + 0.46, 0.45), '#ffb866', 5, 0.05)
    P.block(EBONY, V, -0.46, 0.46, 3.0, 3.12, 0.16, 0.72, 0.03, 'x')
    P.block(BRASS, V, -0.38, 0.38, 3.12, 3.92, 0.22, 0.66, 0.03, 'y')
    P.lathe(BRASS, V, [(0.38, 0.0), (0.3, 0.12), (0.14, 0.2), (0.05, 0.24), (0.05, 0.3), (0.0, 0.36)], 0, 3.92, 0.44, 16)
    u0, v0, u1, v1 = ART['dial']
    P.poly(M('art', rough=0.3), V, [(-0.3, 3.2, 0.665), (0.3, 3.2, 0.665), (0.3, 3.8, 0.665), (-0.3, 3.8, 0.665)], (0, 0, 1), [(u0, v0), (u1, v0), (u1, v1), (u0, v1)])
    # Beside the breast: a palm on the left, logs on the right.
    R.palm(W.at(-5.35, 0, 1.15), 3.4, china, 9, 0.5, ART['blue'])
    P.lathe(BRASS, W, [(0.62, 0.0), (0.66, 0.04), (0.72, 0.9), (0.76, 0.94), (0.7, 0.94), (0.62, 0.1), (0.0, 0.08)], 5.35, FLOOR_Y, 1.1, 22)
    for i in range(9):
        a, r = i * 2.4, 0.14 + 0.36 * ((i * 0.618) % 1)
        x, z = 5.35 + r * math.cos(a), 1.1 + r * math.sin(a)
        P.tube(M('walnut', '#7a6454', 1.4), W, [(x, FLOOR_Y + 0.15, z), (x + 0.1 * math.cos(a), FLOOR_Y + 1.35 + 0.25 * ((i * 0.37) % 1), z + 0.1 * math.sin(a))], 0.13, 8, caps=True)

    # ---- the bookcases
    for k in (1, 7):
        W = wall(k)
        R.pilasters(W)
        R.crown(W, bookcase(W))
    # The library steps lean on the right-hand case.
    W = wall(1)
    P.tube(BRASS, W, [(-6.2, 8.45, 1.32), (6.2, 8.45, 1.32)], 0.05, 8, caps=True)
    for x in (-5.9, -2.1, 2.1, 5.9):
        P.tube(BRASS, W, [(x, 8.45, 1.1), (x, 8.45, 1.32)], 0.035, 6)
    lean = lambda t, x: (x, FLOOR_Y + 0.05 + (8.55 - FLOOR_Y) * t, 3.0 - 1.62 * t)
    for x in (3.05, 4.25):
        a, b = Vector(lean(0, x)), Vector(lean(1, x))
        L = W.at(x, a.y, a.z, pitch=-math.atan2(a.z - b.z, b.y - a.y))
        S.block(WOOD, L, -0.07, 0.07, 0.0, (b - a).length, -0.17, 0.17, 0.025, 'y')
    for i in range(1, 11):
        p = lean(i / 11, 3.05)
        S.block(WOOD, W, 3.1, 4.2, p[1] - 0.05, p[1] + 0.03, p[2] - 0.2, p[2] + 0.2, 0.02, 'x', 'x-x+')

    # ---- the windows on the bay
    for k in (2, 6):
        W = wall(k)
        w, y0, y1 = 3.7, FLOOR_Y + 0.35, 8.35
        R.pilasters(W)
        R.crown(W)
        R.dado(W, [(-P8, -w - 0.62, 1), (w + 0.62, P8, 1)])
        for a, b in ((-P8, -w - 0.62), (w + 0.62, P8)):
            S.bar(DEEP, W, SKIRT, a, b)
            S.bar(DEEP, W, DADO, a, b)
        silk_wall(W, [(-P8, -w - 0.62), (w + 0.62, P8)])
        S.sheet(WOOD, W, -w - 0.62, w + 0.62, y1 + 0.5, 9.3, 0.0)
        S.frame(DEEP, W, -w - 0.62, w + 0.62, FLOOR_Y - 0.6, y1 + 0.6, [(0.0, 0.0), (0.0, 0.2), (0.06, 0.26), (0.14, 0.26)] + [(0.2 + 0.28 * t, 0.2 - 0.07 * math.sin(math.pi * t)) for t in (0.0, 0.25, 0.5, 0.75, 1.0)] + [(0.54, 0.16), (0.62, 0.1), (0.62, 0.0)], sides='ltr')
        # Reveals, sill, and three casements with a row of lights above.
        dp = -0.75
        for s in (-1, 1):
            S.quad(WOOD, W, (s * w, FLOOR_Y, 0), (s * w, FLOOR_Y, dp), (s * w, y1, dp), (s * w, y1, 0), 'y', (-s, 0, 0))
        S.quad(WOOD, W, (-w, y1, 0), (w, y1, 0), (w, y1, dp), (-w, y1, dp), None, (0, -1, 0))
        S.quad(WOOD, W, (-w, FLOOR_Y + 0.02, 0), (w, FLOOR_Y + 0.02, 0), (w, FLOOR_Y + 0.02, dp), (-w, FLOOR_Y + 0.02, dp), None, (0, 1, 0))
        S.sheet(WOOD, W, -w, w, FLOOR_Y, y0, dp + 0.1)
        tr = 6.35
        for x in (-w + 0.09, -w / 3, w / 3, w - 0.09):
            S.block(WOOD, W, x - 0.12, x + 0.12, y0, y1, dp - 0.1, dp + 0.16, 0.03, 'y', 'y-y+')
        for y, h in ((y0 + 0.1, 0.14), (tr, 0.13), (y1 - 0.08, 0.1)):
            S.block(WOOD, W, -w, w, y - h, y + h, dp - 0.08, dp + 0.14, 0.03, 'x', 'x-x+')
        for i in range(3):
            c = -w + (2 * w) * (i + 0.5) / 3
            P.block(WOOD, W, c - 0.03, c + 0.03, y0, y1, dp - 0.03, dp + 0.06, 0.0, 'y', 'y-y+')
            for j in range(1, 5):
                y = y0 + 0.2 + (tr - y0 - 0.3) * j / 5
                P.block(WOOD, W, c - w / 3, c + w / 3, y - 0.03, y + 0.03, dp - 0.03, dp + 0.05, 0.0, 'x', 'x-x+')
            P.tube(BRASS, W, [(c + w / 3 - 0.24, 1.2, dp + 0.16), (c + w / 3 - 0.24, 1.2, dp + 0.3), (c + w / 3 - 0.24, 1.75, dp + 0.32)], 0.03, 6)
        # Outside: a stone balustrade, then the bay.
        stone = M('stone', '#6f7f98', 0.9)
        P.block(stone, W, -5.4, 5.4, 0.72, 0.98, -3.1, -2.6, 0.03, 'x', 'z-')
        P.block(stone, W, -5.4, 5.4, FLOOR_Y, FLOOR_Y + 0.3, -3.1, -2.6, 0.03, 'x', 'z-y-')
        P.quad(M('stone', '#3a4352', 0.9), W, (-5.4, FLOOR_Y, dp), (5.4, FLOOR_Y, dp), (5.4, FLOOR_Y, -2.6), (-5.4, FLOOR_Y, -2.6), None, (0, 1, 0))
        for i in range(17):
            P.lathe(stone, W, [(0.14, 0.3), (0.08, 0.5), (0.17, 1.0), (0.08, 1.65), (0.14, 1.95), (0.14, 2.32)], -4.8 + 0.6 * i, FLOOR_Y, -2.85, 7, hard=60)
        V = W.at(0, 0, -15)
        n = 10
        for i in range(n):
            a, b = i / n, (i + 1) / n
            c = lambda t: (-27 + 54 * t, -6.0 * (2 * t - 1) ** 2 * -1.0)
            P.poly(M('view', emit=1.0), V, [(c(a)[0], -9.0, c(a)[1]), (c(b)[0], -9.0, c(b)[1]), (c(b)[0], 18.0, c(b)[1]), (c(a)[0], 18.0, c(a)[1])], (0, 0, 1), [(a, 0), (b, 0), (b, 1), (a, 1)])
        R.area(W, (0, 3.6, dp + 0.35), (0, 2.6, 8), '#7f9fd8', 150, 7.0, 8.5)
        # Curtains tied back to each side, under a panelled pelmet.
        S.block(WOOD, W, -5.95, 5.95, 8.62, 9.3, 0.0, 1.05, 0.04, 'x', 'z-y+')
        S.run(DEEP, W, [(0.0, 8.56), (0.07, 8.56)] + round_(0.07, 8.62, 0.05, -90, 90, 4) + [(0.0, 8.72)], [(-5.95, 0.0), (-5.95, 1.05), (5.95, 1.05), (5.95, 0.0)], (None, None))
        for s in (-1, 1):
            tie, top, bot = 2.5, 8.75, FLOOR_Y + 0.05
            wide = lambda y: 1.0 + 1.9 * ((y - tie) / (top - tie)) ** 1.7 if y > tie else 1.0 + 0.55 * ((tie - y) / (tie - bot)) ** 0.75
            def fn(u, v, s=s, wide=wide):
                y = bot + (top - bot) * v
                q = wide(y)
                pinch = math.exp(-((y - tie) / 0.7) ** 2)
                a = 0.17 * (1 - 0.35 * pinch)
                ph = u * 7 * 2 * math.pi
                z = 0.56 + a * math.sin(ph) + 0.05 * math.sin(ph * 0.5 + 1.3 + v * 2)
                x = 5.75 - q * u + 0.05 * math.cos(ph) * (1 - pinch)
                if y > tie:   # the swag pulls down and out toward the tie
                    x -= 0.0
                return s * x, y, z
            S.grid(VELVET, W, fn, 56, 15, 5.6, 10.3, (0, 0, 1))
            P.tube(M('cloth', '#d9b26a'), W, [(s * 5.85, tie + 0.25, 0.3), (s * 5.6, tie - 0.0, 0.84), (s * 5.2, tie - 0.08, 0.86), (s * 4.72, tie + 0.06, 0.72), (s * 4.66, tie + 0.1, 0.4)], 0.075, 8)
            P.lathe(BRASS, W.at(s * 5.9, tie + 0.25, 0.0, pitch=math.pi / 2), [(0.05, 0.0), (0.05, 0.28), (0.14, 0.32), (0.14, 0.38), (0.0, 0.44)], seg=12)
        if k == 2:   # two armchairs and a lamp
            for s in (-1, 1):
                R.chesterfield(W.at(s * 2.35, 0, 1.55, yaw=-s * 0.42), 3.05, 2.6, 1)
            T = W.at(0, 0, 2.3)
            R.round_table(T, 0.85, 1.7)
            R.table_lamp(T, 0.0, FLOOR_Y + 1.7, -0.1, china, ART['blue'], 1.6, 34)
            R.stack(T, 0.42, FLOOR_Y + 1.7, 0.4, 2)
        else:        # a long buttoned bench between two palms
            bench(R, W.at(0, 0, 1.9), 5.4, 1.5)
            for s in (-1, 1):
                R.palm(W.at(s * 3.85, 0, 1.75), 3.2, BRASS, 9, 0.5)

    # ---- the bar
    W = wall(3)
    R.pilasters(W)
    mirror = M('plain', '#b9a98f', 0.06, 1.0)
    def drinks(X, a, b, y, room, bay, row):
        if (bay, row) == (1, 0):
            return
        if row == 0:
            for i in range(5):
                x = a + 0.4 + (b - a - 0.8) * i / 4
                P.lathe(M('plain', '#cfd8d8', 0.05), X, [(0.09, 0.0), (0.11, 0.03), (0.12, 0.34), (0.115, 0.34), (0.1, 0.05), (0.0, 0.04)], x, y, 0.62, 10)
            return
        R.bottles(X, a, b, y, 0.72, 2)
    R.crown(W, bookcase(W, fill=drinks, back=mirror))
    lotus(P, BRASS, W.at(0, 2.0, 0.08), 0.62)
    C = W.at(0, 0, 3.6)
    cw = 4.4
    S.sheet(WOOD, C, -cw, cw, FLOOR_Y, 1.55, 1.2, [(-cw + 0.3, cw - 0.3, FLOOR_Y + 0.75, 1.4)])
    R.panels(C, -cw + 0.3, cw - 0.3, FLOOR_Y + 0.75, 1.4, 5, 1.2, 0.18, 0.85)
    for s in (-1, 1):
        S.quad(WOOD, C, (s * cw, FLOOR_Y, 0), (s * cw, FLOOR_Y, 1.2), (s * cw, 1.55, 1.2), (s * cw, 1.55, 0), 'y', (s, 0, 0))
    S.quad(DEEP, C, (-cw, FLOOR_Y, 0), (cw, FLOOR_Y, 0), (cw, 1.55, 0), (-cw, 1.55, 0), None, (0, 0, -1))
    S.run(DEEP, C, SKIRT, [(-cw, 0.0), (-cw, 1.2), (cw, 1.2), (cw, 0.0)], (None, None))
    S.block(MARBLE, C, -cw - 0.28, cw + 0.28, 1.55, 1.75, -0.2, 1.5, 0.045, 'x')
    P.tube(BRASS, C, [(-cw, FLOOR_Y + 0.55, 1.62), (cw, FLOOR_Y + 0.55, 1.62)], 0.06, 8, caps=True)
    for x in (-4.0, -1.35, 1.35, 4.0):
        P.tube(BRASS, C, [(x, FLOOR_Y + 0.55, 1.2), (x, FLOOR_Y + 0.55, 1.62)], 0.04, 6)
    for x in (-2.7, 0.0, 2.7):
        stool(R, C.at(x, 0, 2.5))
    for s in (-1, 1):
        R.table_lamp(C, s * 3.7, 1.75, 0.6, BRASS, None, 1.35, 26)
    P.lathe(M('plain', '#d9dcdc', 0.12, 1.0), C, [(0.26, 0.0), (0.28, 0.04), (0.36, 0.5), (0.38, 0.52), (0.35, 0.5), (0.26, 0.08), (0.0, 0.07)], 1.9, 1.75, 0.55, 18)
    P.lathe(M('plain', '#0f3a1c', 0.08), C, [(0.1, 0.0), (0.1, 0.55), (0.04, 0.75), (0.045, 0.95), (0.0, 0.97)], 1.95, 1.9, 0.52, 10)
    for i in range(4):
        P.lathe(M('plain', '#cfd8d8', 0.05), C, [(0.12, 0.0), (0.12, 0.012), (0.012, 0.03), (0.012, 0.26), (0.09, 0.36), (0.11, 0.5), (0.09, 0.62)], 0.65 + 0.27 * i, 1.75, 0.7 - 0.14 * (i % 2), 10)

    # ---- the sofa and the prints
    W = wall(5)
    R.pilasters(W)
    R.crown(W)
    R.dado(W, [(-P8, P8, 5)])
    S.bar(DEEP, W, SKIRT, -P8, P8)
    S.bar(DEEP, W, DADO, -P8, P8)
    silk_wall(W, [(-P8, P8)])
    R.chesterfield(W.at(0, 0, 0.35), 7.0, 2.8, 3)
    for x, z, t, m in ((-2.3, 1.35, 0.2, M('cloth', '#e8d9b8')), (2.4, 1.3, -0.12, M('cloth', '#e8d9b8')), (1.55, 1.62, -0.3, M('cloth', '#2f7a5c'))):
        R.cushion(W.at(x, FLOOR_Y + 1.95, z, pitch=-0.32, roll=t), 1.15 if m.tint[0] > 0.5 else 1.0, m)
    for s in (-1, 1):
        T = W.at(s * 4.75, 0, 1.6)
        R.round_table(T, 0.85, 1.75)
        R.table_lamp(T, 0.0, FLOOR_Y + 1.75, -0.05, china, ART['blue'], 1.75, 38)
    prints = (('plum', -4.4), ('orchid', -2.2), ('peacock', 0.0), ('chrysanthemum', 2.2), ('bamboo', 4.4))
    for name, x in prints:
        big = name == 'peacock'
        w, h = (1.02, 1.48) if big else (0.78, 1.14)
        R.picture(W, x - w, x + w, 5.2 - h, 5.2 + h, ART[name], 0.13 if not big else 0.16, 0.01, 0.0, lamp=big, power=34)
        if not big:
            R.area(W, (x, 8.7, 1.4), (x, 5.0, 0), '#ffdcae', 16, 0.5, 0.2)
    # A low table with a tray.
    T = W.at(0, 0, 4.2)
    S.block(MARBLE, T, -1.9, 1.9, FLOOR_Y + 0.92, FLOOR_Y + 1.04, -0.8, 0.8, 0.03, 'x')
    for sx in (-1, 1):
        for sz in (-1, 1):
            P.block(BRASS, T, sx * 1.75 - 0.05, sx * 1.75 + 0.05, FLOOR_Y, FLOOR_Y + 0.92, sz * 0.66 - 0.05, sz * 0.66 + 0.05, 0.015, 'y', 'y-')
        P.block(BRASS, T, sx * 1.75 - 0.05, sx * 1.75 + 0.05, FLOOR_Y + 0.12, FLOOR_Y + 0.2, -0.62, 0.62, 0.015, 'z', 'z-z+')
    R.vase(T, 'bowl', china, -0.95, FLOOR_Y + 1.04, 0.05, 0.75, ART['blue'], stand=False)
    R.stack(T, 0.85, FLOOR_Y + 1.04, -0.05, 3)

    # ---- the door
    W = wall(4)
    R.pilasters(W)
    R.crown(W)
    dx, dy = 2.05, 6.6
    R.dado(W, [(-P8, -dx - 0.72, 2), (dx + 0.72, P8, 2)])
    for a, b in ((-P8, -dx - 0.72), (dx + 0.72, P8)):
        S.bar(DEEP, W, SKIRT, a, b)
        S.bar(DEEP, W, DADO, a, b)
    silk_wall(W, [(-P8, -dx - 0.72), (dx + 0.72, P8)])
    S.sheet(WOOD, W, -dx - 0.72, dx + 0.72, dy + 0.7, 9.3, 0.0)
    S.frame(DEEP, W, -dx - 0.72, dx + 0.72, FLOOR_Y - 0.72, dy + 0.72, [(0.0, 0.0), (0.0, 0.24), (0.08, 0.3), (0.2, 0.3)] + [(0.26 + 0.28 * t, 0.24 - 0.08 * math.sin(math.pi * t)) for t in (0.0, 0.25, 0.5, 0.75, 1.0)] + [(0.62, 0.2), (0.72, 0.12), (0.72, -0.1)], sides='ltr')
    for s in (-1, 1):
        a, b = sorted((s * 0.02, s * dx))
        R.panels(W, a, b, FLOOR_Y + 0.04, dy, 1, -0.1, 0.34, 1.1, holes=())
        P.block(BRASS, W, a + 0.1, b - 0.1, FLOOR_Y + 0.06, FLOOR_Y + 0.3, -0.1, -0.085, 0.004, 'x', 'z-')
        x = s * 0.19
        P.tube(BRASS, W, [(x, 1.1, -0.1), (x, 1.12, 0.12), (x, 1.3, 0.16), (x, 2.2, 0.16), (x, 2.38, 0.12), (x, 2.4, -0.1)], 0.05, 9)
        R.sconce(W, s * 4.55, 5.2, 0.01, 2, 30)
        console(R, W.at(s * 4.55, 0, 0.2), 2.6)
        pot(W, s * 4.55, FLOOR_Y + 2.55, 0.85, 1.15, True)
    # The leaves meet behind a rounded strip.
    S.quad(NERO, W, (-0.06, FLOOR_Y, -0.12), (0.06, FLOOR_Y, -0.12), (0.06, dy, -0.12), (-0.06, dy, -0.12), 'y', (0, 0, 1))
    P.lathe(DEEP, W, [(0.055, 0.0), (0.055, dy - FLOOR_Y)], 0, FLOOR_Y, -0.1, 5, arc=(math.radians(0), math.radians(180)))
    # An overdoor: the club's lotus on a marble tablet under a pediment.
    S.run(DEEP, W, [(0.3, dy + 0.72)] + cyma(0.3, dy + 0.74, 0.25, 0.2, 6) + [(0.6, dy + 0.96), (0.6, dy + 1.1), (0.0, dy + 1.12)], [(-dx - 0.9, 0.0), (dx + 0.9, 0.0)], (0.0, 0.0))
    S.block(MARBLE, W, -dx - 0.4, dx + 0.4, 7.74, 8.7, 0.0, 0.16, 0.03, 'x', 'z-')
    lotus(P, BRASS, W.at(0, 7.97, 0.17), 0.62)
    for s in (-1, 1):
        R.fret(W, s * 1.5 - 0.6, s * 1.5 + 0.6, 8.05, 8.42, 0.17)

    # ---- overhead: panelled soffits, a glowing cove, a plaster ceiling with a gilt rose
    r0, r1, up = A - 0.86, 11.4, 12.5
    for k in range(8):
        W = wall(k)
        z0, z1 = A - r0, A - r1
        h0, h1 = r0 * T8, r1 * T8
        S.poly(M('walnut', '#d8c8ba', dens=0.6), W, [(-h0, TOP, z0), (h0, TOP, z0), (h1, TOP, z1), (-h1, TOP, z1)], (0, -1, 0))
        C = wall(k).at(0, 0, z1)
        # The inner edge: a moulded curb that hides the lamps.
        for prof, m in ((((0.0, TOP), (0.0, TOP + 0.34)), DEEP), (((-0.34, TOP - 0.1), (-0.16, TOP - 0.14), (0.0, TOP)), BRASS)):
            q = r1 * T8
            S.poly(m if m is not DEEP else M('walnut', '#a08a7c', dens=0.6), C, [(-q, prof[0][1], prof[0][0]), (q, prof[0][1], prof[0][0]), (q, prof[-1][1], prof[-1][0]), (-q, prof[-1][1], prof[-1][0])], (0, 0, 1) if m is DEEP else (0, -1, 0.3))
        S.poly(M('plain', '#e9dfcd', 0.9, dens=0.45), C, [(-(r1 + 1.0) * T8, up, -1.0), ((r1 + 1.0) * T8, up, -1.0), (0.001, up, r1), (-0.001, up, r1)], (0, -1, 0))
        P.block(LED, C, -r1 * T8 + 0.3, r1 * T8 - 0.3, TOP + 0.02, TOP + 0.07, -0.5, -0.44, 0.0, 'x', 'y-')
        R.area(C, (0, TOP + 0.12, -0.4), (0, up + 0.6, 1.6), '#ffd9a8', 80, r1 * T8 * 1.8, 0.2)
        # Beams from the curb to the rose.
        a = k * math.pi / 4 + math.pi / 8
    plaster = M('plain', '#eadfca', 0.85, dens=0.5)
    S.lathe(plaster, X(), [(0.0, 12.08), (0.5, 12.1), (0.62, 12.2), (1.3, 12.24), (1.5, 12.32), (1.62, 12.44), (1.62, 12.5)], 0, 0, 0, 40)
    for r in (3.3, 8.6):
        S.lathe(M('plain', '#d9b878', 0.5, dens=0.5), X(), [(r - 0.1, 12.5), (r - 0.06, 12.43), (r, 12.4), (r + 0.06, 12.43), (r + 0.1, 12.5)], 0, 0, 0, 64)
    return dict(room=R, sheets=dict(art='club-art', books='club-books', view='club-view'), floor=('#4a3222', '#2a1012', 7.5), pendant=('#ffe0b4', 1500), exposure=1.5)
