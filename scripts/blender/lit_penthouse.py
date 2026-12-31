"""The sky penthouse, a bright calm morning (see lit_rooms.py): white marble, pale oak, bronze and linen, high above the sea.
Before you the glass stands open, and a pool that begins inside the room runs out to meet the horizon. The wall to your left
is four slabs of one block of marble, opened like a book; to your right there is only glass, and a long low sofa to look out
from. Behind you a lift opens straight into the room, between a bar and a big canvas of the sea.
"""
import math

from mathutils import Vector

import penthouse_art as art_
from arches import offset
from lit_kit import FLOOR_Y, M, X
from lit_parts import pictures, pillow, reveal
from lit_rooms import BRASS, VASES, Room, side
from lit_set import curve, dyed, horn, soft

A, CEIL = 18.0, 9.4                             # how far each wall stands from the table, and how high the ceiling is
OVER = 5.8                                      # how far the ceiling runs on outside, over the terrace
PX, PZ0, PZ1 = 11.0, -14.2, -31.6               # the pool: half its width, where it begins, where it meets the sea
WATER = FLOOR_Y + 0.02
KERB = FLOOR_Y + 0.07                           # the stone round the pool, and the decks
RAIL = FLOOR_Y + 2.15
OUT = 21.6                                      # where the decks end to either side
FAR, EYE = art_.FAR, art_.EYE
PLACES = {**art_.layout()[2], **art_.layout(art_.SHINE)[2]}
pic = pictures(PLACES)

PLASTER = M('plaster', '#fffdf6', 1.0)
WALL = M('plain', '#e2ddd2', 0.75)
WAVE = M('wave', '#ffffff', 1.0)
HONED = M('wave', '#ffffff', 2.1)                # the great slabs, rubbed to a silk rather than a shine
STONE = M('travertine', '#ffffff', 1.0)
PALE = M('plain', '#d9d2c4', 0.55)              # the kerb, the troughs, the trays
OAK = dyed('timber', '#c0a07a', 1.0)
OAKD = dyed('timber', '#a07e58', 1.0)
TEAK = dyed('timber', '#96683f', 1.0)
BRONZE = M('plain', '#8f6d48', 0.34, 1.0)
DARK = M('plain', '#2a231d', 0.6)
LINEN = M('plain', '#e4ddd0', 0.95)
SAND = M('cloth', '#dbd6cc', 1.0, 1.0)          # cloth that says it is metal is undyed linen
MIST = M('cloth', '#aebfc8', 1.0, 1.0)
INK = M('plain', '#1d4060', 0.8)
CHINA = M('plain', '#efece4', 0.16)
CLAY = M('plain', '#c9b79c', 0.85)
PANE = M('glass', '#d3e6e4', 0.03, emit=0.03)
SHEER = M('glass', '#f6f1e6', 0.95, emit=1.05)
CLEAR = M('glass', '#eaf3f0', 0.04, emit=0.07)


