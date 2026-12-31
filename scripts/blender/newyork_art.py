"""What is painted in the Manhattan loft, and the city that shines outside its windows.

    python newyork_art.py OUTDIR [art view]     new-york-art.webp, new-york-art-a.webp and new-york-view.webp

`art` holds what hangs on the bricks: a tile maker's sign that has faded there for a hundred years, a great canvas, prints,
records and their sleeves, the blackboard over the coffee bar, a street's name in mosaic. GOLD in it becomes gold leaf.
`view` shines by itself: the sky over the city, and the fronts of its towers, whose windows are laid over them again and
again. The towers, the shops and the people are nobody's.
"""
import math
import os
import sys

GOLD, GOLD2 = '#d9b05c', '#b98c3e'
INK, CREAM, RUST, OCHRE, TEAL = '#17161a', '#efe4cc', '#a8442a', '#c98a34', '#1f4a52'
W = 2048
SKY = (132.0, 68, -44.0, 110.0)                # the picture of the sky: how far off, how many degrees to each side, its foot and its top


# ------------------------------------------------------------ the painted sign

def dots(p, x, y, r, a, b, c):
    """The One Dot as the old carvers cut it."""
    p.dot(x, y, r, a)
    p.dot(x, y, r * .84, CREAM)
    for i in range(12):
        t = i * math.pi / 6
        p.dot(x + r * .64 * math.cos(t), y + r * .64 * math.sin(t), r * .115, b)
    p.dot(x, y, r * .44, c)
    p.dot(x, y, r * .30, CREAM)
    p.dot(x, y, r * .16, a)


def tile(p, x, y, w, a, face):
    """A tile standing a little turned, painted flat as a sign painter would."""
    from art_kit import poly
    h = w * 1.34
    with p.at(x, y, a):
        d = w * .20
        p.fill(poly([(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2 + d, -h / 2 - d * .7), (-w / 2 + d, -h / 2 - d * .7)]), '#cdbf9c')
        p.fill(poly([(w / 2, -h / 2), (w / 2 + d, -h / 2 - d * .7), (w / 2 + d, h / 2 - d * .7), (w / 2, h / 2)]), '#2f6a4c')
        p.rect(-w / 2, -h / 2, w / 2, h / 2, CREAM, r=w * .06)
        p.rect(-w / 2 + 5, -h / 2 + 5, w / 2 - 5, h / 2 - 5, '#f6eeda', r=w * .05)
        if face == 'dot':
            dots(p, 0, 0, w * .36, '#1d4a6a', '#a63324', '#2f6a4c')
        elif face == 'bamboo':
            for i, (bx, by) in enumerate(((0, -.30), (-.22, .28), (.22, .28))):
                cx, cy = bx * w, by * h * .82
                col = '#a63324' if i == 0 else '#2f6a4c'
                for s in (-1, 1):
                    p.rect(cx - w * .075, cy + s * h * .11 - h * .085, cx + w * .075, cy + s * h * .11 + h * .085, col, r=w * .05)
                p.rect(cx - w * .10, cy - h * .018, cx + w * .10, cy + h * .018, col, r=3)
        else:
            for i in range(5):
                bx, by = ((-.25, -.30), (.25, -.30), (0, 0), (-.25, .30), (.25, .30))[i]
                dots(p, bx * w, by * h * .86, w * .17, ('#1d4a6a', '#2f6a4c', '#a63324', '#2f6a4c', '#1d4a6a')[i], '#a63324', '#1d4a6a')


def ghost(size):
    """The maker's sign, painted on the bricks when they were an outside wall, and faded since."""
    import numpy as np
    from PIL import Image
    from art_kit import Pen, letters, skia, spline
    from room_art import noise
    w, h = size
    p = Pen(w, h, ss=2)
    p.rect(0, 0, w, h, '#1d3f47')
    p.rect(16, 16, w - 16, h - 16, CREAM)
    p.rect(24, 24, w - 24, h - 24, '#1d3f47')
    p.rect(24, 24, w - 24, h * .30, '#8e3424')
    p.rect(24, h * .30, w - 24, h * .30 + 7, CREAM)
    p.fill(letters('LOTUS & SONS', 'limelight', h * .185, w * .60, h * .235, gap=.06), CREAM)
    big = letters('MAHJONG', 'bebas', h * .52, w * .655, h * .745, gap=.03)
    for k in range(9, 0, -1):
        with p.at(k * 1.15, k * 1.05):
            p.fill(big, '#0d2026')
    p.fill(big, '#e7c36a')
    p.line(big, 2.2, CREAM)
    p.fill(letters('TILES OF BONE & BAMBOO', 'bebas', h * .118, w * .655, h * .872, gap=.075), CREAM)
    p.fill(letters('CARVED ON THESE FLOORS SINCE 1921', 'bebas', h * .058, w * .655, h * .943, gap=.12), '#cfd8cc')
    tile(p, w * .115, h * .60, h * .36, -.20, 'bamboo')
    tile(p, w * .245, h * .56, h * .36, .14, 'five')
    tile(p, w * .175, h * .66, h * .40, -.03, 'dot')
    a = np.asarray(p.image()).astype(np.float32).copy()
    soft, fine, streak = noise(w, h, 5, 11, 6, .6), noise(w, h, 60, 12, 4, .7), noise(w, h, 150, 13, 3, .6, .04)
    keep = np.clip((soft * .75 + fine * .40 + streak * .22 - .40) * 3.6, 0, 1)          # where the weather has left it
    rows = np.arange(h)[:, None] / h
    keep *= np.clip(1.15 - .5 * np.maximum(0, rows - .72) / .28 * (soft > .5), 0, 1)
    edge = np.minimum(np.minimum(np.arange(w)[None], np.arange(w)[None, ::-1]) / 26, np.minimum(rows * h, h - rows * h) / 22)
    keep *= np.clip(edge + (fine - .5) * 1.4, 0, 1)
    a[..., :3] = a[..., :3] * (.80 + .30 * soft[..., None]) * .92 + 8
    a[..., 3] = 255 * (.18 + .62 * keep) * (keep > .02)
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), 'RGBA')


# ------------------------------------------------------------ pictures

