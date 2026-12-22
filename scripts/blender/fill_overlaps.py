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
    """For every triangle that shares ground with another in its own plane: the shared polygons, in atlas UVs."""
    P = p[tris]
    n = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0])
    size = np.linalg.norm(n, axis=1)
    ok = size > 1e-6
    n = np.where(ok[:, None], n / np.maximum(size, 1e-9)[:, None], 0)
    d = np.einsum('ij,ij->i', n, P[:, 0])
    planes = defaultdict(list)
    for i in np.flatnonzero(ok):
        nk = tuple(np.round(n[i] * 100).astype(int))
        k = round(d[i] / 0.004)
        planes[nk + (k,)].append(i)
        planes[nk + (k + 1,)].append(i)  # neighbours in depth share one of two buckets
    found, seen = [], set()
    for ids in planes.values():
        if len(ids) < 2:
            continue
        N = n[ids[0]]
        u = np.cross(N, [0, 1, 0] if abs(N[1]) < 0.9 else [1, 0, 0])
        u /= np.linalg.norm(u)
        flat = np.stack([P[ids] @ u, P[ids] @ np.cross(N, u)], axis=2)
        lo, hi = flat.min(axis=1), flat.max(axis=1)
        for a in range(len(ids)):
            near = np.flatnonzero((lo[a + 1:] < hi[a] - 0.003).all(axis=1) & (hi[a + 1:] > lo[a] + 0.003).all(axis=1)) + a + 1
            for b in near:
                pair = (ids[a], ids[b])
                if pair in seen or abs(d[ids[a]] - d[ids[b]]) > 0.0025:
                    continue
                seen.add(pair)
                shared = clip(list(flat[a]), flat[b])
                if len(shared) < 3 or area(shared) < 2e-5:
                    continue
                for t, f in ((ids[a], flat[a]), (ids[b], flat[b])):
                    m = np.linalg.inv(np.column_stack([f[1] - f[0], f[2] - f[0]]))
                    w = (np.array(shared) - f[0]) @ m.T
                    q = uv[tris[t]]
                    found.append((t, q[0] + w[:, :1] * (q[1] - q[0]) + w[:, 1:] * (q[2] - q[0])))
    return found


def mend(img, uv, tris, found):
    """Refill the dark texels of each overlap from the lit ones round it, within the face's own piece of the atlas."""
    H, W = img.shape[:2]
    faces = defaultdict(list)
    for t, poly in found:
        q = uv[tris[t]]
        x0, x1 = q[:, 0].min() * W, q[:, 0].max() * W
        y0, y1 = (1 - q[:, 1].max()) * H, (1 - q[:, 1].min()) * H
        faces[(round(x0), round(y0), round(x1), round(y1))].append(poly)
    spots = texels = 0
    for (x0, y0, x1, y1), polys in faces.items():
        x1, y1 = max(x1, x0 + 1), max(y1, y0 + 1)
        part = img[y0:y1, x0:x1].astype(np.float32)
        mask = Image.new('L', (x1 - x0, y1 - y0))
        pen = ImageDraw.Draw(mask)
        for poly in polys:
            pts = [(u * W - x0 - 0.5, (1 - v) * H - y0 - 0.5) for u, v in poly]
            pen.polygon(pts, fill=255)
            pen.line(pts + pts[:1], fill=255, width=5)
        inside = np.asarray(mask) > 0
        lum = part.max(axis=2)
        lit = lum[~inside]
        if not lit.size or np.median(lit) < 1.5 * DARK:
            continue
        # A blurred step runs round each black patch: take the whole overlap when its middle is black.
        bad = inside & (lum < 0.6 * np.median(lit)) if (lum[inside] < DARK).mean() > 0.15 else np.zeros_like(inside)
        if not bad.any() or bad.all():
            continue
        spots += 1
        texels += int(bad.sum())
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
        print(f'{room}: {len(found)} shared pieces, {spots} faces mended, {texels} texels', flush=True)
        if spots:
            im = Image.fromarray(img)
            im.save(path, quality=90, method=6)
            half = img.shape[1] // 2
            im.resize((half, half * img.shape[0] // img.shape[1]), Image.LANCZOS).save(path.replace('.webp', '-2k.webp'), quality=88, method=6)
