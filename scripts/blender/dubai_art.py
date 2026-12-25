"""What is carved, glazed, woven and engraved in the desert pavilion near Dubai, and the evening sky over its dunes.

    python dubai_art.py OUTDIR [art view]     dubai-art.webp, -art-a.webp and dubai-view.webp

There is no writing in this room: its walls speak in stars. GOLD is one exact colour, by which the game knows brass from paint
and makes it shine. The pieces named in LAID repeat: each is drawn on beyond its edges, so that one laid against the next shows
no seam.
"""
import math
import os
import sys

GOLD, GOLD2 = '#d9b05c', '#b98c3e'
TEAL, PETROL, SEA, IVORY, OCHRE, CLAY, INK = '#14737a', '#0d4652', '#3d9a96', '#f0e5cd', '#d69a3a', '#b4532c', '#15242a'
SAFFRON, PLUM = '#e08c22', '#642340'

LAID = {'star': (384, 384), 'bead': (256, 256), 'zellige': (448, 448), 'band': (512, 128), 'brocade': (256, 256)}
SIZES = {
    **LAID, 'spandrel': (520, 520), 'roundel': (300, 300), **{f'cush{i}': (260, 260) for i in range(4)}, 'runner': (640, 170), 'salver': (380, 380), 'door': (340, 770),
    'falcon': (300, 470), 'caravan': (1240, 270), 'glide': (230, 90), 'camp': (900, 190), 'pampas': (220, 440), 'oud': (250, 620), 'frond': (720, 190), 'bough': (300, 270), 'inlay': (380, 380),
}
W = H = 2048
SKY = (88.0, 80, -4.0, 50.0)            # the picture of the evening: how far off, how many degrees to each side, its foot and its top
SUN = (5.6, 1.15)                       # where the sun stands in it as you see it from Home: degrees to the right and above the horizon
SHINE = (2048, 576)


def layout():
    """Where each picture lies on its sheet: in pixels, how high the sheet is, and as shares of it."""
    from art_kit import regions, shelves
    at, used = shelves(SIZES, W, 8)
    assert used <= H, used
    return at, H, regions(at, W, H)


def repeat(size, draw, wrap=1):
    """A piece that meets itself: `draw(p, i, j)` is asked for every neighbour of the one kept."""
    from art_kit import Pen
    w, h = size
    p = Pen(w, h)
    for j in range(-wrap, wrap + 1):
        for i in range(-wrap, wrap + 1):
            with p.at(i * w, j * h):
                draw(p, i, j)
    return p


# ------------------------------------------------------------ stars

def khatam(x, y, r, turn=0.0):
    """The eight-pointed star of two squares, `r` out to its points."""
    k = r * math.sqrt(2) / 2 / math.cos(math.pi / 8)          # its inner corners
    return [(x + q * math.cos(a), y + q * math.sin(a)) for i in range(16) for q, a in ((r if i % 2 == 0 else k, turn + math.pi * i / 8),)]


def ngon(x, y, r, n, turn=0.0):
    return [(x + r * math.cos(turn + math.tau * i / n), y + r * math.sin(turn + math.tau * i / n)) for i in range(n)]


def strap(p, paths, w, wood='#9a6034'):
    """Strips of wood let into each other: a dark edge below, a rounded face, the light on its upper side."""
    from art_kit import blend
    dark, light = blend(wood, '#1c0d06', .72), blend(wood, '#ffd9a0', .55)
    for q in paths:
        p.line(q, w, dark, cap='butt')
    with p.at(-w * .07, -w * .09):
        for q in paths:
            p.line(q, w * .66, wood, cap='butt')
    with p.at(-w * .15, -w * .17):
        for q in paths:
            p.line(q, w * .22, light, .85, cap='butt')


def bead(p, x, y, r, wood='#a5683a'):
    from art_kit import blend
    p.dot(x, y, r, blend(wood, '#1c0d06', .7))
    p.dot(x - r * .08, y - r * .1, r * .84, wood, 1, ('rad', [(x - r * .4, y - r * .45), r * 1.25], [blend(wood, '#ffe2b0', .7), wood, blend(wood, '#1c0d06', .55)]))


def star(size):
    """Carved screens: stars that touch at their points, a turned ring in the heart of each, crosses between them."""
    from art_kit import poly
    w, h = size
    s = w / 2

    def draw(p, i, j):
        spots = [(s * (a + .5), s * (b + .5)) for b in range(2) for a in range(2)]
        fine = []
        for x, y in spots:
            for k in range(8):                                  # spokes from the ring to the star's inner corners
                a = math.pi / 8 + math.pi * k / 4
                r1 = s * .5 * math.sqrt(2) / 2 / math.cos(math.pi / 8)
                fine.append(poly([(x + s * .16 * math.cos(a), y + s * .16 * math.sin(a)), (x + r1 * math.cos(a), y + r1 * math.sin(a))], False))
            cx, cy = x + s / 2, y + s / 2                       # and across the crosses
            for k in range(4):
                a = math.pi / 4 + math.pi * k / 2
                fine.append(poly([(cx, cy), (cx + s * .30 * math.cos(a), cy + s * .30 * math.sin(a))], False))
        strap(p, fine, s * .040, '#8f5930')
        strap(p, [poly(ngon(x, y, s * .165, 8, math.pi / 8)) for x, y in spots], s * .046, '#9a6034')
        strap(p, [poly(khatam(x, y, s * .5)) for x, y in spots], s * .078, '#a0632f')
        for x, y in spots:
            bead(p, x + s / 2, y + s / 2, s * .062)
            for k in range(8):
                a = math.pi / 8 + math.pi * k / 4
                bead(p, x + s * .165 * math.cos(a), y + s * .165 * math.sin(a), s * .034)
    return repeat(size, draw).image()


def bead_(size):
    """Turned screens: spindles laid slantwise, a bead wherever they meet."""
    from art_kit import blend, poly
    w, h = size
    n = 2
    s = w / n

    def draw(p, i, j):
        for b in range(n):
            for a in range(n):
                x, y = s * a, s * b
                for d in (1, -1):
                    y0 = y if d > 0 else y + s
                    q = poly([(x, y0), (x + s, y0 + d * s)], False)
                    strap(p, [q], s * .062, '#8f5930')
                    for t in (.25, .75):
                        bead(p, x + s * t, y0 + d * s * t, s * .058)
        for b in range(n + 1):
            for a in range(n + 1):
                bead(p, s * a, s * b, s * .112)
                bead(p, s * (a + .5), s * (b + .5), s * .112)
    return repeat(size, draw).image()


