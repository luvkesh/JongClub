"""The painted things of the emperor's hall (see lit_imperial.py): beams in azurite and malachite with gold dragons in raised
line, the panels of the ceiling, the gilt screen behind the throne, porcelain, brocade, inscriptions; and the court outside.

    python3 imperial_art.py OUT_DIR [art] [view]          PALACE is the folder with what palace_view.py drew
"""
import math
import os
import sys

W = 2048
FAR, EYE = 130.0, 3.7                          # how far off the court stands, and the height it is drawn for
INK = '#17120e'
BLUE, GREEN, RED, YELLOW = '#1c4794', '#14694e', '#9c2418', '#d6a02a'
LINE, WHITE = '#e4b850', '#e8ecdf'
AZURE = dict(base='#2f62b4', light='#a8cbe8', dark='#173b80', line='#0f2454', belly='#dbe8f0', mane='#5b8fd0', fin='#24519e', eye='#ffffff', claw='#e6f0f6', mouth='#20407c')
JADE = dict(base='#3f9a5a', light='#c4e2a0', dark='#1f6238', line='#123c22', belly='#e6efc0', mane='#6fb45a', fin='#2f8450', eye='#fffbe6', claw='#eef4cc', mouth='#8c3a1c')
RUDDY = dict(base='#c8402a', light='#f6b48a', dark='#8a1f14', line='#4a0f0a', belly='#f6dcae', mane='#e07a3a', fin='#b03020', eye='#fff6dc', claw='#fbe6bc', mouth='#5a120c')
CARVED = dict(base='#b98636', light='#f2d28a', dark='#74481a', line='#3c220c', belly='#e4c07a', mane='#cf9c48', fin='#a06e28', eye='#f8e2ac', claw='#f0d496', mouth='#4a2a10')
pi = math.pi


def grid(w, h, step, dx=0.0, stagger=True):
    """Places in staggered rows."""
    out, j, y = [], 0, step * .5
    while y < h + step * .5:
        x = step * (.5 if not stagger or j % 2 == 0 else 1.0) + dx - step
        while x < w + step:
            out.append((x, y, j))
            x += step
        y += step * .86
        j += 1
    return out


def scroll(p, x, y, R, c, line, lw, n=7, turn=1, flower=None):
    """A lotus on its winding stem: leaves like little flames all along it."""
    from dragons import flame
    from art_kit import spline, walk
    pts = [(x + R * (1.0 - .055 * i) * math.cos(turn * i * .42), y + R * (1.0 - .055 * i) * math.sin(turn * i * .42)) for i in range(15)]
    way = spline(pts)
    p.line(way, lw * 2.4, line)
    p.line(way, lw * 1.2, c)
    for i, (u, v, a, s) in enumerate(walk(way, n * 2)):
        if 0 < i < n * 2:
            flame(p, u, v, a + (1.0 if i % 2 else -1.0) * turn, R * .52, R * .24, c, line, lw * .6, .4 * (1 if i % 2 else -1))
    if flower:
        p.lotus(x, y + R * .12, R * .40, -pi / 2, flower, line)


def hexi(first):
    """Half of a great beam, from the column to the middle of it: a seated dragon in a square, a dragon that climbs behind a
    sharp zigzag, and dragons running toward the pearl. `first`: the colour of its middle."""
    def draw(size):
        import dragons as D
        from art_kit import Pen, poly, skia, tone
        w, h = size
        a, b = (BLUE, GREEN) if first == 'blue' else (GREEN, BLUE)
        p = Pen(w, h, tone(b, .8))
        k = h / 124

        def ground(q, c):
            p.fill(q, c, 1, ('lin', [(0, 0), (0, h)], [tone(c, 1.12), c, tone(c, .82)], [0, .5, 1]))
        rect = lambda x0, x1: skia.Path().addRect(skia.Rect(x0, 0, x1, h))
        top, bot = 11 * k, h - 11 * k

        def hoop(x0, x1, c):
            ground(rect(x0, x1), c)
            for x in (x0, x1):
                p.rect(x - 2.4 * k, 0, x + 2.4 * k, h, WHITE), p.rect(x - .9 * k, 0, x + .9 * k, h, LINE)
        # the end of it, with the seated dragon
        hoop(0, 26 * k, b)
        ground(rect(26 * k, 142 * k), a)
        for x, y, f in ((44, 24, 0), (124, 24, 1), (44, 102, 0), (124, 102, 1)):
            D.cloud(p, x * k, y * k, 11 * k, ('#f2ead2', '#d8a23a', '#a8461f'), LINE, 1.0 * k, bool(f), .8)
        D.coiled(p, 84 * k, 62 * k, 47 * k)
        hoop(142 * k, 168 * k, b)
        # the ground behind the zigzag
        ground(rect(168 * k, 560 * k), b)
        zig = lambda x: [(x, 0), (x + 34 * k, h * .25), (x, h * .5), (x + 34 * k, h * .75), (x, h)]
        for i, (x, c) in enumerate(((190, a), (214, b))):
            ground(poly([(168 * k, 0)] + zig(x * k) + [(168 * k, h)]) if i == 0 else poly(zig(190 * k) + zig(x * k)[::-1]), c)
            for wd, cc in ((5.0, WHITE), (2.0, LINE)):
                p.line(poly(zig(x * k), False), wd * k, cc, 1, 'butt')
        D.dragon(p, [(268 * k, 40 * k), (300 * k, 88 * k), (346 * k, 92 * k), (384 * k, 44 * k), (428 * k, 34 * k), (462 * k, 62 * k)], 21 * k, legs=((.30, 2.2, 1.1, 2.9, .9, 0, -1), (.46, .6, 1.2, -.3, .9), (.70, -1.9, 1.0, -2.7, .8, 0, -1), (.80, 1.7, 1.2, .9, .9)), lw=1.1 * k)
        for x, y, f in ((290, 26, 0), (372, 104, 1), (330, 40, 1), (520, 98, 0), (504, 22, 1)):
            D.cloud(p, x * k, y * k, 9.5 * k, ('#f2ead2', '#7fb6c8', '#e0a63c'), LINE, .9 * k, bool(f), .9)
        # the middle, behind a zigzag that points the other way
        out = lambda x: [(x + 34 * k, 0), (x, h * .25), (x + 34 * k, h * .5), (x, h * .75), (x + 34 * k, h)]
        ground(poly(out(528 * k) + [(w, h), (w, 0)]), a)
        for x, c in ((528, a), (552, b)):
            if c == b:
                ground(poly(out(x * k) + [(w, h), (w, 0)]), a)
                ground(poly(out(528 * k) + out(x * k)[::-1]), b)
            for wd, cc in ((5.0, WHITE), (2.0, LINE)):
                p.line(poly(out(x * k), False), wd * k, cc, 1, 'butt')
        D.dragon(p, [(640 * k, 58 * k), (672 * k, 26 * k), (720 * k, 38 * k), (752 * k, 84 * k), (806 * k, 92 * k), (850 * k, 52 * k), (890 * k, 44 * k)], 25 * k,
                 legs=((.32, 1.0, 1.1, 1.9, .9, 1), (.40, 2.2, 1.1, 1.2, 1.0), (.72, -2.2, 1.0, -1.2, .9), (.80, 1.4, 1.2, .3, 1.0)), lw=1.2 * k)
        D.pearl(p, w, 60 * k, 13 * k, lw=1.0 * k)
        for x, y, f in ((610, 98, 0), (690, 98, 1), (770, 30, 0), (946, 100, 1), (800, 34, 1)):
            D.cloud(p, x * k, y * k, 9.5 * k, ('#f2ead2', '#8cbf9a', '#d8582c'), LINE, .9 * k, bool(f), .9)
        for y0, y1, c in ((0, 3, tone(b, .6)), (3, 5.4, LINE), (5.4, 9.0, b), (9.0, 11.0, WHITE)):
            p.rect(0, y0 * k, w, y1 * k, c), p.rect(0, h - y1 * k, w, h - y0 * k, c)
        return p.image()
    return draw


def lotus_band(size):
    """The thin board between two beams: gold lotus scrolls on vermilion."""
    from art_kit import Pen, tone
    w, h = size
    p = Pen(w, h, RED)
    p.rect(0, 0, w, h, RED, 1, ('lin', [(0, 0), (0, h)], [tone(RED, 1.2), tone(RED, .75)]))
    n = round(w / (h * 1.32))
    for i in range(n):
        x = w * (i + .5) / n
        scroll(p, x, h * .5, h * .34, LINE, '#5a1a0c', h * .022, 6, 1 if i % 2 else -1, '#f2d48a')
    for y in (0, h - h * .09):
        p.rect(0, y, w, y + h * .09, LINE)
        p.rect(0, y + h * .03, w, y + h * .06, '#8a5a1c')
    return p.image()