def rect(x0, x1, y0, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def ring_(r, n, a0=0.0):
    return [(r * math.cos(a0 + 2 * math.pi * i / n), r * math.sin(a0 + 2 * math.pi * i / n)) for i in range(n)]


def cuts(a, b, one):
    """Even cuts from a to b, about `one` apart."""
    n = max(1, round(abs(b - a) / one))
    return [a + (b - a) * i / n for i in range(n + 1)]


def penthouse(seed=71):
    R = Room(seed)
    S, P, rnd = R.S, R.P, R.rnd
    F = X()
    glow = lambda c, k=1.0: M('glow', c, emit=k)
    front, left, back, right = (side(k, A) for k in (0, 2, 4, 6))
    lay = lambda y, V=F: V.at(0, y, 0, pitch=math.pi / 2)                 # a plane that looks down: its y runs along z
    flat = lambda y, V=F: V.at(0, y, 0, pitch=-math.pi / 2)               # a plane that looks up: its y runs back from z

    def rod(V, pts, r=0.030, m=BRONZE, seg=6, closed=False):
        P.tube(m, V, pts, r, seg, closed=closed)

    def long(m, V, x0, x1, y0, y1, z0, z1, b=0.01, axis='x', one=3.0, skip=''):
        """A long piece in lengths, so that the light can change along it."""
        a = dict(x=(x0, x1), y=(y0, y1), z=(z0, z1))
        q = cuts(*a[axis], one)
        for i in range(len(q) - 1):
            a[axis] = (q[i], q[i + 1])
            ends = ('' if i == 0 else f'{axis}-') + ('' if i == len(q) - 2 else f'{axis}+')
            P.block(m, V, *a['x'], *a['y'], *a['z'], b, axis, skip + ends)

    # ---------------------------------------------------------------- stone

    def paved(T, x0, x1, y0, y1, w, h, m=STONE, gap=0.03, half=False):
        """Slabs laid with open joints on a dark bed; T looks up out of the floor."""
        S.poly(M('plain', '#3c342b', 0.9), T, [(a, b, -0.03) for a, b in rect(x0, x1, y0, y1)], (0, 0, 1))
        c = S.chart()
        xs, ys = cuts(x0, x1, w), cuts(y0, y1, h)
        for i in range(len(xs) - 1):
            for j in range(len(ys) - 1):
                q = rect(xs[i] + gap / 2, xs[i + 1] - gap / 2, ys[j] + gap / 2, ys[j + 1] - gap / 2)
                u, v, s = rnd.uniform(0, 6), rnd.uniform(0, 6), rnd.choice((-1, 1))
                S.poly(m.stain(min(1.0, rnd.gauss(0.94, 0.05))), T, [(a, b, 0) for a, b in q], (0, 0, 1), [(a * s + u, b + v) for a, b in q], c, q)

    def booked(V, cx, w, y0, y1, n, z=0.0, hole=None, off=(0.0, 0.0), tall=False, B=None, m=None):
        """Slabs of one block of marble, each the mirror of the one beside it. `hole` (x0, x1, y0, y1) stays open."""
        B = B or S
        c = B.chart()
        for i in range(n):
            a = cx + (i - n / 2) * w
            x0, x1 = a + 0.012, a + w - 0.012
            cells = [(x0, x1, y0, y1)]
            if hole:
                hx0, hx1, hy0, hy1 = hole
                xs = sorted({x0, x1, min(max(hx0, x0), x1), min(max(hx1, x0), x1)})
                ys = [y0, hy0, hy1, y1]
                cells = [(p, q, r, s) for p, q in zip(xs, xs[1:]) for r, s in zip(ys, ys[1:]) if not (hx0 < (p + q) / 2 < hx1 and hy0 < (r + s) / 2 < hy1)]
            for p, q, r, s in cells:
                pts = rect(p, q, r, s)
                f = lambda x, y: ((x - a) if i % 2 == 0 else (a + w - x)) + off[0]
                uv = [(f(x, y), y + off[1]) for x, y in pts]
                if tall:
                    uv = [(v, u) for u, v in uv]
                B.poly(m or WAVE, V, [(x, y, z) for x, y in pts], (0, 0, 1), uv, c, pts)

    # ---------------------------------------------------------------- overhead
    DISH = 7.2

    def ceiling():
        """White plaster with a wide round dish over the table, lit from behind its lip, and fields of oak to either side."""
        T = lay(CEIL)
        fields = [rect(*sorted((s * 9.2, s * 16.4)), -10.4, 16.4) for s in (-1, 1)]
        S.face(PLASTER, T, rect(-A - 0.6, A + 0.6, -A - OVER, A), 0.0, [ring_(DISH, 64), *fields])
        S.lathe(PLASTER, F, [(0.0, 1.72), (2.4, 1.68), (4.8, 1.50), (6.6, 1.24), (7.72, 0.98), (7.76, 0.40)], 0, CEIL, 0, 64, hard=50)
        S.lathe(WALL, F, [(DISH, 0.40), (DISH, 0.0)], 0, CEIL, 0, 64)
        rod(F, [(DISH * math.cos(t), CEIL + 0.005, DISH * math.sin(t)) for t in (2 * math.pi * i / 72 for i in range(72))], 0.035, BRASS, 5, True)
        for i in range(24):
            Y = F.at(0, 0, 0, yaw=2 * math.pi * (i + 0.5) / 24)
            R.area(Y, (0, CEIL + 0.48, 7.46), (0, CEIL + 1.7, 3.2), '#ffd6a2', 17, 1.9, 0.10)
        P.lathe(BRASS, F, [(0.0, -0.34), (0.10, -0.33), (0.13, -0.24), (0.42, -0.16), (0.62, -0.10), (0.66, 0.0)], 0, CEIL + 1.72, 0, 28)
        rod(F, [(0, CEIL + 1.42, 0), (0, 9.36, 0)], 0.030, BRASS, 8)
        for q in fields:
            (x0, z0), (x1, z1) = q[0], q[2]
            S.face(M('plain', '#4a3a2a', 0.9), lay(CEIL + 0.36), q, 0.0)
            for (ax, az), (bx, bz), n in (((x0, z0), (x1, z0), (0, 0, 1)), ((x1, z1), (x0, z1), (0, 0, -1)), ((x0, z1), (x0, z0), (1, 0, 0)), ((x1, z0), (x1, z1), (-1, 0, 0))):
                S.quad(WALL, F, (ax, CEIL, az), (bx, CEIL, bz), (bx, CEIL + 0.36, bz), (ax, CEIL + 0.36, az), 'x', n)
            n = 18
            for i in range(n):
                x = x0 + (x1 - x0) * (i + 0.5) / n
                k = OAK.stain(rnd.uniform(0.84, 1.0))
                for a, b in zip(cuts(z0, z1, 3.8), cuts(z0, z1, 3.8)[1:]):
                    P.quad(k, F, (x - 0.08, CEIL + 0.02, a), (x + 0.08, CEIL + 0.02, a), (x + 0.08, CEIL + 0.02, b), (x - 0.08, CEIL + 0.02, b), 'y', (0, -1, 0))
                    for s in (-1, 1):
                        P.quad(k, F, (x + s * 0.08, CEIL + 0.02, a), (x + s * 0.08, CEIL + 0.02, b), (x + s * 0.08, CEIL + 0.27, b), (x + s * 0.08, CEIL + 0.27, a), 'x', (s, 0, 0))
        # the canopy's edge, and a line of bronze under it
        for a, b, V in ((-A - 0.6, A + 0.6, F.at(0, 0, -A - OVER, yaw=math.pi)),):
            S.quad(WALL, V, (a, CEIL, 0), (b, CEIL, 0), (b, CEIL + 0.7, 0), (a, CEIL + 0.7, 0), 'x', (0, 0, 1))
        long(BRONZE, F, -A - 0.6, A + 0.6, CEIL - 0.03, CEIL + 0.02, -A - OVER - 0.02, -A - OVER + 0.10, 0.008, 'x', 4.2, 'y+')

    def spot(x, z, power=60, to=None, color='#ffe2bb', w=0.5):
        """A small lamp let into the ceiling."""
        P.lathe(BRONZE, F, [(0.09, 0.05), (0.12, -0.012), (0.17, -0.012), (0.17, 0.0)], x, CEIL, z, 14)
        P.lathe(glow('#fff1d8', 1.8), F, [(0.0, 0.03), (0.095, 0.032)], x, CEIL, z, 12)
        R.area(F, (x, CEIL - 0.05, z), to or (x, 0, z), color, power, w, w)

    # ---------------------------------------------------------------- before you: open glass
    HEAD = CEIL - 0.09

    def leaf(V, x0, x1, z, pull=0):
        """One great sheet of glass in a slim bronze frame."""
        T = V.at(0, 0, z)
        y0, y1, w = FLOOR_Y + 0.05, HEAD, 0.085
        for a, b in ((x0, x0 + w), (x1 - w, x1)):
            long(BRONZE, T, a, b, y0, y1, -0.05, 0.05, 0.01, 'y', 3.6, 'y-y+')
        long(BRONZE, T, x0 + w, x1 - w, y0, y0 + 0.12, -0.05, 0.05, 0.01, 'x', 3.4, 'x-x+')
        long(BRONZE, T, x0 + w, x1 - w, y1 - 0.09, y1, -0.05, 0.05, 0.01, 'x', 3.4, 'x-x+')
        P.quad(PANE, T, (x0 + w, y0 + 0.12, 0), (x1 - w, y0 + 0.12, 0), (x1 - w, y1 - 0.09, 0), (x0 + w, y1 - 0.09, 0), None, (0, 0, 1))
        if pull:
            x = x0 + 0.20 if pull < 0 else x1 - 0.20
            rod(T, [(x, -0.1, 0.16), (x, 1.5, 0.16)], 0.030)
            for y in (0.1, 1.3):
                rod(T, [(x, y, 0.0), (x, y, 0.16)], 0.018)

    def drape(V, x0, x1, z, n=6, foot=FLOOR_Y + 0.03):
        """Sheer linen on a track, a little of the morning in its folds."""
        r = rnd.random() * 6

        def fn(u, v):
            q = 2 * math.pi * n * u + 0.7 * math.sin(3.1 * u * n + r)
            k = 1.0 - 0.45 * v                                       # the folds lie closer together at the track
            return (x0 + (x1 - x0) * (u + 0.012 * math.sin(2 * q) * k), foot + (HEAD - foot) * v, z + (0.105 * math.sin(q) + 0.030 * math.sin(2 * q + 1.0) + 0.035 * math.sin(5.0 * v + 6 * u + r)) * k)
        P.grid(SHEER, V, fn, n * 9, 6, (x1 - x0) * 1.6, HEAD - foot, (0, 0, 1))

    def opening():
        V = front
        for s in (-1, 1):
            a, b = sorted((s * 11.3, s * 14.9))
            c, d = sorted((s * 14.3, s * 17.86))
            leaf(V, a, b, 0.0, pull=-s)
            leaf(V, c, d, -0.17)
            q0, q1 = sorted((s * 10.9, s * 17.9))
            P.block(BRONZE, V, q0, q1, FLOOR_Y, FLOOR_Y + 0.05, -0.27, 0.10, 0.01, 'x', 'y-')
        long(BRONZE, V, -17.9, 17.9, HEAD, CEIL + 0.01, -0.29, 0.12, 0.01, 'x', 4.4, 'y+')
        long(BRONZE, V, -17.6, 17.6, CEIL - 0.055, CEIL + 0.01, 0.40, 0.50, 0.008, 'x', 4.4, 'y+')
        with R.moving(kind='swing', at=(0.0, HEAD, -A + 0.45), axis=(1, 0, 0), amp=0.007, beat=9.0):
            for s in (-1, 1):
                a, b = sorted((s * 15.3, s * 17.75))
                drape(V, a, b, 0.45)
        for s in (-1, 1):                                                 # the corners of the house
            x0, x1 = sorted((s * 17.86, s * 18.14))
            long(BRONZE, V, x0, x1, FLOOR_Y, CEIL, -0.26, 0.14, 0.012, 'y', 3.0, 'y-y+')

    # ---------------------------------------------------------------- the pool and the terrace

    def pool():
        """It is cut into the floor a little way in from the glass, and at its far end the water runs over the edge."""
        q = cuts(PZ0, PZ1, 3.0)
        w = cuts(-PX, PX, 3.7)
        for i in range(len(q) - 1):
            for j in range(len(w) - 1):
                P.quad(M('water', '#35a9b4', 0.018, 1.0), F, (w[j], WATER, q[i]), (w[j + 1], WATER, q[i]), (w[j + 1], WATER, q[i + 1]), (w[j], WATER, q[i + 1]), None, (0, 1, 0))
        e, k = 0.62, KERB
        for s in (-1, 1):                                                 # the kerb, stone by stone, and the slot the water runs off by
            z = cuts(PZ0 + e, PZ1, 2.2)
            for a, b in zip(z, z[1:]):
                x0, x1 = sorted((s * (PX + 0.07), s * (PX + e)))
                P.block(PALE.stain(rnd.uniform(0.94, 1.03)), F, x0, x1, FLOOR_Y - 0.02, k, min(a, b) + 0.012, max(a, b) - 0.012, 0.022, 'z', 'y-')
            x0, x1 = sorted((s * PX, s * (PX + 0.075)))
            P.quad(DARK, F, (x0, WATER + 0.008, PZ0 + 0.07), (x1, WATER + 0.008, PZ0 + 0.07), (x1, WATER + 0.008, PZ1), (x0, WATER + 0.008, PZ1), 'y', (0, 1, 0))
        x = cuts(-PX - 0.07, PX + 0.07, 2.2)
        for a, b in zip(x, x[1:]):
            P.block(PALE.stain(rnd.uniform(0.94, 1.03)), F, a + 0.012, b - 0.012, FLOOR_Y - 0.02, k, PZ0 + 0.07, PZ0 + e, 0.022, 'x', 'y-')
        P.quad(DARK, F, (-PX, WATER + 0.008, PZ0 + 0.075), (PX, WATER + 0.008, PZ0 + 0.075), (PX, WATER + 0.008, PZ0), (-PX, WATER + 0.008, PZ0), 'x', (0, 1, 0))
        P.quad(M('plain', '#41636a', 0.25), F, (-PX - 0.07, WATER + 0.010, PZ1), (PX + 0.07, WATER + 0.010, PZ1), (PX + 0.07, WATER + 0.010, PZ1 - 0.14), (-PX - 0.07, WATER + 0.010, PZ1 - 0.14), 'x', (0, 1, 0))

    def balustrade(V, x0, x1, one=2.6):
        """Sheets of glass that stand in a bronze shoe, a slim rail along their heads. V's z looks in."""
        q = cuts(x0, x1, one)
        for a, b in zip(q, q[1:]):
            P.quad(M('glass', '#cfe6e2', 0.03, emit=0.05), V, (a + 0.02, KERB, 0), (b - 0.02, KERB, 0), (b - 0.02, RAIL - 0.05, 0), (a + 0.02, RAIL - 0.05, 0), None, (0, 0, 1))
        long(BRONZE, V, x0, x1, RAIL - 0.05, RAIL, -0.055, 0.055, 0.014, 'x', 3.4)
        long(BRONZE, V, x0, x1, KERB - 0.03, KERB + 0.09, -0.05, 0.05, 0.012, 'x', 3.4)

    def terrace():
        for s in (-1, 1):
            a, b = sorted((s * (PX + 0.62), s * OUT))
            paved(flat(KERB - 0.012), a, b, A - 0.02 + 0.30, -PZ1, 2.5, 2.7)
            balustrade(F.at(0, 0, PZ1 + 0.10), *sorted((s * (PX + 0.72), s * OUT)))
            balustrade(F.at(s * OUT, 0, 0, yaw=-s * math.pi / 2), *(sorted((s * (A + 0.2), s * -PZ1))) if s < 0 else sorted((PZ1, -A - 0.2)))
            P.lathe(M('plain', '#e9e4d9', 0.5), F, [(0.0, 0.0), (0.34, 0.0), (0.34, 0.05), (0.19, 0.06)], s * 12.75, KERB - 0.01, -23.3, 24)
            for y0, y1 in zip(cuts(KERB, CEIL, 2.7), cuts(KERB, CEIL, 2.7)[1:]):
                P.lathe(M('plain', '#e9e4d9', 0.5), F, [(0.19, y0), (0.19, y1)], s * 12.75, 0, -23.3, 20)
        for z, y in ((-21.4, 0.0), (-21.4, 1.0)):
            lounger(F.at(-14.0 - 3.6 * y, KERB, z, yaw=0.05 - 0.10 * y))
        parasol(F.at(-15.85, KERB, -24.0))
        side_table(F.at(-15.85, KERB, -21.2))
        olive(F.at(14.9, KERB, -21.9), 1.0)
        T = F.at(20.6, KERB, -24.4, yaw=-math.pi / 2)
        trough(T, 5.6)
        lantern(F.at(12.55, KERB, -26.4), 1.0)
        lantern(F.at(13.25, KERB, -25.9), 0.72)

    def lounger(T):
        """A long chair of teak with a thick white mattress, its back raised; feet to the sea."""
        for s in (-1, 1):
            P.block(TEAK, T, *sorted((s * 0.70, s * 0.78)), 0.42, 0.56, -2.1, 2.05, 0.012, 'z')
            for z in (-1.8, 1.5):
                P.block(TEAK, T, *sorted((s * 0.69, s * 0.79)), 0.0, 0.43, z - 0.06, z + 0.06, 0.01, 'y', 'y-')
        for z in (-2.1, 1.97):
            P.block(TEAK, T, -0.70, 0.70, 0.44, 0.54, z, z + 0.08, 0.01, 'x', 'x-x+')
        P.block(LINEN, T, -0.70, 0.70, 0.55, 0.82, -2.05, 0.42, 0.09, 'z', 'y-')
        H = T.at(0, 0.60, 0.40, pitch=-math.radians(38))
        P.block(TEAK, H, -0.72, 0.72, -0.06, 0.0, 0.0, 1.95, 0.01, 'z')
        P.block(LINEN, H, -0.70, 0.70, 0.0, 0.25, 0.02, 1.95, 0.09, 'z', 'y-')
        soft(P, INK.stain(1.1), H.at(0, 0.24, 1.55), [(x * 0.52, z * 0.27) for x, z in ring_(1.0, 14)], [(0.0, 0.17), (0.5, 0.15), (0.85, 0.09), (1.0, 0.0)], 0.0)
        pic(P, T.at(0, 0.826, -1.45, pitch=-math.pi / 2), 'ikat', -0.71, 0.71, -0.36, 0.36, 0.0, 0.9)

    def parasol(T):
        """Eight ribs of teak under white linen."""
        P.lathe(PALE, T, [(0.0, 0.0), (0.52, 0.0), (0.52, 0.10), (0.48, 0.14), (0.0, 0.14)], seg=20)
        P.lathe(TEAK, T, [(0.055, 0.1), (0.055, 2.5), (0.05, 5.0)], seg=9, tall=True)
        P.lathe(BRONZE, T, [(0.0, 5.32), (0.05, 5.28), (0.07, 5.20), (0.04, 5.12), (0.06, 5.0)][::-1], seg=9)
        n, r, y0, y1 = 8, 2.85, 4.12, 5.05

        def cloth(i, up):
            a0 = 2 * math.pi * i / n

            def fn(u, v):
                a = a0 + 2 * math.pi / n * u
                q = r * v * (math.cos(math.pi / n) / math.cos(math.pi / n * (2 * u - 1)) * 0.6 + 0.4)
                dip = 0.10 * math.sin(math.pi * u) * v * v
                return (q * math.cos(a), y1 + (y0 - y1) * v ** 1.25 - dip + (0.0 if up else -0.02), q * math.sin(a))
            m = a0 + math.pi / n
            P.grid(LINEN if up else M('plain', '#d9cfbc', 0.95), T, fn, 4, 4, 2.2, r, (0.4 * math.cos(m), 1 if up else -1, 0.4 * math.sin(m)))
        for i in range(n):
            cloth(i, True)
            cloth(i, False)
            a = 2 * math.pi * i / n
            rod(T, [(0.05 * math.cos(a), y1 - 0.06, 0.05 * math.sin(a)), (r * 0.55 * math.cos(a), y1 + (y0 - y1) * 0.55 ** 1.25 - 0.05, r * 0.55 * math.sin(a)), (r * 0.99 * math.cos(a), y0 - 0.02, r * 0.99 * math.sin(a))], 0.020, TEAK, 4)
            rod(T, [(0.06 * math.cos(a), 3.55, 0.06 * math.sin(a)), (r * 0.52 * math.cos(a), y1 + (y0 - y1) * 0.50 ** 1.25 - 0.06, r * 0.52 * math.sin(a))], 0.014, TEAK, 4)
        P.lathe(BRONZE, T, [(0.055, 3.45), (0.10, 3.47), (0.10, 3.62), (0.055, 3.64)], seg=9)

    def side_table(T):
        P.lathe(TEAK, T, [(0.0, 0.86), (0.52, 0.86), (0.55, 0.89), (0.55, 0.93), (0.52, 0.96), (0.0, 0.96)], seg=22)
        P.lathe(TEAK, T, [(0.30, 0.0), (0.30, 0.03), (0.07, 0.16), (0.06, 0.72), (0.26, 0.86)], seg=12, tall=True)
        for x, z, c in ((-0.20, 0.12, '#f2b04a'), (0.22, -0.02, '#e8785a')):
            P.lathe(CLEAR, T, [(0.075, 0.0), (0.085, 0.01), (0.10, 0.36)], x, 0.965, z, 12)
            P.lathe(M('glass', c, 0.05, emit=0.62), T, [(0.0, 0.30), (0.088, 0.30)][::-1] , x, 0.965, z, 12)
            P.lathe(M('glass', c, 0.05, emit=0.62), T, [(0.075, 0.02), (0.090, 0.30)], x, 0.965, z, 12)
            rod(T, [(x + 0.02, 1.0, z), (x + 0.09, 1.52, z + 0.02)], 0.010, M('plain', '#f3efe6', 0.5), 4)
        pic(P, T.at(-0.02, 0.985, -0.30, pitch=-math.pi / 2, roll=0.35), 'covers', -0.20, 0.20, -0.26, 0.26, 0.0, 0.5, at=(0.0, 0.0, 0.2, 1.0))

    LEAFY = ('#ffffff', '#f2f4e6', '#e2e8d4', '#d2dcc4')

    def olive(T, k=1.0, pot=True):
        """An old olive in a great white jar: a trunk that has turned with the wind, and a loose silver head."""
        if pot:
            P.lathe(CHINA.stain(0.98), T, [(0.0, 0.0), (0.62, 0.0), (0.66, 0.05), (0.92, 0.55), (1.02, 1.05), (0.98, 1.42), (0.90, 1.62), (0.98, 1.70), (0.98, 1.78), (0.88, 1.78), (0.84, 1.60), (0.0, 1.58)], seg=28, k=k)
        y0 = 1.58 * k if pot else 0.0
        bark = M('plain', '#7d6f5e', 0.95)
        top = Vector((0.18, y0 + 2.5 * k, 0.1))
        for j, (dx, dz, tw) in enumerate(((0.0, 0.0, 0.0), (0.16, 0.05, 1.3), (-0.13, 0.08, 2.9))):
            pts = [(dx * k + 0.02, y0 - 0.05, dz * k)] + [(k * (0.17 * math.sin(2.2 * t + tw) + dx * (1 - 0.4 * t) + 0.20 * t), y0 + 2.5 * k * t, k * (0.13 * math.cos(2.0 * t + tw) + dz)) for t in (0.25, 0.5, 0.75, 1.0)]
            horn(P, bark.stain(rnd.uniform(0.86, 1.1)), T, pts, [0.21 * k, 0.15 * k, 0.12 * k, 0.09 * k], 7, 9)
        crowns = [(0.0, 3.55, 0.0, 1.15), (-1.05, 3.15, 0.25, 0.85), (1.15, 3.25, -0.2, 0.90), (0.35, 3.0, 0.95, 0.8), (0.2, 3.1, -1.0, 0.8), (0.45, 4.35, 0.1, 0.80), (-0.55, 4.15, -0.35, 0.75)]
        for x, y, z, r in crowns:
            c = Vector((x * k, y0 + y * k, z * k))
            m = (top + c) / 2 + Vector((0, 0.12 * k, 0))
            horn(P, bark, T, [tuple(top - Vector((0, 0.35 * k, 0))), tuple(m), tuple(c)], [0.075 * k, 0.05 * k, 0.02 * k], 5, 5)
            n = int(17 * r)
            for i in range(n):
                a, b = rnd.uniform(0, 6.283), math.asin(rnd.uniform(-0.8, 1.0))
                d = Vector((math.cos(a) * math.cos(b), math.sin(b), math.sin(a) * math.cos(b)))
                p = c + d * r * k * rnd.uniform(0.35, 0.95)
                w = 0.60 * k * rnd.uniform(0.85, 1.25)
                g = 0.74 + 0.26 * max(0.0, d.y * 0.7 + 0.35)                # lighter where the sky reaches it
                t = tuple(q * g for q in M('plain', LEAFY[i % 4]).tint)
                U = T.at(*p, yaw=rnd.uniform(-1.3, 1.3), pitch=rnd.uniform(-0.5, 0.5), roll=rnd.uniform(-1.1, 1.1) - d.x * 0.7)
                pic(P, U, 'olive2' if i % 5 == 0 else 'olive', -w, w, -0.7 * w, 1.3 * w, 0.0, 0.7, True, t, slot='paint', nrm=(d.x * 0.4, 0.55, 1))

    def trough(T, w, n=None):
        """A long white trough of lavender in flower."""
        P.block(CHINA, T, -w / 2, w / 2, 0.0, 0.86, -0.42, 0.42, 0.04, 'x', 'y-')
        P.quad(M('plain', '#3a2e22', 1.0), T, (-w / 2 + 0.06, 0.865, 0.36), (w / 2 - 0.06, 0.865, 0.36), (w / 2 - 0.06, 0.865, -0.36), (-w / 2 + 0.06, 0.865, -0.36), None, (0, 1, 0))
        n = n or round(w / 0.42)
        for i in range(n):
            for z in (-0.17, 0.16):
                x = -w / 2 + w * (i + 0.5) / n + rnd.uniform(-0.08, 0.08)
                h = rnd.uniform(0.95, 1.25)
                for a in (0.0, 1.35):
                    pic(P, T.at(x, 0.82, z, yaw=a + rnd.uniform(-0.3, 0.3)), 'lavender', -0.50 * h, 0.50 * h, 0.0, 1.04 * h, 0.0, 0.8, True, rnd.choice(('#ffffff', '#ece8f4', '#dfe4da')), slot='paint', nrm=(0, 0.6, 1))

    def lantern(T, k=1.0):
        """A storm lantern with a fat candle, not lit by day."""
        for x in (-1, 1):
            for z in (-1, 1):
                P.block(BRONZE, T, x * 0.27 * k - 0.02, x * 0.27 * k + 0.02, 0.0, 1.15 * k, z * 0.27 * k - 0.02, z * 0.27 * k + 0.02, 0.0, 'y', 'y-y+')
        P.block(BRONZE, T, -0.31 * k, 0.31 * k, 0.0, 0.07 * k, -0.31 * k, 0.31 * k, 0.01, 'x', 'y-')
        P.block(BRONZE, T, -0.33 * k, 0.33 * k, 1.13 * k, 1.20 * k, -0.33 * k, 0.33 * k, 0.01, 'x')
        P.tube(BRONZE, T, [(0.17 * k * math.cos(t), (1.20 + 0.20 * math.sin(t)) * k, 0) for t in (math.pi * i / 8 for i in range(9))], 0.014, 4)
        P.lathe(M('plain', '#f3ead6', 0.7), T, [(0.15, 0.07), (0.15, 0.62), (0.13, 0.65), (0.0, 0.62)], 0, 0, 0, 12, k)
        for i in range(4):
            P.quad(CLEAR, T.at(0, 0, 0, yaw=math.pi / 2 * i), (-0.25 * k, 0.07 * k, 0.27 * k), (0.25 * k, 0.07 * k, 0.27 * k), (0.25 * k, 1.13 * k, 0.27 * k), (-0.25 * k, 1.13 * k, 0.27 * k), None, (0, 0, 1))

    # ---------------------------------------------------------------- to your right: nothing but glass

    def glass_wall():
        V = right                                                         # local x is the world's z, and z looks in
        bays = [-A + 0.10, -12, -6, 0, 6, 12, A]
        for x in bays[1:-1]:
            long(BRONZE, V, x - 0.055, x + 0.055, FLOOR_Y, CEIL, -0.20, 0.06, 0.012, 'y', 3.0, 'y-y+')
        long(BRONZE, V, -A, A, FLOOR_Y - 0.01, FLOOR_Y + 0.07, -0.18, 0.08, 0.01, 'x', 3.0, 'y-')
        long(BRONZE, V, -A, A, CEIL - 0.09, CEIL + 0.01, -0.18, 0.08, 0.01, 'x', 3.0, 'y+')
        for a, b in zip(bays, bays[1:]):
            P.quad(PANE, V, (a + 0.05, FLOOR_Y + 0.07, -0.07), (b - 0.05, FLOOR_Y + 0.07, -0.07), (b - 0.05, CEIL - 0.09, -0.07), (a + 0.05, CEIL - 0.09, -0.07), None, (0, 0, 1))
        # a balcony the length of the room, with flowers along it
        paved(flat(KERB - 0.012), A + 0.20, OUT, -A, A, 1.75, 2.5)
        balustrade(F.at(OUT, 0, 0, yaw=-math.pi / 2), -A - 0.2, A)
        for x in (-14.9, -3.2, 2.9, 15.0):
            trough(F.at(20.75, KERB, x, yaw=-math.pi / 2), 3.2)
        for a, b in ((-17.55, -15.9), (15.7, 17.5)):
            drape(V, a, b, 0.34, 4)
        long(BRONZE, V, -A + 0.1, A - 0.1, CEIL - 0.055, CEIL + 0.01, 0.30, 0.40, 0.008, 'x', 4.4, 'y+')

    def puff(T, w, h, d, m, r=0.16, crown=0.05):
        """One seat cushion, w wide, d deep and h high, a little fuller in its middle. Its foot is at y = 0."""
        n = 4
        out = []
        for cx, cz, a0 in ((w / 2 - r, d / 2 - r, 0), (-w / 2 + r, d / 2 - r, 90), (-w / 2 + r, -d / 2 + r, 180), (w / 2 - r, -d / 2 + r, 270)):
            out += [(cx + r * math.cos(math.radians(a0 + 90 * i / n)), cz + r * math.sin(math.radians(a0 + 90 * i / n))) for i in range(n + 1)]
        soft(P, m, T, out, [(0.0, h + crown), (0.45, h + crown * 0.86), (0.80, h + crown * 0.30), (0.95, h - 0.04), (1.0, h - 0.13), (1.0, 0.07), (0.975, 0.0)], 0.0)

    def sofa():
        """Long and low, its back to the glass, so that one looks over it to the sea."""
        T = F.at(15.7, FLOOR_Y, 0.4, yaw=-math.pi / 2)                    # local x runs along the world's z, z looks into the room
        P.block(OAKD, T, -6.35, 6.35, 0.16, 0.38, -1.20, 1.18, 0.02, 'x', 'y-')
        for x in (-5.9, -2.0, 2.0, 5.9):
            P.block(DARK, T, x - 0.07, x + 0.07, 0.0, 0.17, -1.0, 1.0, 0.0, 'z', 'y-y+')
        for i in range(3):
            puff(T.at(-4.2 + 4.2 * i, 0.38, 0.12), 4.16, 0.52, 2.10, SAND)
            puff(T.at(-4.2 + 4.2 * i, 1.32, -1.10, pitch=math.radians(78)), 4.12, 0.40, 0.98, SAND)
        puff(T.at(4.2, 0.38, 1.95), 4.16, 0.52, 1.55, SAND)               # one end is long enough to lie on
        P.block(OAKD, T, 2.2, 6.2, 0.16, 0.38, 1.18, 2.65, 0.02, 'x', 'y-')
        P.block(DARK, T, 2.5, 5.9, 0.0, 0.17, 2.30, 2.42, 0.0, 'x', 'y-y+')
        for x, z, a, c, w in ((-5.75, -0.50, 0.30, 'printed', 1.12), (-4.95, -0.36, -0.14, 'ikat', 1.0), (-0.2, -0.45, 0.10, None, 1.05), (0.75, -0.42, -0.20, 'printed', 0.98), (5.6, -0.46, -0.28, 'ikat', 1.10), (4.75, -0.36, 0.12, None, 0.95)):
            U = T.at(x, 0.90 + w * 0.47, z, yaw=a, pitch=-0.24)
            pillow(R, U, w, w, M('art', rough=0.9) if c else MIST, PLACES[c] if c else None, 0.17, 7)
        # a throw let fall over the end
        def throw(u, v):
            x = 2.6 + 1.5 * u + 0.05 * math.sin(9 * v)
            s = v * 3.0
            z = min(1.14 + s, 2.80) + (0.035 * math.sin(17 * u + 1.0) * min(1.0, (s - 1.66) * 3) if s > 1.66 else 0.0)
            y = 0.985 - 0.035 * max(0.0, 1 - abs(s - 1.55) / 0.12) if s < 1.66 else 0.955 - (s - 1.66) * 0.66
            return (x, y + 0.010 * math.sin(14 * u + 3 * v), z)
        P.grid(M('cloth', '#7e98a4', 1.0, 1.0), T, throw, 14, 18, 1.5, 3.0, (0, 1, 0.3))

    def tables():
        """Two round tables of stone before it, with books, flowers and a bowl of figs."""
        a, b = F.at(12.45, FLOOR_Y, -1.75), F.at(11.75, FLOOR_Y, 0.55)
        for T, r, h, m in ((a, 1.28, 0.80, WAVE), (b, 0.88, 1.02, OAKD)):
            P.lathe(m, T, [(0.0, h), (r - 0.05, h), (r, h - 0.03), (r, h - 0.10), (r - 0.06, h - 0.13)][::-1], seg=36)
            P.lathe(PALE if m is WAVE else BRONZE, T, [(r * 0.50, 0.0), (r * 0.46, 0.04), (r * 0.40, h * 0.5), (r * 0.52, h - 0.13)], seg=28, hard=60)
        books_(a.at(-0.42, 0.80, 0.30, yaw=0.25), ((1, 1.0), (0, 0.92), (2, 0.84)))
        T = a.at(0.45, 0.80, -0.35)
        P.lathe(CHINA, T, [(0.13, 0.0), (0.15, 0.02), (0.12, 0.05), (0.30, 0.17), (0.40, 0.31), (0.385, 0.315), (0.27, 0.17), (0.0, 0.10)], seg=24)
        for i in range(9):
            t, q = 2.4 * i, 0.20 if i < 6 else 0.07
            P.lathe(M('plain', ('#4a2a44', '#5a3350', '#3e2440')[i % 3], 0.5), T.at(q * math.cos(t), 0.20 + (0.10 if i >= 6 else 0.0), q * math.sin(t), pitch=0.4, roll=t), [(0.0, -0.07), (0.055, -0.055), (0.078, -0.005), (0.05, 0.05), (0.018, 0.09), (0.0, 0.10)], seg=9, hard=60)
        P.lathe(CHINA, b, [(0.10, 0.0), (0.17, 0.05), (0.21, 0.20), (0.17, 0.36), (0.09, 0.44), (0.085, 0.52), (0.11, 0.55), (0.09, 0.54)], 0.12, 1.02, -0.18, 20)
        for i in range(7):
            pic(P, b.at(0.12, 1.50, -0.18, yaw=0.9 * i, pitch=0.30 + 0.05 * i, roll=0.5 * math.sin(2.3 * i)), 'olive2' if i % 2 else 'olive', -0.40, 0.40, 0.0, 0.82, 0.0, 0.7, True, LEAFY[i % 3], slot='paint', nrm=(0, 0.5, 1))
        tray = b.at(-0.28, 1.02, 0.30)
        for x, z in ((-0.10, 0.0), (0.18, 0.13)):
            P.lathe(CHINA, tray, [(0.0, 0.012), (0.12, 0.014), (0.15, 0.03)][::-1], x, 0, z, 16)
            P.lathe(CHINA, tray, [(0.045, 0.02), (0.07, 0.06), (0.078, 0.13), (0.070, 0.13), (0.06, 0.08), (0.0, 0.07)], x, 0, z, 14)
            P.lathe(M('plain', '#4a2c18', 0.3), tray, [(0.069, 0.112), (0.0, 0.112)], x, 0, z, 12)
        # a round rug under them, plaited of rush
        c = S.chart()
        T = flat(FLOOR_Y + 0.02, F.at(12.6, 0, -0.4))
        for i in range(9):
            r0, r1 = 3.1 * i / 9, 3.1 * (i + 1) / 9
            q0, q1 = ring_(r0, 40), ring_(r1, 40)
            m = M('cloth', ('#c6b9a2', '#b3a48a', '#d2c8b4')[i % 3], 1.0, 1.0)
            for j in range(40):
                q = [q0[j], q1[j], q1[(j + 1) % 40], q0[(j + 1) % 40]] if i else [(0, 0), q1[j], q1[(j + 1) % 40]]
                S.poly(m, T, [(x, y, 0) for x, y in q], (0, 0, 1), None, c, q)

    def books_(T, which):
        """Big books lying one on the other, the top one seen by its cover."""
        y = 0.0
        for k, (i, s) in enumerate(which):
            w, d, h = 0.80 * s, 1.04 * s, 0.10 + 0.02 * (i % 3)
            U = T.at(0, y, 0, yaw=(0.0, 0.16, -0.10, 0.22)[k % 4])
            c = art_.COVERS[i][0]
            P.block(M('plain', '#eee7d8', 0.9), U, -w / 2 + 0.02, w / 2 - 0.02, 0.012, h - 0.012, -d / 2 + 0.02, d / 2 - 0.02, 0.0, 'x', 'y-y+')
            P.block(M('plain', c, 0.5), U, -w / 2, w / 2, 0.0, 0.013, -d / 2, d / 2, 0.0, 'z', 'y-')
            P.block(M('plain', c, 0.5), U, -w / 2 - 0.004, -w / 2 + 0.02, 0.0, h, -d / 2, d / 2, 0.004, 'z', 'y-')
            P.block(M('plain', c, 0.5), U, -w / 2, w / 2, h - 0.013, h, -d / 2, d / 2, 0.0, 'z', 'y-y+')
            pic(P, U.at(0, h, 0, pitch=-math.pi / 2), 'covers', -w / 2, w / 2, -d / 2, d / 2, 0.0, 0.45, at=(i / 5 + 0.002, 0.0, (i + 1) / 5 - 0.002, 1.0))
            y += h
        return y

    def armchair(T, m=SAND):
        """A tub of linen on an oak plinth, half a circle round whoever sits in it."""
        P.lathe(OAKD, T, [(0.0, 0.0), (0.78, 0.0), (0.80, 0.02), (0.80, 0.14), (0.0, 0.14)], seg=26)
        n, a0, a1 = 22, math.radians(-28), math.radians(208)
        sec = [(0.82, 0.14), (1.06, 0.16), (1.13, 0.26), (1.15, 0.80), (1.13, 1.30), (1.07, 1.44), (0.97, 1.48), (0.87, 1.42), (0.82, 1.28), (0.80, 0.62)]

        def shell(u, v):
            t = v * (len(sec) - 1)
            i = min(int(t), len(sec) - 2)
            r = sec[i][0] + (sec[i + 1][0] - sec[i][0]) * (t - i)
            y = sec[i][1] + (sec[i + 1][1] - sec[i][1]) * (t - i)
            a = a0 + (a1 - a0) * u
            low = 0.36 * (1 - min(1.0, min(u, 1 - u) / 0.34) ** 0.8)         # the arms come down toward the front
            return (r * math.cos(a), 0.14 + (y - 0.14) * (1 - low), -r * math.sin(a))
        for v0, v1, q in ((0.0, 0.62, (0, 0, -1)), (0.62, 1.0, (0, 0, 1))):
            P.grid(m, T, lambda u, v: shell(u, v0 + (v1 - v0) * v), n, 7, 4.6, 1.5, q)
        for s, u in ((1, 0.0), (-1, 1.0)):
            q = [shell(u, k / 9) for k in range(10)]
            P.poly(m, T, q if s > 0 else q[::-1], (s * 0.35, 0, 1))
        P.lathe(m, T, [(0.80, 0.14), (0.83, 0.30), (0.83, 0.60), (0.78, 0.70), (0.55, 0.76), (0.0, 0.79)], 0, 0, 0.04, 28, hard=70)

    def telescope(T):
        """Brass and oak, on three legs, turned to the islands."""
        H = Vector((0, 2.55, 0))
        for i in range(3):
            a = 2 * math.pi * i / 3 + 0.5
            rod(T, [(0.10 * math.cos(a), 2.42, 0.10 * math.sin(a)), (0.95 * math.cos(a), 0.0, 0.95 * math.sin(a))], 0.034, OAKD, 6)
            rod(T, [(0.50 * math.cos(a), 1.23, 0.50 * math.sin(a)), (0, 1.12, 0)], 0.014, BRASS, 4)
        P.lathe(BRASS, T, [(0.0, 2.34), (0.14, 2.36), (0.14, 2.44), (0.05, 2.48), (0.05, 2.62)], seg=12)
        U = T.at(*H, yaw=0.0, pitch=math.pi / 2 - 0.10)
        P.lathe(BRASS, U, [(0.0, -1.30), (0.06, -1.30), (0.06, -1.06), (0.045, -1.04), (0.075, -0.86), (0.075, -0.55), (0.10, -0.52), (0.10, 1.30), (0.13, 1.33), (0.13, 1.62), (0.10, 1.63), (0.10, 1.50), (0.0, 1.49)], 0, 0, 0.12, 16)
        P.lathe(dyed('timber', '#6e4326'), U, [(0.104, -0.30), (0.104, 1.05)], 0, 0, 0.12, 16)

    # ---------------------------------------------------------------- to your left: the marble

    def marble():
        """Four great slabs hung a hand's breadth off the wall, light behind their edges; a long niche; a floating shelf."""
        V = left                                                          # local x is the world's -z
        y0, y1, z = FLOOR_Y + 0.14, CEIL - 0.22, 0.16
        nx, n0, n1, deep = 6.4, 1.50, 3.86, 1.0
        S.face(M('plain', '#6e6458', 0.8), V, rect(-14.6, 14.6, FLOOR_Y, CEIL), 0.0, [rect(-nx - 0.02, nx + 0.02, n0 - 0.02, n1 + 0.02)])
        booked(V, 0.0, 7.2, y0, y1, 4, z, (-nx, nx, n0, n1), (0.4, 1.1), m=HONED)
        for y, n in ((y1, (0, 1, 0)), (y0, (0, -1, 0))):
            S.quad(PALE, V, (-14.4, y, 0.0), (14.4, y, 0.0), (14.4, y, z), (-14.4, y, z), 'x', n)
        for i in range(8):                                                # light runs down behind their heads and out under their feet
            x = -12.6 + 3.6 * i
            R.area(V, (x, CEIL - 0.05, 0.34), (x, 2.0, 0.17), '#ffdcae', 36, 3.4, 0.12)
            R.area(V, (x, FLOOR_Y + 0.12, 0.10), (x, FLOOR_Y, 0.9), '#ffd9a8', 7, 3.4, 0.08)
        # the niche, lined with oak
        out = rect(-nx, nx, n0, n1)
        reveal(S, BRONZE.stain(1.1), V, [out[0], out[3], out[2], out[1]], z + 0.03, z - deep, 0.05, closed=True)
        S.face(OAKD, V, out, z - deep + 0.01)
        P.frame(BRASS, V, -nx - 0.05, nx + 0.05, n0 - 0.05, n1 + 0.05, [(0.0, z - 0.01), (0.0, z + 0.035), (0.05, z + 0.035)])
        for s in (-1, 1):
            P.block(BRONZE, V, s * 2.2 - 0.03, s * 2.2 + 0.03, n0, n1, z - deep, z - 0.06, 0.006, 'y', 'y-y+z-')
        P.block(BRONZE, V, -2.17, 2.17, 2.78, 2.83, z - deep, z - 0.10, 0.006, 'x', 'x-x+z-')
        for i in range(6):
            x = -5.3 + 2.12 * i
            R.area(V, (x, n1 - 0.03, z - 0.18), (x, n0, z - deep * 0.72), '#ffd8a4', 21, 1.9, 0.08)
        q = lambda x, y=n0, zz=z - 0.52: V.at(x, y, zz)
        vase(q(-5.55), 'bottle', CHINA, 1.62)
        vase(q(-4.55), 'moon', M('plain', '#9fb6bd', 0.2), 1.22)
        vase(q(-3.72), 'jar', CHINA, 0.92)
        vase(q(-2.85), 'meiping', M('plain', '#2c5876', 0.16), 1.45)
        coral_(q(0.0, 2.83), 0.92)
        T = q(-1.35, 2.83)
        books_(T.at(0, 0, 0.05, yaw=0.1), ((3, 0.72), (4, 0.66)))
        frame_(q(1.45, 2.83, z - 0.45), 0, 0.78, 0.62)
        T = q(-1.10)
        P.lathe(M('plain', '#c6a15c', 0.30, 1.0), T, [(0.0, 0.0), (0.24, 0.0), (0.24, 0.05), (0.04, 0.09), (0.035, 0.34)], seg=16)
        P.lathe(BRASS, T.at(0, 0.66, 0, pitch=math.pi / 2), [(0.33, -0.03), (0.36, 0.0), (0.33, 0.03), (0.30, 0.0), (0.33, -0.03)], seg=30)
        vase(q(0.35), 'bowl', M('plain', '#a9c0bd', 0.2), 0.62)
        vase(q(1.40), 'gu', M('plain', '#8a6d42', 0.36, 1.0), 0.98)
        pebbles(q(3.35), (0.52, 0.40, 0.28))
        frame_(q(4.55, n0, z - 0.45), 1, 1.02, 0.80)
        vase(q(5.70), 'moon', CHINA, 1.40)
        # the shelf
        h0, h1, d = -0.70, -0.44, 1.75
        S.block(WAVE, V, -8.6, 8.6, h0, h1, 0.05, d, 0.03, 'x', 'z-')
        for i in range(4):
            R.area(V, (-6.3 + 4.2 * i, h0 - 0.03, 0.9), (-6.3 + 4.2 * i, FLOOR_Y, 0.7), '#ffd9a8', 13, 3.8, 0.10)
        T = V.at(-6.9, h1, 0.95)
        books_(T, ((3, 1.0), (4, 0.94), (0, 0.88)))
        T = V.at(-3.9, h1, 0.90)
        P.lathe(OAKD, T, [(0.20, 0.0), (0.24, 0.02), (0.40, 0.13), (0.66, 0.30), (0.75, 0.42), (0.72, 0.42), (0.60, 0.29), (0.36, 0.15), (0.0, 0.09)], seg=30, k=1.05)
        for i in range(11):
            t, r = 2.4 * i, (0.40 if i < 7 else 0.18)
            P.ball(M('plain', ('#e2c04a', '#d8b23c', '#e9cc62')[i % 3], 0.5), T, r * math.cos(t), 0.36 + (0.15 if i >= 7 else 0.0), r * math.sin(t), 0.135, 9, 6, 1.1)
        T = V.at(4.4, h1, 0.85)
        pot_orchid(T)
        pebbles(V.at(6.9, h1, 0.9), (0.42, 0.34, 0.25, 0.17))
        # the ends of the wall: upright oak
        for s in (-1, 1):
            a, b = sorted((s * 14.6, s * (A - 0.02)))
            S.face(M('plain', '#5b4a37', 0.9), V, rect(a, b, FLOOR_Y, CEIL), 0.02)
            slats(V, a + 0.10, b - 0.06, FLOOR_Y, CEIL, 0.02, 0.22)

    def slats(V, x0, x1, y0, y1, z0, z1, one=0.31, w=0.17, m=None):
        n = max(1, round((x1 - x0) / one))
        ys = cuts(y0, y1, 2.75)
        for i in range(n):
            x = x0 + (x1 - x0) * (i + 0.5) / n
            k = (m or OAK).stain(rnd.uniform(0.82, 1.0))
            for a, b in zip(ys, ys[1:]):
                P.quad(k, V, (x - w / 2, a, z1), (x + w / 2, a, z1), (x + w / 2, b, z1), (x - w / 2, b, z1), 'y', (0, 0, 1))
                for s in (-1, 1):
                    P.quad(k, V, (x + s * w / 2, a, z1), (x + s * w / 2, a, z0), (x + s * w / 2, b, z0), (x + s * w / 2, b, z1), 'y', (s, 0, 0))

    def vase(T, kind, m, h):
        """`h` high whatever its shape."""
        s = VASES[kind]
        P.lathe(m, T, s, seg=22, k=h / max(p[1] for p in s), hard=60)

    def pebbles(T, rs):
        """Smooth stones that somebody has stood one on another."""
        y = 0.0
        for i, r in enumerate(rs):
            h = r * (0.50, 0.44, 0.52, 0.6)[i % 4]
            P.ball(M('plain', ('#b9b4aa', '#8f9490', '#d6d0c4', '#a39c90')[i % 4], 0.55), T.at(0.05 * r * (-1) ** i, y + h, 0, roll=(0.05, -0.07, 0.04, -0.05)[i % 4], yaw=i), 0, 0, 0, r, 18, 10, h / r)
            y += h * 1.94

    def coral_(T, h):
        """A fan of white coral on a block of bronze."""
        P.block(BRONZE, T, -0.26, 0.26, 0.0, 0.10, -0.14, 0.14, 0.012, 'x', 'y-')
        r = __import__('random').Random(5)

        def grow(p, a, L, w, k):
            q = (p[0] + L * math.sin(a), p[1] + L * math.cos(a), p[2] + r.uniform(-0.03, 0.03))
            m = ((p[0] + q[0]) / 2 + r.uniform(-0.02, 0.02), (p[1] + q[1]) / 2, (p[2] + q[2]) / 2)
            horn(P, M('plain', '#ece5d8', 0.8), T, [p, m, q], [w, w * 0.86, w * 0.70], 5, 3)
            if k:
                for d in ((-0.42, 0.30) if k % 2 else (-0.30, 0.44)):
                    grow(q, a + d * r.uniform(0.8, 1.25), L * r.uniform(0.70, 0.86), w * 0.70, k - 1)
        for a in (-0.42, 0.05, 0.45):
            grow((a * 0.12, 0.09, 0.0), a, h * 0.30, 0.042, 3)

    def frame_(T, i, w, h):
        """A photograph in a thin black frame, leaning on its strut."""
        T = T.at(0, 0, 0, pitch=-0.14)
        P.frame(M('plain', '#1c1917', 0.4), T, -w / 2, w / 2, 0.0, h, [(0.0, -0.03), (0.0, 0.03), (0.035, 0.03), (0.035, 0.0)])
        S.quad(M('plain', '#f1ece2', 0.8, dens=2.5), T, (-w / 2 + 0.03, 0.03, 0.006), (w / 2 - 0.03, 0.03, 0.006), (w / 2 - 0.03, h - 0.03, 0.006), (-w / 2 + 0.03, h - 0.03, 0.006), None, (0, 0, 1))
        m = 0.11
        pic(S, T, 'photos', -w / 2 + m, w / 2 - m, m, h - m, 0.012, 0.25, dens=2.5, at=(i / 3 + 0.004, 0.0, (i + 1) / 3 - 0.004, 1.0))

    def pot_orchid(T):
        P.lathe(CHINA, T, [(0.0, 0.0), (0.26, 0.0), (0.29, 0.03), (0.38, 0.24), (0.40, 0.46), (0.37, 0.52), (0.33, 0.50), (0.0, 0.44)], seg=22)
        for i in range(8):
            a = 0.78 * i + 0.2
            pts = [(0.10 * math.cos(a), 0.46, 0.10 * math.sin(a)), (0.34 * math.cos(a), 0.72, 0.34 * math.sin(a)), (0.68 * math.cos(a), 0.62, 0.68 * math.sin(a))]
            c = curve(pts, 4)
            sd = Vector((-math.sin(a), 0, math.cos(a)))
            for j in range(4):
                w0, w1 = (0.10 * math.sin(math.pi * (0.16 + 0.84 * t)) for t in (j / 4, (j + 1) / 4))
                P.poly(M('leaf', (0.20, 0.36, 0.16), 0.35), T, [tuple(c[j] - sd * w0), tuple(c[j] + sd * w0), tuple(c[j + 1] + sd * w1), tuple(c[j + 1] - sd * w1)], (0.2 * math.cos(a), 1, 0.2 * math.sin(a)))
        for a, k in ((0.25, 1.0), (-0.55, 0.9)):
            pic(P, T.at(0, 0.42, 0, yaw=a), 'orchid', -0.42 * k, 0.98 * k, 0.0, 2.0 * k, 0.0, 0.5, True, slot='paint', nrm=(0, 0.3, 1))

    # ---------------------------------------------------------------- behind you: the lift, the bar, the canvas

    def lift_():
        """A tall portal of marble; the bronze doors of the lift in it, a sun rising over water where they meet."""
        V = back
        ow, oh, z = 4.3, 6.4, 0.34
        dw, dh = 2.40, 3.22
        S.face(M('plain', '#5a5148', 0.8), V, [(-ow, FLOOR_Y), (-dw, FLOOR_Y), (-dw, dh), (dw, dh), (dw, FLOOR_Y), (ow, FLOOR_Y), (ow, oh), (-ow, oh)], 0.0)
        for s in (-1, 1):                                                 # the slabs, matched about the doors
            x0, x1 = sorted((s * dw, s * ow))
            c = S.chart()
            for p0, p1, q0, q1 in ((x0, x1, FLOOR_Y, oh), (*sorted((0.0, s * dw)), dh, oh)):
                q = rect(p0, p1, q0, q1)
                S.poly(WAVE, V, [(x, y, z) for x, y in q], (0, 0, 1), [(y + 2.0, abs(x) + 1.3) for x, y in q], c, q)
            S.quad(WAVE, V, (s * ow, FLOOR_Y, z), (s * ow, FLOOR_Y, 0), (s * ow, oh, 0), (s * ow, oh, z), 'y', (s, 0, 0))
            S.quad(BRONZE.stain(1.15), V, (s * dw, FLOOR_Y, z), (s * dw, FLOOR_Y, -0.30), (s * dw, dh, -0.30), (s * dw, dh, z), 'y', (-s, 0, 0))
            a, b = sorted((0.0, s * dw))
            c = S.face(M('plain', '#5c4532', 0.38), V, rect(a, b, FLOOR_Y, dh), -0.22)
            R.paint(V, c, PLACES['lift'], a, b, FLOOR_Y, dh, -0.22, s > 0, m=M('paint', rough=0.38))
        S.quad(WAVE, V, (-ow, oh, z), (ow, oh, z), (ow, oh, 0), (-ow, oh, 0), 'x', (0, 1, 0))
        S.quad(BRONZE.stain(1.15), V, (-dw, dh, z), (dw, dh, z), (dw, dh, -0.30), (-dw, dh, -0.30), 'x', (0, -1, 0))
        P.block(DARK, V, -0.008, 0.008, FLOOR_Y, dh, -0.222, -0.212, 0.0, 'y', 'y-y+z-')
        P.frame(BRASS, V, -dw - 0.10, dw + 0.10, FLOOR_Y - 0.10, dh + 0.10, [(0.0, z), (0.0, z + 0.05), (0.10, z + 0.05), (0.10, z - 0.02)], sides='ltr')
        P.frame(BRASS, V, -0.62, 0.62, dh + 0.42, dh + 0.80, [(0.0, z), (0.0, z + 0.06), (0.03, z + 0.06), (0.03, z + 0.02)])
        pic(S, V, 'indicator', -0.59, 0.59, dh + 0.45, dh + 0.77, z + 0.02, 0.3, dens=2.5)
        R.area(V, (0, dh + 0.60, z + 0.9), (0, dh + 0.60, z), '#ffd8a0', 5, 0.9, 0.2)
        P.block(BRASS, V, dw + 0.42, dw + 0.62, 0.0, 0.50, z, z + 0.03, 0.006, 'y', 'z-')
        for y in (0.15, 0.35):
            P.lathe(glow('#ffe2b0', 1.4), V.at(dw + 0.52, y, z + 0.03, pitch=math.pi / 2), [(0.045, 0.0), (0.045, 0.012), (0.0, 0.014)], seg=12)
        for s in (-1, 1):
            tube_lamp(V, s * 3.62, 1.95, z)
        R.area(V, (0, oh + 0.12, 0.7), (0, 1.2, 0.36), '#ffdcae', 70, 6.8, 0.12)

    def tube_lamp(V, x, y, z, h=1.9):
        """A tube of frosted glass held in two cups of brass."""
        for s in (-1, 1):
            P.lathe(BRASS, V, [(0.0, -0.10), (0.10, -0.10), (0.115, 0.0), (0.10, 0.12), (0.0, 0.12)], x, y + s * h / 2, z + 0.24, 14)
            rod(V, [(x, y + s * h / 2, z), (x, y + s * h / 2, z + 0.20)], 0.030, BRASS, 6)
        n = 5
        for i in range(n):
            t = (i + 0.5) / n
            P.lathe(glow('#ffe6bd', 1.2 + 0.7 * math.sin(math.pi * t)), V, [(0.085, y - h / 2 + 0.1 + (h - 0.2) * i / n), (0.085, y - h / 2 + 0.1 + (h - 0.2) * (i + 1) / n)], x, 0, z + 0.24, 14)
        R.halo(V, (x, y, z + 0.40), 1.7, '#ffcf96')
        R.area(V, (x, y, z + 0.50), (x, y, z), '#ffd9a6', 9, 0.3, h)
        R.lamp(V, (x, y, z + 0.60), '#ffd9a6', 26, 0.1)

    def plain_wall():
        """What stands between: warm white, with a thin shadow line every three paces."""
        V = back
        for x0, x1, hole in ((-A, -4.3, None), (4.3, A, rect(6.0, 15.6, 0.86, 5.70))):
            S.face(WALL, V, rect(x0, x1, FLOOR_Y, CEIL), 0.0, [hole] if hole else [])
        for x in (-17.0, -5.3, 5.3, 17.0):
            P.quad(DARK, V, (x - 0.012, FLOOR_Y + 0.2, 0.006), (x + 0.012, FLOOR_Y + 0.2, 0.006), (x + 0.012, CEIL, 0.006), (x - 0.012, CEIL, 0.006), 'y', (0, 0, 1))
        for x0, x1 in ((-A, -4.3), (4.3, A)):
            long(OAKD, V, x0, x1, FLOOR_Y, FLOOR_Y + 0.16, 0.0, 0.05, 0.008, 'x', 3.4, 'y-z-')
        S.face(WALL, V, rect(-4.3, 4.3, 6.4, CEIL), 0.0)

    BAR = (6.0, 15.6, 0.86, 5.70)

    def bar():
        """Oak and marble: shelves of glass in a lit recess, a counter under them, and an island to sit at."""
        V = back
        x0, x1, y0, y1 = BAR
        deep = 0.95
        out = rect(x0, x1, y0, y1)
        reveal(S, OAKD, V, [out[0], out[3], out[2], out[1]], 0.02, -deep, 0.04, closed=True)
        booked(V, (x0 + x1) / 2, (x1 - x0) / 2, y0, y1, 2, -deep + 0.01, None, (1.8, 0.3))
        P.frame(BRONZE, V, x0 - 0.10, x1 + 0.10, y0 - 0.10, y1 + 0.10, [(0.0, 0.0), (0.0, 0.05), (0.10, 0.05), (0.10, -0.06)])
        shelf_ = (2.05, 3.25, 4.45)
        for y in shelf_:
            long(M('glass', '#cfe8e2', 0.04, emit=0.12), V, x0 + 0.02, x1 - 0.02, y - 0.03, y, -deep + 0.03, -0.16, 0.0, 'x', 3.2, 'x-x+z-')
            long(BRASS, V, x0 + 0.02, x1 - 0.02, y - 0.045, y + 0.012, -0.16, -0.13, 0.005, 'x', 3.2, 'x-x+')
            for i in range(3):
                x = x0 + (x1 - x0) * (i + 0.5) / 3
                R.area(V, (x, y - 0.06, -deep + 0.12), (x, y - 1.2, -deep + 0.02), '#ffd9a4', 13, 3.0, 0.05)
        for i in range(3):
            x = x0 + (x1 - x0) * (i + 0.5) / 3
            R.area(V, (x, y1 - 0.04, -0.2), (x, y0, -deep), '#ffdcaa', 26, 3.0, 0.10)
        k = 0
        for j, y in enumerate(shelf_):
            x = x0 + 0.42
            while x < x1 - 0.32:
                near = min(abs(x - (x0 + (x1 - x0) * q)) for q in (0.33, 0.67))
                if near < 0.24:
                    x += 0.30
                    continue
                part = int((x - x0) / (x1 - x0) * 3)
                if (part + j) % 3 == 1:                                    # glasses between the bottles
                    glass_(V.at(x, y, -0.50), k % 3)
                    x += 0.34
                else:
                    flask(V, x, y, -0.52 + 0.05 * math.sin(k * 2.1), k)
                    x += rnd.uniform(0.36, 0.50)
                k += 1
        # the counter below, with doors of oak
        long(OAKD, V, x0 - 0.10, x1 + 0.10, FLOOR_Y + 0.14, 0.30, 0.0, 0.92, 0.012, 'x', 2.45, 'z-y-')
        P.block(DARK, V, x0, x1, FLOOR_Y, FLOOR_Y + 0.15, 0.0, 0.80, 0.0, 'x', 'z-y-y+')
        for i in range(1, 8):
            x = x0 - 0.10 + (x1 - x0 + 0.20) * i / 8
            P.quad(DARK, V, (x - 0.012, FLOOR_Y + 0.16, 0.926), (x + 0.012, FLOOR_Y + 0.16, 0.926), (x + 0.012, 0.29, 0.926), (x - 0.012, 0.29, 0.926), 'y', (0, 0, 1))
        for i in range(8):
            x = x0 - 0.10 + (x1 - x0 + 0.20) * (i + (0.90 if i % 2 == 0 else 0.10)) / 8
            rod(V, [(x, -0.55, 0.975), (x, 0.10, 0.975)], 0.018, BRASS, 5)
        S.block(WAVE, V, x0 - 0.16, x1 + 0.16, 0.30, 0.40, -0.02, 1.0, 0.02, 'x', 'z-')
        S.quad(WAVE, V, (x0 - 0.10, 0.40, 0.012), (x1 + 0.10, 0.40, 0.012), (x1 + 0.10, 0.80, 0.012), (x0 - 0.10, 0.80, 0.012), 'x', (0, 0, 1))
        coffee(V.at(13.7, 0.40, 0.48))
        T = V.at(7.1, 0.40, 0.55)
        vase(T, 'jar', CHINA, 0.62)
        for i in range(6):
            pic(P, T.at(0, 0.55, 0, yaw=1.05 * i, pitch=0.35, roll=0.45 * math.sin(2.1 * i)), 'olive', -0.45, 0.45, 0.0, 0.95, 0.0, 0.7, True, LEAFY[i % 3], slot='paint', nrm=(0, 0.5, 1))
        T = V.at(10.3, 0.40, 0.50)                                        # lemons on a stand
        P.lathe(CHINA, T, [(0.20, 0.0), (0.21, 0.02), (0.05, 0.07), (0.05, 0.24), (0.12, 0.28), (0.42, 0.33), (0.43, 0.38), (0.40, 0.37), (0.0, 0.31)], seg=24)
        for i in range(8):
            t, r = 2.4 * i, (0.24 if i < 5 else 0.09)
            P.ball(M('plain', ('#e6c33e', '#efd257')[i % 2], 0.5), T, r * math.cos(t), 0.43 + (0.15 if i >= 5 else 0.0), r * math.sin(t), 0.115, 9, 6, 1.12)
        # the island
        a, b, z0, z1, top = 6.5, 15.1, 3.35, 5.0, 0.52
        S.block(WAVE, V, a, b, top - 0.14, top, z0, z1, 0.02, 'x')
        for q0, q1 in ((a, a + 0.14), (b - 0.14, b)):
            S.block(WAVE, V, q0, q1, FLOOR_Y, top - 0.14, z0, z1, 0.02, 'y', 'y-y+')
        S.quad(M('plain', '#5b4a37', 0.9), V, (a + 0.14, FLOOR_Y, z1 - 0.44), (b - 0.14, FLOOR_Y, z1 - 0.44), (b - 0.14, top - 0.14, z1 - 0.44), (a + 0.14, top - 0.14, z1 - 0.44), 'x', (0, 0, 1))
        slats(V, a + 0.16, b - 0.16, FLOOR_Y, top - 0.14, z1 - 0.44, z1 - 0.34, 0.20, 0.13, OAK)
        S.quad(OAKD, V, (b - 0.14, FLOOR_Y, z0 + 0.10), (a + 0.14, FLOOR_Y, z0 + 0.10), (a + 0.14, top - 0.14, z0 + 0.10), (b - 0.14, top - 0.14, z0 + 0.10), 'x', (0, 0, -1))
        R.area(V, (10.8, top - 0.17, z1 - 0.12), (10.8, FLOOR_Y, z1 - 0.36), '#ffd8a4', 22, 8.0, 0.06)
        for i in range(3):
            stool(V.at(8.2 + 2.6 * i, 0, 5.75, yaw=(0.12, -0.08, 0.2)[i]))
        T = V.at(12.9, top, 4.15)
        P.lathe(BRASS, T, [(0.0, 0.0), (0.62, 0.0), (0.66, 0.05), (0.63, 0.06), (0.60, 0.025), (0.0, 0.022)], seg=32)
        for i, (x, zz) in enumerate(((-0.25, 0.1), (0.05, -0.22), (0.30, 0.12))):
            glass_(T.at(x, 0.026, zz), 1, 1.1, '#f3cf86')
        T = V.at(8.6, top, 4.1)
        books_(T.at(0, 0, 0, yaw=1.4), ((2, 0.9), (3, 0.84)))
        for i in range(3):                                                # three small lamps over it
            x = 8.2 + 2.6 * i
            rod(V, [(x, CEIL, 4.2), (x, 5.25, 4.2)], 0.012, DARK, 4)
            P.lathe(BRASS, V, [(0.10, 0.62), (0.055, 0.66), (0.045, 0.80), (0.0, 0.82)], x, 4.45, 4.2, 12)
            for h0, h1, e in ((0.0, 0.16, 1.1), (0.16, 0.34, 1.7), (0.34, 0.50, 1.7), (0.50, 0.62, 1.1)):
                f = lambda h: 0.30 * math.sqrt(max(0.0, 1 - ((h - 0.31) / 0.33) ** 2))
                P.lathe(glow('#fff0d6', e), V, [(f(h0), h0), (f((h0 + h1) / 2), (h0 + h1) / 2), (f(h1), h1)], x, 4.45, 4.2, 16, hard=80)
            R.halo(V, (x, 4.76, 4.5), 1.3, '#ffd9a4')
            R.lamp(V, (x, 4.70, 4.2), '#ffdcae', 60, 0.28)

    def flask(V, x, y, z, i, k=1.0):
        """A bottle, the light of the recess behind it in its spirit."""
        shapes = ([(0.13, 0.0), (0.13, 0.56), (0.05, 0.72), (0.045, 0.98)], [(0.16, 0.0), (0.16, 0.44), (0.055, 0.62), (0.05, 0.84)],
                  [(0.09, 0.0), (0.18, 0.20), (0.15, 0.42), (0.05, 0.58), (0.045, 0.80)], [(0.115, 0.0), (0.115, 0.70), (0.05, 0.86), (0.048, 1.02)])
        shades = ('#c98a3c', '#b9d8dc', '#e3b765', '#7fa98a', '#e9e2d0', '#5f98b4', '#b8683a', '#dca650', '#9dbb9a')
        s = shapes[(i * 7 + 3) % 4]
        P.lathe(M('glass', shades[(i * 5 + i // 9) % 9], 0.05, emit=0.50), V, s, x, y, z, 9, k, 50)
        r, h = s[-1]
        P.lathe((BRASS, OAKD, CHINA)[i % 3], V, [(r + 0.012, h - 0.10), (r + 0.014, h + 0.05), (0.0, h + 0.06)], x, y, z, 7, k, 60)
        if i % 4 != 2:
            w = max(p[0] for p in s) + 0.005
            u0, v0, u1, v1 = PLACES['labels']
            q = (i * 3) % 8
            a, b = (u0 + (u1 - u0) * (q + e) / 8 for e in (0.05, 0.95))
            P.lathe(M('art', rough=0.6), V, [(w, 0.10), (w, 0.40)], x, y, z, 4, k, 34, (math.radians(30), math.radians(150)), region=(b, v0, a, v1))

    def glass_(T, kind, k=1.0, wine=None):
        prof = ([(0.12, 0.0), (0.12, 0.012), (0.018, 0.03), (0.016, 0.30), (0.10, 0.36), (0.135, 0.48), (0.12, 0.66)],
                [(0.13, 0.0), (0.125, 0.012), (0.018, 0.03), (0.016, 0.26), (0.16, 0.34), (0.19, 0.42)],
                [(0.115, 0.0), (0.12, 0.02), (0.125, 0.30)])[kind]
        P.lathe(CLEAR, T, prof, seg=10, k=k)
        if wine:
            P.lathe(M('glass', wine, 0.05, emit=0.55), T, [(0.172, 0.385), (0.0, 0.386)], seg=10, k=k)

    def stool(T):
        """A bar stool: a round of linen on a stem of bronze, a low back of bent oak."""
        P.lathe(BRONZE, T, [(0.0, 0.0), (0.46, 0.0), (0.47, 0.03), (0.40, 0.06), (0.06, 0.08), (0.05, 0.14), (0.05, 1.34), (0.20, 1.40)], 0, FLOOR_Y, 0, 22)
        rod(T, [(0.30 * math.cos(t), FLOOR_Y + 0.52, 0.30 * math.sin(t)) for t in (2 * math.pi * i / 20 for i in range(20))], 0.022, BRONZE, 5, True)
        rod(T, [(-0.30, FLOOR_Y + 0.52, 0), (0.30, FLOOR_Y + 0.52, 0)], 0.018, BRONZE, 5)
        P.lathe(SAND, T, [(0.44, 1.38), (0.50, 1.42), (0.51, 1.52), (0.46, 1.60), (0.28, 1.64), (0.0, 1.645)], 0, FLOOR_Y, 0, 22, hard=70)
        n = 14

        def rail(s):
            def fn(u, v):
                a = math.radians(-20 + 220 * u)
                r = 0.52 + 0.035 * s + 0.05 * v
                return (r * math.cos(a), FLOOR_Y + 1.62 + 0.44 * v * math.sin(math.pi * (0.18 + 0.64 * u)), r * math.sin(a))
            return fn
        P.grid(OAKD, T, rail(1), n, 2, 2.0, 0.4, (0, 0, 1))
        P.grid(OAKD, T, rail(-1), n, 2, 2.0, 0.4, (0, 0, -1))

    def coffee(T):
        """A small machine for coffee, polished steel."""
        steel = M('plain', '#d8d8d6', 0.2, 1.0)
        P.block(steel, T, -0.62, 0.62, 0.06, 0.16, -0.36, 0.42, 0.02, 'x')
        P.block(steel, T, -0.60, 0.60, 0.16, 0.86, -0.36, 0.02, 0.05, 'x', 'y-')
        P.block(steel, T, -0.60, 0.60, 0.62, 0.90, -0.36, 0.40, 0.05, 'x')
        P.block(OAKD, T, -0.60, 0.60, 0.90, 0.93, -0.34, 0.36, 0.01, 'x', 'y-')
        for x in (-0.28, 0.28):
            P.lathe(steel, T, [(0.09, 0.50), (0.10, 0.52), (0.10, 0.62)], x, 0, 0.22, 12)
            rod(T, [(x, 0.53, 0.28), (x, 0.50, 0.62)], 0.028, OAKD, 6)
            P.lathe(CHINA, T, [(0.045, 0.16), (0.07, 0.20), (0.078, 0.28), (0.07, 0.28), (0.0, 0.22)], x, 0, 0.22, 12)
        for x in (-0.3, 0.0, 0.3):
            P.lathe(CHINA, T, [(0.05, 0.93), (0.078, 1.0), (0.082, 1.07), (0.07, 1.07), (0.0, 1.0)], x, 0, 0.0, 12)

    def gallery():
        """The big canvas over a long table of oak."""
        V = back
        x0, x1, y0, y1 = -15.9, -7.1, 1.30, 7.03
        c = S.face(M('plain', '#efe8da', 0.7), V, rect(x0, x1, y0, y1), 0.10)
        R.paint(V, c, PLACES['canvas'], x0, x1, y0, y1, 0.10, m=M('paint', rough=0.5))
        P.frame(OAK, V, x0 - 0.10, x1 + 0.10, y0 - 0.10, y1 + 0.10, [(0.0, 0.0), (0.0, 0.17), (0.055, 0.17), (0.055, 0.02)])
        for x in (-13.4, -9.6):
            spot(-x, A - 2.6, 240, tuple(V((x, 3.9, 0.0))), '#ffeacb', 0.24)
        T = V.at((x0 + x1) / 2, FLOOR_Y, 0.95)
        w = 4.6
        P.block(OAK, T, -w, w, 1.46, 1.58, -0.72, 0.72, 0.02, 'x')
        for s in (-1, 1):
            for j in range(5):
                xx = s * (w - 0.35 - 0.16 * j)
                P.block(OAK.stain(0.92), T, xx - 0.045, xx + 0.045, 0.0, 1.46, -0.60, 0.60, 0.01, 'y', 'y-y+')
        P.block(OAKD, T, -w + 1.0, w - 1.0, 0.22, 0.30, -0.45, 0.45, 0.012, 'x', 'x-x+')
        lamp_(T.at(-3.7, 1.58, 0.0))
        books_(T.at(-1.9, 1.58, 0.08, yaw=1.5), ((0, 0.92), (1, 0.88), (4, 0.80)))
        vase(T.at(0.2, 1.58, 0.0), 'moon', M('plain', '#2c5876', 0.16), 1.15)
        frame_(T.at(1.5, 1.58, 0.1, yaw=-0.12), 2, 0.96, 0.78)
        pot_orchid(T.at(3.4, 1.58, 0.0))
        for x, k in ((-1.7, 0.9), (0.1, 1.0), (1.8, 0.84)):                # baskets under it
            P.lathe(M('cloth', '#b99a66', 1.0, 1.0), T, [(0.0, 0.30), (0.42, 0.30), (0.50, 0.40), (0.54, 0.70), (0.48, 0.98), (0.45, 0.98), (0.49, 0.70), (0.0, 0.50)], x, 0, 0, 20, k)

    def lamp_(T):
        """A lamp of white porcelain under a wide linen shade."""
        P.lathe(CHINA, T, [(0.0, 0.0), (0.20, 0.0), (0.22, 0.03), (0.30, 0.22), (0.31, 0.42), (0.22, 0.62), (0.08, 0.74), (0.06, 0.84)], seg=22, hard=60)
        rod(T, [(0, 0.82, 0), (0, 1.10, 0)], 0.022, BRASS, 6)
        n = 4
        for i in range(n):
            f = lambda q: 0.56 - 0.12 * q
            P.lathe(glow('#ffeed2', 0.95 + 0.35 * math.sin(math.pi * (i + 0.5) / n)), T, [(f(i / n), 1.02 + 0.62 * i / n), (f((i + 1) / n), 1.02 + 0.62 * (i + 1) / n)], seg=24)
        R.lamp(T, (0, 1.35, 0), '#ffdcae', 60, 0.2)
        R.halo(T, (0, 1.35, 0.5), 1.5, '#ffd9a4')

    def corners():
        T = F.at(-15.7, FLOOR_Y, -15.3)                                   # stones on a plinth, before the drawn curtain
        P.block(M('plain', '#e9e4d9', 0.6), T, -0.72, 0.72, 0.0, 1.15, -0.72, 0.72, 0.015, 'y', 'y-')
        pebbles(T.at(0, 1.15, 0), (0.62, 0.48, 0.50, 0.26))
        telescope(F.at(15.4, FLOOR_Y, -15.0, yaw=math.radians(-28)))
        T = F.at(15.9, FLOOR_Y, 15.7)                                     # a tall jar of olive branches where the glass ends
        P.lathe(M('plain', '#cfc4b0', 0.8), T, [(0.0, 0.0), (0.40, 0.0), (0.44, 0.04), (0.72, 0.60), (0.80, 1.20), (0.66, 1.85), (0.34, 2.30), (0.28, 2.55), (0.36, 2.70), (0.30, 2.68), (0.24, 2.40)], seg=26, hard=60)
        for i in range(26):
            a, l = 2.4 * i, rnd.uniform(0.7, 1.0)
            lean = 0.30 + 0.55 * rnd.random()
            tip = Vector((math.cos(a) * lean * 2.2, 2.6 + 2.6 * l, math.sin(a) * lean * 2.2))
            if i % 3 == 0:
                horn(P, M('plain', '#7a6a55', 0.9), T, [(0, 2.4, 0), (tip.x * 0.35, 3.7, tip.z * 0.35), tuple(tip)], [0.028, 0.020, 0.010], 4, 5)
            q = Vector((0, 2.6, 0)).lerp(tip, rnd.uniform(0.42, 0.95))
            w = rnd.uniform(0.62, 0.85)
            pic(P, T.at(*q, yaw=rnd.uniform(-1.2, 1.2), pitch=rnd.uniform(-0.3, 0.4), roll=-math.atan2(tip.x, 3.0) + rnd.uniform(-0.6, 0.6)), 'olive2' if i % 4 == 0 else 'olive', -w, w, -0.6 * w, 1.4 * w, 0.0, 0.7, True, LEAFY[i % 4], slot='paint', nrm=(0, 0.5, 1))

    # ---------------------------------------------------------------- the light

    def dance():
        """What the sun throws up off the water: a net of light that never lies still, over the ceiling and the first of the marble."""
        def net(V, pts, k, nrm):
            n = len(P.fin)
            P.poly(M('dance', '#fff3d8', 0.5, emit=1.0), V, pts, nrm)
            for i in range(n, len(P.fin)):
                j = min(range(len(pts)), key=lambda q: (Vector(P.pos[i]) - Vector(V(pts[q]))).length)
                P.fin[i] = (P.fin[i][0], P.fin[i][1], k[j])
        zs = ((-23.6, 0.10), (-21.0, 0.34), (-18.35, 0.50))
        zi = ((-17.65, 0.62), (-15.0, 0.60), (-12.0, 0.36), (-9.0, 0.12), (-7.3, 0.0))
        xs = ((-16.0, 0.0), (-12.0, 0.55), (-7.0, 1.0), (0.0, 1.0), (7.0, 1.0), (12.0, 0.55), (16.0, 0.0))
        T = lay(CEIL - 0.012)
        for q in (zs, zi):
            for (z0, a), (z1, b) in zip(q, q[1:]):
                for (x0, c), (x1, d) in zip(xs, xs[1:]):
                    net(T, [(x0, z0, 0), (x1, z0, 0), (x1, z1, 0), (x0, z1, 0)], (a * c, a * d, b * d, b * c), (0, 0, 1))
        V = left
        for (x0, a), (x1, b) in zip(((14.38, 0.42), (11.0, 0.34), (7.4, 0.0)), ((11.0, 0.34), (7.4, 0.0))):
            for (y0, c), (y1, d) in zip(((-1.4, 0.35), (1.6, 0.9), (5.2, 1.0), (9.1, 0.5)), ((1.6, 0.9), (5.2, 1.0), (9.1, 0.5))):
                net(V, [(x1, y0, 0.172), (x0, y0, 0.172), (x0, y1, 0.172), (x1, y1, 0.172)], (b * c, a * c, a * d, b * d), (0, 0, 1))

    def day():
        a, e = (math.radians(v) for v in art_.SUN)
        to = (-math.sin(a) * math.cos(e), -math.sin(e), math.cos(a) * math.cos(e))
        R.sun(to, '#fff0d6', 9.0, 0.5)
        R.area(F, (0, 34, -70), (0, 2, -20), '#cfe2f6', 15000, 120, 60)       # the sky before you, and the sea's light from below
        R.area(F, (75, 34, 0), (20, 2, 0), '#c6dcf4', 13000, 110, 60)
        R.area(F, (0, -26, -60), (0, 4, -20), '#9cc8d6', 2600, 110, 40)
        R.area(F, (0, FLOOR_Y + 0.05, -18.6), (0, CEIL, -16.4), '#fff4dc', 120, 20, 7.0)   # and the pool's, on the ceiling
        for x, z in ((-12.6, 12.0), (-12.6, 5.5), (12.6, 12.0), (12.6, 5.5)):
            R.area(F, (x, CEIL - 0.1, z), (x, 0, z), '#ffeacb', 30, 2.0, 2.0)

    # ---------------------------------------------------------------- the sea and the sky

    def beyond():
        up, down = [], []
        for strips, out in ((art_.UP, up), (art_.DOWN, down)):
            tot = sum(n for *_, n in strips)
            at = 0
            for hi, lo, n in strips:
                k = 3 if abs(hi - lo) > 5 else 2
                for i in range(k):
                    f = lambda t: (hi + (lo - hi) * t, 1 - (at + n * t) / tot)
                    out.append((f(i / k), f((i + 1) / k)))
                at += n
        pt = lambda az, el: (FAR * math.sin(math.radians(az)), EYE + FAR * math.tan(math.radians(el)), -FAR * math.cos(math.radians(az)))
        for name, a0, a1, turn in (('front', -45, 45, False), ('right', 45, 135, False), ('front', -75, -45, True), ('right', 135, 150, True)):
            u0, v0, u1, v1 = PLACES[name]
            s0, t0, s1, t1 = PLACES[name + '_sea']
            n = round((a1 - a0) / 7.5)
            for i in range(n):
                p, q = a0 + (a1 - a0) * i / n, a0 + (a1 - a0) * (i + 1) / n
                real = lambda az: (2 * (-45 if name == 'front' else 135) - az) if turn else az
                lo = -45 if name == 'front' else 45
                w = lambda az: min(1.0, max(0.0, (real(az) - lo) / 90))
                for rows, sg, (a_, b_, c_, d_) in ((up, 1, (u0, v0, u1, v1)), (down, -1, (s0, t0, s1, t1))):
                    for (e0, f0), (e1, f1) in rows:
                        P.poly(M('view', rough=0.9, emit=1.0), F, [pt(p, sg * e1), pt(q, sg * e1), pt(q, sg * e0), pt(p, sg * e0)], (-math.sin(math.radians(p)), 0, math.cos(math.radians(p))),
                               [(a_ + (c_ - a_) * w(p), b_ + (d_ - b_) * f1), (a_ + (c_ - a_) * w(q), b_ + (d_ - b_) * f1), (a_ + (c_ - a_) * w(q), b_ + (d_ - b_) * f0), (a_ + (c_ - a_) * w(p), b_ + (d_ - b_) * f0)])

    def yacht(T, k=1.0):
        """A sloop under full sail, a long way off."""
        T = T.at(0, 0, 0, scale=k)
        P.poly(glow('#f4f1ea', 0.95), T, [(-1.05, 0.22, 0), (-0.95, 0.0, 0), (0.85, 0.0, 0), (1.25, 0.26, 0)], (0, 0, 1))
        P.poly(glow('#2b4f6c', 0.9), T, [(-1.0, 0.10, 0.01), (-0.97, 0.05, 0.01), (0.93, 0.05, 0.01), (1.0, 0.10, 0.01)], (0, 0, 1))
        P.poly(glow('#ffffff', 0.98), T, [(-0.92, 0.42, 0), (0.12, 0.42, 0), (0.14, 3.1, 0), (-0.10, 2.2, 0), (-0.50, 1.2, 0)], (0, 0, 1))
        P.poly(glow('#dfe8ee', 0.95), T, [(0.20, 0.40, 0), (1.18, 0.34, 0), (0.62, 1.4, 0), (0.18, 2.75, 0)], (0, 0, 1))
        P.poly(glow('#d6e6ec', 0.75), T, [(-3.4, -0.06, 0.02), (-1.0, -0.05, 0.02), (1.2, -0.02, 0.02), (1.0, 0.03, 0.02), (-1.0, 0.04, 0.02)], (0, 0, 1))

    def boats():
        """Two sails that cross the bay, and the light on the water under the sun."""
        h = lambda d, dep: EYE - d * math.tan(math.radians(dep))
        with R.moving(kind='pass', along=(170, 0, 0), go=520, beat=560, wait=560 - 0.36 * 520):
            yacht(F.at(-85, h(118, 2.6), -118), 1.0)
        with R.moving(kind='pass', along=(-160, 0, 0), go=760, beat=800, wait=800 - 0.42 * 760):
            yacht(F.at(80, h(122, 1.25), -122, yaw=0.0), 0.5)

    def sparks():
        """The sun on the sea: every wave that leans just so lights up for a moment."""
        az, r = art_.SUN[0], FAR - 2.0
        pt = lambda a, dep: (r * math.sin(math.radians(a)), EYE - r * math.tan(math.radians(dep)), -r * math.cos(math.radians(a)))
        cols = ((-17, 0.0), (-9, 0.55), (-3, 1.0), (3, 1.0), (9, 0.55), (17, 0.0))
        rows = ((0.25, 0.0), (1.4, 0.5), (4.5, 1.0), (9.0, 1.0), (15.0, 0.4), (19.0, 0.0))
        for (d0, a), (d1, b) in zip(rows, rows[1:]):
            for (x0, c), (x1, d) in zip(cols, cols[1:]):
                n = len(P.fin)
                P.poly(M('dance', '#fff6e2', 0.5, 1.0, emit=1.0), F, [pt(az + x0, d1), pt(az + x1, d1), pt(az + x1, d0), pt(az + x0, d0)], (-math.sin(math.radians(az)), 0, math.cos(math.radians(az))))
                for i in range(n, len(P.fin)):
                    p = P.pos[i]
                    a_ = math.degrees(math.atan2(p[0], -p[2])) - az
                    d_ = math.degrees(math.atan2(EYE - p[1], r))
                    k0 = c if abs(a_ - x0) < abs(a_ - x1) else d
                    k1 = a if abs(d_ - d0) < abs(d_ - d1) else b
                    P.fin[i] = (P.fin[i][0], P.fin[i][1], k0 * k1)

    ceiling()
    opening()
    pool()
    terrace()
    glass_wall()
    sofa()
    tables()
    armchair(F.at(11.6, FLOOR_Y, -5.6, yaw=math.radians(42)))
    marble()
    plain_wall()
    lift_()
    bar()
    gallery()
    corners()
    for s in (-1, 1):
        armchair(F.at(-13.4, FLOOR_Y, s * 3.3, yaw=math.pi / 2 + s * 0.35), MIST)
    T = F.at(-13.9, FLOOR_Y, 0.0)
    P.lathe(BRONZE, T, [(0.0, 0.0), (0.42, 0.0), (0.44, 0.03), (0.06, 0.08), (0.05, 0.96), (0.30, 1.02)], seg=20)
    P.lathe(WAVE, T, [(0.0, 1.10), (0.60, 1.10), (0.63, 1.07), (0.63, 1.03), (0.0, 1.02)][::-1], seg=28)
    vase(T.at(0.15, 1.10, 0.1), 'bottle', M('plain', '#9fb6bd', 0.2), 0.62)
    glass_(T.at(-0.28, 1.10, -0.1), 2)
    day()
    dance()
    boats()
    with R.moving(kind='far'):
        beyond()
        sparks()
    lo = PLACES['front']
    share = art_.UP[-1][2] / sum(n for *_, n in art_.UP)
    top = EYE + FAR * math.tan(math.radians(art_.UP[-1][0]))
    return dict(room=R, sheets=dict(art='penthouse-art', view='penthouse-view'), floor=('#a69a8b', '#7f8f96', 7.5), pendant=('#ffe8c8', 330), exposure=0.80,
                shell=(19.0, FLOOR_Y, CEIL + 0.6), sky=(FAR, round(math.radians(75), 4), EYE - FAR * math.tan(math.radians(30)), EYE + FAR * math.tan(math.radians(44))),
                mirror=(FAR, round(math.radians(45), 4), EYE, round(top, 3), *(round(v, 5) for v in (lo[0], lo[1], lo[2], lo[1] + (lo[3] - lo[1]) * share))), reach=140, plan=None)
