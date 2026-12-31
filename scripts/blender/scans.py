"""The game's scanned materials, made from ambientCG scans (CC0) and a few drawn ones.

    python scans.py MATDIR OUTDIR [names]

MATDIR holds the ambientCG pictures (…/Wood066_1K-JPG_…_Color.jpg and so on). For each material it writes:

    OUTDIR/NAME.webp     its colour, tiling
    OUTDIR/NAME-d.webp   its surface: three grey pictures in a column (normal x, normal y, roughness)
    OUTDIR/scans.json    how many units one repeat covers, and the average colour (the Blender light uses it)

One grey picture per channel keeps the normals clean: WebP halves the resolution of colour, never of grey.
"""
import glob
import json
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'tiles'))


def load(src, name, part, size, grey=False):
    f = glob.glob(os.path.join(src, f'{name}_*_{part}.jpg'))
    if not f:
        return None
    im = Image.open(f[0]).convert('L' if grey else 'RGB')
    if im.size != (size, size):
        im = im.resize((size, size), Image.LANCZOS)
    return np.asarray(im, dtype=np.float32) / 255


def lum(a):
    return a @ np.array([0.2126, 0.7152, 0.0722], dtype=np.float32)


def lin(a):
    return np.where(a <= 0.04045, a / 12.92, ((a + 0.055) / 1.055) ** 2.4)


def enc(a):
    a = np.clip(a, 0, 1)
    return np.where(a <= 0.0031308, a * 12.92, 1.055 * np.power(a, 1 / 2.4) - 0.055)


def blur(a, r):
    """A tiling blur of a grey picture."""
    n = a.shape[0]
    f = np.fft.fftfreq(n)[:, None] ** 2 + np.fft.fftfreq(a.shape[1])[None, :] ** 2
    return np.real(np.fft.ifft2(np.fft.fft2(a) * np.exp(-2 * (math.pi * r) ** 2 * f))).astype(np.float32)


def level(c, r, keep=0.25):
    """Evens out large light and dark patches, so a repeat does not show across a wall."""
    y = lum(c)
    low = blur(y, r)
    want = low.mean() * (1 - keep) + low * keep
    return np.clip(c * (want / np.maximum(low, 1e-3))[..., None], 0, 1)


def scan(src, name, size, flat=0.0, normal=1.0, rough=(0.0, 1.0), gain=1.0, turn=False):
    c = load(src, name, 'Color', size)
    n = load(src, name, 'NormalGL', size)
    r = load(src, name, 'Roughness', size, True)
    if turn:
        c, r = np.rot90(c), np.rot90(r)
        n = np.rot90(n)
        n = np.stack([1 - n[..., 1], n[..., 0], n[..., 2]], -1)
    if flat:
        c = level(c, flat)
    xy = (n[..., :2] * 2 - 1) * normal
    lo, hi = rough
    return np.clip(c * gain, 0, 1), xy, np.clip(lo + r * (hi - lo), 0, 1)


def height_normal(h, k):
    """Normals of a tiling height picture; `k` is its depth in texels."""
    dx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * 0.5 * k
    dy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * 0.5 * k
    z = np.sqrt(dx * dx + dy * dy + 1)
    return np.stack([-dx / z, dy / z], -1)


# ------------------------------------------------------------ drawn pieces

def petal(c, a, r0, r1, w, n=18):
    """One lotus petal from r0 to r1 along the angle a (degrees), w wide, as points."""
    out = []
    ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
    for side in (1, -1):
        for i in range(n + 1):
            t = i / n if side > 0 else 1 - i / n
            half = w / 2 * (math.sin(math.pi * t ** 0.8)) ** 0.75 if 0 < t < 1 else 0
            r = r0 + (r1 - r0) * t
            out.append((c[0] + ca * r - sa * half * side, c[1] + sa * r + ca * half * side))
    return out


def damask(size):
    """A tiling silk pattern: lotus palmettes in a net of ogee ribbons. White is the raised satin figure."""
    S = size * 2
    im = Image.new('L', (S, S), 0)
    d = ImageDraw.Draw(im)
    # Two palmettes per repeat, the second dropped by half: one at the centre, one at the corners.
    def ribbon(cx, cy, w, h, wide, v):
        for s in (1, -1):
            pts = []
            for i in range(61):
                t = i / 60
                x = math.sin(math.pi * t) ** 1.15 * (1 + 0.1 * math.sin(2 * math.pi * t))
                pts.append((cx + s * w / 2 * x, cy - h / 2 + h * t))
            d.line(pts, fill=v, width=int(wide), joint='curve')
    def lotus(cx, cy, u):
        def fill(p, v=255):
            d.polygon(p, fill=v)
        def rib(a, r0, r1, c0):
            ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
            d.line([(c0[0] + ca * r0, c0[1] + sa * r0), (c0[0] + ca * r1, c0[1] + sa * r1)], fill=0, width=max(2, int(u * 0.02)))
        base = (cx, cy + u * 0.34)
        rows = ((0.98, 0.34, (-90, -62, -118, -36, -144, -14, -166)), (0.74, 0.3, (-76, -104, -48, -132)), (0.52, 0.26, (-90, -58, -122)))
        for k, (r, w, angles) in enumerate(rows):
            for a in reversed(angles):
                p = petal(base, a, u * 0.05, u * r, u * w)
                d.line(p + p[:1], fill=0, width=int(u * 0.055), joint='curve')
                fill(p)
                rib(a, u * r * 0.35, u * r * 0.8, base)
        # The stem and two curling leaves under the flower.
        for s in (1, -1):
            pts = []
            for i in range(40):
                t = i / 39
                ang = 0.5 * math.pi + s * t * 3.7
                rad = u * (0.34 * (1 - t) + 0.05)
                pts.append((cx + s * u * 0.36 - s * rad * math.sin(ang * s) * 0.9, cy + u * 0.62 - rad * math.cos(ang * s) * 0.55))
            d.line(pts, fill=255, width=int(u * 0.055), joint='curve')
        d.polygon(petal((cx, cy + u * 0.4), 90, 0, u * 0.62, u * 0.16), fill=255)
    for ox, oy in ((0.5, 0.5), (0, 0), (1, 0), (0, 1), (1, 1)):
        cx, cy = ox * S, oy * S
        ribbon(cx, cy, S * 0.92, S, S * 0.03, 255)
        ribbon(cx, cy, S * 0.92, S, S * 0.011, 0)
        ribbon(cx, cy, S * 0.72, S * 0.8, S * 0.007, 255)
        lotus(cx, cy - S * 0.015, S * 0.19)
        for s in (1, -1):   # clasps where the ribbons meet
            y = cy + s * S * 0.5
            d.ellipse([cx - S * 0.035, y - S * 0.045, cx + S * 0.035, y + S * 0.045], fill=255)
            d.ellipse([cx - S * 0.017, y - S * 0.024, cx + S * 0.017, y + S * 0.024], fill=0)
    return np.asarray(im.resize((size, size), Image.LANCZOS), dtype=np.float32) / 255


