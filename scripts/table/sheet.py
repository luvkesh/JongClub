"""The drawing kit for the tables' ornament, on top of the one the tiles are drawn with (scripts/tiles/kit.py).

One unit is a hundredth of a world unit, so a tile is 30 wide. A piece is drawn four times as large as it is
kept, then turned into a map of distances to the nearest edge, and a second map of whose ink is nearest. The game
works the edge, its slope and its light out of those at any size (src/render/tableOrnament.ts).
"""
import math
import os
import sys

import numpy as np
from PIL import Image
from scipy import ndimage as nd

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../tiles'))
from kit import Plate, circle, leaf, polar, ribbon, rot, rrect, spline  # noqa: E402,F401

TEXEL = 5.12  # texels a unit: 512 for a world unit, four times what the cloth had
OVER = 4
K = TEXEL * OVER
RANGE = 8.0  # texels either side of an edge that the map can hold
GAP = 5  # drawing pixels always left between two inks
# Pressed into the cloth (or cut into the frame), metal thread, and two colours. Where a corner has the last ink,
# the pattern of the field runs on.
TONE, GOLD, THIRD, FOURTH, OPEN = INKS = ('ink', 'red', 'green', 'blue', 'open')


class Cloth(Plate):
    """A piece `w` by `h` units. A side it wraps round takes in again what passes the other end."""

    def __init__(self, w, h, wrap_x=False, wrap_y=False):
        self.w, self.h = w, h
        self.wrap_x, self.wrap_y = wrap_x, wrap_y
        self.size = (round(w * K), round(h * K))
        self.im = {i: Image.new('L', self.size, 0) for i in INKS}

    def _spots(self, pts, m):
        xs, ys = [p[0] for p in pts], [p[1] for p in pts]
        x0, x1, y0, y1 = min(xs) - m, max(xs) + m, min(ys) - m, max(ys) + m
        for oy in (0, -self.h, self.h) if self.wrap_y else (0,):
            for ox in (0, -self.w, self.w) if self.wrap_x else (0,):
                if x1 + ox >= 0 and x0 + ox <= self.w and y1 + oy >= 0 and y0 + oy <= self.h:
                    yield ox, oy

    def _poly(self, im, pts, v):
        from PIL import ImageDraw

        for ox, oy in self._spots(pts, 0):
            ImageDraw.Draw(im).polygon([((x + ox) * K, (y + oy) * K) for x, y in pts], fill=v)

    def _path(self, im, pts, w, v, closed=False):
        from PIL import ImageDraw

        r = w * K / 2
        for ox, oy in self._spots(pts, w):
            q = [((x + ox) * K, (y + oy) * K) for x, y in pts]
            d = ImageDraw.Draw(im)
            d.line(q + q[:2] if closed else q, fill=v, width=max(1, round(w * K)), joint='curve')
            for x, y in () if closed else (q[0], q[-1]):
                d.ellipse([x - r, y - r, x + r, y + r], fill=v)

    def masks(self):
        return {i: np.asarray(im) > 127 for i, im in self.im.items() if im.getbbox()}


def line(P, ink, pts, w, closed=False):
    """A line of even width that may cross itself."""
    q = [p for i, p in enumerate(pts) if i == 0 or math.dist(p, pts[i - 1]) > 0.02]
    ink = getattr(P, 'to', {}).get(ink, ink)
    for i, im in P.im.items():
        P._path(im, q, w, 255 if i == ink else 0, closed)


def dashes(P, ink, a, b, w, on, off):
    """Stitches from a to b."""
    n = max(1, round(math.dist(a, b) / (on + off)))
    k = on / (on + off)
    for i in range(n):
        t0, t1 = (i + (1 - k) / 2) / n, (i + (1 + k) / 2) / n
        line(P, ink, [(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t) for t in (t0, t1)], w)


def star(c, r, inner, n, a0=0.0):
    """A star of n points, its first at `a0` degrees."""
    return [polar(c, r if i % 2 == 0 else r * inner, a0 + 180 * i / n) for i in range(2 * n)]


def ngon(c, r, n, a0=0.0):
    return [polar(c, r, a0 + 360 * i / n) for i in range(n)]


def shrink(a, k):
    h, w = a.shape
    return a[: h // k * k, : w // k * k].reshape(h // k, k, w // k, k).mean((1, 3))


def maps(P):
    """What is kept of a piece: the distances to the nearest edge, and the nearest ink's number."""
    ms = P.masks()
    keys = [i for i in INKS if i in ms]
    # Two inks never touch: the later one steps back.
    for a in range(len(keys)):
        for b in range(a + 1, len(keys)):
            ms[keys[b]] = ms[keys[b]] & (nd.distance_transform_edt(~ms[keys[a]]) >= GAP)
    pad = round(RANGE * OVER * 1.5)
    mode = lambda m: np.pad(np.pad(m, ((0, 0), (pad, pad)), 'wrap' if P.wrap_x else 'edge'), ((pad, pad), (0, 0)), 'wrap' if P.wrap_y else 'edge')
    union = np.zeros(P.size[::-1], bool)
    for m in ms.values():
        union |= m
    union = mode(union)
    if not union.any():
        n = (round(P.h * TEXEL), round(P.w * TEXEL))
        return np.zeros(n, np.uint8), np.zeros(n, np.uint8)
    d = np.where(union, nd.distance_transform_edt(union) - 0.5, 0.5 - nd.distance_transform_edt(~union))
    d = shrink(d[pad:-pad, pad:-pad], OVER) / OVER
    sdf = np.clip((d + RANGE) / (2 * RANGE) * 255 + 0.5, 0, 255).astype(np.uint8)
    best = ids = None
    for n, ink in enumerate(INKS):
        if ink not in ms or not ms[ink].any():
            continue
        q = shrink(nd.distance_transform_edt(~mode(ms[ink]))[pad:-pad, pad:-pad], OVER)
        if best is None:
            best, ids = q, np.full(q.shape, n, np.uint8)
        else:
            ids = np.where(q < best, n, ids).astype(np.uint8)
            best = np.minimum(best, q)
    return sdf, ids
