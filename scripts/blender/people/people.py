"""Builds the five regulars for the game:   python people.py NAME OUT_DIR [plain]
NAME is mei, rex, hiro, lucky or amara. Writes NAME.person.json (all of a figure's shapes, packed as src/render/packed.ts
reads them) and NAME-skin.webp. `plain` lets the clothes settle on the coarse mesh, which takes seconds instead of a minute.
Everything is worked out in metres with z up and the face towards -y, and written with y up and the face towards +z."""
import base64
import json
import math
import os
import pickle
import random
import sys
import time

import bpy
import numpy as np
from mathutils import Vector

import body
import cast
import hair
import human
import pose
import props
import wear

CHIN = 5296                                                                 # the corner of the body at the foot of the chin
STEP = 1 / 16000                                                            # metres a step: a sixteenth of a millimetre
LAMP = np.array([0.0, -1.925, 1.95])                                        # the lamp over the table, as the figure sees it: 5.62 and 5.7 of the room's units at 2.92 a metre
CLOTHS = ['main', 'turn', 'tee', 'rib', 'button', 'hat', 'band', 'legs', 'shoe', 'metal', 'dark', 'stalk', 'jade', 'pearl', 'tie', 'fan']     # sixteen at most


def unit(n):
    return n / np.maximum(np.linalg.norm(n, axis=-1, keepdims=True), 1e-12)


def tris(q):
    """Four-sided faces as pairs of triangles (a face whose last corner repeats another is one triangle)."""
    q = np.asarray(q); a, b = q[:, [0, 1, 2]], q[:, [0, 2, 3]]; t = np.concatenate([a, b], 1).reshape(-1, 3)
    return t[(t[:, 0] != t[:, 1]) & (t[:, 1] != t[:, 2]) & (t[:, 0] != t[:, 2])]


class Part:
    """Corners `v` with normals `n`, triangles `f`, picture places `uv`, and by corner: how much follows the head, a number, and offsets."""

    def __init__(self, v, n, f, uv=None, head=0.0, id=0, **offsets):
        self.v = np.asarray(v, 'f8'); self.n = unit(np.asarray(n, 'f8')); self.f = np.asarray(f, 'i4'); k = len(self.v)
        self.uv = np.zeros((k, 2)) if uv is None else np.asarray(uv, 'f8'); self.head = np.broadcast_to(np.asarray(head, 'f8'), k).copy()
        self.id = np.broadcast_to(np.asarray(id, 'f8'), k).copy(); self.offsets = {a: np.asarray(o, 'f8') for a, o in offsets.items()}; self.ao = np.ones(k); self.lamp = np.ones(k)

    @staticmethod
    def join(parts):
        at = np.cumsum([0] + [len(p.v) for p in parts]); c = lambda k: np.concatenate([getattr(p, k) for p in parts])
        q = Part(c('v'), c('n'), np.concatenate([p.f + a for p, a in zip(parts, at)]), c('uv'), c('head'), c('id'))
        for k in {k for p in parts for k in p.offsets}: q.offsets[k] = np.concatenate([p.offsets.get(k, np.zeros((len(p.v), 3))) for p in parts])
        return q

    def keep(self, faces):
        f = self.f[faces]; used = np.unique(f); at = np.full(len(self.v), -1); at[used] = np.arange(len(used))
        q = Part(self.v[used], self.n[used], at[f], self.uv[used], self.head[used], self.id[used], **{k: o[used] for k, o in self.offsets.items()}); q.ao, q.lamp = self.ao[used], self.lamp[used]; return q


# ---------------------------------------------------------------- light that is worked out once

def light(parts, solid, thin=(), rays=44, reach=0.22, seed=2, off=0.0012, through=0.35):
    """How open every corner lies to the light around it (`ao`), and how much of the lamp over the table it sees (`lamp`).
    `solid` stops light; `thin` (hair) lets part of it `through`."""
    rnd = np.random.default_rng(seed); u = rnd.normal(size=(rays, 3)); D = unit(u)
    disc = [LAMP + np.array([math.cos(a) * r, math.sin(a) * r, 0]) for r, k in ((0.10, 3), (0.24, 7)) for a in np.arange(k) * 2 * math.pi / k]
    T = [wear.tree(p.v, p.f) for p in solid]; H = [wear.tree(p.v, p.f) for p in thin]
    for p in parts:
        ao, lamp = np.ones(len(p.v)), np.ones(len(p.v))
        for i, (v, n) in enumerate(zip(p.v, p.n)):
            o = Vector(v + n * off); c = D @ n; w = np.abs(c); s = np.sign(c); hit = 0.0
            for d, k, g in zip(D, w, s):
                e = Vector(d * g); stop = 0.0
                for t in T:
                    q = t.ray_cast(o, e, reach)
                    if q[0] is not None: stop = max(stop, 1 - (q[3] / reach) ** 2)
                if stop < 0.9:
                    for t in H:
                        q = t.ray_cast(o, e, reach * 0.4)
                        if q[0] is not None: stop = max(stop, 0.75)
                hit += k * stop
            ao[i] = 1 - hit / w.sum(); a = 0.0
            for l in disc:
                e = Vector(l) - o; m = e.length; e.normalize(); see = 1.0
                for t in T:
                    if t.ray_cast(o, e, m)[0] is not None: see = 0.0; break
                if see:
                    for t in H:
                        q = t.ray_cast(o, e, 0.3)
                        if q[0] is not None: see *= through
                a += see
            lamp[i] = a / len(disc)
        nb = wear.neighbours(len(p.v), p.f); p.ao = wear.relax(ao[:, None], nb, 0.5, 2)[:, 0]; p.lamp = wear.relax(lamp[:, None], nb, 0.5, 2)[:, 0]