def coffer(size):
    """One panel of the ceiling: a seated dragon in a blue round, clouds in the corners of a green square."""
    import dragons as D
    from art_kit import Pen, skia, tone
    w, h = size
    p = Pen(w, h, GREEN)
    p.rect(0, 0, w, h, GREEN, 1, ('rad', [(w / 2, h / 2), w * .72], [tone(GREEN, 1.15), tone(GREEN, .72)]))
    for d, t, c in ((.030, .012, LINE), (.062, .006, '#c8dcc0')):
        p.line(skia.Path().addRect(skia.Rect(w * d, h * d, w * (1 - d), h * (1 - d))), w * t, c, 1, 'square')
    for i in range(4):
        with p.at(w / 2, h / 2, pi / 2 * i):
            for (x, y, s, a), cols in zip(((.355, .355, .064, -.78), (.402, .275, .038, -1.2), (.275, .402, .038, -.36)), (('#f4ecd4', '#e4a640', '#b8461f'), ('#f4ecd4', '#7fb6d8', '#2a5fa8'), ('#f4ecd4', '#7fb6d8', '#2a5fa8'))):
                with p.at(x * w, y * w, a + pi):
                    D.cloud(p, 0, 0, s * w, cols, LINE, w * .0035, False, 0)
    c = w / 2
    for r, col in ((.402, LINE), (.388, WHITE), (.374, tone(BLUE, .6)), (.366, BLUE)):
        p.dot(c, c, r * w, col)
    p.dot(c, c, .366 * w, BLUE, 1, ('rad', [(c, c), .37 * w], [tone(BLUE, 1.18), BLUE, tone(BLUE, .7)]))
    D.coiled(p, c, c, .325 * w)
    return p.image()


def well(size):
    """The bottom of the well in the ceiling: a dragon wound about the pearl, all in gold leaf."""
    import dragons as D
    from art_kit import Pen, tone
    w, h = size
    p = Pen(w, h, '#a87a2c')
    c = w / 2
    p.dot(c, c, c * 1.4, '#a87a2c', 1, ('rad', [(c, c), c * 1.05], ['#d8a848', '#a8782a', '#6e4614']))
    for i in range(16):
        a = pi * 2 * i / 16
        D.cloud(p, c + c * .88 * math.cos(a), c + c * .88 * math.sin(a), c * .075, ('#e8c274', '#b98636', '#7e5520'), '#4a2c0c', 1.4, i % 2 == 0, .9)
    D.coiled(p, c, c, c * .78)
    return p.image()


def leaf_(mid):
    """A leaf of the screen behind the throne, gilt relief: a dragon coming down through clouds, or, in the middle, one that
    faces you over the sea."""
    def draw(size):
        import dragons as D
        from art_kit import Pen, random, skia, tone
        w, h = size
        p = Pen(w, h, '#8a5a1e')
        p.rect(0, 0, w, h, '#8a5a1e', 1, ('lin', [(0, 0), (0, h)], ['#94652a', '#7a4c16', '#8c5c1e']))
        r = random.Random(5 if mid else 9)
        cols = ('#e2b863', '#b98636', '#7c5220')
        for x, y, j in grid(w, h, w * .30):
            D.cloud(p, x + r.uniform(-6, 6), y + r.uniform(-5, 5), w * .062, cols, '#43280c', 1.1, r.random() < .5, .9)
        D.sea(p, 0, w, h - w * .34, h, ('#8a5c20', '#c4923e', '#e8c274', '#a8742c'), '#43280c', 1.2, '#f0d28c', rocks=(w * .5,), stone=('#7c5220', '#b98636', '#dcae58', '#f2d494'))
        f = lambda *q: [(a * w, b * h) for a, b in q]
        if mid:
            D.dragon(p, f((.20, .80), (.50, .845), (.80, .76), (.80, .64), (.48, .575), (.20, .50), (.20, .38), (.42, .335), (.60, .36)), w * .150, CARVED, legs=((.20, .4, 1.1, -.5, .9), (.42, 2.6, 1.0, 1.8, .9, 0, -1), (.60, .5, 1.1, 1.3, .9), (.80, 3.4, .9, 2.5, .9, 0, -1)), head=None)
            D.frontal(p, w * .52, h * .275, w * .185, CARVED, 1.6)
            D.pearl(p, w * .52, h * .095, w * .050, CARVED, ('#e8a848', '#f6d890'), 1.2)
        else:
            D.dragon(p, f((.34, .10), (.66, .12), (.78, .22), (.52, .30), (.24, .38), (.26, .50), (.60, .56), (.74, .66)), w * .165, CARVED, legs=((.24, .2, 1.0, 1.0, .9), (.46, 2.9, 1.0, 2.1, .9, 0, -1), (.62, -.4, 1.1, .5, .9), (.82, 2.7, 1.1, 1.8, .9, 0, -1)), turn=.7, k=1.02)
            D.pearl(p, w * .34, h * .755, w * .055, CARVED, ('#e8a848', '#f6d890'), 1.2)
        for d, t, c in ((.0, .030, '#6e4414'), (.018, .020, '#f2d28a'), (.046, .008, '#5a360e')):
            p.line(skia.Path().addRect(skia.Rect(w * d, w * d, w - w * d, h - w * d)), w * t, c, 1, 'square')
        return p.image()
    return draw


def crest(size):
    """What crowns the screen: two dragons and the pearl over a bank of clouds, cut out."""
    import dragons as D
    from art_kit import Pen
    w, h = size
    p = Pen(w, h)
    cols = ('#eec878', '#c08c3a', '#84581f')
    for x, y, s in ((.06, .86, .050), (.17, .80, .058), (.29, .84, .056), (.41, .78, .060), (.59, .78, .060), (.71, .84, .056), (.83, .80, .058), (.94, .86, .050), (.12, .92, .056), (.24, .93, .056), (.36, .92, .056), (.5, .90, .066), (.64, .92, .056), (.76, .93, .056), (.88, .92, .056)):
        D.cloud(p, x * w, y * h, s * w, cols, '#43280c', 1.4, x > .5, .7)
    for s in (0, 1):
        with p.at(w * s, 0, 0, 1.0):
            m = lambda x, y: ((1 - 2 * s) * x * w, y * h)
            D.dragon(p, [m(*q) for q in ((.05, .62), (.08, .40), (.15, .44), (.19, .66), (.27, .62), (.31, .38), (.37, .33))], h * .150, CARVED,
                     legs=((.34, 1.4 if not s else pi - 1.4, 1.0, .6 if not s else pi - .6, .9), (.74, -2.2 if not s else pi + 2.2, .9, -1.2 if not s else pi + 1.2, .9), (.82, 1.3 if not s else pi - 1.3, 1.1, .3 if not s else pi - .3, .9)), flip=bool(s), back=-1 if not s else 1)
    D.pearl(p, w * .5, h * .42, h * .105, CARVED, ('#e8a848', '#f8dc96'), 1.5)
    return p.image()


def throne(size):
    """The back of the throne: the dragon that faces whoever comes before it."""
    import dragons as D
    from art_kit import Pen, random
    w, h = size
    p = Pen(w, h, '#7a4c16')
    p.rect(0, 0, w, h, '#7a4c16', 1, ('rad', [(w / 2, h * .5), w * .7], ['#a87a34', '#6a4212']))
    r = random.Random(2)
    for x, y, j in grid(w, h, w * .16):
        D.cloud(p, x, y, w * .034, ('#e2b863', '#b98636', '#7c5220'), '#43280c', 1.0, r.random() < .5, .8)
    f = lambda *q: [(a * w, b * h) for a, b in q]
    D.dragon(p, f((.06, .30), (.12, .72), (.28, .86), (.44, .72), (.62, .86), (.84, .80), (.93, .52), (.80, .26), (.64, .30)), w * .085, CARVED, legs=((.30, -1.2, 1.1, -.3, .9), (.52, -1.9, 1.0, -2.7, .9, 0, -1), (.72, .9, .9, 1.8, .8), (.88, 2.4, 1.0, 1.7, .9, 0, -1)), head=None)
    D.frontal(p, w * .5, h * .43, w * .118, CARVED, 1.4)
    return p.image()


