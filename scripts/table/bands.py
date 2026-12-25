"""Borders, corners and the frame's inlay, put together for each table from a few kinds of ornament.

Bands are drawn along x, one world unit to a repeat, and look the same from both sides of x = 0 and x = 50: the
game mirrors them at the corners and in the middle of each side.
"""
import math

import numpy as np

import fields as F
from fields import arc, at, petals, spiral, star
from sheet import FOURTH, GOLD, OPEN, THIRD, TONE, Cloth, Plate, circle, dashes, leaf, line, ngon, polar, rrect, spline

BORDER = 144 / 5.12  # the cloth's border, 28.125 units: 4.0625 to 4.34375 from the middle
FRAME = 64 / 5.12  # the inlay on the frame's inner flat, 12.5
RING = 56 / 5.12  # round the wind disc, 10.9
MOUNT = (480 / 5.12, 160 / 5.12)  # the corner mounts, from the tip along the arm and from the inner edge out
CORNER = 432 / 5.12  # the outer corner, 84.375 each way from the border's outer corner
INNER = 416 / 5.12  # the corner of the middle panel, 81.25 each way


class Through(Plate):
    """Draws on another plate, every point sent through `f` first."""

    def __init__(self, P, f):
        self.P, self.f, self.im = P, f, P.im

    def _poly(self, im, pts, v):
        self.P._poly(im, [self.f(p) for p in pts], v)

    def _path(self, im, pts, w, v, closed=False):
        self.P._path(im, [self.f(p) for p in pts], w, v, closed)


# ------------------------------------------------------------ emblems: (plate, x, y, half their size, main ink)


def e_flower(P, x, y, r, ink):
    line(P, ink, ngon((x, y), r, 8, 22.5), r * 0.1, True)
    petals(P, ink, (x, y), r * 0.76, 4, 0.52, 45, 0.18)
    petals(P, ink, (x, y), r * 0.6, 4, 0.3, 0, 0.3)
    P.fill(ink, circle(x, y, r * 0.09))


def e_clover(P, x, y, r, ink):
    line(P, ink, ngon((x, y), r, 4, 0), r * 0.1, True)
    for a in (0, 90, 180, 270):
        P.fill(ink, circle(*polar((x, y), r * 0.29, a), r * 0.22), rim=0.35)


def e_ruyi(P, x, y, r, ink):
    for d in (0, 90, 180, 270):
        a = math.radians(d)
        F.ruyi(P, ink, x + r * 0.2 * math.sin(a), y - r * 0.2 * math.cos(a), r * 0.76, d, r * 0.09)
    P.cut(circle(x, y, r * 0.24))
    P.fill(ink, circle(x, y, r * 0.15))


def e_hemp(P, x, y, r, ink):
    c = (x, y)
    line(P, ink, circle(x, y, r), r * 0.09, True)
    k = r * 0.84
    hexa = ngon(c, k, 6, 30)
    line(P, ink, hexa, r * 0.07, True)
    for i in range(6):
        a, b = hexa[i], hexa[(i + 1) % 6]
        m = ((a[0] + b[0] + x) / 3, (a[1] + b[1] + y) / 3)
        line(P, ink, [c, a], r * 0.06)
        for q in (a, b, c):
            line(P, ink, [q, m], r * 0.07)


def e_star(P, x, y, r, ink):
    c = (x, y)
    line(P, ink, star(c, r, 0.7654, 8, 0), r * 0.1, True)
    line(P, ink, star(c, r * 0.76, 0.7654, 8, 0), r * 0.055, True)
    petals(P, ink, c, r * 0.5, 8, 0.42, 22.5, 0.2)


def e_suit(kind):
    def draw(P, x, y, r, ink):
        line(P, ink, ngon((x, y), r, 4, 0), r * 0.09, True)
        F.suit(P, ink, kind, x, y, r * 0.86)

    return draw


def e_shell(P, x, y, r, ink):
    foot = (x, y + r * 0.7)
    for a in range(-90 - 60, -90 + 61, 20):
        P.fill(ink, leaf(polar(foot, r * 0.22, a), polar(foot, r * (1.62 - 0.12 * abs(a + 90) / 60), a), r * 0.5, 0, 0.74), rim=0.5)
    P.cut(circle(*foot, r * 0.26))
    P.fill(ink, [(x - r * 0.42, y + r * 0.92), (x - r * 0.2, y + r * 0.56), (x + r * 0.2, y + r * 0.56), (x + r * 0.42, y + r * 0.92)], rim=0.4)


def e_fan(P, x, y, r, ink):
    foot = (x, y + r * 0.72)
    R = r * 1.62
    line(P, ink, arc(foot, R, 180 + 28, 360 - 28), r * 0.1)
    line(P, ink, arc(foot, R * 0.88, 180 + 28, 360 - 28), r * 0.05)
    for a in range(180 + 28, 360 - 27, 31):
        line(P, ink, [polar(foot, R * 0.3, a), polar(foot, R, a)], r * 0.08)
    for a in range(180 + 28 + 15, 360 - 28, 31):
        P.fill(ink, leaf(polar(foot, R * 0.4, a + 0.5), polar(foot, R * 0.84, a + 0.5), r * 0.19, 0, 0.7))
    P.fill(ink, circle(*foot, r * 0.24))


def e_feather(P, x, y, r, ink):
    Q = Recolour(P, {TONE: ink})
    F.feather(Q, x, y + r * 0.05, r * 0.95)


class Recolour(Plate):
    """Draws with other inks than those named."""

    def __init__(self, P, to):
        self.P, self.to, self.im = P, to, P.im

    def _poly(self, im, pts, v):
        self.P._poly(im, pts, v)

    def _path(self, im, pts, w, v, closed=False):
        self.P._path(im, pts, w, v, closed)

    def fill(self, ink, pts, rim=0.0):
        self.P.fill(self.to.get(ink, ink), pts, rim)


def inked(P, ink):
    """Everything on this plate comes out in one ink."""
    return Recolour(P, {i: ink for i in (TONE, GOLD, THIRD, FOURTH)})


def e_drum(P, x, y, r, ink):
    c = (x, y)
    line(P, ink, circle(x, y, r), r * 0.09, True)
    line(P, ink, circle(x, y, r * 0.8), r * 0.05, True)
    for k in range(16):
        P.fill(ink, circle(*polar(c, r * 0.9, 22.5 * k), r * 0.028))
    P.fill(ink, star(c, r * 0.7, 0.42, 12, -90))
    P.cut(circle(x, y, r * 0.2))
    P.fill(ink, circle(x, y, r * 0.12))


