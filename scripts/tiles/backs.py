"""The carved back of every tile set (Classic Ivory's lotus is in art.py, with the faces).

    PYTHONPATH=<numpy, scipy, Pillow> python scripts/tiles/backs.py [out dir] [set ...]

Each back is drawn like a face (kit.py), in four inks: 'ink' is a plain cut in the back's own stuff, 'red' metal laid
into the cut, 'green' and 'blue' two colours more; what each looks like is up to the set (src/render/carvedLooks.ts).
A back may also be a long picture that runs on from tile to tile along a wall: it is then as wide as several tiles
standing side by side, and repeats. What is stored for a set is what is stored for a face, tile beside tile: in
<set>.webp the distances and under them, half as large, how much of each texel the heavier drawing covers, and in
<set>-inks.webp which ink a texel belongs to.
"""
import math
import os
import random
import sys
from multiprocessing import Pool

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as nd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import masters  # noqa: E402
from kit import FH, SS, U, Plate, along, circle, leaf, polar, ribbon, rot, rrect, spline  # noqa: E402

TONE, GOLD, THIRD, FOURTH = 'ink', 'red', 'green', 'blue'
# Tiles in a wall stand this far apart, in units: a face is 0.255 wide on a block 0.3 wide.
PITCH = 0.3 / 0.255 * 100
C = (50, FH / 2)


class Wide(Plate):
    """A plate as wide as `n` tiles in a row. What passes one end comes in again at the other."""

    def __init__(self, n):
        self.n = n
        self.w = n * PITCH
        self.im = {i: Image.new('L', (round(self.w * U), round(FH * U)), 0) for i in ('ink', 'red', 'green', 'blue')}

    def _poly(self, im, pts, v):
        for o in (0, -self.w, self.w):
            q = [(x + o, y) for x, y in pts]
            if max(p[0] for p in q) >= 0 and min(p[0] for p in q) <= self.w:
                Plate._poly(self, im, q, v)

    def _path(self, im, pts, w, v, closed=False):
        for o in (0, -self.w, self.w):
            q = [(x + o, y) for x, y in pts]
            if max(p[0] for p in q) >= -w and min(p[0] for p in q) <= self.w + w:
                Plate._path(self, im, q, w, v, closed)

    def masks(self):
        """The part of each ink that a tile shows, tile after tile, side by side."""
        out = []
        for k in range(self.n):
            x = round((k * PITCH + (PITCH - 100) / 2) * U)
            out.append({i: np.asarray(im.crop((x, 0, x + masters.W * SS, masters.H * SS)).resize((masters.W, masters.H), Image.BOX)) > 127 for i, im in self.im.items()})
        return [{i: m for i, m in c.items() if m.any()} for c in out]


# ------------------------------------------------------------ pieces of ornament


def mirror(pts, x=50.0):
    return [(2 * x - a, b) for a, b in pts]


def flip(pts, y=FH / 2):
    return [(a, 2 * y - b) for a, b in pts]


def turn(pts, deg, c=C):
    a = math.radians(deg)
    return [rot(p, a, c) for p in pts]


def at(pts, x, y, s=1.0, deg=0.0):
    a = math.radians(deg)
    return [(x + s * q[0], y + s * q[1]) for q in (rot(p, a) for p in pts)]


def arc(c, r, a0, a1, n=40, ry=None):
    ry = r if ry is None else ry
    return [(c[0] + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)), c[1] + ry * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]


def spiral(c, r0, r1, a0, turns, n=60):
    out = []
    for i in range(n + 1):
        t = i / n
        r = r0 + (r1 - r0) * t ** 1.25
        out.append(polar(c, r, a0 + 360 * turns * t))
    return out


def ring(P, ink, d, w, r):
    """A line round the back, `d` in from the edge and `w` wide."""
    h = w / 2
    line_ring(P, ink, rrect(d + h, d + h, 100 - d - h, FH - d - h, max(0.6, r - h)), w)


def notched(d, r, n=12):
    """A frame `d` in from the edge whose corners are scooped out."""
    x0, y0, x1, y1 = d, d, 100 - d, FH - d
    out = []
    for cx, cy, a in ((x1, y0, 180), (x1, y1, 270), (x0, y1, 0), (x0, y0, 90)):
        out += [polar((cx, cy), r, a - 90 * i / n) for i in range(n + 1)]
    return out


def line_ring(P, ink, pts, w):
    """A closed line of even width."""
    q = [p for i, p in enumerate(pts) if math.dist(p, pts[i - 1]) > 0.02]
    for i, im in P.im.items():
        P._path(im, q, w, 255 if i == ink else 0, True)


def wire(P, ink, pts, w):
    """An open line of even width that may cross itself."""
    for i, im in P.im.items():
        P._path(im, pts, w, 255 if i == ink else 0)


# The head of a ruyi sceptre, pointing up: 1 high, its foot at (0, 0).
_half = [(0.0, 0.0), (0.16, 0.05), (0.36, 0.02), (0.53, -0.14), (0.55, -0.36), (0.42, -0.5), (0.27, -0.5), (0.33, -0.64), (0.3, -0.8), (0.16, -0.93), (0.0, -1.02)]
RUYI = spline(_half, n=8) + [(-x, y) for x, y in spline(_half, n=8)[::-1]]


def ruyi(P, ink, x, y, s, deg=0, w=1.6, inner=TONE, bold=False, eye=True):
    """A ruyi head: its outline in `ink`, the scrolls inside in `inner`."""
    line_ring(P, ink, at(RUYI, x, y, s, deg), w)
    if bold or not eye:
        return
    for sg in (-1, 1):
        q = [(sg * a, b) for a, b in spiral((0.3, -0.24), 0.02, 0.17, 200, 1.35, 50)]
        P.stroke(inner, at(q, x, y, s, deg), w * 0.8)
    P.stroke(inner, at(spline([(0, -0.14), (0, -0.4), (0, -0.78)]), x, y, s, deg), [w * 0.5, w * 1.3, w * 0.4])


def cloud(P, ink, x, y, s, w, deg=0, flipx=False):
    """A curl of cloud with a long tail."""
    f = -1 if flipx else 1
    curl = [(f * a, b) for a, b in spiral((0.0, 0.0), 0.03, 0.3, 150, 1.5, 60)]
    P.stroke(ink, at(curl, x, y, s, deg), w)
    P.stroke(ink, at([(f * a, b) for a, b in spline([(-0.27, 0.13), (0.05, 0.36), (0.5, 0.3), (0.95, 0.42), (1.35, 0.3)])], x, y, s, deg), [w, w, w * 0.9, w * 0.6])
    P.stroke(ink, at([(f * a, b) for a, b in spiral((0.52, 0.02), 0.02, 0.2, 170, 1.2, 40)], x, y, s, deg), w * 0.9)


# ------------------------------------------------------------ one back a set


def jade(bold):
    """Four ruyi heads round a pearl, clouds in the corners, inside one gold line."""
    P = Plate()
    line_ring(P, GOLD, notched(6, 9), 1.9 if not bold else 2.3)
    if not bold:
        line_ring(P, TONE, notched(9.6, 9), 0.9)
    # The four heads: up and down larger than left and right, as the back is taller than wide.
    for deg, s, o in ((0, 24.5, 10.2), (180, 24.5, 10.2), (90, 22, 9.8), (270, 22, 9.8)):
        a = math.radians(deg)
        x, y = C[0] + o * math.sin(a), C[1] - o * math.cos(a)
        ruyi(P, GOLD, x, y, s, deg, 1.7 if not bold else 2.4, TONE, bold)
    line_ring(P, GOLD, circle(*C, 6.4), 1.5 if not bold else 2.2)
    P.fill(GOLD, circle(*C, 3.1))
    if not bold:
        for sx in (-1, 1):
            for sy in (-1, 1):
                x, y = C[0] + sx * 27, C[1] + sy * 41
                cloud(P, TONE, x, y, 13, 1.5, 0 if sy > 0 else 180, sx * sy > 0)
    return P


def black_marble(bold):
    """A silver medallion: a compass rose of sixteen points in a ring of fret."""
    P = Plate()
    ring(P, GOLD, 5.5, 1.7 if not bold else 2.2, 4.5)
    if not bold:
        ring(P, GOLD, 9.3, 0.8, 3)
    R = 31
    P.fill(GOLD, circle(*C, R))
    P.cut(circle(*C, R - (1.4 if not bold else 2.2)))
    if not bold:
        P.fill(GOLD, circle(*C, R - 7.2))
        P.cut(circle(*C, R - 8.2))
        # The fret between the rings.
        n = 28
        for i in range(n):
            a = 360 * i / n
            s = 360 / n
            r0, r1 = R - 6.0, R - 2.6
            for q in ([(r0, 0), (r1, 0), (r1, 0.62), (r0 + 1.25, 0.62), (r0 + 1.25, 0.32)],):
                P.stroke(GOLD, [polar(C, r, a + t * s) for r, t in q], 0.8)
    r = R - 9.6 if not bold else R - 5
    for k, (n, ro, ri, off) in enumerate(((8, r * 0.72, r * 0.2, 22.5), (8, r, r * 0.24, 0))):
        for i in range(n):
            a = i * 360 / n + off
            tip, w = polar(C, ro, a), 360 / n / 2 * 0.62
            # Each point is cut on two sides, one deep and bright, one left as stone.
            P.fill(GOLD, [C, polar(C, ri + 1.5, a - w), tip], rim=0.55 if not bold else 0.9)
            P.cut([C, polar(C, ri + 1.5, a + w), tip])
            line = [polar(C, ri + 1.5, a + w), tip]
            P.stroke(GOLD, line, 0.6 if not bold else 1.0)
    P.cut(circle(*C, 3.3))
    P.fill(GOLD, circle(*C, 2.2))
    # A quarter rose in every corner.
    for sx in (0, 1):
        for sy in (0, 1):
            c = (12.2 + sx * 75.6, 12.2 + sy * (FH - 24.4))
            for i in range(3):
                a = (0 if not sx else 90) + (0 if not sy else 0) + 45
                base = {(0, 0): 0, (1, 0): 90, (1, 1): 180, (0, 1): 270}[(sx, sy)]
                t = base + 15 + 30 * i
                L = 15.5 if i == 1 else 11.5
                P.fill(GOLD, leaf(polar(c, 1.0, t), polar(c, L, t), 3.6 if not bold else 4.4, 0, 0.45), rim=0.5)
    return P


def pearl(bold):
    """A scallop shell, rib by rib, with pearls round it."""
    P = Plate()
    ring(P, GOLD, 5.5, 1.5 if not bold else 2.0, 9)
    foot = (50, 93.5)
    n = 11 if not bold else 7
    a0, a1 = -166, -14
    step = (a1 - a0) / n
    for i in range(n):
        m = a0 + step * (i + 0.5)
        k = 1 - 0.18 * abs(2 * (i + 0.5) / n - 1) ** 2
        L = 48 * k
        lo, hi = m - step / 2 + (0.8 if not bold else 1.6), m + step / 2 - (0.8 if not bold else 1.6)
        tip = polar(foot, L, m)
        r = L * math.radians(hi - lo) / 2
        rib = [polar(foot, 9, lo)] + [polar(foot, L - r * 0.8, lo)] + [polar(tip_c(foot, L - r * 0.8, m), r, m - 90 + 180 * t / 12) for t in range(13)] + [polar(foot, L - r * 0.8, hi), polar(foot, 9, hi)]
        P.fill(GOLD, rib)
        if not bold:
            # A hollow down each rib, and the growth lines across them.
            P.ridge([polar(foot, 15, m), polar(foot, L - 3.4, m)], 1.15)
    if not bold:
        for q in (0.44, 0.62, 0.8):
            pts = []
            for i in range(n):
                m = a0 + step * (i + 0.5)
                k = 1 - 0.18 * abs(2 * (i + 0.5) / n - 1) ** 2
                pts += [polar(foot, 48 * k * q - 0.9, m - step * 0.42), polar(foot, 48 * k * q + 0.5, m), polar(foot, 48 * k * q - 0.9, m + step * 0.42)]
            P.ridge(spline(pts, n=5), 0.8)
    # The hinge.
    P.cut(rrect(foot[0] - 14.5, foot[1] - 7.5, foot[0] + 14.5, foot[1] + 5.4, 3))
    P.fill(GOLD, spline([(37, 88), (43, 86.6), (50, 86), (57, 86.6), (63, 88), (59.5, 92.4), (55, 97.4), (50, 98.6), (45, 97.4), (40.5, 92.4)], closed=True))
    if not bold:
        for i in range(-2, 3):
            P.ridge([(50 + i * 4.6, 88.2), (50 + i * 2.0, 95.6)], 0.9)
    # Pearls: a string above, one large below.
    for i in range(-4, 5):
        x = 50 + i * 8.6
        y = 20.2 + abs(i) ** 1.7 * 0.82
        r = 2.7 - 0.24 * abs(i)
        P.fill(TONE if i % 2 else GOLD, circle(x, y, r if not bold else r * 1.15))
    P.fill(GOLD, circle(50, 110.5, 4.6))
    if not bold:
        P.cut(circle(48.7, 109.2, 1.2))
    for sg in (-1, 1):
        P.stroke(TONE, spline([(50 + sg * 8, 110.5), (50 + sg * 18, 113), (50 + sg * 27, 109), (50 + sg * 33, 101)]), [2.2, 1.7, 0.9] if not bold else 2.4)
        P.fill(GOLD, circle(50 + sg * 33.6, 98.4, 1.9 if not bold else 2.3))
    return P


def tip_c(foot, r, a):
    return polar(foot, r, a)