def coil(size):
    """What is wrapped round a golden column under its dragon: clouds in raised line, the sea and its peaks at the foot."""
    import dragons as D
    from art_kit import Pen, random
    w, h = size
    p = Pen(w, h, '#b98634')
    p.rect(0, 0, w, h, '#b98634', 1, ('lin', [(0, 0), (0, h)], ['#c8963e', '#b98634', '#a87628']))
    r = random.Random(7)
    for x, y, j in grid(w, h, w * .25):
        D.cloud(p, x + r.uniform(-8, 8), y + r.uniform(-6, 6), w * .048, ('#e2bc6a', '#c8963e', '#9a6c26'), '#6a4212', 1.0, r.random() < .5, 1.0)
    D.sea(p, 0, w, h - w * .32, h, ('#8a5c20', '#c4923e', '#e8c274', '#a8742c'), '#5a360e', 1.2, '#f0d28c', rocks=(w * .25, w * .75), stone=('#8a5c20', '#b98636', '#dcae58', '#f2d494'))
    for y0, y1, c in ((0, .03, '#7a4c16'), (.03, .05, '#f0d08a'), (.05, .09, BLUE), (.09, .105, '#f0d08a')):
        p.rect(0, y0 * w, w, y1 * w, c)
    return p.image()


def scales(size):
    """A dragon's hide, once round its body: its back at either edge, the plates of its belly in the middle. The tail lies
    below, the head above, and it goes on at its top as it began at its foot."""
    from art_kit import Pen, skia
    w, h = size
    p = Pen(w, h, '#7a4c14', 4)
    n, rows = 10, 6
    a, b = w / n, h / rows
    for j in range(-1, rows + 2):                                         # each row lies over the foot of the one below it
        y = h - j * b
        for i in range(-1, n + 1):
            x = (i + (.5 if j % 2 else 1.0)) * a
            q = skia.Path()
            q.moveTo(x - a * .56, y - b * 1.0)
            q.cubicTo(x - a * .60, y + b * .10, x - a * .22, y + b * .62, x, y + b * .74)
            q.cubicTo(x + a * .22, y + b * .62, x + a * .60, y + b * .10, x + a * .56, y - b * 1.0)
            q.close()
            p.fill(q, '#c08a30', 1, ('lin', [(x, y - b * .7), (x, y + b * .74)], ['#8a5a1a', '#c48c30', '#f2ce78'], [0, .55, 1]))
            p.line(q, 1.7, '#4c2c0a')
            p.line(skia.Path().moveTo(x, y - b * .2).lineTo(x, y + b * .42), 1.3, '#fbe6a8', .8)
    x0, x1 = w * .345, w * .655
    p.rect(x0 - 5, 0, x1 + 5, h, '#4c2c0a')
    for j in range(rows + 1):                                             # the belly: broad plates, one over the next
        y = h - j * b
        q = skia.Path()
        q.moveTo(x0, y - b * 1.1), q.lineTo(x1, y - b * 1.1), q.lineTo(x1, y - b * .08)
        q.quadTo((x0 + x1) / 2, y + b * .34, x0, y - b * .08)
        q.close()
        p.fill(q, '#dcae58', 1, ('lin', [(0, y - b), (0, y + b * .2)], ['#a87428', '#e0b45e', '#fbe4a4'], [0, .5, 1]))
        p.line(q, 1.8, '#5a360e')
    return p.image()


def plaque(size):
    """正大光明, 'upright, great, bright and clear', read from the right, as the emperor Shunzhi wrote it."""
    from art_kit import Pen, letters, skia
    w, h = size
    p = Pen(w, h, '#efe4c8')
    p.rect(0, 0, w, h, '#efe4c8', 1, ('rad', [(w / 2, h / 2), w * .6], ['#f6eed8', '#e2d2ac']))
    for i, c in enumerate('明光大正'):
        x = w * (.135 + .243 * i)
        q = letters(c, 'kai', h * .80, x, h * .81)
        p.fill(q, INK)
        p.line(q, h * .022, INK)
    p.rect(w * .5 - h * .085, h * .05, w * .5 + h * .085, h * .22, '#b5281c')
    p.fill(letters('萬壽', 'songblack', h * .085, w * .5, h * .125, True, h * .004), '#f6e6cc')
    return p.image()


def couplet(text):
    """A board of lacquer the colour of the night, gold letters down it."""
    def draw(size):
        from art_kit import Pen, letters, skia
        w, h = size
        p = Pen(w, h, '#122446')
        p.rect(0, 0, w, h, '#122446', 1, ('lin', [(0, 0), (w, 0)], ['#0c1a34', '#1c3666', '#0c1a34']))
        n = len(text)
        for i, c in enumerate(text):
            q = letters(c, 'kai', w * .66, w * .5, h * (.075 + .85 * (i + .5) / n) + w * .245)
            p.fill(q, '#f0cd78')
            p.line(q, w * .018, '#f0cd78')
        for d, t, c in ((.03, .06, '#d9a441'), (.10, .018, '#d9a441')):
            p.line(skia.Path().addRect(skia.Rect(w * d, w * d, w * (1 - d), h - w * d)), w * t, c, 1, 'square')
        return p.image()
    return draw


def brocade(size):
    """Imperial yellow silk: lotuses of four colours on a gold vine over a ground of small swastikas laid as a fret."""
    from art_kit import Pen, tone
    w, h = size
    p = Pen(w, h, YELLOW)
    s = w / 20
    for i in range(21):
        for j in range(math.ceil(h / s) + 1):
            x, y = i * s, j * s
            c = tone(YELLOW, .80)
            for a in range(4):
                with p.at(x, y, pi / 2 * a):
                    p.rect(-s * .06, -s * .06, s * .40, s * .06, c), p.rect(s * .28, 0, s * .40, s * .40, c)
    cols = ('#c23a26', '#2a62a8', '#f2e6cc', '#2f8a5c')
    n = 3
    for i in range(n):
        for j in range(math.ceil(h / w * n)):
            x, y = w * (i + .5) / n, w * (j + .5) / n
            scroll(p, x, y, w * .134, '#f4d470', '#8a5a14', w * .0055, 7, 1 if (i + j) % 2 else -1)
            p.dot(x, y, w * .076, YELLOW)
            p.lotus(x, y + w * .032, w * .080, -pi / 2, cols[(i + 2 * j) % 4], '#6a3a10')
    return p.image()


def roundel(size):
    """A cushion of yellow satin: the seated dragon in a round, waves and clouds of five colours about it."""
    import dragons as D
    from art_kit import Pen, skia, tone
    w, h = size
    p = Pen(w, h, YELLOW)
    p.rect(0, 0, w, h, YELLOW, 1, ('rad', [(w / 2, h / 2), w * .75], [tone(YELLOW, 1.10), tone(YELLOW, .90)]))
    c = w / 2
    cols = (('#f4ecd6', '#e08a7a', '#b83224'), ('#f4ecd6', '#8cb8dc', '#28589e'), ('#f4ecd6', '#9accaa', '#2a7a54'))
    for i in range(4):
        with p.at(c, c, pi / 2 * i + pi / 4):
            D.cloud(p, w * .56, 0, w * .055, cols[i % 3], '#a8741c', 1.0, False, 0)
    for i in range(12):
        a = pi * 2 * i / 12 + .26
        D.cloud(p, c + w * .405 * math.cos(a), c + w * .405 * math.sin(a), w * .034, cols[i % 3], '#a8741c', .9, i % 2 == 0, .9)
    D.coiled(p, c, c, w * .325, dict(D.GOLD, base='#c8862a', dark='#7c4a10'))
    D.key(p, w * .035, w * .965, w * .02, w * .055, '#2a4f94', w * .006)
    D.key(p, w * .035, w * .965, h - w * .055, h - w * .02, '#2a4f94', w * .006)
    for x in (.012, .072):
        p.line(skia.Path().addRect(skia.Rect(w * x, w * x, w * (1 - x), h - w * x)), w * .007, '#8a2a1c' if x < .05 else '#2a4f94', 1, 'square')
    return p.image()


def hem(size):
    """The foot of a robe or a hanging: the sea, slanting, and its peaks."""
    import dragons as D
    from art_kit import Pen
    w, h = size
    p = Pen(w, h, YELLOW)
    D.sea(p, 0, w, h * .34, h, ('#1f4f98', '#4c8cc4', '#a8d0dc', '#f2e8cc', '#d8903a', '#b8402a'), '#f0d488', 1.4, rocks=[w * (i + .5) / 4 for i in range(4)])
    return p.image()


