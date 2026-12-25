"""What is pressed into the middle of each table's cloth: one world unit square that repeats on every side.

Drawn mostly in line, so that the cloth stays calm under the tiles; only the season cloths carry a little colour.
"""
import math
import random

import numpy as np

from sheet import FOURTH, GOLD, THIRD, TONE, Cloth, circle, dashes, leaf, line, ngon, polar, ribbon, rot, rrect, spline, star


def at(pts, x, y, s=1.0, deg=0.0, flip=False):
    a = math.radians(deg)
    return [(x + s * q[0], y + s * q[1]) for q in (rot((-p[0] if flip else p[0], p[1]), a) for p in pts)]


def arc(c, r, a0, a1, n=40, ry=None):
    ry = r if ry is None else ry
    return [(c[0] + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)), c[1] + ry * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]


def spiral(c, r0, r1, a0, turns, n=60, grow=1.25):
    return [polar(c, r0 + (r1 - r0) * (i / n) ** grow, a0 + 360 * turns * i / n) for i in range(n + 1)]


def field():
    return Cloth(100, 100, True, True)


def spots(step=50, half=True):
    """The places of a motif that repeats every `step`, every other column dropped by half."""
    n = 100 // step
    for i in range(n):
        for j in range(n):
            yield (i + 0.5) * step, (j + (0.0 if half and i % 2 else 0.5)) * step, i, j


def key(P, ink, c, s, w, flip=False):
    """A square spiral, `s` wide."""
    h, g = s / 2, s / 5.2
    pts = [(-h, h), (-h, -h), (h, -h), (h, h), (-h + 2 * g, h), (-h + 2 * g, -h + 2 * g), (h - 2 * g, -h + 2 * g), (h - 2 * g, h - 2 * g)]
    line(P, ink, at(pts, *c, flip=flip), w)


def petals(P, ink, c, r, n, wide, a0=0.0, hole=0.16, vein=0.0, fat=0.55):
    """A flower of n pointed petals."""
    for k in range(n):
        a = a0 + 360 * k / n
        P.fill(ink, leaf(polar(c, r * hole, a), polar(c, r, a), r * wide, 0, fat), rim=0.55)
        if vein:
            P.ridge([polar(c, r * (hole + 0.12), a), polar(c, r * 0.72, a)], vein)


# ------------------------------------------------------------ the twelve tables


def classic_green():
    """Octagons and squares, as on an old brocade: a key spiral and a flower by turns."""
    P = field()
    for x, y, i, j in spots(half=False):
        line(P, TONE, ngon((x, y), 23.2 / math.cos(math.pi / 8), 8, 22.5), 1.15, True)
        line(P, TONE, ngon((x, y), 19.6 / math.cos(math.pi / 8), 8, 22.5), 0.7, True)
        if (i + j) % 2:
            key(P, TONE, (x, y), 17, 1.35)
        else:
            petals(P, TONE, (x, y), 14.6, 4, 0.52, 45, 0.2, 0.7)
            petals(P, TONE, (x, y), 11.2, 4, 0.3, 0, 0.3)
            line(P, TONE, circle(x, y, 1.6), 0.8, True)
        q = (x - 25, y - 25)
        line(P, TONE, ngon(q, 9.0 * math.sqrt(2) * 0.985, 4, 0), 1.15, True)
        petals(P, TONE, q, 7.4, 4, 0.56, 0, 0.12)
    return P


def black_marble():
    """Suede quilted in diamonds, a small clover where the seams cross."""
    P = field()
    for k in (-100, -50, 0, 50, 100, 150):
        for s in (1, -1):
            a, b = ((k, 0), (k + 100, 100)) if s > 0 else ((k + 100, 0), (k, 100))
            line(P, TONE, [a, b], 1.5)
            n = (0.7071, -0.7071 * s)
            for o in (-2.9, 2.9):
                dashes(P, TONE, (a[0] + n[0] * o, a[1] + n[1] * o), (b[0] + n[0] * o, b[1] + n[1] * o), 0.62, 2.3, 1.7)
    for i in range(4):
        for j in range(4):
            if (i + j) % 2 == 0:
                c = (i * 25, j * 25)
                P.cut(circle(*c, 6.4))
                for a in (0, 90, 180, 270):
                    P.fill(TONE, circle(*polar(c, 2.75, a), 2.15), rim=0.35)
                line(P, TONE, ngon(c, 6.6, 4, 0), 0.7, True)
    return P