def crystal(bold):
    """Cut glass: an eight-pointed star ground into the back, fans in the corners."""
    P = Plate()
    ring(P, GOLD, 5.5, 1.1 if not bold else 1.8, 6)
    R = 33
    g = 0.55 if not bold else 0.9
    if not bold:
        # The ground is cross-cut into small diamonds.
        inside = 8.6
        for i in range(-14, 26):
            for s in (1, -1):
                pts = [(i * 8.4 + s * t, t) for t in np.linspace(inside, FH - inside, 160) if inside < i * 8.4 + s * t < 100 - inside]
                if len(pts) > 3:
                    P.stroke(TONE, [pts[0], pts[-1]], 0.9)
        P.cut(circle(*C, R + 4.6))
        P.fill(GOLD, circle(*C, R + 3.6))
        P.cut(circle(*C, R + 2.7))
    for i in range(8):
        a = i * 45
        tip = polar(C, R, a)
        l, r = polar(C, R * 0.5, a - 22.5), polar(C, R * 0.5, a + 22.5)
        # Every point has a bright side and a deep one.
        P.fill(THIRD, [C, l, tip], rim=g)
        P.fill(FOURTH, [C, tip, r], rim=g)
        if not bold:
            lo, hi = polar(C, R * 0.98, a - 22.5), polar(C, R * 0.98, a + 22.5)
            P.fill(TONE, [tip, r, hi], rim=g)
            P.fill(TONE, [tip, l, lo], rim=g)
            for q in (0.7, 0.86):
                P.ridge([polar(C, R * q, a + 22.5 - 14 * (q - 0.5) * 2), polar(C, R * q, a + 22.5 + 14 * (q - 0.5) * 2)], 0.6)
    # The small star in the middle.
    for i in range(8):
        a = i * 45 + 22.5
        P.fill(GOLD, [C, polar(C, 5.2, a - 22.5), polar(C, 12.4 if not bold else 11, a), polar(C, 5.2, a + 22.5)], rim=g)
        if not bold:
            P.ridge([C, polar(C, 12, a)], 0.5)
    # A fan of flutes in every corner.
    for sx in (0, 1):
        for sy in (0, 1):
            c = (8.4 + sx * 83.2, 8.4 + sy * (FH - 16.8))
            base = {(0, 0): 0, (1, 0): 90, (1, 1): 180, (0, 1): 270}[(sx, sy)]
            if not bold:
                P.cut([c] + arc(c, 27.5, base, base + 90))
            n = 6 if not bold else 4
            for i in range(n):
                t0, t1 = base + 90 * i / n + (0.9 if not bold else 2), base + 90 * (i + 1) / n - (0.9 if not bold else 2)
                L = 25.5 if i % 2 == 0 else 22.5
                P.fill(FOURTH if i % 2 else THIRD, [polar(c, 4, (t0 + t1) / 2), polar(c, L - 3.5, t0), polar(c, L, (t0 + t1) / 2), polar(c, L - 3.5, t1)])
    return P


def champagne(bold):
    """Art Deco: a great fan rising from the foot and another falling from the head, a diamond between them."""
    P = Plate()
    ring(P, GOLD, 5.5, 1.9 if not bold else 2.3, 2.4)
    if not bold:
        ring(P, GOLD, 9.0, 0.8, 1.4)
    for up in (True, False):
        side = (lambda q: q) if up else flip
        f = (50, FH - 10.6)
        n = 9 if not bold else 7
        for i in range(n):
            a0, a1 = -180 + 180 * i / n, -180 + 180 * (i + 1) / n
            g = 0.75 if not bold else 1.5
            for r0, r1, ink in ((6.4, 17.5, GOLD if i % 2 == 0 else TONE), (19.6, 30.5, TONE if i % 2 == 0 else GOLD), (32.6, 38.4, GOLD)) if not bold else ((8, 22, GOLD), (25.5, 37, GOLD if i % 2 else TONE)):
                P.fill(ink, side([polar(f, r0, a0 + g * 12 / r0), *arc(f, r1, a0 + g * 14 / r1, a1 - g * 14 / r1, 8), polar(f, r0, a1 - g * 12 / r0)]))
        if not bold:
            for i in range(n):
                m = -180 + 180 * (i + 0.5) / n
                if 0 < i < n - 1:
                    P.fill(GOLD, side(circle(*polar(f, 41.6, m), 1.0)))
        P.fill(GOLD, side([f, *arc(f, 4.3, -180, 0, 16)]))
    # The diamond, stepped as the towers of the time were.
    y = C[1]
    for k, (w, h, ink) in enumerate(((17, 11.6, GOLD), (13.6, 9.2, None), (11.2, 7.4, TONE), (7.6, 4.9, None), (5.6, 3.6, GOLD))):
        q = [(50 - w, y), (50, y - h), (50 + w, y), (50, y + h)]
        if ink and not (bold and ink == TONE):
            P.fill(ink, q)
        else:
            P.cut(q)
    for sg in (-1, 1):
        for j, (l0, l1, o) in enumerate(((19.5, 37.8, 0), (22.5, 37.8, 2.7), (22.5, 37.8, -2.7)) if not bold else ((19.5, 37.8, 0),)):
            P.fill(GOLD, [(50 + sg * l0, y + o - 0.6), (50 + sg * l1, y + o - 0.6), (50 + sg * l1, y + o + 0.6), (50 + sg * l0, y + o + 0.6)] if not bold else [(50 + sg * l0, y - 1), (50 + sg * l1, y - 1), (50 + sg * l1, y + 1), (50 + sg * l0, y + 1)])
    return P


def sapphire(bold):
    """Blue and white: a peony in a round window on a sea of waves, all in white on cobalt."""
    P = Plate()
    ins = 9.2
    R = 27.5
    r = 9.6 if not bold else 13
    dy = r * 0.5
    rows = int((FH - ins * 2) / dy) + 3
    # Waves: scale on scale, each of three rings, laid from the back to the front.
    for j in range(rows):
        y = ins + j * dy + 1
        for i in range(-1, int(100 / (2 * r)) + 3):
            x = i * 2 * r + (r if j % 2 else 0) + 50 % (2 * r) - r
            P.cut(circle(x, y, r + 0.2, 40))
            for q, ink in ((1.0, THIRD), (0.68, THIRD), (0.36, THIRD)) if not bold else ((1.0, THIRD), (0.5, THIRD)):
                w = 1.05 if not bold else 1.7
                P.fill(ink, circle(x, y, r * q, 40))
                P.cut(circle(x, y, r * q - w, 40))
    # Cut back to the frame.
    big = 40
    for q in ([(-big, -big), (100 + big, -big), (100 + big, ins), (-big, ins)], [(-big, FH - ins), (100 + big, FH - ins), (100 + big, FH + big), (-big, FH + big)], [(-big, -big), (ins, -big), (ins, FH + big), (-big, FH + big)], [(100 - ins, -big), (100 + big, -big), (100 + big, FH + big), (100 - ins, FH + big)]):
        P.im[THIRD] = clear(P.im[THIRD], q)
    ring(P, GOLD, 5.5, 1.5 if not bold else 2.0, 5)
    P.cut(circle(*C, R + 1.8))
    P.fill(GOLD, circle(*C, R))
    P.cut(circle(*C, R - (1.3 if not bold else 2.0)))
    # The peony: petal over petal, white with the blue showing between.
    for n, r0, r1, wide, off, rib in ((8, 6, 21.6, 15.5, 0, 1), (7, 4, 16.2, 12.4, 25, 1), (6, 2, 10.6, 8.6, 8, 0)) if not bold else ((7, 4, 21, 17, 0, 0), (5, 0, 11, 11, 20, 0)):
        for i in range(n):
            a = off + i * 360 / n
            tip = polar(C, r1, a)
            # A petal with a notched, ruffled lip.
            q = [polar(C, r0, a)]
            for t, k in ((-0.5, 0.62), (-0.5, 0.82), (-0.34, 0.97), (-0.12, 0.93), (0, 1.0), (0.12, 0.93), (0.34, 0.97), (0.5, 0.82), (0.5, 0.62)):
                c = polar(C, r0 + (r1 - r0) * k, a)
                q.append((c[0] + t * wide * math.cos(math.radians(a + 90)), c[1] + t * wide * math.sin(math.radians(a + 90))))
            P.fill(GOLD, spline(q, closed=True, n=6), rim=0.85 if not bold else 1.3)
            if rib:
                for sg in (-1, 0, 1):
                    P.ridge([polar(C, r0 + (r1 - r0) * 0.5, a + sg * 5), polar(C, r1 - 2.8, a + sg * 11)], 0.6)
    P.cut(circle(*C, 3.2))
    if not bold:
        for i in range(6):
            P.fill(GOLD, circle(*polar(C, 1.7, i * 60), 0.7))
    else:
        P.fill(GOLD, circle(*C, 2.2))
    return P


def clear(im, pts):
    ImageDraw.Draw(im).polygon([(x * U, y * U) for x, y in pts], fill=0)
    return im


def emerald(bold):
    """A gold cusped arch and its image in water, as in a Mughal palace, round a lotus bud; the stone shows through."""
    P = Plate()
    ring(P, GOLD, 5.5, 1.9 if not bold else 2.3, 4)
    # Half of the window, from the middle of its side up to the point.
    side = [(16, C[1]), (16, 48)]
    lobes = [(16, 48), (17.5, 41), (23.5, 38.4), (23.2, 32), (29.5, 28.6), (31, 23.6), (38, 22.6), (43, 18.6), (50, 12.2)]
    cusp = [side[0], side[1]]
    for a, b in zip(lobes[1:], lobes[2:]):
        pass
    # Cusps: arcs bulging outwards between the points.
    knots = [(16, 48), (22.4, 38.6), (30.2, 30.2), (39.4, 23.6), (50, 13)]
    for (x0, y0), (x1, y1) in zip(knots, knots[1:]):
        mx, my = (x0 + x1) / 2, (y0 + y1) / 2
        nx, ny = -(y0 - y1), -(x1 - x0)
        ln = math.hypot(nx, ny)
        b = 3.5 if x1 < 50 else -1.6
        cusp += [q for q in spline([(x0, y0), (mx + nx / ln * b, my + ny / ln * b), (x1, y1)], n=10)]
    half = cusp
    window = half + mirror(half)[::-1]
    window = window + flip(window)[::-1]
    line_ring(P, GOLD, window, 2.0 if not bold else 2.6)
    if not bold:
        small = [(50 + (x - 50) * 0.865, C[1] + (y - C[1]) * 0.905) for x, y in window]
        line_ring(P, GOLD, small, 0.8)
    # A lotus seen from the side, above and below the middle line.
    for up in (1, -1):
        f = (lambda q: q) if up > 0 else flip
        c = (50, C[1] - 3.2)
        for a, L, w in ((-90, 25, 9.4), (-62, 22, 8.6), (-118, 22, 8.6), (-36, 19, 7.4), (-144, 19, 7.4), (-14, 16.5, 5.8), (-166, 16.5, 5.8)) if not bold else ((-90, 25, 11), (-50, 21, 9.6), (-130, 21, 9.6), (-15, 17, 7), (-165, 17, 7)):
            P.fill(GOLD, f(leaf(polar(c, 3.2, a), polar(c, L, a), w, 0, 0.55)), rim=0.8)
            if not bold and L > 18:
                P.cut(f(leaf(polar(c, 8.2, a), polar(c, L - 4.6, a), w * 0.4, 0, 0.55)))
        P.fill(GOLD, f([polar(c, 3.0, t) for t in range(-180, 1, 15)]))
    # Leaves in the four spandrels.
    for m in (lambda q: q, mirror):
        for f in (lambda q: q, flip):
            o = (12.8, 12.8)
            for a, L, w in ((45, 19, 6.4), (17, 14.5, 4.6), (73, 14.5, 4.6)):
                P.fill(GOLD, f(m(leaf(polar(o, 1.4, a), polar(o, L, a), w if not bold else w * 1.2, 0, 0.45))), rim=0.6)
            if not bold:
                P.fill(GOLD, f(m(circle(26.5, 12.6, 1.3))))
                P.fill(GOLD, f(m(circle(12.6, 30, 1.3))))
    return P


def bands(shape, step, wide, first=0.0, inside=True, upto=99):
    """Grooves that follow a shape at even distances: where the distance to its edge falls in a band."""
    d = nd.distance_transform_edt(shape if inside else ~shape) / (masters.W / 100)
    return (d > first) & (d < upto) & (((d - first) % step) < wide) & (shape if inside else ~shape)


def mask_of(pts, base=None):
    im = Image.new('L', (masters.W, masters.H), 0)
    k = masters.W / 100
    ImageDraw.Draw(im).polygon([(x * k, y * k) for x, y in pts], fill=255)
    m = np.asarray(im) > 0
    return m if base is None else base | m


def put(P, ink, m, over=True):
    """Lays a mask at plate size into an ink."""
    big = np.asarray(P.im[ink]) if not over else np.maximum(np.asarray(P.im[ink]), np.repeat(np.repeat(m.astype(np.uint8) * 255, SS, 0), SS, 1))
    P.im[ink] = Image.fromarray(big)


