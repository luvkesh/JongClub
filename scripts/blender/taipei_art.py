"""What is painted in the garden court in Taipei, and the night market beyond its moon gate.

    python taipei_art.py OUTDIR [art view]     taipei-art.webp, -art-a.webp and -view.webp

The two lines on the red boards are by Ouyang Xiu, a thousand years old: "the flower market's lamps are bright as day, the
moon climbs to the tips of the willows". The stalls sell what such stalls sell; none carries a real name. The faces and
robes belong to glove puppets. `view` shines by itself: the sky, the tower, the temple at the end of the street, the
stalls and their signs, the paper lanterns and the scene behind the puppets.
"""
import math
import os
import sys

GOLD, GOLD2 = '#d9b05c', '#b98c3e'             # the first turns to metal in the light
INK, RED, CREAM = '#1a1310', '#b5231a', '#f4e8cf'
JADE, TEAL, PINK, ROSE = '#1f6b4a', '#1c7a80', '#e8718f', '#d23a55'
SKIN, HAIR = '#dcae8c', '#1d1512'


# ------------------------------------------------------------ flowers and small things

def bloom(p, x, y, R, c, r, rings=((11, .28, 1.0, .62), (10, .2, .82, .56), (9, .12, .62, .5), (7, .05, .42, .4)), line=.62, eye='#f2c23e'):
    """A peony in full flower."""
    from art_kit import tone
    for q, (n, k0, k1, wide) in enumerate(rings):
        for i in range(n):
            a = math.tau * (i + .5 * q) / n + r.uniform(-.09, .09)
            p.petal(x, y, a, R * k0, R * k1 * r.uniform(.93, 1.05), R * wide, tone(c, 1 + .17 * q), tone(c, line), .68, .07, 1.5, .66, max(.7, R * .018))
    for i in range(14):
        a, q = r.uniform(0, math.tau), r.uniform(.02, .15) * R
        p.dot(x + q * math.cos(a), y + q * math.sin(a), R * .03, eye)


def cloud(p, x, y, s, body, edge, flip=False, a=1.0):
    """A small curling cloud with its tail."""
    from art_kit import skia, spline
    with p.at(x, y, math.pi if flip else 0, s, flip):
        q = spline([(-46, 6), (-34, -8), (-22, -6), (-14, -20), (4, -22), (12, -10), (26, -12), (32, 2), (54, 6), (30, 11), (0, 9), (-22, 12)], True)
        p.fill(q, body, a)
        p.line(q, 2.0, edge, a)
        for cx, cy, r0, s0 in ((-31, 1, 7, 0), (-3, -9, 9, .6), (21, -1, 7, 1.2)):
            p.line(spline([(cx + r0 * (1 - t / 13) * math.cos(s0 + t * .62), cy + r0 * (1 - t / 13) * math.sin(s0 + t * .62)) for t in range(12)]), 1.7, edge, a)


def hakka(size):
    """The flowered cotton of the Hakka villages: great peonies on red."""
    from art_kit import Pen, blend, random, skia, spline, tone
    w, h = size
    p = Pen(w, h, '#c4161f')
    r = random.Random(8)
    k = w / 460
    heads = ((118, 128, 78, '#f06a92'), (336, 92, 58, '#f7e4dc'), (322, 312, 84, '#ee5f86'), (104, 356, 64, '#f4c9cf'), (222, 226, 40, '#e8a63a'), (446, 210, 44, '#7f5ab0'), (8, 236, 44, '#7f5ab0'), (226, 446, 40, '#f0a24a'), (226, -12, 40, '#f0a24a'))
    with p.at(0, 0, 0, k):
        for x, y, R, _ in heads:                                       # leaves in two greens and a blue, a gold line round each
            for i in range(8):
                a = math.tau * i / 8 + r.uniform(-.25, .25)
                q = (x + math.cos(a) * R * .76, y + math.sin(a) * R * .76)
                L = R * r.uniform(.62, .92)
                p.leaf(*q, a, L, L * .5, ('#1f7a4e', '#2f9a62', '#1b5f86')[i % 3], r.uniform(-.2, .2), '#e6b84a', True, 1.5)
        for x, y, R, c in heads:
            bloom(p, x, y, R, c, r)
        for i in range(26):                                            # plum blossom and buds between
            x, y = r.uniform(6, 454), r.uniform(6, 454)
            if min(math.hypot(x - a, y - b) / R for a, b, R, _ in heads) < 1.28:
                continue
            p.rosette(x, y, r.uniform(9, 13), '#fbeee4', '#b8863a', 5, '#f0b93e', .1, 1, r.uniform(0, 6))
    for i in range(0, h, 3):                                           # the weave
        p.line(skia.Path().moveTo(0, i).lineTo(w, i), .5, '#000000', .06)
    return p.image()


def majolica(k):
    def draw(size):
        """One moulded and glazed tile of the kind old houses set in their fronts."""
        from art_kit import Pen, random, skia, spline, tone
        w, _ = size
        p = Pen(w, w, ('#f2e6c4', '#f4ecd6', '#e9dcb8', '#7c2434', '#2f8f8c', '#f0e2b6')[k])
        r = random.Random(k)
        with p.at(w / 2, w / 2, 0, w / 100):
            q4 = [q * math.pi / 2 for q in range(4)]
            if k == 0:                                                 # a rose, and a quarter flower at each corner
                for a in q4:
                    with p.at(0, 0, a):
                        p.fill(skia.Path().addCircle(-50, -50, 25), '#2a8f8a')
                        p.fill(skia.Path().addCircle(-50, -50, 17), '#f0c64a')
                        for i in range(3):
                            p.petal(-50, -50, .26 + i * .52, 4, 23, 10, '#f7f0dc', '#1c5a58', .6)
                        for s in (-1, 1):
                            p.leaf(0, -18, -math.pi / 2 + s * .6, 27, 15, '#3f9a54', s * .25, '#1f5a30', True, .9)
                bloom(p, 0, 0, 27, '#e4607e', r)
            elif k == 1:                                               # a star in cobalt and ochre
                p.rect(-50, -50, 50, 50, '#f4ecd6')
                for a in q4:
                    with p.at(0, 0, a):
                        p.fill(skia.Path().moveTo(-50, -50).lineTo(-14, -50).lineTo(-50, -14).close(), '#1d4f9a')
                        p.fill(skia.Path().moveTo(-50, -50).lineTo(-28, -50).lineTo(-50, -28).close(), '#e2a32e')
                        p.fill(skia.Path().moveTo(0, 0).lineTo(-13, -13).lineTo(0, -44).lineTo(13, -13).close(), '#c8402c')
                        p.fill(skia.Path().moveTo(0, 0).lineTo(13, -13).lineTo(0, -44).close(), tone('#c8402c', 1.35))
                        p.line(skia.Path().moveTo(-50, -14).lineTo(-14, -50), 2.4, '#1c7a5a')
                p.rosette(0, 0, 14, '#f0c64a', '#7a4a12', 8, '#1d4f9a')
            elif k == 2:                                               # peaches in a blue border
                for d, c, t in ((3.2, '#1f5fa8', 6.4), (8, '#f4ecd6', 1.6), (10.5, '#1f5fa8', 1.4)):
                    p.line(skia.Path().addRect(skia.Rect(-50 + d, -50 + d, 50 - d, 50 - d)), t, c)
                p.line(spline([(-26, 32), (-4, 10), (6, -10), (24, -32)]), 3, '#6a4524')
                for x, y, a in ((-24, 28, 2.6), (22, -28, -.6), (10, 12, .7), (-14, -12, 3.6), (4, -30, -2.0), (-4, 32, 1.2), (28, 6, .2), (-30, 2, 3.1)):
                    p.leaf(x, y, a, 19, 10, '#3f9a54', .2, '#1f5a30', True, .8)
                for x, y, s in ((-12, 8, 15), (13, -9, 16), (12, 22, 11)):
                    q = spline([(x, y - s), (x + s * .9, y - s * .2), (x + s * .62, y + s * .75), (x, y + s * .9), (x - s * .62, y + s * .75), (x - s * .9, y - s * .2)], True)
                    p.fill(q, '#ea6a5a', 1, ('rad', [(x - s * .3, y - s * .3), s * 1.5], ['#ffd08a', '#f0705a', '#c23a4a']))
                    p.line(q, .9, '#7a1c24')
            elif k == 3:                                               # white lilies on wine red
                for s in (-1, 1):
                    p.line(spline([(0, 50), (s * 16, 22), (s * 30, -6), (s * 20, -30), (s * 4, -30)]), 3.2, '#5fae6a')
                    p.line(spline([(s * 50, 50), (s * 36, 30), (s * 40, 8)]), 2.6, '#5fae6a')
                    p.leaf(s * 14, 26, -.9 if s > 0 else math.pi + .9, 26, 12, '#4f9e5c', s * .3, '#214f2c', True, .8)
                    for a in (-.62, 0, .62):
                        p.petal(s * 30, -6, -math.pi / 2 + s * .5 + a, 0, 21, 10, '#fff6e4', '#b09a6a', .55, 0, 1.2, .82)
                    p.dot(s * 31, -9, 2.6, '#f0b43a')
                for a in (-.9, -.45, 0, .45, .9):
                    p.petal(0, -14, -math.pi / 2 + a, 0, 30 - 7 * abs(a), 12, '#fff6e4', '#b09a6a', .55, 0, 1.2, .82)
                p.dot(0, -17, 3.4, '#f0b43a')
                p.line(skia.Path().addRect(skia.Rect(-47.5, -47.5, 47.5, 47.5)), 2.0, '#d9a83a')
            elif k == 4:                                               # four quarters that close to a ring
                for a in q4:
                    with p.at(0, 0, a):
                        p.fill(skia.Path().addCircle(-50, -50, 41), '#f5ecd2')
                        p.fill(skia.Path().addCircle(-50, -50, 35), '#1f5f8c')
                        for i in range(4):
                            p.petal(-50, -50, .196 + i * .393, 9, 33, 12, '#f2c04a', '#8a5a18', .62)
                        p.fill(skia.Path().addCircle(-50, -50, 10), '#c8402c')
                p.rosette(0, 0, 12.5, '#fff4e0', '#1c5a58', 6, '#e2a32e')
            else:                                                      # daisies in a chequered edge
                for i in range(10):
                    for y in (-50, 40):
                        p.rect(-50 + i * 10, y, -40 + i * 10, y + 10, '#2f7f5a' if (i + (y > 0)) % 2 else '#f7f0dc')
                        p.rect(y, -50 + i * 10, y + 10, -40 + i * 10, '#2f7f5a' if (i + (y > 0)) % 2 else '#f7f0dc')
                p.rect(-39, -39, 39, 39, '#8fc7c4')
                for x, y, s in ((-16, -14, 19), (17, 6, 20), (-14, 22, 14), (20, -25, 12)):
                    p.rosette(x, y, s, '#fff2d2', '#a87a28', 10, '#e8942a', 0, 1)
            # the raised edge takes the light, the glaze pools beside it
            p.line(skia.Path().addRect(skia.Rect(-49.4, -49.4, 49.4, 49.4)), 1.3, '#4a3a28', .55)
            p.fill(skia.Path().moveTo(-50, -50).lineTo(50, -50).lineTo(-50, 50).close(), '#ffffff', .10)
        return p.image()
    return draw


# ------------------------------------------------------------ words in gold

def couplet(text):
    def draw(size):
        """Five characters down a red board."""
        from art_kit import Pen, letters, random, skia
        w, h = size
        p = Pen(w, h, '#7a0f12')
        p.rect(0, 0, w, h, '#8a1216', 1, ('lin', [(0, 0), (w, 0)], ['#6a0c10', '#9a161a', '#6a0c10']))
        for d, t in ((7, 4.5), (15, 1.4)):
            p.line(skia.Path().addRect(skia.Rect(d, d, w - d, h - d)), t, GOLD)
        r = random.Random(len(text))
        with p.clip(skia.Path().addRect(skia.Rect(16, 16, w - 16, h - 16))):
            for i in range(9):                                         # clouds in the lacquer, hardly to be seen
                cloud(p, w * r.uniform(.24, .76), h * (i + .5) / 9, .62, '#9f1a1e', '#ac2a22', i % 2 == 0)
        s = w * .74
        p.fill(letters(text, 'kai', s, w / 2, 42, down=True, gap=(h - 84 - 5 * s) / 4 / s), GOLD)
        return p.image()
    return draw


def plaque(size):
    """The board over the gate: 'to ask the moon in'."""
    from art_kit import Pen, letters, skia
    w, h = size
    p = Pen(w, h, '#123a34')
    p.rect(0, 0, w, h, '#123a34', 1, ('lin', [(0, 0), (0, h)], ['#0d2c28', '#1a4c42', '#0d2c28']))
    for d, t in ((8, 5), (17, 1.6)):
        p.line(skia.Path().addRRect(skia.RRect.MakeRectXY(skia.Rect(d, d, w - d, h - d), 10, 10)), t, GOLD)
    for x, y, s, f in ((52, h - 32, .72, False), (w - 52, h - 32, .72, True), (54, 38, .6, True), (w - 54, 38, .6, False)):
        cloud(p, x, y, s, '#1f5a4e', GOLD2, f)
    p.fill(letters('邀月', 'kai', h * .72, w / 2, h * .5 + h * .265, gap=.22), GOLD)
    return p.image()


