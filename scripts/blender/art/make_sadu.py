"""Draws the Sadu weave hung in the Al Fahidi majlis: bands of triangles, combs and diamonds in the
red, black and cream wool of Bedouin tent work. usage: python make_sadu.py  (writes sadu.png)"""
import os
import random
from PIL import Image, ImageDraw, ImageFilter

W, H = 640, 1280
RED, DEEP, BLACK, CREAM, OCHRE = '#8e1b16', '#5f100e', '#17110d', '#e4d6b4', '#c07a2a'
im = Image.new('RGB', (W, H), RED)
d = ImageDraw.Draw(im)


def triangles(x0, x1, step, a, b):
    d.rectangle((x0, 0, x1, H), fill=a)
    for y in range(0, H, step):
        d.polygon([(x0, y), (x1, y + step // 2), (x0, y + step)], fill=b)


def diamonds(x0, x1, step, ground, outer, inner):
    d.rectangle((x0, 0, x1, H), fill=ground)
    m = (x0 + x1) / 2
    for y in range(0, H, step):
        for k, c in ((1.0, outer), (0.66, ground), (0.4, inner)):
            hw, hh = (x1 - x0) / 2 * k, step / 2 * k
            c0 = y + step / 2
            d.polygon([(m - hw, c0), (m, c0 - hh), (m + hw, c0), (m, c0 + hh)], fill=c)


def comb(x0, x1, step, a, b):
    d.rectangle((x0, 0, x1, H), fill=a)
    for y in range(0, H, step):
        d.rectangle((x0, y, x1, y + step // 2 - 1), fill=b)


# mirrored bands, from the edge to the middle
bands = [(0, 26, 'plain', BLACK), (26, 40, 'comb', None), (40, 92, 'tri', None), (92, 106, 'comb', None), (106, 150, 'plain', DEEP),
         (150, 164, 'comb', None), (164, 236, 'dia', None), (236, 250, 'comb', None)]
for x0, x1, kind, c in bands:
    for a, b in ((x0, x1), (W - x1, W - x0)):
        if kind == 'plain':
            d.rectangle((a, 0, b, H), fill=c)
        elif kind == 'comb':
            comb(a, b, 20, BLACK, CREAM)
        elif kind == 'tri':
            triangles(*((a, b) if a < W / 2 else (b, a)), 40, RED, CREAM) if a < W / 2 else None
            if a >= W / 2:
                d.rectangle((a, 0, b, H), fill=RED)
                for y in range(0, H, 40):
                    d.polygon([(b, y), (a, y + 20), (b, y + 40)], fill=CREAM)
        else:
            diamonds(a, b, 64, DEEP, OCHRE, CREAM)
diamonds(262, W - 262, 128, BLACK, CREAM, RED)
# the weave: fine weft lines, and the unevenness of hand-spun wool
random.seed(4)
px = im.load()
for y in range(H):
    k = (0.86 if y % 4 == 0 else 1.0) * random.uniform(0.95, 1.03)
    for x in range(W):
        j = k * (0.93 if (x + (y // 4) * 2) % 4 == 0 else 1.0)
        r, g, b = px[x, y]
        px[x, y] = (min(255, int(r * j)), min(255, int(g * j)), min(255, int(b * j)))
im = im.filter(ImageFilter.GaussianBlur(0.5))
im.save(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'sadu.png'))
