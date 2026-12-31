"""A pavilion in the desert outside Dubai as the sun goes down (see lit_rooms.py). Eight great keel arches stand on pairs of
marble columns under a dome pierced with stars. You face the one that is open: a terrace, a long still pool, the dunes, a
caravan along the last ridge, the city far off in the haze. Carved screens fill the arches on either side of it, their
shutters open. On your left is a deep alcove of cushions, on your right a wall of tiles with a fountain; behind you cedar
doors, between a falcon on her perch and an oud under a great brass tray. There is no writing anywhere.
"""
import math
from functools import partial

from mathutils import Vector

import dubai_art
import lit_gulf
from arches import bezier, even, offset
from lit_gulf import finjan, pierced
from lit_kit import FLOOR_Y, M, X
from lit_parts import bolster, petals, pictures, pillow, reveal, rgb, ring, slab, tassel
from lit_rooms import A, BRASS, HW, Room, cyma, round_, wall

HA, SPRING, RISE = 5.2, 4.6, 4.3         # the great arches: half their width, where they spring, how far they rise
FIELD, TOP = 6.55, 9.92                  # the frame round each arch: half its width, and its top
FRIEZE, CROWN = (10.08, 10.74), 11.7
DEEP = 1.1                               # how thick the walls are
GROUND = -1.86                           # the terrace
POOL = (4.0, -21.7, -43.0)               # half its width, its near end, its far end
SKY = dubai_art.SKY
AZ, EL = dubai_art.SUN
ART = dubai_art.layout()[2]
HOME = Vector((0.0, 3.7, 16.0))          # where the picture of the evening is seen from

PLASTER = M('plaster', '#ecd0aa', 1.05)
CLAY = M('plaster', '#c48152', 1.0)
MARBLE = M('pale', '#fbf1e2', 1.0)
STONE = M('pale', '#e9d3b0', 1.3)
CEDAR = M('timber', '#9a5a38', 0.8)
DARK = M('timber', '#5e3522', 0.85)
GILT = M('plain', '#c4933c', 0.42)
SAFFRON = M('plain', '#d98a24', 0.62)
PLUM = M('plain', '#6a2442', 0.62)
TEAL = M('plain', '#14666d', 0.55)
WATER = M('water', '#2c2230', 0.02)
LAMP, SUNSET = '#ffc06a', '#ffb27a'


def carved(tint, size, rough=1.0):
    """Carving with a star every `size` units (it is scanned with one every 2.4)."""
    return M('gypsum', tint, rough, fine=2.4 / size)


def keel(cx, y0, w, spring, rise, n=7):
    """A keel arch from its left foot: it goes up straight, leans over in a round shoulder, then turns up again to its point like
    the keel of a ship."""
    h = w / 2
    a = bezier((-h, 0), (-h, rise * .42), (-h * .80, rise * .66), (-h * .46, rise * .80), n)
    b = bezier((-h * .46, rise * .80), (-h * .22, rise * .90), (-h * .07, rise * .93), (0, rise), max(3, n - 3))
    over = a + b[1:]
    over += [(-x, y) for x, y in over[:-1]][::-1]
    feet = y0 < spring - 1e-6
    return ([(cx - h, y0)] if feet else []) + [(cx + x, spring + y) for x, y in over] + ([(cx + h, y0)] if feet else [])


def mix(a, b, t):
    """A colour `t` of the way from one to another."""
    return tuple(p + (q - p) * t for p, q in zip(rgb(a), rgb(b)))


def rect(x0, x1, y0, y1):
    return [(x0, y0), (x0, y1), (x1, y1), (x1, y0)]


