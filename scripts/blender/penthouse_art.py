"""What is painted in the penthouse, and the sea and sky beyond its glass.

    python penthouse_art.py OUTDIR [art view]     penthouse-art.webp, penthouse-art-a.webp and penthouse-view.webp

`art` holds the big canvas, the bronze of the lift doors, woven cane, olive branches, blocks printed in indigo, photographs,
books and bottles. GOLD in it becomes gold leaf.
`view` shines by itself: a morning over a calm sea, once ahead and once to the right, in strips that are finest at the horizon.
"""
import math
import os
import sys

GOLD, GOLD2, GOLD3 = '#d9b05c', '#b98c3e', '#8a662c'
INK, SAND, FOAM, DEEP = '#173a55', '#cdb596', '#f1ebdf', '#0e2c44'
W = 2048
FAR, EYE = 134.0, 3.7                          # how far off the sky is drawn, and how high the horizon lies
SUN = (17.0, 37.0)                             # where the sun stands: degrees to the right, and up
SKIES = (('front', -45.0, 45.0), ('right', 45.0, 135.0))
# The strips of the sky and of the sea: (degrees at the top, at the foot, pixels). Finest where one looks most.
UP = ((44.0, 24.0, 70), (24.0, 11.0, 90), (11.0, 0.0, 250))
DOWN = ((0.0, 3.0, 84), (3.0, 9.0, 104), (9.0, 30.0, 92))


# ------------------------------------------------------------ the sea and the sky

def _rows(strips, k):
    import numpy as np
    return np.concatenate([a + (b - a) * (np.arange(n * k) + .5) / (n * k) for a, b, n in strips])


