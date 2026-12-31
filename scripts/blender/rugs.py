"""The rugs' knot plans: one flat colour for every knot, 1024 by 1024 (src/render/surfaces.ts weaves them).

    python rugs.py OUTDIR [private-club jaipur al-fahidi-majlis new-york shanghai modern-luxury]

Drawn eight times finer than the knots and then given to the nearest dye, as a weaver's chart would be, so a curve
steps from knot to knot and no knot is ever a mixture of two dyes.
"""
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw

K = 1024
SS = 6


def rgb(h):
    return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))


class Loom:
    """One quarter of the rug, mirrored both ways when it is cut."""

    def __init__(self, dyes, ground):
        self.dyes = {k: rgb(v) for k, v in dyes.items()}
        self.im = Image.new('RGB', (K // 2 * SS, K // 2 * SS), self.dyes[ground])
        self.d = ImageDraw.Draw(self.im)

    def poly(self, pts, dye):
        self.d.polygon([(x * SS, y * SS) for x, y in pts], fill=self.dyes[dye])

    def line(self, pts, w, dye):
        self.d.line([(x * SS, y * SS) for x, y in pts], fill=self.dyes[dye], width=max(1, round(w * SS)), joint='curve')
        for x, y in (pts[0], pts[-1]):
            self.d.ellipse([(x - w / 2) * SS, (y - w / 2) * SS, (x + w / 2) * SS, (y + w / 2) * SS], fill=self.dyes[dye])

    def dot(self, x, y, r, dye):
        self.d.ellipse([(x - r) * SS, (y - r) * SS, (x + r) * SS, (y + r) * SS], fill=self.dyes[dye])

    def band(self, at, w, dye):
        """A stripe that runs round the rug, `at` knots in from its edge."""
        e = K // 2 * SS
        self.d.rectangle([at * SS, at * SS, e, (at + w) * SS - 1], fill=self.dyes[dye])
        self.d.rectangle([at * SS, at * SS, (at + w) * SS - 1, e], fill=self.dyes[dye])

    def petal(self, x, y, a, r0, r1, w, dye, tip=0.8):
        out = []
        for s in (1, -1):
            for i in range(25)[::s]:
                t = i / 24
                r, ww = r0 + (r1 - r0) * t, s * w * math.sin(math.pi * t ** tip) ** 0.75
                out.append((x + math.cos(a) * r - math.sin(a) * ww, y + math.sin(a) * r + math.cos(a) * ww))
        self.poly(out, dye)

    def lotus(self, x, y, r, a, dyes):
        """A lotus seen from the side, opening toward `a`: outer petals, inner petals, heart."""
        edge, body, light, heart = dyes
        for k, w, l in ((-1.25, .2, .78), (1.25, .2, .78), (-.86, .23, .92), (.86, .23, .92), (-.44, .25, 1.0), (.44, .25, 1.0), (0, .27, 1.08)):
            self.petal(x, y, a + k, 0, r * l, r * w, edge)
            self.petal(x, y, a + k, r * .1, r * l * .9, r * w * .72, body)
            self.petal(x, y, a + k, r * .34, r * l * .82, r * w * .3, light)
        self.dot(x, y, r * .2, heart)

    def rosette(self, x, y, r, n, dyes, a0=0.0):
        edge, body, heart = dyes
        for k in range(n):
            self.petal(x, y, a0 + 2 * math.pi * k / n, r * .15, r, r * .34, edge)
        for k in range(n):
            self.petal(x, y, a0 + 2 * math.pi * k / n, r * .3, r * .84, r * .2, body)
        self.dot(x, y, r * .3, edge)
        self.dot(x, y, r * .2, heart)

    def cut(self, path):
        q = np.asarray(self.im.resize((K // 2 * 3, K // 2 * 3), Image.BOX)).astype(np.float32)
        q = np.asarray(Image.fromarray(q.astype(np.uint8)).resize((K // 2, K // 2), Image.BOX)).astype(np.int32)
        dyes = np.array(list(self.dyes.values()))
        near = ((q[:, :, None] - dyes[None, None]) ** 2).sum(-1).argmin(-1)
        near = np.concatenate([near, near[:, ::-1]], 1)
        near = np.concatenate([near, near[::-1]], 0).astype(np.uint8)
        im = Image.fromarray(dyes[near].astype(np.uint8))
        im.save(path, 'WEBP', lossless=True, quality=100, method=6)
        print(path, os.path.getsize(path) // 1024, 'KB')


def private_club(path):
    """Oxblood and old gold round a quiet field: a lattice of lotus buds in the ground's own red, a key-fret guard
    and a border of lotuses on a winding stem."""
    L = Loom({'ground': '#4a1514', 'shade': '#3b0f10', 'glow': '#5b1c19', 'ox': '#2a0b0d', 'gold': '#a9824a', 'dim': '#7a5a34',
              'ivory': '#cdb994', 'green': '#1f3a30', 'leaf': '#3d5a45', 'rose': '#8d3a30', 'navy': '#141d2c'}, 'ground')
    M = K // 2
    # The field: ogees in a slightly lighter red, a bud in each. Quiet, since tiles and cards are read above it.
    w, h = 60, 78
    for r in range(-1, 12):
        for c in range(-1, 9):
            x, y = M - (c + (r % 2) * .5) * w, M - r * h / 2
            for s in (-1, 1):
                for t in (-1, 1):
                    pts = []
                    for i in range(17):
                        u = i / 16
                        pts.append((x + s * w / 2 * (.5 - .5 * math.cos(math.pi * u)), y + t * h / 2 * (1 - u)))
                    L.line(pts, 1.6, 'glow')
            L.petal(x, y + 9, -math.pi / 2, 0, 20, 4.6, 'glow')
            for s in (-1, 1):
                L.petal(x, y + 9, -math.pi / 2 + s * .7, 0, 15, 3.4, 'glow')
            L.petal(x, y + 8, -math.pi / 2, 4, 15, 1.6, 'dim')
            L.dot(x, y + 11, 1.6, 'dim')
    # Borders, from the edge in: selvedge, key fret, the lotus border, and an inner guard.
    L.band(0, 118, 'ox')
    for at, wide, dye in ((5, 1.4, 'dim'), (9, 1.6, 'gold'), (31, 1.6, 'gold'), (35, 1, 'dim'), (38, 62, 'green'), (38, 1, 'navy'), (99, 1, 'navy'), (102, 1.6, 'gold'), (106, 7, 'rose'), (113.4, 1.6, 'gold')):
        L.band(at, wide, dye)
    # The fret, one unbroken line.
    step, top, deep = 23.0, 13.5, 14.0
    for sw in (False, True):
        put = (lambda x, y: (y, x)) if sw else (lambda x, y: (x, y))
        x = M + step / 2
        while x > 46:
            u = step / 6
            pts = [(x, top + deep), (x, top), (x - 5 * u, top), (x - 5 * u, top + deep * .74), (x - 2 * u, top + deep * .74), (x - 2 * u, top + deep * .36), (x - 3.4 * u, top + deep * .36)]
            L.line([put(*p) for p in pts], 1.9, 'gold')
            L.line([put(x, top + deep), put(x - step, top + deep)], 1.9, 'gold')
            x -= step
    a, b = top, top + deep                                        # and a framed bud in each corner
    L.line([(a, a), (b, a), (b, b), (a, b), (a, a)], 1.9, 'gold')
    L.dot((a + b) / 2, (a + b) / 2, 3, 'gold')
    # Beads on the inner guard.
    for i in range(40):
        for sw in (False, True):
            x, y = M - 6 - i * 12, 109.4
            if x > 112:
                L.dot(*((y, x) if sw else (x, y)), 1.7, 'gold')
    # The lotus border: a stem that swings from side to side, a flower in every bend.
    mid, span = 69.0, 68.7
    n = 6
    for sw in (False, True):
        put = (lambda x, y: (y, x)) if sw else (lambda x, y: (x, y))
        turn = (lambda a: math.pi / 2 - a) if sw else (lambda a: a)
        stem = [(M - t, mid + 13 * math.sin(math.pi * t / span)) for t in np.linspace(-10, M - 74, 260)]
        L.line([put(*p) for p in stem], 2.6, 'dim')
        for i in range(n):
            x, up = M - (i + .5) * span, 1 if i % 2 == 0 else -1
            if x < 92:
                continue
            for s in (-1, 1):          # leaves on the stem
                a = -up * math.pi / 2 + s * 1.15
                for d in (12, 25):
                    q = put(x + s * d, mid + up * 11 * math.cos(d / span * math.pi))
                    L.petal(*q, turn(a if d == 12 else a + s * .5), 0, 15, 3.6, 'leaf')
                    L.petal(*q, turn(a if d == 12 else a + s * .5), 2, 12, 1.0, 'dim')
            L.lotus(*put(x, mid + up * 15), 27, turn(-up * math.pi / 2), ('gold', 'rose' if i % 2 == 0 else 'ivory', 'ivory' if i % 2 == 0 else 'gold', 'gold'))
        for i in range(1, n):          # a small rosette where the stem crosses
            x = M - i * span
            if x > 92:
                L.rosette(*put(x, mid), 9, 8, ('gold', 'rose', 'ivory'), .39)
        L.rosette(*put(M, mid), 9, 8, ('gold', 'rose', 'ivory'), .39)
    L.poly([(39, 39), (99, 39), (99, 99), (39, 99)], 'navy')      # the corners
    for a, b in ((39, 1.4), (97.6, 1.4)):
        L.poly([(39, a), (99, a), (99, a + b), (39, a + b)], 'gold')
        L.poly([(a, 39), (a + b, 39), (a + b, 99), (a, 99)], 'gold')
    L.rosette(69, 69, 25, 12, ('gold', 'rose', 'ivory'))
    L.rosette(69, 69, 12, 8, ('gold', 'ivory', 'rose'), .39)
    for x in (47, 91):
        for y in (47, 91):
            L.petal(x, y, math.atan2(69 - y, 69 - x), -5, 9, 3, 'gold')
    L.cut(path)


def jaipur(path):
    """A Mughal court carpet: a lattice of ivory leaves on madder, a flowering plant in every window of it, and an indigo
    border where palmettes and roses follow one another on a winding stem."""
    L = Loom({'ground': '#701b21', 'shade': '#5d1319', 'ox': '#3a0c12', 'ivory': '#d9c8a2', 'dim': '#a88e64', 'gold': '#b98a45', 'indigo': '#1b2848', 'night': '#111a31',
              'teal': '#2a6a68', 'leaf': '#4c7a55', 'dark': '#29503f', 'rose': '#c65b62', 'pink': '#e0a199', 'sky': '#6d97ad', 'saffron': '#cc842c'}, 'ground')
    M = K // 2

    def bloom(x, y, r, a, kind):
        """One flower, opening toward the angle `a`."""
        if kind == 'poppy':
            for d in (-1.02, 1.02, -.5, .5):
                L.petal(x, y, a + d, 0, r * (1.0 if abs(d) > .8 else 1.12), r * .42, 'rose', .62)
                L.petal(x, y, a + d, r * .3, r * (.8 if abs(d) > .8 else .92), r * .2, 'pink', .62)
            L.petal(x, y, a, 0, r * .78, r * .3, 'ivory', .62)
            L.dot(x + math.cos(a) * r * .22, y + math.sin(a) * r * .22, r * .17, 'dark')
        elif kind == 'lily':
            for d, l in ((-1.35, .82), (1.35, .82), (-.8, 1.0), (.8, 1.0), (-.32, 1.12), (.32, 1.12)):
                L.petal(x, y, a + d, 0, r * l, r * .2, 'ivory', .9)
                L.petal(x, y, a + d, r * .25, r * l * .8, r * .07, 'sky', .9)
            L.petal(x, y, a, 0, r * .8, r * .14, 'saffron', .8)
        elif kind == 'rose':
            L.rosette(x, y, r * .92, 10, ('ivory', 'rose', 'saffron'), a)
        elif kind == 'iris':
            for d, w, l, dye in ((-1.25, .26, .9, 'sky'), (1.25, .26, .9, 'sky'), (0, .34, 1.15, 'sky'), (-.55, .2, 1.0, 'ivory'), (.55, .2, 1.0, 'ivory')):
                L.petal(x, y, a + d, 0, r * l, r * w, dye, .7)
            L.petal(x, y, a, r * .1, r * .72, r * .13, 'saffron', .8)
        elif kind == 'bud':
            L.petal(x, y, a, 0, r, r * .3, 'rose', .8)
            L.petal(x, y, a, r * .3, r * .9, r * .12, 'pink', .8)
            for d in (-.5, .5):
                L.petal(x, y, a + d, 0, r * .55, r * .13, 'leaf', .8)

    def plant(x, y, h, kind):
        """A plant `h` tall on its little hill, the same on both sides (the middle of the rug is a mirror)."""
        up = -math.pi / 2
        L.petal(x, y + 3, math.pi, -9, 9, 3, 'dark')
        L.line([(x, y), (x, y - h * .74)], 1.7, 'leaf')
        for s in (-1, 1):
            for t, d, l in ((.02, .62, .40), (.0, 1.15, .30), (.30, .75, .24)):
                L.petal(x, y - h * t, up + s * d, 0, h * l, h * .052, 'leaf')
                L.petal(x, y - h * t, up + s * d, h * .05, h * l * .8, h * .014, 'dim')
            arm = [(x + s * h * .25 * math.sin(q * 1.35), y - h * (.22 + .34 * q)) for q in np.linspace(0, 1, 12)]
            L.line(arm, 1.4, 'leaf')
            bloom(arm[-1][0], arm[-1][1], h * .13, up + s * .35, 'bud' if kind in ('rose', 'poppy') else kind)
        bloom(x, y - h * .72, h * .25, up, kind)

    # The field: ogees outlined by pairs of ivory leaves, a rosette at every crossing.
    w, h = 104.0, 142.0
    kinds = ('poppy', 'iris', 'rose', 'lily')
    for r in range(-1, 9):
        for c in range(-1, 6):
            x, y = M - (c + (r % 2) * .5) * w, M - r * h / 2
            for s in (-1, 1):
                pts = [(x + s * w / 2 * (.5 - .5 * math.cos(math.pi * u)), y + h / 2 * (1 - u)) for u in np.linspace(0, 1, 25)]
                L.line(pts, 1.5, 'dim')
                pts2 = [(p, 2 * y - q) for p, q in pts]
                L.line(pts2, 1.5, 'dim')
                for P, back in ((pts, 1), (pts2, -1)):
                    for i in (5, 8, 11, 14, 17, 20):
                        (x0, y0), (x1, y1) = P[i - 1], P[i + 1]
                        a = math.atan2((y1 - y0), (x1 - x0))
                        for t in (-1, 1):
                            L.petal(*P[i], a + t * .5, 0, 10.5, 2.5, 'ivory')
            plant(x, y + h * .30, h * .56, kinds[(c + (r // 2) + 2 * (r % 2)) % 4])
    for r in range(-1, 9):
        for c in range(-1, 6):
            x, y = M - (c + (r % 2) * .5) * w, M - r * h / 2 + h / 2
            L.rosette(x, y, 9.5, 8, ('ivory', 'saffron', 'teal'), .39)
    # Borders, from the edge in: selvedge, a guard of ivory with diamonds, the indigo border, a guard, a line.
    L.band(0, 122, 'ox')
    for at, wide, dye in ((6, 1.6, 'gold'), (10, 15, 'ivory'), (10, 1.4, 'teal'), (23.6, 1.4, 'teal'), (28, 1.6, 'gold'), (31, 68, 'indigo'), (31, 1.5, 'night'), (97.5, 1.5, 'night'), (102, 1.6, 'gold'), (105.5, 10.5, 'ivory'), (105.5, 1.2, 'teal'), (114.8, 1.2, 'teal'), (119, 1.6, 'gold')):
        L.band(at, wide, dye)
    # Diamonds and dots along the two ivory guards.
    for at, half, step, inner in ((17.5, 4.2, 14.0, 30), (110.8, 2.9, 11.0, 122)):
        for i in range(60):
            x = M - step * i
            if x < at - 1:
                break
            for sw in (False, True):
                put = (lambda a, b: (b, a)) if sw else (lambda a, b: (a, b))
                dye = ('rose', 'teal')[i % 2]
                L.poly([put(x - half * 1.15, at), put(x, at - half), put(x + half * 1.15, at), put(x, at + half)], dye)
                L.dot(*put(x, at), half * .28, 'ivory')
                L.dot(*put(x - step / 2, at), half * .26, 'gold')
    # The indigo border: a stem that winds from side to side with a palmette or a rose in every bend.
    mid, span = 65.0, 78.6
    for sw in (False, True):
        put = (lambda a, b: (b, a)) if sw else (lambda a, b: (a, b))
        turn = (lambda a: math.pi / 2 - a) if sw else (lambda a: a)
        L.line([put(M - t, mid + 15 * math.sin(math.pi * t / span)) for t in np.linspace(-10, M - 78, 300)], 2.4, 'gold')
        for i in range(6):
            x, up = M - (i + .5) * span, 1 if i % 2 == 0 else -1
            if x < 88:
                continue
            for s in (-1, 1):
                a = -up * math.pi / 2 + s * 1.2
                for d in (13, 28):
                    q = put(x + s * d, mid + up * 13 * math.cos(d / span * math.pi))
                    b = turn(a if d == 13 else a + s * .55)
                    L.petal(*q, b, 0, 18, 4.2, 'leaf')
                    L.petal(*q, b, 2, 14, 1.2, 'dim')
            q = put(x, mid + up * 18)
            if i % 2 == 0:
                L.lotus(*q, 31, turn(-up * math.pi / 2), ('ivory', 'rose', 'pink', 'saffron'))
            else:
                bloom(*q, 27, turn(-up * math.pi / 2), 'poppy')
        for i in range(6):
            x = M - i * span
            if x > 92:
                L.rosette(*put(x, mid), 11, 8, ('ivory', 'saffron', 'rose'), .39)
    a, b = 31.0, 99.0                                              # the corners
    L.poly([(a, a), (b, a), (b, b), (a, b)], 'teal')
    for t in (a, b - 1.8):
        L.poly([(a, t), (b, t), (b, t + 1.8), (a, t + 1.8)], 'gold')
        L.poly([(t, a), (t + 1.8, a), (t + 1.8, b), (t, b)], 'gold')
    c = (a + b) / 2
    L.rosette(c, c, 28, 12, ('ivory', 'rose', 'saffron'))
    L.rosette(c, c, 13, 8, ('ivory', 'saffron', 'rose'), .39)
    for x in (a + 9, b - 9):
        for y in (a + 9, b - 9):
            L.petal(x, y, math.atan2(c - y, c - x), -6, 9, 3.2, 'ivory')
    L.cut(path)


def fahidi(path):
    """Sadu, as it is woven on a loom pegged out on the sand: long strips side by side, their patterns in dark red, black
    and bone, broad plain stretches between them. Three knots to a thread; the two halves mirror each other, and the loose
    ends of the warp hang out at either side."""
    import fahidi_art as F
    b, k, r, d, o, g = range(6)
    dyes = np.array([rgb(c) for c in ('#b5a27f', '#1b1311', '#6a1a1b', '#4a1213', '#87451f', '#213c2e')], np.uint8)
    n, half = K // 3, K // 6
    plan = [('plain', 3, (k,)), ('teeth', 2, (b, k)), ('plain', 3, (k,)), ('hills', 13, (r, k, b)), ('plain', 3, (k,)), ('teeth', 2, (b, k)), ('plain', 9, (d,)), ('teeth', 2, (o, d)),
            ('plain', 7, (r,)), ('teeth', 2, (b, k)), ('tree', 15, (k, b, r)), ('teeth', 2, (b, k)), ('plain', 7, (r,)), ('teeth', 2, (o, d)), ('plain', 13, (d,)),
            ('teeth', 2, (b, k)), ('steps', 9, (k, r, b)), ('teeth', 2, (b, k)), ('plain', 14, (r,)), ('plain', 2, (o,)), ('plain', 12, (d,)), ('teeth', 2, (b, k)), ('eyes', 13, (k, r, b)), ('teeth', 2, (b, k)), ('plain', 16, (r,))]
    a = F.bands(n, plan, 14)[:half]
    a = np.concatenate([a, a[-1:].repeat(half - len(a), 0)], 0)
    a = np.concatenate([a, a[::-1]], 0)
    q = np.minimum(np.arange(K) // 3, n - 1)
    y = np.minimum(np.arange(K) // 3, len(a) - 1)
    im = dyes[a[np.ix_(y, q)]]
    fringe = 26                                                        # plaited cords of undyed wool, and the dark between them
    row = (np.arange(K) // 4) % 3
    cord = np.where((row == 0)[:, None, None], np.array(rgb('#1b1311'), np.uint8), np.where((row == 1)[:, None, None], np.array(rgb('#a08e6c'), np.uint8), np.array(rgb('#8a7858'), np.uint8)))
    im[:, :fringe], im[:, -fringe:] = cord, cord
    im[:, fringe:fringe + 6], im[:, -fringe - 6:-fringe] = rgb('#1b1311'), rgb('#1b1311')
    im = Image.fromarray(im.astype(np.uint8))
    im.save(path, 'WEBP', lossless=True, quality=100, method=6)
    print(path, os.path.getsize(path) // 1024, 'KB')


def heriz(path):
    """An old Heriz, as they were woven in the hills east of Tabriz and have lain in New York ever since: a great stepped
    medallion of midnight blue on faded brick red, sand in the corners, palmettes drawn with a ruler and joined by stems that
    turn only at corners."""
    L = Loom({'red': '#6b2a21', 'deep': '#511d19', 'rose': '#8c4a38', 'navy': '#172039', 'blue': '#3f5a75', 'sand': '#a18a62', 'pale': '#bfae87',
              'camel': '#7b5a36', 'sage': '#56614a', 'brown': '#241512'}, 'red')
    M = K // 2
    twice = lambda draw: (draw(lambda x, y: (x, y), lambda a: a), draw(lambda x, y: (y, x), lambda a: math.pi / 2 - a))

    def shape(put, turn, x, y, a, r, pts, dye):
        c, s_ = math.cos(turn(a)), math.sin(turn(a))
        q = put(x, y)
        L.poly([(q[0] + r * (u * c - v * s_), q[1] + r * (u * s_ + v * c)) for u, v in pts + [(u, -v) for u, v in pts[::-1]]], dye)

    FAN = [(-0.62, 0.0), (-0.62, 0.16), (-0.40, 0.16), (-0.40, 0.42), (-0.16, 0.42), (-0.16, 0.78), (0.10, 0.94), (0.30, 0.72), (0.46, 0.84), (0.60, 0.52), (0.78, 0.56), (0.84, 0.26), (1.04, 0.16), (1.04, 0.0)]
    DIAMOND = [(-1.0, 0.0), (-0.72, 0.16), (-0.72, 0.36), (-0.36, 0.36), (-0.36, 0.72), (-0.16, 0.72), (0.0, 1.0), (0.16, 0.72), (0.36, 0.72), (0.36, 0.36), (0.72, 0.36), (0.72, 0.16), (1.0, 0.0)]
    LEAF = [(-0.1, 0.0), (0.10, 0.20), (0.34, 0.16), (0.44, 0.34), (0.66, 0.20), (0.74, 0.22), (1.0, 0.0)]

    def palmette(put, turn, x, y, a, r, dyes):
        for k, dye in zip((1.0, 0.82, 0.56, 0.30), dyes):
            shape(put, turn, x, y, a, r * k, FAN, dye)

    def flower(put, turn, x, y, r, dyes, a=0.0):
        for k, dye in zip((1.0, 0.74, 0.36), dyes):
            shape(put, turn, x, y, a, r * k, DIAMOND, dye)

    def leaf(put, turn, x, y, a, r, dyes):
        for k, dye in zip((1.0, 0.62), dyes):
            shape(put, turn, x, y, a, r * k, LEAF, dye)

    def stem(put, pts, w=2.4, dye='navy'):
        L.line([put(*p) for p in pts], w, dye)

    # The field's stems and flowers, first on one side of the diagonal and then on the other.
    def field(put, turn):
        stem(put, [(M, 150), (452, 150), (424, 178), (424, 214), (396, 242), (352, 242), (330, 264), (330, 300), (300, 330)])
        stem(put, [(424, 178), (388, 178), (366, 156), (338, 156)])
        stem(put, [(396, 242), (396, 274), (372, 298)])
        stem(put, [(452, 150), (452, 196), (474, 218)])
        for x, y, a, r in ((338, 156, math.pi, 25), (372, 300, 2.36, 20), (476, 222, 0.8, 18)):
            palmette(put, turn, x, y, a, r, ('navy', 'sand', 'blue', 'pale'))
        for x, y, r, d in ((424, 198, 15, ('navy', 'pale', 'red')), (352, 242, 14, ('navy', 'rose', 'pale')), (452, 150, 13, ('navy', 'sage', 'pale')), (396, 170, 9, ('navy', 'pale', 'red'))):
            flower(put, turn, x, y, r, d)
        for x, y, a, r in ((470, 150, 0.9, 30), (440, 164, 2.6, 24), (410, 228, 0.75, 27), (372, 242, -1.9, 26), (336, 258, 2.5, 26), (330, 286, 0.5, 26), (404, 178, -1.7, 24), (376, 166, 1.9, 22), (396, 262, 2.7, 22), (316, 314, 1.0, 22)):
            leaf(put, turn, x, y, a, r, ('navy', 'sage' if r % 4 else 'blue'))
        palmette(put, turn, M, 176, math.pi / 2, 0.1, ('navy',))
    twice(field)
    # Corners of sand, their edge a flight of steps.
    e = 118
    steps = [(206, 0), (206, 20), (184, 20), (184, 46), (158, 46), (158, 74), (128, 74), (128, 102), (102, 102)]
    for grow, dye in ((7, 'navy'), (4.4, 'pale'), (2.6, 'navy'), (0, 'sand')):
        q = [(x + grow, y + (grow if y else 0)) for x, y in steps]
        L.poly([(e, e)] + [(e + x, e + y) for x, y in q] + [(e + y, e + x) for x, y in q[::-1]], dye)

    def corner(put, turn):
        stem(put, [(e, 186), (150, 186), (172, 164), (172, 140), (196, 140), (222, 140), (238, 132)], 2.2, 'red')
        stem(put, [(222, 140), (250, 140), (262, 128), (286, 128)], 2.2, 'red')
        for x, y, a, r, d in ((240, 146, 0.35, 21, ('navy', 'red', 'sand', 'navy')), (288, 128, 0.0, 13, ('navy', 'blue', 'pale', 'red'))):
            palmette(put, turn, x, y, a, r, d)
        for x, y, a, r in ((158, 178, -0.6, 22), (184, 140, 0.9, 20), (206, 140, -0.9, 20), (262, 130, 0.9, 17)):
            leaf(put, turn, x, y, a, r, ('navy', 'sage'))
        flower(put, turn, 206, 141, 9, ('navy', 'red', 'pale'))
    twice(corner)
    palmette(lambda x, y: (x, y), lambda a: a, 186, 186, math.pi / 4, 34, ('navy', 'red', 'pale', 'blue'))
    flower(lambda x, y: (x, y), lambda a: a, 146, 146, 17, ('navy', 'blue', 'pale'), math.pi / 4)
    # The medallion: steps within steps, a pendant at each of its points.
    ring_ = [(0, 236), (16, 220), (16, 200), (50, 200), (50, 178), (84, 178), (84, 152), (118, 152), (118, 118)]

    def star(pts, k, dye, grow=0.0):
        q = [(x * k + (grow if x else 0), y * k + grow) for x, y in pts]
        L.poly([(M, M)] + [(M - x, M - y) for x, y in q] + [(M - y, M - x) for x, y in q[::-1]], dye)

    def pendant(put, turn):
        for k, dye in zip((1.0, 0.86, 0.60, 0.30), ('navy', 'pale', 'navy', 'rose')):
            shape(put, turn, M, 236, -math.pi / 2, 52 * k, FAN, dye)
        for s in (-1, 1):
            leaf(put, turn, M + s * 20, 258, -math.pi / 2 + s * 0.9, 40, ('navy', 'camel'))
    twice(pendant)
    for dye, grow in (('navy', 8), ('pale', 5), ('red', 2.5), ('navy', 0)):
        star(ring_, 1.0, dye, grow)

    def inside(put, turn):                                               # in the blue ring
        stem(put, [(M, 300), (486, 300), (468, 318), (440, 318), (424, 334), (408, 334), (392, 350)], 2.2, 'sand')
        for x, y, a, r, d in ((M, 300, -math.pi / 2, 27, ('sand', 'red', 'pale', 'navy')), (452, 326, -2.1, 19, ('sand', 'blue', 'pale', 'red'))):
            palmette(put, turn, x, y, a, r, d)
        for x, y, a, r in ((484, 302, 2.5, 24), (468, 318, 1.2, 20), (424, 334, -2.6, 22), (412, 334, 1.3, 20)):
            leaf(put, turn, x, y, a, r, ('sage', 'sand'))
    twice(inside)
    palmette(lambda x, y: (x, y), lambda a: a, 398, 398, -3 * math.pi / 4, 24, ('sand', 'red', 'pale', 'navy'))
    core = [(0, 152), (14, 138), (14, 120), (44, 120), (44, 100), (72, 100), (72, 72)]
    for dye, grow in (('pale', 5), ('navy', 2.5), ('red', 0)):
        star(core, 1.0, dye, grow)

    def heart(put, turn):
        stem(put, [(M, 392), (490, 392), (474, 408), (456, 408), (446, 418)], 2.0, 'navy')
        palmette(put, turn, M, 396, -math.pi / 2, 24, ('navy', 'sand', 'blue', 'pale'))
        for x, y, a, r in ((490, 392, 2.4, 20), (470, 408, -2.2, 18)):
            leaf(put, turn, x, y, a, r, ('navy', 'camel'))
    twice(heart)
    flower(lambda x, y: (x, y), lambda a: a, 446, 446, 15, ('navy', 'pale', 'blue'), math.pi / 4)
    eye = [(0, 92), (12, 80), (12, 66), (36, 66), (36, 52), (52, 52), (52, 36)]
    for dye, grow in (('navy', 4), ('pale', 1.8), ('blue', 0)):
        star([(0, 84), (10, 74), (10, 62), (34, 62), (34, 34)], 1.0, dye, grow)
    for r, d in ((52, 'navy'), (47, 'sand'), (36, 'navy'), (32, 'red'), (17, 'navy'), (13, 'pale'), (6, 'red')):
        shape(lambda x, y: (x, y), lambda a: a, M, M, 0.0, r, DIAMOND, d)
        if r in (47, 32):
            shape(lambda x, y: (x, y), lambda a: a, M, M, math.pi / 4, r * 0.92, DIAMOND, d)
    # Borders, from the edge in.
    L.band(0, e, 'brown')
    for at, wide, dye in ((4, 3, 'camel'), (9, 17, 'red'), (9, 1.4, 'pale'), (24.6, 1.4, 'pale'), (28, 64, 'navy'), (93.4, 1.4, 'pale'), (95, 17, 'camel'), (111, 1.4, 'pale'), (113.6, 2.6, 'red')):
        L.band(at, wide, dye)

    def border(put, turn):
        span, mid = 72.0, 60.0
        zig = [(M + 40, mid - 15)]
        for i in range(7):                                                # the stem runs straight, slants, and runs straight again
            x, s = M - i * span, -1 if i % 2 == 0 else 1
            zig += [(x + 14, mid + s * 15), (x - 14, mid + s * 15), (x - 26, mid + s * 6)]
        stem(put, [p for p in zig if p[0] > 96], 2.6, 'sand')
        for i in range(7):
            x, s = M - i * span, 1 if i % 2 == 0 else -1
            if x < 100:
                continue
            d = (('sand', 'red', 'pale', 'navy'), ('sand', 'blue', 'pale', 'red'), ('sand', 'rose', 'navy', 'pale'))[i % 3]
            palmette(put, turn, x, mid - s * 6, s * math.pi / 2, 27, d)
            for t in (-1, 1):
                leaf(put, turn, x + t * 14, mid - s * 16, s * 0.5 if t > 0 else math.pi - s * 0.5, 24, ('sage', 'sand'))
            if x - span / 2 > 100:
                flower(put, turn, x - span / 2, mid, 12, ('sand', 'navy', 'red') if i % 2 else ('pale', 'red', 'navy'))
        for at, n, a, b in ((17.5, 16.0, 'pale', 'navy'), (103.5, 16.0, 'navy', 'pale')):   # the guards: a diamond, a bar, a diamond
            x, i = M, 0
            while x > at + 12:
                if i % 2 == 0:
                    flower(put, turn, x, at, 6.6, (a, b if at < 50 else 'red', a))
                else:
                    L.poly([put(x - 2.0, at - 5), put(x + 2.0, at - 5), put(x + 2.0, at + 5), put(x - 2.0, at + 5)], b if at < 50 else 'red')
                x -= n
                i += 1
    twice(border)
    L.poly([(29, 29), (91, 29), (91, 91), (29, 91)], 'navy')
    flower(lambda x, y: (x, y), lambda a: a, 60, 60, 29, ('sand', 'red', 'pale'))
    flower(lambda x, y: (x, y), lambda a: a, 60, 60, 10, ('navy', 'pale', 'red'), math.pi / 4)
    # The fringe at two of its ends, plaited and a little grey.
    L.cut(path)


def nichols(path):
    """A carpet as the American workshops of Tientsin wove them for ballrooms: a field of plain aubergine in a broad plain
    border of teal, and over both, as if they grew in from its corners, peonies and lotus, a crane and butterflies."""
    from art_kit import Pen, poly, spline
    from tokyo_art import crane
    dyes = ('#3a1932', '#2b1026', '#4a2440', '#163839', '#1f4c4d', '#0f2829', '#a67f3e', '#6d5230', '#a4566a', '#72304a', '#c99a94', '#cdbb98', '#3d7563', '#24493f', '#6c9a7c', '#a8492f', '#4a6a86', '#160a14', '#7f6f8c')
    ground, deep, glow, teal, sea, night, gold, dim, rose, wine, blush, ivory, jade, moss, mint, coral, sky, black, haze = dyes
    p = Pen(K, K, ground, 4)
    ink = lambda pts, w, c: p.line(poly(pts, False), w, c)
    border = lambda d, w, c: [p.rect(*q, c) for q in ((d, d, K - d, d + w), (d, K - d - w, K - d, K - d), (d, d, d + w, K - d), (K - d - w, d, K - d, K - d))]
    border(0, 118, teal)
    border(0, 9, night)
    for d, w, c in ((13, 2.4, dim), (112, 2.2, night), (115, 3.6, gold), (121, 1.6, deep), (128, 1.4, dim)):
        border(d, w, c)

    def cloud(x, y, k, flip=False, c=sea):
        """A curl of cloud, one shade off the ground it lies on."""
        with p.at(x, y, 0, k, flip):
            for cx, cy, r in ((-34, 0, 13), (-10, -9, 18), (18, -3, 14)):
                for q, w in ((r, 3.6), (r * .52, 3.0)):
                    ink([(cx + q * math.cos(math.pi * (1.0 + i / 14 * 1.35)), cy + q * math.sin(math.pi * (1.0 + i / 14 * 1.35))) for i in range(15)], w, c)
            for y_, a, b in ((14, -58, 44), (21, -40, 66), (28, -14, 40)):
                ink([(a, y_), (b, y_)], 3.4, c)

    def peony(x, y, R, body, dark, light, a0=0.0):
        for n, r0, r1, w, c, e in ((9, .30, 1.0, .40, body, dark), (8, .22, .80, .36, body, dark), (7, .12, .58, .30, light, body), (5, .04, .36, .22, light, body)):
            for i in range(n):
                a = a0 + n + math.tau * i / n
                p.petal(x, y, a, R * r0, R * r1, R * w, e, None, .42, .22, 1.0, 1.0)
                p.petal(x, y, a, R * (r0 + .06), R * (r1 - .05), R * w * .74, c, None, .42, .22, 1.0, 1.0)
        p.dot(x, y, R * .13, gold)
        for i in range(7):
            a = math.tau * i / 7
            p.dot(x + R * .20 * math.cos(a), y + R * .20 * math.sin(a), R * .035, gold)

    def leaf(x, y, a, L, c=jade, e=moss, bend=.25):
        p.leaf(x, y, a, L, L * .30, e, bend)
        p.leaf(x + 2 * math.cos(a), y + 2 * math.sin(a), a, L * .90, L * .19, c, bend, None, False)
        p.line(spline([(x, y), (x + L * .5 * math.cos(a) - L * bend * .20 * math.sin(a), y + L * .5 * math.sin(a) + L * bend * .20 * math.cos(a)), (x + L * .82 * math.cos(a), y + L * .82 * math.sin(a))]), 1.6, mint)

    def trio(x, y, a, L):
        for d, k in ((-.75, .82), (0, 1.0), (.75, .82)):
            leaf(x, y, a + d, L * k)

    def bud(x, y, a, r, c=rose, e=wine):
        for d in (-.42, .42, 0):
            p.petal(x, y, a + d, 0, r, r * .36, e, None, .5, 0, 1.0, 1.0)
            p.petal(x, y, a + d, r * .08, r * .9, r * .22, c, None, .5, 0, 1.0, 1.0)
        for d in (-.8, .8):
            p.petal(x, y, a + d, 0, r * .5, r * .15, jade, None, .5, 0, 1.0, 1.0)

    def lotus(x, y, r, a):
        for d, q in ((-1.35, .72), (1.35, .72), (-.95, .9), (.95, .9), (-.5, 1.0), (.5, 1.0), (0, 1.06)):
            p.petal(x, y, a + d, 0, r * q, r * .27, rose, None, .5, 0, 1.0, 1.0)
            p.petal(x, y, a + d, r * .06, r * q * .93, r * .20, blush, None, .5, 0, 1.0, 1.0)
            p.petal(x, y, a + d, r * .30, r * q * .80, r * .08, ivory, None, .5, 0, 1.0, 1.0)
        p.dot(x, y, r * .16, gold)

    def pad(x, y, r, a):
        """A lotus leaf seen a little from the side."""
        rim = [(x + r * (1 + .06 * math.cos(9 * t)) * math.cos(t + a), y + r * .50 * (1 + .06 * math.cos(9 * t)) * math.sin(t + a)) for t in (math.tau * i / 60 for i in range(60))]
        p.fill(poly(rim), moss)
        p.fill(poly([(x + (u - x) * .90, y + (v - y) * .90) for u, v in rim]), jade)
        for i in range(9):
            u, v = rim[int(60 * i / 9)]
            ink([(x, y), (x + (u - x) * .82, y + (v - y) * .82)], 1.5, mint)
        p.dot(x, y, r * .07, mint)

    def butterfly(x, y, a, k, c, d):
        with p.at(x, y, a, k):
            for s in (-1, 1):
                p.fill(spline([(0, -2), (s * 14, -24), (s * 31, -23), (s * 27, -6), (s * 6, 2)], True), d)
                p.fill(spline([(s * 3, -4), (s * 14, -20), (s * 26, -19), (s * 22, -8), (s * 7, 0)], True), c)
                p.fill(spline([(0, 1), (s * 18, 3), (s * 20, 19), (s * 9, 22), (s * 2, 10)], True), d)
                p.fill(spline([(s * 3, 4), (s * 14, 6), (s * 15, 15), (s * 8, 16)], True), gold)
                p.dot(s * 19, -14, 3.0, ivory)
                p.line(spline([(0, -8), (s * 5, -20), (s * 12, -30)]), 1.4, ivory)
            ink([(0, -8), (0, 13)], 3.8, black)

    def half():
        for x, y, k, f in ((300, 962, 1.0, False), (760, 968, .92, True), (968, 640, .84, False)):
            cloud(x, y, k, f)
        cloud(56, 430, .78)
        # the great spray: it comes in from the near left corner and reaches along both sides
        for q, w0, w1 in (([(20, 1010), (90, 930), (190, 872), (300, 850), (396, 862)], 9, 3), ([(20, 1010), (74, 900), (128, 790), (138, 680), (118, 590)], 9, 3),
                          ([(150, 892), (214, 800), (262, 752), (300, 740)], 5, 2.4), ([(112, 826), (190, 740), (206, 676), (196, 622)], 5, 2.4), ([(250, 858), (300, 904), (352, 922)], 4, 2), ([(132, 740), (84, 700), (66, 650)], 4, 2)):
            p.swell(spline(q), w0 + 2.4, w1 + 1.6, black)
            p.swell(spline(q), w0, w1, dim)
        for x, y, a, L in ((206, 866, .9, 62), (270, 850, -.7, 56), (340, 852, .75, 50), (100, 842, 2.7, 60), (132, 760, .2, 54), (134, 640, 3.4, 50), (226, 788, -2.5, 50), (190, 742, -.2, 46), (92, 716, 2.2, 38), (318, 910, 1.4, 40), (60, 946, 2.4, 60), (120, 912, 1.2, 58)):
            trio(x, y, a, L)
        peony(118, 906, 66, rose, wine, blush, .2)
        peony(220, 832, 50, ivory, haze, ivory, .6)
        peony(132, 776, 48, coral, wine, blush, .1)
        peony(330, 846, 42, rose, wine, blush, .9)
        peony(300, 742, 34, blush, wine, ivory, .3)
        peony(126, 604, 38, ivory, haze, ivory, .5)
        peony(200, 640, 30, rose, wine, blush, 1.2)
        for x, y, a, r in ((408, 864, .15, 26), (362, 926, .4, 22), (112, 556, -1.5, 24), (60, 636, -2.0, 21), (206, 588, -1.4, 19), (342, 726, -.3, 19)):
            bud(x, y, a, r)
        butterfly(372, 776, .5, .92, sky, black)
        butterfly(232, 560, -.6, .74, gold, wine)
        # the far corner: lotus standing in still water
        for i, (a, b, y) in enumerate(((742, 906, 936), (700, 868, 948), (770, 960, 960), (820, 1000, 924))):
            ink([(a, y), (b, y)], 2.4, (sky, sea, sky, sea)[i])
        for q in ([(900, 1000), (892, 900), (872, 812), (846, 760)], [(930, 1000), (934, 880), (922, 780), (930, 706)], [(870, 1000), (842, 930), (800, 880), (772, 860)], [(950, 1000), (968, 930), (984, 890)]):
            p.swell(spline(q), 5.4, 4, black)
            p.swell(spline(q), 3.6, 2.6, jade)
        pad(836, 948, 62, 0)
        pad(944, 916, 56, 2)
        pad(764, 852, 44, 1)
        pad(986, 872, 34, 3)
        lotus(846, 764, 46, -1.75)
        lotus(930, 712, 38, -1.45)
        bud(884, 852, -1.2, 25)
        crane(p, 660, 866, .60, -.28, .7, True)

    half()
    with p.at(K, K, math.pi):
        half()
    q = np.asarray(p.image().convert('RGB')).astype(np.int32)
    d = np.array([rgb(c) for c in dyes])
    near = np.stack([((q - v) ** 2).sum(-1) for v in d]).argmin(0)
    im = Image.fromarray(d[near].astype(np.uint8))
    im.save(path, 'WEBP', lossless=True, quality=100, method=6)
    print(path, os.path.getsize(path) // 1024, 'KB')


def tide(path):
    """Where the sea meets the sand, seen from above and knotted in wool and silk: deep water, shallows, the last thin line
    of foam, then sand still wet and sand with the ripples of the tide in it."""
    from room_art import noise
    y, x = np.mgrid[0:K, 0:K].astype(np.float32) / K
    broad, mid, fine = (noise(K, K, c, s_, o, .55) - .5 for c, s_, o in ((2, 41, 3), (5, 12, 4), (26, 5, 3)))
    t = .5 + (x - .5) * .62 + (y - .5) * .50 + broad * .62 + mid * .12                # 0 far out, 1 up on the beach
    grit = (np.random.default_rng(3).random((K, K)) - .5)                               # the weaver mixes two wools where one runs into the next
    tone = lambda v, cuts, dyes: np.array([rgb(c) for c in dyes])[np.digitize(v, cuts)]
    a = tone(t + mid * .16 + grit * .055, (.16, .27, .36, .425), ('#15303f', '#1a3a4b', '#214759', '#2f5c6d', '#487a86'))
    sand = tone(t + fine * .10 + grit * .05, (.56, .70, .86), ('#8a7e6d', '#978a78', '#9f927f', '#a59985'))
    shore = .485
    on = t > shore
    a = np.where(on[..., None], sand, a)
    lay = lambda m, c: a.__setitem__(m, rgb(c))
    # Long low waves out at sea, drawn as thin lines that thicken and die away.
    v = t * 21 + mid * 2.4
    w = np.abs(v - np.round(v))
    thick = np.clip(.055 + .16 * (broad + .12) + .10 * fine, 0, .16)
    lay((~on) & (w < thick) & (t < .44), '#3d6b7b')
    lay((~on) & (w < thick * .42) & (t < .44), '#6f98a0')
    # Ripples left in the sand.
    v = t * 46 + mid * 5.0 + broad * 6
    w = np.abs(v - np.round(v))
    lay(on & (w < .13 + .20 * fine) & (t > shore + .05), '#918571')
    lay(on & (w > .40 + .10 * fine) & (t > shore + .06), '#ada18d')
    # Foam: three edges of it, the last one broken into lace.
    for at, wide, c, lace in ((shore - .060, .0065, '#8fb0b2', .10), (shore - .032, .0085, '#b9c8c2', .12), (shore, .0105, '#d9d1c0', .06)):
        e = t + fine * .020 + mid * .030 * (at < shore) - at
        lay((np.abs(e) < wide * (1 + 2.2 * fine) * (1 - .55 * np.clip(-broad * 3, 0, 1))) & (fine + grit * .5 > -.5 + lace), c)
    lay((t > shore + .010) & (t < shore + .034 + .03 * fine), '#7a6e60')                # the sand the wave has just left
    q = np.minimum(np.minimum(x, 1 - x), np.minimum(y, 1 - y)) * K                       # a narrow bound edge
    lay(q < 12, '#14293a')
    lay((q >= 12) & (q < 15), '#a08a5e')
    im = Image.fromarray(a.astype(np.uint8))
    im.save(path, 'WEBP', lossless=True, quality=100, method=6)
    print(path, os.path.getsize(path) // 1024, 'KB', len(np.unique(a.reshape(-1, 3), axis=0)), 'dyes')


def tatsuta(path):
    """The river Tatsuta in November, as the painters of Kyoto drew water: on indigo worked all over with hemp leaves a
    stream runs round the table in curling silver lines, and carries the maples' leaves with it."""
    import random
    from art_kit import Pen, tone
    from kyoto_art import momiji
    dyes = ('#1d2340', '#272f52', '#141a33', '#0c1022', '#152840', '#1b3450', '#3a5877', '#5f7d99', '#93a9b8', '#8f6c34', '#c0954c', '#a63322', '#7b2219', '#bf5527', '#8d3b1b', '#c98a35', '#93611f', '#7d1f2e', '#551320', '#d3a968', '#4a5a34', '#6f7f45')
    ground, hemp, dusk, night, water, stream, line_, silver, foam, gold, bright = dyes[:11]
    y, x = np.mgrid[0:K, 0:K].astype(np.float32) - (K - 1) / 2
    a = np.empty((K, K, 3), np.float32)
    a[:] = rgb(ground)
    lay = lambda m, c: a.__setitem__(m, rgb(c))
    # hemp leaves: triangles, each parted in three from its middle
    E = 62.0
    v = y / (E * .8660254)
    u = x / E - v / 2
    i, j = np.floor(u), np.floor(v)
    fu, fv = u - i, v - j
    up = fu + fv < 1
    b = np.stack([np.where(up, 1 - fu - fv, fu + fv - 1), np.where(up, fu, 1 - fv), np.where(up, fv, 1 - fu)]) * E * .8660254
    edge = b.min(0)
    part = np.sort(b, 0)
    lay((edge < 1.5) | ((part[1] - part[0]) * .5774 < 1.35), hemp)
    # The stream: a band round the table, its lines wound up wherever it eddies.
    X, Y = x.copy(), y.copy()
    r = random.Random(12)
    eddies = []
    for n in range(17):
        t = math.tau * (n + .3 * r.uniform(-1, 1)) / 17
        q = 400 / max(abs(math.cos(t)), abs(math.sin(t)))
        q = min(q, 470)
        eddies.append((q * math.cos(t) + r.uniform(-22, 22), q * math.sin(t) + r.uniform(-22, 22), r.uniform(26, 44), r.choice((-1, 1)) * r.uniform(4.6, 6.4)))
    for cx, cy, s_, turn in eddies:
        dx, dy = X - cx, Y - cy
        f = turn * np.exp(-(dx * dx + dy * dy) / (2 * s_ * s_))
        c, n = np.cos(f), np.sin(f)
        X, Y = cx + dx * c - dy * n, cy + dx * n + dy * c
    rho = (np.abs(X) ** 5 + np.abs(Y) ** 5) ** .2
    t = np.arctan2(Y, X)
    middle = 408 + 16 * np.sin(2 * t + .6) + 12 * np.sin(5 * t + 1.9) + 7 * np.sin(9 * t)
    wide = 62 + 15 * np.sin(3 * t + 2.2) + 9 * np.sin(7 * t + .4)
    psi = rho - middle
    gy, gx = np.gradient(psi)
    slope = np.maximum(np.hypot(gx, gy), .30)
    on = np.abs(psi) < wide
    lay(on, water)
    lay(on & (np.abs(psi) < wide * .55), stream)
    step = 14.0
    near = lambda off: np.abs(psi - off - np.round((psi - off) / step) * step) / slope
    flow = np.sin(3 * t + psi * .045) * .5 + np.sin(8 * t - psi * .07) * .5                # each line swells and thins along its way
    lay(on & (near(0) < 1.7 + 1.1 * flow), line_)
    lay(on & (np.abs(psi) < wide * .74) & (near(0) < 1.0 + 1.0 * flow), silver)
    lay(on & (np.abs(psi) < wide * .40) & (near(step / 2) < .55 + .75 * flow), foam)
    lay(np.abs(np.abs(psi) - wide) / slope < 2.4, dusk)
    lay(np.abs(np.abs(psi) - wide + 4.5) / slope < 1.35, gold)
    q = K / 2 - np.maximum(np.abs(x), np.abs(y))
    for d0, d1, c in ((0, 30, night), (12, 15, gold), (19, 20.6, '#a63322'), (30, 32.4, gold)):
        lay((q >= d0) & (q < d1), c)
    p = Pen(K, K, None, 4)
    hues = (('#a63322', '#7b2219'), ('#bf5527', '#8d3b1b'), ('#c98a35', '#93611f'), ('#7d1f2e', '#551320'), ('#a63322', '#7b2219'), ('#bf5527', '#8d3b1b'))

    def leaf(x, y, r_, a_, k):
        body, dark = hues[k % len(hues)]
        from art_kit import poly
        p.fill(momiji(x, y, r_ * 1.14, a_, 1.5), night)
        p.line(poly([(x, y), (x - r_ * .78 * math.sin(a_ + .25), y + r_ * .78 * math.cos(a_ + .25))], False), max(3, r_ * .12), night)
        p.line(poly([(x, y), (x - r_ * .72 * math.sin(a_ + .25), y + r_ * .72 * math.cos(a_ + .25))], False), max(1.5, r_ * .055), bright)
        p.fill(momiji(x, y, r_, a_), dark)
        p.fill(momiji(x, y, r_ * .90, a_, .80), body)
        for d, l in ((-84, .56), (-42, .76), (0, .84), (42, .76), (84, .56)):
            w = a_ + math.radians(d)
            p.line(poly([(x, y), (x + r_ * l * math.sin(w), y - r_ * l * math.cos(w))], False), max(1.2, r_ * .034), bright if r_ > 34 else dark)

    r = random.Random(41)
    laid = []
    for n in range(4000):
        t_ = r.uniform(0, math.tau)
        lean = .5 + .5 * math.cos(2 * (t_ - .72))                                       # they gather in two corners
        if r.random() > .18 + .82 * lean ** 1.6:
            continue
        size = r.choice((19, 22, 26, 30, 36, 44, 54)) * (.86 + .3 * lean)
        q_ = 405 / max(abs(math.cos(t_)), abs(math.sin(t_))) ** .82 + r.gauss(0, 34)
        cx, cy = q_ * math.cos(t_), q_ * math.sin(t_)
        if max(abs(cx), abs(cy)) + size > K / 2 - 36 or any(math.hypot(cx - g[0], cy - g[1]) < (size + g[2]) * .93 for g in laid):
            continue
        laid.append((cx, cy, size))
        if len(laid) > 74:
            break
    for n, (cx, cy, size) in enumerate(laid):
        leaf(cx + K / 2, cy + K / 2, size, r.uniform(0, math.tau), r.randrange(6))
    top = np.asarray(p.image().convert('RGBA')).astype(np.float32)
    k = top[..., 3:] / 255
    a = a * (1 - k) + top[..., :3] * k
    d = np.array([rgb(c) for c in dyes], np.float32)
    best = np.stack([((a - v) ** 2).sum(-1) for v in d]).argmin(0)
    im = Image.fromarray(d[best].astype(np.uint8))
    im.save(path, 'WEBP', lossless=True, quality=100, method=6)
    print(path, os.path.getsize(path) // 1024, 'KB')


def lung(path):
    """A carpet of the palace: on the gold of ripe apricots eight blue dragons hunt four burning pearls round the table, over a
    sea that breaks along every side and mountains that stand in its corners. A ninth lies coiled under the table, as the ninth
    of an emperor's robe lay hidden under its fold."""
    import skia
    import dragons as D
    from art_kit import Pen, poly
    dyes = ('#9c7433', '#8b652a', '#b98f45', '#e0cf9f', '#1d2b57', '#2f4c86', '#6d92b6', '#aec3c6', '#a3402a', '#752a1d', '#c98a62', '#2c6660', '#7ea68e', '#11172f', '#543717', '#c7a052')
    ground, shade, pale, ivory, indigo, blue, sky, ice, coral, rust, rose, teal, mint, night, brown, gold = dyes
    HIDE = dict(base=blue, light=sky, dark=indigo, line=night, belly=ivory, mane=ice, fin=sky, eye=ivory, claw=ivory, mouth=coral)
    p = Pen(K, K, ground, 4)
    for i in range(-24, 48):                                                  # a net one shade off the ground, a knot in each mesh
        for a in (-1, 1):
            x = i * 45
            p.line(poly([(x, 0), (x + a * K, K)], False), 1.7, shade)
    for i in range(24):
        for j in range(46):
            p.dot(i * 45 + 22.5 * (j % 2), j * 22.5, 3.0, shade)

    def mountain():
        """The peaks of the world, in the near left corner, pointing to the table."""
        for dx, h, w in ((-50, 34, 17), (50, 34, 17), (-27, 62, 18), (27, 62, 18), (0, 92, 20)):
            for i, c in enumerate((night, indigo, blue, sky, ice, ivory)):
                e = (2.2, 0, -3.4, -7.4, -11.2, -14.4)[i]
                w_, h_ = w + e, h + e * 2.6
                p.fill(skia.Path().moveTo(dx - w_, 40).cubicTo(dx - w_ * 1.1, -h_ * .35, dx - w_ * .72, -h_ * .80, dx, -h_).cubicTo(dx + w_ * .72, -h_ * .80, dx + w_ * 1.1, -h_ * .35, dx + w_, 40).close(), c)
        for i in range(-4, 5):                                                # surf at its foot
            for k, c in enumerate((night, ivory, sky, ivory, blue)):
                p.dot(i * 21, 26 - 5 * (i % 2) - .5 * abs(i), 16 * (1.06 - .22 * k), c)

    def side():
        for flip in (False, True):
            with p.at(K if flip else 0, 0, math.pi if flip else 0, 1, flip):
                D.dragon(p, [(196, 872), (218, 928), (268, 944), (310, 910), (344, 872), (392, 878), (428, 902), (456, 892)], 23.5, HIDE,
                         legs=((.30, .5, 1.1, 1.4, .9, 0, 1), (.47, -1.9, 1.1, -1.0, .9), (.68, 1.5, 1.1, .5, .9), (.82, -.9, .9, .0, .8)), lw=1.7, turn=.10)
                for x, y, k, c, l in ((258, 884, 12, (night, ivory, sky, blue), 1), (384, 938, 12.5, (night, ivory, rose, coral), 1), (170, 950, 9.5, (night, ivory, mint, teal), 0), (304, 856, 8.5, (night, ivory, mint, teal), .8), (164, 862, 8, (night, ivory, rose, coral), 0)):
                    D.cloud(p, x, y, k, c[1:], c[0], 1.6, False, l)
        D.pearl(p, 512, 898, 12.0, dict(HIDE, line=night), (coral, gold), 1.7)
        D.cloud(p, 512, 946, 11, (ivory, rose, coral), night, 1.6, False, 0)
        # the sea along the edge, cut on the slant where it meets the next side
        with p.clip(poly([(0, K), (90, K - 90), (K - 90, K - 90), (K, K)])):
            p.rect(0, K - 41, K, K, indigo)
            D.sea(p, 0, K, K - 62, K - 12, (indigo, blue, sky, ivory, coral, gold), night, 1.5, foam=ivory, stripes=.60, step=32)
            p.rect(0, K - 14, K, K, gold)
            p.rect(0, K - 10.5, K, K, night)
        # a meander beside the table
        with p.clip(poly([(212, K - 212), (186, K - 186), (K - 186, K - 186), (K - 212, K - 212)])):
            p.rect(0, K - 212, K, K - 186, indigo)
            D.key(p, 188, K - 188, K - 209, K - 189.5, gold, 3.2, 26)
            p.rect(0, K - 188.6, K, K - 186, gold)

    turns = ((0, 0, 0), (K, 0, math.pi / 2), (K, K, math.pi), (0, K, -math.pi / 2))
    for x, y, a in turns:
        with p.at(x, y, a), p.at(86, K - 86, math.pi / 4):
            mountain()
    for x, y, a in turns:
        with p.at(x, y, a):
            side()
    D.coiled(p, 512, 512, 210, HIDE, 1.8)
    q = np.asarray(p.image().convert('RGB')).astype(np.int32)
    d = np.array([rgb(c) for c in dyes])
    near = np.stack([((q - v) ** 2).sum(-1) for v in d]).argmin(0)
    im = Image.fromarray(d[near].astype(np.uint8))
    im.save(path, 'WEBP', lossless=True, quality=100, method=6)
    print(path, os.path.getsize(path) // 1024, 'KB')


RUGS = {'private-club': private_club, 'jaipur': jaipur, 'al-fahidi-majlis': fahidi, 'new-york': heriz, 'shanghai': nichols, 'modern-luxury': tide, 'kyoto': tatsuta, 'imperial': lung}

if __name__ == '__main__':
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    for name in sys.argv[2:] or RUGS:
        RUGS[name](os.path.join(out, f'{name}-rug.webp'))
