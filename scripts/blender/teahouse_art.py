"""What is written and painted in the Hong Kong tea house, and the street beyond its windows.

    python teahouse_art.py OUTDIR [art view plan]     hk-teahouse-art.webp, -art-a.webp, -view.webp and -plan.webp

The signs, menu strips and shop names are words anybody could hang up (a dispensary, a goldsmith, shrimp dumplings), never
a real house's name. GOLD is one exact colour, by which the game knows leaf from paint and makes it shine.
"""
import math
import os
import sys

GOLD, GOLD2 = '#d9b05c', '#b98c3e'
INK, RED, PAPER = '#17120f', '#b8261c', '#f3e8cf'
JADE, TRAM, CREAM = '#2f7355', '#14603c', '#f0e6cc'

SIGNS = {                                      # a board's words, its ground, its letters, a line of Latin or none
    'dispensary': ('大藥房', '#c22a20', '#fff3dc', 'DISPENSARY'), 'seafood': ('海味參茸', '#e2b02c', '#8e1a12', None), 'gold': ('金行', '#8e1712', '#f2c65a', 'GOLDSMITH'),
    'tea': ('茶莊', '#1f5a44', '#f4e3b0', 'TEA MERCHANT'), 'cooling': ('涼茶', '#f1e4c2', '#a8231a', None), 'barber': ('理髮', '#24559a', '#ffffff', 'BARBER'),
    'watches': ('鐘錶', '#17324f', '#f4d98a', 'WATCHES'), 'roast': ('燒臘飯', '#d9481e', '#fff0c8', None), 'books': ('書局', '#f0e2be', '#1c3a6a', 'BOOKS'), 'ice': ('冰室', '#2b8a86', '#fff6dc', 'CAFE'),
}
MENU = ('蝦餃', '燒賣', '叉燒包', '腸粉', '鳳爪', '糯米雞', '蛋撻', '馬拉糕', '春卷', '蘿蔔糕', '排骨', '奶黃包')
TEAS = ('普洱', '壽眉', '香片', '水仙', '龍井', '菊花')
S = 100

SIZES = {
    'board': (900, 210), 'peony': (460, 330), 'fish': (460, 330), 'left': (96, 560), 'right': (96, 560), 'hills': (560, 300), 'poster': (230, 330), 'clock': (184, 184),
    'tile': (160, 160), 'paper': (150, 200), 'card': (96, 150), 'tram': (900, 430), 'shops': (620, 210), 'rail': (256, 76), 'laundry': (360, 150), 'pots': (330, 124), 'leaves': (300, 260),
    'front': (390, 559), 'school': (340, 110), 'house': (340, 110), 'door': (304, 326),
    **{f'win{i}': (316, 316) for i in range(4)}, **{f'sign-{k}': (96, 290) for k in SIGNS}, **{f'dish{i}': (66, 290) for i in range(12)}, **{f'tea{i}': (104, 128) for i in range(6)},
}
W = H = 2048


def layout():
    from art_kit import regions, shelves
    at, used = shelves(SIZES, W, 6)
    assert used <= H, used
    return at, regions(at, W, H)


# ------------------------------------------------------------ inside

def board(size):
    """The house's board: gold characters and a gold border, to lie on black lacquer."""
    from art_kit import Pen, letters, poly, skia
    w, h = size
    p = Pen(w, h)
    for d, t in ((7, 5), (30, 2.5)):
        p.line(skia.Path().addRect(skia.Rect(d, d, w - d, h - d)), t, GOLD, cap='square')
    # a key fret between the two lines
    n = 40
    s = (w - 74) / n
    for y0, k in ((11, 1), (h - 11, -1)):
        for i in range(n):
            a = 37 + i * s
            q = lambda u, v: (a + u * s, y0 + k * v)
            p.line(poly([q(.1, 15), q(.1, 2.5), q(.8, 2.5), q(.8, 11), q(.42, 11), q(.42, 7)], False), 2.1, GOLD, cap='square')
    m = 7
    s = (h - 60) / m
    for x0, k in ((11, 1), (w - 11, -1)):
        for i in range(m):
            a = 30 + i * s
            q = lambda u, v: (x0 + k * v, a + u * s)
            p.line(poly([q(.1, 15), q(.1, 2.5), q(.8, 2.5), q(.8, 11), q(.42, 11), q(.42, 7)], False), 2.1, GOLD, cap='square')
    for i, c in enumerate('得閒飲茶'):
        p.fill(letters(c, 'boku kai', 158, w * (.17 + .22 * i), 160), GOLD)
    p.rect(w - 62, h - 66, w - 40, h - 40, RED, r=3)
    p.fill(letters('茶', 'kai', 18, w - 51, h - 46.5), '#fff0d8')
    return p.image()


def dish(i):
    def draw(size):
        """A strip of red paper with the name of a dish, as it is brushed on in the morning."""
        from art_kit import Pen, blend, letters, poly, random
        w, h = size
        r = random.Random(40 + i)
        p = Pen(w, h)
        ground = ('#c5281c', '#cf3323', '#bb2219')[i % 3]
        curl = [r.uniform(0, 2.4) for _ in range(4)]
        p.fill(poly([(1 + curl[0], 1), (w - 1 - curl[1], 1.5), (w - 1 - curl[2], h - 1), (1 + curl[3], h - 2)]), ground)
        for _ in range(90):                    # flecks of gold in the paper
            x, y = r.uniform(4, w - 4), r.uniform(4, h - 4)
            p.fill(poly([(x, y), (x + r.uniform(1, 2.6), y + r.uniform(-1, 1)), (x + r.uniform(0, 2), y + r.uniform(1, 2.4))]), GOLD2, r.uniform(.35, .9))
        p.rect(5, 6, w - 5, h - 6, GOLD2, .0)
        name = MENU[i]
        size_ = 50 if len(name) > 2 else 54
        gap = .10 if len(name) > 2 else .34
        top = (h - 34 - len(name) * size_ * (1 + gap)) / 2 + 2
        p.fill(letters(name, 'kai', size_, w / 2, top, down=True, gap=gap), INK)
        p.fill(letters(('每籠一元', '每籠八毫', '每碟一元')[i % 3], 'kai', 13, w / 2, h - 30, gap=.02), blend(INK, ground, .1))
        return p.image()
    return draw


def tea(i):
    def draw(size):
        """The label on a tin of tea."""
        from art_kit import Pen, letters, math, skia, TAU
        w, h = size
        p = Pen(w, h)
        ground, dark = (('#efdfb4', '#8e2018'), ('#dfe7cf', '#1f5a3c'), ('#f1e2c4', '#a35a18'), ('#f3e6cc', '#24406e'), ('#e3ecd2', '#2f6a34'), ('#f6e7b8', '#a8741c'))[i]
        p.rect(0, 0, w, h, ground)
        p.line(skia.Path().addRect(skia.Rect(5, 5, w - 5, h - 5)), 3, dark)
        p.line(skia.Path().addRect(skia.Rect(10, 10, w - 10, h - 10)), 1, dark)
        for a in range(24):
            t = TAU * a / 24
            p.dot(w / 2 + 38 * math.cos(t), h * .44 + 38 * math.sin(t), 2.1, GOLD2)
        p.dot(w / 2, h * .44, 34.5, dark)
        p.fill(letters(TEAS[i], 'kai', 32, w / 2, h * .44 + 12), ground)
        p.fill(letters('上等名茶', 'kai', 15, w / 2, h - 18, gap=.12), dark)
        for s in (-1, 1):
            p.leaf(w / 2 + s * 8, 14, math.pi / 2 - s * 1.1, 20, 9, '#4f7f46', .2 * s, dark, True)
        return p.image()
    return draw