def cinnabar(bold):
    """Deep carved scrolls, groove beside groove, as lacquer masters cut them through a hundred coats."""
    P = Plate()
    heads = np.zeros((masters.H, masters.W), bool)
    for deg, s, o in ((0, 33, 4.5), (180, 33, 4.5), (90, 27, 4.5), (270, 27, 4.5)):
        a = math.radians(deg)
        heads = mask_of(at(RUYI, C[0] + o * math.sin(a), C[1] - o * math.cos(a), s, deg), heads)
    field = mask_of(rrect(10.5, 10.5, 89.5, FH - 10.5, 3))
    step, wide = (4.9, 2.7) if not bold else (6.6, 3.4)
    inner = bands(heads, step, wide, 1.0 if not bold else 1.5)
    outer = bands(heads, step, wide, 1.0 if not bold else 1.5, inside=False)
    corners = np.zeros_like(heads)
    for x, y, deg in ((10.5, 10.5, 135), (89.5, 10.5, 225), (89.5, FH - 10.5, 315), (10.5, FH - 10.5, 45)):
        corners = mask_of(at(RUYI, x, y, 27, deg), corners)
    c_in = bands(corners, step, wide, 1.0 if not bold else 1.5) & field
    near = nd.distance_transform_edt(~corners) / (masters.W / 100)
    outer &= field & ~corners & (near > (2.2 if not bold else 3))
    put(P, TONE, inner | outer | c_in)
    ring(P, GOLD, 5.5, 1.7 if not bold else 2.2, 4.5)
    P.cut(circle(*C, 6.4))
    P.fill(GOLD, circle(*C, 4.4))
    P.cut(circle(*C, 2.9))
    P.fill(GOLD, circle(*C, 1.7))
    return P


def walnut(bold):
    """Brass let into walnut: the star and cross lattice of an Indian window screen."""
    P = Plate()
    ring(P, GOLD, 5.5, 1.6 if not bold else 2.1, 3)
    if not bold:
        ring(P, GOLD, 8.8, 0.7, 2)
    ins = 9.5
    s = (100 - 2 * ins) / 3  # three stars across
    w = 1.05 if not bold else 1.6
    rows = 4
    h = (FH - 2 * ins) / rows
    lines = []
    for j in range(rows):
        for i in range(3):
            c = (ins + s * (i + 0.5), ins + h * (j + 0.5))
            r = s * 0.5
            q = r * 0.586
            star = []
            for k in range(8):
                star.append(polar(c, r * 0.98, k * 45))
                star.append(polar(c, r * 0.98 * 0.765, k * 45 + 22.5))
            lines.append((star, c, r))
    for star, c, r in lines:
        line_ring(P, GOLD, star, w)
        if not bold:
            for k in range(8):
                P.fill(GOLD, leaf(polar(c, 1.9, k * 45 + 22.5), polar(c, r * 0.6, k * 45 + 22.5), 2.3, 0, 0.6))
            P.fill(GOLD, circle(*c, 1.25))
        else:
            P.fill(GOLD, circle(*c, 3.0))
    # The bars that tie star to star.
    for j in range(rows + 1):
        for i in range(4):
            x, y = ins + s * i, ins + h * j
            if 0 < i < 3 and 0 < j < rows:
                k = 4.3
                P.fill(GOLD, [(x, y - k), (x + k, y), (x, y + k), (x - k, y)])
                P.cut([(x, y - k + 1.7), (x + k - 1.7, y), (x, y + k - 1.7), (x - k + 1.7, y)])
                if bold:
                    P.fill(GOLD, circle(x, y, 2.4))
    return P


def noyer(bold):
    """The house sparrow in a gilt seal; the walnut shows all round it."""
    P = Plate()
    ring(P, GOLD, 5.5, 1.5 if not bold else 2.0, 5)
    R = 27
    P.fill(GOLD, circle(*C, R))
    P.cut(circle(*C, R - (1.9 if not bold else 2.4)))
    if not bold:
        P.fill(GOLD, circle(*C, R - 3.2))
        P.cut(circle(*C, R - 3.9))
    sparrow(P, bold, C, 0.98)
    # A small leaf spray at each corner.
    for m in (lambda q: q, mirror):
        for f in (lambda q: q, flip):
            o = (11.5, 11.5)
            for a, L, w in ((45, 15, 4.6), (16, 11.5, 3.4), (74, 11.5, 3.4)):
                P.fill(GOLD, f(m(leaf(polar(o, 1, a), polar(o, L, a), w if not bold else w * 1.25, 0, 0.45))), rim=0.5)
    return P


def sparrow(P, bold, c, k):
    """A sparrow on a twig of bamboo, looking back over its wing. About 40 wide."""
    q = lambda pts: [(c[0] + (x - 50) * k, c[1] + (y - 50) * k) for x, y in pts]
    # The twig.
    P.stroke(GOLD, q(spline([(29, 66.5), (42, 63.8), (56, 64.6), (71, 60.6)])), [2.0, 2.2, 2.0, 1.5] if not bold else 2.6)
    for a, b, w, bend in (((69, 61), (74.5, 50.5), 4.2, 1.2), ((66, 62), (74, 66.4), 4.0, -1.0), ((32, 66), (26.6, 57.6), 4.2, -1.2), ((35, 65.4), (30.6, 73), 4.0, 1.0)):
        P.fill(GOLD, q(leaf(a, b, w if not bold else w * 1.2, bend)), rim=0.6)
    # The body: breast, belly, back and a tail that points down to the left.
    body = spline([(61.5, 36.5), (65.4, 42.5), (64.6, 50), (59.6, 57), (51, 61.4), (43.6, 61.6), (39.6, 57.6), (41.4, 50.4), (46.4, 43.6), (51.6, 38.4), (56.4, 35.6)], closed=True)
    P.fill(GOLD, q(body), rim=0.9)
    P.fill(GOLD, q([(43.6, 55.4), (30.8, 63.6), (27.6, 69.4), (31.2, 69.8), (35.2, 67.2), (36.8, 69.4), (41.2, 64.6), (47, 60.4)]), rim=0.7)
    # The head, turned back.
    P.fill(GOLD, q(circle(57.4, 33.6, 7.2, ry=6.7)), rim=0.9)
    P.fill(GOLD, q([(51.4, 31), (45.8, 33.2), (51.2, 35.6)]))
    if bold:
        P.cut(q(circle(55.2, 32.4, 1.5)))
        P.ridge(q(spline([(58, 43), (52, 49), (45, 53.6)])), 1.3)
        return
    P.cut(q(circle(54.6, 32.2, 1.25)))
    P.fill(GOLD, q(circle(54.6, 32.2, 0.55)))
    # Cap and cheek, as a house sparrow wears them.
    P.ridge(q(spline([(51.6, 29.6), (56, 29.8), (60.4, 32), (62.6, 36)])), 0.75)
    P.ridge(q(spline([(52.4, 36.6), (56, 36.8), (59.4, 38.8)])), 0.7)
    # The wing: shoulder, two bars and long flight feathers.
    wing = spline([(60.4, 42.4), (57.6, 48.6), (50.6, 54), (40.8, 60), (36.6, 62), (40.6, 54.6), (46, 47.6), (52.4, 42), (57.6, 40)], closed=True)
    P.ridge(q(wing), 0.9, True)
    for a, b, d in (((57.6, 43.4), (52.4, 47.6), (45.6, 51)), ((56.4, 46.6), (50.8, 50.6), (43.8, 54))):
        P.ridge(q(spline([a, b, d])), 0.7)
    for i in range(4):
        P.ridge(q(spline([(54.4 - i * 2.6, 48.4 + i * 1.2), (48 - i * 2, 53.4 + i * 0.9), (40.6 - i * 0.6, 58.4 + i * 0.9)])), 0.6)
    for i in range(3):
        P.ridge(q([(42.4 - i * 1.6, 58.4 + i * 1.6), (31.6 + i * 1.8, 66.4 + i * 1.0)]), 0.6)
    for i, (x, y) in enumerate(((61, 46.4), (60.8, 50.2), (57.8, 53.2), (54.6, 56.6), (50.4, 58.8))):
        P.ridge(q(arc((x, y), 1.8, 20, 150, 8)), 0.6)
    for x in (47.6, 51.2):
        P.stroke(GOLD, q([(x, 61), (x + 0.6, 64.6)]), 1.2)


def amethyst(bold):
    """A brilliant-cut stone set in gold: every facet enamelled in one of two purples."""
    P = Plate()
    ring(P, GOLD, 5.5, 1.5 if not bold else 2.0, 5)
    g = 0.7 if not bold else 1.0
    R = 31
    n = 8
    table = [polar(C, R * 0.42, i * 45 + 22.5) for i in range(n)]
    star = [polar(C, R * 0.6, i * 45) for i in range(n)]
    girdle = [polar(C, R * 0.97, i * 45 + 22.5) for i in range(n)]
    crown = [polar(C, R * 0.97, i * 45) for i in range(n)]
    P.fill(GOLD, circle(*C, R + 3.4))
    P.cut(circle(*C, R + 1.8))
    P.fill(THIRD, table)
    if not bold:
        # The light in the table: one half paler than the other.
        P.fill(FOURTH, [table[0], table[1], table[2], table[3], table[4]], rim=g)
        P.fill(THIRD, [table[4], table[5], table[6], table[7], table[0]], rim=g)
    for i in range(n):
        j = (i + 1) % n
        P.fill(FOURTH if i % 2 else THIRD, [table[i - 1], star[i], table[i]], rim=g)
        P.fill(THIRD if i % 2 else FOURTH, [star[i], girdle[i], table[i]], rim=g)
        P.fill(FOURTH if i % 2 else THIRD, [star[i], girdle[i - 1], table[i - 1]], rim=g)
        P.fill(THIRD if i % 2 else FOURTH, [star[i], girdle[i], crown[i]], rim=g)
        P.fill(FOURTH if i % 2 else THIRD, [star[i], crown[i], girdle[i - 1]], rim=g)
    # Claws, and rays to the frame.
    for i in range(n):
        a = i * 45 + 22.5
        P.fill(GOLD, circle(*polar(C, R + 2.4, a), 2.3))
    if not bold:
        for sx in (-1, 1):
            for sy in (-1, 1):
                o = (50 + sx * 38.5, C[1] + sy * 55)
                base = math.degrees(math.atan2(-sy, -sx))
                for i in range(-3, 4):
                    L = (20, 16.5, 13.5, 11)[abs(i)]
                    P.fill(TONE if i % 2 else THIRD, leaf(polar(o, 2, base + i * 13), polar(o, L, base + i * 13), 3.0, 0, 0.6))
                P.fill(GOLD, circle(*o, 1.6))
    else:
        for sx in (-1, 1):
            for sy in (-1, 1):
                o = (50 + sx * 36, C[1] + sy * 52)
                P.fill(THIRD, [(o[0], o[1] - 6), (o[0] + 6, o[1]), (o[0], o[1] + 6), (o[0] - 6, o[1])])
    return P


def gilt_porcelain(bold):
    """A gold trellis hung with small blossoms, and a spray of plum in an oval window."""
    P = Plate()
    ring(P, GOLD, 5.5, 1.4 if not bold else 1.9, 6)
    ins = 9
    s = 16.4
    w = 0.85 if not bold else 1.3
    inside = lambda x, y: ins < x < 100 - ins and ins < y < FH - ins
    for i in range(-10, 18):
        for sg in (1, -1):
            pts = [(50 + i * s + sg * t * 0.75, C[1] + t) for t in np.linspace(-70, 70, 400)]
            pts = [p for p in pts if inside(*p)]
            if len(pts) > 5:
                P.stroke(GOLD, [pts[0], pts[-1]], w)
    dy = s / 0.75 / 2
    for j in range(-7, 8):
        for i in range(-4, 5):
            x, y = 50 + i * s + (s / 2 if j % 2 else 0), C[1] + j * dy
            if not (ins + 2 < x < 98 - ins and ins + 2 < y < FH - ins - 2):
                continue
            P.cut(circle(x, y, 3.4 if not bold else 3.8))
            if bold:
                P.fill(GOLD, circle(x, y, 2.7))
                continue
            for k in range(5):
                P.fill(THIRD, circle(*polar((x, y), 1.75, k * 72 - 90), 1.2))
            P.fill(GOLD, circle(x, y, 0.85))
    ry, rx = 33, 24.5
    P.cut(circle(*C, rx + 2.2, ry=ry + 2.2))
    P.fill(GOLD, circle(*C, rx, ry=ry))
    P.cut(circle(*C, rx - (1.3 if not bold else 2.0), ry=ry - (1.3 if not bold else 2.0)))
    # The spray.
    P.stroke(GOLD, spline([(40, 92), (46, 82), (45, 70), (53, 60), (52, 48), (58, 40)]), [2.6, 2.2, 1.9, 1.6, 1.2, 0.8] if not bold else [3.4, 2.4])
    P.stroke(GOLD, spline([(45.4, 72), (38, 64), (36, 56)]), [1.7, 1.3, 0.8] if not bold else 1.8)
    P.stroke(GOLD, spline([(52.6, 61), (60, 60), (65, 54)]), [1.5, 1.2, 0.8] if not bold else 1.7)
    for x, y, r in ((52, 70, 6.2), (43.5, 51.5, 5.4), (60.4, 47, 4.8), (57.5, 82, 4.6)) if not bold else ((52, 71, 8), (43, 51, 7), (61, 47, 6)):
        for k in range(5):
            P.fill(THIRD, circle(*polar((x, y), r * 0.56, k * 72 - 90), r * 0.45), rim=0.5)
        P.cut(circle(x, y, r * 0.26))
        P.fill(GOLD, circle(x, y, r * 0.2))
        if not bold:
            for k in range(5):
                P.stroke(GOLD, [polar((x, y), r * 0.2, k * 72 - 54), polar((x, y), r * 0.52, k * 72 - 54)], 0.5)
    for x, y in ((36, 54.5), (65.6, 52.6), (58.6, 38.2), (41, 66)):
        P.fill(THIRD, circle(x, y, 1.9 if not bold else 2.6))
    return P


