"""What cloth is made of, close up: six weaves under one another in one grey picture, each of which repeats. On the left is how
high the yarn stands (the game turns that into relief), on the right how light or dark it is.   python cloth_art.py OUT.webp"""
import math
import os
import sys

import numpy as np
from scipy import ndimage as nd

N = 256
NAMES = ['twill', 'knit', 'rib', 'jersey', 'felt', 'brocade']


def noise(seed, r, aspect=(1, 1)):
    g = np.random.default_rng(seed).normal(size=(N, N)).astype('f4'); g = nd.gaussian_filter(g, (r * aspect[0], r * aspect[1]), mode='wrap'); return g / g.std()


def twill():
    """A 2/2 twill of worsted wool, with the faint cloudiness of the fibre."""
    n = 40; c = N / n; yy, xx = np.mgrid[:N, :N].astype('f4'); i, j = np.floor(xx / c).astype(int), np.floor(yy / c).astype(int); fx, fy = xx / c - i - 0.5, yy / c - j - 0.5; over = ((i + j) % 4) < 2
    h = np.where(over, np.cos(fx * math.pi) * (0.75 + 0.25 * np.cos(fy * math.pi)), np.cos(fy * math.pi) * (0.70 + 0.25 * np.cos(fx * math.pi)) * 0.82)
    rnd = np.random.default_rng(3); a, b = rnd.normal(size=n), rnd.normal(size=n); f = np.where(over, a[i % n], b[j % n]); h = h * (0.9 + 0.05 * f) + 0.10 * noise(5, 0.8); return h, 0.5 + 0.10 * f + 0.10 * noise(6, 1.2) + 0.07 * noise(7, N / 56)


def knit(cols=10, rows=14, seed=2, lean=0.62):
    """Stocking stitch. Every stitch is a V: two legs that run up and outwards, round like the yarn, each coming out from under
    the one above it."""
    w, h = N / cols, N / rows; yy, xx = np.mgrid[:N, :N].astype('f4') + 0.5; c = xx / w; f = c - np.floor(c); right = f > 0.5; u = np.where(right, f - 0.5, 0.5 - f) * 2; v = yy / h + lean * u
    H = np.zeros((N, N), 'f4'); T = np.zeros((N, N), 'f4')
    for k in (-1, 0, 1, 2):
        b = v - np.floor(v) - k + 0.5; a = u - 0.5; q = (a / 0.53) ** 2 + (b / 0.86) ** 2; z = np.where(q < 1, np.sqrt(np.clip(1 - q, 0, 1)) * 0.75 + 0.30 * b, -1); up = z > H if k > -1 else z > -0.5
        H = np.where(up, z, H); T = np.where(up, np.sin(2 * math.pi * (a * 2.6 * (0.6 + 0.4 * np.cos(b)) + b * 1.7)), T)
    H = np.clip(H, 0, None); e = noise(seed, 0.7); return H * 0.9 + 0.045 * T * (H > 0.05) + 0.030 * e, 0.5 + 0.22 * (H - 0.6) + 0.05 * T + 0.05 * e + 0.05 * noise(seed + 9, N / 32)


def rib():
    """Two up, two down: columns of stitches that stand up in pairs."""
    H, A = knit(12, 16, 12); x = np.arange(N) / N * 3 * 2 * math.pi; w = 0.5 + 0.5 * np.tanh(1.5 * np.sin(x)) / math.tanh(1.5); return H * (0.45 + 0.55 * w)[None] * 0.6 + 0.60 * w[None], A - 0.20 * (1 - w)[None]


def jersey():
    return knit(24, 32, 22)


def felt():
    """Pressed wool: no thread, only fibres every way."""
    import skia
    s = skia.Surface(N, N); cv = s.getCanvas(); cv.clear(skia.Color(110, 110, 110)); rnd = np.random.default_rng(8)
    for _ in range(1500):
        x, y, a, l, k = rnd.uniform(0, N), rnd.uniform(0, N), rnd.uniform(0, 2 * math.pi), rnd.uniform(14, 46), int(rnd.uniform(60, 200)); b = a + rnd.normal() * 0.8
        for ox in (-N, 0, N):
            for oy in (-N, 0, N):
                if -60 < x + ox < N + 60 and -60 < y + oy < N + 60:
                    p = skia.Path(); p.moveTo(x + ox, y + oy); p.quadTo(x + ox + math.cos(a) * l * 0.5, y + oy + math.sin(a) * l * 0.5, x + ox + math.cos(a) * l * 0.5 + math.cos(b) * l * 0.5, y + oy + math.sin(a) * l * 0.5 + math.sin(b) * l * 0.5)
                    cv.drawPath(p, skia.Paint(Color=skia.Color(k, k, k, 110), AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=1.3))
    g = s.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType)[..., 0].astype('f4') / 255; g = nd.gaussian_filter(g, 0.5, mode='wrap'); g = (g - g.mean()) / g.std(); return 0.5 + 0.13 * g + 0.10 * noise(9, 4), 0.5 + 0.10 * g + 0.09 * noise(10, 7) + 0.05 * noise(11, 2)