# ---------------------------------------------------------------- the head and the hands

def skin_part(B, lay, p, blockers, **edges):
    """What of the body shows, with its places in the painted skin. Faces that no one can see (inside the mouth) are left out."""
    import skin as painter
    H = B.H; q = lay.quads; n = wear.normals(p, q); see = wear.seen(B, **edges); idx = np.nonzero(see)[0]
    T = [wear.tree(p, q)] + [wear.tree(b.v, b.f) for b in blockers]; rnd = np.random.default_rng(4); D = unit(rnd.normal(size=(40, 3))); keep = []
    for k in idx:
        a = p[q[k]]; m = np.cross(a[2] - a[0], a[3] - a[1]); m /= max(np.linalg.norm(m), 1e-12); o = Vector(a.mean(0) + m * 0.0007)
        if any(all(t.ray_cast(o, Vector(d * (1 if d @ m > 0 else -1)), 0.5)[0] is None for t in T) for d in D): keep.append(k)
    # the lips turn in a little further than can be seen from one of those places, and behind them it is dark
    c = p[q].mean(1); lip = np.linalg.norm(c - (p[human_lips()[0]] + p[human_lips()[1]]) / 2, axis=1) < 0.034; on = np.zeros(len(q), bool); on[keep] = True
    for i in range(3): near = np.zeros(len(p), bool); near[q[on & (lip | (i == 0))]] = True; on |= (lip | (i == 0)) & near[q].any(1)      # and a face of which only a corner shows is a face that shows
    keep = np.nonzero(on & see)[0]; f = q[keep]; uv = lay.uv[keep].copy(); plain = ~lay.head[keep]
    for name, m in (('skin', plain & ~lip[keep]), ('mouth', plain & lip[keep])): a, b = painter.SWATCH[name]; uv[m] = ((a + b) / 2, 1 - painter.STRIP / 2)
    key = np.stack([f.ravel(), np.round(uv[..., 0].ravel() * 65535), np.round(uv[..., 1].ravel() * 65535)], 1).astype('i8'); u, first, inv = np.unique(key, axis=0, return_index=True, return_inverse=True)
    c = u[:, 0]; w = np.clip(B.W[:, B.names.index('head')], 0, 1)
    P = Part(p[c], n[c], tris(inv.reshape(-1, 4)), uv.reshape(-1, 2)[first], w[c], flush(B)[c]); P.corner = c; return P


def human_lips():
    import landmarks as L
    return L.UPPER_RED[0], L.LOWER_RED[0]


def flush(B):
    """Hands: redder over the knuckles and at the tips (0 to 0.5), and the nails (towards 1)."""
    v = B.v; J = B.J; out = np.zeros(len(v)); n = wear.normals(v, B.H.quads[B.H.faces('body')])
    for s in 'lr':
        for f in range(1, 6):
            for j, r, k in ((1, 0.0085, 0.34), (2, 0.0075, 0.36), (3, 0.0065, 0.34)):
                c = J[f'{s}-finger-{f}-{j}']; out = np.maximum(out, k * np.exp(-((v - c) ** 2).sum(1) / (2 * r * r)))
            a, b = J[f'{s}-finger-{f}-3'], J[f'{s}-finger-{f}-4']; d = unit(b - a); out = np.maximum(out, 0.42 * np.exp(-((v - b) ** 2).sum(1) / (2 * 0.0075 ** 2)))
            back = n[np.argmin(((v - (a + b) / 2 - np.array([0, 0, 0.006])) ** 2).sum(1))]; back = unit(back - d * (back @ d)); m = ((v - b) @ d > -0.0105) & ((v - b) @ d < 0.002) & (n @ back > 0.72) & (np.linalg.norm(v - b, axis=1) < 0.014)
            out[m] = 0.95
    return out


def change(B, weights, F=None):
    """How the posed head's corners move when these targets are added (metres). With a face `F` its lips stay closed."""
    d = np.zeros_like(B.H.base)
    for k, w in weights.items(): i, x = B.H.delta(k); d[i] += x * w
    if F: v = B.H.shape(cast.weights(F)); d = cast.closed(B.H, v + d) - cast.closed(B.H, v)
    R = np.array(B.M['head'].to_3x3()); return human.blender(d) @ R.T


def eyeballs(B, p):
    """Middle, radius and direction of both eyes."""
    H = B.H; out = []; R = np.array(B.M['head'].to_3x3())
    for s, g in ((1, 'helper-l-eye'), (-1, 'helper-r-eye')):
        c = np.unique(H.quads[H.group == H.names.index(g)]); x = p[c]; A = np.c_[2 * x, np.ones(len(x))]; m = np.linalg.lstsq(A, (x ** 2).sum(1), rcond=None)[0]; r = math.sqrt(m[3] + m[:3] @ m[:3])
        out.append(dict(c=m[:3], r=r, d=R @ np.array([0.05 * s, -1, 0.0])))
    return out