def e_paisley(P, x, y, r, ink):
    for f in (False, True):
        F.paisley(P, ink, x + (r * 0.52 if f else -r * 0.52), y + r * 0.12, r * 1.5, -14 if f else 14, f, r * 0.085)


def e_sprig(P, x, y, r, ink):
    F.sprig(P, ink, (x, y), r * 0.92, 0)


def e_tile(P, x, y, r, ink):
    c = (x, y)
    line(P, ink, circle(x, y, r), r * 0.08, True)
    for k in range(4):
        a = 90 * k
        pet = at(spline([(0, -0.1), (0.3, -0.36), (0.36, -0.68), (0.12, -0.86), (0, -1.0), (-0.12, -0.86), (-0.36, -0.68), (-0.3, -0.36)], closed=True, n=7), x, y, r * 0.86, a)
        P.fill(ink, pet, rim=0.4)
        P.ridge([polar(c, r * 0.3, a), polar(c, r * 0.62, a)], 0.5)
        P.fill(ink, leaf(polar(c, r * 0.3, a + 45), polar(c, r * 0.84, a + 45), r * 0.2))
    P.cut(circle(x, y, r * 0.2))
    P.fill(ink, circle(x, y, r * 0.12))


def e_bauhinia(P, x, y, r, ink):
    F.bauhinia(P, ink, (x, y), r, 0)


def e_maple(P, x, y, r, ink):
    F.maple(P, ink, x, y + r * 0.35, r * 1.32, 0)


def e_rose(P, x, y, r, ink):
    F.rose(P, ink, (x, y), r, 0)


def e_plum(P, x, y, r, ink):
    F.blossom(P, ink, (x, y), r, 0)


def e_orchid(P, x, y, r, ink):
    F.orchid(P, x, y, r, 0, ink, GOLD)


def e_lotus(P, x, y, r, ink):
    F.lotus(P, ink, x, y + r * 0.5, r * 1.22, 0, GOLD if ink != GOLD else TONE)


def e_coin(P, x, y, r, ink):
    """An old coin: a square hole, and four marks round it."""
    c = (x, y)
    P.fill(ink, circle(x, y, r))
    P.cut(circle(x, y, r * 0.8))
    P.fill(ink, circle(x, y, r * 0.7))
    P.cut(ngon(c, r * 0.4, 4, 45))
    line(P, ink, ngon(c, r * 0.31, 4, 45), r * 0.09, True)
    for a in (0, 90, 180, 270):
        P.cut(leaf(polar(c, r * 0.44, a - 16), polar(c, r * 0.44, a + 16), r * 0.12, 0, 0.5))
        P.cut(circle(*polar(c, r * 0.57, a), r * 0.045))


def e_plaque(stone, bezel, cutter):
    """A stone in a bezel, `cutter` carved into it."""

    def draw(P, x, y, r, ink):
        w, h = r * 1.62, r * 0.98
        P.cut([(x - w - 1.2, y - h - 1.1), (x + w + 1.2, y - h - 1.1), (x + w + 1.2, y + h + 1.1), (x - w - 1.2, y + h + 1.1)])
        shape = lambda k: at(spline([(-w + k, 0), (-w + 0.14 * r + k, -h * 0.62 + k * 0.5), (-w * 0.6, -h + k), (0, -h + k * 1.0 - r * 0.06), (w * 0.6, -h + k), (w - 0.14 * r - k, -h * 0.62 + k * 0.5), (w - k, 0), (w - 0.14 * r - k, h * 0.62 - k * 0.5), (w * 0.6, h - k), (0, h - k + r * 0.06), (-w * 0.6, h - k), (-w + 0.14 * r + k, h * 0.62 - k * 0.5)], closed=True, n=8), x, y, 1.0, 0)
        P.fill(bezel, shape(0))
        P.cut(shape(0.95))
        P.fill(stone, shape(1.3))
        cutter(Cutting(P), x, y, r * 0.66)

    return draw


class Cutting(Plate):
    """What is drawn on it is cut out of the plate below."""

    def __init__(self, P):
        self.P, self.im = P, P.im

    def _poly(self, im, pts, v):
        self.P._poly(im, pts, 0 if v else v)

    def _path(self, im, pts, w, v, closed=False):
        self.P._path(im, pts, w, 0 if v else v, closed)


def cut_plum(P, x, y, r):
    F.sprig(P, TONE, (x - r * 0.2, y), r * 1.05, 0)


def cut_ruyi(P, x, y, r):
    for d in (90, 270):
        a = math.radians(d)
        F.ruyi(P, TONE, x + r * 0.34 * math.sin(a), y, r * 0.86, d, r * 0.1)


def e_ruby(P, x, y, r, ink):
    line(P, GOLD, circle(x, y, r), r * 0.16, True)
    P.fill(FOURTH, circle(x, y, r * 0.74))
    for a in range(0, 360, 45):
        P.fill(ink, leaf(polar((x, y), r * 1.12, a), polar((x, y), r * 1.62, a), r * 0.44, 0, 0.4))


# ------------------------------------------------------------ links: what runs between two emblems, from a to b


def l_vine(P, a, b, m, h, ink):
    """A stem that waves, and in every hollow a sprig of three leaves."""
    L = b - a
    n = max(1, round(L / (h * 0.5)))
    u = L / n
    amp = h * 0.2
    for i in range(n):
        sg = 1 if i % 2 == 0 else -1
        x = a + i * u
        f = lambda px, py: (x + px * u, m + sg * py * h)
        # The sprig leaves the stem where the wave begins and fills the hollow under its arch.
        P.stroke(ink, spline([f(0.04, -0.04), f(0.24, 0.02), f(0.46, 0.05)]), [1.1, 0.9, 0.7])
        for end, w, bend in ((f(0.98, 0.17), 0.15, 0.6), (f(0.5, 0.25), 0.12, 0.5), (f(0.7, -0.06), 0.1, -0.3)):
            P.fill(ink, leaf(f(0.42, 0.045), end, h * w, sg * bend, 0.5))
        P.fill(ink, leaf(f(0.62, -0.2), f(0.34, -0.3), h * 0.085, 0, 0.5))
    P.stroke(ink, [(a + L * t, m - amp * math.sin(math.pi * n * t)) for t in np.linspace(0, 1, 24 * n)], [0.9, 1.25, 1.25, 0.9])


def l_key(P, a, b, m, h, ink, n=0):
    L = b - a
    n = n or max(1, round(L / (h * 0.62)))
    u = L / n
    t, w = h * 0.29, min(1.15, h * 0.075)
    for i in range(n):
        x = a + i * u
        line(P, ink, [(x, m + t), (x, m - t), (x + u * 0.8, m - t), (x + u * 0.8, m + t * 0.42), (x + u * 0.32, m + t * 0.42), (x + u * 0.32, m - t * 0.36), (x + u * 0.54, m - t * 0.36)], w)
        line(P, ink, [(x, m + t), (x + u, m + t)], w)
    line(P, ink, [(b, m + t), (b, m - t)], w)


