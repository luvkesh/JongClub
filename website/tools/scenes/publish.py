"""Turns the full-size renders into the pictures the page loads (website/scenes/*.webp).
    python publish.py RENDERS_DIR [scene ...]
Each scene is layers: the room behind (out of focus, so a small file is enough), then everything on the table with a
window where the screen is, then a plum branch of its own that can sway. How each is developed is written here."""
import os
import sys

import numpy as np
from PIL import Image

from finish import develop, load

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, '..', '..', 'scenes')
ROOM = dict(look='agx', sat=1.15)
FRONT = dict(look='neutral', glow=0.03, warm=-0.03, toe=0.012, sat=0.95)
BOUGH = dict(look='agx', ev=0.6, sat=1.1, glow=0.0)
# scene: {render: (output, develop settings, widths, quality)}
SCENES = {
    'learn': {'learn-room': ('learn-room', {**ROOM, 'ev': 1.2}, (1100,), 78), 'learn-front': ('learn', {**FRONT, 'ev': 1.35, 'warm': -0.05, 'toe': 0.02, 'sat': 0.94}, (2400, 1400), 84),
              'learn-bough-front': ('learn-bough', BOUGH, (1800, 1000), 84)},
    'club': {'club-room': ('club-room', {**ROOM, 'ev': 0.1}, (1100,), 80), 'club-front': ('club', {**FRONT, 'ev': 1.2}, (2400, 1400), 84), 'club-bough-front': ('club-bough', BOUGH, (1800, 1000), 84)},
    'ritual': {'ritual-room': ('ritual-room', {**ROOM, 'ev': 1.0}, (1100,), 78), 'ritual-front': ('ritual', {**FRONT, 'ev': 0.6}, (2400, 1400), 84)},
    'rounds': {'rounds-room': ('rounds-room', {**ROOM, 'ev': 0.9}, (1100,), 78), 'rounds-front': ('rounds', {**FRONT, 'ev': 0.6}, (2400, 1400), 84), 'rounds-lit-front': ('rounds-lit', {**FRONT, 'ev': 0.6}, (2400, 1400), 82)},
    'arrive': {'arrive-room': ('arrive-room', {**ROOM, 'ev': 0.8}, (1100,), 78), 'arrive-front': ('arrive', {**FRONT, 'ev': 0.8}, (2400, 1400), 84), 'arrive-bough-front': ('arrive-bough', BOUGH, (1800, 1000), 84)},
    'house': {'house-room': ('house-room', {**ROOM, 'ev': 0.8}, (1100,), 78), 'house-front': ('house', {**FRONT, 'ev': 1.0}, (2400, 1400), 84), 'house-bough-front': ('house-bough', BOUGH, (1800, 1000), 84)},
    'play': {'play-top-room': ('play-top', {**ROOM, 'ev': 1.0}, (2400, 1400), 80), 'play-bough-front': ('play-bough', BOUGH, (1800, 1000), 84)},
}


def main(src, names):
    os.makedirs(OUT, exist_ok=True)
    for n in names or SCENES:
        for render, (out, how, widths, q) in SCENES[n].items():
            p = os.path.join(src, render + '.exr')
            if not os.path.exists(p):
                print('not rendered yet:', render)
                continue
            im = np.clip(develop(load(p), **how), 0, 1)
            full = Image.fromarray((im * 255 + 0.5).astype(np.uint8), 'RGBA')
            for i, w in enumerate(widths):
                w = min(w, full.width) if i == 0 else w
                x = full.resize((w, round(full.height * w / full.width)), Image.LANCZOS) if w != full.width else full
                if np.asarray(x)[..., 3].min() == 255:
                    x = x.convert('RGB')
                f = f'{out}.webp' if i == 0 else f'{out}-{w}.webp'
                x.save(os.path.join(OUT, f), quality=q, method=5, alpha_quality=92)
                print(f, x.size, x.mode, os.path.getsize(os.path.join(OUT, f)) // 1024, 'KB', flush=True)


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2:])
