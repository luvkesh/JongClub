"""The Golden Lotus, Shanghai, an evening in 1935 (see lit_rooms.py): a ballroom in black lacquer, gold leaf and plum velvet.
Before you a great arch opens on its terrace and the river, with the floodlit waterfront along the far bank and its lights
drawn out on the water. The band's shell glows to your left, a bar of honey onyx to your right; behind you are the lacquer
doors with their cranes, a gramophone and two tall garden screens.
"""
import math

from mathutils import Vector

import shanghai_art as art_
from arches import offset
from lit_kit import FLOOR_Y, M, X
from lit_parts import fluted, petals, pictures, pillow, reveal, slab
from lit_rooms import BRASS, Room, lotus, side
from lit_set import curve

A = 18.0                                        # how far each wall stands from the table
SPRING, HALF, DEEP = 2.35, 6.3, 1.1             # the great arch: where it begins to turn, half its width, how thick the wall is
FIELD = (1.02, 8.92)                            # the walls between dado and frieze
FRIEZE = (9.0, 9.76)
CEIL = (11.0, 11.75, 12.55)                     # the ceiling goes up in three steps
STAGE = FLOOR_Y + 0.46
RIVER, QUAY, FAR = art_.RIVER, art_.QUAY, art_.FAR
CITY = art_.CITY                                # the waterfront is built in its own measures, this much of ours
PLACES = {**art_.layout()[2], **art_.layout(art_.SHINE)[2]}
SKY = art_.SKY
pic = pictures(PLACES)

LACQUER = M('plain', '#160f0e', 0.15)
SATIN = M('plain', '#1d1412', 0.34)
GILT = M('plain', '#c4933c', 0.42)              # broad gold leaf: a warm satin, not a mirror
GILTD = M('plain', '#a97a2e', 0.45)
CREAM = M('plain', '#d9c39c', 0.75)
PLUM = M('cloth', '#74264f', 0.9)
PLUMD = M('cloth', '#4d1a37', 0.9)
TEAL = M('cloth', '#1c5a5e', 0.9)
ROSY = M('plain', '#5a2416', 0.14)              # polished rosewood
STONE = M('pale', '#cdbb98', 0.9)
WHITE = M('plain', '#f2ead9', 0.25)
CHROME = M('plain', '#e2e2e0', 0.12, 1.0)
SILVER = M('plain', '#d9d6ce', 0.20, 1.0)
CLEAR = M('glass', '#eef4f0', 0.04, emit=0.06)
DARK = M('plain', '#0c0808', 0.5)