def l_key_pair(P, a, b, m, h, ink):
    """Two upright keys, where there is less room."""
    l_key(P, a, b, m, h, ink, 2)


def l_lines(P, a, b, m, h, ink):
    """Speed lines, and a stepped fan where they break."""
    c = (a + b) / 2
    for o, k in ((-0.27, 0.62), (-0.135, 0.82), (0, 1.0), (0.135, 0.82), (0.27, 0.62)):
        y = m + o * h
        for sg in (-1, 1):
            x0 = c + sg * (h * 0.24 + abs(o) * h * 0.2)
            x1 = c + sg * (b - a) / 2 * k
            if (x1 - x0) * sg > 0.6:
                line(P, ink, [(x0, y), (x1, y)], 0.95)
    for k in (0.24, 0.13):
        line(P, ink, ngon((c, m), h * k, 4, 0), 0.9, True)
    P.fill(ink, ngon((c, m), h * 0.07, 4, 0))


def l_wave(P, a, b, m, h, ink):
    """Running waves that curl over."""
    L = b - a
    n = max(1, round(L / (h * 0.6)))
    u = L / n
    for i in range(n):
        x = a + i * u
        s = h * 0.62
        P.stroke(ink, spline([(x - u * 0.12, m + s * 0.42), (x + u * 0.3, m + s * 0.26), (x + u * 0.46, m - s * 0.2), (x + u * 0.8, m - s * 0.42), (x + u * 1.04, m - s * 0.12), (x + u * 0.92, m + s * 0.1), (x + u * 0.74, m - s * 0.02), (x + u * 0.84, m - s * 0.14)]), [0.7, 1.25, 1.4, 1.2, 0.9, 0.6])
        P.fill(ink, circle(x + u * 0.36, m - s * 0.42, h * 0.032))
    line(P, ink, [(a, m + h * 0.31), (b, m + h * 0.31)], 0.8)


def l_scales(P, a, b, m, h, ink):
    """A sea of scales, wave upon wave, that fills the band between two round emblems."""
    y0, y1 = m - h * 0.31, m + h * 0.31
    n = max(1, round((b - a) / (h * 0.36)))
    r = (b - a) / n / 2
    for j in range(-1, 9):
        for i in range(0, n + 1 - (j % 2)):
            c = (a + (2 * i + (j % 2)) * r, y0 + j * r / 2 + r * 0.9)
            P.cut(circle(*c, r + 0.15))
            for k in (1.0, 0.66, 0.34):
                line(P, ink, circle(*c, r * k - 0.35), 0.62, True)
    o = r + 0.5
    for q in ((a - o, y0 - 40, b + o, y0), (a - o, y1, b + o, y1 + 40), (a - o, y0 - 40, a, y1 + 40), (b, y0 - 40, b + o, y1 + 40)):
        P.cut([(q[0], q[1]), (q[2], q[1]), (q[2], q[3]), (q[0], q[3])])
    line(P, ink, [(a, y0), (b, y0), (b, y1), (a, y1)], 0.8, True)


def l_cloud(P, a, b, m, h, ink):
    """Two curls of cloud that run to meet each other."""
    c, half = (a + b) / 2, (b - a) / 2
    for sg in (-1, 1):
        f = lambda q: [(c + sg * (x * half), m + y * h) for x, y in q]
        P.stroke(ink, f(spline([(0.02, -0.02), (0.22, 0.2), (0.5, 0.2), (0.76, -0.12), (0.98, -0.16)])), [0.6, 1.2, 1.3, 1.1, 0.7])
        k = h / half
        sp = lambda cx, cy, r, a0, t: [(cx + (p[0]) * k, cy + p[1]) for p in spiral((0, 0), 0.015, r, a0, t, 50)]
        P.stroke(ink, f(sp(0.34, -0.02, 0.15, 90, 1.4)), 1.05)
        P.stroke(ink, f(sp(0.74, 0.14, 0.11, -90, 1.35)), 0.95)
    P.fill(ink, ngon((c, m - h * 0.16), h * 0.075, 4, 0))


def l_chain(P, a, b, m, h, ink):
    """Lozenges on a string."""
    c, half = (a + b) / 2, (b - a) / 2
    line(P, ink, [(a, m), (b, m)], 0.8)
    for x, s in ((0, 0.25), (-0.56, 0.17), (0.56, 0.17)):
        q = (c + x * half, m)
        P.cut(ngon(q, h * (s + 0.04), 4, 0))
        line(P, ink, ngon(q, h * s, 4, 0), 0.95, True)
        P.fill(ink, ngon(q, h * s * 0.42, 4, 0))
    for x in (-0.28, 0.28, -0.84, 0.84):
        P.fill(ink, circle(c + x * half, m, h * 0.05), rim=0.5)


def l_braid(P, a, b, m, h, ink):
    """Two straps that cross, a bead in every eye."""
    L = b - a
    n = max(1, round(L / (h * 0.62)))
    amp = h * 0.2
    for sg in (1, -1):
        for i in range(n):
            # Each strap goes over, then under.
            under = (i % 2 == 0) == (sg > 0)
            pts = [(a + L * (i + t) / n, m + sg * amp * math.cos(math.pi * (i + t))) for t in np.linspace(0, 1, 24)]
            if under:
                line(P, ink, pts[:8], 1.3)
                line(P, ink, pts[-8:], 1.3)
            else:
                line(P, ink, pts, 1.3)
    for i in range(n + 1):
        P.fill(ink, circle(a + L * i / n, m, h * 0.055))


def l_teeth(P, a, b, m, h, ink):
    """Rows of teeth along both edges, and rings joined by slanting lines."""
    L = b - a
    n = max(2, round(L / (h * 0.17)))
    u = L / n
    for i in range(n):
        x = a + (i + 0.5) * u
        for sg in (-1, 1):
            P.fill(ink, [(x - u * 0.42, m + sg * h * 0.31), (x + u * 0.42, m + sg * h * 0.31), (x, m + sg * h * 0.19)])
    k = max(1, round(L / (h * 0.42)))
    v = L / k
    for i in range(k):
        c = (a + (i + 0.5) * v, m)
        line(P, ink, circle(*c, h * 0.105), 0.8, True)
        P.fill(ink, circle(*c, h * 0.04))
        if i:
            line(P, ink, [(c[0] - v + h * 0.07, m + h * 0.08), (c[0] - h * 0.07, m - h * 0.08)], 0.75)