def skirt(size):
    """The satin before the puppets' stage: two lions at play with a ball, and what the art is called."""
    from art_kit import Pen, letters, random, skia, spline, tone
    w, h = size
    p = Pen(w, h, '#a80f1c')
    p.rect(0, 0, w, h, '#b01220', 1, ('lin', [(0, 0), (0, h)], ['#c81a28', '#96101a']))
    r = random.Random(4)
    # a deeper band above with the words, gold on blue
    p.rect(0, 0, w, 66, '#123a7a', 1, ('lin', [(0, 0), (0, 66)], ['#1a4a92', '#0e2c60']))
    for y, t in ((3, 3), (63, 4), (69, 1.4)):
        p.rect(0, y - t / 2, w, y + t / 2, GOLD)
    p.fill(letters('掌中乾坤', 'songblack', 46, w / 2, 50, gap=.75), GOLD)
    for x in (62, w - 62):
        bloom(p, x, 33, 25, '#e8718f', r)

    def lion(x, y, s, body, mane, flip):
        with p.at(x, y, math.pi if flip else 0, s, flip):
            q = spline([(-74, 34), (-70, 2), (-44, -20), (-8, -22), (22, -12), (28, 22), (14, 34), (-8, 22), (-36, 24), (-50, 36)], True)
            p.fill(q, body, 1, ('lin', [(0, -24), (0, 36)], [tone(body, 1.3), tone(body, .8)]))
            p.line(q, 2.2, GOLD)
            for a, b in ((-60, 34), (-26, 26), (4, 30), (20, 26)):
                p.fill(spline([(a - 8, b - 10), (a + 8, b - 10), (a + 12, b + 14), (a - 8, b + 16)], True), body)
                p.line(spline([(a - 8, b + 14), (a, b + 9), (a + 5, b + 15), (a + 12, b + 12)]), 2, GOLD)
            for i in range(6):                                         # the tail
                t = 1.9 + i * .30
                p.petal(-74, -4, math.pi + t - 2.3, 2, 40, 15, mane, GOLD, .7, 0, 1.3, .8, 1.4)
            for i in range(15):                                        # curls round the head
                t = math.tau * i / 15
                cx, cy = 42 + 31 * math.cos(t), -22 + 30 * math.sin(t)
                p.dot(cx, cy, 11, mane)
                p.line(spline([(cx + 7 * (1 - u / 10) * math.cos(t + u * .7), cy + 7 * (1 - u / 10) * math.sin(t + u * .7)) for u in range(10)]), 1.7, GOLD)
            p.dot(43, -20, 25, tone(body, 1.25))
            p.fill(spline([(28, -4), (43, -9), (58, -4), (54, 10), (43, 14), (32, 10)], True), '#8a1018')
            p.rect(33, -5, 53, -1, '#fff6e6', r=1)
            for s_ in (-1, 1):
                p.dot(43 + s_ * 11, -26, 7, '#fff8ea')
                p.dot(43 + s_ * 10, -25, 3.6, INK)
                p.line(spline([(43 + s_ * 3, -36), (43 + s_ * 12, -40), (43 + s_ * 21, -33)]), 3.4, GOLD)
            p.fill(spline([(35, -16), (43, -20), (51, -16), (48, -9), (38, -9)], True), GOLD)
    lion(w * .24, 146, 1.0, '#e0a032', '#1f7a5a', False)
    lion(w * .76, 146, 1.0, '#2a7ab0', '#e07a2a', True)
    p.dot(w / 2, 148, 27, GOLD)
    for i in range(6):
        p.petal(w / 2, 148, math.tau * i / 6, 2, 24, 15, ('#c81a28', '#1f7a5a')[i % 2], GOLD, .6)
    for s in (-1, 1):
        for i in range(3):
            p.swell(spline([(w / 2 + s * 24, 140 + i * 8), (w / 2 + s * 50, 122 + i * 12), (w / 2 + s * 70, 138 + i * 10), (w / 2 + s * 88, 124 + i * 12)]), 5, 1, ('#f0c64a', '#e8718f', '#5fc0b0')[i])
    for x in range(20, w - 10, 57):
        cloud(p, x, 206, .5, '#c8303a', GOLD2, x % 2 == 0)
    for i in range(0, w, 4):                                           # the fringe
        p.rect(i, h - 20, i + 2.6, h, '#e6b63e' if i % 8 else '#c98f22')
    p.rect(0, h - 24, w, h - 19, GOLD)
    return p.image()


def frieze(size):
    """A painted beam: a cartouche with a landscape, bands of cloud and lotus in blue and green."""
    from art_kit import Pen, random, skia, spline, tone
    w, h = size
    p = Pen(w, h, '#8e1a16')
    r = random.Random(6)
    p.rect(0, 0, w, h, '#16508a', 1, ('lin', [(0, 0), (0, h)], ['#1c60a0', '#103c6c']))
    n = 6
    for i in range(n):                                                 # coloured lengths that nest into one another
        a = w * i / n
        c = ('#1a6a4c', '#a8261c')[i % 2]
        q = skia.Path().moveTo(a + 14, 4).lineTo(a + w / n - 14, 4).lineTo(a + w / n + 2, h / 2).lineTo(a + w / n - 14, h - 4).lineTo(a + 14, h - 4).lineTo(a - 2, h / 2).close()
        p.fill(q, c, 1, ('lin', [(0, 0), (0, h)], [tone(c, 1.3), tone(c, .85)]))
        for d, t, e in ((0, 3.6, GOLD), (9, 1.4, '#f4e8cf')):
            with p.at(a + w / n / 2, h / 2, 0, 1 - d * .012):
                with p.at(-(a + w / n / 2), -h / 2):
                    p.line(q, t, e)
        x = a + w / n / 2
        if i % 2 == 0:
            p.lotus(x, h * .70, h * .40, -math.pi / 2, '#f2a4b4', '#7a2430')
            for s in (-1, 1):
                p.saz(x + s * 8, h * .70, 0 if s > 0 else math.pi, h * .62, h * .30, '#3f9a62', '#143c28', 5, s)
        else:
            cloud(p, x - 8, h * .5, h * .0125, '#f4e2c0', '#8a4a1c')
            cloud(p, x + 18, h * .72, h * .008, '#8fc0d8', '#1c4a72', True)
    for y in (2, h - 2):
        p.rect(0, y - 2, w, y + 2, GOLD)
    return p.image()


# ------------------------------------------------------------ the puppets

def face(k):
    def draw(size):
        """Round a glove puppet's head, its face in the middle: scholar, heroine, general, monkey king, clown."""
        from art_kit import Pen, skia, spline, tone
        w, h = size
        skin = ('#f6dcc4', '#fae6da', '#c02a20', '#f2c9a0', '#efc29a')[k]
        p = Pen(w, h, HAIR if k != 3 else '#b0721c')
        cx = w / 2
        with p.at(cx, h * .52, 0, h / 110):
            q = spline([(-38, -40), (0, -47), (38, -40), (41, 0), (33, 34), (0, 52), (-33, 34), (-41, 0)], True)
            p.fill(q, skin, 1, ('rad', [(-8, -10), 60], [tone(skin, 1.1), skin, tone(skin, .84)]))
            brow, eye = INK, INK
            if k == 1:
                for s in (-1, 1):
                    p.dot(s * 20, 8, 12, '#f08a96', .55, None, 5)
            if k == 0:
                for s in (-1, 1):
                    p.dot(s * 21, 9, 10, '#f0a08a', .45, None, 4)
            if k == 2:                                                 # red for a loyal man
                for s in (-1, 1):
                    p.fill(spline([(s * 6, -16), (s * 18, -26), (s * 34, -28), (s * 30, -19), (s * 16, -14)], True), INK)
                    p.line(spline([(s * 5, 14), (s * 14, 20), (s * 16, 30)]), 2, '#7a1010')
                p.line(spline([(0, -44), (0, -26)]), 5, GOLD2)
            if k == 3:                                                 # a heart of red round the eyes
                p.fill(spline([(0, -30), (16, -36), (32, -20), (30, 2), (14, 14), (6, 22), (0, 26), (-6, 22), (-14, 14), (-30, 2), (-32, -20), (-16, -36)], True), '#c8241c')
                p.fill(spline([(0, 8), (15, 18), (18, 34), (0, 44), (-18, 34), (-15, 18)], True), '#fbe6c8')
                for s in (-1, 1):
                    p.dot(s * 14, -10, 9.5, '#f6cc4a')
            if k == 4:                                                 # white round the nose for one who makes you laugh
                p.fill(spline([(0, -16), (13, -8), (15, 8), (0, 18), (-15, 8), (-13, -8)], True), '#fffaf0')
            for s in (-1, 1):
                x, y = s * 14, -8
                p.fill(spline([(x - 9, y + 1), (x, y - 5), (x + 9, y - 1 - s), (x + 1, y + 4)], True), '#fffaf2')
                p.dot(x + 1, y - .5, 3.9, eye)
                p.dot(x + 2, y - 2, 1.2, '#ffffff')
                p.line(spline([(x - 10, y + 1), (x, y - 6), (x + 10, y - 2)]), 2.4, INK)
                if k not in (2, 3):
                    p.swell(spline([(s * 5, -21 + (k == 0)), (s * 15, -27), (s * 27, -23)]), 3.6 if k != 1 else 2.0, 1.2, brow)
            p.line(spline([(-2, -4), (3, 8), (-3, 11)]), 1.5, tone(skin, .6))
            if k in (0, 1):
                p.fill(spline([(-9, 23), (-3, 20), (0, 22), (3, 20), (9, 23), (0, 30)], True), '#c81e2c')
            elif k == 2:
                p.fill(spline([(-10, 26), (0, 23), (10, 26), (0, 30)], True), '#5a0c0c')
                for s in range(-4, 5):                                 # the beard is painted, five strands of it hang free
                    p.line(spline([(s * 5, 28), (s * 7, 42), (s * 8, 60)]), 4, '#14100e')
            elif k == 3:
                p.line(spline([(-12, 27), (0, 32), (12, 27)]), 2.6, '#7a1c14')
                p.dot(-3, 16, 1.6, '#7a1c14'), p.dot(3, 16, 1.6, '#7a1c14')
            else:
                p.fill(spline([(-14, 24), (0, 27), (14, 24), (6, 36), (-6, 36)], True), '#b01c24')
                p.rect(-6, 25.5, 6, 29, '#fff8ec')
                for s in (-1, 1):
                    p.swell(spline([(s * 3, 21), (s * 14, 19), (s * 21, 26)]), 3, .8, INK)
            if k in (0, 1, 4):                                         # hair drawn to a parting
                p.fill(spline([(-44, -50), (0, -56), (44, -50), (43, -14), (35, -30), (0, -40), (-35, -30), (-43, -14)], True), HAIR)
        return p.image()
    return draw


def robe(k):
    def draw(size):
        """The front of a puppet's robe, wide at its foot."""
        from art_kit import Pen, random, skia, spline, tone
        w, h = size
        c, trim, d = (('#3a7ab8', '#f4ecd8', '#cfe2f2'), ('#e86a92', '#5fc0b0', '#fff0dc'), ('#1c6a48', '#c8241c', '#f0c64a'), ('#e8a82a', '#c8241c', '#8a1c14'), ('#6a4a9a', '#e8a82a', '#f0c8d8'))[k]
        p = Pen(w, h, c)
        p.rect(0, 0, w, h, c, 1, ('lin', [(0, 0), (0, h)], [tone(c, 1.15), tone(c, .8)]))
        r = random.Random(k)
        for i in range(3):                                             # the hem: waves and rocks in stripes
            for q in range(9):
                x = w * (q + .5 * (i % 2)) / 8
                p.dot(x, h - 2 - 9 * i, 15 - i * 2, (trim, d, GOLD)[i])
                p.dot(x, h - 2 - 9 * i, 9 - i * 2, c)
        if k == 2:                                                     # scales of armour
            for j in range(9):
                for i in range(11):
                    x, y = w * (i + .5 * (j % 2)) / 10, 20 + j * 15
                    p.fill(skia.Path().moveTo(x - 10, y).lineTo(x + 10, y).lineTo(x + 10, y + 7).quadTo(x, y + 20, x - 10, y + 7).close(), tone(GOLD2, .85 + .3 * ((i + j) % 2)))
                    p.line(skia.Path().moveTo(x - 10, y + 7).quadTo(x, y + 20, x + 10, y + 7), 1.3, '#5a3a10')
        elif k == 3:                                                   # tiger skin round the monkey's waist
            for i in range(15):
                for j in range(3):
                    x, y = w * (i + .5 * (j % 2)) / 14 + r.uniform(-3, 3), h * (.44 + .115 * j)
                    p.swell(spline([(x, y), (x + r.uniform(-6, 6), y + 11), (x + r.uniform(-4, 4), y + 23)]), 1, 1, '#3a1c0c', mid=6, n=10)
        else:
            for x, y, R in ((w * .26, h * .50, 21), (w * .74, h * .50, 21), (w * .5, h * .70, 24), (w * .5, h * .30, 15)):
                bloom(p, x, y, R, d if k != 1 else '#fff0dc', r)
        for s in (-1, 1):                                              # the collar crosses, and runs down to the hem
            p.line(spline([(w / 2 + s * 26, -2), (w / 2 + s * 6, h * .20), (w / 2 - s * 1, h * .30)]), 11, trim)
            p.line(spline([(w / 2 + s * 26, -2), (w / 2 + s * 6, h * .20), (w / 2 - s * 1, h * .30)]), 2, GOLD)
        p.rect(0, h * .335, w, h * .40, trim)                          # the belt
        for y in (.335, .40):
            p.rect(0, h * y - 1.5, w, h * y + 1.5, GOLD)
        p.dot(w / 2, h * .367, h * .035, GOLD)
        p.dot(w / 2, h * .367, h * .021, JADE)
        p.rect(w / 2 - 7, h * .40, w / 2 + 7, h - 26, trim)
        for s in (-7, 7):
            p.rect(w / 2 + s - 1, h * .40, w / 2 + s + 1, h - 26, GOLD)
        return p.image()
    return draw


# ------------------------------------------------------------ who is out tonight

def head(p, x, y, style, hair=HAIR, skin=SKIN, k=1.0):
    """A head looking to the right, 26 high, its middle at x, y."""
    from art_kit import skia, spline, tone
    with p.at(x, y, 0, k):
        if style == 'long':
            p.fill(spline([(-12, -10), (-2, -17), (8, -14), (4, 0), (2, 22), (-8, 32), (-18, 28), (-17, 6)], True), hair)
        p.rect(-5, 6, 5, 22, tone(skin, .84))
        p.dot(0, 0, 13, skin, 1, ('rad', [(4, -3), 18], [tone(skin, 1.12), skin, tone(skin, .78)]))
        p.fill(spline([(11.6, -3), (15.4, 2.2), (11.6, 4)], True), skin)
        p.dot(8.6, -1.6, 1.3, '#2a1a14')
        p.line(spline([(7.4, 7.2), (10.8, 6.4)]), 1.3, '#b0584a')
        if style == 'cap':
            p.fill(spline([(-13, -3), (-13, -13), (0, -18), (11, -13), (12, -6)], True), '#6a5440')
            p.fill(spline([(6, -9), (20, -6), (20, -3), (6, -5)], True), '#54422f')
            p.fill(spline([(-13, -4), (-5, -5), (-6, 5), (-12, 5)], True), '#c8c2b8')
        else:
            p.fill(spline([(-14, 7), (-15.5, -6), (-6, -17), (7, -16), (13, -8), (5, -7), (-1, -1), (-4, 7), (-9, 13 if style == 'bob' else 9)], True), hair, 1, ('lin', [(-12, -16), (8, 6)], [tone(hair, 1.9), hair]))
        if style == 'bun':
            p.dot(-9, -17, 7.5, hair)
            p.dot(-11, -19, 2.4, '#e8506a')
        if style == 'tail':
            p.swell(spline([(-11, -10), (-24, -4), (-24, 18)]), 8, 3, hair)
            p.dot(-13, -9, 2.6, '#f0c64a')
        if style == 'bob':
            p.fill(spline([(-15, -4), (-4, -4), (-4, 11), (-15, 13)], True), hair)


def legs(p, kind, c, shoe, step=17):
    """From the hip at -112 to the ground."""
    from art_kit import poly, spline, tone
    for s, k in ((-1, .68), (1, 1.0)):
        x = step * s
        if kind == 'long':
            p.fill(spline([(-10 + 2 * s, -112), (9 + 3 * s, -112), (x + 8, -54), (x + 6 + 6 * s, -7), (x - 5 + 6 * s, -7), (x - 8, -56)], True), tone(c, k))
        else:
            low = tone(SKIN, .92 * k + .06)
            p.fill(spline([(x * .5 - 7, -80), (x * .5 + 7, -80), (x + 6, -44), (x + 3 + 6 * s, -8), (x - 4 + 6 * s, -8), (x - 6, -46)], True), low)
        p.fill(spline([(x - 6 + 6 * s, -11), (x + 6 + 6 * s, -11), (x + 19 + 6 * s, -3.5), (x + 18 + 6 * s, 0), (x - 7 + 6 * s, 0)], True), tone(shoe, .75 + .25 * k))
    if kind == 'skirt':
        q = spline([(-13, -134), (13, -134), (23, -90), (30, -52), (0, -47), (-30, -52), (-20, -92)], True)
        p.fill(q, c, 1, ('lin', [(-28, 0), (28, 0)], [tone(c, .7), c, tone(c, 1.25)]))
        for i in range(-3, 4):
            p.line(spline([(i * 3.2, -130), (i * 5.6, -90), (i * 8.2, -51)]), 1, tone(c, .6), .8)
    elif kind == 'short':
        p.fill(spline([(-14, -126), (14, -126), (20, -84), (4, -80), (0, -92), (-6, -80), (-20, -84)], True), c, 1, ('lin', [(-20, 0), (20, 0)], [tone(c, .7), tone(c, 1.2)]))