def peony(size):
    """Painted on the back of a mirror: peonies in full bloom."""
    from art_kit import Pen, letters, math, random, skia, spline, tone
    w, h = size
    p = Pen(w, h)
    r = random.Random(3)
    for d, t in ((8, 3.4), (15, 1.2)):
        p.line(skia.Path().addRRect(skia.RRect.MakeRectXY(skia.Rect(d, d, w - d, h - d), 14, 14)), t, GOLD)
    stem = '#4f6a34'
    heads = ((165, 172, 62, '#e0587a'), (300, 214, 50, '#f3d6d2'), (92, 262, 40, '#d23a50'), (262, 98, 34, '#f0a4ae'))
    root = (222, h - 14)
    for x, y, R, _ in heads:
        p.swell(spline([root, ((x + root[0]) / 2 + 12, (y + root[1]) / 2 + 20), (x, y + R * .4)]), 5, 3, stem)
    for i in range(34):
        x, y, R, _ = heads[i % 4]
        a = r.uniform(.2, 2.9) if i % 3 else r.uniform(0, 6.28)
        q = (x + math.cos(a) * R * .82, y + math.sin(a) * R * .82)
        L = r.uniform(34, 56)
        p.leaf(*q, a + r.uniform(-.5, .5), L, L * .46, ('#3f7a48', '#2f6640', '#5c8a4a')[i % 3], r.uniform(-.25, .25), '#1f4a2c', True, 1)
    for x, y, R, c in heads:
        for ring, (n, k0, k1, wide) in enumerate(((11, .28, 1.0, .62), (10, .2, .82, .56), (9, .12, .62, .5), (7, .05, .42, .4))):
            for i in range(n):
                a = 6.283 * (i + .5 * ring) / n + r.uniform(-.09, .09)
                p.petal(x, y, a, R * k0, R * k1 * r.uniform(.93, 1.05), R * wide, tone(c, 1 + .17 * ring), tone(c, .62), .68, .07, 1.5, .66, .9)
        for i in range(16):
            a = r.uniform(0, 6.28)
            q = r.uniform(.02, .15) * R
            p.dot(x + q * math.cos(a), y + q * math.sin(a), 1.7, '#f2c23e')
    for x, y, k, a in ((372, 96, 1.0, -.5), (344, 146, .62, .5)):     # two butterflies
        with p.at(x, y, a, k):
            for s in (-1, 1):
                p.petal(0, 0, s * 1.0 - 1.57, 0, 34, 28, '#e8a22c', '#4a2410', .62, 0, 1.3, .8, 1.4)
                p.petal(0, 0, s * 2.1 - 1.57, 0, 24, 20, '#cf5a22', '#4a2410', .6, 0, 1.3, .8, 1.4)
                p.line(skia.Path().moveTo(0, -8).quadTo(s * 4, -20, s * 10, -24), 1.2, '#4a2410')
            p.swell(spline([(0, -9), (0, 3), (0, 15)]), 3, 1.6, '#4a2410', mid=4.4, n=10)
    p.fill(letters('花開富貴', 'boku kai', 38, w - 46, 158, down=True, gap=-.04), RED)
    return p.image()


def fish(size):
    """Painted on the back of a mirror: goldfish under lotus leaves, plenty year after year."""
    from art_kit import Pen, blend, letters, math, random, skia, spline, tone
    w, h = size
    p = Pen(w, h)
    r = random.Random(8)
    for d, t in ((8, 3.4), (15, 1.2)):
        p.line(skia.Path().addRRect(skia.RRect.MakeRectXY(skia.Rect(d, d, w - d, h - d), 14, 14)), t, GOLD)
    for x, y, R, a in ((372, 74, 58, .12), (300, 44, 36, -.2), (430, 130, 32, .3)):   # leaves of the lotus, seen from above
        with p.at(x, y, a):
            q = skia.Path().addOval(skia.Rect(-R, -R * .52, R, R * .52))
            with p.clip(skia.Path().addRect(skia.Rect(-x + 17, -y + 17, w - 17 - x, h))) if a == 0 else p.at():
                p.fill(q, '#3f7d52', 1, ('rad', [(0, 0), R], ['#8dbb78', '#2c6440']))
                for i in range(12):
                    t = 6.283 * i / 12
                    p.line(skia.Path().moveTo(0, 0).lineTo(R * .92 * math.cos(t), R * .48 * math.sin(t)), 1.1, '#cfe0a4', .8)
                p.line(q, 1.6, '#1d4a30')
    p.swell(spline([(330, h - 18), (322, 200), (338, 132), (352, 100)]), 4, 3, '#4f7a44')
    p.lotus(250, 92, 44, -1.45, '#ef9fb2', '#a8385a')
    p.swell(spline([(262, h - 18), (270, 210), (256, 150), (251, 96)]), 3.4, 3, '#4f7a44')
    p.lotus(250, 92, 44, -1.45, '#ef9fb2', '#a8385a')

    def gold_fish(x, y, a, k, c, flip=False):
        with p.at(x, y, a, k, flip):
            dark, light = tone(c, .7), tone(c, 1.7)
            for (tx, ty, b, L, W_) in ((-44, 0, 2.62, 78, 40), (-44, 2, 3.55, 80, 42), (-42, 1, 3.1, 66, 34)):   # a veil of a tail
                p.leaf(tx, ty, b, L, W_, light, .28 if b < 3 else -.28, dark, False, .9)
                for q in range(5):
                    t = b + (q - 2) * .11
                    p.line(skia.Path().moveTo(tx, ty).quadTo(tx + L * .5 * math.cos(t), ty + L * .5 * math.sin(t), tx + L * .86 * math.cos(t), ty + L * .86 * math.sin(t) + (6 if b < 3 else -6)), .9, dark, .7)
            p.leaf(6, -24, -2.5, 40, 28, light, .2, dark, False, .9)
            body = skia.Path().moveTo(54, 2).cubicTo(44, -26, 6, -36, -26, -18).cubicTo(-40, -10, -46, -4, -50, 0).cubicTo(-42, 10, -30, 20, -8, 25).cubicTo(22, 30, 46, 22, 54, 2)
            p.fill(body, c, 1, ('lin', [(0, -30), (0, 28)], [c, blend(c, '#fff2d8', .8)]))
            with p.clip(body):
                for i in range(7):
                    for j in range(6):
                        p.line(skia.Path().addArc(skia.Rect(-46 + i * 9 + (j % 2) * 4.5, -30 + j * 9, -34 + i * 9 + (j % 2) * 4.5, -18 + j * 9), 100, 160), .8, dark, .55)
            p.line(body, 1.3, dark)
            for b in (.9, 2.0):
                p.leaf(12 - b * 6, 22, b + .5, 30, 16, light, .2, dark, False, .8)
            p.dot(38, -7, 7.4, '#fff6e2')
            p.dot(39.5, -7, 4.4, INK)
            p.dot(41, -9, 1.3, '#ffffff')
            p.line(skia.Path().moveTo(54, 2).quadTo(48, 6, 45, 5), 1.2, dark)
    gold_fish(148, 128, .28, 1.12, '#e2541e')
    gold_fish(196, 236, -.22, .92, '#d8322a')
    gold_fish(92, 238, .1, .62, '#2f2a34')
    for i in range(16):
        x, y, q = r.uniform(26, 230), r.uniform(26, 200), r.uniform(1.6, 5)
        p.line(skia.Path().addCircle(x, y, q), 1, '#cfe8e6')
    for i in range(5):                          # weeds
        x = 40 + i * 70
        for k in range(3):
            p.swell(spline([(x + k * 9, h - 18), (x + k * 9 - 9, h - 46), (x + k * 9 + 7, h - 74 - 9 * k)]), 4, .6, '#4a8450', n=14)
    p.fill(letters('年年有餘', 'boku kai', 34, w - 42, 168, down=True, gap=-.06), RED)
    return p.image()


def couplet(text):
    def draw(size):
        """One half of a pair of lines, brushed down a long paper scroll."""
        from art_kit import Pen, letters, random
        w, h = size
        p = Pen(w, h)
        r = random.Random(len(text) * 7 + ord(text[0]))
        p.rect(0, 0, w, h, '#7d6a4a')
        p.rect(0, 0, w, h, '#8c7a58', 1, ('lin', [(0, 0), (w, 0)], ['#7a6a4c', '#96835f']))
        for y in (0, h - 36):                    # silk above and below
            p.rect(0, y, w, y + 36, '#3f5a50')
            for i in range(9):
                p.dot(w * (i + .5) / 9, y + 18, 3, '#6a8a78', .8)
        p.rect(8, 40, w - 8, h - 40, PAPER, 1, ('lin', [(0, 40), (0, h - 40)], ['#efe2c4', '#e8d8b4']))
        for _ in range(120):
            p.dot(r.uniform(9, w - 9), r.uniform(42, h - 42), r.uniform(.3, .9), '#b59a68', .5)
        for i, c in enumerate(text):
            p.fill(letters(c, 'boku kai', 33 * r.uniform(.96, 1.06), w / 2 + r.uniform(-1, 1), 44 + 33.6 * i + 30), INK)
        return p.image()
    return draw