def l_leaves(P, a, b, m, h, ink):
    """A garland: pairs of leaves that point toward the middle."""
    c, half = (a + b) / 2, (b - a) / 2
    line(P, ink, [(a, m), (b, m)], 0.8)
    n = max(2, round(half / (h * 0.24)))
    for sg in (-1, 1):
        for i in range(n):
            x = c + sg * half * (1 - (i + 0.1) / n)
            for up in (-1, 1):
                P.fill(ink, leaf((x, m), (x - sg * half / n * 1.15, m + up * h * 0.24), h * 0.11, up * sg * -0.4, 0.5), rim=0.3)
    P.fill(ink, circle(c, m, h * 0.06), rim=0.5)


def l_stream(P, a, b, m, h, ink):
    L = b - a
    for o in (-0.2, -0.07, 0.07, 0.2):
        line(P, ink, [(a + L * t, m + o * h + h * 0.075 * math.sin(2 * math.pi * t * 1.5 + (0.6 if o > 0 else 0))) for t in np.linspace(0.02 if abs(o) < 0.1 else 0.12, 0.98 if abs(o) < 0.1 else 0.88, 40)], 0.9)


def l_petals(P, a, b, m, h, ink):
    """A row of lotus petals standing side by side."""
    L = b - a
    n = max(1, round(L / (h * 0.42)))
    u = L / n
    for i in range(n):
        x = a + (i + 0.5) * u
        pts = lambda k: spline([(x - u * 0.44 * k, m + h * 0.27), (x - u * 0.47 * k, m - h * 0.02), (x - u * 0.2 * k, m - h * 0.2 * k), (x, m - h * 0.29 * k - h * 0.01), (x + u * 0.2 * k, m - h * 0.2 * k), (x + u * 0.47 * k, m - h * 0.02), (x + u * 0.44 * k, m + h * 0.27)], n=7)
        line(P, ink, pts(1.0), 0.95)
        P.fill(ink, leaf((x, m + h * 0.25), (x, m - h * 0.14), u * 0.36, 0, 0.55))
    line(P, ink, [(a, m + h * 0.29), (b, m + h * 0.29)], 0.9)


# ------------------------------------------------------------ the cloth's border


def border(P, look, shifts=(0,)):
    """One repeat: the first emblem at 0, the second at 50."""
    m = BORDER / 2
    ink = look['band']
    for s in shifts:
        Q = Through(P, lambda p, s=s: (p[0] + s, p[1]))
        ra, rb = look.get('ra', 8.2), look.get('rb', 6.0)
        for f in (1, -1):
            R = Through(Q, (lambda p: p) if f > 0 else (lambda p: (100 - p[0], p[1])))
            # How far a wide emblem reaches along the band.
            fa, fb = look.get('reach', (ra + 2.4, rb + 2.4))
            look['link'](R, fa, 50 - fb, m, BORDER, ink)
        for x, r, e, i in ((0, ra, look['a'], look.get('ia', ink)), (100, ra, look['a'], look.get('ia', ink)), (50, rb, look['b'], look.get('ib', ink))):
            e(Q, x, m, r, i)


def rail(P, ink, y, w):
    line(P, ink, [(-4, y), (104, y)], w)


RAILS = ((2.0, GOLD, 1.25), (4.6, TONE, 0.6))


def d_border(look):
    P = Cloth(100, BORDER, True)
    # Plaques interrupt the inner rail; all else stands between the rails.
    wide = look.get('plaques')
    if not wide:
        border(P, look)
    for y, ink, w in RAILS:
        rail(P, ink, y, w)
        rail(P, ink, BORDER - y, w)
    if wide:
        border(P, look)
    return P


def d_corner(look):
    """The border turns the corner round a block of its own; an emblem stands inside the turn."""
    P = Cloth(CORNER, CORNER)
    H = BORDER
    arm = lambda p: (CORNER - p[0], H - p[1])
    border(Through(P, arm), look, (-100, 0))
    border(Through(P, lambda p: arm(p)[::-1]), look, (-100, 0))
    P.cut([(-2, -2), (H, -2), (H, H), (-2, H)])
    for y, ink, w in RAILS:
        line(P, ink, [(CORNER + 4, y), (y, y), (y, CORNER + 4)], w)
        line(P, ink, [(CORNER + 4, H - y), (H - y, H - y), (H - y, CORNER + 4)], w)
    # The block.
    P.cut([(5.6, 5.6), (H - 1.2, 5.6), (H - 1.2, H - 1.2), (5.6, H - 1.2)])
    for d, a, ink, w in ((H - 4.6, 4.6, TONE, 0.6), (H - 2.0, 2.0, GOLD, 1.25)):
        line(P, ink, [(d, a), (d, d), (a, d)], w)
    # Emblems on the corner's diagonal stand upright only by chance, so round ones are used there.
    m = H / 2 - 0.4
    look.get('block', look['b'])(P, m, m, 7.4, look.get('iblock', look['band']))
    spandrel(P, look)
    return P