def glaze(p, pts, c, r, x, y, cut=.9):
    """One piece of a mosaic: a shade of its own, a chipped edge, light caught by its glaze."""
    from art_kit import blend, poly
    g = r.uniform(-.16, .16)
    c = blend(c, '#ffffff' if g > 0 else '#000000', abs(g))
    a = r.uniform(0, 6.3)
    path = poly(pts)
    p.fill(path, c, 1, ('lin', [(x + 20 * math.cos(a), y + 20 * math.sin(a)), (x - 20 * math.cos(a), y - 20 * math.sin(a))], [blend(c, '#ffffff', .10), blend(c, '#000000', .10)]))
    p.line(path, 1.5, blend(c, '#000000', .38), .8)


def zellige(size):
    """A wall of cut tile, sixteen stars to the piece: a star in a ring of petals, ivory crosses, ochre and clay between."""
    from art_kit import Pen, random
    w, h = size
    n = 4
    s = w / n
    shades = [(random.Random(a * 31 + b * 17), a, b) for b in range(n) for a in range(n)]

    def draw(p, i, j):
        p.rect(-2, -2, w + 2, h + 2, '#cdbd9c')
        for r_, a, b in shades:
            r = random.Random(a * 31 + b * 17)
            x, y = s * (a + .5), s * (b + .5)
            R = s * .485
            k = R * math.sqrt(2) / 2 / math.cos(math.pi / 8)
            odd = (a + b) % 2
            for q in range(8):                                  # petals out to the star's points
                t = math.pi * q / 4
                glaze(p, [(x + s * .20 * math.cos(t - .30), y + s * .20 * math.sin(t - .30)), (x + k * .97 * math.cos(t - math.pi / 8), y + k * .97 * math.sin(t - math.pi / 8)), (x + R * .98 * math.cos(t), y + R * .98 * math.sin(t)),
                          (x + k * .97 * math.cos(t + math.pi / 8), y + k * .97 * math.sin(t + math.pi / 8)), (x + s * .20 * math.cos(t + .30), y + s * .20 * math.sin(t + .30))], (TEAL, PETROL)[(q + odd) % 2] if q % 2 else (SEA, TEAL)[odd], r, x, y)
            glaze(p, khatam(x, y, s * .205, math.pi / 8), IVORY, r, x, y)
            glaze(p, khatam(x, y, s * .105), (OCHRE, CLAY)[odd], r, x, y)
            # the cross at this star's lower right corner: an ivory star of four, its arms in clay and ochre
            cx, cy = x + s / 2, y + s / 2
            e = s * .5 - s * .5 / math.sqrt(2)
            for q in range(4):
                t = math.pi / 4 + math.pi * q / 2
                glaze(p, [(cx + s * .09 * math.cos(t - .8), cy + s * .09 * math.sin(t - .8)), (cx + e * 1.32 * math.cos(t - .42), cy + e * 1.32 * math.sin(t - .42)), (cx + e * 1.32 * math.cos(t), cy + e * 1.32 * math.sin(t)),
                          (cx + e * 1.32 * math.cos(t + .42), cy + e * 1.32 * math.sin(t + .42)), (cx + s * .09 * math.cos(t + .8), cy + s * .09 * math.sin(t + .8))], IVORY, r, cx, cy)
                t += math.pi / 4
                glaze(p, [(cx + s * .10 * math.cos(t - .5), cy + s * .10 * math.sin(t - .5)), (cx + s * .30 * math.cos(t - .20), cy + s * .30 * math.sin(t - .20)), (cx + s * .46 * math.cos(t), cy + s * .46 * math.sin(t)),
                          (cx + s * .30 * math.cos(t + .20), cy + s * .30 * math.sin(t + .20)), (cx + s * .10 * math.cos(t + .5), cy + s * .10 * math.sin(t + .5))], IVORY, r, cx, cy)
            glaze(p, ngon(cx, cy, s * .115, 8, math.pi / 8), (CLAY, OCHRE)[odd], r, cx, cy)
    return repeat(size, draw).image()


def band(size):
    """A frieze of cut tile between two rows of small ones."""
    from art_kit import poly, random
    w, h = size
    n = 4
    s = w / n

    def draw(p, i, j):
        if j:
            return
        r = random.Random(9)
        p.rect(-2, 0, w + 2, h, '#cdbd9c')
        for y0, y1 in ((0, 16), (h - 16, h)):
            for a in range(n * 4):
                x = s / 4 * a
                glaze(p, [(x + 1, y0 + 1.5), (x + s / 4 - 1, y0 + 1.5), (x + s / 4 - 1, y1 - 1.5), (x + 1, y1 - 1.5)], (OCHRE, PETROL, IVORY, PETROL)[a % 4], r, x, y0)
        y = h / 2
        p.rect(-2, 19, w + 2, h - 19, PETROL)
        for a in range(n):
            x = s * (a + .5)
            R = (h - 40) / 2
            glaze(p, [(x + R, y), (x + s / 2, y - R * .62), (x + s - R, y), (x + s / 2, y + R * .62)], (SEA, TEAL)[a % 2], r, x + s / 2, y)
            glaze(p, ngon(x + s / 2, y, R * .30, 4), OCHRE, r, x + s / 2, y)
            for q in (-1, 1):
                glaze(p, [(x + s / 2, y + q * R * .70), (x + s / 2 + R * .5, y + q * R), (x + s / 2 - R * .5, y + q * R)], IVORY, r, x, y)
            glaze(p, khatam(x, y, R), IVORY, r, x, y)
            glaze(p, khatam(x, y, R * .66, math.pi / 8), TEAL, r, x, y)
            glaze(p, khatam(x, y, R * .36), OCHRE if a % 2 else CLAY, r, x, y)
    return repeat(size, draw).image()


# ------------------------------------------------------------ carved plaster

LIME, SHADE = '#f6e4c4', '#a87c50'


def carve(p, shapes, lines=(), k=1.0):
    """Work that stands out from its ground: its shade below, a lit rim above."""
    from art_kit import blend
    with p.at(2.6 * k, 3.4 * k):
        for q in shapes:
            p.fill(q, '#6e4a2c', .55, blur=1.6 * k)
        for q, w in lines:
            p.line(q, w * 1.06, '#6e4a2c', .5, blur=1.5 * k)
    for q, w in lines:
        p.line(q, w, SHADE)
        p.line(q, w * .78, '#ecd2a8')
    with p.at(-.7 * k, -.9 * k):
        for q, w in lines:
            p.line(q, w * .30, '#fff3da', .9)
    for q in shapes:
        p.fill(q, '#edd4ab')
        p.line(q, 1.6 * k, SHADE, .8)
    with p.at(-.8 * k, -1.0 * k):
        for q in shapes:
            p.line(q, 1.2 * k, '#fff6e2', .85)


