"""Cuts the carved tile faces and packs them for the game.

    PYTHONPATH=<numpy, scipy, Pillow> python scripts/tiles/masters.py [out dir]

Each face is drawn large, once for a tile near the camera and once, heavier, for a tile that is small on the
screen. What is stored is not a picture but a map of distances to the nearest cut edge: the game works out the
edge, the groove and its light from it at any size, in any set's inks. The corner index has cells of its own, so
labels, suit marks and red fives need no faces of their own. Layout of the sheets: src/render/carvedFaces.ts.
"""
import io
import os
import sys
from multiprocessing import Pool

import numpy as np
from PIL import Image
from scipy import ndimage as nd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import art  # noqa: E402
import faces  # noqa: E402

W, H = 1152, 1536
NEAR = 3  # a near texel is 3 plate pixels: 384 x 512 a face
FAR = 6  # 192 x 256
RANGE = (-6.0, 12.0)  # near texels outside and inside the edge that the map can hold
GAP = 12  # plate pixels always left uncut between two inks
INKS = ('ink', 'red', 'green', 'blue')

# Cell order. 0 is the character 萬; 1 to 9 the numbers over it; then every other face by its kind.
MAIN = [('wan', 0)] + [('num', n) for n in range(1, 10)] + [('kind', k) for k in range(9, 51)]
WORDS = list('123456789ESWNJ') + ['RED', 'GREEN', 'WHITE', 'JF', 'JW', 'JD', 'JN', 'Cat', 'Mou', 'Roo', 'Cen']
MARKS = ['dot', 'bamboo', 'char', 'dragon', 'plant', 'season']
# The back of the tile sits by itself in the last sheet's last row.
BACK = ('back', 0)
BACK_CELL = 60
SMALL = [('word', w) for w in WORDS] + [('mark', m) for m in MARKS]
# The dragons' names are wider than one corner cell: they take two each, in a row of their own.
WIDE = {'RED': 36, 'GREEN': 38, 'WHITE': 40}


def plates(cell, bold):
    what, v = cell
    if what == 'kind' and (v == 18 or v >= 34):
        return art.face(v, bold).masks()
    if what == 'back':
        return art.back(bold).masks()
    if what == 'wan':
        parts = faces.wan(bold)
    elif what == 'num':
        parts = faces.number(v, bold)
    elif what == 'word':
        parts = [(faces.label(v, bold), 'ink')]
    elif what == 'mark':
        parts = [(faces.mark(v, bold), 'ink')]
    elif v < 18:
        parts = faces.dots(v - 8, bold)
    elif v < 27:
        parts = faces.sticks(v - 17)
    elif v < 31:
        parts = faces.wind(v - 27, bold)
    else:
        parts = faces.dragon(v - 31, bold)
    out = {}
    for m, ink in parts:
        m = np.pad(m, ((0, 0), (faces.PAD, faces.PAD)))
        for i in out:
            if i != ink:
                out[i] &= ~m
        out[ink] = out.get(ink, np.zeros((H, W), bool)) | m
    return out


def apart(ms):
    """Leaves at least GAP between cuts of different inks."""
    keys = list(ms)
    for a in range(len(keys)):
        for b in range(a + 1, len(keys)):
            A, B = ms[keys[a]], ms[keys[b]]
            if not A.any() or not B.any():
                continue
            A = A & (nd.distance_transform_edt(~B) >= GAP / 2)
            ms[keys[a]] = A
            if A.any():
                ms[keys[b]] = B & (nd.distance_transform_edt(~A) >= GAP)
    return ms


