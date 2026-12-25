"""A Hong Kong tea house on a clear morning, one floor above the street (see lit_rooms.py). Before you, teak booths stand
under open casements and a balcony where songbirds hang in their cages; beyond it a lane of hanging signs runs up to the
Peak, and a tram goes by. The sun comes in on your left through panes of coloured glass; on your right the steamers smoke
behind the counter; the stairs come up behind you, between mirrors and strips of red paper with the day's dishes.
"""
import math

from mathutils import Vector

import teahouse_art as art_
from lit_kit import FLOOR_Y, M, X
from lit_parts import blooms, pictures
from lit_rooms import BRASS, Room, cyma, round_, side

A = 18.4                                 # how far the four walls stand from the table
SILL, HEAD, LIGHT0, LIGHT1 = 1.16, 6.2, 6.42, 8.72      # the casements, and the coloured lights over them
BEAM, CEIL = 8.9, 11.6
POST = 6.1                               # the posts stand this far each side of a wall's middle
STREET = -7.4                            # the pavement
LANE = 8.0                               # half the width of the lane that runs away from the middle window
ART = art_.layout()[1]
SKY = art_.SKY
SUN = Vector((0.75, -0.60, -0.29)).normalized()

TEAK = M('timber', '#a4683c', 0.95)
TEAK2 = M('timber', '#8a5230', 0.95)     # mouldings and frames
DARK = M('timber', '#5e3420', 0.9)
JADE = M('glaze', '#3f8f6c')
BOTTLE = M('glaze', '#1f5742', 0.9)
WHITE_TILE = M('glaze', '#fbf4e2')
CREAM = M('plaster', '#fbeac6', 1.0)
MARBLE = M('pale', '#fffaf2')
VINYL = M('plain', '#1f5a43', 0.36)
BAMBOO = M('plain', '#c9994e', 0.6)
BAMBOO2 = M('plain', '#a87434', 0.6)
IRON = M('plain', '#20262a', 0.45, 0.4)
CHINA = M('plain', '#f4f1e6', 0.12)
GREEN = M('plain', '#2c7a58', 0.14)
COPPER = M('plain', '#c8734a', 0.26, 1.0)
LACQUER = M('plain', '#1d100b', 0.16)
MIRROR = M('plain', '#dfe6e2', 0.05, 1.0)
PAINT = M('paint', rough=0.4)
RUBY, EMERALD, COBALT, AMBER, VIOLET, AQUA, CLEAR = '#d01832', '#12905a', '#2356c8', '#f5a11e', '#8a48b4', '#3fb0b4', '#f4f0dc'


pic = pictures(ART)