def leaflet(x, y, a, L, W, side=1):
    """A leaf of the arabesque: full on its outer side, its tip curled over."""
    from art_kit import spline
    c, s = math.cos(a), math.sin(a)
    at = lambda u, v: (x + u * c * L - v * side * s * W, y + u * s * L + v * side * c * W)
    return spline([at(0, 0), at(.16, .34), at(.42, .62), at(.72, .56), at(.96, .20), at(1.06, .44), at(1.02, -.06), at(.78, -.12), at(.46, -.10), at(.18, -.16)], True)


def coil(x, y, r0, turns, a0, side=1, n=40, end=.24):
    """A stem that winds inward."""
    out = []
    for i in range(n + 1):
        t = i / n
        r = r0 * (1 - (1 - end) * t ** .86)
        a = a0 + side * turns * math.tau * t
        out.append((x + r * math.cos(a), y + r * math.sin(a)))
    return out


def spandrel(size):
    """The corner over an arch, its right angle at the upper left: vines that wind down along the curve, a flower in each coil."""
    from art_kit import Pen, spline, walk
    w, h = size
    p = Pen(w, h)
    under, over, stems = [], [], []
    spots = [(.215, .215, .190, 1, 2.35), (.565, .150, .132, -1, -2.2), (.150, .565, .132, 1, -2.5), (.812, .104, .092, 1, 2.7), (.104, .812, .092, -1, 2.0), (.428, .402, .112, -1, 3.75), (.962, .060, .048, -1, 3.0), (.060, .962, .048, 1, 1.7)]
    for x, y, r, side, a0 in spots:
        x, y, r = w * x, h * y, w * r
        stem = spline(coil(x, y, r, 1.25, a0, side, end=.36))
        stems.append((stem, 2.4 + r * .075))
        for i, (a, b, t, u) in enumerate(walk(stem, max(9, round(r / 6.0)))[1:-1]):
            k = 1 - .42 * u
            out = -1 if i % 3 == 1 else 1                        # two leaves outside the coil, one inside
            under.append(leaflet(a, b, t - side * out * .66, r * .54 * k, r * .40 * k, -side * out))
        for i in range(8):                                       # the flower it ends in
            t = math.tau * i / 8
            over.append(spline([(x + r * q * math.cos(t + d), y + r * q * math.sin(t + d)) for q, d in ((.09, 0), (.22, -.33), (.34, 0), (.22, .33))], True))
        over.append(_disc(x, y, r * .10))
    for x, y, r in ((.395, .045, .016), (.045, .395, .016), (.700, .040, .013), (.040, .700, .013), (.375, .225, .017), (.225, .375, .017), (.690, .215, .012), (.215, .690, .012), (.560, .315, .013), (.315, .560, .013)):
        for i in range(3):                                       # buds where two coils leave room
            t = math.tau * i / 3 + .6
            under.append(_disc(w * x + w * r * .9 * math.cos(t), h * y + w * r * .9 * math.sin(t), w * r * .62))
    carve(p, under, stems, .8)
    carve(p, over, (), .8)
    return p.image()


def _disc(x, y, r):
    from art_kit import poly
    return poly(ngon(x, y, r, 24))


def roundel(size):
    """A round of carved plaster: a star of sixteen in a braided ring."""
    from art_kit import Pen, poly, spline
    w, _ = size
    p = Pen(w, w)
    c = w / 2
    p.dot(c, c, c * .985, SHADE)
    p.dot(c, c, c * .965, '#dcbd8e')
    shapes, lines = [], [(poly(ngon(c, c, c * .93, 48)), 7), (poly(ngon(c, c, c * .74, 48)), 5)]
    for s in (0, 1):
        lines.append((spline([(c + c * (.835 + .055 * math.sin(16 * t + math.pi * s)) * math.cos(t), c + c * (.835 + .055 * math.sin(16 * t + math.pi * s)) * math.sin(t)) for t in (math.tau * i / 128 for i in range(128))], True), 5))
    for i in range(16):
        a = math.tau * i / 16
        shapes.append(poly([(c + c * q * math.cos(a + d), c + c * q * math.sin(a + d)) for q, d in ((.28, 0), (.47, -.13), (.69, 0), (.47, .13))]))
        a += math.pi / 16
        shapes.append(poly([(c + c * q * math.cos(a + d), c + c * q * math.sin(a + d)) for q, d in ((.54, 0), (.62, -.07), (.71, 0), (.62, .07))]))
    shapes += [poly(khatam(c, c, c * .25)), _disc(c, c, c * .09)]
    carve(p, shapes, lines)
    return p.image()


# ------------------------------------------------------------ cloth