def shrink(a, k):
    return a.reshape(H // k, k, W // k, k).mean((1, 3))


def moved(a, b):
    """How far drawing b sits from drawing a, in far texels: the shift that lays a best over b, and whichever of its four ends moved most."""
    ends = [[v for q in np.nonzero(m) for v in (q.min() / FAR, q.max() / FAR)] for m in (a, b)]
    a, b = (shrink(m.astype(np.float32), FAR) for m in (a, b))
    shifts = [(y, x) for y in range(-5, 6) for x in range(-5, 6)]
    best = max(shifts, key=lambda s: float((np.roll(a, s, (0, 1)) * b).sum()))
    return float(np.hypot(*best)), float(np.abs(np.subtract(*ends)).max())


def cut(job):
    i, cell = job
    return i, *maps(apart(plates(cell, False)), plates(cell, True), cell)


def maps(near, far, name):
    """What is stored of a drawing: the distances of the near one, the cover of the far one, whose ink each texel is, and the box it fills."""
    union = np.zeros((H, W), bool)
    for m in near.values():
        union |= m
    d = np.where(union, nd.distance_transform_edt(union) - 0.5, 0.5 - nd.distance_transform_edt(~union))
    d = shrink(d, NEAR) / NEAR
    sdf = np.clip((d - RANGE[0]) / (RANGE[1] - RANGE[0]) * 255 + 0.5, 0, 255).astype(np.uint8)
    cover = np.zeros((H, W), bool)
    for m in far.values():
        cover |= m
    # The game fades from one drawing to the other: where they part, a letter would be doubled or cut off.
    shift, ends = moved(union, cover)
    if shift > 1.5 or ends > 3:
        print(f'{name}: the heavy drawing is off its place, by {shift:.1f} texels, its ends by {ends:.1f}')
    cover = (shrink(cover.astype(np.float32), FAR) * 255 + 0.5).astype(np.uint8)
    # Which ink a texel belongs to: the nearest one, from the near plate and, where it has none close by, the far one.
    best = None
    for n, ink in enumerate(INKS):
        m = near.get(ink)
        if m is None or not m.any():
            continue
        q = shrink(nd.distance_transform_edt(~m), FAR)
        if best is None:
            best, ids = q, np.full(q.shape, n, np.uint8)
        else:
            ids = np.where(q < best, n, ids).astype(np.uint8)
            best = np.minimum(best, q)
    ys, xs = np.nonzero(union)
    box = (int(xs.min()) // 6, int(ys.min()) // 6, int(xs.max()) // 6 + 1, int(ys.max()) // 6 + 1)
    return sdf, cover, ids, box


def grey(a, path, q):
    b = io.BytesIO()
    Image.fromarray(a).convert('RGB').save(b, 'WEBP', quality=q, method=6)
    open(path, 'wb').write(b.getvalue())
    back = np.asarray(Image.open(io.BytesIO(b.getvalue())).convert('RGB')).astype(int)
    e = np.abs(back[..., 0] - a.astype(int))
    print(f'{os.path.basename(path)}: {len(b.getvalue()) / 1024:.0f} KB, mean error {e.mean():.2f}, worst 0.1% {np.quantile(e, 0.999):.0f}')


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../public/tilesets/carved')
    os.makedirs(out, exist_ok=True)
    cells = MAIN + SMALL + [BACK]
    with Pool(os.cpu_count()) as p:
        done = {r[0]: r[1:] for r in p.imap_unordered(cut, enumerate(cells))}
    # Four sheets of 4 x 4 faces; the last holds four faces and, below them, the corner cells (256 x 128 texels each).
    near = np.zeros((4, 2048, 1536), np.uint8)
    far = np.zeros((4, 1024, 768), np.uint8)
    ids = np.zeros((4, 1024, 768), np.uint8)
    boxes = []
    done[BACK_CELL + 1000] = done[len(cells) - 1]
    for i in list(range(len(MAIN))) + [BACK_CELL]:
        sdf, cover, ink, box = done[i if i < len(MAIN) else i + 1000]
        s, r, c = i // 16, i % 16 // 4, i % 4
        near[s, r * 512 : r * 512 + 512, c * 384 : c * 384 + 384] = sdf
        far[s, r * 256 : r * 256 + 256, c * 192 : c * 192 + 192] = cover
        ids[s, r * 256 : r * 256 + 256, c * 192 : c * 192 + 192] = ink
        if i < len(MAIN):
            boxes.append(box)
    small = []
    for j in range(len(SMALL)):
        sdf, cover, _, box = done[len(MAIN) + j]
        n = WIDE.get(SMALL[j][1], j)
        wide = 192 if n != j else 128
        r, c = n // 6, n % 6
        near[3, 512 + r * 128 : 640 + r * 128, c * 256 : c * 256 + wide * 2] = sdf[:128, : wide * 2]
        far[3, 256 + r * 64 : 320 + r * 64, c * 128 : c * 128 + wide] = cover[:64, :wide]
        assert box[2] < wide - 2 and box[3] < 62, (SMALL[j], box)
        small.append(box)
    for s in range(4):
        grey(near[s], f'{out}/cut-{s}.webp', 95)
    grey(np.block([[far[0], far[1]], [far[2], far[3]]]), f'{out}/far.webp', 84)
    im = Image.fromarray(np.block([[ids[0], ids[1]], [ids[2], ids[3]]]) * 64 + 24)
    im.convert('RGB').save(f'{out}/inks.webp', lossless=True, quality=100, method=6)
    print('inks.webp:', os.path.getsize(f'{out}/inks.webp') // 1024, 'KB')
    ts = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../src/render/carvedCells.gen.ts')
    with open(ts, 'w') as f:
        f.write('// Written by scripts/tiles/masters.py. Do not edit.\n// The cells of the carved tile atlases, with the box each cut fills, in 1/192 of a face\'s width: x0, y0, x1, y1.\n\n')
        f.write('export const FACE_BOXES: readonly (readonly [number, number, number, number])[] = [\n')
        for b in boxes:
            f.write(f'  [{", ".join(map(str, b))}],\n')
        f.write('];\n\n/** The corner cells, by what they show. */\nexport const CORNER_CELLS: Readonly<Record<string, { cell: number; wide?: boolean; box: readonly [number, number, number, number] }>> = {\n')
        for j, (_, name) in enumerate(SMALL):
            f.write(f"  '{name}': {{ cell: {WIDE.get(name, j)}, {'wide: true, ' if name in WIDE else ''}box: [{', '.join(map(str, small[j]))}] }},\n")
        f.write('};\n')


if __name__ == '__main__':
    main()
