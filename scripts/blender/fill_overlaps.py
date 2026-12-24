"""Mend the black patches a bake leaves where two faces lie exactly on each other (a rail crossing a post at the same
depth): Cycles traces from one face straight into the other and finds no light. The overlaps are found in the mesh and
only those texels are refilled, from the nearest good ones of the same face, so nothing else in the atlas changes.

    python scripts/blender/fill_overlaps.py ROOM...      (works on public/rooms/ROOM.webp and ROOM-2k.webp)
"""
import base64, json, os, struct, sys
from collections import defaultdict
import numpy as np
from PIL import Image, ImageDraw

Image.MAX_IMAGE_PIXELS = None
ROOMS = os.path.join(os.path.dirname(__file__), '..', '..', 'public', 'rooms')
DARK = 16  # texels this dark (of 255) inside an overlap are the fault, not the lighting


def load(room):
    raw = base64.b64decode(json.load(open(os.path.join(ROOMS, f'{room}.mesh.json')))['data'])
    nv, ni = struct.unpack('<II', raw[4:12])
    o = 12
    p = np.frombuffer(raw, '<i2', nv * 3, o).reshape(-1, 3) / 1000.0
    o += nv * 6
    o += (4 - o % 4) % 4
    uv = np.frombuffer(raw, '<u2', nv * 2, o).reshape(-1, 2) / 65535.0
    o += nv * 4
    return p, uv, np.frombuffer(raw, '<u4', ni, o).reshape(-1, 3)


def clip(poly, tri):
    """The part of a convex polygon inside a triangle (both 2D, the triangle anticlockwise)."""
    for i in range(3):
        a, b = tri[i], tri[(i + 1) % 3]
        e = b - a
        side = [e[0] * (q[1] - a[1]) - e[1] * (q[0] - a[0]) for q in poly]
        out = []
        for k in range(len(poly)):
            q, r, s, t = poly[k], poly[(k + 1) % len(poly)], side[k], side[(k + 1) % len(poly)]
            if s >= 0:
                out.append(q)
            if (s >= 0) != (t >= 0):
                out.append(q + (r - q) * (s / (s - t)))
        poly = out
        if len(poly) < 3:
            return []
    return poly


def area(poly):
    p = np.array(poly)
    x, y = p[:, 0], p[:, 1]
    return abs(np.dot(x, np.roll(y, -1)) - np.dot(y, np.roll(x, -1))) / 2


def overlaps(p, uv, tris):
    """Every pair of triangles that share ground in one plane: [(triangle, the shared polygon in its atlas UVs), ...].
    Vertices are rounded to a millimetre, so a thin bar on a diagonal wall is a few degrees off its neighbour:
    faces are matched by where they are, not by an exact plane."""
    P = p[tris]
    n = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0])
    size = np.linalg.norm(n, axis=1)
    keep = np.flatnonzero(size > 1e-6)
    keep = keep[np.argsort(P[keep, :, 0].min(axis=1))]
    P, n = P[keep], n[keep] / size[keep][:, None]
    mid = P.mean(axis=1)
    lo, hi = P.min(axis=1) - 0.0015, P.max(axis=1) + 0.0015
    found = []
    ends = np.searchsorted(lo[:, 0], hi[:, 0])
    for a in range(len(P)):
        c = slice(a + 1, ends[a])
        near = (lo[c, 1:] < hi[a, 1:]).all(axis=1) & (hi[c, 1:] > lo[a, 1:]).all(axis=1) & (n[c] @ n[a] > 0.99)
        near = np.flatnonzero(near) + a + 1
        if not near.size:
            continue
        # How far each lies off the other's plane, at its middle.
        off = np.minimum(np.abs((mid[near] - P[a, 0]) @ n[a]), np.abs(np.einsum('ij,ij->i', mid[a] - P[near, 0], n[near])))
        near = near[off < 0.0025]
        if not near.size:
            continue
        N = n[a]
        u = np.cross(N, [0, 1, 0] if abs(N[1]) < 0.9 else [1, 0, 0])
        u /= np.linalg.norm(u)
        v = np.cross(N, u)
        fa = np.stack([P[a] @ u, P[a] @ v], axis=1)
        for b in near:
            fb = np.stack([P[b] @ u, P[b] @ v], axis=1)
            shared = clip(list(fa), fb)
            if len(shared) < 3 or area(shared) < 2e-5:
                continue
            pair = []
            for t, f in ((keep[a], fa), (keep[b], fb)):
                m = np.linalg.inv(np.column_stack([f[1] - f[0], f[2] - f[0]]))
                w = (np.array(shared) - f[0]) @ m.T
                q = uv[tris[t]]
                pair.append((t, q[0] + w[:, :1] * (q[1] - q[0]) + w[:, 1:] * (q[2] - q[0])))
            found.append(pair)
    return found


