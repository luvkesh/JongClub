"""What is painted in the Tokyo room, and the alley of neon beyond its paper screens.

    python tokyo_art.py OUTDIR [art view]     tokyo-art.webp, tokyo-art-a.webp and tokyo-view.webp

`art` holds the screens, the scroll, the robe, the cushions, the lacquer and whoever walks by; GOLD in it becomes gold leaf.
`view` shines by itself: the sky, the signs, the shops, and the light that falls on the paper from outside. The alley is
nobody's: its shops are any shops, and the arch over it says Mahjong Alley.
"""
import math
import os
import random
import sys

GOLD, GOLD2 = '#d9b05c', '#b98c3e'
INK, WHITE = '#14121a', '#f4efe6'
PINK, CYAN, VIOLET, AMBER = '#ff3d8a', '#38d8ff', '#9a5cff', '#ffb648'


# ------------------------------------------------------------ gold and lacquer

def billow(p, x, y, w, h, r, line, body, n=9, white=WHITE, foam=1.0, flip=False):
    """One wave as a screen painter draws it: a long back, a crest that hangs over and breaks into claws, and the water
    running up inside it in lines. (x, y) is its foot under the crest, w half its width, h its height."""
    from art_kit import poly, spline
    s = -1 if flip else 1
    at = lambda q: (x + s * q[0] * w, y - q[1] * h)
    back = [(-1.25, -0.02), (-0.86, 0.07), (-0.50, 0.26), (-0.22, 0.55), (0.04, 0.84), (0.27, 0.98), (0.48, 0.97), (0.63, 0.84), (0.66, 0.70)]
    inner = [(0.02, -0.02), (0.06, 0.12), (0.09, 0.30), (0.15, 0.50), (0.24, 0.66), (0.36, 0.76), (0.48, 0.79), (0.58, 0.77), (0.66, 0.70)]
    under = [(0.55, 0.735), (0.42, 0.71), (0.31, 0.60), (0.26, 0.42), (0.32, 0.22), (0.50, 0.07), (0.86, -0.02)]
    p.fill(spline([at(q) for q in back + under], True), body)
    p.fill(poly([at((-1.25, -0.02)), at((0.86, -0.02)), at((0.86, -0.3)), at((-1.25, -0.3))]), body)
    u = min(1.6, max(0.55, h / 150))
    for k in range(n):
        t = (k / (n - 1)) ** 0.9
        L = [((1 - t) * a[0] + t * b[0], (1 - t) * a[1] + t * b[1]) for a, b in zip(back, inner)]
        p.line(spline([at(q) for q in L]), (2.7 if k == 0 else 1.5 - 0.6 * t) * u, line, 1.0 if k == 0 else 0.92 - 0.25 * t)
    p.line(spline([at(q) for q in [back[-1]] + under]), 1.7 * u, line)
    for k in range(3):                                                 # the hollow under the crest
        q = [(a + 0.07 * (k + 1) * (1 - abs(i - 2) / 6), b - 0.012 * (k + 1)) for i, (a, b) in enumerate(under[1:])]
        p.line(spline([at(v) for v in q]), 0.9 * u, line, 0.55 - 0.12 * k)
    if not foam:
        return
    P = spline([at(q) for q in back])
    from art_kit import walk
    pts = walk(P, 26)
    for i, (cx, cy, a, t) in enumerate(pts):
        if t < 0.50:
            continue
        g = (t - 0.50) / 0.50
        z = h * foam * (0.045 + 0.062 * g)
        p.dot(cx, cy + z * 0.25, z * 0.60, white)
        b = a + s * (0.15 + 0.75 * g) + r.uniform(-0.2, 0.2)              # a claw, hooked at its end
        dx, dy = math.cos(b), math.sin(b)
        ox, oy = -dy * s, dx * s
        Q = [(cx, cy), (cx + dx * z * 0.9 - ox * z * 0.25, cy + dy * z * 0.9 - oy * z * 0.25), (cx + dx * z * 1.7 + ox * z * 0.10, cy + dy * z * 1.7 + oy * z * 0.10), (cx + dx * z * 1.75 + ox * z * 0.80, cy + dy * z * 1.75 + oy * z * 0.80)]
        p.swell(spline(Q), z * 0.72, z * 0.10, white, 1, 16, z * 0.46)
        if i % 2 == 0:
            p.swell(spline([(a_, b_ + z * 0.16) for a_, b_ in Q[:3]]), z * 0.10, z * 0.05, '#8d8a9c', 0.9, 12)
    tx, ty = at((0.62, 0.86))
    for _ in range(int(20 * foam)):
        a, d = r.uniform(-1.5, 1.3), h * r.uniform(0.05, 0.42)
        p.dot(tx + s * d * math.cos(a), ty + d * math.sin(a), h * r.uniform(0.006, 0.016), white, 0.95)


def sea(p, x0, x1, base, rows, tall, wide, r, line, body, n=9, foam=1.0):
    """Row before row of waves, the far ones first, long swells running between them."""
    from art_kit import skia, spline
    for j in range(rows):
        f = (j + 1) / rows
        h, w = tall * (0.50 + 0.50 * f), wide * (0.55 + 0.45 * f)
        y = base[0] + (base[1] - base[0]) * f ** 1.1
        x = x0 - r.uniform(0.1, 0.9) * w
        while x < x1 + w:
            k = r.uniform(0.66, 1.12)
            billow(p, x, y + r.uniform(-0.04, 0.04) * h, w * (0.85 + 0.15 * k), h * k, r, line, body, n, foam=foam)
            x += w * r.uniform(1.45, 1.95)
        P = [(x0 - 20 + (x1 - x0 + 40) * i / 14, y + (0.05 if i % 2 else -0.045) * h * r.uniform(0.6, 1.2)) for i in range(15)]
        run = skia.Path(spline(P))
        run.lineTo(x1 + 20, base[1] + 600).lineTo(x0 - 20, base[1] + 600).close()
        p.fill(run, body)
        for k in range(5):
            q = skia.Path(spline(P))
            q.offset(0, k * h * 0.052)
            p.line(q, (1.9 - 0.25 * k) * min(1.4, max(0.5, h / 150)), line, 1.0 - 0.17 * k)


def crane(p, x, y, s, a=0.0, up=1.0, flip=False, white=WHITE):
    """A crane in flight: long neck, broad wings with black at their ends, a red crown."""
    from art_kit import poly, spline
    with p.at(x, y, a, s, flip):
        ink = '#1a1820'
        for side, k in ((-1, .86), (1, 1.0)):                          # the far wing, then the near one
            q = -up if side > 0 else -up * .82
            root, tip = (-6 + 8 * side, -2), (-34 + 30 * side, q * 64)
            lead = [root, (root[0] + 10, q * 20), (tip[0] + 16, q * 48), tip]
            for i in range(11):
                t = i / 10
                m = spline(lead)
                bx = root[0] + (tip[0] - root[0]) * t + 10 * math.sin(math.pi * t)
                by = root[1] + (tip[1] - root[1]) * t
                ln = 30 * (1 - .30 * t) * k
                an = math.pi * .86 - .55 * t * up + (0 if side > 0 else .12)
                ex, ey = bx + ln * math.cos(an), by + ln * math.sin(an) * .55 + 7 * (1 - t)
                w = 4.4 * k
                nx, ny = -math.sin(an) * w, math.cos(an) * w
                c = ink if t > .62 else white if side > 0 else '#d6d2cc'
                p.fill(poly([(bx, by), (bx + nx + (ex - bx) * .5, by + ny + (ey - by) * .5), (ex, ey), (bx - nx + (ex - bx) * .5, by - ny + (ey - by) * .5)]), c)
                p.line(poly([(bx, by), (ex, ey)], False), .5, '#8c8890' if c != ink else '#4a4652', .7)
            p.swell(spline(lead), 5.5 * k, 1.6, white if side > 0 else '#dcd8d2', 1, 20, 4.2 * k)
        p.fill(spline([(-30, 3), (-12, -7), (12, -6), (24, 0), (10, 8), (-14, 9)], True), white)
        for i in range(5):                                             # the dark plumes over its tail
            p.swell(spline([(-20, 2 + i), (-34, 3 + i * 1.8), (-46 - i, 8 + i * 2.6)]), 3.2, 1.0, ink)
        p.swell(spline([(20, -1), (36, -6), (50, -7), (62, -3)]), 6.0, 3.0, white, 1, 20, 3.6)
        p.swell(spline([(34, -5), (48, -7), (60, -4)]), 1.5, 3.0, ink, .95, 16, 3.0)
        p.dot(64, -3, 3.6, white)
        p.dot(64.5, -5.2, 2.2, '#c82a22')
        p.line(poly([(67, -2.6), (81, .4)], False), 1.5, '#8a7a4a')
        p.dot(65.6, -3.4, .8, ink)
        for k in (0, 1.6):                                             # legs held out behind
            p.line(poly([(-24, 5 + k), (-60, 10 + k * 1.4)], False), 1.2, '#3a363e')


def dust(p, x0, x1, y0, y1, n, r, color=GOLD, big=1.5, thin=1.6):
    """Gold sprinkled into wet lacquer, thinning upward."""
    for _ in range(n):
        t = r.random() ** thin
        p.dot(r.uniform(x0, x1), y1 + (y0 - y1) * t, r.uniform(.35, big) * (1 - .5 * t), color, r.uniform(.55, 1.0))


def mural(size):
    """Eight sliding doors of black lacquer: a sea in gold under a great moon, cranes crossing it."""
    from art_kit import Pen, random, skia, spline
    w, h = size
    p = Pen(w, h)
    r = random.Random(6)
    mx, my, mr = w * .70, h * .33, h * .235
    p.dot(mx, my, mr * 1.9, GOLD2, .16, ('rad', [(mx, my), mr * 1.9], [(GOLD2, .34), (GOLD2, .0)]))
    p.dot(mx, my, mr, GOLD)
    for d in (3.5, 9):
        p.line(skia.Path().addCircle(mx, my, mr + d), 1.1, GOLD, .8)
    for y, x0, x1, t in ((.20, .02, .30, 1.0), (.27, .10, .46, .8), (.13, .36, .60, .7), (.40, .58, .92, 1.0), (.47, .66, 1.02, .8), (.17, .80, 1.03, .8)):     # bands of mist laid in gold dust
        q = skia.Path().addRRect(skia.RRect.MakeRectXY(skia.Rect(x0 * w, (y - .022 * t) * h, x1 * w, (y + .022 * t) * h), 40, 40))
        p.fill(q, '#141016')
        with p.clip(q):
            dust(p, x0 * w, x1 * w, (y - .02 * t) * h, (y + .022 * t) * h, int((x1 - x0) * 2600 * t), r, GOLD, 1.3, 1.1)
        p.line(q, 1.0, GOLD2, .8)
    dust(p, 0, w, h * .30, h * .72, 3000, r, GOLD, 1.0, 2.2)
    sea(p, 0, w, (h * .66, h * .985), 4, h * .40, w * .125, r, GOLD, '#0f0c12', 10)
    for x, y, s, a, up, fl in ((.17, .43, .98, -.16, 1, False), (.275, .315, .80, -.10, .75, False), (.365, .47, .66, -.20, .9, False), (.50, .28, .92, -.12, 1, False), (.585, .43, .56, -.05, .7, False), (.90, .30, .70, -.18, .9, False)):
        crane(p, x * w, y * h, s * h / 456, a, up, fl)
    return p.image()


