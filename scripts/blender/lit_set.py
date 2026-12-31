"""The furniture that stands on a lit room's rug: its chair and its side table (see lit_kit.py).

    python lit_set.py view ROOM OUTDIR TEXDIR samples [name]  a picture of each, to judge it
    python lit_set.py make ROOM OUTDIR TEXDIR              ROOM.set.json, for src/render/furniture.ts

They move (a chair goes when nobody sits in it) and stand under the table's own lamp, so the game lights them itself.
What Blender adds is how open each corner is to the light, kept where a room keeps its light. A piece stands on the
floor at its own origin; a chair faces -z, toward the table. This file holds the tools and the club's own pieces; the
other rooms' are in files of their own (FILES).
"""
import importlib
import json
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy                    # noqa: E402  (before mathutils)
import numpy as np            # noqa: E402
from mathutils import Matrix, Vector  # noqa: E402

import lit_build as L         # noqa: E402
from lit_kit import FLOOR_Y, M, X, Build  # noqa: E402
from lit_rooms import AGED, BRASS, DEEP, WOOD, cyma, round_  # noqa: E402

MEAN = {'walnut': '#623d20', 'leather': '#845441', 'cloth': '#a1a1a1', 'marble': '#254134', 'silk': '#194532', 'timber': '#dcbb91'}


def dyed(slot, color, rough=1.0, **kw):
    """A scan stained so that it comes out `color` on average."""
    a, b = (L.lin([int(c.lstrip('#')[i:i + 2], 16) / 255 for i in (0, 2, 4)]) for c in (color, MEAN[slot]))
    return M(slot, tuple(float(v) for v in L.enc(np.clip(a / b, 0, 1))), rough, **kw)


HIDE = dyed('leather', '#29503c', 0.92)
FRAME = dyed('walnut', '#5e3a24', 0.85)
FRAME2 = dyed('walnut', '#47290f', 0.85)
PAGES = M('plain', '#d9c9a4', 0.9)


def rrect(w, h, r, n=3):
    """A bar's section, `w` by `h` with rounded corners: points and the way out at each, going round."""
    out = []
    for cx, cy, a0 in ((w / 2 - r, h / 2 - r, 0), (-w / 2 + r, h / 2 - r, 90), (-w / 2 + r, -h / 2 + r, 180), (w / 2 - r, -h / 2 + r, 270)):
        for i in range(n + 1):
            a = math.radians(a0 + 90 * i / n)
            out.append(((cx + r * math.cos(a), cy + r * math.sin(a)), (math.cos(a), math.sin(a))))
    return out


def sweep(B, m, F, sect, frames, caps=True):
    """A bar of section `sect` along `frames`: (middle, first axis, second axis, (size, size)). The grain runs along it."""
    n = len(sect)
    s, per = [0.0], [0.0]
    for a, b in zip(frames, frames[1:]):
        s.append(s[-1] + (b[0] - a[0]).length)
    for i in range(n):
        a, b = sect[i][0], sect[(i + 1) % n][0]
        per.append(per[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))
    P = [[o + a * (p[0] * k[0]) + b * (p[1] * k[1]) for p, _ in sect] for o, a, b, k in frames]
    N = [[a * q[0] + b * q[1] for _, q in sect] for o, a, b, k in frames]
    c, j = B.chart(m.dens), B.jit()
    for i in range(len(frames) - 1):
        for e in range(n):
            f = (e + 1) % n
            uv = [(s[i], per[e]), (s[i], per[e + 1]), (s[i + 1], per[e + 1]), (s[i + 1], per[e])]
            B.poly(m, F, [P[i][e], P[i][f], P[i + 1][f], P[i + 1][e]], [N[i][e], N[i][f], N[i + 1][f], N[i + 1][e]], [(u + j[0], v + j[1]) for u, v in uv], c, uv)
    if caps:
        for i, d in ((0, frames[0][0] - frames[1][0]), (-1, frames[-1][0] - frames[-2][0])):
            B.poly(m, F, P[i], tuple(d.normalized()))


