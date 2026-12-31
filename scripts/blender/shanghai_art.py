"""What is painted in the Shanghai ballroom of the nineteen thirties, and the waterfront that shines across the river.

    python shanghai_art.py OUTDIR [art view]     shanghai-art.webp, shanghai-art-a.webp and shanghai-view.webp

`art` holds the lacquer: cranes across a gold moon for the doors, a garden on twelve folding panels, inlay for the piers, a
frieze, peacocks etched on smoked mirrors, three posters, the band's crest and drum. GOLD in it becomes gold leaf.
`view` shines by itself: the evening sky, the floodlit fronts of a waterfront that is every such waterfront and none, the
whole of it once more as the river mirrors it, and honey onyx with lamps behind it.
"""
import math
import os
import sys

GOLD, GOLD2, GOLD3 = '#d9b05c', '#b98c3e', '#8a662c'
LACQUER, PLUM, TEAL, IVORY, CORAL, JADE = '#130d0d', '#4c1c38', '#17474a', '#efe3c8', '#b8402c', '#4e7a5c'
W = 2048
SKY = (134.0, 66, -30.0, 96.0)                 # the picture of the sky: how far off, how many degrees to each side, its foot and its top
RIVER, QUAY = -0.90, -0.15                     # how high the water lies, and the street on its far bank
FAR = 100.0                                    # and how far off that bank is
# The fronts along it from left to right: (picture, middle, width, height), in the room's units.
BUND = [('corner', -52.0, 12.0, 11.6), ('club', -39.0, 13.4, 9.6), ('union', -26.0, 11.6, 11.0), ('dome', -10.6, 18.2, 10.4), ('clock', 5.4, 12.4, 10.8),
        ('news', 16.6, 9.4, 11.4), ('brick', 26.8, 10.6, 9.8), ('north', 37.0, 9.4, 14.2), ('bank', 47.2, 9.0, 14.6), ('mansion', 72.0, 15.0, 15.0)]


# ------------------------------------------------------------ the fronts across the river

def washed(w, h, washes, dim=.045):
    """How much light falls where on a front lit from its ledges. A wash: (its ledge, how high it reaches, how strong, lamps, from x, to x)."""
    import numpy as np
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    f = np.full((h, w), dim, np.float32)
    for y, reach, k, n, x0, x1 in washes:
        up = (y - yy) / reach
        c = np.clip(up, 0, 1)
        on = (up > -.01) & (xx >= x0) & (xx <= x1)
        s = sum(np.exp(-((xx - (x0 + (x1 - x0) * (i + .5) / n)) / ((x1 - x0) / n * (.28 + .9 * c))) ** 2) for i in range(n))
        f += on * k * np.clip(1 - up, 0, 1) ** 1.25 * (.45 + .55 * np.clip(up * 12, 0, 1)) * (.40 + .72 * np.minimum(s, 1.25))
    return f


