"""The suits, winds and dragons, and the corner index: brush characters, dots and bamboo laid out for a carved tile.

Positions here are fractions of a 1104 x 1536 plate that sits in the middle of the 1152 x 1536 face.
"""
import math

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from scipy import ndimage as nd

from kit import FONTS

W, H = 1104, 1536
PAD = 24
INK, RED, GREEN, BLUE = 'ink', 'red', 'green', 'blue'
NUM = '一二三四五六七八九'


def mend(a):
    """Heals the dry-brush nicks of the font: closes hair cracks, drops specks and pinholes."""
    yy, xx = np.mgrid[-6:7, -6:7]
    a = nd.binary_closing(np.pad(a, 12), structure=xx * xx + yy * yy <= 38)[12:-12, 12:-12]
    for inv in (True, False):
        lab, _ = nd.label(~a if inv else a)
        size = np.bincount(lab.ravel())
        bad = np.flatnonzero(size < 1500)
        a = np.where(np.isin(lab, bad[bad > 0]), inv, a)
    return (a * 255).astype(np.uint8)


def glyph(ch, box, bold):
    x0, y0, x1, y1 = int(box[0] * W), int(box[1] * H), int(box[2] * W), int(box[3] * H)
    f = ImageFont.truetype(FONTS['brush'], 1400)
    m = Image.new('L', (2200, 2200), 0)
    ImageDraw.Draw(m).text((300, 250), ch, fill=255, font=f)
    m = m.crop(m.getbbox())
    bw, bh = x1 - x0, y1 - y0
    k = bw / m.width if ch == '一' else min(bw / m.width, bh / m.height)
    m = m.resize((max(1, round(m.width * k)), max(1, round(m.height * k))), Image.LANCZOS)
    L = Image.new('L', (W, H), 0)
    L.paste(m, (x0 + (bw - m.width) // 2, y0 + (bh - m.height) // 2))
    if ch not in '萬發':
        L = Image.fromarray(mend(np.asarray(L) > 112))
    if bold:
        L = L.filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.GaussianBlur(9)).point(lambda v: 255 if v > 44 else 0)
    L = L.filter(ImageFilter.GaussianBlur(5))
    return np.asarray(L) > 112


def shape(fn, ss=2):
    im = Image.new('L', (W * ss, H * ss), 0)
    fn(ImageDraw.Draw(im), ss)
    return np.asarray(im.resize((W, H), Image.LANCZOS)) > 127


def disc(d, s, cx, cy, r, v):
    d.ellipse([(cx - r) * s, (cy - r) * s, (cx + r) * s, (cy + r) * s], fill=v)


def petals(d, s, cx, cy, n, at, long, wide, turn=0.0):
    for k in range(n):
        a = k * 2 * math.pi / n + turn
        px, py = cx + math.cos(a) * at, cy + math.sin(a) * at
        pts = []
        for i in range(28):
            t = i / 28 * 2 * math.pi
            u, v = math.cos(t) * long, math.sin(t) * wide * (1 + 0.28 * math.cos(t))
            pts.append(((px + u * math.cos(a) - v * math.sin(a)) * s, (py + u * math.sin(a) + v * math.cos(a)) * s))
        d.polygon(pts, fill=255)


def dot(cx, cy, r, col, bold):
    heart = {BLUE: RED, GREEN: RED, RED: GREEN}[col]

    def ring(d, s):
        disc(d, s, cx, cy, r, 255)
        disc(d, s, cx, cy, r * (0.50 if bold else 0.64), 0)

    def inner(d, s):
        if not bold:
            petals(d, s, cx, cy, 8, r * 0.425, r * 0.155, r * 0.118)

    return [(shape(ring), col), (shape(inner), col), (shape(lambda d, s: disc(d, s, cx, cy, r * (0.25 if bold else 0.165), 255)), heart)]


def one_dot(bold):
    """The great dot: a rosette in rings, the richest piece of cutting in the suit."""
    cx, cy, R = 0.5 * W, 0.54 * H, 0.43 * W

    def outer(d, s):
        disc(d, s, cx, cy, R, 255)
        if not bold:
            disc(d, s, cx, cy, R * 0.945, 0)
            disc(d, s, cx, cy, R * 0.915, 255)
        disc(d, s, cx, cy, R * 0.685, 0)
        if not bold:
            # A string of pearls left standing in the red.
            for k in range(20):
                a = k * 2 * math.pi / 20
                disc(d, s, cx + math.cos(a) * R * 0.80, cy + math.sin(a) * R * 0.80, R * 0.040, 0)

    def middle(d, s):
        if bold:
            disc(d, s, cx, cy, R * 0.655, 255)
            disc(d, s, cx, cy, R * 0.36, 0)
        else:
            petals(d, s, cx, cy, 16, R * 0.53, R * 0.118, R * 0.074)

    def inner(d, s):
        disc(d, s, cx, cy, R * (0.375 if not bold else 0.30), 255)
        if not bold:
            disc(d, s, cx, cy, R * 0.325, 0)

    def flower(d, s):
        if not bold:
            petals(d, s, cx, cy, 8, R * 0.195, R * 0.092, R * 0.062)

    core = lambda d, s: disc(d, s, cx, cy, R * (0.075 if not bold else 0.11), 255)
    return [(shape(outer), RED), (shape(middle), GREEN), (shape(inner), BLUE), (shape(flower), BLUE), (shape(core), RED)]


def stick(cx, cy, w, h, col):
    """One bamboo: two lengths, each waisted between its joints."""

    def f(d, s):
        for sg in (-1, 1):
            y0, y1 = (cy - h / 2, cy - h * 0.025) if sg < 0 else (cy + h * 0.025, cy + h / 2)
            left, right = [], []
            for i in range(41):
                t = i / 40
                y = y0 + (y1 - y0) * t
                ww = w * (0.36 + 0.14 * abs(2 * t - 1) ** 2.2)
                e, rr = min(t, 1 - t) * (y1 - y0), w * 0.16
                if e < rr:
                    ww -= rr - math.sqrt(max(0, rr * rr - (rr - e) ** 2))
                left.append(((cx - ww) * s, y * s))
                right.append(((cx + ww) * s, y * s))
            d.polygon(left + right[::-1], fill=255)

    return [(shape(f), col)]


DOTS = {
    2: [(0.5, 0.335, GREEN), (0.5, 0.76, BLUE)],
    3: [(0.31, 0.355, BLUE), (0.5, 0.585, RED), (0.71, 0.815, GREEN)],
    4: [(0.29, 0.37, BLUE), (0.71, 0.37, GREEN), (0.29, 0.79, GREEN), (0.71, 0.79, BLUE)],
    5: [(0.26, 0.36, BLUE), (0.74, 0.36, GREEN), (0.5, 0.58, RED), (0.26, 0.80, GREEN), (0.74, 0.80, BLUE)],
    6: [(0.3, 0.35, GREEN), (0.7, 0.35, GREEN), (0.3, 0.6, RED), (0.7, 0.6, RED), (0.3, 0.845, RED), (0.7, 0.845, RED)],
    7: [(0.41, 0.225, GREEN), (0.61, 0.315, GREEN), (0.81, 0.405, GREEN), (0.31, 0.63, RED), (0.69, 0.63, RED), (0.31, 0.855, RED), (0.69, 0.855, RED)],
    8: [(x, y, BLUE) for y in (0.235, 0.44, 0.645, 0.85) for x in (0.40, 0.74)],
    9: [(x, y, c) for y, c in ((0.335, GREEN), (0.595, RED), (0.855, BLUE)) for x in (0.2, 0.5, 0.8)],
}
RADIUS = {2: 0.19, 3: 0.165, 4: 0.175, 5: 0.15, 6: 0.15, 7: 0.118, 8: 0.122, 9: 0.135}
STICKS = {
    2: [(0.5, 0.35, GREEN), (0.5, 0.76, GREEN)],
    3: [(0.5, 0.35, GREEN), (0.29, 0.76, GREEN), (0.71, 0.76, GREEN)],
    4: [(0.29, 0.40, GREEN), (0.71, 0.40, GREEN), (0.29, 0.785, GREEN), (0.71, 0.785, GREEN)],
    5: [(0.22, 0.40, GREEN), (0.78, 0.40, GREEN), (0.5, 0.59, RED), (0.22, 0.785, GREEN), (0.78, 0.785, GREEN)],
    6: [(x, y, GREEN) for y in (0.40, 0.785) for x in (0.23, 0.5, 0.77)],
    7: [(0.5, 0.285, RED)] + [(x, y, GREEN) for y in (0.56, 0.82) for x in (0.23, 0.5, 0.77)],
    8: [(x, y, GREEN) for y in (0.40, 0.785) for x in (0.17, 0.39, 0.61, 0.83)],
    9: [(x, y, RED if x == 0.5 else GREEN) for y in (0.335, 0.585, 0.835) for x in (0.23, 0.5, 0.77)],
}
TALL = {2: 0.36, 3: 0.36, 4: 0.335, 5: 0.335, 6: 0.335, 7: 0.235, 8: 0.335, 9: 0.225}


def number(n, bold):
    b = (0.33, 0.085, 0.93, 0.455) if n > 1 else (0.36, 0.14, 0.95, 0.455)
    return [(glyph(NUM[n - 1], b, bold), INK)]


def wan(bold):
    return [(glyph('萬', (0.13, 0.49, 0.87, 0.965), bold), RED)]


def dots(n, bold):
    if n == 1:
        return one_dot(bold)
    return [m for x, y, c in DOTS[n] for m in dot(x * W, y * H, RADIUS[n] * W, c, bold)]


def sticks(n):
    w = 0.135 if n == 8 else 0.15
    return [m for x, y, c in STICKS[n] for m in stick(x * W, y * H, w * W * 1.12, TALL[n] * H, c)]


def wind(i, bold):
    return [(glyph('東南西北'[i], (0.10, 0.22, 0.90, 0.95), bold), INK)]


def dragon(i, bold):
    if i == 0:
        return [(glyph('中', (0.13, 0.20, 0.87, 0.97), bold), RED)]
    if i == 1:
        return [(glyph('發', (0.10, 0.22, 0.90, 0.95), bold), GREEN)]

    # The white board: a broad blue frame with notched corners, a fine line inside it and a key fret in each corner.
    def frame(d, s):
        def notched(a, v, n):
            x0, y0, x1, y1 = a * W, 0.235 * H + (a - 0.13) * W, (1 - a) * W, 0.945 * H - (a - 0.13) * W
            n *= W
            d.polygon([(x * s, y * s) for x, y in ((x0 + n, y0), (x1 - n, y0), (x1 - n, y0 + n), (x1, y0 + n), (x1, y1 - n), (x1 - n, y1 - n), (x1 - n, y1), (x0 + n, y1), (x0 + n, y1 - n), (x0, y1 - n), (x0, y0 + n), (x0 + n, y0 + n))], fill=v)

        if bold:
            notched(0.13, 255, 0.05)
            notched(0.212, 0, 0.05)
            return
        notched(0.13, 255, 0.045)
        notched(0.195, 0, 0.045)
        notched(0.222, 255, 0.045)
        notched(0.240, 0, 0.045)
        w = 0.026 * W
        for sx, sy in ((1, 1), (-1, 1), (1, -1), (-1, -1)):
            ox = 0.302 * W if sx > 0 else 0.698 * W
            oy = 0.235 * H + 0.172 * W if sy > 0 else 0.945 * H - 0.172 * W
            pts = [(0.0, 0.165), (0.0, 0.0), (0.165, 0.0), (0.165, 0.110), (0.060, 0.110), (0.060, 0.056), (0.105, 0.056)]
            q = [(ox + sx * x * W, oy + sy * y * W) for x, y in pts]
            for (x0, y0), (x1, y1) in zip(q, q[1:]):
                e = w / 2
                d.rectangle([(min(x0, x1) - e) * s, (min(y0, y1) - e) * s, (max(x0, x1) + e) * s, (max(y0, y1) + e) * s], fill=255)

    return [(shape(frame), BLUE)]


# ------------------------------------------------------------ the corner index


def label(s, bold):
    """A corner index exactly as tall as it stands on the tile: numbers and letters large, words smaller. Every one starts at the same margin."""
    size = 0.146 if len(s) > 2 else 0.178 if s[0] == 'J' else 0.205 if s in '789' else 0.21
    f = ImageFont.truetype(FONTS['jost800'], int(size * H))
    m = Image.new('L', (W, H), 0)
    d = ImageDraw.Draw(m)
    x0, top, _, _ = f.getbbox(s, anchor='ls')
    x, base = 0.086 * W - x0, 0.042 * H - top
    if not bold:
        d.text((x, base), s, fill=255, font=f, anchor='ls')
        return np.asarray(m) > 127
    # The heavier letters are a little larger, each on the spot where the lighter one stands: seen small, a word is as
    # long as it is seen near.
    g = ImageFont.truetype(FONTS['jost800'], int(size * H * 1.04))
    grown = (f.getbbox('E', anchor='ls')[1] - g.getbbox('E', anchor='ls')[1]) / 2
    for i, c in enumerate(s):
        middle = x + f.getlength(s[: i + 1]) - f.getlength(c) / 2
        d.text((middle - g.getlength(c) / 2, base + grown), c, fill=255, font=g, anchor='ls')
    return np.asarray(m) > 127


def mark(name, bold):
    """The suit mark set beside or under a number for players who want more than colour (0.12 of the face wide, at the corner's top left)."""
    cx, cy, r = 0.135 * W, 0.115 * H, 0.066 * W

    def f(d, s):
        if name == 'dot':
            disc(d, s, cx, cy, r, 255)
            disc(d, s, cx, cy, r * 0.42, 0)
        elif name == 'bamboo':
            for sg in (-1, 1):
                x = cx + sg * r * 0.55
                d.rounded_rectangle([(x - r * 0.30) * s, (cy - r * 1.15) * s, (x + r * 0.30) * s, (cy + r * 1.15) * s], radius=r * 0.18 * s, fill=255)
        elif name == 'dragon':
            d.polygon([(cx * s, (cy - r * 1.15) * s), ((cx + r) * s, cy * s), (cx * s, (cy + r * 1.15) * s), ((cx - r) * s, cy * s)], fill=255)
        elif name == 'plant':
            for k in range(5):
                a = k * 2 * math.pi / 5 - math.pi / 2
                disc(d, s, cx + math.cos(a) * r * 0.6, cy + math.sin(a) * r * 0.6, r * 0.42, 255)
            disc(d, s, cx, cy, r * 0.26, 0)
        elif name == 'season':
            disc(d, s, cx, cy, r * 0.5, 255)
            for k in range(8):
                a = k * math.pi / 4
                d.line([((cx + math.cos(a) * r * 0.72) * s, (cy + math.sin(a) * r * 0.72) * s), ((cx + math.cos(a) * r * 1.12) * s, (cy + math.sin(a) * r * 1.12) * s)], fill=255, width=round(r * 0.26 * s))

    if name == 'char':
        fnt = ImageFont.truetype(FONTS['kai'], int(0.155 * W))
        m = Image.new('L', (W, H), 0)
        ImageDraw.Draw(m).text((cx, cy), '万', fill=255, font=fnt, anchor='mm')
        a = np.asarray(m)
        return nd.binary_dilation(a > 100, iterations=3) if bold else a > 100
    return shape(f)