def dubai(seed=41):
    R = Room(seed)
    S, P, rnd = R.S, R.P, R.rnd
    F = X()
    pic = pictures(ART)
    burner, falcon, lantern = partial(lit_gulf.burner, R), partial(lit_gulf.falcon, R), partial(pierced, R)
    dallah, sprinkler = partial(lit_gulf.dallah, P), partial(lit_gulf.sprinkler, P)

    # ---------------------------------------------------------------- what everything is made with

    def laid(B, V, name, x0, x1, y0, y1, z=0.0, size=1.0, m=None, keep=None, back=False, nrm=(0, 0, 1)):
        """A picture that repeats every `size` units: whole repeats across, cut off at the top."""
        u0, v0, u1, v1 = ART[name]
        w, h = dubai_art.SIZES[name]
        n = max(1, round((x1 - x0) / size))
        s = (x1 - x0) / n
        t = s * h / w
        m = m or M('art', rough=0.4)
        c = B.chart(m.dens)
        for j in range(math.ceil((y1 - y0) / t - 1e-6)):
            a = y0 + j * t
            b = min(y1, a + t)
            v = v0 + (v1 - v0) * (b - a) / t
            for i in range(n):
                p = x0 + i * s
                if keep and not keep(p + s / 2, (a + b) / 2):
                    continue
                pts = [(p, a), (p + s, a), (p + s, b), (p, b)]
                uv = [(u0, v0), (u1, v0), (u1, v), (u0, v)]
                B.poly(m, V, [(*q, z) for q in pts], nrm, uv, c, [(q[0] - x0, q[1] - y0) for q in pts])
                if back:
                    B.poly(m, V, [(*q, z - 0.02) for q in pts], tuple(-q for q in nrm), uv, None if B is P else c, [(q[0] - x0, q[1] - y0) for q in pts])

    def disc(B, V, name, x, y, r, z=0.0, rough=0.9, n=32):
        """A round picture on a round piece."""
        u0, v0, u1, v1 = ART[name]
        turn = [2 * math.pi * i / n for i in range(n)]
        B.poly(M('art', rough=rough), V, [(x + r * math.cos(a), y + r * math.sin(a), z) for a in turn], (0, 0, 1), [((u0 + u1) / 2 + (u1 - u0) * 0.488 * math.cos(a), (v0 + v1) / 2 + (v1 - v0) * 0.488 * math.sin(a)) for a in turn])

    DEEPGOLD = M('plain', '#7c5522', 0.6)                             # in the shade between gilded leaves
    LACE = M('paint', '#ffffff', 0.55)
    SHADOWY = M('paint', '#8a7a70', 0.6)

    def lace(V, name, x0, x1, y0, y1, z, size, keep=None, twice=True, back=False):
        """A carved screen: two layers of it, so that it has a depth to look through."""
        if twice:
            laid(P, V, name, x0, x1, y0, y1, z - 0.09, size, SHADOWY, keep)
        laid(P, V, name, x0, x1, y0, y1, z, size, LACE, keep, back)

    def roll(V, line, d, w, h, m=PLASTER, z=0.0, B=None):
        """A rounded moulding along a line, `d` out from it, `w` wide and `h` proud."""
        B = B or S
        rows = [(d + w * t, h * math.sin(math.pi * t) ** 0.7 if 0 < t < 1 else 0.0) for t in (0.0, 0.22, 0.5, 0.78, 1.0)]
        L = [offset(line, r[0]) for r in rows]
        c = B.chart(m.dens)
        jx, jy = B.jit()
        run = 0.0
        for i in range(len(line) - 1):
            a, b = L[2][i], L[2][i + 1]
            ln = math.dist(a, b)
            if ln < 1e-6:
                continue
            out = Vector((-(b[1] - a[1]) / ln, (b[0] - a[0]) / ln, 0))
            for k in range(4):
                lean = lambda t: out * (2 * t - 1) * 1.2 + Vector((0, 0, 1))
                t0, t1 = (0.0, 0.22, 0.5, 0.78, 1.0)[k:k + 2]
                pts = [(*L[k][i], z + rows[k][1]), (*L[k + 1][i], z + rows[k + 1][1]), (*L[k + 1][i + 1], z + rows[k + 1][1]), (*L[k][i + 1], z + rows[k][1])]
                cuv = [(run, w * t0), (run, w * t1), (run + ln, w * t1), (run + ln, w * t0)]
                B.poly(m, V, pts, [tuple(lean(t)) for t in (t0, t1, t1, t0)], [(u + jx, v + jy) for u, v in cuv], c, cuv)
            run += ln

    def band(V, d0, d1, z, reps=7, cx=0.0, w=2 * HA, spring=SPRING, rise=RISE):
        """Glazed tiles all the way round an arch."""
        half = keel(cx, spring, w, spring, rise, 24)
        half = half[:len(half) // 2 + 1]
        m = M('art', rough=0.3)
        u0, v0, u1, v1 = ART['band']
        c = S.chart()
        n = reps * 2
        left = even(offset(half, (d0 + d1) / 2), n)
        line = left + [(2 * cx - x, y) for x, y in left[:-1]][::-1]
        k = (d1 - d0) / 2
        lo, hi = offset(line, -k), offset(line, k)
        for i in range(len(line) - 1):
            a, b = u0 + (u1 - u0) * (i % 4) / 4, u0 + (u1 - u0) * (i % 4 + 1) / 4
            pts = [lo[i], lo[i + 1], hi[i + 1], hi[i]]
            S.poly(m, V, [(*q, z) for q in pts], (0, 0, 1), [(a, v0), (b, v0), (b, v1), (a, v1)], c, pts)

    # ---------------------------------------------------------------- every wall

    def twin(V, s):
        """A pair of slender marble columns with gilded capitals of palm leaves, on one base, under one impost."""
        a, b = sorted((s * 5.26, s * 6.78))
        S.block(MARBLE, V, a - 0.05, b + 0.05, FLOOR_Y, FLOOR_Y + 0.2, -0.02, 0.83, 0.03, 'x', 'y-z-')
        S.block(MARBLE, V, a, b, FLOOR_Y + 0.2, FLOOR_Y + 0.42, -0.02, 0.77, 0.04, 'x', 'y-z-')
        for x in (s * 5.67, s * 6.37):
            y, z = FLOOR_Y + 0.42, 0.39
            P.lathe(BRASS, V, [(0.235, 0.0), (0.255, 0.03), (0.255, 0.06), (0.215, 0.09)], x, y, z, 12, hard=60)
            P.lathe(MARBLE, V, [(0.21, 0.09), (0.235, 0.14), (0.225, 0.20), (0.18, 0.25), (0.165, 0.30)], x, y, z, 12, hard=70)
            P.lathe(MARBLE, V, [(0.165, 0.30), (0.172, 1.4), (0.166, 2.7), (0.15, 4.22)], x, y, z, 12, hard=70, tall=True)
            P.lathe(BRASS, V, [(0.15, 4.20), (0.185, 4.225), (0.185, 4.265), (0.15, 4.29)], x, y, z, 12, hard=60)
            P.lathe(DEEPGOLD, V, [(0.145, 4.28), (0.15, 4.55), (0.20, 4.84), (0.235, 4.90)], x, y, z, 10, hard=70)
            P.lathe(BRASS, V, [(0.235, 4.88), (0.30, 4.90), (0.32, 4.935), (0.30, 4.97), (0.26, 4.985)], x, y, z, 14, hard=60)
            petals(P, GILT, V, x, y + 4.30, z, 0.155, 0.36, 8, 0.30, 1.05, 0.5, 0.11, 4)
            petals(P, GILT, V, x, y + 4.42, z, 0.165, 0.50, 8, 0.22, 1.05, 0.0, 0.13, 5)
        y = FLOOR_Y + 0.42 + 4.98
        S.run(MARBLE, V, [(0.0, y), (0.60, y), (0.66, y + 0.03)] + [(0.66 + d, h) for d, h in cyma(0, y + 0.05, 0.12, 0.12, 5)] + [(0.80, y + 0.18), (0.80, y + 0.32), (0.76, y + 0.36), (0.0, y + 0.36)],
              [(a, 0.0), (b, 0.0)], (None, None))
        for x, n in ((a, -1), (b, 1)):
            S.quad(MARBLE, V, (x, y, 0.0), (x, y, 0.72), (x, y + 0.36, 0.78), (x, y + 0.36, 0.0), 'x', (n, 0, 0))

    base = SPRING - 0.36                                             # the underside of the imposts, the top of the capitals

    def great(k, foot=FLOOR_Y, back=None, deep=DEEP, inside=PLASTER):
        """One of the eight walls: a keel arch between its columns, framed, its corners filled with carved vines; a band of tiles
        over it all round the room, and a row of little hollows that carries the dome."""
        V = wall(k)
        out = keel(0, foot, 2 * HA, SPRING, RISE)
        over = keel(0, SPRING, 2 * HA, SPRING, RISE)
        e = 0.07
        j = HA + e
        cut = [(-j, foot), (-j, SPRING), (-FIELD, SPRING), (-FIELD, TOP), (FIELD, TOP), (FIELD, SPRING), (j, SPRING), (j, foot)]
        if foot > FLOOR_Y + 0.01:
            S.face(PLASTER, V, [(-HW, FLOOR_Y), (HW, FLOOR_Y), (HW, FRIEZE[0]), (-HW, FRIEZE[0])], 0.0, [cut])
        else:
            S.face(PLASTER, V, [(-HW, FLOOR_Y), *cut, (HW, FLOOR_Y), (HW, FRIEZE[0]), (-HW, FRIEZE[0])], 0.0)
        # the field over the arch, sunk a little, and its vines
        c = S.face(CLAY, V, [(-FIELD, SPRING), *offset(over, e), (FIELD, SPRING), (FIELD, TOP), (-FIELD, TOP)], -0.06)
        w = 5.15
        R.paint(V, c, ART['spandrel'], -FIELD + 0.12, -FIELD + 0.12 + w, TOP - 0.10 - w, TOP - 0.10, -0.06, m=M('paint', rough=0.9))
        R.paint(V, c, ART['spandrel'], FIELD - 0.12 - w, FIELD - 0.12, TOP - 0.10 - w, TOP - 0.10, -0.06, True, m=M('paint', rough=0.9))
        S.frame(PLASTER, V, -FIELD - 0.16, FIELD + 0.16, SPRING - 0.2, TOP + 0.16, [(0.0, 0.0), (0.03, 0.06), (0.10, 0.075), (0.16, 0.05), (0.17, -0.01), (0.17, -0.06)], sides='ltr')
        P.frame(GILT, V, -FIELD + 0.03, FIELD - 0.03, SPRING - 0.1, TOP - 0.03, [(0.0, -0.055), (0.02, -0.03), (0.05, -0.03), (0.07, -0.055)], sides='ltr')
        reveal(S, inside, V, out, 0.0, -deep, e, closed=foot > FLOOR_Y + 0.01)
        roll(V, over, 0.05, 0.10, 0.09, GILT, -0.02)
        band(V, 0.15, 0.62, 0.03)
        roll(V, over, 0.60, 0.13, 0.10, PLASTER, -0.03)
        # the piers: tiles below, a strip of carving behind the columns
        for s in (-1, 1):
            twin(V, s)
            a, b = sorted((s * 6.84, s * HW))
            laid(S, V, 'zellige', a, b, FLOOR_Y + 0.44, 0.1, 0.012, 0.62)
            S.poly(carved('#f3dcb8', 0.52), V, [(a + 0.05, 0.42, 0.012), (b - 0.05, 0.42, 0.012), (b - 0.05, SPRING - 0.2, 0.012), (a + 0.05, SPRING - 0.2, 0.012)], (0, 0, 1), [(0, 0), (0.52, 0), (0.52, SPRING - 0.62), (0, SPRING - 0.62)])
            path, ends = ([(-HW, 0.0), (-6.82, 0.0)], ('oct', None)) if s < 0 else ([(6.82, 0.0), (HW, 0.0)], (None, 'oct'))
            S.run(MARBLE, V, [(0.10, FLOOR_Y), (0.10, FLOOR_Y + 0.34), (0.06, FLOOR_Y + 0.42), (0.0, FLOOR_Y + 0.44)], path, ends)
            S.run(MARBLE, V, [(0.0, 0.08), (0.05, 0.10)] + round_(0.05, 0.17, 0.05, -90, 90, 4) + [(0.0, 0.26)], path, ends)
        full, oct_ = [(-HW, 0.0), (HW, 0.0)], ('oct', 'oct')
        S.run(PLASTER, V, [(0.0, FRIEZE[0] - 0.02)] + round_(0.0, FRIEZE[0] + 0.04, 0.06, -80, 80, 4) + [(0.0, FRIEZE[0] + 0.10)], full, oct_)
        laid(S, V, 'band', -HW, HW, FRIEZE[0] + 0.06, FRIEZE[1], 0.0, 2.48, M('art', rough=0.3))
        S.run(GILT, V, [(0.0, FRIEZE[1] - 0.02)] + round_(0.0, FRIEZE[1] + 0.05, 0.07, -80, 80, 5) + [(0.0, FRIEZE[1] + 0.12)], full, oct_)
        hollows(V, 16, FRIEZE[1] + 0.12, CROWN, 0.72)
        S.run(PLASTER, V, [(0.62, CROWN), (0.76, CROWN + 0.01), (0.78, CROWN + 0.06), (0.78, CROWN + 0.18), (0.70, CROWN + 0.24), (0.0, CROWN + 0.24)], full, oct_)
        if back:
            S.face(back, V, out, -deep)
        return V

    def hollows(V, n, y0, y1, proud):
        """A row of small pointed hollows, the ribs between them leaning out over the wall to carry the dome."""
        m = M('plaster', '#f0d8b4', 1.0, dens=0.8)
        for i in range(n):
            f = lambda q, h: (HW - proud * h * 0.4142) * (2 * q / n - 1)      # the row grows shorter as it leans out of the corners

            def at(u, v):
                q = abs(2 * u - 1)
                rib = proud * (0.10 + 0.90 * v ** 1.15)
                head = v ** 1.15 - 0.46 * (1 - q ** 1.5)             # over this the hollow closes in a pointed arch
                z = rib * q ** 2.2 + (1 - q ** 2.2) * proud * max(0.0, min(1.0, (head - 0.40) / 0.14))
                return (f(i, v) + (f(i + 1, v) - f(i, v)) * u, y0 + (y1 - y0) * v, 0.012 + z)
            S.grid(m, V, at, 8, 6, 2 * HW / n * 1.5, y1 - y0 + 0.3, (0, -0.4, 1))

    # ---------------------------------------------------------------- seats, tables, lamps

    def cloth(B, V, name, x0, x1, y0, y1, z, size=0.8, rough=0.55):
        laid(B, V, name, x0, x1, y0, y1, z, size, M('art', rough=rough))

    def seat(V, x0, x1, z0, deep, y=FLOOR_Y, h=0.46, start=0, n=None, front=True, tall=1.0, lean=True):
        """A long low seat: a cedar base cut through with stars, a mattress of saffron silk, cushions to lean on."""
        if h:
            c = S.face(M('timber', '#2e1a12', 0.9), V, [(x0 + 0.06, y), (x1 - 0.06, y), (x1 - 0.06, y + h - 0.02), (x0 + 0.06, y + h - 0.02)], z0 + deep - 0.13)
            if front:
                k = max(1, round((x1 - x0 - 0.12) / (h * 0.9)))
                w = (x1 - x0 - 0.12) / k
                for i in range(k):
                    R.paint(V, c, ART['bead'], x0 + 0.06 + i * w, x0 + 0.06 + (i + 1) * w, y + 0.03, y + h - 0.02, z0 + deep - 0.13, m=M('paint', '#ffffff', 0.5))
            S.block(CEDAR, V, x0, x1, y + h - 0.07, y + h, z0, z0 + deep, 0.02, 'x', 'z-')
            S.block(CEDAR, V, x0, x1, y, y + 0.09, z0 + deep - 0.16, z0 + deep - 0.03, 0.02, 'x', 'z-y-')
            for x in (x0, x1 - 0.09):
                S.block(CEDAR, V, x, x + 0.09, y, y + h - 0.07, z0, z0 + deep - 0.02, 0.02, 'y', 'z-y-y+')
        t = y + h
        slab(S, SAFFRON, V, x0 + 0.03, x1 - 0.03, t, t + 0.40, z0 + 0.02, z0 + deep - 0.03, 0.10, 4, 'y-z-')
        T = V.at(0, t + 0.403, z0 + deep / 2, pitch=-math.pi / 2)
        cloth(S, T, 'brocade', x0 + 0.14, x1 - 0.14, -deep / 2 + 0.14, deep / 2 - 0.06, 0.0)
        cloth(S, V, 'brocade', x0 + 0.14, x1 - 0.14, t + 0.10, t + 0.30, z0 + deep - 0.027)
        if not lean:
            return
        n = n or max(1, round((x1 - x0) / 1.25))
        step = (x1 - x0) / n
        for i in range(n):
            q = rnd.uniform(-0.05, 0.05)
            k = (i * 3 + start) % 4
            pillow(R, V.at(x0 + (i + 0.5) * step, t + 0.38 + tall / 2, z0 + 0.36, pitch=-0.24 + q * 0.5, roll=q), min(1.2, step * 1.03), tall, M('art', rough=0.75), ART[f'cush{k}'], 0.21, 6)

    def octagon(T, r=0.66, h=0.92):
        """A small eight-sided table inlaid with mother of pearl, its sides cut into arches."""
        y = FLOOR_Y
        u0, v0, u1, v1 = ART['inlay']
        turn = [math.pi / 8 + math.pi * i / 4 for i in range(8)]
        P.poly(M('art', rough=0.22), T, [(r * math.cos(a), y + h, r * math.sin(a)) for a in turn], (0, 1, 0), [((u0 + u1) / 2 + (u1 - u0) * 0.5 * math.cos(a), (v0 + v1) / 2 + (v1 - v0) * 0.5 * math.sin(a)) for a in turn])
        P.lathe(DARK, T, [(r - 0.09, h - 0.12), (r - 0.02, h - 0.10), (r + 0.015, h - 0.05), (r + 0.015, h - 0.02), (r, h)], 0, y, 0, 8, hard=50, arc=(math.pi / 8, math.pi / 8 + 2 * math.pi))
        q = r - 0.10
        ap, half = q * math.cos(math.pi / 8), q * math.sin(math.pi / 8)
        for i in range(8):
            E = T.at(0, 0, 0, yaw=i * math.pi / 4).at(0, 0, ap)
            out = keel(0, y, half * 1.36, y + h * 0.42, h * 0.26, 4)
            P.face(CEDAR, E, [(-half, y), *out, (half, y), (half, y + h - 0.11), (-half, y + h - 0.11)], 0.0)
            roll(E, out, 0.0, 0.03, 0.022, GILT, 0.0, P)
        P.lathe(M('plain', '#1c100b', 1.0), T, [(q * 0.72, 0.0), (q * 0.72, h - 0.1)], 0, y, 0, 8)
        return T.at(0, y + h, 0)

    def coffee(U, k=1.0):
        """A pot, two cups and a dish of dates."""
        dallah(U.at(-0.20, 0, -0.14, yaw=-0.6), 0.62 * k)
        for x, z in ((0.16, -0.24), (0.33, -0.10)):
            finjan(P, U, x, 0, z, M('plain', '#f6efe0', 0.25))
        dates(U.at(0.16, 0, 0.22))

    def dates(U, n=15, k=1.0):
        P.lathe(BRASS, U, [(0.0, 0.0), (0.12, 0.0), (0.13, 0.02), (0.20, 0.05), (0.25, 0.09), (0.235, 0.09), (0.17, 0.06), (0.0, 0.05)], 0, 0, 0, 16, k)
        for i in range(n):
            a, q = 2.39996 * i, 0.17 * k * math.sqrt(i / n)
            P.ball(M('plain', ('#4a2414', '#5e2f18', '#7a4220')[i % 3], 0.32), U.at(q * math.cos(a), 0.10 * k + 0.05 * (1 - q / 0.17), q * math.sin(a), yaw=a * 1.7, pitch=1.4), 0, 0, 0, 0.032, 6, 4, 1.7)

    def standing(T, k, power=30):
        """A pierced lantern on the floor."""
        lantern(T.at(0, FLOOR_Y + 0.62 * k, 0), k, 0.98 * k, power)

    def pot(T, k=1.0, m=BRASS):
        P.lathe(m, T, [(0.0, 0.0), (0.30, 0.0), (0.33, 0.04), (0.24, 0.10), (0.34, 0.26), (0.47, 0.52), (0.50, 0.78), (0.44, 0.96), (0.49, 1.02), (0.49, 1.06), (0.42, 1.05), (0.40, 0.94), (0.0, 0.92)], 0, FLOOR_Y, 0, 18, k)

    LEAVES = [M('plain', c, 0.6) for c in ('#46602a', '#587236', '#364e24')]
    BRACTS = ['#ffffff', '#ffd2dc', '#ffc2a8', '#e6b4e6']

    def bougainvillea(T, k=1.0, n=5, pot_=True, y=FLOOR_Y):
        """Long shoots that rise and bow over under their flowers, with dark leaves in the gaps."""
        if pot_:
            pot(T, 0.9 * k, M('plain', '#b9764a', 0.85))
            y += 0.92 * k
        turn = rnd.random() * 6.3
        for i in range(n):
            a = turn + i * 2.39996
            far, up, fall = 0.55 + 0.45 * rnd.random(), 1.15 + 0.55 * rnd.random(), 0.25 + 0.6 * rnd.random()
            at = lambda t: Vector((math.cos(a) * k * (0.05 + far * t ** 1.4), y + k * (up * t ** 0.8 - fall * t ** 3), math.sin(a) * k * (0.05 + far * t ** 1.4)))
            P.tube(M('plain', '#6a4a30', 0.9), T, [at(t / 5) for t in range(6)], 0.016 * k, 4, caps=False)
            for t in (0.42, 0.70, 0.97):
                c = at(t)
                w = 0.40 * k * (1.12 - 0.34 * t) * (0.85 + 0.3 * rnd.random())
                pic(P, T.at(*c, yaw=(a % 1.9) - 0.95 + 0.5 * (rnd.random() - 0.5), roll=(rnd.random() - 0.5) * 2.4), 'bough', -w, w, -0.88 * w, 0.92 * w, 0.0, 0.8, True, BRACTS[(i * 3 + int(t * 10)) % 4], slot='paint', nrm=(0, 0.45, 1))
            for _ in range(9):
                c = at(0.15 + 0.85 * rnd.random()) + Vector((rnd.random() - 0.5, rnd.random() - 0.5, rnd.random() - 0.5)) * 0.42 * k
                L = 0.15 * k * (0.8 + 0.5 * rnd.random())
                U = T.at(*c, yaw=rnd.random() * 6.3, pitch=0.4 + rnd.random() * 0.8, roll=(rnd.random() - 0.5) * 2)
                P.poly(LEAVES[rnd.randrange(3)], U, [(0, 0, 0), (L * 0.34, L * 0.42, 0.02), (0, L, 0), (-L * 0.34, L * 0.42, 0.02)], (0, 0.3, 1))

    def pouf(T, r, h, m):
        """A leather pouffe, sewn from twelve gores and stuffed tight, with a stitched star on its crown."""
        n = 12

        def at(u, v):
            a, t = 2 * math.pi * u, math.pi * (0.10 + 0.80 * v) - math.pi / 2          # from its foot up over its shoulder
            seam = abs(math.sin(a * n / 2)) ** 0.45
            q = r * (math.cos(t) ** 0.55) * (0.955 + 0.045 * seam)
            return Vector((q * math.cos(a), h / 2 + h / 2 * math.sin(t) * (0.985 + 0.03 * seam), q * math.sin(a)))
        for i in range(n):
            P.grid(m, T, lambda u, v: at((i + u) / n, v), 4, 9, 2 * math.pi * r / n, h * 1.5, (math.cos(2 * math.pi * (i + 0.5) / n), 0.1, math.sin(2 * math.pi * (i + 0.5) / n)))
        disc(P, T.at(0, h * 0.977, 0, pitch=-math.pi / 2), 'cush0', 0, 0, r * 0.62, 0.0, 0.7, 24)
        P.lathe(BRASS, T, [(0.05, 0.0), (0.04, 0.02), (0.0, 0.03)], 0, h * 0.98, 0, 8)

    def plumes(T, k=1.0, m=None):
        """Dry grass in a tall jar."""
        P.lathe(m or TEAL, T, [(0.0, 0.0), (0.24, 0.0), (0.26, 0.03), (0.23, 0.08), (0.30, 0.40), (0.38, 0.85), (0.36, 1.18), (0.20, 1.42), (0.15, 1.62), (0.20, 1.74), (0.15, 1.72), (0.12, 1.5)], 0, FLOOR_Y, 0, 18, k)
        for a in (0.0, 1.05, 2.1):
            pic(P, T.at(0, FLOOR_Y + 1.5 * k, 0, yaw=a), 'pampas', -0.75 * k, 0.75 * k, 0.0, 3.0 * k, 0.0, 0.95, True, slot='paint', nrm=(0, 0.35, 1))

    # ---------------------------------------------------------------- ahead: the open arch

    def front():
        V = great(0)
        S.quad(STONE, V, (-j0, FLOOR_Y + 0.004, 0.02), (j0, FLOOR_Y + 0.004, 0.02), (j0, FLOOR_Y + 0.004, -DEEP), (-j0, FLOOR_Y + 0.004, -DEEP), 'x', (0, 1, 0))
        for s in (-1, 1):
            curtain(V, s)
    j0 = HA + 0.05

    def curtain(V, s):
        """Gauze drawn to the side and tied, the light in it."""
        top, tie, foot = 7.6, 1.5, FLOOR_Y + 0.02
        z = -0.62

        def fn(u, v):
            y = top + (foot - top) * v
            t = (y - tie) / (top - tie) if y > tie else (tie - y) / (tie - foot)
            wide = 0.34 + (1.75 * t ** 1.7 if y > tie else 0.62 * t ** 0.8)
            x = 5.12 - wide * (1 - u) if y > tie else 5.12 - 0.04 - wide * (1 - u)
            q = 11 * math.pi * u
            f = 0.075 * (1 - 0.45 * math.exp(-((y - tie) / 0.7) ** 2))
            return (s * x, y, z + f * math.sin(q) + 0.05 * math.sin(q * 0.5 + 3 * v))
        rows = 11
        G = [[Vector(fn(i / 22, j / rows)) for i in range(23)] for j in range(rows + 1)]
        for j in range(rows):
            for i in range(22):
                a, b, c, d = G[j][i], G[j][i + 1], G[j + 1][i + 1], G[j + 1][i]
                fold = 0.5 + 0.5 * math.cos(11 * math.pi * (i + 0.5) / 22)
                y = (a.y + c.y) / 2
                h = max(0.0, min(1.0, (y - foot) / 8.5))
                P.poly(M('glow', mix('#ffd49a', '#f7a888', h), emit=(0.56 + 0.40 * fold) * (0.72 + 0.28 * min(1.0, 2.2 * h))), V, [a, b, c, d], (0, 0, 1))
        P.tube(GILT, V, [(s * 4.72, tie, z + 0.16), (s * 4.95, tie - 0.05, z + 0.20), (s * 5.2, tie + 0.10, z + 0.05)], 0.05, 6)
        tassel(P, SAFFRON, V, s * 4.80, tie - 0.10, z + 0.22, 1.5)

    # ---------------------------------------------------------------- on either side of it: the carved screens

    SILL, RAIL = 0.30, 4.62

    def screens(k):
        V = great(k)
        z = -0.55
        # posts, rails and the wainscot
        S.block(CEDAR, V, -j0, j0, SILL, SILL + 0.22, z - 0.13, z + 0.16, 0.03, 'x', 'x-x+')
        S.block(CEDAR, V, -j0, j0, RAIL, RAIL + 0.24, z - 0.13, z + 0.13, 0.03, 'x', 'x-x+')
        for x in (-1.88, 1.88):
            S.block(CEDAR, V, x - 0.12, x + 0.12, SILL + 0.22, RAIL, z - 0.13, z + 0.13, 0.03, 'y', 'y-y+')
        for x in (-j0 + 0.08, j0 - 0.08):
            S.block(CEDAR, V, x - 0.12, x + 0.12, FLOOR_Y, RAIL + 0.1, z - 0.13, z + 0.13, 0.03, 'y', 'y-y+')
        S.face(DARK, V, [(-j0, FLOOR_Y), (j0, FLOOR_Y), (j0, SILL + 0.02), (-j0, SILL + 0.02)], z - 0.04)
        for i in range(8):                                           # panels of the wainscot, mostly behind the seat
            a = -j0 + 0.24 + (2 * j0 - 0.42) * i / 8
            P.frame(CEDAR, V, a, a + (2 * j0 - 0.42) / 8 - 0.10, FLOOR_Y + 0.95, SILL - 0.06, [(0.0, z - 0.04), (0.02, z + 0.03), (0.08, z + 0.03), (0.11, z - 0.03)])
        # the lattices: stars in the side bays, over the rail to the point of the arch
        for a, b in ((-j0 + 0.16, -1.98), (1.98, j0 - 0.16)):
            lace(V, 'star', a, b, SILL + 0.2, RAIL + 0.02, z, 1.52)
        head = keel(0, SPRING, 2 * HA + 0.2, SPRING, RISE)

        def inside(x, y, e=1.0):
            return any(abs(x) - e < abs(p[0]) and y - e < p[1] for p in head)
        lace(V, 'star', -j0, j0, RAIL + 0.22, SPRING + RISE + 0.3, z, 1.75, inside)
        # the middle bay's shutters stand open into the room
        for s in (-1, 1):
            T = V.at(s * 1.74, SILL + 0.25, z + 0.10, yaw=(1.86 if s > 0 else math.pi - 1.86))
            h, w = RAIL - SILL - 0.30, 1.70
            a, b = (-w, 0.0)
            m = CEDAR
            for y0, y1 in ((0.0, 0.14), (h * 0.36, h * 0.36 + 0.10), (h - 0.14, h)):
                P.block(m, T, a + 0.02, b - 0.02, y0, y1, -0.05, 0.05, 0.012, 'x', 'x-x+')
            for x in (a, b - 0.13):
                P.block(m, T, x, x + 0.13, 0.0, h, -0.055, 0.055, 0.012, 'y')
            laid(P, T, 'bead', a + 0.1, b - 0.1, h * 0.36 + 0.08, h - 0.12, 0.012, 0.75, LACE, None, True)
            laid(P, T, 'star', a + 0.1, b - 0.1, 0.12, h * 0.36 + 0.02, 0.012, 1.5, LACE, None, True)
        seat(V, -4.7, 4.7, 0.05, 1.62, start=k, n=8)
        for x, f in (((-2.2, 1), (2.6, 0)) if k == 7 else ((-2.6, 0), (2.2, 1))):
            U = octagon(V.at(x, 0, 2.75, yaw=0.2), 0.62, 0.86)
            if f:
                coffee(U)
            else:
                lantern(U.at(0.0, 0.62 * 0.62, 0.0), 0.62, 0.6, 14)
                finjan(P, U, 0.34, 0, 0.18, M('plain', '#f6efe0', 0.25))
        return V

    # ---------------------------------------------------------------- on the left: the alcove

    def alcove():
        foot = FLOOR_Y + 0.32
        d = 3.9
        V = great(2, foot, None, d)
        w = HA
        U = V.at(0, 0, -d)
        win = keel(0, 1.55, 4.3, 3.7, 2.35)
        S.face(PLASTER, U, keel(0, foot, 2 * w, SPRING, RISE), 0.0, [ring(win, 0.05)])
        reveal(S, PLASTER, U, win, 0.0, -0.5, 0.05, closed=True)
        band(U, 0.10, 0.44, 0.02, 4, 0.0, 4.3, 3.7, 2.35)
        roll(U, keel(0, 3.7, 4.3, 3.7, 2.35), 0.02, 0.08, 0.06, GILT, 0.0)
        roll(U, keel(0, 3.7, 4.3, 3.7, 2.35), 0.43, 0.09, 0.07, PLASTER, 0.0)
        # the last of the day behind its lattice
        hues = ('#f7a765', '#f08a62', '#dc7272', '#b8648a', '#8a5a94')
        for i, c in enumerate(hues):
            y0, y1 = 1.5 + 4.7 * i / 5, 1.5 + 4.7 * (i + 1) / 5
            P.quad(M('glow', c, emit=0.92), U, (-2.3, y0, -0.52), (2.3, y0, -0.52), (2.3, y1, -0.52), (-2.3, y1, -0.52), None, (0, 0, 1))
        lace(U, 'star', -2.2, 2.2, 1.5, 6.1, -0.20, 1.10, None, True)
        R.area(U, (0, 3.6, -0.1), (0, 2.0, 6.0), SUNSET, 210, 3.6, 3.6)
        # tiles behind the cushions, carving over them
        for a, b in ((-w + 0.02, -2.75), (2.75, w - 0.02)):
            laid(S, U, 'zellige', a, b, foot + 0.9, 1.25, 0.012, 0.8)
            n = 3
            for i in range(n):
                x = a + (b - a) * (i + 0.5) / n
        S.block(MARBLE, U, -w, w, 1.24, 1.36, 0.0, 0.09, 0.02, 'x', 'x-x+z-')
        laid(S, U, 'zellige', -2.75, 2.75, foot + 0.9, 1.25, 0.012, 0.8)
        for s in (-1, 1):
            E = V.at(s * w, 0, -d / 2, yaw=-s * math.pi / 2)
            laid(S, E, 'zellige', -d / 2, d / 2 - 0.1, foot + 0.9, 1.25, 0.012, 0.8)
            S.block(MARBLE, E, -d / 2, d / 2 - 0.12, 1.24, 1.36, 0.0, 0.09, 0.02, 'x', 'x-x+z-')
            disc(S, E, 'roundel', 0.0, 3.3, 0.95, 0.014)
        # its floor, its step, a carpet, seats on three sides
        S.quad(STONE, V, (-w, foot + 0.006, -0.05), (w, foot + 0.006, -0.05), (w, foot + 0.006, -d), (-w, foot + 0.006, -d), 'x', (0, 1, 0))
        S.run(MARBLE, V, [(0.62, FLOOR_Y), (0.62, foot - 0.18), (0.60, foot - 0.14), (0.0, foot - 0.14)], [(-5.2, 0.0), (5.2, 0.0)])
        S.run(MARBLE, V, [(0.10, foot - 0.14), (0.12, foot - 0.02), (0.10, foot + 0.02), (-0.2, foot + 0.02)], [(-5.2, 0.0), (5.2, 0.0)])
        T = V.at(0, foot + 0.02, -1.35, pitch=-math.pi / 2)
        u0, v0, u1, v1 = ART['runner']
        for i in range(2):
            S.poly(M('art', rough=0.95), T, [(-3.0, -1.0 + i * 1.02, 0), (3.0, -1.0 + i * 1.02, 0), (3.0, 0.0 + i * 1.02, 0), (-3.0, 0.0 + i * 1.02, 0)], (0, 0, 1), [(u0, v0), (u1, v0), (u1, v1), (u0, v1)])
        seat(V, -w + 0.06, w - 0.06, -d + 0.05, 1.7, foot, 0.42, 1, 8, tall=0.95)
        for s in (-1, 1):
            E = V.at(s * w, 0, 0, yaw=-s * math.pi / 2)
            seat(E, *((0.25, d - 1.72) if s < 0 else (-d + 1.72, -0.25)), 0.05, 1.45, foot, 0.42, 2 if s > 0 else 0, 2, tall=0.95)
            T = V.at(s * (w - 0.55), foot + 0.42 + 0.40 + 0.21, -0.62, yaw=math.pi / 2)
            bolster(R, T, 1.0, 0.21, PLUM, None, GILT)
        # a brass tray on a low stand, a lantern over it, two more at the mouth
        T = V.at(0.0, 0, -1.25)
        P.lathe(DARK, T, [(0.0, 0.0), (0.42, 0.0), (0.44, 0.05), (0.30, 0.12), (0.26, 0.40), (0.40, 0.52), (0.42, 0.55)], 0, foot + 0.01, 0, 8)
        tray(T.at(0, foot + 0.56, 0), 0.92)
        coffee(T.at(-0.05, foot + 0.61, 0.05), 1.15)
        lantern(V.at(0, 5.35, -1.6), 1.15, 2.6, 34, sway=6.8)
        for s in (-1, 1):
            lantern(V.at(s * 2.9, 5.9 + 0.35 * s, -2.1), 0.72, 1.5 - 0.35 * s, 12, sway=5.4 + s * 0.5)
            drape(V, s)

    def drape(V, s):
        """A curtain of saffron silk at the mouth of the alcove."""
        top, tie, foot = 7.3, 1.35, FLOOR_Y + 0.36
        z = -0.24

        def fn(u, v):
            y = top + (foot - top) * v
            t = (y - tie) / (top - tie) if y > tie else (tie - y) / (tie - foot)
            wide = 0.30 + (1.35 * t ** 1.6 if y > tie else 0.50 * t ** 0.8)
            q = 9 * math.pi * u
            f = 0.08 * (1 - 0.45 * math.exp(-((y - tie) / 0.7) ** 2))
            return (s * (5.16 - wide * (1 - u)), y, z + f * math.sin(q))
        S.grid(M('plain', '#c87a1e', 0.5), V, fn, 18, 10, 2.2, 8.6, (0, 0, 1))
        P.tube(GILT, V, [(s * 4.80, tie, z + 0.18), (s * 4.98, tie - 0.05, z + 0.20), (s * 5.2, tie + 0.08, z + 0.06)], 0.045, 6)
        tassel(P, PLUM, V, s * 4.84, tie - 0.08, z + 0.22, 1.4)

    def tray(T, r=0.9):
        """A round brass tray, engraved."""
        n = 28
        P.lathe(BRASS, T, [(0.0, 0.0), (r * 0.9, 0.0), (r * 0.98, 0.02), (r, 0.075), (r * 0.985, 0.08), (r * 0.93, 0.045)], seg=n, hard=50)
        u0, v0, u1, v1 = ART['salver']
        P.poly(M('art', '#ffffff', 0.3, 0.9), T, [(r * 0.93 * math.cos(a), 0.046, r * 0.93 * math.sin(a)) for a in (2 * math.pi * i / n for i in range(n))], (0, 1, 0),
               [((u0 + u1) / 2 + (u1 - u0) * 0.49 * math.cos(a), (v0 + v1) / 2 + (v1 - v0) * 0.49 * math.sin(a)) for a in (2 * math.pi * i / n for i in range(n))])

    # ---------------------------------------------------------------- on the right: the fountain

    def fountain():
        d = 1.7
        V = great(6, FLOOR_Y, None, d)
        U = V.at(0, 0, -d)
        w = HA
        top = 3.9
        S.face(PLASTER, U, keel(0, FLOOR_Y, 2 * w, SPRING, RISE), 0.0, [rect(-w + 0.02, w - 0.02, FLOOR_Y + 0.02, top)])
        laid(S, U, 'zellige', -w, w, FLOOR_Y, top + 0.02, -0.01, 1.04)
        S.run(MARBLE, U, [(0.0, top - 0.02), (0.05, top)] + round_(0.05, top + 0.07, 0.06, -90, 90, 4) + [(0.0, top + 0.16)], [(-w, 0.0), (w, 0.0)])
        for i in range(3):
            x = (-3.1, 0.0, 3.1)[i]
            r = 1.35 if i == 1 else 0.86
            disc(S, U, 'roundel', x, 6.2 if i == 1 else 5.35, r, 0.014)
        # a niche of marble with its spout, a scalloped bowl under it, the basin on the floor
        nic = keel(0, 0.55, 2.3, 2.15, 1.05)
        S.frame(MARBLE, U, -1.72, 1.72, 0.2, 3.62, [(0.0, 0.0), (0.0, 0.10), (0.06, 0.13), (0.14, 0.13), (0.2, 0.09)])
        S.face(MARBLE, U, rect(-1.54, 1.54, 0.38, 3.44), 0.09, [nic])
        reveal(S, MARBLE, U, nic, 0.09, -0.02, 0.0, closed=True)
        for s in (-1, 1):
            pic(P, U, 'spandrel', -1.5 if s < 0 else 0.55, -0.55 if s < 0 else 1.5, 2.46, 3.41, 0.098, 0.9, slot='paint', at=(0, 0, 1, 1) if s < 0 else (1, 0, 0, 1))
        T = U.at(0, 1.95, 0.02, pitch=math.pi / 2)
        P.lathe(BRASS, T, [(0.24, 0.0), (0.24, 0.03), (0.13, 0.07), (0.09, 0.20), (0.075, 0.42), (0.10, 0.46), (0.06, 0.47)], seg=14)
        P.lathe(MARBLE, U.at(0, 0.62, 0.42), [(0.0, -0.30), (0.12, -0.26), (0.22, -0.14), (0.52, 0.02), (0.70, 0.16), (0.74, 0.22), (0.68, 0.22), (0.50, 0.10), (0.0, 0.06)], seg=20)
        P.poly(WATER, U.at(0, 0.62, 0.42), [(0.66 * math.cos(a), 0.185, 0.66 * math.sin(a)) for a in (2 * math.pi * i / 16 for i in range(16))], (0, 1, 0))
        for x in (0.0,):                                             # what runs from the spout, and over the bowl's lip
            P.tube(M('glow', '#e9dccb', emit=0.55), U, [(x, 1.93, 0.47), (x, 1.86, 0.56), (x, 1.55, 0.62), (x, 0.80, 0.64)], 0.026, 5)
        for a in (-0.7, 0.0, 0.7):
            p, q = 0.74 * math.sin(a), 0.42 + 0.74 * math.cos(a)
            P.tube(M('glow', '#e9dccb', emit=0.45), U, [(p, 0.84, q), (p * 1.10, 0.72, q + 0.10), (p * 1.16, 0.10, q + 0.16), (p * 1.18, -0.95, q + 0.18)], 0.020, 5)
        O = U.at(0, FLOOR_Y, 1.55)
        r = 2.55
        S.lathe(MARBLE, O, [(r, 0.0), (r, 0.10), (r - 0.10, 0.16), (r - 0.10, 0.52), (r, 0.60), (r + 0.03, 0.66), (r, 0.74), (r - 0.34, 0.74), (r - 0.36, 0.70), (r - 0.36, 0.2)], seg=8, arc=(math.pi / 8, math.pi / 8 + 2 * math.pi), hard=30)
        P.poly(WATER, O, [((r - 0.35) * math.cos(a), 0.56, (r - 0.35) * math.sin(a)) for a in (math.pi / 8 + math.pi * i / 4 for i in range(8))], (0, 1, 0))
        for i in range(1, 8):                                        # its sides in tiles
            a = math.pi / 4 * i + (0 if i else 0)
            n = Vector((math.sin(a), 0, math.cos(a)))
            if n.z < -0.5:
                continue
        for i in range(8):
            a = math.pi / 4 * i
            ap = (r - 0.095) * math.cos(math.pi / 8)
            E = O.at(0, 0, 0, yaw=a).at(0, 0, ap)
            if math.cos(a) > -0.5:
                h = (r - 0.12) * math.sin(math.pi / 8)
                laid(S, E, 'band', -h, h, 0.16, 0.52, 0.004, 1.86)
        q = O((0, 0.60, 0))
        R.waters.append((q.x, q.y, q.z, 0.75, 0.75, 0.85))
        P.lathe(BRASS, O, [(0.0, 0.52), (0.10, 0.54), (0.06, 0.60), (0.03, 0.66), (0.0, 0.66)], seg=10)
        for i in range(6):                                           # petals on the water
            a, b = i * 2.4, 0.9 + 0.75 * ((i * 5) % 7) / 6
            P.lathe(M('plain', ('#c23a72', '#e06a96', '#f0d9dd')[i % 3], 0.7), O, [(0.0, 0.012), (0.10, 0.0), (0.12, 0.014)][::1], b * math.cos(a), 0.565, b * math.sin(a), 7)
        for i in range(4):
            a = math.pi / 8 + math.pi / 4 * (i if i < 2 else i + 1) + 0.0
        # light that comes up from the water, lanterns on either side, palms in brass
        R.area(O, (0, 0.8, -0.6), (0, 4.0, -1.55), '#ffcf96', 90, 3.4, 0.6)
        for s in (-1, 1):
            R.palm(V.at(s * 4.15, 0, -0.75), 3.9, None, 11, 0.5)
            standing(V.at(s * 3.6, 0, 1.25), 1.25 if s > 0 else 0.95, 26)
            lantern(V.at(s * 2.75, 5.1, -0.85), 0.8, 2.0, 16, sway=6.0 + s * 0.7)

    # ---------------------------------------------------------------- behind you

    def music():
        """The wall the sun falls on: a long cedar chest under a great brass tray, an oud, dry grass in a jar."""
        d = 0.75
        V = great(3, FLOOR_Y, M('plaster', '#cf8a55', 1.0), d)
        U = V.at(0, 0, -d)
        # a rail of tiles, and the brass
        laid(S, U, 'zellige', -HA, HA, FLOOR_Y, -0.1, 0.012, 0.95)
        S.block(MARBLE, U, -HA, HA, -0.11, 0.02, 0.0, 0.08, 0.02, 'x', 'x-x+z-')
        O = U.at(0, 4.55, 0.02, pitch=math.pi / 2)
        r = 1.95
        P.lathe(BRASS, O, [(r * 0.94, 0.02), (r * 0.97, 0.09), (r, 0.10), (r * 1.02, 0.05), (r, 0.0)][::-1], seg=36, hard=60)
        n, c = 36, P.chart(1.0)
        u0, v0, u1, v1 = ART['salver']
        put = lambda q, t: (r * 0.95 * q * math.cos(t), r * 0.95 * q * math.sin(t), 0.05 + 0.07 * q ** 4)
        uv = lambda q, t: (u0 + (u1 - u0) * (0.5 + 0.49 * q * math.cos(t)), v0 + (v1 - v0) * (0.5 + 0.49 * q * math.sin(t)))
        W = U.at(0, 4.55, 0.0)
        for q0, q1 in ((0.0, 0.5), (0.5, 0.86), (0.86, 1.0)):
            for i in range(n):
                a, b = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n
                pts = [(q0, a), (q1, a), (q1, b), (q0, b)] if q0 else [(0.0, a), (q1, a), (q1, b)]
                P.poly(M('art', '#ffffff', 0.3, 0.92), W, [put(*p) for p in pts], [(-0.6 * p[0] ** 2 * math.cos(p[1]), -0.6 * p[0] ** 2 * math.sin(p[1]), 1) for p in pts], [uv(*p) for p in pts], c, [(p[0] * r * math.cos(p[1]), p[0] * r * math.sin(p[1])) for p in pts])
        for s in (-1, 1):                                            # lamps on brackets
            P.tube(BRASS, U, [(s * 3.55, 4.9, 0.0), (s * 3.55, 5.0, 0.3), (s * 3.55, 4.8, 0.52)], 0.03, 6)
            lantern(U.at(s * 3.55, 4.15, 0.52), 0.72, 0.68, 14)
        top = chest(U, 0.0, 2.9, 1.5, 1.15, 0.06)
        T = U.at(0, top, 0.62)
        tray(T.at(-1.85, 0, 0.0), 0.52)
        coffee(T.at(-1.85, 0.05, 0), 0.9)
        for i, (x, k, m) in enumerate(((0.95, 1.0, BRASS), (1.35, 0.8, BRASS), (1.65, 1.15, BRASS))):
            sprinkler(T, x, 0, 0.05 * (i % 2), k)
        burner(T, 2.35, 0, 0.02, 1.05)
        bowl(T.at(-0.2, 0, 0.0))
        # the oud on its stand, a stool for the player
        O = V.at(3.75, 0, 0.55, yaw=-0.28)
        P.tube(DARK, O, [(-0.45, FLOOR_Y, 0.25), (0.0, FLOOR_Y + 1.3, -0.12), (0.45, FLOOR_Y, 0.25)], 0.045, 6)
        P.tube(DARK, O, [(0.0, FLOOR_Y, -0.55), (0.0, FLOOR_Y + 1.35, -0.14)], 0.045, 6)
        oud(O.at(0, FLOOR_Y + 0.42, 0.18, pitch=-0.20))
        plumes(V.at(-3.9, 0, 0.35), 1.28)
        plumes(V.at(-4.55, 0, 1.15), 0.92, M('plain', '#b4643a', 0.75))
        pouf(V.at(2.2, FLOOR_Y, 1.75, yaw=0.3), 0.66, 0.72, PLUM)

    def chest(V, x, w, h, deep, z):
        """A low cedar chest: three carved fronts under a marble top."""
        y = FLOOR_Y
        S.block(CEDAR, V, x - w, x + w, y + 0.14, y + h - 0.09, z, z + deep, 0.03, 'x', 'z-')
        S.block(DARK, V, x - w + 0.06, x + w - 0.06, y, y + 0.14, z, z + deep - 0.08, 0.02, 'x', 'z-y-')
        S.block(MARBLE, V, x - w - 0.06, x + w + 0.06, y + h - 0.09, y + h, z - 0.02, z + deep + 0.06, 0.03, 'x', 'z-')
        n = 3
        for i in range(n):
            a = x - w + 0.12 + (2 * w - 0.24) * i / n
            b = a + (2 * w - 0.24) / n - 0.10
            c = S.face(M('timber', '#3a2016', 0.9), V, [(a, y + 0.26), (b, y + 0.26), (b, y + h - 0.2), (a, y + h - 0.2)], z + deep + 0.006)
            q = (b - a) / 2
            for k in range(2):
                R.paint(V, c, ART['star'], a + k * q, a + (k + 1) * q, y + 0.26, y + h - 0.2, z + deep + 0.006, m=M('paint', '#ffffff', 0.5))
            P.frame(CEDAR, V, a - 0.05, b + 0.05, y + 0.21, y + h - 0.15, [(0.0, z + deep), (0.01, z + deep + 0.04), (0.05, z + deep + 0.045), (0.08, z + deep + 0.015)])
            P.ball(BRASS, V, (a + b) / 2, y + h * 0.52, z + deep + 0.05, 0.05, 9, 6)
        return y + h

    def bowl(T):
        """Pomegranates in a glazed bowl."""
        P.lathe(TEAL, T, [(0.0, 0.0), (0.16, 0.0), (0.17, 0.04), (0.14, 0.06), (0.30, 0.14), (0.44, 0.27), (0.47, 0.31), (0.44, 0.31), (0.28, 0.18), (0.0, 0.14)], seg=20)
        for x, y, z, c in ((-0.18, 0.31, 0.05, '#a82a24'), (0.15, 0.30, 0.10, '#b8402a'), (0.0, 0.32, -0.16, '#8a1f24'), (0.02, 0.50, 0.0, '#b23028')):
            P.ball(M('plain', c, 0.42), T, x, y, z, 0.155, 11, 7, 0.95)
            P.lathe(M('plain', '#6e2a1c', 0.6), T, [(0.03, 0.0), (0.045, 0.06), (0.03, 0.05)], x, y + 0.14, z, 6)

    def oud(T, k=1.0):
        """The face of an oud, a little depth behind it, its neck bent back at the pegs."""
        w, h = 1.46 * k, 3.62 * k
        pic(P, T, 'oud', -w / 2, w / 2, 0.0, h, 0.10, 0.45, slot='paint')
        n = 9
        side_ = [(-0.10, 2.52), (-0.17, 2.42), (-0.34, 2.10), (-0.55, 1.66), (-0.67, 1.16), (-0.64, 0.66), (-0.46, 0.28), (-0.20, 0.06), (0.0, 0.03)]
        out = [(x * k, y * k) for x, y in side_] + [(-x * k, y * k) for x, y in side_[:-1]][::-1]
        for i in range(len(out) - 1):
            a, b = out[i], out[i + 1]
            for z0, z1, s0, s1, c in ((0.095, -0.08, 0.985, 0.90, '#8a4a26'), (-0.08, -0.28, 0.90, 0.55, '#5e2f18')):
                g = lambda p, s: (p[0] * s, 1.2 * k + (p[1] - 1.2 * k) * s)
                p, q, r_, t = g(a, s0), g(b, s0), g(b, s1), g(a, s1)
                nn = Vector((-(b[1] - a[1]), b[0] - a[0], -0.4 if z0 > 0 else -0.9))
                nn = nn if nn.x * a[0] + nn.y * (a[1] - 1.2 * k) > 0 else Vector((-nn.x, -nn.y, nn.z))
                P.poly(M('plain', c, 0.35), T, [(*p, z0 * k), (*q, z0 * k), (*r_, z1 * k), (*t, z1 * k)], tuple(nn))

    def scent():
        """The falcon on her perch before a wall of small lit niches: perfume in old bottles, amber, oud wood."""
        d = 0.75
        V = great(5, FLOOR_Y, None, d)
        U = V.at(0, 0, -d)
        spots = [(x, y0, 1.12, h) for x, y0, h in ((-3.75, 0.25, 1.05), (-2.3, 0.25, 1.05), (2.3, 0.25, 1.05), (3.75, 0.25, 1.05), (-3.75, 2.6, 1.05), (-2.3, 2.6, 1.05), (2.3, 2.6, 1.05), (3.75, 2.6, 1.05), (-2.3, 4.95, 0.95), (2.3, 4.95, 0.95))]
        nich = [keel(x, y0, w, y0 + h, 0.62, 5) for x, y0, w, h in spots]
        big = keel(0, 0.25, 2.5, 4.3, 1.5, 7)
        S.face(M('plaster', '#e0b27e', 1.0), U, keel(0, FLOOR_Y, 2 * HA, SPRING, RISE), 0.0, [ring(q, 0.04) for q in (*nich, big)])
        laid(S, U, 'zellige', -HA, HA, FLOOR_Y, -0.1, 0.012, 0.95)
        S.block(MARBLE, U, -HA, HA, -0.11, 0.02, 0.0, 0.08, 0.02, 'x', 'x-x+z-')
        dark = M('plaster', '#8a4a2c', 1.0)
        for i, q in enumerate(nich):
            reveal(S, PLASTER, U, q, 0.0, -0.5, 0.04, closed=True)
            S.face(dark, U, q, -0.5)
            roll(U, q[1:-1], 0.02, 0.07, 0.05, GILT, 0.0, P)
            x, y0, w, h = spots[i]
            P.quad(M('glow', LAMP, emit=1.6), U, (x - w / 2 + 0.1, y0 + 0.012, -0.44), (x + w / 2 - 0.1, y0 + 0.012, -0.44), (x + w / 2 - 0.1, y0 + 0.012, -0.36), (x - w / 2 + 0.1, y0 + 0.012, -0.36), None, (0, 1, 0))
            R.area(U, (x, y0 + 0.05, -0.38), (x, y0 + 1.6, -0.34), LAMP, 5.0, w - 0.25, 0.08)
            flasks(U.at(x, y0, -0.24), i)
        reveal(S, PLASTER, U, big, 0.0, -0.55, 0.04, closed=True)
        c = S.face(M('plaster', '#14505a', 1.0), U, big, -0.55)
        band(U, 0.06, 0.30, 0.02, 3, 0.0, 2.5, 4.3, 1.5)
        roll(U, keel(0, 4.3, 2.5, 4.3, 1.5), 0.0, 0.07, 0.06, GILT, 0.0)
        lantern(U.at(0, 4.35, -0.20), 0.80, 1.15, 26)
        R.area(U, (0, 5.4, -0.3), (0, 0.5, -0.3), LAMP, 30, 1.2, 0.25)
        # she looks at you
        falcon(V.at(0.0, 0, 0.55, yaw=-0.25), M('plain', '#a8562a', 0.8))
        T = octagon(V.at(2.75, 0, 1.25, yaw=0.3), 0.82, 1.05)
        plumes(V.at(-3.6, 0, 0.5), 1.15)
        plumes(V.at(-4.4, 0, 1.2), 0.85, M('plain', '#b4643a', 0.75))
        for i, (x, z, c, k) in enumerate(((-0.35, -0.1, '#c9782a', 1.1), (-0.05, -0.28, '#7a2a4a', 0.9), (0.22, -0.05, '#1f7078', 1.2), (0.0, 0.18, '#d8a84a', 0.8))):
            flask(T, x, 0, z, c, k, i)
        burner(T, 0.42, 0, 0.26, 0.85, 0.8)

    def flask(T, x, y, z, c, k=1.0, kind=0):
        """A perfume bottle: coloured glass, a gilded neck, a stopper like a flame."""
        body = ([(0.10, 0.0), (0.16, 0.03), (0.18, 0.14), (0.13, 0.28), (0.05, 0.36), (0.04, 0.46)], [(0.13, 0.0), (0.13, 0.30), (0.05, 0.38), (0.04, 0.46)], [(0.08, 0.0), (0.05, 0.05), (0.17, 0.20), (0.15, 0.30), (0.05, 0.40), (0.04, 0.48)])[kind % 3]
        P.lathe(M('plain', c, 0.10), T, body, x, y, z, 10 if kind % 3 != 1 else 6, k, 50)
        t = body[-1][1]
        P.lathe(BRASS, T, [(0.045, t), (0.07, t + 0.02), (0.045, t + 0.05), (0.05, t + 0.07), (0.075, t + 0.13), (0.045, t + 0.22), (0.0, t + 0.33)], x, y, z, 8, k, 60)

    def flasks(T, i):
        cs = ('#c9782a', '#7a2a4a', '#1f7078', '#d8a84a', '#a8442a')
        k = 1.25
        if i % 3 == 2:
            sprinkler(T, 0.0, 0, 0.0, 1.35)
            flask(T, -0.32, 0, 0.05, cs[i % 5], 1.0, i)
            flask(T, 0.32, 0, 0.05, cs[(i + 2) % 5], 1.0, i + 1)
        else:
            for j, (x, z) in enumerate(((-0.30, 0.02), (0.02, -0.06), (0.32, 0.04))):
                flask(T, x, 0, z, cs[(i + j * 2) % 5], k * (1.0, 1.25, 0.9)[j], i + j)

    def doors():
        """Doors of cedar, eight to a pattern, a lattice over them with the light of the hall behind."""
        d = 0.7
        V = great(4, FLOOR_Y, None, d)
        U = V.at(0, 0, -d)
        w, h = 2.35, 5.2
        lite = keel(0, FLOOR_Y + h + 0.32, 2 * w + 0.1, FLOOR_Y + h + 0.75, 3.05)
        S.face(PLASTER, U, [(-HA, FLOOR_Y), (-w - 0.12, FLOOR_Y), (-w - 0.12, FLOOR_Y + h + 0.1), (w + 0.12, FLOOR_Y + h + 0.1), (w + 0.12, FLOOR_Y), *keel(0, FLOOR_Y, 2 * HA, SPRING, RISE)[::-1]][:-1], 0.0, [ring(lite, 0.05)])
        reveal(S, CEDAR, U, lite, 0.0, -0.45, 0.05, closed=True)
        P.poly(M('glow', '#ffb765', emit=0.85), U, [(x, y, -0.46) for x, y in ((-w - 0.2, FLOOR_Y + h + 0.2), (w + 0.2, FLOOR_Y + h + 0.2), (w + 0.2, 7.6), (-w - 0.2, 7.6))], (0, 0, 1))
        lace(U, 'star', -w - 0.05, w + 0.05, FLOOR_Y + h + 0.3, 7.6, -0.14, 1.19)
        R.area(U, (0, 5.2, -0.1), (0, 3.0, 6.0), LAMP, 90, 3.6, 2.0)
        S.block(CEDAR, U, -w - 0.3, w + 0.3, FLOOR_Y + h, FLOOR_Y + h + 0.3, -0.2, 0.14, 0.04, 'x', 'z-')
        for s in (-1, 1):
            a, b = sorted((s * w, s * (w + 0.28)))
            S.block(CEDAR, U, a, b, FLOOR_Y, FLOOR_Y + h, -0.2, 0.14, 0.04, 'y', 'z-y-y+')
            a, b = sorted((s * 0.03, s * w))
            pic(S, U, 'door', a, b, FLOOR_Y + 0.02, FLOOR_Y + h, -0.10, 0.5)
            R.area(U, (s * 3.7, 5.2, 0.5), (s * 3.7, 0, 0.0), LAMP, 30, 0.9, 0.3)
            T = U.at(s * 0.36, 0.75, -0.08, pitch=math.pi / 2)
            P.lathe(BRASS, T, [(0.17, 0.0), (0.17, 0.02), (0.08, 0.05), (0.06, 0.12), (0.0, 0.14)], seg=16)
            P.tube(BRASS, U, [(s * 0.36 + 0.17 * math.sin(t), 0.60 + 0.17 * math.cos(t), 0.02) for t in (2 * math.pi * i / 16 for i in range(16))], 0.024, 6, closed=True)
            # tall jars, lanterns, tiles to either side
            a, b = sorted((s * (w + 0.30), s * HA))
            laid(S, U, 'zellige', a, b, FLOOR_Y, -0.1, 0.012, 0.95)
            S.block(MARBLE, U, a, b, -0.11, 0.02, 0.0, 0.08, 0.02, 'x', 'x-x+z-')
            S.poly(carved('#f6e2c0', 0.95), U, [(a + 0.3, 0.5, 0.012), (b - 0.3, 0.5, 0.012), (b - 0.3, 4.4, 0.012), (a + 0.3, 4.4, 0.012)], (0, 0, 1), [(0, 0), (1.9, 0), (1.9, 3.9 * 1.9 / (b - a - 0.6)), (0, 3.9 * 1.9 / (b - a - 0.6))])
            S.frame(PLASTER, U, a + 0.24, b - 0.24, 0.44, 4.46, [(0.0, 0.0), (0.02, 0.04), (0.06, 0.05), (0.08, 0.02)])
            lantern(U.at(s * 3.85, 4.35, 0.62), 1.0, 1.9, 24, sway=6.3 + s * 0.6)
            bougainvillea(V.at(s * 4.0, 0, 0.45), 1.05)

    # ---------------------------------------------------------------- in the corners

    def corners():
        """Where two walls meet: lanterns in threes, bougainvillea, a palm."""
        for i in range(8):
            a = math.pi / 8 + i * math.pi / 4                        # from the wall you face, anticlockwise from above
            T = F.at(-17.9 * math.sin(a), 0, -17.9 * math.cos(a), yaw=a)
            if i in (0, 7):                                          # either side of the open arch
                s = 1 if i == 0 else -1
                standing(T.at(-0.05 * s, 0, 0.0), 1.75, 44)
                standing(T.at(0.85 * s, 0, 0.75), 1.05, 20)
                standing(T.at(-0.95 * s, 0, 0.62), 0.8, 12)
            elif i in (2, 5):
                R.palm(T.at(0, 0, 0.1), 4.4, None, 12, 0.5)
            else:
                pot(T.at(0, 0, 0.0), 1.15, BRASS if i % 2 else TEAL)
                bougainvillea(T.at(0, 1.05, 0.0), 1.3, 6, False)
                standing(T.at(0.95, 0, 0.65), 0.9, 16)

    # ---------------------------------------------------------------- overhead

    def dome():
        """Eight sides that turn into a circle as they rise: the blue of evening, ribs of gold, openings like stars."""
        y0, y1 = CROWN + 0.22, 18.9
        ap = A - 0.74
        prof = bezier((1.0, 0.0), (1.0, 0.50), (0.60, 0.80), (0.0, 1.0), 9)
        blue = M('plaster', '#1f4d7e', 0.95, dens=0.26)

        def at(a, t):
            i = min(8, int(t * 9))
            f = t * 9 - i
            q = [prof[i][k] + (prof[i + 1][k] - prof[i][k]) * f for k in (0, 1)]
            flat = ap / math.cos((a + math.pi / 8) % (math.pi / 4) - math.pi / 8)      # the eight walls
            k = max(0.0, 1 - t / 0.35)
            r = (flat * k + ap * (1 - k)) * q[0]
            return Vector((-r * math.sin(a), y0 + (y1 - y0) * q[1], -r * math.cos(a)))
        for i in range(8):
            a0 = (i - 0.5) * math.pi / 4
            S.grid(blue, F, lambda u, v: at(a0 + u * math.pi / 4, v * 0.985), 4, 9, 13, 20, (math.sin(a0 + math.pi / 8), -1.0, math.cos(a0 + math.pi / 8)))
        gold = M('plain', '#c4933c', 0.4)
        for i in range(16):
            a = i * math.pi / 8
            pts = [at(a, t / 9 * 0.97) for t in range(10)]
            P.tube(gold, F, [p * 1.0 + Vector((math.sin(a), -0.4, math.cos(a))) * 0.05 for p in pts], 0.085, 4)
        P.tube(gold, F, [at(2 * math.pi * i / 32, 0.012) * 0.999 for i in range(32)], 0.10, 4, closed=True)
        for t, r in ((0.26, 0.86), (0.47, 0.66), (0.66, 0.42)):
            for i in range(16):
                a = (i + 0.5) * math.pi / 8
                c = at(a, t)
                up = (at(a, t + 0.02) - at(a, t - 0.02)).normalized()
                across = Vector((-math.cos(a), 0, math.sin(a)))
                n = up.cross(across)
                n = n if n.dot(c - Vector((0, y0, 0))) < 0 else -n
                # the star bends with the dome
                da, dt = 0.02 / (at(a + 0.01, t) - at(a - 0.01, t)).length, 0.02 / (at(a, t + 0.01) - at(a, t - 0.01)).length
                q = [at(a + r * k * math.cos(b) * da, t + r * k * math.sin(b) * dt) + n * 0.13 for b, k in ((2 * math.pi * j / 16, 1.0 if j % 2 == 0 else 0.7654) for j in range(16))]
                for j in range(0, 16, 2):
                    P.poly(M('glow', '#ffd08a', emit=1.25), F, [c + n * 0.13, q[j - 1], q[j], q[j + 1]], tuple(n))
        P.lathe(gold, F, [(0.0, 0.0), (0.10, 0.06), (0.30, 0.20), (0.62, 0.55), (0.70, 0.75), (0.5, 0.9)], 0, y1 - 1.15, 0, 16)
        P.tube(BRASS, F, [(0, 9.42, 0), (0, y1 - 1.1, 0)], 0.030, 5)
        for y in (9.6, 11.4, 13.2, 15.0):
            P.ball(BRASS, F, 0, y, 0, 0.085, 8, 6)
        for k in range(8):                                           # lamps hidden on the ledge
            R.area(wall(k), (0, CROWN + 0.30, 0.30), (0, 17.5, 7.5), '#ffb25c', 150, 12.5, 0.3)

    # ---------------------------------------------------------------- outside

    def terrace():
        x, z0, z1 = POOL
        G = GROUND
        S.block(STONE, F, -6.6, 6.6, G, FLOOR_Y + 0.004, -A - DEEP - 0.9, -A - DEEP + 0.02, 0.05, 'x', 'z+y-')
        paving = M('pale', '#e2c49a', 1.6, dens=0.42)
        near = -A - 0.6
        # laid in pieces, so that a corner's light is not stretched over all of it
        for a, b, c, d in ((-20, 20, near, z0 + 0.6), (-20, -x - 0.5, z0 + 0.6, z1), (x + 0.5, 20, z0 + 0.6, z1)):
            S.quad(paving, F, (a, G, d), (b, G, d), (b, G, c), (a, G, c), 'x', (0, 1, 0))
        for a, b, c, d in ((-x - 0.55, x + 0.55, z0, z0 + 0.62), (-x - 0.55, -x, z1, z0), (x, x + 0.55, z1, z0)):
            S.block(M('pale', '#f4e3c8', 1.2, dens=0.6), F, a, b, G, G + 0.10, c, d, 0.03, 'x' if d - c < 1 else 'z', 'y-')
        P.quad(WATER, F, (-x, G + 0.03, z1), (x, G + 0.03, z1), (x, G + 0.03, z0), (-x, G + 0.03, z0), None, (0, 1, 0))
        # fire in two bowls of brass, small lights along the water
        for s in (-1, 1):
            T = F.at(s * 4.72, 0, -20.55)
            P.lathe(STONE, T, [(0.0, 0.0), (0.42, 0.0), (0.42, 0.1), (0.24, 0.2), (0.20, 0.7), (0.30, 0.92), (0.30, 0.98)], 0, G, 0, 12)
            P.lathe(BRASS, T, [(0.10, 0.96), (0.36, 1.02), (0.62, 1.16), (0.76, 1.34), (0.70, 1.34), (0.52, 1.20), (0.0, 1.16)], 0, G, 0, 18)
            for i in range(9):
                a, q = 2.4 * i, 0.46 * math.sqrt((i + 0.5) / 9)
                P.ball(M('glow', ('#ff8a34', '#ff5a1c', '#ffb050')[i % 3], emit=2.0), T, q * math.cos(a), G + 1.24, q * math.sin(a), 0.11, 6, 4)
            for dx, h in ((-0.20, 0.72), (0.08, 0.98), (0.28, 0.62)):
                R.flames.append((T.m.translation.x + dx, G + 1.22, -20.55 + 0.08 * dx, h))
            R.lamp(T, (0, G + 1.95, 0), '#ff8f40', 170, 0.35, True)
            R.halo(T, (0, G + 1.6, 0), 2.9, '#ff8a3c', 1.0)
            for i in range(5):
                z = -24.2 - 3.9 * i
                U = F.at(s * (x + 0.28), G + 0.10, z)
                P.lathe(BRASS, U, [(0.13, 0.0), (0.14, 0.03), (0.12, 0.05)], seg=8)
                P.lathe(M('glow', '#ffca78', emit=2.4), U, [(0.10, 0.05), (0.12, 0.16), (0.10, 0.30), (0.05, 0.34)], seg=8)
                R.halo(U, (0, 0.2, 0), 1.5, '#ffa850', 0.6)
        R.lamp(F, (0, G + 1.0, -30), '#ffb060', 60, 1.5, True)
        frond = ART['frond']
        for px, pz, h, n, size, seed_ in ((-9.4, -34.0, 8.4, 20, 4.2, 0.3), (8.9, -36.5, 9.2, 20, 4.3, 1.4), (-14.6, -26.5, 7.0, 16, 3.8, 2.2), (15.4, -28.0, 7.8, 16, 3.9, 0.9), (19.5, -34.5, 6.4, 14, 3.6, 2.9), (-20.5, -33.0, 7.4, 14, 3.7, 1.9),
                                               (-32.5, -21.6, 7.2, 13, 3.8, 0.5), (-39.5, -28.5, 8.4, 12, 3.9, 2.4), (33.5, -22.6, 6.6, 13, 3.7, 1.2), (38.0, -27.0, 8.2, 12, 3.9, 3.0)):
            lit_gulf.date_palm(P, F.at(px, G, pz), frond, h, n, size, 0.30, seed_)
        for i, (px, pz, k) in enumerate(((-7.6, -23.4, 1.5), (7.9, -23.8, 1.6), (-6.6, -28.6, 1.1), (6.7, -31.0, 1.15), (-11.8, -21.2, 1.3), (12.2, -21.4, 1.2))):
            bougainvillea(F.at(px, G - FLOOR_Y, pz), k, 6)

    LOW = Vector((0.36, 0.27, -0.90)).normalized()                  # the way to the sun, for the sand

    def sand(p, n, rim=0.0):
        """The colour of the sand at `p`, facing `n`: gold where the sun lies on it, umber in its own shade, and more and more of
        the evening's haze the farther it is."""
        n = n if n.y > 0 else -n
        d = max(0.0, n.dot(LOW))
        up = 0.5 + 0.5 * n.y
        lit = d ** 0.85 * 1.9 + rim
        grain = 1.0 + 0.05 * math.sin(p.x * 1.9 + 2.0 * math.sin(p.z * 0.7)) * math.sin(p.z * 1.3 + p.x * 0.4)
        c = [a * grain * (s * lit + k * up) for a, s, k in zip((0.88, 0.40, 0.14), (1.0, 0.76, 0.46), (0.36, 0.19, 0.34))]
        far = (p - HOME).length
        f = max(0.0, min(0.88, (far - 48.0) / 56.0)) ** 1.5
        near = math.exp(-((math.degrees(math.atan2(p.x, HOME.z - p.z)) - AZ) / 24.0) ** 2)     # the haze is gold toward the sun
        h = [(0.76 + 0.16 * near), (0.33 + 0.15 * near), (0.23 - 0.06 * near)]
        c = [min(1.0, a * (1 - f) + b * f) for a, b in zip(c, h)]
        return tuple(12.92 * v if v < 0.0031308 else 1.055 * v ** (1 / 2.4) - 0.055 for v in c)

    def heap(fn, nu, nv, rim=False):
        """A stretch of sand, coloured corner by corner. It gives off its own colour, so nothing is worked out for it."""
        G = [[Vector(fn(i / nu, j / nv)) for i in range(nu + 1)] for j in range(nv + 1)]
        nrm = lambda i, j: (G[j][min(i + 1, nu)] - G[j][max(i - 1, 0)]).cross(G[min(j + 1, nv)][i] - G[max(j - 1, 0)][i]).normalized()
        C = [[sand(G[j][i], nrm(i, j), 0.34 if rim and j == 0 else 0.0) for i in range(nu + 1)] for j in range(nv + 1)]
        g = M('glow', '#ffffff', emit=1.0)
        for j in range(nv):
            for i in range(nu):
                ix = ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))
                pts = [G[b][a] for a, b in ix]
                n = len(P.tint)
                P.poly(g, F, pts, (0, 1, 0.15))
                for m in range(n, len(P.tint)):
                    q = Vector(P.pos[m])
                    P.tint[m] = C[ix[min(range(4), key=lambda e: (pts[e] - q).length)][1]][ix[min(range(4), key=lambda e: (pts[e] - q).length)][0]]

    def dune(crest, left, right, nu=26, nv=7):
        """A dune from the line of its crest: one side falls to the line `left` of it, one to the line `right`. The crest is an edge,
        so one side can lie in the sun and the other in the shade; a thread of light runs along it."""
        C, *feet = (even(smooth(q), nu) for q in (crest, left, right))
        rows = [0.0, 0.02] + [0.02 + 0.98 * (i / (nv - 1)) ** 1.2 for i in range(1, nv)]
        for foot in feet:
            def fn(u, v):
                i, t = round(u * nu), rows[round(v * nv)]
                c, f = C[i], foot[i]
                q = 1 - (1 - t) ** 1.30                              # hollow toward its foot
                return (c[0] + (f[0] - c[0]) * t, c[1] + (f[1] - c[1]) * q, c[2] + (f[2] - c[2]) * t)
            heap(fn, nu, nv, True)

    def smooth(pts, n=8):
        """A soft line through points in the room."""
        out = []
        for i in range(len(pts) - 1):
            a, b, c, d = (Vector(pts[max(0, min(len(pts) - 1, i + j))]) for j in (-1, 0, 1, 2))
            for k in range(n):
                t = k / n
                out.append(tuple(0.5 * ((2 * b) + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3)))
        return out + [tuple(pts[-1])]

    def desert():
        G = GROUND - 0.12
        z1 = POOL[2]
        low = G - 0.8                                                # every dune's foot lies under the sand between them
        swell = lambda x, z: 0.5 * math.sin(x * 0.21 + z * 0.13) * math.sin(z * 0.24 + 1.0) + 0.35 * math.sin(x * 0.09 - z * 0.11)
        heap(lambda u, v: (-88 + 176 * u, G + (0.25 + swell(-88 + 176 * u, z1 - 40 * v)) * min(1.0, 3 * v) - 0.05, z1 + 0.5 - 40 * v), 44, 14)
        for s in (-1, 1):
            heap(lambda u, v: (s * (19.6 + 50 * u), G + 0.1 + (0.5 + swell(s * 50 * u, -43 * v)) * min(1.0, 2.5 * u) * 1.2, -11 + (z1 + 11.6) * v), 14, 10)
        ln = lambda *q: [(x, low if y is None else y, z) for x, y, z in q]
        # the last ridge: the caravan's road
        far = [(-86, 6.4, -78.0), (-68, 5.2, -78.4), (-52, 5.8, -79), (-38, 4.75, -78.5), (-27, 5.25, -78.4), (-17, 4.45, -78.8), (-8, 4.95, -78.2), (2, 4.5, -78.6), (13, 5.1, -78.4), (24, 4.7, -78.8), (40, 5.6, -78.5), (60, 5.1, -79), (86, 6.6, -78.0)]
        dune(far, [(x, low, z - 6) for x, _, z in far], [(x + 5, low, z + 16) for x, _, z in far], 60, 5)
        # the great one: its crest winds toward you like an S
        dune([(27.0, 5.4, -76.5), (17.5, 6.5, -74), (9.5, 5.65, -71), (2.8, 4.55, -67), (-2.4, 3.3, -61.5), (-3.2, 2.0, -56), (-0.2, 0.5, -50.5), (2.2, -1.0, -46.6), (2.0, low, -43.4)],
             ln((14.0, None, -82), (3.0, None, -80), (-7.0, None, -76), (-13.5, None, -70), (-14.5, None, -62), (-12.0, None, -55), (-7.5, None, -49.5), (-3.0, None, -45.6), (-0.6, None, -43.2)),
             ln((33.0, None, -68), (25.0, None, -65), (18.5, None, -61), (13.0, None, -57), (9.6, None, -53.5), (9.4, None, -50), (9.4, None, -47), (7.4, None, -44.8), (3.8, None, -43.2)), 34, 8)
        # one on either side of it
        dune([(-46, 9.8, -76), (-33, 8.2, -72), (-21, 6.0, -67), (-13.0, 3.7, -61), (-9.6, 1.1, -54.5), (-9.4, low, -47.5)],
             ln((-60, None, -69), (-48, None, -62), (-35, None, -57), (-25, None, -52), (-18.5, None, -48.5), (-12.0, None, -46.5)),
             ln((-34, None, -82), (-23, None, -78), (-11, None, -72), (-5.0, None, -64), (-4.2, None, -56), (-6.8, None, -47.5)), 28, 8)
        dune([(50, 10.2, -74), (38, 9.0, -69), (28, 6.8, -63), (20.6, 4.0, -57), (15.6, 1.2, -51.0), (13.6, low, -46)],
             ln((36, None, -82), (25, None, -77), (17, None, -70), (12, None, -62), (10.4, None, -54), (11.0, None, -46.4)),
             ln((64, None, -67), (52, None, -60), (40, None, -54), (30, None, -49.5), (22.4, None, -46.4), (16.0, None, -44.6)), 28, 8)
        # high ones that close the desert on both sides, a lower one before each
        for s in (-1, 1):
            c = [(s * 60, 11.6, -78), (s * 66, 10.8, -65), (s * 58, 9.4, -55), (s * 60, 7.4, -46), (s * 50, 5.4, -38), (s * 50, 2.6, -29), (s * 41, low, -20)]
            a, b = ln((s * 40, None, -74), (s * 42, None, -60), (s * 38, None, -47), (s * 32, None, -36), (s * 33, None, -21)), ln((s * 90, None, -76), (s * 92, None, -58), (s * 84, None, -40), (s * 68, None, -24), (s * 50, None, -12))
            dune(c, *((b, a) if s > 0 else (a, b)), 26, 8)
            c = [(s * 47, 4.6, -56), (s * 38, 4.1, -50), (s * 32, 2.9, -42), (s * 31, 1.0, -34), (s * 34, low, -27)]
            a, b = ln((s * 40, None, -62), (s * 29, None, -55), (s * 24, None, -45), (s * 25, None, -35), (s * 30, None, -26)), ln((s * 60, None, -50), (s * 52, None, -42), (s * 45, None, -35), (s * 41, None, -29), (s * 38, None, -25))
            dune(c, *((b, a) if s > 0 else (a, b)), 22, 7)

    def city():
        """The towers of Dubai a long way off, their feet lost in the haze."""
        D = 101.0                                                    # from where you look at Home
        z = HOME.z - D
        ramp = ((0.0, '#f0b487'), (0.5, '#dc9a82'), (1.1, '#bf7f86'), (2.0, '#99698a'), (3.8, '#7a5788'))

        def hue(e):
            for (a, p), (b, q) in zip(ramp, ramp[1:]):
                if e <= b:
                    t = max(0.0, (e - a) / (b - a))
                    return tuple(int(p[i:i + 2], 16) / 255 + (int(q[i:i + 2], 16) - int(p[i:i + 2], 16)) / 255 * t for i in (1, 3, 5))
            return tuple(int(ramp[-1][1][i:i + 2], 16) / 255 for i in (1, 3, 5))

        def put(az, e):
            return (D * math.tan(math.radians(az)), HOME.y + D * math.tan(math.radians(e)), z)

        def slice_(c, x0, x1, y0, x2, x3, y1):
            """A piece of a tower about `c`, between two heights, cut into strips that take their colour from the haze."""
            n = max(1, math.ceil((y1 - y0) / 0.3))
            for i in range(n):
                p, q = i / n, (i + 1) / n
                l = lambda a, b, t: a + (b - a) * t
                P.poly(M('glow', hue(l(y0, y1, (p + q) / 2)), emit=0.94), F, [put(c + l(x0, x2, p), l(y0, y1, p)), put(c + l(x1, x3, p), l(y0, y1, p)), put(c + l(x1, x3, q), l(y0, y1, q)), put(c + l(x0, x2, q), l(y0, y1, q))], (0, 0, 1))

        def box(c, w, h, y=0.2):
            slice_(c, -w, w, y, -w, w, h)
        # the tallest of all, narrower at every step
        c = -6.55
        steps = [(0.20, 0.17, 0.75), (0.17, 0.17, 1.15), (0.17, 0.13, 1.5), (0.13, 0.13, 1.85), (0.13, 0.09, 2.15), (0.09, 0.09, 2.45), (0.09, 0.055, 2.72), (0.055, 0.055, 2.95), (0.03, 0.03, 3.25), (0.014, 0.014, 3.75)]
        y = 0.2
        for l_, r_, h in steps:
            slice_(c, -l_, r_, y, -l_, r_, h)
            y = h
        # two towers with slanting tops, one that twists, a frame, a sail by the sea, and their neighbours
        for x, w, h, s in ((-5.55, 0.10, 1.35, 1), (-5.25, 0.10, 1.12, -1)):
            box(x, w, h)
            slice_(x, -w, w, h, -w if s < 0 else w - 0.01, -w + 0.01 if s < 0 else w, h + 0.34)
        for i in range(6):
            t = i / 6
            slice_(-7.62 + 0.05 * math.sin(t * 3.0), -0.09 - 0.02 * math.cos(t * 6), 0.09 + 0.02 * math.cos(t * 6), 0.2 + 1.3 * t, -0.09 - 0.02 * math.cos(t * 6 + 1), 0.09 + 0.02 * math.cos(t * 6 + 1), 0.2 + 1.3 * (t + 1 / 6))
        for x in (-4.62, -4.22):
            slice_(x, -0.03, 0.03, 0.2, -0.03, 0.03, 0.92)
        slice_(-4.42, -0.23, 0.23, 0.92, -0.23, 0.23, 1.0)
        for i in range(7):                                           # the sail
            t0, t1 = i / 7, (i + 1) / 7
            b = lambda t: 0.30 * math.sqrt(max(0.0, 1 - t ** 1.7))
            slice_(-9.35, -0.02, b(t0), 0.2 + 1.05 * t0, -0.02, b(t1), 0.2 + 1.05 * t1)
        slice_(-9.35, -0.012, 0.012, 1.25, -0.006, 0.006, 1.55)
        for x, w, h in ((-8.55, 0.10, 0.78), (-8.28, 0.07, 1.02), (-8.02, 0.11, 0.70), (-7.30, 0.08, 1.12), (-7.08, 0.10, 0.88), (-6.12, 0.09, 1.02), (-5.86, 0.08, 0.80), (-4.95, 0.09, 0.86), (-3.95, 0.08, 0.62), (-3.72, 0.10, 0.74), (-3.42, 0.07, 0.55), (-10.1, 0.12, 0.5), (-10.6, 0.09, 0.66), (-11.1, 0.12, 0.45), (-11.8, 0.10, 0.6)):
            box(x, w, h)
            if w < 0.09:
                slice_(x, -0.012, 0.012, h, -0.004, 0.004, h + 0.28)
        lights = []
        for i in range(70):                                          # the first windows
            x = -11.8 + 8.6 * ((i * 0.61803) % 1.0)
            near = min((abs(x - q), w, h, q) for q, w, h in ((-6.55, 0.15, 1.7), (-5.55, 0.09, 1.3), (-5.25, 0.09, 1.05), (-7.62, 0.08, 1.4), (-8.28, 0.06, 0.95), (-7.30, 0.07, 1.05), (-7.08, 0.09, 0.8), (-6.12, 0.08, 0.95), (-4.95, 0.08, 0.8), (-8.55, 0.09, 0.72), (-9.25, 0.12, 0.9), (-3.72, 0.09, 0.66)))
            _, w, h, q = near
            lights.append((q + w * (2 * ((i * 0.37) % 1.0) - 1) * 0.85, 0.55 + (h - 0.6) * ((i * 0.7548) % 1.0)))
        for x, y in lights:
            a, b = put(x, y), put(x + 0.022, y + 0.030)
            P.poly(M('glow', '#ffdf9a', emit=1.5), F, [(a[0], a[1], z + 0.05), (b[0], a[1], z + 0.05), (b[0], b[1], z + 0.05), (a[0], b[1], z + 0.05)], (0, 0, 1))
        # the sun as it touches the sand, and a young moon
        def disc(az, el, r, color, k, cut=None, n=36):
            o = Vector(put(az, el)) + Vector((0, 0, -0.6))
            s = D * math.tan(math.radians(r))
            if cut is None:
                P.poly(M('glow', color, emit=k), F, [o + Vector((s * math.cos(a), s * math.sin(a), 0)) for a in (2 * math.pi * i / n for i in range(n))], (0, 0, 1))
                return
            # a crescent: the edge of the disc on one side, a flatter curve on the other
            t0 = math.radians(cut)
            for i in range(12):
                a, b = (t0 - math.pi / 2 + math.pi * j / 12 for j in (i, i + 1))
                e = lambda t, f: o + Vector((math.cos(t0), math.sin(t0), 0)) * s * math.cos(t - t0) * f + Vector((-math.sin(t0), math.cos(t0), 0)) * s * math.sin(t - t0)
                P.poly(M('glow', color, emit=k), F, [e(a, 0.62), e(a, 1.0), e(b, 1.0), e(b, 0.62)], (0, 0, 1))
        disc(AZ, EL, 0.95, '#fff3c8', 1.25)
        disc(-7.4, 6.5, 0.62, '#fff4da', 1.0, -42)

    def sky():
        r, wide, foot_, top = SKY
        n = 24
        for i in range(n):
            a, b = (-wide + 2 * wide * j / n for j in (i, i + 1))
            pa, pb = ((r * math.sin(math.radians(t)), -r * math.cos(math.radians(t))) for t in (a, b))
            u0, u1 = i / n, (i + 1) / n
            P.poly(M('view', emit=1.0), F, [(pa[0], foot_, pa[1]), (pb[0], foot_, pb[1]), (pb[0], top, pb[1]), (pa[0], top, pa[1])], (-(pa[0] + pb[0]), 0, -(pa[1] + pb[1])), [(u0, 0), (u1, 0), (u1, 1), (u0, 1)])

    def passing():
        """What moves out there: seven camels and their guide along the ridge, a falcon circling."""
        k = 3.0 / 170
        w, h = 1240 * k, 270 * k
        with R.moving(kind='pass', along=(112, 0, 0), go=96, beat=126, wait=94):
            pic(P, F.at(-56, 4.40, -79.4), 'caravan', -w / 2, w / 2, 0.0, h, 0.0, 0.9, slot='paint', nrm=(0, 0.5, 1))
        at = (-3.0, 13.4, -58.0)
        with R.moving(kind='spin', at=at, axis=(0, 1, 0), beat=34):
            T = F.at(at[0] + 9.5, at[1], at[2], yaw=math.pi / 2, pitch=-0.95)
            pic(P, T, 'glide', -1.55, 1.55, -0.62, 0.62, 0.0, 0.9, True, slot='paint', nrm=(0, 0, 1))
        pic(P, F.at(-27.0, GROUND + 0.2, -50.0, yaw=0.40), 'camp', -11, 11, -0.2, 4.45, 0.0, 0.9, slot='paint', nrm=(0, 0.4, 1))
        R.lamp(F, (-26.0, 0.4, -46.5), '#ff9a4c', 260, 0.5, True)
        R.halo(F, (-26.6, -1.0, -49.0), 5.0, '#ff8a3c', 0.8)

    # ---------------------------------------------------------------- light

    def evening():
        turn = lambda az, el: Vector((-math.sin(math.radians(az)) * math.cos(math.radians(el)), -math.sin(math.radians(el)), math.cos(math.radians(az)) * math.cos(math.radians(el))))
        high, low = turn(19.0, 14.0), turn(13.0, 5.4)
        R.sun(high, '#ffc07c', 7.0, 0.2)                            # the sun on the floor, through the screens
        R.sun(low, '#ff9c56', 2.3, 0.45)                              # and lower, on the walls behind you
        V = wall(0)
        R.area(V, (0, 3.6, -0.3), (0, 2.0, 12), '#ffb890', 900, 9.0, 8.4)
        for k in (1, 7):
            R.area(wall(k), (0, 3.6, -0.3), (0, 1.8, 12), '#ffab86', 420, 8.6, 7.6)
        R.area(F, (0, 26, -32), (0, 0, -32), '#c890a0', 5200, 60, 30)
        R.lamp(F, (0, 9.0, 1.0), '#ffd9a8', 520, 2.4)
        # the haze round the sun
        o = HOME + Vector((math.tan(math.radians(AZ)), math.tan(math.radians(EL)), -1.0)) * 91.0
        R.halo(F, tuple(o), 46.0, '#4a2208', 0.0)
        R.halo(F, tuple(o), 17.0, '#7a3f14', 0.0)
        to = high * 21.0
        for k, x0, w, n in ((7, -1.72, 3.44, 1), (0, -4.6, 9.2, 1)):
            R.shaft(wall(k), (x0, SILL + 0.2, -0.5), (w, 0, 0), (0, 4.1 if k else 7.0, 0), tuple(to), 0.34 if k else 0.20, '#ffc488')

    def stars():
        """The lantern over the table throws stars on the walls: a point of light inside a pierced ball that nobody sees."""
        o, r = (0.0, 6.1, 0.0), 0.75
        rows = 13
        for j in range(rows):
            e0, e1 = (math.radians(-34 + 114 * q / rows) for q in (j, j + 1))
            em = (e0 + e1) / 2
            n = max(5, round(2 * math.pi * math.cos(em) / (e1 - e0)))
            on = lambda a, e: (o[0] + r * math.cos(e) * math.sin(a), o[1] + r * math.sin(e), o[2] + r * math.cos(e) * math.cos(a))
            for i in range(n):
                a0, a1 = (2 * math.pi * (i + (j % 2) * 0.5 + q) / n for q in (0, 1))
                am = (a0 + a1) / 2
                ha, he = (a1 - a0) / 2, (e1 - e0) / 2
                k = 0.50 if (i + j) % 2 else 0.34
                hole, edge = [], []
                for q in range(16):
                    t = 2 * math.pi * q / 16
                    c, s = math.cos(t), math.sin(t)
                    f = k * (1.0 if q % 2 == 0 else 0.7654)
                    hole.append((am + ha * f * c, em + he * f * s))
                    g = 1 / max(abs(c), abs(s))
                    edge.append((am + ha * g * c, em + he * g * s))
                for q in range(16):
                    p = (q + 1) % 16
                    R.gel(F, [on(*hole[q]), on(*edge[q]), on(*edge[p]), on(*hole[p])], '#000000')
        # closed below, where the table is
        R.gel(F, [(o[0] + r * math.cos(math.radians(-34)) * math.sin(2 * math.pi * i / 24), o[1] + r * math.sin(math.radians(-34)), o[2] + r * math.cos(math.radians(-34)) * math.cos(2 * math.pi * i / 24)) for i in range(24)], '#000000')
        R.lamp(F, o, '#ffc27a', 4200, 0.004)

    front()
    screens(1)
    screens(7)
    alcove()
    music()
    doors()
    scent()
    fountain()
    corners()
    dome()
    with R.moving(kind='far'):
        terrace()
        desert()
        city()
        sky()
    passing()
    evening()
    stars()
    return dict(room=R, sheets=dict(art='dubai-art', view='dubai-view'), floor=('#bda583', '#bda583', 0), pendant=('#ffcb90', 560), exposure=0.86, balance=(1.0, 1.0, 1.05), fire='#ff9340',
                shell=(19.0, FLOOR_Y, 11.9), sky=(SKY[0], round(math.radians(SKY[1]), 4), *SKY[2:]), reach=130)