def hills(size):
    """Hills over a river in ink: mist between the ridges, pines, a pavilion, one boat."""
    from art_kit import Pen, letters, math, random, skia, spline
    import numpy as np
    w, h = size
    p = Pen(w, h, '#ece0c4')
    r = random.Random(21)
    p.dot(w * .72, h * .2, 17, '#cf4a30', .8)

    def ridge(base, amp, col, a, seed, rough=.6, foot=60):
        q = random.Random(seed)
        ph = [(q.uniform(0, 6.3), q.uniform(.7, 1.3)) for _ in range(8)]
        f = lambda x: base - amp * abs(sum(math.sin(x / w * 6.283 * (.7 * (i + 1) ** 1.3) * k + b) * rough ** i for i, (b, k) in enumerate(ph))) ** 1.15
        P = [(x, f(x)) for x in range(0, w + 1, 4)]
        g = ('lin', [(0, base - amp * 1.6), (0, base + foot)], [(col, a), (col, 0.0)])
        path = skia.Path().moveTo(0, base + foot)
        for x, y in P:
            path.lineTo(x, y)
        path.lineTo(w, base + foot).close()
        p.fill(path, col, 1, g)
        p.line(spline(P), 1.1, col, min(1, a * 1.2))
        for x, y in P[::3]:                      # strokes that model the rock
            if q.random() < .8:
                L = q.uniform(8, 30)
                p.swell(spline([(x, y + 1), (x + q.uniform(-5, 5), y + L * .5), (x + q.uniform(-11, 11), y + L)]), 1.8, .3, col, a * .55, n=8)
        return f
    ridge(h * .42, 44, '#8a9698', .5, 4)
    ridge(h * .56, 56, '#5d6c70', .62, 9)
    f = ridge(h * .74, 60, '#2f3a3c', .8, 14)
    g = ridge(h * .92, 26, '#1f2626', .92, 31, foot=40)

    def pine(x, y, k):
        lean = r.uniform(-7, 7)
        p.swell(spline([(x, y), (x + lean * .4, y - 16 * k), (x + lean, y - 34 * k)]), 3.4 * k, 1.4 * k, INK, .92, n=10)
        for i in range(5):
            a, b = x + lean * (.4 + .15 * i) + r.uniform(-12, 12) * k, y - (15 + 5.2 * i) * k
            for j in range(13):
                t = -math.pi * (j + .5) / 13
                p.line(skia.Path().moveTo(a, b).lineTo(a + 8.5 * k * math.cos(t), b + 4.4 * k * math.sin(t)), .9, '#1c2a22', .85)
    for x in (52, 74, 96, 400, 424, 470, 508):
        pine(x, (f if x > 300 else g)(x) + 5, r.uniform(.8, 1.15))
    x, y = 214, g(214) + 4                       # the pavilion
    for k in (-14, -5, 5, 14):
        p.rect(x + k - 1, y - 17, x + k + 1, y, INK)
    p.fill(skia.Path().moveTo(x - 25, y - 15).quadTo(x - 9, y - 21, x, y - 35).quadTo(x + 9, y - 21, x + 25, y - 15).quadTo(x, y - 20, x - 25, y - 15), INK)
    x, y = 318, h * .80                          # the boat
    p.fill(skia.Path().moveTo(x - 24, y - 3).quadTo(x, y + 9, x + 26, y - 5).quadTo(x, y + 2, x - 24, y - 3), INK)
    p.line(skia.Path().moveTo(x - 8, y).quadTo(x - 1, y - 12, x + 8, y - 1), 2, INK)
    p.dot(x + 14, y - 11, 2, INK)
    p.fill(skia.Path().moveTo(x + 9, y - 1).lineTo(x + 14, y - 10).lineTo(x + 19, y - 2).close(), INK)
    for i in range(9):
        q = h * (.80 + .02 * i)
        a = r.uniform(230, 420)
        p.line(skia.Path().moveTo(a, q).lineTo(a + r.uniform(20, 60), q + r.uniform(-.6, .6)), .8, '#3a4646', .45)
    p.fill(letters('山高水長', 'boku kai', 21, w - 26, 26, down=True, gap=.02), INK)
    p.rect(w - 34, 118, w - 18, 134, RED, r=2)
    p.fill(letters('閒', 'kai', 13, w - 26, 130.6), PAPER)
    return p.image()


def poster(size):
    """A travel poster: a junk under full sail in front of the Peak."""
    from art_kit import Pen, letters, math, poly, skia, spline
    w, h = size
    p = Pen(w, h, '#f1d9a4')
    p.rect(0, 0, w, h * .7, '#f1d9a4', 1, ('lin', [(0, 0), (0, h * .62)], ['#e9a45c', '#f6e0ac']))
    p.dot(w * .70, h * .31, 34, '#fbf0c8', .9)
    p.fill(skia.Path().moveTo(0, h * .60).cubicTo(30, h * .50, 50, h * .36, 86, h * .33).cubicTo(112, h * .34, 126, h * .45, 160, h * .47).cubicTo(192, h * .49, 206, h * .55, w, h * .57).lineTo(w, h * .7).lineTo(0, h * .7), '#4f7f7a')
    p.fill(skia.Path().moveTo(0, h * .66).cubicTo(40, h * .58, 70, h * .54, 120, h * .60).cubicTo(160, h * .63, 200, h * .60, w, h * .63).lineTo(w, h * .7).lineTo(0, h * .7), '#2f5f62')
    p.rect(0, h * .655, w, h * .84, '#1f7a86', 1, ('lin', [(0, h * .65), (0, h * .84)], ['#5aa8a4', '#17586c']))
    for i in range(15):
        y = h * (.67 + .011 * i)
        for k in range(3):
            x = (i * 53 + k * 91) % w
            p.line(skia.Path().moveTo(x, y).lineTo(x + 18 + i, y), 1.3, '#d8ecd8', .5)
    x, y = w * .47, h * .72
    p.fill(skia.Path().moveTo(x - 62, y - 14).quadTo(x - 50, y + 12, x - 22, y + 14).lineTo(x + 40, y + 14).quadTo(x + 60, y + 8, x + 66, y - 24).lineTo(x + 44, y - 6).lineTo(x - 40, y - 4).close(), '#5e2c18')
    p.line(skia.Path().moveTo(x - 60, y - 9).quadTo(x, y + 5, x + 62, y - 15), 2, '#e9b45a')
    for mx, top, wide, c in ((x - 34, 96, 40, '#c93a22'), (x + 6, 138, 62, '#d9482a'), (x + 48, 88, 34, '#b8301c')):
        q = poly([(mx - wide * .42, y - 12), (mx - wide * .30, y - top * .72), (mx + wide * .16, y - top), (mx + wide * .62, y - top * .62), (mx + wide * .58, y - 12)])
        p.fill(q, c)
        for i in range(1, 7):
            t = i / 7
            p.line(skia.Path().moveTo(mx - wide * (.42 - .1 * t), y - 12 - top * .62 * t).lineTo(mx + wide * (.58 + .03 * t), y - 12 - top * .52 * t), 1.4, '#6e1a10')
        p.line(q, 1.6, '#6e1a10')
        p.line(skia.Path().moveTo(mx, y - 4).lineTo(mx + 2, y - top - 8), 2.6, '#3a1c10')
    p.rect(0, h * .84, w, h, '#a8261a')
    p.fill(letters('HONG KONG', 'limelight', 29, w / 2, h * .925), '#f8e6b4')
    p.fill(letters('香港', 'songblack', 17, w / 2, h * .982, gap=.6), '#f8e6b4')
    p.line(skia.Path().addRect(skia.Rect(5, 5, w - 5, h - 5)), 2, '#7a1c12')
    return p.image()


def clock(size):
    from art_kit import Pen, letters, math, skia, TAU
    w, h = size
    p = Pen(w, h)
    c = w / 2
    p.dot(c, c, c - 1, '#f6eed8', 1, ('rad', [(c, c), c], ['#fbf6e6', '#e6d9b8']))
    p.line(skia.Path().addCircle(c, c, c * .90), 1.2, INK)
    p.line(skia.Path().addCircle(c, c, c * .82), .8, INK)
    for i in range(60):
        t = TAU * i / 60
        a, b = (.82, .90) if i % 5 else (.76, .90)
        p.line(skia.Path().moveTo(c + c * a * math.cos(t), c + c * a * math.sin(t)).lineTo(c + c * b * math.cos(t), c + c * b * math.sin(t)), 1 if i % 5 else 2.8, INK, cap='butt')
    for i in range(1, 13):
        t = TAU * i / 12 - math.pi / 2
        p.fill(letters(str(i), 'playfair', 25, c + c * .62 * math.cos(t), c + c * .62 * math.sin(t) + 8.4), INK)
    p.fill(letters('得閒茶樓', 'kai', 11, c, c + 31, gap=.1), RED)
    for a, L, wd in ((TAU * (10 + 8 / 60) / 12, .46, 6.2), (TAU * 8 / 60, .74, 4.2)):
        t = a - math.pi / 2
        p.swell(skia.Path().moveTo(c - c * .12 * math.cos(t), c - c * .12 * math.sin(t)).lineTo(c + c * L * math.cos(t), c + c * L * math.sin(t)), wd, 1.4, INK, n=12)
    p.dot(c, c, 5, INK)
    p.dot(c, c, 2, GOLD2)
    return p.image()


