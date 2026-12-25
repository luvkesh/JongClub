"""The painted and inlaid ornament of the Jaipur haveli, and the dusk beyond its courtyard.

    python haveli_art.py OUTDIR [art view]     jaipur-art.webp, jaipur-art-a.webp, jaipur-view.webp

On the walls the ornament lies over the real marble and plaster (slot 'paint' in lit_haveli.py): stone inlay and gold leaf.
GOLD is one exact colour, by which the game knows leaf from paint and makes it shine.
"""
import math
import os
import sys

from arches import cusped

GOLD, GOLD2 = '#d9b05c', '#b98c3e'
MADDER, ROSE, CORAL, SAFFRON = '#a42c36', '#d4667a', '#cf5434', '#dc8a2a'
LAPIS, TURQ, JADE, LEAF, IVORY = '#24458c', '#23858a', '#2f7355', '#5c8248', '#f0e7d3'
S = 150                                        # picture dots a unit on the walls
# The arcade: an arch's width, its rise from the springing, half a bay, and how high the panel round it stands.
ARCH = dict(w=6.9, rise=3.3, half=4.05, high=3.9)

SIZES = {
    'spandrel': (608, 585), 'frieze': (608, 150), 'vine': (608, 64), 'peacock': (1200, 560), 'guldasta': (470, 820), 'pichwai': (470, 820),
    'iris': (240, 320), 'tulip': (240, 320), 'poppy': (240, 320), 'lily': (240, 320), 'jaal': (300, 300), 'star': (256, 256),
    'indigo': (256, 256), 'madder': (256, 256), 'marigold': (256, 256), 'pottery': (640, 300), 'door': (220, 220), 'rosette': (200, 200), 'runner': (608, 96),
}
# Three more stand where the shelves leave room under others: (left, top) and size.
TUCKED = {'bougain': ((1592, 330), (450, 485)), 'cypress': ((962, 602), (620, 212)), 'roses': ((1214, 1160), (824, 230))}
W = H = 2048


def layout():
    from art_kit import regions, shelves
    at, used = shelves(SIZES, W)
    assert used <= H, used
    for name, ((x, y), (w, h)) in TUCKED.items():
        at[name] = (x, y, x + w, y + h)
        clash = [k for k, (x0, y0, x1, y1) in at.items() if k != name and x0 < x + w and x < x1 and y0 < y + h and y < y1]
        assert not clash, (name, clash)
    return at, regions(at, W, H)


def inlay_vine(p, pts, w, color, edge, leafsize, colors, every=60, flip=1):
    """A stem with leaves to both sides and a little flower where it turns."""
    from art_kit import spline, walk, skia
    v = spline(pts)
    ln = skia.PathMeasure(v, False).getLength()
    p.swell(v, w, w * 0.55, color, n=max(12, round(ln / 5)))
    n = max(2, round(ln / every))
    for i, (x, y, a, s) in enumerate(walk(v, n)[1:-1]):
        side = flip * (1 if i % 2 else -1)
        p.leaf(x, y, a + side * 0.85, leafsize, leafsize * 0.42, color, 0.22 * side, edge, False)
        if i % 3 == 1:
            p.petal(x, y, a - side * 0.95, leafsize * 0.1, leafsize * 0.75, leafsize * 0.4, colors[i % len(colors)], edge)
    return v


def spandrel(size):
    """Half of the marble over an arch, from its point (left) to the middle of the pier (right)."""
    from art_kit import Pen, grown, math, poly, skia, walk
    p = Pen(*size)
    w, h = size
    arch = [(x * S, h - y * S) for x, y in cusped(ARCH['w'], ARCH['rise'])]
    shape = poly([(arch[0][0], h + 200)] + arch + [(arch[-1][0], h + 200)])
    E = GOLD
    # the frame: along the top, and beside the next panel
    for a, b, col in ((8, 5, GOLD), (17, 10, MADDER), (30, 3.5, GOLD)):
        p.rect(-2, a, w - a, a + b, col)
        p.rect(w - a - b, a, w - a, h, col)
    for i in range(41):
        if i * 15 < w - 20:
            p.dot(i * 15, 22, 2.6, IVORY)
        p.dot(w - 22, 22 + i * 15, 2.6, IVORY)
    # the field: a great flower, and stems from it into the narrow ends
    cx, cy = 446, 146
    room = skia.Op(poly([(-2, 40), (w - 40, 40), (w - 40, h + 5), (-2, h + 5)]), grown(shape, 44), skia.PathOp.kDifference_PathOp)
    with p.clip(room):
        for pts, f in (([(cx - 50, cy - 20), (354, 66), (270, 96), (196, 64), (120, 78), (54, 56), (0, 66)], 1),
                       ([(cx - 60, cy + 30), (350, 200), (300, 160), (262, 128)], -1),
                       ([(cx + 40, cy + 60), (528, 262), (500, 330), (540, 400), (528, 480), (546, 585)], -1),
                       ([(cx + 6, cy + 76), (452, 262), (470, 316), (462, 356)], 1),
                       ([(cx + 70, cy - 26), (540, 92), (528, 58), (484, 60)], 1)):
            inlay_vine(p, pts, 5, LEAF, E, 32, (ROSE, SAFFRON, TURQ), 30, f)
        for x, y, r, a, k in ((268, 92, 30, -1.4, 'poppy'), (120, 80, 27, -1.5, 'carnation'), (196, 62, 20, 1.5, 'bud'), (54, 58, 18, 1.4, 'bud'), (300, 164, 25, 2.2, 'carnation'), (354, 66, 19, -1.6, 'bud'),
                              (498, 330, 31, -2.7, 'poppy'), (540, 404, 26, -.4, 'carnation'), (524, 486, 28, -2.6, 'poppy'), (468, 318, 19, 2.6, 'bud'), (546, 560, 22, -1.4, 'carnation')):
            getattr(p, k)(x, y, r, a, {'poppy': CORAL, 'carnation': ROSE, 'bud': SAFFRON}[k], E)
        for k in range(12):
            a = 2 * math.pi * k / 12
            p.leaf(cx + 70 * math.cos(a), cy + 70 * math.sin(a), a, 32, 20, JADE, 0, E, False)
        p.dot(cx, cy, 75, GOLD)
        p.dot(cx, cy, 70, LAPIS, 1, ('rad', [(cx, cy), 70], ['#3a62b4', '#1c3672']))
        for k in range(24):
            a = 2 * math.pi * k / 24
            p.dot(cx + 61 * math.cos(a), cy + 61 * math.sin(a), 3.2, IVORY)
        p.rosette(cx, cy, 53, ROSE, E, 8, inner=IVORY)
    # the bands that follow the arch: blue between two lines of gold, set with beads
    p.band(shape, 40, 4, GOLD)
    p.band(shape, 26, 14, LAPIS)
    p.band(shape, 12, 5, GOLD)
    p.wipe(shape)
    ring = grown(shape, 26)
    m = skia.PathMeasure(ring, False)
    n = round(m.getLength() / 17)
    for i in range(n):
        q = m.getPosTan(m.getLength() * i / n)[0]
        if q.y() < h:
            p.dot(q.x(), q.y(), 4.2 if i % 2 else 3.0, IVORY if i % 2 else CORAL)
    return p.image()