def curve(pts, n):
    """A smooth line through `pts` at n + 1 even steps of its parameter."""
    P = [Vector(p) for p in pts]
    out = []
    for i in range(n + 1):
        t = i / n * (len(P) - 1)
        k = min(int(t), len(P) - 2)
        t -= k
        a, b, c, d = P[max(k - 1, 0)], P[k], P[k + 1], P[min(k + 2, len(P) - 1)]
        out.append(0.5 * ((2 * b) + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return out


def horn(B, m, F, path, radii, seg=8, n=None):
    """A round rod that grows thinner along its way."""
    pts = curve(path, n or 2 * (len(path) - 1))
    frames, up = [], None
    for i, p in enumerate(pts):
        t = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
        if up is None:
            up = Vector((0, 0, 1)) if abs(t.z) < 0.9 else Vector((1, 0, 0))
        a = t.cross(up).normalized()
        up = a.cross(t).normalized()
        k = i / (len(pts) - 1) * (len(radii) - 1)
        j = min(int(k), len(radii) - 2)
        r = radii[j] + (radii[j + 1] - radii[j]) * (k - j)
        frames.append((p, a, up, (r, r)))
    sweep(B, m, F, [((math.cos(t), math.sin(t)),) * 2 for t in (2 * math.pi * i / seg for i in range(seg))], frames)


def beam(B, m, F, pts, w, h, r=0.018, side=(1, 0, 0), size=None, n=2, caps=True):
    """A squared timber along `pts`: `w` across, along `side`, and `h` the other way."""
    fr = []
    for i, p in enumerate(pts):
        t = (Vector(pts[min(i + 1, len(pts) - 1)]) - Vector(pts[max(i - 1, 0)])).normalized()
        a = Vector(side)
        a = (a - t * a.dot(t)).normalized()
        k = size(i / (len(pts) - 1)) if size else 1.0
        fr.append((Vector(p), a, a.cross(t), (k, k)))
    sweep(B, m, F, rrect(w, h, r, n), fr, caps)
    return fr


def board(B, m, bead, F, a, b, edge, top, thick=0.028):
    """An apron from a to b (in plan): `edge` is its lower line, (share of the way, height), with a gilt bead along it."""
    a, b = Vector(a), Vector(b)
    L, t = (b - a).length, (b - a).normalized()
    n = Vector((t.y, -t.x))
    n = n if n.dot((a + b) / 2) > 0 else -n
    at = lambda u, o: a + t * L * u + n * o
    for o, s in ((-0.012, 1), (-0.012 - thick, -1)):
        for (u0, e0), (u1, e1) in zip(edge, edge[1:]):
            p, q = at(u0, o), at(u1, o)
            B.poly(m, F, [(p.x, e0, p.y), (q.x, e1, q.y), (q.x, top, q.y), (p.x, top, p.y)], (n.x * s, 0, n.y * s))
    for (u0, e0), (u1, e1) in zip(edge, edge[1:]):
        p, q, u, v = at(u0, -0.012), at(u1, -0.012), at(u1, -0.012 - thick), at(u0, -0.012 - thick)
        B.poly(m, F, [(p.x, e0, p.y), (q.x, e1, q.y), (u.x, e1, u.y), (v.x, e0, v.y)], (0, -1, 0))
    B.tube(bead, F, [(at(u, -0.010).x, e + 0.012, at(u, -0.010).y) for u, e in edge], 0.0062, 4)


def soft(B, m, F, outline, rings, y0):
    """An upholstered seat: `outline` round its plan, `rings` (share of the way out, height), the middle first."""
    n = len(outline)
    mid = Vector((sum(p[0] for p in outline) / n, sum(p[1] for p in outline) / n))
    off = [Vector(p) - mid for p in outline]
    size = sum(o.length for o in off) / n
    s = [0.0]
    for a, b in zip(rings, rings[1:]):
        s.append(s[-1] + math.hypot((b[0] - a[0]) * size, b[1] - a[1]))
    pt = lambda i, k: Vector((mid.x + off[i].x * rings[k][0], y0 + rings[k][1], mid.y + off[i].y * rings[k][0]))
    G = [[pt(i, k) for i in range(n)] for k in range(len(rings))]

    def nrm(i, k):
        a = G[k][(i + 1) % n] - G[k][i - 1]
        b = G[min(k + 1, len(rings) - 1)][i] - G[max(k - 1, 0)][i]
        if k == 0:
            return Vector((0, 1, 0))
        q = a.cross(b)
        if q.dot(Vector((off[i].x, 0.6 * size, off[i].y))) < 0:
            q = -q
        return q.normalized()
    N = [[nrm(i, k) for i in range(n)] for k in range(len(rings))]
    c, j = B.chart(m.dens), B.jit()
    uv = lambda i, k: tuple(off[i].normalized() * s[k])
    for k in range(len(rings) - 1):
        for i in range(n):
            i1 = (i + 1) % n
            ix = [(i, k), (i1, k), (i1, k + 1), (i, k + 1)] if k else [(i, 0), (i1, 1), (i, 1)]
            U = [uv(*q) for q in ix]
            B.poly(m, F, [G[b][a] for a, b in ix], [N[b][a] for a, b in ix], [(u + j[0], v + j[1]) for u, v in U], c, U)


def corners(pts, r, n=4):
    """A closed outline in plan with its corners rounded."""
    out = []
    for i, p in enumerate(pts):
        p, a, b = Vector(p), Vector(pts[i - 1]), Vector(pts[(i + 1) % len(pts)])
        q0, q1 = p + (a - p).normalized() * r, p + (b - p).normalized() * r
        for k in range(n + 1):
            t = k / n
            out.append(q0 * (1 - t) ** 2 + p * (2 * t * (1 - t)) + q1 * t * t)
    return out


def along(pts, step, closed=False):
    """Points about `step` apart along a line, with the way it runs."""
    P = [Vector(p) for p in pts] + ([Vector(pts[0])] if closed else [])
    ln = [0.0]
    for a, b in zip(P, P[1:]):
        ln.append(ln[-1] + (b - a).length)
    n = max(1, round(ln[-1] / step))
    out, k = [], 0
    for i in range(n if closed else n + 1):
        d = ln[-1] * i / n
        while k < len(P) - 2 and ln[k + 1] < d:
            k += 1
        t = (d - ln[k]) / max(1e-9, ln[k + 1] - ln[k])
        out.append((P[k].lerp(P[k + 1], t), (P[k + 1] - P[k]).normalized()))
    return out


def between(a, b, ga, gb):
    """From `a` to `b`, stopping `ga` and `gb` short, where a post stands. Corners near the ends carry the post's own
    shade, and none is dark for lying inside it."""
    a, b = Vector(a), Vector(b)
    t, n = (b - a).normalized(), (b - a).length
    return [tuple(a + t * d) for d in (ga, ga + 0.1, n / 2, n - gb - 0.1, n - gb)]


def nail(B, F, p, out, r=0.017):
    """A round brass nail head."""
    n = Vector(out).normalized()
    u = n.cross(Vector((0, 1, 0)) if abs(n.y) < 0.9 else Vector((1, 0, 0))).normalized()
    v = n.cross(u)
    p = Vector(p)
    ring = lambda k, h: [(p + (u * math.cos(a) + v * math.sin(a)) * (r * k) + n * (r * h), (u * math.cos(a) + v * math.sin(a)) * k + n * (1.1 - k)) for a in (2 * math.pi * i / 6 for i in range(6))]
    lo, hi, top = ring(1.0, 0.0), ring(0.62, 0.42), (p + n * (r * 0.62), n)
    for i in range(6):
        j = (i + 1) % 6
        B.poly(BRASS, F, [lo[i][0], lo[j][0], hi[j][0], hi[i][0]], [lo[i][1], lo[j][1], hi[j][1], hi[i][1]])
        B.poly(BRASS, F, [hi[i][0], hi[j][0], top[0]], [hi[i][1], hi[j][1], top[1]])


LEG = [(0.034, 0.12), (0.04, 0.135), (0.036, 0.16), (0.043, 0.34), (0.054, 0.56), (0.058, 0.61), (0.042, 0.64), (0.041, 0.655), (0.062, 0.675), (0.066, 0.695), (0.06, 0.715), (0.045, 0.73), (0.052, 0.76)]
CUP = [(0.0, 0.0), (0.03, 0.0), (0.044, 0.02), (0.046, 0.05), (0.042, 0.1), (0.047, 0.11), (0.044, 0.128), (0.03, 0.13)]


def leg(B, F, x, z, top, k=1.0, seg=14):
    """A turned leg in a brass cup, `top` high."""
    e = (top - 0.12) / (LEG[-1][1] - 0.12)
    B.lathe(FRAME, F, [(r * k, 0.12 + (h - 0.12) * e) for r, h in LEG], x, 0, z, seg, tall=True)
    B.lathe(BRASS, F, [(r * k, h) for r, h in CUP], x, 0, z, seg, hard=50)


def chair():
    """The club's chair: walnut and green hide, buttoned inside its back, brass nailed all round, a pull on the crest."""
    B = Build('corner', 21)
    F = X()
    # The back legs run up into the posts, leaning away from the table above the seat and splayed below it.
    lean = [(0.0, 0.62), (0.5, 0.53), (0.95, 0.475), (1.25, 0.485), (1.8, 0.56), (2.42, 0.685)]
    side = curve([(0, y, z) for y, z in lean], 18)
    ys, zs = [p.y for p in side], [p.z for p in side]
    back = lambda y: float(np.interp(y, ys, zs))
    bow = lambda x: -0.055 * (x / 0.54) ** 2
    for sx in (-1, 1):
        fr = []
        for i, p in enumerate(side):
            t = (side[min(i + 1, 18)] - side[max(i - 1, 0)]).normalized()
            k = float(np.interp(p.y, (0, 0.8, 1.2, 2.45), (0.68, 1.0, 1.0, 0.78)))
            fr.append((Vector((sx * 0.55, p.y, p.z + bow(0.54))), Vector((1, 0, 0)), Vector((1, 0, 0)).cross(t), (k, k)))
        sweep(B, FRAME, F, rrect(0.1, 0.11, 0.028), fr)
        leg(B, F, sx * 0.6, -0.5, 0.86)
        B.block(FRAME, F, sx * 0.6 - 0.068, sx * 0.6 + 0.068, 0.85, 1.035, -0.568, -0.432, 0.012, 'y')
        B.lathe(BRASS, F.at(sx * 0.6, 0.945, -0.568, pitch=-math.pi / 2), [(0.0, 0.0), (0.036, 0.0), (0.036, 0.006), (0.024, 0.012), (0.02, 0.008), (0.012, 0.016), (0.0, 0.018)][1:], seg=12)
        # Side stretchers, and one across between them.
        a, b = Vector((sx * 0.6, 0.36, -0.5)), Vector((sx * 0.55, 0.4, back(0.4) + bow(0.54)))
        B.tube(FRAME, F, [a.lerp(b, t) for t in (0, 0.25, 0.5, 0.75, 1)], 0.024, 8)
    B.tube(FRAME, F, [(-0.577, 0.38, 0.02), (0.577, 0.38, 0.02)], 0.022, 8)
    # The crest: a camel back that swells in the middle.
    fr = []
    for i in range(25):
        x = -0.63 + 1.26 * i / 24
        t = x / 0.63
        y = 2.43 + 0.085 * math.cos(math.pi * t) + 0.02 * t * t
        up = Vector((0, 1, 0.2)).normalized()
        k = 1.0 + 0.32 * max(0.0, math.cos(math.pi * t * 0.5)) ** 2
        dy = -0.085 * math.pi / 0.63 * math.sin(math.pi * t)
        T = Vector((1, dy, 0)).normalized()
        n = T.cross(up).normalized()
        fr.append((Vector((x, y, back(2.42) + bow(x) + 0.012)), n.cross(T).normalized(), n, (k, 1.0)))
    sweep(B, FRAME, F, rrect(0.115, 0.1, 0.035, 4), fr)
    B.block(FRAME, F, -0.5, 0.5, 1.3, 1.38, back(1.34) - 0.075, back(1.34) + 0.005, 0.015, 'x')
    # The pull: a round plate and a hanging ring.
    y, z = 2.525, back(2.42) + 0.058
    B.lathe(BRASS, F.at(0, y, z, pitch=math.pi / 2), [(0.046, 0.0), (0.046, 0.006), (0.034, 0.012), (0.016, 0.014), (0.014, 0.03), (0.02, 0.036), (0.0, 0.044)], seg=16)
    B.tube(BRASS, F, [(0.05 * math.sin(a), y - 0.052 + 0.05 * math.cos(a), z + 0.024 + 0.008 * (1 - math.cos(a))) for a in (2 * math.pi * i / 18 for i in range(18))], 0.0075, 6, closed=True)
    # The padded back: buttoned toward the sitter, plain and full behind.
    x1, y0, y1 = 0.5, 1.375, 2.41
    a_, b_ = 2 * x1 / 4, (y1 - y0) / 3

    # Its top follows the crest.
    rise = lambda x: 2.43 + 0.085 * math.cos(math.pi * x / 0.63) - 0.0575 * (1.0 + 0.32 * max(0.0, math.cos(math.pi * x / 1.26)) ** 2) + 0.02

    def pad(front):
        def fn(u, v):
            x = (u * 2 - 1) * x1
            y = y0 + v * (rise(x) - y0)
            e = (1 - abs(u * 2 - 1) ** 7) * (1 - abs(v * 2 - 1) ** 9)
            e = max(0.0, e) ** 0.5
            zc = back(y) + bow(x) - 0.03
            if not front:
                return x, y, zc + 0.012 + 0.055 * e
            p, q = u * 4 + v * 3 / 2, u * 4 - v * 3 / 2
            h = (abs(math.sin(math.pi * p)) * abs(math.sin(math.pi * q))) ** 0.45
            fade = min(1, min(u, 1 - u) / 0.1) * min(1, min(v, 1 - v) / 0.1)
            return x, y, zc - 0.012 - 0.075 * e - (h - 0.72) * 0.085 * fade
        return fn
    B.grid(HIDE, F, pad(True), 24, 24, 2 * x1, y1 - y0, (0, 0, -1))
    B.grid(HIDE, F, pad(False), 10, 12, 2 * x1, y1 - y0, (0, 0, 1))
    e = 0.035
    top = [(x, rise(x) - 0.02 - e) for x in np.linspace(-x1 + e, x1 - e, 15)]
    ring = [(-x1 + e, y0 + e), (-x1 + e, 1.9)] + top + [(x1 - e, 1.9), (x1 - e, y0 + e)]
    for front in (True, False):
        s = -1 if front else 1
        for p, _ in along(ring, 0.082, True):
            u, v = (p.x / x1 + 1) / 2, (p.y - y0) / (rise(p.x) - y0)
            nail(B, F, Vector(pad(front)(u, v)) + Vector((0, 0, s * 0.002)), (0, 0.0, s))
    # The seat: a full cushion over a moulded rail.
    rail = [(-0.05, 0.855), (-0.01, 0.855)] + round_(-0.01, 0.872, 0.017, -90, 90, 4) + [(-0.008, 0.892), (-0.008, 0.985)] + cyma(-0.008, 0.985, 0.02, 0.035, 4) + [(0.012, 1.03), (-0.06, 1.03)]
    clear = {'back': ((-0.56, 0.45), (0.56, 0.45), 0.075, 0.075), 'right': ((0.56, 0.45), (0.655, -0.555), 0.09, 0.075),
             'front': ((0.655, -0.555), (-0.655, -0.555), 0.14, 0.14), 'left': ((-0.655, -0.555), (-0.56, 0.45), 0.075, 0.09)}
    for a, b, ga, gb in clear.values():
        B.run(FRAME, F, rail, between(a, b, ga, gb))
    seat = corners([(-0.575, 0.46), (0.575, 0.46), (0.67, -0.57), (-0.67, -0.57)], 0.1, 5)
    dome = [(0.0, 0.215), (0.3, 0.21), (0.55, 0.198), (0.75, 0.178), (0.88, 0.15), (0.95, 0.122), (0.985, 0.09), (1.0, 0.055), (0.995, 0.015), (0.985, 0.0)]
    soft(B, HIDE, F, seat, dome, 1.028)
    for p, t in along(corners([(-0.572, 0.457), (0.572, 0.457), (0.667, -0.567), (-0.667, -0.567)], 0.1, 5), 0.082, True):
        if abs(p.x) > 0.5 and p.y > 0.36:     # behind the posts
            continue
        nail(B, F, (p.x, 1.055, p.y), (-t.y, 0, t.x) if (-t.y * p.x + t.x * p.y) > 0 else (t.y, 0, -t.x))
    return B


def printed(B, F, outline, rings, y0, region):
    """A cushion of printed cotton: the picture lies flat over its top and hangs down its sides."""
    u0, v0, u1, v1 = region
    n = len(outline)
    mid = Vector((sum(p[0] for p in outline) / n, sum(p[1] for p in outline) / n))
    off = [Vector(p) - mid for p in outline]
    wide = max(abs(o.x) for o in off) * 1.12, max(abs(o.y) for o in off) * 1.12
    pt = lambda i, k: Vector((mid.x + off[i].x * rings[k][0], y0 + rings[k][1], mid.y + off[i].y * rings[k][0]))
    drop = lambda k: rings[k][0] if k == 0 or rings[k][1] > 0.13 else 0.93 + (0.13 - rings[k][1]) * 1.2
    uv = lambda i, k: (u0 + (u1 - u0) * (0.5 + 0.5 * off[i].x * drop(k) / wide[0]), v0 + (v1 - v0) * (0.5 - 0.5 * off[i].y * drop(k) / wide[1]))
    G = [[pt(i, k) for i in range(n)] for k in range(len(rings))]

    def nrm(i, k):
        if k == 0:
            return Vector((0, 1, 0))
        q = (G[k][(i + 1) % n] - G[k][i - 1]).cross(G[min(k + 1, len(rings) - 1)][i] - G[max(k - 1, 0)][i])
        return (q if q.dot(Vector((off[i].x, 0.5, off[i].y))) > 0 else -q).normalized()
    m = M('art', rough=0.92)
    for k in range(len(rings) - 1):
        for i in range(n):
            j = (i + 1) % n
            ix = [(i, k), (j, k), (j, k + 1), (i, k + 1)] if k else [(i, 0), (j, 1), (i, 1)]
            B.poly(m, F, [G[b][a] for a, b in ix], [nrm(a, b) for a, b in ix], [uv(a, b) for a, b in ix])


def quilt(B, T, w, h, region, puff, back, cord):
    """A flat back cushion facing +z: the picture before, `back` behind, a `cord` round it."""
    u0, v0, u1, v1 = region

    def at(u, v, s):
        a, b = u * 2 - 1, v * 2 - 1
        k = max(0.0, (1 - abs(a) ** 5) * (1 - abs(b) ** 5)) ** 0.5
        return Vector((a * w / 2, b * h / 2, puff * k if s > 0 else -0.02 * k))
    for s, q, m in ((1, 10, M('art', rough=0.92)), (-1, 5, back)):
        G = [[at(i / q, j / q, s) for i in range(q + 1)] for j in range(q + 1)]
        N = [[(G[j][min(i + 1, q)] - G[j][max(i - 1, 0)]).cross(G[min(j + 1, q)][i] - G[max(j - 1, 0)][i]) * s for i in range(q + 1)] for j in range(q + 1)]
        for j in range(q):
            for i in range(q):
                ix = ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))
                uv = [(u0 + (u1 - u0) * (0.02 + 0.96 * a / q), v0 + (v1 - v0) * (0.02 + 0.96 * b / q)) for a, b in ix]
                B.poly(m, T, [G[b][a] for a, b in ix], [N[b][a] for a, b in ix], uv)
    B.tube(cord, T, [(x, y, 0) for x, y in ((p[0], p[1]) for p in corners([(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)], 0.03, 3))], 0.013, 6, closed=True)


