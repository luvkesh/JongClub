"""Clothes. A garment starts as a loose shell round the plain standing body; Blender's cloth solver then lets it settle on the
seated one, which is where its folds come from. Collars, lapels, cuffs and buttons are laid on what has settled.
Metres; z up, the face towards -y, the figure's own left at +x."""
import math

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

import body as bodies

ARM = ('upper', 'lower')


def neighbours(n, faces):
    """For smoothing: how many neighbours each corner has, and the edges both ways."""
    e = np.concatenate([np.stack([faces[:, k], faces[:, (k + 1) % faces.shape[1]]], 1) for k in range(faces.shape[1])])
    e = e[e[:, 0] != e[:, 1]]; e = np.unique(np.sort(e, 1), axis=0)
    a, b = np.r_[e[:, 0], e[:, 1]], np.r_[e[:, 1], e[:, 0]]
    return a, b, np.maximum(np.bincount(a, minlength=n), 1)


def relax(v, nb, k=0.5, times=1, hold=None):
    a, b, c = nb
    for _ in range(times):
        m = np.stack([np.bincount(a, v[b, i], len(v)) for i in range(v.shape[1])], 1) / c[:, None]
        d = (m - v) * k
        if hold is not None: d *= (1 - hold)[:, None]
        v = v + d
    return v


def normals(v, f):
    if f.shape[1] == 4: n_ = np.cross(v[f[:, 2]] - v[f[:, 0]], v[f[:, 3]] - v[f[:, 1]])
    else: n_ = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]])
    n = np.stack([np.bincount(f.ravel(), np.repeat(n_[:, i], f.shape[1]), len(v)) for i in range(3)], 1)
    return n / np.maximum(np.linalg.norm(n, axis=1), 1e-12)[:, None]


def tree(v, f):
    return BVHTree.FromPolygons([tuple(p) for p in v], [tuple(int(i) for i in q) for q in f])


def rim(f):
    """The open edges of a surface, as chains of corners (closed ones come round to their start)."""
    n = f.shape[1]; seen = {}
    for q in f:
        for k in range(n):
            a, b = int(q[k]), int(q[(k + 1) % n])
            if a != b: seen[(a, b)] = seen.get((a, b), 0) + 1
    nxt = {a: b for (a, b) in seen if (b, a) not in seen}
    out = []
    while nxt:
        a = next(iter(nxt)); c = [a]
        while a in nxt:
            a = nxt.pop(a); c.append(a)
            if a == c[0]: break
        out.append(c)
    return out


class Shell:
    """A piece of cloth: `rest` (cut and sewn, on the standing body), `v` (now), faces, bone weights, and `uv` in metres of cloth."""

    def __init__(self, rest, f, W, uv, sleeve, dense):
        self.rest, self.f, self.W, self.uv, self.sleeve, self.dense = rest, f, W, uv, sleeve, dense
        self.v = rest.copy()

    def keep(self, faces):
        f = self.f[faces]; used = np.unique(f); at = np.full(len(self.rest), -1); at[used] = np.arange(len(used))
        return Shell(self.rest[used], at[f], self.W[used], self.uv[used], self.sleeve[used], self.dense[used])


def plain(B):
    """The body as clothes feel it: the trunk's small forms smoothed away, as they are under a lining. Where the base mesh is
    much denser than cloth it would pinch: those places (`B.dense`) are drawn flat, and kept out of the cloth's own collisions."""
    if not hasattr(B, 'even'):
        q = B.H.quads[B.H.faces('body')]; nb = neighbours(len(B.v), q); part = lambda *b: np.clip(sum(B.W[:, i] for i, n in enumerate(B.names) if n.split('.')[0] in b), 0, 1)
        t = part('hips', 'waist', 'ribs', 'chest', 'top', 'thigh', 'collar'); trunk = part('hips', 'waist', 'ribs', 'chest', 'top')
        a, b, c = nb; size = np.bincount(a, np.linalg.norm(B.v[a] - B.v[b], axis=1), len(B.v)) / c
        there = np.isin(np.arange(len(B.v)), q) & (trunk > 0.7); fine_ = ((size < 0.62 * np.median(size[there])) & there & (B.v[:, 1] < 0)).astype('f8'); fine_ = np.clip(relax(fine_[:, None], nb, 0.5, 6)[:, 0] * 6, 0, 1)
        v = relax(B.v, nb, 0.5, 260, hold=1 - fine_); B.dense = fine_
        B.even = relax(relax(v, nb, 0.5, 14, hold=1 - t), nb, 0.5, 24, hold=1 - part('waist', 'ribs', 'chest') ** 2)
    return B.even