CLOUD = [
    (spiral((0.0, 0.0), 0.05, 0.36, 180, 1.75, 70), 1.0),
    (spline([(-0.33, 0.12), (-0.05, 0.5), (0.45, 0.42), (0.9, 0.3), (1.35, 0.52), (1.9, 0.36)]), 1.0),
    (spiral((0.62, -0.06), 0.04, 0.27, 180, 1.5, 60), 0.95),
    (spiral((-0.56, 0.14), 0.03, 0.2, 10, -1.4, 50), 0.9),
    (spline([(0.92, 0.0), (1.12, 0.16), (1.42, 0.12), (1.66, -0.04)]), 0.7),
]


def cloud(P, ink, x, y, s, w, deg=0, flip=False):
    """A curl of auspicious cloud, two smaller ones beside it, and a long tail."""
    for pts, k in CLOUD:
        P.stroke(ink, at(pts, x, y, s, deg, flip), [w * k * 0.9, w * k, w * k, w * k * 0.55])


def jade_palace():
    """Clouds that drift both ways, small ruyi heads between them."""
    P = field()
    for x, y, f in ((18, 20, False), (82, 45, True), (18 + 2, 70, False), (82 - 2, 95, True)):
        cloud(P, TONE, x, y, 21, 1.5, 0, f)
    for x, y, d in ((66, 21, 0), (33, 46, 180), (68, 71, 0), (31, 96, 180)):
        ruyi(P, TONE, x, y, 9.5, d, 1.1)
    return P


_half = [(0.0, 0.0), (0.16, 0.05), (0.36, 0.02), (0.53, -0.14), (0.55, -0.36), (0.42, -0.5), (0.27, -0.5), (0.33, -0.64), (0.3, -0.8), (0.16, -0.93), (0.0, -1.02)]
RUYI = spline(_half, n=8) + [(-x, y) for x, y in spline(_half, n=8)[::-1]]


def ruyi(P, ink, x, y, s, deg=0, w=1.2, inner=None):
    line(P, ink, at(RUYI, x, y, s, deg), w, True)
    for sg in (-1, 1):
        q = [(sg * a, b) for a, b in spiral((0.29, -0.25), 0.03, 0.17, 200, 1.2, 40)]
        P.stroke(inner or ink, at(q, x, y, s, deg), w * 0.8)
    P.stroke(inner or ink, at([(0, -0.2), (0, -0.46), (0, -0.78)], x, y, s, deg), [w * 0.5, w * 1.2, w * 0.4])


def tokyo_night():
    """Asanoha, the hemp leaf."""
    P = field()
    a, h = 100 / 5, 100 / 3  # four hundredths off the true shape, so that it closes on itself
    for j in range(-1, 7):
        for i in range(-1, 6):
            x = i * a + (a / 2 if j % 2 else 0)
            y = j * h / 2
            up = [(x, y), (x + a, y), (x + a / 2, y - h / 2)]
            down = [(x, y), (x + a, y), (x + a / 2, y + h / 2)]
            for t in (up, down):
                c = (sum(p[0] for p in t) / 3, sum(p[1] for p in t) / 3)
                for p, q in zip(t, t[1:] + t[:1]):
                    line(P, TONE, [p, q], 0.75)
                    line(P, TONE, [p, c], 0.95)
    return P


def khatam(c, r, a0=0.0):
    """An eight-pointed star made of two squares."""
    return star(c, r, 0.7654, 8, a0)


def dubai_gold():
    """Stars and crosses, laid like the straps of a carved door."""
    P = field()
    for x, y, _, _ in spots(half=False):
        c = (x, y)
        line(P, TONE, khatam(c, 23.4), 1.35, True)
        line(P, TONE, khatam(c, 18.4), 0.75, True)
        for a0 in (0, 45):
            line(P, TONE, ngon(c, 13.2, 4, a0), 1.0, True)
        petals(P, TONE, c, 6.8, 8, 0.42, 22.5, 0.2)
        # The cross left between four stars.
        q = (x - 25, y - 25)
        line(P, TONE, ngon(q, 8.6, 4, 45), 1.0, True)
        petals(P, TONE, q, 14.0, 4, 0.26, 0, 0.42)
        petals(P, TONE, q, 6.0, 4, 0.6, 45, 0.14)
    return P