def bone_bamboo(bold):
    """A sprig of bamboo burnt into bamboo, tied round with cord at head and foot."""
    P = Plate()
    for y0 in (9.5, FH - 9.5 - 9):
        for i in range(3 if not bold else 2):
            y = y0 + i * (3.6 if not bold else 5)
            P.fill(TONE, [(4, y), (96, y), (96, y + 1.9), (4, y + 1.9)])
            if not bold:
                for j in range(24):
                    x = 5 + j * 4
                    P.ridge([(x, y + 2.1), (x + 1.6, y - 0.2)], 0.55)
    # Two stems with their joints.
    for x0, y0, x1, y1, w, n in ((41, 113, 46, 21, 5.4, 6), (61, 113, 57.4, 40, 3.7, 6)):
        seg = [(x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * i / n) for i in range(n + 1)]
        for a, b in zip(seg, seg[1:]):
            dx, dy = b[0] - a[0], b[1] - a[1]
            L = math.hypot(dx, dy)
            ux, uy = dx / L, dy / L
            g = 0.75 if not bold else 1.1
            p0, p1 = (a[0] + ux * g, a[1] + uy * g), (b[0] - ux * g, b[1] - uy * g)
            # Each length is a little waisted between its joints.
            left, right = [], []
            for t in np.linspace(0, 1, 9):
                hw = w / 2 * (1 - 0.2 * math.sin(math.pi * t))
                c = (p0[0] + (p1[0] - p0[0]) * t, p0[1] + (p1[1] - p0[1]) * t)
                left.append((c[0] - uy * hw, c[1] + ux * hw))
                right.append((c[0] + uy * hw, c[1] - ux * hw))
            P.fill(TONE, left + right[::-1])
            if not bold:
                P.ridge([(p0[0] + w * 0.16, p0[1]), (p1[0] + w * 0.16, p1[1])], 0.7)
    leaves = [((45.4, 34), (22, 47.5), 7.4, -2.4), ((45.4, 34), (30, 60), 7.0, 2.0), ((46, 24), (68.5, 26.5), 6.6, 1.8), ((46, 23), (28, 25.5), 6.4, -1.5), ((57.6, 47), (81, 56), 7.6, 2.2), ((57.8, 47), (76, 69), 7.0, -2.0), ((57.4, 41), (76.5, 38.5), 6.2, -1.4),
              ((43.4, 66), (20, 77), 7.2, -2.2), ((43.4, 66.4), (26, 90), 6.8, 2.0), ((59.4, 78), (82, 87), 7.0, 2.0), ((59.4, 78.4), (75, 99), 6.4, -1.8)]
    if bold:
        leaves = [leaves[i] for i in (0, 1, 2, 4, 5, 7, 8, 9)]
    for a, b, w, bend in leaves:
        P.fill(TONE, leaf(a, b, w if not bold else w * 1.25, bend), rim=0.85)
        if not bold:
            P.ridge([along(a, b, t, bend * 0.9) for t in np.linspace(0.12, 0.9, 12)], 0.55)
    return P


# ------------------------------------------------------------ gold: the dragon seal


def scroll_corner(P, ink, sx, sy, bold):
    """Filigree in one corner: a stem that curls at both ends, with leaves where it turns."""
    f = lambda q: [(x if sx > 0 else 100 - x, y if sy > 0 else FH - y) for x, y in q]
    w = 1.45 if not bold else 2.1
    stem = spline([(12.2, 27), (12.0, 18.5), (13.6, 13.6), (18.5, 12.0), (27, 12.2)])
    P.stroke(ink, f(stem), [w * 0.8, w, w * 1.25, w, w * 0.8])
    curl = spiral((27.2, 16.0), 0.5, 3.8, 90, 1.5, 60)[::-1]
    P.stroke(ink, f(curl), [w * 0.8, w * 0.7, w * 0.6])
    P.stroke(ink, f([(y, x) for x, y in curl]), [w * 0.8, w * 0.7, w * 0.6])
    for a, b, wd in (((15.6, 15.6), (24.4, 24.4), 4.4), ((19, 13.4), (24.6, 21), 2.4), ((13.4, 19), (21, 24.6), 2.4)):
        P.fill(ink, f(leaf(a, b, wd * (1.25 if bold else 1), 0, 0.45)), rim=0.5)
    if not bold:
        P.stroke(ink, f(spline([(31.4, 13.6), (35.5, 11.6), (39.6, 13.2)])), [w * 0.9, w * 0.7, w * 0.3])
        P.stroke(ink, f(spline([(13.6, 31.4), (11.6, 35.5), (13.2, 39.6)])), [w * 0.9, w * 0.7, w * 0.3])
        P.fill(ink, f(circle(42.4, 12.4, 0.9)))
        P.fill(ink, f(circle(12.4, 42.4, 0.9)))


def dragon(P, ink, c, bold):
    """A dragon curled into a roundel about 61 across, its head in the middle, after a pearl."""
    q = lambda pts: [(c[0] + x, c[1] + y) for x, y in pts]
    pt = lambda a, r: polar(c, r, a)
    way = spline([pt(a, r) for a, r in ((-14, 9), (6, 11.6), (32, 14.4), (62, 18.6), (95, 22.8), (130, 25.4), (165, 26.2), (200, 26.2), (235, 26), (270, 25.8), (305, 25.6), (335, 25.8), (360, 27), (380, 28.8))], n=16)
    wide = [6.6, 7.4, 8.4, 9.0, 9.2, 9.0, 8.4, 7.4, 6.2, 4.8, 3.2, 1.0]
    d = np.array(way)
    s = np.r_[0, np.cumsum(np.hypot(*np.diff(d, axis=0).T))]
    L = s[-1]
    def spot(at, off):
        """The place `at` along the body, `off` half widths towards the back (+) or the belly (-)."""
        x, y = np.interp(at, s, d[:, 0]), np.interp(at, s, d[:, 1])
        x2, y2 = np.interp(at + 0.3, s, d[:, 0]), np.interp(at + 0.3, s, d[:, 1])
        ln = math.hypot(x2 - x, y2 - y) + 1e-9
        hw = np.interp(at / L, np.linspace(0, 1, len(wide)), wide) / 2
        return (x + (y2 - y) / ln * hw * off, y - (x2 - x) / ln * hw * off)
    # The fin along the back.
    step = 2.6 if not bold else 5.2
    for i in range(3, int(L / step) - 2):
        a = i * step
        P.fill(ink, [spot(a, 0.9), spot(a + step * 0.95, 1.42 if not bold else 1.6), spot(a + step * 0.9, 0.9)])
    # Legs behind the body, each with four claws.
    for (x0, y0), (x1, y1), (x2, y2), spread in (((-9, 21), (-5.4, 15.6), (-10.6, 12.2), 200), ((-17, -16), (-12.6, -13.4), (-7.4, -14.6), -20), ((14, 21), (19.6, 15), (17, 9.6), -70), ((9, -23), (5.4, -18.2), (9.6, -15.6), 40)):
        P.stroke(ink, q(spline([(x0, y0), (x1, y1), (x2, y2)])), [5.0, 3.6, 2.6] if not bold else [5.4, 4.4, 3.6], rim=0.6)
        for k in (-57, -19, 19, 57) if not bold else (-40, 0, 40):
            a = spread + k
            tip = polar((x2, y2), 5.4, a)
            P.fill(ink, q(leaf((x2, y2), tip, 1.7 if not bold else 2.4, 0.5, 0.35)))
    P.fill(ink, ribbon(way, wide), rim=0.8 if not bold else 1.1)
    if not bold:
        belly = [spot(a, -0.42) for a in np.linspace(3, L - 12, 140)]
        P.ridge(belly, 0.55)
        for a in np.arange(4, L - 14, 2.3):
            P.ridge([spot(a, -0.46), spot(a + 0.5, -0.98)], 0.5)
        # Scales in rows, each row set between the two before it.
        for j, a in enumerate(np.arange(5, L - 13, 2.05)):
            for m in ((-0.12, 0.5) if j % 2 else (0.18, 0.78)):
                P.ridge([spot(a - 0.5, m - 0.27), spot(a + 0.75, m - 0.16), spot(a + 1.05, m), spot(a + 0.75, m + 0.16), spot(a - 0.5, m + 0.27)], 0.45)
    # Mane and horns behind the head.
    for a, b, w, bend in (((5, -5), (16.4, -9.6), 3.6, 1.6), ((6, -2.4), (18, -3.6), 3.8, 1.4), ((5.4, 1), (16.6, 2.6), 3.6, -0.6), ((4, 4.4), (12.4, 9.4), 3.4, -1.2), ((0, 6), (5.2, 13), 3.0, -1.2)):
        P.fill(ink, q(leaf(a, b, w if not bold else w * 1.2, bend, 0.35)), rim=0.6)
    for pts in ([(0.4, -7.2), (4.4, -11.6), (9.6, -13), (13.4, -16.8)], [(-2.6, -7.4), (-0.4, -12), (3, -14.2), (4.2, -18)]):
        P.stroke(ink, q(spline(pts)), [2.4, 2.0, 1.5, 0.5] if not bold else [2.8, 2.4, 1.2], rim=0.6)
    head = [(9.6, -4.6), (5, -7.2), (0.6, -8.6), (-2.6, -8.2), (-4.4, -6.2), (-7.6, -5.4), (-10.4, -6.6), (-13, -5.4), (-13.4, -3), (-11.8, -1.5), (-8, -0.9), (-4.8, 0.3), (-3.4, 1.9), (-5.6, 3), (-9.4, 2.6), (-11.4, 2.2), (-11.2, 4.4), (-8, 6), (-3.4, 6.6), (1.4, 6.4), (6.2, 5.4), (9.8, 3)]
    P.fill(ink, q(spline(head, closed=True, n=8)), rim=0.8 if not bold else 1.2)
    # Beard, whiskers.
    for a, b in (((-9.4, 5.2), (-12.8, 9.6)), ((-7, 6), (-8.8, 11)), ((-4.4, 6.4), (-4.4, 11.4))):
        P.fill(ink, q(leaf(a, b, 1.9 if not bold else 2.4, 0.6, 0.3)))
    P.stroke(ink, q(spline([(-12.4, -4.6), (-16, -8.4), (-19.4, -7.6), (-19.8, -4.4)])), [1.1, 0.9, 0.7, 0.4] if not bold else [1.5, 1.0])
    P.stroke(ink, q(spline([(-11.6, -1.4), (-15.4, 2.4), (-17.6, 7), (-15.4, 10.6)])), [1.1, 0.9, 0.7, 0.4] if not bold else [1.5, 1.0])
    # Eye, brow, nostril, cheek.
    P.cut(q(circle(-2.2, -4.5, 1.75 if not bold else 1.9, ry=1.35 if not bold else 1.7)))
    P.fill(ink, q(circle(-2.3, -4.5, 0.75)))
    if not bold:
        P.ridge(q(spline([(-5.2, -5.2), (-2.6, -6.9), (0.8, -6.6), (2.6, -5)])), 0.6)
        P.cut(q(circle(-11.6, -4.3, 0.7)))
        P.ridge(q(spline([(-9.6, -4.4), (-9.2, -2.8), (-10.4, -2)])), 0.5)
        P.ridge(q(spline([(-3.6, 1.6), (0, 1.2), (3, -1.4), (3.4, -4)])), 0.6)
        P.ridge(q(spline([(-2.6, 3.8), (1.4, 3.6), (5, 1.4)])), 0.55)
        for x in (-10, -8.2, -6.4):
            P.fill(ink, q([(x, -1.4), (x + 0.5, 0.3), (x + 1.1, -1.2)]))
        for x in (-9.8, -8, -6.2):
            P.fill(ink, q([(x, 2.9), (x + 0.5, 1.1), (x + 1.1, 2.9)]))
    # The pearl.
    P.fill(ink, q(circle(-17.1, -0.9, 2.3 if not bold else 2.6)), rim=0.7)
    if not bold:
        P.cut(q(circle(-17.8, -1.6, 0.6)))
        for a in (150, 200, 250):
            P.fill(ink, q(leaf(polar((-17.1, -0.9), 2.6, a), polar((-17.1, -0.9), 4.3, a + 14), 0.9)))


def royal_gold(bold):
    """The dragon seal, standing out of the gold, with filigree in the corners."""
    P = Plate()
    ring(P, GOLD, 5.5, 1.8 if not bold else 2.4, 5)
    if not bold:
        ring(P, GOLD, 8.6, 0.7, 3.4)
    line_ring(P, GOLD, circle(*C, 34.4, 120), 1.5 if not bold else 2.3)
    if not bold:
        for i in range(60):
            P.fill(GOLD, circle(*polar(C, 36.7, i * 6), 0.62))
        line_ring(P, GOLD, circle(*C, 32.2, 120), 0.6)
    dragon(P, GOLD, C, bold)
    for sx in (1, -1):
        for sy in (1, -1):
            scroll_corner(P, GOLD, sx, sy, bold)
    return P


# ------------------------------------------------------------ pictures that run along the wall


def shards(n, seed, count):
    """The edges of broken glass over a strip that repeats: pairs of points."""
    from scipy.spatial import Voronoi

    r = random.Random(seed)
    w = n * PITCH
    pts = [((i + 0.5 + r.uniform(-0.34, 0.34)) * w / count, FH * (0.27 if i % 2 else 0.73) + r.uniform(-24, 24)) for i in range(count)]
    every = [(x + o, y) for o in (-w, 0, w) for x, y in pts] + [(x + o, -y - 6) for o in (-w, 0, w) for x, y in pts] + [(x + o, 2 * FH - y + 6) for o in (-w, 0, w) for x, y in pts]
    v = Voronoi(every)
    out = []
    for a, b in v.ridge_vertices:
        if a < 0 or b < 0:
            continue
        p, q = v.vertices[a], v.vertices[b]
        edge = [abs(k[1] + 3) < 9 or abs(k[1] - FH - 3) < 9 for k in (p, q)]
        if 0 <= (p[0] + q[0]) / 2 < w and not all(edge) and (-8 < p[1] < FH + 8 or -8 < q[1] < FH + 8):
            out.append((tuple(p), tuple(q)))
    return out