def frieze(size):
    """Lotus and bud in turn, between two lines of gold."""
    from art_kit import Pen, math, poly, skia
    p = Pen(*size)
    w, h = size
    up = -math.pi / 2
    for a, b, col in ((2, 5, GOLD), (11, 12, LAPIS), (27, 4, GOLD), (h - 30, 4, GOLD), (h - 23, 12, MADDER), (h - 7, 5, GOLD)):
        p.rect(-2, a, w + 2, a + b, col)
    for i in range(48):
        x = (i + .5) * w / 48
        p.dot(x, 17, 3, IVORY)
        p.dot(x, h - 17, 3, IVORY)
    n = 4
    for i in range(-1, n + 1):
        x = (i + .5) * w / n
        y = h - 36
        a = skia.Path().moveTo(x, y).cubicTo(x + 10, y - 60, x + w / n - 10, y - 60, x + w / n, y)
        p.line(a, 4, LEAF)
        p.line(skia.Path().moveTo(x + w / n / 2, y - 44).lineTo(x + w / n / 2, y - 52), 4, LEAF)
        p.bud(x + w / n / 2, y - 46, 32, up, SAFFRON if i % 2 else TURQ, GOLD)
        for s in (-1, 1):
            p.leaf(x + w / n / 2 + s * 26, y - 40, up + s * 1.1, 26, 12, LEAF, .2 * s, GOLD, False)
        p.lotus(x, y, 70, up, ROSE if i % 2 else CORAL, GOLD, JADE)
    return p.image()


def vine(size):
    from art_kit import Pen, math, spline
    p = Pen(*size)
    w, h = size
    for y in (3, h - 6):
        p.rect(-2, y, w + 2, y + 3.5, GOLD)
    n = 4
    pts = [(i * w / (2 * n), h / 2 + (13 if i % 2 else -13)) for i in range(-1, 2 * n + 2)]
    inlay_vine(p, pts, 3.4, LEAF, GOLD, 19, (ROSE, SAFFRON), 19)
    for i in range(-1, 2 * n + 1):
        x = i * w / (2 * n)
        if i % 2:
            p.poppy(x, h / 2 - 4, 13, -math.pi / 2, CORAL, GOLD)
        else:
            p.rosette(x, h / 2 + 6, 12, LAPIS, GOLD, 6, inner=TURQ)
    return p.image()


def runner(size):
    """A carved band: overlapping petals, in gold."""
    from art_kit import Pen, math
    p = Pen(*size)
    w, h = size
    n = 14
    for i in range(-1, n + 1):
        for k, c in ((0.0, MADDER), (0.5, IVORY)):
            x = (i + k) * w / n
            p.petal(x, h - 4, -math.pi / 2, 0, h * (.92 if k else .8), w / n * .98, c, GOLD, .5, 0, 1.25, .8, 2.4)
    p.rect(-2, h - 8, w + 2, h, GOLD)
    return p.image()


def plant(kind):
    def draw(size):
        """A flowering plant growing from a tuft of leaves, as on the marble dados of the Mughal tombs."""
        from art_kit import Pen, math, spline, random
        p = Pen(*size)
        w, h = size
        rnd = random.Random(kind)
        m, base = w / 2, h - 26
        col, other = {'iris': ('#5b4bb0', LAPIS), 'tulip': (CORAL, SAFFRON), 'poppy': (MADDER, ROSE), 'lily': (ROSE, IVORY)}[kind]
        # the mound it grows from
        for i in range(7):
            x = m + (i - 3) * 22
            p.petal(x, base + 10, -math.pi / 2, 0, 20 - abs(i - 3) * 3, 26, JADE, GOLD, .5)
        for i in range(11):
            t = (i - 5) / 5
            p.leaf(m + t * 26, base + 2, -math.pi / 2 + t * 1.18, 118 - 40 * abs(t) + 12 * (i % 2), 20, LEAF if i % 2 else JADE, .3 * t, GOLD, True)
        heads = [(m, 52, 1.0, 0), (m - 66, 96, .8, -.42), (m + 66, 96, .8, .42), (m - 84, 178, .58, -.85), (m + 84, 178, .58, .85), (m - 34, 160, .5, -.25), (m + 36, 162, .5, .25)]
        for x, y, k, t in heads[::-1]:
            v = spline([(m + t * 12, base), (m + (x - m) * .35, base - (base - y) * .5), (x - t * 4, y + 6)])
            p.swell(v, 5, 3.4, LEAF, n=30)
            r = 46 * k
            a = -math.pi / 2 + t * .8
            c = col if k > .6 else other
            getattr(p, {'iris': 'iris', 'tulip': 'tulip', 'poppy': 'poppy', 'lily': 'lotus'}[kind])(x, y + (r * .35 if kind in ('tulip', 'lily') else 0), r * (1.0 if kind != 'iris' else .82), a, c, GOLD)
        return p.image()
    return draw


def star(size):
    """Eight points of inlay round a flower, for the piers and the plinths."""
    from art_kit import Pen, math, poly
    p = Pen(*size)
    w, h = size
    c = w / 2
    def eight(r, k, col, a0=0.0):
        p.fill(poly([(c + (r if i % 2 == 0 else r * k) * math.cos(a0 + math.pi * i / 8), c + (r if i % 2 == 0 else r * k) * math.sin(a0 + math.pi * i / 8)) for i in range(16)]), col)
    eight(122, .765, GOLD)
    eight(115, .765, MADDER)
    eight(98, .765, GOLD)
    eight(92, .765, IVORY)
    for i in range(8):
        a = math.pi / 4 * i
        p.leaf(c + 34 * math.cos(a), c + 34 * math.sin(a), a, 50, 24, JADE, 0, GOLD, True)
        p.petal(c, c, a + math.pi / 8, 30, 74, 16, LAPIS, GOLD)
    p.rosette(c, c, 40, ROSE, GOLD, 8)
    return p.image()


def rosette(size):
    from art_kit import Pen, math
    p = Pen(*size)
    c = size[0] / 2
    for i in range(16):
        a = math.pi / 8 * i
        p.petal(c, c, a, 40, 95, 34, IVORY if i % 2 else ROSE, GOLD, .6, 0, 1.2, .85, 2.2)
    p.dot(c, c, 58, GOLD)
    p.dot(c, c, 54, LAPIS)
    p.rosette(c, c, 46, CORAL, GOLD, 8, inner=SAFFRON)
    return p.image()