def shell(B, ease, sleeve_ease, wrist=0.0, high=0.018, low=0.05, smooth=40, long=1.05, shoulder=0.0, drop=1.0):
    """The first, loose shape: trunk and arms of the plain body, smoothed until it bridges every hollow and stands `ease` off.
    `long` and `drop` cut the sleeves and the trunk longer than what is under them, so that they lie in folds."""
    H = B.H; names = B.names; W = B.W; v0 = plain(B)
    col = lambda *b: sum(W[:, i] for i, n in enumerate(names) if n.split('.')[0] in b)
    arm, neck = col(*ARM), col('neck', 'head'); palm = col('palm', *{n.split('.')[0] for n in names if n.startswith('finger')})
    q = H.quads[H.faces('body')]
    J = {k: np.array(p) for k, p in B.J.items()}
    ok = np.zeros(len(v0), bool)
    ok[np.unique(q)] = True
    z = v0[:, 2]
    along = lambda p, a, b: ((p - a) @ (b - a)) / ((b - a) @ (b - a))
    s = np.where(v0[:, 0] > 0, 1, -1)
    past = np.zeros(len(v0))
    for k, sd in ((1, 'l'), (-1, 'r')):
        m = (s == k) & (arm + palm > 0.5); past[m] = along(v0[m], J[f'{sd}-elbow'], J[f'{sd}-hand'])
    nz = J['neck'][2]
    ok &= (past < 1 + wrist) & ~((neck > 0.5) & (z > nz + high)) & (z > J['pelvis'][2] - low)
    q = q[ok[q].all(1)]
    used = np.unique(q); at = np.full(len(v0), -1); at[used] = np.arange(len(used)); q = at[q]; v = v0[used]; W1 = W[used]; armw = arm[used]
    nb = neighbours(len(v), q); skin = tree(v0, H.quads[H.faces('body')])
    e = ease * (1 - armw) + sleeve_ease * armw; by_neck = np.clip((v[:, 2] - nz + 0.075) / 0.06, 0, 1) * np.clip((0.135 - np.hypot(v[:, 0], v[:, 1] - J['neck'][1])) / 0.05, 0, 1)
    e = e * (1 - 0.62 * by_neck)                                            # cut close to the neck
    edge = np.zeros(len(v)); edge[np.unique(np.concatenate(rim(q)))] = 1
    n = normals(v, q); v = v + n * e[:, None]
    for it in range(smooth):
        v = relax(v, nb, 0.5, 1, hold=edge * 0.8)
        for i in range(len(v)):
            c, m, _, d = skin.find_nearest(Vector(v[i]))
            m = np.array(m); c = np.array(c); h = (v[i] - c) @ m
            if h < e[i]: v[i] = v[i] + m * (e[i] - h) * 0.6
    # sleeves cut a little too long lie in folds
    for k, sd in ((1, 'l'), (-1, 'r')):
        S, E, Hd = J[f'{sd}-shoulder'], J[f'{sd}-elbow'], J[f'{sd}-hand']
        m = np.sign(v[:, 0]) == k
        t = np.clip(along(v, S, E), 0, None) * m * armw; v += (t[:, None] * (long - 1)) * (E - S)
        t2 = np.clip(along(v, E, Hd), 0, None) * m * armw * (past[used] > 0); v += (t2[:, None] * (long - 1)) * (Hd - E)
    if drop != 1: top = J['neck'][2]; v[:, 2] = np.where(armw < 0.5, top + (v[:, 2] - top) * (1 + (drop - 1) * np.clip((top - v[:, 2]) / 0.2, 0, 1)), v[:, 2])
    if shoulder:                                                            # a jacket's shoulder is square: padded out at the tip
        for k, sd in ((1, 'l'), (-1, 'r')):
            S = J[f'{sd}-shoulder']; d2 = ((v - (S + np.array([0.012 * k, 0.0, 0.035]))) ** 2).sum(1); w = np.exp(-d2 / (2 * 0.035 ** 2))
            v += w[:, None] * np.array([0.6 * k, 0, 0.8]) * shoulder
    uv = np.zeros((len(v), 2)); a = armw > 0.55
    th = np.arctan2(v[:, 0], -v[:, 1]); uv[:, 0] = th * 0.155; uv[:, 1] = v[:, 2]
    for k, sd in ((1, 'l'), (-1, 'r')):
        m = a & (np.sign(v[:, 0]) == k); S, E, Hd = J[f'{sd}-shoulder'], J[f'{sd}-elbow'], J[f'{sd}-hand']; d = (Hd - S) / np.linalg.norm(Hd - S)
        x = np.cross(d, [0, 0, 1]); x /= np.linalg.norm(x); y = np.cross(d, x); r = v[m] - S
        uv[m, 0] = np.arctan2(r @ y, r @ x) * 0.055 + 2 * k; uv[m, 1] = -(r @ d)
    return Shell(v, q, W1, uv, a.astype('f8'), B.dense[used])


def finer(S, times=1):
    """Every four-sided face in four, with its corners eased into a smooth surface."""
    for _ in range(times):
        f, n = S.f, len(S.rest)
        e = np.sort(np.concatenate([np.stack([f[:, k], f[:, (k + 1) % 4]], 1) for k in range(4)]), 1)
        u, inv = np.unique(e, axis=0, return_inverse=True); inv = inv.reshape(4, -1).T
        mid = lambda a: np.concatenate([a, a[u].mean(1), a[f].mean(1)])
        E, C = n + inv, n + len(u) + np.arange(len(f))
        g = np.concatenate([np.stack([f[:, k], E[:, k], C, E[:, (k + 3) % 4]], 1) for k in range(4)])
        # a tube's seam: the far side of a jump in the pattern is not averaged across it
        uv = mid(S.uv); far = np.abs(S.uv[u][:, 0, 0] - S.uv[u][:, 1, 0]) > 0.2; uv[n:n + len(u)][far] = S.uv[u][far, 0]
        fc = (np.abs(S.uv[f][:, :, 0] - S.uv[f][:, :1, 0]) > 0.2).any(1); uv[n + len(u):][fc] = S.uv[f][fc, 0]
        T = Shell(mid(S.rest), g, mid(S.W), uv, mid(S.sleeve), mid(S.dense)); nb = neighbours(len(T.rest), g)
        edge = np.zeros(len(T.rest)); edge[np.unique(np.concatenate(rim(g)))] = 1
        T.rest = relax(T.rest, nb, 0.5, 2, hold=edge); T.v = T.rest.copy(); S = T
    return S


def settle(S, B, pin, frames=36, stiff=15.0, bend=0.5, mass=0.3, press=0.0, gap=0.003, start=None, also=(), shrink=0.0, quality=8, self_=True, air=1.0, log=True):
    """Let the cloth fall on the seated body. `pin` (0 to 1 a corner) holds it to where the bones carry it."""
    import time
    t0 = time.time()
    sc = bpy.context.scene; made = []
    p = B.move(plain(B)); q = B.H.quads[B.H.faces('body')]; used = np.unique(q); at = np.full(len(p), -1); at[used] = np.arange(len(used))
    def obj(name, v, f):
        me = bpy.data.meshes.new(name); me.from_pydata([tuple(x) for x in v], [], [tuple(int(i) for i in t) for t in f]); me.update()
        o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); made.append(o); return o
    for name, v, f in [('body', p[used], at[q])] + [(f'also{i}', *a) for i, a in enumerate(also)]:
        o = obj(name, v, f); c = o.modifiers.new('c', 'COLLISION'); c.settings.thickness_outer = gap; c.settings.thickness_inner = 0.02; c.settings.cloth_friction = 12; c.settings.damping = 0.5
    v0 = B.move(S.rest, S.W) if start is None else start
    o = obj('cloth', v0, S.f)
    o.shape_key_add(name='now'); k = o.shape_key_add(name='cut'); k.data.foreach_set('co', S.rest.astype('f4').ravel()); k.value = 0
    g = o.vertex_groups.new(name='pin')
    for i, w in enumerate(pin):
        if w > 0.001: g.add([i], float(w), 'REPLACE')
    d = o.vertex_groups.new(name='dense'); d.add([int(i) for i in np.nonzero(S.dense > 0.05)[0]], 1.0, 'REPLACE')
    m = o.modifiers.new('cloth', 'CLOTH'); s = m.settings
    s.quality = quality; s.mass = mass; s.air_damping = air; s.bending_model = 'ANGULAR'
    s.tension_stiffness = s.compression_stiffness = stiff; s.shear_stiffness = stiff * 0.33; s.bending_stiffness = bend
    s.tension_damping = s.compression_damping = 8; s.shear_damping = 8; s.bending_damping = 1.0
    s.vertex_group_mass = 'pin'; s.pin_stiffness = 1.0; s.shrink_min = shrink
    s.rest_shape_key = o.data.shape_keys.key_blocks['cut']
    if press: s.use_pressure = True; s.uniform_pressure_force = press
    c = m.collision_settings; c.collision_quality = 3; c.distance_min = gap; c.use_self_collision = self_; c.self_distance_min = 0.004; c.self_friction = 5; c.vertex_group_self_collisions = 'dense'
    m.point_cache.frame_start = 1; m.point_cache.frame_end = frames
    sc.frame_start, sc.frame_end = 1, frames
    for i in range(1, frames + 1): sc.frame_set(i)
    ev = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); me = ev.to_mesh(); out = np.zeros(len(me.vertices) * 3, 'f4'); me.vertices.foreach_get('co', out); ev.to_mesh_clear()
    for x in made: bpy.data.objects.remove(x, do_unlink=True)
    sc.frame_set(1)
    S.v = out.reshape(-1, 3).astype('f8')
    if log: print('settled', len(S.v), 'corners', frames, 'frames', round(time.time() - t0, 1), 's; moved', round(float(np.linalg.norm(S.v - v0, axis=1).mean()) * 1000, 1), 'mm, most', round(float(np.linalg.norm(S.v - v0, axis=1).max()) * 1000, 1))
    return S


