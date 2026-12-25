"""Outlines shared by the rooms' stonework and the pictures painted round it. Plain numbers, y up."""
import math


def bezier(a, b, c, d, n):
    return [tuple((1 - t) ** 3 * p + 3 * t * (1 - t) ** 2 * q + 3 * t * t * (1 - t) * r + t ** 3 * s for p, q, r, s in zip(a, b, c, d)) for t in (i / n for i in range(n + 1))]


def even(pts, n):
    """n + 1 points at even steps along a line."""
    ln = [0.0]
    for a, b in zip(pts, pts[1:]):
        ln.append(ln[-1] + math.dist(a, b))
    out, k = [], 0
    for i in range(n + 1):
        d = ln[-1] * i / n
        while k < len(pts) - 2 and ln[k + 1] < d:
            k += 1
        t = (d - ln[k]) / max(1e-9, ln[k + 1] - ln[k])
        out.append(tuple(p + (q - p) * t for p, q in zip(pts[k], pts[k + 1])))
    return out


def cusped(w, rise, foils=4, deep=0.3, tip=0.24, n=8, crown=0.13):
    """A Mughal arch from its left springing (-w/2, 0) over its point (0, rise) and down to the right: scallops `deep`
    deep up each side, the lowest beginning upright on its column, and a leaf-shaped point `crown` of the width across."""
    h = w / 2 - deep
    base = bezier((-h, 0), (-h, rise * 0.60), (-h * 0.52, rise * 0.83), (-h * crown * 2, rise * (1 - tip * 0.72)), 60)
    k0 = n // 2                                # half a scallop: its middle stands on the springing
    q = even(base, foils * n - k0)
    left = []
    for i, (x, y) in enumerate(q):
        a, b = q[max(i - 1, 0)], q[min(i + 1, len(q) - 1)]
        tx, ty = (b[0] - a[0], b[1] - a[1]) if i else (0.0, 1.0)
        l = math.hypot(tx, ty)
        j = i + k0
        k = deep * (abs(math.sin(math.pi * j / n)) ** 0.8 if j % n else 0.0)
        left.append((x - ty / l * k, y + tx / l * k))
    cx, cy = left[-1]
    top = bezier((cx, cy), (cx * 1.12, cy + (rise - cy) * 0.52), (cx * 0.32, cy + (rise - cy) * 0.66), (0, rise), n)
    left += top[1:]
    return left + [(-x, y) for x, y in left[:-1]][::-1]


def offset(pts, d):
    """The same line `d` further out (up and away from the opening), its corners kept."""
    out = []
    n = len(pts)
    for i in range(n):
        a, b, c = pts[max(i - 1, 0)], pts[i], pts[min(i + 1, n - 1)]
        u = (b[0] - a[0], b[1] - a[1]) if i else (c[0] - b[0], c[1] - b[1])
        v = (c[0] - b[0], c[1] - b[1]) if i < n - 1 else u
        lu, lv = math.hypot(*u) or 1, math.hypot(*v) or 1
        nx, ny = -u[1] / lu - v[1] / lv, u[0] / lu + v[0] / lv
        k = nx * nx + ny * ny
        m = 2 / k if k > 0.3 else 2 / 0.3
        out.append((b[0] + nx * m * d, b[1] + ny * m * d))
    return out