def guldasta(size):
    """A vase of flowers under a cusped arch, in white, rose and gold for the pink walls."""
    from art_kit import Pen, math, poly, spline, skia
    p = Pen(*size)
    w, h = size
    m = w / 2
    y0 = 262
    shape = poly([(m + x, y0 - y) for x, y in cusped(w - 74, 210, 4, 19, .24, 8)] + [(m + w / 2 - 37, h - 34), (m - w / 2 + 37, h - 34)])
    p.band(shape, 18, 3, GOLD)
    p.band(shape, 9, 8, IVORY)
    p.band(shape, 0, 4, GOLD)
    p.rect(8, 8, w - 8, 12, GOLD); p.rect(8, h - 12, w - 8, h - 8, GOLD); p.rect(8, 8, 12, h - 8, GOLD); p.rect(w - 12, 8, w - 8, h - 8, GOLD)
    for s in (-1, 1):   # sprays in the corners over the arch
        x = m + s * (w / 2 - 62)
        p.rosette(x, 62, 26, IVORY, GOLD, 8, inner=ROSE)
        for a in (.4, 1.2, 2.0, 2.8, 3.6, 4.6, 5.5):
            p.leaf(x + 26 * math.cos(a), 62 + 26 * math.sin(a), a, 26, 11, IVORY, .15, GOLD, False)
    # the vase
    b = h - 58
    prof = [(34, 0), (38, -6), (20, -18), (16, -28), (52, -62), (66, -98), (56, -134), (28, -160), (24, -176), (42, -192), (44, -197)]
    body = spline([(m + x, b + y) for x, y in prof])
    rb = spline([(m - x, b + y) for x, y in prof[::-1]])
    pts = []
    from art_kit import walk
    pts = [(x, y) for x, y, *_ in walk(body, 60)] + [(x, y) for x, y, *_ in walk(rb, 60)]
    p.fill(poly(pts), IVORY, 1, ('lin', [(m - 66, 0), (m + 66, 0)], ['#cfc3ac', '#fffaf0', '#d8ccb4']))
    p.line(poly(pts), 3.4, GOLD)
    for y in (-46, -136, -176):
        k = {-46: 37, -136: 55, -176: 24}[y]
        p.rect(m - k, b + y - 3, m + k, b + y + 3, GOLD)
    p.rosette(m, b - 92, 30, ROSE, GOLD, 8, inner=IVORY)
    for s in (-1, 1):
        p.leaf(m + s * 30, b - 92, 0 if s > 0 else math.pi, 28, 14, TURQ, .1 * s, GOLD, False)
        p.line(skia.Path().moveTo(m + s * 40, b - 150).cubicTo(m + s * 84, b - 170, m + s * 86, b - 100, m + s * 62, b - 84), 5, GOLD)
    # the flowers: stems fan out of the neck, the tallest in the middle
    top = b - 196
    heads = [(0, 250, 40, 'lotus', ROSE), (-74, 306, 36, 'poppy', CORAL), (74, 306, 36, 'poppy', CORAL), (-126, 390, 32, 'rosette', IVORY), (126, 390, 32, 'rosette', IVORY),
             (-40, 368, 30, 'carnation', ROSE), (40, 368, 30, 'carnation', ROSE), (-150, 480, 28, 'poppy', ROSE), (150, 480, 28, 'poppy', ROSE), (-84, 452, 28, 'rosette', SAFFRON), (84, 452, 28, 'rosette', SAFFRON), (0, 448, 34, 'poppy', MADDER),
             (-140, 556, 20, 'bud', IVORY), (140, 556, 20, 'bud', IVORY)]
    for x, y, r, k, col in heads:
        v = spline([(m + x * .1, top + 6), (m + x * .45, (top + y) / 2 + 14), (m + x * .97, y + r * .5)])
        p.swell(v, 5, 3, IVORY, n=36)
        for q, (lx, ly, a, s) in enumerate(walk(v, 6)[2:-1]):
            sd = 1 if (q + (x > 0)) % 2 else -1
            p.leaf(lx, ly, a + sd * .8, 32, 13, IVORY if q % 2 else TURQ, .22 * sd, GOLD, False)
    for x, y, r, k, col in heads:
        if k == 'rosette':
            p.rosette(m + x, y, r, col, GOLD, 8, inner=ROSE)
        else:
            getattr(p, k)(m + x, y + (r * .4 if k == 'lotus' else 0), r, -math.pi / 2 + x / 260, col, GOLD)
    return p.image()


def jaal(size):
    """A trellis of white leaves with a flower at every crossing: one repeat."""
    from art_kit import Pen, math, skia
    p = Pen(*size)
    w = size[0]
    for ox, oy in ((0, 0), (w, 0), (0, w), (w, w), (w / 2, w / 2)):
        for sx in (-1, 1):
            for sy in (-1, 1):
                x, y = ox, oy
                ex, ey = ox + sx * w / 4, oy + sy * w / 4
                q = skia.Path().moveTo(x, y).cubicTo(x + sx * w * .02, y + sy * w * .14, ex - sx * w * .02, ey - sy * w * .1, ex, ey)
                p.line(q, 3.2, IVORY)
                a = math.atan2(sy, sx)
                p.leaf(ox + sx * 44, oy + sy * 62, a - .7 * sx * sy, 30, 12, IVORY, .2, None, False)
                p.leaf(ox + sx * 34, oy + sy * 48, a + .9 * sx * sy, 24, 10, IVORY, -.2, None, False)
                p.petal(ex, ey, math.atan2(sy, sx), -11, 11, 12, GOLD2, None)
        p.rosette(ox, oy, 25, IVORY, GOLD, 8, inner=ROSE)
    for ox, oy in ((w / 2, 0), (w / 2, w), (0, w / 2), (w, w / 2)):
        for i in range(4):
            p.petal(ox, oy, math.pi / 2 * i, 5, 24, 11, IVORY, None)
            p.petal(ox, oy, math.pi / 2 * i + math.pi / 4, 5, 15, 7, GOLD2, None)
        p.dot(ox, oy, 5, GOLD)
    return p.image()


def feather(p, x, y, a, L, k, blue, seed=0):
    """A peacock's tail feather from (x, y) out along `a`, its eye at the end."""
    from art_kit import math, tone, skia
    with p.at(x, y, a):
        W = 27 * k
        p.petal(L, 0, 0, -L * .42, W * 1.18, W * 1.9, '#2c7a4e', GOLD, .72, 0, 1.25, .8, 1.6 * k)
        for s in (-1, 1):
            for i in range(9):
                t = .60 + .34 * i / 9
                p.line(skia.Path().moveTo(L * t, 0).quadTo(L * (t + .05), s * W * .3, L * (t + .085), s * W * (.34 + .5 * math.sin(math.pi * (t - .5) * .95))), 1.4 * k, '#8fbf6a', .75)
        p.line(skia.Path().moveTo(0, 0).lineTo(L, 0), 2.2 * k, GOLD)
        for r, c, dx in ((W * .82, '#c9a24a', 0), (W * .70, '#7a5a1e', 0), (W * .60, '#1f9d9a', .06), (W * .38, blue, .10)):
            e = skia.Path().addOval(skia.Rect(L - r * 1.12 + dx * W, -r * .86, L + r * 1.12 + dx * W, r * .86))
            p.fill(e, c, 1, ('rad', [(L - r * .2, -r * .3), r * 1.6], [tone(c, 1.35), tone(c, .82)]))
        p.petal(L + W * .1, 0, 0, W * .02, W * .5, W * .34, '#0d1c4a', None, .5)