def top(p, c, near, long_=-112, sleeve='short', kind=None):
    """A shirt, the arm next to you going to `near` (elbow, hand), the other just seen."""
    from art_kit import poly, spline, tone
    q = spline([(-15, -186), (0, -194), (14, -186), (19, -150), (16, long_), (-16, long_), (-19, -150)], True)
    p.fill(q, c, 1, ('lin', [(-20, 0), (20, 0)], [tone(c, .66), c, tone(c, 1.25)]))
    if kind == 'stripes':
        with p.clip(q):
            for i in range(9):
                p.line(spline([(-22, -186 + i * 9.5), (0, -183 + i * 9.5), (22, -186 + i * 9.5)]), 3.4, '#f4f0e6')
    if kind == 'apron':
        p.fill(spline([(2, -176), (15, -174), (19, -140), (22, long_ + 22), (-2, long_ + 20)], True), '#f2ead8')
    e, f = near
    a = (2, -180)
    if sleeve == 'long':
        p.swell(spline([a, e, f]), 13, 8, tone(c, .88), 1, 16)
    else:
        p.swell(spline([a, e, f]), 9, 6, SKIN, 1, 16)
        m = (a[0] + (e[0] - a[0]) * .72, a[1] + (e[1] - a[1]) * .72)
        p.swell(spline([a, ((a[0] + m[0]) / 2, (a[1] + m[1]) / 2), m]), 14, 13, tone(c, .88), 1, 10)
    p.dot(*f, 4.6, SKIN)