def cushion(k):
    """Silk: an embroidered star, a clouded weave, a vine, stripes."""
    def draw(size):
        from art_kit import Pen, blend, poly, spline, walk
        w, h = size
        ground = (SAFFRON, TEAL, '#c65a2c', IVORY)[k]
        p = Pen(w, h, ground)
        c = w / 2
        p.rect(0, 0, w, h, ground, 1, ('lin', [(0, 0), (w, h)], [blend(ground, '#ffffff', .10), ground, blend(ground, '#000000', .12)]))
        if k == 0:
            for i in range(-1, 6):
                for j in range(-1, 6):
                    x, y = w * (i + .5 * (j % 2)) / 4.5, h * j / 4.5
                    p.fill(poly(khatam(x, y, 9)), '#b86410', .8)
            p.dot(c, c, w * .40, '#9a4a12')
            p.dot(c, c, w * .375, ground)
            for i in range(16):
                a = math.tau * i / 16
                p.petal(c, c, a, w * .15, w * .35, w * .085, (IVORY, PLUM)[i % 2], '#7c3a10', .7)
            p.fill(poly(khatam(c, c, w * .185)), PLUM)
            p.line(poly(khatam(c, c, w * .185)), 2.4, IVORY)
            p.fill(poly(khatam(c, c, w * .10, math.pi / 8)), IVORY)
            p.dot(c, c, w * .035, SAFFRON)
        elif k == 1:                                             # ikat: the pattern's edges run
            r = random.Random(2)
            for x in range(0, w, 3):
                d = r.uniform(-6, 6)
                for y0 in (-1, 0, 1, 2):
                    for q, (c0, e) in enumerate((('#f0e5cd', .30), ('#0d4652', .235), ('#e08c22', .17), ('#f0e5cd', .09))):
                        u = abs(((x / w) * 2) % 1 - .5) * 2
                        t = e * (1 - u) ** .8 * h * .95
                        y = h * (y0 + (.5 if int(x / w * 2) % 2 else 0)) + d
                        if t > 2:
                            p.rect(x, y - t, x + 3.2, y + t, c0, .93)
        elif k == 2:
            stem = spline([(w * .5, h * .97), (w * .30, h * .72), (w * .68, h * .48), (w * .36, h * .25), (w * .52, h * .06)])
            p.line(stem, 4.5, '#5c1f1c')
            for i, (x, y, a, t) in enumerate(walk(stem, 15)[1:]):
                s = 1 if i % 2 else -1
                p.leaf(x, y, a + s * 1.0, w * .22, w * .075, (IVORY, SAFFRON, '#0d4652')[i % 3], s * .3, '#5c1f1c')
            for x, y in ((.5, .60), (.44, .37), (.58, .83)):
                p.rosette(w * x, h * y, w * .085, IVORY, '#5c1f1c', 8, SAFFRON)
        else:
            for i, (c0, t) in enumerate(((TEAL, .06), (OCHRE, .025), (CLAY, .05), (OCHRE, .025), (TEAL, .06))):
                for s in (0, 1):
                    y = h * (.14 + .09 * i) + s * h * .46
                    p.rect(0, y, w, y + h * t, c0)
                    if i == 2:
                        for x in range(0, w, 20):
                            p.fill(poly([(x, y + h * t / 2), (x + 10, y), (x + 20, y + h * t / 2), (x + 10, y + h * t)]), IVORY)
        p.line(poly([(5, 5), (w - 5, 5), (w - 5, h - 5), (5, h - 5)]), 4, blend(ground, '#000000', .35))
        return p.image()
    return draw


def brocade(size):
    """Saffron silk, a small star woven all over it."""
    from art_kit import poly
    w, h = size
    n = 2

    def draw(p, i, j):
        p.rect(-1, -1, w + 1, h + 1, '#d9841f')
        for b in range(n):
            for a in range(n):
                for dx, dy, r, c in ((0, 0, .40, '#f3bd5c'), (.5, .5, .22, '#a95310')):
                    x, y = w * (a + .5 + dx) / n, h * (b + .5 + dy) / n
                    p.fill(poly(khatam(x, y, w / n * r)), c, .85)
                    p.fill(poly(khatam(x, y, w / n * r * .62, math.pi / 8)), '#d9841f')
                    p.fill(poly(khatam(x, y, w / n * r * .34)), c, .9)
    return repeat(size, draw).image()


def runner(size):
    """The border that hangs down before a seat."""
    from art_kit import Pen, poly
    w, h = size
    p = Pen(w, h, '#8a2f24')
    for y0, y1, c in ((0, 10, OCHRE), (12, 20, PETROL), (h - 20, h - 12, PETROL), (h - 10, h, OCHRE)):
        p.rect(0, y0, w, y1, c)
    n = 8
    for i in range(n):
        x, y = w * (i + .5) / n, h / 2
        p.fill(poly([(x - w / n / 2, y), (x, y - h * .34), (x + w / n / 2, y), (x, y + h * .34)]), (TEAL, SAFFRON)[i % 2])
        p.fill(poly(khatam(x, y, h * .26)), IVORY)
        p.fill(poly(khatam(x, y, h * .17, math.pi / 8)), ('#8a2f24', PETROL)[i % 2])
        p.fill(poly(khatam(x, y, h * .08)), OCHRE)
        for s in (-1, 1):
            p.fill(poly([(x + w / n / 2 - 11, y + s * h * .33), (x + w / n / 2 + 11, y + s * h * .33), (x + w / n / 2, y + s * h * .15)]), IVORY)
    return p.image()


# ------------------------------------------------------------ brass and cedar

def salver(size):
    """A great tray of brass, engraved: rings of petals, a braid, a star of sixteen."""
    from art_kit import Pen, poly, spline
    w, _ = size
    p = Pen(w, w)
    c = w / 2
    p.dot(c, c, c * .99, GOLD)
    cut = '#6b4a1a'
    ring = lambda r, t: p.line(poly(ngon(c, c, c * r, 72)), t, cut)
    for r, t in ((.955, 3), (.92, 1.4), (.78, 1.6), (.745, 3), (.50, 3), (.475, 1.4), (.20, 2.4)):
        ring(r, t)
    for i in range(36):
        a = math.tau * i / 36
        q = [(c + c * r * math.cos(a + d), c + c * r * math.sin(a + d)) for r, d in ((.79, -.06), (.87, -.075), (.91, 0), (.87, .075), (.79, .06))]
        p.line(spline(q), 1.7, cut)
        p.dot(c + c * .84 * math.cos(a), c + c * .84 * math.sin(a), 2.4, cut)
    for s in (0, 1, 2):
        p.line(spline([(c + c * (.62 + .085 * math.sin(12 * t + math.tau * s / 3)) * math.cos(t), c + c * (.62 + .085 * math.sin(12 * t + math.tau * s / 3)) * math.sin(t)) for t in (math.tau * i / 144 for i in range(144))], True), 2.2, cut)
    for q, r, t in ((.46, 0, 2.6), (.46, math.pi / 16, 1.6), (.33, 0, 1.8), (.19, math.pi / 8, 2.2)):
        p.line(poly(khatam(c, c, c * q, r)), t, cut)
    for i in range(16):
        a = math.tau * (i + .5) / 16
        p.leaf(c + c * .21 * math.cos(a), c + c * .21 * math.sin(a), a, c * .15, c * .05, cut, 0, None, False)
    return p.image()


