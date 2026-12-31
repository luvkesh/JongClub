"""Turns the full-size renders into the pictures the page loads (website/scenes/*.webp, website/assets/feat and club).
    python publish.py RENDERS_DIR [scene ...]
Each scene is layers: the room behind (out of focus, so a small file is enough), then everything on the table with a
window where the screen is, then a plum branch of its own that can sway. How each is developed is written here."""
import os
import sys

import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter

from finish import develop, load

HERE = os.path.dirname(os.path.abspath(__file__))
SITE = os.path.join(HERE, '..', '..')
ROOM = dict(look='agx', sat=1.15)
FRONT = dict(look='neutral', glow=0.03, warm=-0.03, toe=0.012, sat=0.95)
BOUGH = dict(look='agx', ev=0.6, sat=1.1, glow=0.0)
MEND = {'play-top-room': ((344, 273, 354, 440), (1451, 361, 1460, 440))}     # two seams of the room's own mesh that leak light, in scene pixels
# the lamp mirrored white in the polished table: by the tablet's rim (the table's own grain, taken `dx` to the right, goes over it)
# and by the brass inlay (which keeps `k` of the light above `t`, in brass). Scene pixels.
GLARE = {'club-front': dict(rim=(74, 655, 134, 821, 68), inlay=(0, 820, 330, 842, 0.022, 0.05))}
PIECE = dict(look='neutral', ev=0.5, glow=0.03, warm=-0.02, toe=0.01, sat=1.0)
S, F, C, M, N, D = 'scenes/', 'assets/feat/', 'assets/club/', 'minigames/', 'assets/stats/', 'assets/details/'
MINIS = 'solitaire connect cascade dimensions triple slide tower shuffle memory match3 timed blitz hex colour survival treasure boss chain rush dungeon'.split()


def front(ev, **k):
    return {**FRONT, 'ev': ev, **k}


def room(ev, **k):
    return {**ROOM, 'ev': ev, **k}


# scene: {render: (output, develop settings, widths, quality, solid)}; a `solid` layer has nothing behind it
SCENES = {
    'learn': {'learn-room': (S + 'learn-room', room(1.2), (1100,), 92, True), 'learn-front': (S + 'learn', front(1.35, warm=-0.05, toe=0.02, sat=0.94), (2400, 1400), 88, False),
              'learn-bough-front': (S + 'learn-bough', BOUGH, (1800, 1000), 84, False),
              'learn-tall-room': (S + 'learn-tall-room', room(1.2), (1000,), 92, True), 'learn-tall-front': (S + 'learn-tall', front(1.35, warm=-0.05, toe=0.02, sat=0.94), (1800, 1000), 88, False)},
    'club': {'club-room': (S + 'club-room', room(0.1), (1100,), 92, True), 'club-front': (S + 'club', front(1.2), (2400, 1400), 88, False), 'club-bough-front': (S + 'club-bough', BOUGH, (1800, 1000), 84, False)},
    'ritual': {'ritual-room': (S + 'ritual-room', room(1.0), (1100,), 92, True), 'ritual-front': (S + 'ritual', front(0.6), (2400, 1400), 88, False)},
    'rounds': {'rounds-room': (S + 'rounds-room', room(0.9), (1100,), 92, True), 'rounds-front': (S + 'rounds', front(1.2, warm=-0.1), (2400, 1400), 88, False), 'rounds-lit-front': (S + 'rounds-lit', front(1.0, warm=-0.08), (2400, 1400), 86, False)},
    'arrive': {'arrive-room': (S + 'arrive-room', room(0.8), (1100,), 92, True), 'arrive-front': (S + 'arrive', front(0.8), (2400, 1400), 88, False), 'arrive-bough-front': (S + 'arrive-bough', BOUGH, (1800, 1000), 84, False)},
    'house': {'house-room': (S + 'house-room', room(0.8), (1100,), 92, True), 'house-front': (S + 'house', front(1.0), (2400, 1400), 88, False), 'house-bough-front': (S + 'house-bough', BOUGH, (1800, 1000), 84, False)},
    'play': {'play-top-room': (S + 'play-top', room(1.0), (2400, 1400), 84, True), 'play-bough-front': (S + 'play-bough', BOUGH, (1800, 1000), 84, False)},
    'pieces': {**{n: (F + n, PIECE, (640,), 88, False) for n in ('points', 'stamps', 'season', 'purse')}, **{n: (C + n, PIECE, (400,), 88, False) for n in ('ratings', 'seasons', 'tournaments', 'clubs')}},
    'minis': {f'mini-{n}': (M + n, PIECE, (320,), 88, False) for n in MINIS},
    'tokens': {**{f'num-{n}': (N + n, PIECE, (480,), 88, False) for n in ('variations', 'destinations', 'tilesets', 'rooms')},
               **{f'det-{n}': (D + n, PIECE, (360,), 88, False) for n in ('frame', 'avatar', 'accessory', 'winAnimation', 'tableEffect', 'sound')}},
}


def mend(im, spots, base):
    """Fills upright slits from what stands on either side of them."""
    k = im.shape[1] / base
    for x0, y0, x1, y1 in spots:
        x0, y0, x1, y1 = (round(v * k) for v in (x0, y0, x1, y1))
        t = np.linspace(0, 1, x1 - x0)[None, :, None]
        im[y0:y1, x0:x1] = im[y0:y1, x0 - 3:x0 - 2] * (1 - t) + im[y0:y1, x1 + 2:x1 + 3] * t