def irises(size):
    """Irises on six leaves of gold: nothing but blue flowers and green blades, rising and falling like music."""
    from art_kit import Pen, blend, random, spline, tone
    w, h = size
    p = Pen(w, h)
    r = random.Random(17)
    cell = 34
    for i in range(int(w / cell) + 2):                                 # the seams of the leaf
        for j in range(int(h / cell) + 2):
            x, y = i * cell, j * cell
            p.rect(x - .5, y, x + .5, y + cell, '#8a6428', r.uniform(.10, .34))
            p.rect(x, y - .5, x + cell, y + .5, '#8a6428', r.uniform(.10, .34))
            if r.random() < .3:
                p.rect(x, y, x + cell, y + cell, r.choice(('#7a5420', '#f6dc9c')), r.uniform(.04, .12))
    greens = ('#2f6a46', '#3f8054', '#24563e', '#5a9460')
    blues = ('#26348c', '#3246a8', '#1d2a74', '#4a5cc0')

    def flower(x, y, s, a, bud=False):
        c = r.choice(blues)
        with p.at(x, y, a, s):
            if bud:
                p.fill(spline([(0, 6), (-5, -4), (-2, -20), (1, -25), (5, -14), (5, -2)], True), c, 1, ('lin', [(-5, 0), (6, -10)], [tone(c, .8), tone(c, 1.4)]))
                p.fill(spline([(0, 9), (-5, 2), (-4, -7), (0, -3), (4, -8), (5, 2)], True), '#3f8054')
                return
            for k, l in ((-.36, 24), (.36, 24), (0, 28)):              # what stands
                q = spline([(0, 0), (math.sin(k - .24) * l * .7, -math.cos(k - .24) * l * .7), (math.sin(k) * l, -math.cos(k) * l), (math.sin(k + .24) * l * .7, -math.cos(k + .24) * l * .7)], True)
                p.fill(q, c, 1, ('lin', [(0, 0), (0, -28)], [tone(c, .72), tone(c, 1.45)]))
                p.line(q, .8, tone(c, .5), .7)
            for k in (-1, 1, 0):                                       # what falls
                P = [(0, -2), (k * 13 - 5, 1), (k * 21 - (9 if k == 0 else 3), 15), (k * 19, 25 if k == 0 else 23), (k * 21 + (9 if k == 0 else 4), 13), (k * 12 + 5, 0)]
                q = spline(P, True)
                p.fill(q, c, 1, ('lin', [(0, 0), (k * 14, 24)], [tone(c, 1.5), tone(c, .82)]))
                p.line(q, .9, tone(c, .5), .8)
                p.swell(spline([(0, 1), (k * 11, 7), (k * 17, 15)]), 3.2, .6, '#f3e2a0', .95, 12)
    # clumps along a line that climbs, dips and climbs again
    for i in range(23):
        t = (i + .5) / 23
        x = t * w + r.uniform(-9, 9)
        up = .50 + .30 * math.sin(t * 6.4 + .5) + .12 * math.sin(t * 15)
        foot = h * (1.06 - .13 * max(0, math.sin(t * 6.4 - 1.0)))
        top = h * (.80 - .42 * up)
        for k in range(r.randrange(9, 13)):                            # blades
            a = r.uniform(-.30, .30)
            L = (foot - top) * r.uniform(.62, 1.02)
            bx = x + r.uniform(-19, 19)
            tx = bx + math.sin(a) * L * .55
            g = r.choice(greens)
            p.swell(spline([(bx - a * 12, foot + r.uniform(-9, 9)), (bx + a * 14, foot - L * .45), (tx, foot - L)]), 1.2, .8, g, 1, 34, 7.8)
            p.swell(spline([(bx + 1, foot), (bx + a * 14 + 1, foot - L * .45), (tx, foot - L)]), 1.1, .3, blend(g, '#c8e0a0', .5), .8, 20)
        for k in range(r.choice((2, 2, 3, 3, 4))):
            fx, fy = x + r.uniform(-24, 24), top + r.uniform(-14, h * .16)
            p.swell(spline([(x + (fx - x) * .3, foot - 8), (x + (fx - x) * .7, (foot + fy) / 2), (fx, fy + 6)]), 1.6, 2.6, '#2f6a46', 1, 20, 3.4)
            flower(fx, fy, r.uniform(.86, 1.12) * h / 444, r.uniform(-.16, .16), r.random() < .18)
    return p.image()


