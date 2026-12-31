"""What is painted in the Kyoto pavilion, and the maples, the bamboo and the hills round it.

    python kyoto_art.py OUTDIR [art view]     kyoto-art.webp, kyoto-art-a.webp, kyoto-view.webp and kyoto-view-a.webp

`art` holds the great maple on gold leaf for the sliding doors, the scroll of the alcove, twelve flowers for the ceiling, a carved
transom, sprays and leaves to stand up, gold on black lacquer and tied-and-dyed indigo. GOLD in what is cut out becomes gold leaf.
`view` shines by itself. Its pictures were grown and lit by kyoto_view.py (KYOTO names the folder that holds them): the valley
before the pavilion, the grove to its left and the wooded bank to its right, what the floor mirrors of all three, the maples
behind the round window, and three tall trees cut out of their background.
"""
import math
import os
import sys

GOLD, GOLD2, GOLD3 = '#d9b05c', '#b98c3e', '#8a662c'
W = 2048
FAR, EYE = 130.0, 3.7                          # how far off the outlook stands, and the height it is drawn for
REDS = ('#a81c1c', '#c3261a', '#d8431b', '#7f1416', '#e2561f')
FIRES = ('#d8431b', '#e2681f', '#e8912a', '#eab63c', '#c3361a')
GREENS = ('#5d7a36', '#7f8f3a', '#a9a23c', '#4b6630', '#c2a83e')


# ------------------------------------------------------------ leaves

def momiji(x, y, r, a, thin=1.0):
    """A maple leaf of seven points, its stalk toward `a`'s other side."""
    from art_kit import poly
    lobes = ((-128, .42), (-84, .72), (-42, .93), (0, 1.0), (42, .93), (84, .72), (128, .42))
    q = []
    for i, (d, l) in enumerate(lobes):
        t = math.radians(d)
        w, m = (.125 * l + .02) * thin, .50 * l
        q += [(m * math.sin(t) - w * math.cos(t), -m * math.cos(t) - w * math.sin(t)), (l * math.sin(t), -l * math.cos(t)), (m * math.sin(t) + w * math.cos(t), -m * math.cos(t) + w * math.sin(t))]
        if i < 6:
            n = math.radians((d + lobes[i + 1][0]) / 2)
            q.append((.25 * math.sin(n), -.25 * math.cos(n)))
    q.append((0, .07))
    c, s = math.cos(a), math.sin(a)
    return poly([(x + r * (u * c - v * s), y + r * (u * s + v * c)) for u, v in q])


def drop(p, x, y, r, a, color, k=1.0, stalk=True):
    """One leaf laid down, its veins a little darker."""
    from art_kit import poly, tone
    if stalk:
        p.line(poly([(x, y), (x - r * .75 * math.sin(a + .25), y + r * .75 * math.cos(a + .25))], False), max(.6, r * .055), tone(color, .62))
    p.fill(momiji(x, y, r, a), color)
    if r > 6:
        for d, l in ((-84, .55), (-42, .74), (0, .82), (42, .74), (84, .55)):
            t = a + math.radians(d)
            p.line(poly([(x, y), (x + r * l * math.sin(t), y - r * l * math.cos(t))], False), max(.45, r * .035), tone(color, .70 * k), .9)


def bough(p, r, pts, w0, w1, leaves, hues, size, spread, bark='#3b2d24', mid=None):
    """A branch with its leaves about it, thickest toward its tip."""
    from art_kit import spline, tone, walk
    q = spline(pts)
    p.swell(q, w0, w1, bark)
    P = walk(q, 24)
    out = []
    for _ in range(leaves):
        x, y, a, s = P[min(24, int(24 * (1 - r.random() ** 1.6 * .8)))]
        t, d = r.uniform(0, math.tau), spread * math.sqrt(r.random()) * (.5 + .6 * s)
        out.append((x + d * math.cos(t) * 1.25, y + d * math.sin(t) * .72, size * r.uniform(.72, 1.2), r.gauss(math.pi, .9), r.choice(hues)))
    for x, y, z, a, c in out:
        drop(p, x, y, z, a, tone(c, r.uniform(.86, 1.12)))


# ------------------------------------------------------------ the sliding doors