# ------------------------------------------------------------ the materials

def walnut(src):
    """Oiled walnut: two scans together, so the figure is richer than either and a repeat is hard to spot."""
    a, na, ra = scan(src, 'Wood066', 1024, flat=60, normal=1.0)
    b, nb, rb = scan(src, 'Wood067', 1024, flat=60)
    b, nb, rb = (np.roll(x, (337, 411), (0, 1)) for x in (b, nb, rb))
    y = lum(b)
    c = a * 0.72 + b * 0.28 * 1.6
    c *= (0.75 + 0.25 * (y / y.mean()))[..., None]
    # A little less orange than the scan.
    g = lum(c)[..., None]
    c = g + (c - g) * 0.86
    return np.clip(c * 1.12, 0, 1), na * 0.7 + nb * 0.3, np.clip(ra * 0.8 + 0.06, 0, 1), 5.2


def marble(src):
    """A deep green serpentine with pale veins."""
    c, n, r = scan(src, 'Marble016', 1024, flat=120)
    y = lum(c)
    vein = np.clip((y - 0.2) / 0.5, 0, 1)
    body = np.stack([0.055 + 0.10 * y, 0.15 + 0.22 * y, 0.115 + 0.17 * y], -1)
    pale = np.stack([0.62 + 0 * y, 0.70 + 0 * y, 0.62 + 0 * y], -1)
    return np.clip(body * (1 - vein[..., None] ** 1.3) + pale * vein[..., None] ** 1.3, 0, 1), n * 0.15, 0.1 + 0.12 * r, 3.6


def leather(src):
    c, n, r = scan(src, 'Leather033C', 1024, flat=150, normal=1.0)
    return np.clip(c * 1.15, 0, 1), n, np.clip(r * 0.8, 0, 1), 3.4


def cloth(src):
    """An undyed slub weave; the room dyes it with each piece's own tint."""
    c, n, r = scan(src, 'Fabric037', 1024, flat=90, normal=1.0)
    y = lum(c)
    y = y / y.mean() * 0.62
    return np.repeat(np.clip(y, 0, 1)[..., None], 3, 2), n, np.clip(0.55 + r * 0.45, 0, 1), 2.6


def silk(src):
    """Emerald damask: the figure is the same silk as the ground, and shows by its sheen."""
    c, n, r = scan(src, 'Fabric037', 1024, flat=90, normal=0.6)
    y = lum(c)
    y = y / y.mean()
    f = damask(1024)
    body = np.stack([0.075 * y, 0.235 * y, 0.17 * y], -1)
    fig = np.stack([0.15 * y ** 0.6, 0.36 * y ** 0.6, 0.265 * y ** 0.6], -1)
    rim = np.clip(f - np.roll(f, (2, 2), (0, 1)), -1, 1)
    out = body * (1 - f[..., None]) + fig * f[..., None]
    out *= (1 + 0.35 * rim)[..., None]
    nn = n * (1 - 0.6 * f[..., None]) + height_normal(blur(f, 1.5), 5) * 0.8
    return np.clip(out, 0, 1), nn, 0.86 - 0.42 * f, 3.4


def pale(src):
    """White marble with a warm breath in it, as from Makrana: grey veins, a stain of ochre along a few."""
    c, n, r = scan(src, 'Marble001', 1024, flat=150)
    g = lum(c)[..., None]
    c = g + (c - g) * 0.7
    c = np.clip(1 - (1 - c) * 1.25, 0, 1)
    return np.clip(c * 0.97, 0, 1), n * 0.12, 0.13 + 0.14 * r, 4.4


def plaster(src):
    """Lime plaster, white: each room colours it. Close to, it shows the float's passes."""
    c, n, r = scan(src, 'Plaster002', 1024, flat=110, normal=1.0)
    b, nb, _ = scan(src, 'Plaster001', 1024, flat=110)
    y = lum(c) / lum(c).mean() * 0.6 + lum(b) / lum(b).mean() * 0.4
    return np.repeat(np.clip(0.86 * y, 0, 1)[..., None], 3, 2), n * 0.8 + nb * 0.4, np.clip(0.62 + (r - r.mean()) * 0.8, 0, 1), 4.0


