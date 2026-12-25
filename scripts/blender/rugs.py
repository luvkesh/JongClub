"""The rugs' knot plans: one flat colour for every knot, 1024 by 1024 (src/render/surfaces.ts weaves them).

    python rugs.py OUTDIR [private-club jaipur al-fahidi-majlis]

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


RUGS = {'private-club': private_club, 'jaipur': jaipur, 'al-fahidi-majlis': fahidi}

if __name__ == '__main__':
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    for name in sys.argv[2:] or RUGS:
        RUGS[name](os.path.join(out, f'{name}-rug.webp'))
