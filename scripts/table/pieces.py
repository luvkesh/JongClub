"""Draws what is cut into the small pieces on the table: the wind disc, the count chips, the wall's tokens and the coins.

One sheet of four squares serves every table (ornament.py packs it as tables/pieces). src/render/pieces.ts reads it;
its numbers must agree with CELLS and STRIPS here.
"""
import math
import os
import sys

import numpy as np
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fields as F  # noqa: E402
from bands import Through, l_key  # noqa: E402
from sheet import FOURTH, GOLD, K, THIRD, TONE, Cloth, circle, leaf, line, ngon, polar, spline  # noqa: E402

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../tiles'))
from kit import letter  # noqa: E402

# Square 0: the strips of the wind disc, each a quarter turn long with a seat at either end, and the face of a riichi
# stick: where each starts from the top, how long and how deep it is, in texels.
STRIPS = {'track': (0, 326, 124), 'rim': (128, 454, 38), 'stick': (176, 461, 38)}
# How many cells lie along a side of the other squares: the round's winds, letters and numbers, coins.
CELLS = (2, 4, 2)


def glyph(P, ink, ch, c, tall, wide, font, bold=0.0, narrow=1.0):
    """A letter centred on c, as tall as `tall` or less where it would pass `wide`."""
    im = letter(ch, font)
    k = min(tall * K / im.height, wide * K / (im.width * narrow))
    im = im.resize((round(im.width * k * narrow), round(im.height * k)), Image.LANCZOS)
    if bold:
        from scipy import ndimage as nd

        pad = math.ceil(bold * K) + 2
        a = np.pad(np.asarray(im) > 127, pad)
        im = Image.fromarray(((nd.distance_transform_edt(~a) <= bold * K) * 255).astype(np.uint8))
    P.im[ink].paste(255, (round(c[0] * K - im.width / 2), round(c[1] * K - im.height / 2)), im)


def track():
    """Between two of the disc's winds: a lotus that opens outward on a pair of clouds. y runs away from the middle."""
    _, w, h = STRIPS['track']
    W, H = w / 5.12, h / 5.12
    P = Cloth(W, H)
    c = W / 2
    for f in (1, -1):
        R = Through(P, (lambda p: p) if f > 0 else (lambda p: (W - p[0], p[1])))
        # The cloud that runs from under the lotus to the wind beside it.
        R.stroke(TONE, spline([(c + 2.0, 6.2), (c + 7.0, 4.6), (c + 11.5, 6.6), (c + 13.6, 10.6), (c + 11.4, 13.6), (c + 8.6, 12.4), (c + 9.2, 9.8), (c + 11.0, 10.4)]), [0.8, 1.15, 1.2, 1.1, 0.95, 0.75])
        R.stroke(TONE, spline([(c + 12.6, 14.4), (c + 14.6, 17.6), (c + 12.6, 20.4), (c + 9.6, 19.6), (c + 9.8, 17.0), (c + 11.6, 17.4)]), [0.7, 1.05, 1.1, 0.95, 0.7])
        R.fill(TONE, circle(c + 15.4, 13.4, 0.75))
        R.fill(TONE, circle(c + 6.4, 21.4, 0.7))
        R.fill(TONE, circle(c + 14.6, 3.6, 0.7))
    for a, L, wide, ink in ((90, 13.2, 4.6, GOLD), (62, 12.6, 4.2, GOLD), (118, 12.6, 4.2, GOLD), (34, 11.0, 3.8, GOLD), (146, 11.0, 3.8, GOLD)):
        o = (c, 6.4)
        q = leaf(polar(o, 0.6, a), polar(o, L, a), wide, 0, 0.58)
        P.fill(TONE, q, rim=0.7)
        P.fill(THIRD, leaf(polar(o, 2.2, a), polar(o, L - 1.8, a), wide - 1.7, 0, 0.58))
    P.fill(TONE, circle(c, 5.6, 2.4, ry=1.5), rim=0.7)
    return P


def rim():
    """The flat of the disc's outer ring: a running key, and a line round each of the lamps at its ends."""
    _, w, h = STRIPS['rim']
    W, H = w / 5.12, h / 5.12
    P = Cloth(W, H)
    lamp = 26.0
    l_key(P, lamp + 3.2, W - lamp - 3.2, H / 2, H * 1.18, TONE)
    for end in (0, W):
        s = 1 if end == 0 else -1
        r = H / 2 - 0.75
        o = end + s * (lamp - r)
        arc = [(o + s * r * math.sin(t), H / 2 - r * math.cos(t)) for t in np.linspace(0, math.pi, 24)]
        line(P, TONE, [(end - s * 2, H / 2 - r), *arc, (end - s * 2, H / 2 + r)], 0.62)
    return P