def door(size):
    """One leaf of a cedar door: strapwork round three great stars, brass studs at the crossings."""
    from art_kit import Pen, blend, poly, random
    w, h = size
    r = random.Random(4)
    p = Pen(w, h, '#7a4424')
    for i in range(170):                                         # its grain
        x = r.uniform(0, w)
        p.line(poly([(x, 0), (x + r.uniform(-5, 5), h)], False), r.uniform(.6, 2.2), ('#5c3018', '#96592f')[i % 2], .35)
    b = 26
    n = 3
    s = (w - 2 * b)
    sh = (h - 2 * b) / n
    for q in range(n):
        cx, cy = w / 2, b + sh * (q + .5)
        with p.clip(poly([(b, cy - sh / 2), (w - b, cy - sh / 2), (w - b, cy + sh / 2), (b, cy + sh / 2)])):
            p.rect(b, cy - sh / 2, w - b, cy + sh / 2, '#5a3018')
            lines = []
            for i in range(-1, 2):
                for j in range(-1, 2):
                    x, y = cx + i * s / 2, cy + j * sh / 2
                    k = .5 if (i + j) % 2 == 0 else .30
                    lines.append(poly(khatam(x, y, s * k)))
                    if k == .5:
                        lines.append(poly(khatam(x, y, s * .235, math.pi / 8)))
            strap(p, lines, 15, '#9c6236')
            p.fill(poly(khatam(cx, cy, s * .15)), '#b06f3c')
            p.line(poly(khatam(cx, cy, s * .15)), 3, '#3a1c0c')
            for i in range(8):
                a = math.pi * i / 4
                p.dot(cx + s * .5 * math.cos(a) * .985, cy + s * .5 * math.sin(a) * .985, 7, '#4a2c10')
                p.dot(cx + s * .5 * math.cos(a) * .985 - 1, cy + s * .5 * math.sin(a) * .985 - 1, 5.6, GOLD)
            p.dot(cx, cy, 13, '#4a2c10')
            p.dot(cx - 1, cy - 1.5, 11, GOLD)
    for y in [b / 2] + [b + sh * q for q in (1, 2)] + [h - b / 2]:
        p.rect(0, y - b / 2, w, y + b / 2, '#8a5029', 1, ('lin', [(0, y - b / 2), (0, y + b / 2)], ['#b0713f', '#8a5029', '#5a2f16']))
        for i in range(7):
            x = w * (i + .5) / 7
            p.dot(x + 1, y + 1.5, 8, '#3a1c0c')
            p.dot(x, y, 7, GOLD)
    for x0, x1 in ((0, b), (w - b, w)):
        p.rect(x0, 0, x1, h, '#8a5029', 1, ('lin', [(x0, 0), (x1, 0)], ['#b0713f', '#8a5029', '#5a2f16']))
    return p.image()


def inlay(size):
    """A table's top: a star of mother of pearl, camel bone and dark wood."""
    from art_kit import Pen, poly, random
    w, _ = size
    p = Pen(w, w, '#4a2614')
    c = w / 2
    r = random.Random(6)
    for i in range(32):
        a = math.tau * i / 32
        q = [(c + c * k * math.cos(a + d), c + c * k * math.sin(a + d)) for k, d in ((.80, 0), (.875, -.085), (.95, 0), (.875, .085))]
        glaze(p, q, (IVORY, '#cfe0d8')[i % 2], r, c, c)
    p.line(poly(ngon(c, c, c * .975, 8, math.pi / 8)), 3, GOLD)
    p.line(poly(ngon(c, c, c * .775, 72)), 3, GOLD)
    for i in range(16):
        a = math.tau * i / 16
        for k0, k1, k2, d, col in ((.40, .60, .745, .13, '#d8e6dc'), (.52, .66, .76, .075, '#b4532c')):
            t = a + (math.pi / 16 if col[1] == 'b' else 0)
            glaze(p, [(c + c * k * math.cos(t + e), c + c * k * math.sin(t + e)) for k, e in ((k0, 0), (k1, -d), (k2, 0), (k1, d))], col, r, c, c)
    glaze(p, khatam(c, c, c * .385), TEAL, r, c, c)
    glaze(p, khatam(c, c, c * .30, math.pi / 8), IVORY, r, c, c)
    glaze(p, khatam(c, c, c * .20), '#4a2614', r, c, c)
    glaze(p, khatam(c, c, c * .11, math.pi / 8), OCHRE, r, c, c)
    return p.image()


def oud(size):
    """A lute seen from the front: spruce, three roses, eleven strings, the pegs bent back."""
    from art_kit import Pen, poly, spline
    w, h = size
    p = Pen(w, h)
    c = w / 2
    body = spline([(c - 17, 205), (c - 52, 262), (c - 96, 350), (c - 116, 440), (c - 100, 540), (c - 48, 602), (c, 612), (c + 48, 602), (c + 100, 540), (c + 116, 440), (c + 96, 350), (c + 52, 262), (c + 17, 205)], True)
    p.fill(body, '#d9a560', 1, ('lin', [(c - 110, 0), (c + 110, 0)], ['#c78d48', '#e8bd7c', '#dcab68', '#b67c3c']))
    with p.clip(body):
        for i in range(60):
            p.line(poly([(c - 118 + i * 4, 190), (c - 118 + i * 4, 620)], False), .8, '#a8713a', .5)
    p.line(body, 6, '#4a2412')
    for x, y, r in ((c, 392, 37), (c - 46, 470, 17), (c + 46, 470, 17)):
        p.dot(x, y, r, '#2a140a')
        for k in range(8):
            a = math.pi * k / 4
            p.line(poly([(x, y), (x + r * math.cos(a), y + r * math.sin(a))], False), r * .10, '#e8cf9c')
        p.line(poly(khatam(x, y, r * .78)), r * .11, '#e8cf9c')
        p.line(poly(ngon(x, y, r, 32)), r * .16, '#5a2c14')
    p.fill(poly([(c - 17, 208), (c - 12, 60), (c + 12, 60), (c + 17, 208), (c + 12, 330), (c, 344), (c - 12, 330)]), '#2c160c', 1, ('lin', [(c - 16, 0), (c + 16, 0)], ['#4a2816', '#2c160c']))
    p.fill(poly([(c - 12, 62), (c - 9, 6), (c + 9, 6), (c + 12, 62)]), '#5a2c14')
    for i in range(6):
        y = 12 + i * 9
        for s in (-1, 1):
            p.line(poly([(c + s * 8, y), (c + s * 27, y - 1)], False), 4.4, '#3a1c0e')
            p.dot(c + s * 28, y - 1, 3.6, '#7a4422')
    p.rect(c - 40, 548, c + 40, 561, '#3a1c0e', r=5)
    for i in range(6):
        x0, x1 = c - 9 + 3.6 * i, c - 25 + 10 * i
        p.line(poly([(x0, 60), (x1, 552)], False), 1.3, '#f4ecd8', .9)
    return p.image()


# ------------------------------------------------------------ living things