def rect(x0, x1, y0, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def arch(w, foot, spring, n=28, cx=0.0):
    """A round arch: from its left foot up, over and down again."""
    return [(cx - w, foot)] + [(cx - w * math.cos(math.pi * i / n), spring + w * math.sin(math.pi * i / n)) for i in range(n + 1)] + [(cx + w, foot)]


def shanghai(seed=61):
    R = Room(seed)
    S, P, rnd = R.S, R.P, R.rnd
    F = X()
    glow = lambda c, k=1.0: M('glow', c, emit=k)
    front, left, back, right = (side(k, A) for k in (0, 2, 4, 6))
    C = F.at(0, QUAY * (1 - CITY), -FAR * (1 - CITY), scale=CITY)

    def shine(B, V, name, *a, emit=1.0, **kw):
        """A picture that is lit from behind."""
        pic(B, V, name, *a, slot='view', emit=emit, **kw)

    def rod(V, pts, r=0.030, m=BRASS, seg=6):
        P.tube(m, V, pts, r, seg)

    def bow(m, V, cy, prof, seg=30, cx=0.0, a0=math.pi, a1=2 * math.pi, hard=30, B=None):
        """A moulding round an arch: its section is (from the middle, out from the wall)."""
        (B or P).lathe(m, V.at(cx, cy, 0, pitch=math.pi / 2), prof, 0, 0, 0, seg, 1.0, hard, (a0, a1))

    def uplit(n, k0, k1, y0, y1):
        """What was made since `n` shines more at its foot than at its head."""
        for i in range(n, len(P.fin)):
            t = min(1.0, max(0.0, (P.pos[i][1] - y0) / (y1 - y0)))
            P.fin[i] = (P.fin[i][0], P.fin[i][1], P.fin[i][2] * (k0 + (k1 - k0) * t))

    # ---------------------------------------------------------------- what every wall is made of

    def leafed(V, x0, x1, y0, y1, z=0.0, s=0.66):
        """Gold leaf laid square by square, no two of quite the same tone."""
        c = S.chart()
        nx, ny = max(1, round((x1 - x0) / s)), max(1, round((y1 - y0) / s))
        w, h = (x1 - x0) / nx, (y1 - y0) / ny
        for i in range(nx):
            for j in range(ny):
                q = rect(x0 + i * w, x0 + (i + 1) * w, y0 + j * h, y0 + (j + 1) * h)
                k = rnd.gauss(1.0, 0.075)
                S.poly(M('plain', '#b98a3e', rnd.uniform(0.34, 0.50)).stain(max(0.80, min(1.2, k))), V, [(a, b, z) for a, b in q], (0, 0, 1), None, c, q)
        return c

    def bead(V, x0, x1, y0, y1, z=0.05, w=0.05, m=BRASS):
        P.frame(m, V, x0, x1, y0, y1, [(0.0, 0.0), (0.0, z), (w * 0.4, z + 0.02), (w, z), (w, 0.0)])

    def panel(V, x0, x1, blossom=None, flip=False, y0=FIELD[0], y1=FIELD[1]):
        """Black lacquer round a field of gold leaf, winter plum in ink across it."""
        e = 0.34
        S.face(SATIN, V, rect(x0, x1, y0, y1), 0.0, [rect(x0 + e, x1 - e, y0 + e, y1 - e)])
        c = leafed(V, x0 + e, x1 - e, y0 + e, y1 - e, -0.03)
        bead(V, x0 + e - 0.03, x1 - e + 0.03, y0 + e - 0.03, y1 - e + 0.03, 0.03, 0.06)
        bead(V, x0 + 0.14, x1 - 0.14, y0 + 0.14, y1 - 0.14, 0.012, 0.025)
        if blossom:
            w = x1 - x0 - 2 * e
            h = min(w * 720 / 380, y1 - y0 - 2 * e)
            R.paint(V, c, PLACES['branch'], x0 + e, x1 - e, y0 + e, y0 + e + h, -0.03, flip, m=M('paint', rough=0.55))

    def pier(V, x, w=1.72, lamp=True):
        """A pier of black lacquer: gold wire inlaid in its face, stepped sides, over it a fan of frosted glass."""
        y0, y1, z = FIELD[0], FIELD[1], 0.30
        c = S.face(LACQUER, V, rect(x - w / 2, x + w / 2, y0, y1), z)
        for s in (-1, 1):
            a = x + s * w / 2
            S.quad(LACQUER, V, (a, y0, z), (a, y0, 0.16), (a, y1, 0.16), (a, y1, z), 'y', (s, 0, 0))
            q = sorted((a, a + s * 0.16))
            P.block(GILT, V, *q, y0, y1, 0.0, 0.16, 0.012, 'y', 'z-y-y+')
        iw = w - 0.40
        ih = iw * 620 / 132
        R.paint(V, c, PLACES['inlay'], x - iw / 2, x + iw / 2, y0 + 0.28, y0 + 0.28 + ih, z, m=M('paint', rough=0.32))
        if lamp:
            fanlight(V, x, y1 - 1.12, z)

    def fanlight(V, x, y, z, k=1.0, power=70, n=7):
        """A wall lamp of the day: blades of frosted glass that open upward from a stepped brass foot."""
        for i, (r, h) in enumerate(((0.10, 0.10), (0.16, 0.10), (0.22, 0.09), (0.29, 0.06))):
            yy = y - 0.36 + 0.09 * i
            P.lathe(BRASS, V, [(0.0, 0.0), (r, 0.0), (r, h), (0.0, h)], x, yy, z + 0.02, 14, k, 34, (0, math.pi))
        for i in range(n):
            t = (i - (n - 1) / 2) / ((n - 1) / 2)
            a = math.pi / 2 - t * 0.98
            L = k * (1.02 - 0.22 * abs(t) ** 1.5)
            d, sd = (math.cos(a), math.sin(a)), (-math.sin(a), math.cos(a))
            zz = z + 0.10 + 0.24 * (1 - t * t)
            pt = lambda u, v: (x + d[0] * u + sd[0] * v, y + d[1] * u + sd[1] * v, zz + 0.10 * u)
            n0 = len(P.fin)
            for (u0, w0), (u1, w1) in (((0.05, 0.035), (0.45, 0.10)), ((0.45, 0.10), (0.82, 0.15)), ((0.82, 0.15), (1.0, 0.07))):
                for s in (-1, 1):                                        # each blade has a fold down its middle
                    q = [pt(u0 * L, 0), pt(u0 * L, s * w0 * k), pt(u1 * L, s * w1 * k), pt(u1 * L, 0)]
                    q = [(a_, b_, c_ + (0.05 if j in (0, 3) else 0)) for j, (a_, b_, c_) in enumerate(q)]
                    P.poly(glow('#ffdcaa', 1.0), V, q[::s], (0, 0, 1))
            uplit(n0, 2.3, 0.75, y, y + k)
        R.halo(V, (x, y + 0.45 * k, z + 0.4), 2.3 * k, '#8a5c30', 0.0)
        if power:
            R.lamp(V, (x, y + 0.75 * k, z + 0.55), '#ffd09a', power, 0.22)

    def base(V, spans, rails=None):
        """The foot of a wall: black lacquer in long low panels between lines of gold. `rails`: where the lines at its head
        run, for a wall whose windows reach below them and which brings its own lacquer."""
        y0, y1 = FLOOR_Y, FIELD[0]
        for a, b in spans:
            if not rails:
                S.face(LACQUER, V, rect(a, b, y0, y1), 0.0)
            P.block(LACQUER, V, a, b, y0, y0 + 0.34, 0, 0.12, 0.012, 'x', 'z-y-x-x+')
            rod(V, [(a, y0 + 0.36, 0.02), (b, y0 + 0.36, 0.02)], 0.028, BRASS, 5)
        for a, b in rails or spans:
            for y, r in ((y1 - 0.16, 0.028), (y1 - 0.30, 0.016), (y1 - 0.40, 0.016)):
                rod(V, [(a, y, 0.02), (b, y, 0.02)], r, BRASS, 5)
            P.block(GILT, V, a, b, y1 - 0.05, y1 + 0.03, 0, 0.09, 0.012, 'x', 'z-x-x+')

    def round_light(V, cy, r, t, z, to, color, power, ln):
        """A strip of light laid along an arch at the angle `t`. `to`: how far in toward the middle and back into the wall it aims."""
        T = V.at(-r * math.cos(t), cy + r * math.sin(t), z, roll=math.pi / 2 - t)
        R.area(T, (0, 0, 0), (0, -to[0], -to[1]), color, power, ln, 0.10)

    def strip(V, a, b, m=None):
        S.face(m or SATIN, V, rect(a, b, FIELD[0], FIELD[1]), 0.0)
        if b - a > 2.4:
            e = 0.28
            for q, k in ((0.0, 0.05), (0.18, 0.022)):
                bead(V, a + e + q, b - e - q, FIELD[0] + e + q, FIELD[1] - e - q, 0.02, k)

    def head(V, a=-A, b=A):
        """The running band of lotus under the steps that carry the ceiling."""
        c = S.face(LACQUER, V, rect(a, b, FIELD[1], FRIEZE[1] + 0.06), 0.0)
        h = FRIEZE[1] - FRIEZE[0]
        n = max(1, round((b - a) / (h * 760 / 96)))
        w = (b - a) / n
        for i in range(n):
            R.paint(V, c, PLACES['frieze'], a + w * i, a + w * (i + 1), FRIEZE[0], FRIEZE[1], 0.0, m=M('paint', rough=0.35))
        P.block(GILT, V, a, b, FIELD[1] - 0.02, FRIEZE[0] - 0.01, 0, 0.10, 0.012, 'x', 'z-x-x+')
        steps = [(0.0, 9.82), (0.22, 9.82), (0.22, 10.02), (0.44, 10.02), (0.44, 10.22), (0.70, 10.22), (0.70, 10.46), (0.62, 10.46), (0.62, 10.36), (0.0, 10.36)]
        S.run(LACQUER, V, steps, [(a, 0.0), (b, 0.0)], (None, None))
        for d, y in ((0.22, 9.84), (0.44, 10.04), (0.70, 10.24)):
            rod(V, [(a + d, y, d + 0.004), (b - d, y, d + 0.004)], 0.030, BRASS, 5)

    # ---------------------------------------------------------------- the ceiling

    def ceiling():
        """Three broad steps with light hidden behind the lip of each, and a sun of gold flutes over the table."""
        top = F.at(0, 0, 0, pitch=math.pi / 2)                            # local y runs along z, local z looks down
        lay = lambda y: F.at(0, y, 0, pitch=math.pi / 2)
        sq = lambda r: rect(-r, r, -r, r)
        del top
        r1, r2 = 12.9, 8.9
        S.face(CREAM, lay(CEIL[0]), sq(A), 0.0, [sq(r1)])
        S.face(CREAM, lay(CEIL[1]), sq(r1 + 0.02), 0.0, [sq(r2)])
        S.face(CREAM, lay(CEIL[2]), sq(r2 + 0.02), 0.0)
        for r, lo, hi in ((r1, CEIL[0], CEIL[1]), (r2, CEIL[1], CEIL[2])):
            for k in (0, 2, 4, 6):
                V = side(k, r)
                S.quad(CREAM, V, (-r, lo, 0), (r, lo, 0), (r, hi, 0), (-r, hi, 0), 'x', (0, 0, 1))
                # the lip: black below, gold at its edge
                q = r - 0.52
                S.quad(LACQUER, V, (-r, lo - 0.10, 0), (r, lo - 0.10, 0), (q, lo - 0.10, 0.52), (-q, lo - 0.10, 0.52), 'x', (0, -1, 0))
                P.block(GILT, V, -q, q, lo - 0.13, lo + 0.10, 0.52, 0.58, 0.01, 'x', 'z-x-x+')
                P.block(GILTD, V, -r - 0.3, r + 0.3, lo - 0.05, lo, -0.34, 0.0, 0.01, 'x', 'z-y+x-x+')
                for e in (-0.5, 0.5):
                    R.area(V, (e * r, lo + 0.16, 0.30), (e * r, hi, 2.4), '#ffcf96', 74 if r == r1 else 58, r * 0.96, 0.12)
        for k in (0, 2, 4, 6):                                            # and one behind the cornice
            V = side(k, A)
            for e in (-0.5, 0.5):
                R.area(V, (e * A, 10.52, 0.34), (e * A, CEIL[0], 2.6), '#ffcb90', 62, A * 0.95, 0.12)
        # the sun
        T = lay(CEIL[2] - 0.02)
        n = 40
        for r0, r1_, h0, h1, m, off in ((1.55, 4.3, 0.05, 0.16, GILT, 0.0), (0.62, 1.9, 0.10, 0.24, GILTD, 0.5)):
            c = S.chart()
            for i in range(n):
                a0, am, a1 = (2 * math.pi * (i + off + q) / n for q in (0.0, 0.5, 1.0))
                rr = r1_ * (1.0 if i % 2 == 0 else 0.86)
                pt = lambda r, a, h: (r * math.cos(a), r * math.sin(a), h)
                for a, b, s in ((a0, am, -1), (am, a1, 1)):
                    ha, hb = (0.0, 1.0) if s < 0 else (1.0, 0.0)
                    q = [pt(r0, a, h0 * ha), pt(rr, a, h1 * ha), pt(rr, b, h1 * hb), pt(r0, b, h0 * hb)]
                    t = (a + b) / 2
                    S.poly(m, T, q, (s * math.sin(t) * 0.55, -s * math.cos(t) * 0.55, 1.0), None, c, [(x, y) for x, y, _ in q])
        # lines of gold round the field, a fan in each corner
        for q, k in ((0.55, 0.07), (0.80, 0.03)):
            P.frame(GILT, T, -r2 + q, r2 - q, -r2 + q, r2 - q, [(0.0, 0.0), (0.0, 0.035), (k, 0.035), (k, 0.0)])
        for sx in (-1, 1):
            for sy in (-1, 1):
                cx, cy = sx * (r2 - 0.95), sy * (r2 - 0.95)
                for i in range(9):
                    a, b, m = (math.pi / 2 * (i + e) / 9 for e in (0.10, 0.90, 0.5))
                    r = 2.7 - 0.45 * (i % 2)
                    q = [(cx - sx * k * math.cos(t), cy - sy * k * math.sin(t), 0.03) for k, t in ((0.55, a), (r, a), (r + 0.10, m), (r, b), (0.55, b))]
                    P.poly(GILT if i % 2 == 0 else GILTD, T, q if sx * sy > 0 else q[::-1], (0, 0, 1))
        P.lathe(BRASS, F, [(0.0, -0.52), (0.10, -0.50), (0.14, -0.40), (0.34, -0.36), (0.38, -0.26), (0.60, -0.22), (0.66, -0.10), (0.72, 0.0)], 0, CEIL[2], 0, 24)
        rod(F, [(0, CEIL[2] - 0.45, 0), (0, 9.36, 0)], 0.036, BRASS, 8)

    # ---------------------------------------------------------------- before you: the arch, two windows, the terrace

    def stepped(x0, x1, y0, y1, k=0.62):
        """A window whose head goes up in steps."""
        return [(x0, y0), (x1, y0), (x1, y1 - 2 * k), (x1 - k, y1 - 2 * k), (x1 - k, y1 - k), (x1 - 2 * k, y1 - k), (x1 - 2 * k, y1),
                (x0 + 2 * k, y1), (x0 + 2 * k, y1 - k), (x0 + k, y1 - k), (x0 + k, y1 - 2 * k), (x0, y1 - 2 * k)]

    WIN = (9.55, 14.35, -0.55, 7.85)

    def drape(V, x0, x1, top, tie, foot, z, m, folds=9, s=1, sweep=0.0):
        """A curtain drawn to one side: it hangs from `top(u)`, is gathered at `tie` (x, y, half width) and falls to `foot`."""
        n = folds * 4
        tx, ty, tw = tie

        def at(u, v):
            q = u - 0.5
            y0 = top(u)[1]
            if v < 0.62:
                t = v / 0.62
                e = t * t * (3 - 2 * t)
                x = top(u)[0] + (tx + 2 * q * tw - top(u)[0]) * e ** 1.15
                y = y0 + (ty + sweep * q - y0) * t
                full = 0.17 * (1 - 0.55 * e)
            else:
                t = (v - 0.62) / 0.38
                spread = 1 + 0.75 * math.sin(math.pi * min(1.0, t * 0.62))
                x = tx + 2 * q * tw * spread
                y = ty + sweep * q * (1 - t) + (foot - ty) * t
                full = 0.075 + 0.05 * t
            w = math.sin(2 * math.pi * folds * u) + 0.35 * math.sin(4 * math.pi * folds * u + 1.0)
            return (x, y, z + full * w * (0.35 + 0.65 * min(1.0, v * 6)))
        S.grid(m, V, at, n, 14, abs(x1 - x0) * 1.5, abs(top(0.5)[1] - foot), (0, 0, 1))
        rod(V, [(tx - tw - 0.06, ty - 0.02, z - 0.05), (tx - tw * 0.6, ty - 0.05, z + 0.24), (tx, ty - 0.06, z + 0.29), (tx + tw * 0.6, ty - 0.05, z + 0.24), (tx + tw + 0.06, ty - 0.02, z - 0.05)], 0.055, GILT, 6)
        for d in (-0.10, 0.12):
            tassel_(V, tx + d + s * 0.05, ty - 0.10, z + 0.32, 0.85 if d < 0 else 1.0)

    def tassel_(V, x, y, z, k=1.0):
        P.lathe(GILT, V, [(0.0, 0.0), (0.05, -0.02), (0.075, -0.09), (0.05, -0.15), (0.06, -0.17), (0.085, -0.20), (0.105, -0.44), (0.095, -0.58), (0.0, -0.58)][::-1], x, y, z, 9, k)

    def view_wall():
        V = front
        w0, w1, y0, y1 = WIN
        hole = arch(HALF, FLOOR_Y, SPRING)
        wins = [stepped(w0, w1, y0, y1), [(-x, y) for x, y in stepped(w0, w1, y0, y1)][::-1]]
        R1 = 7.02
        # behind the rays, and round the windows
        S.face(SATIN, V, [(-R1, FLOOR_Y), *offset(hole, 0.10), (R1, FLOOR_Y), (R1, FIELD[1]), (-R1, FIELD[1])], 0.0)
        reveal(S, LACQUER, V, hole, 0.0, -DEEP, 0.10)
        for s, h in ((1, wins[0]), (-1, wins[1])):
            a, b = sorted((s * 8.86, s * A))
            S.face(SATIN, V, rect(a, b, FLOOR_Y, FIELD[1]), 0.0, [offset_box(h, 0.09)])
            S.face(SATIN, V, rect(*sorted((s * R1, s * 8.86)), FLOOR_Y, FIELD[1]), 0.0)
            reveal(S, LACQUER, V, h, 0.0, -DEEP * 0.7, 0.09, closed=True)
            for d, zz, r in ((0.20, 0.03, 0.030), (0.34, 0.02, 0.016)):
                q = offset_box(h, d)
                rod(V, [(x, y, zz) for x, y in q + [q[0]]], r, BRASS, 5)
        # the great arch: steps of lacquer and gold, then rays of gold leaf up to the frieze
        for r, r_, z0, z1, m in ((HALF, HALF + 0.20, -0.20, 0.34, GILT), (HALF + 0.20, HALF + 0.40, 0.0, 0.24, LACQUER), (HALF + 0.40, HALF + 0.50, 0.0, 0.17, GILT)):
            bow(m, V, SPRING, [(r, z0), (r, z1), (r_, z1), (r_, 0.0)], 44)
            for s in (-1, 1):
                P.block(m, V, *sorted((s * r, s * r_)), FLOOR_Y, SPRING, min(0, z0), z1, 0.0, 'y', 'z-y-y+')
        n = 34
        c = S.chart()
        ri = HALF + 0.52
        for i in range(n):
            a = [math.pi * (i + q) / n for q in (0.0, 0.5, 1.0)]

            def out(t):
                """Where a ray at the angle t meets the frame of the field."""
                k = min((R1 - 0.06) / max(1e-6, abs(math.cos(t))), (FIELD[1] - 0.06 - SPRING) / max(1e-6, math.sin(t)))
                return max(ri + 0.02, k)
            for (t0, t1, s) in ((a[0], a[1], 1), (a[1], a[2], -1)):
                h0, h1 = (0.0, 1.0) if s > 0 else (1.0, 0.0)
                e0, e1 = out(t0), out(t1)
                pt = lambda r, t, h: (-r * math.cos(t), SPRING + r * math.sin(t), h)
                q = [pt(ri, t0, 0.02 + 0.04 * h0), pt(ri, t1, 0.02 + 0.04 * h1), pt(e1, t1, 0.02 + 0.13 * h1), pt(e0, t0, 0.02 + 0.13 * h0)]
                t = (t0 + t1) / 2
                S.poly(GILT if i % 2 else M('plain', '#d2a24a', 0.40), V, q[::-1], (-s * math.sin(t) * 0.7, -s * math.cos(t) * 0.7, 1.0), None, c, [(x, y) for x, y, _ in q][::-1])
        for i in range(17):                                               # light from behind the arch's last step
            round_light(V, SPRING, ri + 0.05, math.pi * (i + 0.5) / 17, 0.30, (-3.0, 0.8), '#ffc988', 8.5, 1.2)
        for s in (-1, 1):
            pier(V, s * 7.94)
            pier(V, s * 15.92, lamp=False)
        base(V, [(-A, -HALF - 0.52), (HALF + 0.52, A)], [(-A, -14.75), (-9.15, -HALF - 0.52), (HALF + 0.52, 9.15), (14.75, A)])
        head(V)
        # metalwork in the windows: a fountain of brass that rises and falls back
        for s in (-1, 1):
            cx = s * (w0 + w1) / 2
            T = V.at(cx, y0, -DEEP * 0.52)
            hw, h = (w1 - w0) / 2, y1 - y0
            for x in (-hw + 0.03, hw - 0.03):
                P.block(BRASS, T, x - 0.03, x + 0.03, 0, h - 1.24, -0.04, 0.04, 0, 'y')
            for j, (r, top) in enumerate(((0.62, 6.75), (1.22, 5.65), (1.82, 4.45))):
                for q in (-1, 1):
                    rod(T, [(q * r, 0, 0), (q * r, top - r, 0)], 0.034, BRASS, 6)
                rod(T, [(-r * math.cos(math.pi * i / 14), top - r + r * math.sin(math.pi * i / 14), 0) for i in range(15)], 0.034, BRASS, 6)
            rod(T, [(0, 0, 0), (0, h - 0.02, 0)], 0.040, BRASS, 6)
            for y in (1.55, 3.1):
                rod(T, [(-hw, y, 0), (hw, y, 0)], 0.026, BRASS, 5)
            for y, r in ((h - 1.02, 0.24), (3.1, 0.17), (1.55, 0.17)):
                P.lathe(BRASS, T.at(0, y, 0, pitch=math.pi / 2), [(0.0, 0.07), (r * 0.6, 0.07), (r, 0.04), (r, -0.04), (r * 0.6, -0.07), (0.0, -0.07)][::-1], seg=16)
            P.quad(M('glass', '#cfe0dc', 0.04, emit=0.02), T, (-hw, 0, -0.10), (hw, 0, -0.10), (hw, h - 1.24, -0.10), (-hw, h - 1.24, -0.10), None, (0, 0, 1))
        # plum velvet in the arch, held back with gold
        for s in (-1, 1):
            def top(u, s=s):
                t = math.radians(20 + 50 * (u if s < 0 else 1 - u))       # along the arch from its shoulder toward the crown
                return (s * (HALF - 0.05) * math.cos(t), SPRING + (HALF - 0.05) * math.sin(t))
            drape(V, 0, 5.2, top, (s * 5.72, 0.75, 0.42), FLOOR_Y + 0.03, -0.62, PLUM, 9, s, 0.5)

    def offset_box(poly_, d):
        from lit_parts import ring as grow
        return grow(poly_, d)

    def terrace():
        """Black and ivory squares, a low parapet with a bronze rail, globes on its piers, trees in tubs."""
        z0, z1, w = -A - DEEP + 0.05, -23.2, 21.0
        n, m_ = 5, 26
        a, b = (z0 - z1) / n, 2 * w / m_
        for i in range(n):
            for j in range(m_):
                x, z = -w + j * b, z0 - i * a
                m = M('pale', '#e2d4b8', 0.35) if (i + j) % 2 else M('marble', '#8f8f8f', 0.26)
                y = FLOOR_Y + 0.05                                        # a low step up, over the hall's own floor
                P.quad(m, F, (x, y, z), (x + b, y, z), (x + b, y, z - a), (x, y, z - a), 'x', (0, 1, 0))
        P.block(M('plain', '#7a5426', 0.4, 1.0), F, -HALF, HALF, FLOOR_Y, FLOOR_Y + 0.062, z0 - 0.02, z0 + 0.12, 0.015, 'x', 'y-x-x+')
        V = F.at(0, 0, z1)
        y1 = -0.30
        for i in range(10):
            x = -w + 4.2 * i
            x1 = x + 4.2
            P.quad(STONE, V, (x, FLOOR_Y, 0), (x1, FLOOR_Y, 0), (x1, y1 - 0.12, 0), (x, y1 - 0.12, 0), 'x', (0, 0, 1))
            P.frame(STONE, V, x + 0.56, x1 - 0.56, FLOOR_Y + 0.20, y1 - 0.26, [(0.0, 0.0), (0.0, 0.05), (0.07, 0.05), (0.09, 0.0)])
            pic(P, V, 'medal', (x + x1) / 2 - 0.42, (x + x1) / 2 + 0.42, FLOOR_Y + 0.26, FLOOR_Y + 1.10, 0.03, 0.35, slot='paint')
            P.block(STONE, V, x, x1, y1 - 0.12, y1, -0.34, 0.12, 0.03, 'x', 'y-x-x+')
            rod(V, [(x, 0.12, -0.10), (x1, 0.12, -0.10)], 0.07, M('plain', '#7a5426', 0.4, 1.0), 8)
            for q in (0.9, 2.1, 3.3):
                rod(V, [(x + q, y1, -0.10), (x + q, 0.10, -0.10)], 0.045, M('plain', '#7a5426', 0.4, 1.0), 6)
        for i in range(11):
            x = -w + 4.2 * i
            P.block(STONE, V, x - 0.34, x + 0.34, FLOOR_Y, 0.20, -0.44, 0.24, 0.04, 'y', 'y-')
            P.block(STONE, V, x - 0.40, x + 0.40, 0.20, 0.32, -0.50, 0.30, 0.03, 'x')
            if i % 2 == 0 or abs(x) > 12:
                continue
            globe(V.at(x, 0.32, -0.10))
        for x in (-8.4, 8.4, -12.9, 12.9):                                # clipped box in tubs of black and gold
            T = F.at(x, 0, -21.6)
            P.lathe(LACQUER, T, [(0.0, 0.0), (0.52, 0.0), (0.62, 0.86), (0.66, 0.88), (0.66, 0.98), (0.0, 0.98)], 0, FLOOR_Y, 0, 16)
            for h in (0.10, 0.74):
                P.tube(BRASS, T, [((0.535 + 0.10 * h) * math.cos(2 * math.pi * i / 16), FLOOR_Y + h, (0.535 + 0.10 * h) * math.sin(2 * math.pi * i / 16)) for i in range(16)], 0.022, 4, closed=True)
            for r, y in ((0.86, 1.60), (0.62, 2.72), (0.38, 3.52)):
                bush(T, r, FLOOR_Y + y)

    def bush(T, r, y, n=74):
        """A ball of box, leaf by leaf."""
        P.ball(M('leaf', '#1a2c18', 0.8), T, 0, y, 0, r * 0.90, 12, 8)
        for i in range(n):
            h = 1 - 2 * (i + 0.5) / n
            a, q = i * 2.39996, math.sqrt(1 - h * h)
            d = Vector((q * math.cos(a), h, q * math.sin(a)))
            u = d.cross(Vector((0.3, 1, 0.2))).normalized()
            v = d.cross(u)
            c = d * r + Vector((0, y, 0))
            t = rnd.uniform(0, 6.3)
            u, v = u * math.cos(t) + v * math.sin(t), v * math.cos(t) - u * math.sin(t)
            s = r * 0.30
            P.poly(M('leaf', '#4c6a38', 0.6).stain(rnd.uniform(0.6, 1.35)), T, [tuple(c - u * s), tuple(c - v * s * 0.4 + d * s * 0.3), tuple(c + u * s), tuple(c + v * s * 0.4 + d * s * 0.3)], tuple(d))

    def globe(T, r=0.36, power=26):
        P.lathe(BRASS, T, [(0.0, 0.0), (0.22, 0.0), (0.24, 0.05), (0.12, 0.12), (0.07, 0.24), (0.07, 0.86), (0.11, 0.90), (0.20, 0.96), (0.22, 1.02), (0.0, 1.04)], seg=12)
        n0 = len(P.fin)
        P.ball(glow('#ffe6b8', 1.7), T, 0, 1.02 + r * 0.92, 0, r, 16, 10)
        P.tube(BRASS, T, [(r * 1.01 * math.cos(2 * math.pi * i / 18), 1.02 + r * 0.92, r * 1.01 * math.sin(2 * math.pi * i / 18)) for i in range(18)], 0.014, 4, closed=True)
        P.lathe(BRASS, T, [(0.0, 0.0), (0.07, 0.0), (0.03, 0.08), (0.0, 0.16)], 0, 1.02 + r * 1.90, 0, 8)
        del n0
        R.halo(T, (0, 1.02 + r * 0.92, 0), 2.2, '#7a5630', 0.0)
        R.lamp(T, (0, 1.9 + r, 0.1), '#ffd6a0', power, r)

    # ---------------------------------------------------------------- the river and what stands along it

    def river():
        for i in range(6):
            for j in range(3):
                x0, x1 = -120 + 40 * i, -80 + 40 * i
                z0, z1 = (-23.4, -40.0, -64.0, -99.0)[j:j + 2]
                P.quad(M('water', '#020103', 0.030), F, (x0, RIVER, z0), (x1, RIVER, z0), (x1, RIVER, z1), (x0, RIVER, z1), None, (0, 1, 0))

    def bank():
        """The far side: an embankment with its trees and lamps, and the fronts behind it in floodlight."""
        for i in range(12):
            x = -120 + 20 * i
            shine(P, F.at(x, 0, -FAR + 1.6), 'quay', 0, 20, RIVER - 0.05, 0.70, 0.0, 0.9, emit=1.0)
            for q in range(6):
                if abs(x + 20 * (q * 2 + 1) / 12) < 62:
                    R.halo(F, (x + 20 * (q * 2 + 1) / 12, 0.48, -FAR + 1.8), 1.5, '#7a5226', 0.0)
        for name, x, w, h in art_.BUND:
            T = C.at(x, 0, -FAR)
            shine(P, T, name, -w / 2, w / 2, QUAY, QUAY + h, 0.0, 0.9, emit=1.35)
            for s in (-1, 1):
                E = C.at(x + s * w / 2, 0, -FAR - (0 if s > 0 else 9), yaw=s * math.pi / 2)
                shine(P, E, 'row', 0, 9, QUAY, QUAY + h, 0.0, 0.9, emit=0.9)
        for i in range(38):                                               # the streets behind, dark but for a window here and there
            x = -176 + 9.4 * i + rnd.uniform(-1.5, 1.5)
            h = rnd.uniform(6.0, 9.5) if abs(x) < 58 else rnd.uniform(4.0, 8.5)
            u = rnd.choice((0.0, 0.25, 0.5))
            shine(P, C.at(x, 0, -FAR - (3.5 if abs(x) < 58 else 1.0)), 'row', 0, 9.6, QUAY, QUAY + h, 0.0, 0.9, emit=0.85, at=(u, 0.0, u + 0.5, min(1.0, h / 9)))
        crowns()

    high = lambda y: QUAY + (y - QUAY) * CITY                             # its heights as the room measures them

    def stone(T, prof, y, seg=20, k0=1.6, k1=0.5, tint='#ffd690'):
        """A dome or a turret in floodlight."""
        n = len(P.fin)
        P.lathe(M('view', tint, 0.9, emit=1.0), T, prof, 0, y, 0, seg, 1.0, 40, region=PLACES['slab'])
        uplit(n, k0, k1, high(y + prof[0][1]), high(y + prof[-1][1]))

    def storey(x, z, w, y0, y1, k0=1.6, k1=0.7, tint='#ffd690', name='slab'):
        n = len(P.fin)
        shine(P, C.at(x, 0, z), name, -w / 2, w / 2, y0, y1, 0.0, 0.9, tint=tint, emit=1.0)
        for s in (-1, 1):
            shine(P, C.at(x + s * w / 2, 0, z - w / 2 * 1.0 + s * -w / 2 * 0.0, yaw=s * math.pi / 2), name, -w / 2, w / 2, y0, y1, 0.0, 0.9, tint='#b98a50', emit=0.8)
        uplit(n, k0, k1, high(y0), high(y1))

    def crowns():
        """What each of them wears."""
        at = {n: (x, QUAY + h, w) for n, x, w, h in art_.BUND}
        z = -FAR
        # the wide bank: a drum of columns, a ribbed dome, a lantern
        x, y, w = at['dome']
        T = C.at(x, 0, z - 4.0)
        stone(T, [(3.7, 0.0), (3.7, 0.5), (3.3, 0.5), (3.3, 1.7), (3.65, 1.7), (3.65, 2.0)], y, 24, 1.5, 0.9)
        for i in range(10):
            a = math.pi * (i + 0.5) / 10
            P.block(glow('#ffdc9a', 1.0), T, 3.42 * math.cos(a) - 0.10, 3.42 * math.cos(a) + 0.10, y + 0.55, y + 1.65, 3.42 * math.sin(a) - 0.1, 3.42 * math.sin(a) + 0.1, 0, 'y', 'z-y-y+')
        stone(T, [(3.3 * math.cos(t), 2.0 + 2.7 * math.sin(t)) for t in (math.pi / 2 * i / 7 for i in range(7))] + [(0.62, 4.62)], y, 24, 1.35, 0.42, '#f2dca8')
        stone(T, [(0.62, 4.6), (0.62, 5.3), (0.78, 5.32), (0.5, 5.7), (0.0, 5.95)], y, 10, 1.7, 0.8)
        # the clock tower: faces on three sides, steps, a flagstaff
        x, y, w = at['clock']
        for s, dz, dx, yaw in ((0, 0.4, 0, 0), (1, -2.0, 2.4, math.pi / 2), (-1, -2.0, -2.4, -math.pi / 2)):
            shine(P, C.at(x + dx, 0, z + dz, yaw=yaw), 'tower', -2.4, 2.4, y, y + 7.0, 0.0, 0.9, emit=1.45 if s == 0 else 0.9)
        storey(x, z - 0.2, 3.8, y + 7.0, y + 8.1, 1.7, 0.9)
        storey(x, z - 0.7, 2.7, y + 8.1, y + 9.0, 1.7, 0.9)
        storey(x, z - 1.1, 1.6, y + 9.0, y + 9.8, 1.6, 0.8)
        P.block(glow('#c9a060', 0.8), C, x - 0.06, x + 0.06, y + 9.8, y + 12.0, z - 2.0, z - 1.88, 0, 'y', 'z-y-')
        beacon((x, y + 12.1, z - 1.9), 0.9)
        # cupolas and turrets
        for name, xs, r, dz in (('club', (-5.4, 5.4), 1.15, -1.4), ('corner', (4.4,), 1.6, -1.7), ('union', (-4.4,), 1.25, -1.5), ('brick', (-4.0, 4.0), 1.0, -1.2)):
            x, y, w = at[name]
            for q in xs:
                T = C.at(x + q, 0, z + dz)
                stone(T, [(r, 0.0), (r, 0.9 * r), (r * 1.18, 0.95 * r), (r * 1.18, 1.10 * r)], y, 12, 1.6, 1.0)
                stone(T, [(r * 1.02 * math.cos(t), r * (1.10 + 1.15 * math.sin(t))) for t in (math.pi / 2 * i / 5 for i in range(6))], y, 12, 1.3, 0.5, '#e6c890')
                P.block(glow('#d8a860', 0.9), T, -0.05, 0.05, y + 2.2 * r, y + 3.3 * r, -0.05, 0.05, 0, 'y', 'z-y-')
        x, y, w = at['news']
        storey(x, z - 0.8, 4.2, y, y + 1.3, 1.5, 0.8)
        # the green pyramid
        x, y, w = at['north']
        storey(x, z - 0.6, 6.6, y, y + 1.2, 1.6, 0.8)
        storey(x, z - 1.2, 5.4, y + 1.2, y + 2.0, 1.6, 0.9)
        n = len(P.fin)
        P.lathe(glow('#4f9472', 1.0), C.at(x, 0, z - 4.0), [(3.72, 0.0), (2.7, 1.55), (1.25, 4.2), (0.35, 5.6), (0.0, 5.7)], 0, y + 2.0, 0, 4, 1.0, 20, (math.pi / 4, math.pi / 4 + 2 * math.pi))
        uplit(n, 1.05, 0.30, high(y + 2.0), high(y + 7.0))
        beacon((x, y + 7.9, z - 4.0), 0.8, '#ffd890')
        # the bank under its Chinese roof
        x, y, w = at['bank']
        for k, (ww, yy) in enumerate(((9.4, 0.0), (6.6, 1.25))):
            n = len(P.fin)
            T = C.at(x, 0, z - 3.4)
            q = [(-ww / 2, y + yy + 0.32), (-ww / 2 * 0.96, y + yy), (ww / 2 * 0.96, y + yy), (ww / 2, y + yy + 0.32), (ww / 2 * 0.80, y + yy + 0.60), (ww / 2 * 0.62, y + yy + 1.25), (-ww / 2 * 0.62, y + yy + 1.25), (-ww / 2 * 0.80, y + yy + 0.60)]
            P.poly(glow('#3f8f9a', 1.0), T, [(a, b, 3.8 - 0.6 * k) for a, b in q], (0, 0, 1))
            uplit(n, 1.5, 0.45, high(y + yy), high(y + yy + 1.25))
            P.quad(glow('#ffd28a', 1.6), T, (-ww / 2 * 0.95, y + yy - 0.05, 3.9 - 0.6 * k), (ww / 2 * 0.95, y + yy - 0.05, 3.9 - 0.6 * k), (ww / 2 * 0.95, y + yy + 0.10, 3.9 - 0.6 * k), (-ww / 2 * 0.95, y + yy + 0.10, 3.9 - 0.6 * k), None, (0, 0, 1))
        # the apartment tower beyond the creek, wings lower on either side, and the iron bridge
        x, y, w = at['mansion']
        for q, ww, h in ((-9.6, 5.0, 8.6), (9.6, 5.0, 8.6), (-13.4, 3.4, 5.6), (13.4, 3.4, 5.6)):
            shine(P, C.at(x + q, 0, z - 0.6), 'mansion', -ww / 2, ww / 2, QUAY, QUAY + h, 0.0, 0.9, emit=1.2, at=(0.0, 0.0, ww / 15, h / 15))
        storey(x, z - 0.6, 9.0, y, y + 1.2, 1.6, 0.8, '#e8a878')
        storey(x, z - 1.2, 5.6, y + 1.2, y + 2.1, 1.6, 0.8, '#e8a878')
        iron = glow('#6a4c3a', 0.9)
        for k, x0 in enumerate((53.2, 58.0)):
            top = lambda t: 0.5 + 2.1 * math.sin(math.pi * t)
            T = C.at(x0, QUAY + 0.55, z + 1.9)
            n = 8
            for i in range(n):
                a, b = i / n, (i + 1) / n
                for p0, p1, w_ in (((4.8 * a, top(a)), (4.8 * b, top(b)), 0.10), ((4.8 * a, 0.1), (4.8 * b, 0.1), 0.12), ((4.8 * a, 0.1), (4.8 * a, top(a)), 0.05), ((4.8 * a, 0.1 if i % 2 else top(a)), (4.8 * b, top(b) if i % 2 else 0.1), 0.05)):
                    d = Vector((p1[0] - p0[0], p1[1] - p0[1])).normalized()
                    e = (-d.y * w_, d.x * w_)
                    P.poly(iron, T, [(p0[0] - e[0], p0[1] - e[1], 0), (p1[0] - e[0], p1[1] - e[1], 0), (p1[0] + e[0], p1[1] + e[1], 0), (p0[0] + e[0], p0[1] + e[1], 0)], (0, 0, 1))
            for i in range(4):
                R.halo(T, (4.8 * (i + 0.5) / 4, 0.9, 0.3), 0.9, '#7a5226', 0.0)
        # a sign on a roof: red neon, the lotus
        T = C.at(-61.5, 0, z + 0.8)
        for i in range(9):
            a = math.pi * (0.08 + 0.84 * i / 8)
            L = 2.5 - 0.5 * abs(i - 4) / 4
            q = [(0, 0), (L * 0.55 * math.cos(a - 0.16), L * 0.55 * math.sin(a - 0.16)), (L * math.cos(a), L * math.sin(a)), (L * 0.55 * math.cos(a + 0.16), L * 0.55 * math.sin(a + 0.16))]
            for u, v in zip(q, q[1:] + q[:1]):
                P.tube(glow('#ff4a5c', 2.6), T, [(u[0], 8.6 + u[1], 0), (v[0], 8.6 + v[1], 0)], 0.055, 4)
        R.halo(T, (0, 9.8, 0.3), 5.0, '#58141c', 0.0)

    def beacon(p, k=1.0, color='#ff3020'):
        P.ball(glow(color, 3.0), C, *p, 0.13 * k, 6, 4)
        R.halo(C, p, 1.1 * k, '#7a140c' if color == '#ff3020' else '#5a4630', 0.0)

    def heaven():
        r, wide, foot_, top_ = SKY
        n = 22
        for i in range(n):
            a, b = (-wide + 2 * wide * j / n for j in (i, i + 1))
            pa, pb = ((r * math.sin(math.radians(t)), -r * math.cos(math.radians(t))) for t in (a, b))
            u0, v0, u1, v1 = PLACES['sky']
            ua, ub = u0 + (u1 - u0) * i / n, u0 + (u1 - u0) * (i + 1) / n
            P.poly(M('view', emit=1.0), F, [(pa[0], foot_, pa[1]), (pb[0], foot_, pb[1]), (pb[0], top_, pb[1]), (pa[0], top_, pa[1])], (-(pa[0] + pb[0]), 0, -(pa[1] + pb[1])), [(ua, v0), (ub, v0), (ub, v1), (ua, v1)])
        t = math.radians(art_.MOON[0])
        T = F.at(r * 0.985 * math.sin(t), art_.MOON[1], -r * 0.985 * math.cos(t), yaw=-t)
        u0, v0, u1, v1 = PLACES['moon']
        q = [2 * math.pi * i / 28 for i in range(28)]
        P.poly(M('view', emit=1.35), T, [(art_.MOON[2] * math.cos(a), art_.MOON[2] * math.sin(a), 0) for a in q], (0, 0, 1), [((u0 + u1) / 2 + (u1 - u0) * 0.48 * math.cos(a), (v0 + v1) / 2 + (v1 - v0) * 0.48 * math.sin(a)) for a in q])

    def junk(T, k=1.0, sails=((-1.6, 3.6, 2.2), (0.5, 4.8, 2.9), (2.3, 2.9, 1.6))):
        """A junk under sail: battens, patched canvas lit from the shore, a lantern at her stern."""
        hull = glow('#2a1814', 0.8)
        T = T.at(0, 0, 0, scale=k)
        P.poly(hull, T, [(-3.6, 1.25, 0.3), (-3.1, 0.0, 0.3), (2.7, 0.0, 0.3), (4.1, 0.95, 0.3), (2.6, 0.62, 0.3), (-1.8, 0.62, 0.3), (-2.2, 1.35, 0.3)], (0, 0, 1))
        P.poly(glow('#8a5a34', 0.8), T, [(-2.2, 1.35, 0.32), (-1.8, 0.62, 0.32), (2.6, 0.62, 0.32), (4.1, 0.95, 0.32), (4.1, 1.05, 0.32), (2.6, 0.72, 0.32), (-1.75, 0.74, 0.32), (-2.1, 1.45, 0.32)], (0, 0, 1))
        for x, h, w in sails:
            n = 5
            f = lambda t: (x - 0.30 * w * (1 - 0.25 * t), x + w * (0.72 - 0.30 * t), 0.95 + h * t)
            (a0, a1, ya), (b0, b1, yb) = f(0.02), f(0.98)
            P.poly(glow('#43201a', 0.6), T, [(a0 + 0.02, ya, 0.05), (a1 - 0.02, ya + 0.10 * w, 0.05), (b1 - 0.02, yb + 0.10 * w, 0.05), (b0 + 0.02, yb, 0.05)], (0, 0, 1))
            for i in range(n):
                a0, a1, ya = f(i / n)
                b0, b1, yb = f((i + 0.94) / n)
                c = ('#b8562e', '#a84a28', '#c4623a', '#b25030', '#bd5a34')[(i + int(x * 3)) % 5]
                P.poly(glow(c, 0.62 - 0.05 * i), T, [(a0, ya, 0.1), (a1, ya + 0.10 * w, 0.1), (b1, yb + 0.10 * w, 0.1), (b0, yb, 0.1)], (0, 0, 1))
        P.ball(glow('#ffd08a', 3.0), T, -3.2, 2.0, 0.35, 0.13, 7, 5)
        R.halo(T, (-3.2, 2.0, 0.4), 1.6, '#8a5a28', 0.0)

    def boats():
        with R.moving(kind='pass', along=(150, 0, 0), go=150, beat=172, wait=172 - 0.42 * 150):
            T = F.at(-75, RIVER, -70)                                     # the last ferry
            P.poly(glow('#1c1418', 0.9), T, [(-6.2, 0.0, 0.5), (6.0, 0.0, 0.5), (6.9, 1.0, 0.5), (-6.6, 1.0, 0.5)], (0, 0, 1))
            P.poly(glow('#8a2a20', 0.9), T, [(-6.2, 0.0, 0.52), (6.0, 0.0, 0.52), (6.15, 0.18, 0.52), (-6.26, 0.18, 0.52)], (0, 0, 1))
            shine(P, T, 'cabin', -5.6, 5.4, 1.0, 2.05, 0.4, 0.9, emit=1.35)
            shine(P, T, 'cabin', -4.4, 3.6, 2.05, 2.95, 0.3, 0.9, emit=1.35)
            shine(P, T, 'cabin', 1.7, 3.5, 2.95, 3.65, 0.2, 0.9, emit=1.2, at=(0.0, 0.0, 0.2, 1.0))
            P.block(glow('#7a2a1c', 0.9), T, -1.0, 0.2, 2.95, 5.0, -0.2, 0.2, 0, 'y', 'z-y-')
            P.block(glow('#16100f', 0.9), T, -1.04, 0.24, 4.45, 5.02, -0.22, 0.22, 0, 'y', 'z-y-')
            for x in (-5.8, -2.0, 2.0, 5.8):
                R.halo(T, (x, 1.9, 0.6), 1.7, '#7a5226', 0.0)
        with R.moving(kind='pass', along=(-130, 0, 0), go=230, beat=260, wait=260 - 0.44 * 230):
            junk(F.at(65, RIVER, -52), 1.0)

    # ---------------------------------------------------------------- to your left: the band
    def shell():
        V = left
        w = (6.9, 5.85, 4.8)
        z = (0.0, -1.25, -2.5, -4.7)
        sp = 1.25
        out = [arch(k, FLOOR_Y, sp) for k in w]
        R1 = 7.35
        S.face(SATIN, V, [(-R1, FLOOR_Y), *offset(out[0], 0.10), (R1, FLOOR_Y), (R1, FIELD[1]), (-R1, FIELD[1])], 0.0)
        reveal(S, GILT, V, out[0], z[0], z[1], 0.10)
        for i in (1, 2):
            S.face(GILT if i == 1 else GILTD, V, arch(w[i - 1] + 0.04, FLOOR_Y, sp), z[i], [offset(out[i], 0.10)])
            reveal(S, GILT if i == 1 else GILTD, V, out[i], z[i], z[i + 1], 0.10)
            for j in range(17):
                round_light(V, sp, w[i - 1] - 0.16, math.pi * (j + 0.5) / 17, z[i] + 0.34, (1.2, 0.55), ('#ffc27c', '#ff9c66')[i - 1], (13, 12)[i - 1], 1.15)
        for i, (r, m) in enumerate(((w[0], BRASS), (w[1], BRASS), (w[2], BRASS))):
            q = [(-r + 0.0, FLOOR_Y)] + [(-r * math.cos(math.pi * j / 32), sp + r * math.sin(math.pi * j / 32)) for j in range(33)] + [(r, FLOOR_Y)]
            rod(V, [(x, y, z[i] + 0.04) for x, y in q], 0.055, m, 7)
        for r, zz, k in ((w[0] + 0.24, 0.02, 0.035), (w[0] + 0.36, 0.01, 0.020)):
            rod(V, [(-r, FIELD[0], zz)] + [(-r * math.cos(math.pi * j / 32), sp + r * math.sin(math.pi * j / 32), zz) for j in range(33)] + [(r, FIELD[0], zz)], k, BRASS, 5)
        # a curtain behind them, lit from below in rose, and the hall's flower on it
        n = 22
        c_w = w[2] + 0.1

        def cloth(u, v):
            x = -c_w + 2 * c_w * u
            y = STAGE + (sp + w[2] + 0.1 - STAGE) * v
            q = 2 * math.pi * n * u
            return (x, y, z[3] + 0.16 + 0.14 * math.sin(q) + 0.05 * math.sin(2 * q + 0.7))
        S.grid(PLUM, V, cloth, n * 4, 5, 2 * c_w * 1.4, 7.4, (0, 0, 1))
        for x in (-3.6, -1.2, 1.2, 3.6):
            R.area(V, (x, STAGE + 0.10, z[3] + 0.75), (x, 5.0, z[3] + 0.1), '#ffa48c', 48, 1.6, 0.14)
        P.lathe(BRASS, V.at(0, 4.15, z[3] + 0.34, pitch=math.pi / 2), [(1.36, 0.0), (1.42, 0.05), (1.36, 0.10), (1.28, 0.06)], seg=36)
        u0, v0, u1, v1 = PLACES['medal']
        q = [2 * math.pi * i / 32 for i in range(32)]
        S.poly(M('art', rough=0.3), V, [(1.33 * math.cos(a), 4.15 + 1.33 * math.sin(a), z[3] + 0.40) for a in q], (0, 0, 1), [((u0 + u1) / 2 + (u1 - u0) * 0.496 * math.cos(a), (v0 + v1) / 2 + (v1 - v0) * 0.496 * math.sin(a)) for a in q])
        R.area(V, (0, 6.7, -0.35), (0, 1.6, -2.8), '#ffd2a0', 330, 2.6, 0.8)
        # the stage: rosewood with a bowed front, lines of gold, shells of light along its edge
        edge = [(-6.86, 0.0), (-6.5, 0.72), (-5.4, 1.32), (-3.7, 1.75), (-1.9, 1.98), (0.0, 2.05), (1.9, 1.98), (3.7, 1.75), (5.4, 1.32), (6.5, 0.72), (6.86, 0.0)]
        T = V.at(0, STAGE, 0, pitch=-math.pi / 2)                         # local y runs back, z up
        S.face(M('plain', '#4a2416', 0.16), T, [(x, -zz) for x, zz in edge] + [(6.86, -z[3]), (-6.86, -z[3])], 0.0)
        for i in range(1, 30):                                            # its boards
            x = -6.86 + 13.72 * i / 30
            f = next(z0 + (z1 - z0) * (x - x0) / (x1 - x0) for (x0, z0), (x1, z1) in zip(edge, edge[1:]) if x0 <= x <= x1)
            P.quad(DARK, V, (x - 0.008, STAGE + 0.003, f), (x + 0.008, STAGE + 0.003, f), (x + 0.008, STAGE + 0.003, z[3]), (x - 0.008, STAGE + 0.003, z[3]), None, (0, 1, 0))
        path = edge
        S.run(LACQUER, V, [(0.0, FLOOR_Y), (0.0, STAGE - 0.07)], path, (None, None), hard=5)
        P.run(BRASS, V, [(0.0, STAGE - 0.07), (0.05, STAGE - 0.065), (0.06, STAGE - 0.03), (0.04, STAGE + 0.005), (0.0, STAGE + 0.006)], path, (None, None), hard=40)
        for y in (FLOOR_Y + 0.08, FLOOR_Y + 0.26):
            rod(V, [(x, y, zz + 0.01) for x, zz in edge], 0.018, BRASS, 5)
        for i in range(9):
            x = -5.6 + 1.4 * i
            f = next(z0 + (z1 - z0) * (x - x0) / (x1 - x0) for (x0, z0), (x1, z1) in zip(edge, edge[1:]) if x0 <= x <= x1)
            T = V.at(x, STAGE, f - 0.10)
            P.lathe(BRASS, T, [(0.0, 0.17), (0.09, 0.15), (0.15, 0.09), (0.17, 0.0)][::-1], 0, 0, 0, 10, 1.0, 34, (0, math.pi))
            P.lathe(glow('#ffd8a0', 2.4), T, [(0.15, 0.0), (0.13, 0.08), (0.08, 0.13), (0.0, 0.15)], 0, 0, 0, 10, 1.0, 34, (math.pi, 2 * math.pi))
        for x in (-7.9 - 0.3, 7.9 + 0.3):
            pier(V, x)

    def ebon(T, pts, y0, y1, m=LACQUER, top=True, hard=40):
        """A body cut to a plan, for the piano."""
        n = len(pts)
        for i in range(n):
            (x0, z0), (x1, z1) = pts[i], pts[(i + 1) % n]
            d = Vector((x1 - x0, 0, z1 - z0))
            nn = Vector((d.z, 0, -d.x)).normalized() * -1

            def nrm(j):
                a, b, c = pts[(j - 1) % n], pts[j % n], pts[(j + 1) % n]
                u, v = (Vector((q[1] - p[1], 0, -(q[0] - p[0]))).normalized() * -1 for p, q in ((a, b), (b, c)))
                return (u + v).normalized() if u.dot(v) > math.cos(math.radians(hard)) else nn
            P.poly(m, T, [(x0, y0, z0), (x1, y0, z1), (x1, y1, z1), (x0, y1, z0)], [nrm(i), nrm(i + 1), nrm(i + 1), nrm(i)])
        if top:
            P.poly(m, T, [(x, y1, z) for x, z in pts], (0, 1, 0))

    def piano(T):
        """A concert grand with its lid up. The player sits at +z, the long straight side is at -x."""
        plan = [(-1.62, 2.30), (-1.62, -2.30), (-1.45, -2.62), (-1.10, -2.76), (-0.72, -2.70), (-0.42, -2.44), (-0.16, -1.96), (0.10, -1.30), (0.48, -0.72), (0.98, -0.32), (1.42, 0.02), (1.60, 0.44), (1.62, 1.0), (1.62, 2.30)]
        y0, y1 = 1.12, 1.78
        body = plan[:0] + [(x, min(z, 1.55)) for x, z in plan]
        ebon(T, body, y0, y1, LACQUER, False)
        for s in (-1, 1):
            P.block(LACQUER, T, *sorted((s * 1.62, s * 1.46)), y0, y1 - 0.08, 1.55, 2.34, 0.04, 'y', 'z-')
        P.block(LACQUER, T, -1.46, 1.46, y0, y0 + 0.14, 1.55, 2.34, 0.03, 'x', 'z-')
        P.block(LACQUER, T, -1.46, 1.46, y1 - 0.42, y1, 1.50, 1.60, 0.02, 'x')
        P.quad(M('art', rough=0.25), T, (-1.45, y0 + 0.30, 2.28), (1.45, y0 + 0.30, 2.28), (1.45, y0 + 0.33, 1.60), (-1.45, y0 + 0.33, 1.60), None, (0, 1, 0.05), None, [(PLACES['keys'][0], PLACES['keys'][1]), (PLACES['keys'][2], PLACES['keys'][1]), (PLACES['keys'][2], PLACES['keys'][3]), (PLACES['keys'][0], PLACES['keys'][3])])
        P.block(LACQUER, T, -1.46, 1.46, y0 + 0.13, y0 + 0.28, 2.28, 2.33, 0.01, 'x', 'z-')
        inner = [(x * 0.93, z * 0.93) for x, z in body]                    # the gold iron frame and its strings
        P.poly(GILT, T, [(x, y1 - 0.22, z) for x, z in inner], (0, 1, 0))
        for i in range(22):
            x = -1.36 + 2.7 * i / 21
            far = next((z0 + (z1 - z0) * (x - x0) / (x1 - x0) for (x0, z0), (x1, z1) in zip(inner[3:], inner[4:]) if x0 <= x < x1), -2.3)
            P.quad(CHROME, T, (x - 0.012, y1 - 0.19, 1.2), (x + 0.012, y1 - 0.19, 1.2), (x + 0.012 - 0.10, y1 - 0.19, far + 0.1), (x - 0.012 - 0.10, y1 - 0.19, far + 0.1), None, (0, 1, 0))
        rod(T, [(x, y1, z) for x, z in body] + [(body[0][0], y1, body[0][1])], 0.022, BRASS, 5)
        # the lid, hinged along the straight side
        H = T.at(-1.62, y1 + 0.02, 0, roll=math.radians(38))
        lid = [(x + 1.62, z) for x, z in body if z < 1.0] + [(3.24, 0.9), (0.0, 0.9)]
        lid = [(0.0, 0.9), (0.0, -2.30), (0.17, -2.62), (0.52, -2.76), (0.90, -2.70), (1.20, -2.44), (1.46, -1.96), (1.72, -1.30), (2.10, -0.72), (2.60, -0.32), (3.04, 0.02), (3.22, 0.44), (3.24, 0.9)]
        P.poly(LACQUER, H, [(x, 0.05, z) for x, z in lid], (0, 1, 0))
        P.poly(M('plain', '#1f1614', 0.10), H, [(x, 0.0, z) for x, z in lid][::-1], (0, -1, 0))
        rod(H, [(x, 0.025, z) for x, z in lid] + [(lid[0][0], 0.025, lid[0][1])], 0.032, BRASS, 5)
        rod(T, [(1.20, y1, 0.3), (0.92, y1 + 1.90, 0.3)], 0.030, BRASS, 6)
        P.block(LACQUER, T, -1.0, 1.0, y1 + 0.0, y1 + 0.80, 1.18, 1.23, 0.02, 'x')
        for x in (-0.42, 0.34):
            pic(P, T, 'score', x - 0.32, x + 0.32, y1 + 0.06, y1 + 0.90, 1.25, 0.8)
        for x, z in ((-1.34, 1.75), (1.34, 1.75), (-0.95, -2.2)):
            P.lathe(LACQUER, T, [(0.0, 0.10), (0.10, 0.10), (0.09, 0.30), (0.15, 0.72), (0.17, 0.98), (0.21, 1.0), (0.21, 1.12)], x, 0, z, 10)
            P.lathe(BRASS, T, [(0.0, 0.0), (0.07, 0.01), (0.09, 0.06), (0.07, 0.12), (0.0, 0.13)], x, 0, z, 8)
        P.block(LACQUER, T, -0.30, 0.30, 0.14, 0.24, 1.70, 1.95, 0.02, 'x')
        for x in (-0.16, 0.0, 0.16):
            P.block(BRASS, T, x - 0.045, x + 0.045, 0.14, 0.18, 1.90, 2.18, 0.015, 'z')
        for x in (-0.24, 0.24):
            rod(T, [(x, 0.2, 1.82), (x * 0.8, y0, 1.72)], 0.028, BRASS, 6)
        # its stool
        P.lathe(PLUM, T, [(0.0, 0.0), (0.50, 0.0), (0.54, 0.07), (0.50, 0.16), (0.0, 0.20)], 0, 0.86, 3.30, 18)
        P.lathe(LACQUER, T, [(0.0, 0.0), (0.42, 0.0), (0.36, 0.08), (0.10, 0.14), (0.07, 0.80), (0.42, 0.86)], 0, 0, 3.30, 14)

    def violin(T, k, m=ROSY):
        """The body of a bass, standing: the room sees its belly at +z."""
        half = [(0.0, 0.0), (0.42, 0.05), (0.74, 0.26), (0.86, 0.60), (0.74, 0.94), (0.52, 1.14), (0.46, 1.34), (0.54, 1.54), (0.62, 1.78), (0.54, 2.04), (0.28, 2.22), (0.06, 2.30)]
        ring = curve([(x, y, 0) for x, y in half], 26)
        ring = [(x, y) for x, y, _ in ring]
        whole = ring + [(-x, y) for x, y in ring[::-1]][1:-1]
        U = T.at(0, 0, 0, scale=k)
        for z, n in ((0.22, 1), (-0.22, -1)):
            P.poly(m if n < 0 else M('plain', '#8a4218', 0.15), U, [(x, y, z) for x, y in whole][::n], (0, 0, n))
        for i in range(len(whole)):
            (x0, y0), (x1, y1) = whole[i], whole[(i + 1) % len(whole)]
            d = Vector((y1 - y0, -(x1 - x0), 0)).normalized()
            P.quad(m, U, (x0, y0, 0.22), (x1, y1, 0.22), (x1, y1, -0.22), (x0, y0, -0.22), None, tuple(d))
        rod(U, [(x, y, 0.22) for x, y in whole] + [(whole[0][0], whole[0][1], 0.22)], 0.022, M('plain', '#3a180c', 0.2), 4)
        P.block(DARK, U, -0.075, 0.075, 1.25, 3.55, 0.27, 0.32, 0.012, 'y')
        P.block(m, U, -0.085, 0.085, 2.20, 3.60, 0.10, 0.27, 0.02, 'y')
        P.lathe(m, U.at(0, 3.78, 0.10, roll=math.pi / 2), [(0.0, -0.09), (0.15, -0.09), (0.17, 0.0), (0.15, 0.09), (0.0, 0.09)], seg=14)
        for s in (-1, 1):
            q = curve([(s * 0.30, 0.96, 0.235), (s * 0.21, 1.02, 0.235), (s * 0.27, 1.22, 0.235), (s * 0.20, 1.44, 0.235), (s * 0.12, 1.46, 0.235)], 9)
            P.tube(DARK, U, q, 0.018, 4)
            for y in (3.48, 3.62):
                P.lathe(BRASS, U.at(s * 0.09, y, 0.14, roll=-s * math.pi / 2), [(0.0, 0.0), (0.02, 0.0), (0.02, 0.14), (0.06, 0.16), (0.06, 0.20), (0.0, 0.22)], seg=6)
        P.block(M('plain', '#d8b070', 0.5), U, -0.20, 0.20, 1.06, 1.12, 0.22, 0.36, 0.01, 'x')
        for i in range(4):
            x = -0.045 + 0.03 * i
            rod(U, [(x * 2.2, 0.34, 0.27), (x * 2.2, 1.12, 0.37), (x, 3.52, 0.33)], 0.006, CHROME, 3)
        P.block(DARK, U, -0.09, 0.09, 0.10, 0.62, 0.25, 0.30, 0.01, 'y')
        rod(U, [(0, 0, 0), (0, -0.30, 0)], 0.03, CHROME, 6)

    def drums(T):
        """A trap set: the house's name on the big one."""
        shell_ = M('plain', '#efe6d2', 0.2)
        B = T.at(0, 0.82, 0, pitch=math.pi / 2)
        P.lathe(shell_, B, [(0.76, -0.42), (0.76, 0.42)], seg=30)
        for h in (-0.42, 0.42):
            P.lathe(BRASS, B, [(0.77, h - 0.07), (0.84, h - 0.07), (0.84, h + 0.07), (0.77, h + 0.07)], seg=30)
        u0, v0, u1, v1 = PLACES['drum']
        q = [2 * math.pi * i / 30 for i in range(30)]
        P.poly(M('art', rough=0.6), T, [(0.78 * math.cos(a), 0.82 + 0.78 * math.sin(a), 0.45) for a in q], (0, 0, 1), [((u0 + u1) / 2 + (u1 - u0) * 0.49 * math.cos(a), (v0 + v1) / 2 + (v1 - v0) * 0.49 * math.sin(a)) for a in q])
        for i in range(8):
            a = 2 * math.pi * (i + 0.5) / 8
            rod(T, [(0.86 * math.cos(a), 0.82 + 0.86 * math.sin(a), -0.44), (0.86 * math.cos(a), 0.82 + 0.86 * math.sin(a), 0.48)], 0.016, CHROME, 4)
        for x, y, z, r, h, tip in ((-0.95, 1.18, 0.10, 0.44, 0.34, 0.10), (0.98, 1.05, 0.05, 0.50, 0.62, 0.12), (0.38, 1.80, -0.05, 0.36, 0.34, 0.35)):
            U = T.at(x, y, z, pitch=tip)
            P.lathe(shell_, U, [(r, 0.0), (r, h)], seg=20)
            for hh in (0.0, h):
                P.lathe(BRASS, U, [(r, hh - 0.035), (r + 0.035, hh - 0.035), (r + 0.035, hh + 0.035), (r, hh + 0.035)], seg=20)
            P.lathe(M('plain', '#f3ead4', 0.7), U, [(r, h + 0.012), (0.0, h + 0.014)], seg=20)
            if y < 1.5:
                for i in range(3):
                    a = 2 * math.pi * i / 3 + 0.4
                    rod(T, [(x + 0.1 * math.cos(a), y - 0.1, z + 0.1 * math.sin(a)), (x + 0.5 * math.cos(a), 0.0, z + 0.5 * math.sin(a))], 0.018, CHROME, 4)
        for x, y, z, r, tip in ((-1.18, 2.55, -0.35, 0.62, 0.30), (1.25, 2.75, -0.40, 0.70, 0.26)):
            U = T.at(x, y, z, pitch=tip, roll=-0.16 if x > 0 else 0.16)
            P.lathe(M('plain', '#d8ac54', 0.22, 1.0), U, [(r, -0.01), (r * 0.5, 0.035), (0.13, 0.05), (0.10, 0.10), (0.0, 0.12)], seg=26, hard=20)
            P.lathe(M('plain', '#d8ac54', 0.22, 1.0), U, [(0.0, 0.10), (0.13, 0.045), (r * 0.5, 0.03), (r, -0.012)], seg=26, hard=20)
            rod(T, [(x, 0.0, z), (x, y + 0.14, z)], 0.022, CHROME, 5)
        P.lathe(PLUM, T, [(0.0, 0.0), (0.38, 0.0), (0.42, 0.06), (0.38, 0.12), (0.0, 0.14)], 0.0, 0.95, -1.05, 16)
        rod(T, [(0, 0, -1.05), (0, 0.95, -1.05)], 0.05, CHROME, 6)

    def horn(T, k=1.0):
        """A tenor saxophone on its stand."""
        gold = M('plain', '#e2b456', 0.16, 1.0)
        U = T.at(0, 0, 0, scale=k)
        path = curve([(0.30, 1.92, -0.10), (0.10, 2.06, -0.06), (-0.08, 1.92, 0.0), (-0.10, 1.40, 0.02), (-0.06, 0.70, 0.04), (0.06, 0.34, 0.08), (0.26, 0.28, 0.14), (0.40, 0.50, 0.20), (0.44, 0.84, 0.26), (0.47, 1.12, 0.34)], 26)
        rad = [0.030 + 0.105 * (i / 25) ** 1.6 + (0.16 * max(0, (i - 20) / 5) ** 2.2) for i in range(26)]
        from lit_set import horn as tube
        tube(P, gold, U, path, rad, 10)
        P.lathe(gold, U.at(0.475, 1.135, 0.345, pitch=0.36, roll=-0.05), [(0.27, -0.02), (0.31, 0.01), (0.33, 0.05), (0.30, 0.035), (0.0, -0.10)], seg=18)
        for i in range(8):
            t = 0.24 + 0.052 * i
            p = path[int(t * 25)]
            P.lathe(gold, U.at(p[0] + 0.02, p[1], p[2] + 0.075, pitch=math.pi / 2), [(0.055, 0.0), (0.060, 0.035), (0.0, 0.045)], seg=9)
        rod(U, [(-0.17, 1.56, 0.06), (-0.14, 0.72, 0.12)], 0.014, gold, 4)
        P.tube(DARK, U, [(0.30, 1.92, -0.10), (0.44, 1.84, -0.14)], 0.036, 6)
        for a in (0.5, 2.6, 4.7):
            rod(U, [(0.08, 0.42, 0.0), (0.08 + 0.55 * math.cos(a), 0.02, 0.55 * math.sin(a))], 0.022, CHROME, 5)

    def desk(T, w=1.18):
        """A bandsman's stand with the crest on it."""
        P.block(LACQUER, T, -w / 2, w / 2, 0.0, 1.52, -0.05, 0.0, 0.02, 'x')
        pic(P, T, 'stand', -w / 2 + 0.03, w / 2 - 0.03, 0.12, 1.42, 0.004, 0.25, slot='paint')
        P.block(LACQUER, T, -w / 2 - 0.05, w / 2 + 0.05, 1.50, 1.56, -0.50, 0.03, 0.02, 'x')
        P.block(BRASS, T, -w / 2 - 0.05, w / 2 + 0.05, 1.555, 1.59, -0.02, 0.03, 0.01, 'x')
        for s in (-1, 1):
            P.block(LACQUER, T, *sorted((s * w / 2, s * (w / 2 - 0.04))), 0.0, 1.50, -0.48, -0.05, 0.01, 'y')
        rod(T, [(-w * 0.34, 1.72, -0.10), (w * 0.34, 1.72, -0.10)], 0.055, BRASS, 7)
        P.quad(glow('#ffe0b0', 2.2), T, (-w * 0.32, 1.665, -0.14), (w * 0.32, 1.665, -0.14), (w * 0.32, 1.665, -0.06), (-w * 0.32, 1.665, -0.06), None, (0, -1, 0))

    def microphone(T):
        P.lathe(CHROME, T, [(0.0, 0.0), (0.42, 0.0), (0.42, 0.05), (0.32, 0.09), (0.30, 0.13), (0.14, 0.17), (0.05, 0.22), (0.05, 0.4)], seg=20)
        rod(T, [(0, 0.2, 0), (0, 2.86, 0)], 0.030, CHROME, 8)
        c = 3.22
        for r, w_ in ((0.34, 0.035), (0.27, 0.018)):
            P.tube(CHROME, T, [(r * math.cos(2 * math.pi * i / 22), c + r * math.sin(2 * math.pi * i / 22), 0) for i in range(22)], w_, 6, closed=True)
        for i in range(8):
            a = 2 * math.pi * (i + 0.5) / 8
            rod(T, [(0.15 * math.cos(a), c + 0.15 * math.sin(a), 0), (0.27 * math.cos(a), c + 0.27 * math.sin(a), 0)], 0.010, CHROME, 4)
        P.lathe(CHROME, T.at(0, c, 0, pitch=math.pi / 2), [(0.0, -0.10), (0.13, -0.10), (0.17, -0.05), (0.17, 0.05), (0.13, 0.10)], seg=18)
        P.lathe(DARK, T.at(0, c, 0, pitch=math.pi / 2), [(0.135, 0.098), (0.0, 0.102)], seg=18)
        for q in (-0.07, 0.0, 0.07):
            rod(T, [(-0.11, c + q, 0.115), (0.11, c + q, 0.115)], 0.010, CHROME, 4)

    def band():
        V = left.at(0, STAGE, 0)
        piano(V.at(-2.55, 0, -2.05, yaw=-math.pi / 2 + 0.10))
        violin(V.at(1.02, 0.36, -3.45, yaw=0.10, roll=-0.10, pitch=-0.10), 1.12)
        drums(V.at(3.05, 0, -2.75, yaw=-0.22))
        for x, z, a in ((1.05, 0.40, 0.05), (2.62, 0.25, -0.10), (4.16, -0.10, -0.24)):
            desk(V.at(x, 0, z, yaw=a))
        horn(V.at(1.80, 0, -0.75, yaw=0.5), 1.0)
        horn(V.at(3.42, 0, -1.02, yaw=0.1), 0.92)
        microphone(V.at(-0.32, 0, 0.92))

    # ---------------------------------------------------------------- to your right: the bar

    def honey(V, x0, x1, y0, y1, z, share, turn=False, k=1.0):
        """A slab of onyx with light behind it. Two neighbours cut from one block are opened like a book."""
        u0, v0, u1, v1 = share
        shine(P, V, 'onyx', x0, x1, y0, y1, z, 0.2, emit=k, at=(u1, v0, u0, v1) if turn else share)

    def coupe(T, k=1.0, wine='#f6cf74', seg=10):
        P.lathe(CLEAR, T, [(0.155, 0.0), (0.15, 0.012), (0.022, 0.03), (0.018, 0.24), (0.05, 0.27), (0.15, 0.30), (0.205, 0.355), (0.215, 0.42)], 0, 0, 0, seg, k)
        if wine:
            P.lathe(M('glass', wine, 0.05, emit=0.55), T, [(0.196, 0.385), (0.13, 0.31), (0.0, 0.29)][::-1], 0, 0, 0, seg, k)
            P.lathe(M('glass', wine, 0.05, emit=0.42), T, [(0.196, 0.385), (0.0, 0.386)], 0, 0, 0, seg, k)

    def flask(V, x, y, z, i, k=1.0):
        """A bottle: what stands in it glows against the onyx behind."""
        shapes = ([(0.13, 0.0), (0.13, 0.56), (0.05, 0.72), (0.045, 0.98)], [(0.16, 0.0), (0.16, 0.44), (0.055, 0.62), (0.05, 0.84)],
                  [(0.09, 0.0), (0.18, 0.20), (0.15, 0.42), (0.05, 0.58), (0.045, 0.80)], [(0.115, 0.0), (0.115, 0.70), (0.05, 0.86), (0.048, 1.06)])
        shades = ('#c8701c', '#2f7a44', '#e0a040', '#8a1c1c', '#f0dcae', '#2a6a80', '#b45a18', '#d8902c', '#5a8a3a')
        s = shapes[(i * 7 + 3) % 4]
        P.lathe(M('glass', shades[(i * 5 + i // 9) % 9], 0.05, emit=0.62), V, s, x, y, z, 9, k, 50)
        r, h = s[-1]
        P.lathe((GILT, DARK, M('plain', '#8a1c1c', 0.4))[i % 3], V, [(r + 0.012, h - 0.10), (r + 0.014, h + 0.05), (0.0, h + 0.06)], x, y, z, 7, k, 60)
        if i % 4 != 2:
            w = max(p[0] for p in s) + 0.005
            u0, v0, u1, v1 = PLACES['labels']
            q = (i * 3) % 8
            a, b = (u0 + (u1 - u0) * (q + e) / 8 for e in (0.05, 0.95))
            P.lathe(M('art', rough=0.6), V, [(w, 0.10), (w, 0.40)], x, y, z, 4, k, 34, (math.radians(30), math.radians(150)), region=(b, v0, a, v1))

    def shelves():
        """Behind the bar, shelves that climb like the towers of the day, onyx alight behind every bottle; to either side a
        peacock engraved in a tall mirror; over all of it the clock."""
        V = right
        S.face(SATIN, V, rect(-7.06, 7.06, FLOOR_Y, FIELD[1]), 0.0)
        S.face(LACQUER, V, rect(-6.9, 6.9, FLOOR_Y, 1.02), 0.72)
        P.block(LACQUER, V, -6.94, 6.94, 1.02, 1.10, 0.0, 0.78, 0.015, 'x', 'z-y-')
        rod(V, [(-6.94, 1.06, 0.785), (6.94, 1.06, 0.785)], 0.030, BRASS, 6)
        for i in range(8):
            x = -6.06 + 12.12 * i / 7
            P.frame(BRASS, V, x - 0.74, x + 0.74, -1.30, 0.86, [(0.0, 0.72), (0.0, 0.745), (0.035, 0.745), (0.035, 0.72)])
        n = [0]

        def case(x0, x1, foot, top, rows, share, turn, k=1.0):
            honey(V, x0, x1, foot, top, 0.07, share, turn, 1.15)
            for y in rows:
                P.block(M('glass', '#e6f2ea', 0.05, emit=0.10), V, x0, x1, y - 0.045, y, 0.10, 0.60, 0, 'x', 'z-x-x+')
                P.block(BRASS, V, x0, x1, y - 0.055, y + 0.004, 0.60, 0.635, 0.008, 'x', 'x-x+z-')
            for y in [foot] + list(rows):
                m_ = max(2, round((x1 - x0) / 0.40))
                for i in range(m_):
                    n[0] += 1
                    flask(V, x0 + (x1 - x0) * (i + 0.5) / m_ + rnd.uniform(-0.03, 0.03), y, 0.34 + rnd.uniform(-0.05, 0.05), n[0], rnd.uniform(0.84, 0.94))

        def fin(x, top, w=0.15, z=0.66):
            P.block(LACQUER, V, x - w / 2, x + w / 2, 1.10, top, 0.0, z, 0, 'y', 'z-y-z+')
            P.block(GILT, V, x - w / 2 - 0.02, x + w / 2 + 0.02, 1.10, top, z, z + 0.07, 0.012, 'y', 'z-y-')

        rows = (2.18, 3.26, 4.34, 5.42)
        case(-1.50, -0.02, 1.10, 6.50, rows, (0.02, 0.0, 0.42, 1.0), False)
        case(0.02, 1.50, 1.10, 6.50, rows, (0.02, 0.0, 0.42, 1.0), True)
        case(-3.28, -1.70, 1.10, 5.44, rows[:3], (0.50, 0.05, 0.95, 0.85), False)
        case(1.70, 3.28, 1.10, 5.44, rows[:3], (0.50, 0.05, 0.95, 0.85), True)
        P.block(BRASS, V, -0.02, 0.02, 1.10, 6.50, 0.07, 0.62, 0, 'y', 'z-y-y+')
        for s in (-1, 1):
            fin(s * 1.60, 8.44, 0.17, 0.80)
            fin(s * 3.38, 6.86)
        # heads: the clock with its rays, three lines of speed on the shoulders
        P.block(LACQUER, V, -1.52, 1.52, 6.50, 8.44, 0.0, 0.56, 0, 'x', 'z-x-x+')
        P.block(GILT, V, -1.80, 1.80, 8.44, 8.58, 0.0, 0.92, 0.015, 'x', 'z-')
        P.block(LACQUER, V, -1.20, 1.20, 8.58, 8.72, 0.0, 0.74, 0.015, 'x', 'z-y-')
        P.block(GILT, V, -0.66, 0.66, 8.72, 8.84, 0.0, 0.60, 0.015, 'x', 'z-y-')
        cy = 7.46
        q = [2 * math.pi * i / 32 for i in range(32)]
        u0, v0, u1, v1 = PLACES['dial']
        S.poly(M('art', rough=0.3), V, [(0.66 * math.cos(a), cy + 0.66 * math.sin(a), 0.63) for a in q], (0, 0, 1), [((u0 + u1) / 2 + (u1 - u0) * 0.492 * math.cos(a), (v0 + v1) / 2 + (v1 - v0) * 0.492 * math.sin(a)) for a in q])
        P.lathe(BRASS, V.at(0, cy, 0, pitch=math.pi / 2), [(0.65, 0.56), (0.65, 0.66), (0.70, 0.69), (0.75, 0.66), (0.75, 0.56)], seg=32)
        for a, ln, w in ((math.radians(90 - 312), 0.34, 0.035), (math.radians(90 - 54), 0.50, 0.024)):          # nearly half past ten
            d, e = (math.cos(a), math.sin(a)), (-math.sin(a) * w, math.cos(a) * w)
            P.poly(M('plain', '#f0d79a', 0.3), V, [(-d[0] * 0.1 - e[0], cy - d[1] * 0.1 - e[1], 0.645), (d[0] * ln, cy + d[1] * ln, 0.645), (-d[0] * 0.1 + e[0], cy - d[1] * 0.1 + e[1], 0.645)], (0, 0, 1))
        for i in range(28):
            a, b = (2 * math.pi * (i + e) / 28 for e in (0.12, 0.88))
            r = (1.40, 1.05)[i % 2]
            m = 0.5 * (a + b)
            r = min(r, 1.46 / max(1e-6, abs(math.cos(m))), 0.92 / max(1e-6, abs(math.sin(m))))
            P.poly(GILT, V, [(0.80 * math.cos(a), cy + 0.80 * math.sin(a), 0.575), (r * math.cos(a), cy + r * math.sin(a), 0.575), (r * math.cos(b), cy + r * math.sin(b), 0.575), (0.80 * math.cos(b), cy + 0.80 * math.sin(b), 0.575)], (0, 0, 1))
        for s in (-1, 1):
            a, b = sorted((s * 1.69, s * 3.30))
            P.block(LACQUER, V, a, b, 5.44, 6.86, 0.0, 0.50, 0, 'x', 'z-x-x+')
            for y in (5.62, 5.80, 5.98):
                P.block(GILT, V, a, b, y, y + 0.05, 0.50, 0.55, 0.01, 'x', 'z-x-x+')
            pic(P, V, 'panel', a + 0.05, b - 0.05, 6.06, 6.06 + (b - a - 0.1) * 0.5, 0.505, 0.4, slot='paint', at=(0.0, 0.0, 1.0, 0.86))
            a, b = sorted((s * 1.69, s * 3.56))
            P.block(GILT, V, a, b, 6.86, 6.98, 0.0, 0.76, 0.015, 'x', 'z-')
            # the peacock, half of a pair
            x0, x1 = sorted((s * 3.56, s * 6.84))
            pic(S, V, 'peacock', x0, x1, 1.22, 5.52, 0.12, 0.08, at=(0, 0, 1, 1) if s < 0 else (1, 0, 0, 1))
            P.frame(GILT, V, x0, x1, 1.12, 5.62, [(0.0, 0.0), (0.0, 0.30), (0.05, 0.33), (0.10, 0.30), (0.10, 0.22), (0.15, 0.22), (0.15, 0.12)])
            R.area(V, ((x0 + x1) / 2, 5.40, 0.36), ((x0 + x1) / 2, 2.4, 0.10), '#ffd8a4', 60, 2.8, 0.10)
            for i, w in enumerate((3.40, 2.55, 1.70)):
                a, b = sorted((s * 3.46, s * (3.46 + w)))
                P.block(LACQUER, V, a, b, 5.62 + 0.24 * i, 5.86 + 0.24 * i, 0.0, 0.34 + 0.07 * i, 0.012, 'x', 'z-y-')
                P.block(GILT, V, a, b, 5.80 + 0.24 * i, 5.86 + 0.24 * i, 0.34 + 0.07 * i, 0.38 + 0.07 * i, 0.008, 'x', 'z-')
            fin(s * 6.96, 5.70, 0.15, 0.40)
            for i in range(4):
                coupe(V.at(s * (4.0 + 0.5 * i), 1.10, 0.50), 0.95, None, 9)
        for x, y, p, w, h in ((0.0, 3.7, 150, 2.8, 5.0), (-2.5, 3.2, 70, 1.4, 4.0), (2.5, 3.2, 70, 1.4, 4.0)):
            R.area(V, (x, y, 0.72), (x, y - 0.8, 5.0), '#ffb35a', p, w, h)

    def counter():
        V = right
        zf, r, y1, hw = 2.95, 0.95, 0.80, 6.7
        turn = [(hw - r + r * math.cos(t), zf - r + r * math.sin(t)) for t in (math.pi / 2 * (1 - i / 7) for i in range(8))]
        plan = [(-x, z) for x, z in [(hw, 1.0)] + turn[::-1]] + turn + [(hw, 1.0)]
        S.run(DARK, V, [(-0.14, FLOOR_Y), (-0.14, -1.24)], plan, (None, None))
        P.run(LACQUER, V, [(-0.14, -1.24), (0.0, -1.24), (0.0, -1.18)], plan, (None, None))
        S.run(LACQUER, V, [(0.0, -1.18), (0.0, 0.56)], plan, (None, None))
        P.run(LACQUER, V, [(0.0, 0.56), (0.04, 0.60), (0.12, 0.66), (0.26, 0.70)], plan, (None, None))
        P.run(BRASS, V, [(0.26, 0.70), (0.30, 0.705), (0.315, 0.735), (0.30, 0.79), (0.27, 0.80)], plan, (None, None))
        top = [(x * (hw + 0.27) / hw, zf + 0.27 - (zf - z) * (zf + 0.27 - 1.0) / (zf - 1.0)) for x, z in plan]
        back_ = 1.0
        S.face(M('marble', '#e8e8e8', 0.08), V.at(0, y1, 0, pitch=-math.pi / 2), [(x, -z) for x, z in top], 0.0)
        S.face(LACQUER, V.at(0, 0, back_, yaw=math.pi), rect(-hw, hw, FLOOR_Y, y1), 0.0)
        for y, k in ((-1.16, 0.022), (0.50, 0.022)):
            rod(V, [(x + (0.01 if x > 0 else -0.01), y, z + 0.015) for x, z in plan], k, BRASS, 5)
        n, w = 8, 2 * (hw - r) / 8
        parts = ((0.02, 0.50, 0.44, 1.0), (0.52, 0.0, 0.94, 0.5), (0.02, 0.0, 0.44, 0.5), (0.52, 0.5, 0.94, 1.0))
        for i in range(n):
            x0 = -(hw - r) + w * i
            honey(V, x0 + 0.07, x0 + w - 0.07, -1.13, 0.47, zf + 0.03, parts[i // 2], i % 2 == 1, 1.0)
        for i in range(n + 1):
            x = -(hw - r) + w * i
            for a, d in ((0.085, 0.10), (0.05, 0.16), (0.018, 0.21)):
                P.block(BRASS, V, x - a, x + a, -1.18, 0.54, zf, zf + d, 0.006, 'y', 'z-y-')
        for s in (-1, 1):                                                 # reeds round the corners
            for i in range(1, 8):
                t = math.pi / 2 * i / 8
                x, z = s * (hw - r + (r + 0.02) * math.cos(t)), zf - r + (r + 0.02) * math.sin(t)
                rod(V, [(x, -1.16, z), (x, 0.50, z)], 0.045, BRASS, 6)
            R.area(V, (s * 2.9, -0.34, zf + 0.26), (s * 2.9, -1.2, zf + 3.0), '#ffae50', 58, 5.4, 1.5)
        rod(V, [(-(hw - r), -1.20, zf + 0.46), (hw - r, -1.20, zf + 0.46)], 0.045, BRASS, 8)
        for i in range(0, n + 1, 2):
            x = -(hw - r) + w * i
            rod(V, [(x, FLOOR_Y, zf + 0.10), (x, -1.34, zf + 0.30), (x, -1.20, zf + 0.46)], 0.03, BRASS, 5)
        T = V.at(0, y1, 0)
        # a tower of champagne
        at, k = (-4.25, 2.10), 1.0
        d = 0.43
        for lay, m in enumerate((4, 3, 2, 1)):
            for i in range(m):
                for j in range(m - i):
                    x = (i + j / 2 - (m - 1) / 2 * 1.0 + 0.0) * d
                    z = (j - (m - 1) / 3) * d * 0.866
                    coupe(T.at(at[0] + x, 0.424 * lay, at[1] + z), k)
        # silver: a bucket on ice, a shaker, a tray of drinks
        B = T.at(3.55, 0, 2.05)
        P.lathe(SILVER, B, [(0.0, 0.0), (0.26, 0.0), (0.28, 0.04), (0.24, 0.08), (0.34, 0.20), (0.40, 0.62), (0.44, 0.64), (0.44, 0.69), (0.38, 0.69)], 0, 0, 0, 18)
        P.lathe(M('plain', '#e8f0f0', 0.2), B, [(0.38, 0.62), (0.2, 0.68), (0.0, 0.70)], 0, 0, 0, 12)
        N = B.at(0.06, 0.24, 0.0, roll=-0.34)
        P.lathe(M('plain', '#16301c', 0.08), N, [(0.15, 0.0), (0.15, 0.52), (0.055, 0.78), (0.05, 0.84)], 0, 0, 0, 12, 1.1, 50)
        P.lathe(GILT, N, [(0.075, 0.70), (0.062, 0.82), (0.066, 1.02), (0.0, 1.04)], 0, 0, 0, 10, 1.1)
        P.lathe(SILVER, T, [(0.0, 0.0), (0.15, 0.0), (0.17, 0.02), (0.20, 0.42), (0.19, 0.46), (0.10, 0.62), (0.10, 0.70), (0.06, 0.76), (0.0, 0.77)], 2.62, 0, 2.2, 16, 1.0)
        for dx, dz in ((0.0, 0.26), (0.42, 0.10)):
            coupe(T.at(1.55 + dx, 0, 2.15 + dz), 1.0, '#e2683c')
        for s in (-1, 1):                                                 # lamps at either end
            L = T.at(s * 5.85, 0, 2.15)
            P.lathe(BRASS, L, [(0.0, 0.0), (0.26, 0.0), (0.26, 0.05), (0.20, 0.05), (0.20, 0.10), (0.13, 0.10), (0.13, 0.15), (0.05, 0.17), (0.05, 0.42)], 0, 0, 0, 16)
            for i, (a, h0, h1) in enumerate(((0.24, 0.40, 0.70), (0.18, 0.70, 0.98), (0.12, 0.98, 1.22))):
                P.lathe(glow('#ffe0ae', 1.8 - 0.25 * i), L, [(a, h0), (a, h1), (0.0, h1 + 0.01)], 0, 0, 0, 14)
                P.lathe(BRASS, L, [(a + 0.012, h0 - 0.015), (a + 0.022, h0), (a + 0.012, h0 + 0.02)], 0, 0, 0, 14)
            R.halo(L, (0, 0.8, 0), 2.0, '#7a5230', 0.0)
            R.lamp(L, (0, 0.85, 0.45), '#ffd09a', 20, 0.2)

    def perch(T):
        """A bar stool: plum velvet in channels on a column of brass."""
        P.lathe(BRASS, T, [(0.0, 0.0), (0.46, 0.0), (0.46, 0.035), (0.38, 0.06), (0.10, 0.10), (0.055, 0.16), (0.055, 1.36), (0.12, 1.42), (0.30, 1.46)], 0, 0, 0, 16)
        P.tube(BRASS, T, [(0.34 * math.cos(2 * math.pi * i / 16), 0.56, 0.34 * math.sin(2 * math.pi * i / 16)) for i in range(16)], 0.024, 5, closed=True)
        for a in (0.0, 2.09, 4.19):
            rod(T, [(0.05 * math.cos(a), 0.56, 0.05 * math.sin(a)), (0.34 * math.cos(a), 0.56, 0.34 * math.sin(a))], 0.016, BRASS, 4)
        P.lathe(LACQUER, T, [(0.0, 1.45), (0.46, 1.45), (0.48, 1.50)], 0, 0, 0, 18)
        P.lathe(PLUM, T, [(0.48, 1.50), (0.52, 1.56), (0.50, 1.66), (0.40, 1.71), (0.0, 1.73)], 0, 0, 0, 18)
        n = 9
        for s in (1, -1):                                                 # its low back, on the room's side

            def shell_(u, v, s=s):
                t = math.pi * (0.5 + 0.92 * (u - 0.5))
                b = 0.035 * abs(math.sin(math.pi * n * u)) if s < 0 else 0.0
                r = 0.50 + 0.05 * v + (0.05 if s > 0 else -0.01 - b)
                return (r * math.cos(t), 1.58 + (0.62 - 0.30 * abs(2 * u - 1) ** 2.4) * v, r * math.sin(t))
            cloth_back(T, shell_, n * 2, 3, s, PLUM if s < 0 else LACQUER)
        rod(T, [(0.545 * math.cos(math.pi * (0.5 + 0.92 * (u - 0.5))), 1.60 + 0.62 - 0.30 * abs(2 * u - 1) ** 2.4, 0.545 * math.sin(math.pi * (0.5 + 0.92 * (u - 0.5)))) for u in (i / 12 for i in range(13))], 0.030, BRASS, 5)

    def cloth_back(T, fn, nu, nv, s, m):
        """One side of a curved back. `s`: 1 where it faces away from the middle of the curve."""
        G = [[Vector(fn(i / nu, j / nv)) for i in range(nu + 1)] for j in range(nv + 1)]

        def nrm(j, i):
            a = G[j][min(i + 1, nu)] - G[j][max(i - 1, 0)]
            b = G[min(j + 1, nv)][i] - G[max(j - 1, 0)][i]
            q = a.cross(b)
            o = Vector((G[j][i].x, 0, G[j][i].z)) * s
            return q if q.dot(o) > 0 else -q
        c = P.chart(m.dens)
        for j in range(nv):
            for i in range(nu):
                ix = ((j, i), (j, i + 1), (j + 1, i + 1), (j + 1, i))
                pts = [G[a][b] for a, b in ix]
                nn = [nrm(a, b) for a, b in ix]
                uv = [(b / nu * 1.6, a / nv * 0.7) for a, b in ix]
                if (pts[1] - pts[0]).cross(pts[2] - pts[0]).dot(nn[0] + nn[2]) < 0:
                    pts, nn, uv = pts[::-1], nn[::-1], uv[::-1]
                P.poly(m, T, pts, nn, uv, c, uv)

    def bar():
        shelves()
        counter()
        for i in range(6):
            x = -5.0 + 2.0 * i
            perch(right.at(x + (0.12, -0.08, 0.05, -0.1, 0.07, -0.05)[i], FLOOR_Y, 4.15 + (0.0, 0.12, -0.05, 0.1, 0.0, 0.08)[i], yaw=(0.2, -0.15, 0.1, 0.35, -0.2, 0.0)[i]))
        for s in (-1, 1):
            pier(right, s * 7.94)
            strip(right, *sorted((s * 7.06, s * 8.86)))

    # ---------------------------------------------------------------- behind you: the doors

    def gate():
        """Two leaves of black lacquer with cranes over the waves, a stepped frame, the hall's name above."""
        V = back
        w, y1, z = 2.75, 6.36, -0.28
        out = [(-w, FLOOR_Y), (-w, y1), (w, y1), (w, FLOOR_Y)]
        S.face(SATIN, V, rect(-3.42, 3.42, FLOOR_Y, FIELD[1]), 0.0, [rect(-w - 0.04, w + 0.04, FLOOR_Y, y1 + 0.04)])
        for s in (-1, 1):
            strip(V, *sorted((s * 3.42, s * 5.24)))
        reveal(S, LACQUER, V, out, 0.0, z, 0.04)
        c = S.face(LACQUER, V, rect(-w, w, FLOOR_Y, y1), z)
        R.paint(V, c, PLACES['doors'], -w + 0.06, w - 0.06, FLOOR_Y + 0.05, y1 - 0.05, z, m=M('paint', rough=0.30))
        P.block(DARK, V, -0.022, 0.022, FLOOR_Y, y1, z, z + 0.012, 0, 'y', 'z-y-y+')
        for s in (-1, 1):
            P.block(BRASS, V, *sorted((s * 0.035, s * 0.075)), FLOOR_Y + 0.04, y1 - 0.04, z, z + 0.035, 0.008, 'y', 'z-y-y+')
        # one great handle, cut in two where the leaves meet
        cy, r = 1.45, 0.74
        T = V.at(0, cy, z + 0.03, pitch=math.pi / 2)
        P.lathe(BRASS, T, [(r - 0.02, 0.0), (r - 0.02, 0.07), (r + 0.03, 0.10), (r + 0.09, 0.07), (r + 0.10, 0.0)], 0, 0, 0, 36)
        q = [2 * math.pi * i / 36 for i in range(36)]
        P.poly(LACQUER, V, [((r - 0.01) * math.cos(a), cy + (r - 0.01) * math.sin(a), z + 0.065) for a in q], (0, 0, 1))
        lotus(P, GILT, V.at(0, cy - 0.30, z + 0.066), 0.60)
        P.block(DARK, V, -0.014, 0.014, cy - r - 0.1, cy + r + 0.1, z + 0.066, z + 0.075, 0, 'y', 'z-y-y+')
        for s in (-1, 1):
            rod(V, [(s * 0.17, cy - 0.98, z + 0.03), (s * 0.17, cy - 0.98, z + 0.24), (s * 0.17, cy + 0.98, z + 0.24), (s * 0.17, cy + 0.98, z + 0.03)], 0.042, BRASS, 8)
        # steps of lacquer and gold round the opening
        for x, top, d, zz, m in ((w + 0.22, y1 + 0.22, 0.18, 0.40, LACQUER), (w + 0.40, y1 + 0.40, 0.18, 0.28, GILT), (w + 0.60, y1 + 0.60, 0.20, 0.17, LACQUER), (w + 0.66, y1 + 0.66, 0.06, 0.10, BRASS)):
            P.frame(m, V, -x, x, FLOOR_Y, top, [(0.0, 0.0), (0.0, zz - 0.03), (0.02, zz), (d - 0.02, zz), (d, zz - 0.03), (d, 0.0)], sides='ltr')
        # the name, between three lines of speed
        x, y0, yy = 2.34, 7.24, 8.80
        P.block(LACQUER, V, -x - 0.10, x + 0.10, y0 - 0.10, yy + 0.10, 0.0, 0.22, 0.02, 'x', 'z-')
        pic(P, V, 'sign', -x, x, y0 + 0.02, yy - 0.02, 0.226, 0.35)
        bead(V, -x - 0.03, x + 0.03, y0 - 0.03, yy + 0.03, 0.25, 0.05)
        for s in (-1, 1):
            for i in range(3):
                a, b = sorted((s * (x + 0.10), s * (3.36 - 0.16 * abs(i - 1))))
                y = (y0 + yy) / 2 + (i - 1) * 0.30
                P.block(GILT, V, a, b, y - 0.05, y + 0.05, 0.0, 0.10, 0.012, 'x', 'z-')
            pier(V, s * 4.36, 1.60)
        rod(V, [(-1.7, yy + 0.02, 0.62), (1.7, yy + 0.02, 0.62)], 0.06, BRASS, 8)
        for e in (-1.2, 1.2):
            rod(V, [(e, yy + 0.06, 0.2), (e, yy + 0.02, 0.62)], 0.028, BRASS, 5)
        R.area(V, (0, yy - 0.04, 0.66), (0, y0 + 0.5, 0.2), '#ffdcae', 34, 3.2, 0.10)
        R.area(V, (0, 6.2, 2.6), (0, 1.8, 0), '#ffcf98', 90, 1.4, 1.0)

    def bay(V, x0, x1, m):
        """A field of cloth in a black frame, for what hangs on it."""
        e = 0.30
        S.face(SATIN, V, rect(x0, x1, FIELD[0], FIELD[1]), 0.0, [rect(x0 + e, x1 - e, FIELD[0] + e, FIELD[1] - e)])
        S.face(m, V, rect(x0 + e - 0.02, x1 - e + 0.02, FIELD[0] + e - 0.02, FIELD[1] - e + 0.02), -0.035)
        bead(V, x0 + e - 0.03, x1 - e + 0.03, FIELD[0] + e - 0.03, FIELD[1] - e + 0.03, 0.03, 0.06)
        for q in (0.22, 0.34):
            P.frame(BRASS, V, x0 + e + q, x1 - e - q, FIELD[0] + e + q, FIELD[1] - e - q, [(0.0, -0.03), (0.0, -0.012), (0.025, -0.012), (0.025, -0.03)])

    def poster(V, x, y, name, h=3.35):
        w = h * 330 / 500
        pic(P, V, name, x - w / 2, x + w / 2, y - h / 2, y + h / 2, 0.055, 0.22)
        P.frame(LACQUER, V, x - w / 2 - 0.13, x + w / 2 + 0.13, y - h / 2 - 0.13, y + h / 2 + 0.13, [(0.0, -0.03), (0.0, 0.11), (0.02, 0.13), (0.10, 0.13), (0.13, 0.06)])
        P.frame(BRASS, V, x - w / 2 - 0.02, x + w / 2 + 0.02, y - h / 2 - 0.02, y + h / 2 + 0.02, [(0.0, 0.055), (0.0, 0.085), (0.035, 0.075), (0.035, 0.055)])
        yy = y + h / 2 + 0.36
        rod(V, [(x - 0.55, yy, 0.52), (x + 0.55, yy, 0.52)], 0.055, BRASS, 8)
        rod(V, [(x, y + h / 2 + 0.14, 0.05), (x, yy + 0.05, 0.30), (x, yy, 0.52)], 0.022, BRASS, 5)
        R.area(V, (x, yy - 0.06, 0.55), (x, y - 0.3, 0.05), '#ffe0b4', 26, 1.2, 0.10)

    def settee(T, hw=2.75, deep=2.35):
        """A tub for two or three: plum velvet in channels, its back cut like a shell, a stepped foot of lacquer and gold."""
        r = 1.05
        arc = [(-hw + r - r * math.cos(t), r - r * math.sin(t)) for t in (math.pi / 2 * i / 7 for i in range(8))]
        plan = [(-hw, deep), (-hw, (deep + r) / 2)] + arc + [(-hw / 3, 0.0), (hw / 3, 0.0)] + [(-x, z) for x, z in arc[::-1]] + [(hw, (deep + r) / 2), (hw, deep)]
        from arches import even
        n = 21
        line = even(plan, n * 4)
        ln = 2 * (deep - r) + math.pi * r + 2 * (hw - r)
        seat, low = 0.98, 0.42

        def top(u):
            q = abs(2 * u - 1)
            return 1.52 + 1.12 * (1 - q ** 2.2) + 0.075 * abs(math.sin(math.pi * n * u))

        def side_(u, v, s):
            i = min(len(line) - 1, max(0, round(u * (len(line) - 1))))
            a, b = line[max(0, i - 1)], line[min(len(line) - 1, i + 1)]
            d = Vector((b[0] - a[0], 0, b[1] - a[1])).normalized()
            nn = Vector((-d.z, 0, d.x))                                   # into the seat
            h = top(u)
            if s < 0:                                                     # the channels
                p = 0.17 + 0.11 * abs(math.sin(math.pi * n * u)) ** 0.7
                p *= math.sqrt(max(0.0, 1 - max(0.0, (v - 0.86) / 0.14) ** 2)) * 0.9 + 0.1
                y = seat - 0.12 + (h - seat + 0.12) * v
                lean = -0.10 * v
            else:
                p, y, lean = -0.05 * math.sin(math.pi * v), low + (h - low) * v, -0.10 * v
            q = Vector((line[i][0], 0, line[i][1])) + nn * (p + lean + 0.02)
            return (q.x, y, q.z)
        for s, nu, nv, m in ((-1, n * 4, 6, PLUM), (1, n * 2, 3, PLUMD)):
            G = [[Vector(side_(i / nu, j / nv, s)) for i in range(nu + 1)] for j in range(nv + 1)]
            c = P.chart(m.dens)
            for j in range(nv):
                for i in range(nu):
                    ix = ((j, i), (j, i + 1), (j + 1, i + 1), (j + 1, i))[::1 if s < 0 else -1]

                    def nrm(a, b):
                        du = G[a][min(b + 1, nu)] - G[a][max(b - 1, 0)]
                        dv = G[min(a + 1, nv)][b] - G[max(a - 1, 0)][b]
                        return du.cross(dv) * (1 if s < 0 else -1)
                    uv = [(b / nu * ln, a / nv * 1.8) for a, b in ix]
                    P.poly(m, T, [G[a][b] for a, b in ix], [nrm(a, b) for a, b in ix], uv, c, uv)
        P.tube(BRASS, T, [side_(i / 63, 1.0, 1) for i in range(64)], 0.028, 5)
        inner = [(-hw + 0.12, deep), (-hw + 0.12, 0.7), (-hw + 0.75, 0.16), (hw - 0.75, 0.16), (hw - 0.12, 0.7), (hw - 0.12, deep)]
        # the seat: two cushions, full at the front
        for a, b in ((-hw + 0.20, -0.02), (0.02, hw - 0.20)):
            slab(P, PLUM, T, a, b, low + 0.16, seat + 0.06, 0.22, deep + 0.10, 0.14)
        P.block(PLUMD, T, -hw + 0.04, hw - 0.04, low, low + 0.20, 0.2, deep - 0.02, 0.02, 'x', 'z-y+')
        for d, y0, y1, m in ((0.02, 0.26, 0.42, LACQUER), (-0.06, 0.20, 0.26, GILT), (-0.16, 0.0, 0.20, LACQUER)):
            P.block(m, T, -hw - d, hw + d, y0, y1, 0.0, deep + d, 0.015, 'x', 'z-')
        del inner

    def cocktail(T, r=0.72, h=1.02):
        """A low round table of lacquer with a ring of brass."""
        P.lathe(LACQUER, T, [(0.0, h - 0.10), (r - 0.05, h - 0.10), (r, h - 0.07), (r, h - 0.02), (r - 0.03, h), (0.0, h)], 0, 0, 0, 28)
        P.lathe(BRASS, T, [(r - 0.01, h - 0.075), (r + 0.02, h - 0.045), (r - 0.01, h - 0.015)], 0, 0, 0, 28)
        P.lathe(LACQUER, T, [(0.0, 0.0), (0.44, 0.0), (0.44, 0.07), (0.34, 0.07), (0.34, 0.14), (0.24, 0.14), (0.24, 0.21), (0.10, 0.25), (0.09, h - 0.12), (0.22, h - 0.10)], 0, 0, 0, 20)
        for q, y in ((0.445, 0.055), (0.345, 0.125), (0.245, 0.195)):
            P.lathe(BRASS, T, [(q, y - 0.012), (q + 0.012, y), (q, y + 0.012)], 0, 0, 0, 20)

    def gramophone(T):
        """A cabinet for the records; on it the machine, its horn open like a morning glory, a record going round."""
        w, h, d = 1.42, 2.02, 1.02
        P.block(LACQUER, T, -w, w, 0.12, h, 0.0, d, 0.02, 'x', 'z-')
        P.block(GILT, T, -w - 0.03, w + 0.03, h, h + 0.05, 0.0, d + 0.04, 0.01, 'x', 'z-')
        P.block(LACQUER, T, -w - 0.06, w + 0.06, h + 0.05, h + 0.13, 0.0, d + 0.08, 0.015, 'x', 'z-')
        P.block(GILT, T, -w + 0.06, w - 0.06, 0.0, 0.12, 0.0, d - 0.05, 0.01, 'x', 'z-')
        for s in (-1, 1):
            a, b = sorted((s * 0.03, s * (w - 0.08)))
            pic(P, T, 'panel', a + 0.05, b - 0.05, 0.30, 0.30 + (b - a - 0.1) * 0.58, d + 0.006, 0.35, slot='paint')
            P.frame(BRASS, T, a, b, 0.22, h - 0.10, [(0.0, d), (0.0, d + 0.02), (0.025, d + 0.02), (0.025, d)])
            for y in (1.24, 1.34, 1.44):
                rod(T, [(a + 0.1, y, d + 0.01), (b - 0.1, y, d + 0.01)], 0.012, BRASS, 4)
            P.lathe(BRASS, T.at(s * 0.17, 1.06, d, pitch=math.pi / 2), [(0.0, 0.10), (0.06, 0.09), (0.07, 0.05), (0.03, 0.0)][::-1], seg=10)
        y = h + 0.13
        P.block(ROSY, T, -0.62, 0.62, y, y + 0.09, 0.02, 1.08, 0.02, 'x', 'z-')
        P.block(ROSY, T, -0.54, 0.54, y + 0.09, y + 0.46, 0.10, 1.0, 0.025, 'x')
        P.block(ROSY, T, -0.60, 0.60, y + 0.46, y + 0.54, 0.04, 1.06, 0.02, 'x')
        rod(T, [(0.54, y + 0.28, 0.55), (0.78, y + 0.28, 0.55), (0.78, y + 0.10, 0.55), (0.90, y + 0.10, 0.55)], 0.022, CHROME, 5)
        at, yy = (0.0, 0.55), y + 0.56
        P.lathe(M('cloth', '#3c1530', 0.9), T, [(0.47, 0.0), (0.47, 0.03), (0.0, 0.03)], at[0], yy, at[1], 24)
        with R.moving(kind='spin', at=tuple(round(v, 3) for v in T((at[0], yy, at[1]))), axis=(0, 1, 0), beat=1.6):
            U = T.at(at[0], yy + 0.035, at[1])
            P.lathe(M('plain', '#100e10', 0.16), U, [(0.45, 0.0), (0.45, 0.012), (0.155, 0.013)], 0, 0, 0, 28)
            for rr in (0.38, 0.30, 0.22):
                P.lathe(M('plain', '#2a272c', 0.10), U, [(rr + 0.018, 0.0135), (rr, 0.0145), (rr - 0.018, 0.0135)], 0, 0, 0, 28)
            u0, v0, u1, v1 = PLACES['label']
            q = [2 * math.pi * i / 18 for i in range(18)]
            P.poly(M('art', rough=0.5), U, [(0.155 * math.cos(a), 0.016, -0.155 * math.sin(a)) for a in q], (0, 1, 0), [((u0 + u1) / 2 + (u1 - u0) * 0.48 * math.cos(a), (v0 + v1) / 2 + (v1 - v0) * 0.48 * math.sin(a)) for a in q])
        arm = curve([(0.44, yy + 0.02, 0.20), (0.44, yy + 0.24, 0.20), (0.34, yy + 0.27, 0.32), (0.20, yy + 0.13, 0.52)], 10)
        P.tube(CHROME, T, arm, 0.026, 6)
        P.lathe(CHROME, T.at(0.20, yy + 0.12, 0.53, roll=0.3), [(0.0, -0.06), (0.09, -0.06), (0.10, 0.0), (0.09, 0.05), (0.0, 0.06)], seg=12)
        # the horn
        gold = M('plain', '#d9ab52', 0.22, 1.0)
        neck = curve([(0.44, yy + 0.16, 0.20), (0.44, yy + 0.55, 0.10), (0.36, yy + 0.98, 0.10), (0.18, yy + 1.22, 0.30)], 12)
        P.tube(gold, T, neck, 0.045, 7)
        H = T.at(0.18, yy + 1.22, 0.30, yaw=-0.42, pitch=math.pi / 2 - 0.30)
        n, rows = 12, ((0.045, 0.0), (0.075, 0.22), (0.14, 0.52), (0.27, 0.82), (0.47, 1.04), (0.74, 1.17), (0.86, 1.17))
        for s in (1, -1):
            m = gold if s < 0 else M('plain', '#7a2242', 0.30)
            G = []
            for r, hh in rows:
                k = (r / 0.86) ** 1.2
                G.append([Vector(((r * (1 + 0.075 * k * math.cos(n * t))) * math.cos(t), hh + 0.03 * k * math.cos(n * t) + (0.006 if s > 0 else 0), (r * (1 + 0.075 * k * math.cos(n * t))) * math.sin(t))) for t in (2 * math.pi * i / (n * 3) for i in range(n * 3))])
            c, N = P.chart(m.dens), n * 3
            for j in range(len(rows) - 1):
                for i in range(N):
                    k = (i + 1) % N
                    ix = ((j, i), (j + 1, i), (j + 1, k), (j, k))[::1 if s < 0 else -1]

                    def nrm(a, b):
                        du = G[a][(b + 1) % N] - G[a][(b - 1) % N]
                        dv = G[min(a + 1, len(rows) - 1)][b] - G[max(a - 1, 0)][b]
                        return dv.cross(du) * (1 if s < 0 else -1)
                    uv = [(b * 0.1, a * 0.2) for a, b in ix]
                    P.poly(m, H, [G[a][b] for a, b in ix], [nrm(a, b) for a, b in ix], uv, c, uv)
        for i in range(5):                                                # records in their sleeves
            P.block(M('plain', ('#c9a35c', '#7a2242', '#1c5a5e', '#d8c8a0', '#3a2a3a')[i], 0.7), T, -1.30 + 0.075 * i, -1.26 + 0.075 * i, y, y + 0.92, 0.10, 1.0, 0, 'y', 'y-')

    def peonies(T, y, k=1.0, n=9):
        """Peonies and lotus heads loose in a jar."""
        for i in range(n):
            a, t = i * 2.39996, math.sqrt((i + 0.3) / n)
            r = 0.52 * k * t
            p = (r * math.cos(a), y + k * (0.62 - 0.36 * t * t), r * math.sin(a))
            c = ('#e8a0a8', '#f2d4c8', '#d86a86', '#f6e8dc', '#c84a6a')[i % 5]
            P.ball(M('plain', c, 0.8), T, *p, 0.10 * k, 7, 5)
            petals(P, M('plain', c, 0.75).stain(1.05), T, p[0], p[1] - 0.10 * k, p[2], 0.085 * k, 0.24 * k, 6, 0.55, 1.35, i * 0.37, 0.02, 2)
            rod(T, [(0, y - 0.1, 0), p], 0.014, M('plain', '#3a5228', 0.6), 3)
        for i in range(11):
            a = i * 2.39996 + 0.8
            d = Vector((math.cos(a), 0, math.sin(a)))
            e = Vector((-d.z, 0, d.x))
            o = d * 0.12 * k + Vector((0, y + 0.10 * k, 0))
            L = (0.52 + 0.14 * (i % 3)) * k
            up = Vector((0, 0.22 + 0.10 * (i % 2), 0)) * k
            for s in (1, -1):
                q = [o, o + d * L * 0.5 + e * L * 0.20 + up, o + d * L + up * 0.7, o + d * L * 0.5 - e * L * 0.20 + up]
                P.poly(M('leaf', '#3e5e30', 0.5).stain(0.8 + 0.12 * (i % 4)), T, [tuple(v) for v in q][::s], (0, s, 0.2))

    def salon():
        """Either side of the doors: the settee under two posters, the gramophone under a third."""
        V = back
        bay(V, 5.24, 11.55, PLUMD)
        bay(V, -11.55, -5.24, PLUMD)
        poster(V, 7.05, 5.35, 'singer')
        poster(V, 9.75, 5.35, 'liner')
        poster(V, -8.4, 5.55, 'orchestra', 3.7)
        settee(V.at(8.4, FLOOR_Y, 0.32))
        for x, m, yaw in ((6.55, TEAL, 0.5), (10.2, M('cloth', '#c9a35c', 0.8), -0.45)):
            pillow(R, V.at(x, FLOOR_Y + 1.52, 1.10, yaw=yaw, pitch=-0.30), 0.98, 0.98, m, None, 0.18)
        cocktail(V.at(8.3, FLOOR_Y, 3.95))
        T = V.at(8.3, FLOOR_Y + 1.02, 3.95)
        for x, z in ((-0.26, 0.12), (0.24, -0.16)):
            coupe(T.at(x, 0, z), 0.95)
        gramophone(V.at(-8.0, FLOOR_Y, 0.20))
        J = V.at(-10.5, FLOOR_Y, 1.0)
        P.lathe(LACQUER, J, [(0.0, 0.0), (0.52, 0.0), (0.52, 0.10), (0.40, 0.14), (0.34, 1.30), (0.46, 1.38), (0.52, 1.42), (0.52, 1.50), (0.0, 1.50)], 0, 0, 0, 16)
        for h in (0.11, 1.40):
            P.lathe(BRASS, J, [(0.525, h - 0.015), (0.54, h), (0.525, h + 0.015)], 0, 0, 0, 16)
        P.lathe(LACQUER, J, [(0.31, 0.0), (0.37, 0.02), (0.37, 0.06), (0.32, 0.09), (0.0, 0.09)], 0, 1.50, 0, 14)
        R.vase(J, 'jar', M('plain', '#1f4e5c', 0.12), 0, 1.59, 0, 0.92, None, 18, False)
        peonies(J, 1.50 + 0.98, 1.05)
        for s in (-1, 1):
            pier(V, s * 12.42, 1.70, False)
            strip(V, *sorted((s * 11.55, s * A)))

    # ---------------------------------------------------------------- the corners and the floor

    def folding(T, first, turn=False):
        """A garden in lacquer on six leaves, set in a zigzag; its middle stands at the origin and faces +z."""
        w, h, a = 1.08, 5.95, math.radians(19)
        x, z = -3 * w * math.cos(a), 0.0
        for i in range(6):
            yaw = a if i % 2 == first else -a
            U = T.at(x, 0, z, yaw=yaw)
            k = 5 - i if turn else i
            P.block(LACQUER, U, 0.008, w - 0.008, 0.10, h, -0.05, 0.05, 0.012, 'y', 'z+')
            u0, u1 = k / 6, (k + 1) / 6
            pic(S, U, 'screen', 0.03, w - 0.03, 0.14, h - 0.04, 0.052, 0.20, dens=0.7, at=(u0 + 0.0015, 0.0, u1 - 0.0015, 1.0))
            P.frame(GILTD, U, 0.008, w - 0.008, 0.10, h, [(0.0, 0.03), (0.0, 0.066), (0.03, 0.062), (0.03, 0.05)])
            for q in (0.07, w - 0.07):
                P.block(BRASS, U, q - 0.045, q + 0.045, 0.0, 0.12, -0.045, 0.045, 0.01, 'y', 'y-')
            x, z = x + w * math.cos(yaw), z - w * math.sin(yaw)

    def torchere(T, h=6.3, power=150):
        """A tall lamp that throws its light at the ceiling."""
        for i, (r, y0, y1) in enumerate(((0.62, 0.0, 0.12), (0.48, 0.12, 0.24), (0.34, 0.24, 0.38))):
            P.lathe(LACQUER if i % 2 == 0 else BRASS, T, [(r, y0), (r, y1), (r - 0.16, y1)], 0, 0, 0, 18)
        fluted(P, BRASS, T, 0, 0, 0.38, h - 0.9, 0.095, 0.080, 8, 2, 2, 0.16)
        for r, y in ((0.17, h - 0.92), (0.26, h - 0.80), (0.36, h - 0.66)):
            P.lathe(BRASS, T, [(0.0, 0.0), (r, 0.0), (r, 0.07), (0.0, 0.08)], 0, y, 0, 18)
        for i, (r0, r1, y0, y1) in enumerate(((0.36, 0.52, h - 0.58, h - 0.34), (0.56, 0.74, h - 0.32, h - 0.08), (0.80, 1.00, h - 0.06, h + 0.18))):
            P.lathe(glow('#ffdca8', 1.15 + 0.22 * i), T, [(r0, y0), (r1, y1)], 0, 0, 0, 24)
            P.lathe(BRASS, T, [(r1 - 0.02, y1 - 0.015), (r1 + 0.025, y1), (r1 - 0.02, y1 + 0.02)], 0, 0, 0, 24)
        P.lathe(glow('#fff0cc', 2.2), T, [(0.98, h + 0.17), (0.4, h - 0.02), (0.0, h - 0.04)][::-1], 0, 0, 0, 18)
        R.halo(T, (0, h + 0.05, 0), 3.4, '#8a5c30', 0.0)
        R.lamp(T, (0, h + 0.75, 0), '#ffcf98', power, 0.35)

    def corners():
        for s in (-1, 1):
            T = F.at(s * 14.35, FLOOR_Y, 14.35, yaw=math.pi + s * math.pi / 4)
            folding(T, 0 if s < 0 else 1, s > 0)
            torchere(F.at(s * 16.15, FLOOR_Y, 16.15), 6.75)
            R.palm(F.at(s * 15.7, 0, -15.5), 5.0, LACQUER, 12, 0.62, None, 1.15)

    def bentwood(T):
        """A small black chair with a fan of gold in its back."""
        for x, z in ((-0.42, 0.40), (0.42, 0.40), (-0.36, -0.40), (0.36, -0.40)):
            rod(T, [(x * 1.12, 0.0, z * 1.12), (x, 0.92, z)], 0.040, LACQUER, 6)
        P.lathe(LACQUER, T, [(0.0, 0.90), (0.50, 0.90), (0.54, 0.95), (0.52, 0.99)], 0, 0, 0, 20)
        P.lathe(PLUM, T, [(0.52, 0.99), (0.51, 1.06), (0.40, 1.12), (0.0, 1.14)], 0, 0, 0, 20)
        hoop = curve([(-0.40, 0.95, -0.36), (-0.44, 1.60, -0.50), (-0.30, 2.14, -0.60), (0.0, 2.28, -0.64), (0.30, 2.14, -0.60), (0.44, 1.60, -0.50), (0.40, 0.95, -0.36)], 20)
        P.tube(LACQUER, T, hoop, 0.042, 6)
        for i in range(7):
            t = math.radians(30 + 20 * i)
            p, q = Vector((0.10 * math.cos(t), 1.22 + 0.10 * math.sin(t), -0.44)), Vector((0.36 * math.cos(t), 1.26 + 0.92 * math.sin(t), -0.44 - 0.17 * math.sin(t)))
            rod(T, [tuple(p), tuple(q)], 0.018, BRASS, 4)
        rod(T, [(-0.40, 1.20, -0.42), (0.40, 1.20, -0.42)], 0.024, LACQUER, 5)

    def cabaret(T, turn=0.0):
        """A table for two under ivory cloth, a rose lamp between the glasses."""
        r, h = 0.98, 1.52

        def fall(u, v):
            t = 2 * math.pi * u
            q = v ** 0.8
            rr = r + 0.10 * q + 0.085 * q * math.cos(11 * t) + 0.03 * q * math.cos(4 * t + 1.0)
            return (rr * math.cos(t), h - 1.18 * v, -rr * math.sin(t))
        nu, nv = 44, 4
        m = M('cloth', '#efe3cc', 0.9)
        G = [[Vector(fall(i / nu, j / nv)) for i in range(nu + 1)] for j in range(nv + 1)]
        c = P.chart(m.dens)

        def nrm(a, b):
            du = G[a][(b + 1) % nu] - G[a][(b - 1) % nu]
            dv = G[min(a + 1, nv)][b] - G[max(a - 1, 0)][b]
            q = du.cross(dv)
            return q if q.dot(Vector((G[a][b].x, 0, G[a][b].z))) > 0 else -q
        for j in range(nv):
            for i in range(nu):
                ix = ((j + 1, i), (j + 1, i + 1), (j, i + 1), (j, i))
                uv = [(b / nu * 6.0, a / nv * 1.2) for a, b in ix]
                P.poly(m, T, [G[a][b] for a, b in ix], [nrm(a, b) for a, b in ix], uv, c, uv)
        P.lathe(m, T, [(r, h), (0.5, h + 0.004), (0.0, h + 0.004)], 0, 0, 0, 28)
        L = T.at(0, h, 0)
        P.lathe(BRASS, L, [(0.0, 0.0), (0.17, 0.0), (0.17, 0.03), (0.10, 0.05), (0.035, 0.10), (0.03, 0.42)], 0, 0, 0, 14)
        R.shade(L, 0, 0.38, 0, 0.30, 0.16, 0.34, '#ff9a86', 16, 1.7)
        R.lamp(L, (0, 0.52, 0), '#ffa890', 15, 0.16)
        R.halo(L, (0, 0.55, 0), 1.7, '#7a4034', 0.0)
        for a in (0.9, 0.9 + math.pi):
            coupe(L.at(0.58 * math.cos(a + turn), 0, 0.58 * math.sin(a + turn)), 0.95)
        P.lathe(M('plain', '#f4eee0', 0.2), L, [(0.0, 0.0), (0.16, 0.0), (0.26, 0.035), (0.27, 0.045), (0.16, 0.015), (0.0, 0.012)], 0.46 * math.cos(turn - 0.6), 0.004, 0.46 * math.sin(turn - 0.6), 16)
        for a in (turn, turn + math.pi * 0.86):
            x, z = 1.62 * math.cos(a), 1.62 * math.sin(a)
            bentwood(T.at(x, 0, z, yaw=math.atan2(-x, -z)))

    # ---------------------------------------------------------------- light, and everything in its place

    def night():
        R.area(front, (0, 3.4, -DEEP - 0.5), (0, 0.4, 12), '#a196dc', 150, 11.0, 9.4)          # dusk and the far lights
        for s in (-1, 1):
            R.area(front, (s * 11.95, 3.6, -1.1), (s * 8.5, 0.4, 10), '#958fd8', 44, 4.4, 7.2)
            R.area(back, (s * 8.3, 8.6, 5.2), (s * 8.3, 0.2, 1.0), '#ffcf98', 130, 4.6, 0.6)       # over the settee, and over the records
            T = F.at(s * 14.35, FLOOR_Y, 14.35, yaw=math.pi + s * math.pi / 4)                     # on the screens in the corners
            R.area(T, (0, 8.2, 3.6), (0, 2.6, 0.0), '#ffd4a0', 120, 5.0, 0.5)
        for V in (front, left, back, right):                                  # what the ceiling gives back to the walls
            R.area(V, (0, 9.3, 11.5), (0, 3.0, 0.0), '#ffcf9c', 90, 16.0, 0.8)

    ceiling()
    view_wall()
    terrace()
    shell()
    band()
    for s in (-1, 1):
        panel(left, *sorted((s * 9.10, s * 15.02)), 'branch', s > 0)
        pier(left, s * 15.92, lamp=False)
        strip(left, *sorted((s * 7.35, s * 9.10)))
        strip(left, *sorted((s * 15.02, s * A)))
        panel(right, *sorted((s * 8.86, s * 15.02)), 'branch', s < 0)
        pier(right, s * 15.92, lamp=False)
        strip(right, *sorted((s * 15.02, s * A)))
    base(left, [(-A, -7.35), (7.35, A)])
    head(left)
    bar()
    base(right, [(-A, -7.06), (7.06, A)])
    head(right)
    gate()
    salon()
    base(back, [(-A, -3.42), (3.42, A)])
    head(back)
    corners()
    for s, t in ((-1, 0.6), (1, -0.4)):
        cabaret(F.at(-12.5, FLOOR_Y, s * 8.7), t)
    night()
    boats()
    with R.moving(kind='far'):
        river()
        bank()
        heaven()
    return dict(room=R, sheets=dict(art='shanghai-art', view='shanghai-view'), floor=('#33291f', '#3c1f34', 7.5), pendant=('#ffd29a', 640), exposure=1.0,
                shell=(19.0, FLOOR_Y, CEIL[2]), sky=(SKY[0], round(math.radians(SKY[1]), 4), *SKY[2:]), reach=135, plan=None,
                mirror=(art_.MIRROR[0], round(math.radians(art_.MIRROR[1]), 4), *art_.MIRROR[2:], *(round(v, 5) for v in PLACES['mirror'])))