def lit(size, stone, draw, washes, seed=1, warm=(1.0, .74, .38), roof=None):
    """A front: its stone in the floodlight, and over it whatever shines from inside."""
    import numpy as np
    from art_kit import Image, ImageFilter, Pen, random
    w, h = size
    p, q = Pen(w, h, stone, 3), Pen(w, h, None, 3)
    draw(p, q, random.Random(seed), w, h)
    a = np.asarray(p.image().convert('RGB')).astype(np.float32) / 255
    a = a ** 1.05 * (washed(w, h, [(y * h, r * h, k, n, x0 * w, x1 * w) for y, r, k, n, x0, x1 in washes])[..., None] * np.array(warm, np.float32))
    e = q.image()
    k = np.asarray(e).astype(np.float32) / 255
    a = a * (1 - k[..., 3:]) + k[..., :3] * k[..., 3:]
    glow = Image.fromarray((np.clip(k[..., :3] * k[..., 3:], 0, 1) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(3.2))
    a = a + np.asarray(glow).astype(np.float32) / 255 * .30
    return Image.fromarray((np.clip(a / (1 + .22 * np.maximum(a - .55, 0)), 0, 1) * 255 + .5).astype(np.uint8))


LAMPLIGHT = ('#ffe2a0', '#ffd27e', '#ffeab8', '#f7bd66')


def pane(p, q, r, x0, y0, x1, y1, on, arch=False, stone='#cdb48a'):
    """One window in its stone: the reveal, a sill that catches the light, glass."""
    from art_kit import skia, tone
    w, h = x1 - x0, y1 - y0
    shape = skia.Path()
    if arch:
        shape.moveTo(x0, y1).lineTo(x0, y0 + w / 2).arcTo(skia.Rect(x0, y0, x1, y0 + w), 180, 180, False).lineTo(x1, y1).close()
    else:
        shape.addRect(skia.Rect(x0, y0, x1, y1))
    p.fill(shape, '#1a1a24')
    p.rect(x0 - w * .14, y1, x1 + w * .14, y1 + max(.8, h * .06), tone(stone, 1.5))
    if not arch:
        p.rect(x0 - w * .10, y0 - max(.7, h * .05), x1 + w * .10, y0, tone(stone, 1.28))
    if on:
        hue = r.choice(LAMPLIGHT)
        k = r.uniform(.55, 1.0)
        q.fill(shape, tone(hue, k), 1, ('lin', [(0, y0), (0, y1)], [tone(hue, k * .72), tone(hue, min(1.12, k * 1.12))]))
        if r.random() < .4:
            q.rect(x0, y0 + h * .05, x0 + w * r.uniform(.2, .34), y1, tone(hue, .5 * k), .8)
    m = q if on else p
    m.rect((x0 + x1) / 2 - .35, y0, (x0 + x1) / 2 + .35, y1, '#2a1c12' if on else '#08080c', .8)
    m.rect(x0, y0 + h * .38, x1, y0 + h * .38 + .6, '#2a1c12' if on else '#08080c', .8)


def bays(p, q, r, x0, x1, y0, y1, n, rows, share=.5, wide=.46, tall=.62, arch=False, stone='#cdb48a'):
    a, b = (x1 - x0) / n, (y1 - y0) / rows
    for j in range(rows):
        for i in range(n):
            x, y = x0 + a * (i + .5), y0 + b * (j + .5)
            pane(p, q, r, x - a * wide / 2, y - b * tall / 2, x + a * wide / 2, y + b * tall / 2, r.random() < share, arch, stone)


def ledge(p, x0, x1, y, d, stone, teeth=0):
    """A cornice: its lit edge, and the shadow it throws up the wall when the light comes from below."""
    from art_kit import tone
    p.rect(x0, y - d, x1, y, tone(stone, 1.55))
    p.rect(x0, y - d * 1.25, x1, y - d, tone(stone, .55))
    p.rect(x0, y - d * 2.4, x1, y - d * 1.25, tone(stone, .72), .7)
    p.rect(x0, y, x1, y + d * .5, tone(stone, .66))
    if teeth:
        a = (x1 - x0) / teeth
        for i in range(teeth):
            p.rect(x0 + a * (i + .22), y + d * .1, x0 + a * (i + .74), y + d * .75, tone(stone, 1.35))


def courses(p, x0, x1, y0, y1, n, stone):
    from art_kit import tone
    for i in range(1, n):
        y = y0 + (y1 - y0) * i / n
        p.rect(x0, y - .35, x1, y + .35, tone(stone, .62), .75)


def order(p, x0, x1, y0, y1, n, w, stone, pairs=False):
    """Giant columns, with the round of each in light and shade."""
    from art_kit import tone
    for i in range(n):
        x = x0 + (x1 - x0) * (i / (n - 1) if n > 1 else .5)
        for s in ((-.62, .62) if pairs else (0,)):
            c = x + s * w
            p.rect(c - w * .5 + w * .35, y0, c + w * .5 + w * .55, y1, '#1c140e', .35)
            p.rect(c - w / 2, y0, c + w / 2, y1, stone, 1, ('lin', [(c - w / 2, 0), (c + w / 2, 0)], [tone(stone, .62), tone(stone, 1.7), tone(stone, 1.3), tone(stone, .5)], [0, .34, .62, 1]))
            p.rect(c - w * .72, y0 - w * .12, c + w * .72, y0 + w * .55, tone(stone, 1.6))
            p.rect(c - w * .66, y1 - w * .5, c + w * .66, y1, tone(stone, 1.45))


def rail(p, x0, x1, y0, y1, n, stone):
    from art_kit import tone
    p.rect(x0, y0, x1, y1, tone(stone, .45))
    a = (x1 - x0) / n
    for i in range(n):
        p.rect(x0 + a * (i + .2), y0, x0 + a * (i + .8), y1, tone(stone, 1.3))
    p.rect(x0, y0 - 1.2, x1, y0 + .4, tone(stone, 1.6))


def pediment(p, x0, x1, y, h, stone):
    from art_kit import poly, tone
    p.fill(poly([(x0, y), ((x0 + x1) / 2, y - h), (x1, y)]), tone(stone, 1.6))
    p.fill(poly([(x0 + h * .5, y - h * .13), ((x0 + x1) / 2, y - h * .82), (x1 - h * .5, y - h * .13)]), tone(stone, .74))


def corner(size):
    S = '#cbb28c'

    def draw(p, q, r, w, h):
        courses(p, 0, w, h * .78, h, 6, S)
        bays(p, q, r, w * .03, w * .97, h * .80, h * .99, 9, 1, .75, .52, .80, True, S)
        ledge(p, 0, w, h * .775, 3, S, 46)
        bays(p, q, r, w * .03, w * .97, h * .40, h * .755, 9, 3, .46, .42, .60, False, S)
        order(p, w * .085, w * .915, h * .40, h * .755, 5, w * .022, S, True)
        ledge(p, 0, w, h * .385, 4, S, 50)
        bays(p, q, r, w * .03, w * .97, h * .20, h * .36, 9, 1, .4, .42, .62, True, S)
        ledge(p, 0, w, h * .185, 4, S, 50)
        bays(p, q, r, w * .03, w * .97, h * .055, h * .16, 9, 1, .3, .36, .62, False, S)
        rail(p, 0, w, h * .012, h * .045, 40, S)
    return lit(size, S, draw, [(.995, .30, .62, 9, 0, 1), (.765, .46, .92, 9, 0, 1), (.375, .24, .82, 9, 0, 1), (.175, .22, .72, 9, 0, 1)], 3)


def club(size):
    S = '#d6c3a0'

    def draw(p, q, r, w, h):
        courses(p, 0, w, h * .74, h, 7, S)
        bays(p, q, r, w * .02, w * .98, h * .76, h * .985, 9, 1, .8, .46, .80, True, S)
        ledge(p, 0, w, h * .735, 3.4, S, 50)
        bays(p, q, r, w * .235, w * .765, h * .30, h * .71, 5, 2, .75, .46, .72, False, S)
        for a, b in ((.03, .215), (.785, .97)):
            bays(p, q, r, w * a, w * b, h * .30, h * .71, 2, 2, .5, .42, .62, False, S)
        order(p, w * .235, w * .765, h * .285, h * .71, 6, w * .030, S)
        for a in (.02, .225, .775, .98):
            p.rect(w * a - 3, h * .285, w * a + 3, h * .72, '#efe0bf')
        ledge(p, 0, w, h * .275, 5, S, 54)
        bays(p, q, r, w * .03, w * .97, h * .115, h * .235, 11, 1, .35, .36, .62, False, S)
        ledge(p, 0, w, h * .10, 3, S)
        rail(p, 0, w, h * .02, h * .072, 44, S)
        pediment(p, w * .40, w * .60, h * .10, h * .085, S)
    return lit(size, S, draw, [(.995, .30, .66, 9, 0, 1), (.725, .54, 1.05, 7, 0, 1), (.262, .30, .80, 9, 0, 1)], 5, (1.0, .79, .46))


def union(size):
    S = '#c3ab86'

    def draw(p, q, r, w, h):
        courses(p, 0, w, h * .80, h, 5, S)
        bays(p, q, r, w * .04, w * .96, h * .815, h * .99, 7, 1, .8, .50, .80, True, S)
        ledge(p, 0, w, h * .795, 3, S, 40)
        bays(p, q, r, w * .04, w * .96, h * .28, h * .775, 7, 4, .42, .44, .58, False, S)
        order(p, w * .20, w * .80, h * .42, h * .775, 4, w * .026, S, True)
        ledge(p, w * .14, w * .86, h * .41, 3.4, S, 32)
        ledge(p, 0, w, h * .265, 4.4, S, 44)
        bays(p, q, r, w * .04, w * .96, h * .11, h * .235, 7, 1, .3, .40, .62, False, S)
        rail(p, 0, w, h * .045, h * .085, 34, S)
    return lit(size, S, draw, [(.995, .24, .58, 7, 0, 1), (.785, .58, .78, 7, 0, 1), (.255, .28, .74, 7, 0, 1)], 8, (1.0, .70, .34))


def dome(size):
    S = '#d8c6a2'

    def draw(p, q, r, w, h):
        courses(p, 0, w, h * .70, h, 8, S)
        for a, b in ((.02, .36), (.64, .98)):
            bays(p, q, r, w * a, w * b, h * .73, h * .985, 5, 1, .7, .50, .74, True, S)
        for i in range(3):                                                # three great doors
            x = w * (.41 + .09 * i)
            pane(p, q, r, x - w * .030, h * .735, x + w * .030, h * .995, True, True, S)
        ledge(p, 0, w, h * .695, 3.6, S, 70)
        bays(p, q, r, w * .02, w * .355, h * .255, h * .675, 5, 3, .42, .42, .60, False, S)
        bays(p, q, r, w * .645, w * .98, h * .255, h * .675, 5, 3, .42, .42, .60, False, S)
        bays(p, q, r, w * .375, w * .625, h * .255, h * .675, 5, 3, .7, .46, .66, False, S)
        order(p, w * .385, w * .615, h * .235, h * .675, 4, w * .017, S, True)
        for i in range(6):
            for s in (.02, .645):
                p.rect(w * (s + .067 * i) - 1.6, h * .24, w * (s + .067 * i) + 1.6, h * .68, '#f0e2c2', .7)
        ledge(p, 0, w, h * .225, 5, S, 74)
        bays(p, q, r, w * .02, w * .98, h * .085, h * .185, 15, 1, .32, .36, .62, False, S)
        ledge(p, 0, w, h * .07, 3, S)
        rail(p, 0, w, h * .008, h * .048, 70, S)
        pediment(p, w * .36, w * .64, h * .072, h * .066, S)
    return lit(size, S, draw, [(.995, .34, .70, 13, 0, 1), (.682, .56, 1.12, 13, 0, 1), (.212, .26, .92, 15, 0, 1)], 11, (1.0, .79, .45))


def clock(size):
    S = '#c9b390'

    def draw(p, q, r, w, h):
        courses(p, 0, w, h * .72, h, 6, S)
        order(p, w * .30, w * .70, h * .735, h * .995, 4, w * .040, S)
        bays(p, q, r, w * .03, w * .97, h * .75, h * .985, 9, 1, .8, .46, .78, False, S)
        ledge(p, 0, w, h * .715, 3.6, S, 46)
        for i in range(10):
            x = w * (.03 + .94 * i / 9)
            p.rect(x - 1.7, h * .16, x + 1.7, h * .70, '#efdfbd', .8)
        bays(p, q, r, w * .03, w * .97, h * .16, h * .70, 9, 5, .5, .44, .60, False, S)
        ledge(p, 0, w, h * .145, 4.4, S, 48)
        bays(p, q, r, w * .03, w * .97, h * .045, h * .115, 9, 1, .3, .36, .62, False, S)
        rail(p, 0, w, h * .006, h * .030, 40, S)
    return lit(size, S, draw, [(.995, .30, .66, 9, 0, 1), (.702, .62, .92, 9, 0, 1), (.135, .22, .85, 9, 0, 1)], 13, (1.0, .75, .40))


def tower(size):
    """The clock tower that stands on it."""
    from art_kit import TAU, poly, tone
    S = '#cfb992'

    def draw(p, q, r, w, h):
        for x in (.06, .94):
            p.rect(w * x - 4, 0, w * x + 4, h, tone(S, 1.4))
        for i in range(4):
            x = w * (.23 + .18 * i)
            pane(p, q, r, x - w * .045, h * .58, x + w * .045, h * .93, i in (1, 2), True, S)
        ledge(p, 0, w, h * .985, 3, S, 20)
        ledge(p, 0, w, h * .54, 3, S, 20)
        cx, cy, R = w / 2, h * .33, w * .33
        p.dot(cx, cy, R * 1.20, tone(S, 1.5))
        p.dot(cx, cy, R * 1.10, tone(S, .5))
        q.dot(cx, cy, R, '#fff1cc', 1, ('rad', [(cx, cy), R], ['#fffbe8', '#ffeebf', '#f3cf83']))
        for i in range(12):
            a = TAU * i / 12
            q.line(poly([(cx + R * .76 * math.cos(a), cy + R * .76 * math.sin(a)), (cx + R * .92 * math.cos(a), cy + R * .92 * math.sin(a))], False), 2.0, '#2a1a12', cap='butt')
        for a, l, k in ((-math.pi / 2 + TAU * (9.62 / 12), .50, 3.0), (-math.pi / 2 + TAU * 37 / 60, .78, 2.2)):
            q.line(poly([(cx, cy), (cx + R * l * math.cos(a), cy + R * l * math.sin(a))], False), k, '#1c1210')
        q.dot(cx, cy, 2.6, '#1c1210')
        ledge(p, 0, w, h * .075, 4, S, 20)
        rail(p, 0, w, h * .008, h * .04, 14, S)
    return lit(size, S, draw, [(.99, .60, 1.05, 3, 0, 1), (.53, .62, .95, 3, 0, 1)], 17, (1.0, .75, .40))


def news(size):
    S = '#b9a184'

    def draw(p, q, r, w, h):
        courses(p, 0, w, h * .82, h, 5, S)
        bays(p, q, r, w * .05, w * .95, h * .83, h * .99, 5, 1, .8, .56, .80, True, S)
        ledge(p, 0, w, h * .815, 3, S, 34)
        bays(p, q, r, w * .05, w * .95, h * .36, h * .795, 5, 4, .5, .46, .58, False, S)
        for i in range(6):
            x = w * (.05 + .90 * i / 5)
            p.rect(x - 2.4, h * .35, x + 2.4, h * .80, tone_(S, 1.35), .85)
        ledge(p, 0, w, h * .345, 4, S, 36)
        bays(p, q, r, w * .05, w * .95, h * .12, h * .33, 5, 1, .7, .60, .86, True, S)
        order(p, w * .05, w * .95, h * .13, h * .33, 6, w * .028, S)
        ledge(p, 0, w, h * .108, 4, S, 36)
        rail(p, 0, w, h * .022, h * .062, 26, S)
    return lit(size, S, draw, [(.995, .24, .62, 5, 0, 1), (.805, .52, .80, 5, 0, 1), (.335, .38, .98, 5, 0, 1)], 19, (1.0, .66, .32))


def tone_(c, k):
    from art_kit import tone
    return tone(c, k)


def brick(size):
    """Red brick between white bands, and a verandah on its roof."""
    S = '#e4d9c4'

    def draw(p, q, r, w, h):
        for i in range(6):
            y = h * (.16 + .115 * i)
            p.rect(0, y, w, y + h * .060, '#a04a34')
        p.rect(0, h * .84, w, h, tone_(S, .9))
        bays(p, q, r, w * .03, w * .97, h * .855, h * .99, 9, 1, .85, .54, .84, True, S)
        ledge(p, 0, w, h * .845, 3, S, 40)
        bays(p, q, r, w * .03, w * .97, h * .155, h * .83, 9, 6, .5, .44, .62, False, S)
        for i in (0, 3, 6, 9):
            x = w * (.03 + .94 * i / 9)
            p.rect(x - 2.4, h * .15, x + 2.4, h * .84, tone_(S, 1.3), .9)
        ledge(p, 0, w, h * .145, 4, S, 40)
        for i in range(12):
            q.dot(w * (.06 + .88 * i / 11), h * .085, 1.7, '#ffe6a8')
        rail(p, 0, w, h * .055, h * .115, 34, S)
    return lit(size, S, draw, [(.995, .24, .60, 9, 0, 1), (.835, .74, .84, 9, 0, 1), (.135, .16, .8, 9, 0, 1)], 23, (1.0, .80, .50))


def deco(seed, S, steps, warm, crown=None):
    """A tower of its own time: piers that run up without a stop, and set back as they rise."""
    def draw_(size):
        def draw(p, q, r, w, h):
            n = 9
            a = w * .94 / n
            bays(p, q, r, w * .03, w * .97, h * .20, h * .90, n, round(h / 25), .46, .40, .56, False, S)
            for i in range(n + 1):
                x = w * .03 + a * i
                p.rect(x - 2.6, h * .02, x + 2.6, h * .92, S, 1, ('lin', [(x - 2.6, 0), (x + 2.6, 0)], [tone_(S, 1.5), tone_(S, 1.15), tone_(S, .55)]))
                p.rect(x - 1.2, h * (.02 if i % 3 else 0), x + 1.2, h * .10, tone_(S, 1.7))
            bays(p, q, r, w * .03, w * .97, h * .915, h * .995, 5, 1, .9, .62, .84, True, S)
            ledge(p, 0, w, h * .912, 3, S, 30)
            for y in (.205, .16, .115):
                ledge(p, w * .02, w * .98, h * y, 2.4, S)
            if crown:
                crown(p, q, r, w, h)
        return lit(size, S, draw, [(.995, .16, .62, 5, 0, 1), (.905, .72, .92, 9, 0, 1), (.20, .30, 1.15, 5, 0, 1)], seed, warm)
    return draw_


def coins(p, q, r, w, h):
    """Round pierced openings, the shape of old money."""
    from art_kit import tone
    for i in range(5):
        x, y = w * (.14 + .18 * i), h * .062
        p.dot(x, y, w * .062, tone('#cbbb98', 1.6))
        p.dot(x, y, w * .048, '#20222c')
        q.rect(x - w * .018, y - w * .018, x + w * .018, y + w * .018, '#ffd98c')


def row(size):
    """Warehouses and lanes behind: dark brick, a window lit here and there."""
    from art_kit import Pen, blend, random, tone
    w, h = size
    r = random.Random(31)
    p = Pen(w, h, '#1b1720', 2)
    for j in range(8):
        for i in range(12):
            x, y = w * i / 12, h * j / 8
            on = r.random() < .30
            hue = r.choice(LAMPLIGHT)
            p.rect(x + w * .024, y + h * .030, x + w * .060, y + h * .088, tone(hue, r.uniform(.45, .95)) if on else blend('#1b1720', '#38486c', .3 * r.random()))
        p.rect(0, h * (j + 1) / 8 - 1.2, w, h * (j + 1) / 8, '#2b242c')
    return p.image()


def slab(size):
    """Dressed stone in a floodlight, for the domes and turrets."""
    from art_kit import Pen, random, tone
    w, h = size
    r = random.Random(4)
    p = Pen(w, h, '#e6d2a6', 2)
    for j in range(10):
        for i in range(8):
            x = (i + .5 * (j % 2)) * w / 7 - w / 14
            p.rect(x, j * h / 10, x + w / 7 - 1, (j + 1) * h / 10 - 1, tone('#e6d2a6', r.uniform(.84, 1.12)))
    return p.image()


def cabin(size):
    """The lit saloon of a ferry."""
    from art_kit import Pen, random, tone
    w, h = size
    r = random.Random(12)
    p = Pen(w, h, '#e8dcc0', 2)
    p.rect(0, 0, w, h * .16, '#5a4632')
    n = 20
    for i in range(n):
        x = w * (i + .5) / n
        p.rect(x - w / n * .34, h * .26, x + w / n * .34, h * .74, tone('#ffd684', r.uniform(.72, 1.08)), r=2)
    p.rect(0, h * .86, w, h, '#7a2a20')
    return p.image()


def quay(size):
    """The embankment by lamplight, with its trees, its cars and whoever is out for the evening."""
    import numpy as np
    from art_kit import Image, Pen, random, tone
    w, h = size
    r = random.Random(8)
    p = Pen(w, h, '#2a2026', 2)
    p.rect(0, h * .62, w, h, '#6a5644', 1, ('lin', [(0, h * .62), (0, h)], ['#b08c60', '#3a2c2a']))
    for j in range(3):
        p.rect(0, h * (.72 + .09 * j), w, h * (.72 + .09 * j) + .8, '#2c2020', .7)
    for i in range(34):
        x = r.uniform(0, w)
        p.dot(x, h * .30, h * r.uniform(.16, .28), tone('#22301f', r.uniform(.8, 1.5)))
    for i in range(12):
        x = w * (i + .5) / 12
        p.dot(x, h * .34, h * .5, '#ffc070', .30, ('rad', [(x, h * .34), h * .5], [('#ffd890', 1.0), ('#ffb050', .25), ('#ffb050', 0.0)]))
        p.rect(x - .8, h * .16, x + .8, h * .62, '#150f10')
        p.dot(x, h * .15, 2.8, '#fff0c4')
    for i in range(46):                                                   # people along the rail
        x, k = r.uniform(0, w), r.uniform(.20, .27) * h
        p.rect(x - k * .13, h * .62 - k * .8, x + k * .13, h * .62, r.choice(('#120d12', '#3a1f2a', '#1c2430', '#4a3a2c')), r=k * .1)
        p.dot(x, h * .62 - k * .9, k * .12, '#2a1c16')
    for i in range(9):
        x = r.uniform(0, w)
        p.rect(x, h * .50, x + h * .42, h * .62, '#0e0c10', r=3)
        p.rect(x + h * .10, h * .42, x + h * .32, h * .52, '#141218', r=3)
        p.dot(x + (0 if i % 2 else h * .42), h * .57, 1.9, '#fff2cc' if i % 2 else '#ff5a3c')
    return p.image()


def moonlit(w, h):
    """The evening sky itself, as an array: indigo overhead, plum above the roofs, and the city's own glow under it."""
    import numpy as np
    from room_art import noise
    v = np.linspace(1, 0, h, dtype=np.float32)[:, None]                    # 0 at its foot, 1 at its top
    stops = [(0.0, (118, 66, 62)), (.30, (112, 60, 66)), (.36, (86, 48, 74)), (.46, (46, 34, 78)), (.62, (22, 24, 62)), (.85, (11, 14, 42)), (1.0, (7, 9, 30))]
    a = np.stack([np.interp(v[:, 0], [s for s, _ in stops], [c[i] for _, c in stops]) for i in range(3)], -1)[:, None, :].repeat(w, 1).astype(np.float32)
    n = noise(w, h, 5, 3, 5) * .5 + .5 if False else noise(w, h, 5, 3, 5)
    n = (n - n.min()) / (n.max() - n.min())
    long = np.clip((n - .50) * 3.0, 0, 1)
    band = np.exp(-((v - .45) / .13) ** 2)
    a += (long * band)[..., None] * np.array((58, 30, 34), np.float32)
    band = np.exp(-((v - .60) / .16) ** 2)
    a += (np.clip((n[::-1] - .56) * 3.0, 0, 1) * band)[..., None] * np.array((18, 16, 30), np.float32)
    return a


MOON = (-1.15, 21.2, 1.75)                     # degrees from the middle, how high it stands on the sky's wall, its radius there


def sky(size):
    import numpy as np
    from art_kit import Image, random
    from room_art import noise
    w, h = size
    a = moonlit(w, h)
    r = random.Random(2)
    rad, wide, foot, top = SKY
    per = w / (2 * math.radians(wide) * rad)                                # pixels a unit, across and up
    pv = h / (top - foot)
    cx, cy, R = w * (.5 + MOON[0] / (2 * wide)), h * (top - MOON[1]) / (top - foot), MOON[2]
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    d = np.sqrt(((xx - cx) / per) ** 2 + ((yy - cy) / pv) ** 2) / R
    a += (np.exp(-((d - 1).clip(0) / 1.6))[..., None] * np.array((96, 74, 50), np.float32) + np.exp(-((d - 1).clip(0) / 7.0))[..., None] * np.array((34, 26, 34), np.float32)) * (d > .97)[..., None]
    a += (d <= .97)[..., None] * np.array((130, 100, 84), np.float32)
    for i in range(420):
        x, y = r.uniform(4, w - 4), r.uniform(3, h * .52)
        s = r.random() ** 3 * 150 + 34
        a[int(y), int(x)] += s * np.array((.95, .97, 1.0))
        if s > 130:
            for q in (-1, 1):
                a[int(y) + q, int(x)] += s * .35
                a[int(y), int(x) + q] += s * .35
    a += (np.random.default_rng(1).random((h, w, 1)) - .5) * 2.0             # so that no step shows in so soft a dark
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


def moon(size):
    """The moon by itself, for a round piece of the sky."""
    import numpy as np
    from art_kit import Image
    from room_art import noise
    w, h = size
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    d = np.sqrt((xx / w - .5) ** 2 + (yy / h - .5) ** 2) * 2
    n = noise(w, h, 3, 8, 4)
    n = np.clip((n - n.min()) / (n.max() - n.min()) * 1.5 - .35, 0, 1)
    a = np.array((255, 240, 204), np.float32) * (.80 + .20 * n[..., None]) * (1.04 - .14 * d[..., None] ** 3)
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


CITY = 0.74                                    # the measures of BUND are its own: so much smaller it stands on the far bank
MIRROR = (FAR + 3, 60, RIVER, 20.0)            # what the river mirrors: how far off, how many degrees to each side, its foot, how high


def mirror(size):
    """The waterfront as the river has it: every light drawn out into a long streak."""
    import numpy as np
    from art_kit import Image, ImageFilter
    w, h = size
    rad, wide, foot, high = MIRROR
    a = moonlit(w, h * 4)[int(h * 2.36):int(h * 2.36) + h]
    im = Image.fromarray(np.clip(a * .82, 0, 255).astype(np.uint8))
    px = lambda x: w * (.5 + math.degrees(math.atan2(x, FAR)) / (2 * wide))
    py = lambda y: h * (1 - (y - foot) / high)
    for name, *m in BUND:
        x, wd, ht = (v * CITY for v in m)
        q = SHINE[name][0](SHINE[name][1:]).convert('RGB')
        x0, x1 = round(px(x - wd / 2)), round(px(x + wd / 2))
        im.paste(q.resize((max(2, x1 - x0), round(py(QUAY) - py(QUAY + ht))), Image.LANCZOS), (x0, round(py(QUAY + ht))))
        if name == 'clock':
            t = tower(SHINE['tower'][1:]).resize((round(px(x + 2.4 * CITY) - px(x - 2.4 * CITY)), round(h * 7.0 * CITY / high)), Image.LANCZOS)
            im.paste(t, (round(px(x - 2.4 * CITY)), round(py(QUAY + ht + 7.0 * CITY))))
    q = quay(SHINE['quay'][1:]).convert('RGB')
    hh = max(3, round(h * 1.6 / high))
    for i in range(6):
        ww = round(px(-60 + 20 * (i + 1)) - px(-60 + 20 * i))
        im.paste(q.resize((ww, hh), Image.LANCZOS), (round(px(-60 + 20 * i)), h - hh))
    a = np.asarray(im).astype(np.float32)
    b = sum(np.asarray(im.filter(ImageFilter.BoxBlur((1, k)))).astype(np.float32) * g for k, g in ((2, .45), (10, .35), (26, .30)))
    return Image.fromarray(np.clip(b * 1.05, 0, 255).astype(np.uint8))


def onyx(size):
    """Honey onyx with lamps behind it: bands of it, bent and broken, clouds of cream between veins of rust."""
    import numpy as np
    from art_kit import Image
    from room_art import noise
    w, h = size

    def n(c, s, o=5):
        q = noise(w, h, c, s, o)
        return (q - q.min()) / (q.max() - q.min())
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32) / h
    bend = xx * .62 + yy * 1.0 + .62 * n(2.2, 5) + .20 * n(6, 8)
    b = .5 + .5 * np.sin(bend * 21)
    fine = .5 + .5 * np.sin(bend * 74 + 5 * n(5, 9))
    cloud = n(4, 21)
    t = np.clip(.50 * b + .22 * fine + .42 * cloud - .10, 0, 1)
    stops = [(0.0, (96, 34, 8)), (.22, (176, 82, 20)), (.42, (226, 138, 44)), (.62, (250, 190, 92)), (.82, (255, 224, 150)), (1.0, (255, 243, 208))]
    a = np.stack([np.interp(t, [s for s, _ in stops], [c[i] for _, c in stops]) for i in range(3)], -1)
    vein = np.clip(1 - np.abs(n(3.2, 33, 6) - .5) * 30, 0, 1) * n(5, 40)
    a = a * (1 - .62 * vein[..., None]) + np.array((120, 40, 12)) * (.62 * vein[..., None])
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