def peacock(size):
    """The Peacock Gate's bird over the door, its fan filling a cusped arch."""
    from art_kit import Pen, math, poly, spline, skia, tone, walk
    p = Pen(*size)
    w, h = size
    m = w / 2
    arch = cusped(w - 60, h - 40, 6, 24, .2, 8)
    out = [(m + x, h - 4 - y) for x, y in arch]
    p.fill(poly(out), '#12484f', 1, ('rad', [(m, h * .92), w * .56], ['#1c6d6e', '#0d3440']))
    with p.clip(poly(out)):
        for i in range(26):      # a flowering meadow of gold behind the fan
            a = math.pi + math.pi * (i + .5) / 26
            for r in (505, 555, 610):
                x, y = m + r * 1.08 * math.cos(a), h + 10 + r * .98 * math.sin(a)
                p.leaf(x, y, a + (.5 if i % 2 else -.5), 34, 13, '#2d8a80', .2, GOLD, False)
        cy = h - 118
        rows = ((372, 23, 1.05, 1.32), (306, 21, .98, 1.32), (246, 19, .9, 1.30), (190, 15, .8, 1.26), (138, 11, .68, 1.2))
        for q, (L, n, k, half) in enumerate(rows):
            for i in range(n):
                t = (i / (n - 1) - .5) * 2 * half
                stretch = 1 + .32 * abs(math.sin(t)) ** 2
                feather(p, m, cy + 34, -math.pi / 2 + t, L * stretch, k, '#1b3fa0' if q % 2 == 0 else '#2a2f9a')
        # wings, body, neck and head
        for s in (-1, 1):
            for i in range(6):
                p.petal(m + s * 22, cy + 44, -math.pi / 2 + s * (1.15 + .17 * i), 0, 104 - i * 6, 30, '#b5762c' if i % 2 else '#8c5420', GOLD, .6, 0, 1.3, .7, 1.8)
        body = spline([(m - 6, cy - 98), (m - 30, cy - 62), (m - 44, cy + 6), (m - 40, cy + 62), (m, cy + 96), (m + 40, cy + 62), (m + 44, cy + 6), (m + 26, cy - 56), (m + 22, cy - 100)], True)
        p.fill(body, '#1f58b8', 1, ('lin', [(m - 46, cy), (m + 46, cy)], ['#123a8c', '#2f86d8', '#123a8c']))
        for r in range(9):       # scales
            for i in range(-3, 4):
                x, y = m + (i + (.5 if r % 2 else 0)) * 12, cy - 48 + r * 15
                if abs(x - m) < 30 - abs(r - 5) * 1.5:
                    p.line(skia.Path().addArc(skia.Rect(x - 7, y - 7, x + 7, y + 7), 20, 140), 1.7, '#8fd0ea' if (r + i) % 2 else GOLD)
        p.line(body, 2.4, GOLD)
        hx, hy = m + 6, cy - 112
        p.fill(spline([(hx - 24, hy + 14), (hx - 18, hy - 14), (hx + 2, hy - 24), (hx + 20, hy - 10), (hx + 18, hy + 12), (hx - 2, hy + 24)], True), '#1f66c4', 1, ('rad', [(hx - 4, hy - 8), 32], ['#4a9ce4', '#164a9a']))
        p.fill(poly([(hx + 16, hy - 8), (hx + 40, hy + 2), (hx + 15, hy + 8)]), '#e8c46a')
        p.fill(spline([(hx - 6, hy - 4), (hx + 6, hy - 10), (hx + 14, hy - 3), (hx + 4, hy + 2)], True), '#fbf5e6')
        p.dot(hx + 5, hy - 4, 3.6, '#120c08')
        for i in range(5):
            a = -math.pi / 2 - .5 + i * .22
            p.line(skia.Path().moveTo(hx - 4, hy - 20).lineTo(hx - 4 + 42 * math.cos(a), hy - 20 + 42 * math.sin(a)), 2, GOLD)
            p.dot(hx - 4 + 44 * math.cos(a), hy - 20 + 44 * math.sin(a), 5, '#2f9bd0')
        for i, x in enumerate(range(-5, 6)):   # lotuses at its feet
            p.lotus(m + x * 62, h + 8, 50 if i % 2 else 40, -math.pi / 2, ROSE if i % 2 else IVORY, GOLD, JADE)
    from art_kit import grown
    shape = poly(out)
    keep = p.image()                                  # what is inside, laid back over the cleared middle of the bands
    ring = Pen(*size)
    ring.band(shape, 22, 4, GOLD)
    ring.band(shape, 12, 14, MADDER)
    ring.band(shape, 2.5, 5, GOLD)
    ring.wipe(shape)
    q = skia.PathMeasure(grown(shape, 12), False)
    n = round(q.getLength() / 17)
    for i in range(n):
        c = q.getPosTan(q.getLength() * i / n)[0]
        ring.dot(c.x(), c.y(), 3.1, IVORY)
    r = ring.image()
    keep.alpha_composite(r)
    return keep