def unglare(im, how, base):
    """Takes the two white mirror images of the lamp off the table."""
    f = im.shape[1] / base
    x0, y0, x1, y1, dx = (round(v * f) for v in how['rim'])
    p = im[y0:y1, x0:x1, :3]
    m = np.clip((p.mean(-1) - 0.034) / 0.03, 0, 1)
    m = gaussian_filter(np.clip(gaussian_filter(m, 1.6 * f) * 3.2, 0, 1), 0.9 * f)[..., None]
    im[y0:y1, x0:x1, :3] = p * (1 - m) + im[y0:y1, x0 + dx:x1 + dx, :3] * m
    x0, y0, x1, y1 = (round(v * f) for v in how['inlay'][:4])
    t, k = how['inlay'][4:]
    p = im[y0:y1, x0:x1, :3]
    lum = p.mean(-1, keepdims=True)
    over = np.clip(lum - t, 0, None)
    p *= np.where(lum > t, t / np.maximum(lum, 1e-6), 1)
    p += over * k * np.array([1.75, 0.95, 0.30])


def flame(im, x, y, h):
    """A candle's flame with its foot at (x, y), h high, laid on as light."""
    H, W = im.shape[:2]
    Y, X = np.mgrid[0:H, 0:W]
    v = (y - Y) / h                                         # 0 at the foot, 1 at the tip
    half = h * 0.205 * np.sqrt(np.clip(v * 3.4, 0, 1)) * np.clip(1 - v, 0, 1) ** 0.62
    d = np.abs(X - x) / np.maximum(half, 1e-3)
    body = np.clip((1.06 - d) / 0.34, 0, 1) * (v > 0) * (v < 1)
    core = np.clip((0.78 - d) / 0.5, 0, 1) * np.clip((v - 0.06) / 0.12, 0, 1) * np.clip((0.74 - v) / 0.3, 0, 1)
    r = np.hypot(X - x, (Y - (y - h * 0.5)) * 0.92) / h
    halo = np.exp(-(r / 1.05) ** 2) * 0.34 + np.exp(-(r / 3.1) ** 2) * 0.13
    light = halo[..., None] * np.array([1, 0.60, 0.24])
    im[..., :3] = 1 - (1 - im[..., :3]) * (1 - np.clip(light, 0, 1))
    for m, c in ((body, (1.0, 0.76, 0.34)), (core, (1.0, 0.985, 0.90))):
        im[..., :3] = im[..., :3] * (1 - m[..., None]) + np.array(c) * m[..., None]


def tile(src):
    """The House's tile and candle on their own, for the contact card on a phone."""
    a, b = (np.clip(develop(load(os.path.join(src, f'house-{n}.exr')), **how), 0, 1) for n, how in (('room', room(0.8)), ('front', front(1.0))))
    h, w = b.shape[:2]
    back = Image.fromarray((a[..., :3] * 255 + 0.5).astype(np.uint8)).resize((w, h), Image.LANCZOS).convert('RGBA')
    back.alpha_composite(Image.fromarray((b * 255 + 0.5).astype(np.uint8), 'RGBA'))
    k = w / 1746
    im = np.asarray(back.convert('RGB'), np.float32) / 255
    im = np.array(im)
    flame(im, 1672.9 * k, 543 * k, 66 * k)
    x = Image.fromarray((np.clip(im, 0, 1) * 255 + 0.5).astype(np.uint8)).crop(tuple(round(v * k) for v in (1006, 446, 1746, 972))).resize((900, 640), Image.LANCZOS)
    x.save(os.path.join(SITE, S, 'house-tile.webp'), quality=88, method=5)
    print('scenes/house-tile.webp', x.size)


def share(src):
    """The render behind the share picture, developed; tools/share.cjs lays the crest and the name over it."""
    im = np.clip(develop(load(os.path.join(src, 'share.exr')), **front(1.32, warm=-0.10, toe=0.016)), 0, 1)
    Image.fromarray((im[..., :3] * 255 + 0.5).astype(np.uint8)).save(os.path.join(src, 'share.png'))


def main(src, names):
    if names == ['share']:
        return share(src)
    for n in names or SCENES:
        for render, (out, how, widths, q, solid) in SCENES[n].items():
            p = os.path.join(src, render + '.exr')
            if not os.path.exists(p):
                print('not rendered yet:', render)
                continue
            raw = load(p)
            if render in MEND:
                mend(raw, MEND[render], 1500)
            if render in GLARE:
                unglare(raw, GLARE[render], 1700)
            im = np.clip(develop(raw, **how), 0, 1)
            if solid:
                im[..., 3] = 1
            full = Image.fromarray((im * 255 + 0.5).astype(np.uint8), 'RGBA')
            if how is BOUGH:                                # what hangs from the top edge: the empty air under it goes
                a = np.where(im[..., 3].max(1) > 0.01)[0][-1] + 4
                full = full.crop((0, 0, full.width, min(full.height, a // 2 * 2)))
            if out.startswith(N):                           # stands on a gold plinth: its foot goes to the lower edge
                a = np.where(im[..., 3].max(1) > 0.35)[0][-1] + 1
                full = full.transform(full.size, Image.AFFINE, (1, 0, 0, 0, 1, a - full.height))
            for i, w in enumerate(widths):
                w = min(w, full.width) if i == 0 else w
                x = full.resize((w, round(full.height * w / full.width)), Image.LANCZOS) if w != full.width else full
                if solid:
                    x = x.convert('RGB')
                f = os.path.join(SITE, f'{out}.webp' if i == 0 else f'{out}-{w}.webp')
                os.makedirs(os.path.dirname(f), exist_ok=True)
                x.save(f, quality=q, method=5, alpha_quality=95)
                print(os.path.relpath(f, SITE), x.size, x.mode, os.path.getsize(f) // 1024, 'KB', flush=True)
        if n == 'house':
            tile(src)


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2:])