def suit(P, ink, kind, x, y, s):
    """A card suit, `s` high, centred."""
    q = lambda pts: at(pts, x, y, s)
    if kind == 'diamond':
        P.fill(ink, q([p for a, b in (((0, -0.5), (0.38, 0)), ((0.38, 0), (0, 0.5)), ((0, 0.5), (-0.38, 0)), ((-0.38, 0), (0, -0.5))) for p in spline([a, ((a[0] + b[0]) / 2 * 0.86, (a[1] + b[1]) / 2 * 0.86), b], n=6)]))
    elif kind == 'heart':
        half = spline([(0, 0.48), (0.27, 0.16), (0.46, -0.12), (0.4, -0.37), (0.21, -0.45), (0.04, -0.35), (0, -0.25)], n=8)
        P.fill(ink, q(half + [(-a, b) for a, b in half[::-1]]))
    elif kind == 'spade':
        half = spline([(0, -0.5), (0.24, -0.2), (0.45, 0.06), (0.38, 0.28), (0.18, 0.3), (0.04, 0.18)], n=8)
        P.fill(ink, q(half + [(-a, b) for a, b in half[::-1]]))
        P.fill(ink, q([(0.0, 0.1), (0.05, 0.32), (0.18, 0.48), (-0.18, 0.48), (-0.05, 0.32)]))
    else:
        for c in ((0, -0.24), (0.24, 0.08), (-0.24, 0.08)):
            P.fill(ink, q(circle(*c, 0.215)))
        P.fill(ink, q(circle(0, 0, 0.12)))
        P.fill(ink, q([(0.0, 0.0), (0.05, 0.3), (0.17, 0.46), (-0.17, 0.46), (-0.05, 0.3)]))