def teahouse(seed=17):
    R = Room(seed)
    S, P, rnd = R.S, R.P, R.rnd
    F = X()

    # ---------------------------------------------------------------- joinery and tiles

    def tiled(V, x0, x1, y0, y1, z, m, t=0.325):
        """A stretch of small tiles, whole ones from edge to edge."""
        kx, ky = (max(1, round((b - a) / t)) * t / (b - a) for a, b in ((x0, x1), (y0, y1)))
        o = (rnd.randrange(8) * t, rnd.randrange(8) * t)
        P4 = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
        S.poly(m, V, [(x, y, z) for x, y in P4], (0, 0, 1), [((x - x0) * kx + o[0], (y - y0) * ky + o[1]) for x, y in P4], None, [(x - x0, y - y0) for x, y in P4])

    def dado(V, x0, x1, ends=(None, None), top=0.98):
        """Green tiles up to a row of raised flowers, a rounded rail over them."""
        S.bar(BOTTLE, V, [(0.07, FLOOR_Y), (0.07, FLOOR_Y + 0.34)] + round_(0.03, FLOOR_Y + 0.34, 0.04, 0, 90, 3) + [(0.0, FLOOR_Y + 0.38)], x0, x1, 0.0, ends)
        tiled(V, x0, x1, FLOOR_Y + 0.38, top - 0.56, 0.0, JADE)
        n = max(1, round((x1 - x0) / 0.56))
        w = (x1 - x0) / n
        for i in range(n):
            pic(S, V, 'tile', x0 + i * w + 0.008, x0 + (i + 1) * w - 0.008, top - 0.55, top - 0.01, 0.012, 0.16)
        S.quad(BOTTLE, V, (x0, top - 0.56, 0.004), (x1, top - 0.56, 0.004), (x1, top, 0.004), (x0, top, 0.004), None, (0, 0, 1))
        S.bar(BOTTLE, V, [(0.0, top)] + round_(0.02, top + 0.06, 0.06, -90, 90, 5) + [(0.0, top + 0.12)], x0, x1, 0.0, ends)

    def sash(T, w, y0, y1, cols, rows, m=TEAK2):
        """A casement `w` wide on its hinges at T's own x = 0, seen from both sides."""
        s, d = 0.12, 0.085
        for a, b in ((0.0, s), (w - s, w)):
            P.block(m, T, a, b, y0, y1, -d / 2, d / 2, 0.012, 'y', 'y-y+')
        for a, b in ((y0, y0 + s * 1.3), (y1 - s, y1)):
            P.block(m, T, s, w - s, a, b, -d / 2, d / 2, 0.012, 'x', 'x-x+')
        g = 0.024
        for i in range(1, cols):
            x = s + (w - 2 * s) * i / cols
            P.block(m, T, x - g, x + g, y0 + s * 1.3, y1 - s, -g, g, 0, 'y', 'y-y+')
        for j in range(1, rows):
            y = y0 + s * 1.3 + (y1 - y0 - s * 2.3) * j / rows
            P.block(m, T, s, w - s, y - g, y + g, -g, g, 0, 'x', 'x-x+')
        P.ball(BRASS, T, w - 0.06, (y0 + y1) / 2 - 0.2, 0.07, 0.035, 6, 4)

    def glass(V, pts, z, color, k=1.25, gel=False):
        """A piece of coloured glass with the sky behind it, never quite even."""
        n0 = len(P.fin)
        P.poly(M('glow', color, emit=1.0), V, [(x, y, z) for x, y in pts], (0, 0, 1))
        for i in range(n0, len(P.fin)):
            P.fin[i] = (1.0, 0.0, k * rnd.uniform(0.72, 1.12))
        if gel:
            R.gel(V, [(x, y, z) for x, y in pts], tuple(min(1.0, v * 1.05) for v in _rgb(color)))

    def light(V, x0, x1, y0, y1, z, turn=0, gel=False, k=1.25):
        """One coloured light: a rim of small panes, an eight-sided one in the middle with a flower on it."""
        f, d, c = 0.09, 0.40, 0.42
        for a, b, e, g in ((x0, x1, y0, y0 + f), (x0, x1, y1 - f, y1), (x0, x0 + f, y0 + f, y1 - f), (x1 - f, x1, y0 + f, y1 - f)):
            P.block(TEAK2, V, a, b, e, g, z - 0.05, z + 0.05, 0.012, None, 'z-')
        a, b, e, g = x0 + f, x1 - f, y0 + f, y1 - f
        i0, i1, j0, j1 = a + d, b - d, e + d, g - d
        pal = ((RUBY, AMBER, COBALT, EMERALD), (EMERALD, RUBY, AMBER, COBALT), (COBALT, AMBER, RUBY, AQUA))[turn % 3]
        q = lambda u0, u1, v0, v1: [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]
        for u0, u1, v0, v1 in ((a, i0, e, j0), (i1, b, e, j0), (i1, b, j1, g), (a, i0, j1, g)):
            glass(V, q(u0, u1, v0, v1), z, pal[0], k, gel)
        t = (i1 - i0) / 3
        for n in range(3):
            for v0, v1 in ((e, j0), (j1, g)):
                glass(V, q(i0 + n * t, i0 + (n + 1) * t, v0, v1), z, pal[1] if n == 1 else pal[2], k, gel)
        h = (j1 - j0) / 2
        for n in range(2):
            for u0, u1 in ((a, i0), (i1, b)):
                glass(V, q(u0, u1, j0 + n * h, j0 + (n + 1) * h), z, pal[2] if n else pal[1], k, gel)
        for (x, y, sx, sy) in ((i0, j0, 1, 1), (i1, j0, -1, 1), (i1, j1, -1, -1), (i0, j1, 1, -1)):
            glass(V, [(x, y), (x + sx * c, y), (x, y + sy * c)], z, pal[3], k, gel)
        glass(V, [(i0 + c, j0), (i1 - c, j0), (i1, j0 + c), (i1, j1 - c), (i1 - c, j1), (i0 + c, j1), (i0, j1 - c), (i0, j0 + c)], z, CLEAR, k * 0.92, gel)
        # the flower on the clear pane
        cx, cy, r = (i0 + i1) / 2, (j0 + j1) / 2, 0.36
        for n in range(4):
            t0 = math.pi / 4 + n * math.pi / 2
            p = lambda rr, aa: (cx + rr * math.cos(aa), cy + rr * math.sin(aa))
            glass(V, [p(r * 0.2, t0), p(r * 0.72, t0 - 0.5), p(r * 1.12, t0), p(r * 0.72, t0 + 0.5)], z + 0.012, pal[0], k)
            glass(V, [p(r * 0.3, t0 + 0.785), p(r * 0.7, t0 + 0.785 - 0.22), p(r * 0.95, t0 + 0.785), p(r * 0.7, t0 + 0.785 + 0.22)], z + 0.012, EMERALD, k * 0.9)
        glass(V, [(cx + 0.075 * math.cos(math.pi * i / 3), cy + 0.075 * math.sin(math.pi * i / 3)) for i in range(6)], z + 0.016, AMBER, k * 1.3)
        w = 0.022
        lead = M('plain', '#33241a', 0.5)

        def bar(p0, p1):
            dx, dy = p1[0] - p0[0], p1[1] - p0[1]
            l = math.hypot(dx, dy)
            nx, ny = -dy / l * w, dx / l * w
            pts = [(p0[0] + nx, p0[1] + ny), (p0[0] - nx, p0[1] - ny), (p1[0] - nx, p1[1] - ny), (p1[0] + nx, p1[1] + ny)]
            P.poly(lead, V, [(x, y, z + 0.03) for x, y in pts], (0, 0, 1))
            for s, u in ((1, 0), (-1, 2)):
                o, p_ = pts[u], pts[(u + 3) % 4] if u == 0 else pts[1]
                P.poly(lead, V, [(*o, z + 0.03), (*p_, z + 0.03), (*p_, z - 0.02), (*o, z - 0.02)], (nx * s, ny * s, 0))
        for p0, p1 in (((i0, e), (i0, g)), ((i1, e), (i1, g)), ((a, j0), (b, j0)), ((a, j1), (b, j1)), ((i0 + t, e), (i0 + t, j0)), ((i0 + 2 * t, e), (i0 + 2 * t, j0)), ((i0 + t, j1), (i0 + t, g)), ((i0 + 2 * t, j1), (i0 + 2 * t, g)),
                       ((a, j0 + h), (i0, j0 + h)), ((i1, j0 + h), (b, j0 + h)), ((i0 + c, j0), (i0, j0 + c)), ((i1 - c, j0), (i1, j0 + c)), ((i1, j1 - c), (i1 - c, j1)), ((i0, j1 - c), (i0 + c, j1))):
            bar(p0, p1)

    def bay(V, x0, x1, n=4, open_=(1, 2), gel=False, sill=True, dim=1.0):
        """A window between two posts: the dado and its sill, `n` casements of which some stand open, coloured lights above."""
        w = (x1 - x0) / n
        z = -0.16
        if sill:
            dado(V, x0, x1, top=0.86)
            S.block(TEAK, V, x0 - 0.05, x1 + 0.05, 0.98, SILL, -0.42, 0.30, 0.035, 'x', 'y-z-x-x+')
        S.block(TEAK2, V, x0, x1, HEAD, LIGHT0, -0.30, 0.02, 0.03, 'x', 'x-x+z-')
        S.block(TEAK2, V, x0, x1, LIGHT1, BEAM, -0.30, 0.02, 0.03, 'x', 'x-x+z-y+')
        for i in range(n + 1):
            x = x0 + i * w
            a, b = max(x - 0.055, x0), min(x + 0.055, x1)
            P.block(TEAK2, V, a, b, LIGHT0, LIGHT1, z - 0.08, z + 0.10, 0.012, 'y', 'y-y+z-')
            if sill or i in (0, n):
                P.block(TEAK2, V, a, b, SILL if sill else FLOOR_Y, HEAD, z - 0.08, z + 0.05, 0.012, 'y', 'y-y+z-')
        for i in range(n):
            light(V, x0 + i * w + 0.055, x0 + (i + 1) * w - 0.055, LIGHT0, LIGHT1, z, i, gel, 1.25 * dim)
            if not sill:
                continue
            left = i % 2 == 0
            hinge = x0 + i * w + 0.06 if left else x0 + (i + 1) * w - 0.06
            swing = (1.38 if left else -1.38) if i in open_ else 0.0            # they open outward
            T = V.at(hinge, 0, z, yaw=(swing if left else swing + math.pi))
            sash(T, w - 0.12, SILL + 0.02, HEAD - 0.02, 2, 3)

    def post(V, x, deep=0.42, w=0.31, brackets=(-1, 1)):
        """A teak post on a tiled foot, a stepped bracket under the beam on either side."""
        S.block(BOTTLE, V, x - w - 0.05, x + w + 0.05, FLOOR_Y, FLOOR_Y + 0.9, -0.3, deep + 0.05, 0.03, 'y', 'y-z-')
        S.block(TEAK, V, x - w, x + w, FLOOR_Y + 0.9, BEAM, -0.3, deep, 0.045, 'y', 'y-y+z-')
        for s in brackets:
            step = lambda x0, x1, y0, y1: P.block(TEAK2, V, *sorted((x + s * (w + x0), x + s * (w + x1))), y0, y1, 0.10, 0.22, 0.014, None, 'z-')
            b = BEAM - 0.02
            step(0.0, 1.5, b - 0.10, b)
            step(0.0, 0.09, b - 1.25, b - 0.10)
            for x0, x1, y0, y1 in ((1.41, 1.5, b - 0.42, b - 0.10), (1.04, 1.41, b - 0.42, b - 0.33), (1.04, 1.13, b - 0.33, b - 0.20), (0.62, 0.71, b - 0.66, b - 0.10), (0.24, 0.62, b - 0.66, b - 0.57), (0.24, 0.33, b - 0.57, b - 0.28),
                                   (0.33, 0.50, b - 0.37, b - 0.28), (0.09, 0.42, b - 0.96, b - 0.87), (0.33, 0.42, b - 0.87, b - 0.75), (0.09, 0.24, b - 1.25, b - 1.16), (0.71, 1.04, b - 0.27, b - 0.20)):
                step(x0, x1, y0, y1)

    def crown(V):
        """The beam round the room, a plaster frieze and a cornice under the ceiling."""
        prof = ([(0.0, BEAM), (0.50, BEAM), (0.50, BEAM + 0.08)] + round_(0.50, BEAM + 0.13, 0.05, -90, 90, 4) + [(0.46, BEAM + 0.20), (0.46, BEAM + 0.56)] + cyma(0.46, BEAM + 0.56, 0.14, 0.16, 6) + [(0.60, BEAM + 0.80), (0.10, BEAM + 0.84)])
        S.bar(TEAK, V, prof, -A, A, 0.0, (1.0, 1.0))
        S.bar(CREAM, V, [(0.10, BEAM + 0.84), (0.10, 10.62)], -A, A, 0.0, (1.0, 1.0))
        S.bar(CREAM, V, [(0.10, 10.62), (0.22, 10.62), (0.22, 10.72)] + cyma(0.22, 10.72, 0.62, 0.62, 9) + [(0.90, 11.36), (0.90, 11.5), (1.0, 11.5), (1.0, CEIL)], -A, A, 0.0, (1.0, 1.0))
        n = 21
        for i in range(1, n):                                                # small consoles along the frieze
            x = -A + 2 * A * i / n
            P.block(TEAK2, V, x - 0.07, x + 0.07, BEAM + 0.86, 10.60, 0.10, 0.20, 0.02, 'y', 'z-y-y+')

    # ---------------------------------------------------------------- the booths

    def steamer(T, x, y, z, r=0.42, n=2, lid=True, seg=14):
        """Bamboo baskets one on the other; an open one shows what is in it."""
        for i in range(n):
            y0 = y + i * 0.235
            P.lathe(BAMBOO, T, [(r * 0.96, 0.0), (r, 0.02), (r, 0.20), (r * 0.94, 0.22)], x, y0, z, seg, hard=40)
            for h in (0.045, 0.165):
                P.lathe(BAMBOO2, T, [(r * 1.004, h - 0.016), (r * 1.03, h), (r * 1.004, h + 0.016)], x, y0, z, seg)
        top = y + n * 0.235
        if lid:
            P.lathe(BAMBOO, T, [(r * 1.02, -0.02), (r * 1.03, 0.05), (r * 0.8, 0.10), (r * 0.3, 0.14), (0.0, 0.145)], x, top, z, seg, hard=60)
            P.tube(BAMBOO2, T, [(x - 0.10, top + 0.12, z), (x - 0.06, top + 0.20, z), (x + 0.06, top + 0.20, z), (x + 0.10, top + 0.12, z)], 0.018, 5)
        else:
            P.lathe(M('plain', '#e9dfc4', 0.9), T, [(0.0, -0.10), (r * 0.93, -0.10)][::-1], x, top, z, seg)
            c = rnd.choice(('#f5ece6', '#f0c84a', '#f7f3ea'))
            for i in range(4 if c != '#f7f3ea' else 3):
                a = 2 * math.pi * i / (4 if c != '#f7f3ea' else 3) + 0.4
                P.lathe(M('plain', c, 0.45), T, [(0.11, 0.0), (0.135, 0.05), (0.10, 0.11), (0.035, 0.145), (0.0, 0.13)], x + r * 0.45 * math.cos(a), top - 0.095, z + r * 0.45 * math.sin(a), 8, hard=70)
        return top

    def teapot(T, x, y, z, k=1.0, yaw=0.0, m=CHINA, band=GREEN):
        Q = T.at(x, y, z, yaw=yaw, scale=k)
        P.lathe(m, Q, [(0.0, 0.0), (0.13, 0.0), (0.15, 0.02), (0.22, 0.10), (0.25, 0.20), (0.22, 0.31), (0.13, 0.37)], seg=14, hard=60)
        P.lathe(band, Q, [(0.236, 0.255), (0.234, 0.275), (0.222, 0.30)], seg=14)
        P.lathe(m, Q, [(0.135, 0.365), (0.12, 0.40), (0.04, 0.43), (0.025, 0.45), (0.045, 0.475), (0.0, 0.50)], seg=12, hard=60)
        P.tube(m, Q, [(0.21, 0.12, 0), (0.31, 0.19, 0), (0.35, 0.29, 0), (0.41, 0.36, 0)], 0.036, 6)
        P.tube(m, Q, [(-0.21, 0.28, 0), (-0.33, 0.31, 0), (-0.38, 0.21, 0), (-0.32, 0.11, 0), (-0.21, 0.10, 0)], 0.024, 5)

    def cup(T, x, y, z, tea=True):
        P.lathe(CHINA, T, [(0.045, 0.0), (0.055, 0.02), (0.10, 0.07), (0.115, 0.12), (0.105, 0.12), (0.095, 0.085)], x, y, z, 9, hard=60)
        if tea:
            P.lathe(M('plain', '#9a5a1c', 0.08), T, [(0.0, 0.092), (0.097, 0.092)][::-1], x, y, z, 9)

    def laid(T, w, d, y, kind):
        """What stands on a table `w` across and `d` deep whose top is at `y`."""
        g = rnd.uniform
        if kind % 4 == 0:
            steamer(T, -0.18, y, d * 0.36, 0.38, 3, True)
            steamer(T, 0.30, y, d * 0.62, 0.36, 1, False)
            teapot(T, 0.32, y, d * 0.24, 1.0, 2.3)
            R.steam(T, (0.30, y + 0.2, d * 0.62), 1.5, 0.40, 0.7)
        elif kind % 4 == 1:
            teapot(T, -0.22, y, d * 0.50, 1.05, 0.7)
            steamer(T, 0.26, y, d * 0.34, 0.36, 2, True)
            pic(P, T.at(0.0, y + 0.012, d * 0.74, yaw=0.3, pitch=-math.pi / 2), 'paper', -0.34, 0.34, -0.42, 0.42)
        elif kind % 4 == 2:
            P.lathe(M('plain', '#2f6ea0', 0.14), T, [(0.0, 0.0), (0.07, 0.0), (0.12, 0.10), (0.11, 0.22), (0.05, 0.31), (0.06, 0.40), (0.075, 0.41)], 0.0, y, d * 0.22, 10)
            blooms(R, T, 0.0, y + 0.52, d * 0.22, 0.13, 9, ('#e4536a', '#f2b63c', '#f6efe0'), 0.05, '#3d6a34', fine=(5, 3))
            teapot(T, 0.24, y, d * 0.46, 1.0, -0.6)
        else:
            steamer(T, 0.0, y, d * 0.42, 0.40, 2, False)
            R.steam(T, (0.0, y + 0.45, d * 0.42), 1.6, 0.45, 0.8)
            teapot(T, -0.34, y, d * 0.70, 1.0, 1.9)
        for sx, zz in ((-1, 0.30), (1, 0.78), (1, 0.16), (-1, 0.88)):
            if g(0, 1) < 0.8:
                cup(T, sx * (w / 2 - 0.2), y, d * zz)
        for sx in (-1, 1):
            Q = T.at(sx * (w / 2 - 0.36), y + 0.012, d * 0.55, yaw=math.pi / 2 + g(-0.1, 0.1))
            for o in (-0.016, 0.02):
                P.block(M('plain', '#f0e6cc', 0.4), Q, -0.27, 0.27, -0.01, 0.01, o - 0.009, o + 0.009, 0, 'x', 'y-')

    SEAT, TABLE, BACK, DEEP_ = FLOOR_Y + 0.92, 0.02, 2.02, 2.72        # heights, and how far a booth comes out of the wall

    def back(V, x, faces=(-1, 1)):
        """A booth's back, seen from both sides: panels below, a lattice above, a rail that curls over at its end."""
        t = 0.10
        for y0, y1 in ((FLOOR_Y, 0.10),):
            S.block(TEAK, V, x - t / 2, x + t / 2, y0, y1, 0.03, DEEP_ - 0.12, 0.012, 'z', 'y-z-y+')
        for s in (-1, 1):                                                     # raised panels on either side
            T = V.at(x + s * t / 2, 0, 0, yaw=s * math.pi / 2)
            for a, b in ((0.16, 1.24), (1.36, 2.46)):
                a, b = (-b, -a) if s > 0 else (a, b)
                S.frame(TEAK2, T, a, b, SEAT + 0.5, 0.02, [(0.0, 0.0), (0.0, 0.025), (0.05, 0.035), (0.10, 0.008)])
        P.block(TEAK2, V, x - 0.09, x + 0.09, 0.10, 0.22, 0.02, DEEP_ - 0.10, 0.02, 'z', 'z-')
        P.block(TEAK2, V, x - 0.09, x + 0.09, 1.54, 1.66, 0.02, DEEP_ - 0.10, 0.02, 'z', 'z-')
        T = V.at(x, 0, 0, yaw=math.pi / 2)                                    # its own x runs back toward the wall
        z0, z1 = -(DEEP_ - 0.12), -0.04
        g = 0.032
        n = 5
        for i in range(n + 1):
            q = z0 + (z1 - z0) * i / n
            P.block(TEAK2, T, q - g, q + g, 0.22, 1.54, -g, g, 0, 'y', 'y-y+')
        for i in range(n):                                                    # a turned square in every second light, bars between
            a, b = z0 + (z1 - z0) * i / n + g, z0 + (z1 - z0) * (i + 1) / n - g
            c, m = (a + b) / 2, 0.88
            for y in (0.55, 1.21) if i % 2 else (0.40, 0.64, 1.12, 1.36):
                P.block(TEAK2, T, a, b, y - g, y + g, -g, g, 0, 'x', 'x-x+')
            if i % 2 == 0:
                h = (b - a) / 2
                Q = [(c, m - h), (c + h, m), (c, m + h), (c - h, m)]
                for j in range(4):
                    p0, p1 = Q[j], Q[(j + 1) % 4]
                    U = T.at((p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2, 0, roll=math.atan2(p1[1] - p0[1], p1[0] - p0[0]))
                    l = math.dist(p0, p1) / 2
                    P.block(TEAK2, U, -l, l, -g * 0.8, g * 0.8, -g, g, 0, 'x', 'x-x+')
        # the end post, turned at the top
        P.block(TEAK, V, x - 0.11, x + 0.11, FLOOR_Y, 1.74, DEEP_ - 0.20, DEEP_, 0.025, 'y', 'y-')
        P.lathe(TEAK2, V, [(0.10, 0.0), (0.12, 0.03), (0.05, 0.08), (0.11, 0.16), (0.12, 0.22), (0.08, 0.30), (0.0, 0.33)], x, 1.74, DEEP_ - 0.10, 10, hard=60)

    def bench(V, x, d):
        """The seat that leans on the back at `x` and looks along `d`."""
        a, b = sorted((x + d * 0.05, x + d * 1.02))
        P.block(TEAK2, V, a, b, FLOOR_Y + 0.10, SEAT - 0.10, 0.06, DEEP_ - 0.10, 0.02, 'z', 'y-z-y+' + ('x-' if d > 0 else 'x+'))
        S.block(VINYL, V, a, b, SEAT - 0.10, SEAT + 0.10, 0.03, DEEP_ - 0.06, 0.07, 'z', 'y-z-' + ('x-' if d > 0 else 'x+'))
        a, b = sorted((x + d * 0.05, x + d * 0.20))
        S.block(VINYL, V, a, b, SEAT + 0.12, 0.02, 0.10, DEEP_ - 0.26, 0.06, 'z', 'y-z-' + ('x-' if d > 0 else 'x+'))

    def table(V, x, kind, w=1.46):
        T = V.at(x, 0, 0.02)
        S.block(MARBLE, T, -w / 2, w / 2, TABLE - 0.09, TABLE, 0.0, DEEP_ - 0.24, 0.02, 'z', 'z-')
        P.block(TEAK2, T, -w / 2 - 0.035, w / 2 + 0.035, TABLE - 0.24, TABLE - 0.085, 0.0, DEEP_ - 0.20, 0.02, 'z', 'z-y+')
        P.lathe(IRON, T, [(0.42, 0.0), (0.42, 0.04), (0.16, 0.10), (0.07, 0.20), (0.06, 0.9), (0.10, 1.2), (0.20, 1.36)], 0, FLOOR_Y, DEEP_ * 0.62, 12)
        laid(T, w, DEEP_ - 0.3, TABLE, kind)

    def booths(V, x0, x1, n, start=0):
        w = (x1 - x0) / n
        for i in range(n + 1):
            back(V, x0 + i * w)
            if i < n:
                bench(V, x0 + i * w, 1)
                table(V, x0 + (i + 0.5) * w, start + i)
            if i:
                bench(V, x0 + i * w, -1)

    # ---------------------------------------------------------------- the four walls

    inner, outer = POST + 0.31, A - 0.36

    def front():
        V = side(0, A)
        bay(V, -outer, -inner)
        bay(V, inner, outer)
        bay(V, -POST + 0.31, POST - 0.31, sill=False)
        for x in (-POST, POST):
            post(V, x)
        crown(V)
        booths(V, -15.05, -6.62, 2, 0)
        booths(V, 6.62, 15.05, 2, 2)
        balcony(V)

    def cage(V, x, y, z, k=1.0, bird='#f0b428', beat=5.0):
        """A songbird in a cage of split bamboo, hung by its hook."""
        with R.moving(kind='swing', at=tuple(round(v, 3) for v in V((x, y + 1.62 * k, z))), axis=(1, 0, 0.35), amp=0.035, beat=beat):
            T = V.at(x, y, z, scale=k)
            r, n = 0.52, 20
            wall = [(1.0, 0.0), (1.0, 0.62), (0.93, 0.84), (0.72, 1.02), (0.42, 1.13), (0.10, 1.17)]
            for i in range(n):
                a = 2 * math.pi * i / n
                P.tube(BAMBOO, T, [(r * q * math.cos(a), h, r * q * math.sin(a)) for q, h in wall], 0.011, 3)
            for q, h, m in ((1.015, 0.0, BAMBOO2), (1.0, 0.34, BAMBOO), (1.0, 0.62, BAMBOO2)):
                P.tube(m, T, [(r * q * math.cos(a), h, r * q * math.sin(a)) for a in (2 * math.pi * i / 16 for i in range(16))], 0.022, 5, closed=True)
            P.lathe(BAMBOO2, T, [(0.0, -0.06), (r * 1.06, -0.06), (r * 1.08, -0.02), (r * 1.06, 0.02), (0.0, 0.02)], seg=16)
            P.lathe(BRASS, T, [(0.10, 1.15), (0.11, 1.20), (0.04, 1.26), (0.03, 1.34), (0.0, 1.35)], seg=8)
            P.tube(BRASS, T, [(0, 1.32, 0), (0, 1.45, 0), (0.07, 1.52, 0), (0.07, 1.60, 0), (0.0, 1.66, 0), (-0.06, 1.60, 0)], 0.017, 5)
            P.tube(BAMBOO2, T, [(-r * 0.95, 0.36, 0), (r * 0.95, 0.36, 0)], 0.018, 5)
            for s in (-1, 1):                                                  # blue and white cups for seed and water
                P.lathe(CHINA, T, [(0.04, 0.0), (0.075, 0.03), (0.075, 0.10)], s * r * 0.8, 0.40, 0.14, 7)
            B = T.at(0.05, 0.50, 0, yaw=0.5)                                   # the bird: body, head, tail, bill
            c = M('plain', bird, 0.7)
            P.ball(c, B.at(0, 0, 0, roll=0.55), 0, 0, 0, 0.10, 8, 6, 1.35)
            P.ball(c, B, 0.085, 0.14, 0, 0.068, 8, 6)
            P.poly(c, B, [(-0.07, -0.05, 0.03), (-0.07, -0.05, -0.03), (-0.30, -0.16, -0.02), (-0.30, -0.16, 0.02)], (-0.3, 1, 0))
            P.lathe(M('plain', '#c8502a', 0.5), B.at(0.145, 0.14, 0, roll=-1.5), [(0.022, 0.0), (0.0, 0.07)], seg=5)
            for s in (-1, 1):
                P.ball(M('plain', '#120c08', 0.2), B, 0.115, 0.158, s * 0.052, 0.013, 5, 3)

    def shrub(T, r, n, color, leaf='#3f7a3c', y=0.0):
        """A round bush in fruit or flower."""
        blooms(R, T, 0, y, 0, r, n, color if isinstance(color, tuple) else (color,), 0.075, leaf, 0.95, fine=(6, 4))
        for i in range(n * 4):
            a, b = rnd.uniform(0, 6.283), rnd.uniform(-0.75, 1.35)
            d = Vector((math.cos(a) * math.cos(b), math.sin(b), math.sin(a) * math.cos(b)))
            p = Vector((0, y, 0)) + d * r * rnd.uniform(0.55, 1.05)
            u = d.cross(Vector((0, 1, 0.1))).normalized()
            L = rnd.uniform(0.15, 0.24)
            g = rnd.uniform(0.7, 1.25)
            tip = p + (d * 0.5 + u * rnd.choice((-1, 1)) * 0.8 + Vector((0, rnd.uniform(-0.2, 0.5), 0))).normalized() * L
            side_ = (tip - p).cross(d).normalized() * L * 0.24
            m_ = (p + tip) / 2
            P.poly(M('leaf', tuple(v * g for v in _rgb(leaf)), 0.42), T, [tuple(p), tuple(m_ + side_), tuple(tip), tuple(m_ - side_)], tuple(d + Vector((0, 0.4, 0))))

    def balcony(V):
        """The middle bay is open to the floor: folded doors, an iron rail, plants, and four cages on a pole."""
        w = POST - 0.31
        for s in (-1, 1):
            for i, a in enumerate((1.42, 1.62)):                               # two leaves a side, folded against each other
                T = V.at(s * (w - 0.10 - i * 0.12), 0, -0.24, yaw=(math.pi / 2 + (0.10 if i else 0.04) * -s))
                sash(T, 1.62, FLOOR_Y + 0.02, HEAD - 0.02, 2, 5)
                P.block(TEAK, T, 0.12, 1.50, FLOOR_Y + 0.14, FLOOR_Y + 1.5, -0.03, 0.03, 0.0, 'x', '')
        deep = -3.55
        S.quad(M('glaze', '#c9b48c'), V, (-w - 1.0, FLOOR_Y - 0.06, -0.1), (w + 1.0, FLOOR_Y - 0.06, -0.1), (w + 1.0, FLOOR_Y - 0.06, deep), (-w - 1.0, FLOOR_Y - 0.06, deep), 'x', (0, 1, 0))
        S.block(TEAK2, V, -w, w, FLOOR_Y - 0.10, FLOOR_Y + 0.03, -0.42, -0.02, 0.02, 'x', 'y-x-x+')
        rail(V, -w - 0.8, w + 0.8, deep + 0.12)
        P.tube(BAMBOO, V, [(-w - 0.4, 6.02, -1.75), (w + 0.4, 6.02, -1.75)], 0.06, 8)
        for i in range(8):
            P.tube(BAMBOO2, V, [(-w + 0.4 + i * 1.6, 6.02, -1.75), (-w + 0.46 + i * 1.6, 6.02, -1.75)], 0.068, 8)
        for x, drop, k, c, b in ((-4.1, 0.0, 1.0, '#f2b62a', 5.2), (-1.75, 0.42, 1.08, '#4c8f5a', 6.1), (1.35, 0.05, 1.0, '#c8d86a', 4.7), (3.85, 0.36, 1.12, '#d8703a', 5.7)):
            if drop:
                P.tube(BRASS, V, [(x, 6.02, -1.75), (x, 6.02 - drop + 0.02, -1.75)], 0.012, 4)
            cage(V, x, 6.02 - drop - 1.64 * k, -1.75, k, c, b)
        for x, z, k in ((-4.9, -2.7, 1.0), (4.9, -2.7, 1.0)):                  # kumquats, for luck
            T = V.at(x, FLOOR_Y, z, scale=k)
            P.lathe(M('plain', '#2a5f94', 0.14), T, [(0.0, 0.0), (0.36, 0.0), (0.40, 0.04), (0.55, 0.50), (0.58, 0.80), (0.64, 0.86), (0.60, 0.90), (0.0, 0.84)], seg=16)
            P.tube(M('plain', '#5a4028', 0.9), T, [(0, 0.8, 0), (0.05, 1.3, 0.03), (0, 1.7, 0)], 0.055, 6)
            shrub(T, 0.78, 46, ('#f2921c', '#f6a62c', '#ec7d14'), '#2f6a36', 2.15)
        for x, c in ((-2.9, ('#e0527a', '#f2a0b8')), (2.7, ('#d8302c', '#f05a3c')), (0.2, ('#f5efdf', '#f2d8e0'))):
            T = V.at(x, FLOOR_Y, -3.0)
            P.lathe(M('plain', '#b8623c', 0.8), T, [(0.0, 0.0), (0.24, 0.0), (0.34, 0.46), (0.38, 0.48), (0.36, 0.56), (0.0, 0.50)], seg=12)
            shrub(T, 0.44, 24, c, '#4a7c3a', 0.86)

    def rail(V, x0, x1, z):
        """Wrought iron: scrolls between the bars."""
        y0, y1 = FLOOR_Y, FLOOR_Y + 2.05
        for y, r in ((y0 + 0.12, 0.035), (y1 - 0.34, 0.03), (y1, 0.055)):
            P.tube(IRON, V, [(x0, y, z), (x1, y, z)], r, 6)
        n = round((x1 - x0) / 0.92)
        w = (x1 - x0) / n
        for i in range(n + 1):
            x = x0 + i * w
            P.tube(IRON, V, [(x, y0, z), (x, y1, z)], 0.03, 5)
            if i == n:
                break
            c = x + w / 2
            P.ball(IRON, V, c, y1 - 0.17, z, 0.09, 8, 5)
            for s in (-1, 1):
                for v in (-1, 1):
                    m = (y0 + 0.12 + y1 - 0.34) / 2
                    pts = []
                    for q in range(12):
                        t = q / 11
                        a, rr = 4.9 * t, 0.22 * (1 - 0.78 * t)
                        pts.append((c + s * (0.235 - rr * math.cos(a)), m + v * (0.60 - 0.36 * (1 - math.exp(-3 * t)) + rr * math.sin(a) * 0.9 - 0.22), z))
                    P.tube(IRON, V, pts, 0.017, 4)
                P.tube(IRON, V, [(c + s * 0.02, y0 + 0.12, z), (c + s * 0.02, y1 - 0.34, z)], 0.012, 3)

    def left():
        V = side(2, A)
        for x0, x1 in ((-outer, -inner), (-inner + 0.62, inner - 0.62), (inner, outer)):
            bay(V, x0, x1, gel=True, dim=1.25)
        for x in (-POST, POST):
            post(V, x)
        crown(V)
        booths(V, -2.3, 15.0, 4, 1)
        sideboard(V.at(-9.4, 0, 0))

    def sideboard(V):
        """Between the last booth and the corner: a chest with a wireless on it, a clock and a jar of blossom."""
        S.block(TEAK, V, -3.3, 3.3, FLOOR_Y + 0.42, 0.42, 0.12, 1.62, 0.03, 'x', 'z-')
        S.block(MARBLE, V, -3.42, 3.42, 0.42, 0.54, 0.05, 1.72, 0.03, 'x', 'z-y-')
        for i in range(4):
            a = -3.3 + 0.12 + i * 1.625
            S.frame(TEAK2, V, a, a + 1.5, FLOOR_Y + 0.56, 0.30, [(0.0, 1.62), (0.0, 1.655), (0.07, 1.665), (0.13, 1.628)])
            P.lathe(BRASS, V.at(a + (1.3 if i % 2 == 0 else 0.2), -0.45, 1.62, pitch=math.pi / 2), [(0.05, 0.0), (0.03, 0.05), (0.05, 0.09), (0.0, 0.11)], seg=8)
        for x in (-3.1, 3.1):
            for z in (0.3, 1.45):
                P.lathe(DARK, V, [(0.07, 0.0), (0.10, 0.20), (0.13, 0.42)], x, FLOOR_Y, z, 8)
        # the wireless
        W_ = V.at(-1.75, 0.54, 0.85, yaw=0.12)
        S.block(DARK, W_, -0.95, 0.95, 0.0, 1.08, -0.42, 0.42, 0.10, 'x', 'y-')
        P.block(M('cloth', '#c9a868'), W_, -0.80, 0.18, 0.14, 0.92, 0.40, 0.43, 0.02, 'x', 'z-')
        P.block(M('glow', '#ffcf86', emit=1.3), W_, 0.30, 0.82, 0.56, 0.90, 0.41, 0.43, 0.0, 'x', 'z-')
        for x in (0.40, 0.72):
            P.lathe(BRASS, W_.at(x, 0.30, 0.42, pitch=math.pi / 2), [(0.09, 0.0), (0.08, 0.07), (0.0, 0.08)], seg=10)
        # a blue jar with a branch of peach blossom, and a clock under glass between them
        blue = M('plain', '#2c5f9c', 0.12)
        x, z = 1.75, 0.85
        P.lathe(DARK, V, [(0.40, 0.0), (0.44, 0.04), (0.36, 0.10), (0.0, 0.10)], x, 0.54, z, 14)
        P.lathe(CHINA, V, [(0.0, 0.0), (0.24, 0.0), (0.27, 0.03), (0.40, 0.42), (0.46, 0.74), (0.40, 0.98), (0.22, 1.10), (0.20, 1.22), (0.27, 1.30), (0.23, 1.30), (0.16, 1.2)], x, 0.64, z, 20, hard=60)
        for h, r in ((0.08, 0.292), (0.16, 0.318), (0.90, 0.432), (1.12, 0.215)):
            P.lathe(blue, V, [(r - 0.004, h - 0.02), (r + 0.004, h), (r - 0.004, h + 0.02)], x, 0.64, z, 20)
        for i in range(6):
            a = math.pi * i / 3 + 0.25
            r = 0.452
            blooms(R, V, x + r * math.cos(a), 0.64 + 0.60, z + r * math.sin(a), 0.07, 6, ('#2c5f9c', '#4478b4'), 0.045, None, 0.9, fine=(5, 3))
        twig = M('plain', '#4c3526', 0.9)
        for i in range(6):
            a, h = i * 1.05 + 0.3, rnd.uniform(1.3, 2.1)
            pts = [(x, 1.8, z), (x + 0.22 * math.cos(a), 2.2 + 0.2 * h, z + 0.16 * math.sin(a)), (x + 0.58 * math.cos(a + 0.4), 2.0 + 0.72 * h, z + 0.28 * math.sin(a + 0.4)), (x + 0.86 * math.cos(a + 0.5) * h / 1.7, 2.0 + h, z + 0.36 * math.sin(a + 0.5))]
            P.tube(twig, V, pts, 0.026, 5)
            for j in range(9):
                t = 0.35 + 0.65 * j / 8
                k = min(2, int(t * 3))
                f = t * 3 - k
                q = Vector(pts[k]).lerp(Vector(pts[k + 1]), f) + Vector((rnd.uniform(-0.09, 0.09), rnd.uniform(-0.06, 0.10), rnd.uniform(-0.09, 0.09)))
                blooms(R, V, *q, 0.05, 3, ('#f29ab4', '#f7c4d2', '#e8648c'), 0.062, None, 0.9, fine=(5, 3))
        T = V.at(0.05, 0.54, 0.80)
        S.block(DARK, T, -0.42, 0.42, 0.0, 0.14, -0.26, 0.26, 0.03, 'x', 'y-')
        S.block(TEAK2, T, -0.34, 0.34, 0.14, 0.92, -0.20, 0.20, 0.04, 'y', 'y-')
        P.run(TEAK2, T, [(0.0, 0.92), (0.05, 0.94), (0.05, 1.0), (0.0, 1.03)], [(-0.34, 0.20), (0.34, 0.20)], ends=(None, None))
        P.lathe(BRASS, T.at(0, 0.60, 0.20, pitch=math.pi / 2), [(0.27, 0.0), (0.27, 0.03), (0.23, 0.04), (0.22, 0.02)], seg=20)
        u0, v0, u1, v1 = ART['clock']
        circle = [(math.cos(2 * math.pi * i / 20), math.sin(2 * math.pi * i / 20)) for i in range(20)]
        P.poly(M('art', rough=0.3), T, [(0.23 * a, 0.60 + 0.23 * b, 0.225) for a, b in circle], (0, 0, 1), [((u0 + u1) / 2 + (u1 - u0) * 0.497 * a, (v0 + v1) / 2 + (v1 - v0) * 0.497 * b) for a, b in circle])

    def right():
        """The counter: steamers over the hob, tins of tea, drawers, and the house's name in gold."""
        V = side(6, A)
        wall_(V, -A, A)
        crown(V)
        for x in (-POST - 4.3, POST + 4.3):
            post(V, x, 0.34)
        # the hob behind, in white tiles, five towers of steamers on it
        S.block(WHITE_TILE, V, -8.3, 8.3, FLOOR_Y, 0.10, 0.0, 1.42, 0.02, 'x', 'y-z-y+')
        S.block(M('plain', '#b9b4a6', 0.28, 1.0), V, -8.4, 8.4, 0.10, 0.20, 0.0, 1.50, 0.03, 'x', 'z-y-')
        for i, (x, n) in enumerate(((-7.2, 5), (-5.9, 7), (-4.55, 4), (4.7, 6), (6.05, 7), (7.35, 4))):
            P.lathe(COPPER, V, [(0.62, 0.0), (0.66, 0.05), (0.66, 0.20), (0.56, 0.24)], x, 0.20, 0.74, 16)
            top = steamer(V, x, 0.44, 0.74, 0.54, n, i % 3 != 1, 16)
            if i % 3 == 1:
                R.steam(V, (x, top, 0.74), 2.6, 0.85, 1.15)
            elif i % 3 == 0:
                R.steam(V, (x + 0.3, top - 0.1, 0.9), 1.7, 0.55, 0.6)
        # kettles for the tea master
        for x, k in ((-2.6, 1.0), (-1.3, 0.9)):
            T = V.at(x, 0.20, 0.72, scale=1.6 * k)
            P.lathe(COPPER, T, [(0.0, 0.0), (0.24, 0.0), (0.29, 0.05), (0.31, 0.20), (0.25, 0.36), (0.13, 0.42), (0.13, 0.45), (0.05, 0.49), (0.03, 0.54), (0.05, 0.57), (0.0, 0.60)], seg=16, hard=50)
            P.tube(COPPER, T, [(0.27, 0.12, 0), (0.42, 0.24, 0), (0.50, 0.42, 0)], 0.045, 7)
            P.tube(BRASS, T, [(-0.20, 0.38, 0), (-0.18, 0.62, 0), (0.0, 0.70, 0), (0.18, 0.62, 0), (0.20, 0.38, 0)], 0.020, 6)
        R.steam(V, (-1.75, 1.0, 0.72), 1.5, 0.4, 0.7)
        # a glass case of buns and tarts
        T = V.at(1.6, 0.20, 0.72)
        for x in (-1.5, 1.5):
            for z in (-0.5, 0.5):
                P.block(BRASS, T, x - 0.025, x + 0.025, 0.0, 1.5, z - 0.025, z + 0.025, 0, 'y', 'y-')
        for y in (0.02, 0.72):
            P.block(MARBLE, T, -1.5, 1.5, y, y + 0.05, -0.5, 0.5, 0.0, 'x', '')
        P.block(TEAK2, T, -1.6, 1.6, 1.5, 1.6, -0.6, 0.6, 0.03, 'x', '')
        for y in (0.07, 0.77):
            for i in range(9):
                for j in range(2):
                    x, z = -1.25 + i * 0.31, -0.12 + j * 0.34
                    if y < 0.5:
                        P.lathe(M('plain', '#c98a3a', 0.6), T, [(0.09, 0.0), (0.14, 0.07), (0.125, 0.08)], x, y, z, 8)
                        P.lathe(M('plain', '#f6c93a', 0.25), T, [(0.0, 0.068), (0.126, 0.066)][::-1], x, y, z, 8)
                    else:
                        P.lathe(M('plain', ('#d9883c', '#f3e6d2')[i % 2], 0.45), T, [(0.13, 0.0), (0.145, 0.05), (0.10, 0.12), (0.0, 0.145)], x, y, z, 8, hard=70)
        R.lamp(T, (0, 1.42, 0.1), '#ffd9a0', 22, 0.2)
        # shelves of tea in tins
        for y in (2.62, 4.02):
            S.block(TEAK, V, -8.3, 8.3, y - 0.10, y, 0.0, 0.92, 0.02, 'x', 'z-')
            for x in range(-8, 9, 4):
                P.block(TEAK2, V, x - 0.05, x + 0.05, y - 0.62, y - 0.10, 0.0, 0.70, 0.015, 'y', 'z-y+')
        tins(V, -8.0, 8.0, 2.62, 0.46)
        tins(V, -8.0, 8.0, 4.02, 0.46, True)
        # the board
        S.block(LACQUER, V, -4.45, 4.45, 5.95, 8.05, 0.0, 0.30, 0.05, 'x', 'z-')
        c = S.face(LACQUER, V, [(-4.36, 6.04), (4.36, 6.04), (4.36, 7.96), (-4.36, 7.96)], 0.304)
        R.paint(V, c, ART['board'], -4.3, 4.3, 6.0, 8.0, 0.306, m=PAINT)
        S.frame(BRASS, V, -4.55, 4.55, 5.85, 8.15, [(0.0, 0.0), (0.0, 0.30), (0.05, 0.36), (0.12, 0.34), (0.15, 0.30)])
        for s in (-1, 1):                                                      # red silk tied over its corners
            blooms(R, V, s * 4.5, 8.1, 0.36, 0.26, 16, ('#b81c18', '#d02a20'), 0.11, None, 0.9, fine=(6, 4))
            for j in range(3):
                P.tube(M('plain', '#b81c18', 0.6), V, [(s * (4.5 + 0.08 * j), 8.0, 0.36), (s * (4.62 + 0.10 * j), 7.2, 0.40), (s * (4.56 + 0.13 * j), 6.3 - 0.3 * j, 0.36)], 0.045, 5)
        R.area(V, (0, 5.75, 1.5), (0, 7.0, 0.2), '#ffd9a0', 60, 7.0, 0.1)
        # the counter in front
        T = V.at(0, 0, 0)
        S.block(TEAK, T, -8.9, 8.9, FLOOR_Y + 0.14, 0.24, 2.60, 3.62, 0.03, 'x', 'z-y+')
        S.block(BOTTLE, T, -8.84, 8.84, FLOOR_Y, FLOOR_Y + 0.14, 2.62, 3.56, 0.0, 'x', 'z-y+y-')
        S.block(MARBLE, T, -9.05, 9.05, 0.24, 0.40, 2.45, 3.80, 0.045, 'x', '')
        n = 9
        for i in range(n):
            a = -8.7 + i * 17.4 / n
            b = a + 17.4 / n
            S.frame(TEAK2, T, a + 0.10, b - 0.10, FLOOR_Y + 0.30, 0.12, [(0.0, 3.62), (0.0, 3.68), (0.06, 3.70), (0.14, 3.63)])
            tiled(T, a + 0.24, b - 0.24, FLOOR_Y + 0.44, -0.02, 3.632, JADE)
        # on it: trays, a till, a stack of cards, a bell, the order pad
        for x, k in ((-6.4, 0), (-3.6, 3), (5.2, 0)):
            steamer(T, x, 0.40, 3.1, 0.44, 2, False)
            steamer(T, x + 1.0, 0.40, 3.2, 0.44, 1, k == 0)
        teapot(T, -0.6, 0.40, 3.1, 1.25, 0.6)
        teapot(T, 0.5, 0.40, 3.25, 1.1, 2.4, GREEN, CHINA)
        for i in range(8):
            cup(T, 2.2 + (i % 4) * 0.27, 0.40, 2.95 + (i // 4) * 0.27, False)
        pic(P, T.at(3.9, 0.412, 3.2, yaw=0.2, pitch=-math.pi / 2), 'card', -0.2, 0.2, -0.31, 0.31)
        pic(P, T.at(4.3, 0.414, 3.15, yaw=-0.1, pitch=-math.pi / 2), 'card', -0.2, 0.2, -0.31, 0.31)
        P.lathe(BRASS, T, [(0.17, 0.0), (0.17, 0.03), (0.15, 0.10), (0.08, 0.16), (0.02, 0.18), (0.02, 0.22), (0.0, 0.23)], 7.2, 0.40, 3.2, 12)
        # beyond it on both sides: tea drawers under a mirror
        for s, name in ((-1, 'peony'), (1, 'fish')):
            drawers(V.at(s * 14.5, 0, 0))
            glass_picture(V.at(s * 14.5, 0, 0), name, 5.2, 3.7, 2.45)
            globe(V, s * 14.5, 7.35, 0.12)

    def tins(V, x0, x1, y, z, small=False):
        """Canisters shoulder to shoulder, each with its tea's name."""
        x = x0
        i = rnd.randrange(6)
        while x < x1 - 0.5:
            w = rnd.choice((0.62, 0.70, 0.78)) * (0.88 if small else 1.0)
            h = w * rnd.uniform(1.35, 1.7)
            c = ('#8e2018', '#1f5a3c', '#a86a1c', '#24406e', '#3a2418', '#c9a04a')[i % 6]
            if rnd.random() < 0.86:
                m = M('plain', c, 0.30, 0.15)
                cx = x + w / 2
                P.lathe(m, V, [(w * 0.46, 0.0), (w * 0.48, 0.02), (w * 0.48, h * 0.80), (w * 0.44, h * 0.84), (w * 0.28, h * 0.87), (w * 0.28, h * 0.98), (w * 0.24, h), (0.0, h)], cx, y, z, 12)
                P.lathe(BRASS, V, [(w * 0.285, h * 0.88), (w * 0.30, h * 0.90), (w * 0.285, h * 0.92)], cx, y, z, 12)
                u0, v0, u1, v1 = ART[f'tea{i % 6}']                           # the label goes round its front
                n, r, y0, y1 = 4, w * 0.485, h * 0.14, h * 0.74
                for j in range(n):
                    a0, a1 = (math.radians(90 + 46 * (1 - 2 * t)) for t in (j / n, (j + 1) / n))
                    P.poly(M('art', rough=0.5), V, [(cx + r * math.cos(a0), y + y0, z + r * math.sin(a0)), (cx + r * math.cos(a1), y + y0, z + r * math.sin(a1)), (cx + r * math.cos(a1), y + y1, z + r * math.sin(a1)), (cx + r * math.cos(a0), y + y1, z + r * math.sin(a0))],
                           [(math.cos(a0), 0, math.sin(a0)), (math.cos(a1), 0, math.sin(a1)), (math.cos(a1), 0, math.sin(a1)), (math.cos(a0), 0, math.sin(a0))],
                           [(u0 + (u1 - u0) * j / n, v0), (u0 + (u1 - u0) * (j + 1) / n, v0), (u0 + (u1 - u0) * (j + 1) / n, v1), (u0 + (u1 - u0) * j / n, v1)])
            x += w + 0.05
            i += rnd.choice((1, 1, 2, 3))

    def drawers(V, w=5.6, y1=1.75):
        """A chest of small drawers, as an apothecary keeps, for leaf tea."""
        S.block(TEAK, V, -w / 2, w / 2, FLOOR_Y + 0.22, y1, 0.0, 1.36, 0.03, 'x', 'z-')
        P.block(DARK, V, -w / 2 + 0.05, w / 2 - 0.05, FLOOR_Y, FLOOR_Y + 0.22, 0.0, 1.28, 0.0, 'x', 'z-y-y+')
        S.block(TEAK2, V, -w / 2 - 0.08, w / 2 + 0.08, y1, y1 + 0.10, 0.0, 1.44, 0.03, 'x', 'z-y-')
        cols, rows = 7, 5
        cw, ch = (w - 0.16) / cols, (y1 - FLOOR_Y - 0.36) / rows
        for i in range(cols):
            for j in range(rows):
                a, b = -w / 2 + 0.08 + i * cw, FLOOR_Y + 0.29 + j * ch
                S.block(TEAK2, V, a + 0.03, a + cw - 0.03, b + 0.03, b + ch - 0.03, 1.36, 1.40, 0.02, 'x', 'z-')
                cx, cy = a + cw / 2, b + ch * 0.44
                P.lathe(BRASS, V.at(cx, cy, 1.40, pitch=math.pi / 2), [(0.055, 0.0), (0.05, 0.012), (0.02, 0.02)], seg=8)
                P.tube(BRASS, V, [(cx - 0.055, cy, 1.425), (cx - 0.05, cy - 0.06, 1.43), (cx, cy - 0.09, 1.43), (cx + 0.05, cy - 0.06, 1.43), (cx + 0.055, cy, 1.425)], 0.012, 4)

    def glass_picture(V, name, w, h, y):
        """A mirror painted on its back, in a teak frame."""
        S.frame(TEAK2, V, -w / 2 - 0.26, w / 2 + 0.26, y - 0.26, y + h + 0.26, [(0.0, 0.0), (0.0, 0.10), (0.05, 0.16), (0.13, 0.12), (0.20, 0.13), (0.26, 0.05)])
        c = S.face(MIRROR, V, [(-w / 2, y), (w / 2, y), (w / 2, y + h), (-w / 2, y + h)], 0.055)
        R.paint(V, c, ART[name], -w / 2, w / 2, y, y + h, 0.057, m=PAINT)

    def globe(V, x, y, z, power=36):
        """A wall lamp with an opal globe on a brass arm."""
        P.lathe(BRASS, V.at(x, y, z, pitch=math.pi / 2), [(0.17, 0.0), (0.16, 0.04), (0.06, 0.08)], seg=14)
        P.tube(BRASS, V, [(x, y, z + 0.05), (x, y - 0.06, z + 0.35), (x, y + 0.10, z + 0.58), (x, y + 0.20, z + 0.58)], 0.032, 7)
        P.lathe(BRASS, V, [(0.05, 0.0), (0.16, 0.05), (0.17, 0.09)], x, y + 0.20, z + 0.58, 12)
        for k in range(6):
            t0, t1 = math.pi * k / 6, math.pi * (k + 1) / 6
            P.lathe(M('glow', '#ffe6bc', emit=1.5 + 0.5 * math.sin((t0 + t1) / 2)), V, [(max(0.0, 0.33 * math.sin(t)), -0.33 * math.cos(t)) for t in (t0, t1)], x, y + 0.56, z + 0.58, 16)
        R.lamp(V, (x, y + 0.56, z + 0.62), '#ffdca8', power, 0.3)
        R.halo(V, (x, y + 0.56, z + 0.62), 1.7, '#ffd9a0')

    def wall_(V, x0, x1, holes=()):
        """A blind wall: the dado, a teak rail, cream plaster in panels up to the beam."""
        spans, x = [], x0
        for a, b, *_ in sorted(holes):
            spans.append((x, a))
            x = b
        spans.append((x, x1))
        for a, b in spans:
            dado(V, a, b, (1.0 if a <= -A + 0.01 else None, 1.0 if b >= A - 0.01 else None))
            S.bar(TEAK, V, [(0.0, 1.10), (0.12, 1.10), (0.14, 1.14), (0.14, 1.22), (0.08, 1.26), (0.0, 1.27)], a, b, 0.0, (1.0 if a <= -A + 0.01 else None, 1.0 if b >= A - 0.01 else None))
        S.sheet(CREAM, V, x0, x1, 1.27, BEAM, 0.0, [h[:4] for h in holes])

    def behind():
        """The wall behind you: the doors to the stairs under a clock, the day's dishes, the cashier."""
        V = side(4, A)
        dw, dh = 3.3, 5.3
        wall_(V, -A, A, [(-dw - 0.35, dw + 0.35, FLOOR_Y, dh + 0.35)])
        crown(V)
        for x in (-POST - 1.2, POST + 1.2):
            post(V, x, 0.34)
        # the landing, seen under the doors
        for q in (((-dw - 0.4, FLOOR_Y, -0.9), (dw + 0.4, FLOOR_Y, -0.9), (dw + 0.4, dh + 0.4, -0.9), (-dw - 0.4, dh + 0.4, -0.9)), ((-dw - 0.4, FLOOR_Y, -0.9), (-dw - 0.4, FLOOR_Y, 0), (-dw - 0.4, dh + 0.4, 0), (-dw - 0.4, dh + 0.4, -0.9)),
                  ((dw + 0.4, FLOOR_Y, -0.9), (dw + 0.4, FLOOR_Y, 0), (dw + 0.4, dh + 0.4, 0), (dw + 0.4, dh + 0.4, -0.9)), ((-dw - 0.4, dh + 0.4, -0.9), (dw + 0.4, dh + 0.4, -0.9), (dw + 0.4, dh + 0.4, 0), (-dw - 0.4, dh + 0.4, 0))):
            P.quad(CREAM, V, *q, 'x')
        # the doorway and its two swinging leaves of etched glass
        S.frame(TEAK2, V, -dw - 0.42, dw + 0.42, FLOOR_Y - 0.42, dh + 0.42, [(0.0, 0.0), (0.0, 0.12), (0.08, 0.20), (0.22, 0.16), (0.30, 0.18), (0.42, 0.06), (0.42, -0.5)], sides='ltr')
        S.block(TEAK2, V, -dw, dw, 3.72, 3.92, -0.34, 0.0, 0.03, 'x', 'x-x+z-')
        light(V, -dw + 0.02, -0.03, 3.94, dh - 0.02, -0.18, 0, k=0.85)
        light(V, 0.03, dw - 0.02, 3.94, dh - 0.02, -0.18, 1, k=0.85)
        for s in (-1, 1):
            T = V.at(s * (dw - 0.03), 0, -0.18, yaw=0.0 if s < 0 else math.pi)
            w = dw - 0.08
            for a, b, y0, y1 in ((0.0, 0.34, FLOOR_Y + 0.04, 3.70), (w - 0.34, w, FLOOR_Y + 0.04, 3.70), (0.34, w - 0.34, FLOOR_Y + 0.04, FLOOR_Y + 0.60), (0.34, w - 0.34, 3.34, 3.70), (0.34, w - 0.34, 0.30, 0.62)):
                P.block(TEAK, T, a, b, y0, y1, -0.07, 0.07, 0.015, None, '')
            for y0, y1, c in ((FLOOR_Y + 0.60, 0.30, None), (0.62, 3.34, '#cfe0d0')):
                for f in (-1, 1):
                    if c:
                        P.poly(M('glow', c, emit=0.62), T, [(0.34, y0, 0.01 * f), (w - 0.34, y0, 0.01 * f), (w - 0.34, y1, 0.01 * f), (0.34, y1, 0.01 * f)], (0, 0, f))
                    else:
                        P.poly(TEAK2, T, [(0.34, y0, 0.04 * f), (w - 0.34, y0, 0.04 * f), (w - 0.34, y1, 0.04 * f), (0.34, y1, 0.04 * f)], (0, 0, f))
            for f in (-1, 1):
                P.block(BRASS, T, w - 0.27, w - 0.07, 0.75, 1.75, 0.07 * f - 0.012, 0.07 * f + 0.012, 0.01, 'y')
                P.block(BRASS, T, 0.36, w - 0.36, FLOOR_Y + 0.08, FLOOR_Y + 0.52, 0.075 * f - 0.01, 0.075 * f + 0.01, 0.0, 'x')
        # over the door, a clock between two lamps
        Q = V.at(0, 7.25, 0.0)
        S.lathe(DARK, Q.at(0, 0, 0, pitch=math.pi / 2), [(1.22, 0.0), (1.24, 0.10), (1.14, 0.24), (1.02, 0.26), (0.98, 0.18)], seg=36)
        u0, v0, u1, v1 = ART['clock']
        ring = [(math.cos(2 * math.pi * i / 36), math.sin(2 * math.pi * i / 36)) for i in range(36)]
        P.poly(M('art', rough=0.25), Q, [(x, y, 0.185) for x, y in ring], (0, 0, 1), [((u0 + u1) / 2 + (u1 - u0) * 0.497 * x, (v0 + v1) / 2 + (v1 - v0) * 0.497 * y) for x, y in ring])
        for s in (-1, 1):
            globe(V, s * 2.7, 6.75, 0.0, 40)
        # red strips on both sides, each a dish
        for s in (-1, 1):
            c0 = s * 10.45
            S.block(TEAK2, V, c0 - 2.75, c0 + 2.75, 5.15, 8.05, 0.0, 0.10, 0.03, 'x', 'z-')
            for i in range(6):
                x = c0 - 2.13 + i * 0.852
                pic(S, V, f'dish{i if s < 0 else i + 6}', x - 0.33, x + 0.33, 5.27, 7.92, 0.112 + 0.01 * (i % 2), 0.85)
            globe(V, c0, 8.28, 0.10, 30)
        # on one side the cashier's desk under a landscape, on the other a bench under the poster and a mirror
        T = V.at(-10.45, 0, 0)
        S.block(TEAK, T, -2.3, 2.3, FLOOR_Y + 0.12, 0.62, 0.95, 2.05, 0.04, 'x', 'y+')
        S.block(DARK, T, -2.2, 2.2, FLOOR_Y, FLOOR_Y + 0.12, 1.0, 1.98, 0.0, 'x', 'y+y-')
        S.block(TEAK2, T, -2.45, 2.45, 0.62, 0.76, 0.85, 2.18, 0.04, 'x', '')
        for i in range(3):
            a = -2.2 + i * 1.47
            S.frame(TEAK2, T, a + 0.06, a + 1.40, FLOOR_Y + 0.30, 0.46, [(0.0, 2.05), (0.0, 2.09), (0.06, 2.11), (0.13, 2.06)])
        abacus(T.at(0.65, 0.76, 1.55, yaw=0.15))
        P.block(M('plain', '#7a1d16', 0.7), T, -1.35, -0.45, 0.76, 0.84, 1.2, 1.85, 0.02)
        P.lathe(BRASS, T, [(0.20, 0.0), (0.20, 0.04), (0.05, 0.10), (0.035, 0.6), (0.0, 0.62)], -1.8, 0.76, 1.3, 12)
        R.shade(T, -1.8, 1.24, 1.3, 0.34, 0.20, 0.34, '#bfe0b0', 14, 1.1)
        R.lamp(T, (-1.8, 1.36, 1.3), '#ffe0b0', 14, 0.12)
        R.picture(T, -2.35, 2.35, 1.95, 4.47, ART['hills'], 0.24, 0.0, 0.0, False, TEAK2)
        T = V.at(10.45, 0, 0)
        S.block(TEAK, T, -2.4, 2.4, -0.74, -0.60, 0.15, 1.35, 0.03, 'x', '')
        for x in (-2.2, 2.2):
            for z in (0.3, 1.2):
                P.block(TEAK2, T, x - 0.08, x + 0.08, FLOOR_Y, -0.74, z - 0.08, z + 0.08, 0.01, 'y', 'y-y+')
        for i in range(9):
            P.block(TEAK2, T, -2.2 + i * 0.55 - 0.03, -2.2 + i * 0.55 + 0.03, -0.60, 0.62, 0.17, 0.23, 0.01, 'y', 'y-')
        P.block(TEAK, T, -2.4, 2.4, 0.62, 0.78, 0.12, 0.28, 0.03, 'x', '')
        R.picture(T, -2.60, -0.72, 2.0, 4.70, ART['poster'], 0.14, 0.0, 0.0, False, DARK)
        glass_picture(T.at(1.20, 0, 0), 'peony', 2.5, 2.5 * 330 / 460, 2.38)
        # umbrellas and a coat stand by the doors
        T = V.at(5.55, 0, 1.0)
        P.lathe(M('plain', '#28608e', 0.15), T, [(0.0, 0.0), (0.34, 0.0), (0.38, 0.05), (0.40, 1.25), (0.44, 1.3), (0.38, 1.3), (0.36, 0.2), (0.0, 0.1)], 0, FLOOR_Y, 0, 16)
        for i, c in enumerate(('#1c1c20', '#8e2a22', '#2a4a6a')):
            a = 2.1 * i
            P.tube(M('plain', c, 0.7), T, [(0.12 * math.cos(a), FLOOR_Y + 0.2, 0.12 * math.sin(a)), (0.26 * math.cos(a), FLOOR_Y + 1.7, 0.26 * math.sin(a))], 0.07, 6)
            P.tube(BAMBOO2, T, [(0.26 * math.cos(a), FLOOR_Y + 1.7, 0.26 * math.sin(a)), (0.32 * math.cos(a), FLOOR_Y + 2.2, 0.32 * math.sin(a)), (0.44 * math.cos(a), FLOOR_Y + 2.3, 0.44 * math.sin(a)), (0.48 * math.cos(a), FLOOR_Y + 2.15, 0.48 * math.sin(a))], 0.028, 5)

    def abacus(T):
        P.block(DARK, T, -0.62, 0.62, 0.0, 0.05, -0.30, 0.30, 0.0, 'x', 'y-')
        for z in (-0.30, 0.30, -0.08):
            P.block(DARK, T, -0.62, 0.62, 0.0, 0.14, z - 0.025, z + 0.025, 0.01, 'x', 'y-')
        for x in (-0.62, 0.62):
            P.block(DARK, T, x - 0.03, x + 0.03, 0.0, 0.14, -0.32, 0.32, 0.01, 'z', 'y-')
        for i in range(11):
            x = -0.52 + i * 0.104
            for z in (-0.24, -0.17 if i % 3 else -0.125, -0.02, 0.04 if i % 2 else 0.09, 0.15, 0.205, 0.26):
                P.lathe(M('plain', '#4a2214', 0.25), T, [(0.0, 0.055), (0.042, 0.09), (0.0, 0.125)], x, 0, z, 6, hard=70)

    # ---------------------------------------------------------------- the middle of the room

    def pillar(x, z, text):
        """A round post with one half of a couplet hung on it, so that you read it as you come in."""
        T = F.at(x, 0, z)
        S.lathe(BOTTLE, T, [(0.50, FLOOR_Y), (0.50, FLOOR_Y + 0.26), (0.44, FLOOR_Y + 0.32), (0.44, 0.30), (0.47, 0.34), (0.47, 0.42), (0.40, 0.46)], seg=24)
        S.lathe(TEAK, T, [(0.38, 0.46), (0.37, 8.6)], seg=24, tall=True)
        S.lathe(TEAK2, T, [(0.37, 8.6), (0.46, 8.64), (0.46, 8.74), (0.40, 8.78), (0.40, 9.6), (0.50, 9.7), (0.56, 9.95), (0.56, 10.7)], seg=24)
        Q = T.at(0, 0, 0.36 if z < 0 else -0.36, yaw=0.0 if z < 0 else math.pi)
        S.block(LACQUER, Q, -0.60, 0.60, 1.55, 7.55, 0.0, 0.10, 0.03, 'y', 'z-')
        pic(S, Q, text, -0.49, 0.49, 1.70, 7.40, 0.104, 0.8)
        S.frame(BRASS, Q, -0.60, 0.60, 1.55, 7.55, [(0.0, 0.05), (0.0, 0.12), (0.03, 0.13), (0.06, 0.10)])
        P.tube(BRASS, Q, [(-0.3, 7.55, 0.05), (0.0, 8.05, 0.03), (0.3, 7.55, 0.05)], 0.015, 4)

    def ceiling():
        """Teak beams from post to post, and between them pressed tin painted cream."""
        for a in (-12.3, -POST + 1.0, POST - 1.0, 12.3):
            for along in (0, 1):
                T = F if along else F.at(yaw=math.pi / 2)
                low = (10.72 if abs(a) > 10 else 11.0) + (0.0 if along else 0.05)          # one passes under the other
                S.block(TEAK, T, -A, A, low, CEIL, a - 0.30, a + 0.30, 0.05, 'x', 'x-x+y+')
                for s in (-1, 1):                                                          # its feet rest on brackets
                    for d, y0, y1 in ((1.10, low - 0.24, low), (0.78, low - 0.46, low - 0.24), (0.46, low - 0.66, low - 0.46)):
                        P.block(TEAK2, T, *sorted((s * A, s * (A - d))), y0, y1, a - 0.22, a + 0.22, 0.03, 'x', 'x-' if s < 0 else 'x+')
        C = F.at(0, CEIL, 0, pitch=math.pi / 2)                                # x to the right, y toward the back, z down
        S.quad(CREAM, C, (-A, -A, 0), (A, -A, 0), (A, A, 0), (-A, A, 0), None, (0, 0, 1))
        cuts = [(-A + 1.0, -12.6), (-12.0, -5.4), (-4.8, 4.8), (5.4, 12.0), (12.6, A - 1.0)]
        for x0, x1 in cuts:
            for y0, y1 in cuts:
                nx, ny = max(1, round((x1 - x0) / 2.2)), max(1, round((y1 - y0) / 2.2))
                w, h = (x1 - x0) / nx, (y1 - y0) / ny
                for i in range(nx):
                    for j in range(ny):
                        a, b = x0 + i * w, y0 + j * h
                        P.frame(CREAM, C, a + 0.05, a + w - 0.05, b + 0.05, b + h - 0.05, [(0.0, 0.02), (0.05, 0.09), (0.12, 0.09), (0.20, 0.02)])
                        r = min(w, h) * 0.24
                        P.lathe(CREAM, C.at(a + w / 2, b + h / 2, 0.0, pitch=math.pi / 2), [(r, 0.02), (r * 0.86, 0.07), (r * 0.5, 0.05), (r * 0.26, 0.12), (0.0, 0.14)], seg=8, hard=60)

    def fan(x, z, beat):
        """A ceiling fan of four teak blades, in no hurry."""
        y = 9.0
        T = F.at(x, 0, z)
        P.lathe(CREAM, T, [(0.42, CEIL), (0.40, CEIL - 0.12), (0.12, CEIL - 0.26), (0.05, CEIL - 0.30)][::-1], seg=16)
        P.tube(BRASS, T, [(0, CEIL - 0.2, 0), (0, y + 0.35, 0)], 0.045, 7)
        P.lathe(M('plain', '#efe4c8', 0.3), T, [(0.0, y - 0.02), (0.24, y), (0.36, y + 0.08), (0.36, y + 0.28), (0.22, y + 0.40), (0.06, y + 0.44)], seg=18)
        with R.moving(kind='spin', at=(x, y, z), axis=(0, 1, 0), beat=beat):
            P.lathe(BRASS, T, [(0.0, y - 0.20), (0.08, y - 0.18), (0.20, y - 0.10), (0.22, y - 0.03), (0.0, y - 0.03)], seg=16)
            for i in range(4):
                U = T.at(0, y - 0.07, 0, yaw=i * math.pi / 2 + 0.3).at(pitch=0.20)
                P.block(BRASS, U, 0.16, 0.72, -0.02, 0.02, -0.07, 0.07, 0.01, 'x')
                blade = [(0.60, -0.16), (0.90, -0.27), (2.55, -0.33), (2.78, -0.20), (2.80, 0.20), (2.55, 0.33), (0.90, 0.27), (0.60, 0.16)]
                for s in (-1, 1):
                    P.poly(TEAK, U, [(a, 0.02 * s, b) for a, b in blade], (0, s, 0), [(a, b + 3 * i) for a, b in blade])

    # ---------------------------------------------------------------- the street

    def tenement(T, w, floors, coat, kinds, foot=0, tall=5.0, dens=0.5, extra=0, trim='#e8dcc2'):
        """A house over the street, `w` wide, standing on the pavement at T's own floor: its shop, its flats and its roof.
        `kinds` names each floor's windows from the sheet; `foot` is which of the four shops is under it."""
        wall = M('plaster', coat, 1.0, dens=dens)
        band = M('plaster', trim, 0.9, dens=dens)
        n = max(1, round(w / 4.9))
        cw = w / n
        g = 4.6
        pic(S, T, 'shops', 0.3, w - 0.3, 0.0, g - 0.5, -0.35, 0.8, dens=dens, at=(foot / 4, 0, min(1.0, (foot + max(1, round(w / 7))) / 4), 1))
        S.sheet(wall, T, 0, w, g - 0.5, g + floors * tall + 0.9, 0.0, [(i * cw + 0.45, (i + 1) * cw - 0.45, g + j * tall + 0.55, g + j * tall + 4.35) for i in range(n) for j in range(floors)])
        for a in [i * w / max(1, round(w / 7)) for i in range(max(1, round(w / 7)) + 1)]:   # the arcade's pillars
            S.block(wall, T, max(0, a - 0.4), min(w, a + 0.4), 0.0, g - 0.5, -0.4, 0.1, 0.03, 'y', 'y-y+z-')
        for j in range(floors):
            y = g + j * tall
            P.block(band, T, -0.05, w + 0.05, y - 0.22, y + 0.02, 0.0, 0.22, 0.03, 'x', 'z-')
            for i in range(n):
                a, b, c, d = i * cw + 0.45, (i + 1) * cw - 0.45, y + 0.55, y + 4.35
                name = kinds[j % len(kinds)]
                pic(S, T, name, a, b, c, d, -0.30, 0.5, dens=dens)
                for (p, q, nr) in (((a, c), (b, c), (0, 1, 0)), ((a, d), (b, d), (0, -1, 0)), ((a, c), (a, d), (1, 0, 0)), ((b, c), (b, d), (-1, 0, 0))):
                    P.poly(band, T, [(*p, 0), (*q, 0), (*q, -0.30), (*p, -0.30)], nr)
                P.block(band, T, a - 0.12, b + 0.12, c - 0.16, c, 0.0, 0.20, 0.02, 'x', 'z-')
                what = (i * 7 + j * 5 + extra) % 9
                if what in (0, 5) and name != 'win3':                          # a balcony, plants on it, washing over it
                    P.block(band, T, a - 0.1, b + 0.1, c - 0.40, c - 0.22, 0.0, 1.35, 0.03, 'x', 'z-')
                    for q in range(3):
                        cut(T.at(0, 0, 1.28), 'rail', a + (b - a) * q / 3, a + (b - a) * (q + 1) / 3, c - 0.22, c + 0.98)
                    cut(T.at(0, 0, 0.85), 'pots', a + 0.1, b - 0.1, c - 0.22, c + 1.35)
                elif what in (2, 6):
                    P.tube(BAMBOO, T, [(a + 0.2, d - 0.75, 0.05), (a + 0.2, d - 0.75, 1.0)], 0.03, 4)
                    cut(T.at(0, 0, 0.95), 'laundry', a, b, d - 2.2, d - 0.55)
                elif what in (3, 7):                                           # an awning
                    c_ = ('#3f8a6a', '#c8503a', '#e8dcc0', '#3f6f94')[(i + j + extra) % 4]
                    P.poly(M('plain', c_, 0.8), T, [(a - 0.1, d - 0.25, 1.15), (b + 0.1, d - 0.25, 1.15), (b + 0.1, d + 0.35, 0.02), (a - 0.1, d + 0.35, 0.02)], (0, 1, 0.6))
                    P.poly(M('plain', c_, 0.8), T, [(a - 0.1, d - 0.50, 1.15), (b + 0.1, d - 0.50, 1.15), (b + 0.1, d - 0.25, 1.15), (a - 0.1, d - 0.25, 1.15)], (0, 0, 1))
        top = g + floors * tall + 0.9
        P.bar(band, T, [(0.0, top - 0.5), (0.12, top - 0.5)] + cyma(0.12, top - 0.45, 0.34, 0.34, 5) + [(0.50, top - 0.06), (0.50, top + 0.05), (0.0, top + 0.08)], -0.1, w + 0.1)
        S.quad(M('pale', '#b8a890', 3.0, dens=0.15), T, (0, top, 0), (w, top, 0), (w, top, -9), (0, top, -9), None, (0, 1, 0))
        P.tube(M('plain', '#7d8a80', 0.7), T, [(w - 0.22, 0.2, 0.14), (w - 0.22, top - 0.5, 0.14)], 0.09, 5)
        # on the roof: a tank, a hut, an aerial or two, pots
        for i in range(3):
            x = w * (0.2 + 0.3 * i) + rnd.uniform(-0.5, 0.5)
            q = (i * 3 + extra) % 4
            if q == 0:
                P.block(M('plain', '#c9c2b0', 0.9), T, x - 1.0, x + 1.0, top + 0.5, top + 2.1, -3.2, -1.4, 0.04, 'x', 'z-')
                for dx in (-0.8, 0.8):
                    P.block(M('plain', '#7a7468', 0.9), T, x + dx - 0.08, x + dx + 0.08, top, top + 0.5, -1.7, -1.5, 0, 'y', 'z-')
            elif q == 1:
                P.block(M('plaster', '#d8b896', 1.0), T, x - 1.5, x + 1.5, top, top + 2.3, -4.0, -1.0, 0.03, 'x', 'z-y-')
                P.block(M('plain', '#5f7f78', 0.9), T, x - 1.7, x + 1.7, top + 2.3, top + 2.45, -4.2, -0.6, 0.02, 'x', 'z-')
            elif q == 2:
                P.tube(M('plain', '#5a5a56', 0.6), T, [(x, top, -1.0), (x, top + 2.8, -1.0)], 0.04, 4)
                for k in range(4):
                    P.tube(M('plain', '#5a5a56', 0.6), T, [(x - 0.7 + 0.08 * k, top + 1.7 + 0.3 * k, -1.0), (x + 0.7 - 0.08 * k, top + 1.7 + 0.3 * k, -1.0)], 0.022, 3)
            else:
                cut(T.at(0, 0, -0.5), 'pots', x - 1.6, x + 1.6, top, top + 1.25)
        return top

    cuts_ = []

    def cut(T, name, x0, x1, y0, y1, z=0.0, nrm=(0, 0, 1), tint='#ffffff'):
        """A picture cut out along its own edge; they are all set down at the end, the far ones first."""
        cuts_.append((T((0, 0, z)).length, len(cuts_), (T, name, x0, x1, y0, y1, z), nrm, tint))

    def set_cuts():
        for _, _, (T, name, x0, x1, y0, y1, z), nrm, tint in sorted(cuts_, key=lambda c: (-c[0], c[1])):
            pic(P, T, name, x0, x1, y0, y1, z, 0.9, slot='paint', nrm=nrm, tint=tint)

    def hang(T, name, x, y, z, w, h, arm=True):
        """A board hung out over the street on two irons, to be read from either side."""
        P.block(M('plain', '#3a3f3e', 0.6), T, x - w / 2 - 0.05, x + w / 2 + 0.05, y - 0.05, y + h + 0.05, z - 0.10, z + 0.10, 0.0, 'y', 'z-z+')
        for f in (1, -1):
            pic(P, T.at(x, 0, z, yaw=0 if f > 0 else math.pi), f'sign-{name}', -w / 2, w / 2, y, y + h, 0.10, 0.45)

    def street():
        G = STREET
        far = lambda c, d=0.3, rough=1.2: M('pale', c, rough, dens=d)
        with R.moving(kind='far'):
            # the road and its rails, two pavements, the lane
            S.quad(far('#8d8a84', 0.25, 4.0), F, (-90, G - 0.2, -21), (90, G - 0.2, -21), (90, G - 0.2, -37), (-90, G - 0.2, -37), 'x', (0, 1, 0))
            S.quad(far('#8d8a84', 0.2, 4.0), F, (-9, G - 0.19, -37), (9, G - 0.19, -37), (9, G - 0.19, -90), (-9, G - 0.19, -90), 'x', (0, 1, 0))
            S.quad(far('#b9ad98', 0.25, 4.0), F, (-90, G, -A - 0.6), (90, G, -A - 0.6), (90, G, -22.4), (-90, G, -22.4), 'x', (0, 1, 0))
            for z in (-26.2, -28.4):
                P.block(M('plain', '#9a9a98', 0.35, 1.0), F, -88, 88, G - 0.2, G - 0.14, z - 0.06, z + 0.06, 0, 'x', 'x-x+y-')
            # our own front below the sills, and its canopy
            S.quad(M('plaster', '#e4cfa4', 1.0, dens=0.3), F, (-A - 0.5, G, -A - 0.55), (A + 0.5, G, -A - 0.55), (A + 0.5, FLOOR_Y - 0.2, -A - 0.55), (-A - 0.5, FLOOR_Y - 0.2, -A - 0.55), 'x', (0, 0, -1))
            # the houses across the road, on both sides of the lane's mouth
            z = -37.5
            row = lambda x, w, f, coat, kinds, foot, extra, dens=0.45: tenement(F.at(x, G, z), w, f, coat, kinds, foot, 5.0, dens, extra)
            row(-17.4, 9.4, 3, '#f0c8a4', ('win1', 'win0', 'win1'), 0, 0)
            row(-27.2, 9.8, 4, '#cfe0cc', ('win2', 'win1', 'win3', 'win0'), 2, 3)
            row(-37.4, 10.2, 3, '#f3e2b8', ('win0', 'win3', 'win2'), 1, 5)
            row(-47.8, 10.4, 5, '#e8b9a8', ('win1', 'win0'), 0, 2, 0.3)
            row(8.0, 9.6, 3, '#e9d8b4', ('win2', 'win3', 'win0'), 1, 4)
            row(17.6, 9.8, 4, '#f2b8a0', ('win0', 'win1', 'win2', 'win1'), 3, 1)
            row(27.4, 10.0, 3, '#c4d8d4', ('win3', 'win0', 'win1'), 0, 7)
            row(37.4, 10.4, 5, '#f0dcb0', ('win1', 'win2'), 2, 6, 0.3)
            # the lane: older houses close together, paler as they go up toward the hill
            fade = lambda c, k: '#%02x%02x%02x' % tuple(round(int(c[j:j + 2], 16) * (1 - k) + v * k) for j, v in ((1, 0xe8), (3, 0xe6), (5, 0xda)))
            u0, v0, u1, v1 = ART['front']
            for s, houses in ((-1, ((9.0, 3, '#f0c8a4'), (9.0, 2, '#d9e2cf'), (8.6, 4, '#ecd3b0'), (9.4, 3, '#f1cdb8'), (9.0, 5, '#e6e0d0'), (9.0, 3, '#e9d2b8'))),
                              (1, ((9.0, 3, '#e9d8b4'), (9.2, 4, '#f3c89c'), (8.6, 3, '#dde4dc'), (9.4, 5, '#efcfb4'), (9.0, 3, '#e4e0c4'), (9.2, 4, '#eadcc8')))):
                zz = -37.55
                for i, (w, f, coat) in enumerate(houses):
                    T = F.at(s * LANE, G, zz if s < 0 else zz - w, yaw=-s * math.pi / 2)      # its front looks across the lane
                    h, k = 4.6 + f * 5.0, 0.04 + 0.13 * i
                    n = 1 if w < 9.3 else 2
                    top_v = v0 + (v1 - v0) * min(1.0, h / 29.6)
                    S.poly(M('art', fade(coat, k), 0.95, dens=0.42), T, [(0, 0, 0), (w, 0, 0), (w, h, 0), (0, h, 0)], (0, 0, 1), [(u0, v0), (u1, v0), (u1, top_v), (u0, top_v)])
                    if i:                                                       # its near side, where it stands above the one before
                        a = -LANE - 9 if s < 0 else LANE
                        S.quad(M('plaster', fade(coat, k), 1.0, dens=0.2), F, (a, G, zz), (a + 9, G, zz), (a + 9, G + h, zz), (a, G + h, zz), 'x', (0, 0, 1))
                    P.block(M('plaster', '#efe4cc', 1.0), T, -0.1, w + 0.1, h - 0.3, h + 0.2, -0.2, 0.5, 0.04, 'x', 'z-')
                    for j in range(f):                                          # balconies stand out from the picture, so the lane has edges
                        y = 4.6 + j * 5.0 + 0.3
                        if (i + j + (s > 0)) % 3:
                            for c in ((0.27, 0.73) if (i * 3 + j) % 2 else (0.27,)):
                                P.block(M('plaster', fade('#efe4cc', k), 1.0), T, w * c - 1.9, w * c + 1.9, y - 0.2, y, 0.0, 1.2, 0.0, 'x', 'z-')
                                cut(T.at(0, 0, 1.16), 'rail', w * c - 1.9, w * c + 1.9, y, y + 1.15)
                                cut(T.at(0, 0, 0.7), 'pots' if (i + j) % 2 else 'laundry', w * c - 1.8, w * c + 1.8, y, y + 1.5)
                    zz -= w
            # boards over the lane, one behind the other
            boards = (('tea', -4.9, 5.0, -38.8, 2.0), ('watches', 5.2, 3.4, -39.4, 1.9), ('barber', -5.6, -0.6, -41.0, 1.8), ('gold', 4.4, 9.6, -42.5, 2.2), ('cooling', -4.3, 10.6, -45.0, 2.1), ('dispensary', 5.4, -2.2, -46.5, 2.2),
                      ('ice', -5.3, 5.2, -50.0, 2.2), ('seafood', 4.6, 4.0, -53.0, 2.3), ('books', -4.5, 0.2, -56.5, 2.2), ('roast', 5.0, 9.4, -60.0, 2.4), ('watches', -5.0, 10.0, -65.0, 2.4), ('tea', 4.8, 2.5, -69.0, 2.5), ('gold', -4.8, 4.6, -75.0, 2.6))
            for name, x, y, zz, w in boards:
                hang(F, name, x, y, zz, w, w * 290 / 96)
                s = -1 if x < 0 else 1
                for yy in (y + 0.3, y + w * 290 / 96 - 0.3):
                    P.tube(IRON, F, [(x + s * w / 2, yy, zz), (s * 8.0, yy, zz)], 0.05, 4)
            # and flat on the fronts that face you
            for name, x, y, w in (('school', -23.0, 1.0, 8.6), ('house', 21.6, 1.2, 8.8)):
                P.block(M('plain', '#33302c', 0.6), F, x - w / 2 - 0.1, x + w / 2 + 0.1, G + 4.6 + y - 1.1, G + 4.6 + y - 1.1 + w * 110 / 340 + 0.2, z, z + 0.5, 0.02, 'x', 'z-z+')
                pic(P, F.at(0, 0, z + 0.5), name, x - w / 2, x + w / 2, G + 4.6 + y - 1.0, G + 4.6 + y - 1.0 + w * 110 / 340, 0.0, 0.45)
            for name, x, y, w in (('seafood', -17.7, 1.2, 1.9), ('roast', -27.4, 4.6, 2.0), ('ice', 17.4, 4.2, 2.0), ('dispensary', 27.2, 1.4, 2.1), ('cooling', 8.2, 6.6, 1.7), ('barber', -8.0, 7.4, 1.7)):
                T = F.at(x, 0, z + 1.6, yaw=math.radians(26) * (1 if x < 0 else -1))
                hang(T, name, 0, y, 0, w, w * 290 / 96)
            left_square(G)
            sky()

    def sky():
        """The city's picture beyond the lane, and plain sky over the square."""
        r, wide, foot, top = SKY
        n = 24
        for i in range(n):
            a, b = (-wide + 2 * wide * j / n for j in (i, i + 1))
            pa, pb = ((r * math.sin(math.radians(t)), -r * math.cos(math.radians(t))) for t in (a, b))
            u0, u1 = i / n, (i + 1) / n
            P.poly(M('view', emit=1.12), F, [(pa[0], foot, pa[1]), (pb[0], foot, pb[1]), (pb[0], top, pb[1]), (pa[0], top, pa[1])], (-(pa[0] + pb[0]), 0, -(pa[1] + pb[1])), [(u0, 0), (u1, 0), (u1, 1), (u0, 1)])
        steps = [(-14, '#eadfc4', 1.0), (2, '#f3ead0', 1.15), (9, '#dfe8e2', 1.15), (18, '#b9d3e0', 1.1), (40, '#8dbbd8', 1.05)]
        m = 14
        for i in range(m):
            a, b = (math.radians(-wide - 90 * j / m) for j in (i, i + 1))
            for (y0, c0, k0), (y1, c1, k1) in zip(steps, steps[1:]):
                pa, pb = ((r * math.sin(t), -r * math.cos(t)) for t in (a, b))
                pts = [(pa[0], y0, pa[1]), (pb[0], y0, pb[1]), (pb[0], y1, pb[1]), (pa[0], y1, pa[1])]
                n0 = len(P.tint)
                P.poly(M('glow', c0, emit=k0), F, pts, (-pa[0], 0, -pa[1]))
                for q in range(n0, len(P.tint)):
                    hi = P.pos[q][1] > (y0 + y1) / 2
                    P.tint[q], P.fin[q] = _rgb(c1 if hi else c0), (1.0, 0.0, k1 if hi else k0)

    def left_square(G):
        """On the sunny side: a small square with a banyan, low houses beyond it."""
        S.quad(M('pale', '#c9b896', 3.0, dens=0.2), F, (-90, G + 0.01, 60), (-A - 0.6, G + 0.01, 60), (-A - 0.6, G + 0.01, -22), (-90, G + 0.01, -22), 'x', (0, 1, 0))
        for i, (zz, w, f, coat, kinds) in enumerate(((51.4, 9.8, 2, '#e9d6b0', ('win2', 'win0')), (41.6, 9.8, 3, '#d8e0c8', ('win1', 'win3', 'win2')), (31.8, 9.8, 2, '#f0c0a0', ('win0', 'win1')), (22, 9.8, 2, '#f0d2a4', ('win1', 'win2')), (12, 9.8, 2, '#d3e0d0', ('win0', 'win3')), (2, 9.8, 3, '#f2c2ac', ('win1', 'win0', 'win2')), (-8, 9.8, 2, '#efe2c0', ('win3', 'win1')), (-18, 9.8, 2, '#e2b79c', ('win0', 'win2')))):
            tenement(F.at(-54, G, zz, yaw=math.pi / 2), w, f, coat, kinds, i % 4, 5.0, 0.3, i * 2)
        # the banyan: a bundle of trunks, boughs, and leaves in sprays
        bark = M('plain', '#6a5844', 0.95)
        T = F.at(-33.5, G, -9.5)
        for i in range(7):
            a = 2 * math.pi * i / 7
            P.tube(bark, T, [(0.9 * math.cos(a), 0, 0.9 * math.sin(a)), (0.45 * math.cos(a + 0.5), 2.6, 0.45 * math.sin(a + 0.5)), (0.7 * math.cos(a + 0.9), 5.0, 0.7 * math.sin(a + 0.9)), (3.4 * math.cos(a + 1.0), 8.6, 3.4 * math.sin(a + 1.0)), (5.6 * math.cos(a + 1.1), 10.6, 5.6 * math.sin(a + 1.1))], 0.30, 6)
        for i in range(74):
            a, q = 2.39996 * i, math.sqrt((i + 0.5) / 74)
            x, zz = 8.2 * q * math.cos(a), 8.2 * q * math.sin(a)
            y = 11.4 + 3.4 * (1 - q * q) + rnd.uniform(-1.1, 1.1)
            w = rnd.uniform(2.6, 3.6)
            U = T.at(x, y, zz, yaw=math.pi / 2 + rnd.uniform(-0.9, 0.9), roll=rnd.uniform(-0.5, 0.5))
            # Lit as a round crown is, and the sun comes a little through the leaves.
            way = Vector((x, (y - 10.5) * 1.6, zz)).normalized() * 0.7 - SUN * 0.9 + Vector((0.35, 0.25, 0))
            n = U.r.inverted() @ way.normalized()
            cut(U, 'leaves', -w, w, -w * 0.85, w * 0.9, 0.0, (n.x, n.y, max(n.z, 0.1)))              # (still turned to the room)

    def tram():
        """A tram on its way along the street."""
        with R.moving(kind='pass', along=(176, 0, 0), go=17, beat=52):
            T = F.at(-88, STREET - 0.14, -27.3)
            L, H, w = 10.4, 9.9, 1.9
            for f in (1, -1):
                U = T.at(0, 0, 0, yaw=0 if f > 0 else math.pi)
                pic(P, U, 'tram', -L, L, 0.0, H, w, 0.35, slot='paint')
                body = M('plain', '#14603c', 0.3)
                P.block(body, U.at(yaw=math.pi / 2), -w, w, 1.0, 4.6, L - 0.14, L - 0.04, 0.0, 'x', 'z-')
                P.block(body, U.at(yaw=math.pi / 2), -w, w, 5.6, 9.3, L - 0.14, L - 0.04, 0.0, 'x', 'z-')
                P.block(M('plain', '#f0e6cc', 0.4), U.at(yaw=math.pi / 2), -w, w, 4.6, 5.6, L - 0.14, L, 0.0, 'x', 'z-')
                for x0, x1, y0, y1 in ((-1.6, 1.6, 6.3, 8.5), (-1.6, 1.6, 2.2, 4.2)):
                    P.poly(M('plain', '#5f7e86', 0.1), U.at(yaw=math.pi / 2), [(x0, y0, L), (x1, y0, L), (x1, y1, L), (x0, y1, L)], (0, 0, 1))
            P.block(M('plain', '#a9b2a4', 0.6), T, -L + 0.2, L - 0.2, 9.3, 9.62, -w, w, 0.12, 'x', 'y-')
            P.block(M('plain', '#d9d2bc', 0.8), T, -L + 0.2, L - 0.2, 0.9, 1.0, -w, w, 0.0, 'x')
            P.tube(IRON, T, [(0, 9.6, 0), (-1.2, 11.4, 0), (0.2, 12.6, 0)], 0.05, 4)

    # ---------------------------------------------------------------- light

    def daylight():
        R.sun(SUN, '#ffdfb0', 10.0, 0.7)
        cool = '#dcebfa'
        V = side(0, A)
        for x, w in ((0.0, 11.0), (-12.2, 11.0), (12.2, 11.0)):
            R.area(V, (x, 4.6 if x else 3.4, 0.10), (x, 4.0, 10), cool, 760 if x else 980, w, 7.4 if x else 9.8)
        V = side(2, A)
        for x in (0.0, -12.2, 12.2):
            R.area(V, (x, 4.8, 0.10), (x, 4.0, 10), '#f2ecdc', 860, 11.0, 7.4)
        R.area(F, (0, 44, -52), (0, 0, -52), '#cfe3f6', 52000, 150, 66)          # the sky over the street and over the square
        R.area(F, (-60, 44, 10), (-52, 0, 8), '#cfe3f6', 30000, 60, 80)
        R.lamp(F, (0, 9.7, 0), '#fff0d6', 420, 2.4)

    front()
    left()
    right()
    behind()
    for x, z, t in ((-12.3, -12.3, 'right'), (12.3, -12.3, 'left'), (-12.3, 12.3, 'left'), (12.3, 12.3, 'right')):
        pillar(x, z, t)
    ceiling()
    for i, (x, z) in enumerate(((-9.0, -8.6), (9.0, -8.6), (-9.0, 8.6), (9.0, 8.6))):
        fan(x, z, (3.4, -3.9, 4.3, -3.6)[i])
    street()
    tram()
    with R.moving(kind='far'):
        set_cuts()
    daylight()
    w = 3 * POST
    R.shaft(side(2, A), (-w, SILL, -0.1), (2 * w, 0, 0), (0, LIGHT1 - SILL, 0), tuple(SUN * 17.5), 0.5, '#ffe6c0', 3, (4, round((LIGHT1 - SILL) / (HEAD + 0.1 - SILL), 3)), 0.032, round((LIGHT0 - SILL) / (LIGHT1 - SILL), 3))
    return dict(room=R, sheets=dict(art='hk-teahouse-art', view='hk-teahouse-view'), floor=('#a89c80', '#5d7663', 0), pendant=('#ffe6c4', 620), exposure=0.55, balance=(1.0, 1.0, 1.04),
                shell=(20.5, FLOOR_Y, CEIL), sky=(SKY[0], round(math.radians(SKY[1]), 4), *SKY[2:]), plan=round(art_.CELL * art_.PLAN / 2, 4), reach=130)


def _rgb(c):
    c = c.lstrip('#')
    return tuple(int(c[i:i + 2], 16) / 255 for i in (0, 2, 4))