# ---------------------------------------------------------------- what is laid on settled cloth

class Piece:
    """A made part: corners, faces (four corners each), places on the pattern in metres, and which cloth it is of."""

    def __init__(self, v, f, uv, cloth='main', W=None):
        self.v, self.f, self.uv, self.cloth, self.W = np.asarray(v, 'f8'), np.asarray(f, 'i4'), np.asarray(uv, 'f8'), cloth, W


def main(S):
    """The settled cloth itself, which remembers how it was cut: the weave is laid on by that."""
    p = Piece(S.v, S.f, S.uv, 'main', S.W); p.rest, p.sleeve = S.rest, S.sleeve; return p


def sleeves(P, B):
    """How far each corner goes with an arm. The armhole is cut where that is a little over half."""
    return sum(P.W[:, i] for i, n in enumerate(B.names) if n.split('.')[0] in ARM)


TRUNK, SLEEVE = 1.0, 1 / 3                                                  # how far round they are on the bolt of cloth: a weave that repeats 3, 6, 9… times a metre meets itself there


def places(B, r, sleeve):
    """Where points of the uncut, standing shape lie on the bolt of cloth, in metres, and how far round it is there: (points, faces) x 2.
    `sleeve` is 0 for the trunk and 1 or -1 for a sleeve."""
    J = B.J; uv = np.stack([np.arctan2(r[..., 0], -r[..., 1]) * TRUNK / (2 * math.pi), r[..., 2]], -1); far = np.full(r.shape[:-1], TRUNK)
    for k, sd in ((1, 'l'), (-1, 'r')):
        S, Hd = np.array(J[f'{sd}-shoulder']), np.array(J[f'{sd}-hand']); d = (Hd - S) / np.linalg.norm(Hd - S); x = np.cross(d, [0, 0, 1]); x /= np.linalg.norm(x); y = np.cross(d, x); m = sleeve == k; q = r[m] - S
        uv[m] = np.stack([np.arctan2(q @ y, q @ x) * SLEEVE / (2 * math.pi), -(q @ d)], -1); far[m] = SLEEVE
    return uv, far


def rows(P, B):
    """On a sleeve the weave follows the arm, whatever the cloth has been through: each row lies as far from the next as any
    other, measured on the settled cloth, and how far round it one is, is told by the bones. `row` in metres, `round` as (cos, sin)."""
    from scipy.sparse import csr_matrix, identity
    from scipy.sparse.linalg import spsolve
    P.row = np.zeros(len(P.v)); P.round = np.zeros((len(P.v), 2)); f = np.concatenate([P.f[:, [0, 1, 2]], P.f[:, [0, 2, 3]]]); f = f[(f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 0] != f[:, 2])]; on = sleeves(P, B)[f].mean(1) > 0.25
    for k, sd in ((1, 'l'), (-1, 'r')):
        a, e, h = (np.array(B.at(b, i)) for b, i in ((f'upper.{sd}', 0), (f'lower.{sd}', 0), (f'lower.{sd}', 1))); d1, d2 = (e - a) / np.linalg.norm(e - a), (h - e) / np.linalg.norm(h - e); m = (d1 + d2) / np.linalg.norm(d1 + d2)
        x = np.cross(d1, d2); x /= np.linalg.norm(x); y1, y2 = np.cross(d1, x), np.cross(d2, x); t = f[on & (np.sign(P.rest[f][..., 0].mean(1)) == k)]; used = np.unique(t); at = np.full(len(P.v), -1); at[used] = np.arange(len(used)); t = at[t]; v = P.v[used]
        past = lambda p, w: (lambda s: s * s * (3 - 2 * s))((((p - e) @ m) / w + 0.5).clip(0, 1))[:, None]; q = v - e; w = past(v, 0.05); r = np.stack([q @ x, (q @ y1) * (1 - w[:, 0]) + (q @ y2) * w[:, 0]], 1); P.round[used] = r / np.maximum(np.linalg.norm(r, axis=1, keepdims=True), 1e-9)
        A, C, D = v[t[:, 0]], v[t[:, 1]], v[t[:, 2]]; n = np.cross(C - A, D - A); two = np.maximum(np.linalg.norm(n, axis=1), 1e-12)[:, None]; n = n / two; w = past((A + C + D) / 3, 0.12); go = d1 * (1 - w) + d2 * w; go -= n * (go * n).sum(1, keepdims=True); go /= np.maximum(np.linalg.norm(go, axis=1, keepdims=True), 0.35)
        G = [np.cross(n, D - C) / two, np.cross(n, A - D) / two, np.cross(n, C - A) / two]; N = len(used); L = csr_matrix((N, N)); b = np.zeros(N)
        for i in range(3):
            np.add.at(b, t[:, i], (G[i] * go).sum(1) * two[:, 0] / 2)
            for j in range(3): L = L + csr_matrix(((G[i] * G[j]).sum(1) * two[:, 0] / 2, (t[:, i], t[:, j])), (N, N))
        P.row[used] = spsolve((L + identity(N) * 1e-9).tocsc(), b)
    return P


def under(P, over, B, gap=0.0030, show=0.022):
    """What is worn beneath stays beneath: any of it that stands through `over` goes back under it, the deeper the further in, and
    what lies more than `show` inside the edge is left out."""
    from scipy.spatial import cKDTree
    T = tree(over.v, over.f); edge = cKDTree(np.concatenate([over.v[np.asarray(c)] for c in rim(over.f)])); far = np.zeros(len(P.v)); skin = tree(B.posed(), B.H.quads[B.H.faces('body')]); m = over.v[over.f].mean(1)[::7]; n = np.cross(over.v[over.f[:, 2]] - over.v[over.f[:, 0]], over.v[over.f[:, 3]] - over.v[over.f[:, 1]])[::7]
    side = np.sign(sum((a - np.array(skin.find_nearest(Vector(a))[0])) @ b for a, b in zip(m, n)))      # which way its faces look
    for i, p in enumerate(P.v):
        c, n, _, d = T.find_nearest(Vector(p), 0.05)
        if c is None: continue
        c, n = np.array(c), np.array(n) * side
        e = edge.query(c)[0]; g = gap + 0.22 * min(e, 0.03)
        if e > 0.004: far[i] = e; P.v[i] = c - n * g if (p - c) @ n > -g else P.v[i]
    f = P.f[(far[P.f] < show).any(1)]; used = np.unique(f); at = np.full(len(P.v), -1); at[used] = np.arange(len(used)); return Piece(P.v[used], at[f], P.uv[used], P.cloth, P.W[used])