def mend(img, uv, tris, found):
    """Refill each black overlap from the lit texels round it, within the face's own piece of the atlas; a face that is
    all overlap takes the colour of the one it lies on."""
    H, W = img.shape[:2]

    def box(t):
        q = uv[tris[t]]
        x0, x1 = round(q[:, 0].min() * W), round(q[:, 0].max() * W)
        y0, y1 = round((1 - q[:, 1].max()) * H), round((1 - q[:, 1].min()) * H)
        return x0, y0, max(x1, x0 + 1), max(y1, y0 + 1)

    def shape(bx, poly, edge):
        x0, y0, x1, y1 = bx
        m = Image.new('L', (x1 - x0, y1 - y0))
        pen = ImageDraw.Draw(m)
        pts = [(u * W - x0 - 0.5, (1 - v) * H - y0 - 0.5) for u, v in poly]
        pen.polygon(pts, fill=255)
        if edge:
            pen.line(pts + pts[:1], fill=255, width=edge)
        return np.asarray(m) > 0

    # The pieces that came out black, face by face, with the faces they lie on.
    black = defaultdict(lambda: [None, set()])
    for pair in found:
        for (t, poly), (other, _) in (pair, pair[::-1]):
            bx = box(t)
            x0, y0, x1, y1 = bx
            lum = img[y0:y1, x0:x1].max(axis=2)
            core = shape(bx, poly, 0)
            if not core.any() or np.median(lum[core]) >= DARK:
                continue
            face = black[bx]
            wide = shape(bx, poly, 5)
            face[0] = wide if face[0] is None else face[0] | wide
            face[1].add(box(other))

    def tone(bx):
        """The usual colour of a face outside its black pieces (None when nothing is left of it)."""
        x0, y0, x1, y1 = bx
        part = img[y0:y1, x0:x1].reshape(-1, 3)
        if bx in black:
            part = part[~black[bx][0].ravel()]
        return np.median(part, axis=0) if len(part) else None

    tones = {bx: tone(bx) for bx in set(black) | {o for f in black.values() for o in f[1]}}
    spots = texels = 0
    for bx, (inside, others) in black.items():
        own = tones[bx]
        near = [tones[o] for o in others if tones[o] is not None]
        ref = own if own is not None and own.max() >= 1.5 * DARK else max(near, key=lambda c: c.max(), default=None)
        if ref is None or ref.max() < 1.5 * DARK or (own is not None and own.max() < 1.5 * DARK):
            continue  # a face that is dark all over is meant to be
        x0, y0, x1, y1 = bx
        part = img[y0:y1, x0:x1].astype(np.float32)
        bad = inside & (part.max(axis=2) < 0.6 * ref.max())
        if not bad.any():
            continue
        spots += 1
        texels += int(bad.sum())
        if bad.all():
            img[y0:y1, x0:x1] = ref
            continue
        good = (~bad).astype(np.float32)
        part[bad] = 0
        while (good == 0).any():
            s = np.zeros_like(part)
            w = np.zeros_like(good)
            for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
                ys, yd = slice(max(0, -dy), part.shape[0] - max(0, dy)), slice(max(0, dy), part.shape[0] - max(0, -dy))
                xs, xd = slice(max(0, -dx), part.shape[1] - max(0, dx)), slice(max(0, dx), part.shape[1] - max(0, -dx))
                s[yd, xd] += part[ys, xs] * good[ys, xs, None]
                w[yd, xd] += good[ys, xs]
            new = (good == 0) & (w > 0)
            part[new] = s[new] / w[new][:, None]
            good[new] = 1
        img[y0:y1, x0:x1] = np.clip(part + 0.5, 0, 255).astype(np.uint8)
    return spots, texels


if __name__ == '__main__':
    for room in sys.argv[1:]:
        p, uv, tris = load(room)
        found = overlaps(p, uv, tris)
        path = os.path.join(ROOMS, f'{room}.webp')
        img = np.array(Image.open(path).convert('RGB'))
        spots, texels = mend(img, uv, tris, found)
        print(f'{room}: {len(found)} shared pieces, {spots} faces mended ({texels} texels)', flush=True)
        if spots:
            im = Image.fromarray(img)
            im.save(path, quality=90, method=6)
            half = img.shape[1] // 2
            im.resize((half, half * img.shape[0] // img.shape[1]), Image.LANCZOS).save(path.replace('.webp', '-2k.webp'), quality=88, method=6)