def tea(p, x, y, k=1.0, c='#d8a878'):
    """A cup of milk tea with its pearls and straw."""
    from art_kit import poly
    with p.at(x, y, .08, k):
        p.line(poly([(2, -14), (6, -31)], False), 3.2, '#f0506a')
        p.fill(poly([(-7.5, -14), (7.5, -14), (5.6, 9), (-5.6, 9)]), c)
        for i in range(7):
            p.dot(-4 + (i % 4) * 2.7, 7 - 3 * (i // 4), 1.6, '#2a160e')
        p.rect(-8.4, -16.5, 8.4, -13.4, '#fff4e4', r=1.5)


def walker(k):
    def draw(size):
        """One of those who stroll through the market."""
        from art_kit import Pen, poly, skia, spline, tone
        w, h = size
        p = Pen(w, h)
        u = h / 318
        with p.at(w * .45, h, 0, u):
            if k == 0:                                                 # a girl with a cup of tea
                legs(p, 'skirt', '#d89a2e', '#f4efe6')
                top(p, '#f3ece0', ((15, -158), (28, -160)), -128)
                tea(p, 31, -163, 1.15)
                head(p, 1, -213, 'bun')
                p.line(spline([(-12, -184), (4, -160), (10, -132)]), 2.2, '#7a4a2a')
                p.fill(spline([(2, -134), (22, -134), (23, -112), (1, -112)], True), '#a8502e')
            elif k == 1:                                               # a boy with his rucksack and a skewer
                legs(p, 'long', '#3d4f74', '#e8e4dc')
                p.fill(spline([(-14, -186), (-34, -180), (-38, -146), (-30, -124), (-14, -126)], True), '#d2502c', 1, ('lin', [(-38, 0), (-12, 0)], ['#8a2f1a', '#e0683c']))
                p.rect(-34, -156, -18, -134, '#b8431f', r=4)
                top(p, '#2f8a86', ((18, -160), (26, -186)), -110)
                p.line(poly([(24, -178), (36, -214)], False), 2, '#d8b888')
                for i in range(4):
                    p.dot(27.6 + i * 2.7, -189 - i * 8, 5, ('#c8642a', '#e0a03a')[i % 2])
                head(p, 1, -213, 'short', '#241a16')
            elif k == 2:                                               # a father, his small one on his shoulders with a lantern
                legs(p, 'long', '#5a5048', '#4a3a30')
                top(p, '#c8b896', ((12, -168), (10, -196)), -108, 'long')
                head(p, 1, -211, 'short')
                with p.at(-4, -112, 0, .60):
                    p.swell(spline([(6, -178), (20, -166), (24, -138)]), 11, 7, '#3a5a9a')
                    p.fill(spline([(18, -142), (30, -140), (32, -132), (18, -132)], True), '#f4efe6')
                    top(p, '#e84a4a', ((20, -160), (40, -170)), -170 + 40, kind='stripes')
                    head(p, 1, -214, 'bob', k=1.18)
                    p.line(poly([(40, -170), (74, -206)], False), 2.4, '#8a5a30')
                    p.line(poly([(74, -206), (75, -190)], False), 1.4, '#8a5a30')
                p.dot(43, -214, 20, '#ffb84a', .35, None, 8)
                p.dot(43, -214, 9, '#ff7a3a', 1, ('rad', [(43, -214), 10], ['#fff0b0', '#ffb040', '#f0602a']))
                for i in range(-2, 3):
                    p.line(spline([(43 + i * .8, -223), (43 + i * 4, -214), (43 + i * .8, -205)]), .8, '#a83a14')
            elif k == 3:                                               # an old man out for his walk, hands behind him
                legs(p, 'long', '#6a6258', '#2a2420', 11)
                q = ((-22, -156), (-24, -136))
                top(p, '#8fa0a8', q, -106, 'long')
                p.fill(spline([(-13, -186), (0, -192), (13, -184), (17, -150), (15, -108), (2, -108), (4, -150)], True), '#5a4a3a')
                head(p, 3, -211, 'cap')
            elif k == 4:                                               # two friends arm in arm
                with p.at(-19, 0, 0, .97):
                    legs(p, 'short', '#3a5a8a', '#f4efe6', 14)
                    top(p, '#e05a4a', ((14, -160), (20, -146)), -120, kind='stripes')
                    head(p, 1, -213, 'long', '#4a2a1a')
                with p.at(17, 0):
                    legs(p, 'skirt', '#c02a3a', '#2a2024', 15)
                    top(p, '#c02a3a', ((16, -158), (28, -172)), -126)
                    p.fill(spline([(23, -178), (35, -181), (32, -164), (26, -163)], True), '#f4e6c8')
                    for i, c in enumerate(('#c8822a', '#d89a3a', '#b8702a')):
                        p.dot(26 + i * 3.6, -183 - (i % 2) * 2, 4.4, c)
                    head(p, 1, -213, 'bob')
            else:                                                      # and one whose dog leads the way
                legs(p, 'long', '#e8e0d0', '#a8502e')
                top(p, '#6a4a8a', ((14, -156), (24, -134)), -104, 'long')
                head(p, 1, -213, 'tail')
                p.line(spline([(24, -134), (44, -92), (60, -56)]), 1.8, '#c8402c')
                with p.at(66, 0, 0, .92):
                    q = spline([(-34, -40), (-10, -48), (10, -50), (20, -66), (30, -68), (40, -58), (50, -53), (46, -46), (32, -44), (22, -32), (-8, -26), (-32, -28)], True)
                    p.fill(q, '#d8924a', 1, ('lin', [(0, -68), (0, -26)], ['#eab070', '#b87232']))
                    p.fill(spline([(20, -64), (18, -80), (30, -68)], True), '#b87232')
                    p.fill(spline([(24, -44), (40, -46), (34, -34), (18, -30)], True), '#f8ecd8')
                    p.dot(35, -58, 1.8, INK), p.dot(50, -52, 2.4, INK)
                    p.line(spline([(-33, -36), (-46, -50), (-40, -64), (-28, -58)]), 8, '#d8924a')
                    for x, d in ((-28, -6), (-20, 5), (8, -6), (16, 6)):
                        p.swell(spline([(x, -32), (x + d * .4, -16), (x + d, -2)]), 8, 5, '#c8823c', 1, 10)
        return p.image()
    return draw


def crowd(k):
    def draw(size):
        """A knot of people before a stall, further off."""
        from PIL import Image
        import numpy as np
        w, h = size
        im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
        who = (((4, .02, False), (1, .20, True), (3, .36, False), (0, .54, True), (2, .70, False)), ((5, .00, True), (0, .21, False), (4, .38, True), (1, .55, False), (3, .74, True)))[k]
        tall = (1.0, .95, .97, .90, .98)
        for j, (i, x, flip) in enumerate(who):
            hh = round(h * tall[j] * (318 / 318))
            ww = round(hh * 190 / 330)
            q = walker(i)((190, 330)).resize((ww, hh), Image.LANCZOS)
            if flip:
                q = q.transpose(Image.FLIP_LEFT_RIGHT)
            a = np.asarray(q).astype(np.float32)
            a[..., :3] *= (.82, .72, .66)                              # in the shade of the awnings
            im.alpha_composite(Image.fromarray(a.astype(np.uint8), 'RGBA'), (round(x * w), h - hh))
        return im
    return draw


# ------------------------------------------------------------ the ridges of the roofs

def dragon(size):
    """A dragon of cut porcelain, chasing the pearl on a temple's ridge; it looks to the right."""
    from art_kit import Pen, poly, random, skia, spline, walk
    w, h = size
    p = Pen(w, h)
    r = random.Random(12)
    with p.at(0, 0, 0, w / 420):
        way = spline([(20, 150), (46, 96), (92, 82), (122, 122), (150, 160), (196, 150), (212, 100), (244, 66), (292, 74), (318, 96)])
        P = walk(way, 90)
        for i, (x, y, a, s) in enumerate(P[4:-6]):                     # the fins along its back
            if i % 3 == 0:
                p.petal(x, y, a - 1.9, 8, 31 - 9 * abs(s - .5), 13, ('#f0b83a', '#e8622c')[i // 3 % 2], '#7a2c10', .5, 0, 1.3, .8, 1)
        for q, (wide, c) in enumerate(((36, '#0f4a3a'), (31, '#1f8a62'), (13, '#f2d68a'))):
            off = 0 if q < 2 else 8                                    # the last is its belly
            L, R = [], []
            for x, y, a, s in P:
                t = wide / 2 * (.34 + .66 * math.sin(math.pi * min(1, .16 + s * .9)) ** .6)
                nx, ny = -math.sin(a), math.cos(a)
                L.append((x + nx * (t + off), y + ny * (t + off)))
                R.append((x + nx * (off - t), y + ny * (off - t)))
            p.fill(poly(L + R[::-1]), c)
        for i, (x, y, a, s) in enumerate(P[3:-3]):                     # its scales: chips of bowls, set overlapping
            for j in (-9, -2.5):
                q = (x - math.sin(a) * j, y + math.cos(a) * j)
                p.petal(*q, a + math.pi, -2, 9, 8.5, ('#35b07c', '#8fd8a8', '#2a9a8a')[(i + int(j)) % 3], '#0f4a3a', .4, 0, 1.4, .8, .8)
        for x, y, a, s_ in ((112, 118, 1.7, 1), (238, 78, 1.0, 1), (176, 160, 1.5, -1)):   # legs and claws
            q = [(x, y), (x + 20 * math.cos(a), y + 20 * math.sin(a)), (x + 20 * math.cos(a) + s_ * 16, y + 20 * math.sin(a) + 14)]
            p.swell(spline(q), 15, 8, '#1f8a62')
            for t in (-.5, .1, .7):
                p.swell(spline([q[2], (q[2][0] + 9 * math.cos(t + .5) * s_, q[2][1] + 9 * math.sin(t + .5)), (q[2][0] + 14 * math.cos(t + 1.0) * s_, q[2][1] + 14 * math.sin(t + 1.0))]), 5, 1, '#f2d68a')
        for i in range(5):                                             # the tail spreads
            p.petal(24, 146, 1.2 + i * .42, 0, 40, 14, ('#e8622c', '#f0b83a')[i % 2], '#7a2c10', .6, 0, 1.3, .8, 1)
        # the head
        with p.at(326, 100, .12, 1.12):
            for i in range(7):                                         # its mane streams back
                p.swell(spline([(-14, -4 + i * 3), (-40 - i * 3, -30 + i * 11), (-62, -28 + i * 14)]), 9, 1.4, ('#d23a2c', '#f0b83a')[i % 2])
            p.fill(spline([(-22, -6), (-10, -24), (16, -26), (36, -18), (56, -22), (62, -10), (44, -4), (22, 0), (44, 8), (42, 18), (16, 20), (-10, 16)], True), '#1f8a62', 1, ('lin', [(0, -26), (0, 20)], ['#46c48c', '#14664a']))
            p.fill(spline([(20, 0), (46, -3), (42, 8), (22, 9)], True), '#c8241c')
            for i in range(5):
                p.fill(skia.Path().moveTo(24 + i * 6, -2).lineTo(28 + i * 6, -2.4).lineTo(26 + i * 6, 3).close(), '#fff6e0')
            p.dot(14, -14, 6.5, '#fff6e0'), p.dot(15.5, -14, 3.2, INK)
            p.line(spline([(4, -20), (14, -25), (24, -19)]), 4, '#f0b83a')
            for a0 in (0, 1):                                          # horns and whiskers
                p.swell(spline([(-2 + a0 * 8, -22), (-14 + a0 * 8, -40), (-30 + a0 * 8, -44)]), 6, 1.6, '#f2d68a')
                p.swell(spline([(56, -14 + a0 * 6), (74, -26 + a0 * 16), (92, -18 + a0 * 18)]), 3, .8, '#f0b83a')
            for i in range(5):
                p.swell(spline([(14 + i * 5, 18), (12 + i * 6, 30), (4 + i * 6, 38)]), 4, .8, '#d23a2c')
    return p.image()


def pearl(size):
    """The burning pearl between two dragons."""
    from art_kit import Pen, spline
    w, h = size
    p = Pen(w, h)
    with p.at(w / 2, h * .62, 0, w / 120):
        for i in range(9):
            a = -math.pi / 2 + (i - 4) * .36
            L = 58 - 6 * abs(i - 4)
            p.petal(0, 0, a, 8, L, 21, ('#e8462a', '#f59a2a')[i % 2], '#8a1c10', .45, 0, 1.4, .8, 1.2)
        p.dot(0, 0, 24, '#f2c84a')
        p.dot(0, 0, 20, '#d8402a', 1, ('rad', [(-6, -7), 26], ['#fff0c0', '#f0803a', '#b0201c']))
        for i in range(8):
            p.dot(22 * math.cos(i * math.tau / 8), 22 * math.sin(i * math.tau / 8), 2.2, '#fff6e0')
    return p.image()


def ridge(size):
    """What runs along a ridge: peonies and birds of cut porcelain between two mouldings."""
    from art_kit import Pen, random, tone
    w, h = size
    p = Pen(w, h, '#e8dcc0')
    r = random.Random(3)
    p.rect(0, 0, w, h, '#2f9a9a', 1, ('lin', [(0, 0), (0, h)], ['#3fb0a8', '#1c7476']))
    for i in range(9):
        x = w * (i + .5) / 9
        for a in (-.5, .5, math.pi - .5, math.pi + .5):
            p.leaf(x, h * .5, a, h * .62, h * .28, ('#2f8a4c', '#58b060')[i % 2], .2, '#16482a', True, .8)
        bloom(p, x, h * .5, h * .33, ('#e8506a', '#f2c44a', '#f6e8e0')[i % 3], r)
    for y in (0, h - 9):
        p.rect(0, y, w, y + 9, '#c8402c')
        p.rect(0, y + 3.5, w, y + 5.5, '#f2d68a')
    return p.image()


# ------------------------------------------------------------ green things and paper things

def bamboo(size):
    """A spray of bamboo leaves."""
    from art_kit import Pen, random, spline
    w, h = size
    p = Pen(w, h)
    r = random.Random(5)
    with p.at(0, 0, 0, w / 200):
        for x0, y0, x1, y1 in ((6, 30, 150, 84), (40, 40, 96, 160), (86, 58, 186, 150)):
            p.line(spline([(x0, y0), ((x0 + x1) / 2 + 6, (y0 + y1) / 2 - 10), (x1, y1)]), 2.2, '#6a8a3a')
            for i in range(8):
                t = (i + .6) / 8
                x, y = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t - 9 * math.sin(math.pi * t)
                a = math.atan2(y1 - y0, x1 - x0) + (.95 if i % 2 else -.5) + r.uniform(-.2, .3)
                p.leaf(x, y, a, r.uniform(34, 52), 10, ('#4f8a3c', '#6fa04a', '#3a7434')[i % 3], r.uniform(-.08, .2), '#2a5424', True, .6)
    return p.image()


def willow(size):
    """The crown of a willow: boughs that arch over, and the long tips that hang from them. The moon lights its left. The strands
    lie over a dark mass of their own, so that from afar they stay one soft crown."""
    from art_kit import Pen, blend, random, spline, walk
    w, h = size
    p = Pen(w, h)
    r = random.Random(5)
    foot, n = (w * .52, h * 1.02), 30
    hang = []
    for k, i in enumerate(sorted(range(n), key=lambda i: (i * 11) % n)):   # from the back of the crown to the front
        u = -1 + 2 * (i + .5) / n + r.uniform(-.05, .05)
        far = k / n
        top, reach = h * (.05 + .20 * u * u + .16 * far + r.uniform(0, .05)), w * .47 * u
        end = (w * .5 + reach, h * (.26 + .30 * abs(u) ** 1.6 + .16 * far))
        bough = spline([foot, (foot[0] + (w * .5 + reach * .30 - foot[0]) * .9, top + h * .22), (w * .5 + reach * .62, top), end])
        pts = walk(bough, 40)
        for m in range(14):
            x, y, *_ = pts[min(len(pts) - 1, int(40 * (.40 + .60 * m / 13)))]
            L = min(h * .99 - y, h * (.16 + .30 * m / 13) * r.uniform(.75, 1.25))
            if L < 12:
                continue
            dx = u * 9 + r.uniform(-5, 5)
            hang.append((spline([(x, y), (x + dx * .8, y + L * .30), (x + dx, y + L)]), L, (.12 + .52 * (1 - y / h) + .22 * (1 - x / w)) * (.45 + .55 * far) * r.uniform(.86, 1.10)))
    for way, L, lum in hang:
        p.line(way, 15, '#14261c', 1)
    for way, L, lum in hang:
        c = blend('#1a3022', '#93b87c', max(0.0, min(1.0, lum)))
        p.line(way, 1.0, c)
        for q, (a, b, t, _) in enumerate(walk(way, max(3, int(L / 5.0)))):
            g = 1 if q % 2 else -1
            p.leaf(a, b, t + g * r.uniform(.12, .42), r.uniform(10, 15), 3.0, c, g * .10, None, False)
    return p.image()


def citrus(size):
    """Leaves and small oranges of a kumquat."""
    from art_kit import Pen, random, tone
    w, h = size
    p = Pen(w, h)
    r = random.Random(9)
    with p.at(w / 2, h / 2, 0, w / 150):
        for ring, (n, R) in enumerate(((15, 40), (12, 24), (7, 8))):
            for i in range(n):
                a = math.tau * i / n + r.uniform(-.2, .2)
                p.leaf(R * math.cos(a) * .9, R * math.sin(a) * .9, a + r.uniform(-.5, .5), r.uniform(26, 34), 15, ('#2f6b34', '#3f8240', '#56984c')[(i + ring) % 3], r.uniform(-.2, .2), '#1c4422', True, .7)
        for x, y, s in ((-26, -18, 11), (22, -30, 10), (32, 14, 11.5), (-8, 26, 11.5), (4, -4, 10), (-40, 22, 9)):
            p.dot(x, y, s, '#f08a1c', 1, ('rad', [(x - s * .35, y - s * .4), s * 1.5], ['#ffd27a', '#f59a24', '#c85a10']))
            p.dot(x + s * .1, y - s * .75, 1.3, '#4a6a24')
    return p.image()


def slips(size):
    """Wooden slips with what the stall sells and what it costs."""
    from art_kit import Pen, letters, random, skia, tone
    w, h = size
    p = Pen(w, h)
    r = random.Random(2)
    items = (('蚵仔煎', '七十'), ('滷肉飯', '四十'), ('牛肉麵', '一百二'), ('豆花', '四十五'), ('刈包', '六十'), ('花枝丸', '五十'), ('青草茶', '三十'), ('胡椒餅', '五十五'), ('地瓜球', '四十'))
    n = len(items)
    for i, (a, b) in enumerate(items):
        x0 = w * i / n + 3
        x1 = w * (i + 1) / n - 3
        c = ('#d8b078', '#e0bc88', '#cfa468')[i % 3]
        p.rect(x0, 2, x1, h - 2, c, 1, ('lin', [(x0, 0), (x1, 0)], [tone(c, .86), tone(c, 1.12), tone(c, .9)]), r=3)
        for j in range(6):
            y = r.uniform(x0 + 3, x1 - 3)
            p.line(skia.Path().moveTo(y, 4).lineTo(y + r.uniform(-1.5, 1.5), h - 4), .7, tone(c, .74), .6)
        s = min((x1 - x0) * .74, (h * .56) / len(a))
        p.fill(letters(a, 'kai', s, (x0 + x1) / 2, 15, down=True, gap=.05), INK)
        s = min((x1 - x0) * .44, h * .25 / len(b))
        p.fill(letters(b, 'kai', s, (x0 + x1) / 2, h * .725, down=True, gap=.0), '#a8201a')
        p.dot((x0 + x1) / 2, 8, 2, '#4a3018')
    return p.image()


def poster(k):
    def draw(size):
        """An old printed bill, a little faded."""
        from art_kit import Pen, letters, random, skia, spline, tone
        w, h = size
        p = Pen(w, h, '#f0dfb8')
        r = random.Random(k)
        if k == 0:                                                     # fruit of the island
            p.rect(10, 10, w - 10, h - 10, '#1f7a78', 1, ('rad', [(w / 2, h * .46), h * .6], ['#f6d27a', '#e88a3a', '#1f7a78']))
            for i in range(20):
                a = math.tau * i / 20
                q = skia.Path().moveTo(w / 2, h * .46).lineTo(w / 2 + 300 * math.cos(a - .07), h * .46 + 300 * math.sin(a - .07)).lineTo(w / 2 + 300 * math.cos(a + .07), h * .46 + 300 * math.sin(a + .07)).close()
                with p.clip(skia.Path().addRect(skia.Rect(10, 10, w - 10, h - 10))):
                    p.fill(q, '#ffe9a8', .35)
            with p.at(w * .5, h * .60, 0, h / 330):                    # a pineapple among bananas
                for s in (-1, 1):
                    for i in range(4):                                 # four to a hand, each with its dark tip
                        x0, y0 = s * (22 + i * 5), 58 - i * 2
                        x1, y1 = s * (52 + i * 9), 50 - i * 13
                        x2, y2 = s * (66 + i * 7), 22 - i * 21
                        way = spline([(x0, y0), (x1, y1), (x2, y2)])
                        p.swell(way, 9, 5, '#6a4410', 1, 24, 20)
                        p.swell(way, 7, 3.4, ('#f6cf3e', '#eebc30')[i % 2], 1, 24, 17.4)
                        p.swell(spline([(x0 + s, y0 - 4), (x1 - s * 2, y1 - 4), (x2 - s * 2, y2 + 2)]), 1, 1, '#fff0a0', .8, 18, 3.4)
                        p.dot(x2, y2, 3.2, '#4a2c0c')
                for i in range(11):
                    a = -math.pi / 2 + (i - 5) * .24
                    p.leaf(0, -34, a, 74 - 5 * abs(i - 5), 15, ('#3f8a48', '#58a458')[i % 2], (i - 5) * .06, '#1c4a26', True, .9)
                q = spline([(0, -44), (32, -28), (39, 14), (26, 52), (0, 62), (-26, 52), (-39, 14), (-32, -28)], True)
                p.fill(q, '#e8982a', 1, ('lin', [(-40, 0), (40, 0)], ['#c8701c', '#f6bc48', '#b8601a']))
                with p.clip(q):
                    for j in range(-9, 10):
                        for s in (-1, 1):
                            p.line(skia.Path().moveTo(j * 12 - s * 60, -60).lineTo(j * 12 + s * 60, 70), 1.6, '#8a4a14')
                p.line(q, 1.8, '#6a3410')
            p.rect(10, 10, w - 10, 54, '#c8301f')
            p.fill(letters('寶島水果', 'songblack', 34, w / 2, 44, gap=.12), '#fff0c8')
            p.fill(letters('FORMOSA FRUIT', 'limelight', 21, w / 2, h - 22), '#fff0c8')
        else:                                                          # the market itself
            p.rect(10, 10, w - 10, h - 10, '#1c2c5a', 1, ('lin', [(0, 10), (0, h)], ['#16204a', '#4a2c6a', '#d8603a']))
            p.dot(w * .5, h * .36, h * .165, '#f8e6b0')
            p.dot(w * .5, h * .36, h * .20, '#f8e6b0', .22)
            for x, s in ((.16, .8), (.84, .8), (.30, 1.05), (.70, 1.05)):
                y = h * (.24 if s < 1 else .33)
                p.line(skia.Path().moveTo(w * x, 10).lineTo(w * x, y), 1.4, '#e8b84a')
                q = spline([(w * x, y), (w * x + 19 * s, y + 9 * s), (w * x + 19 * s, y + 23 * s), (w * x, y + 32 * s), (w * x - 19 * s, y + 23 * s), (w * x - 19 * s, y + 9 * s)], True)
                p.fill(q, '#e8361f', 1, ('rad', [(w * x, y + 16 * s), 24 * s], ['#ff9a4a', '#d8281a']))
                for i in (-1, 0, 1):
                    p.line(spline([(w * x, y), (w * x + i * 12 * s, y + 16 * s), (w * x, y + 32 * s)]), 1, '#8a1410')
                p.line(skia.Path().moveTo(w * x, y + 32 * s).lineTo(w * x, y + 46 * s), 2, '#e8b84a')
            with p.at(w / 2, h * .765, 0, h / 372):                    # a bowl of noodles, steaming, as large as the street
                for s in (-1, 0, 1):
                    p.swell(spline([(s * 24, -38), (s * 24 + 11, -58), (s * 24 - 9, -78), (s * 24 + 6, -98)]), 2, 1, '#fff0d8', .8, 24, 7)
                p.fill(skia.Path().addOval(skia.Rect(-70, -44, 70, -18)), '#e89a3a')
                for i in range(9):
                    p.line(spline([(-58 + i * 13, -30), (-50 + i * 13, -38), (-40 + i * 13, -28)]), 3, '#fbe2a0')
                p.dot(-22, -34, 10, '#fff8e8'), p.dot(-22, -34, 5, '#f0a02a')
                p.fill(skia.Path().moveTo(-74, -32).cubicTo(-70, 16, -40, 34, 0, 34).cubicTo(40, 34, 70, 16, 74, -32).cubicTo(50, -12, -50, -12, -74, -32).close(), '#f4efe2', 1, ('lin', [(-74, 0), (74, 0)], ['#d8d0bc', '#fffaf0', '#c8c0ac']))
                for i in range(6):
                    p.rosette(-50 + i * 20, 6 - 5 * abs(i - 2.5) + 5, 8, '#2a5aa8', '#16346a', 5, '#c8301f', .1, 1)
                for d in (0, 9):
                    p.line(skia.Path().moveTo(20 + d, -40).lineTo(92 + d * .4, -96 + d), 3.6, '#7a2418')
            p.rect(10, 10, w - 10, 12, '#e8b84a')
            p.fill(letters('台北夜市', 'heiblack', 39, w / 2, h * .165, gap=.06), '#ffd86a')
            p.fill(letters('TAIPEI NIGHT MARKET', 'bebas', 25, w / 2, h - 21, gap=.05), '#ffe9b8')
        p.line(skia.Path().addRect(skia.Rect(6, 6, w - 6, h - 6)), 2, '#8a5a2a')
        for i in range(140):                                           # wear
            p.dot(r.uniform(0, w), r.uniform(0, h), r.uniform(.4, 1.6), '#f6e8c8', .3)
        return p.image()
    return draw


def dish(size):
    """An oyster omelette on its plate, as you look down on it."""
    from art_kit import Pen, random, spline
    w, h = size
    p = Pen(w, h)
    r = random.Random(1)
    with p.at(w / 2, h / 2, 0, w / 130):
        p.dot(0, 0, 64, '#f4f0e4', 1, ('rad', [(0, 0), 64], ['#fffaf0', '#f4f0e4', '#cfc8b8']))
        p.line(__import__('art_kit').skia.Path().addCircle(0, 0, 57), 3, '#2a6aa8')
        q = spline([(47 * math.cos(i * math.tau / 11) * r.uniform(.84, 1.02), 43 * math.sin(i * math.tau / 11) * r.uniform(.84, 1.02)) for i in range(11)], True)
        p.fill(q, '#f0c44a', 1, ('rad', [(-8, -8), 56], ['#fff0b0', '#f2c040', '#c8842a']))
        p.fill(spline([(-30, -6), (-8, -26), (24, -18), (34, 6), (10, 26), (-20, 20)], True), '#f6efd8', .75)
        for i in range(9):
            a, s = r.uniform(0, 6.3), r.uniform(4, 34)
            p.leaf(s * math.cos(a), s * math.sin(a), r.uniform(0, 6), 17, 9, '#4f9a3c', .3, '#2a6a24', False, .6)
        for i in range(7):
            a, s = i * .9, 14 + 12 * (i % 2)
            p.fill(spline([(s * math.cos(a) + 7 * math.cos(t), s * math.sin(a) + 5 * math.sin(t)) for t in (0, 1.2, 2.5, 3.8, 5.0)], True), '#8a8a7c')
            p.dot(s * math.cos(a) - 2, s * math.sin(a) - 2, 2, '#e8e4d4')
        p.swell(spline([(-34, -20), (-6, 4), (-20, 22), (14, 6), (34, 22), (24, -10)]), 5, 4, '#d8361c', .9, 50, 7)
    return p.image()


ART_ = dict(hakka=(hakka, 460, 460), skirt=(skirt, 620, 236), dragon=(dragon, 420, 210), frieze=(frieze, 700, 84), ridge=(ridge, 640, 74), plaque=(plaque, 360, 152),
            **{f'tile{i}': (majolica(i), 152, 152) for i in range(6)}, line0=(couplet('花市燈如晝'), 116, 560), line1=(couplet('月上柳梢頭'), 116, 560),
            **{f'walk{i}': (walker(i), 190, 330) for i in range(6)}, **{f'crowd{i}': (crowd(i), 520, 178) for i in range(2)}, **{f'face{i}': (face(i), 190, 116) for i in range(5)},
            **{f'robe{i}': (robe(i), 190, 200) for i in range(5)}, poster0=(poster(0), 236, 330), poster1=(poster(1), 236, 330), slips=(slips, 400, 150),
            bamboo=(bamboo, 200, 180), willow=(willow, 400, 270), citrus=(citrus, 150, 150), pearl=(pearl, 120, 130), dish=(dish, 130, 130))


# ------------------------------------------------------------ what shines by itself

NIGHT = '#0d0a14'
RED2, SUN, LEAF2 = '#d8241c', '#ffd24a', '#1f7f4a'


def bulbs(p, x0, x1, y, n, r=4.2):
    """A row of bulbs, each with its glow."""
    for i in range(n):
        x = x0 + (x1 - x0) * (i + .5) / n
        p.dot(x, y, r * 2.6, '#ffc25a', .38, None, r)
        p.dot(x, y, r, '#fff3cc')


def board(words, ground, ink, latin=None, font='heiblack', across=False, rim=None):
    def draw(size):
        """A plastic sign with tubes behind it, as every stall has one."""
        from art_kit import Pen, letters, skia, tone
        w, h = size
        p = Pen(w, h, '#201812')
        pale = sum(int(ground[i:i + 2], 16) for i in (1, 3, 5)) > 560
        edge, fat = ('#ffffff', .15) if pale else (tone(ground, .42), .11)
        p.rect(3, 3, w - 3, h - 3, ground, 1, ('lin', [(0, 0), (0, h)] if across else [(0, 0), (w, 0)], [tone(ground, .84), tone(ground, 1.22), tone(ground, 1.22), tone(ground, .84)]), r=4)
        d = 9
        p.line(skia.Path().addRRect(skia.RRect.MakeRectXY(skia.Rect(d, d, w - d, h - d), 5, 5)), 3, rim or ink)
        low = 24 if latin and not across else 0
        room = (w if across else h) - 34 - low
        n = len(words)
        s = min((h if across else w) * (.60 if across and latin else .72), room / n * .99)
        g = max(0.0, (room / n - s) / s * .55)
        if across:
            y = h * (.43 if latin else .5) + s * .365
            for i, c in enumerate(words):
                x = w / 2 + (i - (n - 1) / 2) * s * (1 + g)
                q = letters(c, font, s, x, y)
                p.line(q, s * fat, edge)
                p.fill(q, ink)
        else:
            y = 17 + (room - n * s * (1 + g) + g * s) / 2
            for c in words:
                q = letters(c, font, s, w / 2, y, down=True)
                p.line(q, s * fat, edge)
                p.fill(q, ink)
                y += s * (1 + g)
        if latin:
            size_ = 21 if not across else h * .20
            q = letters(latin, 'bebas', size_, 0, 0, gap=.06)
            k = min(1.0, (w - 34) / q.getBounds().width())
            with p.at(w / 2, h - (18 if not across else h * .13), 0, k):
                p.fill(q, rim or ink)
        return p.image()
    return draw


def banner(size):
    """The great sign over the street: Taipei Night Market, in tubes, with bulbs all round."""
    from art_kit import Pen, letters, skia
    from janso_art import tube
    w, h = size
    p = Pen(w, h, '#3a0806')
    p.rect(0, 0, w, h, '#b01a12', 1, ('lin', [(0, 0), (0, h)], ['#7a100c', '#c4241a', '#7a100c']))
    for d, t, c in ((8, 6, '#ffc84a'), (30, 2.4, '#ffe9a8')):
        p.line(skia.Path().addRRect(skia.RRect.MakeRectXY(skia.Rect(d, d, w - d, h - d), 12, 12)), t, c)
    for y in (19, h - 19):
        bulbs(p, 26, w - 26, y, 44, 4.6)
    for x in (19, w - 19):
        for i in range(8):
            y = 34 + (h - 68) * (i + .5) / 8
            p.dot(x, y, 11, '#ffc25a', .38, None, 5)
            p.dot(x, y, 4.6, '#fff3cc')
    s = h * .56
    for k, c in enumerate('台北夜市'):
        x = w * (.225 + .183 * k)
        q = skia.Simplify(letters(c, 'heiblack', s, x, h * .43 + s * .37))   # strokes that cross are one shape
        p.fill(q, '#ffb82a', .8, blur=13)
        p.fill(q, '#ffcf3a')
        tube(p, q, 2.2, '#fff2b0', .8)
    p.fill(letters('TAIPEI NIGHT MARKET', 'bebas', h * .155, w / 2, h * .865, gap=.16), '#fff6dc')
    for s_ in (-1, 1):                                                 # a red lantern at each end
        x, y, r = w / 2 + s_ * w * .418, h * .46, h * .17
        p.dot(x, y, r * 2, '#ff6a2a', .5, None, 16)
        p.fill(skia.Path().addOval(skia.Rect(x - r * 1.15, y - r, x + r * 1.15, y + r)), '#ff4a24', 1, ('rad', [(x, y), r * 1.2], ['#ffd884', '#ff7a34', '#d82a18']))
        for i in (-2, -1, 0, 1, 2):
            p.line(skia.Path().addArc(skia.Rect(x - r * abs(i) * .55 - .1, y - r, x + r * abs(i) * .55 + .1, y + r), 90 if i < 0 else 270, 180), 1.4, '#a81c10', .8)
        p.rect(x - r * .5, y - r * 1.16, x + r * .5, y - r * .92, '#ffc84a'), p.rect(x - r * .5, y + r * .92, x + r * .5, y + r * 1.16, '#ffc84a')
        p.rect(x - 2, y + r * 1.16, x + 2, y + r * 1.8, '#ffc84a')
    return p.image()


def seller(p, x, y, s, shirt, apron='#f4eee0', cap=None, hair=HAIR, turn=0.0):
    """Head and shoulders of whoever stands behind the counter at y."""
    from art_kit import spline, tone
    with p.at(x, y, 0, s):
        p.fill(spline([(-19, 0), (-18, -26), (-7, -34), (7, -34), (18, -26), (19, 0)], True), shirt, 1, ('lin', [(0, -34), (0, 0)], [tone(shirt, 1.3), tone(shirt, .85)]))
        p.fill(spline([(-9, 0), (-8, -26), (8, -26), (9, 0)], True), apron)
        p.rect(-3.6, -39, 3.6, -31, tone(SKIN, .8))
        p.dot(turn, -47, 9.6, SKIN, 1, ('rad', [(turn, -49), 12], ['#f2c8a4', SKIN, '#b07a58']))
        p.fill(spline([(-10 + turn, -45), (-10 + turn, -55), (turn, -59), (10 + turn, -55), (10 + turn, -45), (6 + turn, -52), (-6 + turn, -52)], True), hair)
        if cap:
            p.fill(spline([(-10.5 + turn, -51), (-10 + turn, -59), (turn, -62.5), (10 + turn, -59), (10.5 + turn, -51), (turn, -53)], True), cap)
        for q in (-1, 1):
            p.dot(turn * 1.4 + q * 3.6, -47, 1.1, '#2a1a14')
        p.line(spline([(turn * 1.4 - 2.6, -42), (turn * 1.4, -41), (turn * 1.4 + 2.6, -42)]), 1, '#a04a3c')


def stall(k):
    def draw(size):
        """A stall's front as you walk up to it: its sign, whoever keeps it, what it sells."""
        from art_kit import Pen, letters, random, skia, spline, tone
        w, h = size                                                    # 340 x 240
        p = Pen(w, h, '#241810')
        r = random.Random(20 + k)
        top_, cnt = 60, 158
        words, ground, ink, rim = (('蚵仔煎', '#f7c51e', '#c41a14', '#c41a14'), ('鮮果汁', '#1f8a4a', '#fff8d8', '#ffe04a'), ('珍珠奶茶', '#f7efe2', '#7a4424', '#e8788e'), ('大雞排', '#d8201a', '#ffe04a', '#fff2c0'),
                                   ('小籠包', '#fbf3e0', '#b81c16', '#b81c16'), ('糖葫蘆', '#e8487a', '#fff4e0', '#ffe04a'), ('射氣球', '#2a4ab8', '#ffe85a', '#ff6aa0'))[k]
        warm = ['#ffe7b0', '#ffc566', '#c8762c']
        if k == 2:
            warm = ['#fff6ea', '#ffe0cc', '#d89a88']
        p.rect(0, top_, w, cnt + 4, warm[1], 1, ('lin', [(0, top_), (0, cnt)], warm))
        if k == 0:                                                     # the griddle
            for i in range(9):                                         # slips on the back wall
                p.rect(14 + i * 36, 70, 38 + i * 36, 112, '#fff4d8', r=2)
                p.fill(letters('煎羹湯麵飯粥炒滷蚵'[i], 'kai', 20, 26 + i * 36, 98), '#a8201a')
            seller(p, 96, cnt - 6, 1.35, '#c8402c', cap='#ffffff', turn=2)
            seller(p, 246, cnt - 6, 1.30, '#3a6a8a', cap='#ffffff', turn=-2)
            p.fill(spline([(20, cnt - 8), (170, cnt - 17), (320, cnt - 8), (320, cnt + 8), (170, cnt + 13), (20, cnt + 8)], True), '#3a3634', 1, ('lin', [(0, cnt - 16), (0, cnt + 12)], ['#8a847c', '#3a3634']))
            for x, y in ((56, cnt), (104, cnt - 6), (152, cnt), (204, cnt - 6), (254, cnt), (292, cnt - 4)):
                p.fill(skia.Path().addOval(skia.Rect(x - 21, y - 7, x + 21, y + 7)), '#f2bc3a', 1, ('lin', [(0, y - 7), (0, y + 7)], ['#ffe48a', '#d88a24']))
                p.line(spline([(x - 13, y), (x - 4, y + 3), (x + 5, y - 2), (x + 14, y + 1)]), 2.6, '#d8361c')
                for i in range(4):
                    p.dot(x + r.uniform(-14, 14), y + r.uniform(-3, 3), 1.7, '#4f9a3c')
            for x in (70, 170, 270):
                for i in range(3):
                    p.swell(spline([(x + i * 12 - 12, cnt - 14), (x + i * 12 - 4, cnt - 32), (x + i * 12 - 16, cnt - 50)]), 1, 1, '#ffffff', .30, 14, 9)
        elif k == 1:                                                   # fruit in rows
            for i, c in enumerate(('#f2c22e', '#f2c22e', '#8ab83a', '#f2c22e')):
                for j in range(6):                                     # bananas hang from the bar
                    x = 40 + i * 84 + (j - 2.5) * 7
                    p.line(spline([(40 + i * 84, 64), (x, 78), (x + (j - 2.5) * 1.6, 98)]), 7, tone(c, .9 + .05 * j))
            seller(p, 170, cnt - 22, 1.35, '#e8e0d0', '#2f8a5a', turn=1)
            rows = ((cnt - 28, ('#f08a1c', '#e8502c', '#f2c22e', '#8ab83a'), 9.5), (cnt - 12, ('#e83a5a', '#f2a03a', '#d8387a', '#5a9a3a'), 11), (cnt + 6, ('#3f8a3a', '#f0b83a', '#e8453a', '#f08a1c'), 12.5))
            for y, cs, s in rows:
                for i in range(int(w / (s * 1.86)) + 1):
                    c = cs[int(i * s * 1.86 / (w / 4)) % 4]
                    x = i * s * 1.86 + 4
                    p.dot(x, y, s, c, 1, ('rad', [(x - s * .3, y - s * .4), s * 1.5], [tone(c, 1.7), c, tone(c, .55)]))
            for x in (30, 122, 214, 306):                              # cut water melon
                p.fill(skia.Path().moveTo(x - 25, cnt + 2).quadTo(x, cnt - 30, x + 25, cnt + 2).close(), '#f04a4a')
                p.line(skia.Path().moveTo(x - 25, cnt + 2).lineTo(x + 25, cnt + 2), 5, '#3f9a3a')
                for i in range(4):
                    p.dot(x - 9 + i * 6, cnt - 6 - (i % 2) * 5, 1.5, '#1a100c')
        elif k == 2:                                                   # milk tea
            for i in range(5):
                x = 40 + i * 65
                p.rect(x - 22, 70, x + 22, 118, '#ffffff', 1, r=4)
                c = ('#c88a5a', '#8a5a34', '#9ac06a', '#e8a0b4', '#e0b060')[i]
                p.rect(x - 10, 82, x + 10, 112, c, r=3)
                p.line(skia.Path().moveTo(x + 2, 82).lineTo(x + 6, 72), 3, '#e8487a')
                for j in range(5):
                    p.dot(x - 7 + j * 3.5, 109 - (j % 2) * 3, 1.7, '#2a160e')
            seller(p, 104, cnt - 4, 1.3, '#e8788e', '#7a4424', '#7a4424', turn=2)
            seller(p, 232, cnt - 4, 1.3, '#e8788e', '#7a4424', '#7a4424', turn=-2)
            for x in (40, 168, 300):
                p.rect(x - 15, cnt - 44, x + 15, cnt, '#c8ccd0', 1, ('lin', [(x - 15, 0), (x + 15, 0)], ['#8a9096', '#f8fafc', '#9aa0a6']), r=4)
                p.rect(x - 5, cnt - 20, x + 5, cnt - 14, '#e8487a', r=2)
            for i in range(17):
                x = 12 + i * 19.8
                c = ('#d8a878', '#b87a4a', '#e8c8a0', '#a8c87a', '#eab0c0')[i * 7 % 5]
                p.fill(skia.Path().moveTo(x - 7, cnt - 16).lineTo(x + 7, cnt - 16).lineTo(x + 5, cnt + 9).lineTo(x - 5, cnt + 9).close(), c)
                p.rect(x - 8, cnt - 19, x + 8, cnt - 15, '#ffffff', r=1.5)
                for j in range(4):
                    p.dot(x - 3.6 + j * 2.4, cnt + 6, 1.6, '#2a160e')
        elif k == 3:                                                   # fried chicken behind glass
            seller(p, 86, cnt - 30, 1.3, '#f4efe4', '#d8201a', '#d8201a', turn=2)
            seller(p, 256, cnt - 30, 1.3, '#f4efe4', '#d8201a', '#d8201a', turn=-1)
            p.rect(10, cnt - 48, w - 10, cnt + 8, '#ffd27a', .92)
            for row in range(2):
                for i in range(9):
                    x, y = 34 + i * 34 + row * 12, cnt - 28 + row * 24
                    q = spline([(x - 17 + r.uniform(-2, 2), y + 2), (x - 9, y - 11 + r.uniform(-2, 2)), (x + 6, y - 12), (x + 17, y - 2 + r.uniform(-2, 2)), (x + 10, y + 10), (x - 8, y + 11)], True)
                    p.fill(q, '#c8762a', 1, ('rad', [(x - 4, y - 5), 22], ['#f8c25a', '#d8842e', '#8a4618']))
                    for j in range(5):
                        p.dot(x + r.uniform(-11, 11), y + r.uniform(-7, 7), 1.5, '#ffe09a', .8)
            for x in (10, w / 2, w - 10):
                p.rect(x - 1.6, cnt - 50, x + 1.6, cnt + 8, '#e8e4dc')
            p.rect(8, cnt - 52, w - 8, cnt - 47, '#e8e4dc')
            p.fill(skia.Path().moveTo(40, cnt - 46).lineTo(90, cnt - 46).lineTo(40, cnt + 6).lineTo(12, cnt + 6).close(), '#ffffff', .16)
        elif k == 4:                                                   # baskets of dumplings
            seller(p, 168, cnt - 10, 1.4, '#f4f4f0', '#f4f4f0', '#ffffff', turn=0)
            for x, n in ((44, 5), (100, 3), (236, 3), (292, 5)):
                for i in range(n):
                    y = cnt - 4 - i * 17
                    p.rect(x - 27, y - 14, x + 27, y, '#d8b070', 1, ('lin', [(x - 27, 0), (x + 27, 0)], ['#9a7038', '#f0cc8c', '#9a7038']), r=2)
                    p.rect(x - 27, y - 14, x + 27, y - 11, '#8a6230')
                    p.rect(x - 27, y - 5, x + 27, y - 3, '#a87a40')
                for i in range(3):
                    p.swell(spline([(x + i * 13 - 13, cnt - 6 - n * 17), (x + i * 13 - 4, cnt - 30 - n * 17), (x + i * 13 - 18, cnt - 52 - n * 17)]), 1, 1, '#ffffff', .45, 14, 12)
            for x in (140, 170, 200):
                for i in range(4):
                    p.dot(x - 12 + i * 8, cnt - 2 - (i % 2) * 3, 7, '#fff8ea')
                    p.line(spline([(x - 12 + i * 8 - 3, cnt - 6), (x - 12 + i * 8, cnt - 10), (x - 12 + i * 8 + 3, cnt - 6)]), 1.2, '#c8b89a')
        elif k == 5:                                                   # sugared haws on their sticks
            seller(p, 62, cnt - 8, 1.3, '#f2c84a', '#e8487a', turn=2)
            for x in (150, 228, 302):
                p.rect(x - 20, cnt - 40, x + 20, cnt, '#d8b46a', 1, ('lin', [(x - 20, 0), (x + 20, 0)], ['#a88040', '#f0d08a', '#a88040']), r=8)
                for i in range(9):
                    a = -math.pi / 2 + (i - 4) * .27
                    x0, y0 = x + 15 * math.sin(a + math.pi / 2), cnt - 28
                    for j in range(5):
                        d = 16 + j * 10.4
                        c = ('#e0201c', '#e0201c', '#f0642a', '#c81a4a')[i % 4]
                        q = (x0 + d * math.cos(a), y0 + d * math.sin(a))
                        p.dot(*q, 5.8, c, 1, ('rad', [(q[0] - 2, q[1] - 2), 8], ['#ffd8c8', c, tone(c, .55)]))
            for i in range(16):
                c = ('#f4b8c8', '#c8e0a0', '#fff4e0', '#d8b48a', '#c8a8d8')[i % 5]
                p.dot(14 + i * 21, cnt + 4, 10, c, 1, ('rad', [(11 + i * 21, cnt), 13], ['#ffffff', c, tone(c, .7)]))
        else:                                                          # a wall of balloons, and prizes above it
            p.rect(0, top_, w, cnt + 6, '#1a2a6a')
            cs = ('#ff3a4a', '#ffd22a', '#2ac86a', '#3a9aff', '#ff7ac8', '#ff8a2a', '#a85aff')
            for j in range(4):
                for i in range(14):
                    x, y = 14 + i * 24, 76 + j * 24
                    c = cs[(i * 3 + j * 5 + (i * j) % 3) % 7]
                    p.dot(x, y, 11, c, 1, ('rad', [(x - 4, y - 5), 17], [tone(c, 2.2), c, tone(c, .5)]))
                    p.dot(x - 4, y - 4.6, 2.3, '#ffffff', .9)
            for i in range(8):                                         # soft toys along the counter
                x = 24 + i * 42
                c = ('#f4d8b0', '#f29ab4', '#fff6ea', '#8ac8e8', '#c89a6a')[i % 5]
                for s in (-1, 1):
                    p.dot(x + s * 8, cnt - 11, 5.5, c)
                p.dot(x, cnt - 3, 12, c, 1, ('rad', [(x - 3, cnt - 7), 15], [tone(c, 1.3), c, tone(c, .72)]))
                for s in (-1, 1):
                    p.dot(x + s * 4, cnt - 5, 1.5, INK)
                p.dot(x, cnt - 1, 2, INK)
        # the counter's own front
        c = ('#b8241c', '#2f7a4a', '#7a4424', '#f2c21e', '#a8784a', '#c83a6a', '#c8241c')[k]
        p.rect(0, cnt + 10, w, h, c, 1, ('lin', [(0, cnt + 10), (0, h)], [tone(c, 1.35), tone(c, .55)]))
        p.rect(0, cnt + 8, w, cnt + 15, '#e8e4dc')
        if k in (0, 3, 6):                                             # stripes, checks or a plain cloth
            for i in range(0, 12):
                p.rect(i * 30, cnt + 15, i * 30 + 15, h, '#fff4d8' if k != 3 else '#d8201a', .9)
        elif k in (1, 5):
            for i in range(18):
                for j in range(4):
                    if (i + j) % 2:
                        p.rect(i * 20, cnt + 16 + j * 17, i * 20 + 20, cnt + 33 + j * 17, '#fff4e0', .75)
        else:
            for i in range(int(w / 14) + 1):
                p.rect(i * 14, cnt + 15, i * 14 + 1.4, h, tone(c, .55))
        for i in range(4):                                             # cards with the prices
            x = 38 + i * 84
            p.rect(x, cnt + 24, x + 52, cnt + 60, '#fff8e4', r=2)
            p.fill(letters(('七十元', '五十元', '四十元', '六十元')[(i + k) % 4], 'heiblack', 15.5, x + 26, cnt + 48), '#c8201a')
        # its sign, and bulbs under it
        p.rect(0, 0, w, top_, ground, 1, ('lin', [(0, 0), (0, top_)], [tone(ground, .9), tone(ground, 1.18), tone(ground, .92)]))
        p.line(skia.Path().addRect(skia.Rect(4, 4, w - 4, top_ - 4)), 3, rim)
        n = len(words)
        s = 45
        for i, ch in enumerate(words):
            q = letters(ch, 'heiblack', s, w / 2 + (i - (n - 1) / 2) * s * (1.26 if n > 3 else 1.5), top_ / 2 + s * .37)
            p.line(q, 6, tone(ground, .45) if k not in (0, 2, 4) else '#ffffff')
            p.fill(q, ink)
        bulbs(p, 6, w - 6, top_ + 6, 12, 4)
        p.rect(0, 0, w, h, '#000000', 1, ('lin', [(0, 0), (0, h)], [('#1a0a04', .0), ('#1a0a04', .0), ('#1a0a04', .55)], [0, .72, 1]))
        return p.image()
    return draw


def flats(k):
    def draw(size):
        """The floors above the stalls: small tiles, iron cages full of plants, washing, somebody still up."""
        from art_kit import Pen, letters, random, skia, spline, tone
        w, h = size
        c = ('#8a7a62', '#5a7468', '#9a6a5a')[k]
        p = Pen(w, h, tone(c, .52))
        r = random.Random(70 + k)
        for y in range(0, h, 7):                                       # tiles two to a brick
            p.rect(0, y, w, y + .9, tone(c, .34), .8)
        rows, cols = 3, 3
        rh, cw = h / rows, w / cols
        for j in range(rows):
            p.rect(0, j * rh + rh - 9, w, j * rh + rh, tone(c, .72))
            for i in range(cols):
                x0, y0 = i * cw + 14, j * rh + 16
                x1, y1 = (i + 1) * cw - 14, (j + 1) * rh - 22
                on = r.random() < .72
                hue = r.choice(('#ffd48a', '#ffe8bc', '#e6f2e0', '#ffb866', '#cfe0f0')) if on else '#1a1c22'
                p.rect(x0 - 4, y0 - 4, x1 + 4, y1 + 4, '#2a2420')
                p.rect(x0, y0, x1, y1, hue, 1, ('rad', [((x0 + x1) / 2, y0 + 6), (x1 - x0)], [tone(hue, 1.15), tone(hue, .72)]))
                if on:
                    kind = r.randrange(4)
                    if kind == 0:                                      # curtains
                        for s in (0, 1):
                            a = x0 if s == 0 else x1 - 22
                            p.rect(a, y0, a + 22, y1, r.choice(('#c84a3a', '#4a7a8a', '#d8a04a', '#7a5a8a')), .88)
                            for q in range(4):
                                p.rect(a + 3 + q * 5.4, y0, a + 4.4 + q * 5.4, y1, '#000000', .16)
                    elif kind == 1:                                    # somebody
                        x = r.uniform(x0 + 24, x1 - 24)
                        p.fill(spline([(x - 15, y1), (x - 13, y1 - 22), (x, y1 - 30), (x + 13, y1 - 22), (x + 15, y1)], True), '#3a2a24')
                        p.dot(x, y1 - 38, 9, '#3a2a24')
                    elif kind == 2:                                    # a lamp and a picture
                        p.dot((x0 + x1) / 2, y0 + 14, 9, '#ffffff'), p.rect((x0 + x1) / 2 - .8, y0, (x0 + x1) / 2 + .8, y0 + 8, '#3a2a24')
                        p.rect(x1 - 26, y0 + 22, x1 - 8, y0 + 46, '#8a5a3a')
                    else:
                        for q in range(5):                             # washing
                            a = x0 + 6 + q * (x1 - x0 - 12) / 5
                            p.rect(a, y0 + 10, a + 11, y0 + 30 + 8 * (q % 2), r.choice(('#e8e4da', '#c84a3a', '#4a7ab0', '#e8b84a')), .95, r=2)
                        p.rect(x0, y0 + 9, x1, y0 + 10.4, '#4a4038')
                # the cage of iron, a pattern in its middle
                ic = '#d8ccb0' if (i + j + k) % 3 else '#6fae9a'
                X0, X1, Y0, Y1 = x0 - 7, x1 + 7, y0 - 3, y1 + 9
                for q in range(9):
                    a = X0 + (X1 - X0) * q / 8
                    p.rect(a - .8, Y0, a + .8, Y1, ic, .9)
                for b in (Y0, (Y0 + Y1) / 2, Y1):
                    p.rect(X0, b - .9, X1, b + .9, ic, .9)
                cx, cy, s = (X0 + X1) / 2, (Y0 + Y1) / 2, 15
                if k == 0:
                    for a in range(5):
                        p.line(skia.Path().addCircle(cx + 9 * math.cos(a * math.tau / 5), cy + 9 * math.sin(a * math.tau / 5), 7), 1.6, ic)
                elif k == 1:
                    p.line(skia.Path().moveTo(cx - 26, cy + 11).lineTo(cx - 8, cy - 9).lineTo(cx, cy + 1).lineTo(cx + 12, cy - 13).lineTo(cx + 27, cy + 11).close(), 1.6, ic)
                    p.line(skia.Path().addCircle(cx - 14, cy - 14, 5), 1.6, ic)
                else:
                    for a in (0, 1):
                        p.line(skia.Path().moveTo(cx - s * 1.4, cy).lineTo(cx, cy - s).lineTo(cx + s * 1.4, cy).lineTo(cx, cy + s).close(), 1.6, ic)
                        s *= .55
                if r.random() < .62:                                   # pots on its floor
                    for q in range(4):
                        a = X0 + 10 + q * (X1 - X0 - 20) / 3
                        p.rect(a - 5, Y1 - 10, a + 5, Y1, '#a85a34')
                        for t in range(6):
                            b = -math.pi / 2 + (t - 2.5) * .42
                            p.leaf(a, Y1 - 10, b, r.uniform(13, 21), 6, ('#3f7a3a', '#5a9a48')[t % 2], .1, None, False)
                else:                                                  # a machine that cools the room
                    p.rect(X0 + 5, Y1 - 22, X0 + 37, Y1 - 1, '#c8c8c0', r=2)
                    p.dot(X0 + 17, Y1 - 11.5, 8, '#5a5e60'), p.dot(X0 + 17, Y1 - 11.5, 2.4, '#c8c8c0')
        p.rect(0, 0, w, h, '#ff8a3a', 1, ('lin', [(0, 0), (0, h)], [('#0a0818', .50), ('#1a0c14', .12), ('#ff9a4a', .26)]))
        return p.image()
    return draw


TEMPLE = [(20, 640), (20, 600), (44, 592), (44, 420), (10, 410), (0, 392), (22, 398), (66, 390), (96, 370), (108, 356), (128, 352), (128, 296), (92, 288), (74, 262), (98, 270), (136, 262), (166, 244), (186, 230), (212, 226), (212, 176),
          (172, 168), (150, 136), (178, 146), (214, 138), (238, 120), (250, 104), (270, 96), (286, 72), (302, 78), (312, 62), (320, 46)]   # half of its outline, from the ground to the pearl, in 640ths


def temple(size):
    """The temple at the end of the street on a feast night: three roofs, every edge of them lit."""
    from art_kit import Pen, letters, poly, random, skia, spline, tone
    w, h = size
    p = Pen(w, h, '#1c1030')
    r = random.Random(31)
    with p.at(0, 0, 0, w / 640):
        p.rect(0, 0, 640, 640, '#2a1630')

        def hall(x0, x1, y0, y1, n, doors=False):
            """A storey: red columns, gold between them, lanterns in a row."""
            p.rect(x0, y0, x1, y1, '#ffcf6a', 1, ('lin', [(0, y0), (0, y1)], ['#a8481c', '#ffc24a', '#ffe9a8']))
            b = (x1 - x0) / n
            for i in range(n):
                a = x0 + i * b
                if doors:
                    p.rect(a + 11, y0 + 34, a + b - 11, y1, '#ffe6a0', 1, ('rad', [(a + b / 2, y1 - 20), b], ['#fffbe0', '#ffd060', '#d8761c']))
                    p.rect(a + 11, y0 + 34, a + b - 11, y0 + 39, '#a81c14')
                    for q in (-1, 1):                                  # leaves of the door, a guardian on each
                        s = a + b / 2 + q * (b / 2 - 20)
                        p.rect(s - 9, y0 + 39, s + 9, y1, '#8a1612')
                        p.dot(s, y0 + 62, 5, '#f4cfa0'), p.fill(spline([(s - 8, y0 + 104), (s - 7, y0 + 70), (s, y0 + 66), (s + 7, y0 + 70), (s + 8, y0 + 104)], True), ('#2f8a8a', '#e8a83a')[(q > 0)])
                else:
                    for q in range(4):
                        x = a + b * (q + .5) / 4
                        p.rect(x - b * .09, y0 + 15, x + b * .09, y1 - 13, '#ffeeb4')
                        p.rect(x - .7, y0 + 15, x + .7, y1 - 13, '#a83a18')
                    p.rect(a, y1 - 12, a + b, y1, '#1f7a5a')
                    for q in range(5):
                        p.rect(a + b * (q + .3) / 5, y1 - 10, a + b * (q + .5) / 5, y1 - 2, '#ffd86a')
            p.rect(x0, y0, x1, y0 + 13, '#1a5a8a', 1, ('lin', [(0, y0), (0, y0 + 13)], ['#2f8ac0', '#1a4a7a']))
            for i in range(int((x1 - x0) / 13)):
                p.dot(x0 + 6 + i * 13, y0 + 6.5, 4, ('#ffd24a', '#e8503a', '#7ad0a0')[i % 3])
            for i in range(n + 1):
                a = x0 + i * b
                p.rect(a - 6, y0 + 10, a + 6, y1, '#c8241a', 1, ('lin', [(a - 6, 0), (a + 6, 0)], ['#7a120e', '#f04a30', '#8a1610']))
                for q in range(int((y1 - y0 - 30) / 14)):              # a dragon winds up each
                    p.line(spline([(a - 6, y0 + 28 + q * 14), (a, y0 + 22 + q * 14), (a + 6, y0 + 28 + q * 14)]), 2.2, '#ffd24a')

        def roof(cx, half, y, rise, lift, crest):
            """A tiled roof whose corners turn up; `y` its eave in the middle, `crest` half its ridge."""
            eave = [(cx - half - 6, y - lift), (cx - half * .84, y - lift * .28), (cx - half * .5, y - 1), (cx, y + 2), (cx + half * .5, y - 1), (cx + half * .84, y - lift * .28), (cx + half + 6, y - lift)]
            up = [(cx + crest + 16, y - rise - 16), (cx + crest * .8, y - rise - 2), (cx, y - rise + 3), (cx - crest * .8, y - rise - 2), (cx - crest - 16, y - rise - 16)]
            low = spline(eave)
            q = skia.Path(low)
            q.lineTo(*up[0])
            q.quadTo(cx + crest * .8, y - rise + 2, cx, y - rise + 3)
            q.quadTo(cx - crest * .8, y - rise + 2, *up[-1])
            q.close()
            p.fill(q, '#d8761c', 1, ('lin', [(0, y - rise), (0, y)], ['#f0a23a', '#b8501a']))
            with p.clip(q):
                for i in range(-26, 27):                               # rows of round tiles
                    t = i / 26
                    p.line(skia.Path().moveTo(cx + t * crest * 1.12, y - rise - 6).lineTo(cx + t * (half + 8), y + 6), 3, '#8a3410', .8)
                    p.line(skia.Path().moveTo(cx + t * crest * 1.12 + 2.4, y - rise - 6).lineTo(cx + t * (half + 8) + 3.4, y + 6), 1.2, '#ffd27a', .8)
            for tt, c, b in ((11, '#1f8a5a', 0), (6, '#ffd24a', 0), (3, '#fff6c8', 0)):   # its edge, in lights
                p.line(low, tt, c)
            p.line(low, 14, '#ffb83a', .5, blur=7)
            for s in (-1, 1):                                          # the corner ridges
                p.line(spline([(cx + s * (crest + 12), y - rise - 8), (cx + s * (half * .82), y - lift * .55), (cx + s * (half + 5), y - lift - 3)]), 7, '#1f8a5a')
                p.line(spline([(cx + s * (crest + 12), y - rise - 8), (cx + s * (half * .82), y - lift * .55), (cx + s * (half + 5), y - lift - 3)]), 2.4, '#ffe07a')
                for i in range(4):
                    a, b = cx + s * (half * (.98 - .1 * i)), y - lift * (.92 - .2 * i) - 9
                    p.petal(a, b, -math.pi / 2 + s * .5, 0, 19, 10, ('#e8462a', '#3fb0a8', '#ffd24a', '#e8718f')[i], '#5a1c10', .5)
            crest_ = spline(up)
            p.line(crest_, 13, '#2f9a9a'), p.line(crest_, 7.5, '#f2d68a'), p.line(crest_, 3.4, '#e8503a')

        hall(44, 596, 410, 598, 5, True)
        p.rect(20, 596, 620, 640, '#8a7a6a', 1, ('lin', [(0, 596), (0, 640)], ['#e8c08a', '#7a5a44']))
        for y in (608, 620, 631):
            p.rect(20, y, 620, y + 2, '#5a4030')
        roof(320, 312, 408, 60, 18, 206)
        hall(128, 512, 290, 354, 5)
        roof(320, 236, 286, 56, 24, 140)
        hall(212, 428, 172, 232, 3)
        roof(320, 160, 166, 62, 30, 82)
        # the crown of it: two dragons and the pearl
        dr = dragon((180, 90))
        import numpy as np
        for s in (-1, 1):
            im = skia.Image.fromarray(np.asarray(dr if s < 0 else dr.transpose(0)).copy(), colorType=skia.ColorType.kRGBA_8888_ColorType)
            p.c.drawImageRect(im, skia.Rect(320 + s * 46 - 46, 58, 320 + s * 46 + 46, 104))
        p.dot(320, 66, 13, '#ffb03a', .7, None, 6), p.dot(320, 66, 7.5, '#fff2c0')
        for y, x0, x1, n, s in ((430, 66, 574, 15, 9.5), (305, 144, 496, 13, 6.5), (187, 224, 416, 8, 5.4)):   # lanterns along each floor
            for i in range(n):
                x = x0 + (x1 - x0) * (i + .5) / n
                p.dot(x, y, s * 2, '#ff6a2a', .45, None, 6)
                p.fill(skia.Path().addOval(skia.Rect(x - s, y - s * .85, x + s, y + s * .85)), '#ff4a24', 1, ('rad', [(x, y), s * 1.1], ['#ffe09a', '#ff7a34', '#d8241a']))
        p.rect(262, 366, 378, 402, '#123a7a', r=3)                      # its name board
        p.line(skia.Path().addRect(skia.Rect(264, 368, 376, 400)), 3, '#ffd24a')
        p.fill(letters('慈雲宮', 'songblack', 27, 320, 394, gap=.14), '#ffe07a')
        p.rect(0, 440, 640, 640, '#ffb04a', 1, ('lin', [(0, 440), (0, 640)], [('#ffb04a', 0), ('#ffb04a', .20)]))
    return p.image()


TOWER = [(0, 420), (0, 388), (6, 380), (18, 316), (24, 312)] + [q for i in range(8) for q in ((21, 312 - i * 28), (13, 286 - i * 28), (21, 284 - i * 28))] + [(34, 84), (34, 70), (44, 66), (44, 52), (54, 48), (62, 30), (72, 26), (76, 6), (79, 0)]   # half of it, 80 wide


def tower(size):
    """The tower with its eight flared storeys, lit for the night."""
    from art_kit import Pen, poly, random, skia
    w, h = size
    p = Pen(w, h, '#1a3a44')
    r = random.Random(101)
    with p.at(0, 0, 0, w / 160):
        half = TOWER
        shape = poly([*half, *[(160 - x, y) for x, y in half[::-1]]])
        p.fill(shape, '#1f4a54', 1, ('lin', [(0, 0), (160, 0)], ['#123038', '#3a7a84', '#16383f']))
        with p.clip(shape):
            for y in range(20, 420, 4):
                p.rect(0, y, 160, y + 1, '#8ad8d8', .30)
            for x in range(16, 150, 8):
                p.rect(x, 60, x + .8, 420, '#0c2228', .6)
            for i in range(420):                                       # windows
                x, y = r.uniform(16, 142), r.uniform(70, 416)
                p.rect(x, y, x + 3.4, y + 2.2, r.choice(('#ffe2a0', '#ffd078', '#e0f4f0')), .9)
            for i in range(9):                                         # each storey's edge glows
                y = 312 - i * 28
                p.rect(0, y - 3, 160, y + 3, '#ffb03a', .8, blur=2)
                p.rect(8, y - 1.2, 152, y + 1.4, '#fff0b8')
            p.rect(0, 0, 160, 84, '#ff7a2a', .62)
            for y in (50, 67, 83, 28):
                p.rect(20, y - 1, 140, y + 1, '#ffe9a8')
            p.rect(0, 312, 160, 420, '#0a1a20', .35)
    return p.image()


def moon(size):
    """A full moon with its seas."""
    from art_kit import Pen, spline
    w, _ = size
    p = Pen(w, w, '#fff0c4')
    with p.at(w / 2, w / 2, 0, w / 100):
        p.dot(0, 0, 60, '#fbe2a4', 1, ('rad', [(-8, -10), 64], ['#fff3cc', '#fbe2a4', '#dca857']))
        for pts, a in ((((-26, -20), (-10, -30), (2, -18), (-8, -4), (-24, -6)), .30), (((8, -24), (22, -20), (24, -8), (10, -10)), .24), (((-34, 4), (-20, 2), (-14, 16), (-28, 22)), .22), (((2, 4), (20, 0), (28, 14), (12, 22), (0, 14)), .26), (((-6, 28), (8, 30), (2, 38)), .2)):
            p.fill(spline(list(pts), True), '#9a7038', a * 1.7, blur=2.2)
    return p.image()


def lantern_red(size):
    """Round a red silk lantern: its ribs, 'fortune' twice and clouds of gold."""
    from art_kit import Pen, letters
    w, h = size
    p = Pen(w, h, '#e8321c')
    p.rect(0, 0, w, h, '#e8321c', 1, ('lin', [(0, 0), (0, h)], ['#a8160e', '#ff5426', '#ff8240', '#ff5024', '#a8160e']))
    for i in range(2):
        x = w * (.25 + .5 * i)
        p.fill(letters('福', 'kai', h * .52, x, h * .5 + h * .19), '#ffe07a')
        for s in (-1, 1):
            cloud(p, x + s * w * .155, h * .55, h / 320, '#ffb040', '#ffe28a', s > 0)
    for i in range(16):
        p.rect(w * i / 16 - .9, 0, w * i / 16 + .9, h, '#8a120a', .62)
    for y in (0, h - 9):
        p.rect(0, y, w, y + 9, '#ffc84a')
    return p.image()


def lantern(k):
    def draw(size):
        """Round a paper lantern painted by hand, twice over."""
        from art_kit import Pen, letters, random, skia, spline, tone
        w, h = size
        ground = ('#fff2dc', '#fbd6dc', '#fff0a8', '#cfeaf0', '#fff4e6', '#e4d4f4')[k]
        p = Pen(w, h, ground)
        p.rect(0, 0, w, h, ground, 1, ('lin', [(0, 0), (0, h)], [tone(ground, .82), tone(ground, 1.05), tone(ground, 1.08), tone(ground, .84)]))
        r = random.Random(k + 40)
        for i in range(2):
            with p.at(w * (.25 + .5 * i), h / 2, 0, h / 200):
                if k == 0:                                             # peonies
                    for a in range(9):
                        p.leaf(28 * math.cos(a * .7), 28 * math.sin(a * .7), a * .7, 48, 24, ('#3f8a4c', '#2f6f44')[a % 2], .2, '#1c4a2c', True, 1)
                    bloom(p, -8, -8, 47, '#e03a5c', r)
                    bloom(p, 48, 42, 28, '#f29ab0', r)
                    bloom(p, -58, 46, 22, '#f0b83a', r)
                elif k == 1:                                           # carp among lotus
                    for x, y, a, c in ((-22, -30, .5, '#e8482a'), (26, 26, 2.9, '#f08a2a')):
                        with p.at(x, y, a, 1.15):
                            for s in (-1, 1):
                                p.petal(-34, 0, math.pi + s * .5, 0, 34, 17, tone(c, 1.35), tone(c, .5), .7)
                                p.petal(6, s * 6, s * 1.9, 0, 21, 11, tone(c, 1.35), tone(c, .5), .6)
                            p.fill(spline([(40, 0), (22, -14), (-12, -12), (-36, 0), (-12, 12), (22, 14)], True), c)
                            for q in range(3):
                                p.dot(-14 + q * 15, (-4, 3, -3)[q], 7, '#fff4e4', .85)
                            p.dot(31, -5, 2.4, INK), p.dot(31, 5, 2.4, INK)
                    p.lotus(-62, 52, 30, -1.5, '#f26a94', '#8a2444')
                    p.lotus(70, -34, 26, -1.7, '#fff0f0', '#b06a80')
                    for q in range(5):
                        p.line(skia.Path().addArc(skia.Rect(-90 + q * 40, 62, -60 + q * 40, 76), 190, 160), 2, '#4a8ab0', .7)
                elif k == 2:                                           # magpies on plum
                    p.swell(spline([(-88, 70), (-52, 40), (-30, 46), (6, 12), (44, 6), (84, -40)]), 9, 3, '#4a2c1c')
                    p.swell(spline([(-30, 46), (-22, 6), (-44, -40)]), 5, 2, '#4a2c1c')
                    for q in range(17):
                        t = q / 16
                        x, y = -80 + 160 * t + r.uniform(-12, 12), 60 - 100 * t + r.uniform(-18, 18)
                        p.rosette(x, y, r.uniform(8, 12), '#e8386a', '#8a1c3a', 5, '#ffd24a', .1, 1, r.uniform(0, 6))
                    for x, y, f in ((8, -8, False), (-36, -56, True)):
                        with p.at(x, y, math.pi if f else 0, 1.0, f):
                            p.swell(spline([(-10, 6), (-34, 22), (-56, 34)]), 9, 3, '#1c2c5a')
                            p.fill(spline([(-16, 8), (-8, -10), (10, -14), (18, -4), (8, 10), (-6, 14)], True), '#1a1a26')
                            p.fill(spline([(-4, 10), (8, 0), (12, 6), (4, 12)], True), '#ffffff')
                            p.dot(17, -12, 8, '#1a1a26'), p.dot(19, -14, 1.5, '#ffffff')
                            p.fill(skia.Path().moveTo(23, -14).lineTo(34, -11).lineTo(23, -9).close(), '#e8a03a')
                elif k == 3:                                           # hills under the moon
                    p.dot(38, -44, 19, '#fff4c0')
                    for y, a, c in ((14, 40, '#8ac0cc'), (30, 34, '#4f98a8'), (52, 26, '#1f6a7a')):
                        pts = [(-105 + 21 * q, y - a * abs(math.sin(q * math.pi * .3 + y)) - 5 * math.sin(q * math.pi * .4 + 1)) for q in range(11)]
                        p.fill(poly_([(-105.2, 110), *pts, (105.2, 110)]), c, 1, ('lin', [(0, y - a), (0, y + 40)], [c, tone(c, 1.7)]))
                    p.fill(spline([(-52, 64), (-20, 68), (8, 63), (0, 72), (-42, 73)], True), '#5a3420')
                    p.line(spline([(-22, 66), (-20, 44)]), 2, '#5a3420'), p.fill(skia.Path().moveTo(-20, 44).lineTo(6, 60).lineTo(-20, 63).close(), '#e8583a')
                    for q in range(3):
                        p.line(spline([(-66 + q * 9, -52 + q * 7), (-60 + q * 9, -57 + q * 7), (-54 + q * 9, -52 + q * 7), (-48 + q * 9, -57 + q * 7), (-42 + q * 9, -52 + q * 7)]), 1.8, '#1c3a44')
                elif k == 4:                                           # one great word, and a seal
                    p.fill(letters(('月', '春')[i], 'kai', 132, 0, 46), '#c41c18')
                    p.rect(62, 32, 84, 54, '#c41c18', r=3), p.fill(letters('吉', 'songblack', 17, 73, 49), '#fff4e6')
                    for x, y, a in ((-74, -40, .4), (-82, 30, -.3)):
                        for q in range(3):
                            p.leaf(x, y, a + q * .55, 34, 11, '#2f7a48', .15, None, True)
                else:                                                  # butterflies and asters
                    for x, y, s, c in ((-46, 34, 25, '#f0a42a'), (22, 48, 21, '#e0507a'), (62, 16, 18, '#f7f0e0'), (-12, 14, 17, '#e0507a')):
                        p.line(spline([(x, y), (x + 4, y + 40), (x - 4, 100)]), 2.4, '#4a7a3a')
                        p.rosette(x, y, s, c, tone(c, .5), 16, '#8a4a1c', 0, 2)
                    for x, y, s, c in ((-40, -46, 1.2, '#2a6ac8'), (40, -48, .95, '#e8842a')):
                        with p.at(x, y, .3, s):
                            for q in (-1, 1):
                                p.petal(0, 0, q * 1.0 - 1.57, 0, 34, 28, c, INK, .62, 0, 1.4, .8, 1.6)
                                p.petal(0, 0, q * 2.1 - 1.57, 0, 24, 20, tone(c, 1.3), INK, .6, 0, 1.4, .8, 1.6)
                            p.swell(spline([(0, -10), (0, 3), (0, 16)]), 3, 1.6, INK, 1, 10, 4.6)
        c = ('#c8241c', '#c8241c', '#2f7a48', '#1f5f8c', '#c8241c', '#6a3a9a')[k]
        for i in range(24):                                            # the bamboo within
            p.rect(w * i / 24 - .5, 0, w * i / 24 + .5, h, '#8a5a2a', .26)
        for y in (0, h - 11):
            p.rect(0, y, w, y + 11, c)
            p.rect(0, y + (11 if y == 0 else -2.4), w, y + (13.4 if y == 0 else 0), '#ffd24a')
        return p.image()
    return draw


def poly_(pts):
    from art_kit import poly
    return poly(pts)


def scene(size):
    """Behind the puppets: a palace over the clouds, the moon, a pine and the sea."""
    from art_kit import Pen, random, skia, spline, tone
    w, h = size
    p = Pen(w, h, '#123a6a')
    r = random.Random(17)
    with p.at(0, 0, 0, w / 460):
        p.rect(0, 0, 460, 260, '#1a4a8a', 1, ('lin', [(0, 0), (0, 260)], ['#12306a', '#2a7ab0', '#f0a86a', '#e8705a']))
        p.dot(338, 66, 60, '#fff0b0', .25, None, 14), p.dot(338, 66, 32, '#fff3c4')
        for x, y, s, c in ((40, 60, 1.0, '#f6d8c8'), (150, 38, .8, '#cfe4ee'), (420, 40, .9, '#f6d8c8'), (250, 74, .7, '#f0b8a0')):
            cloud(p, x, y, s, c, '#c8583a', x > 200)
        for y, c, a in ((168, '#3a8a9a', 46), (190, '#1f6a6a', 34)):
            p.fill(poly_([(-10, 260), *[(-10 + 24 * i, y - a * abs(math.sin(i * .9 + y)) ** 1.4) for i in range(21)], (470, 260)]), c, 1, ('lin', [(0, y - a), (0, y + 30)], [tone(c, 1.35), tone(c, .7)]))
        with p.at(218, 184):                                           # the palace: three halls, red and gold
            for x, y, s in ((-74, 6, .82), (74, 6, .82), (0, -20, 1.15)):
                with p.at(x, y, 0, s):
                    p.rect(-44, -26, 44, 12, '#d8301f', 1, ('lin', [(0, -26), (0, 12)], ['#7a1410', '#f05a34']))
                    for i in range(5):
                        p.rect(-40 + i * 17.5, -20, -29 + i * 17.5, 8, '#ffe39a')
                    for y0, half, t in ((-26, 60, 22), (-54, 40, 20)):
                        q = skia.Path().moveTo(-half - 8, y0 - 9).quadTo(-half * .6, y0 + 3, 0, y0 + 2).quadTo(half * .6, y0 + 3, half + 8, y0 - 9).lineTo(half * .55, y0 - t).lineTo(-half * .55, y0 - t).close()
                        p.fill(q, '#1f8a6a', 1, ('lin', [(0, y0 - t), (0, y0 + 3)], ['#4ac8a0', '#125a44']))
                        p.line(q, 2.4, '#ffd24a')
                    p.rect(-24, -58, 24, -48, '#d8301f')
        for x, y, s, c in ((66, 214, 1.5, '#fbe8dc'), (170, 226, 1.3, '#f6c8b4'), (300, 220, 1.6, '#fbe8dc'), (404, 210, 1.3, '#cfe4ee'), (236, 244, 1.4, '#fbe8dc'), (20, 240, 1.4, '#cfe4ee'), (440, 246, 1.3, '#f6c8b4')):
            cloud(p, x, y, s, c, '#c8583a', int(x) % 3 == 0)
        p.swell(spline([(470, 262), (436, 200), (452, 150), (412, 112)]), 22, 7, '#5a3420')   # a pine leans in
        for x, y, s in ((404, 106, 1.0), (448, 140, 1.1), (420, 178, .9), (380, 126, .7)):
            for i in range(18):
                a = math.pi + math.pi * i / 17
                p.line(spline([(x, y), (x + 32 * s * math.cos(a), y + 21 * s * math.sin(a))]), 2.6, ('#2f8a5a', '#1f6a48')[i % 2])
            p.line(spline([(x - 30 * s, y), (x, y + 3), (x + 30 * s, y)]), 3, '#16503a')
    return p.image()


def header(size):
    """The lit board over the snack counter in the arcade: 'as it tasted in the old days'."""
    from art_kit import Pen, letters, skia
    w, h = size
    p = Pen(w, h, '#fff2d8')
    p.rect(0, 0, w, h, '#fff2d8', 1, ('lin', [(0, 0), (0, h)], ['#f2d8a8', '#fffaf0', '#f2d8a8']))
    for d, t in ((7, 5), (15, 1.6)):
        p.line(skia.Path().addRect(skia.Rect(d, d, w - d, h - d)), t, '#b8201a')
    s = h * .66
    for i, c in enumerate('古早味'):
        x = w / 2 + (i - 1) * s * 1.35
        p.dot(x, h / 2, s * .60, '#b8201a')
        p.fill(letters(c, 'kai', s * .86, x, h / 2 + s * .315), '#fff6e0')
    for sx, t in ((-1, '小吃'), (1, '現做')):
        p.fill(letters(t, 'kai', s * .62, w / 2 + sx * w * .355, h / 2 + s * .23, gap=.15), '#b8201a')
    return p.image()


STOPS = [(0.0, (13, 16, 44)), (.24, (24, 26, 68)), (.44, (70, 46, 92)), (.58, (150, 80, 92)), (1, (226, 130, 82))]


def air(w, h, seed, fade):
    """Low cloud lit from below. `fade` is what share of its width it takes to grow out of a plain sky at either end."""
    import numpy as np
    from room_art import noise
    y, x = np.linspace(0, 1, h, dtype=np.float32), np.linspace(0, 1, w, dtype=np.float32)
    g = np.stack([np.interp(y, [a for a, _ in STOPS], [c[k] for _, c in STOPS]) for k in range(3)], -1)[:, None].repeat(w, 1).astype(np.float32)
    n = noise(w, h, 5, 8, seed, .55, 3.2) * 1.44 - .72 + 0.0
    k = np.clip(np.minimum(x, 1 - x) / fade, 0, 1)
    return g * (1 + n * k * k * (3 - 2 * k))[..., None]


def sky(size):
    """Over the roofs: the hills, the lights of the city and its water tanks, and low cloud that glows with them."""
    import numpy as np
    from PIL import Image
    from art_kit import Pen, blend, random, tone
    w, h = size
    im = Image.fromarray(np.clip(air(w, h, 12, .12), 0, 255).astype(np.uint8)).convert('RGBA')
    p = Pen(w, h, ss=2)
    r = random.Random(23)
    foot = lambda x: min(1.0, min(x, w - x) / (w * .10))              # everything sinks out of sight toward the ends
    for base, amp, c in ((.47, .06, '#4a3260'), (.53, .05, '#382548')):
        p.fill(poly_([(-10, h), *[(x, h * (1 - (1 - base + amp * (math.sin(x * .009 + base * 40) + .5 * math.sin(x * .023 + 2))) * (.3 + .7 * max(0, foot(x))))) for x in range(-10, w + 20, 14)], (w + 10, h)]), c)
        for i in range(60):
            x = r.uniform(w * .1, w * .9)
            p.dot(x, h * (base + r.uniform(.0, .06)), 1.1, '#ffd48a', .8)
    for row, (n, tall, base, haze) in enumerate(((40, .56, '#4a3058', .55), (32, .49, '#2e1c38', .25), (24, .42, '#1a1020', .05))):
        for i in range(n):
            x0 = (i + r.uniform(-.4, .4)) / n * w
            b, y0 = w / n * r.uniform(.7, 1.3), h * (1 - tall * r.uniform(.74, 1.0) * max(.2, foot(x0)))
            c = blend(base, '#a8604a', haze * .4)
            p.rect(x0, y0, x0 + b, h, c)
            p.rect(x0, y0, x0 + 1.4, h, tone(c, 1.8), .6)
            if r.random() < .75:                                       # a tank, a shed, a mast on the roof
                a = x0 + b * r.uniform(.1, .6)
                p.rect(a, y0 - 10, a + b * .26, y0, c), p.rect(a, y0 - 10, a + b * .26, y0 - 8, tone(c, 1.7))
                if r.random() < .4:
                    p.rect(a + 4, y0 - 26, a + 5.2, y0 - 10, tone(c, 1.4)), p.dot(a + 4.6, y0 - 27, 1.8, '#ff5a3a')
            step, cols = (6, 7.5, 9.5)[row], max(3, int(b / (6, 7, 9)[row]))
            hue = r.choice(('#ffd48a', '#ffe6b8', '#ffc26a', '#fff4e0', '#cfe8e0'))
            for j in range(int((h - y0) / step)):
                row_ = r.random()
                for q in range(cols):
                    if r.random() < (.62 if row_ < .3 else .22):
                        a = x0 + b * (q + .2) / cols
                        p.rect(a, y0 + 5 + j * step, a + b / cols * .58, y0 + 5 + j * step + step * .52, blend(hue, c, haze * .5), .95)
            if row and r.random() < .5:                                # a sign on its roof or down its side
                c2 = r.choice(('#ff4a3a', '#ffd24a', '#4ae0a0', '#ff7ab0', '#5ab8ff'))
                e = x0 + b * r.uniform(.1, .7)
                q = (e, y0 + 8, e + 7, y0 + 8 + r.uniform(24, 54)) if r.random() < .5 else (e, y0 - 10, e + b * .5, y0 - 2)
                p.rect(q[0] - 3, q[1] - 3, q[2] + 3, q[3] + 3, c2, .35, blur=5)
                p.rect(*q, c2)
    im.alpha_composite(p.image())
    return im


def dusk(size):
    """The rest of the sky."""
    import numpy as np
    from PIL import Image
    w, h = size
    return Image.fromarray(np.clip(air(w, h, 5, .2), 0, 255).astype(np.uint8)).convert('RGBA')


def patches(size):
    """Plain colours for what hangs with the lanterns: gold, red, a bulb's white, wire."""
    from art_kit import Pen
    w, h = size
    p = Pen(w, h)
    for i, c in enumerate(PATCH.values()):
        p.rect(w * i / len(PATCH), 0, w * (i + 1) / len(PATCH) + .5, h, c)
    return p.image()


PATCH = dict(gold='#f0b040', red='#c8281a', bulb='#fff2cc', wire='#2a1c16', green='#3f9a5a', amber='#ff9a3a')
W = 2048


def shine():
    """Everything on the sheet that shines: how it is drawn and its size."""
    b = board
    return dict(sky=(sky, 1400, 400), temple=(temple, 640, 640), banner=(banner, 920, 220), tower=(tower, 160, 420), moon=(moon, 140, 140), dusk=(dusk, 512, 180), patches=(patches, 192, 24),
                **{f'flats{i}': (flats(i), 340, 330) for i in range(3)}, **{f'stall{i}': (stall(i), 340, 240) for i in range(7)}, scene=(scene, 460, 260), header=(header, 640, 118),
                red=(lantern_red, 420, 200), **{f'paper{i}': (lantern(i), 440, 210) for i in range(6)},
                tofu=(b('臭豆腐', '#fff6e0', '#c41a14', 'STINKY TOFU'), 104, 300), beef=(b('牛肉麵', '#c8201a', '#ffe88a', 'BEEF NOODLES'), 108, 310), rice=(b('滷肉飯', '#f7c51e', '#8a1410', 'BRAISED PORK'), 108, 310),
                ice=(b('芒果冰', '#1f7ac0', '#fff2b0', 'MANGO ICE', rim='#ffd24a'), 104, 300), bun=(b('胡椒餅', '#7a1c14', '#ffd86a', 'PEPPER BUNS', 'kai'), 104, 300), herb=(b('青草茶', '#1f7a44', '#f4ffd8', 'HERB TEA', 'kai'), 104, 300),
                squid=(b('花枝丸', '#fff6e0', '#1f5a9a', 'SQUID BALLS'), 100, 290), sweet=(b('豆花', '#ffd8dc', '#b82a4a', 'TOFU PUDDING', 'heiblack', True), 230, 116), play=(b('麻將', '#0f5a3c', '#ffe88a', 'MAHJONG', 'songblack', True), 230, 116),
                mochi=(b('麻糬', '#f7e0f0', '#7a3a8a', 'MOCHI', 'heiblack', True), 230, 116))


def layout(which=None):
    """Where each picture lies on its sheet: (pixels, height, shares) of the painted sheet, or of the one that shines."""
    from art_kit import regions, shelves
    of = which or ART_
    if of is ART_:
        at, h = shelves({k: v[1:] for k, v in of.items()}, W, 6)
    else:
        first = dict(temple=(0, 0), sky=(640, 0), stall0=(640, 400), stall1=(980, 400), stall2=(1320, 400), stall3=(1660, 400))
        rest, h = shelves({k: v[1:] for k, v in of.items() if k not in first}, W, 0)
        at = {k: ((x, y, x + of[k][1], y + of[k][2]) if k in first else tuple(rest[k][i] + 640 * (i % 2) for i in range(4))) for k in of for x, y in [first.get(k, (0, 0))]}
        h += 640
    h = math.ceil(h / 64) * 64
    return at, h, regions(at, W, h)


SKY = (90.0, 44, 2.0, 36.0)                  # the picture of the city: how far off, how many degrees to each side, its foot and its top


def view(out):
    """The sheet of everything that shines by itself."""
    from PIL import Image
    of = shine()
    at, h, _ = layout(of)
    im = Image.new('RGB', (W, h), NIGHT)
    for k, (draw, a, b) in of.items():
        im.paste(draw((a, b)).convert('RGB'), at[k][:2])
    im.save(f'{out}/taipei-view.webp', 'WEBP', quality=84, method=6)
    print('taipei-view', im.size, os.path.getsize(f'{out}/taipei-view.webp') // 1024, 'KB')


def art(out):
    from art_kit import sheet
    at, h, _ = layout()
    return sheet({k: f((a, b)) for k, (f, a, b) in ART_.items()}, at, W, h, f'{out}/taipei-art', 82)


if __name__ == '__main__':
    out, what = sys.argv[1], sys.argv[2:] or ['art', 'view']
    os.makedirs(out, exist_ok=True)
    for w in what:
        globals()[w](out)
