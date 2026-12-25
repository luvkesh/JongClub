"""Draws the ornament of every table and packs it for the game.

    PYTHONPATH=<numpy, scipy, Pillow> python scripts/table/ornament.py [out dir] [table ...]

A table has one sheet of four squares, 512 texels a side and a world unit wide: what is pressed into the middle of
its cloth; the bands (the cloth's border, the inlay of the frame, the ring round the wind disc, the engraving of the
corner mounts); the corner of the border; the corner of the middle panel. <table>.webp holds the distances to the
nearest edge, <table>-inks.webp whose ink each texel is nearest to. Read by src/render/tableOrnament.ts, whose
numbers must agree with BANDS here.
"""
import io
import os
import sys
from multiprocessing import Pool

import numpy as np
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bands  # noqa: E402
import fields  # noqa: E402
import sheet  # noqa: E402

N = 512
# Where each band starts on the second square, in texels from its top.
BANDS = {'border': 0, 'frame': 152, 'ring': 224, 'mount': 288}


def draw(name):
    look = bands.LOOKS[name]
    dist, ink = np.zeros((4, N, N), np.uint8), np.zeros((4, N, N), np.uint8)

    def lay(k, y, plate):
        d, i = sheet.maps(plate)
        h, w = d.shape
        dist[k, y : y + h, :w], ink[k, y : y + h, :w] = d, i

    lay(0, 0, fields.FIELDS[name]())
    for band, plate in (('border', bands.d_border), ('frame', bands.d_frame), ('ring', bands.d_ring), ('mount', bands.d_mount)):
        lay(1, BANDS[band], plate(look))
    lay(2, 0, bands.d_corner(look))
    lay(3, 0, bands.d_inner(look))
    return name, dist, ink


def save(a, path, **how):
    b = io.BytesIO()
    Image.fromarray(a).convert('RGB').save(b, 'WEBP', method=6, **how)
    open(path, 'wb').write(b.getvalue())
    back = np.asarray(Image.open(io.BytesIO(b.getvalue())).convert('RGB')).astype(int)[..., 0]
    e = np.abs(back - a.astype(int))
    return len(b.getvalue()) / 1024, np.quantile(e, 0.999)


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../public/tables')
    names = sys.argv[2:] or list(bands.LOOKS)
    os.makedirs(out, exist_ok=True)
    with Pool(os.cpu_count()) as p:
        for name, dist, ink in p.imap(draw, names):
            a, worst = save(dist.reshape(-1, N), f'{out}/{name}.webp', quality=92)
            b, _ = save(ink.reshape(-1, N) * 60, f'{out}/{name}-inks.webp', lossless=True, quality=100)
            print(f'{name}: {a:.0f} + {b:.0f} KB, off by {worst:.0f} of 255 at worst')


if __name__ == '__main__':
    main()