class Bench:
    """Enough of a Room for the parts of lit_parts.py: the game lights furniture itself, so lamps are left out."""

    def __init__(self, B):
        self.P = self.S = B
        self.rnd = random.Random(3)

    def lamp(self, *a):
        pass

    def halo(self, *a):
        pass


def turned(B, F, path, bits, seg=12):
    """Turned work along a line, straight or bent. Each bit is (length, radii at even steps along it, finish)."""
    P = [Vector(p) for p in path]
    run = [0.0]
    for a, b in zip(P, P[1:]):
        run.append(run[-1] + (b - a).length)
    k = run[-1] / sum(b[0] for b in bits)

    def at(s):
        i = max(0, min(len(P) - 2, int(np.searchsorted(run, s, 'right')) - 1))
        t = (s - run[i]) / max(1e-9, run[i + 1] - run[i])
        a = (P[i] - P[i - 1]).normalized() if i else (P[1] - P[0]).normalized()
        b = (P[i + 1] - P[i]).normalized()
        c = (P[i + 2] - P[i + 1]).normalized() if i < len(P) - 2 else b
        return P[i].lerp(P[i + 1], t), (a.lerp(b, min(1, 0.5 + t)) if t < 0.5 else b.lerp(c, t - 0.5)).normalized()
    s0 = 0.0
    for ln, radii, m in bits:
        ln *= k
        n = len(radii) - 1
        rows = []
        for i, r in enumerate(radii):
            o, t = at(s0 + ln * i / n)
            u = t.cross(Vector((0, 0, 1)) if abs(t.z) < 0.8 else Vector((1, 0, 0))).normalized()
            v = t.cross(u)
            lean = (radii[min(i + 1, n)] - radii[max(i - 1, 0)]) / (ln / n * (min(i + 1, n) - max(i - 1, 0)))
            rows.append([(o + (u * math.cos(a) + v * math.sin(a)) * r, u * math.cos(a) + v * math.sin(a) - t * lean) for a in (2 * math.pi * j / seg for j in range(seg))])
        # the grain runs along it, and round it without a break but for one seam
        c, jit, girth = B.chart(m.dens), B.jit(), 2 * math.pi * sum(radii) / len(radii) / seg
        for i, (p, q) in enumerate(zip(rows, rows[1:])):
            for j in range(seg):
                e = (j + 1) % seg
                uv = [(s0 + ln * a / n, girth * b) for a, b in ((i, j), (i, j + 1), (i + 1, j + 1), (i + 1, j))]
                B.poly(m, F, [p[j][0], p[e][0], q[e][0], q[j][0]], [p[j][1], p[e][1], q[e][1], q[j][1]], [(u + jit[0], v + jit[1]) for u, v in uv], c, uv)
        s0 += ln