def bird(p, x, y, k=1.0):
    """A falcon in her hood, looking to the left, her talons on whatever is at (x, y)."""
    from art_kit import blend, poly, spline
    slate, pale, bar = '#565a5c', '#f0e2c8', '#7a5c40'
    with p.at(x, y, 0, k):
        p.fill(spline([(6, -12), (32, -20), (52, 86), (46, 104), (24, 100)], True), slate, 1, ('lin', [(8, 0), (52, 0)], ['#6d7274', '#33383a']))            # her tail
        for i in range(5):
            p.line(poly([(17 + i * 4, 14 + i * 17), (43 + i * 2, 8 + i * 17)], False), 3, '#a9a294', .6)
        breast = spline([(-34, -196), (-56, -150), (-58, -90), (-36, -30), (-6, -6), (24, -22), (34, -90), (26, -180)], True)
        p.fill(breast, pale, 1, ('lin', [(-58, 0), (30, 0)], ['#fff4de', '#ecd8b4', '#b89c74']))
        with p.clip(breast):
            for j in range(12):
                for i in range(8):
                    a, b = -52 + i * 12 + (j % 2) * 6, -164 + j * 13
                    p.fill(poly([(a - 4.4, b), (a, b + 7), (a + 4.4, b), (a, b + 2)]), bar, .85)
        wing = spline([(2, -196), (38, -176), (58, -120), (60, -50), (50, 30), (34, 66), (24, 10), (0, -60), (-12, -130)], True)
        p.fill(wing, slate, 1, ('lin', [(-10, 0), (60, 0)], ['#7b8284', '#4a5052', '#262b2d']))
        with p.clip(wing):
            for i in range(9):
                p.line(spline([(-14 + i * 4, -150 + i * 17), (18 + i * 3, -128 + i * 18), (60, -146 + i * 20)]), 2.6, '#a5a89e', .62)
        p.line(wing, 2.2, '#22282a', .8)
        head = spline([(-36, -190), (-44, -222), (-30, -252), (0, -262), (28, -246), (36, -214), (28, -186), (-4, -176)], True)
        p.fill(head, pale)
        hood = spline([(-42, -214), (-32, -248), (0, -263), (29, -246), (37, -212), (30, -192), (4, -198), (-14, -204), (-24, -214)], True)
        p.fill(hood, '#8a2a1c', 1, ('lin', [(-40, -250), (36, -200)], ['#c24c2c', '#8a2a1c', '#4e150e']))
        p.line(spline([(-24, -214), (-14, -204), (4, -198), (30, -192)]), 3.4, GOLD)
        p.dot(-6, -226, 9, '#a83822')
        p.line(poly(khatam(-6, -226, 9)), 1.6, GOLD)
        for a in (-.5, 0, .5):                                    # its plume
            p.line(spline([(2, -262), (4 + 12 * a, -280), (6 + 34 * a, -296)]), 3.2, ('#e8c46a', '#14737a', '#e08c22')[int(a * 2) + 1])
        p.dot(2, -263, 4, GOLD)
        p.fill(spline([(-42, -222), (-58, -216), (-62, -200), (-52, -206), (-40, -206)], True), '#3a3f40', 1, ('lin', [(-62, 0), (-40, 0)], ['#24282a', '#d0a83c']))
        for q in (-22, 8):
            for d in (-8, 0, 8):
                p.line(spline([(q + d * .4, -14), (q + d, 2), (q + d * 1.4, 12)]), 6.5, '#d8a83c')
                p.line(poly([(q + d * 1.4, 11), (q + d * 1.7, 18)], False), 3, '#1d1a16')
            p.line(poly([(q - 6, -10), (q + 8, -12)], False), 5, '#5a3018')
        p.line(spline([(10, -8), (24, 20), (8, 44), (22, 74)]), 3, '#5a3018')


def falcon(size):
    from art_kit import Pen
    w, h = size
    p = Pen(w, h)
    bird(p, w * .50, h * .705, 1.05)
    return p.image()


def glide(size):
    """A falcon on the wind, seen from below against the light."""
    from art_kit import Pen, poly, spline
    w, h = size
    p = Pen(w, h)
    c = w / 2
    for s in (-1, 1):
        p.fill(spline([(c, h * .40), (c + s * 34, h * .26), (c + s * 74, h * .16), (c + s * 112, h * .34), (c + s * 80, h * .38), (c + s * 44, h * .54), (c + s * 6, h * .64)], True), '#4a2c26')
        for i in range(6):
            p.line(poly([(c + s * (52 + i * 9), h * (.42 - i * .012)), (c + s * (60 + i * 9), h * (.26 + i * .006))], False), 2, '#8a5a44', .8)
    p.fill(spline([(c - 8, h * .34), (c, h * .20), (c + 8, h * .34), (c + 7, h * .66), (c + 13, h * .92), (c - 13, h * .92), (c - 7, h * .66)], True), '#3c231f')
    return p.image()


def camel(p, x, y, k, step, rider=None, load=None):
    """A camel walking to the right, its soles on (x, y), against the light: nearly dark, a warm edge along its back."""
    from art_kit import spline
    c, back, rim = '#5a3428', '#43261f', '#ffb766'
    with p.at(x, y, 0, k):
        for i, (hx, far) in enumerate(((-38, 1), (30, 1), (-30, 0), (40, 0))):          # legs, the far pair darker
            s = math.sin(step + (0, math.pi, math.pi, 0)[i]) * 13
            p.swell(spline([(hx, -66), (hx + s * .5 + 3, -36), (hx + s, -3)]), 14, 5.5, back if far else c)
            p.fill(spline([(hx + s - 6, 0), (hx + s - 3, -6), (hx + s + 7, -5), (hx + s + 9, 0)], True), back if far else c)
        body = spline([(-58, -72), (-60, -96), (-40, -112), (-18, -122), (-4, -146), (10, -122), (34, -112), (50, -104), (58, -84), (44, -62), (8, -54), (-36, -56)], True)
        p.fill(body, c, 1, ('lin', [(0, -146), (0, -54)], ['#8a5638', '#5a3428', '#3a201a']))
        neck = spline([(48, -104), (70, -92), (86, -104), (90, -134), (84, -158), (96, -166), (100, -150), (102, -118), (92, -84), (66, -70), (46, -74)], True)
        p.fill(neck, c)
        p.fill(spline([(82, -152), (88, -170), (104, -172), (124, -160), (122, -152), (102, -150)], True), c)
        p.line(spline([(-58, -80), (-66, -62), (-62, -44)]), 4, back)
        p.line(spline([(-58, -96), (-40, -113), (-18, -123), (-4, -147), (10, -123), (34, -113), (50, -105), (70, -93), (85, -105), (89, -134), (83, -158), (90, -171), (104, -173), (122, -161)]), 2.4, rim, .85)
        if load or rider:
            q = spline([(-30, -120), (-6, -152), (22, -122), (28, -84), (0, -78), (-34, -84)], True)
            p.fill(q, load or '#8a2a22')
            for i in range(8):
                p.line(spline([(-31 + i * 8.2, -83 + (i % 2)), (-31 + i * 8.2, -74)]), 2.4, ('#e08c22', '#f0e5cd')[i % 2])
            p.line(spline([(-31, -96), (0, -90), (27, -96)]), 4, '#e0a040')
        if rider:
            p.fill(spline([(-16, -146), (-12, -178), (-4, -190), (8, -188), (14, -172), (14, -146), (0, -140)], True), rider)
            p.dot(1, -197, 8.4, '#6e432c')
            p.fill(spline([(-9, -186), (-10, -200), (0, -209), (10, -201), (8, -194), (0, -199), (-5, -186)], True), '#f4e8d2')
            p.line(spline([(-16, -146), (-12, -178), (-5, -188), (-9, -198), (0, -209)]), 2, rim, .9)


