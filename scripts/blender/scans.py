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


MADE = {'walnut': walnut, 'marble': marble, 'leather': leather, 'cloth': cloth, 'silk': silk}


def main(src, out, names):
    os.makedirs(out, exist_ok=True)
    book = os.path.join(out, 'scans.json')
    info = json.load(open(book)) if os.path.exists(book) else {}
    for name in names or MADE:
        c, n, r, units = MADE[name](src)
        rgb = lambda v: Image.fromarray((v * 255 + 0.5).astype(np.uint8))
        rgb(c).save(os.path.join(out, name + '.webp'), 'WEBP', quality=78, method=6)
        # Fine noise all over packs badly and is never seen that close: those keep their relief at half size.
        w = 512 if name in ('leather', 'cloth', 'silk') else 1024
        d = [rgb(np.clip(v, 0, 1)).resize((w, w), Image.LANCZOS) for v in (n[..., 0] * 0.5 + 0.5, n[..., 1] * 0.5 + 0.5, r)]
        Image.fromarray(np.concatenate([np.asarray(v) for v in d], 0)).save(os.path.join(out, name + '-d.webp'), 'WEBP', quality=80, method=6)
        mean = enc(lin(c).reshape(-1, 3).mean(0))
        info[name] = {'units': units, 'mean': '#%02x%02x%02x' % tuple(int(v * 255 + 0.5) for v in mean), 'rough': round(float(r.mean()), 3)}
        print(name, info[name], *(os.path.getsize(os.path.join(out, name + s)) // 1024 for s in ('.webp', '-d.webp')), 'KB')
    with open(book, 'w') as f:
        json.dump(info, f, indent=1)


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2], sys.argv[3:])