def disc(B, F, m, r0, r1, y, n=36, uvk=1.6):
    for i in range(n):
        a, b = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n
        P = [(r1 * math.cos(a), y, r1 * math.sin(a)), (r1 * math.cos(b), y, r1 * math.sin(b))] + ([(r0 * math.cos(b), y, r0 * math.sin(b)), (r0 * math.cos(a), y, r0 * math.sin(a))] if r0 else [(0, y, 0)])
        B.poly(m, F, P, (0, 1, 0), [(p[0] * uvk + 0.7, p[2] * uvk + 2.2) for p in P])


CHAIR_R, CHAIR_SCALE, SIDE_D = 5.74, 0.8, 5.95     # as in chairs.ts and sideTables.ts
GOLD = M('plain', '#d9b260', 0.32, 1.0)
WINE = dyed('leather', '#571c1d', 0.9)
SIDE_T = 1.18                                      # the side table's top above the floor
# Where things stand on it, as in sideTables.ts: from its middle, -x toward its player.
AT = dict(purse=(-0.46, 0.4), service=(0.42, 0.1), side=(0.52, -0.58), dice=(0.49, 0.2))


def tray(B, F, w, d, h, hide):
    """A walnut tray lined in hide: sides that lean out under a brass bead, and a brass handle at each end."""
    a, b = w / 2 - 0.022, d / 2 - 0.022
    sq = [(-a, b), (a, b), (a, -b), (-a, -b)]
    B.run(FRAME2, F, [(-0.01, 0.0), (0.0, 0.004), (0.0, 0.016), (0.004, 0.02), (0.016, h - 0.012)], sq, closed=True)
    B.run(BRASS, F, round_(0.008, h - 0.008, 0.0095, -30, 210, 7), sq, closed=True)
    B.run(FRAME2, F, [(0.0, h - 0.012), (-0.012, 0.016)], sq, closed=True)
    up = F.at(0, 0.016, 0, pitch=-math.pi / 2)
    a, b = a - 0.011, b - 0.011
    for i in range(4):
        for j in range(3):
            q = lambda u, v: (-a + 2 * a * u / 4, -b + 2 * b * v / 3, 0)
            P = [q(i, j), q(i + 1, j), q(i + 1, j + 1), q(i, j + 1)]
            B.poly(hide, up, P, (0, 0, 1), [(p[0] + 1.3, p[1] + 0.6) for p in P])
    B.frame(GOLD, F.at(0, 0.0172, 0, pitch=-math.pi / 2), -a, a, -b, b, [(0.028, 0.0), (0.034, 0.0)])
    for s in (-1, 1):
        x = s * (w / 2 + 0.002)
        B.tube(BRASS, F, [(x - s * 0.006, h - 0.018, -0.085), (x + s * 0.012, h - 0.004, -0.083), (x + s * 0.02, h + 0.022, -0.066), (x + s * 0.022, h + 0.032, -0.03), (x + s * 0.022, h + 0.033, 0.03), (x + s * 0.02, h + 0.022, 0.066), (x + s * 0.012, h - 0.004, 0.083), (x - s * 0.006, h - 0.018, 0.085)], 0.0072, 6)