# ------------------------------------------------------------ lacquer

def ring(x, y, r):
    from art_kit import skia
    return skia.Path().addCircle(x, y, r)


def bank(p, x, y, w, n, side=1, bed=LACQUER, step=13, line=2.0, r=None):
    """A bank of cloud as the draughtsmen of the day drew it: bars with round ends, laid one on another."""
    from art_kit import random, skia
    r = r or random.Random(int(x * 7 + y))
    for i in range(n):
        a = w * (1 - .62 * abs((i + .5) / n - .55) * 1.6) * r.uniform(.72, 1.0)
        x0 = x + side * r.uniform(-.10, .16) * w - (a if side < 0 else 0)
        yy = y + step * i
        q = skia.Path().addRRect(skia.RRect.MakeRectXY(skia.Rect(x0, yy, x0 + a, yy + step), step / 2, step / 2))
        p.fill(q, bed)
        p.line(q, line, GOLD)
        if a > step * 5:
            p.line(skia.Path().moveTo(x0 + step * 1.1, yy + step / 2).lineTo(x0 + a - step * r.uniform(1.2, 4.0), yy + step / 2), line * .55, GOLD)


def scales(p, x0, x1, y0, rows, r, line=1.8, bed=LACQUER):
    """The sea in scales, the farthest row first."""
    n = math.ceil((x1 - x0) / (2 * r)) + 2
    for j in range(rows):
        y = y0 + j * r * .56
        for i in range(n):
            x = x0 + (i * 2 + (j % 2) - 1) * r
            p.dot(x, y + r, r, bed)
            for k in (1.0, .72, .44):
                p.line(ring(x, y + r, r * k), line * (1 if k == 1 else .7), GOLD)
            p.dot(x, y + r, r * .18, GOLD)


def doors(size):
    """Two leaves of black lacquer: a moon of gold leaf, cranes that cross it, banks of cloud, the sea under them."""
    from art_kit import Pen, random, skia, spline
    from tokyo_art import crane, dust
    w, h = size
    p = Pen(w, h)
    r = random.Random(5)
    cx, cy, R = w / 2, h * .365, w * .365
    for i in range(48):                                                   # its rays, on the lacquer
        a = math.tau * i / 48
        k0, k1 = R + 26, R + (74 if i % 4 == 0 else 48 if i % 2 == 0 else 38)
        p.line(skia.Path().moveTo(cx + k0 * math.cos(a), cy + k0 * math.sin(a)).lineTo(cx + k1 * math.cos(a), cy + k1 * math.sin(a)), 2.4 if i % 4 == 0 else 1.3, GOLD)
    p.line(ring(cx, cy, R + 19), 1.2, GOLD)
    p.line(ring(cx, cy, R + 11), 3.4, GOLD)
    p.dot(cx, cy, R, GOLD)
    with p.clip(ring(cx, cy, R)):
        n = 7
        for i in range(-n, n + 1):                                        # leaf by leaf, each over the edge of the last
            for j in range(-n, n + 1):
                x, y, s = cx + i * R / 3.6, cy + j * R / 3.6, R / 3.6
                if r.random() < .5:
                    p.rect(x, y, x + s, y + s, r.choice(('#e2bd6c', '#cda24c', '#d0a653')), .42)
                p.rect(x - .5, y, x + .5, y + s, GOLD2, .55)
                p.rect(x, y - .5, x + s, y + .5, GOLD2, .55)
    dust(p, 14, w - 14, h * .10, h * .80, 360, r, GOLD, 1.5)
    # a pine leans in from the right, another looks up on the left
    for limbs, flip in ((([(w * 1.02, h * .60), (w * .90, h * .565), (w * .80, h * .59), (w * .66, h * .565)], [(w * .88, h * .57), (w * .82, h * .53), (w * .73, h * .515)]), 1),
                        (([(-w * .02, h * .70), (w * .08, h * .665), (w * .20, h * .685), (w * .32, h * .66)], [(w * .10, h * .67), (w * .15, h * .635), (w * .23, h * .625)]), -1)):
        for l in limbs:
            p.swell(spline(l), 9, 2.2, GOLD2, 1, 30)
        for l in limbs:
            for x, y, k in [(l[-1][0], l[-1][1], 1.0), (l[-2][0], l[-2][1] - 4, .9), ((l[-1][0] + l[-2][0]) / 2, (l[-1][1] + l[-2][1]) / 2 - 8, .85)]:
                for i in range(23):                                       # needles in a half wheel
                    a = math.pi + math.pi * i / 22
                    p.line(skia.Path().moveTo(x, y).lineTo(x + 40 * k * math.cos(a), y + 25 * k * math.sin(a)), 1.5, GOLD)
                p.swell(spline([(x - 38 * k, y + 1), (x, y + 4), (x + 38 * k, y + 1)]), 1, 1, GOLD, 1, 20, 4)
    for x, y, a, n, s in ((w * .02, h * .185, 170, 4, 1), (w * .98, h * .130, 190, 4, -1), (w * .06, h * .505, 250, 5, 1), (w * .95, h * .455, 200, 4, -1), (w * .36, h * .685, 210, 3, 1)):
        bank(p, x, y, a, n, s, step=15)
    scales(p, 0, w, h * .795, 9, w / 13)
    crane(p, cx - w * .02, cy + h * .015, 2.75, -.20, 1.0)
    crane(p, w * .245, h * .150, 1.65, -.10, .8)
    crane(p, w * .765, h * .655, 1.95, -.30, .9)
    for d, t in ((7, 3.4), (14, 1.3)):
        for a, b in ((0, w / 2), (w / 2, w)):
            q = skia.Path().addRect(skia.Rect(a + d, d, b - d, h - d))
            p.line(q, t, GOLD, cap='butt')
    p.wipe(skia.Path().addRect(skia.Rect(w / 2 - 2.5, 0, w / 2 + 2.5, h)))
    return p.image()