def spandrel(P, look):
    """Ornament that grows out of the border's inner corner over the open cloth."""
    H = BORDER
    ink = look.get('spray', TONE)
    c = H + 3.0
    style = look.get('corner', 'scroll')
    both = lambda draw: [draw(Through(P, f)) for f in (lambda p: (c + p[0], c + p[1]), lambda p: (c + p[1], c + p[0]))]
    if style == 'scroll':
        def half(Q):
            Q.stroke(ink, spline([(5.0, 5.0), (15, 2.8), (26, 5.6), (36, 3.4), (47, 1.6)]), [1.5, 1.7, 1.4, 1.0, 0.5])
            Q.stroke(ink, spiral((21.5, 10.4), 0.5, 5.6, 100, 1.6, 60)[::-1], [1.1, 1.2, 1.0, 0.7])
            Q.stroke(ink, spiral((36.4, 7.6), 0.4, 3.6, 95, 1.5, 50)[::-1], [0.9, 1.0, 0.8, 0.6])
            for a, b, w, bend in (((13, 3.2), (22, -0.2), 2.6, -0.8), ((28, 5.0), (31.6, 12.6), 2.4, 0.9), ((40, 2.6), (46.6, 6.8), 2.0, 0.7), ((9, 4.4), (15.6, 10.6), 2.8, 0.9)):
                Q.fill(ink, leaf(a, b, w, bend, 0.45), rim=0.4)
            Q.fill(ink, circle(50, 1.2, 0.9))

        both(half)
    elif style == 'deco':
        for a in range(0, 91, 9):
            R = 40 if a % 18 == 0 else 30
            line(P, ink, [(c + 11.5 * math.cos(math.radians(a)), c + 11.5 * math.sin(math.radians(a))), (c + R * math.cos(math.radians(a)), c + R * math.sin(math.radians(a)))], 1.0)
            if a % 18:
                P.fill(ink, circle(c + 32.5 * math.cos(math.radians(a)), c + 32.5 * math.sin(math.radians(a)), 0.95))
        for r, w in ((11, 1.3), (43, 1.2), (46, 0.7)):
            line(P, ink, arc((c, c), r, 0, 90), w)
    elif style == 'star':
        # A quarter of a great star.
        for r, w in ((47, 1.3), (41.5, 0.75)):
            line(P, ink, star((c, c), r, 0.7654, 8, 0)[:5], w)
        for r, w in ((29, 1.1), (7, 1.0)):
            line(P, ink, arc((c, c), r, 0, 90), w)
        for a in (0, 22.5, 45, 67.5, 90):
            P.fill(ink, leaf(polar((c, c), 9.4, a), polar((c, c), 26.6, a), 6.4, 0, 0.6), rim=0.6)
        for a in (0, 45, 90):
            P.fill(ink, ngon(polar((c, c), 34.6, a), 2.7, 4, a))
    elif style == 'key':
        for d, w, L in ((2.4, 1.3, 47), (6.2, 0.7, 41)):
            line(P, ink, [(c + L, c + d), (c + d, c + d), (c + d, c + L)], w)

        def half(Q):
            line(Q, ink, [(41, 6.2), (41, 13), (29, 13), (29, 9.6), (35.4, 9.6)], 1.1)
            line(Q, ink, [(26, 6.2), (26, 13), (14.6, 13), (14.6, 9.8), (21.4, 9.8)], 1.1)

        both(half)
    elif style == 'wave':
        # Quarter waves spread from the corner and thin out.
        for R, w in ((44, 1.3), (39, 0.9), (34, 1.2), (29, 0.8), (24, 1.1), (19, 0.8), (14, 1.0), (9, 0.8)):
            line(P, ink, [(c + (R + 1.5 * math.sin(8 * t) * R / 44) * math.cos(t), c + (R + 1.5 * math.sin(8 * t) * R / 44) * math.sin(t)) for t in np.linspace(0, math.pi / 2, 60)], w)
    e = look.get('spray_emblem')
    if e:
        o, r, i = c + (29.5 if style == 'key' else 23), look.get('spray_r', 13.5), look.get('ispray', ink)
        P.cut(circle(o, o, r * 1.12))
        e(P, o, o, r, i)


# ------------------------------------------------------------ the middle panel's corner

PANEL_RAILS = ((2.0, GOLD, 1.15), (4.9, TONE, 0.7))
FIELD_AT = 6.8  # where the field's pattern begins, from the panel's edge


def outline(shape, d):
    """The frame line at `d` from the panel's edge, from one side round the corner to the other."""
    far = INNER + 6
    if shape == 'scoop':
        r = 33 + (d - 2)
        o = 2.0
        a = math.degrees(math.asin((d - o) / r))
        return [(far, d)] + arc((o, o), r, a, 90 - a, 40) + [(d, far)]
    if shape == 'step':
        s, t = 30 + (d - 2), 15 + (d - 2)
        return [(far, d), (s, d), (s, t), (t, t), (t, s), (d, s), (d, far)]
    if shape == 'cut':
        s = 40 + (d - 2) * 0.414
        return [(far, d), (s, d), (d, s), (d, far)]
    if shape == 'ogee':
        k = d - 2
        half = spline([(39 + k * 0.5, d), (36.5 + k, 9 + k * 0.6), (30.5 + k, 14.5 + k * 0.8), (23.5 + k * 0.8, 15.5 + k), (22.0 + k * 0.7071, 22.0 + k * 0.7071)], n=12)
        return [(far, d)] + half + [(b, a) for a, b in half[:-1][::-1]] + [(d, far)]
    if shape == 'notch':
        # Two lobes, as on a mughal panel.
        k = d - 2
        half = spline([(41 + k * 0.6, d), (39 + k, 8 + k * 0.5), (32 + k * 0.9, 12.5 + k), (28.4 + k * 0.7, 13.5 + k)], n=10) + spline([(28.4 + k * 0.7, 13.5 + k), (28.6 + k, 19 + k * 0.6), (24.6 + k * 0.7071, 24.6 + k * 0.7071)], n=10)
        return [(far, d)] + half + [(b, a) for a, b in half[:-1][::-1]] + [(d, far)]
    return [(far, d), (d, d), (d, far)]


def d_inner(look):
    P = Cloth(INNER, INNER)
    shape = look.get('panel', 'scoop')
    far = INNER + 6
    field = outline(shape, FIELD_AT) + [(far, far)]
    P.fill(OPEN, field)
    for d, ink, w in PANEL_RAILS:
        line(P, ink, outline(shape, d), w)
    e = look.get('panel_emblem', look['a'])
    r = look.get('panel_r', {'scoop': 9.6, 'step': 4.6, 'cut': 7.6, 'ogee': 8.2, 'notch': 8.6}.get(shape, 0))
    o = look.get('panel_at', {'scoop': 13.2, 'step': 7.6, 'cut': 12.0, 'ogee': 11.0, 'notch': 12.0}.get(shape, 0))
    if r:
        e(P, 2 + o, 2 + o, r, look.get('ipanel', look['band']))
    return P


# ------------------------------------------------------------ round the wind disc: four repeats to a turn


def d_ring(look):
    P = Cloth(100, RING, True)
    ink = look.get('ring_ink', TONE)
    kind = look.get('ring', 'petals')
    H = RING
    if kind == 'petals':
        n = 9
        for i in range(n):
            x = 100 * (i + 0.5) / n
            u = 100 / n
            line(P, ink, spline([(x - u * 0.42, 1.4), (x - u * 0.43, H * 0.48), (x - u * 0.24, H * 0.76), (x, H * 0.93), (x + u * 0.24, H * 0.76), (x + u * 0.43, H * 0.48), (x + u * 0.42, 1.4)], n=7), 0.85)
            P.fill(ink, leaf((x, 1.2), (x, H * 0.7), u * 0.4, 0, 0.5))
    elif kind == 'rays':
        for i in range(12):
            x = 100 * i / 12
            P.fill(ink, leaf((x, 1.6), (x, H * (0.94 if i % 2 == 0 else 0.7)), 2.6, 0, 0.36))
        for i in range(12):
            P.fill(ink, circle(100 * (i + 0.5) / 12, H * 0.42, 0.7))
    elif kind == 'key':
        l_key(P, 0, 100, H * 0.5, H * 1.35, ink)
    elif kind == 'stars':
        for i in range(8):
            c = (12.5 * (i + 0.5), H * 0.52)
            line(P, ink, star(c, 4.4, 0.7654, 8, 0), 0.8, True)
            P.fill(ink, circle(*c, 1.3))
    elif kind == 'teeth':
        for i in range(20):
            x = 5 * (i + 0.5)
            P.fill(ink, [(x - 2.0, 1.6), (x + 2.0, 1.6), (x, H * 0.82)])
    elif kind == 'waves':
        l_wave(P, 0, 100, H * 0.46, H * 1.15, ink)
    elif kind == 'braid':
        l_braid(P, 0, 100, H * 0.5, H * 1.3, ink)
    elif kind == 'leaves':
        for i in range(12):
            x = 100 * i / 12
            for s in (-1, 1):
                P.fill(ink, leaf((x, H * 0.24), (x + s * 5.6, H * 0.78), 2.3, s * 0.6, 0.5), rim=0.3)
            P.fill(ink, circle(x, H * 0.24, 0.9))
    return P