def skirt(size):
    """The foot of a door: a gilt dragon in a round on vermilion, gilt clouds in the corners."""
    import dragons as D
    from art_kit import Pen, skia, tone
    w, h = size
    p = Pen(w, h, RED)
    p.rect(0, 0, w, h, RED, 1, ('lin', [(0, 0), (0, h)], [tone(RED, 1.10), tone(RED, .78)]))
    c = w / 2
    for i in range(4):
        with p.at(c, h / 2, pi / 2 * i + pi / 4):
            D.cloud(p, w * .525, 0, w * .066, ('#ecc878', '#c08c3a', '#84581f'), '#43180c', 1.1, False, 0)
    p.dot(c, h / 2, w * .385, '#ecc878'), p.dot(c, h / 2, w * .368, '#7a1c12')
    D.coiled(p, c, h / 2, w * .315)
    for d, t in ((.022, .020), (.060, .008)):
        p.line(skia.Path().addRect(skia.Rect(w * d, w * d, w * (1 - d), h - w * d)), w * t, '#e2b45a', 1, 'square')
    return p.image()


def strip(size):
    """The narrow board over it."""
    from art_kit import Pen, skia, tone
    w, h = size
    p = Pen(w, h, RED)
    for s in (-1, 1):
        scroll(p, w * (.5 + s * .25), h * .5, h * .30, '#ecc878', '#43180c', h * .022, 6, s)
    p.lotus(w * .5, h * .66, h * .34, -pi / 2, '#ecc878', '#43180c', '#c08c3a')
    for d, t in ((.022, .020), (.060, .008)):
        p.line(skia.Path().addRect(skia.Rect(w * d, w * d, w * (1 - d), h - w * d)), w * t, '#e2b45a', 1, 'square')
    return p.image()


def gong(size):
    """The painted end of a bracket's arm: blue on the left half of the picture, green on the right."""
    from art_kit import Pen, tone
    w, h = size
    p = Pen(w, h, INK)
    for i, c in enumerate((BLUE, GREEN)):
        x0, x1 = w * i / 2, w * (i + 1) / 2
        p.rect(x0, 0, x1, h, LINE), p.rect(x0 + 5, 5, x1 - 5, h - 5, WHITE), p.rect(x0 + 10, 10, x1 - 10, h - 10, c)
        p.rect(x0 + 10, 10, x1 - 10, h - 10, c, 1, ('lin', [(0, 0), (0, h)], [tone(c, 1.35), c, tone(c, .7)]))
        p.rect(x0 + 24, h * .46, x1 - 24, h * .54, LINE)
    return p.image()


def pot(kind):
    """What is painted round a vase: once round, from its foot to its shoulder."""
    def draw(size):
        import dragons as D
        from art_kit import Pen, blend, random, skia, spline, tone
        w, h = size
        r = random.Random(hash(kind) % 7 if False else dict(blue=1, peach=2, jade=3, cloi=4, mille=5)[kind])
        if kind == 'blue':
            p = Pen(w, h, '#eef0ec')
            D.sea(p, 0, w, h * .80, h, ('#1c3f86', '#5f92cc', '#dfeaf2', '#2f62b4'), '#1c3f86', 1.0, '#eef4f8', rocks=(w * .2, w * .7), stone=('#1c3f86', '#4f86c4', '#bcd6ea', '#eef4f8'))
            f = lambda *q: [(a * w, b * h) for a, b in q]
            D.dragon(p, f((.05, .30), (.14, .62), (.26, .60), (.34, .34), (.46, .26), (.56, .44), (.68, .52), (.76, .38)), h * .125, AZURE, legs=((.36, .2, 1.0, 1.0, .9), (.52, -1.4, 1.0, -.4, .9), (.76, 1.6, 1.0, .7, .9), (.84, -1.2, 1.0, -.3, .8)))
            D.pearl(p, w * .925, h * .36, h * .045, AZURE, ('#3f78c4', '#8cb6e0'), 1.0)
            for x, y in ((.10, .16), (.32, .72), (.52, .70), (.64, .20), (.88, .66), (.40, .12), (.80, .14)):
                D.cloud(p, x * w, y * h, h * .040, ('#8cb6e0', '#dfeaf2', '#2f62b4'), '#173b80', .9, r.random() < .5, 1.0)
            for y in (.015, .955):
                D.key(p, 0, w, y * h, (y + .035) * h, '#2f62b4', 1.6)
        elif kind == 'peach':
            p = Pen(w, h, '#f4f1e6')
            for x0, y0, pts in ((.02, 1.0, ((.02, 1.0), (.10, .74), (.22, .60), (.30, .40), (.46, .30))), (.0, 0, ((.10, .74), (.05, .50), (.12, .30), (.10, .14))), (.0, 0, ((.22, .60), (.38, .64), (.52, .54), (.66, .58))), (0, 0, ((.62, 1.0), (.70, .78), (.82, .62), (.84, .40), (.94, .24)))):
                p.swell(spline([(a * w, b * h) for a, b in pts]), h * .050, h * .012, '#5c3d28')
            spots = ((.05, .50), (.12, .28), (.30, .40), (.46, .30), (.52, .55), (.66, .58), (.24, .64), (.84, .40), (.94, .26), (.80, .66))
            for x, y in spots:
                for i in range(5):
                    p.leaf(x * w, y * h, r.uniform(0, 6.28), h * r.uniform(.15, .21), h * .055, ('#4f8a4a', '#6fa656', '#3a7a5a')[i % 3], .3, '#2c5a34')
            for i, (x, y) in enumerate(spots[:9]):
                R = h * .098
                with p.at(x * w, y * h, .3 * (-1) ** i):
                    q = skia.Path().moveTo(0, -R * .75).cubicTo(R * .9, -R * 1.05, R * 1.15, R * .35, 0, R * 1.15).cubicTo(-R * 1.15, R * .35, -R * .9, -R * 1.05, 0, -R * .75).close()
                    p.fill(q, '#f0a08a', 1, ('rad', [(R * .1, R * .85), R * 1.9], ['#d83a4a', '#f08a7a', '#f6dc9a', '#dfe2a0'], [0, .35, .75, 1]))
                    p.line(q, 1.0, '#a8483a', .7)
                    p.line(skia.Path().moveTo(0, -R * .7).quadTo(-R * .35, 0, 0, R * 1.1), 1.0, '#b8504a', .6)
            for x, y in ((.40, .14), (.74, .22), (.58, .80), (.20, .12)):          # red bats: 'may you be happy'
                with p.at(x * w, y * h, r.uniform(-.4, .4), h * .085):
                    q = skia.Path().moveTo(0, .4).cubicTo(-.3, .1, -.7, .5, -1.1, -.1).cubicTo(-.7, -.5, -.3, -.3, -.1, -.35).lineTo(0, -.2).lineTo(.1, -.35).cubicTo(.3, -.3, .7, -.5, 1.1, -.1).cubicTo(.7, .5, .3, .1, 0, .4).close()
                    p.fill(q, '#c23a2a'), p.line(q, .06, '#7a1a12')
        elif kind == 'jade':
            p = Pen(w, h, '#e2b02e')
            D.sea(p, 0, w, h * .82, h, ('#2f8450', '#6fb45a', '#d8e8a0', '#1f6238'), '#1f5a34', 1.0, '#e8f0c0', rocks=(w * .5,), stone=('#1f6238', '#3f9a5a', '#a8d08a', '#e6efc0'))
            f = lambda *q: [(a * w, b * h) for a, b in q]
            D.dragon(p, f((.06, .56), (.14, .24), (.28, .26), (.36, .56), (.50, .64), (.60, .40), (.72, .30)), h * .125, JADE, legs=((.36, 1.6, 1.0, .8, .9), (.52, -1.0, 1.0, -.2, .9), (.78, 1.7, 1.0, .9, .9)))
            D.pearl(p, w * .90, h * .30, h * .045, JADE, ('#c8502a', '#e8903a'), 1.0)
            for x, y in ((.24, .72), (.46, .20), (.66, .74), (.88, .64), (.04, .16)):
                D.cloud(p, x * w, y * h, h * .042, ('#b8dc9a', '#5aa860', '#1f6238'), '#1f5a34', .9, r.random() < .5, 1.0)
        elif kind == 'cloi':
            p = Pen(w, h, '#1f8a94')
            for x, y, j in grid(w, h, h * .20):
                p.line(spline([(x - 4, y), (x, y - 4), (x + 4, y), (x, y + 3)]), .8, '#e0b85a', .8)
            n = round(w / (h * .62))
            for i in range(n):
                x = w * (i + .5) / n
                scroll(p, x, h * .46, h * .28, '#d8c060', '#5a3a10', h * .008, 8, 1 if i % 2 else -1)
                p.dot(x, h * .46, h * .15, '#1f8a94')
                p.lotus(x, h * .53, h * .19, -pi / 2, ('#c8382a', '#f2e6cc', '#e8b83a', '#2a4fa0')[i % 4], '#e8c266')
            for y0, y1, c in ((0, .035, '#e0b85a'), (.035, .10, '#b8301f'), (.10, .12, '#e0b85a'), (.88, .90, '#e0b85a'), (.90, .965, '#1f3f8a'), (.965, 1, '#e0b85a')):
                p.rect(0, y0 * h, w, y1 * h, c)
            for i in range(24):
                p.petal(w * (i + .5) / 24, h * .90, pi / 2, 0, h * .062, h * .10, '#7fb6d8', '#e8c266', .4)
        else:
            p = Pen(w, h, '#3a2a14')
            cols = ('#d8485a', '#f2e8d8', '#e8b43a', '#7a5ab0', '#e07a9a', '#4a7ac0', '#d86a2a', '#f6d8dc')
            pts = [(r.uniform(0, w), r.uniform(0, h)) for _ in range(150)]
            for i in range(420):
                p.leaf(r.uniform(0, w), r.uniform(0, h), r.uniform(0, 6.28), h * .10, h * .035, ('#3f8a4a', '#2a6a4a', '#74a84a')[i % 3], .3, '#1c3a20', True, .5)
            for i, (x, y) in enumerate(pts):
                R = h * r.uniform(.045, .105)
                p.rosette(x, y, R, cols[i % 8], tone(cols[i % 8], .5), r.choice((6, 8, 10)), notch=.10, rings=3)
        return p.image()
    return draw