def crack(p, q, r, rough=0.055):
    """A line that breaks its way from p to q."""
    pts = [p, q]
    for _ in range(4):
        out = [pts[0]]
        for a, b in zip(pts, pts[1:]):
            dx, dy = b[0] - a[0], b[1] - a[1]
            o = r.gauss(0, rough)
            out += [((a[0] + b[0]) / 2 - dy * o, (a[1] + b[1]) / 2 + dx * o), b]
        pts = out
    return pts


def obsidian(bold):
    """Kintsugi: glass that broke once and was mended with gold. The breaks run on from tile to tile."""
    P = Wide(RUN)
    r, fine = random.Random(11), random.Random(12)
    knots = {}
    for p, q in shards(RUN, 5, 13):
        w = r.choice((1.5, 1.9, 2.3))
        pts = crack(p, q, r)
        ws = [w * r.uniform(0.6, 1.35) for _ in range(9)]
        P.stroke(GOLD, pts, ws if not bold else [v * 1.25 for v in ws])
        for k in (p, q):
            knots.setdefault((round(k[0], 1), round(k[1], 1)), []).append(w)
        # Fine cracks that ran out before they reached another.
        if not bold and fine.random() < 0.75:
            i = fine.randrange(4, 12)
            a = math.atan2(q[1] - p[1], q[0] - p[0]) + fine.choice((-1, 1)) * fine.uniform(0.7, 1.3)
            L = fine.uniform(9, 22)
            P.stroke(GOLD, crack(pts[i], (pts[i][0] + L * math.cos(a), pts[i][1] + L * math.sin(a)), fine, 0.09), [1.0, 0.7, 0.2])
    for (x, y), ws in knots.items():
        # Gold pools where the breaks meet.
        m = max(ws) * (0.95 if not bold else 1.1)
        P.fill(GOLD, spline([polar((x, y), m * r.uniform(0.75, 1.5), a + r.uniform(-20, 20)) for a in range(0, 360, 72)], closed=True))
    return P