def fusuma(size):
    """An old maple in its autumn colours over a dark pond, on gold leaf: after the walls the Hasegawa painted in Kyoto."""
    from art_kit import Pen, blend, poly, random, skia, spline, tone, walk
    w, h = size
    r = random.Random(16)
    p = Pen(w, h, '#c89b4a')
    s = 27.5
    for i in range(int(w / s) + 1):                                          # the squares of leaf, each beaten a little otherwise
        for j in range(int(h / s) + 1):
            p.rect(i * s, j * s, i * s + s + 1, j * s + s + 1, blend('#bd8f40', '#d9b464', r.random()))
    for i in range(int(w / s) + 2):
        p.rect(i * s - 1, 0, i * s + 1.2, h, '#e8cb86', .38)
    for j in range(int(h / s) + 2):
        p.rect(0, j * s - 1, w, j * s + 1.2, '#e8cb86', .30)

    def cloud(x0, x1, y, k, n):
        q = [(x0, y)]
        for i in range(n):
            a = x0 + (x1 - x0) * (i + .5) / n
            q.append((a, y - k * r.uniform(.5, 1.0)))
        q.append((x1, y))
        for i in range(n):
            a = x1 - (x1 - x0) * (i + .5) / n
            q.append((a, y + k * r.uniform(.4, .8)))
        g = spline(q, True, 1.0)
        p.fill(g, '#dfbd72')
        p.line(g, 1.2, '#a57a34', .75)
    cloud(-60, w * .40, h * .10, 34, 5)
    cloud(w * .66, w + 60, h * .20, 38, 5)
    # The pond, and its banks.
    bank = spline([(-20, h * .80), (w * .10, h * .74), (w * .26, h * .82), (w * .44, h * .72), (w * .66, h * .80), (w * .84, h * .68), (w + 20, h * .72), (w + 20, h + 20), (-20, h + 20)], True)
    p.fill(bank, '#1b3a4c', 1, ('lin', [(0, h * .68), (0, h)], ['#24495c', '#12293a']))
    with p.clip(bank):
        for i in range(34):
            y = h * (.70 + .30 * r.random())
            x = r.uniform(-40, w)
            L = r.uniform(50, 150)
            p.line(skia.Path().moveTo(x, y).cubicTo(x + L * .3, y - 6, x + L * .6, y + 6, x + L, y), 1.0, '#5b8697', .55)
    p.line(bank, 2.0, GOLD2, .8)
    for x0, x1, y, k, c in ((-30, w * .34, h * .93, 60, '#5e6e34'), (w * .55, w + 40, h * .95, 74, '#4d6130')):
        g = spline([(x0, h + 30), (x0, y), (x0 + (x1 - x0) * .3, y - k * .72), (x0 + (x1 - x0) * .66, y - k * .5), (x1, h + 30)], True)
        p.fill(g, c, 1, ('lin', [(0, y - k), (0, h)], [tone(c, 1.35), tone(c, .62)]))
        for _ in range(240):
            a, b = r.uniform(x0, x1), r.uniform(y - k * .7, h)
            p.dot(a, b, r.uniform(1, 2.4), tone(c, r.uniform(.7, 1.6)), .5)
    # The trunk, as thick as a man, and older than the house.
    trunk = [(w * .325, h * 1.04), (w * .335, h * .78), (w * .40, h * .58), (w * .385, h * .38), (w * .47, h * .20), (w * .60, h * .10)]
    q = spline(trunk)
    p.swell(q, 74, 26, '#241a15', 1, 60, 50)
    p.swell(q, 64, 20, '#4a382b', 1, 60, 42)
    P = walk(q, 90)
    for _ in range(420):
        x, y, a, t = r.choice(P)
        d = r.uniform(-1, 1) * (30 - 20 * t)
        L = r.uniform(5, 22)
        x, y = x - math.sin(a) * d, y + math.cos(a) * d
        p.line(poly([(x, y), (x + L * math.cos(a + r.gauss(0, .16)), y + L * math.sin(a + r.gauss(0, .16)))], False), r.uniform(.7, 2.0), r.choice(('#2a1e17', '#6e553d', '#8a6d4e', '#32241b')), .75)
    for _ in range(26):                                                      # moss, and lichen
        x, y, a, t = r.choice(P[:70])
        x, y = x - math.sin(a) * r.uniform(-24, 8) * (1 - .5 * t), y + math.cos(a) * r.uniform(-24, 8) * (1 - .5 * t)
        for _ in range(16):
            p.dot(x + r.gauss(0, 6), y + r.gauss(0, 6), r.uniform(1.0, 3.0), r.choice(('#6f8a4a', '#86a05a', '#54703a', '#a9b27a')), .85)
    boughs = [
        ([(w * .39, h * .50), (w * .28, h * .40), (w * .18, h * .42), (w * .05, h * .34)], 17, 3, 105, REDS, 52),
        ([(w * .30, h * .41), (w * .22, h * .27), (w * .12, h * .22)], 9, 2, 70, FIRES, 44),
        ([(w * .40, h * .58), (w * .54, h * .50), (w * .64, h * .54), (w * .78, h * .46)], 18, 3, 115, FIRES, 54),
        ([(w * .60, h * .52), (w * .70, h * .62), (w * .84, h * .60)], 8, 2, 62, GREENS, 42),
        ([(w * .45, h * .23), (w * .34, h * .14), (w * .24, h * .06)], 13, 3, 72, GREENS, 46),
        ([(w * .47, h * .20), (w * .60, h * .26), (w * .72, h * .22), (w * .90, h * .32)], 14, 3, 105, REDS, 50),
        ([(w * .58, h * .11), (w * .74, h * .06), (w * .92, h * .10)], 12, 3, 85, FIRES, 46),
        ([(w * .39, h * .40), (w * .46, h * .36), (w * .53, h * .38)], 7, 2, 40, REDS, 34),
        ([(w * .355, h * .70), (w * .22, h * .62), (w * .10, h * .66)], 10, 2, 60, FIRES, 40),
    ]
    for pts, a, b, n, hues, spread in boughs:
        bough(p, r, pts, a, b, n, hues, 11.5, spread)
    # Autumn's grasses at its foot.
    for x0, y0, n, k in ((w * .10, h, 26, 1.0), (w * .62, h, 22, .9), (w * .93, h, 26, 1.1), (w * .44, h, 12, .7)):
        for i in range(n):
            a = r.uniform(-.75, .75)
            L = h * r.uniform(.14, .30) * k
            x = x0 + r.uniform(-34, 34)
            p.line(skia.Path().moveTo(x, y0).quadTo(x + L * .2 * a, y0 - L * .8, x + L * a, y0 - L), r.uniform(1.2, 2.6), r.choice(('#55702f', '#7d8f3f', '#3e5628', '#94994a')))
    for i in range(20):                                                      # bellflowers, chrysanthemums and bush clover
        x, y = r.choice((w * .10, w * .62, w * .93)) + r.gauss(0, 34), h * r.uniform(.80, .97)
        if i % 3 == 0:
            p.rosette(x, y, r.uniform(8, 11), '#3d5fa8', '#1f2f62', 5, '#e8d27a', .10, 1, r.random())
        elif i % 3 == 1:
            p.rosette(x, y, r.uniform(9, 13), '#f2ead6', '#b9a98c', 14, '#d9a83a', .06, 2, r.random())
        else:
            for _ in range(14):
                p.dot(x + r.gauss(0, 11), y + r.gauss(0, 8), r.uniform(1.6, 2.6), r.choice(('#c9587c', '#e08aa2', '#a83c60')))
    for _ in range(26):                                                      # and leaves that have come down on the water
        drop(p, r.uniform(0, w), h * r.uniform(.78, .97), r.uniform(6, 9), r.uniform(0, 6.28), r.choice(REDS + FIRES), 1, False)
    return p.image()