def ware():
    """What the tea things and the dice stand on, each on its own corner's table: a slatted tea boat, a turned dish lined
    in hide, and a stand for the spare cups. Placed from the middle of the room."""
    B = Build('corner', 9)
    for q in range(4):
        a = q * math.pi / 2
        c = (math.sin(a) + math.cos(a)) * SIDE_D, (math.cos(a) - math.sin(a)) * SIDE_D
        F = X().at(c[0], FLOOR_Y + SIDE_T, c[1], yaw=a)
        if q == 1:
            V = F.at(AT['service'][0] + 0.02, 0, AT['service'][1])
            w, d = 0.45, 0.35
            sq = [(-w, d), (w, d), (w, -d), (-w, -d)]
            B.run(FRAME, V, [(-0.012, 0.0), (0.0, 0.004), (0.0, 0.034)] + round_(-0.012, 0.046, 0.012, 0, 90, 4) + [(-0.05, 0.058), (-0.055, 0.053), (-0.055, 0.012)], sq, closed=True)
            B.quad(FRAME2.stain(0.35), V, (-w + 0.05, 0.012, d - 0.05), (w - 0.05, 0.012, d - 0.05), (w - 0.05, 0.012, -d + 0.05), (-w + 0.05, 0.012, -d + 0.05), 'x', (0, 1, 0))
            n = 10
            for k in range(n):
                z = (-0.5 + (k + 0.5) / n) * 2 * (d - 0.055)
                B.block(FRAME.stain(1.0 if k % 2 else 0.88), V, -w + 0.05, w - 0.05, 0.03, 0.05, z - 0.0245, z + 0.0245, 0.007, 'x', 'x-x+y-')
            for sx in (-1, 1):
                for sz in (-1, 1):
                    nail(B, V, (sx * (w - 0.025), 0.058, sz * (d - 0.025)), (0, 1, 0), 0.011)
        elif q == 2:
            V = F.at(AT['dice'][0], 0, AT['dice'][1])
            k = 1.45
            B.lathe(FRAME, V, [(0.27 * k, 0.0), (0.29 * k, 0.004), (0.3 * k, 0.012), (0.322 * k, 0.034), (0.336 * k, 0.062)], seg=48)
            B.lathe(BRASS, V, round_(0.331 * k, 0.07, 0.011, -40, 200, 7), seg=48)
            B.lathe(FRAME, V, [(0.322 * k, 0.066), (0.3 * k, 0.024), (0.296 * k, 0.016)], seg=48)
            n = 36
            for (r0, r1) in ((0, 0.15 * k), (0.15 * k, 0.297 * k)):
                for i in range(n):
                    e0, e1 = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n
                    P = [(r1 * math.cos(e0), r1 * math.sin(e0), 0), (r1 * math.cos(e1), r1 * math.sin(e1), 0)] + ([(r0 * math.cos(e1), r0 * math.sin(e1), 0), (r0 * math.cos(e0), r0 * math.sin(e0), 0)] if r0 else [(0, 0, 0)])
                    B.poly(WINE, V.at(0, 0.0155, 0, pitch=-math.pi / 2), P, (0, 0, 1), [(p[0] + 0.7, p[1] + 2.2) for p in P])
            B.lathe(GOLD, V, [(0.272 * k, 0.0168), (0.266 * k, 0.0168)], seg=48)
        else:
            V = F.at(AT['service'][0], 0, AT['service'][1])
            B.lathe(FRAME, V, [(0.262, 0.0), (0.284, 0.004)] + round_(0.279, 0.02, 0.012, -60, 60, 6) + [(0.276, 0.036)], seg=36)
            B.lathe(BRASS, V, [(0.276, 0.036), (0.274, 0.041), (0.258, 0.041), (0.256, 0.0395)], seg=36)
            B.lathe(FRAME2, V, [(0.256, 0.0395), (0.0, 0.0395)], seg=36)
    return B