# ------------------------------------------------------------ the frame


def d_frame(look):
    """The inlay on the frame's inner flat: small, and in pieces that keep their shape at arm's length."""
    P = Cloth(100, FRAME, True)
    H = FRAME
    m = H / 2
    kind = look['inlay']
    A, B = look.get('inlay_inks', (GOLD, THIRD))
    lines = look.get('inlay_lines', ((1.0, 0.7), (H - 1.0, 0.7)))
    if kind == 'key':
        l_key(P, 0, 100, m, H * 1.05, A)
    elif kind == 'stars':
        for i in range(8):
            c = (12.5 * (i + 0.5), m)
            P.fill(A, star(c, 4.3, 0.7654, 8, 0))
            P.cut(star(c, 2.9, 0.7654, 8, 0))
            P.fill(B, star(c, 2.1, 0.7654, 8, 0))
            P.fill(A, ngon((12.5 * i, m), 1.7, 4, 0))
    elif kind == 'diamonds':
        for i in range(10):
            c = (10 * (i + 0.5), m)
            P.fill(A if i % 2 == 0 else B, [(c[0] - 4.4, m), (c[0], m - 3.1), (c[0] + 4.4, m), (c[0], m + 3.1)])
        for i in range(10):
            P.fill(A, circle(10 * i, m, 0.62))
    elif kind == 'nails':
        lines = ()
        for i in range(10):
            P.fill(A, circle(10 * (i + 0.5), m, 2.9))
    elif kind == 'rope':
        for i in range(25):
            x = 4 * i
            P.fill(A, spline([(x, m - 2.7), (x + 3.0, m - 2.9), (x + 5.4, m + 1.2), (x + 5.0, m + 2.8), (x + 2.0, m + 2.7), (x - 0.4, m - 1.2)], closed=True, n=6), rim=0.38)
    elif kind == 'deco':
        lines = ()
        for o in (-4.1, -2.5, 2.5, 4.1):
            rail(P, A, m + o, 0.62)
        for i in range(5):
            x = 20 * (i + 0.5)
            P.cut([(x - 5.6, 0.4), (x + 5.6, 0.4), (x + 5.6, H - 0.4), (x - 5.6, H - 0.4)])
            for k in (4.7, 2.9):
                line(P, A, ngon((x, m), k, 4, 0), 0.62, True)
            P.fill(A, ngon((x, m), 1.3, 4, 0))
        for i in range(5):
            line(P, A, [(20 * i - 4.4, m), (20 * i + 4.4, m)], 0.8)
    elif kind == 'vine':
        l_vine(P, 0, 50, m, H * 1.2, A)
        l_vine(Through(P, lambda p: (100 - p[0], p[1])), 0, 50, m, H * 1.2, A)
        for x in (0, 50):
            P.cut(circle(x, m, 3.6))
            petals(P, B, (x, m), 3.3, 6, 0.5, 0, 0.2)
    elif kind == 'waves':
        l_wave(P, 0, 50, m - 0.4, H * 1.15, A)
        l_wave(Through(P, lambda p: (100 - p[0], p[1])), 0, 50, m - 0.4, H * 1.15, A)
        for x in (0, 50) if look.get('inlay_stop') else ():
            # Where they meet from both sides stands the full moon.
            P.cut([(x - 5.4, 1.5), (x + 5.4, 1.5), (x + 5.4, H - 1.5), (x - 5.4, H - 1.5)])
            line(P, A, circle(x, m, 3.5), 0.7, True)
            P.fill(A, circle(x, m, 1.9))
    elif kind == 'scales':
        r = 6.25
        for j in range(4):
            for i in range(-1, 9):
                c = (i * 2 * r + (r if j % 2 else 0), 2.4 + j * r / 2 + 1.4)
                P.cut(circle(*c, r + 0.2))
                for k in (1.0, 0.68, 0.36):
                    line(P, A, circle(*c, r * k - 0.4), 0.55, True)
        for y0, y1 in ((-20, 1.4), (H - 1.4, H + 20)):
            P.cut([(-9, y0), (109, y0), (109, y1), (-9, y1)])
    elif kind == 'teeth':
        for i in range(25):
            x = 4 * (i + 0.5)
            P.fill(A, [(x - 1.7, 1.9), (x + 1.7, 1.9), (x, 4.7)])
            P.fill(A, [(x - 1.7, H - 1.9), (x + 1.7, H - 1.9), (x, H - 4.7)])
        for i in range(10):
            P.fill(B, circle(10 * (i + 0.5), m, 0.95))
    elif kind == 'petals':
        for i in range(10):
            x = 10 * (i + 0.5)
            pts = lambda k: spline([(x - 4.4 * k, H - 1.9), (x - 4.6 * k, m), (x - 2.0 * k, m - 2.4 * k), (x, m - 3.7 * k), (x + 2.0 * k, m - 2.4 * k), (x + 4.6 * k, m), (x + 4.4 * k, H - 1.9)], n=6)
            line(P, A, pts(1.0), 0.62)
            P.fill(B, leaf((x, H - 2.2), (x, m - 1.6), 3.4, 0, 0.55))
    elif kind == 'clouds':
        for a, b in ((0, 25), (25, 50), (50, 75), (75, 100)):
            l_cloud(P, a + 1.5, b - 1.5, m + 0.2, H * 1.2, A)
        for x in (0, 25, 50, 75):
            P.fill(B, circle(x, m, 1.4))
    elif kind == 'quatrefoils':
        for i in range(8):
            c = (12.5 * (i + 0.5), m)
            for a in (0, 90, 180, 270):
                P.fill(B, circle(*polar(c, 1.75, a), 1.5), rim=0.3)
            P.fill(A, circle(*c, 0.85), rim=0.35)
            for a in (45, 135, 225, 315):
                P.fill(A, leaf(polar(c, 2.6, a), polar(c, 5.0, a), 1.3))
            P.fill(A, ngon((12.5 * i, m), 1.5, 4, 0))
    elif kind == 'leaves':
        for a, b in ((0, 50), (50, 100)):
            l_leaves(P, a + 3.6, b - 3.6, m, H * 1.15, A)
        for x in (0, 50):
            petals(P, B, (x, m), 3.3, 5, 0.6, 90, 0.18)
    elif kind == 'coins':
        # Rings that run through one another, and the lens where two meet.
        r, u = 4.35, 6.25
        for i in range(16):
            line(P, A, circle(u * (i + 0.5), m, r), 0.55, True)
        for i in range(16):
            h = math.sqrt(r * r - u * u / 4) - 0.45
            P.fill(B, leaf((u * i, m - h), (u * i, m + h), (r - u / 2) * 2 - 0.9))
        for i in range(16):
            P.fill(A, ngon((u * (i + 0.5), m), 0.95, 4, 0))
    elif kind == 'plain':
        lines = ((2.0, 0.8), (H - 2.0, 0.8))
    for y, w in lines:
        rail(P, A, y, w)
    return P


