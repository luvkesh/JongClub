"""Draws the ornament of every table and rack and packs it for the game.

    PYTHONPATH=<numpy, scipy, Pillow> python scripts/table/ornament.py [out dir] [table or rack ...]

A table has one sheet of four squares, 512 texels a side and a world unit wide: what is pressed into the middle of
its cloth; the bands (the cloth's border, the inlay of the frame, the ring round the wind disc, the engraving of the
corner mounts); the corner of the border; the corner of the middle panel. A rack has the square of bands alone.
The small pieces of every table (the wind disc, chips, tokens and coins) share one more sheet, tables/pieces (pieces.py).
tables/<table>.webp and racks/<rack>.webp hold the distances to the nearest edge, <name>-inks.webp whose ink each
texel is nearest to. Read by src/render/tableOrnament.ts, whose numbers must agree with BANDS here.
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
import pieces  # noqa: E402
import sheet  # noqa: E402

N = 512
# Where each band starts on its square, in texels from the top.
BANDS = {'border': 0, 'frame': 152, 'ring': 224, 'mount': 288}
# The sheet of the small pieces, which every table shares.
PIECES = 'pieces'


def draw(name):
    rack = name in bands.RACKS
    n = 1 if rack else 4
    dist, ink = np.zeros((n, N, N), np.uint8), np.zeros((n, N, N), np.uint8)

    def lay(k, y, plate, x=0):
        d, i = sheet.maps(plate)
        h, w = d.shape
        dist[k, y : y + h, x : x + w], ink[k, y : y + h, x : x + w] = d, i

    if name == PIECES:
        for k, x, y, plate in pieces.squares():
            lay(k, y, plate, x)
        return name, dist, ink
    look = bands.RACKS[name] if rack else bands.LOOKS[name]
    for band, plate in (('border', bands.d_border), ('frame', bands.d_frame), ('ring', bands.d_ring), ('mount', bands.d_mount)):
        lay(0 if rack else 1, BANDS[band], plate(look))
    if not rack:
        lay(0, 0, fields.FIELDS[name]())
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
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../public')
    names = sys.argv[2:] or [*bands.LOOKS, *bands.RACKS, PIECES]
    for folder in ('tables', 'racks'):
        os.makedirs(f'{out}/{folder}', exist_ok=True)
    with Pool(os.cpu_count()) as p:
        for name, dist, ink in p.imap(draw, names):
            to = f"{out}/{'racks' if name in bands.RACKS else 'tables'}/{name}"
            a, worst = save(dist.reshape(-1, N), f'{to}.webp', quality=92)
            b, _ = save(ink.reshape(-1, N) * 60, f'{to}-inks.webp', lossless=True, quality=100)
            print(f'{name}: {a:.0f} + {b:.0f} KB, off by {worst:.0f} of 255 at worst')


if __name__ == '__main__':
    main()