def sheet(P, close=False, uv=None, cloth='main'):
    """A grid of points (rows x columns x 3) as a surface; `close` joins the last column to the first."""
    P = np.asarray(P, 'f8'); r, c = P.shape[:2]
    if close: P = np.concatenate([P, P[:, :1]], 1); c += 1
    i = np.arange((r - 1) * c).reshape(r - 1, c)[:, :-1].ravel()
    f = np.stack([i, i + 1, i + c + 1, i + c], 1)
    if uv is None:
        du = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=1), axis=2).mean(0))]; dv = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=2).mean(1))]
        uv = np.stack(np.meshgrid(du, dv), -1)
    return Piece(P.reshape(-1, 3), f, np.asarray(uv).reshape(-1, 2), cloth)


def around(skin, a, b, rows, n=36, even=3, turn=0.0, ref=(0, -1, 0), reach=0.12):
    """A band round a limb or the neck: `rows` gives (how far from a to b, how far off the skin), each a number or one for
    each of the n places round it; the first place is where `ref` points."""
    a, b = np.array(a, 'f8'), np.array(b, 'f8'); d = b - a; L = np.linalg.norm(d); d /= L
    x = np.array(ref, 'f8'); x -= d * (x @ d); x /= np.linalg.norm(x); y = np.cross(d, x)
    h = 2 * math.pi * np.arange(n) / n + turn; U = np.cos(h)[:, None] * x + np.sin(h)[:, None] * y; out = []
    for t, off in rows:
        t = np.broadcast_to(np.asarray(t, 'f8'), n); C = a + d * (L * t)[:, None]; R = np.full(n, np.nan)
        for k in range(n):
            hit = skin.ray_cast(Vector(C[k] + U[k] * reach), Vector(-U[k]), reach)
            if hit[0] is not None: R[k] = reach - hit[3]
        R = np.where(np.isnan(R), np.nanmedian(R), R); med = np.median(R); R = np.clip(R, med * 0.6, med * 1.45)
        for _ in range(even): R = (np.roll(R, 1) + 2 * R + np.roll(R, -1)) / 4
        out.append(C + U * (R + np.broadcast_to(off, n))[:, None])
    return np.array(out)


def smooth_line(P, times=4, close=False):
    P = np.asarray(P, 'f8').copy()
    for _ in range(times):
        if close: P = (np.roll(P, 1, 0) + 2 * P + np.roll(P, -1, 0)) / 4
        else: P[1:-1] = (P[:-2] + 2 * P[1:-1] + P[2:]) / 4
    return P


def even_line(P, n):
    """A line of n points at even steps along another."""
    P = np.asarray(P, 'f8'); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    t = np.linspace(0, s[-1], n); return np.stack([np.interp(t, s, P[:, k]) for k in range(P.shape[1])], 1)


def push(P, T, off, inward=0.03):
    """Points kept at least `off` outside a surface."""
    P = np.asarray(P, 'f8'); Q = P.reshape(-1, 3).copy(); off = np.broadcast_to(off, len(Q))
    for i, p in enumerate(Q):
        c, n, _, d = T.find_nearest(Vector(p), 0.2)
        if c is None: continue
        n = np.array(n); h = (p - np.array(c)) @ n
        if -inward < h < off[i]: Q[i] = p + n * (off[i] - h)
    return Q.reshape(P.shape)



class Settled:
    """A garment after it has settled: its surface for laying things on, and where a spot of the cut cloth has gone to."""

    def __init__(self, S):
        self.S = S; self.now = tree(S.v, S.f); self.cut = tree(S.rest, S.f); self.n = normals(S.v, S.f)

    def spot(self, frm, to):
        """The place on the settled cloth of what a line from `frm` to `to` meets on the cut cloth: point, normal, faces."""
        frm, to = Vector(frm), Vector(to); hit = self.cut.ray_cast(frm, (to - frm).normalized(), (to - frm).length * 1.2)
        if hit[0] is None: raise ValueError(f'nothing at {tuple(frm)}')
        f = self.S.f[hit[2]]; R = self.S.rest[f]; w = weights_in(np.array(hit[0]), R)
        n = w @ self.n[f]; return w @ self.S.v[f], n / np.linalg.norm(n)

    def front(self, x, z): return self.spot((x, -0.6, z), (x, 0.0, z))


def weights_in(p, Q):
    """How near a point in a four-sided face is to each of its corners (sums to 1)."""
    best = None
    for t in ((0, 1, 2), (0, 2, 3)):
        a, b, c = Q[list(t)]; A = np.stack([b - a, c - a], 1); s, *_ = np.linalg.lstsq(A, p - a, rcond=None)
        w = np.zeros(4); w[t[0]] = 1 - s.sum(); w[t[1]] = s[0]; w[t[2]] = s[1]; bad = -min(w.min(), 0)
        if best is None or bad < best[0]: best = (bad, w)
    w = np.clip(best[1], 0, 1); return w / w.sum()


def cut_v(S, B, button, neck_x=0.058, foot_x=0.008):
    """Open the front of a jacket in a V, down to its button; the edges are drawn onto straight lines."""
    J = B.J; zn = J['neck'][2] - 0.005; yc = J['neck'][1]
    line = lambda z: foot_x + (neck_x - foot_x) * np.clip((z - button) / (zn - button), 0, 1.1)
    c = S.rest[S.f].mean(1); inside = (np.abs(c[:, 0]) < line(c[:, 2])) & (c[:, 2] > button) & (c[:, 1] < yc)
    S = S.keep(~inside)
    r = [ch for ch in rim(S.f) if max(S.rest[ch][:, 2]) > zn - 0.03][0]; ch = np.array(r[:-1]); P = S.rest[ch]
    m = (P[:, 1] < yc - 0.005) & (P[:, 2] > button - 0.012)
    S.rest[ch[m], 0] = np.sign(P[m, 0] + 1e-9) * line(P[m, 2])
    S.v = S.rest.copy(); return S, ch


