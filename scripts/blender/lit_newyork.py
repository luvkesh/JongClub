"""The Manhattan loft at eight minutes to midnight (see lit_rooms.py): the floor of an old tile works, high above the roofs.
Before you stand three great steel windows with the lit towers behind them. The maker's sign has stayed on the bricks to your
left, over a leather sofa and the records; to your right are a coffee bar under a street's name in mosaic and a wall of
shelves; behind you the goods lift, a great canvas and the iron stair to the roof.
"""
import math

from mathutils import Vector

import newyork_art as art_
from arches import offset
from lit_kit import FLOOR_Y, M, X
from lit_parts import fluted, petals, pictures, pillow
from lit_rooms import BRASS, IRON, Room, bench, round_, side
from lit_set import curve

A = 18.0                                        # how far each wall stands from the table
DEEP = 1.15                                     # how thick the walls are
SILL, SPRING, RISE, HW = -0.3, 8.5, 1.3, 4.7    # a window: its sill, where its arch begins, how far that rises, half its width
RAD = (HW * HW + RISE * RISE) / (2 * RISE)
ARC = SPRING + RISE - RAD                       # the middle of the arch's circle
BAYS = (-11.0, 0.0, 11.0)
PANE = -0.72                                    # where the glass is, behind the face of the wall
TRUSS, JOIST, DECK = 10.9, 11.9, 12.65          # undersides of the girders, of the joists and of the planks over them
HOME = Vector((0.0, 3.7, 16.0))                 # where you look from at Home
MIRROR = 2 * (PANE - A)                         # a lamp at z is seen in the panes at MIRROR - z
PLACES = {**art_.layout()[2], **art_.layout(art_.SHINE)[2]}
SKY = art_.SKY
pic = pictures(PLACES)

BRICK = M('brick', '#cacdd2', 1.0)
LIME = M('brick', '#e4ddce', 0.9, 1.0)             # bricks once whitewashed (`metal` says so, see litRoom.ts): it has worn off where people pass
STONE = M('plaster', '#94948f', 0.85)
STEEL = M('plain', '#242528', 0.42)             # blackened
GIRDER = M('plain', '#6c6e62', 0.60)           # the grey-green every factory was painted
ZINC = M('plain', '#a9adae', 0.36, 1.0)
CHROME = M('plain', '#dfe1e2', 0.14, 1.0)
COPPER = M('plain', '#c8794c', 0.24, 1.0)
SILVER = M('plain', '#a2a3a0', 0.40)            # radiators under aluminium paint
GREEN = M('plain', '#1c3b32', 0.30)             # columns and the bar, in the green of the old stations
JOISTS = M('timber', '#7c573c', 0.8)
DECKING = M('timber', '#8f6949', 0.85)
PLANK = M('timber', '#a0714a', 0.7)
BLOCK = M('timber', '#d9a168', 0.42)            # the bar's butcher block
CRATE = M('timber', '#c29566', 0.9)
COGNAC = M('leather', '#fff0bc', 0.9)
GLAZE = M('glaze', '#f3f0e6', 1.0)
BLACK = M('plain', '#141314', 0.35)
WHITE = M('plain', '#f0ece2', 0.25)
CREAM = M('plain', '#e9dfc8', 0.5)
RED = M('plain', '#a5261c', 0.32)
LEAFY = M('leaf', '#2c5a2a', 0.45)
SOIL = M('plain', '#1b130d', 1.0)
AMBER = '#ffb25c'                               # a filament's light
WINDOW = M('glass', '#cfe0dc', 0.05, emit=0.02)
FLASK = M('glass', '#eaf4f0', 0.04, emit=0.05)


def top(x):
    """The height of a window's arch `x` from its middle."""
    return ARC + math.sqrt(max(0.0, RAD * RAD - x * x))


def arch(cx, n=16):
    """A window's outline: from its left foot, up over the flat arch and down again."""
    t = math.asin(HW / RAD)
    return [(cx - HW, SILL)] + [(cx + RAD * math.sin(-t + 2 * t * i / n), ARC + RAD * math.cos(-t + 2 * t * i / n)) for i in range(n + 1)] + [(cx + HW, SILL)]