def land(size):
    """A thousand li of rivers and mountains, in azurite and malachite on old silk."""
    import numpy as np
    from art_kit import Pen, poly, random, skia, spline, tone
    from room_art import noise
    w, h = size
    p = Pen(w, h, '#c4a468')
    p.rect(0, 0, w, h, '#c4a468', 1, ('lin', [(0, 0), (0, h)], ['#b8965a', '#d0b278', '#b89a5e']))
    r = random.Random(21)
    for layer in range(4):
        base, tall = h * (.52 + .15 * layer), h * (.50 - .07 * layer)
        ridge = [0.0] * 181
        for k in range(7):
            c, wd, hh = r.uniform(0, 180), r.uniform(7, 20), r.uniform(.45, 1.0)
            for i in range(181):
                d = abs(i - c) / wd
                if d < 1:
                    ridge[i] = max(ridge[i], hh * (1 - d ** 1.5) * (1 + .10 * math.sin(i * 1.7 + k)))
        n = noise(181, 4, 24, 30 + layer, 4, .5)[0]
        Y = [base - tall * ridge[i] * (.82 + .5 * float(n[i])) for i in range(181)]
        q = poly([(0, h)] + [(w * i / 180, Y[i]) for i in range(181)] + [(w, h)])
        lo = min(Y)
        p.fill(q, '#2a6a5a', 1, ('lin', [(0, lo), (0, base + h * .06)], (['#6a86a0', '#a8a878', '#c4a468'], ['#1f4f92', '#3f8a78', '#c0a466'], ['#1c4a90', '#2f8a68', '#b89c5e'], ['#1a4486', '#2a8060', '#8a8a50'])[layer]))
        p.line(poly([(w * i / 180, Y[i]) for i in range(181)], False), 1.1, '#3a2c1a', .8)
        for i in range(2, 179, 2):                                        # folds that run down the slopes
            if ridge[i] > .12:
                L = tall * ridge[i] * r.uniform(.3, .75)
                x, y = w * i / 180, Y[i]
                p.line(spline([(x, y), (x + r.uniform(-5, 5), y + L * .5), (x + r.uniform(-9, 9), y + L)]), .9, '#1c3a4a', .45)
        for _ in range(60 + 40 * layer):                                  # trees along their feet
            i = r.randrange(181)
            x, y = w * i / 180, base + r.uniform(-.05, .05) * h
            if ridge[i] > .05:
                p.dot(x, y - 4, r.uniform(1.5, 3.6), ('#1f3a24', '#2c5030', '#6a3a1c')[r.randrange(3)], .9)
                p.line(skia.Path().moveTo(x, y - 3).lineTo(x, y + 2), .8, '#2c2014')
        for _ in range(3):
            i = r.randrange(10, 170)
            x, y = w * i / 180, base + h * .015
            p.rect(x - 8, y - 7, x + 8, y, '#efe2c4'), p.fill(poly([(x - 11, y - 7), (x, y - 13), (x + 11, y - 7)]), '#4a3a2c'), p.rect(x - 1.5, y - 5, x + 1.5, y, '#a03a24')
    for i in range(26):                                                   # water, and boats on it
        y = h * r.uniform(.72, .97)
        x = r.uniform(0, w)
        p.line(spline([(x, y), (x + 20, y - 1.5), (x + 42, y + 1), (x + 66, y)]), .7, '#5a4a2a', .4)
    for x, y in ((.18, .83), (.55, .90), (.82, .80)):
        p.fill(skia.Path().moveTo(x * w - 14, y * h).quadTo(x * w, y * h + 7, x * w + 14, y * h).close(), '#4a3420')
        p.line(skia.Path().moveTo(x * w, y * h).lineTo(x * w, y * h - 16), 1, '#4a3420'), p.fill(poly([(x * w, y * h - 16), (x * w + 11, y * h - 9), (x * w, y * h - 3)]), '#efe2c4')
    for x, y in ((.045, .13), (.06, .26)):
        p.rect(x * w - 8, y * h - 8, x * w + 8, y * h + 8, '#b02a1c')
    return p.image()


def fu(size):
    """福, 'good fortune', which the emperor writes himself for the new year, on red paper strewn with gold."""
    import dragons as D
    from art_kit import Pen, letters, random, skia
    w, h = size
    p = Pen(w, h, '#b8241a')
    r = random.Random(3)
    for _ in range(90):
        p.dot(r.uniform(0, w), r.uniform(0, h), r.uniform(.5, 1.8), '#e8b850', .8)
    for i in range(4):
        with p.at(w / 2, h / 2, pi / 2 * i + pi / 4):
            D.cloud(p, w * .50, 0, w * .07, ('#e8bc5a', '#c8402a', '#e8bc5a'), '#7a1a10', .8, False, 0)
    with p.at(w / 2, h / 2, -pi / 4):
        q = letters('福', 'kai', w * .62, 0, w * .235)
        p.fill(q, INK), p.line(q, w * .014, INK)
    p.line(skia.Path().addRect(skia.Rect(w * .035, w * .035, w * .965, h * .965)), w * .022, '#e8bc5a', 1, 'square')
    return p.image()


def dial(size):
    """The face of the great clock: white enamel, hours in Roman figures, minutes round the rim, a gold sun in the middle."""
    from art_kit import Pen, letters, skia
    w, h = size
    c = w / 2
    p = Pen(w, h, '#8a5a1e')
    p.dot(c, c, c * .985, '#e0b85a'), p.dot(c, c, c * .93, '#f6f2e6'), p.dot(c, c, c * .93, '#f6f2e6', 1, ('rad', [(c, c), c], ['#fdfbf2', '#ece4cc']))
    for i in range(60):
        a = pi * 2 * i / 60
        p.line(skia.Path().moveTo(c + c * .86 * math.cos(a), c + c * .86 * math.sin(a)).lineTo(c + c * (.91 if i % 5 else .82) * math.cos(a), c + c * (.91 if i % 5 else .82) * math.sin(a)), w * (.004 if i % 5 else .010), INK)
    for i, t in enumerate(('XII', 'I', 'II', 'III', 'IIII', 'V', 'VI', 'VII', 'VIII', 'IX', 'X', 'XI')):
        with p.at(c, c, pi * 2 * i / 12):
            p.fill(letters(t, 'playfair', w * .125, 0, -c * .66), INK)
    for i in range(24):
        p.petal(c, c, pi * 2 * i / 24, c * .10, c * (.36 if i % 2 else .28), c * .07, '#e0b85a', '#8a5a1e', .4)
    for a, L, t in ((-2.05, .42, .050), (.35, .66, .034)):                  # ten past nine or so
        q = [(c, c), (c + c * L * math.cos(a), c + c * L * math.sin(a))]
        p.line(skia.Path().moveTo(*q[0]).lineTo(*q[1]), c * t, '#17305e')
        p.dot(c + c * L * .72 * math.cos(a), c + c * L * .72 * math.sin(a), c * .045, '#17305e')
    p.dot(c, c, c * .11, '#e0b85a'), p.dot(c, c, c * .06, '#8a5a1e')
    return p.image()


def skin(size):
    """The head of the great drum: a red dragon on parchment."""
    import dragons as D
    from art_kit import Pen
    w, h = size
    c = w / 2
    p = Pen(w, h, '#7a1a10')
    p.dot(c, c, c * .97, '#e8d8b0', 1, ('rad', [(c, c), c], ['#f4e8c8', '#d8c090']))
    for i in range(10):
        a = pi * 2 * i / 10
        D.cloud(p, c + c * .76 * math.cos(a), c + c * .76 * math.sin(a), c * .075, ('#d8b468', '#b8462a', '#7a1a10'), '#5a120c', .8, i % 2 == 0, .8)
    D.coiled(p, c, c, c * .60, RUDDY)
    return p.image()