def d_mount(look):
    """The engraving on the corner mounts: x runs from the frame's tip along an arm, y from its inner edge outward."""
    w, h = MOUNT
    P = Cloth(w, h)
    T = 30.0  # the outer edge
    kind = look.get('mount', 'scroll')
    # A line that follows the plate's edge, 2.6 in from it: round the outer corner, and to the point at the end.
    o = (30, 0)
    tip = 92 - 3.6
    inn = 2.6
    outer = [polar(o, T - inn, a) for a in np.linspace(135, 90, 14)]
    top = [(x, T - inn - max(0.0, (x - 76) / (tip - 76)) ** 1.8 * (T / 2 - inn)) for x in np.linspace(30, tip, 40)]
    low = [(x, inn + max(0.0, (x - 76) / (tip - 76)) ** 1.8 * (T / 2 - inn)) for x in np.linspace(30 - inn, tip, 40)]
    line(P, TONE, outer + top, 0.75)
    line(P, TONE, low, 0.75)
    m = T / 2
    ink = TONE
    if kind == 'scroll':
        for f in (1, -1):
            P.stroke(ink, [(a, m + f * (b - m)) for a, b in spline([(56, m + 1.2), (49, m + 6.4), (41, m + 5.8), (34, m + 1.6)])], [0.7, 1.3, 1.2, 0.6])
            P.stroke(ink, [(a, m + f * (b - m)) for a, b in spiral((49, m + 3.2), 0.3, 2.9, 90, 1.3, 40)], 0.8)
        for f in (1, -1):
            P.stroke(ink, [(a, m + f * (b - m)) for a, b in spline([(71, m + 1.0), (75, m + 5.0), (80, m + 4.4), (84, m)])], [0.6, 1.2, 1.0, 0.5])
            P.fill(ink, leaf((70.5, m + f * 1.6), (76, m + f * 3.4), 1.6))
        P.fill(ink, leaf((36, m), (55, m), 2.2, 0, 0.5))
        P.fill(ink, leaf((71, m), (82, m), 1.8, 0, 0.4))
        for a in (112, 124):
            P.fill(ink, leaf(polar(o, 7, a), polar(o, 24, a), 3.2, 0.8, 0.6), rim=0.4)
    elif kind == 'deco':
        for d in (5.2, 7.8):
            line(P, ink, [(34, d), (55 - d, d)], 0.8)
            line(P, ink, [(34, T - d), (55 - d, T - d)], 0.8)
        for x in (39, 45, 51):
            line(P, ink, [(x - 3, m - 4), (x + 1, m), (x - 3, m + 4)], 0.95)
        for x in (74, 79):
            line(P, ink, [(x - 3, m - 4), (x + 1, m), (x - 3, m + 4)], 0.95)
        for a in range(97, 136, 9):
            line(P, ink, [polar(o, 9, a), polar(o, 23, a)], 0.9)
    elif kind == 'star':
        for x in (42, 53):
            line(P, ink, star((x, m), 6.2, 0.7654, 8, 0), 0.85, True)
            P.fill(ink, star((x, m), 3.0, 0.7654, 8, 0))
        line(P, ink, star((78, m), 4.6, 0.7654, 8, 0), 0.8, True)
        P.fill(ink, circle(78, m, 1.4))
        for a in (105, 120, 135):
            P.fill(ink, leaf(polar(o, 9, a), polar(o, 24, a), 3.4, 0, 0.6))
    elif kind == 'key':
        l_key(P, 33, 57, m, 24, ink)
        for x in (74, 80):
            line(P, ink, ngon((x, m), 3.6 if x == 74 else 2.4, 4, 0), 0.8, True)
        for r in (10, 16, 22):
            line(P, ink, arc(o, r, 90, 135, 20), 0.85)
    elif kind == 'wave':
        l_wave(P, 32, 57, m, 24, ink)
        l_wave(P, 71, 82, m, 14, ink)
        for r in (8, 13, 18, 23):
            line(P, ink, arc(o, r, 90, 135, 20), 0.85)
    elif kind == 'leaves':
        l_leaves(P, 33, 57, m, 24, ink)
        l_leaves(P, 71, 83, m, 16, ink)
        for a in (102, 118, 135):
            P.fill(ink, leaf(polar(o, 8, a), polar(o, 24, a), 4.0, 0.6, 0.55), rim=0.4)
    # Room for the studs.
    P.cut(circle(64.1, m, 4.6))
    line(P, ink, circle(64.1, m, 5.0), 0.7, True)
    return P


# ------------------------------------------------------------ what each table wears

