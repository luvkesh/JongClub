"""The emperor's hall in the Forbidden City, on a bright morning after snow (see lit_rooms.py). Before you the Dragon Throne on
its dais, behind it the seven-leaved screen, golden dragons coiled up the columns on either side. Behind you the doors stand
open on the great court, white to its walls. To your left the emperor's treasures and the warm chamber with a red plum tree at
its window; to your right the golden bells, the drum and the great clock.
"""
import math

from mathutils import Vector

import imperial_art as art_
import palace_things as th
from lit_kit import FLOOR_Y, M, X
from lit_parts import pictures
from lit_rooms import VASES, Room, side
from lit_set import horn
from palace_things import CORAL, GILT, GOLD, LAPIS, both, corners, flame, frame_at, head, prism, serpent, skin
from palace_view import SPAN

A, WALL, END = 18.0, 24.5, 29.3                 # the line of the columns; the walls to either side; the wall behind the throne
CEIL = 12.6
COLS = (-18.0, -6.5, 6.5, 18.0)
RC, RG = 0.78, 0.85                             # red columns, golden columns
B0, B1, B2, B3 = 8.4, 9.5, 9.9, 11.3            # foot and head of the lower painted beam, and of the upper one
HI = 10.3                                       # the foot of the beams before the throne
FAR, EYE = art_.FAR, art_.EYE
PLACES = {**art_.layout()[2], **art_.layout(art_.SHINE)[2]}
pic = pictures(PLACES)
at_ = PLACES.__getitem__
SUN = (0.655, 0.405, 0.638)                     # toward the sun, as it shines in at the doors

VERM = M('plain', '#8e1d12', 0.20)              # columns, lacquered
REDW = M('timber', '#a03222', 0.62)             # doors and frames under red paint
DARKR = M('timber', '#5e1d14', 0.60)
WASH = M('plaster', '#9a3526', 1.0)             # a wall under red wash
ZITAN = M('timber', '#5a2a1e', 0.50)            # purple sandalwood
MARBLE = M('pale', '#f4f1ea', 0.42)
GREENB, BLUEB = M('plain', '#175242', 0.5), M('plain', '#1d4590', 0.5)
LEAFY = M('plain', '#c4933c', 0.42)
REDL = M('plain', '#8c1c12', 0.22)              # lacquered rails and stands
SNOW = M('plain', '#eef2f8', 0.95)
JADE = M('plain', '#9fbf9a', 0.18)
WHITEJ = M('plain', '#e9ead9', 0.18)
CHINA = M('plain', '#f0ece0', 0.12)
CELADON = M('plain', '#a9c4ae', 0.14)
OXBLOOD = M('plain', '#7a1512', 0.12)
BRONZE = M('plain', '#8a7a52', 0.40, 1.0)
IRONB = M('plain', '#3a3a34', 0.5, 1.0)