def side_table():
    """The table at each player's elbow: walnut with a green hide top tooled in gold, on turned legs."""
    B = Build('corner', 33)
    rnd = random.Random(5)
    F = X()
    T, H = SIDE_T, 1.0
    up = lambda y: F.at(0, y, 0, pitch=-math.pi / 2)        # its x and y lie on a level y, its z points up
    sq = lambda h: [(-h, h), (h, h), (h, -h), (-h, -h)]
    edge = [(-0.09, T - 0.1), (-0.035, T - 0.1)] + cyma(-0.035, T - 0.095, 0.03, 0.035, 5) + round_(-0.02, T - 0.03, 0.03, -60, 90, 6)
    B.run(FRAME, F, edge, sq(H), closed=True)
    B.frame(FRAME, up(T), -H, H, -H, H, [(0.02, 0.0), (0.185, 0.0), (0.19, -0.006)])
    n = 8                                                    # enough corners to carry the shade of what stands on it
    for i in range(n):
        for j in range(n):
            q = lambda a, b: (-0.81 + 1.62 * a / n, -0.81 + 1.62 * b / n, 0)
            P = [q(i, j), q(i + 1, j), q(i + 1, j + 1), q(i, j + 1)]
            B.poly(HIDE, up(T - 0.005), P, (0, 0, 1), [(p[0] + 3.1, p[1] + 1.7) for p in P])
    for a, b in ((0.235, 0.249), (0.262, 0.267)):
        B.frame(GOLD, up(T - 0.0035), -H, H, -H, H, [(a, 0.0), (b, 0.0)])
    # A key at each corner, inside the lines.
    w, g = 0.0085, 0.034
    for sx in (-1, 1):
        for sy in (-1, 1):
            path = [(0, 5), (0, 0), (5, 0), (5, 3.4), (1.7, 3.4), (1.7, 1.7), (3.4, 1.7)]
            for (a, b), (c, d) in zip(path, path[1:]):
                x0, x1, y0, y1 = min(a, c) * g, max(a, c) * g + w, min(b, d) * g, max(b, d) * g + w
                o = 0.69
                P = [(sx * (o - x), sy * (o - y), 0) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]
                B.poly(GOLD, up(T - 0.0035), P, (0, 0, 1))
    # Brass at the corners of the top, held by a screw on each side.
    proud = [(a + 0.006, y) for a, y in edge[2:]]
    for sx, sz in ((-1, 1), (1, 1), (1, -1), (-1, -1)):
        c = Vector((sx * H, sz * H))
        i = sq(H).index((sx * H, sz * H))
        before, after = Vector(sq(H)[i - 1]), Vector(sq(H)[(i + 1) % 4])
        B.run(BRASS, F, proud, [tuple(c + (before - c).normalized() * 0.17), tuple(c), tuple(c + (after - c).normalized() * 0.17)])
        a, b = 0.17, 0.05
        for P in ([(0, 0), (a, 0), (a - 0.03, b), (b, b)], [(0, 0), (0, a), (b, a - 0.03), (b, b)]):
            B.poly(BRASS, up(T + 0.004), [(sx * (H - 0.012 - x), -sz * (H - 0.012 - y), 0) for x, y in P], (0, 0, 1))
        for x, y in ((0.115, 0.024), (0.024, 0.115)):
            nail(B, F, (sx * (H - 0.012 - x), T + 0.004, sz * (H - 0.012 - y)), (0, 1, 0), 0.011)
    # The apron, with a drawer on every side.
    h = H - 0.13
    for k in range(4):
        a, b = sq(h)[k], sq(h)[(k + 1) % 4]
        B.run(FRAME, F, [(-0.05, T - 0.33)] + round_(0.0, T - 0.318, 0.012, -90, 90, 4) + [(0.0, T - 0.3), (0.0, T - 0.2), (0.0, T - 0.1)], between(a, b, 0.08, 0.08))
    for k in range(4):
        W = F.at(0, 0, 0, yaw=k * math.pi / 2).at(0, 0, h)
        B.frame(BRASS, W, -0.56, 0.56, T - 0.278, T - 0.128, [(0.0, 0.0), (0.0, 0.006), (0.007, 0.006), (0.007, 0.0)])
        B.quad(FRAME2, W, (-0.553, T - 0.271, 0.002), (0.553, T - 0.271, 0.002), (0.553, T - 0.135, 0.002), (-0.553, T - 0.135, 0.002), 'x', (0, 0, 1))
        for x in (-0.3, 0.3):
            B.lathe(BRASS, W.at(x, T - 0.203, 0.002, pitch=math.pi / 2), [(0.034, 0.0), (0.034, 0.005), (0.015, 0.01), (0.011, 0.022), (0.024, 0.034), (0.021, 0.046), (0.0, 0.052)], seg=12)
    for sx in (-1, 1):
        for sz in (-1, 1):
            x, z = sx * (H - 0.13), sz * (H - 0.13)
            leg(B, F, x, z, T - 0.33, 1.12)
            B.block(FRAME, F, x - 0.072, x + 0.072, T - 0.335, T - 0.098, z - 0.072, z + 0.072, 0.012, 'y', 'y+')
    # A shelf below, with something to read.
    s = H - 0.15
    B.block(FRAME, F, -s, s, 0.3, 0.35, -s, s, 0.014, 'x')
    y = 0.35
    for i, (w_, d_, t_, dye) in enumerate(((0.62, 0.86, 0.11, '#5a1d1a'), (0.54, 0.76, 0.085, '#1f3f58'), (0.46, 0.66, 0.1, '#7a4a20'))):
        V = F.at(0.22 + rnd.uniform(-0.03, 0.03), y, 0.1, yaw=0.35 + rnd.uniform(-0.3, 0.3))
        hide = dyed('leather', dye)
        for y0, y1 in ((0, 0.012), (t_ - 0.012, t_)):
            B.block(hide, V, -w_ / 2, w_ / 2, y0, y1, -d_ / 2, d_ / 2, 0.004, 'z')
        B.block(PAGES, V, -w_ / 2 + 0.02, w_ / 2 - 0.02, 0.012, t_ - 0.012, -d_ / 2 + 0.02, d_ / 2 - 0.02, 0.001, 'z', 'y+y-')
        B.block(hide, V, -w_ / 2 - 0.012, -w_ / 2 + 0.03, 0, t_, -d_ / 2, d_ / 2, 0.012, 'z')
        for zz in (-0.32, -0.12, 0.12, 0.32):
            B.block(GOLD, V, -w_ / 2 - 0.0145, -w_ / 2 + 0.01, 0.006, t_ - 0.006, zz * d_ - 0.006, zz * d_ + 0.006, 0.002, 'y')
        B.frame(GOLD, V.at(0, t_ + 0.0012, 0, pitch=-math.pi / 2), -w_ / 2, w_ / 2, -d_ / 2, d_ / 2, [(0.05, 0.0), (0.057, 0.0)])
        y += t_
    # The tray for the player's gold.
    tray(B, F.at(AT['purse'][0] - 0.01, T, AT['purse'][1]), 0.84, 0.72, 0.072, WINE)
    return B