LOOKS = {
    'classic-green': dict(a=e_flower, b=e_clover, link=l_key, band=GOLD, spray=TONE, corner='scroll', spray_emblem=e_flower, spray_r=11, panel='scoop', ring='petals', inlay='diamonds', inlay_inks=(THIRD, FOURTH), mount='scroll'),
    'black-marble': dict(a=e_clover, b=e_clover, link=l_chain, band=GOLD, spray=TONE, corner='key', spray_emblem=e_clover, spray_r=12, panel='cut', ring='rays', inlay='key', mount='key'),
    'jade-palace': dict(a=e_ruyi, b=e_ruyi, link=l_cloud, band=GOLD, spray=TONE, corner='scroll', spray_emblem=e_ruyi, spray_r=15, panel='ogee', ring='petals', inlay='clouds', mount='scroll'),
    'tokyo-night': dict(a=e_hemp, b=e_clover, link=l_stream, band=GOLD, spray=TONE, corner='wave', spray_emblem=e_hemp, spray_r=13, panel='scoop', ring='rays', inlay='scales', mount='wave'),
    'dubai-gold': dict(a=e_star, b=e_star, link=l_braid, band=GOLD, spray=TONE, corner='star', panel='step', panel_emblem=e_star, ring='stars', inlay='stars', mount='star'),
    'manhattan': dict(a=e_suit('spade'), b=e_suit('heart'), link=l_chain, band=GOLD, spray=TONE, corner='key', spray_emblem=e_suit('club'), spray_r=15, block=e_suit('diamond'), panel='cut', ring='rays', inlay='nails', mount='deco'),
    'ocean': dict(a=e_shell, b=e_shell, link=l_wave, band=GOLD, spray=TONE, corner='wave', spray_emblem=e_shell, spray_r=11, panel='scoop', ring='waves', inlay='rope', mount='wave'),
    'art-deco': dict(a=e_fan, b=e_clover, link=l_lines, band=GOLD, spray=GOLD, corner='deco', panel='step', panel_emblem=e_clover, block=e_clover, ring='rays', inlay='deco', mount='deco'),
    'midnight-club': dict(a=e_feather, b=e_clover, link=l_leaves, band=GOLD, spray=TONE, corner='scroll', spray_emblem=e_feather, spray_r=13, block=e_clover, panel='ogee', ring='petals', inlay='leaves', mount='leaves'),
    'saigon-lacquer': dict(a=e_drum, b=e_drum, link=l_teeth, band=GOLD, spray=TONE, corner='deco', spray_emblem=e_drum, spray_r=14, panel='scoop', ring='teeth', inlay='teeth', mount='key'),
    'calcutta-club': dict(a=e_paisley, b=e_sprig, link=l_vine, band=GOLD, spray=TONE, corner='scroll', spray_emblem=e_paisley, spray_r=13, block=e_sprig, panel='notch', panel_emblem=e_sprig, ring='petals', inlay='vine', inlay_inks=(GOLD, GOLD), mount='leaves', ra=9.0),
    'marina-teal': dict(a=e_tile, b=e_sprig, link=l_leaves, band=GOLD, spray=TONE, corner='scroll', spray_emblem=e_tile, spray_r=13, block=e_tile, panel='scoop', ring='leaves', inlay='quatrefoils', mount='leaves'),
    'season-hongkong': dict(a=e_bauhinia, ia=THIRD, b=e_clover, link=l_wave, band=GOLD, spray=TONE, corner='wave', spray_emblem=e_bauhinia, spray_r=14, ispray=THIRD, block=e_bauhinia, iblock=THIRD, panel='scoop', ipanel=THIRD, ring='waves', inlay='waves', mount='wave'),
    'season-tokyo': dict(a=e_maple, ia=THIRD, b=e_maple, ib=FOURTH, link=l_stream, band=GOLD, spray=TONE, corner='wave', spray_emblem=e_maple, spray_r=13, ispray=THIRD, block=e_maple, iblock=THIRD, panel='scoop', ipanel=THIRD, ring='waves', inlay='scales', mount='wave'),
    'season-dubai': dict(a=e_rose, ia=THIRD, b=e_star, link=l_braid, band=GOLD, spray=TONE, corner='star', panel='notch', ipanel=THIRD, block=e_star, ring='stars', inlay='stars', mount='star'),
    'season-taipei': dict(a=e_plum, ia=THIRD, b=e_ruyi, link=l_key, band=GOLD, spray=TONE, corner='key', spray_emblem=e_plum, spray_r=12, ispray=THIRD, block=e_plum, iblock=THIRD, panel='step', panel_emblem=e_plum, ipanel=THIRD, ring='key', inlay='key', mount='key'),
    'season-singapore': dict(a=e_orchid, ia=THIRD, b=e_sprig, link=l_vine, band=GOLD, spray=TONE, corner='scroll', spray_emblem=e_orchid, spray_r=13, ispray=THIRD, block=e_sprig, panel='ogee', ipanel=THIRD, ring='leaves', inlay='leaves', mount='leaves'),
    'season-hanoi': dict(a=e_lotus, ia=THIRD, b=e_sprig, link=l_petals, band=GOLD, spray=TONE, corner='scroll', spray_emblem=e_lotus, spray_r=14, ispray=THIRD, block=e_sprig, panel='scoop', ipanel=THIRD, ring='petals', inlay='petals', inlay_inks=(GOLD, THIRD), mount='leaves'),
}

# What each rack wears: the fronts (the border's band), the ledges and the rail (the frame's), the medallions (the
# ring's) and the cheeks (the mounts'). On a front TONE is what is carved from the rack's own wood.
RACKS = {
    'rack-walnut': dict(a=e_coin, b=e_coin, ra=10.4, rb=7.6, link=l_key, band=TONE, inlay='coins', mount='scroll', ring='petals'),
    'rack-rosewood': dict(a=e_ruyi, b=e_ruyi, ra=10.6, rb=7.6, link=l_cloud, band=TONE, inlay='clouds', inlay_inks=(GOLD, GOLD), mount='scroll', ring='petals'),
    'rack-trunk': dict(a=e_flower, b=e_clover, ra=10.2, rb=8.0, link=l_key, band=TONE, inlay='key', inlay_inks=(THIRD, THIRD), mount='key', ring='key'),
    'rack-lacquer': dict(a=e_fan, b=e_hemp, ra=9.4, rb=8.6, link=l_scales, reach=(15.4, 10.4), band=GOLD, inlay='waves', inlay_stop=True, mount='wave', ring='waves'),
    'rack-pearl': dict(plaques=True, a=e_plaque(THIRD, GOLD, cut_plum), b=e_plum, ib=FOURTH, ra=10.6, rb=7.4, link=l_vine, reach=(19.4, 8.6), band=GOLD, inlay='vine', mount='leaves', ring='leaves'),
    'rack-jade': dict(plaques=True, a=e_plaque(THIRD, GOLD, cut_ruyi), b=e_clover, ra=10.6, rb=8.0, link=l_key_pair, reach=(19.6, 10.2), band=TONE, inlay='key', mount='key', ring='key'),
    'rack-gilt': dict(plaques=True, a=e_plaque(THIRD, GOLD, cut_ruyi), b=e_ruby, ra=10.6, rb=5.6, link=l_cloud, reach=(19.4, 10.4), band=TONE, inlay='clouds', inlay_inks=(TONE, FOURTH), mount='scroll', ring='petals'),
}