def balls(eyes, rings=13, round_=26):
    """What shows of the two eyeballs. The game paints them, so that they can look about; here they get the shade of the lids."""
    out = []
    for i, e in enumerate(eyes):
        d = unit(e['d']); x = unit(np.cross(d, [0, 0, 1.0])); y = np.cross(x, d); a = np.arange(round_) * 2 * math.pi / round_; n = [d]
        for k in range(1, rings + 1): r = math.radians(66) * k / rings; n += list(d * math.cos(r) + (x * np.cos(a)[:, None] + y * np.sin(a)[:, None]) * math.sin(r))
        n = np.array(n); ring = lambda k, j: 1 + (k - 1) * round_ + j % round_; f = [(0, ring(1, j), ring(1, j + 1)) for j in range(round_)]
        for k in range(1, rings): f += [q for j in range(round_) for q in ((ring(k, j), ring(k + 1, j), ring(k + 1, j + 1)), (ring(k, j), ring(k + 1, j + 1), ring(k, j + 1)))]
        f = np.array(f); v = e['c'] + n * e['r']; g = np.cross(v[f[0, 1]] - v[f[0, 0]], v[f[0, 2]] - v[f[0, 0]]); out.append(Part(v, n, f if g @ d > 0 else f[:, ::-1], None, 1.0, float(i)))
    return Part.join(out)


