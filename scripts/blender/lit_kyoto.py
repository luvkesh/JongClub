"""The tea pavilion in Kyoto, a still afternoon late in November (see lit_rooms.py). It stands open on three sides, on a stage
above a valley of maples: dark cedar, a floor polished until it mirrors the trees, a pagoda in the haze. To your right a
garden of moss and raked gravel behind an earthen wall; to your left a bamboo grove, and paper screens with its shadow on
them. Behind you an alcove with a scroll, four doors of gold leaf, and a round window full of maples.
"""
import math

from mathutils import Vector

import kyoto_art as art_
from kyoto_view import CARD, MIRROR, NEAR, SPAN, SUN
from lit_kit import FLOOR_Y, M, X
from lit_parts import pictures, reveal
from lit_rooms import VASES, Room, side
from lit_set import curve, dyed, horn, soft

A, CEIL = 18.0, 9.4                             # how far each side stands from the table, and how high the ceiling is
HW = 0.31                                       # half a pillar
COLS = (-18.0, -6.0, 6.0, 18.0)
LOW, HIGH, TOP = 6.6, 7.2, 9.1                  # the foot and the head of the long lintels; the foot of the beams under the ceiling
EDGE, STEP = 21.4, 20.6                         # where the stage ends before you, and where the veranda ends to either side
EAVE, DROP = 4.6, 8.25                          # how far the eaves reach out, and how high their edge hangs
AT = dict(crimson=(-22.9, -27.0))                # this one stands a little to the side of where it was drawn, clear of the pagoda
WALLX = 32.0                                    # the garden's wall
FAR, EYE = art_.FAR, art_.EYE
PLACES = {**art_.layout()[2], **art_.layout(art_.SHINE)[2]}
pic = pictures(PLACES)

PILLAR = dyed('timber', '#6a4630', 1.0)
BEAM = dyed('timber', '#57382a', 1.0)
GRID = dyed('timber', '#4a2f22', 0.9)
DECK = dyed('timber', '#6b4a36', 0.8)
CEDAR = dyed('timber', '#8a6040', 1.0)
RAIL = dyed('timber', '#74503a', 1.0)
JURAKU = M('plaster', '#f0d9b2', 1.0)            # clay walls the colour of ripe straw
GILT = M('plain', '#c4933c', 0.42)
BRONZE = M('plain', '#a98350', 0.36, 1.0)
PATINA = M('plain', '#6d7f68', 0.5, 1.0)
LACQ = M('plain', '#130d0c', 0.14)
RED = M('plain', '#7a1c14', 0.22)
IRONW = M('plain', '#26231f', 0.62)
FELT = M('plain', '#a51d18', 0.95)
CANE = M('plain', '#a8894e', 0.5)
GREEN = M('plain', '#5c7434', 0.36)
STONE = M('plaster', '#8f8c82', 1.0)
ROCK = M('plaster', '#6f6a60', 1.0)
MOSS = M('moss', '#ffffff', 1.0)
GRAVEL = M('gravel', '#d6d0c6', 1.0)
TILE = M('plain', '#474d51', 0.45)
CHINA = M('plain', '#ece6d8', 0.2)
PAPERY = ('#ffffff', '#f6ece2', '#ffe9d8', '#ece2d8')