def bristle(p, path, wide, color, r, a=.85, dry=.35):
    """One stroke of a broad brush: a body of paint, and over it hairs that carry a little more or less of it. Neighbours
    carry nearly the same, so they read as paint and not as wires; toward the end the paint runs out hair by hair."""
    from art_kit import poly, tone, walk
    P = walk(path, 40)
    n = max(14, int(wide / 1.5))
    load = [r.random() for _ in range(n // 7 + 3)]
    carry = lambda i: (lambda k, f: load[k] * (1 - f) + load[k + 1] * f)(int(i / 7), (i / 7) % 1)
    for i in range(n):
        o = (i / (n - 1) - .5) * wide
        c = carry(i)
        end = 1 - dry * (.75 * (1 - c) + .25 * r.random()) ** 1.3
        pts = [(x - math.sin(t) * o, y + math.cos(t) * o) for x, y, t, s in P if .02 * (1 - c) <= s <= end]
        if len(pts) > 1:
            p.line(poly(pts, False), wide / n * 2.6, tone(color, .84 + .30 * c + r.uniform(-.035, .035)), a, 'butt')
        if i % 3 == 0 and r.random() < .5:                                # a hair that ran ahead of the others
            q = [(x - math.sin(t) * o, y + math.cos(t) * o) for x, y, t, s in P if end <= s <= end + .10 * r.random()]
            if len(q) > 1:
                p.line(poly(q, False), wide / n * .9, tone(color, .95), a * .7, 'butt')


def canvas(size):
    """A great abstract: night, brick and gold in broad strokes."""
    from art_kit import Pen, poly, random, spline
    w, h = size
    r = random.Random(5)
    p = Pen(w, h, '#e6dbc4', ss=2)
    at = lambda x, y: (x * w, y * h)
    for _ in range(26):
        x, y = r.uniform(-.1, 1.0), r.uniform(0, 1)
        bristle(p, spline([at(x, y), at(x + .15, y + r.uniform(-.06, .06)), at(x + .34, y + r.uniform(-.1, .1))]), h * r.uniform(.10, .22), r.choice(('#efe6d2', '#dccfb2', '#e9ddc6', '#cfc3aa')), r, a=.5)
    bristle(p, spline([at(-.05, .80), at(.25, .74), at(.55, .82), at(1.06, .70)]), h * .34, '#1c2b44', r, a=.95, dry=.12)
    bristle(p, spline([at(.02, .60), at(.20, .52), at(.44, .60), at(.62, .50)]), h * .20, '#2f4a66', r, a=.8)
    bristle(p, spline([at(.60, 1.06), at(.64, .62), at(.60, .30), at(.70, -.06)]), h * .24, '#9c3b22', r, a=.95, dry=.2)
    bristle(p, spline([at(.74, .98), at(.79, .60), at(.77, .34), at(.84, .10)]), h * .12, '#c46a34', r, a=.9)
    bristle(p, spline([at(.10, .16), at(.30, .22), at(.52, .12), at(.80, .20)]), h * .13, '#15151b', r, a=.95, dry=.5)
    bristle(p, spline([at(.16, .92), at(.22, .56), at(.36, .30), at(.52, .34), at(.50, .62), at(.36, .72)]), h * .055, '#0f0f14', r, a=.98, dry=.3)
    for x, y, a, b in ((.31, .40, .085, .13), (.405, .33, .05, .09), (.88, .44, .06, .22), (.115, .33, .04, .10)):
        q = [at(x + r.uniform(-.004, .004), y), at(x + a, y + r.uniform(-.01, .01)), at(x + a + r.uniform(-.006, .006), y + b), at(x, y + b + r.uniform(-.01, .01))]
        p.fill(poly(q), GOLD)
    for _ in range(46):
        x, y = at(r.uniform(.05, .95), r.uniform(.05, .9))
        p.dot(x, y, r.uniform(1, 5), r.choice(('#15151b', '#9c3b22', '#e6dbc4', '#1c2b44')), .9)
    for x, y, l in ((.655, .66, .26), (.62, .55, .18), (.33, .70, .22), (.80, .58, .3), (.46, .86, .12)):
        p.line(spline([at(x, y), at(x + .002, y + l * .5), at(x - .001, y + l)]), 3, '#7c2c1a' if x > .6 else '#15151b', .8)
    return p.image()


def jazz(size):
    """A print for a night of music: a horn, a moon, a street of windows."""
    from art_kit import Pen, letters, poly, skia, spline
    w, h = size
    p = Pen(w, h, '#e8d9b8')
    p.rect(12, 12, w - 12, h - 12, '#16233c')
    p.dot(w * .66, h * .27, w * .20, '#e9b44c')
    for i, (x, t) in enumerate(((.08, .50), (.20, .40), (.31, .47), (.70, .44), (.82, .36), (.92, .48))):
        p.rect(x * w, t * h, (x + .13) * w, h * .66, ('#223a5c', '#1c3050')[i % 2])
        for j in range(5):
            for k in range(3):
                if (i * 7 + j * 3 + k) % 4 == 0:
                    p.rect((x + .02 + k * .038) * w, (t + .025 + j * .045) * h, (x + .04 + k * .038) * w, (t + .045 + j * .045) * h, '#f0c56a')
    horn = skia.Path().moveTo(w * .16, h * .62).cubicTo(w * .40, h * .58, w * .55, h * .54, w * .70, h * .44).lineTo(w * .88, h * .33).lineTo(w * .93, h * .56).lineTo(w * .74, h * .50).cubicTo(w * .56, h * .60, w * .40, h * .63, w * .17, h * .655).close()
    p.fill(horn, '#d9662c')
    p.line(spline([(w * .30, h * .63), (w * .30, h * .72), (w * .50, h * .72), (w * .58, h * .66), (w * .54, h * .575)]), 9, '#d9662c')
    for i in range(3):
        p.line(poly([(w * (.36 + i * .065), h * (.60 - i * .012)), (w * (.36 + i * .065), h * (.535 - i * .012))], False), 7, '#e8d9b8')
        p.dot(w * (.36 + i * .065), h * (.53 - i * .012), 6, '#e8d9b8')
    p.fill(letters('MIDNIGHT', 'limelight', w * .150, w / 2, h * .845, gap=.02), '#e8d9b8')
    p.fill(letters('ON THE ROOF', 'bebas', w * .094, w / 2, h * .915, gap=.16), '#d9662c')
    return p.image()


def bridge(size):
    """An engineer's drawing of a bridge, white lines on blue."""
    from art_kit import Pen, letters, poly, skia
    w, h = size
    p = Pen(w, h, '#1c3f63')
    lo, hi = '#dfe9ef', '#9db7c9'
    line = lambda pts, k=1.4, c=lo, a=.95: p.line(poly(pts, False), k, c, a)
    for i in range(1, 24):
        line([(i * w / 24, 0), (i * w / 24, h)], .5, hi, .22)
    for i in range(1, 14):
        line([(0, i * h / 14), (w, i * h / 14)], .5, hi, .22)
    p.line(poly([(12, 12), (w - 12, 12), (w - 12, h - 12), (12, h - 12)]), 1.6, lo)
    deck = h * .62
    T = (w * .28, w * .72)
    top = h * .24
    main = lambda x: deck - 10 - (deck - 10 - top) * ((x - w / 2) / (T[1] - w / 2)) ** 2
    cable = [(12, deck - 2)] + [(12 + (T[0] - 12) * t, deck - 2 - (deck - 2 - top) * t ** 1.35) for t in (i / 12 for i in range(1, 13))] + [(x, main(x)) for x in (T[0] + (T[1] - T[0]) * i / 40 for i in range(1, 41))]
    cable += [(w - x, y) for x, y in cable[:13][::-1]][1:]
    line(cable, 2.4)
    for x, y in [(12 + (T[0] - 12) * i / 9, None) for i in range(1, 9)] + [(T[0] + (T[1] - T[0]) * i / 26, None) for i in range(1, 26)] + [(w - 12 - (T[0] - 12) * i / 9, None) for i in range(1, 9)]:
        q = min(cable, key=lambda c: abs(c[0] - x))
        line([(x, q[1]), (x, deck)], .8)
    line([(12, deck), (w - 12, deck)], 2.4)
    line([(12, deck + 7), (w - 12, deck + 7)], 1.4)
    for i in range(60):
        x = 12 + (w - 24) * i / 60
        line([(x, deck), (x + (w - 24) / 120, deck + 7), (x + (w - 24) / 60, deck)], .7)
    for tx in T:
        for s in (-1, 1):
            line([(tx + s * 15, h * .80), (tx + s * 11, top - 6)], 2.2)
        line([(tx - 14, top - 6), (tx + 14, top - 6)], 2.4)
        line([(tx - 13, top - 12), (tx + 13, top - 12)], 1.4)
        for a, b in ((top + 8, deck - 26), (deck + 16, h * .80)):                # pointed openings in the pier
            for s in (-1, 1):
                line([(tx + s * 2, b), (tx + s * 2, a + 9), (tx + s * 5, a), (tx + s * 8.6, a + 9), (tx + s * 8.6, b)], 1.0)
        line([(tx - 20, h * .80), (tx + 20, h * .80), (tx + 20, h * .84), (tx - 20, h * .84), (tx - 20, h * .80)], 1.6)
    for i in range(3):
        line([(12, h * (.855 + .012 * i)), (w - 12, h * (.855 + .012 * i))], .8, hi, .7)
    line([(T[0], h * .935), (T[1], h * .935)], .9)
    for tx in T:
        line([(tx, h * .92), (tx, h * .95)], .9)
    p.fill(letters('1595 FT 6 IN', 'bebas', h * .040, w / 2, h * .925, gap=.14), lo)
    p.fill(letters('EAST RIVER BRIDGE', 'bebas', h * .062, w * .5, h * .115, gap=.22), lo)
    p.fill(letters('SHEET 4', 'bebas', h * .040, w * .93, h * .945, gap=.1), lo)
    return p.image()


def target(size):
    """One Dot, as large as a picture."""
    from art_kit import Pen, TAU
    w, h = size
    p = Pen(w, h, '#f1e7d2')
    x, y, r = w / 2, h * .47, w * .36
    for k, c in ((1.0, '#1d3f5c'), (.86, '#f1e7d2'), (.80, '#a8392a'), (.50, '#f1e7d2'), (.44, '#23614a'), (.26, '#f1e7d2'), (.19, '#a8392a')):
        p.dot(x, y, r * k, c)
    for i in range(16):
        t = TAU * i / 16
        p.dot(x + r * .65 * math.cos(t), y + r * .65 * math.sin(t), r * .066, '#f1e7d2')
    p.rect(w * .40, h * .895, w * .60, h * .899, '#1d3f5c')
    return p.image()


def sleeve(k):
    def draw(size):
        """A record's sleeve: a pattern, two colours and a paper ground."""
        from art_kit import Pen, TAU, poly, random, spline
        w, h = size
        r = random.Random(40 + k)
        a, b, c = (('#e9dcc0', '#b5442a', '#17161a'), ('#1b2f4c', '#e0a23e', '#e9dcc0'), ('#d2632c', '#f0dcb0', '#23201f'), ('#e6e0d0', '#2a5d63', '#d18c33'),
                   ('#17161a', '#c94f33', '#e9dcc0'), ('#c9a03e', '#1f2d40', '#f3e8cf'), ('#24443c', '#e8cf9a', '#c1552e'), ('#efe4cc', '#7a2433', '#2c3a56'))[k]
        p = Pen(w, h, a, ss=3)
        if k == 0:
            for i in range(6):
                p.dot(w * .5, h * .55, w * (.44 - .07 * i), b if i % 2 == 0 else a)
        elif k == 1:
            for i in range(7):
                p.line(spline([(w * (.12 + .125 * i), h), (w * (.12 + .125 * i + .08 * math.sin(i)), h * .5), (w * (.12 + .125 * i), h * (.18 + .05 * (i % 3)))]), 9, b if i % 2 else c)
        elif k == 2:
            for i in range(4):
                for j in range(4):
                    with p.at(w * (.2 + .2 * i), h * (.2 + .2 * j), (i * 3 + j) % 4 * math.pi / 2):
                        p.fill(poly([(-w * .1, -w * .1), (w * .1, -w * .1), (-w * .1, w * .1)]), b if (i + j) % 2 else c)
        elif k == 3:
            p.rect(0, h * .62, w, h, b)
            p.dot(w * .5, h * .62, w * .27, c)
            p.rect(0, h * .62, w, h, b)
            for i in range(6):
                p.rect(w * .24 + i * 2, h * (.66 + .05 * i), w * .76 - i * 2, h * (.675 + .05 * i), c)
        elif k == 4:
            for i in range(9):
                p.rect(w * (.1 + .09 * i), h * (.5 - .32 * abs(math.sin(i * 1.1 + .4))), w * (.155 + .09 * i), h * (.5 + .32 * abs(math.sin(i * 1.7 + .9))), b if i % 3 else c)
        elif k == 5:
            for i in range(14):
                t = TAU * i / 14
                p.petal(w / 2, h / 2, t, w * .08, w * .44, w * .15, b if i % 2 else c, None, .6)
            p.dot(w / 2, h / 2, w * .09, a)
        elif k == 6:
            for i in range(5):
                p.line(poly([(w * .06, h * (.18 + .15 * i)), (w * .30, h * (.10 + .15 * i)), (w * .52, h * (.22 + .15 * i)), (w * .74, h * (.10 + .15 * i)), (w * .95, h * (.2 + .15 * i))], False), 8, b if i % 2 else c)
        else:
            p.rect(w * .14, h * .14, w * .52, h * .66, b)
            p.rect(w * .46, h * .40, w * .86, h * .86, c, .92)
            p.dot(w * .66, h * .30, w * .10, OCHRE)
        p.rect(0, 0, w, h, '#ffffff', 1, ('lin', [(0, 0), (w, h)], [('#ffffff', .10), ('#000000', .16)]))
        return p.image()
    return draw


def spines(size):
    """The backs of a few hundred records, close together."""
    from art_kit import Pen, random, tone
    w, h = size
    r = random.Random(17)
    p = Pen(w, h, '#1a1614', ss=3)
    x = 0.0
    while x < w:
        d = r.choice((2.2, 2.6, 2.6, 3.0, 3.4, 5.2))
        c = r.choice(('#e6dcc6', '#d8ccb2', '#c9bda4', '#8c3a2a', '#2b4358', '#1d1b1d', '#b88a3c', '#3f5a4c', '#6d2a34', '#cfc6b6', '#4a4a50', '#b45c34', '#e9e2d2', '#23302f'))
        y = r.uniform(0, 3)
        p.rect(x, y, x + d - .45, h, tone(c, r.uniform(.8, 1.05)))
        ink = '#2a2422' if sum(int(c[i:i + 2], 16) for i in (1, 3, 5)) > 380 else '#e2d6bc'
        y += r.uniform(5, 14)
        while y < h * .8:
            q = r.uniform(4, 16)
            p.rect(x + d * .28, y, x + d * .62, y + q, ink, .7)
            y += q + r.uniform(2.5, 9)
            if r.random() < .25:
                break
        x += d
    return p.image()


def vinyl(size):
    """A record from above: the light lies on its grooves in two fans."""
    import numpy as np
    from PIL import Image
    from art_kit import Pen, TAU, letters
    w, _ = size
    n = w * 2
    y, x = np.mgrid[0:n, 0:n].astype(np.float32) - n / 2 + .5
    r = np.hypot(x, y) / (n / 2)
    a = np.arctan2(y, x)
    fan = np.clip(np.cos(2 * (a - .7)), 0, 1) ** 18
    groove = .5 + .5 * np.sin(r * 430)
    gap = np.minimum.reduce([np.abs(r - q) for q in (.52, .66, .81, .93)])
    v = 15 + 10 * groove + fan * (52 + 44 * groove) * (r > .40)
    v = np.where(gap < .004, 10 + 40 * fan, v)
    im = np.stack([v * 1.02, v, v * 1.04, np.where(r < .995, 255, 255)], -1)
    im = Image.fromarray(np.clip(im, 0, 255).astype(np.uint8), 'RGBA').resize((w, w), Image.LANCZOS)
    p = Pen(w, w, ss=3)
    m = w / 2
    p.dot(m, m, w * .175, RUST)
    p.dot(m, m, w * .160, CREAM)
    p.dot(m, m, w * .152, RUST)
    p.rect(m - w * .11, m - w * .004, m + w * .11, m + w * .004, CREAM)
    p.fill(letters('LOTUS', 'limelight', w * .062, m, m - w * .045, gap=.06), CREAM)
    p.fill(letters('SIDE B', 'bebas', w * .040, m, m + w * .080, gap=.1), CREAM)
    p.dot(m, m, w * .010, '#d8d4c8')
    im.alpha_composite(p.image())
    return im


def menu(size):
    """The blackboard over the coffee bar."""
    import numpy as np
    from PIL import Image
    from art_kit import Pen, letters, skia, spline
    from room_art import noise
    w, h = size
    p = Pen(w, h, ss=3)
    white, amber = '#ece7da', '#f0c06a'
    p.fill(letters('TONIGHT', 'limelight', w * .150, w / 2, h * .150, gap=.05), white)
    for y in (.185, .197):
        p.line(spline([(w * .12, h * y), (w * .5, h * (y + .004)), (w * .88, h * y)]), 1.8, amber)
    for i, (a, b) in enumerate((('MASALA CHAI', '4'), ('FLAT WHITE', '4'), ('DRIP, ALL NIGHT', '2'), ('CHEESECAKE', '6'))):
        y = h * (.285 + .083 * i)
        q = letters(a, 'bebas', w * .098, w * .11, y, gap=.05, mid=False)
        p.fill(q, white, .95)
        p.fill(letters(b, 'bebas', w * .104, w * .86, y), amber)
        x0 = q.getBounds().right() + 8
        p.line(skia.Path().moveTo(x0, y - 3).lineTo(w * .81, y - 3), 1.8, white, .5, dash=(1.5, 7))
    with p.at(w * .5, h * .742, k=.80):                                     # a cup, drawn in three lines
        p.line(spline([(-52, -26), (-46, 14), (-22, 34), (22, 34), (46, 14), (52, -26)]), 4.6, white)
        p.line(spline([(-52, -26), (0, -38), (52, -26), (0, -15), (-52, -26)]), 3.4, white)
        p.line(spline([(49, -16), (76, -20), (74, 6), (42, 14)]), 4.6, white)
        p.line(spline([(-74, 42), (0, 50), (74, 42)]), 4, white)
        for i in range(3):
            x = -24 + 24 * i
            p.line(spline([(x, -46), (x - 8, -58), (x + 7, -70), (x - 2, -84)]), 3.4, amber, .85)
    p.fill(letters('LAST HAND AT DAWN', 'bebas', w * .082, w / 2, h * .925, gap=.12), white)
    a = np.asarray(p.image()).astype(np.float32).copy()
    grit = noise(w, h, 90, 3, 3, .7)
    a[..., 3] *= np.clip(.55 + 1.1 * grit, 0, 1)
    ground = noise(w, h, 4, 8, 5, .6, 2.0)
    out = Image.fromarray(np.stack([30 + 26 * ground, 32 + 27 * ground, 33 + 27 * ground, 255 * np.ones_like(ground)], -1).astype(np.uint8), 'RGBA')
    out.alpha_composite(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), 'RGBA'))
    return out