def door(size):
    """The glass of a door leaf, etched: a lidded cup whose steam curls up between bamboo, in a frame with stepped corners."""
    from art_kit import Pen, math, poly, skia, spline, TAU
    w, h = size
    clear, deep, frost = '#8fb3a0', '#4c7362', '#e9f4e8'
    p = Pen(w, h, clear)
    p.rect(0, 0, w, h, clear, 1, ('lin', [(0, 0), (w * .3, h)], ['#a5c7b3', '#7da391']))

    def stepped(d, s):
        """A frame `d` in from the edge, its corners stepped in twice by `s`."""
        out = []
        for cx, cy, kx, ky in ((d, d, 1, 1), (w - d, d, -1, 1), (w - d, h - d, -1, -1), (d, h - d, 1, -1)):
            q = [(cx, cy + 2 * s * ky), (cx + s * kx, cy + 2 * s * ky), (cx + s * kx, cy + s * ky), (cx + 2 * s * kx, cy + s * ky), (cx + 2 * s * kx, cy)]
            out += q if kx == ky else q[::-1]
        return poly(out)
    p.line(stepped(13, 13), 9, frost, .94, cap='butt')
    p.line(stepped(24, 13), 1.6, frost, .9, cap='butt')
    c, m, R = w / 2, h / 2, 108
    with p.clip(stepped(24, 13)):                # a net of fine lines behind, a dot in every mesh
        n = 17.0
        for i in range(-22, 44):
            for k in (-1, 1):
                p.line(skia.Path().moveTo(c + i * n - k * h, m - h).lineTo(c + i * n + k * h, m + h), .8, frost, .5)
        for i in range(-20, 21):
            for j in range(-22, 23):
                if (i + j) % 2:
                    p.dot(c + i * n / 2, m + j * n / 2, 1.5, frost, .75)
    p.dot(c, m, R, frost)
    p.line(skia.Path().addCircle(c, m, R - 6), 1.6, deep, .8)
    p.line(skia.Path().addCircle(c, m, R + 6), 1.6, frost, .95)
    # bamboo up both sides of the round
    with p.clip(skia.Path().addCircle(c, m, R - 7)):
        for k in (-1, 1):
            x = c + k * 74
            p.swell(spline([(x + k * 4, m + 92), (x, m + 10), (x - k * 5, m - 92)]), 5.4, 3.4, deep, .85)
            for y in (m + 62, m + 26, m - 10, m - 44):
                p.line(skia.Path().moveTo(x - 6, y).lineTo(x + 6, y), 2.2, frost)
            for y, a, L in ((m + 58, 2.5, 26), (m + 24, .7, 30), (m + 22, 2.4, 34), (m - 12, .5, 26), (m - 12, 2.2, 36), (m - 14, 1.6, 28), (m - 46, 2.6, 32), (m - 47, .9, 24), (m - 48, 1.9, 30)):
                p.leaf(x, y, a if k > 0 else math.pi - a, L, L * .30, deep, .12 * k, None, False)
    # the cup, its saucer and lid
    y = m + 44
    cup = skia.Path().moveTo(c - 40, y - 34).cubicTo(c - 38, y - 6, c - 24, y + 10, c - 15, y + 14).lineTo(c + 15, y + 14).cubicTo(c + 24, y + 10, c + 38, y - 6, c + 40, y - 34).close()
    p.fill(cup, deep)
    p.fill(skia.Path().moveTo(c - 50, y + 16).quadTo(c, y + 21, c + 50, y + 16).quadTo(c + 38, y + 29, c, y + 30).quadTo(c - 38, y + 29, c - 50, y + 16), deep)
    p.fill(skia.Path().moveTo(c - 34, y - 38).quadTo(c - 28, y - 53, c, y - 55).quadTo(c + 28, y - 53, c + 34, y - 38).close(), deep)
    p.fill(skia.Path().addRoundRect(skia.Rect(c - 9, y - 63, c + 9, y - 54), 3, 3), deep)
    p.rosette(c, y - 10, 15, frost, deep, 6, deep, rings=1)
    for k in (-1, 1):
        p.leaf(c + k * 15, y - 9, 0 if k > 0 else math.pi, 15, 6, frost, .1, None, False)
    # and the steam, in the curls of a painted cloud
    for x, top, k in ((c - 21, m - 54, -1), (c + 21, m - 54, 1), (c, m - 74, 1)):
        a = y - 69
        p.swell(spline([(x, a), (x + 6, (a * 3 + top) / 4), (x - 5, (a + top) / 2), (x + 5, (a + top * 3) / 4), (x + 1 * k, top + 5), (x + 8 * k, top), (x + 13 * k, top + 6), (x + 8 * k, top + 11)]), 1.8, 2.4, deep, .92, mid=4.4)
    for i in range(24):                          # beads round the rim
        t = TAU * i / 24
        p.dot(c + (R + 13) * math.cos(t), m + (R + 13) * math.sin(t), 2.5, frost)
    return p.image()


def tile(size):
    """A tile with a peony raised in the glaze, for the row along the top of the dado."""
    from art_kit import Pen, math, skia
    w, h = size
    p = Pen(w, h, '#e9e2c6')
    p.rect(0, 0, w, h, '#e9e2c6', 1, ('rad', [(w / 2, h / 2), w * .72], ['#f3ecd2', '#d9d0ac']))
    p.line(skia.Path().addRect(skia.Rect(7, 7, w - 7, h - 7)), 5, '#2f7a5a')
    c = w / 2
    for i in range(4):
        a = math.pi / 4 + i * math.pi / 2
        for s in (-.34, .34):
            p.leaf(c + 30 * math.cos(a), c + 30 * math.sin(a), a + s, 46, 21, '#3f8a62', .22 * (1 if s > 0 else -1), '#1d5a40')
    for ring, (n, k, wide) in enumerate(((8, 50, 38), (8, 37, 27), (6, 24, 20))):
        for i in range(n):
            p.petal(c, c, math.tau * (i + .5 * ring) / n, 5, k, wide, ('#d6637c', '#e58b9c', '#f3bcc2')[ring], '#8e2f4a', .62, .06, 1.4, .72, 1.3)
    p.dot(c, c, 7, '#e8b840')
    return p.image()


def paper(size):
    """The morning paper."""
    from art_kit import Pen, letters, random
    w, h = size
    p = Pen(w, h, '#e6dfcc')
    r = random.Random(5)
    p.rect(8, 8, 32, 74, RED)
    p.fill(letters('早報', 'songblack', 21, 20, 12, down=True, gap=.12), '#f6efdc')
    p.fill(letters('維港今晨晴朗', 'songblack', 17.5, 92, 28), INK)
    p.rect(40, 36, w - 8, 88, '#8d8a80')
    p.fill(__import__('art_kit').poly([(40, 88), (40, 66), (62, 58), (84, 48), (104, 60), (w - 8, 66), (w - 8, 88)]), '#4a4a48')
    for i in range(20):
        x = w - 14 - i * 6.8
        for j in range(15):
            if r.random() < .93 and not (j < 1 and i > 14):
                y = 95 + j * 6.6
                p.rect(x - 2.2, y, x + 2.2, y + 4.4, '#3c3a36', r.uniform(.55, .85))
    for y in (92, 143):
        p.rect(8, y, w - 8, y + .7, INK)
    return p.image()


def card(size):
    """The card on which each basket is stamped."""
    from art_kit import Pen, letters, random, skia
    w, h = size
    p = Pen(w, h, '#fbf3dd')
    r = random.Random(6)
    p.fill(letters('點心紙', 'kai', 17, w / 2, 20, gap=.1), RED)
    for i in range(7):
        y = 30 + i * 16.4
        p.line(skia.Path().addRect(skia.Rect(6, y, w - 6, y + 16.4)), .9, '#aa3333')
        for x in (42, 60, 78):
            p.line(skia.Path().moveTo(x, y).lineTo(x, y + 16.4), .7, '#aa3333')
        p.fill(letters(('小點', '中點', '大點', '特點', '頂點', '粉麵', '甜品')[i], 'kai', 13.5, 24, y + 13), INK)
        for x in (51, 69):
            if r.random() < .5:
                p.dot(x, y + 8.4, 5, '#c22a20', .75)
    return p.image()


# ------------------------------------------------------------ the street

def sign(key):
    def draw(size):
        """A shop's upright board, painted on both sides."""
        from art_kit import Pen, letters, skia, tone
        w, h = size
        words, ground, ink, latin = SIGNS[key]
        p = Pen(w, h, ground)
        p.rect(0, 0, w, h, ground, 1, ('lin', [(0, 0), (0, h)], [tone(ground, 1.12), tone(ground, .84)]))
        p.line(skia.Path().addRect(skia.Rect(4, 4, w - 4, h - 4)), 4, ink)
        p.line(skia.Path().addRect(skia.Rect(10, 10, w - 10, h - 10)), 1.2, ink, .8)
        room = h - 30 - (22 if latin else 0)
        n = len(words)
        s = min(w * .80, room / n * .96)
        gap = max(0.0, (room / n - s) / s * .7)
        top = 14 + (room - n * s * (1 + gap) + gap * s) / 2
        font = 'songblack' if key in ('gold', 'tea', 'books', 'seafood') else 'heiblack'
        p.fill(letters(words, font, s, w / 2, top, down=True, gap=gap), ink)
        if latin:
            f = min(15, 74 / (len(latin) * .47))
            p.fill(letters(latin, 'bebas', f + 3, w / 2, h - 18), ink)
        # a season of rain
        for i in range(7):
            x = (i * 37 + ord(words[0])) % w
            p.rect(x, h * .02, x + 3 + i % 4, h * (.35 + .07 * i), '#3a2a1c', .10, blur=2)
        return p.image()
    return draw