def caravan(size):
    """Seven camels and the man who leads them, along the crest of a dune."""
    from art_kit import Pen, poly, spline
    w, h = size
    p = Pen(w, h)
    y = h - 6
    k = .98
    n = 7
    for i in range(n):
        x = 74 + i * 156
        camel(p, x, y, k * (1.0, .96, 1.03, .92, 1.0, .97, 1.04)[i], 1.7 * i, (None, '#e8dcc4', None, '#c9a06a', None, None, '#f0e6d0')[i], ('#6a2a3c', None, '#1f5a5e', None, '#b0601e', '#7a2a22', None)[i])
        if i < n - 1:
            p.line(spline([(x + 122 * k, y - 152 * k), (x + 138, y - 96), (x + 156 - 58, y - 92)]), 1.8, '#3c231c')
    x = 1168                                                      # the guide, a staff in his hand
    p.fill(spline([(x - 15, y - 4), (x - 13, y - 62), (x - 6, y - 92), (x + 8, y - 92), (x + 15, y - 60), (x + 17, y - 4)], True), '#e6d6ba', 1, ('lin', [(x - 15, 0), (x + 17, 0)], ['#a88a68', '#f2e4c8']))
    p.swell(spline([(x - 4, y - 8), (x - 9, y)]), 7, 5, '#5a3428')
    p.swell(spline([(x + 6, y - 8), (x + 14, y)]), 7, 5, '#5a3428')
    p.dot(x + 2, y - 103, 9, '#6e432c')
    p.fill(spline([(x - 9, y - 88), (x - 10, y - 108), (x + 1, y - 117), (x + 12, y - 108), (x + 9, y - 102), (x, y - 106), (x - 5, y - 88)], True), '#f4e8d2')
    p.line(poly([(x + 24, y - 104), (x + 29, y)], False), 3, '#4a2a1c')
    p.line(spline([(x + 6, y - 78), (x + 18, y - 72), (x + 26, y - 74)]), 6, '#d8c6a4')
    p.line(spline([(x - 12, y - 66), (x - 28, y - 80), (x - 40, y - 140)]), 1.8, '#3c231c')
    return p.image()


def camp(size):
    """Black tents at the foot of the dunes, lit from inside, a fire before them, a few palms."""
    from art_kit import Pen, blend, poly, random, spline
    w, h = size
    p = Pen(w, h)
    r = random.Random(12)
    y = h - 14

    def palm(x, top, k):
        p.swell(spline([(x + 4 * k, y), (x - 3 * k, y - top * .5), (x, y - top)]), 7 * k, 4.4 * k, '#4a2e28')
        for i in range(15):
            a = -math.pi / 2 + (i / 14 - .5) * 4.5 + r.uniform(-.1, .1)
            L = r.uniform(30, 40) * k
            q = [(x, y - top), (x + L * .55 * math.cos(a), y - top + L * .60 * math.sin(a)), (x + L * math.cos(a), y - top + L * math.sin(a) * .7 + 12 * k * abs(math.cos(a)))]
            p.swell(spline(q), 5.5 * k, .8, ('#4c4a34', '#3a3a2e', '#6a5e3c')[i % 3])
    for x, t, k in ((60, 104, 1.0), (108, 128, 1.15), (150, 88, .85), (468, 118, 1.05), (498, 90, .8), (806, 124, 1.1), (850, 96, .9)):
        palm(x, t, k)
    for x, a, b in ((300, 116, 62), (640, 134, 70), (762, 80, 48)):
        roof = [(x - a, y - 6), (x - a * .62, y - b * .60), (x - a * .30, y - b * .94), (x, y - b * .72), (x + a * .32, y - b), (x + a * .64, y - b * .60), (x + a, y - 6)]
        inside = poly([(x - a * .78, y), (x - a * .62, y - b * .50), (x + a * .62, y - b * .50), (x + a * .78, y)])
        p.fill(inside, '#ffb04a', 1, ('lin', [(0, y - b * .5), (0, y)], ['#ff9a34', '#ffd27a', '#e88a34']))
        for q in range(5):
            u = x - a * .52 + a * 1.04 * q / 4
            p.line(poly([(u, y - b * .5), (u, y)], False), 3, '#4a2a1e')
        for u in (-.34, .16, .40):                                # people at coffee
            p.fill(spline([(x + a * u - 9, y), (x + a * u - 8, y - 16), (x + a * u, y - 24), (x + a * u + 8, y - 16), (x + a * u + 9, y)], True), '#5c3424')
            p.dot(x + a * u, y - 27, 5, '#4a2a1e')
        p.fill(poly(roof + [(x + a * .66, y - b * .42), (x - a * .66, y - b * .42)]), '#3a2420', 1, ('lin', [(0, y - b), (0, y - b * .4)], ['#7a4a38', '#33201e']))
        for t in (.22, .40):
            p.line(poly([(u_, v_ + b * t * .55) for u_, v_ in roof[1:-1]], False), 3, '#a86a44', .7)
        for s in (-1, 1):
            p.line(poly([(x + s * a, y - 6), (x + s * (a + 26), y + 2)], False), 1.6, '#4a2e28')
    x = 470
    p.dot(x, y - 10, 34, '#ff9a34', .30, blur=9)
    p.fill(spline([(x - 11, y), (x - 9, y - 14), (x - 2, y - 32), (x + 3, y - 18), (x + 8, y - 24), (x + 11, y)], True), '#ffd070')
    for i in range(3):
        p.line(poly([(x - 14 + i * 4, y + 1), (x + 12 - i * 3, y - 5)], False), 3, '#3a201a')
    return p.image()