def pichwai(size):
    """A painted cloth: a lotus pond by moonlight, cranes and cows' bells of gold, in a flowered border."""
    from art_kit import Pen, math, poly, random, spline, skia, tone
    p = Pen(*size, bg='#0f2f38')
    w, h = size
    rnd = random.Random(4)
    p.rect(0, 0, w, h, '#0f2f38', 1, ('lin', [(0, 0), (0, h)], ['#10303f', '#17505a', '#0d3a3c']))
    p.dot(w * .5, 128, 44, '#f6ead0', 1, ('rad', [(w * .5 - 10, 118), 60], ['#fffaf0', '#ecd9ac']))
    p.dot(w * .5, 128, 88, '#f6e6bc', .16, blur=26)
    for i in range(70):
        x, y = rnd.uniform(44, w - 44), rnd.uniform(44, 250)
        p.dot(x, y, rnd.choice((1.2, 1.6, 2.4)), GOLD)
    for s in (-1, 1):          # a kadamba tree reaching in from each side
        for q, (y, l) in enumerate(((92, 130), (150, 104), (212, 86), (60, 90))):
            v = spline([(w / 2 + s * (w / 2 - 30), y - 26), (w / 2 + s * (w / 2 - 30 - l * .5), y - 20), (w / 2 + s * (w / 2 - 30 - l), y + 10)])
            p.swell(v, 6, 2, '#6b4a2a', n=30)
            from art_kit import walk
            for i, (x, yy, a, _) in enumerate(walk(v, 9)[1:]):
                for sd in (-1, 1):
                    p.leaf(x, yy, a + sd * (.7 + .3 * rnd.random()), 30, 13, '#2f7a52' if (i + sd) % 3 else '#55a06a', .2 * sd, None, True)
                if i % 3 == 1:
                    p.dot(x, yy + 12, 8, SAFFRON, 1, ('rad', [(x - 2, yy + 9), 10], ['#ffd06a', '#d9801e']))
    # leaves on the water, then the flowers standing over them
    for r in range(9):
        y = 330 + r * 56
        for c in range(6):
            x = 40 + (c + (.5 if r % 2 else 0)) * 80 + rnd.uniform(-10, 10)
            rr = 34 + r * 2.2
            e = skia.Path().addOval(skia.Rect(x - rr, y - rr * .42, x + rr, y + rr * .42))
            p.fill(e, '#1f7a62', 1, ('lin', [(x, y - rr * .4), (x, y + rr * .4)], ['#3fa083', '#155a4c']))
            p.line(e, 1.4, '#7cc2a0', .8)
            for k in range(7):
                a = 2 * math.pi * k / 7
                p.line(skia.Path().moveTo(x, y).lineTo(x + rr * .9 * math.cos(a), y + rr * .38 * math.sin(a)), 1, '#8fd0b0', .55)
    for r in range(8):
        y = 350 + r * 60
        for c in range(4):
            x = 78 + (c + (.5 if r % 2 else 0)) * 98 + rnd.uniform(-8, 8)
            if x > w - 50:
                continue
            k = 27 + r * 1.6
            p.line(skia.Path().moveTo(x, y).quadTo(x + 4, y + 22, x, y + 40), 3, '#3f8a62')
            (p.lotus if (r + c) % 4 else p.bud)(x, y, k, -math.pi / 2 + rnd.uniform(-.12, .12), rnd.choice(('#e0708c', '#ee93a4', '#f4e4e2')), '#f6d9c4', '#4f9a68')
    for x, y, k, f in ((150, 312, 1.0, False), (322, 322, .92, True)):      # two cranes
        with p.at(x, y, 0, k):
            s = -1 if f else 1
            q = lambda pts: [(s * a, b) for a, b in pts]
            p.fill(spline(q([(-34, -6), (-10, -26), (22, -20), (44, 6), (16, 14), (-14, 10)]), True), '#f7f2e6')
            p.fill(spline(q([(18, -6), (44, 6), (62, 22), (36, 16)]), True), '#23303a')
            p.swell(spline(q([(-26, -10), (-44, -34), (-30, -58), (-40, -78)])), 10, 6, '#f7f2e6', n=30)
            p.dot(s * -41, -80, 7, '#f7f2e6'); p.dot(s * -40, -86, 4, MADDER)
            p.fill(poly(q([(-46, -82), (-68, -76), (-46, -77)])), '#c9a24a')
            for d in (0, 10):
                p.line(poly(q([(d, 10), (d + 2, 34), (d - 2, 56)]), False), 2.6, '#3a3a34')
    # the border
    for a, b, col in ((0, 34, MADDER), (0, 4, GOLD), (28, 4, GOLD)):
        for x0, y0, x1, y1 in ((a, a, w - a, a + b), (a, h - a - b, w - a, h - a), (a, a, a + b, h - a), (w - a - b, a, w - a, h - a)):
            p.rect(x0, y0, x1, y1, col)
    for i in range(17):
        for x in (16, w - 16):
            p.rosette(x, 16 + i * (h - 32) / 16, 9.5, IVORY if i % 2 else SAFFRON, GOLD, 6)
    for i in range(1, 9):
        for y in (16, h - 16):
            p.rosette(16 + i * (w - 32) / 9, y, 9.5, IVORY if i % 2 else SAFFRON, GOLD, 6)
    return p.image()


def print_(ground, motif, light, dark):
    def draw(size):
        """Hand-block print: a flower at every other place, a border round it."""
        from art_kit import Pen, math
        p = Pen(*size, bg=ground)
        w = size[0]
        n = 4
        a0, s = 38, (w - 76) / n
        for i in range(n):
            for j in range(n):
                x, y = a0 + (i + .5) * s, a0 + (j + .5) * s
                if (i + j) % 2:
                    p.rosette(x, y, s * .40, light, dark, 8, inner=motif)
                else:
                    for k in range(3):
                        p.leaf(x, y + s * .36, -math.pi / 2 + (k - 1) * .75, s * .42, s * .17, motif, .1 * (k - 1), dark, False)
                    p.bud(x, y + s * .06, s * .42, -math.pi / 2, light, dark, motif)
        for a, b, c in ((4, 5, light), (12, 18, dark), (33, 3, light)):
            for r in ((a, a, w - a, a + b), (a, w - a - b, w - a, w - a), (a, a, a + b, w - a), (w - a - b, a, w - a, w - a)):
                p.rect(*r, c)
        for i in range(12):
            t = 21 + i * (w - 42) / 11
            for x, y in ((t, 21), (t, w - 21), (21, t), (w - 21, t)):
                p.dot(x, y, 5, light)
                p.dot(x, y, 2.4, motif)
        return p.image()
    return draw


def pottery(size):
    """Jaipur's blue pottery, once round the jar: cobalt and turquoise flowers on white."""
    from art_kit import Pen, math, spline
    p = Pen(*size, bg='#f2f1ea')
    w, h = size
    B, T = '#1f3f9e', '#1f9aa6'
    for y0, y1, c in ((0, 16, B), (22, 26, T), (h - 18, h, B), (h - 28, h - 24, T), (54, 58, B), (h - 62, h - 58, B)):
        p.rect(-2, y0, w + 2, y1, c)
    for i in range(32):
        x = (i + .5) * w / 32
        p.petal(x, 52, -math.pi / 2, 0, 24, 16, T if i % 2 else B, None)
        p.petal(x, h - 56, math.pi / 2, 0, 24, 16, T if i % 2 else B, None)
    n = 4
    for i in range(n):
        x = (i + .5) * w / n
        inlay_vine(p, [(x - w / n / 2, 186), (x - 40, 110), (x, 150), (x + 40, 190), (x + w / n / 2, 186 - 0)], 4, B, B, 26, (T, '#e0b23a'), 26)
        p.rosette(x, 150, 42, B, '#12276a', 10, '#e8c04a', inner='#7fb8e0')
        for k in range(6):
            a = math.pi / 3 * k + .5
            p.leaf(x + 44 * math.cos(a), 150 + 44 * math.sin(a), a, 30, 13, T, .2, B, False)
        p.rosette(x + w / n / 2, 186, 26, T, '#0d5a66', 8, '#e8c04a', inner='#d6f0ee')
        if i == 0:
            p.rosette(x - w / n / 2, 186, 26, T, '#0d5a66', 8, '#e8c04a', inner='#d6f0ee')
    return p.image()


def door(size):
    """Gold on the door's panels: a lotus in a square of leaves."""
    from art_kit import Pen, math
    p = Pen(*size)
    w = size[0]
    c = w / 2
    for a, b in ((8, 4), (18, 2.5)):
        for r in ((a, a, w - a, a + b), (a, w - a - b, w - a, w - a), (a, a, a + b, w - a), (w - a - b, a, w - a, w - a)):
            p.rect(*r, GOLD)
    for i in range(8):
        a = math.pi / 4 * i + math.pi / 8
        p.petal(c, c, a, 22, 66, 38, '#7c2a1e', GOLD, .6, 0, 1.3, .8, 2.4)
    for i in range(8):
        a = math.pi / 4 * i
        p.petal(c, c, a, 14, 52, 26, SAFFRON, GOLD, .6, 0, 1.2, .8, 2.2)
    p.dot(c, c, 15, GOLD)
    for sx in (-1, 1):
        for sy in (-1, 1):
            a = math.atan2(sy, sx)
            for k in (-.55, 0, .55):
                p.leaf(c + sx * 80, c + sy * 80, a + math.pi + k, 34, 14, JADE, .1, GOLD, False)
    return p.image()