def inlay(size):
    """What runs up the piers: fans of gold wire, one out of another, between straight lines."""
    from art_kit import Pen, poly, skia
    w, h = size
    p = Pen(w, h)
    m, n = w / 2, 7
    for d, t in ((3, 3.2), (11, 1.2)):
        p.line(skia.Path().addRect(skia.Rect(d, d, w - d, h - d)), t, GOLD, cap='butt')
    R = w * .40
    step = (h - 70 - R) / (n - 1)
    for i in range(n):
        y = h - 34 - step * i
        box = skia.Rect(m - R, y - R, m + R, y + R)
        fan = skia.Path().addArc(box, 180, 180).close()
        p.fill(fan, LACQUER)
        for k in range(13):
            a = math.pi + math.pi * k / 12
            p.line(poly([(m + R * .20 * math.cos(a), y + R * .20 * math.sin(a)), (m + R * .97 * math.cos(a), y + R * .97 * math.sin(a))], False), 1.5 if k % 2 else 2.6, GOLD, cap='butt')
        for k, t in ((1.0, 3.6), (.88, 1.3), (.20, 2.2)):
            p.line(skia.Path().addArc(skia.Rect(m - R * k, y - R * k, m + R * k, y + R * k), 180, 180), t, GOLD, cap='butt')
        p.dot(m, y, R * .13, GOLD)
        p.line(poly([(m - R, y), (m + R, y)], False), 2.6, GOLD, cap='butt')
    return p.image()


def frieze(size):
    """A running band: a lotus in a half round, steps between one and the next."""
    from art_kit import Pen, poly, skia
    w, h = size
    p = Pen(w, h, LACQUER)
    n = 4
    a = w / n
    for y, t in ((4, 3.0), (10, 1.0), (h - 4, 3.0), (h - 10, 1.0)):
        p.rect(0, y - t / 2, w, y + t / 2, GOLD)
    for i in range(-1, n + 1):
        x, y, R = a * (i + .5), h - 13, h * .70
        for k, t in ((1.0, 2.6), (.90, 1.0)):
            p.line(skia.Path().addArc(skia.Rect(x - R * k, y - R * k, x + R * k, y + R * k), 180, 180), t, GOLD, cap='butt')
        for j in range(-3, 4):
            q = -math.pi / 2 + j * .43
            p.petal(x, y, q, 3, R * (.80 - .035 * abs(j)), R * .26, GOLD if j % 2 == 0 else TEAL, GOLD, .56, 0, 1.0, 1.0, 1.4)
        for s in range(4):                                                # steps
            k = a * .5 - (R + 5) - 1
            b = max(2.0, k * (1 - s * .26))
            p.rect(x + a / 2 - b, h - 15 - s * h * .17 - h * .13, x + a / 2 + b, h - 15 - s * h * .17, GOLD if s % 2 == 0 else PLUM)
            p.line(skia.Path().addRect(skia.Rect(x + a / 2 - b, h - 15 - s * h * .17 - h * .13, x + a / 2 + b, h - 15 - s * h * .17)), 1.0, GOLD, cap='butt')
    return p.image()


def sign(size):
    """The hall's name."""
    from art_kit import Pen, letters, skia
    w, h = size
    p = Pen(w, h, LACQUER)
    for d, t in ((5, 4.4), (14, 1.4)):
        p.line(skia.Path().addRect(skia.Rect(d, d, w - d, h - d)), t, GOLD, cap='butt')
    p.fill(letters('金蓮廳', 'kai song', h * .52, w / 2, h * .585, gap=.42), GOLD)
    p.fill(letters('GOLDEN LOTUS BALLROOM', 'limelight', h * .125, w / 2, h * .81, gap=.16), GOLD)
    for s in (-1, 1):
        for i in range(5):
            y = h * .775 + (i - 2) * h * .026
            p.line(skia.Path().moveTo(w / 2 + s * w * .372, y).lineTo(w / 2 + s * (w * .455 - abs(i - 2) * w * .012), y), 1.5, GOLD)
    return p.image()


def medal(size):
    """A lotus in a round."""
    from art_kit import Pen, skia
    w, h = size
    p = Pen(w, h)
    m = w / 2
    p.dot(m, m, m - 2, LACQUER)
    for k, t in ((.97, 3.6), (.90, 1.2), (.60, 1.2)):
        p.line(ring(m, m, m * k), t, GOLD)
    for i in range(24):
        a = math.tau * i / 24
        p.petal(m, m, a, m * .61, m * .89, m * .115, GOLD if i % 2 else PLUM, GOLD, .6, 0, 1, 1, 1.2)
    with p.clip(ring(m, m, m * .59)):
        scales(p, m - m * .7, m + m * .7, m * 1.16, 4, m * .13, 1.3)
        for k, wd, l in ((-1.30, .24, .44), (1.30, .24, .44), (-.95, .26, .50), (.95, .26, .50), (-.62, .27, .55), (.62, .27, .55), (-.30, .28, .58), (.30, .28, .58), (0, .30, .60)):
            p.petal(m, m * 1.27, -math.pi / 2 + k, 0, m * l * 1.05, m * wd, '#e7cfa0' if abs(k) > .5 else IVORY, GOLD, .56, 0, 1.0, .8, 1.8)
    return p.image()


def panel(size):
    """The front of the bar: waves that stand up like organ pipes."""
    from art_kit import Pen, skia
    w, h = size
    p = Pen(w, h)
    n = 9
    for i in range(n):
        x = w * (i + .5) / n
        top = h * (.10 + .30 * abs(math.sin((i - (n - 1) / 2) * .42)))
        for k, t in ((.40, 2.6), (.24, 1.2)):
            a = w / n * k
            p.line(skia.Path().moveTo(x - a, h).lineTo(x - a, top + a).arcTo(skia.Rect(x - a, top, x + a, top + 2 * a), 180, 180, False).lineTo(x + a, h), t, GOLD, cap='butt')
        p.dot(x, top - w * .022, w * .011, GOLD)
    return p.image()


# ------------------------------------------------------------ gold leaf panels, the screens, the mirrors

def branch(size):
    """Winter plum in ink across a panel of gold leaf, and two birds that have found it."""
    from art_kit import Pen, random, spline, tone, walk
    w, h = size
    p = Pen(w, h)
    r = random.Random(12)
    X = lambda *q: [(w * a, h * b) for a, b in q]
    limbs = [X((.02, 1.01), (.10, .88), (.30, .78), (.26, .64), (.46, .52), (.40, .38), (.60, .24), (.56, .06)), X((.29, .76), (.52, .72), (.62, .62), (.90, .58)),
             X((.44, .54), (.66, .46), (.74, .34), (.96, .30)), X((.27, .66), (.12, .54), (.14, .40), (.03, .30)), X((.42, .40), (.24, .28), (.26, .16), (.14, .06)), X((.70, .40), (.86, .44)), X((.58, .28), (.78, .17), (.84, .06))]
    ink = '#231613'
    for i, l in enumerate(limbs):
        t = (22, 10, 9, 9, 7, 4, 6)[i]
        s = spline(l)
        p.swell(s, t, 2.0, ink, 1, 60, t * .62)
        p.swell(spline([(x - t * .16, y - t * .10) for x, y in l]), t * .30, .6, '#7d5a3e', .85, 60, t * .2)
        for x, y, a, q in walk(s, 26):
            if r.random() < .45:
                b = a + r.choice((-1, 1)) * r.uniform(.6, 1.1)
                n = r.uniform(9, 30) * (1.1 - .5 * q)
                p.swell(spline([(x, y), (x + n * .5 * math.cos(b), y + n * .5 * math.sin(b)), (x + n * math.cos(b - .2), y + n * math.sin(b - .2))]), 3.2, .8, ink, 1, 10)
    for i, l in enumerate(limbs):
        for x, y, a, t in walk(spline(l), (24, 15, 15, 14, 12, 5, 11)[i]):
            if i == 0 and t < .26 or r.random() < .14:
                continue
            x, y, s = x + r.uniform(-15, 15), y + r.uniform(-15, 15), r.uniform(9.5, 15.5)
            c = r.choice(('#f8efe2', '#f4dcd4', '#f1c8c4', '#fbf6ea'))
            if r.random() < .30:
                p.dot(x, y, s * .46, tone(c, .9), 1, ('rad', [(x - 2, y - 2), s * .6], ['#fffaf0', '#d88f90']))
                p.dot(x, y + s * .30, s * .20, '#6a2028')
                continue
            for k in range(5):
                q = math.tau * k / 5 + i + x
                p.dot(x + s * .60 * math.cos(q), y + s * .60 * math.sin(q), s * .52, c, 1, ('rad', [(x, y), s * 1.25], ['#cf8488', c, '#fffaf0']))
            for k in range(10):
                q = math.tau * k / 10
                p.dot(x + s * .42 * math.cos(q), y + s * .42 * math.sin(q), 1.1, '#8a5a1c')
            p.dot(x, y, s * .13, '#7a8a3a')
    for x, y, k, f in ((w * .47, h * .706, .95, False), (w * .81, h * .562, .88, True)):
        magpie(p, x, y, k, f)
    return p.image()


def magpie(p, x, y, k, flip=False):
    from art_kit import poly, skia, spline
    c = p.c
    c.save()
    c.translate(x, y)
    c.scale(-k if flip else k, k)
    p.swell(spline([(-14, 4), (-34, 22), (-56, 42)]), 9, 3, '#152436', 1, 16)
    p.fill(spline([(-18, 6), (-8, -12), (10, -18), (22, -8), (16, 8), (0, 14)], True), '#f4ecdc')
    p.fill(spline([(-20, 6), (-10, -13), (8, -18), (12, -8), (0, 0), (-12, 10)], True), '#17202c')
    p.fill(spline([(-14, 4), (-4, -6), (8, -8), (2, 2), (-8, 8)], True), '#2d5a7c')
    p.dot(20, -17, 10, '#141a24')
    p.fill(poly([(28, -20), (42, -16), (28, -13)]), '#2a2018')
    p.dot(23, -19, 1.9, '#f8f0dc')
    p.dot(23.4, -19, 1.1, '#0a0808')
    for d in (0, 6):
        p.line(skia.Path().moveTo(d, 12).lineTo(d + 2, 22), 1.8, '#2a2018')
    c.restore()