def sheesh(src, size=1024):
    """Mirror work: domed pieces of silvered and coloured glass set in white stucco, each in a gilt rim."""
    S = size * 2
    v = (np.arange(S, dtype=np.float32) + 0.5) / S * 2 - 1
    x, y = np.meshgrid(v, v)
    col = np.empty((S, S, 3), np.float32)
    col[:] = (0.86, 0.80, 0.68)
    rough = np.full((S, S), 0.82, np.float32)
    h = np.zeros((S, S), np.float32)
    shut = np.zeros((S, S), bool)
    hexc = lambda s: np.array([int(s[i:i + 2], 16) / 255 for i in (1, 3, 5)], np.float32)
    silver, ruby, emerald, amber, blue, gilt = (hexc(s) for s in ('#eef0f0', '#a3122e', '#0f6b45', '#d08a1e', '#1f3f9a', '#c9983e'))
    rnd = np.random.default_rng(4)

    def put(d, deep, tint, rim=0.013):
        """A piece of glass where `d` (distance outside its edge) is below zero; `deep` is how far its middle lies in."""
        nonlocal shut
        gold = (d < rim) & ~shut
        col[gold], rough[gold] = gilt, 0.3
        h[gold] = np.maximum(h[gold], 0.012 * np.sin(np.pi * np.clip((d[gold] + rim) / (2 * rim), 0, 1)))
        g = (d < 0) & ~shut
        u = np.clip(-d[g] / deep, 0, 1)
        h[g] = 0.004 + deep * 0.26 * (1 - (1 - u) ** 2)
        col[g] = tint * rnd.uniform(0.9, 1.0)
        rough[g] = 0.045
        shut = shut | (d < rim)

    def ring(d, w, z=0.02):
        """A gilt rib of stucco."""
        g = (np.abs(d) < w) & ~shut
        col[g], rough[g] = gilt, 0.34
        h[g] = z * np.sqrt(np.clip(1 - (d[g] / w) ** 2, 0, 1))

    def near(v, p):
        return (v - p + 1) % 2 - 1

    def disc(cx, cy, r, tint, rim=0.013):
        put(np.hypot(near(x, cx), near(y, cy)) - r, r, tint, rim)

    def leaf(cx, cy, a, r0, r1, w, tint):
        """A petal from r0 to r1 along the angle `a`: two arcs that meet in points."""
        ca, sa = math.cos(a), math.sin(a)
        px, py = near(x, cx), near(y, cy)
        u, t = px * ca + py * sa - (r0 + r1) / 2, np.abs(-px * sa + py * ca)
        L, q = (r1 - r0) / 2, w / 2
        R = (L * L + q * q) / (2 * q)
        d = np.where(np.abs(u) < L * 1.4, np.hypot(u, t + R - q) - R, 1.0)
        put(d.astype(np.float32), q, tint, 0.011)

    q = math.pi / 4
    star = lambda cx, cy, a: np.minimum(np.maximum(np.abs(near(x, cx)), np.abs(near(y, cy))), (np.abs(near(x, cx)) + np.abs(near(y, cy))) * 0.70711) - a
    # The great rosette in the middle of the repeat, inside its star.
    disc(0, 0, 0.105, silver)
    for i in range(8):
        leaf(0, 0, i * q, 0.135, 0.395, 0.125, silver)
        disc(0.31 * math.cos((i + 0.5) * q), 0.31 * math.sin((i + 0.5) * q), 0.034, ruby)
    ring(np.hypot(x, y) - 0.45, 0.02)
    for i in range(24):
        a = i * math.pi / 12 + math.pi / 24
        disc(0.51 * math.cos(a), 0.51 * math.sin(a), 0.036, silver if i % 3 else emerald, 0.009)
    ring(star(0, 0, 0.60), 0.016)
    for i in range(8):
        a = i * q
        disc(0.70 * math.cos(a), 0.70 * math.sin(a), 0.05, amber if i % 2 else blue)
    ring(star(0, 0, 0.655), 0.009)
    # A smaller flower at the corners, and four leaves round a red stone at the sides.
    disc(1, 1, 0.075, emerald)
    for i in range(8):
        leaf(1, 1, i * q + q / 2, 0.10, 0.285, 0.1, silver)
    ring(np.hypot(near(x, 1), near(y, 1)) - 0.325, 0.014)
    for cx, cy in ((1, 0), (0, 1)):
        disc(cx, cy, 0.055, ruby)
        for i in range(4):
            leaf(cx, cy, i * math.pi / 2 + (0 if cy else math.pi / 2) * 0 + math.pi / 4, 0.075, 0.235, 0.085, silver)
    for sx in (1, -1):
        for sy in (1, -1):
            for i, (px, py) in enumerate(((0.80, 0.42), (0.42, 0.80), (0.62, 0.62))):
                disc(sx * px, sy * py, 0.042 if i < 2 else 0.05, silver)
    # Chips of mirror wherever the stucco is still bare.
    pts = rnd.random((1400, 2)) * 2 - 1
    for px, py in pts:
        i, j = int((py + 1) / 2 * S) % S, int((px + 1) / 2 * S) % S
        k = int(0.034 * S / 2)
        ys, xs = (np.arange(i - k, i + k + 1) % S), (np.arange(j - k, j + k + 1) % S)
        box = np.ix_(ys, xs)
        if shut[box].any() or (rough[box] < 0.5).any():
            continue
        yy, xx = np.mgrid[-k:k + 1, -k:k + 1] / (S / 2)
        r = 0.02
        dd = np.hypot(xx, yy) - r
        g = dd < 0
        w = np.clip(-dd / r, 0, 1)
        hb, cb, rb, sb = h[box], col[box], rough[box], shut[box]
        cb[(dd < 0.008)], rb[(dd < 0.008)] = gilt, 0.3
        cb[g], rb[g] = silver * rnd.uniform(0.85, 1), 0.045
        hb[g] = 0.004 + r * 0.26 * (1 - (1 - w[g]) ** 2)
        sb |= dd < 0.008
        h[box], col[box], rough[box], shut[box] = hb, cb, rb, sb
    nrm = height_normal(h, S / 2)
    small = lambda a: np.asarray(Image.fromarray(a.astype(np.float32)).resize((size, size), Image.BOX))
    c = np.stack([small(col[..., k]) for k in range(3)], -1)
    n = np.stack([small(nrm[..., k]) for k in range(2)], -1)
    return c, n, small(rough), 3.4