SET = dict(chair=chair, side=side_table, ware=ware)
# Where each room's furniture is built. Each file has a SET: chair, side and ware, and may have a lamp for over the table.
FILES = {'private-club': 'lit_set', 'jaipur': 'lit_haveli_set', 'hk-teahouse': 'lit_teahouse_set', 'tokyo-janso': 'lit_janso_set',
         'al-fahidi-majlis': 'lit_fahidi_set', 'tokyo': 'lit_tokyo_set', 'taipei': 'lit_taipei_set', 'dubai': 'lit_dubai_set',
         'new-york': 'lit_newyork_set', 'shanghai': 'lit_shanghai_set',
         'modern-luxury': 'lit_penthouse_set', 'kyoto': 'lit_kyoto_set', 'imperial': 'lit_imperial_set'}


def pieces(room_id):
    return importlib.import_module(FILES[room_id]).SET if room_id in FILES else {}


def says(room_id):
    """What the game must know of a piece besides its shapes, where its file says something (see PieceFile in furniture.ts)."""
    return getattr(importlib.import_module(FILES[room_id]), 'SAYS', {})


def sheets_of(room_id, tex):
    """The room's drawings, for what is printed or inlaid on its furniture."""
    art = room_id + '-art'
    return dict(art=art) if os.path.exists(os.path.join(tex, art + '.webp')) else {}


class Piece:
    """What lit_build.write() needs of a room."""

    def __init__(self, B):
        self.S, self.P = Build('map'), B