def scroll(size):
    """The alcove's scroll: four letters from a full brush, "one time, one meeting", mounted in brocade."""
    from art_kit import Pen, letters, skia
    w, h = size
    p = Pen(w, h, '#8d7a58', 3)
    for y in range(0, h, 4):                                                 # plain silk above and below
        p.rect(0, y, w, y + 1.6, '#a08b66', .45)
    y0, y1, m = h * .175, h * .885, w * .10
    p.rect(m * .0, y0, w, y1, '#1f3d43')
    for i in range(int(w / 15) + 1):
        for j in range(int((y1 - y0) / 15) + 1):
            x, y = i * 15 + (7.5 if j % 2 else 0), y0 + 7 + j * 15
            if y < y1 - 5:
                p.rosette(x, y, 5.4, GOLD2, '#7a5c28', 6, '#1f3d43', .10, 1)
    a, b = y0 + 22, y1 - 20
    for q0, q1 in ((a - 11, a), (b, b + 11)):                                # a strip of gold brocade over the paper and under it
        p.rect(m, q0, w - m, q1, '#d3ad5e')
        for i in range(int(w / 9)):
            p.dot(m + 4 + i * 9, (q0 + q1) / 2, 2.4, '#8c3b26')
    p.rect(m, a, w - m, b, '#ece2cc', 1, ('lin', [(0, a), (0, b)], ['#efe6d2', '#e3d6ba']))
    for i in range(2):                                                       # and the two ribbons that hang down
        x = w * (.32 + .36 * i)
        p.rect(x - 5, 0, x + 5, y0, '#d3ad5e')
        p.rect(x - 5, 0, x - 4, y0, '#7a5c28')
        p.rect(x + 4, 0, x + 5, y0, '#7a5c28')
    s = (b - a) / 4.75
    p.fill(letters('一期一会', 'boku', s, w * .52, a + s * .12, down=True, gap=.03), '#17130f')
    for i in range(3):                                                       # the painter's seal
        p.rect(m + 9, b - 40, m + 25, b - 24, '#b3271c')
    p.line(skia.Path().addRect(skia.Rect(m + 12, b - 37, m + 22, b - 27)), 1.2, '#ece2cc')
    p.line(skia.Path().moveTo(m + 17, b - 37).lineTo(m + 17, b - 27), 1.2, '#ece2cc')
    return p.image()


def plaque(size):
    """The pavilion's name on a board, read from the right as such boards are: the Maple Pavilion."""
    from art_kit import Pen, letters, skia
    w, h = size
    p = Pen(w, h, '#2b1c13', 3)
    for y in range(0, h, 3):
        p.rect(0, y, w, y + 1.2, '#3a271b', .6)
    p.line(skia.Path().addRect(skia.Rect(7, 7, w - 7, h - 7)), 2.4, GOLD)
    p.line(skia.Path().addRect(skia.Rect(12, 12, w - 12, h - 12)), 1.0, GOLD2)
    p.fill(letters('亭葉紅', 'kai song', h * .66, w * .5, h * .735, gap=.42), GOLD)
    return p.image()


# ------------------------------------------------------------ overhead