def pavilion(p, x, y, k, floors=1, wall='#b8432c', tile='#4c7a66'):
    """A garden pavilion, its foot at (x, y)."""
    from art_kit import poly, skia, spline, tone
    with p.at(x, y, 0, k):
        p.rect(-46, -8, 46, 0, '#cbbd98')
        p.rect(-46, -8, 46, -6, IVORY)
        for f in range(floors):
            b, s = -8 - f * 50, 1 - .16 * f
            p.rect(-36 * s, b - 34, 36 * s, b, '#3a2018')
            for i in range(5):
                a = (-34 + 17 * i) * s
                p.rect(a - 2, b - 34, a + 2, b, wall)
            for i in range(4):
                a = (-34 + 17 * i) * s
                p.rect(a + 3, b - 12, a + 14 * s, b - 2, '#d9b872')
                p.line(poly([(a + 3, b - 7), (a + 14 * s, b - 7)], False), 1, wall)
            for s2 in (-1, 1):
                p.fill(skia.Path().moveTo(0, b - 58).cubicTo(s2 * 16 * s, b - 46, s2 * 34 * s, b - 38, s2 * 60 * s, b - 42).lineTo(s2 * 52 * s, b - 32).lineTo(0, b - 32).close(), tile, 1, ('lin', [(0, b - 58), (0, b - 32)], [tone(tile, 1.4), tone(tile, .7)]))
                p.line(skia.Path().moveTo(0, b - 58).cubicTo(s2 * 16 * s, b - 46, s2 * 34 * s, b - 38, s2 * 62 * s, b - 43), 2.2, GOLD)
            for i in range(-5, 6):
                p.line(poly([(i * 3 * s, b - 54 + abs(i) * 1.6), (i * 9.6 * s, b - 33)], False), .8, tone(tile, .5))
            p.rect(-54 * s, b - 33, 54 * s, b - 31, GOLD)
        p.dot(0, -8 - (floors - 1) * 50 - 61, 4, GOLD)


def rock(p, x, y, w, h, r, c='#6b8c94'):
    """A scholar's rock, worn into holes."""
    from art_kit import spline, tone
    pts = []
    for i in range(14):
        a = math.pi + math.pi * i / 13
        k = r.uniform(.72, 1.12)
        pts.append((x + w / 2 * math.cos(a) * k, y + h * math.sin(a) * k))
    q = spline(pts + [(x + w * .4, y + 3), (x - w * .4, y + 3)], True)
    p.fill(q, c, 1, ('lin', [(x - w / 2, y - h), (x + w / 2, y)], [tone(c, 1.5), tone(c, .55)]))
    p.line(q, 1.3, GOLD)
    for _ in range(5):
        a, b = x + r.uniform(-.28, .28) * w, y - r.uniform(.2, .75) * h
        p.fill(spline([(a - 5, b), (a, b - 6), (a + 5, b - 1), (a + 1, b + 6)], True), '#1c1614')


def lady(p, x, y, k, robe, sash, flip=False, hold=None):
    """One of the ladies of the garden, small: a robe to the ground, a high knot of hair."""
    from art_kit import skia, spline, tone
    c = p.c
    c.save()
    c.translate(x, y)
    c.scale(-k if flip else k, k)
    p.fill(spline([(-9, -58), (9, -58), (13, -34), (20, 0), (-22, 0), (-12, -34)], True, .4), robe, 1, ('lin', [(-20, 0), (20, 0)], [tone(robe, .8), tone(robe, 1.35)]))
    p.fill(spline([(6, -54), (24, -44), (30, -30), (24, -26), (12, -38), (4, -46)], True), tone(robe, 1.15))
    p.fill(spline([(-7, -56), (-18, -40), (-14, -24), (-6, -34)], True), tone(robe, .85))
    p.rect(-9, -42, 10, -37, sash)
    p.line(skia.Path().moveTo(2, -37).lineTo(4, -10), 2.0, sash)
    p.line(skia.Path().moveTo(-8, -56).lineTo(1, -46).lineTo(9, -56), 1.6, IVORY)
    p.dot(1, -66, 7.2, '#f0d8b8')
    p.fill(spline([(-8, -66), (-6, -76), (4, -78), (9, -70), (4, -71), (-2, -68), (-5, -60)], True), '#16100f')
    p.dot(-3, -79, 5, '#16100f')
    p.dot(4, -78, 1.8, CORAL)
    p.dot(4.2, -66, .8, '#241612')
    p.dot(6, -62.6, .9, CORAL)
    if hold == 'fan':
        p.dot(31, -36, 8, IVORY)
        p.line(ring(31, -36, 8), 1, GOLD)
        p.line(skia.Path().moveTo(30, -28).lineTo(28, -18), 1.3, GOLD)
    elif hold == 'lute':
        p.fill(spline([(12, -30), (22, -44), (34, -52), (26, -36), (18, -26)], True), '#a5683a')
    c.restore()


def willow(p, x, y, h, r, lean=1):
    from art_kit import spline
    p.swell(spline([(x, y), (x + lean * h * .04, y - h * .4), (x - lean * h * .03, y - h * .74), (x + lean * h * .10, y - h)]), h * .040, h * .010, '#6a4a30')
    for i in range(24):
        a = x + lean * h * .06 + r.uniform(-.34, .34) * h
        b = y - h * r.uniform(.82, 1.04)
        n = h * r.uniform(.28, .56)
        q = [(x + lean * h * .06, y - h * .96), (a, b), (a + r.uniform(-4, 4), b + n * .5), (a + r.uniform(-7, 7), b + n)]
        c = r.choice(('#7fa04c', '#5d8a48', '#9db860'))
        p.line(spline(q), 1.1, c)
        for j in range(8):
            t = .35 + .6 * j / 8
            p.leaf(q[1][0] + (q[3][0] - q[1][0]) * t, b + n * t, math.pi / 2 + (.5 if j % 2 else -.5), 10, 3.4, c, .1, None, False)


def screen(size):
    """Six leaves of a tall lacquer screen: an evening in the garden, cut into the dark ground and filled with colour."""
    from art_kit import Pen, random, skia, spline, tone
    from taipei_art import bloom
    from tokyo_art import crane
    w, h = size
    BED = '#1d1210'
    p = Pen(w, h, BED)
    r = random.Random(9)
    n = 6
    a = w / n
    t0, t1 = h * .135, h * .865                                            # the picture between two rows of small panels
    # far hills, mist, the moon
    p.dot(w * .72, h * .235, h * .040, '#f2e4bc')
    p.line(ring(w * .72, h * .235, h * .046), 1.2, GOLD)
    for y, c, s in ((.38, '#3a5c60', 1), (.42, '#4c7468', 2), (.465, '#2f5148', 3)):
        pts = [(w * i / 14, h * (y - .06 * abs(math.sin(i * .9 + s * 1.7)) - .02 * r.random())) for i in range(15)]
        q = spline(pts)
        q.lineTo(w, h * .50).lineTo(0, h * .50).close()
        p.fill(q, c, 1, ('lin', [(0, h * (y - .07)), (0, h * (y + .05))], [tone(c, 1.35), BED]))
        p.line(spline(pts), 1.2, GOLD)
    for x, y, d, m, s in ((w * .02, h * .205, 210, 3, 1), (w * .98, h * .165, 240, 3, -1), (w * .40, h * .185, 200, 3, 1), (w * .05, h * .425, 190, 3, 1), (w * .62, h * .425, 230, 3, 1)):
        bank(p, x, y, d, m, s, BED, 9, 1.2)
    crane(p, w * .30, h * .275, .95, -.15, 1.0)
    crane(p, w * .44, h * .235, .70, -.25, .8)
    # the pond, its bridge, lotus
    q = spline([(0, h * .600), (w * .20, h * .585), (w * .45, h * .600), (w * .72, h * .580), (w, h * .600)])
    q.lineTo(w, h * .735).lineTo(0, h * .735).close()
    p.fill(q, '#1f3f48')
    for i in range(44):
        x, y = r.uniform(0, w), h * r.uniform(.605, .725)
        p.line(spline([(x - 16, y), (x - 6, y - 2.4), (x + 6, y + 1.4), (x + 16, y)]), 1.0, '#8fb4a4', .65)
    pavilion(p, w * .165, h * .592, 1.55, 2)
    pavilion(p, w * .845, h * .590, 1.70, 1, '#a83a28', '#7a5a34')
    pavilion(p, w * .56, h * .585, 1.05, 1, '#3f6a5a', '#8a3a28')
    b = [(w * .30, h * .612), (w * .36, h * .575), (w * .425, h * .560), (w * .49, h * .575), (w * .55, h * .612)]
    p.line(spline(b), 9, '#d8c69c')
    for off in (-13, -7):
        p.line(spline([(x, y + off) for x, y in b]), 1.8, CORAL)
    for i in range(13):
        x = w * (.305 + .24 * i / 12)
        y = h * (.612 - .052 * math.sin(math.pi * i / 12))
        p.line(skia.Path().moveTo(x, y).lineTo(x, y - 14), 1.8, CORAL)
    lady(p, w * .40, h * .562, .62, '#d8a0a0', JADE, False, 'fan')
    lady(p, w * .45, h * .562, .60, '#8fb0c0', CORAL, True)
    for i in range(24):
        x, y = w * r.uniform(.02, .98), h * r.uniform(.640, .725)
        p.fill(skia.Path().addOval(skia.Rect(x - 17, y - 5.5, x + 17, y + 5.5)), r.choice(('#3f7a54', '#5a9460', '#2f6448')))
        p.line(skia.Path().addOval(skia.Rect(x - 17, y - 5.5, x + 17, y + 5.5)), .9, '#a8c88a')
        if i % 2 == 0:
            p.line(skia.Path().moveTo(x, y).lineTo(x + 3, y - 13), 1.3, JADE)
            p.lotus(x + 3, y - 12, 13, -math.pi / 2, r.choice(('#e8b0a8', '#f0d8c8', '#d88888')), '#7a3a34')
    # this side of the water: a terrace, rocks, peonies, the ladies and their music
    q = spline([(0, h * .748), (w * .18, h * .735), (w * .40, h * .752), (w * .66, h * .735), (w * .86, h * .748), (w, h * .738)])
    q.lineTo(w, t1).lineTo(0, t1).close()
    p.fill(q, '#3c4a34', 1, ('lin', [(0, h * .735), (0, t1)], ['#566a44', '#2a3020']))
    p.line(spline([(0, h * .748), (w * .18, h * .735), (w * .40, h * .752), (w * .66, h * .735), (w * .86, h * .748), (w, h * .738)]), 1.4, GOLD)
    willow(p, w * .055, h * .80, h * .40, r, 1)
    willow(p, w * .69, h * .775, h * .33, r, -1)
    for x, ww, hh in ((.13, 84, 92), (.955, 92, 118), (.50, 70, 60)):
        rock(p, w * x, h * .835, ww, hh, r)
    for x, y, k, robe, sash, f, what in ((.245, .832, 1.25, '#c0523c', JADE, False, 'lute'), (.335, .838, 1.25, '#e2cda0', CORAL, True, 'fan'), (.415, .826, 1.18, '#5f86a0', GOLD, True, None),
                                        (.600, .836, 1.25, '#8a5a86', IVORY, False, 'fan'), (.745, .832, 1.22, '#4c8a72', CORAL, False, None), (.830, .838, 1.25, '#d8928c', TEAL, True, 'lute')):
        lady(p, w * x, h * y, k, robe, sash, f, what)
    for i in range(17):
        x = w * (i + .5) / 17 + r.uniform(-10, 10)
        y = h * r.uniform(.835, .858)
        c = r.choice(('#d85a5c', '#f0c0b4', '#f2e2cc', '#b83a4c', '#e08a78'))
        for k in (-.9, -.3, .4, 1.0):
            p.leaf(x, y, -math.pi / 2 + k, 24, 9, '#4c7a4a', .2, '#1c2c1a', False)
        bloom(p, x, y - 9, 13, c, r)
    # a row of small panels above and below: the hundred antiques
    for top, bot in ((h * .020, h * .118), (h * .882, h * .980)):
        for i in range(n):
            x0, x1 = a * i + 11, a * (i + 1) - 11
            p.rect(x0, top, x1, bot, '#2a1814')
            for d, t in ((0, 1.8), (4.5, .8)):
                p.line(skia.Path().addRect(skia.Rect(x0 + d, top + d, x1 - d, bot - d)), t, GOLD, cap='butt')
            antique(p, (x0 + x1) / 2, bot - 9, (bot - top) * .78, (i * 5 + (0 if top < h / 2 else 3)) % 7, r)
    for y in (t0 - 7, t0, t1, t1 + 7):
        p.rect(0, y - .9, w, y + .9, GOLD)
    for i in range(n):                                                    # each leaf in its own border, dark at the hinge
        for d, t in ((4.5, 2.2), (8.5, .8)):
            p.line(skia.Path().addRect(skia.Rect(a * i + d, d, a * (i + 1) - d, h - d)), t, GOLD, cap='butt')
        for x in (a * i, a * (i + 1)):
            p.rect(x - 2.4, 0, x + 2.4, h, '#0a0606')
    return p.image()