def rect(x0, x1, y0, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def newyork(seed=43):
    R = Room(seed)
    S, P, rnd = R.S, R.P, R.rnd
    F = X()
    glow = lambda c, k=1.0: M('glow', c, emit=k)
    front, left, back, right = (side(k, A) for k in (0, 2, 4, 6))

    def shine(B, V, name, *a, emit=1.0, **kw):
        """A picture that is lit from behind."""
        pic(B, V, name, *a, slot='view', emit=emit, **kw)

    def disc(V, name, x, y, r, z=0.0, rough=0.6, n=30, share=1.0, m=None):
        """A round picture on something small, or the middle `share` of it."""
        u0, v0, u1, v1 = PLACES[name]
        a = [2 * math.pi * i / n for i in range(n)]
        uv = [((u0 + u1) / 2 + (u1 - u0) / 2 * share * 0.985 * math.cos(t), (v0 + v1) / 2 + (v1 - v0) / 2 * share * 0.985 * math.sin(t)) for t in a]
        P.poly(m or M('art', rough=rough), V, [(x + r * math.cos(t), y + r * math.sin(t), z) for t in a], (0, 0, 1), uv)

    # ---------------------------------------------------------------- lamps

    def bulb(V, x, y, z, k=1.6, cord=0.0, power=0.0, near=False, halo=1.0):
        """A filament bulb hanging cap up at (x, y, z), with `cord` of its cloth flex above it."""
        T = V.at(x, y, z, scale=k)
        s = 14 if near else 10
        P.lathe(BRASS, T, [(0.052, -0.10), (0.066, -0.09), (0.070, 0.0), (0.066, 0.08), (0.03, 0.11), (0.0, 0.115)], seg=s)
        P.lathe(M('glass', '#ffc27a', 0.04, emit=0.18), T, [(0.0, -0.560), (0.055, -0.548), (0.118, -0.500), (0.152, -0.420), (0.150, -0.345), (0.118, -0.245), (0.078, -0.155), (0.055, -0.095)], seg=s, hard=80)
        n = 5 if near else 3
        for i in range(n):                                             # the filament goes up and down between its hooks
            a, b = (2 * math.pi * (i + q) / n for q in (0.0, 0.42))
            P.tube(glow('#ff9e3a', 5.0), T, [(0.034 * math.cos(a), -0.42, 0.034 * math.sin(a)), (0.050 * math.cos(a), -0.23, 0.050 * math.sin(a))], 0.0085 if near else 0.013, 4 if near else 3)
        if near:
            P.tube(FLASK, T, [(0, -0.44, 0), (0, -0.10, 0)], 0.014, 5)
        if cord:
            P.tube(BLACK, V, [(x, y + 0.1 * k, z), (x, y + cord, z)], 0.020, 4)
        if halo:
            R.halo(T, (0, -0.34, 0), 1.35 * halo, '#ff9c44', 0.0)
        if power:
            R.lamp(T, (0, -0.34, 0), AMBER, power, 0.10)

    def dome(V, x, y, z, r=0.62, m=GREEN, cord=2.0, power=60, lit=3.0):
        """An enamelled works shade, white inside, its rim at `y`."""
        out = [(1.0, 0.0), (0.985, 0.06), (0.86, 0.26), (0.60, 0.45), (0.30, 0.56), (0.17, 0.60), (0.16, 0.86), (0.10, 0.92), (0.0, 0.93)]
        P.lathe(m, V, out, x, y, z, 24, r)
        P.lathe(M('plain', '#fff4dc', 0.3), V, [(a * 0.975, b - 0.012) for a, b in out[:5]][::-1] + [], x, y, z, 24, r)
        P.lathe(glow('#fff0d0', lit), V, [(0.0, 0.10), (0.20, 0.13), (0.26, 0.28), (0.16, 0.46)], x, y, z, 14, r, 80)
        P.tube(BLACK, V, [(x, y + 0.9 * r, z), (x, y + 0.9 * r + cord, z)], 0.020, 4)
        R.halo(V, (x, y - 0.02, z), 2.0 * r, '#ffb868', 0.0)
        if power:
            R.lamp(V, (x, y - 0.16, z), '#ffcf98', power, 0.24 * r)

    def cage(V, x, y, z=0.0, power=30):
        """A bulkhead lamp on the wall behind its wire cage."""
        T = V.at(x, y, z, pitch=math.pi / 2)
        P.lathe(STEEL, T, [(0.30, 0.0), (0.30, 0.05), (0.24, 0.10), (0.20, 0.12)], seg=16)
        P.lathe(glow('#ffdca4', 2.6), T, [(0.18, 0.12), (0.19, 0.24), (0.16, 0.40), (0.09, 0.50), (0.0, 0.53)], seg=14, hard=80)
        for i in range(4):
            a = math.pi * i / 4
            q = [(0.23 * math.cos(a) * c, h, 0.23 * math.sin(a) * c) for c, h in ((1, 0.10), (1, 0.34), (0.72, 0.52), (0, 0.60), (-0.72, 0.52), (-1, 0.34), (-1, 0.10))]
            P.tube(STEEL, T, q, 0.013, 4)
        P.tube(STEEL, T, [(0.235 * math.cos(2 * math.pi * i / 14), 0.30, 0.235 * math.sin(2 * math.pi * i / 14)) for i in range(14)], 0.013, 4, closed=True)
        R.halo(T, (0, 0.4, 0), 1.7, '#ffb060', 0.0)
        R.lamp(T, (0, 0.85, 0), '#ffc686', power, 0.14)

    # ---------------------------------------------------------------- masonry, windows, ceiling

    def windows():
        """The wall you face: bricks, three flat arches of bricks on end, and the steel in them."""
        V = front
        S.face(BRICK, V, rect(-A, A, FLOOR_Y, DECK), 0.0, [arch(c) for c in BAYS])
        for cx in BAYS:
            o = arch(cx)
            c, j, at = S.chart(), S.jit(), 0.0
            for i, (a, b) in enumerate(zip(o, o[1:])):                    # inside the opening: level courses up the sides, over the arch bricks on end
                ln = math.dist(a, b)
                if 0 < i < len(o) - 2:
                    n = [(cx - q[0], ARC - q[1], 0.0) for q in (a, b)]
                else:
                    n = [(1.0 if i == 0 else -1.0, 0.0, 0.0)] * 2
                uv = [(0, at), (0, at + ln), (DEEP, at + ln), (DEEP, at)]
                S.poly(BRICK, V, [(*a, 0.0), (*b, 0.0), (*b, -DEEP), (*a, -DEEP)], [n[0], n[1], n[1], n[0]], [(u + j[0], v + j[1]) for u, v in uv], c, uv)
                at += ln
            ring_ = [(cx + (RAD + 0.72) * (p[0] - cx) / RAD, ARC + (RAD + 0.72) * (p[1] - ARC) / RAD) for p in o[1:-1]]
            c, j, at = S.chart(), S.jit(), 0.0
            bold = BRICK.stain((0.90, 0.82, 0.80))
            for a, b, p, q in zip(o[1:-1], o[2:-1], ring_, ring_[1:]):    # the arch itself stands a little proud
                ln = math.dist(a, b) * (1 + 0.36 / RAD)
                uv = [(0, at), (0, at + ln), (0.72, at + ln), (0.72, at)]
                S.poly(bold, V, [(*a, 0.035), (*b, 0.035), (*q, 0.035), (*p, 0.035)], (0, 0, 1), [(u + j[0], v + j[1]) for u, v in uv], c, uv)
                P.poly(bold, V, [(*p, 0.035), (*q, 0.035), (*q, 0.0), (*p, 0.0)], (0, 1, 0))
                at += ln
            S.block(STONE, V, cx - HW - 0.34, cx + HW + 0.34, SILL - 0.24, SILL, -DEEP, 0.26, 0.04, 'x', 'z-')
            steel(cx, tipped=cx != 0)
            radiator(cx)

    def steel(cx, tipped=False):
        """The steel of one window. Every pane is its own old glass and hangs a hair out of true, so each shows the lamps in a
        place of its own."""
        V = front.at(cx, 0, 0)
        n, m = 6, 6
        xs = [-HW + 2 * HW * i / n for i in range(n + 1)]
        ys = [SILL + (SPRING - SILL) * j / m for j in range(m + 1)]
        z = PANE
        o = [(p[0] - cx, p[1]) for p in arch(cx)]
        q = offset(o, -0.13)
        for a, b, c, d in zip(o, o[1:], q, q[1:]):                        # the frame against the bricks
            P.poly(STEEL, V, [(*a, z + 0.12), (*b, z + 0.12), (*d, z + 0.12), (*c, z + 0.12)], (0, 0, 1))
            P.poly(STEEL, V, [(*c, z + 0.12), (*d, z + 0.12), (*d, z - 0.02), (*c, z - 0.02)], (cx * 0 - (c[0] + d[0]) / 2, 4.0 - (c[1] + d[1]) / 2, 0))
        P.block(STEEL, V, -HW, HW, SILL, SILL + 0.13, z - 0.02, z + 0.12, 0, 'x', 'z-y-')
        stout = lambda k, of: 0.085 if k in of else 0.034
        inside = lambda i, j: tipped and 2 <= i < 4 and 3 <= j < 5         # the part that tips
        for i in range(1, n):
            w = stout(i, (2, 4))
            d = 0.16 if w > 0.05 else 0.08
            for j in range(m + 1):
                if i == 3 and inside(i, j):
                    continue
                y1 = ys[j + 1] if j < m else top(xs[i]) - 0.10
                P.block(STEEL, V, xs[i] - w, xs[i] + w, ys[j], y1, z - 0.02, z + d, 0, 'y', 'z-y-y+')
        for j in range(1, m + 1):
            w = stout(j, (3, 5))
            d = 0.15 if w > 0.05 else 0.075
            for i in range(n):
                if j == 4 and inside(i, j):
                    continue
                P.block(STEEL, V, xs[i], xs[i + 1], ys[j] - w, ys[j] + w, z - 0.02, z + d, 0, 'x', 'z-x-x+')
        tilt = lambda k=0.011: (rnd.uniform(-k, k), rnd.uniform(-k, k), 1.0)
        for i in range(n):
            for j in range(m):
                if not inside(i, j):
                    P.poly(WINDOW, V, [(xs[i], ys[j], z), (xs[i + 1], ys[j], z), (xs[i + 1], ys[j + 1], z), (xs[i], ys[j + 1], z)], tilt())
            arc = [(xs[i] + (xs[i + 1] - xs[i]) * k / 3, top(xs[i] + (xs[i + 1] - xs[i]) * k / 3) - 0.10, z) for k in range(4)]
            P.poly(WINDOW, V, [(xs[i], SPRING, z), (xs[i + 1], SPRING, z)] + arc[::-1], tilt())
        if tipped:                                                       # it turns about its middle: head in, foot out
            x0, x1, y0, y1 = xs[2] + 0.09, xs[4] - 0.09, ys[3] + 0.09, ys[5] - 0.09
            h = (y1 - y0) / 2
            U = V.at(0, (y0 + y1) / 2, z + 0.02, pitch=0.42)
            for a, b, c, d in ((x0, x1, -h, -h + 0.10), (x0, x1, h - 0.10, h), (x0, x0 + 0.10, -h, h), (x1 - 0.10, x1, -h, h), (-0.034, 0.034, -h, h), (x0, x1, -0.034, 0.034)):
                P.block(STEEL, U, a, b, c, d, -0.04, 0.05, 0, None, 'z-')
            for a, b, c, d in ((x0, 0, -h, 0), (0, x1, -h, 0), (x0, 0, 0, h), (0, x1, 0, h)):
                P.poly(WINDOW, U, [(a, c, 0), (b, c, 0), (b, d, 0), (a, d, 0)], tilt())
            P.tube(BRASS, V, [(0.25, y1 - 0.2, z + 0.5), (0.25, SILL + 1.0, z + 0.34)], 0.014, 4)

    def radiator(cx):
        """Cast iron under the sill, painted silver every few years."""
        V = front.at(cx, 0, 0)
        w, n = 6.0, 22
        for i in range(n):
            x = -w / 2 + w * (i + 0.5) / n
            P.block(SILVER, V, x - 0.105, x + 0.105, FLOOR_Y + 0.10, SILL - 0.34, 0.12, 0.46, 0.055, 'y', 'z-y-')
        for y in (FLOOR_Y + 0.24, SILL - 0.50):
            P.tube(SILVER, V, [(-w / 2 - 0.12, y, 0.30), (w / 2 + 0.12, y, 0.30)], 0.06, 6, caps=True)
        P.tube(SILVER, V, [(w / 2 + 0.05, FLOOR_Y + 0.24, 0.30), (w / 2 + 0.42, FLOOR_Y + 0.24, 0.30), (w / 2 + 0.42, FLOOR_Y, 0.30)], 0.045, 6)
        P.lathe(RED, V, [(0.0, 0.0), (0.13, 0.0), (0.14, 0.03), (0.13, 0.06), (0.0, 0.06)], w / 2 + 0.42, FLOOR_Y + 0.36, 0.30, 10)

    def frame():
        """What carries the roof: two riveted girders on iron columns, joists over them, planks on top, and an old hoist."""
        S.quad(DECKING.stain(1.0, dens=0.40), F, (-A, DECK, -A), (A, DECK, -A), (A, DECK, A), (-A, DECK, A), 'y', (0, -1, 0))
        for i in range(17):
            z = -17.0 + 2.125 * i
            for a, b, c, d, n in (((-A, JOIST, z - 0.17), (A, JOIST, z - 0.17), (A, JOIST, z + 0.17), (-A, JOIST, z + 0.17), (0, -1, 0)),
                                  ((-A, JOIST, z + 0.17), (A, JOIST, z + 0.17), (A, DECK, z + 0.17), (-A, DECK, z + 0.17), (0, 0, 1)),
                                  ((-A, JOIST, z - 0.17), (A, JOIST, z - 0.17), (A, DECK, z - 0.17), (-A, DECK, z - 0.17), (0, 0, -1))):
                S.quad(JOISTS.stain(rnd.uniform(0.86, 1.08), dens=0.42), F, a, b, c, d, 'x', n)

        def beam(x, y0, y1, w, step=2.0, rivets=True):
            n = round(2 * A / step)
            for i in range(n):
                a, b = -A + 2 * A * i / n, -A + 2 * A * (i + 1) / n
                P.quad(GIRDER, F, (x - w, y0, a), (x - w, y0, b), (x + w, y0, b), (x + w, y0, a), None, (0, -1, 0))
                for s in (-1, 1):
                    for u, c, d in ((w, y0, y0 + 0.09), (0.06, y0 + 0.09, y1 - 0.09), (w, y1 - 0.09, y1)):
                        P.quad(GIRDER, F, (x + s * u, c, a), (x + s * u, c, b), (x + s * u, d, b), (x + s * u, d, a), None, (s, 0, 0))
                    P.quad(GIRDER, F, (x + s * w, y1 - 0.09, a), (x + s * w, y1 - 0.09, b), (x + s * 0.06, y1 - 0.09, b), (x + s * 0.06, y1 - 0.09, a), None, (0, -1, 0))
                    if rivets and i % 2 == 0:
                        P.block(GIRDER, F, *sorted((x + s * 0.06, x + s * (w - 0.04))), y0 + 0.09, y1 - 0.09, a - 0.04, a + 0.04, 0, 'y', 'y-y+' + ('x-' if s > 0 else 'x+'))
                    if rivets:
                        for q in range(4):
                            z = a + (b - a) * (q + 0.5) / 4
                            stud(F, (x + s * (w - 0.12), y0, z), (0, -1, 0))
                            stud(F, (x + s * w, y0 + 0.30, z), (s, 0, 0), 0.06 - w)

        for x in (-5.5, 5.5):
            beam(x, TRUSS, JOIST, 0.40)
            for z in (-17.05, 17.05):
                T = F.at(x, 0, z)
                P.block(STEEL, T, -0.46, 0.46, FLOOR_Y, FLOOR_Y + 0.10, -0.46, 0.46, 0.02, 'x', 'y-')
                P.lathe(GREEN, T, [(0.40, 0.10), (0.42, 0.16), (0.36, 0.24), (0.33, 0.30), (0.33, 0.95), (0.36, 1.00), (0.36, 1.08), (0.29, 1.14)], 0, FLOOR_Y, 0, 16)
                fluted(P, GREEN, T, 0, 0, FLOOR_Y + 1.12, TRUSS - 1.42, 0.26, 0.21, 10, 3, 5)
                P.lathe(GREEN, T, [(0.21, 0.0), (0.28, 0.04), (0.28, 0.12), (0.21, 0.16), (0.21, 0.34), (0.26, 0.62), (0.38, 0.92), (0.40, 1.02)], 0, TRUSS - 1.44, 0, 16)
                petals(P, GREEN, T, 0, TRUSS - 1.10, 0, 0.22, 0.62, 8, 0.42, 1.15)
                P.block(GREEN, T, -0.50, 0.50, TRUSS - 0.42, TRUSS - 0.24, -0.50, 0.50, 0.03, 'x')
                P.block(STEEL, T, -0.40, 0.40, TRUSS - 0.24, TRUSS, -0.62, 0.62, 0.02, 'x', 'y+')
                s = -1 if z > 0 else 1                                   # a small floodlight on each capital looks up along the joists
                P.lathe(STEEL, T.at(0, TRUSS - 0.36, s * 0.66, pitch=s * 0.5), [(0.0, 0.0), (0.15, 0.0), (0.17, 0.05), (0.17, 0.24), (0.15, 0.24), (0.15, 0.20)], seg=14)
                P.lathe(glow('#ffe2b0', 3.0), T.at(0, TRUSS - 0.36, s * 0.66, pitch=s * 0.5), [(0.15, 0.20), (0.0, 0.20)], seg=14)
                for e in (-1.15, 1.15):
                    R.area(T, (e, TRUSS - 0.30, s * 1.00), (e * 2.2, DECK, s * 4.6), '#ffd2a0', 46, 0.4, 0.3)
        # the hoist's rail, and the hoist that has carried the lamp since the cases went out by lorry
        beam(0.0, JOIST - 0.55, JOIST, 0.24, 2.4, False)
        for s in (-1, 1):
            P.block(STEEL, F, *sorted((s * 0.27, s * 0.34)), JOIST - 0.98, JOIST - 0.16, -0.36, 0.36, 0.02, 'y')
            for z in (-0.2, 0.2):
                P.lathe(ZINC, F.at(s * 0.30, JOIST - 0.36, z, roll=-s * math.pi / 2), [(0.0, 0.0), (0.12, 0.0), (0.12, 0.08), (0.0, 0.08)], seg=12)
        P.block(M('plain', '#c8901e', 0.45), F, -0.34, 0.34, JOIST - 1.42, JOIST - 0.92, -0.28, 0.28, 0.05, 'x')
        P.tube(STEEL, F, [(0, JOIST - 1.42, 0), (0, 9.52, 0)], 0.034, 6)
        P.lathe(M('plain', '#c8901e', 0.45), F, [(0.0, 0.0), (0.13, 0.04), (0.17, 0.16), (0.15, 0.32), (0.05, 0.40), (0.0, 0.41)], 0, 9.40, 0, 12)

    def stud(V, p, n, dig=0.0):
        """The head of a rivet."""
        n = Vector(n)
        a = Vector((0, 1, 0)).cross(n) if abs(n.y) < 0.5 else Vector((1, 0, 0))
        b = n.cross(a)
        c = Vector(p) + n * dig
        r = 0.055
        ring_ = [c + (a * math.cos(t) + b * math.sin(t)) * r for t in (math.pi / 2 * i for i in range(4))]
        for i in range(4):
            q = ring_[i], ring_[(i + 1) % 4]
            P.poly(STEEL, V, [q[0], q[1], c + n * r * 0.75], [(q[0] - c) + n * r * 0.4, (q[1] - c) + n * r * 0.4, n])

    def pipes():
        """A spiral duct, and the sprinklers' red pipe."""
        T = F.at(-12.4, 10.75, -A, pitch=math.pi / 2)
        prof = []
        for i in range(24):
            prof += [(0.60, 1.5 * i), (0.60, 1.5 * i + 1.44), (0.625, 1.5 * i + 1.47)]
        P.lathe(ZINC, T, prof + [(0.60, 36.0)], seg=14, hard=20)
        for i in range(5):
            z = -13.5 + 6.75 * i
            P.block(ZINC, F.at(-12.4, 10.75, z, roll=-0.70), 0.50, 0.70, -0.22, 0.22, -0.62, 0.62, 0.02, 'z')
            for q in range(4):
                P.block(BLACK, F.at(-12.4, 10.75, z, roll=-0.70), 0.700, 0.712, -0.17 + 0.09 * q, -0.12 + 0.09 * q, -0.56, 0.56, 0, 'z', 'x-')
            P.tube(STEEL, F, [(-12.4, 11.35, z + 3.0), (-12.4, DECK, z + 3.0)], 0.02, 4)
        n = 12
        for i in range(n):
            a, b = (-A + 2 * A * q / n for q in (i, i + 1))
            P.tube(RED, F, [(11.6, 11.45, a), (11.6, 11.45, b)], 0.085, 8)
            if i % 2:
                P.lathe(BRASS, F, [(0.0, -0.36), (0.10, -0.355), (0.10, -0.34), (0.02, -0.33), (0.02, -0.24), (0.05, -0.2), (0.05, 0.0)], 11.6, 11.40, a, 8)

    # ---------------------------------------------------------------- plants, boxes, small things

    def fig_tree(T, h=7.4, n=54, look=(0.72, 0.0, 0.70)):
        """A fiddle-leaf fig as tall as the window, its leaves turned to the room."""
        look = Vector(look)
        P.lathe(M('plain', '#b9b2a4', 0.85), T, [(0.0, 0.0), (0.60, 0.0), (0.74, 0.10), (0.86, 1.10), (0.86, 1.24), (0.78, 1.24), (0.74, 1.08)], 0, FLOOR_Y, 0, 22)
        P.lathe(SOIL, T, [(0.0, 1.10), (0.76, 1.08)][::-1], 0, FLOOR_Y, 0, 14)
        bark = M('timber', '#5d4a3a', 0.95)
        stems = [curve([(0.05, FLOOR_Y + 1.0, 0.0), (0.22, FLOOR_Y + 2.6, 0.08), (0.02, FLOOR_Y + 4.6, 0.20), (0.24, FLOOR_Y + h, 0.12)], 14),
                 curve([(-0.10, FLOOR_Y + 1.0, 0.05), (-0.46, FLOOR_Y + 2.4, -0.10), (-0.52, FLOOR_Y + 3.9, 0.12), (-0.86, FLOOR_Y + h * 0.80, 0.20)], 12)]
        for q, r in zip(stems, (0.070, 0.055)):
            P.tube(bark, T, q, r, 6)
        for i in range(n):
            q = stems[i % 3 == 2]
            t = 0.36 + 0.64 * ((i * 0.618) % 1.0)
            k = t * (len(q) - 1)
            a = Vector(q[int(k)]).lerp(Vector(q[min(len(q) - 1, int(k) + 1)]), k % 1)
            az = i * 2.39996
            up = -0.05 + 1.05 * t ** 3 + rnd.uniform(-0.25, 0.25)
            size = rnd.uniform(0.86, 1.20)
            d = Vector((math.cos(az) * math.cos(up), math.sin(up), math.sin(az) * math.cos(up)))
            nn = Vector((0, 0.62, 0)) + look * 0.80 + Vector([rnd.uniform(-0.42, 0.42) for _ in range(3)])
            nn = (nn - d * nn.dot(d)).normalized()
            sd = d.cross(nn)
            w, ln = 0.52 * size, 1.34 * size
            u0, v0, u1, v1 = PLACES[f'fig{i % 2}']
            tone_ = rnd.uniform(0.78, 1.0)
            pts, uv, nr = [], [], []
            for s in range(4):                                            # a leaf bends over as it leaves the stem
                f = s / 3
                p = a + d * ln * f - Vector((0, 0.34 * size * f * f, 0)) + nn * 0.04
                for e in (-1, 1):
                    pts.append(p + sd * e * w * 0.5 + nn * (0.05 * abs(e)))
                    uv.append((u0 + (u1 - u0) * (0.5 + e * 0.5), v0 + (v1 - v0) * f))
                    nr.append(nn + d * (0.5 * f) + sd * e * 0.25)
            m = M('paint', (tone_, tone_, tone_ * 0.9), 0.42)
            for s in range(3):
                ix = (2 * s, 2 * s + 1, 2 * s + 3, 2 * s + 2)
                P.poly(m, T, [pts[k] for k in ix], [nr[k] for k in ix], [uv[k] for k in ix])
                P.poly(m, T, [pts[k] for k in ix[::-1]], [-nr[k] for k in ix[::-1]], [uv[k] for k in ix[::-1]])

    def monstera(T, k=1.0, n=13, pot=None):
        """A Swiss cheese plant."""
        P.lathe(pot or M('plain', '#a8542f', 0.8), T, [(0.0, 0.0), (0.44, 0.0), (0.60, 0.72), (0.66, 0.74), (0.66, 0.92), (0.58, 0.92), (0.56, 0.80)], 0, FLOOR_Y, 0, 18, k)
        P.lathe(SOIL, T, [(0.0, 0.82), (0.57, 0.80)][::-1], 0, FLOOR_Y, 0, 12, k)
        y0 = FLOOR_Y + 0.8 * k
        for i in range(n):
            az = i * 2.39996
            up = 0.55 + 0.75 * ((i * 0.618) % 1.0)
            ln = (0.9 + 1.0 * ((i * 0.38) % 1.0)) * k
            d = Vector((math.cos(az) * math.cos(up), math.sin(up), math.sin(az) * math.cos(up)))
            tip = Vector((0, y0, 0)) + d * ln
            P.tube(LEAFY, T, curve([(0.1 * math.cos(az), y0, 0.1 * math.sin(az)), tuple(Vector((0, y0, 0)) + d * ln * 0.6 + Vector((0, 0.12, 0))), tuple(tip)], 5), 0.018 * k, 4)
            s = rnd.uniform(0.80, 1.15) * k
            out = Vector((math.cos(az), 0, math.sin(az)))
            fall = (out * 0.82 - Vector((0, 0.57, 0))).normalized()
            sd = Vector((-math.sin(az), 0, math.cos(az)))
            nn = sd.cross(fall)
            nn = nn if nn.y > 0 else -nn
            u0, v0, u1, v1 = PLACES['monstera']
            g = rnd.uniform(0.80, 1.0)
            a, b = tip - fall * s * 0.18, tip + fall * s * 0.86
            q = [a - sd * s * 0.5, a + sd * s * 0.5, b + sd * s * 0.5, b - sd * s * 0.5]
            mid = [(a + b) / 2 - sd * s * 0.5 + nn * 0.02, (a + b) / 2 + sd * s * 0.5 + nn * 0.02]
            m = M('paint', (g, g, g), 0.35)
            for c, w in (([q[0], q[1], mid[1], mid[0]], (0, 0.5)), ([mid[0], mid[1], q[2], q[3]], (0.5, 1))):
                P.poly(m, T, c, [nn - sd * 0.3, nn + sd * 0.3, nn + sd * 0.3, nn - sd * 0.3], [(u0, v0 + (v1 - v0) * w[0]), (u1, v0 + (v1 - v0) * w[0]), (u1, v0 + (v1 - v0) * w[1]), (u0, v0 + (v1 - v0) * w[1])])

    def crate(T, w, h, d, y=FLOOR_Y, mark=True, m=CRATE):
        """A packing case with the maker's name on it."""
        m = m.stain(rnd.uniform(0.86, 1.05))
        c = S.face(m, T, rect(-w / 2, w / 2, y, y + h), d / 2)
        S.quad(m, T, (-w / 2, y + h, d / 2), (w / 2, y + h, d / 2), (w / 2, y + h, -d / 2), (-w / 2, y + h, -d / 2), 'x', (0, 1, 0))
        for s in (-1, 1):
            S.quad(m, T, (s * w / 2, y, d / 2), (s * w / 2, y, -d / 2), (s * w / 2, y + h, -d / 2), (s * w / 2, y + h, d / 2), 'x', (s, 0, 0))
        if mark:
            k = min(w * 0.72, (h - 0.24) * 1.55)
            R.paint(T, c, PLACES['stencil'], -k / 2, k / 2, y + h / 2 - k * 0.30, y + h / 2 + k * 0.30, d / 2)
        b = 0.13
        for a0, a1, b0, b1 in ((-w / 2, w / 2, y, y + b), (-w / 2, w / 2, y + h - b, y + h), (-w / 2, -w / 2 + b, y + b, y + h - b), (w / 2 - b, w / 2, y + b, y + h - b)):
            P.block(m.stain(0.92), T, a0, a1, b0, b1, d / 2, d / 2 + 0.05, 0.012, None, 'z-')
        for s in (-1, 1):
            for a0, a1, b0, b1 in ((-d / 2, d / 2 + 0.05, y, y + b), (-d / 2, d / 2 + 0.05, y + h - b, y + h)):
                P.block(m.stain(0.92), T, *sorted((s * w / 2, s * (w / 2 + 0.05))), b0, b1, a0, a1, 0.012, 'z', 'x-' if s > 0 else 'x+')

    def mug(T, x, y, z, m=WHITE, k=1.0, turn=0.6):
        P.lathe(m, T, [(0.0, 0.0), (0.085, 0.0), (0.098, 0.02), (0.102, 0.20), (0.094, 0.20), (0.088, 0.03)], x, y, z, 12, k)
        U = T.at(x, y + 0.10 * k, z, yaw=turn, scale=k)
        P.tube(m, U, curve([(0.095, 0.062, 0), (0.165, 0.05, 0), (0.165, -0.04, 0), (0.095, -0.05, 0)], 6), 0.017, 5)

    def jar(T, x, y, z, h, fill, k=1.0, lid=None):
        """A glass jar and what is in it."""
        P.lathe(M('plain', fill, 0.7), T, [(0.0, 0.02), (0.125, 0.02), (0.130, h * 0.66), (0.10, h * 0.72), (0.0, h * 0.74)], x, y, z, 12, k)
        P.lathe(FLASK, T, [(0.0, 0.0), (0.140, 0.004), (0.150, 0.03), (0.150, h * 0.80), (0.120, h * 0.90), (0.120, h)], x, y, z, 14, k, 60)
        P.lathe(lid or STEEL, T, [(0.126, h - 0.02), (0.130, h - 0.02), (0.130, h + 0.05), (0.12, h + 0.06), (0.0, h + 0.06)], x, y, z, 14, k)

    # ---------------------------------------------------------------- on your left: the sign, the sofa, the records

    def sign():
        V = left
        c = S.face(BRICK, V, rect(-A, A, FLOOR_Y, DECK), 0.0)
        x0, x1 = -2.4, 11.6
        h = (x1 - x0) * 560 / 1480
        R.paint(V, c, PLACES['ghost'], x0, x1, 9.55 - h, 9.55, 0.0, m=M('paint', rough=0.9))
        # a track of spots
        P.tube(STEEL, V, [(x0 + 0.6, 10.45, 3.3), (x1 - 0.6, 10.45, 3.3)], 0.05, 6, caps=True)
        for x in (x0 + 1.2, x1 - 1.2):
            P.tube(STEEL, V, [(x, 10.45, 3.3), (x, JOIST + 0.1, 3.3)], 0.022, 4)
        for i in range(4):
            x = x0 + (x1 - x0) * (i + 0.5) / 4
            T = V.at(x, 10.22, 3.3, pitch=math.pi - 0.88)
            P.lathe(STEEL, T, [(0.0, -0.30), (0.13, -0.29), (0.16, -0.24), (0.17, 0.26), (0.155, 0.27)], seg=14)
            P.lathe(glow('#fff0cf', 4.0), T, [(0.0, 0.20), (0.155, 0.22)][::-1], seg=14)
            P.tube(STEEL, V, [(x, 10.45, 3.3), (x, 10.24, 3.3)], 0.026, 5)
            R.halo(V, (x, 10.08, 3.16), 0.9, '#ffce8c', 0.0)
            R.area(V, (x, 10.02, 3.05), (x, 5.6, 0.0), '#ffd6a2', 230, 0.5, 0.3)

    def sofa():
        V = left.at(4.6, 0, 0.16)
        R.chesterfield(V, 7.6, 2.75, 3, COGNAC, BLACK)
        for x, y, name, t in ((-2.35, 0.36, 'kilim0', 0.16), (-1.62, 0.32, 'kilim1', -0.10), (2.30, 0.36, 'kilim1', -0.18)):
            pillow(R, V.at(x, y, 1.02 + 0.10 * (x == -1.62), yaw=-t, pitch=-0.30), 0.98, 0.98, M('art', rough=0.95), PLACES[name], 0.20, 6)
        # a plaid thrown over the arm
        wi = 7.6 / 2 - 0.6
        line = [(wi - 0.95, -0.15), (wi - 0.40, -0.17), (wi - 0.10, -0.10), (wi - 0.05, 0.16)] + [(wi + 0.34 + 0.345 * math.cos(math.radians(a)), FLOOR_Y + 2.06 + 0.345 * math.sin(math.radians(a))) for a in range(170, -31, -25)] + [(wi + 0.64, 0.02), (wi + 0.66, -0.42)]
        q = curve([(x, y, 0.0) for x, y in line], 26)
        u0, v0, u1, v1 = PLACES['plaid']
        G = [[Vector((p[0], p[1], 0.95 + 1.30 * i / 8 + 0.05 * math.sin(3.1 * i / 8 + j * 0.24) * (j / 26))) + Vector((0.012 * math.sin(i * 1.9 + j * 0.5), 0.012 * math.cos(i * 1.7), 0)) for i in range(9)] for j, p in enumerate(q)]
        for j in range(len(G) - 1):
            for i in range(8):
                ix = ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))
                nn = [(G[min(b + 1, len(G) - 1)][a] - G[max(b - 1, 0)][a]).cross(G[b][min(a + 1, 8)] - G[b][max(a - 1, 0)]) * -1 for a, b in ix]
                P.poly(M('art', rough=1.0), V, [G[b][a] for a, b in ix], nn, [(u0 + (u1 - u0) * a / 8, v0 + (v1 - v0) * b / (len(G) - 1)) for a, b in ix])
        # a lamp to read by
        T = left.at(9.35, 0, 1.15)
        P.lathe(BRASS, T, [(0.0, 0.0), (0.42, 0.0), (0.42, 0.05), (0.10, 0.09), (0.035, 0.14), (0.035, 0.3)], 0, FLOOR_Y, 0, 20)
        P.tube(BRASS, T, [(0, FLOOR_Y + 0.2, 0), (0, 2.55, 0)], 0.035, 7)
        P.tube(BRASS, T, curve([(0, 2.55, 0), (-0.05, 2.95, 0.10), (-0.45, 3.10, 0.45), (-0.80, 2.92, 0.72)], 9), 0.03, 6)
        dome(T, -0.84, 2.46, 0.74, 0.46, BRASS, 0.10, 46, 2.6)
        # a low table on factory wheels
        T = left.at(4.6, 0, 5.0)
        S.block(PLANK, T, -1.9, 1.9, FLOOR_Y + 0.74, FLOOR_Y + 0.92, -0.95, 0.95, 0.025, 'x')
        for s in (-1, 1):
            P.block(STEEL, T, -1.8, 1.8, FLOOR_Y + 0.56, FLOOR_Y + 0.74, s * 0.72 - 0.05, s * 0.72 + 0.05, 0.01, 'x')
            for x in (-1.35, 1.35):
                U = T.at(x, FLOOR_Y + 0.32, s * 0.72, pitch=math.pi / 2)
                P.lathe(STEEL, U, [(0.0, -0.05), (0.07, -0.06), (0.09, -0.03), (0.25, -0.02), (0.25, -0.05), (0.32, -0.05), (0.32, 0.05), (0.25, 0.05), (0.25, 0.02), (0.09, 0.03), (0.07, 0.06), (0.0, 0.05)], seg=18)
                P.block(STEEL, T, x - 0.07, x + 0.07, FLOOR_Y + 0.32, FLOOR_Y + 0.58, s * 0.72 - 0.10, s * 0.72 + 0.10, 0.01, 'y')
        y = FLOOR_Y + 0.92
        R.stack(T, -1.05, y, 0.12, 3)
        R.stack(T.at(0.75, 0, 0.30, yaw=0.5), 0, y, 0, 2)
        mug(T, 0.05, y, -0.35, WHITE, 1.3)
        P.lathe(M('plain', '#33566a', 0.25), T, [(0.0, 0.0), (0.16, 0.0), (0.30, 0.10), (0.34, 0.20), (0.32, 0.20), (0.26, 0.10), (0.0, 0.05)], 1.35, y, -0.40, 18)

    def records():
        """The gramophone, on a cabinet full of records."""
        V = left.at(-8.2, 0, 0)
        w, h, d = 3.7, 1.95, 1.42
        y0, y1 = FLOOR_Y + 0.34, FLOOR_Y + h
        case = M('timber', '#8a5733', 0.5)
        S.block(case, V, -w, w, y1 - 0.09, y1, 0.02, d, 0.015, 'x', 'z-')
        S.block(case, V, -w, w, y0, y0 + 0.09, 0.02, d, 0.015, 'x', 'z-')
        S.quad(case.stain(0.6), V, (-w, y0, 0.05), (w, y0, 0.05), (w, y1, 0.05), (-w, y1, 0.05), 'x', (0, 0, 1))
        for x in (-w, -w / 2, 0.0, w / 2, w):
            a, b = max(-w, x - 0.045), min(w, x + 0.045)
            S.block(case, V, a if b - a > 0.08 else (x if x < 0 else x - 0.09), b if b - a > 0.08 else (x + 0.09 if x < 0 else x), y0, y1, 0.05, d - 0.01, 0.01, 'y', 'z-y-y+')
        for x in (-w + 0.35, w - 0.35):
            for z in (0.25, d - 0.2):
                P.tube(STEEL, V, [(x, y0, z), (x * 1.05, FLOOR_Y, z + (0.06 if z > 0.5 else -0.06))], 0.04, 6)
        k = 0
        for i in range(4):                                                # two bays of records, a door of slats, records again
            a, b = -w + w / 2 * i + 0.09, -w + w / 2 * (i + 1) - 0.09
            lo, hi = y0 + 0.09, y1 - 0.09
            if i == 2:
                for q in range(18):
                    x = a + (b - a) * q / 18
                    P.block(case, V, x + 0.008, x + (b - a) / 18 - 0.008, lo, hi, d - 0.16, d - 0.05, 0.012, 'y', 'z-y-y+')
                P.lathe(BRASS, V.at(b - 0.16, (lo + hi) / 2, d - 0.05, pitch=math.pi / 2), [(0.05, 0.0), (0.06, 0.05), (0.0, 0.07)], seg=10)
                continue
            u = 0.0 if i == 0 else 0.42 if i == 1 else 0.25
            f = b - 0.10 * (i == 1) - 0.34 * (i == 3)
            pic(P, V, 'spines', a, f, lo, lo + 1.26, d - 0.12, 0.75, at=(u, 0, u + (f - a) / 5.88, 1))
            P.quad(M('plain', '#7d766a', 0.9), V, (a, lo + 1.26, d - 0.12), (f, lo + 1.26, d - 0.12), (f, lo + 1.26, 0.2), (a, lo + 1.26, 0.2), None, (0, 1, 0))
            if f < b - 0.05:
                pic(P, V.at(f + 0.02, lo, d - 0.2, roll=-0.10 if i == 1 else -0.22, yaw=0.0), 'spines', 0.0, 0.10, 0, 1.26, 0.0, 0.75, at=(0.9, 0, 0.92, 1))
        y = y1
        # sleeves against the bricks
        for i, (x, n, t) in enumerate(((-2.62, 5, 0.03), (-1.95, 2, -0.05), (0.62, 3, 0.02), (1.22, 7, 0.06))):
            U = V.at(x, y, 0.42 + 0.05 * (i % 2), roll=t, pitch=-0.20)
            pic(P, U, f'sleeve{n}', -0.33, 0.33, 0.0, 0.66, 0.0, 0.6)
            for s in (-1, 1):
                P.quad(CREAM, U, (s * 0.33, 0, 0), (s * 0.33, 0, -0.03), (s * 0.33, 0.66, -0.03), (s * 0.33, 0.66, 0), None, (s, 0, 0))
            P.quad(CREAM, U, (-0.33, 0.66, 0), (0.33, 0.66, 0), (0.33, 0.66, -0.03), (-0.33, 0.66, -0.03), None, (0, 1, 0))
        # the turntable: the light lies still on the record while its label goes round
        T = V.at(-0.62, y, 0.82)
        P.block(M('timber', '#6b4128', 0.35), T, -0.60, 0.60, 0.05, 0.22, -0.46, 0.46, 0.02, 'x')
        for a in (-0.5, 0.5):
            for b in (-0.36, 0.36):
                P.lathe(BLACK, T, [(0.06, 0.0), (0.05, 0.05)], a, 0, b, 8)
        P.lathe(CHROME, T, [(0.43, 0.0), (0.44, 0.02), (0.44, 0.045), (0.42, 0.05)], -0.10, 0.22, 0, 30)
        flat = T.at(-0.10, 0.275, 0, pitch=-math.pi / 2)
        disc(flat, 'vinyl', 0, 0, 0.415, 0, 0.22)
        with R.moving(kind='spin', at=tuple(round(v, 3) for v in T((-0.10, 0.28, 0))), axis=(0, -1, 0), beat=1.8):
            disc(flat, 'vinyl', 0, 0, 0.145, 0.006, 0.5, 24, 0.35)
        P.lathe(CHROME, T, [(0.012, 0.0), (0.012, 0.05), (0.0, 0.055)], -0.10, 0.28, 0, 6)
        P.lathe(CHROME, T, [(0.075, 0.0), (0.075, 0.05), (0.04, 0.06), (0.04, 0.12), (0.0, 0.125)], 0.46, 0.22, -0.30, 12)
        P.tube(CHROME, T, curve([(0.50, 0.33, -0.42), (0.46, 0.33, -0.26), (0.42, 0.325, 0.06), (0.24, 0.31, 0.22)], 9), 0.013, 5)
        P.block(BLACK, T.at(0.22, 0.30, 0.235, yaw=0.7), -0.06, 0.06, -0.015, 0.02, -0.03, 0.03, 0.005)
        # an amplifier whose valves glow, and its two loudspeakers
        T = V.at(1.62, y, 0.78)
        P.block(ZINC, T, -0.58, 0.58, 0.04, 0.24, -0.40, 0.40, 0.02, 'x')
        for a in (-0.30, 0.0, 0.30):
            P.lathe(BLACK, T.at(a, 0.14, 0.40, pitch=math.pi / 2), [(0.055, 0.0), (0.05, 0.05), (0.0, 0.052)], seg=10)
        P.block(BLACK, T, -0.50, 0.50, 0.24, 0.52, -0.36, -0.10, 0.03, 'x', 'y-')
        for a in (-0.40, -0.14, 0.14, 0.40):
            P.lathe(BLACK, T, [(0.075, 0.0), (0.07, 0.05), (0.0, 0.05)], a, 0.24, 0.14, 10)
            P.lathe(glow('#ff8a34', 5.0), T, [(0.018, 0.09), (0.020, 0.22), (0.0, 0.23)], a, 0.24, 0.14, 6)
            P.lathe(FLASK, T, [(0.062, 0.05), (0.070, 0.10), (0.070, 0.26), (0.045, 0.32), (0.0, 0.34)], a, 0.24, 0.14, 12, 1.0, 80)
            R.halo(T, (a, 0.40, 0.16), 0.42, '#ff7a2c', 0.0)
        for s in (-1, 1):
            T = V.at(s * 3.12, y, 0.74, yaw=-s * 0.12)
            P.block(M('timber', '#7a4a2c', 0.45), T, -0.42, 0.42, 0.0, 1.30, -0.40, 0.40, 0.02, 'y', 'y-')
            P.quad(M('plain', '#17150f', 0.8), T, (-0.38, 0.04, 0.404), (0.38, 0.04, 0.404), (0.38, 1.26, 0.404), (-0.38, 1.26, 0.404), None, (0, 0, 1))
            for cy, r in ((0.42, 0.29), (1.00, 0.13)):
                P.lathe(BLACK, T.at(0, cy, 0.406, pitch=math.pi / 2), [(0.0, 0.03), (r * 0.30, 0.025), (r * 0.36, -0.01), (r * 0.80, 0.02), (r * 0.88, 0.05), (r, 0.04), (r * 1.05, 0.0)][::-1], seg=20)
                P.lathe(COPPER, T.at(0, cy, 0.41, pitch=math.pi / 2), [(r * 0.26, 0.022), (r * 0.20, 0.05), (0.0, 0.065)], seg=12)

    def bicycle():
        """A racer on two pegs over the records."""
        T = left.at(-8.25, 4.55, 0.42)
        paint = M('plain', '#7fb4a6', 0.16)
        rubber, hide = M('plain', '#1a1817', 0.7), M('plain', '#6f3d20', 0.5)
        ax = {'r': Vector((-1.10, 0, 0)), 'f': Vector((1.12, 0, 0)), 'b': Vector((-0.12, -0.08, 0)), 's': Vector((-0.44, 1.02, 0)), 'h': Vector((0.74, 1.06, 0)), 'n': Vector((0.82, 0.74, 0))}
        for k in 'rf':
            c = ax[k]
            for rr, r, m, s in ((0.70, 0.036, rubber, 6), (0.648, 0.020, CHROME, 5)):
                P.tube(m, T, [c + Vector((rr * math.cos(t), rr * math.sin(t), 0)) for t in (2 * math.pi * i / 30 for i in range(30))], r, s, closed=True)
            for i in range(14):
                t = 2 * math.pi * i / 14
                P.tube(CHROME, T, [c + Vector((0.04 * math.cos(t + 1.2), 0.04 * math.sin(t + 1.2), 0.03 * (-1) ** i)), c + Vector((0.64 * math.cos(t), 0.64 * math.sin(t), 0))], 0.0055, 3)
            P.tube(CHROME, T, [c - Vector((0, 0, 0.07)), c + Vector((0, 0, 0.07))], 0.035, 7, caps=True)
        for a, b, r in (('b', 's', 0.034), ('s', 'h', 0.032), ('b', 'n', 0.037), ('h', 'n', 0.040)):
            P.tube(paint, T, [ax[a], ax[b]], r, 8)
        for e in (-0.055, 0.055):
            P.tube(paint, T, [ax['b'] + Vector((0, 0, e * 0.5)), ax['r'] + Vector((0, 0, e))], 0.017, 5)
            P.tube(paint, T, [ax['s'] + Vector((0, -0.04, e * 0.5)), ax['r'] + Vector((0, 0, e))], 0.014, 5)
            P.tube(paint, T, curve([ax['n'], ax['n'].lerp(ax['f'], 0.55) + Vector((-0.02, 0, e)), ax['f'] + Vector((0, 0, e))], 6), 0.020, 5)
        P.tube(CHROME, T, [ax['s'], ax['s'] + Vector((-0.08, 0.24, 0))], 0.026, 6)
        U = T.at(-0.52, 1.30, 0)
        P.grid(hide, U, lambda u, v: (-0.30 + 0.58 * u, 0.035 * math.sin(math.pi * v) + 0.03 * (1 - u) ** 2, (v - 0.5) * (0.30 - 0.25 * min(1.0, u * 1.5))), 8, 5, 0.6, 0.3, (0, 1, 0))
        P.tube(CHROME, T, [ax['h'], ax['h'] + Vector((-0.04, 0.12, 0)), ax['h'] + Vector((0.16, 0.14, 0))], 0.024, 6)
        for e in (-1, 1):
            q = [ax['h'] + Vector(v) for v in ((0.16, 0.14, 0), (0.16, 0.14, e * 0.28), (0.24, 0.13, e * 0.33), (0.40, 0.06, e * 0.34), (0.42, -0.08, e * 0.34), (0.30, -0.17, e * 0.34), (0.12, -0.17, e * 0.34))]
            P.tube(hide, T, curve(q, 14), 0.026, 6, caps=True)
        P.lathe(CHROME, T.at(*(ax['b'] + Vector((0, 0, 0.05))), pitch=math.pi / 2), [(0.10, -0.006), (0.195, -0.006), (0.195, 0.006), (0.10, 0.006), (0.0, 0.012)], seg=26)
        for s, y in ((1, 0.065), (-1, 0.028)):
            P.tube(STEEL, T, [ax['b'] + Vector((0, s * 0.19, 0.05)), ax['r'] + Vector((0, s * 0.055, 0.05))], 0.008, 4)
        for s in (-1, 1):
            t = -0.6
            e = ax['b'] + Vector((s * 0.36 * math.cos(t), s * 0.36 * math.sin(t), s * 0.09))
            P.tube(CHROME, T, [ax['b'] + Vector((0, 0, s * 0.09)), e], 0.018, 5)
            P.block(BLACK, T.at(*e), -0.09, 0.09, -0.02, 0.02, min(0, s * 0.16), max(0, s * 0.16), 0.01)
        for x in (-0.20, 0.52):
            P.tube(M('timber', '#8a5c3a', 0.7), T, [(x, 1.00, -0.42), (x, 1.02, 0.10)], 0.055, 8, caps=True)

    def prints():
        """Pictures in thin black frames."""
        def hang(V, name, x, y, w, h, mat=0.16):
            P.frame(BLACK, V, x - w / 2, x + w / 2, y - h / 2, y + h / 2, [(0, 0.0), (0, 0.09), (0.06, 0.09), (0.06, 0.05)])
            if mat:
                P.frame(CREAM, V, x - w / 2 + 0.06, x + w / 2 - 0.06, y - h / 2 + 0.06, y + h / 2 - 0.06, [(0, 0.05), (mat, 0.05), (mat + 0.01, 0.042)])
            e = 0.06 + mat
            pic(S, V, name, x - w / 2 + e, x + w / 2 - e, y - h / 2 + e, y + h / 2 - e, 0.042, 0.35)
        hang(left, 'jazz', -14.3, 5.75, 2.5, 3.3)
        hang(left, 'target', -14.3, 2.35, 2.2, 2.9)
        hang(left, 'bridge', 14.6, 6.3, 3.9, 2.6)
        monstera(F.at(-15.6, 0, 15.4), 1.55, 15)

    # ---------------------------------------------------------------- on your right: the bar and the shelves

    def bar():
        V = right
        S.face(BRICK, V, rect(-A, A, FLOOR_Y, DECK), 0.0)
        x0, x1, d = -14.7, -2.5, 1.75
        y = 0.36                                                        # the counter's top
        # white tiles in courses, each half a tile on from the one below
        tw, th, lo, hi, z = 0.46, 0.23, y, 4.96, 0.05
        n = round((hi - lo) / th)
        th = (hi - lo) / n
        c = S.chart()
        for i in range(n):
            a, b = lo + th * i, lo + th * (i + 1)
            u = lambda x: ((x - x0) / tw + 0.5 * (i % 2)) * 0.325
            v = rnd.randrange(8) * 0.325
            S.poly(GLAZE, V, [(x0, a, z), (x1, a, z), (x1, b, z), (x0, b, z)], (0, 0, 1), [(u(x0), v), (u(x1), v), (u(x1), v + 0.325), (u(x0), v + 0.325)], c, [(x0, a), (x1, a), (x1, b), (x0, b)])
        P.run(M('plain', '#1f4a3a', 0.12), V, [(0.05, hi), (0.13, hi), (0.17, hi + 0.05), (0.13, hi + 0.12), (0.0, hi + 0.14)], [(x0 - 0.02, 0), (x1 + 0.02, 0)])
        for s, x in ((-1, x0), (1, x1)):
            P.block(M('plain', '#1f4a3a', 0.12), V, x - 0.08, x + 0.08, lo, hi, 0, 0.12, 0.03, 'y', 'z-')
        # the street's name, and a band on either side of it
        m, w, h, cy = (x0 + x1) / 2, 6.2, 1.55, 3.72
        pic(S, V, 'street', m - w / 2, m + w / 2, cy - h / 2, cy + h / 2, 0.075, 0.18)
        S.frame(GREEN, V, m - w / 2 - 0.07, m + w / 2 + 0.07, cy - h / 2 - 0.07, cy + h / 2 + 0.07, [(0, 0.05), (0.01, 0.10), (0.06, 0.10), (0.07, 0.07)])
        bh = 0.46
        for s in (-1, 1):
            x, end = m + s * (w / 2 + 0.07), x0 + 0.08 if s < 0 else x1 - 0.08
            while abs(end - x) > 0.02:
                q = min(bh * 2, abs(end - x))
                a, b = sorted((x, x + s * q))
                pic(S, V, 'border', a, b, cy - bh / 2, cy + bh / 2, 0.062, 0.18, at=(0, 0, q / (bh * 2), 1))
                x += s * q
        # the counter
        front_ = GREEN.stain(1.15, rough=0.38)
        S.block(BLOCK, V, x0 - 0.12, x1 + 0.12, y - 0.15, y, 0.0, d + 0.10, 0.03, 'x', 'z-')
        S.quad(front_, V, (x0, FLOOR_Y, d - 0.08), (x1, FLOOR_Y, d - 0.08), (x1, y - 0.15, d - 0.08), (x0, y - 0.15, d - 0.08), None, (0, 0, 1))
        for x, s in ((x0, -1), (x1, 1)):
            S.quad(front_, V, (x, FLOOR_Y, d - 0.08), (x, FLOOR_Y, 0), (x, y - 0.15, 0), (x, y - 0.15, d - 0.08), None, (s, 0, 0))
        k = 7
        for i in range(k + 1):
            x = x0 + (x1 - x0) * i / k
            P.block(front_, V, max(x0, x - 0.09), min(x1, x + 0.09), FLOOR_Y + 0.22, y - 0.15, d - 0.08, d - 0.02, 0.015, 'y', 'z-y-y+')
        P.block(front_, V, x0, x1, FLOOR_Y, FLOOR_Y + 0.24, d - 0.08, d + 0.01, 0.02, 'x', 'z-y-')
        P.block(front_, V, x0, x1, y - 0.33, y - 0.15, d - 0.08, d - 0.015, 0.015, 'x', 'z-y+')
        P.tube(BRASS, V, [(x0 + 0.1, FLOOR_Y + 0.42, d + 0.24), (x1 - 0.1, FLOOR_Y + 0.42, d + 0.24)], 0.045, 8, caps=True)
        for i in range(5):
            x = x0 + 0.5 + (x1 - x0 - 1.0) * i / 4
            P.tube(BRASS, V, [(x, FLOOR_Y + 0.42, d + 0.24), (x, FLOOR_Y + 0.42, d - 0.02)], 0.03, 6)
        for i in range(4):
            stool(V.at(x0 + 1.7 + 2.95 * i, 0, d + 1.55, yaw=0.3 * (-1) ** i))
        coffee(V.at(-12.1, y, 0.92))
        # a cake under its glass, a till's bell, cups
        T = V.at(-9.35, y, 0.95)
        P.lathe(WHITE, T, [(0.0, 0.0), (0.30, 0.0), (0.12, 0.06), (0.09, 0.16), (0.12, 0.24), (0.56, 0.28), (0.58, 0.31), (0.0, 0.31)], seg=24)
        P.lathe(M('plain', '#f0d9a2', 0.75), T, [(0.43, 0.31), (0.43, 0.52), (0.40, 0.56), (0.0, 0.56)], seg=24, arc=(0.35, 5.6))
        P.lathe(M('plain', '#a4622c', 0.8), T, [(0.435, 0.31), (0.435, 0.40)], seg=24, arc=(0.35, 5.6))
        for a in (0.35, 5.6):
            c_, s_ = math.cos(a), math.sin(a)
            P.quad(M('plain', '#f7e7bd', 0.8), T, (0, 0.31, 0), (0.43 * c_, 0.31, 0.43 * s_), (0.43 * c_, 0.55, 0.43 * s_), (0, 0.55, 0), None, (s_, 0, -c_) if a < 1 else (-s_, 0, c_))
        P.lathe(FLASK, T, [(0.53, 0.32), (0.54, 0.66), (0.50, 0.86), (0.38, 1.00), (0.18, 1.07), (0.04, 1.08), (0.05, 1.13), (0.03, 1.18), (0.0, 1.185)], seg=26, hard=80)
        for i in range(6):
            mug(V, -7.75 + 0.30 * (i % 3), y + 0.215 * (i // 3) * 1.25, 1.05 + 0.10 * (i % 2), (WHITE, M('plain', '#2d5c4a', 0.2))[i // 3 == 1 and i % 2 == 0], 1.25, 0.4 + i)
        for i, (f, h) in enumerate((('#3a2012', 0.62), ('#4a2a16', 0.54), ('#c79a5c', 0.48))):
            jar(V, -6.35 + 0.44 * i, y, 0.70, h, f, 1.35)
        T = V.at(-3.55, y, 0.95)                                        # a jug of flowers of the season
        P.lathe(M('plain', '#e8e2d2', 0.3), T, [(0.0, 0.0), (0.17, 0.0), (0.24, 0.16), (0.22, 0.34), (0.14, 0.46), (0.17, 0.58), (0.15, 0.58), (0.12, 0.46)], seg=16)
        for i in range(17):
            a, r = 2.4 * i, 0.46 * math.sqrt((i + 0.5) / 17)
            e = (r * math.cos(a), 1.28 - 0.55 * r + 0.10 * ((i * 7) % 5) / 5, r * math.sin(a))
            P.tube(LEAFY, T, [(0.05 * math.cos(a), 0.5, 0.05 * math.sin(a)), e], 0.012, 3)
            P.ball(M('plain', ('#c8402c', '#e0862c', '#f0dcae')[i % 3], 0.8), T, *e, 0.10 + 0.03 * (i % 3 == 0), 7, 5, 0.72)
        # a shelf over the tiles
        shelf(V, x0 + 0.3, -6.7, 5.62, 0.72, 4)
        z = 0.42
        for i, (f, h) in enumerate((('#5a3218', 0.60), ('#e6d2a4', 0.50), ('#3a2012', 0.66), ('#8a3a22', 0.46), ('#6e7a44', 0.56), ('#d8a860', 0.50))):
            jar(V, -14.0 + 0.50 * i, 5.66, z, h, f, 1.45)
        for i in range(8):
            mug(V, -10.75 + 0.31 * (i % 4), 5.66 + (0.25 if i > 3 else 0), z + 0.04 * (i % 2), (WHITE, WHITE, M('plain', '#b5442a', 0.25), M('plain', '#e0b04a', 0.25))[i % 4], 1.22, i)
        P.lathe(COPPER, V, [(0.0, 0.0), (0.24, 0.0), (0.30, 0.10), (0.26, 0.36), (0.13, 0.50), (0.14, 0.56), (0.0, 0.62)], -9.0, 5.66, z, 18, 1.15)
        P.tube(COPPER, V, curve([(-8.72, 5.86, z), (-8.42, 5.92, z), (-8.30, 6.24, z), (-8.16, 6.28, z)], 10), 0.028, 6)
        P.tube(BLACK, V, curve([(-9.22, 6.18, z), (-9.02, 6.62, z), (-8.78, 6.18, z)], 9), 0.030, 6)
        monstera_small(V, -7.35, 5.66, z)
        # what there is tonight
        S.frame(M('timber', '#8a5c3a', 0.7), V, -5.95, -3.05, 5.45, 9.35, [(0, 0.0), (0, 0.10), (0.12, 0.10), (0.13, 0.05)])
        pic(S, V, 'menu', -5.82, -3.18, 5.58, 9.22, 0.05, 0.9)
        for x in (-12.6, -8.6, -4.6):
            dome(V, x, 6.95, 2.05, 0.66, GREEN, 5.0, 120)
        # a strip of light under the shelf, on the tiles
        P.block(glow('#ffe3b4', 2.2), V, x0 + 0.5, -6.9, 5.50, 5.545, 0.50, 0.56, 0, 'x', 'z-')
        R.area(V, ((x0 - 6.4) / 2, 5.48, 0.55), ((x0 - 6.4) / 2, 2.0, 0.05), '#ffdca8', 60, 7.2, 0.12)

    def monstera_small(V, x, y, z):
        """A pothos whose shoots have found the edge of the shelf."""
        P.lathe(M('plain', '#e8e0cc', 0.5), V, [(0.0, 0.0), (0.20, 0.0), (0.27, 0.38), (0.24, 0.38), (0.22, 0.32), (0.0, 0.32)], x, y, z, 14)
        for i in range(9):
            a = 2 * math.pi * i / 9
            long = 0.7 + 1.5 * ((i * 0.618) % 1.0) * (math.sin(a) > -0.3)
            q = curve([(x + 0.1 * math.cos(a), y + 0.34, z + 0.1 * math.sin(a)), (x + 0.38 * math.cos(a), y + 0.52, z + 0.30 * abs(math.sin(a)) + 0.05), (x + 0.52 * math.cos(a), y + 0.1, z + 0.44), (x + 0.50 * math.cos(a) + 0.08 * math.sin(i), y + 0.1 - long, z + 0.46)], 9)
            P.tube(LEAFY, V, q, 0.010, 3)
            for j, p in enumerate(q[1:]):
                s = 0.21 * (1 - 0.35 * j / 9)
                g = rnd.uniform(0.8, 1.25)
                b = rnd.uniform(0, 6.28)
                P.poly(M('leaf', (0.24 * g, 0.44 * g, 0.18 * g), 0.4), V, [p, (p[0] + s * 0.55 * math.cos(b), p[1] - s * 0.35, p[2] + 0.06), (p[0] + s * 0.15, p[1] - s * 1.15, p[2] + 0.05), (p[0] - s * 0.50 * math.cos(b), p[1] - s * 0.45, p[2] + 0.08)], (0, 0.3, 1))

    def stool(T):
        """A draughtsman's stool: a turned seat on a screw, four splayed legs and a ring for the feet."""
        P.lathe(M('timber', '#9a6a42', 0.45), T, [(0.0, 1.50), (0.40, 1.50), (0.43, 1.54), (0.42, 1.60), (0.30, 1.605), (0.0, 1.58)], 0, FLOOR_Y, 0, 22)
        P.lathe(STEEL, T, [(0.05, 0.86), (0.05, 1.50)], 0, FLOOR_Y, 0, 8)
        P.lathe(STEEL, T, [(0.0, 0.98), (0.13, 0.98), (0.13, 1.10), (0.06, 1.14)], 0, FLOOR_Y, 0, 12)
        for i in range(4):
            a = math.pi / 4 + math.pi / 2 * i
            P.tube(STEEL, T, [(0.11 * math.cos(a), FLOOR_Y + 1.06, 0.11 * math.sin(a)), (0.47 * math.cos(a), FLOOR_Y, 0.47 * math.sin(a))], 0.032, 6)
        P.tube(STEEL, T, [(0.335 * math.cos(2 * math.pi * i / 20), FLOOR_Y + 0.40, 0.335 * math.sin(2 * math.pi * i / 20)) for i in range(20)], 0.022, 5, closed=True)

    def coffee(T):
        """An upright boiler of copper and brass, as the first coffee bars had."""
        P.block(STEEL, T, -0.80, 0.80, 0.0, 0.10, -0.62, 0.70, 0.03, 'x', 'y-')
        P.block(CHROME, T, -0.74, 0.74, 0.10, 0.17, 0.14, 0.66, 0.02, 'x', 'y-')
        for i in range(12):
            P.block(BLACK, T, -0.68 + 0.115 * i, -0.63 + 0.115 * i, 0.171, 0.176, 0.19, 0.61, 0, 'z', 'y-')
        P.lathe(BRASS, T, [(0.52, 0.10), (0.54, 0.14), (0.54, 0.22), (0.47, 0.28)], 0, 0, -0.12, 26)
        P.lathe(COPPER, T, [(0.46, 0.28), (0.46, 1.62)], 0, 0, -0.12, 28)
        for y in (0.62, 1.30):
            P.lathe(BRASS, T, [(0.46, y - 0.05), (0.485, y - 0.035), (0.485, y + 0.035), (0.46, y + 0.05)], 0, 0, -0.12, 28)
        P.lathe(BRASS, T, [(0.46, 1.60), (0.53, 1.64), (0.53, 1.70), (0.48, 1.74)], 0, 0, -0.12, 28)
        P.lathe(COPPER, T, [(0.48, 1.74), (0.44, 1.92), (0.32, 2.08), (0.16, 2.17), (0.05, 2.20)], 0, 0, -0.12, 28, hard=60)
        P.lathe(BRASS, T, [(0.07, 2.18), (0.05, 2.24), (0.10, 2.32), (0.10, 2.40), (0.04, 2.47), (0.03, 2.56), (0.0, 2.60)], 0, 0, -0.12, 14)
        eagle(T.at(0, 2.58, -0.12))
        disc(T.at(0, 1.47, 0.355), 'gauge', 0, 0, 0.13, 0.02, 0.2, 20)
        P.lathe(BRASS, T.at(0, 1.47, 0.32, pitch=math.pi / 2), [(0.155, 0.0), (0.155, 0.06), (0.13, 0.07), (0.13, 0.05)], seg=20)
        for a in (-0.62, 0.62):                                          # two groups, a long lever over each
            U = T.at(0, 0, -0.12, yaw=a)
            P.tube(CHROME, U, [(0, 0.98, 0.42), (0, 0.98, 0.72)], 0.085, 10)
            P.lathe(CHROME, U, [(0.0, 0.66), (0.115, 0.66), (0.12, 0.70), (0.12, 0.98), (0.08, 1.10), (0.06, 1.24), (0.0, 1.25)], 0, 0, 0.74, 14)
            P.lathe(CHROME, U, [(0.10, 0.56), (0.105, 0.66)], 0, 0, 0.74, 12)
            P.tube(BLACK, U, [(0, 0.61, 0.82), (0, 0.57, 1.14)], 0.032, 7, caps=True)
            P.tube(CHROME, U, [(0, 1.20, 0.74), (0, 1.62, 0.98)], 0.020, 6)
            P.tube(BLACK, U, [(0, 1.60, 0.965), (0, 1.92, 1.15)], 0.036, 7, caps=True)
        P.tube(CHROME, T, curve([(0.46, 0.92, 0.0), (0.70, 0.94, 0.10), (0.74, 0.60, 0.18), (0.72, 0.30, 0.24)], 10), 0.017, 5)
        mug(T, -0.36, 0.176, 0.42, WHITE, 1.05, 2.4)
        mug(T, 0.34, 0.176, 0.42, WHITE, 1.05, 0.4)
        R.steam(T, (0.36, 0.42, 0.42), 1.5, 0.35, 0.5, '#b8a48c')
        # the mill beside it
        U = T.at(1.38, 0, -0.05)
        P.block(BLACK, U, -0.26, 0.26, 0.0, 0.10, -0.32, 0.40, 0.03, None, 'y-')
        P.lathe(RED.stain(0.9), U, [(0.22, 0.10), (0.24, 0.16), (0.21, 0.62), (0.26, 0.74), (0.26, 0.98), (0.16, 1.06)], seg=18)
        P.lathe(M('plain', '#3a2012', 0.75), U, [(0.10, 1.08), (0.24, 1.42), (0.23, 1.46), (0.0, 1.50)], seg=14)
        P.lathe(FLASK, U, [(0.12, 1.06), (0.28, 1.46), (0.30, 1.78), (0.29, 1.79)], seg=18, hard=60)
        P.lathe(BRASS, U, [(0.31, 1.78), (0.31, 1.83), (0.10, 1.90), (0.03, 1.98), (0.0, 1.99)], seg=18)
        P.tube(CHROME, U, [(0, 0.72, 0.2), (0, 0.60, 0.40), (0, 0.50, 0.40)], 0.055, 8)

    def eagle(T):
        """The bird on top of the boiler, wings up."""
        P.ball(BRASS, T, 0, 0.16, 0, 0.085, 10, 7, 1.5)
        P.ball(BRASS, T, 0, 0.33, 0.045, 0.048, 8, 6)
        P.lathe(BRASS, T.at(0, 0.325, 0.085, pitch=1.9), [(0.022, 0.0), (0.0, 0.055)], seg=6)
        for s in (-1, 1):
            q = [(0.05, 0.18), (0.20, 0.30), (0.34, 0.52), (0.31, 0.36), (0.27, 0.34), (0.25, 0.22), (0.20, 0.20), (0.17, 0.10), (0.06, 0.08)]
            for z, n in ((0.012, 1), (-0.012, -1)):
                P.poly(BRASS, T, [(s * a, b, z - 0.10 * a) for a, b in q], (0, 0, n))

    def shelf(V, x0, x1, y, d, n):
        """A plank on brackets of black pipe, its top at `y` + 0.04."""
        S.block(PLANK, V, x0, x1, y - 0.06, y + 0.04, 0.0, d, 0.018, 'x', 'z-')
        for i in range(n):
            x = x0 + 0.4 + (x1 - x0 - 0.8) * i / (n - 1)
            P.lathe(STEEL, V.at(x, y - 0.12, 0, pitch=math.pi / 2), [(0.13, 0.0), (0.13, 0.035), (0.06, 0.05), (0.045, 0.08), (0.045, d - 0.05), (0.06, d - 0.05), (0.06, d + 0.03), (0.0, d + 0.035)], seg=10)

    def shelves():
        """Planks on black pipe, twice a man's height, and a ladder that runs along them."""
        V = right
        x0, x1, d = 0.9, 12.6, 1.0
        rows = (0.05, 1.75, 3.45, 5.10, 6.75, 8.35)
        posts = [x0 + 0.25 + (x1 - x0 - 0.5) * i / 3 for i in range(4)]
        for x in posts:
            for z in (0.10, d - 0.06):
                ys = [FLOOR_Y, *rows, 9.3]
                for a, b in zip(ys, ys[1:]):
                    P.tube(STEEL, V, [(x, a, z), (x, b, z)], 0.055, 7)
                    P.lathe(STEEL, V, [(0.055, -0.10), (0.085, -0.09), (0.085, -0.02), (0.055, 0.0)], x, b - 0.06 if b < 9.2 else b, z, 9)
                P.lathe(STEEL, V, [(0.17, 0.0), (0.17, 0.04), (0.08, 0.06), (0.07, 0.12)], x, FLOOR_Y, z, 12)
        for y in rows:
            S.block(PLANK.stain(rnd.uniform(0.9, 1.05)), V, x0, x1, y - 0.09, y + 0.03, 0.0, d, 0.018, 'x', 'z-')
        cell = lambda i, j: (posts[i] + 0.16, posts[i + 1] - 0.16, (FLOOR_Y if j == 0 else rows[j - 1] + 0.03))
        # on the floor: two cases and a basket of plans
        a, b, y = cell(0, 0)
        crate(V.at((a + b) / 2 - 0.35, 0, 0.55), 2.3, 1.30, 0.86)
        a, b, y = cell(1, 0)
        crate(V.at((a + b) / 2, 0, 0.55), 2.9, 1.18, 0.86)
        a, b, y = cell(2, 0)
        P.lathe(M('timber', '#b88a58', 0.9), V, [(0.0, 0.0), (0.46, 0.0), (0.56, 0.95), (0.60, 0.97), (0.60, 1.03), (0.53, 1.03), (0.50, 0.9)], a + 0.75, FLOOR_Y, 0.56, 18)
        for i in range(8):
            t = 2.4 * i
            P.tube(CREAM.stain(rnd.uniform(0.8, 1.0)), V, [(a + 0.75 + 0.2 * math.cos(t), FLOOR_Y + 0.2, 0.56 + 0.15 * math.sin(t)), (a + 0.75 + 0.40 * math.cos(t), FLOOR_Y + 1.38 + 0.1 * (i % 3), 0.54 + 0.24 * math.sin(t))], 0.055, 7, caps=True)
        P.block(M('plain', '#7c4a2a', 0.55), V, a + 1.62, b - 0.05, FLOOR_Y, FLOOR_Y + 0.92, 0.12, 0.92, 0.06, 'x', 'y-')
        for x in (a + 1.95, b - 0.40):
            P.block(M('plain', '#4a2a18', 0.6), V, x - 0.05, x + 0.05, FLOOR_Y, FLOOR_Y + 0.93, 0.11, 0.935, 0.01, 'y', 'y-')
        # books, with room between them for the rest
        fill = {(0, 1): (0.0, 1.0), (1, 1): (0.0, 0.52), (2, 1): (0.30, 1.0), (0, 2): (0.40, 1.0), (1, 2): (0.0, 1.0), (2, 2): (0.0, 0.58), (0, 3): (0.0, 0.62), (1, 3): (0.42, 1.0), (2, 3): (0.0, 1.0), (0, 4): (0.28, 1.0), (1, 4): (0.0, 0.66), (2, 4): (0.44, 1.0), (1, 5): (0.0, 0.40)}
        for (i, j), (p, q) in fill.items():
            a, b, y = cell(i, j)
            R.books(V, a + (b - a) * p, a + (b - a) * q, y, d - 0.10, 0.74, 1.22)
        put = lambda i, j, t: (cell(i, j)[0] + (cell(i, j)[1] - cell(i, j)[0]) * t, cell(i, j)[2], 0.55)
        globe(V.at(*put(1, 1, 0.78)))
        wireless(V.at(*put(2, 1, 0.13)))
        jongg(V.at(*put(0, 2, 0.19)))
        camera(V.at(*put(2, 2, 0.80)))
        monstera_small(V, *put(0, 3, 0.82))
        spire(V.at(*put(1, 3, 0.20)))
        R.stack(V, put(0, 4, 0.13)[0], put(0, 4, 0.13)[1], 0.55, 4)
        P.lathe(M('plain', '#c9a03e', 0.3), V, [(0.0, 0.0), (0.18, 0.0), (0.26, 0.30), (0.20, 0.62), (0.10, 0.80), (0.12, 0.86), (0.09, 0.84)], *put(1, 4, 0.84), 16)
        R.vase(V, 'moon', M('plain', '#2f5c74', 0.2), *put(2, 4, 0.20), 1.05, None, 18, False)
        # suitcases along the top
        for i, j, t, w, h, c in ((0, 5, 0.30, 2.0, 0.52, '#7a3b22'), (0, 5, 0.28, 1.7, 0.42, '#b08a50'), (2, 5, 0.50, 2.3, 0.60, '#3c5046')):
            x, y, z = put(i, j, t)
            y += 0.52 if c == '#b08a50' else 0
            P.block(M('plain', c, 0.55), V, x - w / 2, x + w / 2, y, y + h, 0.10, 0.92, 0.06, 'x', 'y-')
            for s in (-0.32, 0.32):
                P.block(BRASS, V, x + s * w - 0.05, x + s * w + 0.05, y + h * 0.62, y + h * 0.80, 0.915, 0.935, 0.006)
            P.tube(M('plain', '#3a2212', 0.6), V, curve([(x - 0.22, y + h * 0.62, 0.92), (x - 0.16, y + h * 0.70, 1.02), (x + 0.16, y + h * 0.70, 1.02), (x + 0.22, y + h * 0.62, 0.92)], 8), 0.022, 5)
        x, y, z = put(1, 5, 0.74)
        P.block(CRATE, V, x - 0.75, x + 0.75, y, y + 0.62, 0.14, 0.90, 0.02, 'x', 'y-')
        # the ladder on its rail
        P.tube(STEEL, V, [(x0, 8.05, d + 0.12), (x1, 8.05, d + 0.12)], 0.05, 7, caps=True)
        for x in posts:
            P.tube(STEEL, V, [(x, 8.05, d - 0.06), (x, 8.05, d + 0.12)], 0.035, 6)
        X0, w = 8.9, 0.62
        lo, hi = Vector((0, FLOOR_Y + 0.12, d + 1.75)), Vector((0, 8.75, d + 0.22))
        wood = M('timber', '#b07a48', 0.5)
        L = V.at(X0, lo.y, lo.z, pitch=math.atan2(hi.z - lo.z, hi.y - lo.y))
        ln = (hi - lo).length
        for s in (-1, 1):
            for i in range(6):
                P.block(wood, L, s * w - 0.055, s * w + 0.055, ln * i / 6, ln * (i + 1) / 6, -0.10, 0.10, 0, 'y', 'y-y+')
            P.lathe(STEEL, V.at(X0 + s * w, FLOOR_Y + 0.12, lo.z, roll=-math.pi / 2), [(0.0, -0.04), (0.11, -0.04), (0.12, 0.0), (0.11, 0.04), (0.0, 0.04)], seg=12)
            P.tube(STEEL, V, [(X0 + s * w, 8.05, d + 0.12), (X0 + s * w, 8.35, d + 0.24), (X0 + s * w, 8.50, d + 0.30)], 0.03, 5)
        for i in range(10):
            y = ln * (i + 0.7) / 10.4
            P.block(wood, L, -w, w, y - 0.035, y + 0.035, -0.11, 0.09, 0.01, 'x', 'x-x+')
        # two arms with bulbs light the backs of the books
        for x in (posts[0] + 1.85, posts[1] + 1.85, posts[2] + 1.85):
            P.tube(BRASS, V, curve([(x, 9.30, 0.0), (x, 9.75, 0.6), (x, 9.72, 1.5), (x, 9.45, 1.95)], 10), 0.030, 6)
            dome(V, x, 9.02, 2.0, 0.40, BRASS, 0.06, 0, 3.0)
            R.area(V, (x, 8.95, 2.1), (x, 3.0, 0.5), '#ffd29c', 210, 0.5, 0.5)

    def globe(T):
        P.lathe(BRASS, T, [(0.0, 0.0), (0.24, 0.0), (0.24, 0.04), (0.06, 0.08), (0.03, 0.20)], seg=16)
        P.ball(M('plain', '#3f6b74', 0.35), T, 0, 0.66, 0, 0.42, 20, 12)
        P.tube(BRASS, T, [(0.46 * math.sin(t), 0.66 - 0.46 * math.cos(t), 0) for t in (math.pi * i / 14 for i in range(15))], 0.02, 5)

    def wireless(T):
        """A set of the thirties, its dial still warm."""
        case = M('timber', '#7a4527', 0.35)
        out = [(-0.52, 0.0), (0.52, 0.0), (0.52, 0.62)] + [(0.52 * math.cos(math.radians(a)), 0.62 + 0.40 * math.sin(math.radians(a))) for a in range(15, 166, 15)] + [(-0.52, 0.62)]
        P.face(case, T, out, 0.30)
        for a, b in zip(out[1:], out[2:] + out[:1]):
            P.poly(case, T, [(*a, 0.30), (*b, 0.30), (*b, -0.30), (*a, -0.30)], (a[1] * 0 + (b[1] - a[1]), a[0] - b[0], 0))
        P.lathe(M('plain', '#c9a567', 0.9), T.at(0, 0.62, 0.302, pitch=math.pi / 2), [(0.27, 0.0), (0.0, 0.012)], seg=18)
        for x in (-0.14, 0.0, 0.14):
            P.block(case.stain(0.75), T, x - 0.022, x + 0.022, 0.36, 0.88, 0.30, 0.335, 0.006, 'y', 'z-')
        P.block(glow('#ffbe62', 1.7), T, -0.24, 0.24, 0.17, 0.29, 0.30, 0.31, 0, 'x', 'z-')
        for x in (-0.36, 0.36):
            P.lathe(BRASS, T.at(x, 0.20, 0.30, pitch=math.pi / 2), [(0.06, 0.0), (0.055, 0.06), (0.0, 0.065)], seg=10)
        R.halo(T, (0, 0.23, 0.36), 0.8, '#d98a34', 0.0)

    def jongg(T):
        """An old set in its case of drawers, five tiles stood in front of it."""
        case = M('timber', '#8a3f26', 0.3)
        P.block(case, T, -0.56, 0.56, 0.0, 0.80, -0.30, 0.24, 0.02, 'x', 'y-')
        for i in range(4):
            P.block(case.stain(1.12), T, -0.50, 0.50, 0.05 + 0.185 * i, 0.215 + 0.185 * i, 0.24, 0.262, 0.008, 'x', 'z-')
            P.lathe(BRASS, T.at(0, 0.13 + 0.185 * i, 0.262, pitch=math.pi / 2), [(0.03, 0.0), (0.035, 0.03), (0.0, 0.04)], seg=8)
        P.tube(BRASS, T, curve([(-0.2, 0.80, 0), (-0.16, 0.92, 0), (0.16, 0.92, 0), (0.2, 0.80, 0)], 8), 0.02, 5)

    def camera(T):
        """A plate camera with its bellows out."""
        P.block(M('timber', '#7a4527', 0.4), T, -0.34, 0.34, 0.06, 0.72, -0.28, -0.06, 0.015, None)
        n = 7
        for i in range(n):
            a, b = 0.29 - 0.018 * i, 0.27 - 0.018 * i
            z0, z1 = -0.06 + 0.065 * i, -0.06 + 0.065 * (i + 0.5)
            for p, q, u, v in ((a, a - 0.035, z0, z1), (a - 0.035, b, z1, z0 + 0.065)):
                for sx, sy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    c = lambda r, z, s: (sx * r + sy * s * r, 0.39 + sy * r + sx * s * r, z)
                    P.poly(M('plain', '#5c1f1a', 0.7), T, [c(p, u, -1), c(p, u, 1), c(q, v, 1), c(q, v, -1)], (sx, sy, 0.6 if q < p else -0.6))
        P.block(M('timber', '#7a4527', 0.4), T, -0.20, 0.20, 0.17, 0.61, 0.40, 0.45, 0.01, None)
        P.lathe(BRASS, T.at(0, 0.39, 0.45, pitch=math.pi / 2), [(0.12, 0.0), (0.12, 0.14), (0.14, 0.15), (0.14, 0.19), (0.115, 0.19), (0.10, 0.12)], seg=16)
        P.lathe(M('glass', '#8fa8b0', 0.03, emit=0.35), T.at(0, 0.39, 0.45, pitch=math.pi / 2), [(0.10, 0.12), (0.06, 0.15), (0.0, 0.16)], seg=14, hard=80)
        P.block(M('timber', '#7a4527', 0.4), T, -0.30, 0.30, 0.0, 0.06, -0.28, 0.46, 0.012, 'z', 'y-')

    def spire(T):
        """A model of a tower, in bronze."""
        m = M('plain', '#a88046', 0.32, 1.0)
        y = 0.0
        for w, h in ((0.36, 0.14), (0.26, 0.34), (0.20, 0.44), (0.145, 0.20), (0.10, 0.12), (0.06, 0.09)):
            P.block(m, T, -w, w, y, y + h, -w, w, 0.012, 'y', 'y-')
            y += h
        P.lathe(m, T, [(0.035, 0.0), (0.012, 0.18), (0.0, 0.32)], 0, y, 0, 8)

    # ---------------------------------------------------------------- behind you: the lift, the canvas, the stair

    def lift():
        """The goods lift: a gate of brass lattice pulled half across, the car behind it, over it the hand that shows its floor."""
        V = back
        x0, x1, y1 = -3.1, 3.1, 6.2
        S.face(LIME, V, rect(-A, A, FLOOR_Y, DECK), 0.0, [rect(x0, x1, FLOOR_Y, y1)])
        for s, x in ((1, x0), (-1, x1)):
            S.quad(LIME, V, (x, FLOOR_Y, 0), (x, FLOOR_Y, -1.0), (x, y1, -1.0), (x, y1, 0), 'x', (s, 0, 0))
        S.quad(STONE, V, (x0, y1, 0), (x1, y1, 0), (x1, y1, -1.0), (x0, y1, -1.0), 'x', (0, -1, 0))
        # a surround of riveted steel
        f = [(0, 0.0), (0, 0.10), (0.06, 0.13), (0.34, 0.13), (0.40, 0.10), (0.40, 0.0)]
        P.frame(STEEL, V, x0 - 0.40, x1 + 0.40, FLOOR_Y - 0.40, y1 + 0.40, f, sides='ltr')
        for i in range(17):
            y = FLOOR_Y + 0.25 + 0.48 * i
            for x in (x0 - 0.20, x1 + 0.20):
                stud(V, (x, y, 0.13), (0, 0, 1))
        for i in range(14):
            stud(V, (x0 + 0.05 + 0.47 * i, y1 + 0.20, 0.13), (0, 0, 1))
        # the car: planks, a panelled back, one bulb
        z1 = -4.4
        car = M('timber', '#6e5138', 0.6)
        S.quad(M('timber', '#54402e', 0.8, dens=0.6), V, (x0, FLOOR_Y + 0.006, 0.0), (x1, FLOOR_Y + 0.006, 0.0), (x1, FLOOR_Y + 0.006, z1), (x0, FLOOR_Y + 0.006, z1), 'x', (0, 1, 0))
        S.quad(car.stain(1.0, dens=0.7), V, (x0, FLOOR_Y, z1), (x1, FLOOR_Y, z1), (x1, y1, z1), (x0, y1, z1), 'y', (0, 0, 1))
        for s, x in ((1, x0), (-1, x1)):
            S.quad(car.stain(1.0, dens=0.7), V, (x, FLOOR_Y, -1.0), (x, FLOOR_Y, z1), (x, y1, z1), (x, y1, -1.0), 'y', (s, 0, 0))
        S.quad(STEEL.stain(1.0, dens=0.5), V, (x0, y1 - 0.02, -1.0), (x1, y1 - 0.02, -1.0), (x1, y1 - 0.02, z1), (x0, y1 - 0.02, z1), 'x', (0, -1, 0))
        for y in (FLOOR_Y + 0.9, FLOOR_Y + 2.2):
            P.block(STEEL, V, x0, x1, y - 0.10, y + 0.10, z1, z1 + 0.07, 0.01, 'x', 'z-x-x+')
        cage(V.at(0, 4.7, z1), 0, 0, 0, 90)
        crate(V.at(1.2, 0, -3.0, yaw=0.12), 2.2, 1.7, 1.7)
        crate(V.at(1.35, 0, -3.1, yaw=-0.10), 1.7, 1.1, 1.4, FLOOR_Y + 1.7)
        # the gate: upright channels, and between them bars that cross
        gate = BRASS.stain(0.86, rough=0.34)
        a, b, n, z = x0 + 0.05, 0.9, 9, -0.55
        ys = [FLOOR_Y + 0.12 + (y1 - 0.24 - FLOOR_Y) * i / 6 for i in range(7)]
        for i in range(n + 1):
            x = a + (b - a) * i / n
            for p, q in zip(ys, ys[1:]):
                P.block(gate, V, x - 0.035, x + 0.035, p, q, z - 0.03, z + 0.03, 0, 'y', 'z-y-y+')
        w = 0.026
        for i in range(n):
            xa, xb = a + (b - a) * i / n, a + (b - a) * (i + 1) / n
            for p, q in zip(ys, ys[1:]):
                for e, (y2, y3) in enumerate(((p, q), (q, p))):
                    P.poly(gate, V, [(xa, y2 - w, z + 0.034 + 0.012 * e), (xb, y3 - w, z + 0.034 + 0.012 * e), (xb, y3 + w, z + 0.034 + 0.012 * e), (xa, y2 + w, z + 0.034 + 0.012 * e)], (0, 0, 1))
        P.block(STEEL, V, x0, x1, y1 - 0.16, y1, z - 0.09, z + 0.09, 0.01, 'x', 'x-x+')
        P.block(STEEL, V, x0, x1, FLOOR_Y, FLOOR_Y + 0.05, z - 0.09, z + 0.09, 0.01, 'x', 'x-x+y-')
        # the hand and its half circle of floors
        r, y = 1.18, y1 + 0.72
        n = 26
        u0, v0, u1, v1 = PLACES['dial']
        pts = [(r * math.cos(math.pi * i / n), r * math.sin(math.pi * i / n)) for i in range(n + 1)]
        P.poly(M('art', rough=0.35), V, [(p, y + q, 0.10) for p, q in pts], (0, 0, 1), [(u0 + (u1 - u0) * (0.5 + 0.485 * p / r), v0 + (v1 - v0) * (0.035 + 0.93 * q / r)) for p, q in pts])
        P.tube(BRASS, V, [(p * 1.03, y + q * 1.03, 0.10) for p, q in pts], 0.055, 7)
        P.tube(BRASS, V, [(-r * 1.05, y, 0.10), (r * 1.05, y, 0.10)], 0.055, 7, caps=True)
        T = V.at(0, y, 0.13, roll=math.pi / 2 - math.pi * (1 - 8.5 / 9))
        P.poly(BLACK, T, [(-0.05, 0.0, 0), (0.05, 0.0, 0), (0.02, 0.92, 0), (0.0, 1.0, 0), (-0.02, 0.92, 0)], (0, 0, 1))
        P.lathe(BRASS, V.at(0, y, 0.12, pitch=math.pi / 2), [(0.13, 0.0), (0.12, 0.05), (0.0, 0.07)], seg=14)
        cage(V, -4.25, 4.4, 0.0, 44)
        cage(V, 4.25, 4.4, 0.0, 44)

    def great():
        """The canvas, a bench to look at it from, the clock and the cases that never went out."""
        V = back
        x0, x1, y0 = 6.5, 15.5, 1.0
        y1 = y0 + (x1 - x0) * 500 / 760
        S.frame(M('timber', '#4a3626', 0.6), V, x0 - 0.10, x1 + 0.10, y0 - 0.10, y1 + 0.10, [(0, 0.02), (0, 0.22), (0.07, 0.22), (0.07, 0.15)])
        pic(S, V, 'canvas', x0, x1, y0, y1, 0.15, 0.85)
        P.tube(STEEL, V, [(x0 + 1.2, 10.3, 3.0), (x1 - 1.2, 10.3, 3.0)], 0.05, 6, caps=True)
        for x in (x0 + 2.0, x1 - 2.0):
            P.tube(STEEL, V, [(x, 10.3, 3.0), (x, JOIST, 3.0)], 0.022, 4)
            T = V.at(x, 10.08, 3.0, pitch=math.pi - 0.72)
            P.lathe(STEEL, T, [(0.0, -0.30), (0.13, -0.29), (0.16, -0.24), (0.17, 0.26), (0.155, 0.27)], seg=14)
            P.lathe(glow('#fff0cf', 4.0), T, [(0.0, 0.20), (0.155, 0.22)][::-1], seg=14)
            R.halo(V, (x, 9.94, 2.88), 0.9, '#ffce8c', 0.0)
            R.area(V, (x, 9.86, 2.75), (x, 3.9, 0.1), '#ffdcb0', 190, 0.6, 0.3)
        bench(R, V.at((x0 + x1) / 2, 0, 1.7), 5.4, 1.1, COGNAC.stain((0.62, 0.52, 0.50)), M('timber', '#4a3626', 0.6))
        # the works clock
        T = V.at(-9.5, 7.3, 0)
        disc(T, 'clock', 0, 0, 1.02, 0.13, 0.5, 36)
        P.lathe(BLACK, T.at(pitch=math.pi / 2), [(1.12, 0.0), (1.14, 0.06), (1.12, 0.18), (1.04, 0.20), (1.02, 0.14)], seg=36)
        R.area(V, (-9.5, 10.6, 2.6), (-9.5, 5.6, 0.0), '#ffe2ba', 120, 0.5, 0.4)
        crate(V.at(-8.4, 0, 1.25, yaw=0.06), 2.5, 1.8, 1.8)
        crate(V.at(-8.3, 0, 1.2, yaw=-0.12), 1.9, 1.25, 1.5, FLOOR_Y + 1.8)
        crate(V.at(-10.9, 0, 1.1, yaw=-0.08), 2.0, 1.4, 1.5)

    def stair():
        """The iron stair, round its post to the roof."""
        T = F.at(14.55, 0, 14.55)
        r, rise, n = 2.15, 0.43, 32
        step = math.radians(27)
        y = FLOOR_Y
        for i in range(8):
            P.lathe(STEEL, T, [(0.13, (DECK - y) * i / 8), (0.13, (DECK - y) * (i + 1) / 8)], 0, y, 0, 10)
        rail = []
        a0 = -2.35                                                       # its first tread looks into the room
        for i in range(n):
            a, b = a0 + step * i, a0 + step * (i + 1.12)
            h = y + rise * (i + 1)
            q = [(0.12, a), (r, a), (r, (a + b) / 2), (r, b), (0.12, b)]
            on = [(p * math.cos(t), h, p * math.sin(t)) for p, t in q]
            P.poly(STEEL, T, on, (0, 1, 0))
            P.poly(STEEL, T, [(p[0], h - 0.05, p[2]) for p in on], (0, -1, 0))
            for (p, s), out in ((on[:2], a), (on[1:3], None), (on[2:4], None)):
                nn = (math.sin(a), 0, -math.cos(a)) if out is not None else ((p[0] + s[0]) / 2, 0, (p[2] + s[2]) / 2)
                P.poly(STEEL, T, [p, s, (s[0], h - 0.05, s[2]), (p[0], h - 0.05, p[2])], nn)
            c, s = math.cos((a + b) / 2), math.sin((a + b) / 2)
            P.tube(STEEL, T, [(r * 0.97 * c, h, r * 0.97 * s), (r * 0.97 * c, h + 1.85, r * 0.97 * s)], 0.022, 4)
            for t in (a, (a + b) / 2):
                rail.append((r * 0.97 * math.cos(t), h + 1.85 + (0 if t == a else rise / 2) - rise / 2, r * 0.97 * math.sin(t)))
        rail = [p for p in rail if p[1] < DECK - 0.1]
        P.tube(BRASS.stain(0.8), T, rail, 0.042, 6)
        for i, (p, q) in enumerate(zip(rail, rail[1:])):                # a string of small lights has been wound along it
            for k in range(3):
                e = Vector(p).lerp(Vector(q), (k + 0.5) / 3)
                a = 2.3 * (3 * i + k)
                e += Vector((0.075 * math.cos(a), 0.06 * math.sin(a), 0.075 * math.sin(a)))
                P.ball(glow('#ffc87c', 5.5), T, *e, 0.034, 5, 3)
                if k == 1 and i % 2 == 0:
                    R.halo(T, tuple(e), 0.62, '#8a5a26', 0.0)
        for y_ in (0.6, 4.2, 7.8, 11.0):
            R.lamp(T, (0.9, y_, 0.0), '#ffc27a', 26, 0.8)
        P.quad(glow('#1c2c4c', 0.8), T, (-2.1, DECK - 0.01, -2.1), (2.1, DECK - 0.01, -2.1), (2.1, DECK - 0.01, 2.1), (-2.1, DECK - 0.01, 2.1), None, (0, -1, 0))
        for s in (-1, 1):
            P.block(JOISTS, T, -2.3, 2.3, DECK - 0.5, DECK, *sorted((s * 2.1, s * 2.3)), 0.02, 'x', 'y+')
            P.block(JOISTS, T, *sorted((s * 2.1, s * 2.3)), DECK - 0.5, DECK, -2.1, 2.1, 0.02, 'z', 'y+')
        R.area(T, (0, DECK - 0.1, 0), (0, 0, 0), '#6c86c8', 26, 3.6, 3.6)

    # ---------------------------------------------------------------- by the windows

    def by_windows():
        fig_tree(F.at(-16.1, 0, -15.7))
        monstera(F.at(16.0, 0, -16.2), 1.5, 14, M('plain', '#d9d2c2', 0.6))
        # a telescope at the glass
        T = F.at(-7.7, 0, -16.0)
        wood = M('timber', '#7a4a2a', 0.45)
        P.lathe(BRASS, T, [(0.0, 0.0), (0.14, 0.0), (0.16, 0.06), (0.10, 0.12), (0.06, 0.24), (0.0, 0.26)], 0, 1.05, 0, 12)
        for i in range(3):
            a = 2 * math.pi * i / 3 + 0.5
            P.tube(wood, T, [(0.10 * math.cos(a), 1.10, 0.10 * math.sin(a)), (0.95 * math.cos(a), FLOOR_Y, 0.95 * math.sin(a))], 0.045, 6)
            P.tube(BRASS, T, [(0.0, -0.10, 0.0), (0.56 * math.cos(a), -0.28, 0.56 * math.sin(a))], 0.014, 4)
        U = T.at(0, 1.40, 0, yaw=0.42, pitch=-math.pi / 2 + 0.26)         # it looks up and out
        P.lathe(BRASS, U, [(0.0, -1.10), (0.06, -1.10), (0.06, -0.98), (0.04, -0.96), (0.04, -0.72), (0.085, -0.70), (0.085, -0.10), (0.10, -0.08), (0.10, 0.02), (0.115, 0.04)], seg=16)
        P.lathe(M('leather', '#c8a890', 0.8), U, [(0.115, 0.04), (0.115, 0.82)], seg=16)
        P.lathe(BRASS, U, [(0.115, 0.82), (0.14, 0.84), (0.14, 1.06), (0.12, 1.06), (0.11, 0.98)], seg=16)
        for x in (-16.85, 16.85):
            cage(front, x, 4.7, 0.0, 52)
        # bulbs over the windows on a length of gas pipe
        z = -16.35
        P.tube(STEEL, F, [(-15.4, 10.42, z), (15.4, 10.42, z)], 0.055, 7, caps=True)
        for x in (-14.4, -7.2, 7.2, 14.4):
            P.tube(STEEL, F, [(x, 10.42, z), (x, JOIST, z)], 0.03, 5)
        drops = ((-14.9, 1.1), (-13.7, 1.75), (-12.4, 1.25), (-11.2, 2.1), (-9.9, 1.45), (-8.6, 1.0), (-6.9, 1.7), (-3.9, 1.25), (-2.5, 0.85), (2.4, 1.0), (3.8, 1.6), (6.8, 1.15), (8.4, 1.9), (9.8, 1.3), (11.1, 1.0), (12.5, 2.0), (13.8, 1.4), (15.0, 0.95))
        for i, (x, d) in enumerate(drops):
            y = 10.42 - d
            bulb(F, x, y, z, 1.75, d, 44 if i % 3 == 1 else 0)
            R.halo(F, (x, y - 0.6, MIRROR - z), 0.62, '#4a2c12', 0.0)    # and each once more, in the glass
        R.halo(F, (0, 5.4, MIRROR), 2.4, '#3a2410', 0.0)

    def cat():
        """She has the best seat in the house."""
        fur, light = M('plain', '#2a2624', 0.8), M('plain', '#d8cdbc', 0.8)
        T = front.at(-8.7, SILL, -0.10, yaw=2.75, scale=1.15)
        P.grid(fur, T, lambda u, v: (0.30 * (math.sin(math.pi * min(1.0, 0.16 + 0.84 * v)) ** 0.6 * (1 - 0.42 * v)) * math.cos(2 * math.pi * u), 0.92 * v, 0.36 * (math.sin(math.pi * min(1.0, 0.16 + 0.84 * v)) ** 0.6 * (1 - 0.46 * v)) * math.sin(2 * math.pi * u) - 0.10 + 0.20 * v), 14, 9, 1.6, 0.9, (0, 0, 1))
        P.ball(fur, T, 0, 0.98, 0.17, 0.205, 14, 9, 0.88)
        P.ball(light, T, 0, 0.92, 0.335, 0.075, 9, 6, 0.75)
        for s in (-1, 1):
            P.lathe(fur, T.at(s * 0.115, 1.10, 0.15, roll=-s * 0.22), [(0.075, 0.0), (0.045, 0.09), (0.0, 0.17)], seg=6)
            P.ball(glow('#d8c25a', 0.9), T, s * 0.080, 1.005, 0.345, 0.024, 7, 5)
            P.tube(fur, T, [(s * 0.10, 0.40, 0.20), (s * 0.10, 0.03, 0.27)], 0.062, 7, caps=True)
            P.ball(light, T, s * 0.10, 0.04, 0.31, 0.065, 8, 5, 0.7)
        at = T((0.10, 0.06, -0.34))
        with R.moving(kind='swing', at=tuple(round(v, 3) for v in at), axis=tuple(round(v, 3) for v in T.d((0, 0, 1))), amp=0.16, beat=3.4):
            P.tube(fur, T, curve([(0.06, 0.07, -0.30), (0.42, 0.05, -0.34), (0.70, 0.02, -0.22), (0.86, -0.22, -0.02), (0.84, -0.44, 0.10)], 12), 0.052, 7, caps=True)

    # ---------------------------------------------------------------- outside

    def fire_escape():
        """Iron landings and a steep stair down the front of the house, as every house here has."""
        V = front
        y, z0, z1 = SILL - 0.30, -DEEP - 0.15, -DEEP - 2.5
        x0, x1 = 6.0, 16.8
        for i in range(15):
            z = z0 + (z1 - z0) * i / 14
            for a, b in ((x0, 9.6), (9.6, 13.2), (13.2, x1)):
                P.block(IRON, V, a, b, y - 0.05, y, z - 0.035, z + 0.035, 0, 'x', 'x-x+y-')
        for a, b in ((x0, 9.6), (9.6, 13.2), (13.2, x1)):
            for h in (0.55, 1.15, 1.85):
                P.tube(IRON, V, [(a, y + h, z1), (b, y + h, z1)], 0.035, 5)
        for i in range(28):
            x = x0 + (x1 - x0) * i / 27
            P.tube(IRON, V, [(x, y, z1), (x, y + 1.85, z1)], 0.05 if i % 9 == 0 else 0.017, 4)
        for x in (x0,):
            for h in (0.55, 1.15, 1.85):
                P.tube(IRON, V, [(x, y + h, z0), (x, y + h, z1)], 0.035, 5)
        # up to the next landing
        n = 17
        a, b = Vector((10.7, y, 0)), Vector((16.6, y + 8.2, 0))
        for z in (-DEEP - 0.55, -DEEP - 1.55):
            for i in range(4):
                p, q = a.lerp(b, i / 4), a.lerp(b, (i + 1) / 4)
                P.quad(IRON, V, (p.x, p.y - 0.13, z), (q.x, q.y - 0.13, z), (q.x, q.y + 0.13, z), (p.x, p.y + 0.13, z), None, (0, 0, 1))
                P.tube(IRON, V, [(p.x, p.y + 1.5, z), (q.x, q.y + 1.5, z)], 0.03, 4)
            for i in range(5):
                p = a.lerp(b, (i + 0.3) / 5)
                P.tube(IRON, V, [(p.x, p.y, z), (p.x, p.y + 1.5, z)], 0.02, 4)
        for i in range(1, n):
            p = a.lerp(b, i / n)
            P.block(IRON, V, p.x - 0.16, p.x + 0.16, p.y - 0.03, p.y, -DEEP - 1.55, -DEEP - 0.55, 0, 'z', 'z-z+')
        # three pots of herbs on the landing
        for i, (x, c) in enumerate(((7.1, '#a8542f'), (7.9, '#c9b48c'), (8.6, '#a8542f'))):
            T = V.at(x, y, z1 + 0.42)
            P.lathe(M('plain', c, 0.8), T, [(0.0, 0.0), (0.20, 0.0), (0.28, 0.42), (0.24, 0.42)], seg=12)
            for q in range(16):
                t = 2.4 * q
                r = 0.36 * math.sqrt((q + 0.5) / 16)
                h = 0.95 - 0.7 * r + 0.1 * (q % 3)
                P.poly(LEAFY.stain(rnd.uniform(0.6, 1.2)), T, [(0.08 * math.cos(t), 0.40, 0.08 * math.sin(t)), (r * math.cos(t + 0.35), h * 0.8, r * math.sin(t + 0.35)), (r * 1.15 * math.cos(t), h, r * 1.15 * math.sin(t)), (r * math.cos(t - 0.35), h * 0.8, r * math.sin(t - 0.35))], (0, 1, 0.4))

    def place(az, el, z):
        """A point outside as you see it from Home: degrees to the right, degrees up, and how deep into the picture."""
        d = HOME.z - z
        x = d * math.tan(math.radians(az))
        return Vector((x, HOME.y + math.hypot(x, d) * math.tan(math.radians(el)), z))

    def clad(V, w, y0, y1, name, pw, ph, emit=1.0, tint='#ffffff'):
        """The face of a tower over x 0..w of V, windows `pw` apart and `ph` high, begun anywhere in their picture."""
        def cuts(length, one, start):
            """Where a stretch begins and ends on the wall, and which share of the picture lies on it."""
            at, s = 0.0, start
            while length - at > 1e-4:
                d = min(length - at, one - s)
                yield at, at + d, s / one, (s + d) / one
                at, s = at + d, 0.0
        W_, H_ = 16 * pw, 20 * ph
        for x, x_, u, u_ in cuts(w, W_, rnd.randrange(16) * pw):
            for y, y_, v, v_ in cuts(y1 - y0, H_, rnd.randrange(20) * ph):
                shine(P, V, name, x, x_, y0 + y, y0 + y_, 0.0, 0.9, emit=emit, tint=tint, at=(u, v, u_, v_))

    def tower(x, z, w, d, y0, y1, name, pw=0.27, ph=0.40, emit=1.0, tint='#ffffff', roof='#10131f'):
        """A block of windows: its front and whichever sides can be seen."""
        clad(F.at(x - w / 2, 0, z), w, y0, y1, name, pw, ph, emit, tint)
        if x + w / 2 < 16:
            clad(F.at(x + w / 2, 0, z, yaw=math.pi / 2), d, y0, y1, name, pw, ph, emit * 0.72, tint)
        if x - w / 2 > -16:
            clad(F.at(x - w / 2, 0, z - d, yaw=-math.pi / 2), d, y0, y1, name, pw, ph, emit * 0.72, tint)
        if y1 < 5.5:
            P.quad(glow(roof, 1.0), F, (x - w / 2, y1, z), (x + w / 2, y1, z), (x + w / 2, y1, z - d), (x - w / 2, y1, z - d), None, (0, 1, 0))

    def flood(x, z, w, d, y0, y1, k0=1.0, k1=0.35, tint='#ffe2ae', cols=1.0):
        """A storey of pale stone in floodlight: bright at its foot, dim at its head."""
        for V, ln, f in ((F.at(x - w / 2, 0, z), w, 1.0), (F.at(x + w / 2, 0, z, yaw=math.pi / 2), d, 0.7), (F.at(x - w / 2, 0, z - d, yaw=-math.pi / 2), d, 0.7)):
            n = len(P.fin)
            shine(P, V, 'stone', 0, ln, y0, y1, 0.0, 0.9, tint=tint, emit=1.0, at=(0, 0, min(1.0, cols * ln / w), min(1.0, (y1 - y0) / (w * 1.25) * cols)))
            for i in range(n, len(P.fin)):
                P.fin[i] = (0.9, 0.0, (k0 if P.pos[i][1] < (y0 + y1) / 2 else k1) * f)

    def beacon(p, k=1.0, color='#ff3020'):
        P.ball(glow(color, 3.0), F, *p, 0.10 * k, 6, 4)
        R.halo(F, p, 1.3 * k, '#7a140c' if color == '#ff3020' else '#5a4630', 0.0)

    def heroes():
        """The two everyone looks for: one of stone that steps back and back to a needle, one of glass."""
        # stone, a little left of the lamp
        z = -108.0
        o = place(-5.45, 0, z)
        D = 124.0
        deg = lambda w: D * math.radians(w)
        up = lambda e: place(-5.45, e, z).y
        d = deg(2.2)
        tower(o.x, z, deg(4.3), d, -22, up(0.6), 'deco0', 0.29, 0.42)
        tower(o.x, z - 0.6, deg(3.3), d, up(0.6), up(2.2), 'deco0', 0.29, 0.42)
        tower(o.x, z - 1.2, deg(2.45), d, up(2.2), up(5.1), 'deco1', 0.29, 0.42, 1.15)
        for e0, e1, w, k in ((5.1, 5.55, 2.2, 1.25), (5.55, 5.95, 1.8, 1.2), (5.95, 6.35, 1.35, 1.3), (6.35, 6.75, 0.95, 1.35)):
            flood(o.x, z - 1.6, deg(w), deg(w) * 0.8, up(e0), up(e1), k, 0.45, '#ffdca0', 0.8)
        for i in range(3):                                                # its crown: three arcs one in the other
            w, y0, y1 = deg(0.80 - 0.20 * i), up(6.75 + 0.22 * i), up(7.25 + 0.30 * i)
            n = 10
            q = [(o.x + w / 2 * math.cos(math.pi * j / n), y0 + (y1 - y0) * math.sin(math.pi * j / n), z - 2.2 + 0.05 * i) for j in range(n + 1)]
            P.poly(glow(('#e8b868', '#ffe0a0', '#fff2cc')[i], (0.8, 1.1, 1.4)[i]), F, q, (0, 0, 1))
        for r, a, b in ((0.10, 7.6, 8.1), (0.05, 8.1, 8.75)):
            P.quad(glow('#ffd890', 1.0), F, (o.x - r, up(a), z - 2.2), (o.x + r, up(a), z - 2.2), (o.x + r * 0.4, up(b), z - 2.2), (o.x - r * 0.4, up(b), z - 2.2), None, (0, 0, 1))
        beacon((o.x, up(8.78), z - 2.2), 1.1)
        # glass, right of it: a square below that turns to an eight-sided top
        z = -112.0
        o = place(5.6, 0, z)
        up = lambda e: place(5.6, e, z).y
        w = 128 * math.radians(3.0) / 2
        y0, y1 = up(-0.2), up(6.5)
        tower(o.x, z, 2 * w, 2 * w, -22, y0, 'glass0', 0.27, 0.40)
        u0, v0, u1, v1 = PLACES['glass0']
        c = Vector((o.x, 0, z - w))
        lo = [c + Vector((sx * w, y0, sz * w)) for sx, sz in ((-1, 1), (1, 1), (1, -1), (-1, -1))]
        hi = [c + Vector((sx * w * 0.86, y1, sz * w * 0.86)) for sx, sz in ((0, 1), (1, 0), (0, -1), (-1, 0))]
        n = 5
        for i in (0, 1, 3):                                               # tall triangles, point up and point down by turns
            for tri, k in (((lo[i], lo[(i + 1) % 4], hi[i]), 1.0), ((hi[i], hi[(i + 1) % 4], lo[(i + 1) % 4]), 0.55), ((hi[(i - 1) % 4], hi[i], lo[i]), 0.55)):
                P.poly(M('view', '#ffffff', 0.9, emit=k), F, list(tri), None, [(u0 + (u1 - u0) * ((p.x + p.z) * 0.12 % 1.0 * 0 + (0.05, 0.95, 0.5)[j]), v0 + (v1 - v0) * (0.02 if p.y < (y0 + y1) / 2 else 0.98)) for j, p in enumerate(tri)])
        P.quad(glow('#e8f0ff', 1.2), F, (o.x - w * 0.8, y1, z - 0.2), (o.x + w * 0.8, y1, z - 0.2), (o.x + w * 0.8, y1 + 0.30, z - 0.2), (o.x - w * 0.8, y1 + 0.30, z - 0.2), None, (0, 0, 1))
        P.quad(glow('#aebcd8', 0.8), F, (o.x - 0.09, y1, z - w), (o.x + 0.09, y1, z - w), (o.x + 0.03, up(8.35), z - w), (o.x - 0.03, up(8.35), z - w), None, (0, 0, 1))
        beacon((o.x, up(8.4), z - w))

    def city():
        """Everyone else's towers, in two rows, thick in the middle and thin over the river."""
        kinds = ('deco0', 'deco1', 'deco2', 'glass0', 'glass1')
        full = lambda a: 1.0 if abs(a) < 13 else 0.72 if a > 24 else 0.42 if a < -22 else 0.58 if a > 0 else 0.30
        a = -67.0
        i = 0
        while a < 67:                                                     # the far row
            w = rnd.uniform(1.5, 3.1)
            e = (1.0 + 4.6 * rnd.random() ** 1.6) * full(a) + 0.5
            z = rnd.uniform(-121, -116)
            if abs(a + w / 2 + 5.45) > 2.9 and abs(a + w / 2 - 5.6) > 2.4 and not -23.5 < a + w / 2 < -10.4:
                p = place(a + w / 2, e, z)
                ln = math.hypot(p.x, HOME.z - z)
                if math.hypot(p.x, z) < SKY[0] - 6:
                    tower(p.x, z, ln * math.radians(w) / math.cos(math.radians(a + w / 2)) * 0.92, 5.0, -20, p.y, kinds[i % 5], 0.25, 0.37, 0.62, ('#b9c4e6', '#d8cfe0')[i % 2])
                    if e > 3.6:
                        beacon((p.x, p.y + 0.15, z), 0.8)
            a += w * rnd.uniform(0.9, 1.3)
            i += 1
        a = -66.0
        while a < 66:                                                     # the near row, broader and lower
            w = rnd.uniform(2.6, 4.6)
            e = (0.2 + 3.1 * rnd.random() ** 1.5) * full(a) + 0.2
            z = rnd.uniform(-98, -88)
            m = a + w / 2
            if abs(m) > 2.0 and not -23.0 < m < -10.6:
                if abs(abs(m) - 5.5) < 4.2:
                    e = min(e, 0.7)
                p = place(m, e, z)
                ln = math.hypot(p.x, HOME.z - z)
                if math.hypot(p.x, z) < SKY[0] - 14:
                    wide = ln * math.radians(w) / math.cos(math.radians(m)) * 0.86
                    k = kinds[(i * 3 + 1) % 5]
                    tower(p.x, z, wide, 7.0, -20, p.y, k, 0.30, 0.44, 0.92)
                    if i % 3 == 0:                                        # some step back once more
                        tower(p.x + wide * 0.08, z - 1.2, wide * 0.62, 5.0, p.y, p.y + rnd.uniform(1.2, 3.0), k, 0.30, 0.44, 0.92)
                    elif i % 3 == 1 and e > 1.0:
                        flood(p.x, z - 0.8, wide * 0.7, 4.0, p.y, p.y + 1.1, 0.9, 0.3)
            a += w * rnd.uniform(0.95, 1.5)
            i += 1
        # one with a clock
        p = place(12.9, 2.6, -90)
        tower(p.x, -90, 5.0, 5.0, -20, p.y, 'deco1', 0.30, 0.44, 0.95)
        flood(p.x, -90.2, 4.2, 4.2, p.y, p.y + 3.0, 1.15, 0.55, '#ffe0aa', 0.8)
        u0, v0, u1, v1 = PLACES['hour']
        for V in (F.at(p.x, p.y + 1.55, -90.1), F.at(p.x - 2.16, p.y + 1.55, -92.3, yaw=-math.pi / 2)):
            q = [2 * math.pi * j / 24 for j in range(24)]
            P.poly(M('view', emit=1.25), V, [(0.98 * math.cos(t), 0.98 * math.sin(t), 0) for t in q], (0, 0, 1), [((u0 + u1) / 2 + (u1 - u0) * 0.49 * math.cos(t), (v0 + v1) / 2 + (v1 - v0) * 0.49 * math.sin(t)) for t in q])
        top_ = [(p.x - 2.1, p.y + 3.0), (p.x + 2.1, p.y + 3.0)]
        P.poly(glow('#3f8a72', 0.55), F, [(top_[0][0], top_[0][1], -90.2), (top_[1][0], top_[1][1], -90.2), (p.x, p.y + 6.2, -92.3)], (0, 0.3, 1))
        P.poly(glow('#2c6453', 0.5), F, [(top_[0][0], top_[0][1], -94.4), (top_[0][0], top_[0][1], -90.2), (p.x, p.y + 6.2, -92.3)], (-1, 0.3, 0))
        beacon((p.x, p.y + 6.4, -92.3), 0.9, '#ffd890')

    def bridge():
        """The bridge over the river, strung with lamps, and the train that crosses it all night."""
        z = -112.0
        deck = place(-17, -1.25, z).y
        xs = [place(a, 0, z).x for a in (-20.4, -13.6)]
        hi = place(-17, 3.3, z).y
        ends = [place(a, 0, z).x for a in (-30.0, -7.6)]
        mid = (xs[0] + xs[1]) / 2
        far = '#5a5468'
        n = 40
        P.quad(glow('#2a2536', 0.8), F, (ends[0], deck - 0.55, z), (ends[1], deck - 0.55, z), (ends[1], deck, z), (ends[0], deck, z), None, (0, 0, 1))
        for i in range(n):
            x = ends[0] + (ends[1] - ends[0]) * (i + 0.5) / n
            R.halo(F, (x, deck + 0.34, z + 0.3), 0.62, '#8a5c2c', 0.0)
        for x in xs:                                                     # stone piers with two pointed openings
            for a, b in ((-1.55, -0.95), (-0.25, 0.25), (0.95, 1.55)):
                P.quad(glow('#8a6c50', 0.62), F, (x + a, -20, z + 0.1), (x + b, -20, z + 0.1), (x + b, hi - 1.7, z + 0.1), (x + a, hi - 1.7, z + 0.1), None, (0, 0, 1))
            P.quad(glow('#c89a68', 0.80), F, (x - 1.55, hi - 1.7, z + 0.1), (x + 1.55, hi - 1.7, z + 0.1), (x + 1.55, hi, z + 0.1), (x - 1.55, hi, z + 0.1), None, (0, 0, 1))
            P.quad(glow('#e8b880', 0.90), F, (x - 1.8, hi, z + 0.12), (x + 1.8, hi, z + 0.12), (x + 1.8, hi + 0.35, z + 0.12), (x - 1.8, hi + 0.35, z + 0.12), None, (0, 0, 1))
            beacon((x, hi + 0.6, z + 0.2), 0.8)
        low = deck + 0.8

        def cable(x):
            if xs[0] <= x <= xs[1]:
                return low + (hi - low) * ((x - mid) / (xs[1] - mid)) ** 2
            t = (x - ends[0]) / (xs[0] - ends[0]) if x < xs[0] else (ends[1] - x) / (ends[1] - xs[1])
            return low + (hi - low) * max(0.0, t) ** 1.5
        n = 64
        pts = [(ends[0] + (ends[1] - ends[0]) * i / n, 0) for i in range(n + 1)]
        pts = [(x, cable(x)) for x, _ in pts]
        for i, (a, b) in enumerate(zip(pts, pts[1:])):
            P.quad(glow(far, 0.8), F, (a[0], a[1] - 0.05, z), (b[0], b[1] - 0.05, z), (b[0], b[1] + 0.05, z), (a[0], a[1] + 0.05, z), None, (0, 0, 1))
            P.quad(glow(far, 0.42), F, (a[0] - 0.028, deck, z), (a[0] + 0.028, deck, z), (a[0] + 0.028, a[1], z), (a[0] - 0.028, a[1], z), None, (0, 0, 1))
            if i % 2 == 0:
                R.halo(F, (a[0], a[1] + 0.1, z + 0.3), 0.74, '#c89a5a', 0.0)
        # the far shore, low and full of small lights
        for i in range(14):
            m = -24.0 + 1.05 * i
            p = place(m, -0.75 + 0.9 * rnd.random() ** 2, -122)
            tower(p.x, -122, 2.6, 2.0, -20, p.y, ('deco1', 'deco2')[i % 2], 0.24, 0.34, 0.5, '#c4b4c0')

    def train():
        z = -112.0
        deck = place(-17, -1.25, z).y
        x0, x1 = place(-33.0, 0, z).x, place(-5.0, 0, z).x
        with R.moving(kind='pass', along=(x1 - x0, 0, 0), go=17, beat=44, wait=26):
            for i in range(6):
                T = F.at(x0 - 2.3 * i, deck + 0.02, z + 0.35)
                P.quad(glow('#3c3a48', 0.8), T, (-1.08, 0, 0), (1.08, 0, 0), (1.08, 0.62, 0), (-1.08, 0.62, 0), None, (0, 0, 1))
                for q in range(6):
                    P.quad(glow('#ffe2a4', 1.5), T, (-0.98 + 0.33 * q, 0.24, 0.02), (-0.76 + 0.33 * q, 0.24, 0.02), (-0.76 + 0.33 * q, 0.48, 0.02), (-0.98 + 0.33 * q, 0.48, 0.02), None, (0, 0, 1))
        with R.moving(kind='pass', along=(150, 9, 0), go=74, beat=95, wait=-20 % 95):
            T = F.at(-75, 28.0, -104)
            for x, c, k in ((0.0, '#fff4dc', 3.0), (-0.9, '#ff3a2a', 2.4), (-0.45, '#6affa0', 1.6)):
                P.ball(glow(c, k), T, x, 0, 0, 0.13, 6, 4)

    def near():
        """The roofs across the street, and the two houses that close the view on either side."""
        wall = lambda k: M('brick', ('#6a5650', '#5c4c4c')[k], 1.0)

        def house(x0, x1, y1, z0, deep, k, lit=1.0):
            """A brick house: its front has a cornice and windows of its own."""
            w = x1 - x0
            cols = (4, 5)[k]
            a = w / max(1, round(w / 3.2))                                # one window every so often
            n = round(w / a)
            h = a * 1.12
            i = 0
            x = 0
            while x < n:
                t = min(cols, n - x)
                y = y1 - 0.9
                j = 0
                while y > -13:
                    r = 4
                    dy = min(r * h, y + 13)
                    shine(P, F, f'house{k}', x0 + x * a, x0 + (x + t) * a, y - dy, y, z0, 0.9, emit=lit, at=(0, 1 - dy / (r * h), t / cols, 1))
                    y -= dy
                    j += 1
                x += t
            P.block(STONE.stain(0.7), F, x0 - 0.2, x1 + 0.2, y1 - 0.9, y1 - 0.62, z0, z0 + 0.42, 0.03, 'x', 'z-')
            P.block(STONE.stain(0.6), F, x0 - 0.35, x1 + 0.35, y1 - 0.62, y1, z0 - 0.5, z0 + 0.72, 0.05, 'x', 'z-')
            for q in range(round(w / 0.9)):
                P.block(STONE.stain(0.55), F, x0 + 0.3 + 0.9 * q, x0 + 0.62 + 0.9 * q, y1 - 1.02, y1 - 0.62, z0, z0 + 0.5, 0, 'y', 'z-y+')
            m = M('plain', '#4a4648', 0.95)
            nx = max(1, round(w / 5))
            for i in range(nx):                                          # the roof, in pieces a lamp can light
                for j in range(3):
                    a0, a1 = x0 + w * i / nx, x0 + w * (i + 1) / nx
                    b0, b1 = z0 - deep * j / 3, z0 - deep * (j + 1) / 3
                    P.quad(m, F, (a0, y1 - 0.45, b0), (a1, y1 - 0.45, b0), (a1, y1 - 0.45, b1), (a0, y1 - 0.45, b1), None, (0, 1, 0))
            for x, s in ((x0, -1), (x1, 1)):
                if (s < 0) == (x > 0):
                    P.quad(wall(k), F, (x, -13, z0), (x, -13, z0 - deep), (x, y1, z0 - deep), (x, y1, z0), 'x', (s, 0, 0))

        house(-49.0, -27.5, 13.5, -40.0, 20, 0)
        house(-26.9, -12.6, -3.4, -41.0, 19, 1)
        house(-12.0, 4.6, -5.2, -39.5, 20, 0)
        house(5.2, 23.4, -3.0, -42.0, 19, 1)
        house(24.2, 47.0, 15.0, -38.5, 20, 1)
        # who is still up
        for x, y, i, w in ((-31.2, 0.6, 0, 1.55), (-36.6, 5.0, 2, 1.55), (-31.2, 9.4, 5, 1.55), (27.6, 1.3, 1, 1.6), (32.4, 5.6, 4, 1.6), (27.6, 9.9, 3, 1.6)):
            z = -39.93 if x < 0 else -38.43
            h = w * 1.28
            P.block(STONE.stain(0.7), F, x - w / 2 - 0.16, x + w / 2 + 0.16, y - 0.22, y, z, z + 0.22, 0.02, 'x', 'z-')
            P.block(STONE.stain(0.62), F, x - w / 2 - 0.16, x + w / 2 + 0.16, y + h, y + h + 0.26, z, z + 0.14, 0.02, 'x', 'z-')
            shine(P, F, f'flat{i}', x - w / 2, x + w / 2, y, y + h, z + 0.06, 0.9, emit=1.35)
            R.halo(F, (x, y + h / 2, z + 0.4), 3.4, '#33200e', 0.0)
        tank(F.at(-19.6, -3.8, -49.0))
        # a skylight with a lamp still on under it
        T = F.at(-15.6, -3.85, -46.0)
        for s in (-1, 1):
            for i in range(4):
                P.quad(glow('#ffd290', 1.1 - 0.12 * i), T, (-1.7 + 0.85 * i, 0.3, s * 1.1), (-0.9 + 0.85 * i, 0.3, s * 1.1), (-0.9 + 0.85 * i, 1.15, 0), (-1.7 + 0.85 * i, 1.15, 0), None, (0, 0.8, s))
        P.block(STEEL, T, -1.8, 1.8, 0.0, 0.3, -1.2, 1.2, 0.02, 'x')
        R.halo(T, (0, 0.9, 0.6), 4.4, '#4a2e12', 0.0)
        # chimneys, vents and a stair's hut
        for x, y, z, h in ((-24.3, -3.8, -44.5, 2.7), (-9.7, -5.6, -44, 3.2), (3.0, -5.6, -50, 2.8), (7.0, -3.4, -54, 2.6)):
            P.block(wall(0), F, x - 0.55, x + 0.55, y, y + h, z - 0.4, z + 0.4, 0.02, 'x', 'y-')
            P.block(STONE.stain(0.7), F, x - 0.68, x + 0.68, y + h, y + h + 0.16, z - 0.53, z + 0.53, 0.02, 'x', 'y-')
            for s in (-0.26, 0.26):
                P.lathe(M('plain', '#7a4a34', 0.9), F, [(0.16, 0.0), (0.13, 0.5), (0.16, 0.52), (0.0, 0.53)], x + s, y + h + 0.16, z, 8)
        for x, y, z, h in ((9.2, -3.4, -45.4, 1.5), (10.2, -3.4, -46.4, 1.1), (-6.5, -5.6, -43.5, 1.4)):
            P.lathe(ZINC.stain(0.7), F, [(0.24, 0.0), (0.24, h), (0.40, h + 0.10), (0.40, h + 0.42), (0.22, h + 0.60), (0.0, h + 0.62)], x, y, z, 12)
            R.steam(F, (x, y + h + 0.6, z), 5.2, 1.9, 0.55, '#5c4a4c')
        hotel()
        garden()

    def tank(T):
        """A roof tank of cedar staves on iron legs."""
        cedar = M('timber', '#8a6a50', 0.95)
        r, y0, h = 2.05, 3.0, 4.1
        for i in range(8):                                               # staves by eighths, so that one side can lie in light
            a = 2 * math.pi * i / 8
            for j in range(3):
                P.lathe(cedar, T, [(r * (1.0 - 0.02 * j), y0 + h * j / 3), (r * (0.98 - 0.02 * j), y0 + h * (j + 1) / 3)], seg=3, arc=(a, a + 2 * math.pi / 8), tall=True)
        for i in range(7):
            y = y0 + 0.25 + 0.60 * i
            k = 1.0 - 0.06 * (y - y0) / h
            P.lathe(STEEL, T, [(r * k + 0.012, y - 0.035), (r * k + 0.035, y), (r * k + 0.012, y + 0.035)], seg=24)
        P.lathe(M('plain', '#3c3a3c', 0.7), T, [(r * 1.10, y0 + h - 0.05), (r * 1.10, y0 + h), (r * 0.55, y0 + h + 0.75), (0.10, y0 + h + 1.45), (0.0, y0 + h + 1.47)], seg=16, hard=20)
        P.lathe(STEEL, T, [(0.0, y0 + h + 1.4), (0.10, y0 + h + 1.45), (0.10, y0 + h + 1.65), (0.0, y0 + h + 1.75)], seg=8)
        P.block(cedar.stain(0.7), T, -1.9, 1.9, y0 - 0.16, y0, -1.9, 1.9, 0.02, 'x')
        q = 1.45
        for sx in (-1, 1):
            for sz in (-1, 1):
                P.block(STEEL, T, sx * q - 0.09, sx * q + 0.09, 0, y0 - 0.16, sz * q - 0.09, sz * q + 0.09, 0, 'y', 'y-y+')
        for s in (-1, 1):
            for a, b in (((-q, 0.1), (q, y0 - 0.3)), ((q, 0.1), (-q, y0 - 0.3))):
                P.tube(STEEL, T, [(a[0], a[1], s * q), (b[0], b[1], s * q)], 0.035, 4)
                P.tube(STEEL, T, [(s * q, a[1], a[0]), (s * q, b[1], b[0])], 0.035, 4)
        for s in (-0.2, 0.2):
            P.tube(STEEL, T, [(s + 0.6, 0.0, r + 0.22), (s + 0.6, y0 + h, r + 0.16)], 0.025, 4)
        for i in range(13):
            P.tube(STEEL, T, [(0.4, 0.4 + 0.52 * i, r + 0.2), (0.8, 0.4 + 0.52 * i, r + 0.2)], 0.02, 3)

    def hotel():
        """Red letters on a scaffold."""
        T = F.at(16.5, -3.4, -46.0)
        w, h, gap, y0 = 1.34, 2.6, 0.60, 2.1
        strokes = {'H': ((0, 0, 0, 1), (1, 0, 1, 1), (0, .5, 1, .5)), 'O': ((0, 0, 0, 1), (1, 0, 1, 1), (0, 0, 1, 0), (0, 1, 1, 1)), 'T': ((0, 1, 1, 1), (.5, 0, .5, 1)),
                   'E': ((0, 0, 0, 1), (0, 0, 1, 0), (0, .5, .8, .5), (0, 1, 1, 1)), 'L': ((0, 0, 0, 1), (0, 0, 1, 0))}
        full = 5 * w + 4 * gap
        for i, c in enumerate('HOTEL'):
            x = -full / 2 + i * (w + gap)
            for a, b, c_, d in strokes[c]:
                p, q = (x + a * w, y0 + b * h), (x + c_ * w, y0 + d * h)
                for r, z, m in ((0.24, -0.06, M('plain', '#3a1614', 0.6)), (0.085, 0.06, glow('#ff4a34', 3.2))):
                    x0, x1, y0_, y1 = min(p[0], q[0]) - r, max(p[0], q[0]) + r, min(p[1], q[1]) - r, max(p[1], q[1]) + r
                    P.quad(m, T, (x0, y0_, z), (x1, y0_, z), (x1, y1, z), (x0, y1, z), None, (0, 0, 1))
            R.halo(T, (x + w / 2, y0 + h / 2, 0.3), 4.6, '#5c100a', 0.0)
        for i in range(8):
            x = -full / 2 - 0.3 + (full + 0.6) * i / 7
            P.tube(STEEL, T, [(x, 0, -0.4), (x, y0 + h + 0.4, -0.4)], 0.05, 4)
            P.tube(STEEL, T, [(x, 0, -2.4), (x, y0 + h * 0.8, -0.4)], 0.04, 4)
        for y in (0.3, y0 - 0.35, y0 + h / 2, y0 + h + 0.35):
            P.tube(STEEL, T, [(-full / 2 - 0.3, y, -0.4), (full / 2 + 0.3, y, -0.4)], 0.045, 4)
        for i in range(7):
            a, b = (-full / 2 - 0.3 + (full + 0.6) * q / 7 for q in (i, i + 1))
            P.tube(STEEL, T, [(a, 0.0 if i % 2 else y0 - 0.35, -0.4), (b, y0 - 0.35 if i % 2 else 0.0, -0.4)], 0.03, 4)
        R.area(T, (0, y0 + h / 2, 0.4), (0, 0, 20), '#ff3a22', 1500, full, h)
        R.area(T, (0, y0, 0.2), (0, -4, 1.5), '#ff3a22', 260, full, 1.0)

    def garden():
        """Somebody's garden on a roof, with lights on strings."""
        T = F.at(-3.6, -5.65, -46.0)
        q = [(-5.0, 3.0), (5.2, 3.4), (5.4, -4.2), (-5.2, -4.4)]
        for x, z in q:
            P.tube(STEEL, T, [(x, 0, z), (x, 5.6, z)], 0.05, 4)
        for (a, b), (c, d) in ((q[0], q[1]), (q[1], q[3]), (q[0], q[2]), (q[3], q[2])):
            ln = math.dist((a, b), (c, d))
            n = round(ln / 1.05)
            line = [(a + (c - a) * i / n, 5.5 - 3.2 * (i / n) * (1 - i / n), b + (d - b) * i / n) for i in range(n + 1)]
            P.tube(BLACK, T, line, 0.02, 3)
            for p in line[1:-1]:
                P.ball(glow('#ffd08a', 3.4), T, p[0], p[1] - 0.12, p[2], 0.10, 6, 4)
                R.halo(T, (p[0], p[1] - 0.12, p[2]), 0.95, '#a8682c', 0.0)
        P.lathe(PLANK, T, [(0.0, 1.45), (1.2, 1.45), (1.2, 1.55), (0.0, 1.55)], 0.6, 0, -0.4, 16)
        P.lathe(STEEL, T, [(0.4, 0.0), (0.06, 0.1), (0.06, 1.45)], 0.6, 0, -0.4, 8)
        for i, (x, z) in enumerate(((-4.2, 2.4), (-2.6, 2.9), (4.3, 2.6), (3.0, 3.1), (-4.4, -3.6), (4.6, -3.4))):
            P.block(M('plain', '#7a5a40', 0.9), T, x - 0.6, x + 0.6, 0, 0.9, z - 0.45, z + 0.45, 0.03, 'x', 'y-')
            for j in range(22):
                a, r = 2.4 * j, 0.95 * math.sqrt((j + 0.5) / 22)
                h = 0.9 + (1.7 - 0.9 * r) * (0.8 + 0.4 * ((j * 7) % 5) / 5)
                P.poly(M('leaf', (0.18, 0.30, 0.14), 0.6).stain(rnd.uniform(0.7, 1.4)), T, [(x + 0.3 * r * math.cos(a), 0.9, z + 0.3 * r * math.sin(a)), (x + r * math.cos(a + 0.3), h * 0.8, z + r * 0.7 * math.sin(a + 0.3)), (x + r * 1.1 * math.cos(a), h, z + r * 0.8 * math.sin(a)), (x + r * math.cos(a - 0.3), h * 0.8, z + r * 0.7 * math.sin(a - 0.3))], (0, 1, 0.5))
        R.lamp(T, (0, 4.2, 0), '#ffb866', 420, 1.6)

    def sky():
        r, wide, foot_, top_ = SKY
        n = 24
        for i in range(n):
            a, b = (-wide + 2 * wide * j / n for j in (i, i + 1))
            pa, pb = ((r * math.sin(math.radians(t)), -r * math.cos(math.radians(t))) for t in (a, b))
            u0, v0, u1, v1 = PLACES['sky']
            ua, ub = u0 + (u1 - u0) * i / n, u0 + (u1 - u0) * (i + 1) / n
            P.poly(M('view', emit=1.0), F, [(pa[0], foot_, pa[1]), (pb[0], foot_, pb[1]), (pb[0], top_, pb[1]), (pa[0], top_, pa[1])], (-(pa[0] + pb[0]), 0, -(pa[1] + pb[1])), [(ua, v0), (ub, v0), (ub, v1), (ua, v1)])

    # ---------------------------------------------------------------- light

    def night():
        for cx in BAYS:                                                  # what the city sends in
            R.area(front, (cx, 4.4, -DEEP - 0.4), (cx * 0.7, 0.4, 14), '#8aa2d2', 150, 8.8, 8.6)
        R.area(front, (11, 2.0, -DEEP - 3.0), (9, 1.0, 8), '#ff5a3c', 46, 8.0, 5.0)
        R.area(F, (0, 34, -52), (0, 0, -52), '#5c74b8', 5200, 90, 30)     # and what it leaves on the roofs
        for x in (-33, 33):
            R.lamp(F, (x, -6, -33), '#ffc27a', 900, 1.0)
        for x, y, z, k in ((-20, 9.5, -16, '#38281c'), (4, 1.0, -104, '#2c1c1a'), (52, 2.0, -100, '#261a1c'), (-60, 2.0, -100, '#241a1e')):
            if z < -100:
                R.halo(F, (x, y, z), 46.0, k, 0.0)

    windows()
    frame()
    pipes()
    sign()
    sofa()
    records()
    bicycle()
    prints()
    bar()
    shelves()
    lift()
    great()
    stair()
    by_windows()
    cat()
    night()
    with R.moving(kind='far'):
        fire_escape()
        near()
        city()
        heroes()
        bridge()
        sky()
    train()
    return dict(room=R, sheets=dict(art='new-york-art', view='new-york-view', books='club-books'), floor=('#5c4230', '#5e3630', 7.5), pendant=('#ffc98a', 640), exposure=1.08, balance=(0.97, 1.02, 1.24),
                shell=(19.0, FLOOR_Y, DECK), sky=(SKY[0], round(math.radians(SKY[1]), 4), *SKY[2:]), reach=130, plan=None)