def pampas(size):
    """Plumes of tall dry grass."""
    from art_kit import Pen, blend, random, spline, walk
    w, h = size
    p = Pen(w, h)
    r = random.Random(3)
    for i in range(9):
        u = (i - 4) / 4 + r.uniform(-.08, .08)
        stem = spline([(w * .5 + u * 9, h - 2), (w * .5 + u * 34, h * .62), (w * (.5 + .36 * u), h * (.16 + .10 * abs(u) + r.uniform(0, .08)))])
        pts = walk(stem, 60)
        p.line(stem, 2, '#a88a5c')
        c = ('#efdcb8', '#e2c596', '#d8b684')[i % 3]
        for j, (x, y, a, t) in enumerate(pts[26:]):
            k = math.sin(math.pi * (.06 + .94 * j / 34)) ** .7
            for q in range(7):
                s = r.uniform(-1, 1)
                L = 34 * k * r.uniform(.6, 1.1)
                b = a + s * .75
                p.line(spline([(x, y), (x + L * .6 * math.cos(b), y + L * .6 * math.sin(b)), (x + L * math.cos(b) + 3 * s, y + L * math.sin(b) + 7 * k)]), 1.3, blend(c, '#fff6e2' if s < 0 else '#9a7448', r.uniform(0, .5)), .8)
    return p.image()


# ------------------------------------------------------------ the evening

def horizon(w, h):
    """How a direction (degrees to the right of straight ahead, a height in the room's units at the picture's distance) falls on the picture."""
    return lambda a, y: (w * (.5 + a / (2 * SKY[1])), h * (1 - (y - SKY[2]) / (SKY[3] - SKY[2])))


def sky(size):
    """The hour the sun touches the dunes: gold along the ground, coral over it, violet above, thin cloud lit from below."""
    import numpy as np
    from PIL import Image
    from art_kit import Pen
    from room_art import noise
    w, h = size
    at = horizon(w, h)
    far = SKY[0] + 16.0                                            # from where you look at Home
    top = lambda deg: 3.7 + far * math.tan(math.radians(deg))
    y = np.arange(h, dtype=np.float32)[:, None]
    x = np.arange(w, dtype=np.float32)[None]
    el = np.degrees(np.arctan((SKY[3] - (y + .5) / h * (SKY[3] - SKY[2]) - 3.7) / far))          # height over the horizon
    az = (x + .5 - w / 2) / w * 2 * SKY[1]
    near = np.exp(-((az - SUN[0]) / 30.0) ** 2)                                                   # toward the sun
    E = (-3, 0, 1.6, 3.6, 6.2, 9.5, 14, 20, 27)
    warm = ('#ffd98c', '#ffe09a', '#ffcf78', '#ffb060', '#fb8f5c', '#e8727a', '#ab5f98', '#5f4f98', '#323478')
    cool = ('#eab08c', '#f0b48e', '#eaa088', '#db8a8c', '#c47894', '#a0699a', '#76589a', '#4b478c', '#2a2f6c')
    rgb = lambda c: [int(c[i:i + 2], 16) for i in (1, 3, 5)]
    ramp = lambda cs: np.stack([np.interp(el[:, 0], E, [rgb(c)[k] for c in cs]) for k in range(3)], -1)[:, None]
    a = ramp(cool) * (1 - near[..., None]) + ramp(warm) * near[..., None]
    d = np.hypot((az - SUN[0]), (el - SUN[1]) * 1.15)
    for c, k in (('#ffbe62', .62 * np.exp(-(d / 7.0) ** 1.4)), ('#ffefc4', np.exp(-(d / 2.3) ** 1.5))):          # its glow
        a = a * (1 - k[..., None]) + np.array(rgb(c), np.float32) * k[..., None]
    # cloud: long streaks, coral below and mauve above, gold near the sun
    n = noise(w, h, 7, 3, 6, .55, 5.5)
    n2 = noise(w, h, 19, 5, 6, .55, 7.0)
    streak = np.clip((n * .6 + n2 * .4 - .50) / .16, 0, 1) * np.clip((el - 2.2) / 2.5, 0, 1) * np.clip((25 - el) / 9, 0, 1)
    under = np.clip((np.roll(n, -5, 0) - n) * 9 + .5, 0, 1)
    lit = np.array(rgb('#ffb27a'), np.float32) * (1 - near[..., None]) + np.array(rgb('#ffd890'), np.float32) * near[..., None]
    dusk = np.array(rgb('#8a5c96'), np.float32) * (1 - near[..., None]) + np.array(rgb('#d9767a'), np.float32) * near[..., None]
    c = lit * under[..., None] + dusk * (1 - under[..., None])
    k = (streak * .72)[..., None]
    a = a * (1 - k) + c * k
    im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).convert('RGBA')
    p = Pen(w, h, ss=3)
    u = w / (2 * SKY[1])                                            # a degree
    for az_, el_, r in ((-10.4, 9.2, .10), (-21.0, 12.0, .07), (9.0, 15.0, .07), (-33.0, 14.0, .06), (27.0, 18.0, .08), (-47.0, 11.0, .06), (44.0, 13.0, .06), (62.0, 17.0, .07), (-66.0, 16.0, .07)):
        x, y = at(az_, top(el_))
        p.dot(x, y, max(1.1, r * u), '#fff8e6', .95)
    im.alpha_composite(p.image())
    return im.convert('RGB')


# ------------------------------------------------------------ the sheets

def _gulf(name):
    import fahidi_art
    return getattr(fahidi_art, name)


PICS = {
    'star': star, 'bead': bead_, 'zellige': zellige, 'band': band, 'brocade': brocade, 'spandrel': spandrel, 'roundel': roundel, **{f'cush{i}': cushion(i) for i in range(4)}, 'runner': runner, 'salver': salver,
    'door': door, 'falcon': falcon, 'caravan': caravan, 'glide': glide, 'camp': camp, 'pampas': pampas, 'oud': oud, 'frond': lambda s: _gulf('frond')(s), 'bough': lambda s: _gulf('bough')(s), 'inlay': inlay,
}


def art(out):
    from art_kit import sheet
    at, h, _ = layout()
    return sheet({k: PICS[k](SIZES[k]) for k in SIZES}, at, W, h, f'{out}/dubai-art', 82)


def view(out):
    f = f'{out}/dubai-view.webp'
    im = sky(SHINE)                     # nothing but the sky: the pool mirrors the whole sheet
    im.save(f, 'WEBP', quality=90, method=6)
    print('dubai-view', im.size, os.path.getsize(f) // 1024, 'KB')


if __name__ == '__main__':
    out, what = sys.argv[1], sys.argv[2:] or ['art', 'view']
    os.makedirs(out, exist_ok=True)
    for w in what:
        globals()[w](out)