def antique(p, x, y, h, kind, r):
    """Something from a scholar's shelf, standing on y."""
    from art_kit import poly, skia, spline
    p.rect(x - h * .30, y - h * .06, x + h * .30, y, '#7a4a2c')
    y -= h * .06
    if kind in (0, 3):                                                    # a vase of blossom, or of peacock plumes
        c = ('#6a9aa4', '#c8583c')[kind == 3]
        p.fill(spline([(x - h * .07, y - h * .46), (x - h * .05, y - h * .38), (x - h * .17, y - h * .22), (x - h * .09, y), (x + h * .09, y), (x + h * .17, y - h * .22), (x + h * .05, y - h * .38), (x + h * .07, y - h * .46)], True, .4), c)
        p.rect(x - h * .15, y - h * .25, x + h * .15, y - h * .21, GOLD)
        for i in range(6):
            q = -math.pi / 2 + (i - 2.5) * .26
            e = (x + h * .48 * math.cos(q), y - h * .44 + h * .48 * math.sin(q))
            p.line(skia.Path().moveTo(x, y - h * .44).lineTo(*e), 1.2, JADE)
            p.dot(*e, h * .055, ('#e8a8a0', '#3f8a94')[kind == 3])
            p.dot(*e, h * .024, ('#f6ecd8', '#16244a')[kind == 3])
    elif kind == 1:                                                       # a three-legged incense burner
        p.dot(x, y - h * .30, h * .20, '#5c8a6a')
        p.rect(x - h * .24, y - h * .46, x + h * .24, y - h * .40, GOLD)
        for s in (-.14, 0, .14):
            p.rect(x + s * h - 2, y - h * .16, x + s * h + 2, y, '#5c8a6a')
        p.line(spline([(x, y - h * .48), (x + h * .06, y - h * .62), (x - h * .05, y - h * .74), (x + h * .04, y - h * .88)]), 1.4, IVORY, .8)
    elif kind == 2:                                                       # books in a cover
        for i, c in enumerate(('#3f6a8a', '#d8c090', '#a8402c')):
            p.rect(x - h * (.26 - .02 * i), y - h * .13 * (i + 1), x + h * (.26 - .03 * i), y - h * .13 * i - 1, c)
        p.dot(x, y - h * .50, h * .10, '#e8d8b0')
    elif kind == 4:                                                       # fingered citrons on a stand
        p.fill(poly([(x - h * .24, y - h * .16), (x + h * .24, y - h * .16), (x + h * .10, y), (x - h * .10, y)]), '#dfe6da')
        for s in (-.11, .02, .13):
            p.dot(x + s * h, y - h * .24, h * .10, '#e2b23c')
            for k in (-.4, 0, .4):
                p.petal(x + s * h, y - h * .24, -math.pi / 2 + k, 0, h * .24, h * .07, '#e8bc48', None, .5)
    elif kind == 5:                                                       # a chessboard and its bowls
        p.fill(poly([(x - h * .28, y), (x + h * .28, y), (x + h * .20, y - h * .20), (x - h * .20, y - h * .20)]), '#caa05c')
        for i in range(1, 5):
            t = i / 5
            p.line(poly([(x - h * .28 + h * .56 * t, y), (x - h * .20 + h * .40 * t, y - h * .20)], False), .8, '#4a2c18')
        for s in (-.12, .14):
            p.dot(x + s * h, y - h * .28, h * .075, ('#1a1214', IVORY)[s > 0])
    else:                                                                 # a ruyi sceptre before a screen
        p.dot(x, y - h * .36, h * .27, '#dfe0cc')
        p.line(ring(x, y - h * .36, h * .27), 2, CORAL)
        p.swell(spline([(x - h * .18, y - h * .12), (x, y - h * .34), (x + h * .17, y - h * .52)]), 3, 4, JADE)
        p.dot(x + h * .18, y - h * .54, h * .07, JADE)


def peacock(size):
    """Half of the smoked mirrors behind the bar, cut with a wheel: a peacock among peonies (the other half is this one turned)."""
    import numpy as np
    from art_kit import Image, Pen, random, spline
    from haveli_art import feather
    from taipei_art import bloom
    w, h = size
    r = random.Random(7)
    p = Pen(w, h, '#000000')
    p.swell(spline([(w * 1.02, h * .56), (w * .74, h * .53), (w * .46, h * .58), (w * .20, h * .54), (w * .04, h * .46)]), 13, 3, '#8a8a8a', 1, 40)
    for l in ([(w * .60, h * .56), (w * .50, h * .42), (w * .36, h * .34)], [(w * .24, h * .55), (w * .16, h * .66), (w * .06, h * .70)]):
        p.swell(spline(l), 6, 2, '#8a8a8a', 1, 24)
    bx, by = w * .62, h * .44

    def plume(x, y, a, L, k):
        feather(p, x, y, a, L, k, '#4a4a9a')
        ex, ey = x + L * math.cos(a), y + L * math.sin(a)
        p.dot(ex, ey, 17 * k, '#101010')
        p.line(ring(ex, ey, 18 * k), 2.6, '#f0f0f0')
        p.dot(ex + 3 * k * math.cos(a), ey + 3 * k * math.sin(a), 8 * k, '#ffffff')
    for i in range(15):                                                   # its train, falling past the branch
        t = i / 14
        plume(bx - w * .02, by + h * .06, math.pi * (.40 + .30 * t), h * (.36 + .12 * math.sin(math.pi * t) + (.05 if i % 2 else 0)), .72)
    for i in range(9):
        t = i / 8
        plume(bx, by + h * .04, math.pi * (.42 + .26 * t), h * (.25 + (.03 if i % 2 else 0)), .60)
    p.fill(spline([(bx - 12, by + 42), (bx - 32, by + 6), (bx - 22, by - 34), (bx - 6, by - 66), (bx - 14, by - 104), (bx + 4, by - 112), (bx + 14, by - 92), (bx + 18, by - 50), (bx + 30, by - 4), (bx + 14, by + 40)], True), '#b0b0b0')
    for j in range(8):
        for i in range(-2, 3):
            x, y = bx + (i + .5 * (j % 2)) * 11, by - 30 + j * 11
            if abs(x - bx) < 26:
                p.line(ring(x, y, 5.4), 1.1, '#404040')
    from art_kit import poly
    p.dot(bx - 5, by - 112, 13, '#c8c8c8')
    p.fill(poly([(bx - 16, by - 116), (bx - 34, by - 108), (bx - 14, by - 104)]), '#f0f0f0')
    p.dot(bx - 9, by - 114, 2.6, '#101010')
    for i in range(5):
        q = -math.pi / 2 - .5 + i * .25
        p.line(poly([(bx - 3, by - 124), (bx - 3 + 26 * math.cos(q), by - 124 + 26 * math.sin(q))], False), 1.3, '#d0d0d0')
        p.dot(bx - 3 + 28 * math.cos(q), by - 124 + 28 * math.sin(q), 3.6, '#ffffff')
    for x, y, s in ((.36, .33, 40), (.17, .50, 46), (.07, .70, 34), (.86, .50, 44), (.50, .44, 26)):
        for k in range(6):
            q = math.tau * k / 6 + x * 9
            p.leaf(w * x + s * .5 * math.cos(q), h * y + s * .5 * math.sin(q), q, s * 1.3, s * .5, '#8c8c8c', .2, '#e0e0e0', True)
        bloom(p, w * x, h * y, s, '#c4c4c4', r)
    g = np.asarray(p.image().convert('L')).astype(np.float32)[..., None] / 255
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    room = np.exp(-((yy / h - .30) / .30) ** 2)[..., None] * .5 + .5          # what little of the room the smoke lets through
    a = np.array((44, 32, 28), np.float32) * room * (1.15 - .3 * np.exp(-((xx / w - .9) / .3) ** 2))[..., None]
    a = a * (1 - g * .9) + np.array((232, 214, 180), np.float32) * g ** 1.15 * .92
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).convert('RGBA')


# ------------------------------------------------------------ posters, the band, small things

def framed(p, w, h, c=GOLD):
    from art_kit import skia
    for d, t in ((7, 2.6), (13, 1.0)):
        p.line(skia.Path().addRect(skia.Rect(d, d, w - d, h - d)), t, c, cap='butt')


def singer(size):
    """Tonight's singer, seen from the side against a gold moon, her fan of feathers in her hand."""
    from art_kit import Pen, letters, random, skia, spline, tone
    w, h = size
    p = Pen(w, h, TEAL)
    r = random.Random(3)
    k = w / 340
    cx, cy = w * .52, h * .36
    for i in range(40):
        a = math.tau * i / 40
        p.line(skia.Path().moveTo(cx + 150 * k * math.cos(a), cy + 150 * k * math.sin(a)).lineTo(cx + 420 * k * math.cos(a), cy + 420 * k * math.sin(a)), 7 * k, '#1f5a5c' if i % 2 else '#123c40', 1, 'butt')
    p.dot(cx, cy, 136 * k, GOLD)
    p.line(ring(cx, cy, 145 * k), 2.4 * k, GOLD)
    q = lambda *pts: [(x * k, y * k) for x, y in pts]
    skin, dress = '#f2d6b8', '#8a1f3c'
    # the dress: a high collar, a long line to the floor
    body = spline(q((168, 226), (140, 246), (112, 272), (110, 316), (128, 368), (124, 420), (108, 520), (262, 520), (246, 430), (232, 380), (240, 322), (246, 282), (226, 252), (200, 230)), True, .5)
    p.fill(body, dress, 1, ('lin', [(105 * k, 0), (250 * k, 0)], [tone(dress, 1.35), dress, tone(dress, .55)]))
    with p.clip(body):
        for _ in range(46):
            x, y, s = r.uniform(100, 260) * k, r.uniform(250, 500) * k, r.uniform(4, 7) * k
            for i in range(5):
                a = math.tau * i / 5 + x
                p.dot(x + s * .62 * math.cos(a), y + s * .62 * math.sin(a), s * .46, GOLD)
            p.dot(x, y, s * .2, IVORY)
        p.line(spline(q((184, 236), (206, 268), (226, 300), (228, 360), (236, 440), (244, 520))), 2.6 * k, GOLD)
    # neck, face in profile, eyes lowered
    p.fill(spline(q((160, 196), (164, 226), (168, 236), (198, 236), (200, 206), (196, 180)), True, .4), tone(skin, .90))
    p.fill(spline(q((164, 218), (166, 238), (200, 238), (202, 216), (184, 224)), True, .3), dress)
    p.line(spline(q((164, 218), (184, 225), (202, 216))), 2 * k, GOLD)
    face = spline(q((146, 128), (140, 146), (139, 157), (134, 170), (128, 179), (134, 184), (133, 189), (129, 194), (133, 198), (131, 203), (135, 208), (137, 218), (150, 224), (168, 216), (184, 200), (192, 170), (188, 136), (166, 118)), True, .5)
    p.fill(face, skin, 1, ('lin', [(128 * k, 0), (190 * k, 0)], ['#fbe8d2', skin, tone(skin, .84)]))
    p.fill(spline(q((129, 194), (138, 191), (143, 195), (138, 198), (133, 198)), True, .4), '#c02a34')
    p.fill(spline(q((133, 198), (139, 198), (142, 200), (137, 204), (131, 203)), True, .4), '#a82030')
    p.line(spline(q((143, 160), (150, 164), (159, 162))), 2.6 * k, '#1a1012')
    for x, y, a in ((144, 161, 2.4), (148, 164, 2.0), (153, 165, 1.7)):
        p.line(skia.Path().moveTo(x * k, y * k).lineTo((x + 6 * math.cos(a)) * k, (y + 6 * math.sin(a)) * k), 1.2 * k, '#1a1012')
    p.line(spline(q((141, 149), (150, 143), (163, 147))), 1.9 * k, '#2a1814')
    p.dot(158 * k, 186 * k, 11 * k, '#e08a78', .35, ('rad', [(158 * k, 186 * k), 12 * k], [('#e07a68', .8), ('#e07a68', 0.0)]))
    # hair in finger waves
    hair = spline(q((142, 134), (146, 116), (164, 102), (192, 100), (216, 118), (226, 148), (222, 178), (208, 200), (194, 206), (184, 198), (190, 180), (182, 164), (172, 152), (160, 146), (150, 142)), True, .5)
    p.fill(hair, '#17100f')
    with p.clip(hair):
        for i in range(7):
            d = i * 11
            p.line(spline(q((142 + d * .5, 138 + d * .2), (160 + d * .6, 126 + d * .5), (180 + d * .5, 132 + d * .8), (198 + d * .3, 124 + d), (222, 134 + d))), 1.5 * k, '#6a5448')
    p.dot(212 * k, 200 * k, 15 * k, '#17100f')
    p.line(ring(212 * k, 200 * k, 9 * k), 1.3 * k, '#6a5448')
    p.rosette(196 * k, 160 * k, 15 * k, '#d23a44', '#7a1420', 7, GOLD, 0, 2)
    p.line(skia.Path().moveTo(183 * k, 192 * k).lineTo(182 * k, 208 * k), 1.4 * k, GOLD)
    p.dot(182 * k, 211 * k, 3.6 * k, '#5fae86')
    # the fan
    ox, oy = 92 * k, 372 * k
    for j, (L, c) in enumerate(((128, '#e8dcc6'), (104, IVORY), (76, '#fffaf0'))):
        for i in range(13 - 2 * j):
            a = -math.pi / 2 + (i / (12 - 2 * j) - .5) * 2.1 - .18
            p.petal(ox, oy, a, 10 * k, L * k, 24 * k, c, '#b8a888', .74, 0, 1.0, .86, .8 * k)
            for s in (-1, 1):
                for u in range(5):
                    t = .45 + .1 * u
                    x, y = ox + L * k * t * math.cos(a), oy + L * k * t * math.sin(a)
                    p.line(skia.Path().moveTo(x, y).lineTo(x + 9 * k * math.cos(a + s * .8), y + 9 * k * math.sin(a + s * .8)), .8 * k, '#c0b090')
    p.swell(spline([(ox, oy), (ox + 6 * k, oy + 26 * k)]), 6 * k, 5 * k, GOLD)
    p.swell(spline(q((126, 282), (106, 318), (98, 346), (96, 378))), 20 * k, 11 * k, tone(skin, .94), 1, 40, 15 * k)
    p.swell(spline(q((142, 256), (126, 274), (116, 298))), 27 * k, 23 * k, tone(dress, 1.28), 1, 30, 26 * k)
    p.line(spline(q((104, 292), (116, 301), (128, 304))), 2.2 * k, GOLD)
    p.fill(spline(q((88, 378), (100, 372), (108, 380), (104, 392), (94, 396), (86, 390)), True), skin)
    p.line(spline(q((86, 370), (96, 367), (106, 374))), 3.4 * k, '#5fae86')
    p.rect(0, h * .845, w, h, LACQUER)
    p.rect(0, h * .845, w, h * .852, GOLD)
    p.fill(letters('夜夜金蓮', 'kai song', 40 * k, w / 2, h * .925, gap=.34), GOLD)
    p.fill(letters('EVERY NIGHT TILL TWO', 'limelight', 15 * k, w / 2, h * .967, gap=.12), IVORY)
    framed(p, w, h)
    return p.image()