def bougain(size):
    """A hanging spray of bougainvillea: papery bracts in threes, a white flower in each, leaves and stems behind.
    It thins toward the edges, so that several can lie over one another."""
    from art_kit import Pen, math, random, spline, tone
    p = Pen(*size)
    w, h = size
    rnd = random.Random(12)
    for i in range(9):
        k = i - 4
        x = w * (0.5 + k * 0.05)
        p.swell(spline([(x, h * 0.05), (x + k * w * 0.04, h * 0.3), (x + k * w * 0.062 + rnd.uniform(-10, 10), h * (0.72 - abs(k) * 0.05))]), 4, 1.4, '#4a5a2c', n=30)

    def spot():
        while True:
            u, v = rnd.random(), rnd.random()
            reach = 0.47 * math.sin(math.pi * min(1.0, 0.16 + 0.88 * v)) ** 0.6
            if abs(u - 0.5) < reach * rnd.uniform(0.55, 1.0):
                return u * w, 14 + v * (h - 34)
    for depth in range(3):                              # leaves and bracts from the back to the front, each layer lighter
        k = (0.62, 0.84, 1.0)[depth]
        for _ in range((95, 60, 30)[depth]):
            x, y = spot()
            p.leaf(x, y, rnd.uniform(0.2, 2.9), rnd.uniform(20, 32), rnd.uniform(9, 14), tone(rnd.choice(('#4f7a35', '#5f8c40', '#436b2e')), k), rnd.uniform(-.3, .3), None, True)
        for _ in range((120, 120, 90)[depth]):
            x, y = spot()
            c = rnd.choice(('#d62f86', '#e04a98', '#c2226f', '#ea6cae', '#d13a7c'))
            a0, r = rnd.uniform(0, 2 * math.pi), rnd.uniform(15, 23)
            for j in range(3):
                p.petal(x, y, a0 + j * 2.1 + rnd.uniform(-.2, .2), 0, r, r * 0.72, tone(c, k * rnd.uniform(0.9, 1.08)), None, .62, 0, 1.28, .74)
            p.dot(x, y, 2.3, '#fdf6dc', 0.95)
    return p.image()


def roses(size):
    """A row of rose bushes: leaves below, open roses and buds above them, thinning upward."""
    from art_kit import Pen, blend, math, poly, random, spline, tone
    p = Pen(*size)
    w, h = size
    rnd = random.Random(21)
    top = lambda x: h * (0.30 - 0.13 * math.sin(math.pi * 5 * x / w) ** 2 + 0.05 * math.sin(x * 0.021 + 1.0))
    for _ in range(46):
        x = rnd.uniform(24, w - 24)
        y = top(x) + rnd.uniform(-6, 26)
        p.swell(spline([(x + rnd.uniform(-16, 16), h), (x + rnd.uniform(-8, 8), (h + y) / 2), (x, y)]), 3, 1.6, '#33502a', n=14)

    def rose(x, y, r, c):
        """Petals folded round one another, the outer ones palest."""
        for ring, (n, k, at) in enumerate(((6, 1.0, 0.0), (5, 0.74, 0.5), (4, 0.48, 0.2), (3, 0.26, 0.7))):
            for i in range(n):
                a = 2 * math.pi * (i + at) / n + 0.2 * ring
                tint = blend(tone(c, (1.12, 1.0, 0.86, 0.7)[ring], 1.0 + 0.12 * ring), '#ffffff', 0.10 if ring == 0 else 0.0)
                p.dot(x + 0.42 * k * r * math.cos(a), y + 0.38 * k * r * math.sin(a), 0.62 * k * r, tint, 0.96)
                p.dot(x + 0.42 * k * r * math.cos(a) * 0.86, y + 0.38 * k * r * math.sin(a) * 0.86 + 0.06 * r, 0.56 * k * r, tone(c, (0.98, 0.88, 0.76, 0.62)[ring], 1.05 + 0.15 * ring), 0.55)
    shade = [(x, top(x) + 44 + rnd.uniform(-9, 9)) for x in range(12, w - 8, 9)]
    p.fill(poly([(12, h)] + shade + [(w - 12, h)]), '#12240f')
    for depth in range(3):
        k = (0.5, 0.75, 1.0)[depth]
        for _ in range((700, 520, 300)[depth]):
            x = rnd.uniform(10, w - 10)
            y = top(x) + 16 + (h - top(x) - 16) * rnd.random() ** (0.8, 1.0, 1.25)[depth]
            p.leaf(x, y, rnd.uniform(-3.0, 0.1), rnd.uniform(13, 21), rnd.uniform(8, 12), tone(rnd.choice(('#4b7a38', '#3c6a30', '#5f8c44')), k), rnd.uniform(-.2, .2), None, True)
        for _ in range((60, 66, 52)[depth]):
            x = rnd.uniform(16, w - 16)
            y = top(x) + (h * 0.72 - top(x)) * rnd.random() ** 1.15
            rose(x, y, rnd.uniform(11, 17) * (0.86 + 0.07 * depth), tone(rnd.choice(('#e0506c', '#ee8a9c', '#f9dccb', '#c92f48', '#f3a79a', '#fdf0d8')), k * 0.5 + 0.5))
    return p.image()


def cypress(size):
    """A cypress by lamplight, lying on its side: its foot to the left."""
    from art_kit import Pen, blend, math, poly, random, skia
    w, h = size
    p = Pen(h, w)
    rnd = random.Random(5)
    p.rect(h / 2 - 5, w - 30, h / 2 + 5, w, '#3a2c1c')
    half = lambda t: h * 0.45 * min(1.0, 0.42 + 5.2 * t) * (1 - max(0.0, (t - 0.28) / 0.72) ** 1.7)
    side = [(h / 2 + half(i / 30) * 0.9, w - 20 - (w - 46) * i / 30) for i in range(31)]
    p.fill(poly(side + [(h - x, y) for x, y in side[::-1]]), '#122710')
    # Sprays of foliage that all reach upward: the ones behind first and dark, the outermost light at their tips. They
    # stand in clumps, with shadow between.
    clump = lambda t, u: 0.5 + 0.5 * math.sin(23 * t + 4.1 * u + 1.7 * math.sin(9 * t + 3 * u)) * math.cos(6.3 * u + 11 * t)
    for depth in range(4):
        n = (900, 1300, 1300, 800)[depth]
        for i in range(n):
            t = rnd.random() ** 0.95
            u = rnd.uniform(-1, 1)
            f = clump(t, u)
            if depth > 1 and f < rnd.uniform(0.0, 0.75):
                continue
            r = half(t) * (1.0, 0.97, 0.92, 0.86)[depth]
            x, y = h / 2 + u * r, w - 18 - (w - 46) * t
            lean = u * 0.55 + rnd.uniform(-.2, .2)
            L = rnd.uniform(14, 30) * (1.1 - 0.45 * t)
            c = blend(('#0e2012', '#19351a', '#2a4f26', '#47743c')[depth], '#7ea25a', max(0.0, 0.34 * f * (depth / 3) + rnd.uniform(-.08, .2)))
            p.line(skia.Path().moveTo(x, y).quadTo(x + lean * L * 0.35, y - L * 0.6, x + lean * L * 0.6, y - L), rnd.uniform(1.5, 2.9) * (1.2 - 0.4 * t), c, 0.94)
    return p.image().rotate(-90, expand=True)