def cases(size):
    """The emperor's library: volumes in cases of blue silk, a white slip on each."""
    from art_kit import Pen, letters, random, tone
    w, h = size
    p = Pen(w, h, '#241810')
    r = random.Random(8)
    names = ('經部', '史部', '子部', '集部', '論語', '詩經', '易經', '春秋', '楚辭', '莊子')
    n = 10
    for i in range(n):
        x0, x1 = w * i / n + 1.5, w * (i + 1) / n - 1.5
        c = ('#1f3f74', '#1f3f74', '#2a5a62', '#6a2a24', '#1f3f74')[r.randrange(5)]
        t = h * r.uniform(.03, .12)
        p.rect(x0, t, x1, h, c, 1, ('lin', [(x0, 0), (x1, 0)], [tone(c, .7), tone(c, 1.25), tone(c, .7)]))
        p.rect(x0 + (x1 - x0) * .22, t + h * .07, x1 - (x1 - x0) * .22, t + h * .58, '#efe4c6')
        p.fill(letters(names[i], 'kai', (x1 - x0) * .44, (x0 + x1) / 2, t + h * .22, True, 1), INK)
        for y in (.68, .88):
            p.rect(x0, h * y, x1, h * (y + .03), tone(c, .55))
        p.dot((x0 + x1) / 2, h * .795, (x1 - x0) * .10, '#e8dcc0')
    return p.image()


def carve(size):
    """Carving cut right through its board: gourds on their vine, 'ten thousand generations of sons'."""
    from art_kit import Pen, random, skia, spline, tone, walk
    w, h = size
    p = Pen(w, h)
    wood, dark = '#8a5430', '#43240f'
    r = random.Random(12)
    vines = []
    for k in range(3):
        y0 = h * (.22 + .28 * k)
        pts = [(w * i / 14, y0 + h * .11 * math.sin(i * 1.45 + 2.1 * k)) for i in range(15)]
        vines.append(spline(pts))
        p.line(vines[-1], h * .050, dark), p.line(vines[-1], h * .034, wood), p.line(vines[-1], h * .012, tone(wood, 1.35))
    for k in range(9):
        x = w * (k + .5) / 9
        q = spline([(x - w * .03, 0), (x + w * .02, h * .30), (x - w * .025, h * .65), (x + w * .02, h)])
        p.line(q, h * .040, dark), p.line(q, h * .026, wood)
    for way in vines:
        for i, (x, y, a, s) in enumerate(walk(way, 26)):
            t = a + (1 if i % 2 else -1) * r.uniform(.8, 1.5)
            if i % 4 == 1:
                R = h * .062
                with p.at(x + R * 1.5 * math.cos(t), y + R * 1.5 * math.sin(t), t - pi / 2):
                    for d, rr in ((0, .62), (1.05, 1.0)):
                        p.dot(0, R * d, R * rr + 1.4, dark), p.dot(0, R * d, R * rr, wood, 1, ('rad', [(-R * .3, R * d - R * .3), R * 1.5], [tone(wood, 1.6), wood, tone(wood, .6)]))
            else:
                L = h * r.uniform(.12, .17)
                for j in (-.62, 0, .62):
                    p.leaf(x, y, t + j, L * (1 if j == 0 else .72), L * .50, wood, .15, dark, True, 1.1)
    for y in (0, h * .965):
        p.rect(0, y, w, y + h * .035, wood)
    return p.image()


def cabinet(size):
    """One door of a lacquer cabinet: gold dragons rising from the sea into the clouds, on red as deep as wine."""
    import dragons as D
    from art_kit import Pen, random, skia
    w, h = size
    p = Pen(w, h, '#4a0f10')
    p.rect(0, 0, w, h, '#4a0f10', 1, ('rad', [(w / 2, h * .45), h * .7], ['#6a1716', '#34090b']))
    r = random.Random(4)
    for x, y, j in grid(w, h * .8, w * .27):
        D.cloud(p, x + r.uniform(-8, 8), y + r.uniform(-8, 8), w * .042, ('#d8a848', '#8a3a24', '#5a1614'), '#d8a848', .8, r.random() < .5, 1.0)
    D.sea(p, 0, w, h - w * .30, h, ('#7a2a1c', '#c8963e', '#4a0f10', '#e0b660'), '#d8a848', 1.0, '#c8963e', rocks=(w * .5,), stone=('#4a0f10', '#8a3a24', '#c8963e', '#ecca80'))
    f = lambda *q: [(a * w, b * h) for a, b in q]
    D.dragon(p, f((.30, .80), (.62, .82), (.80, .68), (.56, .57), (.26, .52), (.20, .38), (.40, .27), (.62, .27), (.70, .20)), w * .115, D.GOLD, legs=((.26, .5, 1.1, -.3, .9), (.46, 2.4, 1.0, 1.6, .9, 0, -1), (.64, .3, 1.2, 1.1, .9), (.82, 1.4, 1.1, .6, .9)), turn=.55)
    D.pearl(p, w * .30, h * .115, w * .042, D.GOLD, ('#d8482a', '#f0a840'), 1.0)
    for d, t, c in ((.012, .024, '#c8963e'), (.05, .008, '#c8963e')):
        p.line(skia.Path().addRect(skia.Rect(w * d, w * d, w * (1 - d), h - w * d)), w * t, c, 1, 'square')
    return p.image()


def fan(size):
    """A great round fan carried behind the throne: a gold dragon on red silk, a fringe of peacock's eyes."""
    import dragons as D
    from art_kit import Pen
    w, h = size
    c = w / 2
    p = Pen(w, h)
    for i in range(34):
        a = pi * 2 * i / 34
        p.petal(c, c, a, c * .60, c * .99, c * .20, ('#1f7a6a', '#2a8f7a')[i % 2], '#0f3f3a', .7)
        x, y = c + c * .87 * math.cos(a), c + c * .87 * math.sin(a)
        for q, col in ((.062, '#d8b04a'), (.046, '#1f3f9a'), (.022, '#17203a')):
            p.dot(x, y, c * q, col)
    p.dot(c, c, c * .74, '#e0b04a'), p.dot(c, c, c * .70, '#a8261a', 1, ('rad', [(c, c), c * .72], ['#c8382a', '#8a1a12']))
    for i in range(10):
        a = pi * 2 * i / 10
        D.cloud(p, c + c * .58 * math.cos(a), c + c * .58 * math.sin(a), c * .055, ('#f2e2b4', '#e0a640', '#2a5fa8'), '#e8c266', .8, i % 2 == 0, .7)
    D.coiled(p, c, c, c * .44)
    return p.image()


def tihong(size):
    """A table's top of carved red lacquer: peonies cut deep, the meander round them."""
    import dragons as D
    from art_kit import Pen, random, skia, tone
    from taipei_art import bloom
    w, h = size
    dark, red, lit = '#5a0f0c', '#a8241a', '#d8543a'
    p = Pen(w, h, dark)
    r = random.Random(6)
    s = w / 34
    for i in range(35):                                                   # a ground of tiny lozenges
        for j in range(35):
            p.line(skia.Path().moveTo(i * s, j * s - s * .42).lineTo(i * s + s * .42, j * s).lineTo(i * s, j * s + s * .42).lineTo(i * s - s * .42, j * s).close(), .9, red, .8)
    c = w / 2
    for i in range(46):
        a, q = i * 2.4, w * .38 * math.sqrt((i + .5) / 46)
        p.leaf(c + q * math.cos(a), c + q * math.sin(a), a + r.uniform(-.8, .8), w * .125, w * .058, red, .3, dark, True, 1.2)
    for i in range(9):
        a, q = i * pi * 2 / 8, 0 if i == 8 else w * .285
        R = w * (.125 if i == 8 else .088)
        x, y = c + q * math.cos(a), c + q * math.sin(a)
        p.dot(x + R * .06, y + R * .10, R * 1.02, '#33070a', .7, blur=2.5)
        for k, (n, f) in enumerate(((11, 1.0), (9, .74), (7, .48))):
            for j in range(n):
                p.petal(x, y, j * pi * 2 / n + .3 * k, R * .06, R * f, R * f * 1.05 * math.sin(pi / n) * 1.9, blend_(red, lit, .10 + .25 * k), dark, .62, .10, 1.12, .55, 1.0)
        p.dot(x, y, R * .13, '#e8a060')
    b = w * .085
    for q in ((0, 0, w, b), (0, h - b, w, h), (0, 0, b, h), (w - b, 0, w, h)):
        p.rect(*q, red)
    for i in range(4):
        with p.at(c, c, pi / 2 * i):
            D.key(p, -c + b * .1, c - b * .1, -c + b * .20, -c + b * .80, dark, w * .0075)
    for d in (b, b * .06):
        p.line(skia.Path().addRect(skia.Rect(d, d, w - d, h - d)), w * .006, lit, 1, 'square')
    return p.image()