def liner(size):
    """The steamer that brings them."""
    from art_kit import Pen, letters, poly, skia, spline, tone
    w, h = size
    k = w / 340
    p = Pen(w, h, '#e0a25a')
    p.rect(0, 0, w, h * .62, '#e0a25a', 1, ('lin', [(0, 0), (0, h * .62)], ['#1d3a56', '#4a6a7a', '#d8a060', '#f0c988'], [0, .42, .82, 1]))
    q = lambda *pts: poly([(x * k, y * k) for x, y in pts])
    for i in range(7):
        y = (300 + i * 4) * k
        p.rect(0, y, w, y + 1.2 * k, '#f4dcae', .5)
    p.dot(66 * k, 262 * k, 26 * k, '#fbe6b0')
    # the hull comes on, its bow high over the water
    p.fill(q((330, 176), (344, 170), (344, 400), (150, 400), (118, 204), (126, 196)), '#141318', 1, ('lin', [(110 * k, 0), (340 * k, 0)], ['#050507', '#26242c', '#17161c']))
    p.fill(q((118, 204), (150, 400), (128, 400), (106, 206)), '#3a3842')
    p.fill(q((344, 356), (344, 400), (150, 400), (144, 366)), '#a83222')
    p.line(spline([(x * k, y * k) for x, y in ((118, 208), (180, 198), (260, 186), (344, 178))]), 3.2 * k, IVORY)
    for j in range(3):
        for i in range(12):
            x, y = 168 + i * 15, 232 + j * 26 - i * 1.4
            p.dot(x * k, y * k, 2.6 * k, '#ffe0a0')
    for j, (x0, y0) in enumerate(((168, 176), (184, 152), (202, 130))):
        p.fill(q((x0, y0 + 20), (x0 + 4, y0), (344, y0 - 14 - j * 2), (344, y0 + 12)), IVORY, 1, ('lin', [(x0 * k, 0), (344 * k, 0)], ['#fffaf0', '#cfc4ae']))
        for i in range(10):
            x = x0 + 14 + i * 16
            p.fill(q((x, y0 + 12 - i * .9), (x + 9, y0 + 11.6 - i * .9), (x + 9, y0 + 4 - i * .9), (x, y0 + 4.4 - i * .9)), '#6a5636')
    for x, s in ((236, 1.0), (298, .92)):
        p.fill(q((x, 122), (x + 10, 46 / s), (x + 48 * s, 42 / s), (x + 44 * s, 116)), '#b83a26', 1, ('lin', [(x * k, 0), ((x + 46) * k, 0)], ['#d85a3a', '#a8301e', '#6a1a14']))
        p.fill(q((x + 8.6, 58 / s), (x + 10, 46 / s), (x + 48 * s, 42 / s), (x + 47.6 * s, 55 / s)), '#17161a')
        p.lotus((x + 26) * k, 96 * k, 15 * k, -math.pi / 2, GOLD, GOLD2, GOLD2)
        p.swell(spline([(a * k, b * k) for a, b in ((x + 28, 40), (x + 6, 22), (x - 40, 18), (x - 110, 34))]), 12 * k, 30 * k, '#3a4654', .55)
    p.line(q((214, 132), (222, 24)), 2.2 * k, '#4a3626')
    p.line(poly([(222 * k, 26 * k), (120 * k, 200 * k)], False), .9 * k, '#2a2018')
    # the sea, and a junk going out past her
    p.rect(0, 396 * k, w, h, '#17444c', 1, ('lin', [(0, 396 * k), (0, h)], ['#2a6a6c', '#0f2c34']))
    for j in range(5):
        for i in range(9):
            x, y = (i * 44 + (j % 2) * 22 - 10) * k, (404 + j * 11) * k
            p.line(spline([(x, y), (x + 11 * k, y - 4 * k), (x + 22 * k, y), (x + 33 * k, y + 3 * k), (x + 44 * k, y)]), 1.7 * k, '#8fc0ae' if j < 3 else '#4c8a86')
    for a, b, t in ((0, 0, 5.0), (-10, 7, 3.4), (12, 9, 2.6)):
        p.swell(spline([((x + a) * k, (y + b) * k) for x, y in ((92, 402), (118, 398), (136, 384), (150, 396), (178, 400), (214, 402))]), 1.0, 1.0, IVORY, 1, 40, t * k * 2)
    p.fill(q((26, 398), (100, 398), (108, 388), (92, 410), (38, 410), (16, 386)), '#5a2f1c')
    for x, a, b in ((38, 44, 78), (70, 54, 106)):
        s = q((x, 392), (x - 4, 392 - b), (x + a * .62, 392 - b * .80), (x + a * .7, 384))
        p.fill(s, '#c8522e', 1, ('lin', [(x * k, 0), ((x + 40) * k, 0)], ['#e07a48', '#9a3a1e']))
        for i in range(1, 6):
            t = i / 6
            p.line(poly([((x - 4 * t) * k, (392 - b * t) * k), ((x + a * (.7 - .08 * t)) * k, (384 + (8 - b * .8) * t) * k)], False), 1.3 * k, '#5a1f10')
    for x, y, s in ((44, 120, 1), (74, 142, .8), (30, 160, .7), (96, 96, .6)):
        p.line(spline([((x - 12 * s) * k, (y - 5 * s) * k), ((x - 4 * s) * k, (y - 6 * s) * k), (x * k, y * k), ((x + 4 * s) * k, (y - 6 * s) * k), ((x + 12 * s) * k, (y - 5 * s) * k)]), 2 * k, IVORY)
    p.rect(0, h * .865, w, h, '#efe0bc')
    p.rect(0, h * .865, w, h * .872, '#a83222')
    p.fill(letters('LOTUS LINE', 'limelight', 40 * k, w / 2, h * .930, gap=.05), '#141318')
    p.fill(letters('SHANGHAI · HONG KONG · BOMBAY', 'bebas', 17 * k, w / 2, h * .966, gap=.11), '#a83222')
    framed(p, w, h, '#141318')
    return p.image()


def orchestra(size):
    """The house band: a saxophone with lotus for a voice."""
    from art_kit import Pen, letters, poly, skia, spline, tone
    w, h = size
    k = w / 340
    p = Pen(w, h, '#3a1430')
    for i in range(9):                                                    # sound, going out in rings
        R = (430 - i * 44) * k
        p.dot(118 * k, 196 * k, R, ('#3a1430', '#4c1c3e')[i % 2])
    for i in range(5):
        p.line(spline([(x * k, (118 + i * 11 + 26 * math.sin(x * .017 + .6) * 1.0) * k) for x in range(-10, 360, 30)]), 1.4 * k, GOLD)
    for x, y, f in ((214, 92, 0), (250, 96, 1), (296, 122, 0)):
        p.fill(skia.Path().addOval(skia.Rect((x - 8) * k, (y + 26) * k, (x + 8) * k, (y + 38) * k)), IVORY)
        p.line(poly([((x + 7) * k, (y + 32) * k), ((x + 7) * k, (y - 8) * k)], False), 2.6 * k, IVORY)
        if f:
            p.fill(skia.Path().addOval(skia.Rect((x + 20) * k, (y + 20) * k, (x + 36) * k, (y + 32) * k)), IVORY)
            p.line(poly([((x + 35) * k, (y + 26) * k), ((x + 35) * k, (y - 14) * k)], False), 2.6 * k, IVORY)
            p.line(poly([((x + 7) * k, (y - 8) * k), ((x + 35) * k, (y - 14) * k)], False), 6 * k, IVORY, 1, 'butt')
    # keys of a piano sweep round behind
    for i in range(22):
        a0, a1 = math.radians(196 + i * 6.6), math.radians(196 + (i + .93) * 6.6)
        cx, cy, r0, r1 = 176, 470, 196, 286
        s = lambda r, a: ((cx + r * math.cos(a)) * k, (cy + r * math.sin(a)) * k)
        p.fill(poly([s(r0, a0), s(r1, a0), s(r1, a1), s(r0, a1)]), IVORY)
        if i % 7 not in (2, 6):
            b0, b1 = math.radians(196 + (i + .66) * 6.6), math.radians(196 + (i + 1.26) * 6.6)
            p.fill(poly([s(r0 + 34, b0), s(r1, b0), s(r1, b1), s(r0 + 34, b1)]), '#141014')
    # the horn
    tube = [(262, 178), (246, 162), (226, 166), (214, 190), (204, 262), (190, 330), (166, 372), (128, 380), (100, 352), (96, 300), (92, 252)]
    path = spline([(x * k, y * k) for x, y in tube])
    p.swell(path, 7 * k, 46 * k, '#5a3a10', 1, 80, 20 * k)
    p.swell(path, 5 * k, 42 * k, GOLD, 1, 80, 17 * k)
    p.swell(spline([((x - 3) * k, y * k) for x, y in tube]), 1.4 * k, 9 * k, '#fff0c0', .9, 80, 4 * k)
    p.fill(skia.Path().addOval(skia.Rect(46 * k, 224 * k, 138 * k, 262 * k)), GOLD)
    p.fill(skia.Path().addOval(skia.Rect(54 * k, 229 * k, 130 * k, 257 * k)), '#5a3410')
    for x, y, r in ((214, 226, 8), (209, 252, 9), (203, 279, 9), (196, 306, 9), (186, 334, 8)):
        p.dot(x * k, y * k, r * k, '#7a5418')
        p.dot(x * k, y * k, (r - 2.4) * k, '#f0d690')
    p.line(spline([(x * k, y * k) for x, y in ((228, 200), (222, 250), (210, 312))]), 2.2 * k, '#7a5418')
    p.rect(260 * k, 170 * k, 284 * k, 182 * k, '#17100f', r=4 * k)
    for x, y, s, a, c in ((92, 222, 52, -1.62, '#e8a0a0'), (54, 212, 34, -2.05, IVORY), (134, 206, 36, -1.15, '#d86a78'), (70, 150, 27, -1.8, '#d86a78'), (126, 138, 23, -1.3, IVORY), (96, 92, 17, -1.6, '#e8a0a0')):
        p.line(spline([(x * k, y * k), ((x + 92) / 2 * k, (y + 40) * k), (92 * k, 246 * k)]), 2 * k, JADE)
        p.lotus(x * k, y * k, s * k, a, c, '#6a1c30')
    p.rect(0, h * .800, w, h, LACQUER)
    p.rect(0, h * .800, w, h * .807, GOLD)
    p.fill(letters('THE GOLDEN LOTUS', 'limelight', 29 * k, w / 2, h * .868, gap=.05), GOLD)
    p.fill(letters('ORCHESTRA', 'limelight', 29 * k, w / 2, h * .924, gap=.16), GOLD)
    p.fill(letters('ELEVEN MEN AND A MOON', 'bebas', 15 * k, w / 2, h * .964, gap=.16), IVORY)
    framed(p, w, h)
    return p.image()


