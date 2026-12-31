"""Develops a scene: light (render.py's EXR) to a picture.

    python finish.py IN.exr OUT.(webp|jpg|png) [ev=0] [sat=1.12] [glow=0.05] [look=agx|neutral] [toe=0] [warm=0] [bg=#rrggbb] [w=...] [q=86]
"""
import sys

import numpy as np
from PIL import Image


def load(path):
    import bpy
    im = bpy.data.images.load(path)
    im.colorspace_settings.name = 'Non-Color'
    w, h = im.size
    a = np.empty(w * h * 4, np.float32)
    im.pixels.foreach_get(a)
    bpy.data.images.remove(im)
    return a.reshape(h, w, 4)[::-1].copy()


def agx(c, punch=1.18, sat=1.0, black=0.0):
    """AgX, as three.js and Blender have it, with a little more punch: highlights roll off and keep their hue."""
    M = np.array([[0.856627153315983, 0.0951212405381588, 0.0482516061458583], [0.137318972929847, 0.761241990602591, 0.101439036467562],
                  [0.11189821299995, 0.0767994186031903, 0.811302368396859]], np.float32)
    I = np.array([[1.1271005818144368, -0.11060664309660323, -0.016493938717834573], [-0.1413297634984383, 1.157823702216272, -0.016493938717834257],
                  [-0.14132976349843826, -0.11060664309660294, 1.2519364065950405]], np.float32)
    R = np.array([[0.6274, 0.3293, 0.0433], [0.0691, 0.9195, 0.0113], [0.0164, 0.0880, 0.8956]], np.float32)      # sRGB to Rec. 2020
    B = np.array([[1.6605, -0.5876, -0.0728], [-0.1246, 1.1329, -0.0083], [-0.0182, -0.1006, 1.1187]], np.float32)
    x = np.maximum(c @ R.T @ M.T, 1e-10)
    x = np.clip((np.log2(x) + 12.47393) / (4.026069 + 12.47393), 0, 1)
    x2 = x * x
    x4 = x2 * x2
    y = 15.5 * x4 * x2 - 40.14 * x4 * x + 31.96 * x4 - 6.868 * x2 * x + 0.4298 * x2 + 0.1191 * x - 0.00232
    y = np.maximum(y, 0) ** punch
    l = (y @ np.array([0.2126, 0.7152, 0.0722], np.float32))[..., None]
    y = l + (y - l) * sat
    y = np.maximum(y @ I.T, 0) ** 2.2
    return np.clip(y @ B.T, 0, 1)


def neutral(c, start=0.8 - 0.04, desat=0.15, sat=1.0):
    """The Khronos neutral curve, made for goods in a shop window: colours come out as they are, whites stay white, and
    only what is brighter than paper is eased in."""
    x = np.min(c, -1, keepdims=True)
    off = np.where(x < 0.08, x - 6.25 * x * x, 0.04)
    c = c - off
    peak = np.max(c, -1, keepdims=True)
    d = 1.0 - start
    new = 1.0 - d * d / (peak + d - start)
    with np.errstate(divide='ignore', invalid='ignore'):
        hi = c * (new / np.maximum(peak, 1e-6))
        g = 1.0 - 1.0 / (desat * (peak - new) + 1.0)
        hi = hi * (1 - g) + new * g
    y = np.where(peak < start, c, hi)
    if sat != 1.0:
        l = (y @ np.array([0.2126, 0.7152, 0.0722], np.float32))[..., None]
        y = l + (y - l) * sat
    return np.clip(y, 0, 1)


def enc(x):
    return np.where(x <= 0.0031308, x * 12.92, 1.055 * np.power(np.maximum(x, 1e-9), 1 / 2.4) - 0.055)


def blur(a, r):
    """A wide soft blur, done small."""
    h, w = a.shape[:2]
    k = max(1, int(r / 3))
    s = Image.BOX
    out = []
    for c in range(a.shape[2]):
        im = Image.fromarray(a[..., c]).resize((max(8, w // k), max(8, h // k)), s)
        b = np.asarray(im, np.float32)
        q = r / k
        n = int(q * 3) | 1
        g = np.exp(-0.5 * ((np.arange(n) - n // 2) / max(q, 1e-3)) ** 2)
        g /= g.sum()
        p = n // 2
        b = np.apply_along_axis(lambda v: np.convolve(np.pad(v, p, 'edge'), g, 'valid'), 0, b)
        b = np.apply_along_axis(lambda v: np.convolve(np.pad(v, p, 'edge'), g, 'valid'), 1, b)
        out.append(np.asarray(Image.fromarray(b.astype(np.float32)).resize((w, h), Image.BICUBIC)))
    return np.stack(out, -1)


def develop(a, ev=0.0, sat=1.12, glow=0.05, punch=1.18, warm=0.0, look='agx', toe=0.0):
    al = np.clip(a[..., 3:4], 0, 1)
    c = np.maximum(a[..., :3], 0) * 2 ** ev
    if warm:
        c = c * np.array([1 + warm, 1, 1 - warm], np.float32)
    if glow:
        # What a lens spreads round lamps and gold.
        b = np.minimum(c, 12)
        w = c.shape[1]
        c = c * (1 - glow) + (blur(b, w * 0.006) * 0.5 + blur(b, w * 0.022) * 0.32 + blur(b, w * 0.07) * 0.18) * glow
    c = c / np.maximum(al, 1e-3) if al.min() < 1 else c
    if look == 'neutral':
        if toe:                                          # deepens the shadows and leaves their colour alone
            l = np.maximum(c @ np.array([0.2126, 0.7152, 0.0722], np.float32), 0)[..., None]
            c = c * ((l + toe * 0.12) / (l + toe))
        y = neutral(c, sat=sat)
    else:
        y = agx(c, punch, sat)
    return np.concatenate([enc(y), al], -1)


def main(src, out, **o):
    f = lambda k, d: float(o.get(k, d))
    a = load(src)
    im = develop(a, f('ev', 0), f('sat', 1.12), f('glow', 0.05), f('punch', 1.18), f('warm', 0), o.get('look', 'agx'), f('toe', 0))
    if 'bg' in o:
        h = o['bg'].lstrip('#')
        bg = np.array([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)], np.float32)
        im = np.concatenate([im[..., :3] * im[..., 3:4] + bg * (1 - im[..., 3:4]), np.ones_like(im[..., 3:4])], -1)
    x = Image.fromarray((np.clip(im, 0, 1) * 255 + 0.5).astype(np.uint8), 'RGBA')
    if 'w' in o:
        w = int(o['w'])
        x = x.resize((w, round(x.height * w / x.width)), Image.LANCZOS)
    if out.endswith('.jpg') or np.asarray(x)[..., 3].min() == 255:
        x = x.convert('RGB')
    if out.endswith('.png'):
        x.save(out)
    else:
        x.save(out, quality=int(f('q', 86)), **({'method': 6} if out.endswith('.webp') else {'progressive': True, 'optimize': True}))


if __name__ == '__main__':
    a = sys.argv[1:]
    main(a[0], a[1], **dict(v.split('=', 1) for v in a[2:]))