# ------------------------------------------------------------ a street in mosaic

def tesserae(p, plan, s, seed):
    """Lays small tiles of glazed clay: `plan(i, j)` is the colour of each."""
    from art_kit import random, tone
    r = random.Random(seed)
    for j in range(round(p.h / s)):
        for i in range(round(p.w / s)):
            c = tone(plan(i, j), r.uniform(.84, 1.14))
            p.rect(i * s + .45, j * s + .45, (i + 1) * s - .45, (j + 1) * s - .45, c, r=.8)


NIGHTBLUE, TERRA, SAGE, BONE = '#1d3a5e', '#a44a2c', '#5e7a5c', '#e9e0c8'


def street(size):
    """JONG ST: a name such as the first stations of the subway have on their walls."""
    import numpy as np
    from art_kit import Pen, letters
    w, h = size
    s = 6
    n, m = w // s, h // s
    q = Pen(n * 8, m * 8, '#000000')
    q.fill(letters('JONG ST', 'bebas', m * 8 * .66, n * 4, m * 8 * .735, gap=.13), '#ffffff')
    a = np.asarray(q.image())[..., 0].reshape(m, 8, n, 8).mean((1, 3))

    def plan(i, j):
        d = min(i, j, n - 1 - i, m - 1 - j)
        if d in (0, 4):
            return BONE
        if d in (1, 2, 3):
            t = (i + j) if min(j, m - 1 - j) == d or min(i, n - 1 - i) == d else 0
            return TERRA if (t // 3) % 2 else SAGE
        return BONE if a[j, i] > 118 else NIGHTBLUE
    p = Pen(w, h, '#8d8674')
    tesserae(p, plan, s, 3)
    return p.image()


def border(size):
    """The band that runs along the wall on either side of the name: 24 tiles and it begins again."""
    from art_kit import Pen
    w, h = size
    s = 6
    m = h // s

    def plan(i, j):
        d = min(j, m - 1 - j)
        if d == 0:
            return TERRA
        if d == 1:
            return BONE
        k, y = i % 12, abs(j - (m - 1) / 2)
        r = abs(k - 5.5) * .8 + y
        return BONE if r < 1.4 else TERRA if r < 2.9 else NIGHTBLUE if r < 4.1 else SAGE
    p = Pen(w, h, '#8d8674')
    tesserae(p, plan, s, 4)
    return p.image()


# ------------------------------------------------------------ faces of things

def clock(size):
    """A works clock, at eight minutes to midnight."""
    from art_kit import Pen, TAU, letters, poly
    w, _ = size
    m, R = w / 2, w * .49
    p = Pen(w, w, '#1b1a1b')
    p.dot(m, m, R, '#efe6d0', 1, ('rad', [(m, m), R], ['#f6eedb', '#efe4ca', '#d9caa8'], [0, .7, 1]))
    for i in range(60):
        t = TAU * i / 60
        a, b = R * (.93 if i % 5 else .89), R * .97
        p.line(poly([(m + a * math.sin(t), m - a * math.cos(t)), (m + b * math.sin(t), m - b * math.cos(t))], False), 1.6 if i % 5 else 5, INK, 1, 'butt')
    for i in range(1, 13):
        t = TAU * i / 12
        p.fill(letters(str(i), 'bebas', R * .25, m + R * .74 * math.sin(t), m - R * .74 * math.cos(t) + R * .088), INK)
    p.fill(letters('LOTUS & SONS', 'bebas', R * .085, m, m + R * .36, gap=.12), INK)
    for t, l, b, k in ((TAU * (11 + 52 / 60) / 12, .50, .12, .075), (TAU * 52 / 60, .80, .16, .048)):
        s, c = math.sin(t), -math.cos(t)
        u = R * k / 2
        p.fill(poly([(m - s * R * b - c * u, m - c * R * b + s * u), (m + s * R * l - c * u * .55, m + c * R * l + s * u * .55), (m + s * R * l + c * u * .55, m + c * R * l - s * u * .55), (m - s * R * b + c * u, m - c * R * b - s * u)]), INK)
    p.dot(m, m, R * .05, INK)
    p.dot(m, m, R * .018, '#b98c3e')
    return p.image()


def dial(size):
    """The half round dial over the lift: a hand on it shows which floor the car is at."""
    from art_kit import Pen, letters, poly, skia
    w, h = size
    p = Pen(w, h, '#14110e')
    m, R = w / 2, w * .485
    arc = lambda r: skia.Path().addArc(skia.Rect(m - r, h - 6 - r, m + r, h - 6 + r), 180, 180)
    p.fill(arc(R), '#b98c46', 1, ('lin', [(0, 0), (w, h)], ['#d8ac60', '#a87a38', '#c79a50']))
    p.line(arc(R * .965), 2.4, '#4a2f12')
    p.line(arc(R * .60), 2.0, '#4a2f12')
    for i in range(9):
        t = math.pi * (1 - (i + .5) / 9)
        x, y = m + R * .79 * math.cos(t), h - 6 - R * .79 * math.sin(t)
        with p.at(x, y, math.pi / 2 - t):
            p.fill(letters('B12345678'[i], 'limelight', R * .20, 0, R * .07), '#2a1a0c')
        if i:
            u = math.pi * (1 - i / 9)
            p.line(poly([(m + R * .60 * math.cos(u), h - 6 - R * .60 * math.sin(u)), (m + R * .965 * math.cos(u), h - 6 - R * .965 * math.sin(u))], False), 1.4, '#4a2f12')
    p.fill(arc(R * .17), '#4a2f12')
    return p.image()


def gauge(size):
    from art_kit import Pen, TAU, poly
    w, _ = size
    m = w / 2
    p = Pen(w, w, '#c8b48a', ss=3)
    p.dot(m, m, m * .96, '#f3ecdc')
    for i in range(11):
        t = math.radians(-130 + 26 * i)
        p.line(poly([(m + m * .72 * math.sin(t), m - m * .72 * math.cos(t)), (m + m * .88 * math.sin(t), m - m * .88 * math.cos(t))], False), 2, '#a8332a' if i > 7 else INK)
    t = math.radians(28)
    p.line(poly([(m - m * .2 * math.sin(t), m + m * .2 * math.cos(t)), (m + m * .70 * math.sin(t), m - m * .70 * math.cos(t))], False), 3, '#a8332a')
    p.dot(m, m, m * .10, INK)
    return p.image()


def stencil(size):
    """What is stencilled on the packing cases."""
    from art_kit import Pen, letters, poly
    w, h = size
    p = Pen(w, h)
    c = '#1b1613'
    p.fill(letters('LOTUS & SONS', 'bebas', h * .27, w / 2, h * .30, gap=.08), c, .82)
    p.fill(letters('NEW YORK', 'bebas', h * .20, w / 2, h * .54, gap=.20), c, .82)
    p.rect(w * .10, h * .60, w * .90, h * .615, c, .8)
    p.fill(letters('FRAGILE', 'bebas', h * .27, w * .42, h * .89, gap=.08), '#8c2a1c', .85)
    x, y = w * .80, h * .69
    p.line(poly([(x, y + h * .21), (x, y), (x - 11, y + 12)], False), 5, '#8c2a1c', .85, 'butt')
    p.line(poly([(x, y), (x + 11, y + 12)], False), 5, '#8c2a1c', .85, 'butt')
    return p.image()


# ------------------------------------------------------------ leaves and cloth

def fig(k):
    def draw(size):
        """One great leaf of a fiddle-leaf fig, its ribs pale."""
        from art_kit import Pen, skia, spline, tone
        w, h = size
        p = Pen(w, h)
        g = ('#2f5a2c', '#3f6f33')[k]
        L = [(.5, .99), (.44, .93), (.34, .83), (.27, .70), (.31, .58), (.30, .48), (.15, .36), (.10, .22), (.22, .09), (.40, .03), (.52, .02)]
        R = [(.62, .03), (.80, .09), (.90, .22), (.85, .37), (.70, .48), (.69, .59), (.72, .71), (.65, .84), (.56, .93)]
        out = spline([(x * w, y * h) for x, y in L + R], True)
        p.fill(out, g, 1, ('lin', [(0, 0), (w, h)], [tone(g, 1.28), g, tone(g, .72)]))
        with p.clip(out):
            p.fill(spline([(w * .5, h), (w * .5, 0), (w * 1.1, 0), (w * 1.1, h)], True), '#0f2412', .22)
            rib = tone(g, 2.0)
            p.line(spline([(w * .5, h), (w * .505, h * .5), (w * .52, h * .03)]), 5.0, rib, .95)
            for i in range(7):
                y = .86 - .118 * i
                for s in (-1, 1):
                    p.line(spline([(w * .5, y * h), (w * (.5 + s * .20), (y - .055) * h), (w * (.5 + s * .46), (y - .15) * h)]), 2.4, rib, .8)
        p.line(out, 1.6, tone(g, 1.5), .6)
        return p.image()
    return draw


def monstera(size):
    """A split leaf, its holes along the ribs."""
    from art_kit import Pen, poly, skia, spline, tone
    w, h = size
    p = Pen(w, h)
    g = '#2a6238'
    m = w / 2
    P = []
    for i in range(65):
        t = -math.pi * .5 + 2 * math.pi * i / 64
        r = .47 * (1 + .10 * math.sin(t)) * (1 - .22 * math.exp(-((math.cos(t)) ** 2) / .02) * (math.sin(t) > 0))
        P.append((m + w * r * math.cos(t) * .98, h * .52 + h * r * math.sin(t)))
    out = spline(P, True)
    p.fill(out, g, 1, ('lin', [(0, 0), (w, h)], [tone(g, 1.35), g, tone(g, .72)]))
    rib = tone(g, 1.9)
    ribs = []
    for i in range(6):
        y = h * (.80 - .125 * i)
        for s in (-1, 1):
            q = skia.Path().moveTo(m + s * w * .16, y - h * .075).quadTo(m + s * w * .30, y - h * .125, m + s * w * .60, y - h * .19).lineTo(m + s * w * .60, y - h * .13).quadTo(m + s * w * .34, y - h * .075, m + s * w * .16, y - h * .075)
            p.wipe(q)
            if i < 5:
                hole = skia.Path().addOval(skia.Rect(-w * .030, -h * .012, w * .030, h * .012))
                with p.at(m + s * w * .095, y - h * .045, -s * .35):
                    p.wipe(hole)
            ribs.append(spline([(m, y), (m + s * w * .18, y - h * .045), (m + s * w * .36, y - h * .098)]))
    with p.clip(out):
        for q in ribs:
            p.line(q, 2.2, rib, .75)
        p.line(poly([(m, h * .98), (m, h * .06)], False), 4.5, rib, .95)
    return p.image()


def kilim(k):
    def draw(size):
        """A cushion woven in steps and diamonds."""
        from art_kit import Pen, poly
        w, h = size
        a, b, c, d = (('#8e3424', '#e4d3ac', '#1f2d40', '#c98a34'), ('#23384e', '#e4d3ac', '#a8442a', '#c98a34'))[k]
        p = Pen(w, h, a)
        n = 10
        s = w / 40
        for ring, col in ((n, b), (n - 1.4, c), (n - 4, d), (n - 6, a), (n - 7.6, b)):
            pts = []
            for q in range(4):
                for i in range(int(ring)):
                    x, y = ring - i, i
                    for u, v in ((x, y), (x, y + 1)):
                        cu, sv = ((u, v), (-v, u), (-u, -v), (v, -u))[q]
                        pts.append((w / 2 + cu * s * 1.7, h / 2 + sv * s * 1.7))
            p.fill(poly(pts), col)
        for y in (.03, .94):
            for i in range(20):
                p.fill(poly([(w * i / 20, h * (y + .03)), (w * (i + .5) / 20, h * y), (w * (i + 1) / 20, h * (y + .03))]), b if i % 2 else d)
        for y in range(0, h, 3):
            p.rect(0, y, w, y + 1, '#000000', .10)
        return p.image()
    return draw


def plaid(size):
    """A wool blanket: two dark checks and a thread of ochre."""
    from art_kit import Pen
    w, h = size
    p = Pen(w, h, '#7a2c22')
    for t, wide, c, a in ((.12, .20, '#141a24', .62), (.62, .20, '#141a24', .62), (.435, .02, '#d9a44a', .85), (.90, .02, '#d9a44a', .85), (.235, .012, '#e6d8ba', .7), (.735, .012, '#e6d8ba', .7)):
        p.rect(w * t, 0, w * (t + wide), h, c, a * .75)
        for k in range(2):
            p.rect(0, h * (t * .5 + k * .5), w, h * (t * .5 + wide * .5 + k * .5), c, a * .75)
    for i in range(0, w + h, 4):
        from art_kit import poly
        p.line(poly([(i, 0), (i - h, h)], False), 1, '#000000', .10)
    return p.image()


ART_ = dict(ghost=(ghost, 1480, 560), canvas=(canvas, 760, 500), jazz=(jazz, 250, 350), bridge=(bridge, 440, 280), target=(target, 250, 350),
            **{f'sleeve{i}': (sleeve(i), 120, 120) for i in range(8)}, spines=(spines, 560, 120), vinyl=(vinyl, 250, 250), menu=(menu, 300, 420),
            street=(street, 720, 180), border=(border, 144, 72), clock=(clock, 300, 300), dial=(dial, 330, 172), gauge=(gauge, 72, 72), stencil=(stencil, 280, 170),
            fig0=(fig(0), 110, 170), fig1=(fig(1), 110, 170), monstera=(monstera, 210, 220), kilim0=(kilim(0), 200, 200), kilim1=(kilim(1), 200, 200), plaid=(plaid, 200, 260))


# ------------------------------------------------------------ the city

NIGHT = '#0a0f1f'
WARM = ('#ffd89a', '#ffcb7e', '#ffe6b8', '#ffdca6', '#ffc068')
COOL = ('#e4ecff', '#cfe0ff', '#f2f0e4', '#d8e6f4')


def sky(size):
    """Midnight over the city: clear and deep overhead, and down by the roofs the glow that never goes out."""
    import numpy as np
    from PIL import Image
    from room_art import noise
    w, h = size
    _, _, foot, top = SKY
    y = top - (np.arange(h, dtype=np.float32) + .5) / h * (top - foot)
    stops = [(foot, (86, 63, 64)), (0, (82, 60, 67)), (5, (68, 53, 71)), (13, (46, 44, 74)), (26, (26, 33, 66)), (48, (14, 22, 50)), (top, (7, 11, 28))]
    g = np.stack([np.interp(y, [a for a, _ in stops], [c[k] for _, c in stops]) for k in range(3)], -1)[:, None].repeat(w, 1).astype(np.float32)
    bank = noise(w, h, 5, 21, 6, .55, 5.0)
    low = np.exp(-((y - 15) / 13) ** 2)[:, None]
    cloud = np.clip((bank - .50) * 4.2, 0, 1) * low
    under = np.array((104, 74, 78), np.float32)
    g = g * (1 - .55 * cloud[..., None]) + under * (.55 * cloud * (.65 + .7 * noise(w, h, 30, 22, 4, .6, 3.0)))[..., None]
    x = (np.arange(w) / w - .5)[None, :]
    g *= (1 + .16 * np.exp(-((x - .05) / .16) ** 2) * np.exp(-np.maximum(0, y - 2) / 24)[:, None])[..., None]
    r = np.random.default_rng(4)
    for _ in range(70):
        i, j = int(r.integers(0, w)), int(r.integers(0, int(h * .52)))
        g[j, i] += np.array((70, 78, 96)) * r.uniform(.4, 1.3)
    g += r.uniform(-1.2, 1.2, g.shape)
    return Image.fromarray(np.clip(g, 0, 255).astype(np.uint8)).convert('RGBA')


def front(kind, seed, wall, lit, colors, cols=16, rows=20):
    def draw(size):
        """The front of a tower, as many windows as fit: laid side by side and one over the other it never ends."""
        from art_kit import Pen, blend, random, tone
        w, h = size
        r = random.Random(seed)
        p = Pen(w, h, wall, ss=2)
        a, b = w / cols, h / rows
        for j in range(rows):
            y = j * b
            late = r.random() < .16                                       # a floor where they are still at work
            run, on = 0, False
            hue = r.choice(colors)
            for i in range(cols):
                x = i * a
                if kind == 'glass':
                    if run <= 0:
                        on, run, hue = r.random() < (.85 if late else lit), r.randrange(1, 6), r.choice(colors)
                    run -= 1
                    lo = blend(wall, '#5a76a8', .20 + .10 * math.sin(j * .9 + i * .3))
                    p.rect(x, y, x + a, y + b, lo)
                    if on:
                        p.rect(x + .4, y + b * .22, x + a - .4, y + b * .86, hue, 1, ('lin', [(0, y + b * .2), (0, y + b * .9)], [tone(hue, 1.2), tone(hue, .52)]))
                    p.rect(x - .4, y, x + .5, y + b, tone(wall, .7))
                    p.rect(x, y, x + a, y + b * .16, tone(wall, .8))
                else:
                    on = r.random() < (.8 if late else lit)
                    if not late:
                        hue = r.choice(colors)
                    p.rect(x + a * .24, y, x + a * .80, y + b, tone(wall, .55))                # the bay between two piers
                    p.rect(x + a * .24, y + b * .74, x + a * .80, y + b, tone(wall, .82))        # the panel under each window
                    x0, x1, y0, y1 = x + a * .28, x + a * .76, y + b * .12, y + b * .70
                    if on:
                        d = r.uniform(.45, 1.0)
                        p.rect(x0, y0, x1, y1, tone(hue, d), 1, ('lin', [(0, y0), (0, y1)], [tone(hue, 1.15 * d), tone(hue, .62 * d)]))
                        if r.random() < .45:
                            p.rect(x0, y0, x1, y0 + (y1 - y0) * r.uniform(.2, .6), tone(hue, .5 * d))
                    else:
                        p.rect(x0, y0, x1, y1, blend(wall, '#33496f', .35 * r.random()))
                    p.rect(x + a * .10, y, x + a * .16, y + b, tone(wall, 1.7), .55)              # the pier's lit edge
        return p.image()
    return draw


def stone(size):
    """Limestone in a floodlight, for the tops of the towers: the light itself comes from the corners of each piece."""
    from art_kit import Pen, random, tone
    w, h = size
    r = random.Random(9)
    p = Pen(w, h, '#e9dcc2')
    n, m = 8, 6
    a, b = w / n, h / m
    for i in range(n):
        x = i * a
        p.rect(x, 0, x + a * .30, h, '#fff6e2')
        p.rect(x + a * .30, 0, x + a * .36, h, '#a08c6c')
        p.rect(x + a * .42, 0, x + a * .90, h, '#8a785c')
        for j in range(m):
            y = j * b
            p.rect(x + a * .46, y + b * .10, x + a * .86, y + b * .72, '#2a2320' if r.random() < .7 else '#ffe2a8')
            p.rect(x + a * .42, y + b * .78, x + a * .90, y + b * .96, '#c9b592')
    return p.image()


def house(k):
    def draw(size):
        """The nearest buildings: every window has its own evening behind it."""
        from art_kit import Pen, blend, random, spline, tone
        w, h = size
        r = random.Random(60 + k)
        wall = ('#2b1c1d', '#241d22')[k]
        p = Pen(w, h, wall)
        for y in range(0, h, 4):
            p.rect(0, y, w, y + .8, tone(wall, .68))
        for _ in range(700):
            x, y = r.uniform(0, w), int(r.uniform(0, h / 4)) * 4
            p.rect(x, y + .8, x + r.uniform(5, 9), y + 4, tone(wall, r.uniform(.8, 1.4)), .55)
        n, m = (4, 5)[k], (4, 4)[k]
        a, b = w / n, h / m
        for j in range(m):
            for i in range(n):
                x0, x1, y0, y1 = i * a + a * .24, i * a + a * .76, j * b + b * .20, j * b + b * .80
                p.rect(x0 - 5, y0 - 8, x1 + 5, y0 - 1, '#57484a')
                p.rect(x0 - 6, y1 + 1, x1 + 6, y1 + 6, '#6a5a58')
                on = r.random() < .46
                if on:
                    c = r.choice(WARM + ('#9fc4ff',))
                    d = r.uniform(.62, 1.0)
                    p.rect(x0, y0, x1, y1, c, 1, ('lin', [(0, y0), (0, y1)], [tone(c, 1.15 * d), tone(c, .60 * d)]))
                    what = r.random()
                    if what < .30:
                        for q in range(6):
                            t = q / 6
                            if abs(t - .45) > .16:
                                p.rect(x0 + (x1 - x0) * t, y0, x0 + (x1 - x0) * (t + .10), y1, tone(c, .52), .8)
                    elif what < .55:
                        p.rect(x0, y0, x1, y0 + (y1 - y0) * r.uniform(.25, .6), tone(c, .62))
                    elif what < .78:
                        cx = r.uniform(x0 + 8, x1 - 8)
                        p.dot(cx, y1 - (y1 - y0) * .40, 4.6, '#2a1c18')
                        p.rect(cx - 7.5, y1 - (y1 - y0) * .32, cx + 7.5, y1, '#2a1c18', r=5)
                    else:
                        p.line(spline([(x0 + 6, y1), (x0 + 9, y1 - 14), (x0 + 3, y1 - 24)]), 3, '#26361f')
                        p.dot(x0 + 9, y1 - 20, 7, '#26361f')
                else:
                    p.rect(x0, y0, x1, y1, '#141b2c', 1, ('lin', [(x0, y0), (x1, y1)], ['#2a3a5c', '#121828', '#1d2942']))
                    if r.random() < .5:
                        p.rect(x0, y0, x1, y0 + (y1 - y0) * r.uniform(.3, .7), '#3a3f52', .8)
                for u in (x0, (x0 + x1) / 2 - 1.2, x1 - 2.4):
                    p.rect(u, y0, u + 2.4, y1, '#1a1518')
                for v in (y0, (y0 + y1) / 2 - 1.5, y1 - 2.4):
                    p.rect(x0, v, x1, v + 2.6, '#1a1518')
        return p.image()
    return draw


def flat(k):
    def draw(size):
        """Six windows across the way, and who is still up behind them."""
        from art_kit import Pen, poly, spline, tone
        w, h = size
        c = ('#ffcf86', '#ffdca6', '#ffc97c', '#7fa8e8', '#ffe2b4', '#ffc070')[k]
        dark = '#231714' if k != 3 else '#131a2c'
        p = Pen(w, h, c, ss=3)
        p.rect(0, 0, w, h, c, 1, ('rad', [(w * (.7, .3, .5, .35, .6, .5)[k], h * .42), h * .75], [tone(c, 1.35), c, tone(c, .42)]))
        man = lambda x, y, s: (p.dot(x, y - 26 * s, 7.4 * s, dark), p.rect(x - 11 * s, y - 18 * s, x + 11 * s, y + 40 * s, dark, r=8 * s))
        if k == 0:                                                            # reading under a lamp
            man(w * .38, h * .72, 1.25)
            p.fill(poly([(w * .48, h * .70), (w * .66, h * .64), (w * .67, h * .70), (w * .50, h * .77)]), '#fff2d4')
            p.line(poly([(w * .80, h), (w * .80, h * .46)], False), 2.6, dark)
            p.fill(poly([(w * .70, h * .46), (w * .90, h * .46), (w * .85, h * .33), (w * .75, h * .33)]), '#fff6e0')
        elif k == 1:                                                          # a cat among the plants
            for x, s in ((.16, 1.0), (.80, 1.25)):
                p.rect(w * x - 9, h * .86, w * x + 9, h, dark)
                for a in range(-3, 4):
                    p.line(spline([(w * x, h * .86), (w * x + a * 6 * s, h * .72), (w * x + a * 11 * s, h * (.62 + .02 * a * a))]), 3.6, '#24331c')
            x, y = w * .48, h
            p.fill(spline([(x - 15, y), (x - 13, y - 22), (x - 6, y - 38), (x + 6, y - 38), (x + 13, y - 22), (x + 16, y)], True), dark)
            p.dot(x, y - 44, 10, dark)
            for s in (-1, 1):
                p.fill(poly([(x + s * 9, y - 48), (x + s * 8, y - 62), (x + s * 1, y - 53)]), dark)
        elif k == 2:                                                          # someone cooks
            p.rect(0, h * .30, w, h * .34, tone(c, .5))
            for i in range(4):
                p.rect(w * (.12 + .2 * i), h * .20, w * (.20 + .2 * i), h * .30, dark, .8, r=2)
            man(w * .55, h * .66, 1.15)
            p.rect(0, h * .84, w, h, dark)
            p.line(poly([(w * .40, h * .70), (w * .22, h * .80)], False), 7, dark)
            p.rect(w * .12, h * .76, w * .28, h * .84, '#3a2a24')
        elif k == 3:                                                          # two before a late film
            p.rect(w * .10, h * .40, w * .52, h * .60, '#dfeaff', r=2)
            for x in (.58, .82):
                p.dot(w * x, h * .70, 8.6, dark)
            p.rect(w * .44, h * .76, w * .98, h, dark, r=7)
        elif k == 4:                                                          # a painter and an easel
            man(w * .30, h * .64, 1.2)
            p.line(poly([(w * .40, h * .62), (w * .58, h * .52)], False), 5, dark)
            p.fill(poly([(w * .58, h * .30), (w * .88, h * .27), (w * .90, h * .66), (w * .60, h * .68)]), '#8a4a34')
            for x in (.62, .76, .90):
                p.line(poly([(w * .74, h * .22), (w * x, h)], False), 2.4, dark)
        else:                                                                 # they dance
            for x, s in ((.42, 1), (.60, -1)):
                p.dot(w * x, h * .42, 7.6, dark)
                p.fill(spline([(w * x - 8, h * .50), (w * x + 8, h * .50), (w * x + 7 + s * 2, h * .74), (w * x + 13, h), (w * x - 13, h), (w * x - 7 + s * 2, h * .74)], True), dark)
            p.line(poly([(w * .44, h * .53), (w * .74, h * .44)], False), 5, dark)
        p.rect(0, h * .485, w, h * .505, '#1c1618')
        p.rect(w * .49, 0, w * .51, h, '#1c1618')
        return p.image()
    return draw


def hour(size):
    """A clock on a tower, lit from behind."""
    from art_kit import Pen, TAU, poly
    w, _ = size
    m = w / 2
    p = Pen(w, w, '#fff0cc', ss=3)
    p.dot(m, m, m, '#ffe9bc')
    for i in range(12):
        t = TAU * i / 12
        p.line(poly([(m + m * .72 * math.sin(t), m - m * .72 * math.cos(t)), (m + m * .92 * math.sin(t), m - m * .92 * math.cos(t))], False), 7 if i % 3 == 0 else 4, '#2c1f18', 1, 'butt')
    for t, l, k in ((TAU * (11 + 52 / 60) / 12, .48, 8), (TAU * 52 / 60, .76, 5.5)):
        p.line(poly([(m, m), (m + m * l * math.sin(t), m - m * l * math.cos(t))], False), k, '#2c1f18')
    return p.image()


SHINE = dict(sky=(sky, 1024, 504), deco0=(front('deco', 1, '#262c42', .30, WARM), 320, 400), deco1=(front('deco', 2, '#2b2a3a', .17, WARM + COOL[:1]), 320, 400), deco2=(front('deco', 3, '#1e2740', .22, COOL + WARM[:2]), 320, 400),
             glass0=(front('glass', 4, '#1a2742', .26, COOL + WARM[2:3]), 320, 400), glass1=(front('glass', 5, '#22253a', .20, WARM), 320, 400),
             stone=(stone, 200, 250), house0=(house(0), 300, 340), house1=(house(1), 340, 340), hour=(hour, 130, 130), **{f'flat{i}': (flat(i), 110, 140) for i in range(6)})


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
    im = Image.new('RGB', (W, h), NIGHT)
    for k, (draw, a, b) in SHINE.items():
        q = draw((a, b)).convert('RGB')
        x, y = at[k][:2]
        for dx, dy in ((-2, 0), (2, 0), (0, -2), (0, 2)):                     # its edge runs on a little, under the next size down
            im.paste(q, (x + dx, y + dy))
        im.paste(q, (x, y))
    im.save(f'{out}/new-york-view.webp', 'WEBP', quality=86, method=6)
    print('new-york-view', im.size, os.path.getsize(f'{out}/new-york-view.webp') // 1024, 'KB')


def art(out):
    from art_kit import sheet
    at, h, _ = layout()
    return sheet({k: f((a, b)) for k, (f, a, b) in ART_.items()}, at, W, h, f'{out}/new-york-art', 84)


if __name__ == '__main__':
    out, what = sys.argv[1], sys.argv[2:] or ['art', 'view']
    os.makedirs(out, exist_ok=True)
    for w in what:
        globals()[w](out)