def coffers(size):
    """Twelve flowers of the year for the squares of the ceiling, each grown into a round."""
    from art_kit import Pen, blend, random, skia, tone
    w, h = size
    p = Pen(w, h, '#b8985c', 3)
    s = w / 4
    r = random.Random(3)
    dark, mid, pale = '#31462c', '#4f6a3a', '#7f9450'

    def ring_of(x, y, R, n, L, B, cols, a0=0.0, turn=1):
        for i in range(n):
            a = a0 + math.tau * i / n
            p.leaf(x + R * math.cos(a), y + R * math.sin(a), a + turn * 1.15, L, B, cols[i % len(cols)], .35 * turn, tone(cols[i % len(cols)], .55), True, 1.0)

    for i in range(12):
        x, y = (i % 4 + .5) * s, (i // 4 + .5) * s
        p.rect(x - s / 2, y - s / 2, x + s / 2, y + s / 2, blend('#b08d50', '#c6a76c', r.random()))
        p.rect(x - s / 2, y - s / 2, x + s / 2, y - s / 2 + 2, '#7a5c30', .6)
        R = s * .40
        p.line(skia.Path().addCircle(x, y, R * 1.07), 2.2, '#5d3a20')
        p.line(skia.Path().addCircle(x, y, R * 1.13), 1.0, '#8a662c')
        p.dot(x, y, R * 1.02, '#efe3c6', .55)
        if i == 0:                                                          # camellia
            ring_of(x, y, R * .58, 7, R * .56, R * .34, (dark, mid), .2)
            p.rosette(x, y, R * .56, '#b3271c', '#6e1510', 6, '#e9bb4a', .08, 2)
        elif i == 1:                                                        # chrysanthemum
            ring_of(x, y, R * .62, 6, R * .44, R * .32, (mid, pale), .5)
            p.rosette(x, y, R * .66, '#f4ecd8', '#b89a62', 20, '#d9a83a', .05, 3)
        elif i == 2:                                                        # irises
            for k in range(3):
                a = -math.pi / 2 + (k - 1) * .75
                p.leaf(x, y + R * .85, a, R * 1.5, R * .15, dark, .1 * (k - 1), None, False)
            for dx, dy in ((-.42, -.10), (.42, -.02), (0, -.46)):
                p.iris(x + R * dx, y + R * dy, R * .40, -math.pi / 2, '#3c4f9e', '#1f2a60')
        elif i == 3:                                                        # peony
            ring_of(x, y, R * .60, 6, R * .52, R * .30, (mid, dark), .3, -1)
            for k, (q, c) in enumerate(((.62, '#d9788c'), (.46, '#e59aa8'), (.30, '#f1c3c8'))):
                p.rosette(x, y, R * q, c, '#8e2f48', 9 - k, '#e9bb4a', .16, 1, .3 * k)
        elif i == 4:                                                        # plum on an old bough
            p.swell(skia.Path().moveTo(x - R * .8, y + R * .5).cubicTo(x - R * .2, y + R * .5, x - R * .1, y - R * .3, x + R * .7, y - R * .5), 11, 4, '#4a3426')
            p.swell(skia.Path().moveTo(x - R * .05, y + R * .05).quadTo(x - R * .3, y - R * .4, x - R * .25, y - R * .8), 6, 2, '#4a3426')
            for dx, dy, q in ((-.28, -.62, .21), (.10, -.12, .24), (.52, -.42, .22), (-.42, .32, .22), (.30, .20, .18), (.62, .10, .15), (.0, .55, .17)):
                p.rosette(x + R * dx, y + R * dy, R * q, '#c23a4e', '#7a1c30', 5, '#f0d27a', .0, 1, dx * 3)
        elif i == 5:                                                        # maple
            for k in range(9):
                a = math.tau * k / 9
                drop(p, x + R * .58 * math.cos(a), y + R * .58 * math.sin(a), R * .34, a + 2.0, (REDS + FIRES)[k])
            drop(p, x, y, R * .42, .3, '#d8431b')
        elif i == 6:                                                        # morning glory
            p.line(skia.Path().addCircle(x, y, R * .70), 2.6, mid)
            ring_of(x, y, R * .70, 7, R * .36, R * .32, (mid, pale, dark), .1)
            for dx, dy in ((-.34, -.20), (.36, -.12), (.0, .38)):
                p.dot(x + R * dx, y + R * dy, R * .31, '#2f57a4')
                for k in range(5):
                    p.leaf(x + R * dx, y + R * dy, math.tau * k / 5, R * .30, R * .07, '#dfe7f2', 0, None, False)
                p.dot(x + R * dx, y + R * dy, R * .07, '#f4ecd8')
        elif i == 7:                                                        # pine
            p.swell(skia.Path().moveTo(x - R * .7, y + R * .62).cubicTo(x, y + R * .5, x + R * .1, y - R * .1, x + R * .6, y - R * .3), 10, 3, '#5a3b26')
            for dx, dy, q in ((-.36, -.30, .42), (.40, -.42, .40), (-.02, .16, .44), (.48, .26, .32), (-.56, .34, .28)):
                for k in range(26):
                    a = -math.pi * (.02 + .96 * k / 25)
                    p.line(skia.Path().moveTo(x + R * dx, y + R * dy + R * .12).lineTo(x + R * dx + R * q * math.cos(a), y + R * dy + R * .12 + R * q * .8 * math.sin(a)), 1.5, (dark, mid)[k % 2])
        elif i == 8:                                                        # bellflowers
            for k in range(4):
                a = -math.pi / 2 + (k - 1.5) * .5
                p.line(skia.Path().moveTo(x, y + R * .9).quadTo(x + R * .3 * math.cos(a), y, x + R * .7 * math.cos(a), y + R * .55 * math.sin(a)), 2.2, mid)
                p.leaf(x + R * .3 * math.cos(a), y + R * .3, a, R * .4, R * .13, mid, .2, None, True)
            for dx, dy, q in ((-.44, -.26, .30), (.12, -.50, .32), (.50, -.06, .28), (-.10, .18, .26)):
                p.rosette(x + R * dx, y + R * dy, R * q, '#5a53a4', '#2b2760', 5, '#efe3c6', .0, 1, dx)
        elif i == 9:                                                        # cherry
            ring_of(x, y, R * .68, 5, R * .34, R * .15, ('#8a5a3a', pale), .4)
            for k in range(5):
                a = math.tau * k / 5 - .3
                p.rosette(x + R * .48 * math.cos(a), y + R * .48 * math.sin(a), R * .28, '#f0ccd0', '#c0707f', 5, '#c0506a', .22, 1, a)
            p.rosette(x, y, R * .26, '#f7e2e0', '#c0707f', 5, '#c0506a', .22, 1)
        elif i == 10:                                                       # bamboo in a ring
            for k in range(3):
                q = R * (.78 - .13 * k)
                p.line(skia.Path().addCircle(x, y, q), 4.4, ('#5f7a3c', '#7f9450', '#48602f')[k])
                for j in range(6):
                    a = math.tau * (j + .33 * k) / 6
                    p.line(skia.Path().moveTo(x + (q - 3) * math.cos(a), y + (q - 3) * math.sin(a)).lineTo(x + (q + 3) * math.cos(a), y + (q + 3) * math.sin(a)), 1.6, '#2c3d20')
            for k in range(9):
                a = -math.pi / 2 + (k % 3 - 1) * .55 + (k // 3) * 2.1
                p.leaf(x, y, a, R * .46, R * .11, (dark, mid, pale)[k % 3], .1, None, True)
        else:                                                               # lotus
            p.leaf(x - R * .1, y + R * .5, math.pi * .95, R * .8, R * .5, dark, .2, '#22331e')
            p.leaf(x + R * .1, y + R * .5, .1, R * .8, R * .5, mid, -.2, '#22331e')
            p.lotus(x, y + R * .46, R * .92, -math.pi / 2, '#f0d6d2', '#b06a74')
    return p.image()


def ranma(size):
    """The carved transom: a river with maple leaves on it, sawn out of one board of cedar."""
    from art_kit import Pen, random, skia, spline
    w, h = size
    r = random.Random(9)
    p = Pen(w, h, None, 3)
    wood, up, low = '#6d482c', '#a97a4c', '#2e1c10'
    for j in range(8):                                                       # the water, in long lines that part and meet
        y = h * (.10 + .80 * j / 7)
        q = [(x, y + h * .13 * math.sin(x / w * 9.0 + j * .62) + h * .05 * math.sin(x / w * 23 + j * 1.7)) for x in [w * i / 40 for i in range(-1, 42)]]
        g = spline(q)
        t = h * (.052 + .020 * (j % 3))
        p.line(g, t + 2.4, low)
        p.line(g, t, wood)
        with p.at(0, -t * .22):
            p.line(g, t * .30, up, .85)
    for i in range(11):                                                      # leaves riding on it
        x, y = w * (i + .5) / 11 + r.uniform(-12, 12), h * r.uniform(.30, .70)
        a, z = r.uniform(0, 6.28), h * r.uniform(.24, .33)
        p.fill(momiji(x + 1.2, y + 2.2, z * 1.04, a, 1.25), low)
        p.fill(momiji(x, y, z, a, 1.25), wood, 1, ('lin', [(x, y - z), (x, y + z)], ['#b5865a', '#5a3921']))
        for d, l in ((-84, .55), (-42, .74), (0, .82), (42, .74), (84, .55)):
            t = a + math.radians(d)
            p.line(skia.Path().moveTo(x, y).lineTo(x + z * l * math.sin(t), y - z * l * math.cos(t)), 1.1, low, .8)
    return p.image()


# ------------------------------------------------------------ what grows, cut out

def leaf_(color):
    def draw(size):
        from art_kit import Pen
        w, h = size
        p = Pen(w, h, None, 4)
        drop(p, w * .5, h * .54, w * .44, .12, color)
        return p.image()
    return draw


def eda(seed, hues):
    """A branch cut for a vase."""
    def draw(size):
        from art_kit import Pen, random
        w, h = size
        p = Pen(w, h, None, 3)
        r = random.Random(seed)
        bough(p, r, [(w * .46, h), (w * .50, h * .72), (w * .44, h * .46), (w * .56, h * .12)], 6, 2, 16, hues, w * .062, w * .16)
        for x, y, tx, ty, n in ((.49, .74, .14, .50, 13), (.48, .62, .86, .44, 15), (.45, .48, .16, .20, 13), (.48, .36, .84, .14, 14)):
            bough(p, r, [(w * x, h * y), (w * (x + tx) / 2, h * ((y + ty) / 2 - .04)), (w * tx, h * ty)], 3.4, 1.2, n, hues, w * .062, w * .13)
        return p.image()
    return draw


def kiku(c, edge):
    """A big chrysanthemum looked in the face."""
    def draw(size):
        from art_kit import Pen, tone
        w, h = size
        p = Pen(w, h, None, 3)
        for k in range(6):
            n = 26 - 3 * k
            R = w * (.49 - .072 * k)
            for i in range(n):
                p.petal(w / 2, h / 2, math.tau * (i + .5 * (k % 2)) / n, R * .15, R, R * .22, tone(c, .84 + .05 * k), edge, .72, 0, 1.18, .74, .7)
        p.dot(w / 2, h / 2, w * .035, tone(edge, .9))
        return p.image()
    return draw


def sasa(seed):
    """A twig of bamboo, its leaves hanging in threes and fours."""
    def draw(size):
        from art_kit import Pen, random, spline, tone, walk
        w, h = size
        p = Pen(w, h, None, 3)
        r = random.Random(seed)
        hue = ('#7f9a3a', '#98ad4a', '#5f7d2e', '#b5bd5c', '#6d8a34', '#c3bf68')
        stems = [([(w * .02, h * .40), (w * .35, h * .20), (w * .72, h * .22), (w * .95, h * .36)], 3.2, 8)]
        stems += [([(w * .22, h * .27), (w * .30, h * .45), (w * .34, h * .66)], 1.7, 4), ([(w * .50, h * .20), (w * .62, h * .42), (w * .64, h * .66)], 1.7, 4), ([(w * .40, h * .20), (w * .52, h * .08), (w * .70, h * .06)], 1.6, 3)]
        for pts, t, n in stems:
            q = spline(pts)
            p.swell(q, t, t * .5, '#8a9348')
            for x, y, a, s in walk(q, n)[1:]:
                for k in range(r.choice((3, 4, 4))):
                    b = math.pi / 2 + r.gauss(0, .58)
                    L = w * r.uniform(.17, .27)
                    c = r.choice(hue)
                    p.leaf(x, y, b, L, L * .135, tone(c, r.uniform(.85, 1.12)), r.uniform(-.25, .25), None, True)
        return p.image()
    return draw


def susuki(size):
    """Pampas grass in plume."""
    from art_kit import Pen, random, skia
    w, h = size
    p = Pen(w, h, None, 3)
    r = random.Random(2)
    for i in range(46):
        a, L = r.gauss(0, .42), h * r.uniform(.40, .74)
        x = w * (.5 + r.uniform(-.10, .10))
        p.line(skia.Path().moveTo(x, h).quadTo(x + L * .25 * a, h - L * .85, x + L * a * .95, h - L * (1 - .25 * a * a)), r.uniform(1.2, 2.3), r.choice(('#8c9150', '#a9a35c', '#6f7c40', '#b9a868')))
    for i in range(9):
        a, L = (i - 4) * .075 + r.gauss(0, .025), h * r.uniform(.78, .97)
        x = w * .5 + (i - 4) * 3
        ex, ey = x + L * a, h - L
        p.line(skia.Path().moveTo(x, h).quadTo(x + L * .3 * a, h - L * .7, ex, ey), 1.6, '#a8935a')
        for k in range(120):
            t = r.random()
            px, py = ex - a * t * h * .24, ey + t * h * .24
            b = math.pi / 2 + (.9 - .5 * t) * (1 if a > 0 else -1) * r.uniform(.2, 1.2)
            m = h * .07 * (.5 + t)
            p.line(skia.Path().moveTo(px, py).quadTo(px + m * .4 * math.cos(b), py, px + m * math.cos(b), py + m * math.sin(b) * .8), .8, r.choice(('#efe4cc', '#d9c9a6', '#f7efdd', '#c8b48c')), .85)
    return p.image()


def fern(size):
    from art_kit import Pen, random, skia, tone, walk
    w, h = size
    p = Pen(w, h, None, 3)
    r = random.Random(4)
    for i in range(11):
        a = -math.pi / 2 + (i - 5) * .27 + r.gauss(0, .05)
        L = h * r.uniform(.80, 1.02) * (1 - .10 * abs(i - 5) / 5)
        c = r.choice(('#4f7030', '#64863a', '#3e5c28', '#7a9444'))
        x0, y0 = w * .5, h * .98
        q = skia.Path().moveTo(x0, y0).quadTo(x0 + L * .62 * math.cos(a), y0 + L * .95 * math.sin(a), x0 + L * 1.25 * math.cos(a), y0 + L * .62 * math.sin(a))
        p.line(q, 1.3, tone(c, .7))
        for x, y, t, s in walk(q, 22)[2:]:
            m = h * .15 * math.sin(math.pi * min(1, s * 1.05)) ** .7 * (1.1 - .6 * s)
            for d in (-1, 1):
                p.leaf(x, y, t + d * 1.15, max(2.0, m), max(1.0, m * .30), tone(c, r.uniform(.85, 1.2)), .1 * d, None, False)
    return p.image()


def sedge(size):
    from art_kit import Pen, random, skia
    w, h = size
    p = Pen(w, h, None, 3)
    r = random.Random(7)
    for i in range(80):
        a, L = r.gauss(0, .55), h * r.uniform(.5, .98)
        x = w * (.5 + r.uniform(-.08, .08))
        p.line(skia.Path().moveTo(x, h).quadTo(x + L * .2 * a, h - L * .9, x + L * a, h - L * (1 - .42 * a * a)), r.uniform(1.0, 2.0), r.choice(('#5d7a34', '#7b9440', '#47622a', '#9aa652')))
    return p.image()


# ------------------------------------------------------------ made by hand

def makie(size):
    """Gold sprinkled on black lacquer: the river at Tatsuta with its leaves."""
    from art_kit import Pen, random, skia, spline
    w, h = size
    p = Pen(w, h, '#120c0a', 3)
    r = random.Random(21)
    disc = skia.Path().addCircle(w / 2, h / 2, w * .5)
    with p.clip(disc):
        for j in range(15):
            y = h * (.20 + .60 * j / 14)
            q = [(x, y + h * .10 * math.sin(x / w * 5.2 + .4) + h * .014 * math.sin(x / w * 17 + j)) for x in [w * i / 24 for i in range(-1, 26)]]
            p.line(spline(q), 1.7 if j % 3 else 3.0, GOLD2 if j % 3 else GOLD)
        for _ in range(1500):                                                # gold dust, thinning out
            x, y = r.uniform(0, w), h * (.5 + r.gauss(0, .26))
            p.dot(x, y, r.uniform(.4, 1.0), GOLD, r.uniform(.3, .9))
        for i in range(17):
            a, d = 2.4 * i, w * .42 * math.sqrt((i + .5) / 17)
            x, y = w / 2 + d * math.cos(a), h / 2 + d * .82 * math.sin(a) + 4
            z, t = w * r.uniform(.065, .10), r.uniform(0, 6.28)
            c = (GOLD, '#c4552c', GOLD, '#e6cf96')[i % 4]
            p.fill(momiji(x, y, z * 1.10, t, 1.1), '#120c0a')
            drop(p, x, y, z, t, c)
    p.line(skia.Path().addCircle(w / 2, h / 2, w * .478), 2.6, GOLD)
    p.line(skia.Path().addCircle(w / 2, h / 2, w * .462), 1.0, GOLD)
    return p.image()


def shibori(size):
    """Cotton tied knot by knot and dyed in indigo: hemp leaves in small rings."""
    from art_kit import Pen, blend, poly, random
    w, h = size
    p = Pen(w, h, '#203c62', 3)
    r = random.Random(5)
    n = 4
    s = w / n
    lines = []
    for i in range(-1, n + 1):
        for j in range(-1, n + 1):
            x, y = (i + (.5 if j % 2 else 0)) * s, j * s * 1.0
            for k in range(6):
                a = math.tau * k / 6 + math.pi / 6
                lines.append(((x, y), (x + s * .58 * math.cos(a), y + s * .58 * math.sin(a))))
    for (x0, y0), (x1, y1) in lines:
        L = math.hypot(x1 - x0, y1 - y0)
        m = max(2, round(L / 5.6))
        for k in range(m + 1):
            x, y = x0 + (x1 - x0) * k / m + r.gauss(0, .35), y0 + (y1 - y0) * k / m + r.gauss(0, .35)
            z = r.uniform(1.7, 2.3)
            p.fill(poly([(x - z, y), (x, y - z), (x + z, y), (x, y + z)]), blend('#dfe4ea', '#8fa6c4', r.random() * .6))
            p.dot(x, y, .75, '#27466f')
    return p.image()


def ogi(size):
    """An open fan: a red sun over gold clouds and pines."""
    from art_kit import Pen, poly, random, skia
    w, h = size
    p = Pen(w, h, None, 3)
    r = random.Random(6)
    cx, cy, R0, R1 = w / 2, h * .98, h * .34, h * .93
    n = 18
    a0, a1 = math.radians(-158), math.radians(-22)
    at = lambda a, q: (cx + q * math.cos(a), cy + q * math.sin(a))
    for i in range(n + 1):                                                   # ribs
        a = a0 + (a1 - a0) * i / n
        p.line(poly([at(a, 4), at(a, R0 + 6)], False), 2.4, '#3a2418')
    paper = poly([at(a0 + (a1 - a0) * i / 40, R1) for i in range(41)] + [at(a1 - (a1 - a0) * i / 40, R0) for i in range(41)])
    p.fill(paper, '#e8d6a4')
    with p.clip(paper):
        for i in range(60):
            a, q = r.uniform(a0, a1), r.uniform(R0, R1)
            x, y = at(a, q)
            p.rect(x - 9, y - 7, x + 9, y + 7, '#d3b06a', .35)
        p.dot(*at(-2.0, h * .70), h * .145, '#c0301f')
        for k in range(3):
            x, y = at(-1.25 + .22 * k, h * (.62 - .07 * k))
            for q in range(5):
                p.fill(skia.Path().addOval(skia.Rect(x - 20 + 3 * q, y - 14 + 6 * q, x + 20 - 3 * q, y - 6 + 6 * q)), ('#2f4a2e', '#46633a')[q % 2])
        for i in range(n):
            a = a0 + (a1 - a0) * i / n
            p.fill(poly([at(a, R0), at(a + (a1 - a0) / n / 2, R0), at(a + (a1 - a0) / n / 2, R1), at(a, R1)]), '#5a3a1c', .13)
    p.dot(cx, cy - 4, 4, '#1c120c')
    return p.image()


ART_ = dict(
    fusuma=(fusuma, 650, 460), coffers=(coffers, 600, 450), makie=(makie, 300, 300), eda=(eda(3, REDS), 280, 250), eda2=(eda(8, FIRES), 280, 250),
    scroll=(scroll, 176, 520), sasa=(sasa(1), 250, 230), sasa2=(sasa(6), 250, 230), susuki=(susuki, 200, 300), plaque=(plaque, 400, 124),
    ranma=(ranma, 640, 104), shibori=(shibori, 200, 200), ogi=(ogi, 230, 130), fern=(fern, 200, 130), sedge=(sedge, 150, 120),
    kiku=(kiku('#f2ead8', '#b8a684'), 110, 110), kiku2=(kiku('#e8b83a', '#8e6416'), 110, 110),
    red=(leaf_('#b8241a'), 60, 60), fire=(leaf_('#e0601f'), 60, 60), gold=(leaf_('#e6ae38'), 60, 60), green=(leaf_('#8c973a'), 60, 60),
)


# ------------------------------------------------------------ what shines by itself

TREES = dict(crimson=(576, 486), amber=(576, 486), scarlet=(550, 461))      # half a tree each, 32 pixels a unit; those behind at half of that
SHINE = dict(front=(None, 2040, 700), left=(None, 1530, 452), right=(None, 1530, 364), low=(None, 1530, 344), shoji=(None, 500, 340), window=(None, 500, 500), andon=(None, 200, 280),
             **{k: (None, w, h) for k, (w, h) in TREES.items()}, **{k + '_b': (None, w // 2, h // 2) for k, (w, h) in TREES.items()})


def andon(size):
    """The paper of a floor lantern: the harvest moon behind pampas grass, brushed in grey ink, the flame low behind it."""
    from art_kit import Pen, random, skia
    w, h = size
    p = Pen(w, h, '#f6c98a')
    p.rect(0, 0, w, h, '#f6c98a', 1, ('rad', [(w * .5, h * .66), h * .78], ['#fff0cf', '#eda75c']))
    p.dot(w * .58, h * .30, w * .24, '#fff3d6', .55)
    r = random.Random(3)
    for i in range(17):
        a, L = r.gauss(.05, .30), h * r.uniform(.45, .92)
        x = w * r.uniform(.22, .62)
        ex, ey = x + L * a, h - L
        p.line(skia.Path().moveTo(x, h).quadTo(x + L * .25 * a, h - L * .75, ex, ey), 1.7, '#8a5a30', .75)
        if i % 2 == 0:
            for k in range(40):
                t = r.random()
                b = math.pi / 2 + (1 if a > 0 else -1) * r.uniform(.2, 1.1)
                q = skia.Path().moveTo(ex - a * t * h * .2, ey + t * h * .2)
                p.line(q.lineTo(ex - a * t * h * .2 + 15 * math.cos(b), ey + t * h * .2 + 12 * math.sin(b)), 1.0, '#8a5a30', .6)
    for i in range(1, 6):                                                    # sheets pasted edge over edge
        p.rect(0, h * i / 6 - .8, w, h * i / 6 + .8, '#a8702f', .35)
    return p.image()


def shoji(size):
    """Four sheets of white paper with the sun behind them, and on them the grove: poles and hanging leaves, softer the farther off."""
    from art_kit import Pen, random, skia
    w, h = size
    p = Pen(w, h, '#f3e6c8', 2)
    p.rect(0, 0, w, h, '#f3e6c8', 1, ('lin', [(w * .9, 0), (w * .1, h)], ['#fff4da', '#e6d3ac']))
    r = random.Random(12)
    for far, n in ((1.0, 7), (.45, 4)):                                     # the farther ones first, wide and faint
        ink, a, blur = ('#a89a66', .34, 5.5) if far > .5 else ('#7f7a48', .50, 2.2)
        for i in range(n):
            x = w * (i + r.uniform(.15, .85)) / n
            lean, t = r.uniform(-.10, .10) * h, r.uniform(5, 9) * (1.25 if far > .5 else 1)
            p.line(skia.Path().moveTo(x, h + 6).quadTo(x + lean * .2, h * .5, x + lean, -6), t, ink, a, blur=blur)
            for k in range(r.choice((4, 5, 6))):
                y = h * r.uniform(-.02, .62)
                q = x + lean * (1 - y / h)
                s = r.choice((-1, 1))
                for j in range(r.choice((4, 5, 6))):
                    b = math.pi / 2 - s * r.uniform(.05, 1.15)
                    L = r.uniform(34, 62)
                    u, v = q + s * r.uniform(4, 46), y + r.uniform(-14, 26)
                    e, f = u + L * math.cos(b), v + L * math.sin(b)
                    c, d = -math.sin(b) * L * .085, math.cos(b) * L * .085
                    m, o = u + (e - u) * .42, v + (f - v) * .42
                    p.fill(skia.Path().moveTo(u, v).quadTo(m + c, o + d, e, f).quadTo(m - c, o - d, u, v), ink, a * r.uniform(.7, 1.1), blur=blur * .8)
    return p.image()


def layout(which=None):
    """Where each picture lies on its sheet: (pixels, height, shares) of the painted sheet, or of the one that shines."""
    from art_kit import regions, shelves
    of = which or ART_
    at, h = shelves({k: v[1:] for k, v in of.items()}, W, 6 if of is ART_ else 4)
    h = math.ceil(h / 64) * 64
    return at, h, regions(at, W, h)


def _shine(c):
    """A picture's light as bytes: the brightest places roll off, as in the other rooms' outlooks."""
    import numpy as np
    import skies as S
    return (S.srgb(S.soft(np.clip(c * .95, 0, None))) * 255 + .5).astype(np.uint8)


def _roll(c, el0, el1, w, h):
    """A picture drawn degree by degree (el1 at its top) laid on a cylinder, where height runs evenly."""
    import numpy as np
    from PIL import Image
    t = np.linspace(math.tan(math.radians(el1)), math.tan(math.radians(el0)), 2 * h + 1)
    y = (el1 - np.degrees(np.arctan((t[1:] + t[:-1]) / 2))) / (el1 - el0) * c.shape[0] - .5
    i = np.clip(np.floor(y).astype(int), 0, c.shape[0] - 2)
    f = np.clip(y - i, 0, 1)[:, None, None]
    return Image.fromarray(_shine(c[i] * (1 - f) + c[i + 1] * f)).resize((w, h), Image.LANCZOS)


def _torn(cover, seed, deep=104):
    """How much of a cut-out is there, its leaves thinned out toward the sides where the picture ends, so that no tree ends in a straight line."""
    import numpy as np
    from PIL import Image
    from room_art import noise
    a = np.asarray(cover).astype(np.float32)
    h, w = a.shape
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    broad, fine = noise(w, h, 5, seed, 3, .6), noise(w, h, max(12, w // 7), seed + 1, 2, .6)
    n = np.maximum((broad - .5) * 2.3 + .5 + (fine - .5) * 1.1, .04)
    k = deep * w / 576
    d = np.minimum(np.minimum(x, w - 1 - x), y * 1.6 + k * .12) / k
    return Image.fromarray((a * np.clip((d - n) * 9 + .5, 0, 1)).astype(np.uint8))


def view(out):
    """The sheet of everything that shines by itself, and how much of each place of it is there."""
    import numpy as np
    from PIL import Image
    import kyoto_view as K
    from art_kit import spread
    src = lambda n: os.path.join(os.environ['KYOTO'], n + '.npz')
    at, h, _ = layout(SHINE)
    pics = {}
    for side in ('front', 'left', 'right'):
        pics[side] = _roll(K.finish(side, src(side)), *K.SPAN[side][2:], *SHINE[side][1:])
    a = SHINE['low'][1] // 3
    low = Image.new('RGB', SHINE['low'][1:])
    for i, side in enumerate(('left', 'front', 'right')):
        low.paste(_roll(K.finish(side, src('low-' + side)), *K.MIRROR, a, SHINE['low'][2]), (i * a, 0))
    pics['low'] = low
    pics['window'] = Image.fromarray(_shine(np.load(src('window'))['lit'].astype(np.float32)[..., :3] * 1.75)).resize(SHINE['window'][1:], Image.LANCZOS)
    pics['andon'] = andon(SHINE['andon'][1:]).convert('RGB')
    pics['shoji'] = shoji(SHINE['shoji'][1:]).convert('RGB')
    for name in TREES:
        z = np.load(src(name))
        for part, key in ((z['front'], name), (z['back'], name + '_b')):
            c = part.astype(np.float32)
            k = np.clip(c[..., 3:4], 0, 1)
            rgb = _shine(c[..., :3] / np.maximum(k, 1e-3) * 1.22)
            k = k * np.clip((rgb.max(-1, keepdims=True).astype(np.float32) - 14) / 10, 0, 1)      # the hollow side of a trunk cut in half is no trunk
            im = Image.fromarray(np.concatenate([rgb, (k * 255 + .5).astype(np.uint8)], -1), 'RGBA')
            q, cover = spread(im.resize(SHINE[key][1:], Image.LANCZOS))
            pics[key] = q, _torn(cover, len(pics))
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
    im.save(f'{out}/kyoto-view.webp', 'WEBP', quality=int(os.environ.get('QUALITY', 78)), method=6)
    alpha.convert('RGB').save(f'{out}/kyoto-view-a.webp', 'WEBP', quality=80, method=6)
    print('kyoto-view', im.size, *(os.path.getsize(f'{out}/kyoto-view{n}.webp') // 1024 for n in ('', '-a')), 'KB')


def art(out):
    from art_kit import sheet
    at, h, _ = layout()
    sheet({k: draw((w, hh)) for k, (draw, w, hh) in ART_.items()}, at, W, h, f'{out}/kyoto-art', quality=88)


if __name__ == '__main__':
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    for name in sys.argv[2:] or ('art', 'view'):
        dict(art=art, view=view)[name](sys.argv[1])