def _paint(job):
    """One strip of the outlook, drawn twice as fine and brought down."""
    import numpy as np
    from PIL import Image
    import skies as S
    kind, (name, a0, a1), w = job
    k = 2
    az = a0 + (a1 - a0) * (np.arange(w * k) + .5) / (w * k)
    if kind == 'sky':
        el = _rows(UP, k)
        c = S.sky(az, el, SUN, S.Clouds(seed=5, cover=.47, size=11000., patch=34000., base=800., top=2300., rise=1.0), steps=120, rows=8, glow=.9, side=(130., 50.), light=1.35, shade='#a3bbd8')
        hills = ((-31, 9.5, 1.30), (-22, 6, .80), (-39, 5, .55), (29, 5, .42)) if name == 'front' else ((108, 17, 1.75), (124, 14, 2.5), (92, 8, .8), (66, 4, .35))
        for (hi, lo, n), r in zip(UP, np.cumsum([0] + [n * k for *_, n in UP])):
            if lo < 3:
                S.isles(c[r:r + n * k], az, el[r:r + n * k], hills, tone='#7fa6c4', low='#c6d9e2')
    else:
        c = S.sea(az, _rows(DOWN, k), SUN, high=175., deep='#0a4a76', shoal='#17809a', sparks=1.15)
    a = (S.srgb(S.soft(c)) * 255 + .5).astype(np.uint8)
    return Image.fromarray(a).resize((w, a.shape[0] // k), Image.LANCZOS)


# ------------------------------------------------------------ on the walls

def canvas(size):
    """The big canvas: sea and light in broad bands of paint, a rough sun in gold leaf."""
    import numpy as np
    from art_kit import Image, Pen, poly, random, spline
    from room_art import noise
    w, h = size
    r = random.Random(8)
    stops = [(0, '#e9dfcc'), (.20, '#e6cfae'), (.38, '#dfae88'), (.49, '#c98d78'), (.52, '#4f7486'), (.60, '#2c5f7a'), (.78, '#143f5c'), (1, '#0c2a42')]
    y = np.linspace(0, 1, h)[:, None] + (noise(w, h, 5, 3, 5, .55, .35) - .5) * .13
    c = [np.interp(y, [s for s, _ in stops], [int(q[i:i + 2], 16) for _, q in stops]) for i in (1, 3, 5)]
    a = np.stack([np.broadcast_to(v, (h, w)) for v in c], -1).astype(np.float32)
    # The marks of a wide knife: long, level, each a little lighter or darker than the last.
    k = noise(w, h, 3, 21, 6, .72, 14.0)
    a = a * (0.80 + 0.44 * k[..., None])
    a = a + (noise(w, h, 90, 5, 2, .6, 5.0)[..., None] - .5) * 26
    p = Pen(w, h)
    x0, y0, R = w * .655, h * .30, h * .165
    P = [(x0 + R * (1 + r.uniform(-.035, .035)) * math.cos(math.tau * i / 46), y0 + R * (1 + r.uniform(-.035, .035)) * math.sin(math.tau * i / 46)) for i in range(46)]
    p.fill(spline(P, True), GOLD)
    for i in range(90):                                                      # leaf that has not taken everywhere
        t, q = r.uniform(0, math.tau), R * math.sqrt(r.random())
        L = r.uniform(4, 26)
        p.rect(x0 + q * math.cos(t) - L / 2, y0 + q * math.sin(t) - .7, x0 + q * math.cos(t) + L / 2, y0 + q * math.sin(t) + r.uniform(.2, 1.2), GOLD3, .8)
    for i in range(70):                                                      # and its light on the water, laid on with the edge of the knife
        yy = h * (.525 + .40 * r.random() ** 1.3)
        s = (yy / h - .5) * 2
        xx = x0 + r.gauss(0, 1) * w * (.022 + .10 * s)
        L = r.uniform(10, 46) * (.5 + s)
        p.rect(xx - L, yy, xx + L, yy + r.uniform(1.0, 2.6), GOLD if i % 3 else '#f0d9b0', .95)
    im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).convert('RGBA')
    im.alpha_composite(p.image().convert('RGBA'))
    return im


def lift(size):
    """One leaf of the lift doors: bronze with a sun of brass rays rising over water. Its other half is the other leaf."""
    from art_kit import Pen, skia
    w, h = size
    p = Pen(w, h, '#3a2c20')
    p.rect(0, 0, w, h, '#3a2c20', 1, ('lin', [(0, 0), (0, h)], ['#4a3829', '#2c2119']))
    cx, cy, R = w, h * .60, w * .46
    with p.clip(skia.Path().addRect(skia.Rect(0, 0, w, cy))):
        for i in range(25):
            a = math.pi + (math.pi / 2) * i / 24
            r1 = R * (3.6 if i % 2 == 0 else 2.5)
            p.line(skia.Path().moveTo(cx + R * 1.10 * math.cos(a), cy + R * 1.10 * math.sin(a)).lineTo(cx + r1 * math.cos(a), cy + r1 * math.sin(a)), 2.6 if i % 2 == 0 else 1.5, GOLD, cap='butt')
        p.dot(cx, cy, R, GOLD)
        for k in (.80, .60, .40):
            p.line(skia.Path().addCircle(cx, cy, R * k), 1.6, '#6e4f22')
    for j in range(17):                                                       # water: scales of it, flatter toward the foot
        y = cy + (h - cy) * (j / 17)
        s = w / 5
        for i in range(-1, 7):
            x = i * s + (s / 2 if j % 2 else 0)
            for k, t in ((1.0, 1.7), (.66, 1.1), (.33, 1.0)):
                q = skia.Path().addArc(skia.Rect(x - s / 2 * k, y + s * .30 - s * .34 * k, x + s / 2 * k, y + s * .30 + s * .34 * k), 180, 180)
                p.line(q, t, GOLD)
    p.rect(0, 0, w, 5, GOLD)
    p.rect(0, h - 5, w, h, GOLD)
    p.rect(0, 0, 4, h, GOLD)
    return p.image()


def cane(size):
    """Cane woven as chair makers weave it: pairs up and across, singles on the slant, eight-sided holes between."""
    from art_kit import Pen, poly
    w, h = size
    p = Pen(w, h, None, 3)
    s = 20.0
    hue = ('#d9b98a', '#c9a673', '#e2c79b', '#bf9a66')
    for i in range(-int(h / s) - 2, int(w / s) + 2):
        for d in (1, -1):
            x = i * s + s / 2 + (h if d < 0 else 0)
            q = poly([(x, 0), (x + d * h, h)], False)
            p.line(q, 3.6, '#7a5a34')
            p.line(q, 2.7, hue[(i + (d > 0)) % 4])
    for i in range(int(h / s) + 2):
        for o in (-2.4, 2.4):
            q = poly([(0, i * s + o), (w, i * s + o)], False)
            p.line(q, 3.6, '#7a5a34')
            p.line(q, 2.7, hue[(i + (o > 0)) % 4])
    for i in range(int(w / s) + 2):
        for o in (-2.4, 2.4):
            q = poly([(i * s + o, 0), (i * s + o, h)], False)
            p.line(q, 3.6, '#7a5a34', dash=(s * .62, s * .38))
            p.line(q, 2.7, hue[(i * 3 + (o > 0)) % 4], dash=(s * .62, s * .38))
    return p.image()


def twig(seed, fruit=0):
    """A spray of olive: long narrow leaves in pairs, dark above and silver beneath."""
    def draw(size):
        from art_kit import Pen, random, spline, walk
        w, h = size
        p = Pen(w, h, None, 3)
        r = random.Random(seed)
        stems = [([(w * .5, h * .99), (w * .47, h * .66), (w * .55, h * .34), (w * .50, h * .07)], 3.0)]
        for x, y, tx, ty in ((.49, .74, .15, .38), (.49, .66, .86, .36), (.52, .46, .22, .12), (.53, .42, .82, .12), (.48, .82, .84, .66), (.49, .86, .13, .68)):
            stems.append(([(w * x, h * y), (w * (x + tx) / 2 + r.uniform(-8, 8), h * ((y + ty) / 2 - .05)), (w * tx, h * ty)], 1.9))
        leaves = []
        for pts, t in stems:
            q = spline(pts)
            p.swell(q, t * 1.3, t * .5, '#6d5c45')
            P = walk(q, 9 if t < 2.5 else 15)
            for i, (x, y, a, s) in enumerate(P[1:]):
                for d in (-1, 1):
                    leaves.append((x, y, a + d * r.uniform(.50, .95), w * r.uniform(.125, .185) * (1.0 - .25 * s), r.random()))
            leaves.append((P[-1][0], P[-1][1], P[-1][2], w * .15, .2))
        r.shuffle(leaves)
        for x, y, a, L, k in leaves:
            p.leaf(x, y, a, L, L * .19, ('#5d6f48', '#6c7d55', '#4e613f', '#a7b298', '#96a287')[int(k * 5)], (k - .5) * .5, None, L > 20)
        for _ in range(fruit):
            x, y, a, *_ = r.choice(leaves)
            p.dot(x + r.uniform(-5, 5), y + 7, 5.4, '#4a4a2e')
            p.dot(x + r.uniform(-5, 5) - 1.4, y + 5.2, 1.6, '#9a9a6a')
        return p.image()
    return draw


def lavender(size):
    """A tuft of lavender in flower."""
    from art_kit import Pen, random, skia
    w, h = size
    p = Pen(w, h, None, 3)
    r = random.Random(4)
    for i in range(70):
        x0 = w * (.5 + r.uniform(-.13, .13))
        a = r.uniform(-.62, .62)
        L = h * r.uniform(.62, .95) * math.cos(a * .8)
        x1, y1 = x0 + L * math.sin(a), h - L * math.cos(a * .6)
        p.line(skia.Path().moveTo(x0, h).quadTo(x0 + L * .3 * math.sin(a), h - L * .55, x1, y1), 1.4, ('#7f8f68', '#66785a', '#8f9d78')[i % 3])
        if i % 3 == 0:
            p.leaf(x0, h, a - math.pi / 2, L * .45, 4.5, '#8c9b7c', .1, None, False)
        else:
            n = 7
            for j in range(n):
                t = j / n
                x, y = x1 - math.sin(a) * 26 * (1 - t) * .9, y1 + 30 * (1 - t) - 6
                for d in (-1, 1):
                    p.dot(x + d * 2.5 * (1 - t * .6), y, 2.6 - 1.1 * t, ('#7a68b0', '#8d7cc4', '#65539a', '#a596d4')[(i + j + d) % 4])
    return p.image()


def orchid(size):
    """White moth orchids along one bowed stem, buds at its tip."""
    from art_kit import Pen, skia, spline, walk
    w, h = size
    p = Pen(w, h, None, 3)
    stem = spline([(w * .30, h), (w * .24, h * .60), (w * .34, h * .22), (w * .62, h * .10), (w * .90, h * .22)])
    p.swell(stem, 4.0, 1.8, '#6f8552')
    P = walk(stem, 20)
    for i in (20, 19, 18):
        x, y, a, _ = P[i]
        p.dot(x, y + 5, 8 - (i - 18) * 1.6, '#cfd8b4')
        p.dot(x - 2, y + 3, 3.2, '#eef0dc')
    for i, k in ((17, .72), (15, .86), (13, .96), (11, 1.0), (9, 1.0), (7, .94)):
        x, y, a, _ = P[i]
        y += h * .045
        R = w * .165 * k
        for t in (-math.pi / 2, math.pi / 6 + .15, math.pi * 5 / 6 - .15):
            p.petal(x, y, t, 0, R * .98, R * .62, '#eee9e0', '#cfc6bb', .55, 0, 1.12, .86)
        for d in (-1, 1):
            p.petal(x, y, (0 if d > 0 else math.pi) - d * .18, 0, R * 1.12, R * 1.10, '#f6f2ea', '#d6cdc2', .60, 0, 1.08, .84)
        p.petal(x, y, math.pi / 2, -R * .05, R * .48, R * .34, '#d9a13c', '#a4622a', .5, 0, 1.2, .8)
        p.dot(x, y, R * .11, '#c2587a')
        p.dot(x, y - R * .03, R * .06, '#f4e3b8')
    return p.image()


def printed(size):
    """Cloth printed from carved blocks in indigo: a lotus in each square, vines between."""
    from art_kit import Pen, skia
    w, h = size
    p = Pen(w, h, '#e9e1cf')
    n = 3
    s = w / n
    for i in range(n):
        for j in range(n):
            x, y = (i + .5) * s, (j + .5) * s
            p.rect(x - s * .47, y - s * .47, x + s * .47, y + s * .47, '#1f4468')
            p.rosette(x, y, s * .36, '#e9e1cf', '#1f4468', 8, '#e9e1cf', .10, 2, 0, '#86a3b8')
            for a in range(4):
                t = math.tau * (a + .5) / 4
                p.leaf(x + s * .36 * math.cos(t), y + s * .36 * math.sin(t), t, s * .24, s * .11, '#e9e1cf', 0, None, False)
            p.line(skia.Path().addRect(skia.Rect(x - s * .43, y - s * .43, x + s * .43, y + s * .43)), 1.6, '#e9e1cf')
    return p.image()


def ikat(size):
    """Stripes with feathered edges, sea blue on linen."""
    import numpy as np
    from art_kit import Image
    from room_art import noise
    w, h = size
    j = (noise(w, h, 40, 3, 2, .6, .1) - .5) * 9 + (noise(w, h, 6, 8, 3, .5, 1.0) - .5) * 7
    x = np.arange(w)[None] + j
    a = np.full((h, w, 3), [232, 224, 208], np.float32)
    for c, k, wide, hue in ((.5, 1, .11, '#1d4c6c'), (.26, 1, .035, '#4e86a0'), (.74, 1, .035, '#4e86a0'), (.10, 1, .018, '#1d4c6c'), (.90, 1, .018, '#1d4c6c')):
        m = np.clip((wide * w / 2 - np.abs(x - c * w)) / 3 + .5, 0, 1)[..., None]
        a = a * (1 - m) + np.array([int(hue[i:i + 2], 16) for i in (1, 3, 5)], np.float32) * m
    a *= (.92 + .16 * noise(w, h, 80, 5, 2, .6, .5))[..., None]
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


COVERS = (('#e9e2d4', '#1f1c1a', 'SEA', 0), ('#17344c', '#efe3c8', 'HOUSES', 1), ('#b4583a', '#f3e6cf', 'JAIPUR', 2), ('#d8c7a4', '#2a2a28', 'TILES', 3), ('#24443a', '#e6d3a4', 'OLIVE', 4))


def covers(size):
    """Five big books about beautiful things, seen from above."""
    from art_kit import Pen, letters, poly, skia, tone
    w, h = size
    p = Pen(w, h, '#e9e2d4')
    a = w / len(COVERS)
    for i, (c, ink, t, k) in enumerate(COVERS):
        x = i * a
        p.rect(x, 0, x + a, h, c)
        p.rect(x, 0, x + 6, h, tone(c, .8))
        m, y = x + a / 2, h * .42
        if k == 0:
            for j in range(9):
                p.line(skia.Path().moveTo(x + 16, h * (.24 + .045 * j)).cubicTo(x + a * .4, h * (.20 + .045 * j), x + a * .6, h * (.28 + .045 * j), x + a - 16, h * (.24 + .045 * j)), 1.6, '#2c5f7a')
        elif k == 1:
            for x0, hh in ((-34, 40), (-10, 62), (16, 48)):
                p.rect(m + x0, y + 30 - hh, m + x0 + 20, y + 30, ink)
                p.rect(m + x0 + 5, y + 34 - hh, m + x0 + 15, y + 46 - hh, c)
        elif k == 2:
            q = skia.Path().moveTo(m - 28, y + 36).lineTo(m - 28, y - 6).cubicTo(m - 28, y - 30, m - 8, y - 28, m, y - 46).cubicTo(m + 8, y - 28, m + 28, y - 30, m + 28, y - 6).lineTo(m + 28, y + 36).close()
            p.fill(q, ink)
            p.lotus(m, y + 24, 18, -math.pi / 2, c, ink, c)
        elif k == 3:
            for dx, dy in ((-19, -26), (19, -26), (-19, 24), (19, 24)):
                p.rect(m + dx - 16, y + dy - 22, m + dx + 16, y + dy + 22, '#f6f1e4', r=4)
                p.dot(m + dx, y + dy, 8, '#b8402c' if dx * dy > 0 else '#1f6a4a')
        else:
            for j in range(7):
                t_ = -math.pi / 2 + (j - 3) * .32
                p.leaf(m, y + 34, t_, 66, 13, ink if j % 2 else '#a8b88a', 0, None, True)
        p.fill(letters(t, 'bebas', 21, m, h * .84, gap=.12), ink)
    return p.image()


def photos(size):
    """Three photographs in black and white: a dhow, a wave, hands over a table of tiles."""
    import numpy as np
    from art_kit import Image, Pen, poly, skia
    from room_art import noise
    w, h = size
    a = w // 3
    out_ = Image.new('RGB', (w, h))
    g = np.linspace(1, 0, h)[:, None]
    sky_ = 150 + 80 * (1 - g) + 30 * (noise(a, h, 3, 2, 4) - .5)
    one = np.where(np.arange(h)[:, None] < h * .62, sky_, 95 + 70 * (noise(a, h, 14, 5, 3, .6, 5.0) - .3))
    p = Pen(a, h)
    p.fill(poly([(a * .30, h * .58), (a * .72, h * .10), (a * .74, h * .56)]), '#e8e8e8')
    p.fill(skia.Path().moveTo(a * .18, h * .57).quadTo(a * .50, h * .74, a * .90, h * .55).lineTo(a * .84, h * .66).lineTo(a * .28, h * .67).close(), '#1c1c1c')
    p.line(poly([(a * .52, h * .60), (a * .60, h * .16)], False), 2, '#222222')
    im = Image.fromarray(np.clip(np.broadcast_to(one, (h, a)), 0, 255).astype(np.uint8)).convert('RGBA')
    im.alpha_composite(p.image().convert('RGBA'))
    out_.paste(im.convert('RGB'), (0, 0))
    y, x = np.mgrid[0:h, 0:a].astype(np.float32)
    f = noise(a, h, 5, 9, 5, .6, .8)
    crest = h * (.42 + .16 * np.sin(x / a * 3.0 + .4))
    two = np.where(y < crest, 205 - 40 * f, 60 + 120 * np.clip(1 - (y - crest) / (h * .4), 0, 1) ** 2 + 90 * np.clip(f - .5, 0, 1) * 2)
    out_.paste(Image.fromarray(np.clip(two, 0, 255).astype(np.uint8)).convert('RGB'), (a, 0))
    p = Pen(a, h, '#4a4a4a')
    p.rect(0, 0, a, h, '#4a4a4a', 1, ('rad', [(a * .5, h * .45), a * .8], ['#8c8c8c', '#262626']))
    for i in range(6):
        p.rect(a * (.10 + .135 * i), h * .56, a * (.10 + .135 * i) + a * .118, h * .80, '#efefef', r=3)
        p.dot(a * (.10 + .135 * i) + a * .059, h * .68, a * .030, '#555555')
    for d in (0, 1):
        with p.at(a * (.24 + .5 * d), h * .54, (-.35, .35)[d]):
            for j in range(4):
                p.rect(-a * .10 + a * .052 * j, -h * .30, -a * .10 + a * .052 * j + a * .046, h * .06 - abs(j - 1.5) * 5, '#c4c4c4', r=6)
            p.rect(-a * .11, -h * .46, a * .115, -h * .16, '#b4b4b4', r=14)
    out_.paste(p.image().convert('RGB'), (2 * a, 0))
    return out_


def indicator(size):
    """Which floor the lift is at."""
    from art_kit import Pen, letters, poly
    w, h = size
    p = Pen(w, h, '#1d1814')
    p.fill(letters('PH', 'bebas', h * .70, w * .5, h * .76, gap=.08), '#ffd89a')
    for s in (-1, 1):
        x, y = w * (.5 + .34 * s), h * .5
        p.fill(poly([(x - 9, y + 7 * s), (x + 9, y + 7 * s), (x, y - 8 * s)]), '#6b4c22')
    return p.image()


def labels(size):
    """Paper for the bottles, eight in a row."""
    from art_kit import Pen, letters, skia
    w, h = size
    p = Pen(w, h, '#f2ecdf')
    a = w / 8
    for i, (c, ink, t) in enumerate((('#f2ecdf', '#173a55', 'GIN'), ('#173a55', GOLD, 'SEA'), ('#efe3c8', '#7a4a1c', 'RUM'), ('#24443a', '#efe3c8', 'OLIO'), ('#f6f1e6', '#1f1c1a', 'No 9'), ('#c9a24e', '#2a1c10', 'VSOP'), ('#e8ddc6', '#8a2f22', 'ROSE'), ('#1d1814', GOLD, 'MALT'))):
        x = a * i
        p.rect(x, 0, x + a, h, c)
        p.line(skia.Path().addRect(skia.Rect(x + 5, 5, x + a - 5, h - 5)), 1.3, ink)
        p.fill(letters(t, 'bebas', a * .36, x + a / 2, h * .60), ink)
        for j in range(2):
            p.rect(x + a * .24, h * (.72 + .08 * j), x + a * .76, h * (.72 + .08 * j) + 1.2, ink, .8)
    return p.image()


SHINE = dict(front=(None, 2040, sum(n for *_, n in UP)), right=(None, 2040, sum(n for *_, n in UP)), front_sea=(None, 2040, sum(n for *_, n in DOWN)), right_sea=(None, 2040, sum(n for *_, n in DOWN)))
ART_ = dict(
    canvas=(canvas, 660, 430), lift=(lift, 300, 600), cane=(cane, 420, 320), olive=(twig(3), 300, 300), olive2=(twig(9, 9), 300, 300), lavender=(lavender, 240, 250),
    orchid=(orchid, 230, 330), printed=(printed, 216, 216), ikat=(ikat, 216, 216), covers=(covers, 600, 156), photos=(photos, 480, 190), indicator=(indicator, 200, 60), labels=(labels, 512, 84),
)


def layout(which=None):
    """Where each picture lies on its sheet: (pixels, height, shares) of the painted sheet, or of the one that shines."""
    from art_kit import regions, shelves
    of = which or ART_
    at, h = shelves({k: v[1:] for k, v in of.items()}, W, 6 if of is ART_ else 4)
    h = math.ceil(h / 64) * 64
    return at, h, regions(at, W, h)


def view(out):
    """The sheet of everything that shines by itself. Its clouds take about two minutes."""
    from multiprocessing import Pool
    from PIL import Image
    at, h, _ = layout(SHINE)
    im = Image.new('RGB', (W, h), '#9fc0d8')
    jobs = [('sky', s, 2040) for s in SKIES] + [('sea', s, 2040) for s in SKIES]
    with Pool(4) as pool:
        for (kind, s, _), q in zip(jobs, pool.map(_paint, jobs, 1)):
            x, y = at[s[0] + ('' if kind == 'sky' else '_sea')][:2]
            for dx, dy in ((-2, 0), (2, 0), (0, -2), (0, 2)):
                im.paste(q, (x + dx, y + dy))
            im.paste(q, (x, y))
    im.save(f'{out}/penthouse-view.webp', 'WEBP', quality=84, method=6)
    print('penthouse-view', im.size, os.path.getsize(f'{out}/penthouse-view.webp') // 1024, 'KB')


def art(out):
    from art_kit import sheet
    at, h, _ = layout()
    sheet({k: draw((w, hh)) for k, (draw, w, hh) in ART_.items()}, at, W, h, f'{out}/penthouse-art', quality=88)


if __name__ == '__main__':
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    for name in sys.argv[2:] or ('art', 'view'):
        dict(art=art, view=view)[name](sys.argv[1])