def manhattan():
    """Argyle, with a card suit in every other diamond."""
    P = field()
    for k in (-100, -50, 0, 50, 100, 150):
        for s in (1, -1):
            a, b = ((k, 0), (k + 100, 100)) if s > 0 else ((k + 100, 0), (k, 100))
            for o in (-1.4, 1.4):
                line(P, TONE, [(a[0] + o * 0.7071, a[1] - o * 0.7071 * s), (b[0] + o * 0.7071, b[1] - o * 0.7071 * s)], 0.8)
            dashes(P, TONE, (a[0] + 25, a[1]), (b[0] + 25, b[1]), 0.7, 3.2, 2.45)
    kinds = ('spade', 'heart', 'club', 'diamond')
    for n, (x, y) in enumerate(((25, 0), (75, 0), (0, 25), (50, 25), (25, 50), (75, 50), (0, 75), (50, 75))):
        P.cut(circle(x, y, 9.4))
        suit(P, TONE, kinds[(n + n // 4 * 2) % 4], x, y, 12.5)
    return P


def scales(P, draw, r, rise):
    """Overlapping scales in rows from the top down, each row over the one above it."""
    wrap, P.wrap_y = P.wrap_y, False
    for j in range(-3, int(100 / rise) + 4):
        for i in range(round(50 / r)):
            draw((i * 2 * r + (r if j % 2 else 0), j * rise))
    P.wrap_y = wrap


def ocean():
    """Seigaiha: the blue sea and its waves."""
    P = field()
    r = 16.6667

    def wave(c):
        P.cut(circle(*c, r + 0.4))
        for k, w in ((1.0, 1.15), (0.76, 1.0), (0.52, 0.9), (0.28, 0.8)):
            line(P, TONE, circle(*c, r * k - 0.6), w, True)

    scales(P, wave, r, r / 2)
    return P


def art_deco():
    """Fans of the jazz age."""
    P = field()
    r = 25.0

    def fan(c):
        x, y = c
        P.cut(circle(*c, r + 0.2))
        line(P, TONE, circle(*c, r - 0.9), 1.2, True)
        line(P, TONE, circle(*c, r - 3.3), 0.65, True)
        # The rays rise from the foot of the fan, where the two below it meet.
        foot = (x, y + r * 0.02)
        for a in range(-90 - 72, -90 + 73, 18):
            line(P, TONE, [polar(foot, 7.2, a), polar(foot, r - 3.3, a)], 0.8)
        for a in range(-90 - 63, -90 + 64, 18):
            P.fill(TONE, leaf(polar(foot, 13.5, a), polar(foot, r - 5.0, a), 2.0, 0, 0.66))
        line(P, TONE, circle(*foot, 6.6), 1.1, True)
        P.fill(TONE, circle(*foot, 3.4))

    scales(P, fan, r, r / 2)
    return P


def ogee(P, ink, w, inset=0.0, only=None):
    """A lattice of pointed ovals, 50 wide and 100 high."""
    for k in range(4):
        x0 = k * 25
        up = k % 2
        pts = []
        for sg in (1, -1):
            side = [(sg * ((12.5 + 12.5 * math.cos(math.pi * t)) - inset), 50 * t) for t in np.linspace(-1, 1, 81) if 12.5 + 12.5 * math.cos(math.pi * t) > inset + 0.02]
            pts += side if sg > 0 else side[::-1]
        line(P, ink, at(pts, x0, 50 if up else 0), w, True)


def feather(P, x, y, s):
    """The eye of a peacock's feather, `s` from its heart to its tip, pointing up."""
    q = lambda pts: at(pts, x, y, s)
    drop = lambda k: q([(k * 0.52 * math.sin(t) * (0.8 + 0.2 * math.cos(t)), -k * (0.66 * math.cos(t) - 0.04) + 0.08) for t in np.linspace(0, 2 * math.pi, 60, endpoint=False)])
    for a in range(-90 - 152, -90 + 153, 19):
        L = 1.06 if abs(a + 90) < 60 else 0.98 if abs(a + 90) < 110 else 0.9
        P.fill(TONE, q(leaf(polar((0, 0.1), 0.6, a), polar((0, 0.1), L, a), 0.15, 0, 0.6)))
    line(P, TONE, drop(0.98), 1.1, True)
    P.fill(TONE, drop(0.66))
    P.cut(q(circle(0, 0.02, 0.2, ry=0.24)))
    P.fill(TONE, q(at(spline([(0, -0.5), (0.4, -0.1), (0.34, 0.34), (0, 0.16), (-0.34, 0.34), (-0.4, -0.1)], closed=True, n=6), 0, 0.04, 0.26)))


def midnight_club():
    """Damask: peacock feathers in a lattice of ogees."""
    P = field()
    ogee(P, TONE, 1.2, 0.9)
    ogee(P, TONE, 0.65, 3.2)
    for x, y in ((0, 0), (50, 0), (25, 50), (75, 50)):
        feather(P, x, y - 8, 15.5)
        P.stroke(TONE, [(x, y + 7), (x, y + 19), (x, y + 31)], [1.4, 1.2, 0.8])
        for sg in (-1, 1):
            P.fill(TONE, leaf((x, y + 25), (x + sg * 8.4, y + 13.5), 3.6, sg * -1.4, 0.5))
            P.fill(TONE, leaf((x, y + 32), (x + sg * 5.2, y + 23.5), 2.4, sg * -0.9, 0.5))
        P.fill(TONE, leaf((x, y - 28), (x, y - 40), 3.2))
    return P


def crane(P, ink, x, y, s, deg):
    """A long-billed bird in flight, as on the bronze drums."""
    q = lambda pts: at(pts, x, y, s, deg)
    P.fill(ink, q([(-0.62, 0.02), (-0.2, -0.1), (0.2, -0.08), (0.5, -0.02), (0.98, 0.03), (0.5, 0.07), (0.2, 0.1), (-0.2, 0.1), (-0.9, 0.2), (-0.72, 0.09)]))
    P.fill(ink, q([(0.1, -0.06), (-0.2, -0.52), (-0.42, -0.5), (-0.26, -0.08)]))
    P.fill(ink, q([(0.34, -0.03), (0.44, -0.26), (0.54, -0.02)]))


def saigon_lacquer():
    """The face of a Dong Son drum: a sun, rings of teeth, and birds that circle it."""
    P = field()
    for x, y in ((25, 25), (75, 75)):
        c = (x, y)
        for r, w in ((23.2, 1.2), (20.9, 0.6), (13.0, 0.6), (11.2, 0.6)):
            line(P, TONE, circle(*c, r, 120), w, True)
        for k in range(6):
            a = 60 * k
            crane(P, TONE, *polar(c, 16.9, a), 5.6, a + 90)
        for k in range(24):
            P.fill(TONE, circle(*polar(c, 12.1, 15 * k), 0.42))
        P.fill(TONE, star(c, 9.6, 0.42, 12, -90))
        P.cut(circle(*c, 2.4))
        P.fill(TONE, circle(*c, 1.5))
    for x, y in ((75, 25), (25, 75)):
        c = (x, y)
        line(P, TONE, circle(*c, 10.4), 0.8, True)
        P.fill(TONE, star(c, 8.4, 0.5, 8, -90))
        P.cut(circle(*c, 2.4))
        P.fill(TONE, circle(*c, 1.4))
        for k in range(8):
            a = 45 * k
            P.fill(TONE, leaf(polar(c, 12.4, a), polar(c, 18.4 if k % 2 == 0 else 15.8, a), 2.6))
    return P


BOTEH = spline([(0.0, 0.42), (0.25, 0.33), (0.36, 0.1), (0.31, -0.16), (0.16, -0.42), (0.01, -0.62), (-0.18, -0.71), (-0.35, -0.64), (-0.38, -0.5), (-0.27, -0.45), (-0.17, -0.5), (-0.16, -0.36), (-0.25, -0.16), (-0.34, 0.06), (-0.28, 0.3)], closed=True, n=8)


def paisley(P, ink, x, y, s, deg=0, flip=False, w=1.2, heart=None):
    """A paisley, `s` high, with a flower in its bowl."""
    q = lambda pts: at(pts, x, y, s, deg, flip)
    line(P, ink, q(BOTEH), w, True)
    inner = [(a * 0.7 + 0.005, (b + 0.02) * 0.72 + 0.02) for a, b in BOTEH if b > -0.5]
    line(P, ink, q(inner), w * 0.55, True)
    # Small leaves run up the back and over the head.
    out = [BOTEH[i] for i in range(0, len(BOTEH), 8)]
    for i in range(0, 8):
        a, b = BOTEH[i * 8 % len(BOTEH)], BOTEH[(i * 8 + 1) % len(BOTEH)]
        t = (b[0] - a[0], b[1] - a[1])
        L = math.hypot(*t)
        n = (t[1] / L, -t[0] / L)
        if n[0] * a[0] + n[1] * a[1] < 0:
            n = (-n[0], -n[1])
        P.fill(ink, q(circle(a[0] + n[0] * 0.095, a[1] + n[1] * 0.095, 0.042)))
    h = heart or ink
    for k in range(6):
        P.fill(h, q(leaf(polar((0.0, 0.1), 0.05, 60 * k - 90), polar((0.0, 0.1), 0.17, 60 * k - 90), 0.1, 0, 0.6)), rim=0.4)
    P.fill(h, q(circle(0.0, 0.1, 0.032)))
    for a, b, wd in (((0.03, -0.12), (0.02, -0.34), 0.09), ((0.06, -0.08), (0.17, -0.2), 0.07), ((-0.03, -0.08), (-0.12, -0.2), 0.07)):
        P.fill(ink, q(leaf(a, b, wd)))


def sprig(P, ink, c, r, a0=0):
    """A small flower with leaves on four sides."""
    petals(P, ink, c, r * 0.6, 6, 0.44, a0 - 90, 0.24)
    P.fill(ink, circle(*c, r * 0.1))
    for k in range(4):
        a = a0 + 45 + 90 * k
        P.fill(ink, leaf(polar(c, r * 0.66, a), polar(c, r * 1.12, a), r * 0.24))


def calcutta_club():
    """Paisleys that turn left and right, a flower between them."""
    P = field()
    for x, y, d, f in ((25, 27, 16, False), (75, 77, 16, False), (75, 27, -16, True), (25, 77, -16, True)):
        paisley(P, TONE, x, y, 34, d, f, 1.25)
    for x, y in ((0, 0), (50, 0), (0, 50), (50, 50)):
        sprig(P, TONE, (x, y + 1), 10, 0)
    return P


def marina_teal():
    """A tile from a Peranakan shophouse."""
    P = field()
    for x, y, _, _ in spots(half=False):
        c = (x, y)
        # Four broad petals and four narrow leaves round a rosette.
        for k in range(4):
            a = 90 * k
            pet = lambda s, o=0.0: at(spline([(0, -0.2), (0.3, -0.42), (0.36, -0.72), (0.12, -0.86), (0, -1.0), (-0.12, -0.86), (-0.36, -0.72), (-0.3, -0.42)], closed=True, n=7), *polar(c, o, a - 90), s, a)
            line(P, TONE, pet(20), 1.15, True)
            P.fill(TONE, pet(12.4, 3.6))
            P.fill(TONE, leaf(polar(c, 7.5, a + 45), polar(c, 24.5, a + 45), 5.2, 0, 0.5))
            P.ridge([polar(c, 10, a + 45), polar(c, 20, a + 45)], 0.6)
        P.cut(circle(*c, 5.2))
        petals(P, TONE, c, 4.6, 8, 0.5, 0, 0.2)
        # A quatrefoil where four tiles meet.
        q = (x - 25, y - 25)
        for a in (0, 90, 180, 270):
            line(P, TONE, arc(polar(q, 5.4, a), 5.0, a - 112, a + 112, 24), 1.0)
        petals(P, TONE, q, 4.6, 4, 0.56, 45, 0.2)
    return P


# ------------------------------------------------------------ the six seasons


def bauhinia(P, ink, c, r, turn=0.0, heart=GOLD):
    """The orchid tree's flower: five petals, long stamens on the lowest."""
    for k in range(5):
        a = turn + 72 * k - 90
        pts = at(spline([(0.1, 0.0), (0.42, -0.23), (0.8, -0.24), (1.0, -0.06), (0.98, 0.1), (0.78, 0.25), (0.42, 0.2)], closed=True, n=7), *c, r, a)
        P.fill(ink, pts, rim=0.7)
        for o in (-7, 5):
            P.ridge([polar(c, r * 0.3, a + o * 0.7), polar(c, r * 0.82, a + o)], 0.5)
    for k in range(5):
        a = turn + 72 * k - 54
        line(P, heart, spline([polar(c, r * 0.08, a), polar(c, r * 0.3, a + 6), polar(c, r * 0.46, a)]), 0.65)
        P.fill(heart, circle(*polar(c, r * 0.48, a), r * 0.045))
    P.fill(heart, circle(*c, r * 0.09), rim=0.4)


def hongkong():
    """Bauhinias over the waves of the harbour."""
    P = field()
    r = 12.5

    def wave(c):
        P.cut(circle(*c, r + 0.4))
        for k, w in ((1.0, 0.95), (0.68, 0.8), (0.36, 0.7)):
            line(P, TONE, circle(*c, r * k - 0.5), w, True)

    scales(P, wave, r, r / 2)
    for x, y, r_, t in ((27, 26, 17, 10), (77, 76, 17, -22), (79, 28, 10, 34), (26, 77, 10, -8)):
        P.cut(circle(x, y, r_ * 1.13))
        line(P, TONE, circle(x, y, r_ * 1.13), 0.7, True)
        bauhinia(P, THIRD, (x, y), r_, t)
    return P


MAPLE = [(-90, 1.0), (-81, 0.62), (-76, 0.6), (-68, 0.42), (-50, 0.86), (-46, 0.62), (-36, 0.56), (-26, 0.34), (-6, 0.66), (0, 0.46), (12, 0.38), (14, 0.22), (44, 0.38), (52, 0.18), (80, 0.1)]


def maple(P, ink, x, y, s, deg):
    half = [polar((0, 0), v, a) for a, v in MAPLE]
    pts = half + [(-a, b) for a, b in half[::-1]]
    P.fill(ink, at(pts, x, y, s, deg), rim=0.8)
    P.stroke(ink, at([(0, 0.05), (0.04, 0.3), (0.12, 0.5)], x, y, s, deg), [1.0, 0.7])
    for a, v in ((-90, 0.82), (-50, 0.68), (-130, 0.68), (-6, 0.46), (-174, 0.46)):
        P.ridge(at([(0, 0.0), polar((0, 0), v, a)], x, y, s, deg), 0.5)


def tokyo():
    """Maple leaves on a stream."""
    P = field()
    for k, (y, amp, ph) in enumerate(((8, 5, 0), (12, 5, 0), (16, 5, 0), (41, 6, 2.2), (45, 6, 2.2), (49, 6, 2.2), (53, 6, 2.2), (77, 5, 4.1), (81, 5, 4.1), (85, 5, 4.1))):
        line(P, TONE, [(x, y + amp * math.sin(2 * math.pi * x / 100 + ph) + 1.6 * math.sin(4 * math.pi * x / 100 + ph * 2)) for x in np.linspace(-2, 102, 90)], 0.85)
    for x, y, s, d, ink in ((24, 26, 15, 24, THIRD), (70, 12, 11.5, -40, FOURTH), (60, 55, 15.5, 160, THIRD), (90, 66, 10.5, 70, FOURTH), (16, 72, 12.5, -75, THIRD), (44, 92, 10.5, 15, FOURTH), (92, 32, 9.5, -10, THIRD), (38, 48, 8.5, 110, FOURTH)):
        maple(P, ink, x, y, s, d)
    return P


def rose(P, ink, c, r, turn=0.0):
    """A desert rose: blades of crystal folded round one another."""
    for n, k, wd, off in ((9, 1.0, 0.46, 0), (7, 0.76, 0.46, 18), (6, 0.52, 0.46, 40), (4, 0.3, 0.4, 10)):
        for i in range(n):
            a = turn + off + 360 * i / n
            P.fill(ink, leaf(polar(c, r * k * 0.08, a), polar(c, r * k, a), r * k * wd, r * k * 0.09, 0.66), rim=0.6)
            P.ridge(spline([polar(c, r * k * 0.3, a - 3), polar(c, r * k * 0.66, a - 5), polar(c, r * k * 0.95, a)]), 0.45)
    P.fill(ink, circle(*c, r * 0.06), rim=0.4)


def dubai():
    """Desert roses on wind-blown sand."""
    P = field()
    for i in range(16):
        y0 = i * 6.25
        line(P, TONE, [(x, y0 + 4.6 * math.sin(2 * math.pi * x / 100 + 0.5 * math.sin(2 * math.pi * y0 / 100)) + 1.8 * math.sin(4 * math.pi * x / 100 + 2 * math.pi * y0 / 100)) for x in np.linspace(-2, 102, 90)], 0.8)
    for x, y, r, t in ((26, 26, 14.5, 0), (76, 76, 14.5, 20), (78, 24, 8.6, 10), (24, 77, 8.6, 33)):
        P.cut(circle(x, y, r * 1.12))
        rose(P, THIRD if r > 10 else FOURTH, (x, y), r, t)
    return P


def blossom(P, ink, c, r, turn=0.0, heart=GOLD):
    """A plum blossom, wide open."""
    for k in range(5):
        a = turn + 72 * k - 90
        P.fill(ink, circle(*polar(c, r * 0.58, a), r * 0.42), rim=0.6)
    P.cut(circle(*c, r * 0.22))
    for k in range(15):
        a = turn + 24 * k - 90
        L = 0.56 if k % 3 == 0 else 0.46
        P.ridge([polar(c, r * 0.2, a), polar(c, r * L, a)], 0.42)
    P.fill(heart, circle(*c, r * 0.14))


def taipei():
    """Plum blossom on cracked ice."""
    P = field()
    from scipy.spatial import Voronoi

    rnd = random.Random(23)
    pts = []
    while len(pts) < 17:
        p = (rnd.uniform(0, 100), rnd.uniform(0, 100))
        if all(min(math.hypot((p[0] - q[0] + ox), (p[1] - q[1] + oy)) for ox in (-100, 0, 100) for oy in (-100, 0, 100)) > 19 for q in pts):
            pts.append(p)
    every = [(x + ox, y + oy) for ox in (-100, 0, 100) for oy in (-100, 0, 100) for x, y in pts]
    v = Voronoi(every)
    P.wrap_x = P.wrap_y = False
    for a, b in v.ridge_vertices:
        if a >= 0 and b >= 0:
            line(P, TONE, [tuple(v.vertices[a]), tuple(v.vertices[b])], 1.05)
    P.wrap_x = P.wrap_y = True
    # Blossoms sit where the cracks meet.
    knots = sorted({(round(x, 2), round(y, 2)) for x, y in v.vertices if 0 <= x < 100 and 0 <= y < 100})
    placed = []
    for x, y in rnd.sample(knots, len(knots)):
        if all(min(math.hypot(x - q[0] + ox, y - q[1] + oy) for ox in (-100, 0, 100) for oy in (-100, 0, 100)) > 33 for q in placed):
            placed.append((x, y))
    for i, c in enumerate(placed[:7]):
        r = (9.5, 7.2, 8.4)[i % 3]
        P.cut(circle(*c, r * 1.1))
        blossom(P, THIRD if i % 2 == 0 else FOURTH, c, r, rnd.uniform(0, 72))
    return P


def orchid(P, x, y, s, deg, ink=THIRD, lip=FOURTH):
    q = lambda pts: at(pts, x, y, s, deg)
    for a in (-90, 40, 140):
        P.fill(ink, q(leaf((0, 0), polar((0, 0), 1.0, a), 0.6, 0, 0.6)), rim=0.6)
    for a in (-22, -158):
        c = polar((0, 0), 0.56, a)
        P.fill(ink, q(circle(c[0], c[1], 0.5, 40, 0.44, math.radians(a))), rim=0.7)
        for d in (-11, 11):
            P.ridge(q([polar((0, 0), 0.34, a + d * 0.6), polar((0, 0), 0.82, a + d)]), 0.45)
    P.fill(lip, q(spline([(-0.16, -0.06), (0.16, -0.06), (0.34, 0.24), (0.14, 0.32), (0, 0.6), (-0.14, 0.32), (-0.34, 0.24)], closed=True, n=6)), rim=0.6)


def singapore():
    """Orchids on trailing stems among long leaves."""
    P = field()
    stems = (
        [(-4, 34), (16, 26), (36, 30), (54, 22), (70, 8)],
        [(46, 84), (62, 74), (80, 78), (98, 68), (112, 54)],
    )
    for pts in stems:
        s = spline(pts)
        P.stroke(TONE, s, [1.0, 1.3, 1.3, 1.0])
    for a, b, w, bend in (((8, 30), (-6, 56), 5.4, 3), ((22, 27), (34, 6), 5.6, -3), ((40, 28), (52, 52), 6.0, 3.5), ((60, 18), (84, 26), 5.0, -3), ((56, 78), (40, 60), 5.4, 3), ((70, 75), (82, 98), 6.0, -3), ((88, 74), (74, 52), 5.4, -3), ((100, 66), (112, 88), 5.4, 3), ((30, 29), (18, 50), 4.6, 2.4), ((78, 78), (62, 100), 4.8, 2.6)):
        P.fill(TONE, leaf(a, b, w, bend, 0.45), rim=0.5)
        P.ridge([a, ((a[0] * 0.3 + b[0] * 0.7), (a[1] * 0.3 + b[1] * 0.7))], 0.55)
    for x, y, s, d in ((14, 21, 10.5, 8), (35, 34, 11.5, -10), (55, 18, 9.6, 14), (66, 71, 11.5, 8), (86, 80, 10.4, -12), (4, 63, 9.6, 12)):
        orchid(P, x, y, s, d)
    return P


def lotus(P, ink, x, y, s, deg=0, heart=GOLD):
    """A lotus from the side, its foot at (x, y)."""
    q = lambda pts: at(pts, x, y, s, deg)
    for a, L, w in ((-90, 1.0, 0.36), (-70, 0.98, 0.34), (-110, 0.98, 0.34), (-50, 0.94, 0.34), (-130, 0.94, 0.34), (-30, 0.86, 0.3), (-150, 0.86, 0.3), (-12, 0.8, 0.24), (-168, 0.8, 0.24), (-79, 0.7, 0.36), (-101, 0.7, 0.36), (-56, 0.66, 0.32), (-124, 0.66, 0.32), (-90, 0.6, 0.34)):
        P.fill(ink, q(leaf(polar((0, 0), 0.05, a), polar((0, 0), L, a), w, 0, 0.58)), rim=0.75)
        if L > 0.75:
            P.ridge(q([polar((0, 0), L * 0.66, a), polar((0, 0), L * 0.88, a)]), 0.45)
    P.fill(heart, q(circle(0, 0.0, 0.16, ry=0.1)), rim=0.4)


def lotus_leaf(P, ink, x, y, rx, ry, tilt=0):
    c = (x, y)
    a = math.radians(tilt)
    rim = [rot((x + rx * (1 + 0.045 * math.sin(7 * t)) * math.cos(t), y + ry * (1 + 0.06 * math.sin(5 * t + 1)) * math.sin(t)), a, c) for t in np.linspace(0, 2 * math.pi, 90, endpoint=False)]
    P.cut([rot((x + (p[0] - x) * 1.07, y + (p[1] - y) * 1.12), 0, c) for p in rim])
    line(P, ink, rim, 1.1, True)
    o = rot((x + rx * 0.06, y - ry * 0.12), a, c)
    for i in range(11):
        t = 2 * math.pi * i / 11 + 0.2
        e = rot((x + rx * 0.86 * math.cos(t), y + ry * 0.86 * math.sin(t)), a, c)
        line(P, ink, [(o[0] + (e[0] - o[0]) * 0.16, o[1] + (e[1] - o[1]) * 0.16), e], 0.7)


def hanoi():
    """Lotus flowers and leaves on still water."""
    P = field()
    for y, x, L in ((6, 10, 30), (12, 30, 24), (40, 58, 34), (46, 82, 22), (56, 6, 30), (62, 24, 22), (90, 60, 34), (96, 80, 20), (30, 4, 18), (80, 52, 14)):
        line(P, TONE, [(x, y), (x + L, y)], 0.75)
    for x, y, rx, ry, t in ((66, 24, 17, 8, -6), (14, 74, 17, 8, 5), (44, 46, 11, 5, 4), (92, 97, 11, 5, -4)):
        lotus_leaf(P, TONE, x, y, rx, ry, t)
    for x, y, s, d in ((27, 38, 20, 0), (77, 88, 20, 0)):
        P.cut(at(circle(0, -0.42, 0.98, ry=0.68), x, y, s))
        lotus(P, THIRD, x, y, s, d)
    for x, y, h, d in ((50, 26, 15, 10), (100, 76, 15, -8)):
        P.stroke(TONE, [(x, y), (x + 1, y + 10)], [1.1, 0.8])
        q = lambda pts: at(pts, x, y, 1, d)
        for a, b, w in (((0, 0), (0, -h), h * 0.52), ((-0.8, 0), (-h * 0.2, -h * 0.76), h * 0.3), ((0.8, 0), (h * 0.2, -h * 0.76), h * 0.3)):
            P.fill(FOURTH, q(leaf(a, b, w, 0, 0.45)), rim=0.7)
    return P


FIELDS = {
    'classic-green': classic_green,
    'black-marble': black_marble,
    'jade-palace': jade_palace,
    'tokyo-night': tokyo_night,
    'dubai-gold': dubai_gold,
    'manhattan': manhattan,
    'ocean': ocean,
    'art-deco': art_deco,
    'midnight-club': midnight_club,
    'saigon-lacquer': saigon_lacquer,
    'calcutta-club': calcutta_club,
    'marina-teal': marina_teal,
    'season-hongkong': hongkong,
    'season-tokyo': tokyo,
    'season-dubai': dubai,
    'season-taipei': taipei,
    'season-singapore': singapore,
    'season-hanoi': hanoi,
}