def scroll(size):
    """A hanging scroll: a sparrow on snowy bamboo before the moon, in ink, mounted in silk."""
    from art_kit import Pen, letters, random, skia, spline, tone
    w, h = size
    p = Pen(w, h, '#28324a')
    r = random.Random(2)
    for j in range(0, h, 13):                                          # the silk's small waves
        for i in range(-1, w // 13 + 1):
            x, y = i * 13 + (j // 13 % 2) * 6.5, j
            for q in (6.2, 3.6):
                p.line(skia.Path().addArc(skia.Rect(x - q, y - q, x + q, y + q), 180, 180), .8, '#46547a', .8)
    for y0, y1 in ((h * .085, h * .115), (h * .815, h * .845)):
        p.rect(0, y0, w, y1, '#b58a45')
        for i in range(0, w, 8):
            p.dot(i + 4, (y0 + y1) / 2, 2.2, '#6a2a22')
    x0, x1, y0, y1 = w * .10, w * .90, h * .125, h * .805
    p.rect(x0, y0, x1, y1, '#e9dfc9', 1, ('lin', [(0, y0), (0, y1)], ['#efe6d2', '#e2d6bb', '#d8cbb0']))
    with p.clip(skia.Path().addRect(skia.Rect(x0, y0, x1, y1))):
        for _ in range(200):
            p.rect(*(lambda a, b: (a, b, a + r.uniform(4, 26), b + .6))(r.uniform(x0, x1), r.uniform(y0, y1)), '#b8a884', .20)
        mx, my, mr = w * .58, h * .30, w * .24
        p.rect(x0, y0, x1, y1, '#4a4a54', 1, ('rad', [(mx, my), w * .95], [('#4a4a54', .10), ('#4a4a54', .44), ('#4a4a54', .10)]))
        p.dot(mx, my, mr, '#f6efdd')
        p.dot(mx, my, mr + 3, '#f6efdd', .5, None, 5)
        for x, a, t, k in ((w * .30, .05, 13, 1.0), (w * .80, -.09, 8, .55), (w * .20, -.03, 7, .42)):    # stalks, joint by joint
            y = h * .84
            while y > y0 - 20:
                L = r.uniform(58, 78)
                xa, xb = x + (h * .84 - y) * a, x + (h * .84 - y + L) * a
                p.fill(skia.Path().moveTo(xa - t / 2, y).lineTo(xb - t / 2, y - L + 3).lineTo(xb + t / 2, y - L + 3).lineTo(xa + t / 2, y).close(), INK, .8 * k, ('lin', [(xa - t / 2, 0), (xa + t / 2, 0)], [(INK, .85 * k), (INK, .30 * k), (INK, .62 * k)]))
                p.line(spline([(xb - t * .62, y - L + 2), (xb, y - L - .5), (xb + t * .62, y - L + 2)]), 2.4, INK, .9 * k)
                y -= L
        for cx, cy, n, k, s in ((w * .42, h * .50, 13, .95, 1.0), (w * .66, h * .61, 11, .8, .9), (w * .28, h * .30, 10, .85, .9), (w * .78, h * .43, 7, .45, .8), (w * .24, h * .68, 9, .5, .85)):
            for _ in range(n):                                         # leaves in one stroke each
                a = r.gauss(1.35, .55)
                L = r.uniform(34, 62) * s
                x, y = cx + r.uniform(-24, 24), cy + r.uniform(-18, 18)
                p.swell(spline([(x, y), (x + L * .5 * math.cos(a) + 3, y + L * .5 * math.sin(a)), (x + L * math.cos(a), y + L * math.sin(a))]), 1.6, .4, INK, k * r.uniform(.6, 1), 18, 8.0 * s)
        # snow lying on a bent twig, and the sparrow
        P = [(w * .33, h * .47), (w * .50, h * .455), (w * .66, h * .475), (w * .84, h * .53)]
        p.swell(spline(P), 5.5, 2.0, INK, .92, 30)
        p.swell(spline([(x, y - 3.4) for x, y in P]), 4.2, 1.6, '#fbf7ec', 1, 30, 5.6)
        with p.at(w * .565, h * .440, -.05, w / 240 * 1.05):
            p.fill(spline([(-24, -2), (-13, -17), (4, -21), (19, -14), (20, -2), (8, 8), (-10, 8)], True), '#8a5a34', 1, ('lin', [(0, -20), (0, 9)], ['#7a4a2a', '#a8763f', '#efe4cc']))
            p.fill(spline([(-18, -5), (-34, 0), (-46, 6), (-43, 9), (-28, 5), (-14, 3)], True), '#4e3322')
            p.fill(spline([(-22, -4), (-7, -13), (8, -8), (0, 2), (-17, 3)], True), '#5e3a22')
            for k in range(4):
                p.line(spline([(-18 + k * 6, -3 + k * .3), (-10 + k * 5, 1)]), 1.0, '#e0c79a', .9)
            p.dot(20, -20, 10.2, '#7e4526')
            p.fill(spline([(13, -17), (20, -13), (28, -15), (26, -9), (16, -9)], True), '#f2e9d6')
            p.dot(20.5, -14, 2.4, INK)
            p.dot(23.5, -21.5, 1.7, INK)
            p.dot(24, -22, .5, '#ffffff')
            p.fill(skia.Path().moveTo(29, -21).lineTo(37, -18.5).lineTo(29, -16.5).close(), '#2a221c')
            for k in (0, 6):
                p.line(spline([(-2 + k, 7), (-1 + k, 13)]), 1.4, '#6a4a3a')
        p.fill(letters('雀', 'kai', 25, w * .795, h * .745), '#1c1820', .92)
        p.rect(w * .755, h * .762, w * .835, h * .762 + w * .08, '#b8281e', .95, r=2)
        p.fill(letters('友', 'kai', 14, w * .795, h * .762 + w * .062), '#f2e6d0')
    p.line(skia.Path().addRect(skia.Rect(x0, y0, x1, y1)), 1.4, '#b58a45')
    return p.image()


def robe(size):
    """A robe spread on its stand: night at the shoulders, a sea breaking round its hem, cranes and fallen maple leaves."""
    from art_kit import Pen, blend, poly, random, skia, spline
    w, h = size
    p = Pen(w, h)
    r = random.Random(9)
    m = w / 2
    body = poly([(m - w * .20, h * .045), (m + w * .20, h * .045), (w * .985, h * .075), (w * .985, h * .60), (w * .765, h * .615), (w * .755, h * .36), (w * .735, h * .965), (m, h * .985), (w * .265, h * .965), (w * .245, h * .36), (w * .235, h * .615), (w * .015, h * .60), (w * .015, h * .075)])
    p.fill(body, '#17142c', 1, ('lin', [(0, 0), (0, h)], ['#0d0b14', '#141230', '#2a2260', '#4a2a68']))
    with p.clip(body):
        dust(p, 0, w, h * .35, h * .95, 1500, r, GOLD, 1.2, 1.8)
        for x, y in ((w * .12, h * .585), (w * .88, h * .585)):
            with p.clip(skia.Path().addRect(skia.Rect(x - w * .135, 0, x + w * .135, h))):
                sea(p, x - w * .14, x + w * .14, (y - h * .05, y), 2, h * .13, w * .12, r, GOLD, '#1b1840', 7)
        sea(p, w * .2, w * .8, (h * .76, h * .965), 3, h * .235, w * .20, r, GOLD, '#15123a', 9)
        for x, y, s, a, fl in ((.335, .47, .86, -.25, False), (.64, .56, .72, -.15, True), (.115, .26, .62, -.3, False), (.885, .24, .62, -.3, True), (.565, .34, .62, -.4, False)):
            crane(p, x * w, y * h, s * w / 620, a, 1.0, fl)
        for _ in range(26):                                            # maple leaves on the wind
            x, y, s = r.uniform(.03, .97) * w, r.uniform(.12, .93) * h, r.uniform(5, 9.5)
            c = r.choice(('#d8402a', '#e8702e', '#c42a34', '#e8a03a'))
            with p.at(x, y, r.uniform(0, 6.3), s):
                P = []
                for i in range(10):
                    a = math.tau * i / 10
                    d = (1.0 if i % 2 == 0 else .36) * (.72 if i == 5 else 1)
                    P.append((d * math.cos(a), d * math.sin(a)))
                p.fill(poly(P), c)
                p.line(poly([(-.2, 0), (-1.35, .1)], False), .13, c)
        # folds, the seam of the back, the ends of the sleeves
        for x, a in ((.30, .20), (.41, .16), (.59, .16), (.70, .20)):
            p.line(spline([(x * w, h * .2), (x * w + r.uniform(-5, 5), h * .6), (x * w, h)]), 9, '#000000', a, blur=7)
        p.rect(m - .8, h * .05, m + .8, h, '#000000', .5)
        for x in (w * .245, w * .755):
            p.line(poly([(x, h * .05), (x, h * .62)], False), 3, '#000000', .4, blur=2)
        for x0, x1 in ((0, w * .03), (w * .97, w)):
            p.rect(x0, 0, x1, h * .62, '#b3262e')
        p.rect(0, h * .592, w * .24, h * .62, '#b3262e')
        p.rect(w * .76, h * .592, w, h * .62, '#b3262e')
        p.rect(w * .2, h * .957, w * .8, h, '#b3262e')
    collar = poly([(m - w * .085, h * .012), (m + w * .085, h * .012), (m + w * .115, h * .075), (m + w * .06, h * .055), (m - w * .06, h * .055), (m - w * .115, h * .075)])
    p.fill(collar, '#b3262e')
    p.line(collar, 1.6, GOLD)
    p.line(body, 1.2, '#070610', .8)
    return p.image()


# ------------------------------------------------------------ cloth and small things

def weave(p, w, h, a=.10):
    from art_kit import random
    r = random.Random(1)
    for y in range(0, h, 2):
        p.rect(0, y, w, y + .8, '#000000', a * r.uniform(.4, 1.2))
    for x in range(0, w, 2):
        p.rect(x, 0, x + .8, h, '#ffffff', a * .55 * r.uniform(.4, 1.2))


def hemp(ground, ink):
    def draw(size):
        """The hemp-leaf pattern, stars of six within triangles."""
        from art_kit import Pen, poly
        w, h = size
        p = Pen(w, h, ground)
        s = w / 5
        H = s * math.sqrt(3) / 2
        for j in range(-1, int(h / H) + 2):
            for i in range(-1, 7):
                x, y = i * s + (j % 2) * s / 2, j * H
                a, b, c, d = (x, y), (x + s, y), (x + s / 2, y + H), (x + s / 2, y - H)
                for t in ((a, b, c), (a, b, d)):
                    g = tuple(sum(q[k] for q in t) / 3 for k in (0, 1))
                    p.line(poly(t), 2.0, ink)
                    for q in t:
                        p.line(poly([q, g], False), 2.0, ink)
        weave(p, w, h)
        return p.image()
    return draw


def rings(ground, ink, dot):
    def draw(size):
        """Seven treasures: circles that share their quarters."""
        from art_kit import Pen, skia
        w, h = size
        p = Pen(w, h, ground)
        s = w / 5
        for j in range(-1, 12):
            for i in range(-1, 7):
                x, y = i * s + (j % 2) * s / 2, j * s / 2
                p.line(skia.Path().addCircle(x, y, s / 2), 3.0, ink)
                p.dot(x, y, s * .055, dot)
        weave(p, w, h)
        return p.image()
    return draw


def seas(ground, inks):
    def draw(size):
        """The blue sea: fans of waves, row on row."""
        from art_kit import Pen, skia
        w, h = size
        p = Pen(w, h, ground)
        s = w / 6
        for j in range(0, 16):
            y = j * s * .32 + s * .1
            for i in range(-1, 8):
                x = i * s + (j % 2) * s / 2
                for k, q in enumerate((.60, .47, .34, .21, .08)):
                    p.dot(x, y + s * .28, s * q, inks[k % len(inks)] if k % 2 == 0 else ground)
        weave(p, w, h)
        return p.image()
    return draw


def lacquer(size):
    """The top of a black table in sprinkled gold: a pine, the moon, two cranes, a line of waves round its rim."""
    from art_kit import Pen, random, skia, spline
    w, h = size
    p = Pen(w, h)
    r = random.Random(5)
    m, R = w / 2, w / 2
    disc = skia.Path().addCircle(m, m, R * .985)
    with p.clip(disc):
        for _ in range(2600):                                          # gold dust, thick toward the rim
            a, d = r.uniform(0, math.tau), R * math.sqrt(r.uniform(.42, 1.0))
            p.dot(m + d * math.cos(a), m + d * math.sin(a), r.uniform(.4, 1.3) * (d / R) ** 2, GOLD, .9)
    for q, t in ((.965, 3.0), (.935, 1.0), (.80, 1.0), (.785, 2.0)):
        p.line(skia.Path().addCircle(m, m, R * q), t, GOLD)
    n = 40
    for i in range(n):                                                 # waves round the rim
        a = math.tau * i / n
        with p.at(m + R * .868 * math.cos(a), m + R * .868 * math.sin(a), a + math.pi / 2):
            for q in (13.5, 9.5, 5.5):
                p.line(skia.Path().addArc(skia.Rect(-q * w / 420, -q * w / 420 + 5, q * w / 420, q * w / 420 + 5), 180, 180), 1.6, GOLD)
    p.dot(m + R * .30, m - R * .30, R * .20, GOLD)
    trunk = [(m - R * .62, m + R * .42), (m - R * .40, m + R * .16), (m - R * .44, m - R * .08), (m - R * .14, m - R * .22), (m + R * .06, m - R * .06), (m + R * .34, m + R * .06)]
    p.swell(spline(trunk), 14 * w / 420, 3, GOLD2, 1, 40, 9 * w / 420)
    p.swell(spline([(x, y - 2) for x, y in trunk]), 4, 1, GOLD, 1, 40, 3)
    for x, y, s in ((-.50, -.10, 1.0), (-.30, -.38, 1.1), (-.02, -.40, .95), (.10, -.12, .9), (.36, .02, 1.0), (-.62, .14, .8), (.16, .16, .8), (-.22, .10, .7)):
        cx, cy = m + R * x, m + R * y
        for k in range(3):                                             # clouds of needles
            qx, qy = cx + (k - 1) * 19 * s * w / 420, cy + abs(k - 1) * 5
            for i in range(17):
                a = math.pi + math.pi * i / 16
                L = 17 * s * w / 420
                p.line(skia.Path().moveTo(qx, qy).lineTo(qx + L * math.cos(a), qy + L * .82 * math.sin(a)), 1.2, GOLD)
    crane(p, m + R * .20, m + R * .43, .66 * w / 420, -.25, 1.0, False, GOLD)
    crane(p, m - R * .14, m + R * .57, .52 * w / 420, -.12, .8, False, GOLD)
    return p.image()


def crest(k):
    def draw(size):
        """One field of the coffered ceiling: a flower or a bird in a ring."""
        from art_kit import Pen, poly, random, skia, spline, tone
        w, h = size
        p = Pen(w, h)
        m = w / 2
        r = random.Random(k)
        u = w / 150
        p.dot(m, m, 66 * u, ('#1f3f5c', '#7a1f24', '#1f4a38', '#3a2a5a', '#7a3a1a', '#15304a')[k])
        for q, t in ((66, 2.2), (60, 1.0)):
            p.line(skia.Path().addCircle(m, m, q * u), t * u, GOLD)
        with p.at(m, m, 0, u):
            if k == 0:                                                 # chrysanthemum
                for q, n, L, c in ((0, 24, 50, '#f0c84c'), (1, 20, 38, '#f6e6a8'), (2, 14, 25, '#fff6d8')):
                    for i in range(n):
                        p.petal(0, 0, math.tau * (i + .5 * q) / n, 4, L, 10 - 2 * q, c, tone(c, .55), .7)
                p.dot(0, 0, 7, GOLD)
            elif k == 1:                                               # plum
                for i in range(5):
                    a = math.tau * i / 5 - math.pi / 2
                    p.dot(26 * math.cos(a), 26 * math.sin(a), 21, '#ffe6ec')
                    p.line(skia.Path().addCircle(26 * math.cos(a), 26 * math.sin(a), 21), 1.2, '#c24a68')
                for i in range(20):
                    a = math.tau * i / 20
                    p.line(poly([(0, 0), (19 * math.cos(a), 19 * math.sin(a))], False), 1, GOLD)
                    p.dot(20 * math.cos(a), 20 * math.sin(a), 2, GOLD)
                p.dot(0, 0, 6, '#c24a68')
            elif k == 2:                                               # bamboo leaves
                for i in range(3):
                    a = math.tau * i / 3 - math.pi / 2
                    for q, L in ((-.62, 40), (.62, 40), (0, 52)):
                        p.petal(0, 0, a + q, 5, L, 15, '#a8d08a', '#3a6a3a', .42)
                p.dot(0, 0, 5, GOLD)
            elif k == 3:                                               # iris
                p.iris(0, 6, 46, -math.pi / 2, '#8a78e8', '#2a1f6a')
                for s in (-1, 1):
                    p.leaf(0, 44, -math.pi / 2 + s * .75, 58, 10, '#5a9a68', .25, '#24563e')
            elif k == 4:                                               # maple
                for x, y, s, a, c in ((-16, -10, 30, .3, '#f0803a'), (20, 12, 27, 1.2, '#f2b23c'), (-10, 30, 20, 2.2, '#e85a34'), (22, -28, 18, -.6, '#ffd27a')):
                    with p.at(x, y, a, s):
                        for i in range(7):
                            p.petal(0, 0, math.tau * (i + .5) / 8 - 1.4, 0, 1.0 if i in (2, 3, 4) else .74, .34, c, tone(c, .5), .45, ew=.03)
            else:                                                      # crane in the ring
                crane(p, -4, 14, .95, -.45, 1.0)
        return p.image()
    return draw


def pine(size):
    """A pad of pine needles for the small tree on its stand."""
    from art_kit import Pen, blend, random
    w, h = size
    p = Pen(w, h)
    r = random.Random(3)
    spots = sorted(((w * (.5 + .42 * math.cos(a) * q), h * (.60 + .30 * math.sin(a) * q)) for a, q in ((2.39996 * i, math.sqrt((i + .5) / 58)) for i in range(58))), key=lambda s: -s[1])
    for x, y in spots:
        lit = 1 - y / h
        for i in range(26):
            a = -math.pi / 2 + r.gauss(0, 1.0)
            L = r.uniform(17, 30)
            c = blend('#1d3a24', blend('#4f8044', '#a8c868', r.random()), max(0, min(1, lit * 1.5 + r.uniform(-.3, .3))))
            p.line(__import__('skia').Path().moveTo(x, y).quadTo(x + L * .5 * math.cos(a), y + L * .5 * math.sin(a), x + L * math.cos(a + .14), y + L * math.sin(a + .14)), 1.25, c)
    return p.image()


def plum(size):
    """A branch of red plum for the alcove."""
    from art_kit import Pen, random, spline, tone
    w, h = size
    p = Pen(w, h)
    r = random.Random(21)
    limbs = [[(w * .47, h), (w * .44, h * .80), (w * .55, h * .62), (w * .42, h * .44), (w * .52, h * .22), (w * .44, h * .03)],
             [(w * .54, h * .64), (w * .72, h * .55), (w * .80, h * .40), (w * .97, h * .30)], [(w * .43, h * .46), (w * .26, h * .40), (w * .20, h * .24), (w * .05, h * .17)],
             [(w * .50, h * .28), (w * .64, h * .20), (w * .70, h * .08)], [(w * .78, h * .43), (w * .90, h * .47)], [(w * .22, h * .30), (w * .10, h * .34)]]
    for i, l in enumerate(limbs):
        t = (15, 8, 8, 5, 4, 4)[i]
        p.swell(spline(l), t, 1.6, '#3a2620', 1, 40, t * .6)
        p.swell(spline([(x - 1.4, y - 1) for x, y in l]), t * .3, .5, '#7a5a48', .9, 40, t * .2)
    from art_kit import walk
    for i, l in enumerate(limbs):
        for x, y, a, t in walk(spline(l), (11, 8, 8, 6, 3, 3)[i]):
            if i == 0 and t < .34 or r.random() < .12:
                continue
            x, y, s = x + r.uniform(-9, 9), y + r.uniform(-9, 9), r.uniform(7.5, 11.5)
            c = r.choice(('#d2264a', '#e8486a', '#b81c3e'))
            if r.random() < .28:
                p.dot(x, y, s * .52, c, 1, ('rad', [(x - 2, y - 2), s * .6], [tone(c, 1.6), tone(c, .8)]))
                continue
            for k in range(5):
                q = math.tau * k / 5 + i
                p.dot(x + s * .62 * math.cos(q), y + s * .62 * math.sin(q), s * .55, c, 1, ('rad', [(x, y), s * 1.2], [tone(c, .66), tone(c, 1.35)]))
            for k in range(9):
                q = math.tau * k / 9
                p.dot(x + s * .44 * math.cos(q), y + s * .44 * math.sin(q), 1.0, '#ffe9a8')
            p.dot(x, y, 1.8, '#ffe9a8')
    return p.image()


def fan(size):
    """An open fan: red with a gold sun and mist."""
    from art_kit import Pen, poly, random, skia
    w, h = size
    p = Pen(w, h)
    cx, cy, R0, R1 = w / 2, h * .97, h * .40, h * .955
    n, a0, a1 = 22, math.pi * 1.09, math.pi * 1.91
    r = random.Random(1)
    at = lambda q, a: (cx + q * math.cos(a), cy + q * math.sin(a))
    paper = poly([at(R1, a0 + (a1 - a0) * i / 60) for i in range(61)] + [at(R0, a1 + (a0 - a1) * i / 60) for i in range(61)])
    for i in range(n + 1):
        a = a0 + (a1 - a0) * i / n
        p.line(poly([at(0, a), at(R1 * .97, a)], False), 3.4 if i in (0, n) else 2.4, '#1a1214')
    p.fill(paper, '#a81f26', 1, ('rad', [(cx, cy), R1], ['#6a1018', '#8a1820', '#c22a2e']))
    with p.clip(paper):
        x, y = at(h * .70, math.pi * 1.62)
        p.dot(x, y, h * .15, GOLD)
        for q, b0, b1 in ((.60, 1.10, 1.45), (.70, 1.18, 1.38), (.84, 1.56, 1.88), (.55, 1.55, 1.8)):
            p.line(poly([at(h * q, math.pi * (b0 + (b1 - b0) * i / 20)) for i in range(21)], False), 9, GOLD)
        dust(p, 0, w, 0, h, 700, r, GOLD, 1.3, 1.0)
        for i in range(n):                                             # its folds
            a, b = a0 + (a1 - a0) * i / n, a0 + (a1 - a0) * (i + .5) / n
            p.fill(poly([at(0, a), at(R1 * 1.1, a), at(R1 * 1.1, b), at(0, b)]), '#000000', .16)
    p.line(poly([at(R1, a0 + (a1 - a0) * i / 60) for i in range(61)], False), 2.2, GOLD)
    p.dot(cx, cy, 3.4, GOLD)
    return p.image()


def bottles(size):
    """The labels of a row of sake bottles."""
    from art_kit import Pen, letters
    w, h = size
    p = Pen(w, h, '#101418')
    names = (('月', '#f2ead8', '#1c1c22'), ('鶴', '#1c2a4a', '#e8d9a8'), ('雪', '#f2ead8', '#28508a'), ('松', '#c8a24c', '#2a1a10'), ('波', '#f2ead8', '#a82a24'), ('龍', '#8a1f22', '#f0dca0'), ('花', '#f2ead8', '#b83a5a'), ('風', '#27463a', '#f0e6c8'))
    for i, (c, g, ink) in enumerate(names):
        x = i * w / 8
        p.rect(x, 0, x + w / 8, h, g)
        p.rect(x + 4, 4, x + w / 8 - 4, h - 4, ink, .0)
        p.line(__import__('skia').Path().addRect(__import__('skia').Rect(x + 5, 5, x + w / 8 - 5, h - 5)), 1.4, ink, .7)
        p.fill(letters(c, 'kai', w / 8 * .72, x + w / 16, h * .5 + w / 8 * .26), ink)
    return p.image()


def barrel(k):
    def draw(size):
        """The straw a barrel of sake is wrapped in, its name brushed on twice round."""
        from art_kit import Pen, letters, random, skia, spline
        w, h = size
        ground, ink, mark, name, extra = (('#efe3c2', '#b3201c', '#1c2f6e', '寿', 'crane'), ('#f3ead0', '#1c2f6e', '#c8241e', '松', 'pine'), ('#eadcb4', '#0f5a3a', '#c8241e', '福', 'sun'))[k]
        p = Pen(w, h, ground)
        r = random.Random(k)
        for i in range(0, w, 3):
            p.rect(i, 0, i + 1.1, h, '#8a6a34', r.uniform(.06, .26))
        for q in range(2):
            m = w * (.25 + .5 * q)
            with p.clip(skia.Path().addRect(skia.Rect(m - w * .245, 0, m + w * .245, h))):
                if extra == 'crane':
                    for s in (-1, 1):
                        for i in range(9):
                            a = math.radians(-18 - i * 15)
                            p.swell(spline([(m + s * 20, h * .72), (m + s * (24 + 44 * math.cos(a) * .6), h * .72 + 50 * math.sin(a) * .62), (m + s * (22 + 62 * math.cos(a)), h * .74 + 70 * math.sin(a))]), 2, 1, mark, 1, 14, 7.5)
                elif extra == 'pine':
                    for s in (-1, 1):
                        for y, q2 in ((.36, 1.0), (.62, 1.2), (.86, .9)):
                            for i in range(11):
                                a = math.pi * i / 10
                                p.line(skia.Path().moveTo(m + s * 58, h * y).lineTo(m + s * 58 - 21 * q2 * math.cos(a), h * y - 21 * q2 * math.sin(a)), 3, mark)
                else:
                    p.dot(m, h * .50, h * .43, mark)
                    for s in (-1, 1):
                        for i in range(3):
                            p.swell(spline([(m + s * 44, h * (.30 + .22 * i)), (m + s * 62, h * (.25 + .22 * i)), (m + s * 84, h * (.31 + .22 * i))]), 2, 1, ink, 1, 14, 6.5)
                c = letters(name, 'kai', h * .74, m, h * .77)
                p.line(c, 7, ground)
                p.fill(c, '#fff6dc' if extra == 'sun' else ink)
        for y in (.045, .955):
            p.rect(0, h * y - 5, w, h * y + 5, '#c9a45a')
            for i in range(0, w, 9):
                p.line(skia.Path().moveTo(i, h * y - 5).lineTo(i + 6, h * y + 5), 1.4, '#7a5a26')
        return p.image()
    return draw


# ------------------------------------------------------------ whoever passes by

def person(k):
    def draw(size):
        """Somebody under an umbrella in the rain, seen from the side."""
        from art_kit import Pen, blend, poly, skia, spline, tone
        w, h = size
        p = Pen(w, h)
        u = h / 300
        coat, legs, brolly, hair = (('#2b3350', '#1a1c28', ('#dfeaf6', .50), '#2a1c18'), ('#24222a', '#15151b', ('#1c1f2c', 1.0), '#15120f'), ('#a8322f', '#3a2a38', ('#c22a30', 1.0), '#1c1412'))[k]
        with p.at(w * .425, h, 0, u):
            for s, a in ((-1, .26), (1, -.20)):                        # a step
                x = 16 * s
                p.fill(spline([(-9 + 3 * s, -108), (9 + 3 * s, -108), (x + 8, -52), (x + 7 + 6 * s, -7), (x - 3 + 6 * s, -7), (x - 7, -54)], True), tone(legs, 1.0 if s > 0 else .7))
                p.fill(spline([(x - 5 + 6 * s, -9), (x + 8 + 6 * s, -9), (x + 20 + 6 * s, -2), (x + 18 + 6 * s, 0), (x - 6 + 6 * s, 0)], True), '#0d0d12')
            long_ = -76 if k != 2 else -56
            p.fill(spline([(-17, -186), (0, -196), (17, -186), (22, -140), (26, long_), (-26, long_), (-21, -140)], True), coat, 1, ('lin', [(-26, 0), (26, 0)], [tone(coat, 1.5), coat, tone(coat, .6)]))
            p.line(spline([(2, -190), (5, -140), (4, long_)]), 1.2, tone(coat, .5))
            if k == 2:                                                 # the band round a kimono
                p.rect(-22, -152, 22, -130, GOLD2)
                p.rect(-22, -143, 22, -139, '#3a5a8a')
            p.swell(spline([(9, -180), (24, -160), (23, -182)]), 12, 8, tone(coat, .85), 1, 14)
            p.dot(23, -186, 5, '#d8ab86')
            p.rect(-4, -206, 6, -190, '#c99a78')
            p.dot(1, -213, 13, '#d8ab86')
            p.fill(spline([(-13, -205), (-15, -219), (-4, -229), (9, -227), (14, -218), (5, -217), (-3, -211), (-6, -198), (-12, -192 if k == 0 else -202)], True), hair)
            if k == 2:
                p.dot(-13, -222, 7.5, hair)
                p.line(poly([(-20, -228), (-6, -220)], False), 1.6, GOLD)
            if k == 1:                                                 # a case in the other hand
                p.fill(skia.Path().addRRect(skia.RRect.MakeRectXY(skia.Rect(-46, -112, -14, -88), 3, 3)), '#3a2418')
                p.line(spline([(-18, -176), (-28, -140), (-30, -112)]), 9, tone(coat, 1.2))
            # the umbrella
            p.line(poly([(24, -178), (17, -296)], False), 2.2, '#c8c8d0')
            c, a = brolly
            dome = skia.Path().moveTo(-66, -228).cubicTo(-58, -276, -18, -300, 16, -297).cubicTo(54, -293, 86, -262, 92, -222)
            for i in range(5):
                x0, x1 = 92 - i * 31.6, 92 - (i + 1) * 31.6
                y0, y1 = -222 - i * 1.2, -223.2 - i * 1.2
                dome.quadTo((x0 + x1) / 2, (y0 + y1) / 2 - 9, x1, y1)
            dome.close()
            p.fill(dome, c, a, ('lin', [(-66, -260), (92, -240)], [(tone(c, 1.35), a), (c, a), (tone(c, .62 if a == 1 else 1), a)]))
            for x in (-34.4, -2.8, 28.8, 60.4):
                p.line(spline([(16, -297), ((16 + x) / 2 + (x - 13) * .12, -270), (x, -226)]), 1.1, '#ffffff' if a < 1 else tone(c, .5), .75)
            p.line(dome, 1.5, '#ffffff' if a < 1 else tone(c, 1.6), .85)
            p.line(poly([(17, -297), (17.5, -306)], False), 2.6, '#c8c8d0')
        return p.image()
    return draw


def taxi(size):
    """A cab going by, wet and shining."""
    from art_kit import Pen, letters, skia, spline
    w, h = size
    p = Pen(w, h)
    c = '#eab01e'
    with p.at(0, 0, 0, w / 340):
        p.fill(spline([(8, 96), (14, 78), (52, 70), (84, 66), (112, 40), (150, 32), (208, 32), (242, 44), (270, 68), (316, 74), (332, 88), (334, 112), (326, 120), (12, 120), (7, 108)], True), c, 1, ('lin', [(0, 30), (0, 120)], ['#ffe08a', '#f4c234', '#e0a01c', '#8a5c10']))
        p.fill(skia.Path().moveTo(94, 67).lineTo(120, 43).lineTo(164, 39).lineTo(164, 68).close(), '#ffd9a0', .9, ('lin', [(90, 40), (164, 70)], ['#2a3a54', '#8a7458']))
        p.fill(skia.Path().moveTo(172, 39).lineTo(212, 40).lineTo(238, 50).lineTo(256, 68).lineTo(172, 68).close(), '#ffd9a0', .9, ('lin', [(172, 40), (256, 70)], ['#8a7458', '#2a3a54']))
        p.dot(134, 58, 7, '#1a1410')
        p.line(spline([(10, 96), (120, 91), (332, 96)]), 9, '#c8281c')
        p.line(spline([(10, 90), (120, 85), (332, 90)]), 1.6, '#fff6e0')
        p.rect(148, 20, 194, 32, '#fff2c0', 1, r=4)
        p.fill(letters('TAXI', 'bebas', 12, 171, 30.5), '#1a2a4a')
        p.rect(6, 82, 17, 94, '#fff6d8', 1, r=3)
        p.rect(325, 84, 334, 98, '#ff3a2a', 1, r=2)
        for x in (70, 272):
            p.dot(x, 118, 22, '#0a0a0e')
            p.dot(x, 118, 12, '#9aa2ae')
            p.dot(x, 118, 4, '#3a3e48')
    return p.image()


ART_ = dict(mural=(mural, 1500, 456), irises=(irises, 1000, 460), scroll=(scroll, 240, 560), robe=(robe, 560, 590), hemp=(hemp('#1d2f66', '#d8dcec'), 260, 260), rings=(rings('#8e1f24', '#e0b45a', '#f4e6c0'), 260, 260),
            seas=(seas('#1a1d33', ('#5a64a8', '#8a92cc', '#d8b46a')), 260, 260), lacquer=(lacquer, 460, 460), **{f'crest{i}': (crest(i), 150, 150) for i in range(6)}, pine=(pine, 260, 180), plum=(plum, 300, 380), fan=(fan, 300, 170),
            bottles=(bottles, 480, 90), **{f'barrel{i}': (barrel(i), 340, 140) for i in range(3)}, **{f'walk{i}': (person(i), 170, 310) for i in range(3)}, taxi=(taxi, 340, 146))


# ------------------------------------------------------------ what shines by itself

NIGHT = '#0a0b16'


def arch(size):
    """The great sign over the alley: Mahjong Alley, in tubes, with running bulbs."""
    from art_kit import Pen, letters, skia
    from janso_art import tube
    w, h = size
    p = Pen(w, h, '#12060c')
    p.rect(0, 0, w, h, '#2a0610', 1, ('lin', [(0, 0), (0, h)], ['#48091c', '#1c0610', '#30081a']))
    for d, c, t in ((9, AMBER, 2.4), (30, PINK, 3.2)):
        tube(p, skia.Path().addRRect(skia.RRect.MakeRectXY(skia.Rect(d, d, w - d, h - d), 18, 18)), t, c)
    n = 74
    ring = skia.Path().addRRect(skia.RRect.MakeRectXY(skia.Rect(19.5, 19.5, w - 19.5, h - 19.5), 15, 15))
    from art_kit import walk
    for i, (x, y, _, _) in enumerate(walk(ring, n)[:-1]):
        on = i % 3 != 0
        if on:
            p.dot(x, y, 9, '#ffc25a', .45, None, 4)
        p.dot(x, y, 3.8, '#fff0c0' if on else '#8a5a2a')
    s = h * .60
    for k, c in enumerate('麻雀横丁'):
        x = w * (.205 + .197 * k)
        q = letters(c, 'reggae heiblack', s, x, h * .5 + s * .37)
        p.fill(q, '#ff2a4a', .30)
        p.fill(q, '#ff2a4a', .75, blur=12)
        p.fill(q, '#ff4a62')
        tube(p, q, 2.4, '#ffd2c0', .9)
    for sx in (-1, 1):                                                 # a tile at each end
        x = w / 2 + sx * w * .437
        q = skia.Path().addRRect(skia.RRect.MakeRectXY(skia.Rect(x - h * .15, h * .27, x + h * .15, h * .73), 7, 7))
        p.fill(q, '#fff6e2', .95)
        p.line(q, 5, CYAN, .6, blur=4)
        p.fill(letters('中' if sx > 0 else '發', 'heiblack kai', h * .27, x, h * .5 + h * .10), '#d81f2e' if sx > 0 else '#128a4a')
    return p.image()


def carp(size):
    """Two carp in neon tubes, turning about each other over ripples."""
    from art_kit import Pen, poly, skia, spline, walk
    from janso_art import tube
    w, h = size
    p = Pen(w, h, '#0b0c12')
    m, n = w / 2, h / 2
    for q, a in ((h * .455, 1.0), (h * .40, .5)):
        ring = skia.Path().addArc(skia.Rect(m - q, n - q, m + q, n + q), 20, 142)
        ring.addPath(skia.Path().addArc(skia.Rect(m - q, n - q, m + q, n + q), 200, 142))
        tube(p, ring, 3.2, '#3a6cff', a)
    for x, y, q in ((.13, .30, 17), (.13, .30, 30), (.885, .72, 15), (.885, .72, 27)):
        tube(p, skia.Path().addArc(skia.Rect(w * x - q, h * y - q * .8, w * x + q, h * y + q * .8), 0, 330), 2.6, '#38d8ff', .9)

    def fish(sx, color, inner):
        """It swims in half a ring, seen from above; `sx` turns it half round for its fellow."""
        R = h * .262
        P = [(m + sx * R * 1.22 * math.cos(math.radians(a)), n + sx * R * (1 + .10 * math.sin(math.radians(2 * a))) * math.sin(math.radians(a))) for a in range(-97, 64, 10)]
        way = walk(spline(P), 46)
        wide = lambda t: h * .080 * (max(0.0, math.sin(math.pi * min(1, t * 1.9 + .06))) ** .55 if t < .23 else 1.0 - .80 * ((t - .23) / .77) ** 1.25)
        off = lambda i, d: (way[i][0] - d * math.sin(way[i][2]), way[i][1] + d * math.cos(way[i][2]))
        N = len(way)
        out = [off(i, wide(way[i][3])) for i in range(N)] + [off(i, -wide(way[i][3])) for i in range(N - 1, -1, -1)]
        body = spline(out, True)
        p.fill(body, color, .16)
        x, y, a, _ = way[-1]
        for s in (-1, 1):                                              # tail, then the fins behind its head
            q = lambda f, d: (x + h * (f * math.cos(a) - s * d * math.sin(a)), y + h * (f * math.sin(a) + s * d * math.cos(a)))
            tube(p, spline([q(-.01, .008), q(.055, .050), q(.150, .080), q(.118, .035), q(.075, .008)]), 3.4, color)
        for s in (-1, 1):
            i = int(N * .27)
            x1, y1, a1, t1 = way[i]
            q = lambda f, d: (x1 + h * f * math.cos(a1) - s * h * d * math.sin(a1), y1 + h * f * math.sin(a1) + s * h * d * math.cos(a1))
            tube(p, spline([q(0, .070), q(.028, .128), q(.092, .150), q(.080, .108), q(.056, .066)]), 3.0, color)
        tube(p, body, 4.4, color)
        for i in range(int(N * .33), int(N * .88), 4):                 # scales
            t = way[i][3]
            d = wide(t) * .70
            c = way[i + 2]
            tube(p, spline([off(i, d), (c[0], c[1]), off(i, -d)]), 2.0, inner, .85)
        tube(p, spline([off(int(N * .16), wide(.16) * .86), off(int(N * .205), 0), off(int(N * .16), -wide(.16) * .86)]), 2.4, inner)
        for s in (-1, 1):
            e = off(int(N * .085), s * wide(.085) * .55)
            p.dot(e[0], e[1], 4.4, '#ffffff')
            f0, f1 = off(1, s * wide(.03) * .8), off(0, s * h * .055)
            tube(p, spline([f0, (f1[0] - 9 * math.cos(way[0][2]), f1[1] - 9 * math.sin(way[0][2]))]), 1.8, inner)
    fish(1, '#ff4a2a', '#ffc24a')
    fish(-1, '#ff3d8a', '#8af0ff')
    return p.image()


def cat(size):
    """The giant screen at the end of the alley: a calico cat leans out of it with a tile in its paw."""
    from art_kit import Pen, letters, random, skia, spline, tone
    w, h = size
    p = Pen(w, h, '#1b1e4a')
    p.rect(0, 0, w, h, '#1b1e4a', 1, ('lin', [(0, 0), (w * .3, h)], ['#2ab8e8', '#5a5ae0', '#c23ab8']))
    r = random.Random(3)
    for _ in range(70):
        p.dot(r.uniform(0, w), r.uniform(0, h), r.uniform(1, 3.4), '#ffffff', r.uniform(.15, .6))
    for i in range(6):
        p.line(skia.Path().addCircle(w * .5, h * .62, 60 + i * 46), 7, '#ffffff', .10)
    with p.at(w * .5, h * .56, 0, h / 340):
        fur, line = '#fff7ec', '#5a3a3a'
        body = spline([(-120, 190), (-112, 70), (-70, 20), (70, 20), (112, 70), (120, 190)], True)
        p.fill(body, fur)
        p.fill(spline([(40, 40), (108, 62), (122, 190), (60, 190)], True), '#f0963c')
        for s in (-1, 1):
            ear = spline([(s * 36, -78), (s * 62, -136), (s * 74, -140), (s * 96, -52)], True)
            p.fill(ear, '#f0963c' if s > 0 else '#4a3a3c')
            p.fill(spline([(s * 50, -84), (s * 66, -120), (s * 82, -62)], True), '#ffb0b0')
        head = spline([(-104, -18), (-88, -72), (-40, -98), (0, -92), (40, -98), (88, -72), (104, -18), (74, 40), (0, 58), (-74, 40)], True)
        p.fill(head, fur)
        with p.clip(head):
            p.fill(spline([(20, -110), (110, -110), (120, -10), (70, -14), (40, -50)], True), '#f0963c')
            p.fill(spline([(-20, -110), (-110, -110), (-120, -14), (-74, -20), (-46, -56)], True), '#4a3a3c')
            p.fill(spline([(-70, 60), (0, 30), (70, 60)], True), '#ffffff', .6)
        for s in (-1, 1):
            p.fill(spline([(s * 22, -14), (s * 40, -34), (s * 62, -16), (s * 42, 0)], True), '#3ad89a')
            p.fill(spline([(s * 42, -32), (s * 48, -17), (s * 42, -2), (s * 36, -17)], True), '#0f1a18')
            p.dot(s * 42 - 5, -24, 4.4, '#ffffff')
            for k in (-1, 0, 1):
                p.line(spline([(s * 62, 14 + k * 5), (s * 124, 6 + k * 14)]), 2.2, '#ffffff', .95)
        p.fill(spline([(-9, 6), (9, 6), (0, 15)], True), '#ff7a8a')
        p.line(spline([(0, 15), (-8, 25), (-20, 21)]), 3.2, line)
        p.line(spline([(0, 15), (8, 25), (20, 21)]), 3.2, line)
        p.line(spline([(-84, 44), (0, 66), (84, 44)]), 13, '#d8232e')
        p.dot(0, 74, 14, '#ffd24a', 1, ('rad', [(-4, 69), 20], ['#fff4b0', '#e89a1c']))
        with p.at(-152, 40, -.18):                                      # the tile it shows
            p.rect(-46, -62, 46, 62, '#1f8a5a', 1, r=12)
            p.rect(-46, -62, 38, 62, '#fffdf4', 1, r=12)
            p.fill(letters('中', 'heiblack kai', 86, -4, 31), '#d81f2e')
        p.fill(spline([(-96, 96), (-128, 74), (-134, 48), (-112, 38), (-92, 52), (-66, 88)], True), fur)
        for k in range(3):
            p.line(spline([(-126 + k * 12, 46), (-124 + k * 12, 58)]), 2.4, line, .7)
    q = letters('にゃん！', 'reggae', h * .15, w * .80, h * .22)
    p.line(q, 8, '#d8232e')
    p.fill(q, '#ffffff')
    for y in range(0, h, 3):                                           # the lines of lamps it is made of
        p.rect(0, y, w, y + 1, '#050818', .20)
    return p.image()


def shop(k):
    def draw(size):
        """A shop front of the alley at night."""
        from art_kit import Pen, letters, random, skia, spline, tone
        w, h = size
        p = Pen(w, h, '#15131a')
        r = random.Random(50 + k)
        warm = ('#ffd79a', '#ffc06a')

        def people(xs, y, s, dark=True):
            for x in xs:
                c = r.choice(('#2a2c38', '#4a3426', '#5c2a2a', '#38423a', '#c8b89a'))
                p.fill(spline([(x - 13 * s, y), (x - 12 * s, y - 24 * s), (x, y - 31 * s), (x + 12 * s, y - 24 * s), (x + 13 * s, y)], True), c)
                p.dot(x, y - 38 * s, 8 * s, '#3a2a22' if dark else '#d8ab86')

        def noren(x0, x1, y0, y1, c, ink, words):
            n = len(words)
            for i in range(n):
                a, b = x0 + (x1 - x0) * i / n + 1.4, x0 + (x1 - x0) * (i + 1) / n - 1.4
                p.fill(spline([(a, y0), (b, y0), (b + 1, y1), ((a + b) / 2, y1 + 2), (a - 1, y1)], True), c, 1, ('lin', [(a, 0), (b, 0)], [tone(c, .8), tone(c, 1.4), tone(c, .85)]))
                p.fill(letters(words[i], 'boku kai', (y1 - y0) * .66, (a + b) / 2, (y0 + y1) / 2 + (y1 - y0) * .24), ink)

        def lantern(x, y, s, text='酒', c='#ff4a2c'):
            p.dot(x, y, 34 * s, c, .30, None, 12)
            q = skia.Path().addRRect(skia.RRect.MakeRectXY(skia.Rect(x - 11 * s, y - 16 * s, x + 11 * s, y + 16 * s), 9 * s, 9 * s))
            p.fill(q, c, 1, ('rad', [(x, y), 18 * s], ['#ffd07a', '#ff6a3a', '#c8281c']))
            for j in range(-4, 5):
                p.rect(x - 11 * s, y + j * 3.4 * s, x + 11 * s, y + j * 3.4 * s + .7, '#7a1410', .6)
            p.fill(letters(text, 'boku kai', 15 * s, x, y + 5.6 * s), '#2a0a08')
        if k == 0:                                                     # a tavern: lattice, short curtain, red lanterns
            p.rect(0, 0, w, h, '#3a2418', 1, ('lin', [(0, 0), (0, h)], ['#2a1810', '#4e3220', '#24140c']))
            p.rect(14, 62, w - 14, h - 8, warm[0], 1, ('lin', [(0, 62), (0, h)], ['#ffe2ac', '#ffb85c', '#c8742c']))
            people((70, 112, 210, 262), h - 60, 1.0)
            for i in range(12):
                p.rect(70 + i * 17, 74, 74 + i * 17, 88, r.choice(('#7a3a1c', '#e8dcc0', '#3a5a3a')))
            for x in range(20, w - 12, 13):
                if not w * .40 < x < w * .63:
                    p.rect(x, 62, x + 4.5, h - 8, '#4a2c1a')
            for y in (62, h - 66, h - 10):
                p.rect(12, y - 4, w - 12, y + 4, '#3a2214')
            p.rect(w * .40, 92, w * .63, h - 8, '#ffcf86', .55)
            noren(w * .385, w * .645, 60, 108, '#1f3566', '#f2ead8', '居酒屋')
            p.rect(0, 0, w, 44, '#1c0f0a')
            p.fill(letters('炉ばた　鳥政', 'boku kai', 30, w * .5, 33), '#ffe2a8')
            for x in (30, 62, w - 62, w - 30):
                lantern(x, 84, 1.12, '酒' if x in (30, w - 62) else '鳥')
        elif k == 1:                                                   # noodles at a counter open to the street
            p.rect(0, 0, w, h, '#20304a')
            p.rect(0, 58, w, h - 74, warm[0], 1, ('lin', [(0, 58), (0, h - 74)], ['#fff3d0', '#ffcf80', '#d89040']))
            p.rect(0, 70, w, 84, '#8a4a22')
            for i in range(15):
                p.rect(8 + i * 22.4, 64, 24 + i * 22.4, 104, '#f6eacc', 1)
                p.fill(letters('麺葱肉玉油塩味噌餃豚海苔半替飯'[i], 'boku kai', 13, 16 + i * 22.4, 90), '#8a1f1a')
            people((130,), h - 74, 1.25, False)                        # the cook, in his cap
            p.rect(118, 108, 142, 118, '#ffffff')
            for x in (70, 196, 236, 282):
                p.rect(x - 15, h - 82, x + 15, h - 72, '#c22a24')
                p.dot(x, h - 90, 16, '#ffffff', .18, None, 6)
            p.rect(0, h - 74, w, h - 62, '#6a3a1c')
            p.rect(0, h - 62, w, h, '#14202e')
            people((52, 100, 214, 262, 304), h - 22, 1.12)
            for x in (52, 100, 214, 262, 304):
                p.rect(x - 12, h - 22, x + 12, h - 17, '#a82a22')
                p.rect(x - 2, h - 17, x + 2, h, '#4a4e58')
            p.rect(0, 0, w, 56, '#c8241e', 1, ('lin', [(0, 0), (0, 56)], ['#e83a2a', '#a81814']))
            p.fill(letters('ラーメン横綱', 'reggae', 40, w * .5, 43), '#fff2c8')
        elif k == 2:                                                   # the arcade
            p.rect(0, 0, w, h, '#100a2a')
            p.rect(0, 62, w, h - 10, '#7a3aff', 1, ('lin', [(0, 62), (w, h)], ['#4a2ae0', '#d83ac8', '#2ac8f0']))
            for i in range(6):
                x = 12 + i * 55
                c = ('#ff5aa0', '#ffe04a', '#4af0c0', '#5ab0ff', '#ff7a3a', '#c86aff')[i]
                p.rect(x, 98, x + 44, h - 12, '#1a1230', 1, r=5)
                p.rect(x + 5, 106, x + 39, 146, c, 1, ('rad', [(x + 22, 124), 30], ['#ffffff', c]), r=3)
                for _ in range(7):
                    p.dot(x + r.uniform(9, 35), 160 + r.uniform(0, 14), 3, r.choice(('#ff5aa0', '#ffe04a', '#4af0c0', '#ffffff')))
                p.rect(x + 3, 88, x + 41, 98, c)
            people((92, 236), h - 6, 1.35)
            p.rect(0, 0, w, 60, '#1a0a3a')
            from janso_art import tube
            q = letters('ゲーム', 'dela', 44, w * .36, 46, gap=.05)
            p.fill(q, '#ffe04a')
            tube(p, q, 1.8, '#ff5aa0', .9)
            p.fill(letters('GAME', 'bebas', 40, w * .80, 44, gap=.06), '#5af0ff')
        elif k == 3:                                                   # three small bars, a door and a sign each
            for i, (g, d, t, c) in enumerate((('#2a1c30', '#5a1f34', '夜間飛行', '#ff6ab0'), ('#1c2a30', '#1f4a4a', '月の舟', '#6ae0ff'), ('#30261c', '#6a3a1c', '止まり木', '#ffc05a'))):
                a, b = i * w / 3, (i + 1) * w / 3
                p.rect(a, 0, b, h, g)
                for j in range(int(h / 15) + 1):
                    for q in range(5):
                        x = a + q * 25 - (j % 2) * 12
                        p.rect(max(a, x), j * 15, min(b, x + 23.5), j * 15 + 13.5, tone(g, r.uniform(.85, 1.35)))
                p.rect(a + 30, 70, b - 24, h - 6, '#0c0a0e')
                p.rect(a + 34, 74, b - 28, h - 6, d, 1, ('lin', [(0, 74), (0, h)], [tone(d, 1.7), tone(d, .8)]))
                p.rect(a + 44, 88, b - 38, 126, '#ffce84', 1, ('rad', [((a + b) / 2, 104), 40], ['#fff0c8', '#e89a4a']), r=8)
                p.dot(b - 36, 156, 3, GOLD)
                p.rect(a + 14, 22, b - 14, 54, '#141018', 1, r=5)
                p.fill(letters(t, 'boku kai', 24, (a + b) / 2 + 3, 46), c)
                p.fill(letters(t, 'boku kai', 24, (a + b) / 2 + 3, 46), c, .7, blur=6)
                p.dot((a + b) / 2 + 3, 64, 26, '#ffd89a', .35, None, 12)
                p.rect(a + 8, 128, a + 25, 180, c, .9, r=3)
                p.fill(letters('酒場', 'boku kai', 15, a + 16.5, 134, down=True), '#1a1018')
        elif k == 4:                                                   # open all night, white as day
            p.rect(0, 0, w, h, '#eef6f4')
            p.rect(0, 50, w, h - 8, '#f6fffa', 1, ('lin', [(0, 50), (0, h)], ['#ffffff', '#e2f4ee', '#b8d4cc']))
            for j in range(3):
                y = 92 + j * 38
                p.rect(10, y + 24, w * .62, y + 27, '#8a9a96')
                x = 12
                while x < w * .61:
                    b = r.uniform(5, 11)
                    p.rect(x, y + 24 - r.uniform(14, 23), x + b, y + 24, r.choice(('#e8483a', '#f2b23c', '#3a8ad8', '#46b06a', '#f4f0e0', '#e87aa8', '#6a4a9a')))
                    x += b + 1.6
            p.rect(w * .66, 66, w * .97, h - 8, '#d8ecea', 1, r=2)
            p.rect(w * .813, 66, w * .817, h - 8, '#7a8a88')
            people((w * .30, w * .46), h - 8, 1.25)
            for x in (w * .22, w * .44, w * .64):
                p.rect(x, 50, x + 4, h - 8, '#5a6a68')
            p.rect(0, 0, w, 50, '#ffffff')
            for y, c in ((6, '#e8483a'), (18, '#f2b23c'), (30, '#1f9a6a')):
                p.rect(0, y, w, y + 9, c)
            p.rect(w * .30, 2, w * .70, 47, '#ffffff', 1, r=5)
            p.fill(letters('夜明け屋', 'dela', 29, w * .5, 36), '#1f6a4c')
            p.rect(0, h - 8, w, h, '#4a5654')
        else:                                                          # the mahjong parlour, up a lit stair
            p.rect(0, 0, w, h, '#16302a')
            for j in range(int(h / 13) + 1):
                for q in range(15):
                    p.rect(q * 24 + 1, j * 13 + 1, q * 24 + 23, j * 13 + 12, tone('#1f5a4a', r.uniform(.7, 1.2)))
            p.rect(16, 60, 132, h - 6, '#0c1414')
            p.rect(20, 64, 128, h - 6, '#ffe0a0', 1, ('lin', [(20, 0), (128, 0)], ['#ffdc98', '#fff2cc', '#e8b468']))
            for i in range(9):                                         # the stair
                p.rect(20 + i * 7, h - 18 - i * 13, 128 - i * 4, h - 6 - i * 13, tone('#8a6a48', 1.2 - .06 * i))
                p.rect(20 + i * 7, h - 18 - i * 13, 128 - i * 4, h - 15.6 - i * 13, '#f2c06a')
            p.rect(152, 64, w - 14, h - 40, '#fff0c0', 1, ('rad', [(w * .73, h * .5), 120], ['#fff8dc', '#f0c070']))
            for i in range(4):                                         # tiles in the window
                x = 164 + i * 38
                p.rect(x + 3, 86, x + 35, 134, '#1f8a5a', 1, r=5)
                p.rect(x, 84, x + 31, 132, '#fffdf2', 1, r=5)
                p.fill(letters('東中發南'[i], 'heiblack kai', 26, x + 15.5, 118), ('#1a1a22', '#c8201c', '#107a40', '#1a1a22')[i])
            p.rect(160, 146, w - 22, h - 48, '#1f6a4c')
            p.fill(letters('四人そろえば', 'boku kai', 21, (160 + w - 22) / 2, 171), '#fff2c8')
            p.rect(0, 0, w, 54, '#0f1c18')
            from janso_art import tube
            q = letters('雀荘 四風', 'reggae heiblack', 37, w * .5, 40, gap=.08)
            p.fill(q, '#46f0a0')
            tube(p, q, 1.6, '#46f0a0')
        p.rect(0, 0, w, h, '#000010', 1, ('lin', [(0, 0), (0, h)], [('#000010', .22), ('#000010', .0), ('#000010', .0), ('#000010', .28)]))
        return p.image()
    return draw


def glowing(k):
    def draw(size):
        """What falls on the paper of the screens from the alley: colours without edges, and a shadow or two."""
        from art_kit import Pen, skia, spline
        import numpy as np
        from PIL import Image
        w, h = size
        y, x = np.mgrid[0:h, 0:w].astype(np.float32)
        u, v = x / w, y / h
        base = np.array((64, 50, 58), np.float32)[None, None] * (1.12 - .34 * v[..., None])
        blobs = (((.13, .30, .15, .42, (255, 40, 120), .95), (.42, .22, .14, .24, (60, 190, 255), .62), (.66, .48, .13, .46, (255, 120, 60), .66), (.93, .28, .13, .34, (170, 80, 255), .75), (.5, 1.0, .7, .16, (255, 170, 90), .30)),
                 ((.08, .36, .13, .40, (70, 210, 255), .85), (.34, .52, .14, .40, (255, 60, 90), .70), (.60, .24, .16, .26, (255, 170, 60), .62), (.88, .40, .15, .46, (255, 50, 150), .90), (.5, 1.0, .7, .16, (255, 170, 90), .30)))[k]
        for cx, cy, sx, sy, c, a in blobs:
            base += (a * np.exp(-np.abs((u - cx) / sx) ** 2.4 - np.abs((v - cy) / sy) ** 2.4))[..., None] * np.array(c, np.float32)
        base = 255 * (1 - np.exp(-base / 175))
        im = Image.fromarray(np.clip(base, 0, 255).astype(np.uint8)).convert('RGBA')
        p = Pen(w, h)
        dark = '#0e0714'
        if k == 0:                                                     # a cat on the veranda
            with p.at(w * .715, h * .868, 0, h / 340 * 1.12):
                q = spline([(-34, 0), (-36, -22), (-24, -46), (-10, -60), (-12, -74), (-4, -86), (6, -80), (16, -86), (21, -72), (18, -58), (22, -36), (20, 0)], True)
                p.fill(q, dark, .80, blur=1.6)
                p.swell(spline([(-32, -4), (-56, -8), (-66, -26), (-58, -44), (-50, -40)]), 8, 4, dark, .80, 24)
        else:                                                          # a lantern hung from the eave, and bamboo
            with p.at(w * .72, 0, 0, h / 340):
                p.line(spline([(0, 0), (1, 52)]), 2, dark, .6)
                p.fill(skia.Path().addRRect(skia.RRect.MakeRectXY(skia.Rect(-25, 52, 25, 122), 20, 20)), dark, .55, blur=2.4)
        r = __import__('random').Random(4 + k)
        for i in range(8 if k else 5):                                 # sprays of bamboo leaves
            x0, y0 = w * ((.03 if k else .845) + .155 * r.random()), h * (.02 + .105 * i + r.uniform(-.02, .02))
            p.line(spline([(x0 - 34, y0 - 26), (x0 - 12, y0 - 8), (x0, y0)]), 1.6, dark, .45)
            for j in range(r.choice((3, 4, 4))):
                a, L = 1.35 + (j - 1.4) * .44 + r.uniform(-.1, .1), r.uniform(40, 66)
                p.swell(spline([(x0, y0), (x0 + L * .5 * math.cos(a) + 3, y0 + L * .5 * math.sin(a)), (x0 + L * math.cos(a) - 2, y0 + L * math.sin(a))]), 1.4, .4, dark, .55, 16, 8.4)
        for i in range(900):                                           # the paper's own fibres
            a = i * 2.39996
            x0, y0 = (i * 137.5) % w, (i * 71.3) % h
            p.line(skia.Path().moveTo(x0, y0).lineTo(x0 + 9 * math.cos(a), y0 + 9 * math.sin(a)), .5, '#ffffff', .16)
        im.alpha_composite(p.image())
        return im
    return draw


def lanterns(size):
    """Round a red paper lantern: ribs, and 'mahjong' twice."""
    from art_kit import Pen, letters
    w, h = size
    p = Pen(w, h, '#e8321c')
    p.rect(0, 0, w, h, '#e8321c', 1, ('lin', [(0, 0), (0, h)], ['#a81a10', '#ff5a2c', '#ff8a4a', '#ff5a2c', '#b01c10']))
    for i in range(2):
        for j, c in enumerate('麻雀'):
            p.fill(letters(c, 'boku kai', h * .42, w * (.25 + .5 * i), h * (.46 + .42 * j)), '#1a0606')
    for y in range(0, h, 8):
        p.rect(0, y, w, y + 1.6, '#7a1008', .55)
    return p.image()


def sky(size):
    """Low cloud lit from below, and the towers of the city standing up into it."""
    import numpy as np
    from PIL import Image
    from art_kit import Pen, blend, random, skia, tone
    from room_art import noise
    w, h = size
    y = np.linspace(0, 1, h, dtype=np.float32)
    stops = [(0.0, (12, 12, 34)), (.30, (30, 20, 62)), (.55, (78, 34, 96)), (.78, (150, 52, 110)), (1, (190, 80, 110))]
    g = np.stack([np.interp(y, [a for a, _ in stops], [c[k] for _, c in stops]) for k in range(3)], -1)[:, None].repeat(w, 1).astype(np.float32)
    g *= (.60 + .85 * noise(w, h, 6, 5, 9, .55, 3.0))[..., None]
    im = Image.fromarray(np.clip(g, 0, 255).astype(np.uint8)).convert('RGBA')
    p = Pen(w, h, ss=2)
    r = random.Random(77)
    for row, (n, tall, base, haze, wide) in enumerate(((30, .88, '#3a2458', .55, 40), (24, .74, '#241a40', .30, 54), (17, .55, '#141028', .08, 74))):
        for i in range(n):
            x0 = (i + r.uniform(-.4, .4)) / n * w
            b, y0 = wide * r.uniform(.6, 1.3), h * (1 - tall * r.uniform(.45, 1.0))
            c = blend(base, '#8a3a78', haze * .5)
            p.rect(x0, y0, x0 + b, h, c)
            p.rect(x0, y0, x0 + 1.6, h, tone(c, 1.9), .6)
            step, cols = (5, 6.5, 8.5)[row], max(3, int(b / (5, 6.5, 8.5)[row]))
            hue = r.choice(('#ffd48a', '#ffe6b8', '#bfe0ff', '#ffc26a', '#d8c8ff'))
            for j in range(int((h - y0) / step)):
                if r.random() < .22:
                    continue
                on = r.random()
                for k in range(cols):
                    if r.random() < (.8 if on < .25 else .30):
                        a = x0 + b * (k + .2) / cols
                        p.rect(a, y0 + 5 + j * step, a + b / cols * .6, y0 + 5 + j * step + step * .5, blend(hue, c, haze * .55), .95)
            if r.random() < .5:
                p.dot(x0 + b / 2, y0 - 2, 1.8, '#ff4a3a')
                p.dot(x0 + b / 2, y0 - 2, 7, '#ff4a3a', .35, blur=3)
            if row and r.random() < .6:                                # a line of colour down its edge
                c2 = r.choice((PINK, CYAN, VIOLET, AMBER))
                e = x0 + (0 if r.random() < .5 else b)
                p.line(skia.Path().moveTo(e, y0 + 4).lineTo(e, h), 7, c2, .35, blur=5)
                p.line(skia.Path().moveTo(e, y0 + 4).lineTo(e, h), 1.8, c2)
    im.alpha_composite(p.image())
    return im


W = 2048


def shine():
    """Everything on the sheet that shines: how it is drawn and its size."""
    import janso_art as J
    n, l = J.neon, J.lit
    return dict(sky=(sky, 1400, 420), arch=(arch, 1000, 210), cat=(cat, 520, 340), carp=(carp, 560, 380), **{f'shop{i}': (shop(i), 340, 230) for i in range(6)}, **{f'facade{i}': (J.facade(i), (300, 240, 340)[i], (330, 330, 330)[i]) for i in range(3)},
                paper0=(glowing(0), 640, 340), paper1=(glowing(1), 640, 340), lantern=(lanterns, 300, 150), vend=(J.vend, 200, 370),
                karaoke=(n('カラオケ', PINK, CYAN, 'KARAOKE'), 120, 380), yakitori=(l('焼鳥', '#ff5a24', '#fff4dc', None, 'boku kai'), 104, 220), sushi=(n('寿し', '#ffffff', '#3a8cff', 'SUSHI', 'boku kai'), 112, 270), sakaba=(n('酒場', AMBER, '#ff3a4e', None, 'boku kai'), 108, 230),
                bar=(n('バー月光', CYAN, VIOLET, 'BAR'), 104, 380), hotel=(l('ホテル', '#5a3ad8', '#ffffff', 'HOTEL'), 100, 290), tempura=(l('天ぷら', '#f4ead0', '#a8261c', None, 'boku kai'), 96, 270), fortune=(n('占い', VIOLET, PINK, 'FORTUNES', 'boku kai'), 112, 270), stand=(l('立飲み', '#d8261e', '#fff2c8', None, 'boku kai'), 92, 270),
                jazz=(n('ジャズ', '#46f0c0', PINK, 'JAZZ'), 108, 310), coffee=(l('珈琲', '#2a1c14', '#ffcf8a', 'COFFEE', 'minchobold'), 104, 240), open24=(n('24時間', '#ff5ab4', '#ffe04a', 'OPEN'), 100, 340), tea=(n('茶', '#7af06a', '#ffe04a', None, 'boku kai'), 130, 130), koi=(n('鯉', '#ff5a3a', CYAN, None, 'boku kai'), 130, 130))


def layout(which=None):
    """Where each picture lies on its sheet: (pixels, height, shares) of the painted sheet, or of the one that shines."""
    from art_kit import regions, shelves
    of = which or ART_
    at, h = shelves({k: v[1:] for k, v in of.items()}, W, 6 if of is ART_ else 0)
    h = math.ceil(h / 64) * 64
    return at, h, regions(at, W, h)


SKY = (92.0, 40, -12.0, 34.0)                  # the picture of the city: how far off, how many degrees to each side, its foot and its top


def view(out):
    """The sheet of everything that shines by itself."""
    from PIL import Image
    of = shine()
    at, h, _ = layout(of)
    im = Image.new('RGB', (W, h), NIGHT)
    for k, (draw, a, b) in of.items():
        im.paste(draw((a, b)).convert('RGB'), at[k][:2])
    im.save(f'{out}/tokyo-view.webp', 'WEBP', quality=86, method=6)
    print('tokyo-view', im.size, os.path.getsize(f'{out}/tokyo-view.webp') // 1024, 'KB')


def art(out):
    from art_kit import sheet
    at, h, _ = layout()
    return sheet({k: f((a, b)) for k, (f, a, b) in ART_.items()}, at, W, h, f'{out}/tokyo-art', 84)


if __name__ == '__main__':
    out, what = sys.argv[1], sys.argv[2:] or ['art', 'view']
    os.makedirs(out, exist_ok=True)
    for w in what:
        globals()[w](out)