def drum(size):
    """The head of the bass drum."""
    from art_kit import Pen, letters, skia
    w, h = size
    p = Pen(w, h)
    m = w / 2
    p.dot(m, m, m - 1, '#e8dcc0', 1, ('rad', [(m * .8, m * .7), m * 1.4], ['#f8eed4', '#d8c49a']))
    for k, t in ((.95, 2.0), (.62, 2.0), (.59, .9)):
        p.line(ring(m, m, m * k), t, '#7a1f38')
    for word, a0, s in (('GOLDEN LOTUS', -math.pi / 2, 1), ('SHANGHAI', math.pi / 2, -1)):
        d = .245
        for i, c in enumerate(word):
            a = a0 + s * (i - (len(word) - 1) / 2) * d
            with p.at(m + m * .775 * math.cos(a), m + m * .775 * math.sin(a), a + s * math.pi / 2):
                p.fill(letters(c, 'limelight', m * .23, 0, m * .082), '#5a1230')
    p.lotus(m, m * 1.30, m * .56, -math.pi / 2, GOLD, '#7a4a14', GOLD2)
    for i in range(3):
        p.line(skia.Path().moveTo(m * (.66 - .06 * i), m * (1.34 + .055 * i)).lineTo(m * (1.34 + .06 * i), m * (1.34 + .055 * i)), 1.6, '#7a1f38')
    return p.image()


def stand(size):
    """The front of a music stand."""
    from art_kit import Pen, letters, poly, skia
    w, h = size
    p = Pen(w, h, LACQUER)
    for d, t in ((4, 3.4), (11, 1.1)):
        p.line(skia.Path().addRect(skia.Rect(d, d, w - d, h - d)), t, GOLD, cap='butt')
    m = w / 2
    for i in range(-6, 7):
        a = -math.pi / 2 + i * .20
        p.line(poly([(m + 26 * math.cos(a), h * .70 + 26 * math.sin(a)), (m + (106 - 3 * abs(i)) * math.cos(a), h * .70 + (106 - 3 * abs(i)) * math.sin(a))], False), 2.4 if i % 2 == 0 else 1.2, GOLD, cap='butt')
    p.dot(m, h * .70, 47, LACQUER)
    p.line(ring(m, h * .70, 46), 2.2, GOLD)
    p.lotus(m, h * .815, 45, -math.pi / 2, GOLD, GOLD3, GOLD2)
    p.rect(0, h * .84, w, h, LACQUER)
    p.fill(letters('GOLDEN LOTUS', 'limelight', 13, m, h * .912, gap=.05), GOLD)
    for d, t in ((4, 3.4), (11, 1.1)):
        p.line(skia.Path().addRect(skia.Rect(d, d, w - d, h - d)), t, GOLD, cap='butt')
    return p.image()


def keys(size):
    from art_kit import Pen
    w, h = size
    p = Pen(w, h, '#17120f')
    n = 52
    a = w / n
    for i in range(n):
        p.rect(i * a + .35, 0, (i + 1) * a - .35, h * .965, '#f4ecd8', 1, ('lin', [(0, 0), (0, h)], ['#b8ac94', '#f6eeda', '#fffaf0', '#cfc4ac'], [0, .2, .9, 1]))
    for i in range(n - 1):
        if (i + 5) % 7 not in (2, 6):
            p.rect((i + 1) * a - a * .30, 0, (i + 1) * a + a * .30, h * .62, '#0c0a0b', r=1.2)
            p.rect((i + 1) * a - a * .20, h * .02, (i + 1) * a + a * .06, h * .54, '#4a444a', .8, r=1)
    p.rect(0, 0, w, h * .05, '#7a1f38')
    return p.image()


def score(size):
    from art_kit import Pen, letters, random, skia
    w, h = size
    r = random.Random(4)
    p = Pen(w, h, '#f1e6cc')
    p.fill(letters('LOTUS FOXTROT', 'limelight', h * .062, w / 2, h * .10, gap=.04), '#4a1830')
    for j in range(6):
        y = h * (.18 + .132 * j)
        for i in range(5):
            p.rect(w * .07, y + i * h * .0135, w * .93, y + i * h * .0135 + .7, '#6a5a48')
        for i in range(17):
            x, d = w * (.13 + .047 * i), r.choice((0, .5, 1, 1.5, 2, 2.5, 3, 3.5)) * h * .0135
            p.dot(x, y + d, h * .0088, '#1c1412')
            p.rect(x + h * .007, y + d - h * .036, x + h * .010, y + d, '#1c1412')
    return p.image()


def label(size):
    from art_kit import Pen, letters
    w, h = size
    p = Pen(w, h)
    m = w / 2
    p.dot(m, m, m - .5, '#7a1f38')
    for k, t in ((.93, 1.6), (.50, 1.0)):
        p.line(ring(m, m, m * k), t, GOLD)
    p.fill(letters('LOTUS', 'limelight', m * .34, m, m * .62), GOLD)
    p.fill(letters('78 RPM', 'bebas', m * .26, m, m * 1.62, gap=.08), GOLD)
    p.lotus(m, m * 1.22, m * .34, -math.pi / 2, GOLD, GOLD3, GOLD2)
    p.dot(m, m, m * .05, '#0c0808')
    return p.image()


def clock_(size):
    """The clock over the bar: strokes for the hours, the hands made in the game."""
    from art_kit import Pen, letters
    w, h = size
    p = Pen(w, h)
    m = w / 2
    p.dot(m, m, m - 1, LACQUER)
    for k, t in ((.96, 4.6), (.88, 1.2), (.40, 1.2)):
        p.line(ring(m, m, m * k), t, GOLD)
    for i in range(60):
        a = math.tau * i / 60
        big = i % 5 == 0
        for r0, r1, t in (((.56, .82, 6.0 if i % 15 == 0 else 3.6),) if big else ((.78, .82, 1.3),)):
            from art_kit import poly
            p.line(poly([(m + m * r0 * math.cos(a), m + m * r0 * math.sin(a)), (m + m * r1 * math.cos(a), m + m * r1 * math.sin(a))], False), t, GOLD, cap='butt')
    p.lotus(m, m * 1.17, m * .32, -math.pi / 2, GOLD, GOLD3, GOLD2)
    return p.image()


def labels(size):
    """Paper for the bottles, eight in a row."""
    from art_kit import Pen, letters, skia
    w, h = size
    p = Pen(w, h, '#efe3c8')
    n = 8
    a = w / n
    for i, (c, ink, t) in enumerate((('#efe3c8', '#7a1f38', 'XO'), ('#17120f', GOLD, '金蓮'), ('#a83222', IVORY, 'GIN'), ('#e8d8a8', '#2f5a3c', 'LILY'), ('#1f4a52', GOLD, 'RYE'), ('#f4ead0', '#17120f', 'No 7'), ('#c89a3c', '#3a1410', '桂花'), ('#efe3c8', '#1f3a6a', 'RUM'))):
        x = a * i
        p.rect(x, 0, x + a, h, c)
        p.line(skia.Path().addRect(skia.Rect(x + 4, 4, x + a - 4, h - 4)), 1.6, ink)
        p.fill(letters(t, 'limelight kai song bebas', a * (.44 if len(t) < 3 else .30), x + a / 2, h * .56), ink)
        for j in range(3):
            p.rect(x + a * .2, h * (.68 + .07 * j), x + a * .8, h * (.68 + .07 * j) + 1.3, ink, .8)
        p.lotus(x + a / 2, h * .30, a * .16, -math.pi / 2, ink, c, ink)
    return p.image()


def skyscrapers(size):
    """What is etched into the frosted glass of the lamps and the screen of the stage: a city of steps and rays."""
    from art_kit import Pen
    w, h = size
    p = Pen(w, h)
    n = 11
    for i in range(n):
        x, k = w * (i + .5) / n, .35 + .6 * (1 - abs(i - n // 2) / (n // 2 + 1))
        for j in range(3):
            b = w / n * (.42 - .12 * j)
            p.rect(x - b, h * (1 - k * (.6 + .2 * j)), x + b, h, GOLD if (i + j) % 2 else GOLD2)
    return p.image()


SHINE = dict(
    sky=(sky, 1500, 500), mirror=(mirror, 1200, 176), onyx=(onyx, 520, 500), corner=(corner, 250, 242), club=(club, 280, 200), union=(union, 240, 228),
    dome=(dome, 380, 217), clock=(clock, 258, 225), tower=(tower, 100, 146), news=(news, 196, 238), brick=(brick, 220, 204),
    north=(deco(41, '#cdbb98', 3, (1.0, .77, .42)), 190, 286), bank=(deco(43, '#c3b698', 3, (1.0, .82, .52), coins), 184, 298),
    mansion=(deco(47, '#a0755a', 5, (1.0, .72, .40)), 296, 296), row=(row, 200, 134), slab=(slab, 120, 120), cabin=(cabin, 240, 44), quay=(quay, 640, 64), moon=(moon, 96, 96),
)
ART_ = dict(
    screen=(screen, 1010, 930), doors=(doors, 620, 900), branch=(branch, 380, 720), peacock=(peacock, 380, 500), singer=(singer, 330, 500), liner=(liner, 330, 500), orchestra=(orchestra, 330, 500),
    inlay=(inlay, 132, 620), medal=(medal, 240, 240), drum=(drum, 232, 232), dial=(clock_, 220, 220), sign=(sign, 560, 190), stand=(stand, 160, 180), panel=(panel, 380, 220),
    frieze=(frieze, 760, 96), score=(score, 110, 146), label=(label, 96, 96), labels=(labels, 512, 88), keys=(keys, 520, 52),
)


def layout(which=None):
    """Where each picture lies on its sheet: (pixels, height, shares) of the painted sheet, or of the one that shines."""
    from art_kit import regions, shelves
    of = which or ART_
    at, h = shelves({k: v[1:] for k, v in of.items()}, W, 6 if of is ART_ else 4)
    h = math.ceil(h / 64) * 64
    return at, h, regions(at, W, h)


def view(out):
    """The sheet of everything that shines by itself."""
    from PIL import Image
    at, h, _ = layout(SHINE)
    im = Image.new('RGB', (W, h), '#0b1026')
    for k, (draw, a, b) in SHINE.items():
        q = draw((a, b)).convert('RGB')
        x, y = at[k][:2]
        for dx, dy in ((-2, 0), (2, 0), (0, -2), (0, 2)):                     # its edge runs on a little, under the next size down
            im.paste(q, (x + dx, y + dy))
        im.paste(q, (x, y))
    im.save(f'{out}/shanghai-view.webp', 'WEBP', quality=86, method=6)
    print('shanghai-view', im.size, os.path.getsize(f'{out}/shanghai-view.webp') // 1024, 'KB')


def art(out):
    from art_kit import sheet
    at, h, _ = layout()
    return sheet({k: f((a, b)) for k, (f, a, b) in ART_.items()}, at, W, h, f'{out}/shanghai-art', 84)


if __name__ == '__main__':
    out, what = sys.argv[1], sys.argv[2:] or ['art', 'view']
    os.makedirs(out, exist_ok=True)
    for w in what:
        globals()[w](out)