def timber(src, size=1024):
    """A pale, straight-grained softwood, as hinoki: left as it is for a Japanese room, stained for teak and red lacquer."""
    c, n, r = scan(src, 'Wood092', size, flat=90, turn=True)
    y = lum(c)
    # The one knot would show at every repeat: clean grain from further along the board is laid over it, and over the cracks.
    v = (np.arange(size, dtype=np.float32) + 0.5) / size
    near = lambda a, b: np.abs((a - b + 0.5) % 1 - 0.5)
    u, w = np.meshgrid(v, v)
    knot = np.clip(1.6 - np.hypot(near(u, 0.605) / 0.075, near(w, 0.905) / 0.05), 0, 1)
    crack = np.clip((0.86 - y / blur(y, 14)) / 0.10, 0, 1)
    m = np.maximum(knot, np.clip(blur(np.maximum(crack, np.roll(crack, 2, 1)), 2.2) * 2.2, 0, 1))[..., None]
    far = lambda a: np.roll(a, size // 3, 1)
    c, n = c * (1 - m) + far(c) * m, n * (1 - m) + far(n) * m
    y = lum(c)
    y = y / y.mean()
    hue = c / np.maximum(lum(c)[..., None], 1e-3)
    hue = hue / hue.mean((0, 1)) * 0.5 + 0.5
    pale = np.array([0.86, 0.735, 0.565], np.float32)
    return np.clip(pale * (y ** 1.25)[..., None] * hue, 0, 1), n * 0.8, np.clip(0.42 + (r - r.mean()) * 0.8, 0, 1), 5.6


def glaze(src, size=1024):
    """Hand-glazed wall tiles, eight by eight, white: a wall's own tint makes them green, blue or turquoise."""
    S, k = size, 8
    v = (np.arange(S, dtype=np.float32) + 0.5) / S * k
    x, y = np.meshgrid(v, v)
    i, j = np.floor(x).astype(int), np.floor(y).astype(int)
    u, w = x - i - 0.5, y - j - 0.5
    rnd = np.random.default_rng(9)
    per = lambda lo, hi: rnd.uniform(lo, hi, (k, k)).astype(np.float32)[j, i]
    f = rnd.random((S, S)).astype(np.float32) - 0.5
    noise = lambda r: (lambda b: b / b.std())(blur(f, r))
    slow, mid, fine = noise(38), noise(9), noise(1.4)
    # a tile's edge wanders a little, as it does when it is cut by hand
    q = np.maximum(np.abs(u), np.abs(w)) + 0.004 * mid
    round_ = np.hypot(np.maximum(np.abs(u) - 0.40, 0), np.maximum(np.abs(w) - 0.40, 0))
    d = np.maximum(q - 0.468, round_ - 0.070)                      # outside its edge above zero
    body = np.clip(-d / 0.012, 0, 1)
    pool = np.clip(1 + d / 0.085, 0, 1) ** 2                        # the glaze gathers inside the raised edge
    tone = per(0.88, 1.04) * (1 + 0.035 * slow + 0.02 * mid) * (1 - 0.16 * pool)
    rim = np.exp(-((d + 0.018) / 0.012) ** 2)                        # and runs thin over it
    tone = tone + 0.10 * rim
    hue = np.stack([per(0.95, 1.05), np.ones_like(tone), per(0.95, 1.05)], -1)
    grout = np.stack([0.60 + 0.03 * fine, 0.585 + 0.03 * fine, 0.55 + 0.03 * fine], -1)
    c = (0.90 * tone)[..., None] * hue * body[..., None] + grout * (1 - body[..., None])
    h = 0.050 * np.sqrt(np.clip(-d / 0.05, 0, 1)) + 0.0045 * slow + 0.0022 * mid + per(-0.020, 0.020) * u + per(-0.020, 0.020) * w
    h = np.where(d < 0, h, -0.012 + 0.002 * fine)
    return np.clip(c, 0, 1), height_normal(blur(h, 0.8), S / k), np.clip(0.085 + 0.02 * np.abs(mid) + 0.7 * (1 - body), 0, 1), 2.6


def warped(S, r, seed):
    """A smooth tiling field of random hills about `r` texels across, its spread one."""
    f = blur(np.random.default_rng(seed).random((S, S)).astype(np.float32) - 0.5, r)
    return f / f.std()


def ringed(S, wave, seed, wide=0.16):
    """A labyrinth, as on a brain coral: noise with nothing in it but one wavelength (in texels)."""
    f = np.fft.fft2(np.random.default_rng(seed).random((S, S)) - 0.5)
    q = np.hypot(np.fft.fftfreq(S)[:, None], np.fft.fftfreq(S)[None, :]) * wave
    out = np.real(np.fft.ifft2(f * np.exp(-((q - 1) / wide) ** 2))).astype(np.float32)
    return out / out.std()


def honeyed(S, n, seed):
    """Small round cells close together, as on a star coral: how far each place is from its cell's middle, 0 to 1 at the
    edge, and a number for every cell."""
    rnd = np.random.default_rng(seed)
    m = round(n / 0.866 / 2) * 2
    j, i = np.mgrid[0:m, 0:n]
    px = ((i + 0.5 * (j % 2) + rnd.uniform(-0.16, 0.16, i.shape)) / n) % 1
    py = ((j + 0.5 + rnd.uniform(-0.16, 0.16, i.shape)) / m) % 1
    v = (np.arange(S, dtype=np.float32) + 0.5) / S
    x, y = np.meshgrid(v, v)
    best, who = np.full((S, S), 9.0, np.float32), np.zeros((S, S), np.float32)
    k = rnd.random(i.shape).astype(np.float32)
    J, I = np.floor(y * m).astype(int), np.floor(x * n).astype(int)
    for dj in (-1, 0, 1):
        for di in (-1, 0, 1):
            a, b = (J + dj) % m, (I + di) % n
            dx, dy = np.abs(x - px[a, b]), np.abs(y - py[a, b])
            d = np.hypot(np.minimum(dx, 1 - dx), np.minimum(dy, 1 - dy)).astype(np.float32) * n
            near = d < best
            best, who = np.where(near, d, best), np.where(near, k[a, b], who)
    return np.clip(best / 0.55, 0, 1), who


def coral(src, size=1024):
    """The old walls of the Gulf: lumps of brain, star and sponge coral cut from the reef, laid in lime with the shell
    still in it."""
    S = size
    rnd = np.random.default_rng(21)
    v = (np.arange(S, dtype=np.float32) + 0.5) / S
    x, y = np.meshgrid(v, v)
    x, y = x + 0.0075 * warped(S, 26, 1) + 0.0022 * warped(S, 7, 2), y + 0.0065 * warped(S, 24, 3) + 0.0020 * warped(S, 7, 4)
    # stones of three sizes, thrown down where there is still room
    lumps = []
    for want, lo, hi, gap in ((46, 0.052, 0.088, 0.86), (150, 0.024, 0.044, 0.84), (420, 0.008, 0.019, 0.9)):
        tries = 0
        while want and tries < 60000:
            tries += 1
            cx, cy, r = rnd.random(), rnd.random(), rnd.uniform(lo, hi)
            if all(math.hypot(min(abs(cx - a), 1 - abs(cx - a)) / 1.22, min(abs(cy - b), 1 - abs(cy - b))) > (r + q) * gap for a, b, q, *_ in lumps):
                lumps.append((cx, cy, r, rnd.uniform(1.05, 1.42), rnd.uniform(-0.32, 0.32)))
                want -= 1
    d1, d2, who = np.full((S, S), 9.0, np.float32), np.full((S, S), 9.0, np.float32), np.zeros((S, S), np.int32)
    for n, (cx, cy, r, wide, turn) in enumerate(lumps):
        k = int((r * 2.1 * wide + 0.03) * S)
        jy, jx = (np.arange(int(cy * S) - k, int(cy * S) + k + 1) % S), (np.arange(int(cx * S) - k, int(cx * S) + k + 1) % S)
        box = np.ix_(jy, jx)
        dx, dy = (x[box] - cx + 0.5) % 1 - 0.5, (y[box] - cy + 0.5) % 1 - 0.5
        u, w = dx * math.cos(turn) + dy * math.sin(turn), dy * math.cos(turn) - dx * math.sin(turn)
        # a cut lump, squarer than an egg
        d = ((np.abs(u / wide) ** 2.7 + np.abs(w) ** 2.7) ** (1 / 2.7) - r).astype(np.float32)
        a, b, c = d1[box], d2[box], who[box]
        near = d < a
        d2[box] = np.where(near, a, np.minimum(b, d))
        d1[box], who[box] = np.where(near, d, a), np.where(near, n, c)
    edge = np.minimum((d2 - d1) / 2, 0.011 - d1)                    # how far in from the edge of its lump
    joint = 0.0048 + 0.0022 * warped(S, 15, 5)                       # and how far the lime was smeared over it
    N = len(lumps)
    per = lambda lo, hi: rnd.uniform(lo, hi, N).astype(np.float32)[who]
    at = rnd.integers(0, S, (N, 2))
    J, I = np.mgrid[0:S, 0:S]
    jj, ii = (J + at[who, 0]) % S, (I + at[who, 1]) % S
    brain, (cell, tone_), sponge = ringed(S, 13.5, 6), honeyed(S, 74, 7), ringed(S, 8.0, 8, 0.5)
    grit, fine = warped(S, 1.2, 9), warped(S, 0.7, 10)
    b = brain[jj, ii]
    groove = np.clip(0.5 - b * 0.9, 0, 1)                            # 1 in the bottom of a brain coral's furrow
    c = cell[jj, ii]
    cup = np.clip((0.62 - c) / 0.30, 0, 1)
    pores = np.clip((sponge[jj, ii] - 0.75) / 0.8, 0, 1)
    big = np.clip((warped(S, 5.5, 11)[jj, ii] - 1.75) / 0.6, 0, 1)   # holes that worms and mussels bored
    kind = rnd.choice(4, N, p=(0.34, 0.28, 0.30, 0.08))[who]
    deep = np.where(kind == 0, groove * 0.75, np.where(kind == 1, cup * 0.85, np.where(kind == 2, pores, pores * 0.2)))
    stone = np.clip((edge - joint) / 0.0035, 0, 1)
    stone = stone * stone * (3 - 2 * stone)
    worn = np.clip(0.62 + 0.45 * warped(S, 20, 12), 0.15, 1)          # in places three centuries of hands have rubbed it smooth
    deep = np.maximum(deep * worn, big) * stone
    slope = (x - np.array([l[0] for l in lumps], np.float32)[who] + 0.5) % 1 - 0.5, (y - np.array([l[1] for l in lumps], np.float32)[who] + 0.5) % 1 - 0.5
    rise = np.clip((edge - joint) / 0.016, 0, 1)
    h = stone * (0.0022 + 0.0085 * (1 - (1 - rise) ** 2) + per(-0.002, 0.004) + slope[0] * per(-0.05, 0.05) + slope[1] * per(-0.05, 0.05)) - deep * 0.0042
    lime = (1 - stone)
    h += lime * (0.0011 * warped(S, 9, 13) + 0.0004 * grit) + 0.00028 * fine + 0.0006 * warped(S, 3, 14)
    # colours: bone, sand, a little rose and grey; the lime is paler, with flecks of shell and of charcoal in it
    pal = np.array([[int(q[i:i + 2], 16) / 255 for i in (1, 3, 5)] for q in ('#eadcc0', '#e0cda8', '#d3c3a4', '#d8bf98', '#efe5cf', '#cfc4ae', '#dcb996')], np.float32)
    col = pal[rnd.choice(7, N, p=(0.24, 0.2, 0.14, 0.12, 0.14, 0.1, 0.06))][who] * per(0.9, 1.06)[..., None]
    col = col * (1 + 0.05 * warped(S, 18, 15) + 0.035 * warped(S, 4, 16) + 0.03 * fine)[..., None]
    col = col * (1 + np.where(kind == 1, (tone_[jj, ii] - 0.5) * 0.10, 0.0))[..., None]
    rust = np.clip(warped(S, 30, 17) - 0.9, 0, 1)[..., None] * 0.5
    col = col * (1 - rust) + col * np.array([1.02, 0.86, 0.66], np.float32) * rust
    putty = np.array([0.905, 0.855, 0.755], np.float32) * (1 + 0.035 * grit + 0.03 * warped(S, 11, 18))[..., None]
    shell = np.clip((warped(S, 1.7, 19) - 2.35) / 0.3, 0, 1)[..., None]
    soot = np.clip((warped(S, 1.4, 20) - 2.75) / 0.3, 0, 1)[..., None]
    putty = putty * (1 - shell) + np.array([0.985, 0.965, 0.92], np.float32) * shell
    putty = putty * (1 - soot * 0.6)
    c = col * stone[..., None] + putty * lime[..., None]
    # shade gathers in the holes, in the furrows and at the foot of every lump
    pit = np.clip(blur(h, 5) - h, 0, None)
    c = c * (1 - 0.62 * deep)[..., None] * (1 - np.clip(pit / 0.0030, 0, 1) * 0.34)[..., None]
    foot = np.exp(-((edge - joint) / 0.0028) ** 2)
    c = c * (1 - 0.20 * foot)[..., None]
    c = c * (0.665 / lum(c).mean())
    # limewashed long ago: what is left of it lies thin over everything, and keeps a wall quiet behind what hangs on it
    c = c * 0.72 + np.array([0.86, 0.80, 0.70], np.float32) * 0.28
    return np.clip(c, 0, 1), height_normal(h, S), np.clip(0.86 - 0.10 * worn * stone + 0.10 * deep, 0, 1), 5.0


def mat(src, size=1024):
    """Palm leaf, split and plaited three over three, its slant turned every dozen strips: ceilings, floors and fans."""
    S, n = size, 48
    grain, _, _ = scan(src, 'Wood092', S, flat=90, turn=True)
    g = lum(grain)
    g = g / blur(g, 9)
    rnd = np.random.default_rng(12)
    v = (np.arange(S, dtype=np.float32) + 0.5) / S * n
    x, y = np.meshgrid(v, v)
    x, y = x + 0.05 * warped(S, 24, 31), y + 0.05 * warped(S, 24, 32)
    i, j = np.floor(x).astype(int) % n, np.floor(y).astype(int) % n
    u, w = x - np.floor(x) - 0.5, y - np.floor(y) - 0.5
    fold = lambda a: np.where((a // 12) % 2 == 0, a % 12, 11 - a % 12)       # the slant runs one way, then back
    def over(ii, jj):
        """Whether the strip that lies crosswise is the upper one here."""
        return (fold(ii % n) + jj) % 6 < 3
    top = over(i, j)
    # how near the visible strip is to where it dives under: the cells before and after it along its own length
    la, lb = np.where(top, over(i - 1, j), ~over(i, j - 1)), np.where(top, over(i + 1, j), ~over(i, j + 1))
    along, across = np.where(top, u, w), np.where(top, w, u)
    dip = np.clip(1 - (along + 0.5) / 0.42, 0, 1) ** 2 * (~la) + np.clip(1 - (0.5 - along) / 0.42, 0, 1) ** 2 * (~lb)
    gap = np.clip((np.abs(across) - 0.435) / 0.045, 0, 1)
    h = (0.24 * (1 - (2 * across) ** 4) - 0.34 * dip) * (1 - gap) - 0.50 * gap
    # each strip is one leaf: its own colour, its own grain along it
    tones = np.array([[int(q[k:k + 2], 16) / 255 for k in (1, 3, 5)] for q in ('#d9bd84', '#cfae72', '#e2cb98', '#c49d62', '#bfa468', '#d4b98a', '#a98650')], np.float32)
    p = (0.24, 0.2, 0.18, 0.12, 0.12, 0.1, 0.04)
    ca, cb = tones[rnd.choice(7, n, p=p)] * rnd.uniform(0.92, 1.06, (n, 1)), tones[rnd.choice(7, n, p=p)] * rnd.uniform(0.92, 1.06, (n, 1))
    col = np.where(top[..., None], ca[j], cb[i]).astype(np.float32)
    oa, ob = rnd.integers(0, S, n), rnd.integers(0, S, n)
    J, I = np.mgrid[0:S, 0:S]
    fib = np.where(top, g[(oa[j] + (w * S / n * 2.6).astype(int)) % S, I], g[(ob[i] + (u * S / n * 2.6).astype(int)) % S, J])
    col = col * np.clip(1 + (fib - 1) * 1.3, 0.72, 1.25)[..., None] * (1 + 0.03 * warped(S, 40, 33))[..., None]
    col = col * (1 - 0.40 * np.clip(dip, 0, 1))[..., None] * (1 - 0.12 * (2 * np.abs(across)) ** 6)[..., None]
    col = col * (1 - gap[..., None]) + np.array([0.13, 0.095, 0.055], np.float32) * gap[..., None]
    h = h + (fib - 1) * 0.06
    return np.clip(col, 0, 1), height_normal(blur(h, 0.7), S / n) * 0.8, np.clip(0.56 + 0.2 * gap + 0.12 * dip + (1 - fib) * 0.4, 0, 1), 5.0


def gypsum(src, size=1024):
    """Carved gypsum: straps that cross into eight-pointed stars, cut proud of a ground of leaves that spread from the middle of every star."""
    S = size * 2
    v = ((np.arange(S, dtype=np.float32) + 0.5) / S - 0.5) * 2
    x, y = np.meshgrid(v, v)                                         # one octagon in the middle of a repeat two across
    q = math.sqrt(2) - 1                                              # half an edge of an octagon that is two across
    far = np.full((S, S), 9.0, np.float32)

    def line(a, b):
        """How far every place is from the nearest strap."""
        nonlocal far
        for ox in (-2, 0, 2):
            for oy in (-2, 0, 2):
                ax, ay, bx, by = a[0] + ox, a[1] + oy, b[0] + ox, b[1] + oy
                if max(min(abs(ax), abs(bx)), min(abs(ay), abs(by))) > 1.25:
                    continue
                dx, dy = bx - ax, by - ay
                t = np.clip(((x - ax) * dx + (y - ay) * dy) / (dx * dx + dy * dy), 0, 1)
                d = np.hypot(x - ax - t * dx, y - ay - t * dy).astype(np.float32)
                far = np.minimum(far, d)

    # from the middle of every edge two straps set off, each until it meets the one from the next edge
    lean = math.radians(64)
    for k in range(8):
        a0, a1 = k * math.pi / 4, (k + 1) * math.pi / 4
        m0, m1 = (math.cos(a0), math.sin(a0)), (math.cos(a1), math.sin(a1))
        # the ray from the middle of edge k toward edge k + 1, and its mirror image, meet on the line between them
        am = (a0 + a1) / 2
        way = a0 + math.pi - (math.pi / 2 - lean)
        d = (math.cos(way), math.sin(way))
        n = (-math.sin(am), math.cos(am))
        t = -(m0[0] * n[0] + m0[1] * n[1]) / (d[0] * n[0] + d[1] * n[1])
        p = (m0[0] + d[0] * t, m0[1] + d[1] * t)
        line(m0, p)
        line(m1, p)
    # and in the small squares between four octagons, turned an eighth
    for k in range(4):
        a0, a1 = (k + 0.5) * math.pi / 2, (k + 1.5) * math.pi / 2
        m0, m1 = (1 + q * math.cos(a0), 1 + q * math.sin(a0)), (1 + q * math.cos(a1), 1 + q * math.sin(a1))
        am = (a0 + a1) / 2
        way = a0 + math.pi - (math.pi / 2 - lean)
        d = (math.cos(way), math.sin(way))
        n = (-math.sin(am), math.cos(am))
        ux, uy = m0[0] - 1, m0[1] - 1
        t = -(ux * n[0] + uy * n[1]) / (d[0] * n[0] + d[1] * n[1])
        p = (m0[0] + d[0] * t, m0[1] + d[1] * t)
        line(m0, p)
        line(m1, p)
    W = 0.052                                                        # half a strap
    strap = np.clip((W - far) / 0.016, 0, 1)
    ridge = np.clip(1 - np.abs(far) / 0.010, 0, 1)                    # a fine line drawn down its middle

    def ring(cx, cy, n, r0, r1, wide, a0=0.0):
        """A ring of `n` leaves round a middle, each hollowed a little along its rib."""
        px, py = (x - cx + 1) % 2 - 1, (y - cy + 1) % 2 - 1
        r = np.hypot(px, py)
        a = (np.arctan2(py, px) - a0) * n / (2 * math.pi)
        off = np.abs((a - np.round(a)) * 2 * math.pi / n * r)
        t = np.clip((r - r0) / (r1 - r0), 0, 1)
        w = np.maximum(wide * np.clip(np.sin(math.pi * t ** 0.72), 0, 1) ** 0.75, 1e-4)
        u = off / w
        body = np.sqrt(np.clip(1 - u * u, 0, 1)) * (t > 0) * (t < 1)
        return body * np.clip(w / 0.02, 0, 1) - 0.34 * np.clip(1 - off / 0.009, 0, 1) * (t > 0.12) * (t < 0.80) * (w > 0.018)

    clear = np.clip((far - W - 0.012) / 0.022, 0, 1)                  # nothing touches the straps
    r, r2 = np.hypot(x, y), np.hypot((x + 2) % 2 - 1, (y + 2) % 2 - 1)
    main = r2 > 0.46
    q8 = math.pi / 8
    leaves = np.maximum.reduce([
        0.80 * ring(0, 0, 8, 0.10, 0.36, 0.060), 0.52 * ring(0, 0, 8, 0.16, 0.44, 0.046, q8),
        0.62 * ring(0, 0, 16, 0.40, 0.66, 0.050, q8 / 2) * main, 0.55 * ring(0, 0, 24, 0.66, 0.98, 0.052) * main,
        0.72 * ring(1, 1, 8, 0.055, 0.215, 0.040), 0.50 * ring(1, 1, 8, 0.225, 0.42, 0.050, q8) * ~main]) * clear
    knob = np.maximum(np.sqrt(np.clip(1 - (r / 0.088) ** 2, 0, 1)), 0.8 * np.sqrt(np.clip(1 - (r2 / 0.046) ** 2, 0, 1)))
    h = np.maximum.reduce([strap - ridge * 0.20, leaves, knob])
    h = blur(h.astype(np.float32), 2.0)
    small = lambda a: np.asarray(Image.fromarray(a.astype(np.float32)).resize((size, size), Image.BOX))
    chips = warped(size, 1.6, 41)
    h = small(h) + 0.012 * warped(size, 5, 42) - 0.10 * np.clip(chips - 2.6, 0, 1)
    open_ = np.clip(1 - (blur(h, 9) - h) * 0.85, 0.0, 1.12)            # how much of the room each place can see
    c = 0.80 * open_ * (0.86 + 0.14 * np.clip(h, 0, 1)) * (1 + 0.02 * warped(size, 30, 43) + 0.012 * warped(size, 2, 44))
    c = c * (0.80 / c.mean())
    warm = np.stack([np.ones_like(c), 0.985 - 0.03 * (1 - open_), 0.955 - 0.07 * (1 - open_)], -1)
    return np.clip(c[..., None] * warm, 0, 1), height_normal(h, size * 0.022), np.clip(0.72 + 0.12 * (1 - h), 0, 1), 2.4


def tatami(src, size=1024):
    """Woven rush, as laid on a tatami mat a few summers old: the straw has turned from green to pale gold, each stalk on its own.
    Its ridges run across the picture, so `u` is the long way of a mat."""
    c, n, r = scan(src, 'Tatami001', size, flat=70, normal=1.0)
    y = lum(c)
    y = y / y.mean()
    # each stalk's own colour, held along it for a few ridges
    rnd = np.random.default_rng(23)
    k = size // 2
    stalks = np.repeat(blur(rnd.random((size, k)).astype(np.float32), 0.6), 2, 1)
    stalks = np.asarray(Image.fromarray(stalks).resize((size, max(1, size // 40)), Image.BOX).resize((size, size), Image.BICUBIC))
    t = np.clip((stalks - stalks.mean()) / max(stalks.std(), 1e-6) * 0.5, -1, 1)[..., None]
    gold, green, brown = (np.array(v, np.float32) for v in ((0.735, 0.655, 0.430), (0.640, 0.645, 0.420), (0.700, 0.560, 0.350)))
    hue = gold + (green - gold) * np.clip(-t, 0, 1) * 0.55 + (brown - gold) * np.clip(t, 0, 1) * 0.45
    out = np.clip(hue * (y ** 1.35)[..., None] * (1 + 0.02 * warped(size, 60, 24))[..., None], 0, 1)
    return out, n * 1.0, np.clip(0.52 + (r - r.mean()) * 0.7, 0, 1), 2.56


def brick(src, size=1024):
    """Old hand-made bricks laid in lime: no two of one red, and here and there the burnt end of one."""
    c, n, r = scan(src, 'Bricks101', size, flat=120, normal=1.0)
    y = lum(c)[..., None]
    c = np.clip(y + (c - y) * 1.10, 0, 1)
    c = c * (0.47 / lum(c).mean())
    return np.clip(c, 0, 1), n * 1.15, np.clip(0.80 + (r - r.mean()) * 0.6, 0, 1), 3.84


def wave(src):
    """White marble whose grey runs through it in long waves: slabs of it laid open like a book make mountains or surf."""
    c, n, r = scan(src, 'Onyx015', 1024, flat=260)
    g = lum(c)[..., None]
    c = g + (c - g) * 0.70
    c = c / lum(c).mean() * 0.70
    c = np.clip(0.835 + (c - 0.70) * 1.35, 0, 1)
    deep = np.clip((0.78 - lum(c)) / 0.3, 0, 1)[..., None]                    # a breath of ochre where the grey is deepest
    c = c * (1 - deep * np.array([0.0, 0.035, 0.10], np.float32)) * np.array([1.0, 0.988, 0.965], np.float32)
    return np.clip(c, 0, 0.98), n * 0.06, 0.10 + 0.10 * r, 7.0


def travertine(src):
    """Travertine sawn along its beds, honed and filled: taupe, with paler and darker beds."""
    c, n, r = scan(src, 'Travertine004', 1024, flat=240)
    g = lum(c)[..., None]
    c = g + (c - g) * 0.82
    c = np.clip(c * (0.56 / lum(c).mean()), 0, 1)
    return c, n * 0.30, np.clip(0.30 + (r - r.mean()) * 0.5, 0.12, 1), 6.0


def moss(src, size=1024):
    """Garden moss, deep and springing, with a little sun in its tips."""
    c, n, r = scan(src, 'Moss003', size, flat=110, normal=1.0)
    y = lum(c)
    y = y / y.mean()
    low, high = np.array((0.200, 0.262, 0.085), np.float32), np.array((0.640, 0.690, 0.290), np.float32)
    t = np.clip(0.36 * y ** 1.25, 0, 1)[..., None]
    own = c / np.maximum(lum(c)[..., None], 1e-3)                              # what is left of the scan's own hues
    out = (low * (1 - t) + high * t) * (0.55 + 0.45 * own / own.reshape(-1, 3).mean(0)) * (0.62 + 0.38 * y[..., None])
    return np.clip(out, 0, 1), n * 1.1, np.clip(0.95 + 0 * r, 0, 1), 4.2


def gravel(src, size=1024):
    """White granite grit raked into even furrows that run along the picture, as before a temple."""
    c, n, r = scan(src, 'Gravel023', size, flat=70, normal=0.8)
    v = (np.arange(size, dtype=np.float32) + 0.5) / size * 6                   # six furrows a repeat
    p = np.mod(v[:, None] + 0.05 * warped(size, 40, 71), 1.0) * 2 - 1          # -1 and 1 on the crests, 0 in the bed between them
    h = np.abs(p) ** 0.8
    y = lum(c)
    c = np.clip(0.80 + (c - y.mean()) * 1.15, 0, 1) * np.array((1.0, 0.985, 0.955), np.float32)
    c = c * (0.80 + 0.24 * h)[..., None]
    n = np.stack([n[..., 0], np.clip(n[..., 1] + 0.42 * np.tanh(p * 5) * np.clip((1 - np.abs(p)) * 9, 0, 1), -0.9, 0.9)], -1)
    return np.clip(c, 0, 1), n, np.clip(0.9 + 0 * r, 0, 1), 2.6


MADE = {'walnut': walnut, 'marble': marble, 'leather': leather, 'cloth': cloth, 'silk': silk, 'pale': pale, 'plaster': plaster, 'sheesh': sheesh, 'timber': timber, 'glaze': glaze, 'coral': coral, 'mat': mat, 'gypsum': gypsum, 'tatami': tatami, 'brick': brick, 'wave': wave, 'travertine': travertine, 'moss': moss, 'gravel': gravel}


def main(src, out, names):
    os.makedirs(out, exist_ok=True)
    book = os.path.join(out, 'scans.json')
    info = json.load(open(book)) if os.path.exists(book) else {}
    for name in names or MADE:
        c, n, r, units = MADE[name](src)
        rgb = lambda v: Image.fromarray((v * 255 + 0.5).astype(np.uint8))
        rgb(c).save(os.path.join(out, name + '.webp'), 'WEBP', quality=78, method=6)
        # Fine noise all over packs badly and is never seen that close: those keep their relief at half size.
        w = 512 if name in ('leather', 'cloth', 'silk', 'plaster', 'coral', 'mat', 'tatami', 'brick', 'moss', 'gravel') else 1024
        d = [rgb(np.clip(v, 0, 1)).resize((w, w), Image.LANCZOS) for v in (n[..., 0] * 0.5 + 0.5, n[..., 1] * 0.5 + 0.5, r)]
        Image.fromarray(np.concatenate([np.asarray(v) for v in d], 0)).save(os.path.join(out, name + '-d.webp'), 'WEBP', quality=68 if name == 'sheesh' else 80, method=6)
        mean = enc(lin(c).reshape(-1, 3).mean(0))
        info[name] = {'units': units, 'mean': '#%02x%02x%02x' % tuple(int(v * 255 + 0.5) for v in mean), 'rough': round(float(r.mean()), 3)}
        print(name, info[name], *(os.path.getsize(os.path.join(out, name + s)) // 1024 for s in ('.webp', '-d.webp')), 'KB')
    with open(book, 'w') as f:
        json.dump(info, f, indent=1)


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2], sys.argv[3:])
