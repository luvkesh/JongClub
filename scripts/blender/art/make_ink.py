"""Ink-wash landscapes for the club's picture frames: misted ranges on old silk. python make_ink.py"""
import numpy as np
from PIL import Image, ImageFilter
import os

def ridge(rng, w, base, amp, rough):
    x = np.linspace(0, 1, w)
    y = np.zeros(w)
    for o in range(1, 8):
        f = 2 ** o * rough
        y += np.sin(x * f * 2 * np.pi + rng.uniform(0, 7)) * amp / (1.7 ** o) * rng.uniform(0.5, 1.2)
    return base + y

def paint(seed, path, w=1400, h=960):
    rng = np.random.default_rng(seed)
    silk = np.array([196, 168, 118], float)
    img = np.ones((h, w, 3)) * silk
    yy = np.arange(h)[:, None] / h
    img *= (0.86 + 0.2 * (1 - yy))[..., None] if False else (0.88 + 0.16 * (1 - yy))[:, :, None]
    # weave
    img += rng.normal(0, 3.0, (h, w, 1))
    ink = np.array([38, 30, 24], float)
    layers = 6
    for i in range(layers):
        t = i / (layers - 1)
        base = 0.34 + 0.11 * i
        amp = 0.2 - 0.02 * i
        r = ridge(rng, w, base, amp, 0.55 + 0.25 * i)
        if i < 3:   # a few sharp peaks in the far ranges
            for _ in range(2):
                c = rng.uniform(0.15, 0.85) * w
                r -= 0.16 * (1 - t) * np.exp(-((np.arange(w) - c) / (w * rng.uniform(0.03, 0.07))) ** 2)
        mask = (yy > r[None, :]).astype(float)
        depth = np.clip((yy - r[None, :]) / 0.22, 0, 1)
        strength = (0.16 + 0.5 * t) * (1 - 0.85 * depth)       # dark at the crest, dissolving into mist
        a = (mask * strength)[..., None]
        img = img * (1 - a) + ink * a
    # a pale sun and a red seal
    cy, cx = int(h * 0.2), int(w * (0.72 if seed % 2 else 0.25))
    d = np.hypot(np.arange(h)[:, None] - cy, np.arange(w)[None, :] - cx)
    img += (np.clip(1 - d / 46, 0, 1) ** 0.5)[..., None] * np.array([40, 8, -20])
    sx, sy = int(w * (0.08 if seed % 2 else 0.88)), int(h * 0.74)
    img[sy:sy + 58, sx:sx + 50] = img[sy:sy + 58, sx:sx + 50] * 0.25 + np.array([150, 30, 22]) * 0.75
    im = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.8))
    im.save(path)

here = os.path.dirname(os.path.abspath(__file__))
paint(3, os.path.join(here, 'ink-landscape-a.png'))
paint(8, os.path.join(here, 'ink-landscape-b.png'))