def long_sign(words, ground, ink, latin):
    def draw(size):
        from art_kit import Pen, letters, skia, tone
        w, h = size
        p = Pen(w, h, ground)
        p.rect(0, 0, w, h, ground, 1, ('lin', [(0, 0), (0, h)], [tone(ground, 1.1), tone(ground, .86)]))
        p.line(skia.Path().addRect(skia.Rect(5, 5, w - 5, h - 5)), 5, ink)
        p.fill(letters(words, 'heiblack', 62, w / 2, 70, gap=.10), ink)
        p.fill(letters(latin, 'bebas', 20, w / 2, h - 13, gap=.16), ink)
        return p.image()
    return draw


def window(kind):
    def draw(size):
        """One bay of an old tenement: steel casements or louvred doors, and what people keep in them."""
        from art_kit import Pen, blend, math, random, skia, spline, tone
        w, h = size
        r = random.Random(60 + kind)
        frame = ('#2f6a55', '#3c7a66', '#7a4a30', '#e4dcc6')[kind]
        p = Pen(w, h, tone(frame, .55))
        x0, x1, y0, y1 = 10, w - 10, 10, h - 8

        def glass(a, b, c, d, inside):
            p.rect(a, b, c, d, '#22343c', 1, ('lin', [(a, b), (c, d)], ['#8fb0b8', '#2c4048', '#50707a']))
            if inside == 'curtain':
                for i in range(max(2, round((c - a) / 7))):
                    x = a + i * 7
                    p.rect(x, b, min(c, x + 6.4), d, blend('#e8d6b0', '#c8b088', (i % 3) / 2), .84)
            elif inside == 'half':
                p.rect(a, b, c, b + (d - b) * .45, '#d8e2d0', .8)
            elif inside == 'lamp':
                p.rect(a, b, c, d, '#ffd08a', .55, ('rad', [((a + c) / 2, b), (d - b)], [('#ffe2a8', .95), ('#c07a34', .25)]))
            p.fill(skia.Path().moveTo(a, d).lineTo(a + (c - a) * .55, b).lineTo(a + (c - a) * .8, b).lineTo(a + (c - a) * .2, d).close(), '#ffffff', .12)

        def casement(cols, rows, top, insides):
            cw, ch = (x1 - x0) / cols, (y1 - y0 - top) / rows
            for i in range(cols):
                what = insides[i % len(insides)]
                for j in range(rows):
                    a, b = x0 + i * cw + 3.4, y0 + top + j * ch + 2.2
                    glass(a, b, a + cw - 6.8, b + ch - 4.4, what)
            if top:
                for i in range(cols):
                    a = x0 + i * cw + 3.4
                    glass(a, y0 + 3, a + cw - 6.8, y0 + top - 5, 'half')
        if kind == 0:                             # steel casements over a flowered grille
            casement(4, 3, 40, ('curtain', None, 'curtain', 'half'))
        elif kind == 1:                           # louvred shutters, two folded back
            for i, (a, b) in enumerate(((x0, x0 + 50), (x0 + 53, x0 + 105), (x0 + 107, x0 + 159), (x0 + 162, x1))):
                if i in (1, 2):
                    glass(a, y0, b, y1, 'lamp' if i == 1 else 'curtain')
                    p.rect(a, (y0 + y1) / 2 - 2, b, (y0 + y1) / 2 + 2, frame)
                    continue
                p.rect(a, y0, b, y1, frame)
                for y in range(round(y0) + 7, round(y1) - 7, 6):
                    if abs(y - (y0 + y1) / 2) > 8:
                        p.rect(a + 6, y, b - 6, y + 3.4, tone(frame, 1.25))
                        p.rect(a + 6, y + 3.4, b - 6, y + 5.4, tone(frame, .55))
        elif kind == 2:                           # a pair of doors with a fanlight
            c = (x0 + x1) / 2
            p.rect(0, 0, w, h, '#d9c6a0')
            q = skia.Path().moveTo(x0 + 22, y1 + 8).lineTo(x0 + 22, 78).cubicTo(x0 + 24, 22, x1 - 24, 22, x1 - 22, 78).lineTo(x1 - 22, y1 + 8).close()
            p.fill(q, tone(frame, .5))
            with p.clip(q):
                for i in range(6):
                    a0, a1 = math.pi * (1 + i / 6), math.pi * (1 + (i + 1) / 6)
                    p.fill(skia.Path().moveTo(c, 80).lineTo(c + 90 * math.cos(a0 + .05), 80 + 90 * math.sin(a0 + .05)).lineTo(c + 90 * math.cos(a1 - .05), 80 + 90 * math.sin(a1 - .05)).close(), ('#d8a23a', '#4f8f7a', '#b8482c')[i % 3], .92)
                for s in (-1, 1):
                    a, b = sorted((c + s * 3, c + s * 74))
                    p.rect(a, 86, b, h, frame)
                    for j in range(3):
                        glass(a + 8, 94 + j * 34, b - 8, 122 + j * 34, 'curtain')
                    p.rect(a + 8, 200, b - 8, h - 6, tone(frame, .7))
            p.line(q, 5, '#f0e4c8')
        else:                                     # a balcony closed in with whatever glass there was
            casement(5, 2, 0, ('curtain', 'half', None, 'curtain', 'lamp'))
            p.rect(x0, y1 - 62, x1, y1, '#a9c0b0', 1, ('lin', [(0, y1 - 62), (0, y1)], ['#b9cdbc', '#7f9a8c']))
            for i in range(26):
                p.rect(x0 + i * 8.3, y1 - 62, x0 + i * 8.3 + 2, y1, '#6f8a7c', .6)
        for x in ([x0, x1] if kind != 2 else []):
            p.rect(x - 4, 0, x + 4, h, frame)
        if kind in (0, 3):                        # an air conditioner, and its drip
            a, b = (x1 - 66, y1 - 118) if kind == 0 else (x0 + 8, y0 + 4)
            p.rect(a, b, a + 56, b + 38, '#cfcab8', 1, ('lin', [(0, b), (0, b + 38)], ['#e4dfcc', '#a09a86']), r=2)
            for i in range(7):
                p.rect(a + 5, b + 6 + i * 4, a + 34, b + 7.8 + i * 4, '#6f6a5c')
            p.dot(a + 45, b + 19, 7, '#8c8672')
        p.rect(0, h - 9, w, h, '#cbb894')
        if kind in (0, 1):
            for i in range(5):                     # flower pots along the sill
                x = 30 + i * 44 + r.uniform(-6, 6)
                p.fill(skia.Path().moveTo(x - 8, h - 24).lineTo(x + 8, h - 24).lineTo(x + 6, h - 8).lineTo(x - 6, h - 8).close(), '#b8623c')
                for k in range(9):
                    a = -math.pi * (k + .5) / 9
                    p.swell(spline([(x, h - 24), (x + 9 * math.cos(a), h - 33 + 8 * math.sin(a)), (x + 17 * math.cos(a), h - 30 + 15 * math.sin(a))]), 3.4, .6, ('#3f7a3c', '#5c9448', '#2f6438')[k % 3], n=8)
                if i % 2:
                    for k in range(5):
                        p.dot(x + r.uniform(-11, 11), h - 38 + r.uniform(-8, 6), 2.6, ('#e0405a', '#f2b92e')[i // 2 % 2])
        return p.image()
    return draw


def front(size):
    """A whole tenement front from afar, for the houses down the lane: a wall to be stained, its windows and stains."""
    from art_kit import Pen, blend, random, tone
    w, h = size
    p = Pen(w, h, '#efe6d4')
    r = random.Random(77)
    rows, cols = 6, 4
    ch, cw = h / rows, w / cols
    for j in range(rows):
        y = j * ch
        p.rect(0, y + ch - 7, w, y + ch, '#cfc2a8')
        p.rect(0, y + ch, w, y + ch + 3, '#8f836c', .8)
        for i in range(cols):
            x = i * cw
            a, b, c, d = x + 9, y + 14, x + cw - 9, y + ch - 14
            f = ('#2f6a55', '#5a7f86', '#7a4a30', '#8d8a80')[(i + j * 3 + 1) % 4]
            p.rect(a - 2, b - 2, c + 2, d + 2, tone(f, .8))
            for k in range(3):
                u = a + (c - a) * k / 3
                kind = r.random()
                p.rect(u + 1.4, b, u + (c - a) / 3 - 1.4, d, '#30444c' if kind < .55 else ('#d9cba4' if kind < .85 else '#f0c274'), 1, ('lin', [(0, b), (0, d)], ['#7f9ca4', '#2a3c44']) if kind < .55 else None)
            p.rect(a, (b + d) / 2 - 1, c, (b + d) / 2 + 1, f)
            if r.random() < .45:
                p.rect(c - 20, d - 15, c + 1, d - 1, '#d4cebb')
                p.rect(c - 18, d - 12, c - 7, d - 4, '#837d6c')
            if r.random() < .35:
                for k in range(5):
                    p.rect(a + 2 + k * 9, d - 3, a + 9 + k * 9, d + r.uniform(8, 13), ('#d8483a', '#e9e4d6', '#3f78a8', '#e6b23c', '#7aa06a')[r.randrange(5)])
            if r.random() < .3:
                p.rect(a - 5, b - 8, c + 5, b, ('#3f7a64', '#b84a34', '#e0d3b0')[r.randrange(3)])
        for _ in range(3):
            x = r.uniform(0, w)
            p.rect(x, y + ch, x + r.uniform(2, 6), y + ch + r.uniform(14, 40), '#6d6048', .14, blur=2)
    return p.image()


def tram(size):
    """The side of a double-decked tram, green and cream."""
    from art_kit import Pen, letters, random, skia, tone
    w, h = size
    p = Pen(w, h)
    r = random.Random(12)
    body = skia.Path().addRRect(skia.RRect.MakeRectXY(skia.Rect(3, 9, w - 3, h - 24), 13, 13))
    p.fill(body, TRAM, 1, ('lin', [(0, 9), (0, h - 24)], [tone(TRAM, 1.35), TRAM, tone(TRAM, .75)], [0, .3, 1]))
    p.rect(14, 3, w - 14, 13, '#8f9a8c', r=5)
    for y0, y1 in ((32, 96), (164, 232)):          # the two decks' windows
        p.rect(12, y0 - 7, w - 12, y1 + 7, CREAM)
        n = 9
        for i in range(n):
            a = 18 + i * (w - 36) / n
            b = a + (w - 36) / n - 7
            p.rect(a, y0, b, y1, '#26363c', 1, ('lin', [(a, y0), (b, y1)], ['#a8c4c8', '#33484f', '#5f7e86']))
            if y0 < 100 or i not in (0, 8):
                if r.random() < .75:                # someone on the way to work
                    x = (a + b) / 2 + r.uniform(-8, 8)
                    c = ('#2a2422', '#3a2a22', '#4a3f3a')[r.randrange(3)]
                    p.dot(x, y1 - 25, 8.6, ('#c99a78', '#b98864', '#d8ac88')[r.randrange(3)])
                    p.fill(skia.Path().addArc(skia.Rect(x - 9.4, y1 - 36, x + 9.4, y1 - 16), 180, 180), c)
                    p.fill(skia.Path().moveTo(x - 17, y1).cubicTo(x - 15, y1 - 17, x + 15, y1 - 17, x + 17, y1), ('#e8e2d4', '#5c7f9a', '#a8443a', '#d8b04a')[r.randrange(4)])
            p.rect(a, y0 + 14, b, y0 + 16.4, tone(TRAM, .8))
            p.fill(skia.Path().moveTo(a, y1).lineTo(a + 22, y0).lineTo(a + 31, y0).lineTo(a + 9, y1).close(), '#ffffff', .16)
    p.rect(12, 108, w - 12, 151, '#f3dfa8')        # the board between the decks
    p.fill(letters('香片  JASMINE TEA', 'heiblack', 26, w * .43, 139), '#a8231a')
    p.fill(letters('清香可口', 'heiblack', 20, w * .80, 137, gap=.1), TRAM)
    p.rect(18, 112, 66, 147, INK)
    p.fill(letters('28', 'bebas', 31, 42, 141), '#fff3d0')
    p.rect(14, h - 54, w - 14, h - 50, GOLD2)
    p.fill(letters('28', 'playfair', 24, w / 2, h - 31), '#f2d890')
    for x0, x1 in ((18, 74), (w - 74, w - 18)):    # the platforms at either end
        p.rect(x0, 164, x1, h - 27, '#1a2426')
        p.rect(x0 + 24, 164, x0 + 28, h - 27, '#d8b04a')
    p.rect(40, h - 24, w - 40, h - 8, '#20201e')
    for x in (150, 226, w - 226, w - 150):
        p.dot(x, h - 14, 13, '#2c2b29')
        p.dot(x, h - 14, 5, '#8a8478')
    return p.image()


def shops(size):
    """Shops at the foot of the houses, open for the morning."""
    from art_kit import Pen, letters, random, tone
    w, h = size
    p = Pen(w, h, '#2a221c')
    r = random.Random(9)
    n = 4
    cw = w / n
    for i in range(n):
        a = i * cw
        p.rect(a + 6, 34, a + cw - 6, h, '#3a2c20', 1, ('lin', [(0, 34), (0, h)], ['#8a6a40', '#3a2c20']))
        for _ in range(3):
            x = a + r.uniform(18, cw - 18)
            p.dot(x, 48, 5, '#ffe6ae')
            p.dot(x, 48, 15, '#ffcf80', .35, blur=5)
        ground, ink, words = (('#b8281c', '#f6dc94', '海味雜貨'), ('#1f5a44', '#f6e6b8', '生果鮮花'), ('#f0dca8', '#a8231a', '燒臘飯店'), ('#214a86', '#ffffff', '布疋洋服'))[i]
        p.rect(a + 2, 4, a + cw - 2, 34, ground)
        p.fill(letters(words, 'heiblack', 22, a + cw / 2, 27, gap=.12), ink)
        for row in range(3):
            y = 96 + row * 28
            p.rect(a + 9, y + 14, a + cw - 9, y + 19, '#7a5634')
            for k in range(11):
                x = a + 13 + k * (cw - 26) / 11
                c = (('#c89a4a', '#8a5a2c', '#e0c48a'), ('#e0622c', '#e8b02e', '#6a9a3c'), ('#b8421e', '#8e2c14', '#d8803a'), ('#4a78a8', '#c8506a', '#e4dcc4'))[i][(k + row) % 3]
                p.dot(x + 4, y + 9, 5.6, c)
                p.dot(x + 2.6, y + 7, 1.8, tone(c, 1.8), .8)
        if i == 2:
            for k in range(7):                    # ducks in the window
                x = a + 20 + k * 15
                p.fill(__import__('art_kit').spline([(x, 56), (x + 6, 66), (x + 5, 84), (x, 90), (x - 5, 84), (x - 6, 66)], True), '#a8481c')
        p.rect(a - 2, 0, a + 4, h, '#cdbb98')
    return p.image()


def rail(size):
    """An iron balcony rail: scrolls between two bars."""
    from art_kit import Pen, math, skia
    w, h = size
    p = Pen(w, h)
    c = '#2a2f2c'
    for y in (4, 15, h - 14, h - 4):
        p.rect(0, y - 2, w, y + 2, c)
    n = 4
    s = w / n
    for i in range(n):
        x = i * s
        p.rect(x - 1.8, 4, x + 1.8, h - 4, c)
        m = x + s / 2
        for q in (-1, 1):
            for v in (-1, 1):
                pts = skia.Path()
                for k in range(26):
                    t = k / 25
                    a = 5.2 * t
                    R = 13.5 * (1 - .8 * t)
                    pt = (m + q * (13.5 + 1.5 - R * math.cos(a)), h / 2 + v * (R * math.sin(a) * 1.08 + 2))
                    pts.moveTo(*pt) if k == 0 else pts.lineTo(*pt)
                p.line(pts, 2.6, c)
        p.dot(m, h / 2, 3.6, GOLD2)
        p.rect(m - 1.3, 15, m + 1.3, h - 14, c)
    p.rect(w - 1.8, 4, w, h - 4, c)
    return p.image()


def laundry(size):
    """The morning's washing on a bamboo pole."""
    from art_kit import Pen, blend, random, skia, tone
    w, h = size
    p = Pen(w, h)
    r = random.Random(4)
    x = 14
    for i, (kind, c) in enumerate((('shirt', '#eae6da'), ('towel', '#d8563e'), ('shirt', '#4a80a8'), ('trousers', '#3a4a5c'), ('towel', '#e8c04a'), ('shirt', '#d8909a'), ('towel', '#5f9a7c'))):
        sway = r.uniform(-3, 3)
        if kind == 'shirt':
            q = skia.Path().moveTo(x, 16).lineTo(x + 52, 16).lineTo(x + 60, 46).lineTo(x + 47, 50).lineTo(x + 45, 36).lineTo(x + 45 + sway, 104).lineTo(x + 7 + sway, 104).lineTo(x + 7, 36).lineTo(x + 5, 50).lineTo(x - 8, 46).close()
            wd = 52
        elif kind == 'towel':
            q = skia.Path().moveTo(x, 13).lineTo(x + 34, 13).lineTo(x + 34 + sway, 92).lineTo(x + sway, 92).close()
            wd = 34
        else:
            q = skia.Path().moveTo(x, 14).lineTo(x + 36, 14).lineTo(x + 38 + sway, 122).lineTo(x + 23 + sway, 122).lineTo(x + 18, 50).lineTo(x + 13 + sway, 122).lineTo(x - 2 + sway, 122).close()
            wd = 36
        p.fill(q, c, 1, ('lin', [(x, 0), (x + wd, 0)], [tone(c, 1.15), c, tone(c, .78), tone(c, 1.05)]))
        for k in range(3):
            u = x + wd * (.25 + .25 * k)
            p.line(skia.Path().moveTo(u, 20).quadTo(u + 3, 55, u + sway, 88), 1.6, tone(c, .72), .5)
        p.line(q, .9, tone(c, .6), .8)
        x += wd + r.uniform(5, 11)
    p.rect(0, 9, w, 14.5, '#b89a58', 1, ('lin', [(0, 9), (0, 15)], ['#e0c684', '#8a6c34']))
    for k in range(7):
        p.rect(20 + k * 52, 8.4, 22 + k * 52, 15.2, '#7a5c2a')
    return p.image()


def pots(size):
    """Plants in glazed pots and biscuit tins."""
    from art_kit import Pen, math, random, spline, tone, poly
    w, h = size
    p = Pen(w, h)
    r = random.Random(17)
    for i, x in enumerate((28, 82, 134, 186, 240, 298)):
        c = ('#b8623c', '#2f6f8a', '#c23a2c', '#b8623c', '#3f7a5a', '#a85a34')[i]
        tall = (34, 30, 28, 38, 32, 36)[i]
        n = 15 if i % 3 != 2 else 11
        for k in range(n):
            a = -math.pi * (k + .5) / n + r.uniform(-.1, .1)
            L = (62 if i % 3 != 2 else 78) * (.55 + .45 * math.sin(-a)) * r.uniform(.85, 1.1)
            g = ('#3f7a3c', '#5c9448', '#2f6438', '#6fa452')[r.randrange(4)]
            if i % 3 == 2:                        # a spider of long blades
                p.swell(spline([(x, h - tall), (x + L * .5 * math.cos(a), h - tall + L * .72 * math.sin(a)), (x + L * .85 * math.cos(a), h - tall + L * .55 * math.sin(a))]), 5, .7, g, n=12)
            else:
                p.swell(spline([(x, h - tall), (x + L * .4 * math.cos(a), h - tall + L * .5 * math.sin(a)), (x + L * .6 * math.cos(a), h - tall + L * .9 * math.sin(a))]), 1.8, 1, '#4a6a34', n=8)
                for q in range(6):
                    t = .4 + .12 * q
                    p.leaf(x + L * .6 * t * math.cos(a), h - tall + L * .9 * t * math.sin(a), a + (.8 if q % 2 else -.8), 13, 8, g, .15, None, False)
                if i % 2 == 0:
                    p.rosette(x + L * .6 * math.cos(a), h - tall + L * .9 * math.sin(a), 5.6, ('#e2415c', '#f3a63a')[i // 2 % 2], '#8e2032', 6, rings=1)
        p.fill(poly([(x - 21, h - tall), (x + 21, h - tall), (x + 16, h - 1), (x - 16, h - 1)]), c, 1, ('lin', [(x - 20, 0), (x + 20, 0)], [tone(c, .75), tone(c, 1.35), tone(c, .65)]))
        p.rect(x - 23, h - tall - 5, x + 23, h - tall + 3, tone(c, 1.1), r=2)
    return p.image()


def leaves(size):
    """A bough of the banyan in the square, close leaves with the light through some of them."""
    from art_kit import Pen, math, random, spline
    w, h = size
    p = Pen(w, h)
    r = random.Random(23)
    twigs = []
    for i in range(9):
        a = -math.pi / 2 + (i - 4) * .36
        L = r.uniform(105, 138) * (1 if abs(i - 4) < 3 else .9)
        q = [(w / 2, h * .86), (w / 2 + L * .5 * math.cos(a), h * .86 + L * .62 * math.sin(a)), (w / 2 + L * 1.02 * math.cos(a), h * .86 + L * 1.35 * math.sin(a) + 16)]
        twigs.append(q)
        p.swell(spline(q), 4.5, 1, '#4a3a2a', n=12)
    L_ = []
    for q in twigs:
        for k in range(30):
            t = r.uniform(.18, 1.04)
            x = (1 - t) ** 2 * q[0][0] + 2 * t * (1 - t) * q[1][0] + t * t * q[2][0]
            y = (1 - t) ** 2 * q[0][1] + 2 * t * (1 - t) * q[1][1] + t * t * q[2][1]
            L_.append((x + r.uniform(-17, 17), y + r.uniform(-17, 17), r.uniform(0, 6.28)))
    r.shuffle(L_)
    for i, (x, y, a) in enumerate(L_):
        g = ('#234a28', '#2f5e30', '#3f7438', '#5f9440', '#8cb84c')[min(4, int(i / len(L_) * 5))]
        p.leaf(x, y, a, r.uniform(20, 28), 12, g, r.uniform(-.15, .15), None, True)
    return p.image()


def at_size(draw, w, h, dirt=0.0):
    """A picture drawn in its own measure of `w` by `h`, at whatever size the sheet has room for, with `dirt` on it."""
    def make(size):
        from art_kit import Pen
        was = Pen.__init__

        def scaled(self, a, b, bg=None, ss=2):
            was(self, a, b, bg, ss * size[0] / w)
            self.w, self.h = size
        Pen.__init__ = scaled
        try:
            im = draw((w, h))
        finally:
            Pen.__init__ = was
        return weathered(im, dirt) if dirt else im
    return make


def weathered(im, k, seed=3):
    """Years of sun, soot and rain over a wall or a board."""
    import numpy as np
    from PIL import Image
    from room_art import noise
    a = np.asarray(im).astype(np.float32)
    h, w = a.shape[:2]
    patch, speck, run = noise(w, h, 5, seed, 5), noise(w, h, 60, seed + 1, 3), noise(w, h, 40, seed + 2, 3, .5, .06)
    m = 1 - k * (np.clip((patch - .42) * 1.5, 0, 1) * .42 + np.clip((speck - .52) * 2.2, 0, 1) * .30 + np.clip((run - .5) * 1.7, 0, 1) * .40)
    a[..., :3] = a[..., :3] * (m[..., None] ** np.array([.86, 1.0, 1.12], np.float32))
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), 'RGBA')


PICS = dict(board=board, peony=peony, fish=fish, left=couplet('為名忙為利忙忙裡偷閒飲杯茶去'), right=couplet('勞心苦勞力苦苦中作樂拿壺酒來'), hills=hills, poster=poster, clock=clock, tile=tile, paper=paper, card=card, door=door,
            tram=at_size(tram, 640, 306, .22), shops=at_size(shops, 560, 190, .3), rail=rail, laundry=laundry, pots=pots, leaves=leaves, front=at_size(front, 300, 430, .55),
            school=long_sign('麻雀學校', '#1f6a4a', '#ffe9a8', 'MAHJONG SCHOOL'), house=long_sign('大酒樓', '#a8211a', '#ffe0a0', 'GRAND RESTAURANT'),
            **{f'win{i}': at_size(window(i), 232, 232, .5) for i in range(4)}, **{f'sign-{k}': at_size(sign(k), 96, 290, .4) for k in SIGNS}, **{f'dish{i}': dish(i) for i in range(12)}, **{f'tea{i}': tea(i) for i in range(6)})


PLAN = 512                                     # small tiles across the floor
CELL = 37.5 / PLAN                             # how wide one is


def plan(out):
    """The mosaic floor, one dot a tile: a green carpet of it under the table, a key fret round that and along the walls."""
    import numpy as np
    from PIL import Image
    ground, green, ox, ochre, sage, pale = (np.array([int(c[i:i + 2], 16) for i in (1, 3, 5)], np.uint8) for c in ('#bcae8c', '#28493c', '#74301f', '#b98a3e', '#5d7663', '#d3c8a8'))
    n = PLAN
    v = np.abs(np.arange(n) - (n - 1) / 2).astype(int)           # 0 at the middle, the same both ways
    u, w = np.meshgrid(v, v)
    far, near = np.maximum(u, w), np.minimum(u, w)
    a = np.empty((n, n, 3), np.uint8)
    a[:] = ground
    # the field: small flowers on the points of a net, a little green cross between them
    x, y = u % 16, w % 16
    d = np.abs(x - 8) + np.abs(y - 8)
    a[(d == 1) | (d == 2) & ((x == 8) | (y == 8))] = ox
    a[d == 0] = ochre
    a[(np.minimum(x, 16 - x) + np.minimum(y, 16 - y)) <= 1] = green
    # under the table: sage, with a closer net of pale lozenges
    inner = far < 106
    x, y = u % 12, w % 12
    d = np.abs(x - 6) + np.abs(y - 6)
    a[inner] = sage
    a[inner & (d == 6)] = green
    a[inner & (d <= 1)] = pale
    a[inner & (d == 0)] = ox
    key = np.array([[c == '#' for c in r] for r in ('#########.', '#.......#.', '#.#####.#.', '#.#...#.#.', '#.#.#.#.#.', '#.#.###.#.', '#.#.....#.', '#.#######.', '#.........')])
    key = np.kron(key, np.ones((2, 2), bool))

    def fret(at):
        """Spirals along a band that begins `at` tiles from the middle, a rosette where two sides meet."""
        band = (far >= at) & (far < at + 18)
        i, j = far - at, near
        on = np.zeros((n, n), bool)
        on[band] = key[17 - np.clip(i[band], 0, 17), (j[band] + 10) % 20]
        corner = band & (near >= at - 1)
        c = np.maximum(np.abs(far - at - 8.5), np.abs(near - at - 8.5))
        on[corner] = ((c < 9) & (c >= 7) | (c < 5) & (c >= 3))[corner]
        a[band] = pale
        a[on] = green
        a[corner & (c < 1.6)] = ox
        for k, col in ((at - 1, pale), (at - 2, pale), (at + 18, pale), (at + 19, pale), (at - 3, ox), (at - 4, ox), (at + 20, ox), (at + 21, ox)):
            a[far == k] = col
    fret(110)
    fret(230)
    a[far >= 252] = green
    Image.fromarray(a).save(f'{out}/hk-teahouse-plan.webp', 'WEBP', lossless=True, method=6)
    print('hk-teahouse-plan', a.shape, os.path.getsize(f'{out}/hk-teahouse-plan.webp') // 1024, 'KB')


SKY = (92.0, 62, -14.0, 33.0)                  # the picture of the city: how far off, how many degrees to each side, its foot and its top


def view(out, w=2048, h=512):
    """A clear morning over the city: the green Peak with houses along its slopes, and towers in the haze before it."""
    import numpy as np
    from PIL import Image
    from art_kit import Pen, blend, math, poly, random, tone
    from room_art import noise
    y = np.linspace(0, 1, h, dtype=np.float32)
    stops = [(0.0, (112, 168, 208)), (.30, (158, 199, 222)), (.52, (206, 224, 226)), (.66, (240, 232, 210)), (1, (246, 232, 204))]
    sky = np.stack([np.interp(y, [a for a, _ in stops], [c[k] for _, c in stops]) for k in range(3)], -1)[:, None].repeat(w, 1).astype(np.float32)
    x = np.linspace(-1, 1, w, dtype=np.float32)[None]
    glow = np.exp(-((x + .95) / .55) ** 2) * np.exp(-((y[:, None] - .45) / .4) ** 2)
    sky += glow[..., None] * np.array([34, 24, 2], np.float32)
    # fair-weather clouds: heaped above, flat below, lit from the left
    n1, n2 = noise(w, h, 7, 5, 6, .55, 2.6), noise(w, h, 26, 9, 5, .55, 2.0)
    d = np.clip((n1 * .72 + n2 * .28 - .505) / .11, 0, 1) * np.clip(1 - np.abs(y[:, None] - .30) / .30, 0, 1) ** .6
    lit = np.clip(.62 + (np.roll(d, 14, 1) - np.roll(d, -14, 1)) * -.5 + (np.roll(d, 9, 0) - np.roll(d, -9, 0)) * -.35, 0, 1)
    cloud = np.array([176, 194, 208], np.float32) + (np.array([255, 250, 240], np.float32) - np.array([176, 194, 208], np.float32)) * lit[..., None]
    sky = sky * (1 - d[..., None] * .9) + cloud * d[..., None] * .9
    im = Image.fromarray(np.clip(sky, 0, 255).astype(np.uint8)).convert('RGBA')
    p = Pen(w, h, ss=2)
    r = random.Random(19)
    line = lambda t: h * (1 - (t - SKY[2]) / (SKY[3] - SKY[2]))          # a height in the room as a row of the picture

    def hill(crest, top, foot, seed, bumps):
        q = random.Random(seed)
        ph = [(q.uniform(0, 6.3), q.uniform(.8, 1.2)) for _ in range(9)]
        f = lambda t: line(crest(t) + bumps * sum(math.sin(t * 9 * (i + 1) ** 1.3 * k + b) * .6 ** i for i, (b, k) in enumerate(ph)))
        P = [(i, f(i / w)) for i in range(-4, w + 5, 4)]
        p.fill(poly(P + [(w + 4, h + 4), (-4, h + 4)]), top, 1, ('lin', [(0, min(b for _, b in P)), (0, line(-2))], [top, foot]))
        return f
    hill(lambda t: 11 + 4 * math.exp(-((t - .14) / .12) ** 2) + 5 * math.exp(-((t - .86) / .10) ** 2), '#a9c0c4', '#d8dccf', 3, .7)
    f = hill(lambda t: 9 + 11.5 * math.exp(-((t - .55) / .13) ** 2) + 6 * math.exp(-((t - .33) / .10) ** 2) + 5 * math.exp(-((t - .76) / .11) ** 2), '#7d9c8c', '#c3cdb8', 8, .55)
    for i in range(2600):                                                 # trees on it, and houses among them
        t = r.random()
        top = f(t)
        yy = top + r.random() ** 1.4 * 150 + 1
        k = (yy - top) / 150
        p.dot(t * w, yy, r.uniform(1.6, 4.2), blend(('#6a8c78', '#789a80', '#587a6c', '#8aa888')[i % 4], '#c3cdb8', min(1, k * .95)), .6)
    for i in range(46):
        t = r.uniform(.2, .9)
        yy = f(t) + r.uniform(8, 70)
        a, b = r.uniform(4, 9), r.uniform(4, 13)
        c = blend('#f3ead8', '#c3cdb8', .25)
        p.rect(t * w, yy - b, t * w + a, yy, c)
        p.rect(t * w + a * .62, yy - b, t * w + a, yy, tone(c, .84))
        for q in range(int(b // 3)):
            p.rect(t * w + 1, yy - b + 1 + q * 3, t * w + a - 1, yy - b + 2 + q * 3, '#8ba0a2', .7)
    for row, (n, tall, col, haze, wide) in enumerate(((60, 13, '#c4ccc6', .50, 26), (46, 11.5, '#cfc8b8', .28, 32), (38, 8.5, '#d6c8b0', .08, 42))):
        for i in range(n):
            t = (i + r.uniform(-.35, .35)) / n
            top = tall * r.uniform(.42, 1.0) + (3.5 if r.random() < .16 else 0) - row
            b = wide * r.uniform(.55, 1.15)
            c = blend(r.choice(('#d9cdb6', '#c9b8a2', '#e4dccb', '#b9c3bd', '#d8b8a0', '#c3cbb4')), '#d5dcd6', haze)
            x0, y0, y1 = t * w, line(top), line(-14)
            p.rect(x0, y0, x0 + b, y1, c)
            p.rect(x0 + b * .66, y0, x0 + b, y1, blend(c, '#7f929a', .34))
            q = blend('#5e747c', c, .35 + haze * .6)
            step, cols = (5.2, 6.4, 8.0)[row], max(3, int(b / (4.6, 6.0, 8.0)[row]))
            for j in range(int((y1 - y0) / step)):
                yy = y0 + 4 + j * step
                if yy > line(-4):
                    break
                for k in range(cols):
                    if r.random() < .9:
                        a = x0 + b * (k + .22) / cols
                        p.rect(a, yy, a + b / cols * .56, yy + step * .55, q, .8)
            if r.random() < .5:
                p.rect(x0 + b * .3, y0 - 5, x0 + b * .55, y0, tone(c, .9))
        p.rect(0, line(tall * .55), w, h, '#e6e2d2', 1, ('lin', [(0, line(tall * .6)), (0, line(-3))], [('#e6e2d2', 0.0), ('#e6e2d2', .30)]))
    im.alpha_composite(p.image())
    im = im.convert('RGB')
    im.save(f'{out}/hk-teahouse-view.webp', 'WEBP', quality=88, method=6)
    print('hk-teahouse-view', im.size, os.path.getsize(f'{out}/hk-teahouse-view.webp') // 1024, 'KB')


def art(out):
    from art_kit import sheet
    at, _ = layout()
    return sheet({k: PICS[k](SIZES[k]) for k in SIZES}, at, W, H, f'{out}/hk-teahouse-art', 88)


if __name__ == '__main__':
    out, what = sys.argv[1], sys.argv[2:] or ['art', 'view', 'plan']
    os.makedirs(out, exist_ok=True)
    for w in what:
        globals()[w](out)