def standing(room_id, mats, info, only=('chair', 'side')):
    """Every piece where it stands in the room, for the shade it leaves on the floor."""
    out = []
    for name, make in pieces(room_id).items():
        if name not in only:
            continue
        B = make()
        for s in set(B.slot) - set(mats):
            mats[s] = L.material(s, info['tex'], info, sheets_of(room_id, info['tex']))
        ob, _ = L.mesh(name, B, lambda s: s not in L.UNLIT and s not in L.CLEAR and s != 'paint', mats, info)
        for i in range(4):
            a = i * math.pi / 2
            if name == 'chair':
                m = Matrix.Translation((math.sin(a) * CHAIR_R, FLOOR_Y, math.cos(a) * CHAIR_R)) @ Matrix.Rotation(a, 4, 'Y') @ Matrix.Scale(CHAIR_SCALE, 4)
            else:
                d = Vector((math.sin(a) + math.sin(a + math.pi / 2), 0, math.cos(a) + math.cos(a + math.pi / 2))) * SIDE_D
                m = Matrix.Translation((d.x, FLOOR_Y, d.z)) @ Matrix.Rotation(a, 4, 'Y')
            o = ob if i == 0 else ob.copy()
            if i:
                bpy.context.scene.collection.objects.link(o)
            turn = Matrix(((1, 0, 0, 0), (0, 0, -1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))      # y up to z up
            o.matrix_world = turn @ m @ turn.inverted()
            out.append(o)
    return out


def sky(sc, v):
    n = sc.world.node_tree.nodes['Background']
    n.inputs[0].default_value, n.inputs[1].default_value = (1, 1, 1, 1), v


def scene(room_id, B, tex, bare=False):
    """The piece on its own; `bare` leaves out what is laid over its surfaces, which would shade them."""
    sc = L.reset()
    info = json.load(open(os.path.join(tex, 'scans.json')))
    info['tex'] = tex
    mats = {s: L.material(s, tex, info, sheets_of(room_id, tex)) for s in set(B.slot)}
    L.mesh('piece', B, lambda s: s not in L.CLEAR and not (bare and s == 'paint'), mats, info)
    L.unseen(L.mesh('glass', B, lambda s: s in L.CLEAR, mats, info)[0])
    return sc, info


def make(room_id, out, tex, samples=192):
    made = {}
    for name, fn in pieces(room_id).items():
        B = fn()
        sc, info = scene(room_id, B, tex, True)
        sky(sc, 1.0)
        if name == 'ware':
            standing(room_id, {}, info, ('side',))
        specks, count, rows = L.probes(B)
        sc.cycles.max_bounces = sc.cycles.diffuse_bounces = 1
        a = L.even(B, L.bake(sc, specks, samples, L.WIDE, rows)[::-1].reshape(-1, 3)[:count])
        a = np.clip(a.mean(1), 0, 1)
        # What glows was not asked how much light it gets.
        lit = np.repeat(np.array([s not in L.UNLIT for s in B.slot]), np.array(B.count))
        a, some = np.ones(len(lit)), a
        a[lit] = some
        # Little comes from below: the floor is dark, and what faces it more so.
        up = np.array(B.nrm)[:, 1]
        a *= 0.3 + 0.7 * np.clip((up + 1.0) / 1.0, 0, 1)
        light = np.concatenate([np.repeat(np.round(L.enc(a) * 255)[:, None], 3, 1), np.zeros((len(a), 1))], 1)
        path = os.path.join(out, 'piece.json')
        L.write(path, Piece(B), info, None, light, {})
        made[name] = dict(json.load(open(path)), **says(room_id).get(name, {}))
        os.remove(path)
    with open(os.path.join(out, f'{room_id}.set.json'), 'w') as f:
        json.dump(made, f, separators=(',', ':'))
    print('set', os.path.getsize(os.path.join(out, f'{room_id}.set.json')) // 1024, 'KB')


def view(room_id, out, tex, samples, only=None):
    for name, fn in pieces(room_id).items():
        if only and name != only:
            continue
        sc, info = scene(room_id, fn(), tex)
        sky(sc, 0.12)
        if name == 'ware':
            standing(room_id, {}, info, ('side',))
        from room_build import plane
        import room_kit as OLD
        plane('floor', 20, {'ware': FLOOR_Y, 'lamp': -8.0}.get(name, 0.0), OLD.mat_plain('floor', '#3a2418', 0.4))
        L.lamp(sc, dict(kind='AREA', at=Vector((-2.5, 5, -2.5)), to=Vector((0, 1, 0)), x=Vector((1, 0, 0)), color='#ffe0b4', power=420, size=(1.6, 1.6)))
        L.lamp(sc, dict(kind='AREA', at=Vector((4, 3, 3.5)), to=Vector((0, 1, 0)), x=Vector((1, 0, 0)), color='#ffd9b0', power=160, size=(2, 2)))
        sc.cycles.samples = samples
        sc.render.resolution_x = sc.render.resolution_y = int(os.environ.get('VIEW_SIZE', 700))
        sc.render.image_settings.file_format = 'JPEG'
        sc.view_settings.view_transform = 'Standard'
        shots = {'chair': [((2.4, 2.6, 3.6), (0, 1.25, 0)), ((-2.0, 2.4, -3.4), (0, 1.25, 0))], 'side': [((2.6, 3.2, 3.4), (0, 0.8, 0)), ((-1.5, 2.6, 1.9), (-0.4, 1.15, 0.35))],
                 'ware': [((6.4, 1.2, -3.9), (6.2, -0.35, -5.95)), ((-5.8, 1.2, -4.0), (-6.0, -0.35, -6.1)), ((-5.6, 1.0, 4.0), (-6.0, -0.35, 5.8)), ((6.0, 1.2, 8.1), (6.0, -0.35, 5.95))],
                 'lamp': [((0.0, -2.0, 7.6), (0, 0.9, 0)), ((2.2, -0.9, 3.4), (0.4, 0.5, 0))]}[name]
        for i, (p, to) in enumerate(shots):
            cam = L.look(sc, p, to, 38)
            sc.render.filepath = os.path.join(out, f'set-{name}{i}.jpg')
            bpy.ops.render.render(write_still=True)
            bpy.data.objects.remove(cam)


if __name__ == '__main__':
    a = sys.argv[1:]
    os.makedirs(a[2], exist_ok=True)
    if a[0] == 'view':
        view(a[1], a[2], a[3], int(a[4]), *a[5:])
    else:
        make(a[1], a[2], a[3])