def box(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def rails(P, bold, ink=GOLD, inner=TONE):
    """The two lines that frame a picture above and below, from tile to tile. Nothing passes them."""
    for y0, y1 in ((-20, 6.6), (FH - 6.6, FH + 20)):
        P.cut(box(-20, y0, P.w + 20, y1))
    for y, o in ((6.6, 3.4), (FH - 6.6, -3.4)):
        wire(P, ink, [(-4, y), (P.w + 4, y)], 1.5 if not bold else 2.1)
        if not bold:
            wire(P, inner, [(-4, y + o), (P.w + 4, y + o)], 0.8)


def mid(k):
    return (k + 0.5) * PITCH


def tower(P, ink, x, base, w, h, kind, bold):
    x0, x1, top = x - w / 2, x + w / 2, base - h
    if kind == 'round':
        P.fill(ink, [(x0, base), (x0, top + w * 0.8), *arc((x, top + w * 0.8), w / 2, 180, 360, 16, w * 0.8), (x1, base)], rim=0.7)
    elif kind == 'step':
        P.fill(ink, [(x0, base), (x0, top + h * 0.3), (x0 + w * 0.17, top + h * 0.3), (x0 + w * 0.17, top + h * 0.14), (x0 + w * 0.34, top + h * 0.14), (x0 + w * 0.34, top), (x1 - w * 0.34, top), (x1 - w * 0.34, top + h * 0.14), (x1 - w * 0.17, top + h * 0.14), (x1 - w * 0.17, top + h * 0.3), (x1, top + h * 0.3), (x1, base)], rim=0.7)
        P.stroke(ink, [(x, top), (x, top - h * 0.16)], [1.0, 0.5] if not bold else 1.4)
    elif kind == 'brace':
        P.fill(ink, [(x0, base), (x0, top + h * 0.34), (x, top), (x1, top + h * 0.2), (x1, base)], rim=0.7)
        P.stroke(ink, [(x - w * 0.08, top + 1), (x - w * 0.08, top - h * 0.14)], [0.9, 0.5] if not bold else 1.4)
        P.stroke(ink, [(x + w * 0.1, top + 1), (x + w * 0.1, top - h * 0.1)], [0.9, 0.5] if not bold else 1.0)
    elif kind == 'slant':
        P.fill(ink, [(x0, base), (x0, top + w * 0.7), (x1, top), (x1, base)], rim=0.7)
    else:
        P.fill(ink, box(x0, top, x1, base), rim=0.7)
    if bold:
        return
    if kind == 'brace':
        y = base
        n = max(2, round(h * 0.66 / w))
        s = h * 0.66 / n
        for i in range(n):
            P.ridge([(x0, y), (x1, y - s)], 0.7)
            P.ridge([(x1, y), (x0, y - s)], 0.7)
            y -= s
        P.ridge([(x0, y), (x, y - s * 0.5), (x1, y)], 0.7)
    elif kind == 'ribs':
        n = max(2, round(w / 2.6))
        for i in range(1, n):
            P.ridge([(x0 + w * i / n, top + 2), (x0 + w * i / n, base)], 0.65)
    else:
        cols = max(2, round(w / 3.1))
        y = base - 2.4
        lim = top + (w * 0.8 if kind == 'round' else h * 0.33 if kind == 'step' else w * 0.75 if kind == 'slant' else 1.6)
        while y > lim:
            for i in range(cols):
                a = x0 + w * (i + 0.24) / cols
                P.cut(box(a, y - 1.5, a + w * 0.52 / cols, y))
            y -= 2.9


def swell(P, ink, y, a, step, w, phase=0.0, x0=None, x1=None):
    """A line of small waves, each with a crest that curls over."""
    x0, x1 = -step if x0 is None else x0, P.w + step if x1 is None else x1
    x = x0 + phase
    while x < x1:
        P.stroke(ink, spline([(x - step * 0.12, y), (x + step * 0.3, y - a * 0.24), (x + step * 0.6, y - a), (x + step * 0.84, y - a * 0.84), (x + step * 0.8, y - a * 0.46)]), [w * 0.5, w, w * 1.1, w * 0.8, w * 0.4])
        P.stroke(ink, spline([(x + step * 0.6, y - a * 0.5), (x + step * 0.7, y - a * 0.12), (x + step * 0.94, y)]), [w * 0.5, w * 0.8, w * 0.5])
        x += step


def junk(P, x, y, s, bold):
    q = lambda pts: at(pts, x, y, s)
    P.fill(GOLD, q(spline([(-19, -4.6), (-15.6, 4), (-8, 6), (8, 6), (15.6, 4.4), (20.6, -7.4)], n=6) + spline([(20.6, -7.4), (13, -3.2), (3, -1), (-9, -1.2), (-19, -4.6)], n=6)), rim=0.8)
    if not bold:
        P.ridge(q(spline([(-16.6, -0.6), (-6, 2), (8, 2), (17.4, -2)])), 0.7)
    for sail, n in (([(-3.6, -2.6), (-6.4, -17), (-3.2, -31), (8.2, -27), (12.2, -14), (9.6, -4)], 6), ([(-16.6, -5.6), (-17.8, -14), (-14.6, -21), (-8, -19), (-6.8, -11), (-7.6, -3.8)], 4), ([(14.2, -7), (13.8, -14), (15.4, -20.4), (20.4, -18), (22, -12), (21, -8.8)], 3)):
        P.fill(THIRD, q(spline(sail, closed=True, n=8)), rim=0.8)
        if bold:
            continue
        lo, hi = min(p[1] for p in sail), max(p[1] for p in sail)
        l, r = min(p[0] for p in sail), max(p[0] for p in sail)
        for i in range(1, n):
            v = hi + (lo - hi) * i / n
            P.ridge(q([(l - 1, v + 0.9), (r + 1, v - 1.3)]), 0.6)
    if not bold:
        P.stroke(GOLD, q([(2.2, -29), (2.6, -34.4)]), 0.9)
        P.fill(GOLD, q([(2.6, -34.6), (7.4, -33.4), (2.6, -32)]))


def hongkong(bold):
    """The harbour after dark: towers under the Peak, two junks, and waves along the quay."""
    P = Wide(RUN)
    r = random.Random(4)
    sea = 88
    # The moon and the hills behind.
    P.fill(FOURTH, circle(mid(2) + 20, 28, 8.4))
    hills = spline([(x, y) for x, y in ((-60, 66), (0, 58), (50, 47), (110, 55), (165, 44), (215, 38), (262, 47), (320, 58), (375, 50), (430, 41), (480, 47), (540, 60), (600, 54), (650, 60), (706, 58), (756, 47))], n=10)
    if not bold:
        P.fill(TONE, [(-60, sea), *hills, (756, sea)])
        # Lamps on the hillside.
        for _ in range(70):
            x = r.uniform(0, P.w)
            top = np.interp(x, [h[0] for h in hills], [h[1] for h in hills])
            y = r.uniform(top + 4, sea - 4)
            P.fill(GOLD, circle(x, y, 0.55))
    rows = {
        0: ((-41, 11, 26, 'grid'), (-28, 12, 38, 'step'), (-13, 13, 30, 'ribs'), (3, 12, 52, 'round'), (18, 13, 33, 'grid'), (33, 12, 42, 'slant'), (47, 11, 25, 'ribs')),
        1: ((-43, 12, 34, 'grid'), (-29, 11, 22, 'ribs'), (-14, 15, 56, 'brace'), (3, 13, 36, 'grid'), (17, 12, 45, 'step'), (32, 13, 27, 'ribs'), (47, 12, 37, 'round')),
        2: ((-42, 11, 24, 'ribs'), (-29, 12, 31, 'grid'), (-15, 11, 20, 'slant'), (-2, 13, 28, 'grid'), (13, 11, 22, 'ribs'), (27, 13, 34, 'grid'), (43, 12, 26, 'step')),
        3: ((-42, 13, 40, 'round'), (-26, 13, 29, 'grid'), (-11, 12, 47, 'step'), (5, 15, 34, 'ribs'), (21, 12, 58, 'round'), (35, 11, 30, 'grid'), (48, 11, 38, 'slant')),
        4: ((-43, 12, 28, 'ribs'), (-28, 13, 44, 'grid'), (-12, 13, 33, 'slant'), (4, 14, 50, 'brace'), (20, 12, 30, 'grid'), (34, 12, 40, 'step'), (48, 12, 24, 'ribs')),
        5: ((-42, 12, 35, 'grid'), (-28, 12, 25, 'ribs'), (-14, 13, 41, 'round'), (2, 13, 28, 'grid'), (17, 12, 36, 'slant'), (31, 13, 23, 'ribs'), (46, 13, 32, 'grid')),
    }
    for k, ts in rows.items():
        for i, (x, w, h, kind) in enumerate(ts):
            tower(P, GOLD, mid(k) + x, sea, w, h * 0.98, kind, bold)
    wire(P, GOLD, [(-4, sea + 0.4), (P.w + 4, sea + 0.4)], 1.6)
    # Lights on the water, then the waves.
    if not bold:
        for k in range(6):
            for x in range(-46, 50, 8):
                for j in range(3):
                    if r.random() < 0.62:
                        y = sea + 4 + j * 3.4
                        a = mid(k) + x + r.uniform(-2, 2)
                        P.stroke(THIRD if r.random() < 0.4 else GOLD, [(a - 2.6 + j * 0.6, y), (a + 2.6 - j * 0.6, y)], 0.8)
    for y, a, st, w, ph, ink in ((107, 4.4, 14.7, 1.3, 2, GOLD), (114.4, 5.0, 14.7, 1.4, 9.4, GOLD), (122, 5.4, 14.7, 1.5, 3.6, GOLD)) if not bold else ((110, 6, 23.53, 2.0, 2, GOLD), (121, 6.4, 23.53, 2.2, 13, GOLD)):
        swell(P, ink, y, a, st, w, ph)
    for k, x, y, s in ((1, 4, 110.5, 1.0), (4, -10, 111.5, 0.94)):
        hull = at([(-22, -6), (22, -9), (18, 8), (-17, 8)], mid(k) + x, y, s)
        P.cut(hull)
        junk(P, mid(k) + x, y, s, bold)
        swell(P, GOLD, y + 11.4, 4.6, 12, 1.3 if not bold else 2, 0, mid(k) + x - 24, mid(k) + x + 20)
    rails(P, bold)
    return P


MAPLE = [(-90, 1.0), (-73, 0.62), (-66, 0.66), (-57, 0.36), (-44, 0.78), (-38, 0.94), (-28, 0.66), (-19, 0.62), (-12, 0.36), (0, 0.66), (8, 0.74), (16, 0.48), (30, 0.3), (46, 0.42), (62, 0.2), (84, 0.16)]


def maple(P, ink, x, y, s, deg, bold):
    """A Japanese maple leaf, `s` from its foot to its tip."""
    half_ = [polar((0, 0), v * (1 if not bold else 0.98), a) for a, v in MAPLE]
    pts = half_ + [(-a, b) for a, b in half_[::-1]]
    P.fill(ink, at(pts, x, y, s, deg), rim=0.7 if not bold else 1.0)
    P.stroke(ink, at([(0, 0.12), (0.05, 0.36), (0.14, 0.56)], x, y, s, deg), [1.0, 0.7] if not bold else 1.6)
    if not bold and s > 8:
        for a, v in ((-90, 0.8), (-38, 0.72), (-142, 0.72), (8, 0.5), (172, 0.5)):
            P.ridge(at([(0, 0.06), polar((0, 0.06), v, a)], x, y, s, deg), 0.5)


def haze(P, ink, x, y, L, w, bold):
    """A band of mist with round ends, as on a folding screen, and a shorter one over it."""
    lines = [((x, y), (x + L, y))] + ([] if bold else [((x + L * 0.22, y - w * 1.45), (x + L * 0.66, y - w * 1.45))])
    for q in lines:
        for im in P.im.values():
            P._path(im, q, w + 2.4, 0)
    for q in lines:
        wire(P, ink, q, w)
    if not bold:
        P.fill(ink, box(x + L * 0.3, y - w * 1.2, x + L * 0.58, y - w * 0.2))


def tokyo(bold):
    """Maple branches across the moon, Fuji far off, and bands of mist."""
    P = Wide(RUN)
    r = random.Random(3)
    # The moon stands behind the branch.
    mx, my = mid(1) + 4, 50
    P.fill(FOURTH, circle(mx, my, 24.5, 110))
    # Fuji.
    fx, fy = mid(4) - 6, 108
    slope = spline([(-74, 0), (-46, -12), (-25, -31), (-9, -51), (-5, -53.4), (0, -52), (5, -53.6), (9, -51), (25, -31), (46, -12), (74, 0)], n=10)
    P.fill(TONE, [(fx + x, fy + y) for x, y in slope])
    snow = [(x, y) for x, y in slope if y < -31]
    P.fill(FOURTH, [(fx + x, fy + y) for x, y in snow] + [(fx + x, fy + y) for x, y in ((20, -29), (16, -34), (11.5, -26), (7, -34), (2, -23.6), (-3, -33), (-8, -25), (-12.4, -34), (-17, -28.5), (-21, -31.6))], rim=0.8)
    if bold:
        line = [(fx + x, fy + y) for x, y in slope]
        wire(P, GOLD, line, 1.8)
    else:
        wire(P, GOLD, [(fx + x, fy + y) for x, y in slope], 1.0)
    # Mist, also where the mountain ends, and small waves.
    P.cut(box(fx - 90, 106, fx + 90, FH))
    for x, y, L in ((mid(0) - 30, 112, 74), (mid(1) + 34, 101, 58), (mid(2) + 28, 113, 84), (fx - 78, 106.4, 96), (fx - 6, 111, 104), (mid(5) + 24, 101, 66)):
        haze(P, GOLD, x, y, L, 3.0 if not bold else 3.6, bold)
    if not bold:
        for j, y in enumerate((119.5, 122.8)):
            swell(P, TONE, y, 2.6, 9.41, 0.8, j * 4.7)
    # Branches, drawn as one growth that leans over the whole wall.
    boughs = [
        [(-8, 22), (30, 31), (72, 27), (118, 38), (164, 33), (206, 45), (238, 43)],
        [(118, 38), (140, 52), (170, 58), (192, 70)],
        [(72, 27), (92, 44), (104, 62)],
        [(318, 0), (340, 18), (372, 27), (412, 24), (448, 35), (478, 33)],
        [(372, 27), (386, 42), (384, 58)],
        [(533, 0), (554, 18), (584, 27), (624, 25), (664, 36), (698, 22)],
        [(624, 25), (640, 43), (664, 55), (676, 72)],
        [(584, 27), (574, 44), (556, 55)],
    ]
    for i, b in enumerate(boughs):
        w = 3.0 if i in (0, 3, 5) else 1.8
        P.stroke(GOLD, spline(b), [w, w * 0.9, w * 0.7, w * 0.35] if not bold else [w * 1.25, w * 0.8], rim=0.8)
    leaves = [(22, 44, 15, 20), (46, 22, 13, -30), (62, 46, 17, 160), (92, 62, 15, 190), (106, 26, 12, 10), (128, 58, 16, 200), (152, 44, 13, 30), (176, 68, 17, 170), (196, 50, 14, -20), (206, 82, 14, 150), (222, 40, 16, 200), (244, 54, 13, 60), (140, 24, 12, -10),
              (346, 30, 15, 200), (366, 44, 13, 170), (390, 70, 17, 185), (404, 40, 14, 20), (430, 24, 13, -20), (440, 50, 16, 190), (470, 44, 14, 160), (484, 26, 12, 40),
              (552, 28, 14, 200), (566, 62, 16, 170), (590, 42, 14, 10), (606, 20, 12, -25), (634, 58, 15, 195), (652, 24, 13, 20), (668, 82, 17, 180), (682, 48, 15, 160), (12, 66, 11, 60)]
    # Leaves let go, over the empty parts.
    leaves += [(272, 88, 12, 35), (300, 62, 11, 130), (318, 92, 12, -50), (286, 30, 10, 15), (30, 92, 12, -30), (500, 40, 10, 200), (228, 92, 10, 10), (640, 96, 11, 45)]
    for i, (x, y, s, d) in enumerate(leaves):
        maple(P, GOLD if i % 5 == 2 else THIRD, x, y, s * (1.04 if not bold else 1.18), d, bold)
    rails(P, bold)
    return P


def camel(P, ink, x, y, s, bold, rider=True):
    """A camel that walks to the left, its feet at (x, y)."""
    q = lambda pts: at(pts, x, y, s)
    k = s * (1 if not bold else 1.25)
    for leg in ([(-4.4, -9), (-5.2, -4.6), (-6.4, 0)], [(-2.6, -9), (-2.0, -4.6), (-2.4, 0)], [(5.2, -9.6), (6.2, -5), (5.2, 0)], [(6.4, -9.6), (8.6, -5.2), (9.0, 0)]):
        P.stroke(ink, q(spline(leg)), [2.6 * k, 1.5 * k, 1.1 * k])
    P.fill(ink, q(spline([(-7, -11.4), (-5.2, -14.4), (-1.8, -15.2), (0.2, -19.4), (2.4, -20.2), (4.4, -17.6), (6.2, -14.4), (8.4, -12.6), (8.2, -8.8), (4, -7.4), (-1, -7), (-5.4, -8)], closed=True)), rim=0.6 * s)
    P.stroke(ink, q(spline([(-5, -11), (-9, -10.6), (-11.6, -14.4), (-12, -19)])), [4.6 * k, 3.0 * k, 2.3 * k, 2.4 * k])
    P.fill(ink, q(spline([(-10.6, -20.8), (-12.6, -21), (-16.4, -18.6), (-16.2, -17), (-12.6, -17), (-10.4, -18.4)], closed=True)))
    P.stroke(ink, q(spline([(8.2, -12), (9.6, -9), (9.4, -6.4)])), [0.9 * k, 0.6 * k])
    if rider:
        P.fill(THIRD, q(spline([(-3.2, -14.6), (-2.0, -20.4), (0.2, -23.6), (3.2, -22.4), (5, -17), (5.6, -13.4), (1.2, -12.6)], closed=True)), rim=0.7 * s)
        # A head in its scarf, looking ahead.
        P.fill(FOURTH, q(spline([(-1.6, -25.6), (-0.6, -28.2), (1.8, -28.4), (3.0, -26.2), (4.2, -22.2), (1.6, -22.8), (-0.4, -23.8)], closed=True)), rim=0.45 * s)
    elif not bold:
        P.fill(THIRD, q([(-1.4, -18.4), (5, -18.4), (6.8, -11), (-3, -11)]), rim=0.7 * s)


def palm(P, ink, x, y, h, bold, lean=3.0):
    top = (x + lean, y - h)
    P.stroke(ink, spline([(x, y), (x + lean * 0.2, y - h * 0.5), top]), [2.6, 1.8, 1.5] if not bold else [3, 2.4])
    if not bold:
        for i in range(1, int(h / 3)):
            t = i * 3 / h
            c = (x + lean * t * t, y - h * t)
            P.ridge([(c[0] - 1.6, c[1] + 0.5), (c[0] + 1.6, c[1] - 0.5)], 0.45)
    for a, L, b in ((-168, 15, 3.4), (-140, 16, 3.2), (-112, 14, 2.2), (-68, 14, -2.2), (-40, 16, -3.2), (-12, 15, -3.4), (18, 12, -3), (162, 12, 3)) if not bold else ((-160, 15, 3.4), (-115, 15, 2.4), (-65, 15, -2.4), (-20, 15, -3.4)):
        P.fill(ink, leaf(top, polar(top, L, a), 3.4 if not bold else 4.6, b, 0.4), rim=0.4)
    if not bold:
        for a in (30, 90, 150):
            P.fill(ink, circle(*polar(top, 2.2, a), 1.1))


def wind_tower(P, ink, x, base, w, h, bold):
    """A house with a tower that catches the wind, as on the Creek."""
    top = base - h
    P.fill(ink, box(x - w / 2, top, x + w / 2, base), rim=0.8)
    n = max(2, round(w / 4.6))
    # Crenels, and the long slots the wind goes in by.
    for i in range(n):
        a = x - w / 2 + w * (i + 0.5) / n
        P.fill(ink, [(a - w * 0.3 / n, top), (a, top - 2.6), (a + w * 0.3 / n, top)])
        P.cut([*arc((a, top + 5), w * 0.27 / n, 180, 360, 8), (a + w * 0.27 / n, top + h * 0.42), (a - w * 0.27 / n, top + h * 0.42)])
    if not bold:
        P.ridge([(x - w / 2, top + h * 0.5), (x + w / 2, top + h * 0.5)], 0.8)
        for i in range(n):
            a = x - w / 2 + w * (i + 0.5) / n
            P.cut(box(a - 0.8, top + h * 0.64, a + 0.8, top + h * 0.74))
        for y in (top + h * 0.46, top + h * 0.56):
            P.stroke(ink, [(x - w / 2 - 2.2, y), (x + w / 2 + 2.2, y)], 0.7)


def dubai(bold):
    """A caravan over the dunes towards the wind towers, and the new city behind."""
    P = Wide(RUN)
    r = random.Random(8)
    # Crescent and stars.
    c = (mid(2) + 6, 31)
    P.fill(FOURTH, circle(*c, 10.6))
    P.cut(circle(c[0] + 5, c[1] - 2.4, 9.2))
    for _ in range(26 if not bold else 12):
        x, y = r.uniform(0, P.w), r.uniform(13, 44)
        if math.dist((x, y), c) < 17:
            continue
        s = r.uniform(1.0, 2.0) * (1 if not bold else 1.4)
        P.fill(FOURTH, [polar((x, y), s if i % 2 == 0 else s * 0.34, i * 45 - 90) for i in range(8)])
    # The new city, thin and far.
    base = 84
    for x, w, h, kind in ((-40, 6, 26, 'ribs'), (-31, 7, 34, 'slant'), (-21, 6, 22, 'ribs'), (-11, 7, 30, 'step'), (16, 7, 28, 'round'), (26, 6, 37, 'ribs'), (35, 7, 24, 'slant'), (44, 6, 31, 'step')):
        tower(P, GOLD, mid(4) + x, base, w, h, kind if not bold else 'plain', True)
    b = mid(4) + 2.4
    for i, (w, h) in enumerate(((11, 24), (8.4, 38), (6, 50), (3.8, 60), (1.8, 68))):
        P.fill(GOLD, box(b - w / 2, base - h, b + w / 2, base), rim=0.5 if i == 0 else 0)
    if not bold:
        for i, (x, h) in enumerate(((-2.8, 36), (0, 58), (2.8, 36))):
            P.ridge([(b + x, base), (b + x, base - h)], 0.55)
    # Wind towers by the water, with palms.
    for x, w, h in ((-34, 17, 40), (-13, 15, 28), (8, 20, 48), (30, 15, 32)):
        wind_tower(P, GOLD, mid(3) + x, 88, w, h, bold)
    palm(P, GOLD, mid(3) + 44, 90, 38, bold, 3)
    palm(P, GOLD, mid(5) + 24, 96, 50, bold, -5)
    palm(P, GOLD, mid(5) + 38, 94, 36, bold, 4)
    palm(P, GOLD, mid(5) - 34, 92, 30, bold, 3)
    # Dunes, one before the other, combed by the wind.
    dunes = [
        [(0, 88), (60, 80), (120, 87), (190, 79), (250, 86), (320, 90), (400, 86), (470, 85), (540, 90), (620, 84), (706, 88)],
        [(0, 101), (70, 104), (140, 95), (215, 103), (285, 98), (360, 104), (440, 96), (520, 104), (600, 98), (660, 104), (706, 101)],
        [(0, 118), (80, 109), (160, 117), (240, 110), (330, 118), (410, 110), (500, 117), (580, 110), (650, 117), (706, 118)],
    ]
    for j, d in enumerate(dunes):
        # Joined end to end so that the line runs on without a corner.
        k = [(x - P.w, y) for x, y in d[-4:-1]] + d[:-1] + [(x + P.w, y) for x, y in d[:4]]
        line = [p for p in spline(k, n=16) if -12 < p[0] < P.w + 12]
        if j == 0:
            sand = lambda x, line=line: np.interp(x, [p[0] for p in line], [p[1] for p in line])
        P.cut(line + [(P.w + 12, FH + 2), (-12, FH + 2)])
        wire(P, GOLD, line, 1.5 if not bold else 2.2)
        if bold:
            continue
        for m in range(1, 4 if j < 2 else 5):
            P.stroke(TONE, [(x, y + m * 3.4 + 1.1 * math.sin(x * 2 * math.pi / P.w * 24 + m * 1.3 + j)) for x, y in line], 0.95)
    # The caravan.
    for k, x, ride in ((0, -19, True), (0, 25, False), (1, -19, True), (1, 25, True)):
        camel(P, GOLD, mid(k) + x, sand(mid(k) + x) + 0.2, 1.24, bold, ride)
    rails(P, bold)
    return P


def lantern(P, x, y, s, bold, long=False):
    """A paper lantern that hangs from (x, y)."""
    q = lambda pts: at(pts, x, y, s)
    ry = 0.78 if not long else 1.25
    cy = 0.42 + ry
    P.stroke(GOLD, q([(0, 0), (0, 0.4)]), 0.8 if not bold else 1.2)
    P.fill(FOURTH, q(circle(0, cy, 1.0 if not long else 0.78, ry=ry)), rim=0.7)
    for e in (-1, 1):
        P.fill(GOLD, q(box(-0.46, cy + e * ry - 0.13, 0.46, cy + e * ry + 0.13)))
    if not bold:
        for k in (-0.62, -0.24, 0.24, 0.62):
            w = 1.0 if not long else 0.78
            P.ridge(q([(k * w * math.cos(t) * 1.0, cy + ry * 0.9 * math.sin(t)) for t in np.linspace(-1.45, 1.45, 16)]), 0.6)
        for dx in (-0.2, 0, 0.2):
            P.stroke(GOLD, q([(dx, cy + ry + 0.12), (dx * 1.5, cy + ry + 0.86)]), 0.7)
    else:
        P.stroke(GOLD, q([(0, cy + ry + 0.1), (0, cy + ry + 0.8)]), 1.8)


def eaves(P, ink, x, y, w, h, up, bold, ribs=15):
    """A roof with swallowtail ends: `w` wide at the ridge, `h` high, its ends flung up by `up`."""
    ridge = spline([(-w / 2 - 5, -h - up), (-w / 2 + 3, -h - up * 0.3), (-w / 4, -h + 0.4), (0, -h + 0.9), (w / 4, -h + 0.4), (w / 2 - 3, -h - up * 0.3), (w / 2 + 5, -h - up)], n=8)
    foot = spline([(-w / 2 - 11, -up * 0.75), (-w / 2, -0.4), (-w / 4, 0.8), (0, 1.0), (w / 4, 0.8), (w / 2, -0.4), (w / 2 + 11, -up * 0.75)], n=8)
    q = lambda pts: [(x + a, y + b) for a, b in pts]
    P.fill(ink, q([p for p in ridge if abs(p[0]) <= w / 2] + [p for p in foot[::-1]]), rim=0.9)
    P.stroke(ink, q(ridge), [1.0, 2.6, 2.4, 2.4, 2.6, 1.0] if not bold else [1.6, 3.0, 3.0, 1.6], rim=0.7)
    if not bold:
        for i in range(1, ribs):
            t = i / ribs - 0.5
            P.ridge(q([(t * w * 0.98, -h + 2.4), (t * (w + 15), 0.6)]), 0.6)
        P.ridge(q([(a, b - 1.8) for a, b in foot[4:-4]]), 0.55)


def taipei(bold):
    """The lantern market: a temple with swallowtail roofs, lanterns on their strings, and the tall tower."""
    P = Wide(RUN)
    r = random.Random(6)
    ground = 113
    # The tower with its eight flared storeys.
    tx = mid(4) - 4
    y = ground
    P.fill(GOLD, [(tx - 13, y), (tx - 9.4, y - 21), (tx + 9.4, y - 21), (tx + 13, y)], rim=0.8)
    if not bold:
        for i in range(1, 6):
            P.ridge([(tx - 13, ground - i * 3.5), (tx + 13, ground - i * 3.5)], 0.6)
    y -= 21.8
    for i in range(8):
        w = 7.4 - i * 0.12
        P.fill(GOLD, [(tx - w * 0.78, y), (tx - w * 1.14, y - 5.4), (tx + w * 1.14, y - 5.4), (tx + w * 0.78, y)], rim=0.5)
        if not bold:
            for x in (-3.6, 0, 3.6):
                P.ridge([(tx + x * 0.86, y), (tx + x * 1.16, y - 5.4)], 0.5)
        y -= 6.1
    P.fill(GOLD, box(tx - 4, y - 3.6, tx + 4, y), rim=0.4)
    P.fill(GOLD, box(tx - 2.4, y - 7, tx + 2.4, y - 3.6))
    P.stroke(GOLD, [(tx, y - 6), (tx, y - 15)], [1.4, 0.6] if not bold else 1.8)
    # The temple.
    cx = mid(1)
    for x in (-34, -20.4, -6.8, 6.8, 20.4, 34):
        P.fill(GOLD, box(cx + x - 1.6, 84, cx + x + 1.6, ground))
    if not bold:
        for x in (-27.2, -13.6, 0, 13.6, 27.2):
            w = 4.3
            P.fill(THIRD, box(cx + x - w, 90, cx + x + w, ground - 1), rim=0.6)
            for i in (-0.5, 0.5):
                P.ridge([(cx + x + i * 2.9, 90), (cx + x + i * 2.9, ground - 1)], 0.6)
            P.ridge([(cx + x - w, 101), (cx + x + w, 101)], 0.6)
        P.fill(GOLD, box(cx - 37.4, 84.4, cx + 37.4, 87.4))
    P.fill(GOLD, box(cx - 41, ground, cx + 41, ground + 2.6), rim=0.6)
    eaves(P, GOLD, cx, 82, 62, 16, 7.6, bold, 17)
    P.fill(GOLD, box(cx - 20, 58.4, cx + 20, 62.6))
    eaves(P, GOLD, cx, 58, 35, 12, 6.6, bold, 11)
    P.fill(THIRD, circle(cx, 41, 3.0 if not bold else 3.8), rim=0.6)
    # Lanterns on three strings, slack between their poles.
    sag = lambda x, x0, x1, y0, d: y0 + d * 4 * ((x - x0) / (x1 - x0)) * (1 - (x - x0) / (x1 - x0))
    for x0, x1, y0, d, n, s in ((mid(1) + 44, mid(4) - 16, 3, 24, 10, 6.6), (mid(4) + 10, P.w + mid(0) + 66, 3, 25, 11, 6.6), (mid(2) - 59, mid(3) + 58, 49, 10, 7, 5.4), (mid(4) + 58, mid(5) + 58, 50, 9, 4, 5.4)):
        wire(P, GOLD, [(x, sag(x, x0, x1, y0, d)) for x in np.linspace(x0, x1, 60)], 0.9 if not bold else 1.4)
        for i in range(n):
            x = x0 + (x1 - x0) * (i + 0.5) / n
            lantern(P, x, sag(x, x0, x1, y0, d), s * (1 if not bold else 1.1), bold, i % 3 == 1)
    # Stalls under their awnings along the ground.
    for k, xs in ((0, (-22, 22)), (2, (-24, 20)), (3, (-22, 22)), (5, (-22, 22))):
        for x in xs:
            a = mid(k) + x
            P.fill(GOLD, [(a - 15, 91), (a + 15, 91), (a + 18.5, 99), (a - 18.5, 99)], rim=0.7)
            for i in range(6):
                p0, p1 = a - 18.5 + i * 37 / 6, a - 18.5 + (i + 1) * 37 / 6
                P.fill(GOLD if i % 2 else THIRD, [(a - 15 + i * 5, 91), (a - 10 + i * 5, 91), (p1, 99), *arc(((p0 + p1) / 2, 99), 37 / 12, 0, 180, 8, 2.2), (p0, 99)], rim=0.35 if not bold else 0.6)
            for x1 in (-14.6, 14.6):
                P.fill(GOLD, box(a + x1 - 0.8, 101, a + x1 + 0.8, ground))
            P.fill(GOLD, box(a - 15, 106.6, a + 15, ground), rim=0.4)
            if not bold:
                for i in range(5):
                    P.fill(FOURTH, circle(a - 9 + i * 4.5, 104.6, 1.6))
                P.ridge([(a - 15, 109.4), (a + 15, 109.4)], 0.6)
    wire(P, GOLD, [(-4, ground + 1.2), (P.w + 4, ground + 1.2)], 1.6)
    if not bold:
        # Clouds under the ground line, and sparks above.
        for i in range(24):
            x = (i + 0.5) * P.w / 24
            cloud(P, TONE, x - 5, 119.6, 8.2, 1.0, 0, i % 2 == 0)
        for x, y in ((mid(0) - 6, 62), (mid(4) + 32, 82), (mid(4) - 32, 62)):
            for a in range(0, 360, 30):
                P.stroke(GOLD, [polar((x, y), 3.2, a), polar((x, y), 8.4 if a % 60 else 6, a)], [0.9, 0.4])
    rails(P, bold)
    return P


def orchid(P, x, y, s, deg, bold):
    """An orchid flower: three narrow petals behind, two broad ones, and the lip."""
    q = lambda pts: at(pts, x, y, s, deg)
    for a in (-90, 40, 140):
        P.fill(THIRD, q(leaf((0, 0), polar((0, 0), 1.0, a), 0.62, 0, 0.6)), rim=0.6)
    for a in (-22, -158):
        c = polar((0, 0), 0.56, a)
        P.fill(THIRD, q(circle(c[0], c[1], 0.5, 40, 0.44, math.radians(a))), rim=0.7)
        if not bold:
            for d in (-13, 0, 13):
                P.ridge(q([polar((0, 0), 0.32, a + d * 0.6), polar((0, 0), 0.84, a + d)]), 0.5)
    P.fill(GOLD, q(spline([(-0.16, -0.06), (0.16, -0.06), (0.34, 0.24), (0.14, 0.32), (0, 0.6), (-0.14, 0.32), (-0.34, 0.24)], closed=True, n=6)), rim=0.6)
    P.fill(FOURTH, q(circle(0, -0.04, 0.13)), rim=0.4)


def supertree(P, x, base, h, s, bold):
    """A steel tree of the Gardens: a trunk that opens into a wide crown."""
    top = base - h
    trunk = [(x - 3.4 * s, base), (x - 2.0 * s, base - h * 0.4), (x - 2.2 * s, base - h * 0.7), (x - 6.4 * s, top + 6 * s), (x - 15 * s, top)]
    P.fill(GOLD, spline(trunk, n=10) + spline(mirror(trunk, x)[::-1], n=10), rim=0.7)
    P.stroke(GOLD, spline([(x - 21 * s, top - 4.4 * s), (x - 10 * s, top - 1.2 * s), (x, top - 0.4 * s), (x + 10 * s, top - 1.2 * s), (x + 21 * s, top - 4.4 * s)]), [0.9, 1.5, 1.5, 1.5, 0.9] if not bold else 2.2)
    n = 13 if not bold else 7
    for i in range(n):
        t = i / (n - 1) * 2 - 1
        a = (x + t * 3.4 * s, top + 12 * s)
        b = (x + t * 21 * s, top - 4.4 * s - 6.5 * s * (1 - t * t) ** 0.5)
        P.stroke(GOLD, [a, ((a[0] + b[0]) / 2 + t * 1.5, (a[1] + b[1]) / 2 + 1.5), b], [0.6, 0.9, 0.7] if not bold else 1.5)
        P.fill(FOURTH, circle(*b, 1.15 if not bold else 1.7))
    if not bold:
        for k in range(1, 9):
            y = base - h * 0.085 * k
            P.ridge([(x - 4 * s, y + 1.4), (x + 4 * s, y - 1.4)], 0.55)
            P.ridge([(x - 4 * s, y - 1.4), (x + 4 * s, y + 1.4)], 0.55)
        for j, f in ((1, 0.55), (2, 0.8)):
            P.stroke(GOLD, [(x + t * 21 * s * f, top - 4.4 * s * f - 6.5 * s * f * (1 - t * t) ** 0.5 + (1 - f) * 8 * s) for t in np.linspace(-0.96, 0.96, 24)], 0.6)


def shophouse(P, x, base, w, h, ink, bold):
    """The front of an old shophouse: shutters over an arched walkway, under a curly gable."""
    top = base - h
    P.fill(ink, box(x - w / 2, top, x + w / 2, base), rim=0.9)
    P.fill(ink, spline([(x - w / 2, top + 0.4), (x - w * 0.34, top - 3.4), (x - w * 0.16, top - 3.8), (x, top - 8), (x + w * 0.16, top - 3.8), (x + w * 0.34, top - 3.4), (x + w / 2, top + 0.4)], n=6), rim=0.6)
    P.cut([*arc((x, base - 9), w * 0.33, 180, 360, 16), (x + w * 0.33, base), (x - w * 0.33, base)])
    P.fill(FOURTH, circle(x, top - 1.6, 1.3 if not bold else 1.8), rim=0.4)
    rows = 2 if h > 36 else 1
    for j in range(rows):
        y = top + 5 + j * (h - 22) / rows
        hh = (h - 26) / rows
        for i in (-1, 0, 1):
            a = x + i * w * 0.3
            o = w * 0.105
            P.cut([*arc((a, y + o), o, 180, 360, 10), (a + o, y + hh), (a - o, y + hh)])
            if not bold:
                for m in range(1, int((hh - o) / 1.7)):
                    P.stroke(THIRD, [(a - o * 0.62, y + o + m * 1.7), (a + o * 0.62, y + o + m * 1.7)], 0.7)
    if not bold:
        P.ridge([(x - w / 2, base - 15.4), (x + w / 2, base - 15.4)], 0.7)
        P.fill(THIRD, box(x - w * 0.2, base - 9, x + w * 0.2, base), rim=0.4)
        P.ridge([(x, base - 9), (x, base)], 0.6)


def singapore(bold):
    """Garden City: shophouses, the steel trees of the Gardens, and orchids over both."""
    P = Wide(RUN)
    r = random.Random(2)
    base = 112
    # The far shore: towers with a ship across their tops.
    for x in (-24, 0, 24):
        a = mid(3) + x
        P.fill(GOLD, [(a - 6.6, base), (a - 3.6, 58), (a + 3.6, 58), (a + 6.6, base)], rim=0.6)
        if not bold:
            for i in range(10):
                P.ridge([(a - 8, 63 + i * 4.6), (a + 8, 63 + i * 4.6)], 0.6)
            P.ridge([(a, 58), (a, base)], 0.6)
    ship = spline([(-37, -3.6), (-20, -0.6), (0, 0), (22, -0.6), (42, -5.4)], n=8)
    P.fill(GOLD, [(mid(3) + x, 57.6 + y) for x, y in ship] + [(mid(3) + x, 57.6 + y) for x, y in ((36, -1.2), (28, 1.6), (-24, 1.6), (-33, 0))], rim=0.7)
    # Shophouses, shoulder to shoulder over two and a half tiles.
    x = mid(0) - 50
    for i, (w, h) in enumerate(((27, 45), (25, 40), (27, 47), (26, 41), (27, 45), (25, 39), (27, 46), (26, 42), (27, 44), (25, 40), (27, 47), (26, 41), (26, 45))):
        shophouse(P, x + w / 2, base, w - 1.2, h, GOLD, bold)
        x += w
    for dx, h, s in ((-34, 62, 0.82), (2, 80, 1.05), (38, 55, 0.74)):
        supertree(P, mid(4) + dx, base, h, s, bold)
    for dx, h, s in ((-28, 66, 0.86), (14, 50, 0.7), (44, 72, 0.9)):
        supertree(P, mid(5) + dx, base, h, s, bold)
    wire(P, GOLD, [(-4, base + 1), (P.w + 4, base + 1)], 1.6)
    # Palms and bushes at the foot, water below.
    if not bold:
        for i in range(60):
            a = r.uniform(mid(4) - 46, P.w)
            P.fill(TONE if i % 2 else GOLD, leaf((a, base), (a + r.uniform(-6, 6), base - r.uniform(4, 9)), 1.8, r.uniform(-1, 1)))
        for j, y in enumerate((117.6, 121.6)):
            swell(P, GOLD if j == 0 else TONE, y, 2.8, 9.41, 0.9, j * 4.7)
    # Orchids: sprays that hang from above.
    for pts in ([(mid(0) - 48, 0), (mid(0) - 18, 22), (mid(0) + 16, 27), (mid(0) + 44, 40)], [(mid(2) - 42, 0), (mid(2) - 8, 20), (mid(2) + 20, 30), (mid(2) + 36, 46)], [(mid(4) + 46, 0), (mid(5) - 40, 15), (mid(5) - 14, 15)], [(mid(1) - 38, 0), (mid(1), 21), (mid(1) + 34, 23)], [(mid(3) - 36, 0), (mid(3) + 8, 22), (mid(3) + 44, 20)]):
        P.stroke(GOLD, spline(pts), [1.8, 1.4, 0.8] if not bold else [2.4, 1.6])
    for k, x, y, s, d in ((0, -26, 24, 10, 10), (0, 4, 31, 11.5, -12), (0, 34, 41, 10, 16), (1, -16, 20, 10, -8), (1, 14, 27, 11, 12), (1, 42, 27, 9, 0), (2, -22, 20, 10, 10), (2, 8, 30, 11.5, -10), (2, 34, 48, 10.4, 14), (3, -14, 20, 10, 0), (3, 18, 26, 11, -14), (3, 46, 24, 8.6, 10), (5, -36, 20, 9.4, 6), (5, -8, 18, 9.4, -12)):
        orchid(P, mid(k) + x, y, s * (1.06 if not bold else 1.2), d, bold)
    rails(P, bold)
    return P


def lotus_flower(P, ink, x, y, s, bold, deg=0):
    """A lotus in full flower seen from the side, its foot at (x, y)."""
    q = lambda pts: at(pts, x, y, s, deg)
    back_ = ((-90, 1.0, 0.36), (-72, 0.98, 0.34), (-108, 0.98, 0.34))
    side = ((-52, 0.96, 0.36), (-128, 0.96, 0.36), (-32, 0.88, 0.32), (-148, 0.88, 0.32))
    low = ((-14, 0.84, 0.26), (-166, 0.84, 0.26), (-78, 0.72, 0.38), (-102, 0.72, 0.38), (-54, 0.68, 0.34), (-126, 0.68, 0.34), (-90, 0.62, 0.36))
    for a, L, w in (back_ + side + low) if not bold else ((-90, 1.0, 0.44), (-56, 0.96, 0.42), (-124, 0.96, 0.42), (-24, 0.88, 0.34), (-156, 0.88, 0.34)):
        P.fill(ink, q(leaf(polar((0, 0), 0.05, a), polar((0, 0), L, a), w, 0, 0.58)), rim=0.75 if not bold else 1.0)
        if not bold and L > 0.7:
            P.ridge(q([polar((0, 0), L * 0.62, a), polar((0, 0), L * 0.88, a)]), 0.5)
    P.fill(GOLD, q(circle(0, 0.0, 0.16, ry=0.1)), rim=0.4)


def lotus_leaf(P, ink, x, y, rx, ry, tilt, bold, cup=False):
    """A lotus leaf on its stem: seen from above, or half folded."""
    c = (x, y)
    a = math.radians(tilt)
    rim_ = [rot((x + rx * (1 + 0.045 * math.sin(7 * t)) * math.cos(t), y + ry * (1 + 0.06 * math.sin(5 * t + 1)) * math.sin(t)), a, c) for t in np.linspace(0, 2 * math.pi, 90, endpoint=False)]
    P.fill(ink, rim_, rim=0.9)
    o = rot((x + rx * 0.06, y - ry * 0.12), a, c)
    n = 14 if not bold else 7
    for i in range(n):
        t = 2 * math.pi * i / n + 0.2
        e = rot((x + rx * 0.9 * math.cos(t), y + ry * 0.9 * math.sin(t)), a, c)
        P.ridge(spline([o, ((o[0] + e[0]) / 2 + (0.6 if i % 2 else -0.6), (o[1] + e[1]) / 2 + 0.5), e]), 0.6 if not bold else 1.0)
    P.cut(circle(*o, 1.0 if not bold else 1.5))


def dragonfly(P, x, y, s, deg, bold):
    q = lambda pts: at(pts, x, y, s, deg)
    for a, L in ((-28, 1.0), (18, 0.92), (-152, 1.0), (162, 0.92)):
        P.fill(FOURTH, q(leaf((0, 0), polar((0, 0), L, a), 0.26, 0, 0.62)), rim=0.5)
    P.stroke(GOLD, q([(0, -0.24), (0, 0.1), (0.02, 1.1)]), [2.2, 1.8, 0.8] if not bold else [2.6, 1.6])
    P.fill(GOLD, q(circle(0, -0.32, 0.13)))


def hanoi(bold):
    """A lotus pond in gold leaf and eggshell, with the old tower on its island."""
    P = Wide(RUN)
    r = random.Random(9)
    water = 101
    # The moon behind the tower.
    tx = mid(5) - 2
    P.fill(FOURTH, circle(tx + 23, 33, 11.5))
    # The tower on its island: three storeys of arches.
    for w, y0, y1, n in ((38, 93, 74, 5), (30, 73, 57, 4), (20, 56, 42, 3)):
        P.fill(GOLD, box(tx - w / 2, y1, tx + w / 2, y0), rim=0.8)
        for i in range(n):
            a = tx - w / 2 + w * (i + 0.5) / n
            o = w * 0.27 / n
            P.cut([*arc((a, y1 + 4.4 + o), o, 180, 360, 10), (a + o, y0 - 1.6), (a - o, y0 - 1.6)])
        P.fill(GOLD, box(tx - w / 2 - 2.4, y1 - 1.8, tx + w / 2 + 2.4, y1 + 0.4), rim=0.5)
    P.fill(GOLD, spline([(tx - 14, 40), (tx - 8, 35), (tx, 29), (tx + 8, 35), (tx + 14, 40)], n=6), rim=0.6)
    P.fill(GOLD, spline([(tx - 34, 99), (tx - 24, 93.6), (tx, 92.4), (tx + 24, 93.6), (tx + 34, 99)], n=6), rim=0.6)
    # Ripples.
    for y, w, ink in ((104, 0.9, GOLD), (110, 1.0, TONE), (115.6, 0.9, GOLD), (121, 1.0, TONE)) if not bold else ((106, 1.6, GOLD), (118, 1.6, GOLD)):
        x = 0
        while x < P.w - 6:
            L = r.uniform(14, 40)
            wire(P, ink, [(x, y), (min(x + L, P.w - 3), y)], w)
            x += L + r.uniform(6, 14)
    stems = []
    flowers = ((0, 0, 58, 30, 0, 'open'), (1, 26, 66, 0, 5, 'bud'), (2, 4, 52, 29, -4, 'open'), (3, -30, 72, 24, 6, 'open'), (4, 14, 60, 28, 4, 'open'), (3, 30, 56, 0, -6, 'bud'))
    for k, dx, y, s, d, kind in flowers:
        x = mid(k) + dx
        stems.append(((x, y), (x + r.uniform(-7, 7), 108)))
    leaves = ((0, -34, 92, 21, 8, -4), (0, 32, 99, 23, 7.6, 3), (1, -18, 86, 26, 11.5, -6), (1, 36, 98, 20, 7, 4), (2, -30, 97, 22, 7.6, -3), (2, 40, 86, 24, 10.5, 7), (3, -4, 99, 24, 8, 0), (3, 40, 93, 22, 8.4, -5), (4, -30, 88, 25, 11, 5), (4, 26, 99, 24, 7.8, -2))
    for k, dx, y, rx, ry, t in leaves:
        stems.append(((mid(k) + dx, y), (mid(k) + dx + 2, 112)))
    for a, b in stems:
        P.stroke(GOLD, spline([a, ((a[0] + b[0]) / 2 + 2.6, (a[1] + b[1]) / 2), b]), [1.3, 1.5, 1.2] if not bold else 2.0)
    for k, dx, y, rx, ry, t in leaves:
        lotus_leaf(P, GOLD, mid(k) + dx, y, rx, ry, t, bold)
    for k, dx, y, s, d, kind in flowers:
        x = mid(k) + dx
        if kind == 'open':
            lotus_flower(P, FOURTH, x, y, s * (1 if not bold else 1.05), bold, d)
        else:
            q = lambda pts: at(pts, x, y, 1, d)
            for a, b, w in (((0, 0), (0, -25), 12.5), ((-1.4, 0), (-5, -19), 7), ((1.4, 0), (5, -19), 7)):
                P.fill(FOURTH, q(leaf(a, b, w, 0, 0.45)), rim=0.8)
            P.fill(GOLD, q([(-3, 1), (0, -4), (3, 1)]), rim=0.4)
    dragonfly(P, mid(1) - 22, 44, 15, 32, bold)
    dragonfly(P, mid(3) + 2, 34, 13, -38, bold)
    # Gold dust in the lacquer.
    if not bold:
        for _ in range(120):
            x, y = r.uniform(0, P.w), 12 + 30 * r.random() ** 1.6
            if math.dist((x, y), (tx + 23, 33)) > 14 and all(math.dist((x, y), (mid(k) + dx, fy - 14)) > 30 for k, dx, fy, _, _, kind in flowers if kind == 'open'):
                P.fill(GOLD, circle(x, y, r.choice((0.45, 0.6, 0.8))))
    rails(P, bold)
    return P


# Tiles in a running picture, and the sets that have one.
RUN = 6
RUNNING = ('obsidian', 'season-hongkong', 'season-tokyo', 'season-dubai', 'season-taipei', 'season-singapore', 'season-hanoi')

BACKS = {
    'jade': jade, 'obsidian': obsidian, 'pearl': pearl, 'crystal': crystal, 'black-marble': black_marble, 'royal-gold': royal_gold, 'champagne': champagne, 'sapphire': sapphire, 'emerald': emerald,
    'cinnabar': cinnabar, 'walnut': walnut, 'noyer': noyer, 'amethyst': amethyst, 'gilt-porcelain': gilt_porcelain, 'bone-bamboo': bone_bamboo,
    'season-hongkong': hongkong, 'season-tokyo': tokyo, 'season-dubai': dubai, 'season-taipei': taipei, 'season-singapore': singapore, 'season-hanoi': hanoi,
}


def one(job):
    name, k = job
    near, far = (P.masks() for P in (BACKS[name](False), BACKS[name](True)))
    near, far = (m[k] if isinstance(m, list) else m for m in (near, far))
    return name, k, masters.maps(masters.apart(near), far, f'{name} {k}')[:3]


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../public/tilesets/carved/backs')
    names = sys.argv[2:] or list(BACKS)
    os.makedirs(out, exist_ok=True)
    jobs = [(n, k) for n in names for k in range(RUN if n in RUNNING else 1)]
    got = {}
    with Pool(os.cpu_count()) as p:
        for n, k, m in p.imap_unordered(one, jobs):
            got[n, k] = m
    for n in names:
        cells = [got[n, k] for k in range(RUN if n in RUNNING else 1)]
        cut = np.hstack([c[0] for c in cells])
        far = np.hstack([c[1] for c in cells])
        masters.grey(np.vstack([cut, np.pad(far, ((0, 0), (0, cut.shape[1] - far.shape[1])))]), f'{out}/{n}.webp', 93)
        Image.fromarray(np.hstack([c[2] for c in cells]) * 64 + 24).convert('RGB').save(f'{out}/{n}-inks.webp', lossless=True, quality=100, method=6)


if __name__ == '__main__':
    main()