PICS = dict(spandrel=spandrel, frieze=frieze, vine=vine, runner=runner, star=star, rosette=rosette, guldasta=guldasta, jaal=jaal, peacock=peacock, pichwai=pichwai,
            bougain=bougain, cypress=cypress, roses=roses, iris=plant('iris'), tulip=plant('tulip'), poppy=plant('poppy'), lily=plant('lily'), pottery=pottery, door=door,
            indigo=print_('#1d3a6e', '#7fb0d8', '#f1ead8', '#12264c'), madder=print_('#a3303a', '#e8b04a', '#f6e8d0', '#6e1c26'), marigold=print_('#e0982c', '#b5342c', '#fbf0d6', '#8a4a12'))


def view(out, w=2048, h=512):
    """Dusk over the hills behind the courtyard: the last light under long clouds, the first stars and a new moon, a
    fort along the ridge with its lamps lit, and the roofs of the old town below it. An arc of 110 degrees; the
    picture stands from 6 below the table's top to 32 above it."""
    import numpy as np
    from PIL import Image, ImageFilter
    from art_kit import Pen, blend, math, poly, random, skia, spline
    from room_art import noise
    y = np.linspace(0, 1, h, dtype=np.float32)[:, None]                    # 0 at the top
    stops = [(0.0, (22, 28, 74)), (.22, (44, 46, 108)), (.40, (96, 72, 140)), (.53, (176, 104, 142)), (.62, (236, 150, 128)), (.70, (255, 196, 138)), (.78, (255, 214, 158)), (1, (255, 214, 158))]
    sky = np.stack([np.interp(y[:, 0], [a for a, _ in stops], [c[k] for _, c in stops]) for k in range(3)], -1)[:, None].repeat(w, 1).astype(np.float32)
    x = np.linspace(-1, 1, w, dtype=np.float32)[None]
    glow = np.exp(-((x - .18) / .42) ** 2)[..., None] * np.exp(-((y - .68) / .16) ** 2)[..., None]   # where the sun went down
    sky += glow * np.array([26, 24, -8], np.float32)
    # Clouds: long streaks, lit from beneath near the horizon and grey-violet above.
    warp = noise(w, h, 5, 3, 4) - .5
    n1 = noise(w * 1, h, 6, 11, 6, .56, 5.0)
    n2 = noise(w * 1, h, 11, 23, 5, .55, 7.0)
    roll = np.clip((np.arange(h)[:, None] + warp * 46).astype(np.int32), 0, h - 1)
    n1 = np.take_along_axis(n1, roll, 0)
    n2 = np.take_along_axis(n2, roll, 0)
    d = np.clip((n1 * .65 + n2 * .35 - .50) / .17, 0, 1)
    d *= np.clip(1 - np.abs(y - .47) / .36, 0, 1) ** .7
    under = np.clip(np.roll(d, -7, 0) * .3 + .7 - np.roll(d, 9, 0) * .8, 0, 1)      # their lower edges face the sun
    warm = np.array([255, 168, 128], np.float32) * (1 - y[..., None] * .1) + np.array([0, 24, 10], np.float32) * y[..., None]
    cool = np.array([96, 74, 132], np.float32)
    cloud = cool + (warm - cool) * (under * np.clip((y - .12) / .36, 0, 1))[..., None]
    sky = sky * (1 - d[..., None] * .82) + cloud * d[..., None] * .82
    im = Image.fromarray(np.clip(sky, 0, 255).astype(np.uint8)).convert('RGBA')
    p = Pen(w, h, ss=3)
    rnd = random.Random(12)
    for _ in range(170):
        sx, sy = rnd.uniform(0, w), rnd.uniform(0, 1) ** 1.7 * h * .42
        p.dot(sx, sy, rnd.choice((.5, .6, .8, 1.1)), '#fff6e2', rnd.uniform(.35, .95))
    mx, my = w * .435, h * .20
    p.dot(mx, my, 22, '#ffe9c4', .10, blur=9)
    moon = skia.Op(skia.Path().addCircle(mx, my, 10), skia.Path().addCircle(mx + 5.2, my - 3.4, 9.2), skia.PathOp.kDifference_PathOp)
    p.fill(moon, '#fff4d8')

    def ridge(seed, base, amp, rough, step=6):
        r = random.Random(seed)
        ph = [(r.uniform(0, 6.3), r.uniform(.6, 1.4)) for _ in range(9)]
        return lambda t: base - amp * sum(math.sin(t * w / 2048 * 6.283 * (.55 * (i + 1) ** 1.25) * q + a) * rough ** i for i, (a, q) in enumerate(ph)) * .5

    def hill(f, top, foot, haze=None):
        P = [(i, f(i / w)) for i in range(-6, w + 7, 6)]
        p.fill(poly(P + [(w + 6, h + 6), (-6, h + 6)]), top, 1, ('lin', [(0, min(q[1] for q in P)), (0, h)], [top, foot]))
    far = ridge(5, h * .665, 24, .62)
    hill(far, '#8a6f9e', '#c99aa0')
    mid = ridge(9, h * .70, 26, .6)
    hill(mid, '#5f4d80', '#8d6b8c')
    # The hill with the fort: a long back that rises to the middle.
    crest = lambda t: h * .735 - 84 * math.exp(-((t - .50) / .17) ** 2) - 34 * math.exp(-((t - .30) / .10) ** 2) - 28 * math.exp(-((t - .74) / .09) ** 2) - 3 * math.sin(t * 61) - 2 * math.sin(t * 143)
    hill(crest, '#3a3058', '#4d3a5c')
    stone, dark, lit = '#8d6470', '#5d4358', '#ffc873'

    def wall(a, b, up, tower=.0):
        """A battlemented curtain that follows the ground, with round bastions."""
        P = [(i, crest(i / w) + 4) for i in range(round(a * w), round(b * w) + 1, 4)]
        T = [(q[0], q[1] - up) for q in P]
        p.fill(poly(P + T[::-1]), stone, 1, ('lin', [(0, min(q[1] for q in T)), (0, max(q[1] for q in P))], ['#a97a78', '#54405a']))
        for i in range(0, len(T) - 1):
            p.rect(T[i][0], T[i][1] - 2.4, T[i][0] + 2.2, T[i][1] + .4, '#9c7076')
        for i in range(4, len(P) - 2, 15):
            x, y_ = P[i]
            p.fill(poly([(x - 7, y_ + 3), (x - 6, y_ - up - 5), (x + 6, y_ - up - 5), (x + 7, y_ + 3)]), stone, 1, ('lin', [(x - 7, 0), (x + 7, 0)], ['#6d4f64', '#b5847c', '#5d4660']))
            for k in range(-2, 3):
                p.rect(x + k * 2.8 - 1, y_ - up - 7.5, x + k * 2.8 + 1, y_ - up - 5, '#a97a78')
            if rnd.random() < .6:
                p.dot(x, y_ - up * .5, 1.3, lit)
                p.dot(x, y_ - up * .5, 5, lit, .20, blur=2.5)
    wall(.27, .455, 11)
    wall(.545, .80, 11)

    def dome(x, y_, r, col='#b98884'):
        p.fill(skia.Path().moveTo(x - r, y_).cubicTo(x - r * 1.18, y_ - r * .9, x - r * .4, y_ - r * 1.12, x, y_ - r * 1.55).cubicTo(x + r * .4, y_ - r * 1.12, x + r * 1.18, y_ - r * .9, x + r, y_), col, 1, ('lin', [(x - r, 0), (x + r, 0)], ['#7a586c', '#d6a08e', '#6d4f66']))
        p.line(skia.Path().moveTo(x, y_ - r * 1.5).lineTo(x, y_ - r * 2.1), max(.8, r * .1), '#e6b878')

    def chhatri(x, y_, r):
        p.rect(x - r * 1.05, y_ - r * .25, x + r * 1.05, y_, '#93696f')
        for k in (-.85, -.3, .3, .85):
            p.rect(x + k * r - r * .08, y_ - r * 1.5, x + k * r + r * .08, y_ - r * .25, '#8a626c')
        p.rect(x - r * .7, y_ - r * 1.35, x + r * .7, y_ - r * .3, lit, .55)
        p.rect(x - r * 1.35, y_ - r * 1.68, x + r * 1.35, y_ - r * 1.46, '#a97a78')
        dome(x, y_ - r * 1.66, r * .95)

    def block(x0, x1, top, floors, arches):
        """A palace front: rows of small lit arches."""
        foot = max(crest(x0 / w), crest(x1 / w)) + 8
        p.rect(x0, top, x1, foot, stone, 1, ('lin', [(0, top), (0, foot)], ['#b98682', '#5f4860']))
        p.rect(x0 - 2, top - 2.5, x1 + 2, top + 1.5, '#c08e84')
        for f in range(floors):
            yy = top + 7 + f * 11
            for i in range(arches):
                x = x0 + (i + .5) * (x1 - x0) / arches
                on = rnd.random() < .62
                q = skia.Path().moveTo(x - 1.9, yy + 6).lineTo(x - 1.9, yy + 1.6).quadTo(x - 1.4, yy - .6, x, yy - 1.7).quadTo(x + 1.4, yy - .6, x + 1.9, yy + 1.6).lineTo(x + 1.9, yy + 6)
                p.fill(q, lit if on else '#48344e')
                if on:
                    p.dot(x, yy + 2, 6, lit, .16, blur=3)
    c = w * .5
    g = crest(.5)
    block(c - 92, c + 92, g - 24, 2, 23)
    block(c - 58, c + 58, g - 46, 2, 15)
    block(c - 26, c + 26, g - 64, 2, 7)
    for x, y_, r in ((c, g - 66, 9), (c - 22, g - 66, 5.4), (c + 22, g - 66, 5.4), (c - 51, g - 48, 6.4), (c + 51, g - 48, 6.4), (c - 85, g - 26, 6.6), (c + 85, g - 26, 6.6), (c - 38, g - 48, 4), (c + 38, g - 48, 4)):
        chhatri(x, y_, r)
    for t, r in ((.30, 7), (.745, 7), (.385, 5), (.655, 5)):
        chhatri(t * w, crest(t) - 9, r)
    # The town at its foot, going into haze.
    for row, (yy, tall, col, k) in enumerate(((h * .775, 20, '#6a4d68', .8), (h * .815, 26, '#57405e', 1.0), (h * .865, 34, '#443350', 1.3))):
        x = -20
        while x < w + 20:
            bw, bh = rnd.uniform(16, 44) * k, rnd.uniform(.45, 1.0) * tall
            p.rect(x, yy - bh, x + bw, h, col)
            p.rect(x - 1, yy - bh - 1.6, x + bw + 1, yy - bh + .6, blend(col, '#c08e84', .35))
            if rnd.random() < .16:
                chhatri(x + bw / 2, yy - bh, 4.4 * k)
            elif rnd.random() < .08:
                p.fill(poly([(x + 2, yy - bh), (x + bw * .4, yy - bh - 20 * k), (x + bw * .8, yy - bh)]), blend(col, '#c08e84', .2))
            for i in range(int(bw / (5 * k))):
                for j in range(int(bh / (8 * k))):
                    if rnd.random() < .34:
                        wx, wy = x + 3 * k + i * 5 * k, yy - bh + 4 * k + j * 8 * k
                        p.rect(wx, wy, wx + 1.9 * k, wy + 3 * k, lit, rnd.uniform(.6, 1))
                        p.dot(wx + 1, wy + 1.4, 5 * k, lit, .12, blur=2.4)
            x += bw + rnd.uniform(-2, 5)
        p.rect(0, yy - tall * .4, w, h, '#a8748a', .10)
    for _ in range(26):         # date palms and neem trees between the roofs
        x, yy = rnd.uniform(0, w), rnd.uniform(h * .80, h * .87)
        if rnd.random() < .5:
            p.line(skia.Path().moveTo(x, yy + 26).quadTo(x + 2, yy + 8, x + 1, yy), 2.2, '#2c2440')
            for i in range(9):
                a = -math.pi / 2 + (i - 4) * .52
                p.swell(spline([(x + 1, yy), (x + 1 + 10 * math.cos(a), yy + 10 * math.sin(a)), (x + 1 + 17 * math.cos(a), yy + 15 * math.sin(a) + 7)]), 2.6, .6, '#2a2a44', n=10)
        else:
            for i in range(9):
                p.dot(x + rnd.uniform(-13, 13), yy + rnd.uniform(-7, 7), rnd.uniform(5, 9), '#2c2a46')
    im.alpha_composite(p.image())
    im = im.convert('RGB')
    im.save(f'{out}/jaipur-view.webp', 'WEBP', quality=90, method=6)
    print('jaipur-view', im.size, os.path.getsize(f'{out}/jaipur-view.webp') // 1024, 'KB')


def art(out):
    from art_kit import sheet
    at, _ = layout()
    return sheet({k: f(SIZES[k] if k in SIZES else TUCKED[k][1]) for k, f in PICS.items()}, at, W, H, f'{out}/jaipur-art', 82)


if __name__ == '__main__':
    for name in sys.argv[2:] or ('art', 'view'):
        dict(art=art, view=view)[name](sys.argv[1])