def blend_(a, b, t):
    from art_kit import blend
    return blend(a, b, t)


def splat(size):
    """The back of a chair: a gilt dragon rising on red lacquer."""
    import dragons as D
    from art_kit import Pen, random, skia, tone
    w, h = size
    p = Pen(w, h, '#8a1812')
    p.rect(0, 0, w, h, '#8a1812', 1, ('lin', [(0, 0), (0, h)], ['#a8241a', '#7a1410']))
    r = random.Random(14)
    for x, y, j in grid(w, h, w * .42):
        D.cloud(p, x, y, w * .075, ('#e2b45a', '#b5402a', '#e2b45a'), '#5a0f0c', .9, r.random() < .5, .8)
    D.sea(p, 0, w, h - w * .36, h, ('#1f4f98', '#4c8cc4', '#e8dcb8', '#c8963e'), '#f0d488', 1.0, rocks=(w * .5,))
    f = lambda *q: [(a * w, b * h) for a, b in q]
    D.dragon(p, f((.35, .80), (.72, .74), (.68, .58), (.30, .50), (.28, .36), (.62, .30), (.66, .20)), w * .19, D.GOLD, legs=((.36, .4, 1.0, 1.2, .8), (.56, 2.6, .9, 1.8, .8, 0, -1), (.78, .3, 1.0, 1.0, .8)), turn=-.2, k=.95)
    for d, t in ((.03, .05), (.10, .016)):
        p.line(skia.Path().addRect(skia.Rect(w * d, w * d, w * (1 - d), h - w * d)), w * t, '#e2b45a', 1, 'square')
    return p.image()


def bowl_(size):
    """Round a tea bowl: yellow glaze, dragons of green and aubergine chasing one another."""
    import dragons as D
    from art_kit import Pen
    w, h = size
    p = Pen(w, h, '#e8b832')
    f = lambda x0, *q: [((x0 + a) * w, b * h) for a, b in q]
    for x0, pal in ((.02, JADE), (.52, dict(AZURE, base='#6a3f7a', light='#c8a4d0', dark='#432452', line='#2c1438', belly='#ecd8ec', mane='#8c5a9a', fin='#5a3268', claw='#f0e0f0'))):
        D.dragon(p, f(x0, (.02, .30), (.08, .70), (.16, .68), (.21, .34), (.29, .32), (.335, .52)), h * .19, pal, legs=((.4, -1.2, .8, -.3, .8), (.8, 1.6, .8, .7, .8)), lw=1.0)
        D.pearl(p, (x0 + .43) * w, h * .5, h * .07, pal, ('#c8502a', '#e8903a'), .8)
    for y in (.02, .94):
        p.rect(0, y * h, w, (y + .045) * h, '#a8741c')
    return p.image()


ART_ = dict(
    beam=(hexi('blue'), 1000, 124), beam2=(hexi('green'), 1000, 124), band=(lotus_band, 640, 52), coffer=(coffer, 300, 300), well=(well, 400, 400),
    leaf0=(leaf_(True), 330, 640), leaf1=(leaf_(False), 230, 560), crest=(crest, 640, 200), throne=(throne, 340, 230), coil=(coil, 300, 566), scales=(scales, 256, 128),
    plaque=(plaque, 600, 178), pair0=(couplet('克寬克仁皇建其有極'), 92, 600), pair1=(couplet('惟精惟一道積于厥躬'), 92, 600), brocade=(brocade, 300, 300), roundel=(roundel, 300, 300),
    hem=(hem, 560, 110), skirt=(skirt, 230, 230), strip=(strip, 230, 78), gong=(gong, 128, 64), blue=(pot('blue'), 480, 230), peach=(pot('peach'), 480, 230), jade=(pot('jade'), 400, 190),
    cloi=(pot('cloi'), 400, 150), mille=(pot('mille'), 360, 170), land=(land, 700, 190), fu=(fu, 140, 140), dial=(dial, 160, 160), skin=(skin, 180, 180), cases=(cases, 300, 130), carve=(carve, 600, 200),
    cabinet=(cabinet, 290, 420), fan=(fan, 230, 230), tihong=(tihong, 300, 300), splat=(splat, 130, 300), bowl=(bowl_, 300, 84))


# ------------------------------------------------------------ what shines by itself

SHINE = dict(middle=(None, 1496, 980), left=(None, 676, 580), right=(None, 676, 580), low=(None, 620, 170), garden=(None, 620, 430), plum=(None, 500, 440), paper=(None, 200, 470),
             silk0=(None, 150, 216), silk1=(None, 150, 216), silk2=(None, 150, 216))
TOP = 14.0                                     # degrees up to which the court is kept
LOW = (-1.0, 34.0)                             # what the floor mirrors of it


def paper(size):
    """A door's lattice of three crossing bars and six-petalled flowers, white paper behind it and the morning behind that."""
    from art_kit import Pen, skia, tone
    w, h = size
    p = Pen(w, h, '#f4ecda', 3)
    p.rect(0, 0, w, h, '#f4ecda', 1, ('lin', [(0, 0), (0, h)], ['#dfe6ec', '#f6efdf', '#fff6e2'], [0, .5, 1]))
    s = w / 5
    H = s * math.sqrt(3) / 2
    bar, lit, gold = '#6a1c12', '#b8452a', '#e2b04a'
    rows = math.ceil(h / H) + 2
    for k in range(-rows, rows + 8):                                      # bars in three directions
        for a in (pi / 3, -pi / 3):
            x = k * s
            p.line(skia.Path().moveTo(x, 0).lineTo(x + h / math.tan(a), h), s * .135, bar)
    for j in range(rows):
        p.line(skia.Path().moveTo(0, j * H).lineTo(w, j * H), s * .135, bar)
    for j in range(rows):
        for i in range(-1, 7):
            x, y = (i + (.5 if j % 2 else 0)) * s, j * H
            for q in range(6):
                p.petal(x, y, pi / 3 * q + pi / 6, s * .04, s * .36, s * .22, lit, bar, .55, 0, 1.1, .8, s * .035)
            p.dot(x, y, s * .10, bar), p.dot(x, y, s * .078, gold), p.dot(x - s * .02, y - s * .02, s * .03, '#fbe6a8')
    return p.image()