def brocade():
    """Silk with plum blossoms worked into it: satin, on which the flowers, their twigs and single petals lie in a second thread. The tone says where that one lies."""
    import skia
    k = 4; M = N * k; s = skia.Surface(M, M); cv = s.getCanvas(); cv.clear(skia.Color(0, 0, 0)); rnd = np.random.default_rng(12); ink = lambda w=0, g=255: skia.Paint(Color=skia.Color(g, g, g), AntiAlias=True, Style=skia.Paint.kStroke_Style if w else skia.Paint.kFill_Style, StrokeWidth=w * k or 1, StrokeCap=skia.Paint.kRound_Cap)
    def petal(x, y, a, l, w, g=255):
        p = skia.Path(); d, e = np.array([math.cos(a), math.sin(a)]), np.array([-math.sin(a), math.cos(a)]); o = np.array([x, y]); at = lambda u, v: tuple(float(c) for c in (o + d * (u * l) + e * (v * w)) * k); p.moveTo(*at(0.10, 0)); p.cubicTo(*at(0.25, 0.75), *at(0.85, 0.85), *at(0.98, 0.16)); p.quadTo(*at(0.90, 0), *at(0.98, -0.16)); p.cubicTo(*at(0.85, -0.85), *at(0.25, -0.75), *at(0.10, 0)); cv.drawPath(p, ink(0, g))
    def flower(x, y, r, a):
        for i in range(5): petal(x, y, a + i * 2 * math.pi / 5, r, r * 0.56)
        for i in range(5):
            b = a + (i + 0.5) * 2 * math.pi / 5; cv.drawLine(x * k, y * k, (x + math.cos(b) * r * 0.42) * k, (y + math.sin(b) * r * 0.42) * k, ink(0.9, 0)); cv.drawCircle((x + math.cos(b) * r * 0.45) * k, (y + math.sin(b) * r * 0.45) * k, 1.15 * k, ink(0, 0))
        cv.drawCircle(x * k, y * k, r * 0.10 * k, ink(0, 0))
    def spray(x, y, m):
        p = skia.Path(); q = [(-58, 44), (-34, 30), (-16, 8), (6, -6), (30, -18), (50, -42)]; q = [(x + a * m, y + b) for a, b in q]; p.moveTo(*(c * k for c in q[0]))
        for i in range(1, len(q) - 1): p.quadTo(q[i][0] * k, q[i][1] * k, (q[i][0] + q[i + 1][0]) / 2 * k, (q[i][1] + q[i + 1][1]) / 2 * k)
        p.lineTo(*(c * k for c in q[-1])); cv.drawPath(p, ink(2.1)); p = skia.Path(); p.moveTo((x - 16 * m) * k, (y + 8) * k); p.quadTo((x - 20 * m) * k, (y - 20) * k, (x - 38 * m) * k, (y - 36) * k); cv.drawPath(p, ink(1.7)); p = skia.Path(); p.moveTo((x + 30 * m) * k, (y - 18) * k); p.quadTo((x + 40 * m) * k, (y + 2) * k, (x + 54 * m) * k, (y + 8) * k); cv.drawPath(p, ink(1.6))
        flower(x + 2 * m, y + 2, 19, 0.3 * m); flower(x - 38 * m, y - 34, 12.5, 1.0 * m); flower(x + 52 * m, y - 42, 10.5, 0.1)
        for a, b, r in ((54, 9, 4.2), (-58, 44, 3.6), (-22, -12, 3.4), (24, -32, 3.4)): cv.drawCircle((x + a * m) * k, (y + b) * k, r * k, ink()); cv.drawCircle((x + a * m + 1) * k, (y + b) * k, r * 0.35 * k, ink(0, 0))
    for ox in (-N, 0, N):
        for oy in (-N, 0, N):
            spray(64 + ox, 66 + oy, 1); spray(192 + ox, 194 + oy, -1)
            for a, b, t in ((150, 40, 0.6), (214, 92, 2.2), (30, 150, 1.4), (96, 222, 2.9), (128, 128, 0.2), (236, 14, 1.1)): petal(a + ox, b + oy, t, 8, 4.4); petal(a + ox + 7, b + oy + 3, t + 1.9, 6.5, 3.6)
    g = s.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType)[..., 0].astype('f4').reshape(N, k, N, k).mean((1, 3)) / 255; yy, xx = np.mgrid[:N, :N].astype('f4'); twist = 0.5 + 0.5 * np.sin(2 * math.pi * (xx + yy) * 48 / N)
    return nd.gaussian_filter(g, 1.2, mode='wrap') * 0.85 + 0.15 * twist * g, g * (0.86 + 0.14 * twist)


def sheet():
    out = []
    for f in (twill, knit, rib, jersey, felt, brocade):
        h, a = f(); lo, hi = np.percentile(h, 0.5), np.percentile(h, 99.5); h = np.clip((h - lo) / (hi - lo), 0, 1); h = 0.5 + (h - 0.5) * 0.45 if f is jersey else h      # so fine a knit is all but flat
        out.append(np.concatenate([h, np.clip(a if f is brocade else a - a.mean() + 0.5, 0, 1)], 1))
    return np.concatenate(out)


if __name__ == '__main__':
    from PIL import Image
    a = (sheet() * 255 + 0.5).astype('u1'); Image.fromarray(a).convert('RGB').save(sys.argv[1], quality=90, method=6); print(sys.argv[1], a.shape, os.path.getsize(sys.argv[1]) // 1024, 'KB')