def lapels(G, B, chain, wide=0.080, stand=0.028, fall=0.050, gorge=0.072):
    """The turned-back front edges of a jacket and its collar, laid on the settled cloth along the opening."""
    P = G.S.v[chain]; k = int(np.argmin(G.S.rest[chain][:, 2])); P = np.roll(P, -k, 0); R = np.roll(G.S.rest[chain], -k, 0)
    if R[3, 0] < 0: P = np.r_[P[:1], P[1:][::-1]]; R = np.r_[R[:1], R[1:][::-1]]                      # up the figure's own left first
    P = np.r_[P, P[:1]]; R = np.r_[R, R[:1]]
    n = 200; Q = even_line(np.c_[smooth_line(P, 3), R], n); P, R = smooth_line(Q[:, :3], 6), Q[:, 3:]
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; L = s[-1]
    t = np.gradient(P, axis=0); t /= np.linalg.norm(t, axis=1)[:, None]
    N = np.array([np.array(G.now.find_nearest(Vector(p))[1]) for p in P]); N = smooth_line(N, 14); N /= np.linalg.norm(N, axis=1)[:, None]
    O = np.cross(t, N); mid = P.mean(0); O *= np.sign(((P - mid) * O).sum(1))[:, None]; O /= np.linalg.norm(O, axis=1)[:, None]
    at = lambda A, x: np.stack([np.interp(x, s, A[:, j]) for j in range(3)], -1)
    nb = np.array(B.at('neck')); up = np.array(B.at('neck', 1)) - nb; up /= np.linalg.norm(up)
    front = np.array([0, -1.0, 0]); half = [i for i in range(n // 2) if (P[i] - nb) @ front < 0.012]; sh = s[half[0]] if half else L * 0.36
    sg = sh - gorge; out = []
    def lie(q, h, ref):
        c, m, _, d = G.now.find_nearest(Vector(q), 0.1)
        if c is None: return q
        m = np.array(m); m = m if m @ ref > 0 else -m; m = 0.5 * m + 0.5 * ref; m /= np.linalg.norm(m)
        return np.array(c) + m * h
    for side in (1, -1):
        g = []
        for u in np.linspace(0, 1, 30):
            x = sg * u; row = []
            w = wide * (0.04 + 0.96 * u ** 0.80)
            for d, h in ((-0.004, 0.0005), (0.0, 0.0065), (0.05, 0.0095), (0.14, 0.0085), (0.34, 0.0062), (0.60, 0.0050), (0.84, 0.0045), (0.97, 0.0042), (1.0, 0.0030), (1.0, 0.0002)):
                xx = x + 0.30 * max(d, 0) * w * u ** 3; xx = xx if side > 0 else L - xx
                p, o, m = at(P, xx), at(O, xx), at(N, xx); o /= np.linalg.norm(o); m /= np.linalg.norm(m)
                q = p + o * (d * w if d >= 0 else d); row.append(lie(q, h * (0.35 + 0.65 * min(1, u * 5)), m) if d > 0 else p + o * d + m * h)
            g.append(row)
        g = np.array(g); last = g[-1].copy(); m = at(N, sg if side > 0 else L - sg); g = np.concatenate([g, (last - m * 0.0042 * np.linspace(0.4, 1, len(last))[:, None])[None]])
        if side > 0: g = g[:, ::-1]
        out.append(sheet(g, cloth='turn'))
    # the collar: up beside the neck, over, and down on the shoulders
    g = []; x0 = sg - 0.004
    for u in np.linspace(0, 1, 66):
        x = x0 + (L - 2 * x0) * u; e = min(u, 1 - u) * 2; back = smooth01(e, 0.05, 0.62)
        p, o, m = at(P, x), at(O, x), at(N, x); o /= np.linalg.norm(o); m /= np.linalg.norm(m)
        H = 0.010 + (stand - 0.010) * back; F = fall * (1.0 - 0.10 * back); U = m * (1 - back) * 0.9 + up * back - o * 0.10; U /= np.linalg.norm(U)
        top = p + U * H; end = lie(p + o * F, 0.0050, m); row = [p - o * 0.003 - U * 0.004, p + U * H * 0.55 - o * 0.001, top - o * 0.0005, top + o * 0.0035 + U * 0.0022, top + o * 0.0080 - U * 0.0005]
        a = row[-1]
        for k in np.linspace(0, 1, 7)[1:]:
            q = a + (end - a) * k + (m * 0.35 + U * 0.65) * 0.006 * math.sin(math.pi * k) * back
            c, mm, _, d = G.now.find_nearest(Vector(q), 0.1); mm = np.array(mm); mm = mm if mm @ m > 0 else -mm; h = (q - np.array(c)) @ mm
            if h < 0.0058: q = q + mm * (0.0058 - h)
            row.append(q)
        row.append(lie(p + o * F, 0.0004, m)); g.append(row)
    g = np.array(g); m_ = len(g); w = np.array([smooth01(min(k, m_ - 1 - k) / (m_ - 1), 0.05, 0.22) for k in range(m_)])[:, None, None]
    for _ in range(26): g[1:-1] += (0.5 * (g[:-2] + g[2:]) - g[1:-1]) * 0.5 * w[1:-1]                 # one even sweep round the neck
    for k in range(m_):
        for j in range(5, g.shape[1] - 1):
            c, mm, _, d = G.now.find_nearest(Vector(g[k, j]), 0.1); x = P[min(n - 1, int(np.searchsorted(s, x0 + (L - 2 * x0) * k / (m_ - 1))))]; mm = np.array(mm); r = g[k, j] - nb; mm = mm if mm @ (r + up * 0.05) > 0 else -mm
            h = (g[k, j] - np.array(c)) @ mm; low = (0.0050 if j < g.shape[1] - 2 else 0.0042) + 0.0034 * (1 - smooth01(min(k, m_ - 1 - k) / (m_ - 1), 0.03, 0.10))      # its ends lie on the lapels
            if h < low: g[k, j] += mm * (low - h)
    ends = []
    for r, x in ((g[0], x0), (g[-1], L - x0)): m = at(N, x); ends.append(r - m * 0.0084 * np.linspace(0, 1, len(r))[:, None])
    g = np.concatenate([ends[0][None], g, ends[1][None]]); out.append(sheet(g[:, ::-1], cloth='turn'))
    return out


def smooth01(x, a, b):
    t = min(1.0, max(0.0, (x - a) / (b - a))); return t * t * (3 - 2 * t)


def disc(p, n, r, thick=0.0025, k=16, cloth='button'):
    """A button: a rounded disc with a dished face, on a spot of the cloth."""
    n = np.asarray(n, 'f8'); n = n / np.linalg.norm(n); x = np.cross(n, [0.0, 0.2, 1.0]); x /= np.linalg.norm(x); y = np.cross(n, x); g = []
    for q, h in ((1.0, 0.0), (1.02, 0.5), (0.95, 0.95), (0.82, 1.0), (0.70, 0.72), (0.30, 0.62), (0.0, 0.62)):
        g.append([p + n * (h * thick) + (x * math.cos(a) + y * math.sin(a)) * r * q for a in np.linspace(0, 2 * math.pi, k, endpoint=False)])
    return sheet(np.array(g), close=True, cloth=cloth)


def patch(G, corners, h=0.0022, nu=9, nv=4, cloth='main', droop=0.0):
    """A pocket's welt or flap: a four-sided piece laid on the front of the cloth, given in the cut cloth's (across, up)."""
    a, b, c, d = [np.array(x, 'f8') for x in corners]; g = []
    for v in np.r_[0, np.linspace(0, 1, nv), 1]:
        row = []
        for u in np.r_[0, np.linspace(0, 1, nu), 1]:
            x = (a * (1 - u) + b * u) * (1 - v) + (d * (1 - u) + c * u) * v; row.append(G.front(*x))
        g.append(row)
    P = np.array([[p for p, _ in r] for r in g]); N = np.array([[n for _, n in r] for r in g]); hh = np.full(P.shape[:2], h); hh[0] = hh[-1] = 0; hh[:, 0] = hh[:, -1] = 0
    return sheet((P + N * hh[..., None])[::-1], cloth=cloth)


def tee(B, button=-0.245, front=-0.036, back=0.026, off=0.0045):
    """A white crew-neck top: only what shows in the jacket's opening, and round the neck. Heights are given from the neck joint."""
    v = plain(B); p = B.move(v); H = B.H; q = H.quads[H.faces('body')]; zn = B.J['neck'][2]; yn = B.J['neck'][1]; body_ = tree(p, q)
    top = lambda y: zn + front + (back - front) * np.clip((y - yn + 0.065) / 0.10, 0, 1)
    c = v[q].mean(1); ok = (c[:, 2] < top(c[:, 1])) & (c[:, 2] > zn + button - 0.01) & (np.abs(c[:, 0]) < np.where(c[:, 2] > zn - 0.075, 0.115, 0.036 + 0.05 * np.clip((c[:, 2] - zn - button) / -button, 0, 1))) & ((c[:, 1] < yn - 0.01) | (c[:, 2] > zn - 0.04)); q = q[ok]
    used = np.unique(q); at = np.full(len(v), -1); at[used] = np.arange(len(used)); r, w = v[used], p[used]; f = at[q]
    ch = [np.array(x) for x in rim(f)]; edge = np.zeros(len(r)); [edge.__setitem__(x, 1) for x in ch]
    # the neckline drawn onto the slanting line where it should lie, on the standing body first
    ring = max(ch, key=lambda x: ((np.hypot(r[x][:, 0], r[x][:, 1] - yn) < 0.12) & (r[x][:, 2] > zn - 0.08)).sum()); rest_ = tree(v, H.quads[H.faces('body')])
    for i in np.unique(ring):
        if r[i][2] > zn - 0.08 and abs(r[i][0]) < 0.095:
            x = r[i].copy(); x[2] = top(x[1]); hit = rest_.find_nearest(Vector(x))[0]; r[i] = np.array(hit)
    W = B.W[used]; w = B.move(r, W)
    nb = neighbours(len(r), f); w = w + normals(w, f) * off; w = relax(w, nb, 0.5, 6, hold=edge); w = push(w, body_, off * 0.8)
    R = np.array(B.M['chest'].to_3x3()); flat = w @ (R / np.linalg.norm(R, axis=0)); out = [Piece(w, f, flat[:, [0, 2]], 'tee', W)]      # its rows run straight across the chest
    keep = [i for i in ring[:-1] if abs(r[i][2] - top(r[i][1])) < 0.012 and abs(r[i][0]) < 0.10]; P = w[keep]; closed = len(keep) > 0.7 * len(ring)
    P = even_line(np.r_[P, P[:1]], 73)[:-1]; P = smooth_line(P, 10, close=True)
    N = np.array([np.array(body_.find_nearest(Vector(x))[1]) for x in P]); N = smooth_line(N, 8, close=True); N /= np.linalg.norm(N, axis=1)[:, None]
    t = np.roll(P, -1, 0) - np.roll(P, 1, 0); U = np.cross(N, t); up = np.array(B.at('neck', 1)) - np.array(B.at('neck')); U *= np.sign(U @ up)[:, None]; U /= np.linalg.norm(U, axis=1)[:, None]
    g = np.array([P + U * a + N * b for a, b in ((-0.009, -0.002), (-0.0088, 0.0016), (-0.004, 0.0029), (0.003, 0.0031), (0.0085, 0.0022), (0.0102, 0.0002), (0.0070, -0.0040))])
    e = np.r_[0, np.cumsum(np.linalg.norm(np.diff(np.r_[P, P[:1]], axis=0), axis=1))]
    out.append(sheet(g, close=True, uv=np.stack(np.meshgrid(e, np.linspace(0, 0.02, len(g))), -1), cloth='rib')); return out


def hold(S, rules, soft=4):
    """How firmly each corner is held where the bones carry it: rules give (chain of corners, strength)."""
    p = np.zeros(len(S.v))
    for ch, k in rules: p[np.asarray(ch)] = np.maximum(p[np.asarray(ch)], k)
    q = relax(p[:, None], neighbours(len(S.v), S.f), 0.5, soft)[:, 0]; return np.clip(np.maximum(p, q), 0, 1)


def blazer(B, frames=26, button=-0.245, ease=0.017, sleeve=0.010, pad=0.012, bend=0.6, fine=True, **kw):
    """A jacket with a notched lapel, cut open in front and settled. Heights are given from the neck joint."""
    zn = B.J['neck'][2]
    S = shell(B, ease, sleeve, wrist=-0.035, high=0.010, low=0.10, smooth=30, long=1.05, shoulder=pad)
    if fine: S = finer(S)
    S, ch = cut_v(S, B, zn + button)
    B.pose(); rims = rim(S.f); z = lambda c: S.rest[c][:, 2].mean()
    cuffs = [c for c in rims if abs(S.rest[c][:, 0].mean()) > 0.2]; hem = [c for c in rims if abs(S.rest[c][:, 0].mean()) < 0.1 and z(c) < zn + button - 0.05]
    pin = hold(S, [(ch, 0.75)] + [(c, 0.6) for c in cuffs] + [(c, 0.35) for c in hem])
    settle(S, B, pin, frames=frames, bend=bend, mass=0.35, quality=6, **kw); S.arm = armpit(S, B); calm(S, cuffs + hem, joints=8)
    return S, ch, cuffs


def suit(S, ch, cuffs, B, button=-0.245, wide=0.080, **kw):
    """What is laid on the settled jacket: lapels, collar, buttons, the breast pocket and turned-in cuffs, over a crew-neck top."""
    G = Settled(S); zn = B.J['neck'][2]
    out = [main(S)] + lapels(G, B, ch, wide=wide, **kw)
    p, n = G.front(0.004, zn + button - 0.014); out.append(disc(p + n * 0.001, n, 0.0105))
    out.append(patch(G, ((0.072, zn - 0.120), (0.150, zn - 0.112), (0.150, zn - 0.094), (0.072, zn - 0.102))))
    out += [turned(G, c) for c in cuffs]; top = tee(B, button); return out + [under(top[0], out[0], B)] + top[1:]


def sweater(B, frames=26, ease=0.021, sleeve=0.012, bend=0.15, fine=True, long=1.07, drop=1.04, **kw):
    """A knitted jumper: looser than a jacket, softer, and a little too long in the sleeve."""
    S = shell(B, ease, sleeve, wrist=-0.05, high=-0.006, low=0.06, smooth=30, long=long, drop=drop)
    if fine: S = finer(S)
    B.pose(); rims = rim(S.f); x = lambda c: abs(S.rest[c][:, 0].mean()); z = lambda c: S.rest[c][:, 2].mean()
    cuffs = [c for c in rims if x(c) > 0.2]; neck = max([c for c in rims if x(c) < 0.1], key=z); hem = min([c for c in rims if x(c) < 0.1], key=z)
    pin = hold(S, [(neck, 1.0)] + [(c, 0.8) for c in cuffs] + [(hem, 0.6)])
    settle(S, B, pin, frames=frames, bend=bend, quality=6, **kw); S.arm = armpit(S, B); calm(S, [neck, hem] + cuffs, joints=8)
    for c in [neck] + cuffs: gather(S, B, c)
    return S, neck, cuffs


def knitted(S, neck, cuffs, B, collar='rolled', high=0.062, thick=0.0042):
    """The ribbed parts of a jumper: a collar (rolled over, or a plain standing one) and cuffs."""
    p = B.posed(); q = B.H.quads[B.H.faces('body')]; skin = tree(p, q); G = Settled(S); out = [main(S)]
    a, b = np.array(B.at('neck')), np.array(B.at('neck', 1)); L = np.linalg.norm(b - a); n = 60; T = thick
    c = np.cos(2 * math.pi * np.arange(n) / n); top = (high * 0.87 - high * 0.13 * c) / L        # lower in front than behind
    d = (b - a) / L; x = np.array([0, -1.0, 0]); x -= d * (x @ d); x /= np.linalg.norm(x); y = np.cross(d, x); ts = np.linspace(0.45, -0.75, 90); bare = around(skin, a, b, [(t, 0.0) for t in ts], n=n, even=4)
    clear = np.full((len(ts), n), -1.0)                                     # how far off the neck the jumper stands: by height, all round
    for i, t in enumerate(ts):
        C = a + d * (L * t)
        for k in range(n):
            u = math.cos(2 * math.pi * k / n) * x + math.sin(2 * math.pi * k / n) * y; h = G.now.ray_cast(Vector(C + u * 0.14), Vector(-u), 0.14)
            if h[0] is not None: clear[i, k] = 0.14 - h[3] - (bare[i, k] - C) @ u
    ring = lambda q, times: q if not times else ring((np.roll(q, 1) + 2 * q + np.roll(q, -1)) / 4, times - 1)
    def foot(off, longest=1.12):
        """How far down the neck the collar ends, all round: where the jumper stands `off` clear of it. The jumper leaves the
        nape late, so behind the collar is cut off at `longest` times its height and laid on the jumper instead (`over`)."""
        far = clear > off; t0 = np.where(far.any(0), ts[far.argmax(0)], ts[-1]); t0 = ring(np.max([np.roll(t0, j) for j in (-1, 0, 1)], 0), 8)
        return ring(np.maximum(t0, top - longest * high / L), 4)
    def over(t, off, usual):
        q = np.array([np.interp(-t_, -ts, clear[:, k]) for k, t_ in enumerate(np.broadcast_to(t, n))]); return off + np.maximum(0, ring(np.max([np.roll(q, j) for j in (-1, 0, 1)], 0), 4) - usual)
    if collar == 'rolled':                                                  # up inside, over, and down outside, a little fuller at the fold; its hem lies on the jumper
        low = foot(T * 2.3); at = lambda k: low + (top - low) * k
        rows = [(at(0.50), 0.0012), (at(0.85), 0.0016), (at(0.97), 0.0024), (at(1.015), T * 0.8), (at(1.03), T * 1.35), (at(1.01), T * 2.0), (at(0.93), T * 2.35), (at(0.75), T * 2.5), (at(0.50), T * 2.6),
                (at(0.27), T * 2.7), (at(0.10), T * 2.8), (at(0.03), T * 2.65), (at(0.015), T * 2.2), (at(0.05), T * 1.7), (at(0.16), T * 1.4)]; rows[6:] = [(t, over(t, o, T * 2.3)) for t, o in rows[6:]]
    else:
        low = foot(T * 1.25); at = lambda k: low + (top - low) * k
        rows = [(at(0.55), 0.0010), (at(0.88), 0.0014), (at(0.985), 0.0022), (at(1.01), T * 0.75), (at(0.99), T * 1.1), (at(0.90), T * 1.25), (at(0.65), T * 1.25), (at(0.38), T * 1.35), (at(0.16), T * 1.6), (at(0.04), T * 1.75), (at(-0.02), T * 1.7), (at(-0.05), T * 1.45), (at(-0.02), T * 1.0)]; rows[5:] = [(t, over(t, o, T * 1.25)) for t, o in rows[5:]]
    g = around(skin, a, b, rows, n=n, even=4)
    r = np.linalg.norm(np.diff(np.concatenate([g, g[:, :1]], 1), axis=1), axis=2).mean(); dv = np.r_[0, np.cumsum(np.linalg.norm(np.diff(g, axis=0), axis=2).mean(1))]
    uv = np.stack(np.meshgrid(np.arange(n + 1) * 0.36 / n, dv), -1); out.append(sheet(g, close=True, uv=uv, cloth='rib'))
    for s in 'lr':
        e, w = np.array(B.at(f'lower.{s}')), np.array(B.at(f'lower.{s}', 1)); M = 32; T = thick
        rows = [(0.905, 0.0010), (0.900, T * 1.0), (0.915, T * 1.35), (0.945, T * 1.15), (0.985, T * 1.05), (1.022, T * 1.1), (1.036, T * 0.85), (1.040, T * 0.45), (1.030, 0.0010), (1.000, 0.0008)]
        g = around(skin, e, w, rows, n=M, even=6, ref=(0, 0, 1)); dv = np.r_[0, np.cumsum(np.linalg.norm(np.diff(g, axis=0), axis=2).mean(1))]
        s_ = sheet(g, close=True, uv=np.stack(np.meshgrid(np.arange(M + 1) * 0.19 / M, dv), -1), cloth='rib'); s_.f = s_.f[:, ::-1]; out.append(s_)
    return out


def turned(G, chain, deep=0.014, thick=0.0022):
    """An edge turned in: the cloth seen from its end, so that it does not look like paper."""
    c = np.array(chain[:-1]); P = smooth_line(G.S.v[c], 2, close=True); m = P.mean(0)
    inn = m - P; inn /= np.linalg.norm(inn, axis=1)[:, None]; nb = G.S.v[np.unique(G.S.f[np.isin(G.S.f, c).any(1)])].mean(0); back = nb - m; back /= np.linalg.norm(back)
    inn -= back * (inn @ back)[:, None]; inn /= np.linalg.norm(inn, axis=1)[:, None]
    g = np.array([P, P - back * 0.0008 + inn * thick * 0.5, P + inn * thick, P + inn * thick * 1.5 + back * deep])
    s = sheet(g, close=True, cloth='main'); a = s.v[s.f]; n = np.cross(a[:, 2] - a[:, 0], a[:, 3] - a[:, 1]).reshape(3, -1, 3)[0]
    if (n * (-back)).sum(1).mean() < 0: s.f = s.f[:, ::-1]
    return s


def seen(B, neck=-0.075, nape=-0.02, wrist=0.80):
    """Which of the body's faces can be seen (true or false each): the head, the neck down to `neck` from its joint in front and `nape` behind, and the hands from the wrist on."""
    H = B.H; q = H.quads[H.faces('body')]; v = B.v; yn = B.J['neck'][1]; zn = B.J['neck'][2]
    head = B.W[:, B.names.index('head')] + B.W[:, B.names.index('neck')]
    low = zn + np.where(v[:, 1] < yn, neck, nape); ok = (head > 0.5) & (v[:, 2] > zn + nape) | (v[:, 2] > zn + 0.06) | (v[:, 2] > low) & (np.hypot(v[:, 0], (v[:, 1] - yn) * 0.8) < 0.075)
    hand = np.zeros(len(v), bool)
    for k, s in ((1, 'l'), (-1, 'r')):
        E, W = B.J[f'{s}-elbow'], B.J[f'{s}-hand']; d = W - E; t = ((v - E) @ d) / (d @ d); hand |= (np.sign(v[:, 0]) == k) & (t > wrist) & (np.abs(v[:, 0]) > 0.25)
    return (ok | hand)[q].all(1)


def gather(S, B, chain, off=0.0012, deep=0.030):
    """Draw an open edge in to the skin, and what is within `deep` of it part of the way, where a ribbed band will hold it."""
    p = B.posed(); skin = tree(p, B.H.quads[B.H.faces('body')]); c = np.unique(np.asarray(chain)); from mathutils import kdtree
    k = kdtree.KDTree(len(c)); [k.insert(S.v[i], j) for j, i in enumerate(c)]; k.balance(); v = S.v.copy()
    for i in range(len(v)):
        d = k.find(v[i])[2]
        if d > deep: continue
        q, n, _, h = skin.find_nearest(Vector(v[i]))
        w = 1 - smooth01(d, 0.0, deep); n = np.array(n); q = np.array(q); h = (v[i] - q) @ n; v[i] -= n * (h - off) * w if h > off else 0
    S.v = v; return S


def armpit(S, B):
    """1 in the fold under the arms, where a jacket that reaches forward bunches, and 0 a hand's breadth away."""
    out = np.zeros(len(S.rest))
    for k, s in ((1, 'l'), (-1, 'r')):
        c = B.J[f'{s}-shoulder'] + np.array([-0.014 * k, -0.04, -0.095]); out = np.maximum(out, np.exp(-((S.rest - c) ** 2).sum(1) / (2 * 0.055 ** 2)))
    return np.clip(out * 1.3, 0, 1)


BREAST = (8450, 1778)                                                       # where the base mesh is densest: no cloth follows it there


def drawn(S, i):
    """Draw these corners anew from what lies around them, as smooth as a stretched sheet can be."""
    from scipy.sparse import csr_matrix, diags, identity
    from scipy.sparse.linalg import spsolve
    n = len(S.v); a, b, k = neighbours(n, S.f); A = csr_matrix((np.ones(len(a)), (a, b)), (n, n)); L = identity(n) - diags(1 / np.maximum(k, 1)) @ A; Q = (L.T @ L).tocsr(); i = np.unique(i); o = np.setdiff1d(np.arange(n), i)
    if len(i): M = Q[i][:, i].tocsc(); R = Q[i][:, o]; S.v[i] = np.stack([spsolve(M, -(R @ S.v[o, j])) for j in range(3)], 1)


def chest(S, B, r=0.095, wide=0.05, cell=0.008):
    """The front of a top hangs smooth: on either side it is drawn anew from the cloth round about, as a thin plate would bend
    between those edges. The plate is worked out over the cut of the cloth, so it does not matter how close the corners lie."""
    from scipy.interpolate import RBFInterpolator
    flat = lambda p: np.stack([np.arctan2(p[..., 0], -p[..., 1]) * 0.155, p[..., 2]], -1); u = flat(S.rest)
    for c in BREAST:
        d = np.linalg.norm(u - flat(B.v[c]), axis=1); d[S.sleeve != 0] = 9; i = np.nonzero(d < r)[0]; o = np.nonzero((d >= r) & (d < r + wide))[0]
        o = o[np.unique(np.round(u[o] / cell).astype(int), axis=0, return_index=True)[1]]; P = RBFInterpolator(u[o], S.v[o], kernel='thin_plate_spline', smoothing=1e-6)(u[i])
        w = ((r - d[i]) / (0.2 * r)).clip(0, 1); S.v[i] += (P - S.v[i]) * (w * w * (3 - 2 * w))[:, None]


def ring(S, chain, deep):
    """Where a band will hold an open edge, the edge runs round evenly and the cloth goes to it without a pucker."""
    c = np.asarray(chain); c = c[:-1] if c[0] == c[-1] else c; P = smooth_line(S.v[c], 24, close=True); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(np.r_[P, P[:1]], axis=0), axis=1))]
    r = S.rest[c]; q = np.r_[0, np.cumsum(np.linalg.norm(np.diff(np.r_[r, r[:1]], axis=0), axis=1))]; t = q[:-1] / q[-1] * s[-1]; S.v[c] = np.stack([np.interp(t, s, np.r_[P, P[:1]][:, j]) for j in range(3)], 1)
    from scipy.spatial import cKDTree
    d = cKDTree(S.rest[c]).query(S.rest)[0]; drawn(S, np.setdiff1d(np.nonzero(d < deep)[0], c))


