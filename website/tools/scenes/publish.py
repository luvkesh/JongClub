"""Turns the full-size renders into the pictures the page loads (website/minigames and website/assets/club).
    python publish.py RENDERS_DIR [pieces|minis|share]
How each is developed is written here."""
import os
import sys

import numpy as np
from PIL import Image

from finish import develop, load

HERE = os.path.dirname(os.path.abspath(__file__))
SITE = os.path.join(HERE, '..', '..')
FRONT = dict(look='neutral', glow=0.03, warm=-0.03, toe=0.012, sat=0.95)
PIECE = dict(look='neutral', ev=0.5, glow=0.03, warm=-0.02, toe=0.01, sat=1.0)
C, M = 'assets/club/', 'minigames/'
MINIS = 'solitaire connect cascade dimensions triple slide tower shuffle memory match3 timed blitz hex colour survival treasure boss chain rush dungeon'.split()


# set: {render: (output, develop settings, width, quality)}
SCENES = {
    'pieces': {n: (C + n, PIECE, 400, 88) for n in ('ratings', 'seasons', 'tournaments', 'clubs')},
    'minis': {f'mini-{n}': (M + n, PIECE, 320, 88) for n in MINIS},
}


def share(src):
    """The render behind the share picture, developed; tools/share.cjs lays the crest and the name over it."""
    im = np.clip(develop(load(os.path.join(src, 'share.exr')), **{**FRONT, 'ev': 1.32, 'warm': -0.10, 'toe': 0.016}), 0, 1)
    Image.fromarray((im[..., :3] * 255 + 0.5).astype(np.uint8)).save(os.path.join(src, 'share.png'))


def main(src, names):
    if names == ['share']:
        return share(src)
    for n in names or SCENES:
        for render, (out, how, w, q) in SCENES[n].items():
            p = os.path.join(src, render + '.exr')
            if not os.path.exists(p):
                print('not rendered yet:', render)
                continue
            im = np.clip(develop(load(p), **how), 0, 1)
            full = Image.fromarray((im * 255 + 0.5).astype(np.uint8), 'RGBA')
            f = os.path.join(SITE, f'{out}.webp')
            full.resize((w, round(full.height * w / full.width)), Image.LANCZOS).save(f, quality=q, method=5, alpha_quality=95)
            print(os.path.relpath(f, SITE), os.path.getsize(f) // 1024, 'KB', flush=True)


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2:])
