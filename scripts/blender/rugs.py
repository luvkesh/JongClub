"""The rugs' knot plans: one flat colour for every knot, 1024 by 1024 (src/render/surfaces.ts weaves them).

    python rugs.py OUTDIR [private-club]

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


RUGS = {'private-club': private_club}

if __name__ == '__main__':
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    for name in sys.argv[2:] or RUGS:
        RUGS[name](os.path.join(out, f'{name}-rug.webp'))