def stick():
    """One round pit in the middle, and a fine line of gold near each end."""
    _, w, h = STRIPS['stick']
    W, H = w / 5.12, h / 5.12
    P = Cloth(W, H)
    P.fill(FOURTH, circle(W / 2, H / 2, 2.25))
    for x in (5.0, W - 5.0):
        line(P, GOLD, [(x, 1.6), (x, H - 1.6)], 0.5)
    return P


def wind(ch):
    P = Cloth(50, 50)
    glyph(P, GOLD, ch, (25, 25), 34.5, 35.5, 'brush', 0.28)
    return P


def small(ch):
    P = Cloth(25, 25)
    if ch == '^':
        P.fill(GOLD, spline([(12.5, 4.6), (19.4, 15.8), (18.6, 17.6), (12.5, 14.6), (6.4, 17.6), (5.6, 15.8)], closed=True, n=3))
    elif ch.isdigit():
        glyph(P, GOLD, ch, (12.5, 12.5), 14.5, 13.0, 'cinzel800', 0.16)
    else:
        glyph(P, GOLD, ch, (12.5, 12.5), 13.2, 17.4, 'cinzel800', 0.1, 0.9 if ch == 'W' else 1.0)
    return P


def ring(P, ink, r, w):
    line(P, ink, circle(25, 25, r), w, True)


def coin_front():
    """Where the live wall begins: a lotus seen from above, its heart a stone."""
    P = Cloth(50, 50)
    c = (25, 25)
    ring(P, GOLD, 21.6, 1.1)
    for a in range(0, 360, 45):
        P.fill(GOLD, leaf(polar(c, 8.5, a + 22.5), polar(c, 20.2, a + 22.5), 6.6, 0, 0.66), rim=0.6)
    for a in range(0, 360, 45):
        P.fill(GOLD, leaf(polar(c, 7.0, a), polar(c, 17.6, a), 7.4, 0, 0.6), rim=0.8)
        P.ridge([polar(c, 11.4, a), polar(c, 15.6, a)], 0.7)
    P.cut(circle(25, 25, 9.2))
    return P


def coin_back():
    """Where the wall ends: an old coin with a square hole and four clouds."""
    P = Cloth(50, 50)
    c = (25, 25)
    ring(P, GOLD, 21.6, 1.1)
    P.fill(THIRD, ngon(c, 5.8, 4, 45))
    line(P, GOLD, ngon(c, 7.8, 4, 45), 1.5, True)
    for d in (0, 90, 180, 270):
        a = math.radians(d)
        F.ruyi(P, GOLD, 25 + 10.6 * math.sin(a), 25 - 10.6 * math.cos(a), 8.9, d, 1.0)
    return P


def coin_part():
    """The marked part of the wall: plum blossom in gold, let into bone."""
    P = Cloth(50, 50)
    c = (25, 25)
    ring(P, GOLD, 21.4, 0.9)
    for a in range(-90, 270, 72):
        P.fill(GOLD, circle(*polar(c, 9.6, a), 6.3), rim=0.9)
    P.cut(circle(25, 25, 5.4))
    P.fill(FOURTH, circle(25, 25, 2.4))
    for a in range(-90, 270, 36):
        line(P, GOLD, [polar(c, 3.9, a), polar(c, 8.2, a)], 0.7)
        P.fill(GOLD, circle(*polar(c, 9.0, a), 0.85), rim=0.5)
    return P


def coin_purse():
    """A coin of the purse: a square hole, and the wish for riches round it."""
    P = Cloth(50, 50)
    c = (25, 25)
    ring(P, GOLD, 22.4, 1.6)
    P.fill(THIRD, ngon(c, 5.6, 4, 45))
    line(P, GOLD, ngon(c, 7.6, 4, 45), 1.5, True)
    for ch, d in (('招', -90), ('財', 90), ('進', 0), ('寶', 180)):
        glyph(P, GOLD, ch, polar(c, 13.9, d), 12.0, 12.0, 'kai700', 0.1)
    return P


def squares():
    """Every drawing with its place: square, column and row in texels."""
    yield 0, 0, STRIPS['track'][0], track()
    yield 0, 0, STRIPS['rim'][0], rim()
    yield 0, 0, STRIPS['stick'][0], stick()
    for i, ch in enumerate('東南西北'):
        yield 1, 256 * (i % 2), 256 * (i // 2), wind(ch)
    for i, ch in enumerate('ESWN23456789^'):
        yield 2, 128 * (i % 4), 128 * (i // 4), small(ch)
    for i, coin in enumerate((coin_front, coin_back, coin_part, coin_purse)):
        yield 3, 256 * (i % 2), 256 * (i // 2), coin()