def rect(x0, x1, y0, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def ring_(r, n, a0=0.0):
    return [(r * math.cos(a0 + 2 * math.pi * i / n), r * math.sin(a0 + 2 * math.pi * i / n)) for i in range(n)]


def cuts(a, b, one):
    """Even cuts from a to b, about `one` apart."""
    n = max(1, round(abs(b - a) / one))
    return [a + (b - a) * i / n for i in range(n + 1)]


def kyoto(seed=83):
    R = Room(seed)
    S, P, rnd = R.S, R.P, R.rnd
    F = X()
    glow = lambda c, k=1.0: M('glow', c, emit=k)
    front, left, back, right = (side(k, A) for k in (0, 2, 4, 6))
    lay = lambda y, V=F: V.at(0, y, 0, pitch=math.pi / 2)                 # a plane that looks down: its y runs along z
    flat = lambda y, V=F: V.at(0, y, 0, pitch=-math.pi / 2)               # a plane that looks up: its y runs back from z

    def rod(V, pts, r=0.030, m=CANE, seg=6, closed=False):
        P.tube(m, V, pts, r, seg, closed=closed)

    def long(m, V, x0, x1, y0, y1, z0, z1, b=0.01, axis='x', one=3.0, skip='', B=None):
        """A long piece in lengths, so that the light can change along it."""
        a = dict(x=(x0, x1), y=(y0, y1), z=(z0, z1))
        q = cuts(*a[axis], one)
        for i in range(len(q) - 1):
            a[axis] = (q[i], q[i + 1])
            ends = ('' if i == 0 else f'{axis}-') + ('' if i == len(q) - 2 else f'{axis}+')
            (B or P).block(m, V, *a['x'], *a['y'], *a['z'], b, axis, skip + ends)

    def tiled(B, V, name, x0, x1, y0, y1, z, nx, ny, rough=0.6, **kw):
        """A picture cut into nx by ny pieces, so that the light can change across it."""
        for i in range(nx):
            for j in range(ny):
                f = lambda a, b, t: a + (b - a) * t
                pic(B, V, name, f(x0, x1, i / nx), f(x0, x1, (i + 1) / nx), f(y0, y1, j / ny), f(y0, y1, (j + 1) / ny), z, rough, at=(i / nx, j / ny, (i + 1) / nx, (j + 1) / ny), **kw)

    def vase(T, kind, m, h, seg=22):
        """`h` high whatever its shape."""
        s = VASES[kind]
        P.lathe(m, T, s, seg=seg, k=h / max(p[1] for p in s), hard=60)

    # ---------------------------------------------------------------- the frame of the house

    def nail(V, x, y, z, r=0.15):
        """A bronze cover over the head of a nail: six petals and a boss."""
        T = V.at(x, y, z, pitch=math.pi / 2)
        P.lathe(BRONZE, T, [(r * 1.0, 0.0), (r * 0.94, 0.035), (r * 0.55, 0.05), (r * 0.42, 0.085), (0.0, 0.11)], seg=12)

    def pillar(x, z):
        T = F.at(x, 0, z)
        c = 0.055
        q = [(-HW + c, -HW), (HW - c, -HW), (HW, -HW + c), (HW, HW - c), (HW - c, HW), (-HW + c, HW), (-HW, HW - c), (-HW, -HW + c)]
        S.post(PILLAR.stain(rnd.uniform(0.92, 1.06)), T, q[::-1] + q[-1:], FLOOR_Y, TOP)
        for y0, y1 in ((FLOOR_Y, FLOOR_Y + 0.42),):                        # a shoe of bronze
            P.block(BRONZE.stain(0.9), T, -HW - 0.02, HW + 0.02, y0, y1, -HW - 0.02, HW + 0.02, 0.05, 'x', 'y-')

    def timber():
        for x in COLS:
            pillar(x, -A)
            pillar(x, A)
        for z in COLS[1:-1]:
            pillar(-A, z)
            pillar(A, z)
        for V in (front, left, back, right):
            w = A - HW
            S.block(BEAM, V, -w, w, LOW, HIGH, -0.24, HW + 0.07, 0.03, 'x', 'x-x+')
            S.block(BEAM, V, -w, w, TOP, CEIL + 0.01, -0.24, HW + 0.10, 0.03, 'x', 'x-x+y+')
            long(CEDAR, V, -w, w, HIGH - 0.02, HIGH + 0.18, -0.09, 0.13, 0.01, 'x', 3.0, 'x-x+')
            for x in (-17.2, -6.0, 6.0, 17.2):
                nail(V, x, (LOW + HIGH) / 2, HW + 0.07, 0.17)
        for V in (front, left, right):
            for a, b in zip(COLS, COLS[1:]):
                P.block(BEAM, V, a + HW, b - HW, FLOOR_Y, FLOOR_Y + 0.03, -0.20, 0.20, 0.01, 'x', 'y-x-x+')

    def transoms():
        """Above the lintels: maple boughs carved through cedar, or a row of thin bars."""
        for V in (front, right):
            for i, (a, b) in enumerate(zip(COLS, COLS[1:])):
                x0, x1, y0, y1 = a + HW, b - HW, HIGH + 0.18, TOP
                P.frame(BEAM, V, x0, x1, y0, y1, [(0.0, 0.10), (0.10, 0.10), (0.12, 0.02), (0.12, -0.06)])
                tiled(P, V, 'ranma', x0 + 0.10, x1 - 0.10, y0 + 0.10, y1 - 0.10, 0.02, 7, 2, 0.6, slot='paint', back=False, tint='#ffffff')
        V = left
        for a, b in zip(COLS, COLS[1:]):
            n = 26
            for i in range(n):
                x = a + HW + (b - a - 2 * HW) * (i + 0.5) / n
                P.quad(CEDAR, V, (x - 0.045, HIGH + 0.18, 0.05), (x + 0.045, HIGH + 0.18, 0.05), (x + 0.045, TOP, 0.05), (x - 0.045, TOP, 0.05), 'y', (0, 0, 1))
                for s in (-1, 1):
                    P.quad(CEDAR, V, (x + s * 0.045, HIGH + 0.18, 0.05), (x + s * 0.045, HIGH + 0.18, -0.05), (x + s * 0.045, TOP, -0.05), (x + s * 0.045, TOP, 0.05), 'y', (s, 0, 0))
            long(CEDAR, V, a + HW, b - HW, 8.08, 8.16, -0.06, 0.07, 0.008, 'x', 3.0, 'x-x+')
        V = back                                                          # clay between the timbers
        for a, b in zip(COLS, COLS[1:]):
            S.face(JURAKU, V, rect(a + HW - 0.06, b - HW + 0.06, HIGH + 0.12, TOP + 0.05), 0.0)    # let into the posts, so that no sky shows between
        for a, b in ((-17.69, -6.31), (6.31, 17.69)):
            for i in range(1, 4):
                x = a + (b - a) * i / 4
                P.block(BEAM, V, x - 0.06, x + 0.06, HIGH + 0.18, TOP, 0.0, 0.10, 0.01, 'y', 'z-y-y+')

    def ceiling():
        """Coffers a pace and a half wide, each with a flower painted in a ring."""
        T = lay(CEIL)
        for i in range(12):
            for j in range(12):
                x, z = -18 + 3 * i, -18 + 3 * j
                k = (i * 5 + j * 7 + (i * j) % 5) % 12
                c, r = k % 4, k // 4
                g = 0.99 if (i + j) % 2 else 0.93
                pic(S, T, 'coffers', x + 0.1, x + 2.9, z + 0.1, z + 2.9, 0.0, 0.7, dens=0.62, at=(c / 4 + 0.002, r / 3 + 0.002, (c + 1) / 4 - 0.002, (r + 1) / 3 - 0.002), tint=(g, g * 0.985, g * 0.96))
        y0, w = CEIL - 0.33, 0.13
        for i in range(1, 12):                                            # the bars between them, black lacquer with a thread of gold
            c = -18 + 3 * i
            for j in range(12):
                a, b = -18 + 3 * j, -15 + 3 * j
                a_, b_ = a + (HW if j == 0 else w), b - (HW if j == 11 else w)
                P.quad(GRID, F, (a, y0, c - w), (b, y0, c - w), (b, y0, c + w), (a, y0, c + w), 'x', (0, -1, 0))
                P.quad(GRID, F, (c - w, y0 + 0.004, a), (c + w, y0 + 0.004, a), (c + w, y0 + 0.004, b), (c - w, y0 + 0.004, b), 'y', (0, -1, 0))
                for s in (-1, 1):
                    P.quad(GRID, F, (a_, y0, c + s * w), (b_, y0, c + s * w), (b_, CEIL, c + s * w), (a_, CEIL, c + s * w), 'x', (0, 0, s))
                    P.quad(GRID, F, (c + s * w, y0, a_), (c + s * w, y0, b_), (c + s * w, CEIL, b_), (c + s * w, CEIL, a_), 'x', (s, 0, 0))
        for i in range(1, 12):                                            # a boss of gilt bronze where they cross
            for j in range(1, 12):
                if max(abs(i - 6), abs(j - 6)) >= 2 or (i, j) == (6, 6):
                    P.poly(GILT.stain(1.1), F, [(-18 + 3 * i + 0.17 * math.cos(q), y0 - 0.012, -18 + 3 * j + 0.17 * math.sin(q)) for q in (math.pi / 4 * k for k in range(8))], (0, -1, 0))

    def eaves(V, hips=(True, True)):
        """What can be seen from inside of the roof beyond the pillars: rafters, and the boards on them."""
        y = lambda z: CEIL + 0.02 + (DROP - CEIL) * z / EAVE               # z: how far out
        for a, b in zip(cuts(-A - EAVE, A + EAVE, 4.5), cuts(-A - EAVE, A + EAVE, 4.5)[1:]):
            z0 = [max(0.25, abs(p) - A) for p in (a, b)]
            P.quad(DECK, V, (a, y(z0[0]), -z0[0]), (b, y(z0[1]), -z0[1]), (b, y(EAVE), -EAVE), (a, y(EAVE), -EAVE), 'x', (0, -1, 0.2))
        n = 47
        for i in range(n):
            x = -A - EAVE + 0.2 + (2 * (A + EAVE) - 0.4) * i / (n - 1)
            z0 = max(0.25, abs(x) - A)
            if EAVE - z0 < 0.3:
                continue
            h, w = 0.20, 0.075
            for s in (-1, 1):
                P.quad(BEAM, V, (x + s * w, y(z0) - h, -z0), (x + s * w, y(EAVE) - h, -EAVE), (x + s * w, y(EAVE), -EAVE), (x + s * w, y(z0), -z0), 'x', (s, 0, 0))
            P.quad(BEAM, V, (x - w, y(z0) - h, -z0), (x + w, y(z0) - h, -z0), (x + w, y(EAVE) - h, -EAVE), (x - w, y(EAVE) - h, -EAVE), 'y', (0, -1, 0))
        long(BEAM, V, -A - EAVE, A + EAVE, DROP - 0.28, DROP + 0.06, -EAVE - 0.10, -EAVE + 0.02, 0.01, 'x', 4.5, 'x-x+y+')

    # ---------------------------------------------------------------- the stage before you

    def deck():
        """The boards of the veranda beyond the floor of the room, and a rail with onion caps of bronze."""
        T = flat(FLOOR_Y + 0.012)
        b_ = 0.53
        for i in range(3):                                                # along the front
            z = 19.8 + b_ * i + 0.012
            for a, b in zip(cuts(-EDGE, EDGE, 6.1), cuts(-EDGE, EDGE, 6.1)[1:]):
                S.quad(DECK.stain(rnd.uniform(0.90, 1.04)), T, (a + 0.006, z, 0), (b - 0.006, z, 0), (b - 0.006, z + b_ - 0.02, 0), (a + 0.006, z + b_ - 0.02, 0), 'x', (0, 0, 1))
        for s in (-1, 1):                                                 # and down both sides
            x0, x1 = sorted((s * 19.8, s * STEP))
            for a, b in zip(cuts(-19.8, 19.8, 6.0), cuts(-19.8, 19.8, 6.0)[1:]):
                S.quad(DECK.stain(rnd.uniform(0.90, 1.04)), T, (x0, a + 0.006, 0), (x1, a + 0.006, 0), (x1, b - 0.006, 0), (x0, b - 0.006, 0), 'y', (0, 0, 1))
        V = F.at(0, 0, -EDGE + 0.14)
        posts = [-21.2, -18, -12, -6, 0, 6, 12, 18, 21.2]
        for x in posts:
            P.block(RAIL, V, x - 0.13, x + 0.13, FLOOR_Y, FLOOR_Y + 1.62, -0.13, 0.13, 0.02, 'y', 'y-')
            P.lathe(PATINA, V, [(0.15, 0.0), (0.17, 0.03), (0.17, 0.10), (0.11, 0.15), (0.10, 0.20), (0.15, 0.24), (0.185, 0.33), (0.17, 0.42), (0.10, 0.52), (0.03, 0.61), (0.0, 0.66)], x, FLOOR_Y + 1.60, 0, 14, hard=50)
        for a, b in zip(posts, posts[1:]):
            for y, h in ((0.28, 0.13), (0.80, 0.11)):
                long(RAIL, V, a + 0.13, b - 0.13, FLOOR_Y + y, FLOOR_Y + y + h, -0.055, 0.055, 0.012, 'x', 3.0, 'x-x+')
            for x in cuts(a, b, 1.5)[1:-1]:
                P.block(RAIL, V, x - 0.06, x + 0.06, FLOOR_Y + 0.41, FLOOR_Y + 0.80, -0.045, 0.045, 0.0, 'y', 'y-y+')
                P.block(RAIL, V, x - 0.05, x + 0.05, FLOOR_Y + 0.91, FLOOR_Y + 1.24, -0.04, 0.04, 0.0, 'y', 'y-y+')
            n = max(1, round((b - a) / 3))
            for i in range(n):
                q0, q1 = a + (b - a) * i / n, a + (b - a) * (i + 1) / n
                rod(V, [(q0, FLOOR_Y + 1.30, 0), (q1, FLOOR_Y + 1.30, 0)], 0.075, RAIL, 8)

    def dish_lantern(x, y, z):
        """A bronze lantern that hangs from the eaves by a chain: six sides, a roof that turns up at its corners."""
        T = F.at(x, y, z)
        n = 6
        P.lathe(PATINA, T, [(0.0, 1.86), (0.05, 1.84), (0.08, 1.76), (0.03, 1.70), (0.10, 1.62), (0.16, 1.60)][::-1], seg=10)
        eave = [(0.66 if i % 2 == 0 else 0.53, 1.24 if i % 2 == 0 else 1.17) for i in range(2 * n)]
        for i in range(2 * n):
            a0, a1 = (math.pi * (i + k) / n for k in (0, 1))
            (r0, y0), (r1, y1) = eave[i], eave[(i + 1) % (2 * n)]
            pt = lambda r, h, a: (r * math.cos(a), h, r * math.sin(a))
            m = (a0 + a1) / 2
            for (k0, h0), (k1, h1) in (((1.0, 0.0), (0.55, 0.20)), ((0.55, 0.20), (0.2, 0.44))):
                P.quad(PATINA, T, pt(r0 * k0, y0 + h0, a0), pt(r1 * k0, y1 + h0, a1), pt(r1 * k1, y1 + h1, a1), pt(r0 * k1, y0 + h1, a0), None, (math.cos(m), 1.0, math.sin(m)))
            P.poly(IRONW, T, [pt(r0, y0, a0), pt(r1, y1, a1), (0, 1.16, 0)], (0, -1, 0))
        for i in range(n):
            a0, a1 = (2 * math.pi * (i + k) / n for k in (0, 1))
            p = lambda r, h, a: (r * math.cos(a), h, r * math.sin(a))
            m = (a0 + a1) / 2
            q = (math.cos(m), 0, math.sin(m))
            P.quad(glow('#ffc37a', 1.25), T, p(0.35, 0.36, a0), p(0.35, 0.36, a1), p(0.35, 1.16, a1), p(0.35, 1.16, a0), None, q)
            P.tube(PATINA, T, [p(0.39, 0.28, a0), p(0.39, 1.18, a0)], 0.035, 4)
            for h in (0.36, 0.76, 1.10):
                P.tube(PATINA, T, [p(0.385, h, a0), p(0.385, h, a1)], 0.022, 4)
            mid = 0.385 * math.cos(math.pi / n)
            P.tube(PATINA, T, [(mid * q[0], 0.36, mid * q[2]), (mid * q[0], 1.10, mid * q[2])], 0.016, 4)
        P.lathe(PATINA, T, [(0.0, 0.10), (0.10, 0.10), (0.26, 0.16), (0.48, 0.24), (0.50, 0.30), (0.44, 0.33), (0.0, 0.33)], seg=6, hard=20)
        P.lathe(PATINA, T, [(0.0, -0.08), (0.05, -0.04), (0.06, 0.02), (0.03, 0.10)], seg=8)
        rod(T, [(0, 1.84, 0), (0, 3.3, 0)], 0.018, IRONW, 4)
        R.halo(T, (0, 0.75, 0.42), 1.5, '#ffb765')

    # ---------------------------------------------------------------- the red umbrella on the stage

    def umbrella(T, r=2.35):
        """A great paper umbrella, and under it a bench laid with red felt: tea out of doors."""
        n = 24
        y = lambda t: 4.78 - 1.16 * t ** 1.18
        pt = lambda a, t: (r * t * math.cos(a), y(t), r * t * math.sin(a))
        ts = (0.03, 0.30, 0.55, 0.78, 1.0)
        for up in (1, 0):
            for i in range(n):
                a0, a1 = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n
                m = (a0 + a1) / 2
                for t0, t1 in zip(ts, ts[1:]):
                    lit = 0.5 + 0.5 * math.cos(m + math.pi / 2 - math.radians(SUN[0]))   # the side the sun stands on glows most
                    c = M('plain', '#b3231a', 0.75) if up else M('glow', '#d8301c', emit=(0.50 + 0.42 * lit) * (0.86 + 0.14 * t1))
                    if t0 == 0.78 or t0 == 0.30:                          # two rings of white
                        c = c if t0 == 0.78 else (M('plain', '#e9dcc6', 0.8) if up else M('glow', '#f4cfa0', emit=0.62 + 0.40 * lit))
                    P.quad(c, T.at(0, 0.0 if up else -0.014, 0), pt(a0, t0), pt(a1, t0), pt(a1, t1), pt(a0, t1), None, (0.4 * math.cos(m), 1 if up else -1, 0.4 * math.sin(m)))
        for i in range(n):
            a = 2 * math.pi * i / n
            P.tube(CANE.stain(0.8), T, [(r * t * math.cos(a), y(t) - 0.035, r * t * math.sin(a)) for t in (0.04, 0.5, 1.015)], 0.014, 3)
            if i % 2 == 0:
                P.tube(CANE.stain(0.7), T, [(0.06 * math.cos(a), 3.52, 0.06 * math.sin(a)), (r * 0.48 * math.cos(a), y(0.48) - 0.05, r * 0.48 * math.sin(a))], 0.012, 3)
        P.lathe(LACQ, T, [(0.13, 4.66), (0.12, 4.86), (0.05, 5.02), (0.0, 5.06)], seg=12)
        P.lathe(LACQ, T, [(0.05, 3.40), (0.10, 3.44), (0.10, 3.60), (0.05, 3.64)], seg=10)
        P.lathe(CANE.stain(0.8), T, [(0.055, 0.0), (0.055, 2.4), (0.050, 4.7)], seg=8, tall=True)
        P.lathe(STONE, T, [(0.46, 0.0), (0.46, 0.22), (0.38, 0.30), (0.0, 0.30)], seg=14)

    def bench(T, w=3.5, d=1.55, h=0.92):
        for x in (-w / 2 + 0.16, w / 2 - 0.16):
            for z in (-d / 2 + 0.16, d / 2 - 0.16):
                P.block(CEDAR, T, x - 0.07, x + 0.07, 0.0, h - 0.1, z - 0.07, z + 0.07, 0.008, 'y', 'y-y+')
        P.block(FELT, T, -w / 2, w / 2, h - 0.30, h, -d / 2, d / 2, 0.035, 'x', 'y-')
        U = T.at(-0.55, h, 0.05, yaw=0.12)
        P.block(LACQ, U, -0.55, 0.55, 0.0, 0.05, -0.36, 0.36, 0.015, 'x', 'y-')
        for x, z, c in ((-0.28, -0.05, '#3a3430'), (0.02, 0.14, '#8c5a3c')):
            bowl(U.at(x, 0.05, z), c, 0.9)
        P.lathe(CHINA, U, [(0.10, 0.05), (0.19, 0.075), (0.20, 0.085), (0.0, 0.08)], 0.33, 0, 0.02, 16)
        for i in range(2):                                                # dango: three to a stick
            Q = U.at(0.26 + 0.12 * i, 0.12, 0.03, yaw=0.5 + 0.12 * i)
            rod(Q, [(0, 0, -0.17), (0, 0, 0.26)], 0.007, CANE, 3)
            for j, c in enumerate(('#e7a3a4', '#f0e9db', '#9fb35c')):
                P.ball(M('plain', c, 0.5), Q, 0, 0, -0.12 + 0.105 * j, 0.052, 8, 5)

    def bowl(T, c, k=1.0):
        """A tea bowl with a little bright green tea in it."""
        m = M('plain', c, 0.35)
        P.lathe(m, T, [(0.055, 0.0), (0.06, 0.02), (0.115, 0.05), (0.135, 0.12), (0.132, 0.19), (0.122, 0.192), (0.118, 0.12), (0.0, 0.07)], seg=16, k=k)
        P.lathe(M('plain', '#8fa845', 0.6), T, [(0.119, 0.115), (0.0, 0.118)], seg=14, k=k)

    def brazier(T):
        """A bronze brazier with an iron kettle that is just singing."""
        P.lathe(LACQ, T, [(0.44, 0.0), (0.44, 0.05), (0.40, 0.06), (0.0, 0.06)], seg=24)
        P.lathe(BRONZE.stain(0.75), T, [(0.16, 0.06), (0.20, 0.10), (0.34, 0.20), (0.38, 0.36), (0.33, 0.50), (0.31, 0.56), (0.345, 0.60), (0.31, 0.60), (0.29, 0.52)], seg=26, hard=50)
        P.lathe(glow('#ff7a2a', 0.8), T, [(0.29, 0.50), (0.0, 0.52)], seg=14)
        P.lathe(IRONW, T, [(0.10, 0.50), (0.24, 0.56), (0.30, 0.70), (0.27, 0.86), (0.16, 0.97), (0.13, 1.00), (0.13, 1.03), (0.0, 1.03)], seg=24, hard=50)
        P.lathe(BRONZE, T, [(0.14, 1.03), (0.14, 1.05), (0.03, 1.08), (0.02, 1.10), (0.035, 1.13), (0.0, 1.155)], seg=16)
        for s in (-1, 1):
            P.tube(IRONW, T, [(s * 0.26, 0.86, 0.045), (s * 0.31, 0.90, 0.0), (s * 0.26, 0.86, -0.045)], 0.013, 4)
        R.steam(T, (0.02, 1.12, 0.0), 1.5, 0.42, 0.9, '#e8d9c4')
        U = T.at(0.78, 0.0, 0.12)                                         # the jar of cold water, and a caddy
        P.lathe(M('plain', '#3f5b6b', 0.25), U, [(0.20, 0.0), (0.25, 0.06), (0.27, 0.30), (0.24, 0.46), (0.0, 0.46)], seg=20)
        P.lathe(LACQ, U, [(0.25, 0.46), (0.25, 0.49), (0.03, 0.51), (0.03, 0.55), (0.0, 0.56)], seg=20)

    # ---------------------------------------------------------------- to your right: moss, gravel and stone

    def rise(x, z):
        """How high the garden lies: level gravel, then a bank of moss that climbs to the wall."""
        t = max(0.0, x - 25.4 - 1.5 * math.sin(z * 0.31 + 0.6) - 0.8 * math.sin(z * 0.83))
        return -2.30 + 0.030 * (x - 20.6) + 0.95 * (1 - math.exp(-(t / 3.4) ** 1.6)) + 0.10 * math.sin(x * 1.9 + z * 0.7) * min(1.0, t)

    def garden():
        z0, z1 = -22.4, 39.0
        nx, nz = 5, 28
        for i in range(nx):
            for j in range(nz):
                x = [STEP - 0.1 + (28.6 - STEP + 0.1) * k / nx for k in (i, i + 1)]
                z = [z0 + (z1 - z0) * k / nz for k in (j, j + 1)]
                g = lambda a: -2.30 + 0.030 * (a - 20.6)
                P.poly(GRAVEL, F, [(x[0], g(x[0]), z[0]), (x[1], g(x[1]), z[0]), (x[1], g(x[1]), z[1]), (x[0], g(x[0]), z[1])], (0, 1, 0), [(x[0], z[0]), (x[1], z[0]), (x[1], z[1]), (x[0], z[1])])

        def bank(u, v):
            z = z0 + (z1 - z0) * v
            edge = 25.4 + 1.5 * math.sin(z * 0.31 + 0.6) + 0.8 * math.sin(z * 0.83) - 0.10
            x = edge + (WALLX + 0.2 - edge) * u
            return (x, rise(x, z) - (0.14 if u == 0 else 0.0), z)
        P.grid(MOSS, F, bank, 9, 52, 8.0, z1 - z0, (0, 1, 0))
        P.quad(IRONW, F, (STEP - 0.03, FLOOR_Y + 0.01, z0), (STEP - 0.03, FLOOR_Y + 0.01, z1), (STEP - 0.03, -2.5, z1), (STEP - 0.03, -2.5, z0), None, (1, 0, 0))
        for x, z, r, h, y in ((23.6, -12.5, 0.95, 1.25, -2.3), (24.5, -10.9, 0.62, 0.62, -2.25), (22.9, -10.8, 0.40, 0.34, -2.3), (27.8, -14.6, 1.3, 1.0, -1.9), (24.0, 4.4, 0.72, 0.55, -2.25), (28.2, 6.6, 1.05, 1.35, -1.75),
                              (29.1, 8.1, 0.70, 0.62, -1.55), (22.1, 13.6, 0.55, 0.42, -2.3), (26.5, 15.6, 1.2, 0.9, -2.0)):
            stone_(F.at(x, y, z, yaw=rnd.uniform(0, 6)), r, h)
        for x, z, r, k in ((29.6, -17.0, 1.5, 0), (30.4, -9.6, 1.25, 1), (28.9, -8.2, 0.95, 0), (30.3, 1.2, 1.35, 2), (28.6, 2.6, 0.85, 0), (30.5, 10.6, 1.55, 0), (28.9, 12.2, 1.05, 1), (30.6, 17.2, 1.4, 2), (29.4, 24.5, 1.8, 0), (30.5, 30.0, 1.9, 1), (24.9, -19.6, 1.35, 0), (27.4, -20.2, 1.5, 1), (22.4, -20.4, 1.1, 2)):
            bush(F.at(x, rise(x, z) - 0.1, z), r, k)
        for i in range(9):                                                # ferns at the feet of the stones, and some grass
            x, z = ((23.2, -11.6), (24.9, -12.6), (28.6, 5.4), (27.3, 7.4), (24.8, 4.9), (25.8, 14.6), (28.1, -13.2), (22.2, 12.4), (24.1, 9.6))[i]
            for a in (0.4, 1.9):
                pic(P, F.at(x, rise(x, z) - 0.06, z, yaw=-math.pi / 2 + a - 1.0, pitch=-0.35), 'fern' if i % 3 else 'sedge', -0.62, 0.62, 0.0, 0.80, 0.0, 0.7, True, PAPERY[i % 4], slot='paint', nrm=(0, 0.8, 0.6))
        for _ in range(70):                                               # what has come down since the morning
            x, z = rnd.uniform(21.2, 31.5), rnd.gauss(-4.0, 6.0)
            if not -21 < z < 18:
                continue
            w = rnd.uniform(0.09, 0.14)
            pic(P, F.at(x, rise(x, z) + 0.03, z, yaw=rnd.uniform(0, 6), pitch=-math.pi / 2 + rnd.uniform(-0.3, 0.3)), rnd.choice(('red', 'red', 'fire', 'gold')), -w, w, -w, w, 0.0, 0.7, True, slot='paint')

    def stone_(T, r, h, m=None, seg=10, rings=6):
        """A rock that has lain there longer than the garden."""
        q = [rnd.uniform(0, 6.283) for _ in range(5)]

        def fn(u, v):
            a, b = 2 * math.pi * u, math.pi * (0.5 - 0.62 * v)
            k = 1 + 0.20 * math.sin(2 * a + q[0]) + 0.12 * math.sin(3 * a + q[1] + 2.0 * b) + 0.10 * math.sin(5 * a + q[2]) * math.cos(3 * b + q[3])
            c = max(0.0, math.cos(b)) ** 0.62
            return (r * k * c * math.cos(a), h * (0.98 if b > 0 else 1.0) * (abs(math.sin(b)) ** 0.78 * (1 if b > 0 else -1)) * (1 + 0.10 * math.sin(2 * a + q[4])), r * k * c * math.sin(a))
        P.grid(m or ROCK.stain(rnd.uniform(0.82, 1.15)), T, fn, seg, rings, 2 * math.pi * r, 2 * h, (0, 1, 0))

    def bush(T, r, k=0):
        """An azalea clipped round as a pebble; here and there one has turned."""
        m = M('moss', ('#b9c494', '#c8b478', '#a8b88c')[k], 1.0)
        q = rnd.uniform(0, 6)

        def fn(u, v):
            a, b = 2 * math.pi * u, math.pi / 2 * (1 - 1.15 * v)
            w = 1 + 0.05 * math.sin(3 * a + q) + 0.035 * math.sin(7 * a + 3 * b + q)
            return (1.12 * r * w * math.cos(b) ** 0.85 * math.cos(a) if b > 0 else 1.12 * r * w * math.cos(a) * (1 + 0.3 * b), r * 0.80 * w * math.sin(b), r * w * math.cos(b) ** 0.85 * math.sin(a) if b > 0 else r * w * math.sin(a) * (1 + 0.3 * b))
        P.grid(m, T, fn, 14, 6, 2 * math.pi * r, 1.6 * r, (0, 1, 0))

    def yukimi(T, k=1.0):
        """A stone lantern for looking at snow: a wide hat on short bowed legs, and a small light in it."""
        T = T.at(0, 0, 0, scale=k)
        for i in range(4):
            a = math.pi / 4 + math.pi / 2 * i
            c, s = math.cos(a), math.sin(a)
            horn(P, STONE, T, [(0.62 * c, -0.1, 0.62 * s), (0.60 * c, 0.22, 0.60 * s), (0.50 * c, 0.44, 0.50 * s), (0.30 * c, 0.56, 0.30 * s)], [0.13, 0.12, 0.13, 0.14], 7, 6)
        P.lathe(STONE, T, [(0.0, 0.52), (0.50, 0.54), (0.62, 0.62), (0.62, 0.74), (0.50, 0.78), (0.0, 0.78)], seg=12, hard=20)
        n = 6
        for i in range(n):
            a0, a1 = (2 * math.pi * (i + j) / n for j in (0, 1))
            p = lambda r, h, a: (r * math.cos(a), h, r * math.sin(a))
            m = (a0 + a1) / 2
            P.quad(glow('#ffc887', 0.95), T, p(0.33, 0.78, a0), p(0.33, 0.78, a1), p(0.33, 1.22, a1), p(0.33, 1.22, a0), None, (math.cos(m), 0, math.sin(m)))
            P.tube(STONE, T, [p(0.40, 0.76, a0), p(0.40, 1.24, a0)], 0.075, 5)
            for h in (0.82, 1.18):
                P.tube(STONE, T, [p(0.39, h, a0), p(0.39, h, a1)], 0.05, 4)
        P.lathe(STONE, T, [(0.0, 1.20), (0.60, 1.20), (1.12, 1.16), (1.20, 1.20), (1.16, 1.28), (0.72, 1.44), (0.34, 1.62), (0.20, 1.72), (0.17, 1.75)], seg=18, hard=50)
        P.lathe(STONE, T, [(0.12, 1.73), (0.20, 1.80), (0.19, 1.90), (0.10, 2.00), (0.0, 2.08)], seg=10)
        P.lathe(M('moss', '#d8e0b8', 1.0), T, [(0.70, 1.465), (0.36, 1.635), (0.20, 1.735)], seg=14)
        R.halo(T, (-0.45, 1.0, 0.0), 1.2, '#ffbf78')

    def tall_lantern(T, k=1.0):
        """The kind that stands in rows on the way to a shrine."""
        T = T.at(0, 0, 0, scale=k)
        P.lathe(STONE, T, [(0.0, 0.0), (0.72, 0.0), (0.70, 0.16), (0.52, 0.20), (0.46, 0.32), (0.26, 0.40), (0.24, 1.10), (0.29, 1.16), (0.29, 1.26), (0.24, 1.32), (0.25, 2.05), (0.34, 2.16), (0.62, 2.30), (0.62, 2.44), (0.0, 2.44)], seg=12, hard=30)
        n = 6
        for i in range(n):
            a0, a1 = (2 * math.pi * (i + j) / n for j in (0, 1))
            p = lambda r, h, a: (r * math.cos(a), h, r * math.sin(a))
            m = (a0 + a1) / 2
            P.quad(glow('#ffc887', 1.0), T, p(0.32, 2.44, a0), p(0.32, 2.44, a1), p(0.32, 3.0, a1), p(0.32, 3.0, a0), None, (math.cos(m), 0, math.sin(m)))
            P.tube(STONE, T, [p(0.39, 2.42, a0), p(0.39, 3.02, a0)], 0.075, 5)
            for h in (2.50, 2.95):
                P.tube(STONE, T, [p(0.38, h, a0), p(0.38, h, a1)], 0.05, 4)
        P.lathe(STONE, T, [(0.0, 2.98), (0.55, 2.98), (0.84, 2.98), (0.90, 3.10), (0.62, 3.22), (0.36, 3.42), (0.22, 3.56)], seg=6, hard=30)
        P.lathe(STONE, T, [(0.14, 3.54), (0.22, 3.64), (0.20, 3.76), (0.09, 3.90), (0.0, 4.00)], seg=10)
        R.halo(T, (0.4, 2.72, 0.0), 1.3, '#ffbf78')

    def basin(T):
        """A stone hollowed for water beside the veranda, and a pipe of bamboo that fills it, drop by drop."""
        r = 0.86
        stone_(T.at(0, 0.0, 0), r * 0.98, 1.30, STONE.stain(0.86), 16, 7)
        P.lathe(STONE, T, [(r * 0.98, 1.02), (r * 0.90, 1.32), (0.60, 1.38), (0.56, 1.34), (0.54, 1.26)], seg=22, hard=60)
        P.lathe(M('water', '#2c3a34', 0.03), T, [(0.55, 1.285), (0.0, 1.285)], seg=18)
        rod(T, [(0.98, -0.2, 0.30), (0.98, 2.02, 0.30)], 0.085, GREEN, 8)
        P.lathe(CANE, T, [(0.0, 2.05), (0.085, 2.02)][::-1], 0.98, 0, 0.30, 8)
        rod(T, [(1.10, 1.92, 0.34), (0.20, 1.66, 0.06)], 0.060, CANE, 8)
        P.lathe(IRONW, T.at(0.198, 1.660, 0.0595, yaw=math.atan2(-0.9, -0.28), pitch=math.pi / 2 + 0.27), [(0.046, 0.003), (0.0, 0.003)], seg=8)
        R.waters.append((*T((0.17, 1.63, 0.05)), 0.0, 0.34, 0.05))
        for z in (-0.50, 0.42):                                           # two canes laid across, and a dipper on them
            rod(T, [(-0.62, 1.42, z), (0.60, 1.42, z)], 0.028, GREEN, 6)
        rod(T, [(-0.10, 1.47, -0.75), (-0.30, 1.50, 0.62)], 0.018, CANE, 5)
        P.lathe(CANE, T, [(0.0, 1.45), (0.11, 1.45), (0.115, 1.62), (0.10, 1.62), (0.0, 1.56)], -0.32, 0, 0.70, 12)

    def deer_scarer(T):
        """A bamboo that fills with water, tips, empties, and falls back on its stone with a knock."""
        for z in (-0.20, 0.20):
            rod(T, [(0, -0.2, z), (0, 0.92, z)], 0.05, GREEN, 6)
        rod(T, [(0, 0.72, -0.24), (0, 0.72, 0.24)], 0.022, CANE, 5)
        rod(T, [(0.95, -0.2, 0.0), (0.95, 1.52, 0.0)], 0.07, GREEN, 7)
        rod(T, [(1.02, 1.46, 0), (0.42, 1.30, 0)], 0.045, CANE, 7)
        R.waters.append((*T((0.40, 1.28, 0.0)), 0.0, 0.38, 0.04))
        with R.moving(kind='tip', at=tuple(round(v, 3) for v in T((0, 0.72, 0))), axis=tuple(round(v, 4) for v in T.d((0, 0, 1))), amp=0.62, beat=11.0):
            rod(T, [(-1.02, 0.48, 0), (0.0, 0.73, 0), (0.62, 0.885, 0)], 0.085, CANE.stain(1.08), 9)
            P.lathe(GREEN, T, [(0.090, -0.02), (0.102, 0.0), (0.090, 0.02)], 0, 0.73, 0, 9)
        stone_(T.at(-1.02, -0.12, 0), 0.34, 0.50)

    def wall():
        """The garden's wall: ochre clay with five white lines, under a little roof of tiles."""
        V = F.at(WALLX, 0, 0, yaw=-math.pi / 2)                           # its face looks at the pavilion; x runs along the world's z
        y0, y1, a, b = -1.95, 0.95, -23.0, 39.5
        clay = M('plaster', '#d9a868', 1.0)
        q = cuts(a, b, 2.5)
        hs = [y0]
        for i in range(5):
            h = y0 + (y1 - y0) * (0.20 + 0.17 * i)
            hs += [h, h + 0.075]
        hs.append(y1)
        for c, d in zip(q, q[1:]):
            for i, (h0, h1) in enumerate(zip(hs, hs[1:])):
                P.quad(clay if i % 2 == 0 else M('plain', '#efe6d4', 0.9), V, (c, h0, 0), (d, h0, 0), (d, h1, 0), (c, h1, 0), 'x', (0, 0, 1))
        W = F.at(0, 0, -23.0)                                              # and its return, that closes the garden's end
        for c, d in zip(cuts(21.6, WALLX, 2.6), cuts(21.6, WALLX, 2.6)[1:]):
            for i, (h0, h1) in enumerate(zip(hs, hs[1:])):
                P.quad(clay if i % 2 == 0 else M('plain', '#efe6d4', 0.9), W, (c, h0, 0), (d, h0, 0), (d, h1, 0), (c, h1, 0), 'x', (0, 0, 1))
        for U, c0, c1 in ((V, a - 0.9, b), (W, 21.2, WALLX + 0.9)):
            for c, d in zip(cuts(c0, c1, 2.5), cuts(c0, c1, 2.5)[1:]):
                P.quad(BEAM, U, (c, y1, 0.0), (d, y1, 0.0), (d, y1 + 0.02, 0.55), (c, y1 + 0.02, 0.55), 'x', (0, -1, 0))
                P.quad(TILE, U, (c, y1 + 0.02, 0.62), (d, y1 + 0.02, 0.62), (d, y1 + 0.13, 0.62), (c, y1 + 0.13, 0.62), 'x', (0, 0, 1))
                P.quad(TILE.stain(0.8), U, (c, y1 + 0.13, 0.62), (d, y1 + 0.13, 0.62), (d, y1 + 0.55, -0.05), (c, y1 + 0.55, -0.05), 'x', (0, 0.8, 0.5))
            n = round((c1 - c0) / 0.40)
            for i in range(n):                                            # round tiles down the slope, each with its end
                x = c0 + (c1 - c0) * (i + 0.5) / n
                pts = lambda t, h: [(x + 0.085 * math.cos(a_), y1 + 0.13 + 0.42 * t + h + 0.075 * math.sin(a_), 0.63 - 0.68 * t) for a_ in (0.0, math.pi / 3, 2 * math.pi / 3, math.pi)]
                p0, p1 = pts(0, 0), pts(1, 0)
                for j in range(3):
                    m = math.pi / 6 + math.pi / 3 * j
                    P.quad(TILE.stain(1.15), U, p0[j], p1[j], p1[j + 1], p0[j + 1], None, (math.cos(m), math.sin(m), 0.3))
                P.poly(TILE.stain(1.4), U, [(x + 0.095 * math.cos(q_), y1 + 0.13 + 0.095 * math.sin(q_), 0.645) for q_ in (math.pi / 3 * k for k in range(6))], (0, 0, 1))
            for c, d in zip(cuts(c0, c1, 5), cuts(c0, c1, 5)[1:]):
                P.block(TILE, U, c, d, y1 + 0.52, y1 + 0.72, -0.16, 0.06, 0.03, 'x', 'x-x+y-')

    # ---------------------------------------------------------------- to your left: the bamboo grove

    def grove():
        z0, z1 = -23.5, 24.0
        lie = lambda x, z: -2.35 + 0.055 * (abs(x) - 20.6) + 0.16 * math.sin(z * 0.5 + x) + 0.10 * math.sin(z * 1.3)

        def litter(u, v):
            x, z = -STEP + 0.1 - 15.5 * u, z0 + (z1 - z0) * v
            return (x, lie(x, z), z)
        P.grid(M('moss', '#c99a6a', 1.0), F, litter, 6, 26, 15.5, z1 - z0, (0, 1, 0))
        P.quad(IRONW, F, (-STEP + 0.03, FLOOR_Y + 0.01, z1), (-STEP + 0.03, FLOOR_Y + 0.01, z0), (-STEP + 0.03, -2.5, z0), (-STEP + 0.03, -2.5, z1), None, (-1, 0, 0))
        skins = ('#6d8a3a', '#7f9a48', '#5f7a34', '#8f9c50', '#a3a35c')
        at = [(-23.2, -20.4), (-26.4, -16.6), (-23.4, -14.2), (-29.6, -12.8), (-24.2, -10.4), (-27.6, -6.4), (-23.6, -4.4), (-31.2, -2.6), (-25.4, -0.4), (-28.8, 2.6),
              (-23.7, 4.6), (-26.4, 7.2), (-30.6, 9.6), (-24.6, 11.6)]
        for x, z in at:
            culm(F.at(x, lie(x, z) - 0.1, z), rnd.choice(skins), rnd.uniform(0.14, 0.23), rnd.uniform(12.5, 14.5))
        # a fence of canes tied with black cord
        V = F.at(-21.5, 0, 0, yaw=math.pi / 2)                             # x runs along the world's -z
        g = lambda x: lie(-21.5, -x)
        for i in range(-13, 15):
            x = 1.5 * i
            rod(V, [(x, g(x) - 0.1, -0.05), (x, -0.60, -0.05)], 0.070, CANE.stain(0.72), 6)
            for k in (0.5, 1.0):
                rod(V, [(x + k, g(x) - 0.1, 0.03), (x + k, -0.72 + 0.05 * math.sin(9 * x + k), 0.03)], 0.042, CANE.stain(rnd.uniform(0.85, 1.12)), 5)
        for y in (-1.75, -1.25, -0.88):
            for c, d in zip(cuts(-20.0, 22.0, 3.0), cuts(-20.0, 22.0, 3.0)[1:]):
                rod(V, [(c, y, 0.09), (d, y, 0.09)], 0.040, CANE.stain(0.98), 5)

    def culm(T, c, r, h):
        """One bamboo: a jointed pole that leans a little, its leaves in loose sprays."""
        lx, lz = rnd.uniform(-1.2, 1.2), rnd.uniform(-1.3, 1.3)
        at = lambda t: (lx * t ** 2.2, h * t, lz * t ** 2.2)
        m = M('plain', c, 0.34)
        n = 12
        P.tube(m, T, [at(j / 7) for j in range(8)], r, 7)
        for j in range(1, n):
            p = at((j + 0.3 * math.sin(j)) / n)
            P.lathe(M('plain', '#c9c79a', 0.55), T, [(r * 0.99, -0.035), (r * 1.10, 0.0), (r * 0.99, 0.03)], *p, seg=7)
        for j in range(9):
            p = at(rnd.uniform(0.50, 0.98) if j else rnd.uniform(0.34, 0.50))
            w = rnd.uniform(0.95, 1.45)
            pic(P, T.at(p[0], p[1], p[2], yaw=math.pi / 2 + rnd.uniform(-0.9, 0.9), pitch=rnd.uniform(-0.25, 0.2), roll=rnd.uniform(-0.5, 0.5)), rnd.choice(('sasa', 'sasa2')), -w, w, -1.25 * w, 0.55 * w, 0.0, 0.55, True, rnd.choice(('#dfe8cf', '#cfdcb8', '#bccda4', '#e6e2b4')), slot='paint', nrm=(0, 0.45, 0.9))

    def screens():
        """The last bay on that side is closed with four paper screens; the grove draws on them."""
        V = left
        x0, x1 = -A + HW - 0.03, -6 - HW + 0.03
        w = (x1 - x0) / 4
        y0, y1 = FLOOR_Y + 0.03, LOW + 0.03
        for i in range(4):
            a, b, z = x0 + w * i, x0 + w * (i + 1), (0.05 if i in (1, 2) else -0.05)
            a, b = a - (0.05 if i in (2,) else 0.0), b + (0.05 if i in (1,) else 0.0)
            f, foot = 0.115, 1.35
            tiled(P, V, 'shoji', a + f, b - f, y0 + foot, y1 - f, z - 0.02, 3, 5, 0.9, slot='view', emit=1.0) if False else None
            for r in range(6):                                            # paper, row by row, brighter toward the top
                for c in range(2):
                    p0, p1 = a + f + (b - a - 2 * f) * c / 2, a + f + (b - a - 2 * f) * (c + 1) / 2
                    q0, q1 = y0 + foot + (y1 - f - y0 - foot) * r / 6, y0 + foot + (y1 - f - y0 - foot) * (r + 1) / 6
                    g = 0.86 + 0.024 * r
                    pic(P, V, 'shoji', p0, p1, q0, q1, z - 0.02, 0.9, slot='view', emit=1.0, tint=(g, g * 0.995, g * 0.97), at=((i + c / 2) / 4, r / 6, (i + (c + 1) / 2) / 4, (r + 1) / 6))
            for p, q in ((a, a + f), (b - f, b)):
                long(CEDAR, V, p, q, y0, y1, z - 0.05, z + 0.05, 0.008, 'y', 2.8, 'y-y+')
            for p, q in ((y0, y0 + 0.16), (y0 + foot - 0.10, y0 + foot), (y1 - f, y1)):
                P.block(CEDAR, V, a + f, b - f, p, q, z - 0.045, z + 0.045, 0.006, 'x', 'x-x+')
            P.quad(CEDAR.stain(0.9), V, (a + f, y0 + 0.16, z - 0.015), (b - f, y0 + 0.16, z - 0.015), (b - f, y0 + foot - 0.1, z - 0.015), (a + f, y0 + foot - 0.1, z - 0.015), 'x', (0, 0, 1))
            for c in range(1, 4):
                x = a + f + (b - a - 2 * f) * c / 4
                long(CEDAR, V, x - 0.022, x + 0.022, y0 + foot, y1 - f, z - 0.02, z + 0.03, 0.0, 'y', 2.6, 'y-y+z-')
            for r in range(1, 9):
                y = y0 + foot + (y1 - f - y0 - foot) * r / 9
                P.block(CEDAR, V, a + f, b - f, y - 0.022, y + 0.022, z - 0.02, z + 0.026, 0.0, 'x', 'x-x+z-')
            s = 1 if i % 2 == 0 else -1
            P.lathe(IRONW, V.at((b - 0.06) if s > 0 else (a + 0.06), 1.0, z + 0.052, pitch=math.pi / 2), [(0.045, 0.0), (0.045, 0.004), (0.0, 0.004)], seg=10)
        R.area(V, (-12.0, 3.1, 0.25), (-12.0, 2.0, 6.0), '#fff0d2', 420, 11.0, 6.4)

    # ---------------------------------------------------------------- behind you

    def alcove():
        """The place of honour: a raised floor with a black sill, a scroll and a branch; a crooked post; two shelves that miss each other."""
        V = back
        x0, x1, px, deep, y0, y1 = -6 + HW, 6 - HW, 1.35, 2.5, FLOOR_Y + 0.44, 6.05
        sand = M('plaster', '#d8c598', 1.0)
        S.face(sand, V, rect(x0 - 0.06, px, y0, LOW + 0.1), -deep)                # its back, its sides, its ceiling
        S.face(sand.stain(0.96), V, rect(px, x1 + 0.06, y0 - 0.4, LOW + 0.1), -deep)
        for x, n in ((x0 - 0.03, 1), (x1 + 0.03, -1)):
            S.quad(sand, V, (x, FLOOR_Y, -deep), (x, FLOOR_Y, 0), (x, LOW + 0.1, 0), (x, LOW + 0.1, -deep), 'y', (n, 0, 0))
        S.quad(CEDAR, V, (x0 - 0.06, LOW + 0.09, 0), (x1 + 0.06, LOW + 0.09, 0), (x1 + 0.06, LOW + 0.09, -deep), (x0 - 0.06, LOW + 0.09, -deep), 'x', (0, -1, 0))
        S.block(sand, V, x0, px, y1, LOW + 0.05, -0.62, -0.42, 0.02, 'x', 'x-x+y+')                 # a short curtain of wall over it
        P.block(CEDAR.stain(1.2), V, x0, px, y1 - 0.20, y1, -0.66, -0.38, 0.02, 'x', 'x-x+')
        # the raised floor: one board of old keyaki behind a sill of black lacquer
        S.quad(dyed('timber', '#a9754a', 0.7), V, (x0, y0, -0.36), (px, y0, -0.36), (px, y0, -deep), (x0, y0, -deep), 'x', (0, 1, 0))
        P.block(LACQ, V, x0, px - 0.12, FLOOR_Y, y0 + 0.012, -0.62, -0.32, 0.03, 'x', 'y-z-')
        # the post, a maple trunk that only lost its bark
        pts = [(px + 0.02, FLOOR_Y, -0.46), (px - 0.10, 0.6, -0.42), (px + 0.09, 2.6, -0.52), (px - 0.05, 4.6, -0.44), (px + 0.03, LOW + 0.1, -0.48)]
        horn(P, M('plain', '#a9754a', 0.34), V, pts, [0.25, 0.21, 0.19, 0.20, 0.19], 10, 14)
        for y, a in ((1.1, 0.4), (3.5, 1.4), (5.1, 0.9)):
            P.ball(M('plain', '#7a4c2e', 0.5), V, px + 0.13 * math.cos(a), y, -0.46 + 0.17 * math.sin(a), 0.085, 8, 5)
        S.quad(sand, V, (px, FLOOR_Y, -deep), (px, FLOOR_Y, -0.5), (px, LOW + 0.1, -0.5), (px, LOW + 0.1, -deep), 'y', (-1, 0, 0))
        S.quad(sand, V, (px + 0.10, FLOOR_Y, -0.5), (px + 0.10, FLOOR_Y, -deep), (px + 0.10, LOW + 0.1, -deep), (px + 0.10, LOW + 0.1, -0.5), 'y', (1, 0, 0))
        # the scroll
        cx, h0, h1, hw, z = -2.35, -0.72, 5.72, 1.10, -deep + 0.07
        pic(S, V, 'scroll', cx - hw, cx + hw, h0, h1, z, 0.8, dens=2.0)
        for y, r, k in ((h0, 0.085, 0.16), (h1, 0.05, 0.03)):
            rod(V, [(cx - hw - k, y, z + 0.03), (cx + hw + k, y, z + 0.03)], r, LACQ, 8)
            if k > 0.1:
                for s in (-1, 1):
                    P.lathe(CHINA, V.at(cx + s * (hw + k), y, z + 0.03, roll=-s * math.pi / 2), [(0.105, -0.05), (0.105, 0.05), (0.0, 0.06)], seg=10)
        rod(V, [(cx - 0.8, h1, z + 0.02), (cx, h1 + 0.42, z), (cx + 0.8, h1, z + 0.02)], 0.012, M('plain', '#7a5a34', 0.8), 4)
        # flowers of the season on a dark stand, and a censer
        T = V.at(-4.65, y0, -1.35)
        P.block(LACQ, T, -0.52, 0.52, 0.0, 0.09, -0.36, 0.36, 0.02, 'x', 'y-')
        vase(T.at(0, 0.09, 0), 'bottle', M('plain', '#7e9a8e', 0.2), 1.30)
        for i, (n, w, a, q, l) in enumerate((('eda', 1.35, 0.15, -0.10, 0.35), ('eda2', 1.15, -0.5, 0.12, -0.45), ('eda', 1.0, 0.9, 0.2, 0.0))):
            pic(P, T.at(0.0, 1.28, 0.02 * i, yaw=a, pitch=q, roll=l), n, -w, w, -0.12 * w, 1.67 * w, 0.0, 0.7, True, slot='paint', nrm=(0, 0.3, 1))
        for i, (x, y, z_) in enumerate(((-0.22, 1.52, 0.18), (0.20, 1.44, 0.24), (0.02, 1.78, 0.16))):
            pic(P, T.at(x, y, z_, pitch=-0.35, yaw=x), 'kiku' if i % 2 == 0 else 'kiku2', -0.26, 0.26, -0.26, 0.26, 0.0, 0.7, True, slot='paint')
        T = V.at(-0.55, y0, -1.45)
        P.lathe(LACQ, T, [(0.0, 0.0), (0.34, 0.0), (0.34, 0.06), (0.0, 0.06)], seg=20)
        P.lathe(BRONZE.stain(0.8), T, [(0.07, 0.06), (0.16, 0.14), (0.22, 0.28), (0.19, 0.40), (0.22, 0.44), (0.17, 0.44), (0.0, 0.38)], seg=18)
        for i in range(3):
            a = 2.094 * i + 0.5
            P.tube(BRONZE.stain(0.8), T, [(0.13 * math.cos(a), 0.17, 0.13 * math.sin(a)), (0.19 * math.cos(a), 0.06, 0.19 * math.sin(a))], 0.022, 5)
        R.steam(T, (0, 0.46, 0), 2.2, 0.20, 0.5, '#e8dcc8')
        # the shelves
        dark = dyed('timber', '#7a4c30', 0.6)
        lo = y0 - 0.12
        S.quad(dark, V, (px + 0.1, lo, -0.30), (x1, lo, -0.30), (x1, lo, -deep), (px + 0.1, lo, -deep), 'x', (0, 1, 0))
        P.block(dark, V, px + 0.1, x1, FLOOR_Y, lo + 0.012, -0.42, -0.30, 0.02, 'x', 'y-z-')
        cab = 4.55                                                         # two little doors of gold leaf above
        P.block(LACQ, V, px + 0.1, x1, cab - 0.09, cab, -deep, -0.72, 0.015, 'x', 'x-x+z-')
        for i in range(2):
            a, b = px + 0.12 + (x1 - px - 0.14) * i / 2, px + 0.12 + (x1 - px - 0.14) * (i + 1) / 2
            z_ = -0.92 + 0.06 * i
            pic(S, V, 'fusuma', a + 0.06, b - 0.06, cab + 0.06, LOW - 0.02, z_, 0.45, dens=1.6, at=(0.30 + 0.24 * i, 0.42, 0.54 + 0.24 * i, 0.68))
            P.frame(LACQ, V, a, b, cab, LOW + 0.05, [(0.0, z_ - 0.02), (0.0, z_ + 0.045), (0.06, z_ + 0.045), (0.06, z_)])
            P.lathe(BRONZE, V.at((b - 0.28) if i == 0 else (a + 0.28), cab + 0.75, z_ + 0.005, pitch=math.pi / 2), [(0.10, 0.0), (0.10, 0.02), (0.07, 0.02), (0.06, 0.005), (0.0, 0.005)], seg=16)
        mid = (px + 0.1 + x1) / 2
        for a, b, y in ((px + 0.1, mid + 0.35, 2.75), (mid - 0.35, x1, 1.55)):
            S.block(dark, V, a, b, y - 0.10, y, -deep, -0.95, 0.02, 'x', 'z-')
        P.block(dark, V, mid - 0.05, mid + 0.05, 1.55, 2.65, -1.75, -1.55, 0.01, 'y', 'y-y+')
        P.tube(dark, V, [(x1 - 0.05, 1.60, -0.96), (x1 - 0.30, 1.60, -0.95), (x1 - 0.42, 1.60, -0.95)], 0.035, 5)
        T = V.at(px + 1.25, 2.75, -1.75)                                   # a fan on its stand; caddies; a box; books
        P.block(LACQ, T, -0.40, 0.40, 0.0, 0.06, -0.12, 0.12, 0.01, 'x', 'y-')
        pic(P, T.at(0, 0.05, 0.0, pitch=-0.16), 'ogi', -0.92, 0.92, 0.0, 1.04, 0.0, 0.5, True, slot='paint', nrm=(0, 0.2, 1))
        T = V.at(x1 - 1.05, 1.55, -1.70)
        for i, (x, z_, c) in enumerate(((-0.42, 0.10, '#130d0c'), (0.02, -0.12, '#7a1c14'), (0.42, 0.14, '#130d0c'))):
            natsume(T.at(x, 0, z_), c, 1.35)
        T = V.at(px + 1.15, lo, -1.55)
        P.block(M('plain', '#1a1210', 0.16), T, -0.52, 0.52, 0.0, 0.52, -0.36, 0.36, 0.03, 'x', 'y-')
        P.block(GILT, T, -0.525, 0.525, 0.33, 0.352, -0.365, 0.365, 0.0, 'x', 'y-y+')
        pic(S, T, 'makie', -0.40, 0.40, 0.02, 0.32, 0.364, 0.35, dens=2.2, at=(0.05, 0.3, 0.95, 0.66))
        T = V.at(x1 - 1.15, lo, -1.55)
        for i in range(4):                                                 # books sewn with thread, lying flat
            P.block(M('plain', ('#31495a', '#6b2a24', '#4c5a38', '#8a6a3c')[i], 0.7), T.at(0.03 * (-1) ** i, 0.095 * i, 0, yaw=0.05 * (-1) ** i), -0.36, 0.36, 0.0, 0.085, -0.50, 0.50, 0.01, 'z', 'y-')
        moon = T.at(0.02, 0.39, 0.0)
        P.lathe(M('plain', '#c8b48c', 0.3), moon, [(0.10, 0.0), (0.12, 0.02), (0.23, 0.10), (0.27, 0.22), (0.255, 0.22), (0.21, 0.11), (0.0, 0.05)], seg=20)
        # light that falls from behind the short wall
        R.area(V, ((x0 + px) / 2, LOW - 0.05, -1.30), ((x0 + px) / 2, 0.0, -deep), '#ffe0b0', 150, px - x0 - 0.4, 0.7)
        R.area(V, ((px + x1) / 2, cab - 0.12, -1.5), ((px + x1) / 2, 0.0, -1.9), '#ffe0b0', 34, 3.6, 0.5)
        # what is written above: its frame leans out a little, as they do
        T = V.at(0, HIGH + 0.34, 0.20, pitch=0.14)
        P.block(LACQ, T, -2.62, 2.62, -0.02, 1.52, -0.08, 0.0, 0.01, 'x', 'z-')
        pic(S, T, 'plaque', -2.45, 2.45, 0.02, 1.50, 0.006, 0.5, dens=1.6)
        P.frame(GILT, T, -2.60, 2.60, -0.12, 1.64, [(0.0, -0.02), (0.0, 0.07), (0.05, 0.10), (0.12, 0.06), (0.16, 0.012)])

    def natsume(T, c, k=1.0):
        """A caddy for powdered tea, in lacquer."""
        P.lathe(M('plain', c, 0.14), T, [(0.075, 0.0), (0.10, 0.02), (0.125, 0.10), (0.13, 0.17), (0.125, 0.21), (0.10, 0.235), (0.0, 0.245)], seg=18, k=k, hard=60)
        P.lathe(GILT, T, [(0.131, 0.152), (0.1315, 0.158)], seg=18, k=k)

    def doors():
        """Four sliding doors: one great maple over a stream, on leaf after leaf of gold."""
        V = back
        x0, x1 = 6 + HW - 0.03, A - HW + 0.03
        w = (x1 - x0) / 4
        y0, y1 = FLOOR_Y + 0.02, LOW + 0.03
        for i in range(4):
            a, b, z = x0 + w * i, x0 + w * (i + 1), (0.06 if i in (1, 2) else -0.02)
            f = 0.10
            pic(S, V, 'fusuma', a + f, b - f, y0 + f, y1 - f, z, 0.42, dens=1.3, at=((i * w + f) / (4 * w), 0.004, ((i + 1) * w - f) / (4 * w), 0.996))
            P.frame(LACQ, V, a, b, y0, y1, [(0.0, z - 0.06), (0.0, z + 0.05), (0.02, z + 0.06), (f - 0.01, z + 0.06), (f, z + 0.04), (f, z)])
            px = (b - 0.42) if i % 2 == 0 else (a + 0.42)
            P.lathe(BRONZE, V.at(px, 1.05, z + 0.004, pitch=math.pi / 2), [(0.17, 0.0), (0.17, 0.03), (0.13, 0.04), (0.115, 0.012), (0.05, 0.010), (0.04, 0.025), (0.0, 0.03)], seg=20)

    WIN = (-12.0, 2.55, 2.85)

    def moon_window():
        """The other bay is clay, with one round opening in it, and nothing in that but maples."""
        V = back
        cx, cy, r = WIN
        c = [(cx + r * math.cos(t), cy + r * math.sin(t)) for t in (2 * math.pi * i / 56 for i in range(56))]
        S.face(JURAKU, V, rect(-A + HW - 0.06, -6 - HW + 0.06, FLOOR_Y, LOW + 0.06), 0.0, [c])
        reveal(S, JURAKU.stain(1.04), V, c[::-1], 0.0, -0.62, 0.02, closed=True)
        P.lathe(LACQ, V.at(cx, cy, 0, pitch=math.pi / 2), [(r + 0.02, -0.02), (r + 0.02, 0.055), (r - 0.03, 0.07), (r - 0.085, 0.055), (r - 0.09, -0.10)][::-1], seg=56)
        long(CEDAR, V, -A + HW, -6 - HW, FLOOR_Y, FLOOR_Y + 0.30, 0.0, 0.06, 0.01, 'x', 3.0, 'y-z-x-x+')
        h, wx = 4.95, cx - 1.15
        for i in range(3):
            for j in range(3):
                q = lambda k: -h + 2 * h * k / 3
                pic(P, V.at(wx, cy + 0.2, -3.2), 'window', q(i), q(i + 1), q(j), q(j + 1), 0.0, 0.9, slot='view', emit=1.0, at=(i / 3, j / 3, (i + 1) / 3, (j + 1) / 3))
        R.area(V, (cx, cy + 0.6, -1.0), (cx, cy - 1.2, 3.0), '#ffd0a0', 520, 4.4, 4.4)

    def study():
        """A low desk under the round window: paper, ink, a brush; a lantern with the harvest moon on it."""
        T = back.at(WIN[0] + 0.2, FLOOR_Y, 2.15)
        w, d, h = 3.1, 1.10, 0.74
        P.block(LACQ, T, -w / 2, w / 2, h - 0.07, h, -d / 2, d / 2, 0.02, 'x')
        for s in (-1, 1):
            P.block(LACQ, T, s * (w / 2 - 0.22) - 0.035, s * (w / 2 - 0.22) + 0.035, 0.0, h - 0.06, -d / 2 + 0.08, d / 2 - 0.08, 0.01, 'y', 'y-y+')
            P.block(GILT, T, s * (w / 2 + 0.002) - 0.004, s * (w / 2 + 0.002) + 0.004, h - 0.075, h + 0.002, -d / 2, d / 2, 0.0, 'z', '')
        P.quad(M('plain', '#f0e8d8', 0.9), T, (-0.55, h + 0.006, 0.34), (0.45, h + 0.006, 0.34), (0.45, h + 0.006, -0.30), (-0.55, h + 0.006, -0.30), None, (0, 1, 0))
        pic(P, T.at(-0.05, h + 0.010, 0.02, pitch=-math.pi / 2), 'scroll', -0.40, 0.40, -0.26, 0.26, 0.0, 0.85, at=(0.15, 0.32, 0.85, 0.62))
        U = T.at(0.95, h, 0.0)
        P.block(LACQ, U, -0.30, 0.30, 0.0, 0.07, -0.38, 0.38, 0.012, 'z', 'y-')
        P.block(M('plain', '#3a3836', 0.4), U, -0.12, 0.12, 0.07, 0.11, -0.22, 0.16, 0.01, 'z', 'y-')
        rod(U, [(0.20, 0.10, -0.34), (0.20, 0.10, 0.20)], 0.020, CANE, 6)
        P.lathe(IRONW, U.at(0.20, 0.10, 0.20, pitch=math.pi / 2), [(0.024, 0.0), (0.028, 0.05), (0.0, 0.16)], seg=8)
        vase(T.at(-1.22, h, -0.12), 'bottle', M('plain', '#5d6f7c', 0.2), 0.62, 14)
        pic(P, T.at(-1.22, h + 0.58, -0.12, yaw=0.3), 'susuki', -0.42, 0.42, 0.0, 1.26, 0.0, 0.7, True, slot='paint', nrm=(0, 0.3, 1))
        zabuton(T.at(0.1, 0, 1.25), '#6b2230')
        lamp_(back.at(WIN[0] - 2.75, FLOOR_Y, 1.75, yaw=0.25))

    def lamp_(T):
        """An andon: a lamp of oiled paper in a black frame."""
        w, h0, h1 = 0.42, 0.34, 2.05
        P.block(LACQ, T, -w - 0.10, w + 0.10, 0.0, 0.10, -w - 0.10, w + 0.10, 0.02, 'x', 'y-')
        for x in (-1, 1):
            for z in (-1, 1):
                P.block(LACQ, T, x * w - 0.032, x * w + 0.032, 0.08, h1 + 0.10, z * w - 0.032, z * w + 0.032, 0.006, 'y', 'y-')
        for k in range(4):
            U = T.at(0, 0, 0, yaw=math.pi / 2 * k)
            for j in range(4):
                q0, q1 = h0 + (h1 - h0) * j / 4, h0 + (h1 - h0) * (j + 1) / 4
                pic(P, U, 'andon', -w + 0.03, w - 0.03, q0, q1, w - 0.01, 0.9, slot='view', emit=1.0, at=(0.0, j / 4, 1.0, (j + 1) / 4))
            for y in (h0, h1):
                P.block(LACQ, U, -w + 0.03, w - 0.03, y - 0.03, y + 0.03, w - 0.025, w + 0.02, 0.0, 'x', 'x-x+z-')
        R.lamp(T, (0, 1.3, 0), '#ffc27e', 70, 0.3)
        R.halo(T, (0, 1.25, 0.6), 2.6, '#ffbe78')

    def zabuton(T, c):
        """A flat square cushion, a tassel of thread at each corner and a stitch in its middle."""
        n = 20
        w = 0.86
        out = []
        for i in range(n):
            a = 2 * math.pi * i / n
            k = 1 / max(abs(math.cos(a)), abs(math.sin(a)))
            k = min(k, 1.30) * (1 - 0.05 * (1 - abs(math.cos(2 * a))))
            out.append((w * k * math.cos(a), w * k * math.sin(a)))
        soft(P, M('plain', c, 0.8), T, out, [(0.0, 0.16), (0.10, 0.19), (0.45, 0.21), (0.80, 0.17), (0.97, 0.11), (1.0, 0.075), (0.96, 0.02)], 0.0)
        for s in (-1, 1):
            for z in (-1, 1):
                P.tube(M('plain', '#d8c9a4', 0.9), T, [(s * w * 0.95, 0.09, z * w * 0.95), (s * w * 1.07, 0.05, z * w * 1.07), (s * w * 1.12, 0.012, z * w * 1.12)], 0.022, 4)
        P.ball(M('plain', '#d8c9a4', 0.9), T, 0, 0.165, 0, 0.035, 6, 4)

    # ---------------------------------------------------------------- what stands on the floor

    def goban(T):
        """A go board on its four carved feet, a game half played on it."""
        w, d, h = 0.92, 0.98, 0.86
        y0 = 0.32
        wood = dyed('timber', '#d9ab62', 0.55)
        P.block(wood, T, -w / 2 * 1.06, w / 2 * 1.06, y0, h, -d / 2 * 1.06, d / 2 * 1.06, 0.015, 'z')
        for x in (-1, 1):
            for z in (-1, 1):
                P.lathe(wood.stain(0.9), T, [(0.05, 0.0), (0.10, 0.04), (0.13, 0.14), (0.09, 0.24), (0.08, y0)], x * 0.33, 0, z * 0.36, 8)
        n = 9
        for i in range(n):
            q = -0.44 + 0.88 * i / (n - 1)
            for a, b, c, e in ((q - 0.004, q + 0.004, -0.46, 0.46), (-0.44, 0.44, q * 1.045 - 0.004, q * 1.045 + 0.004)):
                P.quad(LACQ, T, (a, h + 0.003, e), (b, h + 0.003, e), (b, h + 0.003, c), (a, h + 0.003, c), None, (0, 1, 0))
        for i in range(17):
            x, z = (rnd.randint(0, n - 1) for _ in range(2))
            m = M('plain', '#17171a', 0.35) if i % 2 else M('plain', '#f1ede4', 0.25)
            P.lathe(m, T, [(0.045, 0.012), (0.052, 0.022), (0.035, 0.034), (0.0, 0.038)], -0.44 + 0.88 * x / (n - 1), h, (-0.44 + 0.88 * z / (n - 1)) * 1.045, 8)
        for s, c in ((-1, '#17171a'), (1, '#f1ede4')):
            U = T.at(s * 0.86, 0, 0.35)
            P.lathe(M('plain', '#7a3f22', 0.3), U, [(0.12, 0.0), (0.18, 0.05), (0.215, 0.15), (0.20, 0.23), (0.17, 0.235), (0.17, 0.20)], seg=16)
            P.lathe(M('plain', c, 0.35), U, [(0.17, 0.19), (0.10, 0.225), (0.0, 0.235)], seg=10)

    def jar(T):
        """A big jar from Shigaraki, wood ash melted green down one shoulder, with cut branches of maple and pampas grass."""
        clay = M('plain', '#8a5136', 0.75)
        P.lathe(clay, T, [(0.40, 0.0), (0.46, 0.04), (0.72, 0.50), (0.86, 1.05), (0.80, 1.48), (0.52, 1.80), (0.40, 1.92), (0.42, 2.06), (0.52, 2.14), (0.44, 2.13), (0.34, 2.0)], seg=26, hard=60)
        for i in range(9):
            a, b = 0.62 * i, 0.30 + 0.16 * math.sin(2.9 * i)
            y0 = 1.02 + 0.34 * math.sin(1.7 * i + 0.5) * (1 if i % 2 else 0.5)
            q = [(0.866, y0), (0.868, max(y0 + 0.04, 1.06)), (0.808, 1.49), (0.528, 1.81), (0.41, 1.93)]
            P.lathe(M('plain', ('#8a8a5a', '#77804e', '#99905e')[i % 3], 0.3), T, [(r + 0.004, h) for r, h in q], seg=4, arc=(a, a + b + 0.2), hard=60)
        for i, (n, w, a, q, l) in enumerate((('eda', 2.1, 0.10, -0.12, 0.42), ('eda2', 1.9, -0.45, 0.10, -0.50), ('eda', 1.7, 0.75, 0.20, 0.05), ('eda2', 1.5, 1.5, 0.05, 0.35), ('eda', 1.5, -1.1, -0.2, -0.25))):
            pic(P, T.at(0.0, 2.0, 0.03 * i, yaw=a, pitch=q, roll=l), n, -w, w, -0.10 * w, 1.69 * w, 0.0, 0.7, True, slot='paint', nrm=(0, 0.3, 1))
        for a, k, l in ((0.5, 1.0, 0.30), (-0.8, 0.9, -0.32), (1.9, 0.85, 0.12)):
            pic(P, T.at(0, 1.95, 0, yaw=a, roll=l), 'susuki', -0.95 * k, 0.95 * k, 0.0, 2.85 * k, 0.0, 0.7, True, slot='paint', nrm=(0, 0.3, 1))

    def bonsai(T):
        """A maple a hundred years old and two feet high, on a tall stand."""
        P.block(LACQ, T, -0.62, 0.62, 1.50, 1.58, -0.46, 0.46, 0.02, 'x')
        for x in (-1, 1):
            for z in (-1, 1):
                P.block(LACQ, T, x * 0.52 - 0.045, x * 0.52 + 0.045, 0.0, 1.51, z * 0.36 - 0.045, z * 0.36 + 0.045, 0.008, 'y', 'y-y+')
        for z in (-0.36, 0.36):
            P.block(LACQ, T, -0.48, 0.48, 1.30, 1.36, z - 0.02, z + 0.02, 0.0, 'x', 'x-x+')
            P.block(LACQ, T, -0.48, 0.48, 0.24, 0.30, z - 0.02, z + 0.02, 0.0, 'x', 'x-x+')
        U = T.at(0, 1.58, 0)
        P.block(M('plain', '#40586a', 0.25), U, -0.50, 0.50, 0.03, 0.22, -0.33, 0.33, 0.04, 'x', 'y-')
        stone_(U.at(0, 0.20, 0), 0.44, 0.10, MOSS, 12, 4)
        horn(P, M('plain', '#5a4a3c', 0.9), U, [(-0.10, 0.20, 0.0), (0.06, 0.46, 0.04), (-0.08, 0.74, 0.0), (0.05, 1.02, -0.02)], [0.12, 0.085, 0.06, 0.03], 7, 9)
        for x, y, z, w, a in ((-0.42, 0.72, 0.05, 0.62, 0.2), (0.42, 0.86, 0.06, 0.60, -0.3), (0.0, 1.20, 0.0, 0.66, 0.1), (0.05, 0.98, -0.25, 0.60, 1.3), (-0.12, 0.92, 0.28, 0.58, -0.5)):
            for t in (0.0, 1.5):
                pic(P, U.at(x, y - 0.22, z, yaw=a + t), 'eda' if x >= 0 else 'eda2', -w, w, -0.2 * w, 1.0 * w, 0.0, 0.7, True, slot='paint', nrm=(0, 0.7, 0.8))

    def koto(T):
        """Thirteen strings of silk on a hollow board of paulownia, a bridge of ivory under each."""
        L, w = 3.8, 0.52
        wood = dyed('timber', '#a8754a', 0.55)

        def top(u, v):
            return (L * (u - 0.5), 0.36 + 0.085 * math.cos(math.pi * (v - 0.5)) + 0.05 * math.sin(math.pi * u), w * (0.5 - v))
        P.grid(wood, T, top, 10, 5, L, w, (0, 1, 0))
        for s in (-1, 1):
            q = [top(i / 8, 0.0 if s > 0 else 1.0) for i in range(9)]
            for a, b in zip(q, q[1:]):
                P.quad(wood.stain(0.75), T, (a[0], a[1] - 0.13, a[2]), (b[0], b[1] - 0.13, b[2]), b, a, 'x', (0, 0, s))
        for x0, x1, m in ((-L / 2 - 0.02, -L / 2 + 0.16, M('plain', '#3a1c12', 0.25)), (L / 2 - 0.20, L / 2 + 0.02, M('plain', '#3a1c12', 0.25))):
            P.grid(m, T, lambda u, v: (x0 + (x1 - x0) * u, top((x0 + (x1 - x0) * u) / L + 0.5, v)[1] + 0.022, w * 1.05 * (0.5 - v)), 2, 5, 0.2, w, (0, 1, 0))
            for x, n in ((x0, -1), (x1, 1)):
                P.poly(m, T, [(x, top(x / L + 0.5, v)[1] + 0.022, w * 1.05 * (0.5 - v)) for v in (0, .2, .4, .6, .8, 1.0)] + [(x, 0.22, -w / 2), (x, 0.22, w / 2)], (n, 0, 0))
        for x in (-L / 2 + 0.3, L / 2 - 0.3):
            for z in (-0.18, 0.18):
                P.block(M('plain', '#3a1c12', 0.3), T, x - 0.05, x + 0.05, 0.0, 0.27, z - 0.05, z + 0.05, 0.0, 'y', 'y-y+')
        for i in range(13):
            v = 0.10 + 0.80 * i / 12
            z = w * (0.5 - v)
            x = -0.9 + 2.0 * (i / 12) ** 1.3
            h = 0.12
            y = top(x / L + 0.5, v)[1]
            P.poly(CHINA, T, [(x, y, z - 0.03), (x, y, z + 0.03), (x, y + h, z)], (-1, 0, 0.0))
            P.poly(CHINA, T, [(x + 0.02, y, z + 0.03), (x + 0.02, y, z - 0.03), (x + 0.02, y + h, z)], (1, 0, 0.0))
            for a, b in (((-L / 2 + 0.12, top(0.03, v)[1] + 0.03), (x, y + h)), ((x, y + h), (L / 2 - 0.16, top(0.96, v)[1] + 0.03))):
                P.quad(M('plain', '#f2e2b0', 0.5), T, (a[0], a[1], z + 0.006), (b[0], b[1], z + 0.006), (b[0], b[1], z - 0.006), (a[0], a[1], z - 0.006), None, (0, 1, 0))

    # ---------------------------------------------------------------- trees and hills

    def trees():
        """The near ones, each in two halves, the farther half first."""
        for part in ('_b', ''):
            for name in ('crimson', 'amber', 'scarlet'):
                (x, z), (w, y0, y1) = AT.get(name) or NEAR[name]['at'], CARD[name]
                T = F.at(x, 0, z, yaw=math.atan2(-x, -z))
                d = -1.5 if part else 1.5
                for i in range(2):
                    for j in range(2):
                        a, b = -w + w * i, w * i
                        c, e = y0 + (y1 - y0) * j / 2, y0 + (y1 - y0) * (j + 1) / 2
                        pic(P, T, name + part, a, b, c, e, d, 0.9, slot='cut', emit=1.0, at=(i / 2, j / 2, (i + 1) / 2, (j + 1) / 2))

    def strays():
        """Leaves the wind has carried in under the roof; nobody would sweep them away."""
        spots = [(rnd.uniform(-17, 17), rnd.uniform(-19.8, -18.5)) for _ in range(17)] + [(rnd.uniform(18.5, 19.8), rnd.uniform(-17, 12)) for _ in range(12)] \
            + [(-9.4, -16.2), (-3.1, -14.9), (2.4, -17.0), (4.3, -13.4), (9.8, -15.3), (13.9, -12.6), (15.6, -8.8), (16.8, -3.0), (14.6, 2.2)]
        for i, (x, z) in enumerate(spots):
            if any(abs(z + 18) < 0.4 and abs(x - c) < 0.5 for c in COLS) or any(abs(x - 18) < 0.4 and abs(z - c) < 0.5 for c in COLS):
                continue
            w = rnd.uniform(0.17, 0.27)
            pic(P, F.at(x, FLOOR_Y + 0.02, z, yaw=rnd.uniform(0, 6.28), pitch=-math.pi / 2 + rnd.uniform(-0.05, 0.05)), ('red', 'fire', 'red', 'gold')[i % 4], -w, w, -w, w, 0.0, 0.7, True, slot='paint')

    def beyond():
        pt = lambda az, y: (FAR * math.sin(math.radians(az)), y, -FAR * math.cos(math.radians(az)))
        for name, (a0, a1, e0, e1), back_ in [(k, v, False) for k, v in SPAN.items()] + [('right', (135, 156, *SPAN['right'][2:]), True)]:
            u0, v0, u1, v1 = PLACES[name]
            y0, y1 = (EYE + FAR * math.tan(math.radians(e)) for e in (e0, e1))
            n = 14
            if back_:                                                     # past its end the picture runs back again
                n, u0, u1 = 3, u1, u1 - (u1 - u0) * (a1 - a0) / 90
            for i in range(n):
                p, q = a0 + (a1 - a0) * i / n, a0 + (a1 - a0) * (i + 1) / n
                P.poly(M('view', rough=0.9, emit=1.0), F, [pt(p, y0), pt(q, y0), pt(q, y1), pt(p, y1)], (-math.sin(math.radians(p)), 0, math.cos(math.radians(p))),
                       [(u0 + (u1 - u0) * i / n, v0), (u0 + (u1 - u0) * (i + 1) / n, v0), (u0 + (u1 - u0) * (i + 1) / n, v1), (u0 + (u1 - u0) * i / n, v1)])
                # above the picture its own uppermost sky, for whoever flies about and looks up
                a_, b_, v = PLACES['front'][0] + 0.02 + 0.1 * i / n, PLACES['front'][0] + 0.02 + 0.1 * (i + 1) / n, PLACES['front'][3] - 0.002
                P.poly(M('view', rough=0.9, emit=1.0), F, [pt(p, y1), pt(q, y1), pt(q, y1 + 90), pt(p, y1 + 90)], (-math.sin(math.radians(p)), 0, math.cos(math.radians(p))), [(a_, v), (b_, v), (b_, v), (a_, v)])

    def day():
        a, e = (math.radians(v) for v in SUN)
        to = (-math.sin(a) * math.cos(e), -math.sin(e), math.cos(a) * math.cos(e))
        R.sun(to, '#ffd9a0', 12.0, 0.5)
        R.area(F, (0, 34, -72), (0, 2, -20), '#dfe6ec', 13000, 120, 60)       # the sky before you, and what the red valley throws up
        R.area(F, (0, -24, -58), (0, 5, -19), '#e09a62', 2600, 110, 36)
        R.area(F, (74, 32, 0), (20, 2, 0), '#e6e4da', 9500, 110, 56)
        R.area(F, (-74, 30, 0), (-20, 2, 0), '#d6dea6', 6500, 110, 52)       # through the leaves of the grove
        R.area(F, (-24, 25, -6), (-28, 0, -3), '#f4f2dc', 1500, 12, 40)
        R.area(F, (26, 26, 0), (28, 0, 2), '#ffe6c0', 3600, 10, 44)
        # what the sun leaves on the polished boards goes on up into the timbers
        R.area(F, (2, -1.25, -14.2), (2, 9, -15.4), '#ffb670', 1500, 32, 6)
        R.area(F, (14.4, -1.25, 0), (15.6, 9, 0), '#ffbe80', 1000, 6, 30)
        R.area(F, (-14.6, -1.25, -5), (-15.6, 9, -5), '#d8d08a', 420, 5, 22)
        R.area(F, (0, -1.25, 11), (0, 9, 13), '#ffc890', 420, 30, 8)

    ceiling()
    timber()
    transoms()
    for V in (front, left, right):
        eaves(V)
    deck()
    for x in (-12.0, 12.0):
        with R.moving(kind='swing', at=(x, 8.3, -20.0), axis=(1, 0, 0.35), amp=0.022, beat=5.5 if x < 0 else 6.3):
            dish_lantern(x, 4.98, -20.0)
    T = F.at(13.6, FLOOR_Y, -19.75)
    umbrella(T)
    bench(F.at(13.0, FLOOR_Y, -19.55, yaw=0.06))
    brazier(F.at(10.2, FLOOR_Y, -19.4, yaw=0.2))
    garden()
    yukimi(F.at(26.3, rise(26.3, 2.2) - 0.05, 2.2, yaw=0.3), 1.35)
    basin(F.at(22.5, -2.28, 10.6, yaw=math.pi + 0.5))
    deer_scarer(F.at(24.2, -2.22, -1.6, yaw=math.pi / 2 + 0.25))
    wall()
    grove()
    tall_lantern(F.at(-24.6, -2.2, -8.0), 1.12)
    screens()
    alcove()
    doors()
    moon_window()
    study()
    jar(F.at(-15.6, FLOOR_Y, -15.5))
    bonsai(F.at(15.55, FLOOR_Y, -15.3, yaw=-0.5))
    koto(F.at(-13.6, FLOOR_Y, -9.6, yaw=math.pi / 2 - 0.10))
    zabuton(F.at(-12.4, FLOOR_Y, -9.4, yaw=0.1), '#2f3a5c')
    goban(F.at(-14.1, FLOOR_Y, 2.2, yaw=0.04))
    zabuton(F.at(-14.1, FLOOR_Y, 0.55, yaw=0.05), '#6b2230')
    zabuton(F.at(-14.1, FLOOR_Y, 3.85, yaw=-0.04), '#2f3a5c')
    zabuton(F.at(15.2, FLOOR_Y, 1.0, yaw=0.12), '#6b2230')
    zabuton(F.at(15.3, FLOOR_Y, 3.3, yaw=-0.08), '#7c6a2c')
    T = F.at(15.35, FLOOR_Y, 2.15)
    P.block(LACQ, T, -0.40, 0.40, 0.0, 0.05, -0.30, 0.30, 0.02, 'x', 'y-')
    bowl(T.at(-0.12, 0.05, -0.05), '#8c5a3c', 1.05)
    bowl(T.at(0.18, 0.05, 0.10), '#3a3430', 1.0)
    trees()
    strays()
    day()
    reds = ('#c3261a', '#d8431b', '#e2681f', '#e8912a', '#a81c1c')
    R.fall(-21, 21, -7.0, 9.0, -30.0, -21.5, 44, *reds)
    R.fall(20.8, 31.0, -2.2, 9.0, -14.0, 9.0, 24, *reds)
    with R.moving(kind='far'):
        beyond()
    u0, v0, u1, v1 = (round(v, 5) for v in PLACES['low'])
    low = 40.0
    return dict(room=R, sheets=dict(art='kyoto-art', view='kyoto-view'), floor=('#4d3223', '#2a2c40', 7.5), pendant=('#ffd9a4', 300), exposure=1.02,
                shell=(19.0, FLOOR_Y, CEIL), sky=(FAR, round(math.radians(45), 4), EYE + FAR * math.tan(math.radians(SPAN['front'][2])), EYE + FAR * math.tan(math.radians(SPAN['front'][3]))),
                mirror=(low, round(math.radians(135), 4), round(-1.5 + low * math.tan(math.radians(MIRROR[0])), 3), round(-1.5 + low * math.tan(math.radians(MIRROR[1])), 3), u0, v0, u1, v1), reach=140, plan=None)