def shade(solid, edge, rays=22, reach=0.11, seed=6):
    """The shadow of hands and sleeves on the table: a fine net over its edge, each corner as dark as what it is kept from."""
    xs, ys = np.linspace(-0.40, 0.40, 65), np.linspace(-edge - 0.002, -edge - 0.33, 28); g = np.array([[(x, y, 0.0012) for x in xs] for y in ys]); T = [wear.tree(p.v, p.f) for p in solid]
    rnd = np.random.default_rng(seed); D = unit(rnd.normal(size=(rays, 3))); D[:, 2] = np.abs(D[:, 2]); disc = [LAMP + np.array([math.cos(a) * r, math.sin(a) * r, 0]) for r, k in ((0.08, 3), (0.20, 7), (0.30, 9)) for a in np.arange(k) * 2 * math.pi / k]; dark = np.zeros(g.shape[:2])
    for j in range(len(ys)):
        for i in range(len(xs)):
            o = Vector(g[j, i]); hit = sum(d[2] * max((1 - (q[3] / reach) ** 2 if q[0] is not None else 0) for q in (t.ray_cast(o, Vector(d), reach) for t in T)) for d in D) / D[:, 2].sum()
            gone = np.mean([any(t.ray_cast(o, (Vector(l) - o).normalized(), 1.2)[0] is not None for t in T) for l in disc]); dark[j, i] = 1 - (1 - 0.62 * gone) * (1 - 0.62 * hit)
    fade = np.minimum(np.linspace(0, 6, len(ys))[::-1], 1)[:, None]; dark *= np.clip(fade, 0, 1); f = []; n = len(xs)
    for j in range(len(ys) - 1):
        for i in range(n - 1):
            if dark[j:j + 2, i:i + 2].max() > 0.012: a = j * n + i; f += [(a, a + n, a + n + 1), (a, a + n + 1, a + 1)]
    p = Part(g.reshape(-1, 3), np.tile([0, 0, 1.0], (g.size // 3, 1)), np.array(f)); p.ao = dark.ravel(); return p


def lashes(B, opened, closed, eyes, shut=False, length=0.0070):
    """Fringes on both lids, drawn from the last column of the sheet of locks; they turn with the lid when it closes."""
    import landmarks as L
    mir = L.Mirror(B.H.base); out = []
    for e, s in zip(eyes, (1, -1)):
        for line, far, k0, up in ((L.UPPER_LID, 0.0, 1.0, 1), (L.LOWER_LID, 0.5, 0.34, -1)):
            line = [i if s > 0 else int(mir.other[i]) for i in line]; m = 22; c = e['c']
            a, b = wear.even_line(wear.smooth_line(opened[line], 1), m), wear.even_line(wear.smooth_line(closed[line], 1), m); u = np.linspace(0, 1, m)
            long = length * k0 * (0.45 + 0.75 * np.sin(np.pi * np.clip(u * 0.62 + 0.30, 0, 1)) ** 1.5 * (0.55 + 0.45 * u)); rows, lids = [], []
            for x, keep in ((a, rows), (b, lids)):
                o = unit(x - c); z = np.array([0, 0, 1.0]) * up; along = unit(np.gradient(x, axis=0)); z = z - o * (o @ z)[:, None]; z = unit(z)
                side = np.array([s * 0.55, 0, 0]) * (u ** 1.5)[:, None]
                for t in (0.0, 0.35, 0.7, 1.0):
                    keep.append(x + o * 0.0003 + (o * (t * 0.92) + z * (0.18 * t + 0.62 * t * t) + side * t) * long[:, None])
            if shut: rows, lids = lids, rows
            rows, lids = np.array(rows), np.array(lids); g = wear.sheet(rows); n = wear.normals(g.v, g.f); n = unit(n * 0.3 + unit(g.v - c) * 0.7)
            v = np.repeat(np.linspace(0.02, 0.98, 4)[:, None], m, 1); w = np.repeat((far + 0.01 + 0.48 * u)[None], 4, 0); uv = np.stack([(7 + 0.03 + 0.94 * v) / 8, w], -1).reshape(-1, 2)
            out.append(Part(g.v, n, tris(g.f), uv, 1.0, 1.0, blink=(lids - rows).reshape(-1, 3)))
    return out


# ---------------------------------------------------------------- clothes

def thinner(piece, share, B=None):
    """The same cloth with fewer faces. Its normals, and where it lies on the weave, are still those of the fine one."""
    if np.isnan(piece.v).any(): raise ValueError(f'a hole in the numbers of a piece of {piece.cloth}')
    n = wear.normals(piece.v, piece.f); me = bpy.data.meshes.new('t'); me.from_pydata([tuple(x) for x in piece.v], [], [tuple(int(i) for i in q) for q in piece.f])
    if share < 1:
        o = bpy.data.objects.new('t', me); bpy.context.scene.collection.objects.link(o); d = o.modifiers.new('d', 'DECIMATE'); d.ratio = share; d.use_collapse_triangulate = True; m = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); m.calc_loop_triangles()
        x = np.zeros(len(m.vertices) * 3, 'f4'); m.vertices.foreach_get('co', x); x = x.reshape(-1, 3).astype('f8'); f = np.zeros(len(m.loop_triangles) * 3, 'i4'); m.loop_triangles.foreach_get('vertices', f); f = f.reshape(-1, 3); o.to_mesh_clear(); bpy.data.objects.remove(o, do_unlink=True)
        T = wear.tree(piece.v, piece.f); on = [T.find_nearest(Vector(a)) for a in x]; j = np.array([q[2] for q in on]); w = np.array([wear.weights_in(np.array(q[0]), piece.v[piece.f[q[2]]]) for q in on]); mix = lambda a: np.einsum('ik,ik...->i...', w, a[piece.f[j]]); nn = mix(n)
    else: x, nn, f = piece.v, n, tris(piece.f); j = None; mix = lambda a: a
    if hasattr(piece, 'rest'):                                              # by how it was cut
        arm = wear.sleeves(piece, B) - 0.55; a = mix(arm)
        if share < 1:                                                       # the armhole runs clean through the faces that it crosses
            new, put, g = [], {}, []
            def through(i, k):
                key = (min(i, k), max(i, k))
                if key not in put:
                    lo, hi = (x[i], x[k]) if a[i] > 0 else (x[k], x[i])      # inside the sleeve, and outside it
                    for _ in range(7):
                        q = T.find_nearest(Vector((lo + hi) / 2)); w_ = wear.weights_in(np.array(q[0]), piece.v[piece.f[q[2]]])
                        if w_ @ arm[piece.f[q[2]]] > 0: lo = (lo + hi) / 2
                        else: hi = (lo + hi) / 2
                    put[key] = len(x) + len(new); new.append((np.array(q[0]), q[2], w_))
                return put[key]
            for t in f:
                s = a[t] > 0
                if s.all() or not s.any(): g.append((*t, s[0])); continue
                k = int(np.argmax(s if s.sum() == 1 else ~s)); l, m, o = t[k], t[(k + 1) % 3], t[(k + 2) % 3]; p, q = through(l, m), through(l, o); g += [(l, p, q, s[k]), (p, m, o, not s[k]), (p, o, q, not s[k])]
            x = np.concatenate([x, [q[0] for q in new]]); j = np.r_[j, [q[1] for q in new]]; w = np.concatenate([w, [q[2] for q in new]]); nn = mix(n); g = np.array(g, 'i8'); f, a = g[:, :3], g[:, 3] > 0
        else: a = (a[f] > 0).sum(1) > 1
        r = mix(piece.rest)[f]; side = np.where(a, np.sign(r[..., 0].mean(1)), 0); uv, far = wear.places(B, r, np.repeat(side[:, None], 3, 1)); far = far[:, :1]; o, h = mix(piece.round)[f], mix(piece.row)[f]; m = side != 0; uv[m] = np.stack([np.arctan2(o[m][..., 1], o[m][..., 0]) * wear.SLEEVE / (2 * math.pi), -h[m]], -1)
    elif j is None: uv = piece.uv[f]; far = np.full((len(f), 1), 1e9)
    else:                                                                   # by the face of the fine one that each corner came from
        q = piece.uv[piece.f[j]]; uv = np.einsum('ik,ikc->ic', w, q)[f]; far = np.full((len(f), 1), 1e9)
    k = np.round((uv[..., 0] - uv[:, :1, 0]) / far); uv = np.stack([uv[..., 0] - k * far, uv[..., 1]], -1)      # a seam is not run across
    key = np.c_[f.ravel(), np.round(uv.reshape(-1, 2) * 4096)].astype('i8'); u, first, inv = np.unique(key, axis=0, return_index=True, return_inverse=True)
    return Part(x[u[:, 0]], nn[u[:, 0]], inv.reshape(-1, 3), uv.reshape(-1, 2)[first])


def cloth_part(piece, share=1.0, head=0.0, skin=None, B=None):
    if skin is not None and not hasattr(piece, 'sure'): outward(piece, skin)      # what was cut from the body's own faces looks outward already
    if hasattr(piece, 'rest'): wear.rows(piece, B)
    p = thinner(piece, share, B); p.id[:] = CLOTHS.index(piece.cloth); p.head[:] = head; return p


def outward(piece, skin):
    """Turn a piece over whose right side faces the skin; what lies further off the body has more say."""
    f = piece.f; c = piece.v[f].mean(1); n = np.cross(piece.v[f[:, 2]] - piece.v[f[:, 0]], piece.v[f[:, 3]] - piece.v[f[:, 1]]); say = 0.0
    for i in range(0, len(f), max(1, len(f) // 500)):
        q, _, _, d = skin.find_nearest(Vector(c[i])); say += (c[i] - np.array(q)) @ n[i] if d < 0.12 else 0
    if say < 0: piece.f = f[:, ::-1].copy()


def legs(B):
    """Trousers from the hips down, and plain shoes: seen only when the camera walks round the table."""
    q = B.H.quads[B.H.faces('body')]; v = wear.plain(B); W = lambda *b: sum(B.W[:, i] for i, n in enumerate(B.names) if n.split('.')[0] in b); J = B.J; low = J['l-ankle'][2]; z = v[:, 2]; nb = wear.neighbours(len(v), q); n = wear.normals(v, q); out = []
    foot = z < low + 0.012; leg = (W('hips', 'thigh', 'calf') > 0.5) & (z < J['pelvis'][2] + 0.03) & (z > low - 0.012); thick = 0.003 + 0.010 * np.clip((J['pelvis'][2] - 0.10 - z) / 0.16, 0, 1) + 0.010 * np.clip((J['l-knee'][2] - z) / 0.25, 0, 1)
    for m, off, k, name in ((leg, thick, 8, 'legs'), (foot, np.full(len(v), 0.007), 26, 'shoe')):
        f = q[m[q].all(1)]; used = np.unique(f); at = np.full(len(v), -1); at[used] = np.arange(len(used)); f = at[f]; r = v[used] + n[used] * off[used][:, None]; e = np.zeros(len(used)); [e.__setitem__(np.asarray(c), 1) for c in wear.rim(f)]
        r = wear.relax(r, wear.neighbours(len(r), f), 0.5, k, hold=e * 0.8); w = B.move(r, B.W[used]); out.append(wear.Piece(w, f, np.stack([np.arctan2(r[:, 0], -r[:, 1]) * 0.1, r[:, 2]], 1), name))
    return out


# ---------------------------------------------------------------- the five

DRESS = {
    'mei': dict(top='blazer', ears='stud', specs=dict()),
    'rex': dict(top='blazer', specs=dict(tint=True, r=0.0215, wire=0.0013, metal='dark')),
    'hiro': dict(top='sweater', collar='rolled', high=0.066, hat='beret', specs=dict()),
    'lucky': dict(top='blazer', hat='fedora', ears='hoop'),
    'amara': dict(top='sweater', collar='plain', high=0.046, ears='drop'),
    'lau': dict(top='blazer', cut=dict(neck_x=None), even=30, tie=True, specs=dict()),
    'vanessa': dict(top='blazer', cut=dict(neck_x=None), even=20, badge='knight', specs=dict(tint=True, r=0.0235, wire=0.0014, metal='dark')),
    'greta': dict(top='sweater', collar='rolled', high=0.058, specs=dict()),
    'dominic': dict(top='blazer', cut=dict(neck_x=None), even=30, tie=True, badge='spade', hat='fedora'),
    'sora': dict(top='kimono', cut=dict(frames=34), badge='lotus'),
    'she': dict(top='blazer', cut=dict(neck_x=None), even=20),
    'he': dict(top='blazer', cut=dict(neck_x=None), even=30),
}


# how low hair grows, where it is not as on most of them
LINES = {'he': hair.man, 'vanessa': lambda a: hair.hairline(a, -3), 'sora': lambda a: hair.man(a, 0, 2), 'lau': hair.man, 'dominic': hair.man}


def cut_hair(n, H, rnd, lie):
    if n in ('she', 'he'): return hair.style(os.environ.get('STYLE', 'long-left'), H, rnd, n == 'she', lie)      # to try a style on: wardrobe.py makes them all
    if n == 'mei': return hair.half_up(H, rnd, (168, 34), 0.030, 0.024, 0.17, lie=lie, fall=0.9, full=0.010, fringe=0.012, fly=0)
    if n == 'rex': return hair.bob(H, rnd, -0.004, fringe=0.010, wave=0.12, curl=0.25, full=0.014, n=620, fly=12)
    if n == 'hiro': return hair.bob(H, rnd, 0.004, curl=0.35, full=0.012, cap=62, n=470, fringe=0.012, fly=0)
    if n == 'lucky': return hair.bob(H, rnd, 0.008, curl=0.30, full=0.012, cap=62, n=470, fringe=0.012, wave=0.14, fly=0)
    if n == 'lau': return hair.parted(H, rnd)
    if n == 'dominic': return hair.cropped(H, rnd, below=40)
    if n == 'greta': return hair.plaited(H, rnd, lie=lie)
    if n == 'sora':
        B, bn = H.at(180, 66); K = hair.drawn(H, rnd, B, bn, 0.024, LINES[n]); hair.bound(K, B + bn * 0.006, bn, 0.014, rnd); return hair.knot(K, H, B, bn, 0.026, 0.026, rnd)
    if n == 'vanessa':
        part, back = [(22, LINES[n](22)), (20, 50), (15, 62)], [(-68, LINES[n](-68)), (-54, 34), (-36, 51), (-10, 61), (15, 62)]
        B, bn = H.at(180, 44); K = hair.Locks(); seam = hair.swept(K, H, rnd, LINES[n], part, back); hair.drawn(H, rnd, B, bn, 0.016, LINES[n], K=K, spans=((-180, -67), (21, 180)), parting=seam); hair.tail(K, H, B, bn, rnd, 0.40, lie=lie, round_=52, wide=0.023); hair.bound(K, B + bn * 0.010, bn, 0.0125, rnd); return K
    if n == 'amara': return hair.half_up(H, rnd, (180, 72), 0.033, 0.028, -0.030, split=26, turns=0.9, full=0.010, fringe=0.013, fly=10, curtain=True)


# which way the short hairs at the edge lie, seen on the plain head: a place in (az, el) that they run to, or a direction
COMBED = {'vanessa': lambda a: (-1.0, 0.25, 0.05) if -68 < a < 20 else (180, 44), 'sora': lambda a: (180, 66), 'lau': lambda a: (-0.8, 0.45, 0.25) if abs(a) < 50 else (0.0, 0.6, -0.8), 'dominic': lambda a: (0.0, 0.75, -0.3) if abs(a) < 55 else (0.0, 0.45, -0.85), 'she': lambda a: (0.0, 0.6, -0.8), 'he': lambda a: (0.0, 0.6, -0.8), 'greta': lambda a: (112 if a > 0 else -112, -24)}


def scalp(lay, line, combed=None, seed=4, n=5200, below=2.0, rise=(2.5, 8), long=(0.006, 0.013), wide=(0.15, 0.27), head=None):
    """Where hair grows, over the painted skin: 1 well above the hairline, 0 below it. With `combed` the edge is soft and made of
    short hairs, which come as lines on the picture: (dots, millimetres wide, how dense). They begin `below` degrees under the line;
    the ground between them begins to `rise` so many degrees over it, and takes so many more to cover all. `head`: the corners of the
    head that the hair stands on and its middle; without it the line is found on the plain one, which a tall forehead leaves behind."""
    p = lay.neutral; ids = np.array(sorted(lay.at)); top = p[ids][:, 2].max(); ez = 0.7305; size = top - ez; sk = p[ids][p[ids][:, 2] > ez]; c = np.array([0, (sk[:, 1].min() + sk[:, 1].max()) / 2, ez + size * 0.12]); p, c = head or (p, c)
    d = p - c; az = np.degrees(np.arctan2(d[:, 0], -d[:, 1])); el = np.degrees(np.arctan2(d[:, 2], np.hypot(d[:, 0], d[:, 1]))); lo = np.array([line(a) for a in az]); ramp_ = np.clip((el - lo - rise[0]) / rise[1], 0, 1) if combed else np.clip((el - lo + 1.5) / 8, 0, 1); m, on = lay.raster(ramp_[:, None]); m = m[..., 0]
    if not combed: return m, []
    q = lay.quads[lay.head]; uv = lay.uv[lay.head]; T = wear.tree(p, q); rnd = np.random.default_rng(seed); out = []; C = Vector(c)
    way = lambda a, e: np.array([math.sin(math.radians(a)) * math.cos(math.radians(e)), -math.cos(math.radians(a)) * math.cos(math.radians(e)), math.sin(math.radians(e))])
    def spot(x):
        h = T.find_nearest(Vector(x)); w = wear.weights_in(np.array(h[0]), p[q[h[2]]]); return np.array(h[0]), np.array(h[1]), w @ uv[h[2]]
    for a in np.sort(rnd.uniform(-176, 176, n)):
        e = line(a) - below + (7 + below) * rnd.random() ** 0.8 + rnd.normal(0, 0.7); u = way(a, e); h = T.ray_cast(Vector(c + u * 0.4), Vector(-u))
        if h[0] is None: continue
        x = np.array(h[0]); to = combed(a); l = rnd.uniform(*long) * (0.6 if e < line(a) else 1.0); pts = []
        if len(to) == 2: to = T.ray_cast(Vector(c + way(*to) * 0.4), Vector(-way(*to)))[0]; to = np.array(to) - x
        to = unit(np.array(to, 'f8')) + rnd.normal(0, 0.16, 3)
        for k in range(7): x, nr, w = spot(x); pts.append(w * painter_size()); to = to - nr * (to @ nr); x = x + unit(to) * l / 6
        pts = np.array(pts)
        if np.linalg.norm(np.diff(pts, axis=0), axis=1).max() < 24: out.append((pts, rnd.uniform(*wide), rnd.uniform(0.30, 0.85) * (0.6 if e < line(a) else 1.0)))
    return m, out


def painter_size():
    import skin; return skin.S


def head_of(H, lay, p, eyes):
    """The posed head as hair, hats and glasses find it, its surface, and the chin's height."""
    q = H.quads[H.faces('body')][lay.head]; mid = (eyes[0]['c'] + eyes[1]['c']) / 2; used = np.unique(q); chin = float(p[CHIN][2]); at = np.full(len(p), -1); at[used] = np.arange(len(used))
    return hair.Head(p[used], at[q], (mid[0], mid[1] - eyes[0]['r'], mid[2]), chin), wear.tree(p[used], at[q]), chin


def as_part(L, chin):
    """Locks as a part: those high enough turn with the head."""
    A = L.arrays(); hw = np.clip((A['v'][:, 2] - (chin - 0.085)) / 0.075, 0, 1); hw = hw * hw * (3 - 2 * hw); locks = Part(A['v'], A['n'], A['f'], A['uv'], hw, A['id'] * 0.9)
    locks = locks.keep(np.arange(len(locks.f))); locks.ao = A['ao'][np.unique(A['f'])]; return locks


def make(n, out, fine=True, work='/tmp/people', paint=True):
    t0 = time.time(); os.makedirs(work, exist_ok=True); os.makedirs(out, exist_ok=True); D = DRESS[n]; say = lambda *a: print(f'{time.time() - t0:6.1f}', *a, flush=True)
    bpy.ops.wm.read_factory_settings(use_empty=True); H = human.Human(); F = cast.FACES[n]; import skin as painter; lay = painter.Layout(H)
    B = body.Body(H, cast.shape(H, F), pose.POSES[n]); keep = f'{work}/{n}-{"fine" if fine else "plain"}.pkl'; stamp = [os.path.getmtime(os.path.join(human.HERE, f)) for f in ('wear.py', 'pose.py', 'body.py')] + [json.dumps(F, sort_keys=True)]
    if os.path.exists(keep) and (pickle.load(open(keep, 'rb'))[0] == stamp or os.environ.get('KEEP')): S = pickle.load(open(keep, 'rb'))[1]; wear.plain(B); B.pose()
    else:
        S = dict(blazer=wear.blazer, sweater=wear.sweater, kimono=wear.kimono)[D['top']](B, **{'frames': 24 if fine else 22, 'fine': fine, **D.get('cut', {})}); pickle.dump((stamp, S), open(keep, 'wb'))
    wear.chest(S[0], B)
    if D['top'] == 'sweater': wear.ring(S[0], S[1], 0.050)
    if D['top'] != 'kimono':
        for c in S[2]: wear.ring(S[0], c, 0.030)
    say('clothes have settled'); badge = props.BADGES.get(D.get('badge'))
    if D['top'] == 'blazer': pieces = wear.suit(*S, B, tie=D.get('tie', False), badge=badge, even=D.get('even', 6))
    elif D['top'] == 'kimono': pieces = wear.wrapped(*S, B, badge=badge)
    else: pieces = wear.knitted(*S, B, collar=D['collar'], high=D['high'])
    pieces += legs(B); p = B.posed(); R = np.array(B.M['head'].to_3x3()); eyes = eyeballs(B, p)
    share = dict(main=0.335 if fine else 1.0, turn=0.8, tee=0.4, legs=0.45, shoe=0.35); body_ = wear.tree(p, H.quads[H.faces('body')]); C = [cloth_part(x, share.get(x.cloth, 1.0), skin=body_, B=B) for x in pieces if len(x.f)]; say('clothes', sum(len(x.f) for x in C), 'triangles:', ' '.join(f'{k} {sum(len(x.f) for x in C if x.id[0] == i)}' for i, k in enumerate(CLOTHS) if any(x.id[0] == i for x in C)))
    # the head: eyes level, its skin, and hair on it
    K, tree, chin = head_of(H, lay, p, eyes); say('head: eyes', np.round(np.array(K.eyes), 3), 'chin', round(chin, 3), 'top', round(K.top, 3)); suit = wear.tree(*(lambda P: (P.v, P.f))(Part.join([c for c in C if c.id[0] in (0, 1, 3)])))
    extra, lens, rim = [], [], None
    if D.get('hat'): hat, rim = getattr(props, D['hat'])(K, R); extra += hat
    L = cut_hair(n, K, random.Random(5), (suit, np.array(B.at('neck'))))
    if rim: hair.press(L, K, *rim)
    L.shade(K); locks = as_part(L, chin); say('hair', len(locks.f), 'triangles')
    if 'specs' in D: g, lens = props.glasses(eyes, R, tree, **D['specs']); extra += g
    if D.get('ears'): extra += props.earrings(B, p, D['ears'])
    C += [cloth_part(x, 1.0, 1.0) for x in extra]; skin_ = skin_part(B, lay, p, C, **dict(blazer={}, sweater=dict(neck=-0.045, nape=0.002), kimono=dict(neck=-0.150, nape=-0.035, wrist=0.45))[D['top']]); say('skin', len(skin_.f), 'triangles')
    # what moves in the face: lids, and the smile of someone who has won
    lid = F['e'].get('eye-*-closure', 0); shut = lid > 0.5; u = f"expression/units/{max(F['race'], key=F['race'].get)}/"; lids = {u + f'eye-{s}-closure': (-0.80 if shut else 1 - lid) for s in ('left', 'right')}; blink = change(B, lids)
    joy = change(B, {u + k.replace('*', s): w - F['e'].get(k, 0) * (k[:5] == 'mouth') for k, w in {**cast.JOY, **F.get('joy', {})}.items() for s in (('left', 'right') if '*' in k else ('',))}, F)
    k = skin_.corner; near = B.W[:, B.names.index('head')] > 0.5; skin_.offsets = dict(blink=(blink * near[:, None])[k], joy=(joy * near[:, None])[k]); a, b = (p + blink, p) if shut else (p, p + blink); fringe = Part.join(lashes(B, a, b, eyes, shut, cast.LOOKS[n].get('lash', 0.0070)))
    light([skin_], [skin_] + C, [locks]); light(C, [skin_] + C, [locks], rays=30); ao = locks.ao; light([locks], [skin_] + C, [locks], rays=10, through=0.62); locks.ao = ao * (0.35 + 0.65 * locks.ao); light([fringe], [skin_], [], rays=6); eye = balls(eyes); light([eye], [skin_] + C, [], rays=40, reach=0.05, off=0.0002); say('light')
    hairs = Part.join([locks, fringe]); hairs.ao, hairs.lamp = np.r_[locks.ao, np.maximum(fringe.ao, 0.8)], np.r_[locks.lamp, fringe.lamp]; cloth = Part.join(C); cloth.ao, cloth.lamp = np.concatenate([c.ao for c in C]), np.concatenate([c.lamp for c in C])
    parts = [('skin', skin_, 32000, 1), ('eyes', eye, 32000, 1), ('hair', hairs, 32000, 1), ('cloth', cloth, 4096, 1 / 15)] + [('shade', shade([skin_] + C, pose.EDGE), 32000, 1)] + ([('lens', Part.join([Part(x.v, wear.normals(x.v, x.f), tris(x.f), x.uv, 1.0) for x in lens]), 4096, 1)] if lens else [])
    pivot = np.array(B.at('head')); E = [dict(c=np.round(three(e['c']), 5).tolist(), r=round(e['r'], 5), d=np.round(three(e['d']), 4).tolist()) for e in eyes]
    size = write(f'{out}/{n}.person.json', parts, dict(name=n, eyes=E, pivot=np.round(three(pivot), 4).tolist(), shut=shut)); say('written', size // 1024, 'KB,', sum(len(q.f) for _, q, _, _ in parts), 'triangles')
    if paint:
        from PIL import Image
        fc = painter.Face(lay); a = painter.paint(fc, cast.LOOKS[n], scalp(lay, LINES.get(n, hair.hairline), COMBED.get(n))); a[..., 3] += 80; Image.fromarray(a, 'RGBA').save(f'{out}/{n}-skin.webp', quality=88, alpha_quality=80, method=6, exact=True); say('skin painted', os.path.getsize(f'{out}/{n}-skin.webp') // 1024, 'KB')


# ---------------------------------------------------------------- writing

def zig(v): return ((v << 1) ^ (v >> 31)).astype('i4')


def shorts(a):
    a = np.asarray(a, 'i8'); d = np.diff(a, axis=0, prepend=0); d = ((d + 32768) & 65535) - 32768; z = zig(d).astype('u4') & 65535
    return b''.join((z[:, k] & 255).astype('u1').tobytes() for k in range(a.shape[1])) + b''.join((z[:, k] >> 8).astype('u1').tobytes() for k in range(a.shape[1]))


def octets(a):
    a = np.asarray(a, 'i8'); d = np.diff(a, axis=0, prepend=0); d = ((d + 128) & 255) - 128; z = zig(d).astype('u4') & 255
    return b''.join(z[:, k].astype('u1').tobytes() for k in range(a.shape[1]))


def triangles(f):
    f = np.asarray(f, 'i8').ravel(); top = np.maximum.accumulate(np.r_[-1, f[:-1]]) + 1; b = (top - f); assert (b >= 0).all()
    return b''.join(((b >> s) & 255).astype('u1').tobytes() for s in (0, 8, 16))


def ordered(p):
    """Corners numbered in the order in which the triangles first use them."""
    f = p.f[np.argsort(p.f.min(1), kind='stable')]
    u, first = np.unique(f.ravel(), return_index=True); order = u[np.argsort(first)]; at = np.full(len(p.v), -1); at[order] = np.arange(len(order)); q = p.keep(np.arange(len(p.f)))
    q = Part(p.v[order], p.n[order], at[f], p.uv[order], p.head[order], p.id[order], **{k: o[order] for k, o in p.offsets.items()}); q.ao, q.lamp = p.ao[order], p.lamp[order]
    if hasattr(p, 'corner'): q.corner = p.corner[order]
    return q


def three(v): return np.stack([v[..., 0], v[..., 2], -v[..., 1]], -1)


def write(path, parts, info, extra=None):
    blob = bytearray(); head = []
    for name, p, uvs, ids in parts:
        p = p if getattr(p, 'kept', False) else ordered(p); n = len(p.v); at = len(blob); r = lambda a: np.round(a).astype('i8')
        blob += shorts(r(three(p.v) / STEP)) + octets(r(np.clip(three(p.n), -1, 1) * 127)) + shorts(r(p.uv * uvs)) + octets(r(np.clip(np.c_[p.ao, p.lamp, p.head, p.id * ids], 0, 1) * 255)) + triangles(p.f)
        g = dict(name=name, n=n, tris=len(p.f), at=at, uv=1 / uvs)
        for k, o in p.offsets.items():                                      # only the corners that move, by how far they are from the one before
            d = r(three(o) / STEP); i = np.nonzero(np.abs(d).max(1) > 1)[0]
            if len(i): (g.setdefault('shapes', {}) if '-' in k else g)[k] = [len(blob), len(i)]; blob += shorts(np.diff(i, prepend=0)[:, None]) + shorts(d[i])
        head.append(g)
    for k, a in (extra or {}).items(): info = dict(info, **{k: [len(blob), len(a)]}); blob += octets(a)      # bytes of any kind besides
    with open(path, 'w') as f: json.dump(dict(info, step=STEP, parts=head, data=base64.b64encode(bytes(blob)).decode()), f, separators=(',', ':'))
    return os.path.getsize(path)


if __name__ == '__main__':
    make(sys.argv[1], sys.argv[2], 'plain' not in sys.argv[3:], paint='nopaint' not in sys.argv[3:])