def silk(k):
    """One side of a palace lantern: painted silk with the candle behind it."""
    def draw(size):
        from art_kit import Pen, poly, random, skia, spline, tone
        from taipei_art import bloom
        w, h = size
        p = Pen(w, h, '#ffe2ac', 3)
        p.rect(0, 0, w, h, '#ffe2ac', 1, ('rad', [(w * .5, h * .60), h * .66], ['#fff6da', '#ffdf9e', '#e8a858']))
        r = random.Random(k + 3)
        if k == 0:                                                        # peonies by a rock
            p.fill(spline([(w * .04, h), (w * .10, h * .70), (w * .22, h * .56), (w * .36, h * .66), (w * .40, h * .82), (w * .52, h)], True), '#7c8a86', 1, ('lin', [(0, h * .55), (w * .5, h)], ['#a8b4aa', '#5a6a6e']))
            for i in range(15):
                p.leaf(w * r.uniform(.25, .85), h * r.uniform(.30, .80), r.uniform(0, 6.28), w * .20, w * .10, ('#4f8a4a', '#6fa050')[i % 2], .3, '#2c5a30', True, .5)
            for x, y, R, c in ((.56, .44, .20, '#d8485e'), (.76, .66, .16, '#f0a0b0'), (.40, .70, .13, '#f6e6e0'), (.36, .26, .11, '#e06a7a')):
                bloom(p, x * w, y * h, R * w, c, r)
        elif k == 1:                                                      # a pavilion among hills
            for i, (y, c) in enumerate(((.42, '#a8c0c0'), (.54, '#5f9aa8'), (.68, '#3f8a72'))):
                P = [(w * t / 12, h * (y - (.20 - .04 * i) * abs(math.sin(t * 1.1 + i * 1.7)) ** 1.5)) for t in range(13)]
                p.fill(poly([(0, h)] + P + [(w, h)]), c, .9, ('lin', [(0, h * (y - .2)), (0, h * (y + .22))], [tone(c, .8), '#f2dca8']))
            x, y = w * .62, h * .76
            for dy, ww in ((0, .17), (-.10, .13)):
                p.rect(x - ww * w * .6, y + dy * h - h * .055, x + ww * w * .6, y + dy * h, '#b8402a')
                p.fill(poly([(x - ww * w * 1.25, y + dy * h - h * .045), (x - ww * w * .5, y + dy * h - h * .09), (x + ww * w * .5, y + dy * h - h * .09), (x + ww * w * 1.25, y + dy * h - h * .045)]), '#d8962a')
            p.swell(spline([(w * .16, h), (w * .20, h * .82), (w * .13, h * .68), (w * .26, h * .58)]), w * .05, w * .015, '#5a3a24')
            for i in range(9):
                p.fill(skia.Path().addOval(skia.Rect.MakeXYWH(w * (.02 + .30 * r.random()), h * (.50 + .20 * r.random()), w * .15, h * .035)), '#3f6a3a')
        else:                                                             # plum in blossom, two magpies
            way = [(w * .02, h * .96), (w * .20, h * .74), (w * .30, h * .72), (w * .48, h * .48), (w * .60, h * .46), (w * .86, h * .16)]
            p.swell(spline(way, k=.3), w * .075, w * .014, '#5a3a28')
            for q in (((.30, .72), (.52, .76), (.80, .66)), ((.48, .48), (.40, .30), (.46, .12)), ((.20, .74), (.10, .56), (.12, .40))):
                p.swell(spline([(a * w, b * h) for a, b in q]), w * .030, w * .008, '#5a3a28')
            for i in range(30):
                q = r.choice((((.30, .72), (.80, .66)), ((.46, .40), (.46, .12)), ((.55, .47), (.86, .16)), ((.16, .70), (.11, .42))))
                t = r.random()
                x, y = (q[0][0] + (q[1][0] - q[0][0]) * t) * w + r.uniform(-8, 8), (q[0][1] + (q[1][1] - q[0][1]) * t) * h + r.uniform(-7, 7)
                p.rosette(x, y, w * r.uniform(.035, .058), ('#d8304a', '#e8607a', '#f4a0ac')[i % 3], '#8a1c2c', 5, rings=1)
            for x, y, f in ((.60, .425, 1), (.40, .61, -1)):
                with p.at(x * w, y * h, 0, w * .11):
                    p.fill(skia.Path().moveTo(-.9 * f, .1).cubicTo(-.5 * f, -.8, .5 * f, -.7, .8 * f, -.2).cubicTo(.4 * f, .4, -.4 * f, .4, -.9 * f, .1).close(), '#22283a')
                    p.fill(skia.Path().moveTo(-.4 * f, .15).cubicTo(-.1 * f, -.2, .3 * f, -.2, .5 * f, .12).close(), '#f6efe0')
                    p.fill(poly([(-.7 * f, 0), (-2.1 * f, .45), (-1.9 * f, .62), (-.6 * f, .25)]), '#2a3a6a')
                    p.fill(poly([(.75 * f, -.32), (1.12 * f, -.2), (.76 * f, -.12)]), '#2a2018')
        for x0, x1 in ((0, .035), (.965, 1)):
            p.rect(x0 * w, 0, x1 * w, h, '#b8502a')
        for y0, y1 in ((0, .03), (.97, 1)):
            p.rect(0, y0 * h, w, y1 * h, '#b8502a')
        return p.image()
    return draw


def _shine(c, k=1.0):
    """A picture's light as bytes: the brightest places roll off, as in the other rooms' outlooks."""
    import numpy as np
    import skies as S
    return (S.srgb(S.soft(np.clip(c * k, 0, None))) * 255 + .5).astype(np.uint8)


def _roll(c, top, foot, el0, el1, w, h, k=1.0):
    """A picture drawn degree by degree from `foot` up to `top` laid on a cylinder, where height runs evenly, from el0 to el1."""
    import numpy as np
    from PIL import Image
    t = np.linspace(math.tan(math.radians(el1)), math.tan(math.radians(el0)), 2 * h + 1)
    y = (top - np.degrees(np.arctan((t[1:] + t[:-1]) / 2))) / (top - foot) * c.shape[0] - .5
    i = np.clip(np.floor(y).astype(int), 0, c.shape[0] - 2)
    f = np.clip(y - i, 0, 1)[:, None, None]
    return Image.fromarray(_shine(c[i] * (1 - f) + c[i + 1] * f, k)).resize((w, h), Image.LANCZOS)


def view(out):
    """The sheet of everything that shines by itself, and how much of each place of it is there."""
    import numpy as np
    from PIL import Image
    import palace_view as V
    from art_kit import spread
    src = lambda n: os.path.join(os.environ['PALACE'], n + '.npz')
    at, h, _ = layout(SHINE)
    pics, seen = {}, {}
    for side in ('middle', 'left', 'right'):
        seen[side] = V.finish(src(side))
        lo, hi = V.SPAN[side][2:]
        pics[side] = _roll(seen[side], hi, lo, lo, TOP, *SHINE[side][1:])
    # what the floor sees: the same court, and the sky far above it
    n, m = 860, 350
    az, el = np.linspace(-43, 43, n), np.linspace(LOW[1], LOW[0], m)
    low = V.heaven(az, el).astype(np.float32)
    for side in ('left', 'middle', 'right'):
        a0, a1, e0, e1 = V.SPAN[side]
        c = seen[side]
        i, j = np.nonzero((az >= a0) & (az <= a1))[0], np.nonzero(el < e1 - .1)[0]
        y = np.clip(((e1 - el[j]) / (e1 - e0) * c.shape[0]).astype(int), 0, c.shape[0] - 1)
        x = np.clip(((az[i] - a0) / (a1 - a0) * c.shape[1]).astype(int), 0, c.shape[1] - 1)
        low[np.ix_(j, i)] = c[np.ix_(y, x)]
    pics['low'] = _roll(low, LOW[1], LOW[0], *LOW, *SHINE['low'][1:])
    z = np.load(src('window'))
    pics['garden'] = Image.fromarray(_shine(z['wall'].astype(np.float32)[..., :3])).resize(SHINE['garden'][1:], Image.LANCZOS)
    c = z['tree'].astype(np.float32)
    k = np.clip(c[..., 3:4], 0, 1)
    im = Image.fromarray(np.concatenate([_shine(c[..., :3] / np.maximum(k, 1e-3)), (k * 255 + .5).astype(np.uint8)], -1), 'RGBA')
    pics['plum'] = spread(im.resize(SHINE['plum'][1:], Image.LANCZOS))
    pics['paper'] = paper(SHINE['paper'][1:]).convert('RGB')
    for i in range(3):
        pics[f'silk{i}'] = silk(i)(SHINE[f'silk{i}'][1:]).convert('RGB')
    im, alpha = Image.new('RGB', (W, h), '#8a6a50'), Image.new('L', (W, h), 255)
    for k, q in pics.items():
        x, y = at[k][:2]
        if isinstance(q, tuple):
            q, cover = q
            alpha.paste(0, (x - 4, y - 4, x + q.width + 4, y + q.height + 4))
            alpha.paste(cover, (x, y))
            im.paste(q, (x, y))
            continue
        for dx, dy in ((-2, 0), (2, 0), (0, -2), (0, 2), (0, 0)):
            im.paste(q, (x + dx, y + dy))
    im.save(f'{out}/imperial-view.webp', 'WEBP', quality=int(os.environ.get('QUALITY', 80)), method=6)
    alpha.convert('RGB').save(f'{out}/imperial-view-a.webp', 'WEBP', quality=80, method=6)
    print('imperial-view', im.size, *(os.path.getsize(f'{out}/imperial-view{n}.webp') // 1024 for n in ('', '-a')), 'KB')


def layout(which=None):
    """Where each picture lies on its sheet: (pixels, height, shares) of the painted sheet, or of the one that shines."""
    from art_kit import regions, shelves
    of = which or ART_
    at, h = shelves({k: v[1:] for k, v in of.items()}, W, 6 if of is ART_ else 4)
    h = math.ceil(h / 64) * 64
    return at, h, regions(at, W, h)


def art(out):
    from concurrent.futures import ProcessPoolExecutor
    from art_kit import sheet
    at, h, _ = layout()
    with ProcessPoolExecutor(4) as ex:
        pics = dict(ex.map(_one, ART_))
    sheet(pics, at, W, h, f'{out}/imperial-art', quality=85)


def _one(name):
    draw, w, h = ART_[name]
    return name, draw((w, h))


if __name__ == '__main__':
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    for name in sys.argv[2:] or ('art', 'view'):
        dict(art=art, view=view)[name](sys.argv[1])