def rect(x0, x1, y0, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def cuts(a, b, one):
    n = max(1, round(abs(b - a) / one))
    return [a + (b - a) * i / n for i in range(n + 1)]


def imperial(seed=97):
    R = Room(seed)
    S, P, rnd = R.S, R.P, R.rnd
    F = X()
    front, left, back, right = (side(k, A) for k in (0, 2, 4, 6))
    lay = lambda y, V=F: V.at(0, y, 0, pitch=math.pi / 2)                 # a plane that looks down: its y runs along z
    flat = lambda y, V=F: V.at(0, y, 0, pitch=-math.pi / 2)               # a plane that looks up: its y runs back from z
    glow = lambda c, k=1.0: M('glow', c, emit=k)

    def vase(T, kind, m, h, seg=18, region=None):
        """`h` high whatever its shape; `region`: a picture wrapped round it."""
        s = VASES[kind]
        k = h / max(p[1] for p in s)
        if region:
            u0, v0, u1, v1 = at_(region)
            P.lathe(M('art', '#ffffff', 0.14), T, s, seg=seg, k=k, hard=60, region=(u1, v0, u0, v1))
        else:
            P.lathe(m, T, s, seg=seg, k=k, hard=60)

    def tiled(B, V, name, x0, x1, y0, y1, z, nx, ny, rough=0.6, at=(0, 0, 1, 1), **kw):
        f = lambda a, b, t: a + (b - a) * t
        for i in range(nx):
            for j in range(ny):
                pic(B, V, name, f(x0, x1, i / nx), f(x0, x1, (i + 1) / nx), f(y0, y1, j / ny), f(y0, y1, (j + 1) / ny), z, rough,
                    at=(f(at[0], at[2], i / nx), f(at[1], at[3], j / ny), f(at[0], at[2], (i + 1) / nx), f(at[1], at[3], (j + 1) / ny)), **kw)

    # ---------------------------------------------------------------- the frame of the hall

    def column(x, z, r=RC, foot=B0, gold=False):
        """A trunk of nanmu under many coats of lacquer, on a drum of white marble."""
        P.lathe(MARBLE, F, [(r * 1.62, 0.0), (r * 1.62, 0.07), (r * 1.34, 0.19), (r * 1.17, 0.31), (r * 1.02, 0.38)], x, FLOOR_Y, z, 16, hard=40)
        w = lambda y: r * (1.0 - 0.05 * (y - FLOOR_Y) / (CEIL - FLOOR_Y))
        if gold:
            u0, v0, u1, v1 = at_('coil')
            ys = [FLOOR_Y + 0.38, FLOOR_Y + 0.55, 0.2, 1.8, 3.6, 5.4, 7.2, foot - 0.43, foot - 0.32]   # rows just clear of the hoops, which would shade them
            V = F.at(x, 0, z, yaw=0.4)
            P.lathe(M('art', '#f2d6a6', 0.40), V, [(w(y), y) for y in ys], seg=16, region=(u1, v0, u0, v1))
            ys = [foot - 0.32, foot - 0.02, foot + 0.10, CEIL]
            P.lathe(LEAFY, F, [(w(y) * 1.0, y) for y in ys], x, 0, z, 16)
        else:
            ys = [FLOOR_Y + 0.38, FLOOR_Y + 0.55, FLOOR_Y + 1.6, 1.8, 4.2, 6.4, foot - 0.43, foot - 0.10, foot + 0.12, CEIL]
            P.lathe(VERM, F, [(w(y), y) for y in ys], x, 0, z, 16)
        for y in (FLOOR_Y + 0.42, foot - 0.30):                             # a hoop of gilt bronze at its foot and at its neck
            P.lathe(GOLD, F, [(w(y) * 0.99, -0.10), (w(y) * 1.055, 0.0), (w(y) * 0.99, 0.10)], x, y, z, 16, hard=70)

    def painted(V, x0, x1, y0, y1, z, name='beam', d=0.42, under=True, B=S):
        """A great beam painted in azurite and malachite: each half runs from its column to the middle. A short one keeps the end
        with the coiled dragon and the running dragon, and leaves out what lies between."""
        w, h = x1 - x0, y1 - y0
        half, full = w / 2, h * 8.065
        if half > 0.78 * full:
            parts = [(0.0, 1.0)]
        elif half > 0.55 * full:
            parts = [(0.0, 0.235), (0.535, 1.0)]
        else:
            parts = [(0.535, 1.0)]
        k = half / sum(b - a for a, b in parts)
        x = 0.0
        for a, b in parts:
            L = (b - a) * k
            pic(B, V, name, x0 + x, x0 + x + L, y0, y1, z + d, 0.5, at=(a, 0, b, 1), dens=1.1)
            pic(B, V, name, x1 - x - L, x1 - x, y0, y1, z + d, 0.5, at=(b, 0, a, 1), dens=1.1)
            x += L
        if under:
            n = max(1, round(w / (2 * d * 12.3)))
            for i in range(n):
                pic(B, lay(y0, V), 'band', x0 + w * i / n, x0 + w * (i + 1) / n, z - d, z + d, 0.0, 0.5, at=(0, 0, 1, 1))
        B.quad(GREENB, V, (x1, y0, z - d), (x0, y0, z - d), (x0, y1, z - d), (x1, y1, z - d), 'x', (0, 0, -1))

    def chip(V, x0, x1, y0, y1, z0, z1, c, ends=True):
        """A block or an arm of a bracket: its face from the painted sheet, its foot and its ends in the plain colour."""
        pic(P, V, 'gong', x0, x1, y0, y1, z1, 0.5, at=(0.02 + 0.5 * c, 0.03, 0.48 + 0.5 * c, 0.97))
        m = BLUEB if c == 0 else GREENB
        P.quad(m, V, (x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1), 'x', (0, -1, 0))
        for x, s in ((x0, -1), (x1, 1)) if ends else ():
            P.quad(m, V, (x, y0, z0), (x, y0, z1), (x, y1, z1), (x, y1, z0), 'y', (s, 0, 0))

    def brackets(V, x0, x1, z=0.0, one=1.72):
        """The rows of carved brackets that carry the ceiling on the beams."""
        n = max(1, round((x1 - x0) / one))
        S.quad(M('plain', '#8a2b1a', 0.6), V, (x0, B3, z), (x1, B3, z), (x1, CEIL, z), (x0, CEIL, z), 'x', (0, 0, 1))
        for i in range(n):
            x, c = x0 + (x1 - x0) * (i + 0.5) / n, i % 2
            chip(V, x - 0.19, x + 0.19, B3, B3 + 0.30, z, z + 0.36, c)
            chip(V, x - 0.50, x + 0.50, B3 + 0.30, B3 + 0.53, z, z + 0.32, 1 - c)
            for q in (-0.40, 0.0, 0.40):
                chip(V, x + q - 0.12, x + q + 0.12, B3 + 0.53, B3 + 0.69, z, z + 0.42, c, False)
            chip(V, x - 0.66, x + 0.66, B3 + 0.69, B3 + 0.92, z, z + 0.48, 1 - c)
            for q in (-0.54, 0.0, 0.54):
                chip(V, x + q - 0.12, x + q + 0.12, B3 + 0.92, B3 + 1.08, z, z + 0.56, c, False)
            chip(V, x - 0.09, x + 0.09, B3 + 0.40, B3 + 0.62, z + 0.32, z + 0.74, c)
        P.block(BLUEB, V, x0, x1, B3 + 1.08, CEIL, z + 0.10, z + 0.62, 0.02, 'x', 'x-x+y+z-')

    def line(V, xs, z=0.0, high=()):
        """The beams of one side, from column to column."""
        for i, (a, b) in enumerate(zip(xs, xs[1:])):
            r = [RG if abs(abs(q) - 9.6) < 0.01 else RC for q in (a, b)]
            x0, x1 = a + r[0] * 0.90, b - r[1] * 0.90
            if i not in high:
                painted(V, x0, x1, B0, B1, z, 'beam' if i % 2 else 'beam2')
                n = max(1, round((x1 - x0) / (0.4 * 12.3)))
                for q in range(n):
                    pic(S, V, 'band', x0 + (x1 - x0) * q / n, x0 + (x1 - x0) * (q + 1) / n, B1, B2, z + 0.26, 0.5)
                painted(V, x0, x1, B2, B3, z, 'beam2' if i % 2 else 'beam', 0.38, False)
            else:
                painted(V, x0, x1, HI, B3, z, 'beam', 0.42)
            brackets(V, x0, x1, z)

    def ceiling():
        """Coffers with a dragon in each, and over the table the well in which the great dragon lies coiled."""
        T, one = lay(CEIL), 2.25
        for i in range(-11, 11):
            for j in range(-13, 8):
                x, z = i * one, j * one
                if -2 <= i < 2 and -2 <= j < 2:
                    continue
                x1, x0, z0 = min(x + one, WALL + 0.1), max(x, -WALL - 0.1), max(z, -END)
                g = 0.99 if (i + j) % 2 else 0.90
                pic(S, T, 'coffer', x0 + 0.07, x1 - 0.07, z0 + 0.07, z + one - 0.07, 0.0, 0.7, dens=0.34, tint=(g, g, g))
        y0, w = CEIL - 0.20, 0.10
        L = [v * 6.75 for v in range(-3, 4)] + [WALL]
        L = [-WALL] + L[0:] if L[0] > -WALL else L
        for i in range(-10, 11):                                          # the bars between them
            c = i * one
            # They take their light where they are cut, so the cuts lie between two crossings.
            q = [-END, -25.9, -21.4, -14.6, -7.9, -5.6] + ([-4.5, 4.5] if abs(c) < 4.4 else [1.1]) + [5.6, 12.4, 16.9, 18.0]
            for a, b in zip(q, q[1:]):
                if abs(c) < 4.4 and a == -4.5:
                    continue
                P.quad(GREENB, F, (c - w, y0, a), (c + w, y0, a), (c + w, y0, b), (c - w, y0, b), 'y', (0, -1, 0))
                for s in (-1, 1):
                    P.quad(GREENB, F, (c + s * w, y0, a), (c + s * w, y0, b), (c + s * w, CEIL, b), (c + s * w, CEIL, a), 'x', (s, 0, 0))
        for j in range(-12, 8):
            c = j * one
            q = [-WALL, -23.6, -19.1, -12.4, -5.6] + ([-4.5, 4.5] if abs(c) < 4.4 else [1.1]) + [5.6, 12.4, 19.1, 23.6, WALL]
            for a, b in zip(q, q[1:]):
                if abs(c) < 4.4 and a == -4.5:
                    continue
                P.quad(GREENB, F, (a, y0 - 0.004, c - w), (b, y0 - 0.004, c - w), (b, y0 - 0.004, c + w), (a, y0 - 0.004, c + w), 'x', (0, -1, 0))
                for s in (-1, 1):
                    P.quad(GREENB, F, (a, y0, c + s * w), (b, y0, c + s * w), (b, CEIL, c + s * w), (a, CEIL, c + s * w), 'x', (0, 0, s))
        for i in range(-7, 8):                                            # a gilt boss where they cross
            for j in range(-10, 8):
                if max(abs(i), abs(j)) >= 2:
                    P.poly(LEAFY.stain(1.1), F, [(i * one + 0.17 * math.cos(q), y0 - 0.014, j * one + 0.17 * math.sin(q)) for q in (0, math.pi / 2, math.pi, math.pi * 1.5)], (0, -1, 0))
        # the well: a square frame, an eight-sided one within it, a round one within that; all of it is seen from below
        poly_ = lambda r, n: [(r / math.cos(math.pi / n) * math.sin(math.tau * (i + 0.5) / n), r / math.cos(math.pi / n) * math.cos(math.tau * (i + 0.5) / n)) for i in range(n)]
        prism(P, GREENB, F, [(4.38, CEIL + 0.57), (4.38, CEIL + 0.15)], 4)
        prism(P, LEAFY, F, [(4.30, CEIL + 0.10), (4.36, CEIL - 0.21), (4.52, CEIL - 0.21)], 4)
        S.face(LEAFY.stain(0.9), lay(CEIL + 0.60), poly_(4.38, 4), 0.0, [poly_(3.80, 8)])
        for i in range(4):                                                # a dragon in each corner between the square and the eight sides
            q = math.pi / 4 + i * math.pi / 2
            pic(S, F.at(4.62 * math.sin(q), CEIL + 0.592, 4.62 * math.cos(q), yaw=q).at(pitch=math.pi / 2), 'coffer', -0.72, 0.72, -0.72, 0.72, 0.0, 0.6, dens=0.5)
        prism(P, BLUEB, F, [(3.80, CEIL + 1.36), (3.80, CEIL + 0.64)], 8)
        for i in range(8):                                                # brackets round the eight sides
            V = F.at(3.78 * math.sin(math.tau * i / 8), 0, 3.78 * math.cos(math.tau * i / 8), yaw=math.tau * i / 8 + math.pi)
            for q in (-1, 0, 1):
                chip(V, q * 0.98 - 0.17, q * 0.98 + 0.17, CEIL + 0.66, CEIL + 0.88, 0.0, 0.20, i % 2)
                chip(V, q * 0.98 - 0.42, q * 0.98 + 0.42, CEIL + 0.88, CEIL + 1.10, 0.0, 0.16, 1 - i % 2)
                chip(V, q * 0.98 - 0.30, q * 0.98 + 0.30, CEIL + 1.10, CEIL + 1.28, 0.0, 0.30, i % 2)
        S.face(LEAFY, lay(CEIL + 1.40), poly_(3.82, 8), 0.0, [poly_(3.16, 24)])
        prism(P, GREENB, F, [(2.885, CEIL + 2.04), (3.14, CEIL + 1.45)], 24)
        prism(P, LEAFY, F, [(2.52, CEIL + 2.32), (2.70, CEIL + 2.08), (2.90, CEIL + 2.08)], 24)
        u0, v0, u1, v1 = at_('well')
        ring = [(2.56 * math.cos(q), 2.56 * math.sin(q)) for q in (math.tau * i / 24 for i in range(24))]
        S.poly(M('art', '#ffffff', 0.5), lay(CEIL + 2.30), [(x, y, 0) for x, y in ring], (0, 0, 1), [(u0 + (u1 - u0) * (0.5 + x / 5.2), v0 + (v1 - v0) * (0.5 + y / 5.2)) for x, y in ring])

    # ---------------------------------------------------------------- walls and doors

    def leaf(V, x0, x1, y0, y1, z, emit=1.0, tint='#ffffff', mid=(0.215, 0.30), back_=False):
        """One leaf of a lattice door: papered above, a carved skirt below. `mid`: from which shares of its height the narrow
        panel lies."""
        s, h = 0.15, y1 - y0
        a, b = y0 + h * mid[0], y0 + h * mid[1]
        S.frame(REDW, V, x0, x1, y0, y1, [(0.0, z - 0.06), (0.0, z + 0.06), (0.02, z + 0.08), (s - 0.03, z + 0.08), (s, z + 0.03), (s, z)], sides='bltr')
        for y in (a, b):
            S.block(REDW, V, x0 + s, x1 - s, y - 0.07, y + 0.07, z - 0.04, z + 0.07, 0.015, 'x', 'x-x+z-')
        pic(P, V, 'paper', x0 + s, x1 - s, b + 0.07, y1 - s, z + 0.01, 0.8, tint=tint, slot='view', emit=emit, back=back_)
        pic(S, V, 'strip', x0 + s, x1 - s, a + 0.07, b - 0.07, z + 0.02, 0.5, dens=1.4)
        pic(S, V, 'skirt', x0 + s, x1 - s, y0 + s, a - 0.07, z + 0.02, 0.5, dens=1.4)
        for y in (y0, y1):                                               # gilt plates at its corners
            for x, d in ((x0, 1), (x1, -1)):
                e = 1 if y == y0 else -1
                P.poly(GOLD, V, [(x, y, z + 0.086), (x + d * 0.34, y, z + 0.086), (x + d * 0.24, y + e * 0.13, z + 0.086), (x + d * 0.13, y + e * 0.24, z + 0.086), (x, y + e * 0.34, z + 0.086)], (0, 0, 1))

    def shell():
        # behind the throne
        V = F.at(0, 0, -END)
        S.quad(WASH, V, (-WALL, FLOOR_Y, 0), (WALL, FLOOR_Y, 0), (WALL, CEIL, 0), (-WALL, CEIL, 0), 'x', (0, 0, 1))
        for a, b in ((-WALL, -9.6), (-9.6, 9.6), (9.6, WALL)):
            painted(V, a, b, HI, B3, 0.30, 'beam2' if a else 'beam', 0.10, True)
        for s in (-1, 1):                                                 # lattices high in the wall, above the cabinets
            for i in range(4):
                x = s * (11.0 + 3.25 * i)
                pic(P, V, 'paper', x - 1.38 + s * 1.2, x + 1.38 + s * 1.2, 6.9, 9.9, 0.05, 0.8, at=(0.0, 0.0, 1.0, 0.47), slot='view', emit=0.62, tint='#dfe8f6')
                S.frame(REDW, V, x - 1.56 + s * 1.2, x + 1.56 + s * 1.2, 6.72, 10.08, [(0.0, 0.02), (0.0, 0.16), (0.14, 0.16), (0.19, 0.06)])
        # to either side
        for V, s in ((left.at(0, 0, A - WALL), -1), (right.at(0, 0, A - WALL), 1)):
            holes = [(-4.5, 4.5, 0.30, 6.70)] if s < 0 else []
            S.sheet(WASH, V, -18.0, END, FLOOR_Y, CEIL, 0.0, holes) if s < 0 else S.sheet(WASH, V, -END, 18.0, FLOOR_Y, CEIL, 0.0)
            x0, x1 = (-18.0, END) if s < 0 else (-END, 18.0)
            for a, b in ((-18.0, -6.5), (-6.5, 6.5), (6.5, 18.0)):
                painted(V, a, b, B2, B3, 0.20, 'beam', 0.10, False)
            for x in COLS:                                                # half columns against the wall
                P.lathe(VERM, V, [(0.55, y) for y in (FLOOR_Y, 0.5, 3.0, 5.5, 7.6, B2)], x, 0, 0.02, 12, arc=(0.0, math.pi))
                P.lathe(MARBLE, V, [(0.86, 0), (0.86, 0.10), (0.66, 0.22), (0.62, 0.34), (0.55, 0.36)], x, FLOOR_Y, 0.02, 12, arc=(0.0, math.pi), hard=40)
        for x in (-18.0, 18.0):
            P.lathe(VERM, F.at(0, 0, -END), [(0.55, y) for y in (FLOOR_Y, 0.5, 3.0, 5.5, 7.6, B2)], x, 0, 0.02, 12, arc=(0.0, math.pi))
            P.lathe(MARBLE, F.at(0, 0, -END), [(0.86, 0), (0.86, 0.10), (0.66, 0.22), (0.62, 0.34), (0.55, 0.36)], x, FLOOR_Y, 0.02, 12, arc=(0.0, math.pi), hard=40)
        # beams from the columns to the walls
        for V, xs in ((left, (-18.0, -6.5, 6.5, 18.0)), (right, (-18.0, -6.5, 6.5, 18.0))):
            for x in xs:
                for s in (-1, 1):
                    U = V.at(x, 0, -3.6, yaw=s * math.pi / 2)
                    pic(S, U, 'beam2', -2.9, 2.9, B2, B3, 0.36, 0.5, at=(0.535, 0, 1.0, 1))
                U = V.at(x, 0, -3.6, yaw=math.pi / 2)
                pic(S, lay(B2, U), 'band', -2.9, 2.9, -0.36, 0.36, 0.0, 0.5, at=(0, 0, 0.6, 1))
        for x in (-9.6, 9.6):
            U = F.at(x, 0, -22.75, yaw=-math.pi / 2 if x > 0 else math.pi / 2)
            painted(U, -4.05, 4.05, HI, B3, 0.0, 'beam', 0.36)
        # the side you came in by
        V = back
        for s in (-1, 1):
            S.quad(WASH, V, *[(s * x, y, 0.0) for x, y in ((18.5, FLOOR_Y), (WALL, FLOOR_Y), (WALL, CEIL), (18.5, CEIL))], 'x', (0, 0, 1))
            x0, x1 = 6.2 + RC * 0.86, 18.0 - RC * 0.86
            for i in range(4):
                a, b = x0 + (x1 - x0) * i / 4, x0 + (x1 - x0) * (i + 1) / 4
                a, b = (a, b) if s > 0 else (-b, -a)
                leaf(V, a, b, FLOOR_Y + 0.16, B0, 0.0, (1.0, 0.97, 1.03, 0.98)[i] * (0.80 if s < 0 else 0.90))
            P.quad(DARKR, V, (s * x0, FLOOR_Y, -0.30), (s * x1, FLOOR_Y, -0.30), (s * x1, B0, -0.30), (s * x0, B0, -0.30), 'y', (0, 0, -1))   # paper lets the light through, but not the sun
            S.block(REDW, V, *sorted((s * x0, s * x1)), FLOOR_Y, FLOOR_Y + 0.17, -0.12, 0.16, 0.03, 'x', 'x-x+y-z-')
        S.block(REDW, V, -6.2 + RC * 0.86, 6.2 - RC * 0.86, B0 - 0.30, B0, -0.14, 0.14, 0.03, 'x', 'x-x+y+')
        S.block(REDW, V, -6.2 + RC * 0.86, 6.2 - RC * 0.86, FLOOR_Y, FLOOR_Y + 0.14, -0.14, 0.14, 0.03, 'x', 'x-x+y-')

    def panes():
        """The papered windows to your right, over a low wall of glazed tiles."""
        V = right.at(0, 0, A - WALL + 0.05)
        for k, (a, b) in enumerate(((-17.4, -7.1), (-5.9, 5.9), (7.1, 17.4))):
            n = 4
            for i in range(n):
                x0, x1 = a + (b - a) * i / n, a + (b - a) * (i + 1) / n
                S.frame(REDW, V, x0, x1, 1.30, 8.20, [(0.0, 0.0), (0.0, 0.14), (0.13, 0.14), (0.17, 0.05), (0.17, 0.0)])
                h, w = 6.56, x1 - x0 - 0.34
                share = min(1.0, h * (200 / 470) / w)
                pic(P, V, 'paper', x0 + 0.17, x1 - 0.17, 1.47, 8.03, 0.02, 0.8, slot='view', emit=(0.76, 0.86, 0.94)[k] * (1.0, 0.97, 1.03, 0.98)[i])
            for i in range(3):                                            # a row of small ones above
                x0, x1 = a + (b - a) * i / 3, a + (b - a) * (i + 1) / 3
                S.frame(REDW, V, x0, x1, 8.30, B2 + 0.04, [(0.0, 0.0), (0.0, 0.12), (0.11, 0.12), (0.14, 0.04), (0.14, 0.0)])
                pic(P, V, 'paper', x0 + 0.14, x1 - 0.14, 8.44, B2 - 0.10, 0.02, 0.8, slot='view', at=(0.0, 0.60, 1.0, 0.76), emit=(0.66, 0.76, 0.82)[k])
            S.block(MARBLE, V, a, b, 1.06, 1.30, 0.0, 0.40, 0.04, 'x', 'x-x+z-')
            S.block(MARBLE, V, a, b, FLOOR_Y, FLOOR_Y + 0.34, 0.0, 0.40, 0.05, 'x', 'x-x+z-y-')
            w, y0, y1 = 0.80, FLOOR_Y + 0.34, 1.06                        # tiles like the shell of a tortoise
            for j in range(-1, 5):
                for i in range(-1, int((b - a) / w) + 2):
                    x, y = a + (i + 0.5 * (j % 2)) * w, y0 + 0.30 + j * w * 0.75 * 1.1547
                    q = [(x + w / 1.7320508 * math.sin(math.pi / 3 * k_), y + w / 1.7320508 * math.cos(math.pi / 3 * k_)) for k_ in range(6)]
                    q = [(min(max(u, a), b), min(max(v, y0), y1)) for u, v in q]
                    q = [p for k_, p in enumerate(q) if p != q[k_ - 1]]
                    if len(q) < 3 or max(p[0] for p in q) - min(p[0] for p in q) < 0.02 or max(p[1] for p in q) - min(p[1] for p in q) < 0.02:
                        continue
                    gold = (i + (j + (j % 2)) // 2 + j) % 3 == 0
                    P.poly(M('glaze', '#e0a42a' if gold else '#1f7a55', 0.20).stain(rnd.uniform(0.84, 1.06)), V, [(u, v, 0.28) for u, v in q], (0, 0, 1))

    # ---------------------------------------------------------------- the throne

    def rail(p, q, n, h=1.06, ends=(True, True)):
        """A railing in red lacquer and gold from p to q, `n` panels of it."""
        p, q = Vector(p), Vector(q)
        d = q - p
        yaw = math.atan2(-d.z, d.x)
        for i in range(n + 1):
            if (i == 0 and not ends[0]) or (i == n and not ends[1]):
                continue
            c = p.lerp(q, i / n)
            U = F.at(c.x, c.y, c.z, yaw=yaw)
            prism(P, REDL, U, [(0.10, -0.02), (0.10, h + 0.14), (0.075, h + 0.17)], 4)
            P.lathe(GOLD, U, [(0.10, 0), (0.07, 0.08), (0.125, 0.18), (0.09, 0.32), (0.0, 0.42)], 0, h + 0.15, 0, 6, hard=70)
        for i in range(n):
            a, b = p.lerp(q, i / n), p.lerp(q, (i + 1) / n)
            t = (b - a).normalized()
            a, b = a + t * 0.10, b - t * 0.10
            side_ = Vector((-d.z, 0, d.x)).normalized()

            L = (b - a).length
            cut = [(0.0, 0.10 / L), (0.10 / L, 1 - 0.10 / L), (1 - 0.10 / L, 1.0)]     # an end inside a post is dark: let it be a short one

            def strut(y0, y1, w, m):
                for u, v in cut:
                    c, e = a.lerp(b, u), a.lerp(b, v)
                    for o, nr in ((side_ * w, side_), (-side_ * w, -side_)):
                        P.poly(m, F, [c + o + Vector((0, y0, 0)), e + o + Vector((0, y0, 0)), e + o + Vector((0, y1, 0)), c + o + Vector((0, y1, 0))], tuple(nr))
                    P.poly(m, F, [c + side_ * w + Vector((0, y1, 0)), e + side_ * w + Vector((0, y1, 0)), e - side_ * w + Vector((0, y1, 0)), c - side_ * w + Vector((0, y1, 0))], (0, 1, 0))
            strut(h - 0.12, h, 0.065, LEAFY)
            strut(0.10, 0.20, 0.060, LEAFY)
            u0, v0, u1, v1 = at_('strip')
            for s in (1, -1):
                o = side_ * 0.03 * s
                for u, v in cut:
                    c, e = a.lerp(b, u) + o, a.lerp(b, v) + o
                    g, k = (u0 + (u1 - u0) * (u if s > 0 else 1 - u)), (u0 + (u1 - u0) * (v if s > 0 else 1 - v))
                    P.poly(M('art', '#ffffff', 0.45), F, [c + Vector((0, 0.205, 0)), e + Vector((0, 0.205, 0)), e + Vector((0, h - 0.125, 0)), c + Vector((0, h - 0.125, 0))], tuple(side_ * s), [(g, v0), (k, v0), (k, v1), (g, v1)])

    W, ZF, TOP = 8.3, -21.8, FLOOR_Y + 7 * 0.42

    def dais():
        """Seven steps in three flights, up to where the emperor sat."""
        S.quad(M('timber', '#6e2216', 0.42), flat(TOP), (-W, 21.7, 0), (W, 21.7, 0), (W, END, 0), (-W, END, 0), 'x', (0, 0, 1))
        S.run(DARKR, F, [(0.0, FLOOR_Y), (0.26, FLOOR_Y), (0.26, FLOOR_Y + 0.26), (0.20, FLOOR_Y + 0.34), (0.08, FLOOR_Y + 0.42), (0.08, FLOOR_Y + 0.66)], [(-W, -END), (-W, ZF), (W, ZF), (W, -END)])
        S.run(LEAFY, F, [(0.08, FLOOR_Y + 0.66), (0.20, FLOOR_Y + 0.74), (0.20, FLOOR_Y + 0.86), (0.02, FLOOR_Y + 0.98)], [(-W, -END), (-W, ZF), (W, ZF), (W, -END)])
        S.run(M('timber', '#7c2519', 0.5), F, [(0.02, FLOOR_Y + 0.98), (0.02, TOP - 0.62)], [(-W, -END), (-W, ZF), (W, ZF), (W, -END)])
        S.run(LEAFY, F, [(0.02, TOP - 0.62), (0.16, TOP - 0.50), (0.16, TOP - 0.40)], [(-W, -END), (-W, ZF), (W, ZF), (W, -END)])
        S.run(DARKR, F, [(0.16, TOP - 0.40), (0.26, TOP - 0.30), (0.26, TOP - 0.04), (0.22, TOP), (-0.02, TOP)], [(-W, -END), (-W, ZF), (W, ZF), (W, -END)])
        for s in (-1, 1):                                                 # panels round its waist
            V = F.at(s * (W + 0.03), 0, 0, yaw=s * math.pi / 2)
            for i in range(3):
                x = -s * (-28.0 + 2.45 * i)
                pic(S, V, 'strip', *sorted((x, x - s * 2.2)), FLOOR_Y + 1.02, TOP - 0.64, 0.0, 0.5, dens=1.3)
        for x0, x1, runner in ((-3.4, 3.4, 2.3), (4.7, 7.5, 0.95), (-7.5, -4.7, 0.95)):
            c = (x0 + x1) / 2
            for i in range(7):
                y1, z = FLOOR_Y + 0.42 * (i + 1), -18.9 - 0.4143 * i
                S.quad(M('timber', '#7c2519', 0.45), F, (x0, y1 - 0.42, z), (x1, y1 - 0.42, z), (x1, y1, z), (x0, y1, z), 'x', (0, 0, 1))
                if i < 6:
                    S.quad(M('timber', '#7c2519', 0.45), F, (x0, y1, z), (x1, y1, z), (x1, y1, z - 0.42), (x0, y1, z - 0.42), 'x', (0, 1, 0))
                P.block(LEAFY, F, x0, x1, y1 - 0.055, y1 + 0.012, z - 0.03, z + 0.05, 0.012, 'x', 'z-')
                b = runner
                v = (i + 0.5) / 7.2                                       # the runner: brocade, held by a gilt rod on each step
                k = 1.0 / (2 * b) * 0.42
                va = (i * 2 * k) % 1.0
                va = min(va, 1 - 2 * k)
                pic(S, F, 'brocade', c - b, c + b, y1 - 0.42, y1 - 0.055, z + 0.02, 0.9, at=(0, va, 1, va + k), dens=1.2)
                if i < 6:
                    pic(S, flat(y1 + 0.016), 'brocade', c - b, c + b, -z + 0.03, -z + 0.4143, 0.0, 0.9, at=(0, va + k, 1, va + 2 * k), dens=1.2)
        for x in (-7.62, -4.58, -3.52, 3.52, 4.58, 7.62):
            rail((x, FLOOR_Y + 0.06, -18.75), (x, TOP, -21.72), 2)
        for s in (-1, 1):
            rail((s * 8.2, TOP, -21.72), (s * 8.2, TOP, -28.4), 4)
            rail((s * 3.52, TOP, -21.72), (s * 4.58, TOP, -21.72), 1, ends=(False, False))
        # a carpet before the throne
        pic(S, flat(TOP + 0.02), 'roundel', -2.6, 2.6, 22.0, 24.6, 0.0, 0.95, at=(0, 0, 1, 1), dens=1.2) if False else None
        tiled(S, flat(TOP + 0.02), 'brocade', -3.1, 3.1, 21.95, 26.6, 0.0, 2, 1, 0.95, at=(0, 0, 1, 0.75), dens=1.0)
        S.frame(M('plain', '#1d4590', 0.9), flat(TOP + 0.024), -3.3, 3.3, 21.80, 26.8, [(0.0, 0.0), (0.24, 0.0)])

    def throne(T):
        """The Dragon Throne: a seat on a lotus base, and round it two dragons whose bodies are its arms."""
        P.block(REDL, T, -0.95, 0.95, 0.0, 0.36, 1.35, 2.10, 0.03, 'x', 'y-')                                  # a stool for his feet
        P.block(GOLD, T, -0.90, 0.90, 0.10, 0.26, 1.32, 2.13, 0.02, 'x', 'y-y+')
        pic(P, T.at(0, 0.365, 0, pitch=-math.pi / 2), 'tihong', -0.90, 0.90, -2.05, -1.40, 0.0, 0.5, at=(0, 0.3, 1, 0.7))
        for w, d, y0, y1, m in ((1.92, 1.12, 0.0, 0.16, LEAFY), (1.84, 1.05, 0.16, 0.30, REDL), (1.66, 0.90, 0.40, 0.78, REDL), (1.84, 1.05, 0.88, 1.0, REDL), (1.92, 1.12, 1.0, 1.14, LEAFY)):
            P.block(m, T, -w, w, y0, y1, -d, d, 0.025, 'x', 'y-' if y0 == 0 else '')
        for y0, y1, a, b in ((0.30, 0.40, 1.84, 1.66), (0.78, 0.88, 1.66, 1.84)):                               # rows of petals above and below its waist
            for i in range(11):
                x = -1.60 + 0.32 * i
                q = [(x - 0.15, y0, 0.90), (x + 0.15, y0, 0.90), (x + 0.12, y1, 1.02), (x - 0.12, y1, 1.02)] if a < b else [(x - 0.12, y0, 1.02), (x + 0.12, y0, 1.02), (x + 0.15, y1, 0.90), (x - 0.15, y1, 0.90)]
                P.poly(GILT.stain(1.12 if i % 2 else 0.92), T, q, (0, 0.2 if a > b else -0.2, 1))
        tiled(P, T, 'strip', -1.60, 1.60, 0.42, 0.76, 0.905, 3, 1, 0.45)
        # the seat: a cushion of yellow brocade
        u0, v0, u1, v1 = at_('roundel')
        w, d = 1.62, 0.86
        G = [[(w * (2 * i / 8 - 1) * (1 - 0.03 * (j in (0, 6))), 1.14 + 0.30 * (max(0.0, 1 - abs(2 * i / 8 - 1) ** 5) * max(0.0, 1 - abs(2 * j / 6 - 1) ** 5)) ** 0.42, 0.98 - (0.98 + d) * j / 6) for i in range(9)] for j in range(7)]
        skin(P, M('art', '#ffffff', 0.85), T, G, False, None, out=(0, 1, 0), uvs=lambda j, i: (u0 + (u1 - u0) * i / 8, v0 + (v1 - v0) * (0.18 + 0.64 * j / 6)))
        # its back, with the great dragon on it
        z = -0.78
        pic(S, T, 'throne', -1.42, 1.42, 1.46, 3.38, z + 0.06, 0.40, dens=2.6)
        for x0, x1, y0, y1 in ((-1.56, 1.56, 1.32, 1.47), (-1.56, 1.56, 3.36, 3.52)):
            P.block(LEAFY, T, x0, x1, y0, y1, z - 0.08, z + 0.14, 0.03, 'x')
        for s in (-1, 1):
            P.block(LEAFY, T, *sorted((s * 1.40, s * 1.58)), 1.14, 3.60, z - 0.08, z + 0.14, 0.03, 'y')
            P.lathe(GOLD, T, [(0.07, 0), (0.12, 0.06), (0.08, 0.14), (0.0, 0.30)], s * 1.49, 3.58, z + 0.03, 8, hard=60)
            # one dragon to each side: from the crest, down round the corner, and forward as the arm
            C = [(s * 0.28, 3.86, z), (s * 0.62, 4.02, z), (s * 1.02, 3.98, z), (s * 1.42, 3.78, z), (s * 1.74, 3.40, z + 0.02), (s * 1.90, 2.96, z + 0.10), (s * 1.94, 2.58, z + 0.34), (s * 1.92, 2.36, z + 0.68), (s * 1.88, 2.22, z + 1.02), (s * 1.84, 2.16, z + 1.34), (s * 1.80, 2.22, z + 1.58)]
            from lit_set import curve
            pts = curve([Vector(c) for c in C], 24)
            n = len(pts)
            outs = [Vector((s * 0.4, 1.0, 0.0)) if i < n * 0.35 else Vector((s * 1.0, 0.9, 0.0)) for i in range(n)]
            R_ = [0.06 + 0.115 * math.sin(math.pi * min(1.0, 0.12 + 1.02 * i / (n - 1)) ** 0.8) ** 0.7 for i in range(n)]
            serpent(P, T, pts, outs, R_, GILT, 7, 1.0, hide=at_('scales'))
            head(P, frame_at(T, pts[-1] + (pts[-1] - pts[-2]).normalized() * 0.14, (s * 0.10, 0.10, 1), (0, 1, 0), 0.46), GILT, False, hide=at_('scales'))
            for i, zz in enumerate((-0.30, 0.12, 0.54, 0.86)):               # what the arm stands on
                y = 2.32 - 0.05 * i
                P.lathe(GILT, T, [(0.055, 0), (0.075, 0.10), (0.045, 0.24), (0.07, 0.50), (0.06, y - 1.14)], s * 1.80, 1.14, zz, 6)
        head(P, frame_at(T, (0, 4.02, z + 0.34), (0, -0.16, 1), (0, 1, 0), 0.74), GILT, True, hide=at_('scales'))
        P.ball(M('plain', '#f6ead2', 0.12), T, 0, 4.86, z + 0.10, 0.17, 10, 7)                                   # the pearl it guards
        for i in range(7):
            a = -1.3 + 2.6 * i / 6
            flame(P, T, (0.15 * math.sin(a), 4.88 + 0.13 * math.cos(a), z + 0.06), (math.sin(a), math.cos(a), 0), (math.cos(a), -math.sin(a), 0), (0, 0, 1), 0.36 + 0.10 * (i % 2), 0.13, CORAL.stain(1.1) if i % 2 else GILT)

    def screen():
        """Seven leaves of carved and gilded wood, the middle one highest."""
        z = -27.75
        spec = [(0, 0.0, 2.75, 5.35, 'leaf0'), (1, 0.10, 2.05, 4.75, 'leaf1'), (2, 0.26, 1.90, 4.3, 'leaf1'), (3, 0.46, 1.75, 3.85, 'leaf1')]
        for s in (-1, 1):
            x, zz = s * 1.35, z
            for k, yaw, w, h, name in spec:
                if k == 0:
                    if s < 0:
                        continue
                    V = F.at(0, TOP, z)
                else:
                    a = yaw * -s
                    dx, dz = math.cos(a) * s * w / 2, -math.sin(a) * s * w / 2
                    V = F.at(x + dx, TOP, zz + dz, yaw=a)
                    x, zz = x + 2 * dx, zz + 2 * dz
                f = 0.13
                S.block(REDL, V, -w / 2 - 0.02, w / 2 + 0.02, 0.0, 0.18, -0.24, 0.30, 0.02, 'x', 'y-z-')
                S.block(LEAFY, V, -w / 2, w / 2, 0.18, 0.30, -0.16, 0.22, 0.03, 'x', 'z-')
                pic(S, V, 'strip', -w / 2 + 0.04, w / 2 - 0.04, 0.30, 0.66, 0.13, 0.5, dens=1.5)
                S.block(LEAFY, V, -w / 2, w / 2, 0.66, 0.80, -0.16, 0.20, 0.03, 'x', 'z-')
                S.frame(LEAFY, V, -w / 2, w / 2, 0.80, 0.80 + h, [(0.0, -0.05), (0.0, 0.12), (0.03, 0.15), (f - 0.04, 0.15), (f, 0.08), (f, 0.05)])
                pic(S, V, name, -w / 2 + f, w / 2 - f, 0.80 + f, 0.80 + h - f, 0.05, 0.42, at=(0, 0, 1, 1) if s > 0 else (1, 0, 0, 1), dens=1.7)
                c = w * 0.5 * (1.10 if k == 0 else 1.02)
                tiled(P, V, 'crest', -c, c, 0.812 + h, 0.79 + h + c * 2 / 3.2, 0.07, 3, 2, 0.45, slot='paint')
                if k:                                                    # a gilt knob on each post
                    P.lathe(GOLD, V, [(0.05, 0), (0.09, 0.05), (0.06, 0.12), (0.0, 0.24)], s * w / 2, 0.80 + h, 0.05, 7, hard=60)

    def cabinet(V, w=5.2, h=6.4):
        """A pair of tall cabinets in carved red lacquer, and the chests for hats on top."""
        d = 1.5
        S.block(M('plain', '#7a1810', 0.30), V, -w / 2, w / 2, 0.22, h, -d, 0, 0.03, 'y', 'z-y-')
        for i in range(2):
            x0, x1 = -w / 2 + 0.10 + (w - 0.2) * i / 2, -w / 2 + 0.10 + (w - 0.2) * (i + 1) / 2
            y1 = 0.34 + (x1 - x0) * 420 / 290
            pic(S, V, 'cabinet', x0 + 0.05, x1 - 0.05, 0.34, y1, 0.012, 0.34, at=(0, 0, 1, 1) if i == 0 else (1, 0, 0, 1), dens=1.5)
            pic(S, V, 'cabinet', x0 + 0.05, x1 - 0.05, y1 + 0.22, h - 0.12, 0.012, 0.34, at=(0, 0.52, 1, 0.97) if i == 0 else (1, 0.52, 0, 0.97), dens=1.5)
        y = 0.34 + (w - 0.2) / 2 * 420 / 290
        P.block(GOLD, V, -w / 2 - 0.01, w / 2 + 0.01, y + 0.04, y + 0.18, -0.02, 0.05, 0.015, 'x', 'z-')
        for yy, r in ((2.3, 0.30), (y + 1.1, 0.20)):                          # round lock plates of gilt bronze
            U = V.at(0, yy, 0.02, pitch=math.pi / 2)
            P.lathe(GOLD, U, [(r, 0), (r * 0.94, 0.05), (r * 0.60, 0.055), (r * 0.52, 0.10), (0.0, 0.11)], seg=16, hard=40)
        for s in (-1, 1):
            for q in (0.7, 2.9, y + 0.6):
                P.block(GOLD, V, *sorted((s * (w / 2 - 0.02), s * (w / 2 - 0.30))), q, q + 0.42, 0.0, 0.05, 0.012, 'y', 'z-')
            P.block(GOLD, V, *sorted((s * (w / 2 + 0.01), s * (w / 2 - 0.42))), 0.0, 0.30, -0.42, 0.03, 0.02, 'y', 'y-z-')
        return h

    # ---------------------------------------------------------------- the treasures

    def slim(name, n=8):
        """The outline of a vase in fewer rings."""
        q = VASES[name]
        L = [0.0]
        for a, b in zip(q, q[1:]):
            L.append(L[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))
        keep = sorted({0, len(q) - 2} | {min(range(len(q) - 1), key=lambda i: abs(L[i] - L[-1] * k / n)) for k in range(1, n)})
        return [q[i] for i in keep]

    def pot(T, kind, h, m=None, region=None, seg=12, stand=True):
        """A vase for the cabinet, on its little stand of carved wood."""
        if stand:
            r = VASES[kind][0][0] * h / max(p[1] for p in VASES[kind]) * 1.25
            prism(P, ZITAN, T, [(r, 0.0), (r * 0.9, 0.05), (r * 1.08, 0.12), (0.0, 0.125)], 6)
            T = T.at(0, 0.12, 0)
        q = slim(kind)
        k = h / max(p[1] for p in VASES[kind])
        if region:
            u0, v0, u1, v1 = at_(region)
            P.lathe(M('art', '#ffffff', 0.12), T, q, seg=seg, k=k, hard=60, region=(u1, v0, u0, v1))
        else:
            P.lathe(m, T, q, seg=seg, k=k, hard=60)

    def boulder(T, k, m, seed_=0):
        """A mountain carved out of one piece of jade: ridges, pines, a path nobody can follow from here."""
        G = []
        for i in range(8):
            t = i / 7
            G.append([(k * (1.0 - t ** 1.6 * 0.92) * (0.86 + 0.16 * math.sin(j * 2.1 + i * 1.3 + seed_)) * math.cos(math.tau * j / 14) + 0.10 * k * math.sin(i * 1.1 + seed_), k * 1.25 * t + 0.05 * k * math.sin(j * 1.7 + seed_) * (i > 0),
                       0.42 * k * (1.0 - t ** 2 * 0.8) * (0.86 + 0.16 * math.sin(j * 2.1 + i * 1.3 + seed_)) * math.sin(math.tau * j / 14)) for j in range(14)])
        skin(P, m, T.at(0, 0.12, 0), G, True, lambda i, j: 1.12 if (i + j) % 2 else 0.80)
        P.block(ZITAN, T, -k * 1.0, k * 1.0, 0.0, 0.14, -0.42 * k, 0.42 * k, 0.03, 'x', 'y-')

    def coral(T, h):
        """A tree of red coral in a dish of gilt bronze."""
        P.lathe(GOLD, T, [(0.20, 0), (0.24, 0.06), (0.42, 0.20), (0.46, 0.26), (0.0, 0.24)], seg=10, hard=60)
        def arm(p, d, L, r, n):
            q = p + d * L
            horn(P, CORAL.stain(1.1), T, [p, (p + q) / 2 + Vector((rnd.uniform(-.05, .05), 0, 0)), q], [r, r * 0.8, r * 0.62], 5, 2)
            if n:
                for s in (-1, 1) if n > 1 else (rnd.choice((-1, 1)),):
                    a = s * rnd.uniform(0.35, 0.75)
                    arm(q, Vector((d.x * math.cos(a) - d.y * math.sin(a), d.x * math.sin(a) + d.y * math.cos(a), rnd.uniform(-.3, .3))).normalized(), L * 0.72, r * 0.66, n - 1)
            else:
                P.ball(CORAL.stain(1.2), T, *q, r * 0.9, 5, 3)
        arm(Vector((0, 0.22, 0)), Vector((0.05, 1, 0)), h * 0.30, h * 0.050, 3)

    def ring(T, r, m):
        """A disc of old jade with a round hole, standing in a fork of dark wood."""
        U = T.at(0, r + 0.22, 0, pitch=math.pi / 2)
        P.lathe(m, U, [(r, -0.05), (r, 0.05), (r * 0.94, 0.07), (r * 0.36, 0.07), (r * 0.32, 0.05), (r * 0.32, -0.05)], seg=20, hard=40)
        P.block(ZITAN, T, -r * 0.7, r * 0.7, 0, 0.12, -0.20, 0.20, 0.02, 'x', 'y-')
        for s in (-1, 1):
            horn(P, ZITAN, T, [(s * r * 0.5, 0.10, 0), (s * r * 0.98, 0.42, 0), (s * r * 1.12, r * 0.9 + 0.2, 0)], [0.06, 0.05, 0.03], 5, 4)

    def small_clock(T, k=1.0):
        """A clock like a little gilt pagoda, as the envoys brought them."""
        U = T.at(0, 0, 0, scale=k)
        prism(P, GILT, U, [(0.62, 0), (0.62, 0.10), (0.52, 0.16), (0.52, 0.86), (0.60, 0.94), (0.60, 1.0)], 4)
        pic(P, U, 'dial', -0.40, 0.40, 0.14, 0.86, 0.535, 0.3)
        prism(P, LAPIS, U, [(0.66, 1.0), (0.34, 1.22), (0.32, 1.24)], 4)
        prism(P, GILT.stain(1.1), U, [(0.30, 1.22), (0.30, 1.56), (0.40, 1.58)], 4)
        prism(P, LAPIS, U, [(0.42, 1.58), (0.14, 1.80)], 4)
        P.lathe(GOLD, U, [(0.12, 1.78), (0.15, 1.86), (0.07, 1.94), (0.05, 2.10), (0.0, 2.24)], seg=7, hard=60)

    def treasures():
        """Shelves of every height for the things the emperor liked best."""
        V = left.at(12.25, FLOOR_Y, A - WALL)
        w, h, d = 9.6, 8.3, 1.35
        V = V.at(-w / 2, 0, 0)
        S.quad(M('plain', '#b9904a', 0.7), V, (0, 1.5, 0.05), (w, 1.5, 0.05), (w, h, 0.05), (0, h, 0.05), 'x', (0, 0, 1))
        cells = [(0, 2.5, 1.55, 3.65), (0, 1.3, 3.65, 5.45), (1.3, 2.5, 3.65, 5.45), (0, 2.5, 5.45, 8.2), (2.5, 4.3, 1.55, 2.95), (2.5, 4.3, 2.95, 5.35), (2.5, 4.3, 5.35, 6.75), (2.5, 4.3, 6.75, 8.2),
                 (4.3, 7.1, 1.55, 4.55), (4.3, 5.7, 4.55, 6.15), (5.7, 7.1, 4.55, 6.15), (4.3, 7.1, 6.15, 8.2), (7.1, 8.35, 1.55, 3.2), (8.35, 9.6, 1.55, 3.2), (7.1, 9.6, 3.2, 5.85), (7.1, 9.6, 5.85, 7.05), (7.1, 9.6, 7.05, 8.2)]
        for x0, x1, y0, y1 in cells:
            S.frame(ZITAN, V, x0, x1, y0, y1, [(0.0, d), (0.065, d), (0.065, 0.05)])
        S.block(ZITAN, V, -0.10, w + 0.10, 0.0, 1.55, 0.0, d + 0.05, 0.03, 'x', 'z-y-')
        for i in range(4):                                                # cupboards below, a dragon on each door
            x0, x1 = 0.12 + 2.34 * i, 0.12 + 2.34 * (i + 1) - 0.06
            S.frame(ZITAN, V, x0, x1, 0.18, 1.42, [(0.0, d + 0.052), (0.0, d + 0.09), (0.09, d + 0.09), (0.12, d + 0.055)])
            pic(S, V, 'strip', x0 + 0.12, x1 - 0.12, 0.42, 1.18, d + 0.056, 0.5, dens=1.3, tint='#c89a7a')
            P.lathe(GOLD, V.at(x0 + 1.14, 0.80, d + 0.06, pitch=math.pi / 2), [(0.17, 0), (0.15, 0.04), (0.07, 0.05), (0.0, 0.09)], seg=10, hard=50)
        for s in (0, 1):                                                  # its sides, and the crown with gilt cresting
            S.quad(ZITAN, V, (w * s + (0.1 if s else -0.1), 0, 0), (w * s + (0.1 if s else -0.1), 0, d + 0.05), (w * s + (0.1 if s else -0.1), h, d + 0.05), (w * s + (0.1 if s else -0.1), h, 0), 'y', (1 if s else -1, 0, 0))
        S.block(ZITAN, V, -0.16, w + 0.16, h - 0.10, h + 0.16, 0.0, d + 0.14, 0.04, 'x', 'z-y+')
        for i in range(3):
            tiled(P, V, 'crest', w * i / 3, w * (i + 1) / 3, h + 0.17, h + 0.14 + 0.98, d, 2, 2, 0.5, slot='paint')
        T = lambda i, dx=0.0: V.at((cells[i][0] + cells[i][1]) / 2 + dx, cells[i][2] + 0.065, d * 0.52)
        boulder(T(0), 0.92, JADE)
        pot(T(1), 'bottle', 1.38, region='blue')
        pot(T(2), 'jar', 1.20, OXBLOOD)
        pot(T(3), 'meiping', 2.25, region='peach', seg=14)
        tiled(P, V.at(0, 0, d * 0.62), 'cases', 2.66, 4.14, 1.62, 2.72, 0.0, 1, 1, 0.8)
        pot(T(5), 'gu', 1.95, region='mille')
        ring(T(6), 0.46, WHITEJ)
        pot(T(7), 'jar', 1.05, region='jade')
        small_clock(T(8), 1.18)
        pot(T(9), 'moon', 1.24, CELADON)
        coral(T(10), 1.45)
        pot(T(11), 'bowl', 0.98, region='cloi', seg=16)
        pot(T(12), 'gu', 1.25, BRONZE, stand=False)
        P.block(M('art', '#ffffff', 0.4), T(13), -0.42, 0.42, 0.0, 0.52, -0.36, 0.36, 0.03, 'x', 'y-') if False else pot(T(13), 'jar', 1.12, LAPIS)
        pot(T(14), 'moon', 2.2, region='blue', seg=16)
        tiled(P, V.at(0, 0, d * 0.62), 'cases', 7.24, 9.46, 5.92, 6.88, 0.0, 1, 1, 0.8)
        boulder(T(16), 0.62, M('plain', '#cbb58a', 0.2), 2)

    def chamber():
        """The warm chamber: a carved screen with a moon gate, a heated bed under the window, a plum tree outside it."""
        V = left.at(0, 0, -1.25)
        w, y1, r, cy = 11.5 / 2 - RC * 0.80, B0, 4.12, 2.48
        for s in (-1, 1):
            S.block(ZITAN, V, *sorted((s * w, s * (w - 0.26))), FLOOR_Y, y1, -0.15, 0.17, 0.03, 'y', 'y-y+z-')
        S.block(ZITAN, V, -w, w, y1 - 0.34, y1, -0.15, 0.17, 0.03, 'x', 'x-x+y+z-')
        u0, v0, u1, v1 = at_('carve')
        tw, th_ = 4.0, 4.0 / 3
        x0, y0 = -w + 0.26, FLOOR_Y
        X1, Y1 = w - 0.26, y1 - 0.34
        nx, ny = 5, 2
        for a in range(math.ceil((X1 - x0) / tw)):                          # the carving, cut round the gate
            for b in range(math.ceil((Y1 - y0) / th_)):
                for i in range(nx):
                    for j in range(ny):
                        qx, qy = x0 + a * tw + tw * i / nx, y0 + b * th_ + th_ * j / ny
                        cell = [(qx, qy), (qx + tw / nx, qy), (qx + tw / nx, qy + th_ / ny), (qx, qy + th_ / ny)]
                        cell = [(min(p[0], X1), min(p[1], Y1)) for p in cell]
                        c = (sum(p[0] for p in cell) / 4, sum(p[1] for p in cell) / 4)
                        dx, dy = c[0], c[1] - cy
                        L = math.hypot(dx, dy) or 1
                        nX, nY = dx / L, dy / L
                        f = lambda p: p[0] * nX + (p[1] - cy) * nY - (r + 0.10)
                        out = []
                        for k in range(4):
                            p, q = cell[k], cell[(k + 1) % 4]
                            if f(p) >= 0:
                                out.append(p)
                            if (f(p) >= 0) != (f(q) >= 0):
                                t = f(p) / (f(p) - f(q))
                                out.append((p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t))
                        out = [p for k, p in enumerate(out) if math.dist(p, out[k - 1]) > 1e-4]
                        if len(out) < 3:
                            continue
                        P.poly(M('paint', '#e8c0a4', 0.55), V, [(p[0], p[1], 0.05) for p in out], (0, 0, 1),
                               [(u0 + (u1 - u0) * min(1, max(0, (p[0] - x0 - a * tw) / tw)), v0 + (v1 - v0) * min(1, max(0, (p[1] - y0 - b * th_) / th_))) for p in out])
        P.lathe(ZITAN.stain(1.15), V.at(0, cy, 0, pitch=math.pi / 2), [(r + 0.34, 0.02), (r + 0.34, 0.16), (r + 0.26, 0.22), (r + 0.06, 0.22), (r, 0.16), (r, -0.16)], seg=44, hard=40)
        P.lathe(GOLD, V.at(0, cy, 0, pitch=math.pi / 2), [(r + 0.20, 0.222), (r + 0.17, 0.245), (r + 0.14, 0.222)], seg=44)
        # the bed
        V = left.at(0, 0, A - WALL)
        y = -0.52
        S.block(DARKR, V, -5.6, 5.6, FLOOR_Y, y, 0.02, 3.5, 0.03, 'x', 'z-y-x-x+')
        for i in range(4):
            x = -5.5 + 2.75 * i
            pic(S, V, 'strip', x + 0.12, x + 2.63, FLOOR_Y + 0.16, y - 0.12, 3.512, 0.5, dens=1.3)
        S.block(LEAFY, V, -5.62, 5.62, y, y + 0.05, 0.02, 3.56, 0.015, 'x', 'z-y-x-x+')
        for i in range(3):
            pic(S, flat(y + 0.058, V), 'brocade', -5.5 + 3.667 * i, -5.5 + 3.667 * (i + 1), -3.42, -0.1, 0.0, 0.95, at=(0, 0, 1, 0.9), dens=1.0)
        u0, v0, u1, v1 = at_('roundel')
        for x, yaw, tilt in ((-3.6, 0.0, 1.25), (3.6, 0.0, 1.25), (-1.95, 0.12, 1.22)):          # cushions with the coiled dragon
            T = V.at(x, y + 0.92, 0.62, yaw=yaw, pitch=0.16)
            G = [[((2 * i / 6 - 1) * 0.86 * (1 - 0.05 * (j in (0, 6))), (2 * j / 6 - 1) * 0.84 * (1 - 0.05 * (i in (0, 6))), 0.26 * (max(0, 1 - abs(2 * i / 6 - 1) ** 4) * max(0, 1 - abs(2 * j / 6 - 1) ** 4)) ** 0.5) for i in range(7)] for j in range(7)]
            skin(P, M('art', '#ffffff', 0.9), T, G, False, None, out=(0, 0, 1), uvs=lambda j, i: (u0 + (u1 - u0) * i / 6, v0 + (v1 - v0) * j / 6))
        T = V.at(0.35, y + 0.06, 1.75)                                       # a low table, tea on it
        P.block(ZITAN, T, -0.95, 0.95, 0.54, 0.64, -0.62, 0.62, 0.02, 'x')
        for a in (-1, 1):
            for b in (-1, 1):
                prism(P, ZITAN, T.at(a * 0.84, 0, b * 0.50), [(0.06, 0), (0.06, 0.54)], 4)
        U = T.at(-0.30, 0.64, 0.05)
        P.lathe(M('art', '#ffffff', 0.12), U, [(0.13, 0), (0.22, 0.08), (0.24, 0.18), (0.16, 0.30), (0.09, 0.33)], seg=12, hard=60, region=(at_('bowl')[2], at_('bowl')[1], at_('bowl')[0], at_('bowl')[3]))
        P.lathe(GOLD, U, [(0.10, 0.32), (0.04, 0.38), (0.05, 0.42), (0.0, 0.45)], seg=8, hard=60)
        horn(P, CHINA, U, [(0.20, 0.12, 0), (0.32, 0.18, 0), (0.36, 0.30, 0)], [0.045, 0.035, 0.025], 6, 4)
        P.tube(GOLD, U, [(-0.20, 0.10, 0), (-0.34, 0.14, 0), (-0.34, 0.26, 0), (-0.20, 0.28, 0)], 0.018, 4)
        for x, z in ((0.28, 0.22), (0.50, -0.12)):
            P.lathe(M('art', '#ffffff', 0.12), T.at(x, 0.64, z), [(0.045, 0), (0.09, 0.06), (0.105, 0.13), (0.09, 0.12), (0.0, 0.03)], seg=10, hard=60, region=(at_('bowl')[2], at_('bowl')[1], at_('bowl')[0], at_('bowl')[3]))
        R.steam(U, (0.36, 0.36, 0), 0.9, 0.26, 0.5, '#d8d6d0')
        th.cat(R, V.at(2.55, y + 0.08, 1.9, yaw=0.5), 1.25)
        # the window
        hx0, hx1, hy0, hy1 = -4.5, 4.5, 0.30, 6.70
        S.frame(REDW, V, hx0 - 0.26, hx1 + 0.26, hy0 - 0.26, hy1 + 0.26, [(0.0, 0.0), (0.0, 0.16), (0.05, 0.20), (0.22, 0.20), (0.27, 0.12), (0.27, -0.22)])
        ix, iy0, iy1 = 3.42, 0.62, 5.62
        S.frame(REDW, V, -ix - 0.10, ix + 0.10, iy0 - 0.10, iy1 + 0.10, [(0.0, -0.20), (0.0, -0.06), (0.03, -0.03), (0.12, -0.03), (0.15, -0.09), (0.15, -0.20)])
        for a, b, c, d, at in ((hx0, -ix - 0.08, hy0, hy1, (0, 0, 0.42, 1)), (ix + 0.08, hx1, hy0, hy1, (0.58, 0, 1, 1)), (-ix - 0.08, 0.0, iy1 + 0.08, hy1, (0, 0.0, 1.0, 0.13)), (0.0, ix + 0.08, iy1 + 0.08, hy1, (1.0, 0.0, 0.0, 0.13))):
            pic(P, V, 'paper', a, b, c, d, -0.15, 0.8, slot='view', at=at, emit=0.70, tint='#eef2fb')
        pic(P, V, 'paper', -ix - 0.08, ix + 0.08, hy0, iy0 - 0.06, -0.15, 0.8, slot='view', at=(0, 0.02, 1, 0.045), emit=0.6)
        for x in (0.0,):
            S.block(REDW, V, x - 0.05, x + 0.05, iy0, iy1, -0.18, -0.06, 0.01, 'y', 'y-y+z-')
        P.quad(M('glass', '#ffffff', 0.04, emit=0.02), V, (-ix, iy0, -0.14), (ix, iy0, -0.14), (ix, iy1, -0.14), (-ix, iy1, -0.14), 'x', (0, 0, 1))
        k = 0.86
        tiled(P, F.at(-32.0, 0, 0, yaw=math.pi / 2), 'garden', -9.0 * k, 9.0 * k, -1.7, -1.7 + 12.5 * k, 0.0, 3, 2, 0.9, slot='view', emit=1.0)
        tiled(P, F.at(-28.0, 0, 0.6, yaw=math.pi / 2), 'plum', -6.0 * k, 6.0 * k, -1.5, -1.5 + 10.6 * k, 0.0, 3, 3, 0.9, slot='cut', emit=1.0)

    def study():
        """Where he read and answered letters: mountains in blue and green on the wall, brushes, ink, his seal in white jade."""
        V = left.at(-12.25, 0, A - WALL)
        pic(S, V, 'land', -4.0, 4.0, 4.05, 6.22, 0.07, 0.8, dens=2.0)
        S.frame(M('plain', '#2c3f66', 0.9), V, -4.34, 4.34, 3.71, 6.56, [(0.0, 0.0), (0.0, 0.06), (0.34, 0.06)])
        S.frame(ZITAN, V, -4.50, 4.50, 3.55, 6.72, [(0.0, 0.0), (0.0, 0.14), (0.13, 0.14), (0.17, 0.05)])
        pic(S, V, 'fu', -0.72, 0.72, 7.0, 8.44, 0.05, 0.8, dens=2.0)
        T = V.at(0, FLOOR_Y, 0.95)                                           # the long table by the wall
        S.block(ZITAN, T, -4.2, 4.2, 2.36, 2.54, -0.62, 0.62, 0.03, 'x', 'z-')
        for s in (-1, 1):
            horn(P, ZITAN, T, [(s * 4.12, 2.52, 0.3), (s * 4.34, 2.66, 0.3), (s * 4.36, 2.86, 0.3)], [0.10, 0.09, 0.05], 5, 3)
            S.block(ZITAN, T, *sorted((s * 3.3, s * 3.55)), 0, 2.36, -0.55, 0.55, 0.03, 'y', 'y-y+')
        S.block(ZITAN, T, -3.3, 3.3, 2.06, 2.36, -0.40, 0.50, 0.02, 'x', 'x-x+y+z-')
        pot(T.at(-3.1, 2.54, 0), 'meiping', 1.9, region='blue', seg=14)
        pot(T.at(3.1, 2.54, 0), 'bottle', 2.0, region='peach', seg=14)
        boulder(T.at(-1.35, 2.54, 0), 0.74, WHITEJ, 1)
        tiled(P, T.at(0, 0, 0.30), 'cases', 0.0, 1.95, 2.54, 3.38, 0.0, 1, 1, 0.8)
        # the writing table
        T = V.at(0.2, FLOOR_Y, 3.65, yaw=0.0)
        P.block(ZITAN, T, -2.5, 2.5, 1.62, 1.78, -0.95, 0.95, 0.03, 'x')
        P.block(ZITAN, T, -2.34, 2.34, 1.34, 1.62, -0.80, 0.80, 0.02, 'x', 'y+')
        for i in range(3):
            pic(P, T, 'strip', -2.26 + 1.52 * i, -2.26 + 1.52 * i + 1.46, 1.38, 1.60, 0.812, 0.5, tint='#c89a7a')
        for a in (-1, 1):
            for b in (-1, 1):
                horn(P, ZITAN, T, [(a * 2.30, 1.40, b * 0.78), (a * 2.34, 0.7, b * 0.82), (a * 2.28, 0.12, b * 0.76), (a * 2.42, 0.0, b * 0.90)], [0.13, 0.09, 0.08, 0.09], 6, 5)
        Y = 1.78
        pic(P, flat(Y + 0.008, T), 'fu', -0.55, 0.45, -0.72, 0.28, 0.0, 0.9)     # today's word, the ink still wet
        P.block(M('plain', '#1f2a30', 0.4), T, 0.72, 1.12, Y, Y + 0.10, 0.10, 0.66, 0.02, 'z', 'y-')
        P.lathe(M('plain', '#0c0c0e', 0.1), T.at(0.92, Y + 0.102, 0.40), [(0.0, 0.0), (0.13, 0.0)][::-1], seg=9)
        U = T.at(1.75, Y, -0.20)                                            # brushes hung on their stand
        P.block(ZITAN, U, -0.42, 0.42, 0, 0.08, -0.16, 0.16, 0.02, 'x', 'y-')
        for s in (-1, 1):
            P.lathe(ZITAN, U, [(0.03, 0.08), (0.025, 1.14)], s * 0.34, 0, 0, 5)
        horn(P, GOLD, U, [(-0.50, 1.18, 0), (-0.30, 1.12, 0), (0.30, 1.12, 0), (0.50, 1.18, 0)], [0.012, 0.03, 0.03, 0.012], 5, 6)
        for i in range(5):
            x = -0.24 + 0.12 * i
            P.lathe(M('plain', ('#c9a56a', '#5a2418', '#d8c49a', '#2c5a4a', '#8a5a30')[i], 0.3), U, [(0.018, 0.42 + 0.04 * (i % 2)), (0.016, 1.08)], x, 0, 0, 5)
            P.lathe(M('plain', '#efe6d2', 0.9), U, [(0.0, 0.20 + 0.04 * (i % 2)), (0.034, 0.32 + 0.04 * (i % 2)), (0.022, 0.43 + 0.04 * (i % 2))], x, 0, 0, 5)
        U = T.at(-1.72, Y, 0.10)                                            # the seal, a dragon on it, on yellow silk
        P.block(M('plain', '#d9a62c', 0.8), U, -0.42, 0.42, 0, 0.07, -0.42, 0.42, 0.03, 'x', 'y-')
        P.block(WHITEJ, U, -0.24, 0.24, 0.07, 0.38, -0.24, 0.24, 0.03, 'x', 'y-')
        head(P, U.at(0, 0.52, -0.02, scale=0.42), WHITEJ, False)
        # his chair, between the two tables
        T = V.at(0.2, FLOOR_Y, 2.05)
        P.block(ZITAN, T, -0.85, 0.85, 0.92, 1.08, -0.55, 0.58, 0.03, 'x')
        P.block(M('plain', '#d9a62c', 0.85), T, -0.76, 0.76, 1.08, 1.20, -0.46, 0.50, 0.05, 'x', 'y-')
        pic(P, T, 'tihong', -0.70, 0.70, 1.30, 2.50, -0.44, 0.5)
        P.frame(ZITAN, T, -0.88, 0.88, 1.12, 2.68, [(0.0, -0.56), (0.0, -0.38), (0.16, -0.38), (0.20, -0.44)])

    # ---------------------------------------------------------------- music, and the hours

    def bells():
        """Sixteen bells of gold in two rows, hung in a frame with dragons' heads at its ends."""
        V = right.at(0, FLOOR_Y, -3.35)
        w = 4.75
        for s in (-1, 1):
            prism(P, REDL, V.at(s * w, 0, 0), [(0.62, 0), (0.62, 0.16), (0.50, 0.22), (0.50, 0.40), (0.0, 0.41)], 4)
            P.lathe(GILT, V, [(0.44, 0.40), (0.50, 0.52), (0.40, 0.70), (0.26, 0.86), (0.30, 1.0), (0.20, 1.10), (0.15, 1.16)], s * w, 0, 0, 10, hard=60)
            for i in range(8):
                a = math.tau * i / 8
                flame(P, V, (s * w + 0.36 * math.sin(a), 0.62, 0.36 * math.cos(a)), (0.5 * math.sin(a), 0.6, 0.5 * math.cos(a)), (math.cos(a), 0, -math.sin(a)), (math.sin(a), 0.2, math.cos(a)), 0.42, 0.26, GILT)
            P.lathe(REDL, V, [(0.15, 1.1), (0.15, 3.6), (0.15, 6.55)], s * w, 0, 0, 8)
            P.lathe(GOLD, V, [(0.15, 0), (0.24, 0.10), (0.15, 0.20)], s * w, 3.72, 0, 8, hard=70)
        for y0, y1 in ((3.92, 4.30), (6.45, 6.95)):
            P.block(REDL, V, -w - 0.4 * (y0 > 5), w + 0.4 * (y0 > 5), y0, y1, -0.17, 0.17, 0.03, 'x', 'z-')
            for i in range(2):
                pic(P, V, 'band', -w + 0.16 + (w - 0.16) * i, -w + 0.16 + (w - 0.16) * (i + 1), y0 + 0.05, y1 - 0.05, 0.176, 0.5)
        for s in (-1, 1):
            head(P, frame_at(V, (s * (w + 0.62), 6.74, 0), (s, 0.10, 0.45), (0, 1, 0), 0.72), GILT, False)
            th.tassel6(P, V, s * (w + 0.88), 6.46, 0.22, 3.2)
        for i in range(3):
            tiled(P, V, 'crest', -w + 2 * w * i / 3, -w + 2 * w * (i + 1) / 3, 6.95, 6.92 + 0.99, 0.0, 2, 2, 0.5, slot='paint')
        for j, y in enumerate((3.92, 6.45)):
            for i in range(8):
                th.bell(P, V.at(-w + 0.76 + 1.142 * i, y, 0), 1.10 - 0.012 * i + 0.10 * j)
        # the drummer's stool, two mallets on it
        T = V.at(1.6, 0, 1.55)
        prism(P, REDL, T, [(0.40, 0), (0.36, 0.10), (0.36, 0.86), (0.44, 0.94), (0.44, 1.02), (0.0, 1.03)], 6)
        for s in (-1, 1):
            horn(P, REDL.stain(1.2), T, [(-0.34, 1.06, s * 0.10), (0.36, 1.06, s * 0.16)], [0.018, 0.018], 5, 1)
            P.ball(GOLD, T, 0.38, 1.07, s * 0.16, 0.06, 6, 4)

    def drum():
        """The great drum on its post under a canopy of yellow silk."""
        V = right.at(-12.3, FLOOR_Y, -3.5)
        prism(P, REDL, V, [(1.25, 0), (1.25, 0.18), (1.10, 0.26), (1.10, 0.42), (0.0, 0.43)], 4)
        prism(P, GOLD, V, [(1.105, 0.27), (1.125, 0.34), (1.105, 0.41)], 4)
        for x, z, a in corners(4, 0, 0.78):                                # four golden beasts hold the post
            U = V.at(x, 0.43, z, yaw=a)
            P.ball(GILT, U, 0, 0.26, 0.0, 0.26, 7, 5, 1.0)
            P.ball(GILT.stain(1.1), U, 0, 0.50, 0.16, 0.18, 7, 5)
            for s in (-1, 1):
                horn(P, GILT, U, [(s * 0.14, 0.30, 0.10), (s * 0.16, 0.05, 0.26)], [0.09, 0.07], 5, 2)
        P.lathe(REDL, V, [(0.13, 0.43), (0.13, 2.3)], seg=8)
        P.lathe(REDL, V, [(0.12, 5.4), (0.12, 6.7)], seg=8)
        r, y = 1.42, 3.85
        U = V.at(0, y, 0, yaw=-0.30, pitch=math.pi / 2)
        P.lathe(M('plain', '#a02318', 0.20), U, [(r * 0.98, -1.05), (r * 1.10, -0.62), (r * 1.15, 0.0), (r * 1.10, 0.62), (r * 0.98, 1.05)], seg=22)
        for h in (-0.98, 0.98):
            P.lathe(GOLD, U, [(r * 1.00, h - 0.07), (r * 1.035, h), (r * 0.985, h + 0.07)], seg=22, hard=60)
        u0, v0, u1, v1 = at_('skin')
        ring_ = [(r * 0.98 * math.sin(math.tau * i / 22), 1.05, r * 0.98 * math.cos(math.tau * i / 22)) for i in range(22)]
        P.poly(M('art', '#ffffff', 0.6), U, ring_, (0, 1, 0), [(u0 + (u1 - u0) * (0.5 + p[0] / (2.02 * r)), v0 + (v1 - v0) * (0.5 - p[2] / (2.02 * r))) for p in ring_])
        for i in range(22):
            a = math.tau * (i + 0.5) / 22
            P.lathe(GOLD, U.at(r * 1.02 * math.sin(a), 0.84, r * 1.02 * math.cos(a), yaw=a, pitch=math.pi / 2), [(0.045, 0), (0.0, 0.035)], seg=5)
        W_ = V.at(0, 0, 0, yaw=-0.30)
        silk = M('plain', '#d9a22a', 0.75)
        for y0, a, b in ((6.45, 1.55, 1.30), (7.35, 1.05, 0.85)):
            prism(P, silk, W_, [(a, y0), (a, y0 + 0.42)], 4)
            prism(P, M('plain', '#1d4590', 0.7), W_, [(a + 0.012, y0 + 0.28), (a + 0.012, y0 + 0.36)], 4)
            prism(P, silk.stain(1.06), W_, [(a + 0.03, y0 + 0.42), (b * 0.6, y0 + 0.86), (0.1, y0 + 0.95)], 4)
            for i in range(4):                                             # a scalloped edge, a tassel at each corner
                T = W_.at(0, y0, 0, yaw=math.pi / 2 * i)
                n = 6
                for q in range(n):
                    x0, x1 = -a + 2 * a * q / n, -a + 2 * a * (q + 1) / n
                    P.poly(CORAL.stain(0.8) if q % 2 else silk, T, [(x0, 0.0, a), ((x0 + x1) / 2, -0.24, a + 0.01), (x1, 0.0, a)], (0, 0, 1))
                th.tassel6(P, T, a, 0.04, a, 1.5)
        P.lathe(GOLD, V, [(0.10, 8.24), (0.20, 8.32), (0.10, 8.42), (0.14, 8.56), (0.0, 8.82)], seg=8, hard=60)

    def hours():
        """The great clock, as tall as a house: it struck for the whole palace."""
        V = right.at(14.2, FLOOR_Y, -4.9, yaw=-0.18)
        g = lambda k=1.0: LEAFY.stain(k)
        P.block(ZITAN, V, -1.62, 1.62, 0.0, 0.30, -1.25, 1.25, 0.05, 'x', 'y-')
        P.block(g(), V, -1.54, 1.54, 0.30, 0.42, -1.18, 1.18, 0.03, 'x', 'y-y+')
        P.block(ZITAN, V, -1.44, 1.44, 0.42, 3.05, -1.08, 1.08, 0.04, 'y', 'y-y+z-')
        pic(P, V, 'cabinet', -1.18, 1.18, 0.62, 2.88, 1.092, 0.5, at=(0, 0.02, 1, 0.68))
        P.frame(g(), V, -1.28, 1.28, 0.52, 2.98, [(0.0, 1.08), (0.0, 1.14), (0.10, 1.14), (0.12, 1.09)])
        P.block(g(), V, -1.62, 1.62, 3.05, 3.24, -1.25, 1.25, 0.05, 'x')
        for a in (-1, 1):                                                 # gilt columns at its corners
            P.lathe(GOLD, V, [(0.13, 3.24), (0.10, 3.36), (0.085, 4.6), (0.10, 5.9), (0.14, 6.0)], a * 1.32, 0, 1.02, 8)
        P.block(ZITAN, V, -1.22, 1.22, 3.24, 6.0, -1.0, 0.70, 0.03, 'y', 'y-y+z-')
        P.block(g(), V, -1.66, 1.66, 6.0, 6.20, -1.28, 1.28, 0.05, 'x')
        # its face
        U = V.at(0, 5.02, 0.71)
        pic(P, U, 'dial', -0.86, 0.86, -0.86, 0.86, 0.02, 0.3)
        P.lathe(GOLD, U.at(0, 0, 0, pitch=math.pi / 2), [(1.02, 0.0), (1.02, 0.09), (0.94, 0.14), (0.85, 0.10), (0.83, 0.03)], seg=28, hard=40)
        for s in (-1, 1):
            for t in (-1, 1):
                flame(P, U, (s * 0.72, t * 0.74, 0.02), (s, t * 0.9, 0), (-t * 0.9, s, 0), (0, 0, 1), 0.52, 0.30, GILT)
        # the pendulum behind its glass
        P.quad(M('plain', '#1a0d08', 0.8), V, (-0.62, 3.34, 0.712), (0.62, 3.34, 0.712), (0.62, 4.0, 0.712), (-0.62, 4.0, 0.712), 'x', (0, 0, 1))
        P.frame(g(), V, -0.74, 0.74, 3.28, 4.06, [(0.0, 0.70), (0.0, 0.80), (0.10, 0.80), (0.13, 0.72)])
        c = V((0, 5.02, 0.76))
        with R.moving(kind='swing', at=tuple(round(v, 3) for v in c), axis=tuple(round(v, 4) for v in V.d((0, 0, 1))), amp=0.20, beat=2.0):
            P.lathe(GOLD, V.at(0, 3.62, 0.76, pitch=math.pi / 2), [(0.20, 0.0), (0.18, 0.03), (0.0, 0.045)], seg=12)
            P.quad(GOLD, V, (-0.022, 3.78, 0.77), (0.022, 3.78, 0.77), (0.022, 4.02, 0.77), (-0.022, 4.02, 0.77), 'y', (0, 0, 1))
        # two roofs over it, a bell under the upper one
        prism(P, LAPIS, V, [(1.62, 6.20), (1.05, 6.52), (0.82, 6.86)], 4)
        for x, z, a in corners(4, 0, 1.60):
            d = Vector((math.sin(a), 0, math.cos(a)))
            horn(P, GOLD, V, [Vector((x, 6.22, z)) - d * 0.2, Vector((x, 6.26, z)) + d * 0.14, Vector((x, 6.52, z)) + d * 0.24], [0.07, 0.055, 0.012], 5, 3)
        for x, z, a in corners(4, 0, 0.58):
            P.lathe(GOLD, V, [(0.06, 6.84), (0.05, 7.62)], x, 0, z, 6)
        P.lathe(GILT, V, [(0.40, 6.98), (0.36, 7.10), (0.30, 7.34), (0.12, 7.50), (0.0, 7.52)], seg=12)
        prism(P, g(), V, [(0.84, 7.60), (0.90, 7.66), (0.90, 7.72)], 4)
        prism(P, LAPIS, V, [(1.0, 7.72), (0.56, 8.02), (0.16, 8.50)], 4)
        for x, z, a in corners(4, 0, 0.98):
            d = Vector((math.sin(a), 0, math.cos(a)))
            horn(P, GOLD, V, [Vector((x, 7.74, z)) - d * 0.14, Vector((x, 7.78, z)) + d * 0.10, Vector((x, 7.98, z)) + d * 0.18], [0.05, 0.04, 0.01], 5, 3)
        P.lathe(GOLD, V, [(0.16, 8.46), (0.22, 8.56), (0.10, 8.68), (0.17, 8.84), (0.08, 9.0), (0.0, 9.3)], seg=8, hard=60)

    def zither():
        """A guqin on its table, seven silk strings, and a stool before it."""
        V = right.at(9.7, FLOOR_Y, -3.7, yaw=0.10)
        P.block(ZITAN, V, -1.95, 1.95, 1.30, 1.44, -0.52, 0.52, 0.025, 'x')
        for s in (-1, 1):
            P.block(ZITAN, V, *sorted((s * 1.62, s * 1.76)), 0.0, 1.30, -0.44, 0.44, 0.02, 'y', 'y-y+')
        P.block(ZITAN, V, -1.62, 1.62, 1.06, 1.18, 0.30, 0.38, 0.012, 'x', 'x-x+')
        T = V.at(0, 1.52, 0.02)
        G = [[(-1.72 + 3.44 * i / 10, 0.10 * math.cos(1.45 * (2 * j / 5 - 1)), (2 * j / 5 - 1) * (0.30 - 0.05 * (i in (3, 7)) - 0.03 * (i > 7))) for j in range(6)] for i in range(11)]
        skin(P, M('plain', '#2a0f0b', 0.14), T, G, False, None, out=(0, 1, 0))
        P.block(M('plain', '#1a0a08', 0.3), T, -1.70, 1.70, -0.06, 0.02, -0.28, 0.28, 0.01, 'x', 'y-y+')
        for i in range(7):
            z = -0.15 + 0.05 * i
            P.quad(M('plain', '#e8dcc0', 0.4), T, (-1.60, 0.112, z - 0.006), (1.62, 0.112, z - 0.006), (1.62, 0.112, z + 0.006), (-1.60, 0.112, z + 0.006), 'x', (0, 1, 0))
        for i in range(9):
            P.lathe(M('plain', '#f0e2b0', 0.2), T.at(-1.3 + 0.32 * i, 0.075, 0.235), [(0.022, 0), (0.0, 0.012)], seg=5)
        T = V.at(-0.1, 0, -1.55)
        P.lathe(M('art', '#ffffff', 0.15), T, [(0.40, 0.0), (0.52, 0.26), (0.55, 0.55), (0.52, 0.84), (0.42, 1.06), (0.0, 1.07)], seg=14, hard=50, region=(at_('blue')[2], at_('blue')[1], at_('blue')[0], at_('blue')[3]))

    # ---------------------------------------------------------------- outside the doors

    def terrace():
        """The terrace before the hall: swept in the middle, snow on the rest, on the marble railings and on the bronze burners."""
        STONE = M('pale', '#c9c6bf', 0.7)
        for z0, z1 in ((18.0, 20.4), (20.4, 22.8), (22.8, 25.2), (25.2, 27.6), (27.6, 30.4)):
            for i in range(-6, 6):
                x0, x1 = i * 2.6, (i + 1) * 2.6
                if z0 > 22 and abs(x0 + x1) / 2 > 4:
                    continue
                P.poly(STONE.stain(0.92 + 0.10 * ((i * 7 + int(z0) * 3) % 5) / 4), F, [(x0, -1.565, z0), (x1, -1.565, z0), (x1, -1.565, z1), (x0, -1.565, z1)], (0, 1, 0))
        def drift(s):
            def fn(u, v):
                x = 2.5 + 15.5 * u ** 1.25
                z = 22.7 + 8.2 * v
                e = min(1.0, (x - 2.5) / 0.9)
                h = 0.34 * e * min(1.0, v * 9) * (0.72 + 0.28 * math.sin(x * 1.9 + z * 0.7) * math.sin(z * 1.3 + x)) + 0.22 * math.exp(-((x - 3.3) / 0.7) ** 2) * e * min(1.0, v * 9)
                return (s * x, -1.55 + h, z)
            P.grid(SNOW, F, fn, 14, 10, 15, 8, (0, 1, 0))
        drift(1), drift(-1)
        for s in (-1, 1):                                                 # the railing, a gap in it for the stairs
            n = 5
            for i in range(n + 1):
                T = F.at(s * (3.35 + 2.05 * i), -1.5, 29.6)
                prism(P, MARBLE, T, [(0.19, 0), (0.19, 1.62), (0.14, 1.68)], 4)
                P.lathe(MARBLE, T, [(0.13, 1.68), (0.20, 1.80), (0.20, 2.16), (0.15, 2.26)], seg=8, hard=50)
                P.lathe(SNOW, T, [(0.21, 2.14), (0.23, 2.24), (0.15, 2.42), (0.0, 2.48)], seg=8)
                if i < n:
                    U = F.at(s * (3.35 + 2.05 * (i + 0.5)), -1.5, 29.6)
                    P.block(MARBLE, U, -0.86, 0.86, 1.18, 1.36, -0.13, 0.13, 0.03, 'x', 'x-x+y-z+')
                    P.block(SNOW, U, -0.86, 0.86, 1.36, 1.54, -0.15, 0.15, 0.06, 'x', 'x-x+y-z+')
                    P.block(MARBLE, U, -0.86, 0.86, 0.0, 0.80, -0.09, 0.09, 0.02, 'x', 'x-x+y-z+')
                    for q in (-0.45, 0.45):                               # clouds that carry the rail
                        P.lathe(MARBLE, U, [(0.10, 0.80), (0.20, 0.98), (0.11, 1.18)], q, 0, 0, 7)
            # a great burner of gilt bronze, snow on its lid, its incense lit
            T = F.at(s * 4.75, -1.42, 25.9, scale=0.96)
            BR = M('plain', '#5c5a45', 0.5)
            for i in range(3):
                a = math.tau * i / 3 + 0.5
                horn(P, BR, T, [(0.42 * math.sin(a), 0.95, 0.42 * math.cos(a)), (0.50 * math.sin(a), 0.45, 0.50 * math.cos(a)), (0.46 * math.sin(a), 0.0, 0.46 * math.cos(a))], [0.14, 0.09, 0.12], 7, 4)
            P.lathe(BR, T, [(0.20, 0.72), (0.52, 0.82), (0.66, 1.08), (0.66, 1.34), (0.54, 1.52), (0.62, 1.58), (0.62, 1.66)], seg=14, hard=50)
            P.lathe(BR.stain(0.8), T, [(0.58, 1.66), (0.50, 1.92), (0.30, 2.12), (0.10, 2.2), (0.12, 2.32), (0.0, 2.42)], seg=12, hard=60)
            P.lathe(SNOW, T, [(0.52, 1.93), (0.34, 2.16), (0.12, 2.24)], seg=12)
            for q in (-1, 1):
                P.tube(BR, T, [(q * 0.60, 1.50, 0), (q * 0.82, 1.62, 0), (q * 0.82, 2.0, 0), (q * 0.62, 2.06, 0)], 0.055, 5)
            for y0, r in ((1.08, 0.668), (1.60, 0.63)):
                P.lathe(LEAFY, T, [(r, y0 - 0.05), (r + 0.025, y0), (r, y0 + 0.05)], seg=14)
            R.steam(T, (0, 2.15, 0), 3.4, 0.8, 0.8, '#e8ecf2')
            # a column of the gallery, and one leaf of the doors folded back against it
            P.lathe(VERM, F, [(0.66, y) for y in (-1.3, 1.0, 4.0, 7.0, 10.0)], s * 6.2, 0, 21.8, 12)
            P.lathe(MARBLE, F, [(1.05, 0), (1.05, 0.10), (0.78, 0.26), (0.66, 0.32)], s * 6.2, FLOOR_Y, 21.8, 12, hard=40)
            leaf(F.at(s * 5.52, 0, 19.55, yaw=-s * math.pi / 2), -1.24, 1.24, FLOOR_Y + 0.16, B0 - 0.3, 0.0, 0.94)
        P.quad(DARKR, F, (-32, 11.9, 17.9), (32, 11.9, 17.9), (32, 10.2, 22.5), (-32, 10.2, 22.5), 'x', (0, -1, 0))           # the eave
        P.quad(DARKR, F, (-32, 11.9, 17.9), (32, 11.9, 17.9), (32, 10.2, 22.5), (-32, 10.2, 22.5), 'x', (0, 1, 0))

    for z in COLS:
        for x in (-A, A):
            column(x, z)
    for x in (-6.2, 6.2):
        column(x, A)
    for x in (-9.6, 9.6):
        column(x, -A, RG, HI, True)
        column(x, -27.5, RG, HI, True)
    line(front, (-18.0, -9.6, 9.6, 18.0), high=(1,))
    line(left, COLS)
    line(right, COLS)
    line(back, (-18.0, -6.2, 6.2, 18.0))
    painted(F.at(0, 0, -27.5), -9.6 + RG, 9.6 - RG, HI, B3, 0.0, 'beam', 0.42)
    brackets(F.at(0, 0, -27.5), -9.6 + RG, 9.6 - RG)
    ceiling()
    shell()
    panes()
    dais()
    throne(F.at(0, TOP, -25.9))
    screen()
    for s in (-1, 1):
        V = F.at(s * 9.6, FLOOR_Y, -A)
        th.climber(P, V, RG, 0.75, 7.6, turns=2.6, hand=-s, a1=-s * 0.30, k=1.34, hide=at_('scales'))
    # the words over the throne
    V = F.at(0, 9.12, -END + 0.60, pitch=0.16)
    pic(S, V, 'plaque', -2.75, 2.75, -0.815, 0.815, 0.0, 0.6, dens=2.0)
    S.frame(LAPIS, V, -3.15, 3.15, -1.215, 1.215, [(0.0, -0.10), (0.0, 0.14), (0.05, 0.20), (0.30, 0.20), (0.36, 0.10), (0.40, 0.02)])
    S.frame(LEAFY, V, -3.22, 3.22, -1.285, 1.285, [(0.0, -0.10), (0.0, 0.18), (0.05, 0.24), (0.10, 0.22)])
    S.frame(LEAFY, V, -2.84, 2.84, -0.905, 0.905, [(0.0, 0.06), (0.0, 0.14), (0.09, 0.05)])
    for s, name in ((1, 'pair0'), (-1, 'pair1')):
        V = F.at(s * 9.6, 0, -27.5 + RG + 0.10)
        S.block(LEAFY, V, -0.62, 0.62, 1.30, 8.30, -0.10, 0.0, 0.03, 'y', 'z-')
        pic(S, V, name, -0.50, 0.50, 1.44, 8.16, 0.012, 0.5, dens=1.6)
    for s in (-1, 1):
        th.crane(R, F.at(s * 5.15, TOP, -24.6, yaw=-s * 0.55), 0.92)
        th.luduan(R, F.at(s * 3.35, TOP, -24.6, yaw=-s * 0.30), 0.94)
        th.censer(R, at_, F.at(s * 6.65, TOP, -23.2), 0.98)
        th.fan(R, pic, F.at(s * 4.35, TOP, -27.0), 1.10, 6.55)
        th.elephant(R, at_, F.at(s * 13.7, FLOOR_Y, -22.4, yaw=-s * 0.42), 1.42, vase=lambda T: vase(T, 'meiping', None, 1.15, 16, 'cloi'))
        cabinet(F.at(s * 14.0, FLOOR_Y, -END + 1.62))

    # ---------------------------------------------------------------- the court, and the light

    def beyond():
        pt = lambda a, y: (-FAR * math.sin(math.radians(a)), y, FAR * math.cos(math.radians(a)))
        for name, (a0, a1, e0, e1) in SPAN.items():
            e1 = art_.TOP
            u0, v0, u1, v1 = PLACES[name]
            y0, y1 = (EYE + FAR * math.tan(math.radians(e)) for e in (e0, e1))
            n = 12
            for i in range(n):
                p, q = a0 + (a1 - a0) * i / n, a0 + (a1 - a0) * (i + 1) / n
                nr = (math.sin(math.radians(p)), 0, -math.cos(math.radians(p)))
                P.poly(M('view', rough=0.9, emit=1.0), F, [pt(p, y0), pt(q, y0), pt(q, y1), pt(p, y1)], nr,
                       [(u0 + (u1 - u0) * i / n, v0), (u0 + (u1 - u0) * (i + 1) / n, v0), (u0 + (u1 - u0) * (i + 1) / n, v1), (u0 + (u1 - u0) * i / n, v1)])
                m0, m1, v = PLACES['middle'][0] + 0.02 + 0.1 * i / n, PLACES['middle'][0] + 0.02 + 0.1 * (i + 1) / n, PLACES['middle'][3] - 0.002
                P.poly(M('view', rough=0.9, emit=1.0), F, [pt(p, y1), pt(q, y1), pt(q, y1 + 90), pt(p, y1 + 90)], nr, [(m0, v), (m1, v), (m1, v), (m0, v)])

    def day():
        P.quad(DARKR, F, (-WALL - 0.5, CEIL + 2.75, -END - 0.5), (WALL + 0.5, CEIL + 2.75, -END - 0.5), (WALL + 0.5, CEIL + 2.75, 18.6), (-WALL - 0.5, CEIL + 2.75, 18.6), 'x', (0, 1, 0))
        P.quad(DARKR, F, (-WALL - 0.5, CEIL - 0.6, 18.3), (WALL + 0.5, CEIL - 0.6, 18.3), (WALL + 0.5, CEIL + 2.75, 18.3), (-WALL - 0.5, CEIL + 2.75, 18.3), 'x', (0, 0, 1))
        P.quad(DARKR, F, (WALL + 0.3, CEIL - 0.6, -END), (WALL + 0.3, CEIL - 0.6, 18.4), (WALL + 0.3, CEIL + 2.75, 18.4), (WALL + 0.3, CEIL + 2.75, -END), 'x', (1, 0, 0))
        R.sun(tuple(-v for v in SUN), '#ffdca6', 13.0, 0.5)
        R.area(F, (0, 4.6, 19.2), (0, 2.2, 0), '#dfe8f6', 1500, 11, 9)          # the sky and the snow, in at the doors
        for z, k in ((-12.2, 0.8), (0.0, 1.0), (12.2, 1.1)):                    # the papered windows
            R.area(F, (WALL - 0.4, 4.9, z), (0, 2.0, z * 0.8), '#fff0d6', 620 * k, 10, 6.5)
        for s in (-1, 1):
            R.area(back, (s * 12.1, 4.2, 0.35), (s * 9.0, 1.5, 18), '#ffeed8', 420 + 80 * (s < 0), 9.4, 6)
        R.area(F, (-WALL + 0.4, 3.6, 0), (0, 1.5, 0), '#ffe0d2', 420, 8, 6)       # what the red wall throws in with the snow's light
        for V, x, k in ((left, 12.2, 260), (left, -12.2, 190), (left, 0.0, 120), (right, -12.2, 200), (right, 0.0, 330), (right, 12.2, 220)):
            R.area(V, (x, 8.15, 0.2), (x, 1.6, -5.6), '#ffd49a', k, 9.0, 0.5)
        R.shaft(F, (-5.4, FLOOR_Y, 18.0), (10.8, 0, 0), (0, 8.9, 0), tuple(-v * 19.0 for v in SUN), 0.55, '#ffdfae', 1, (1, 1), 0.0)
        R.area(F, (0, 10.1, -18.9), (0, 3.2, -27.5), '#ffcf8e', 1100, 15, 1.0)    # what the lanterns and the bricks throw on the gold
        R.area(F, (0, 8.2, -9.5), (0, 3.0, -22.0), '#ffc987', 520, 12, 2.0)
        R.area(F, (0, TOP + 3.6, -22.6), (0, TOP + 2.2, -26.6), '#ffd49a', 60, 2.4, 1.2)   # and into the throne under its dragons
        R.area(F, (4, -1.3, 8), (0, 10, -4), '#ffd9a6', 1500, 24, 14)              # the sun off the polished floor
        R.area(F, (0, -1.3, -10), (0, 11, -12), '#ffb878', 700, 26, 10)
        R.area(F, (0, CEIL + 0.1, 0), (0, CEIL + 2.3, 0), '#ffd49a', 85, 3.4, 3.4)  # the lantern's light, up in the well
    treasures()
    chamber()
    study()
    bells()
    drum()
    hours()
    zither()
    terrace()
    for i, (x, z, yaw) in enumerate(((-13.8, -18.0, 0.0), (13.8, -18.0, 0.0), (-18.0, -12.25, math.pi / 2), (18.0, -12.25, -math.pi / 2), (-18.0, 12.25, math.pi / 2), (18.0, 12.25, -math.pi / 2), (-12.1, 18.0, math.pi), (12.1, 18.0, math.pi))):
        T = F.at(x, 6.35, z, yaw=yaw)
        th.lantern6(R, at_, T, 1.50, 'silk%d' % (i % 3), 1.10, up=0.02)
        R.lamp(F, (x, 6.35, z), '#ffb468', 210, 0.5)
        R.halo(F, (x, 6.35, z), 3.4, '#8a4a1c')
    P.lathe(GOLD, F, [(0.030, 9.30), (0.030, CEIL + 2.32)], seg=6)                 # what the lamp over the table hangs from
    day()
    with R.moving(kind='far'):
        beyond()
    return dict(room=R, sheets=dict(art='imperial-art', view='imperial-view'), floor=('#3b3c3e', '#8a6a2a', 7.5), pendant=('#ffd9a4', 300), exposure=0.95, ground=30.0,
                shell=(WALL, FLOOR_Y, CEIL), sky=(FAR, round(math.radians(43), 4), EYE + FAR * math.tan(math.radians(SPAN['middle'][2])), EYE + FAR * math.tan(math.radians(art_.TOP))), reach=140, plan=None,
                mirror=(FAR, round(math.radians(43), 4), round(EYE + FAR * math.tan(math.radians(art_.LOW[0])), 3), round(EYE + FAR * math.tan(math.radians(art_.LOW[1])), 3), *(round(v, 5) for v in PLACES['low'])))