def calm(S, chains=(), times=3, joints=6, pinch=2.2):
    """Take the crumple out: edges eased along their own line, and the armpits smoothed."""
    nb = neighbours(len(S.v), S.f); v = S.v
    for c in chains:
        c = np.asarray(c); closed = c[0] == c[-1]; c = c[:-1] if closed else c; v[c] = smooth_line(v[c], times, close=closed)
    near = np.zeros(len(v)); [near.__setitem__(np.asarray(c), 1) for c in chains]; hold_ = near.copy(); near = np.clip(relax(near[:, None], nb, 0.5, 5)[:, 0] * 3, 0, 1)
    v = relax(v, nb, 0.5, 4, hold=1 - near * (1 - hold_))
    if joints: v = relax(v, nb, 0.5, joints, hold=1 - S.arm)
    if S.dense.max() > 0: v = relax(v, nb, 0.5, 220, hold=1 - np.clip(relax(S.dense[:, None], nb, 0.5, 3)[:, 0] * 1.6, 0, 1))
    for _ in range(12):                                                     # what is bent far more sharply than a fold is a pinch: ease it
        m = np.stack([np.bincount(nb[0], v[nb[1], i], len(v)) for i in range(3)], 1) / nb[2][:, None]; e = np.linalg.norm(m - v, axis=1); size = pinch * np.median(e[hold_ < 0.5]) + 1e-9
        w = np.clip((e - size) / size, 0, 1) * (1 - hold_); w = np.clip(relax(w[:, None], nb, 0.5, 2)[:, 0] * 2.5, 0, 1); v = relax(v, nb, 0.6, 1, hold=1 - w)
    S.v = v; return S
