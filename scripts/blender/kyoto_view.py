"""What lies beyond the tea pavilion in Kyoto: a valley of maples below its stage, with a five-storeyed pagoda and the hills in
the afternoon haze; the bamboo grove at its side; the trees behind the garden wall.

The trees are grown, leaf by leaf, a few of each kind; thousands of them stand on the slopes, and Cycles draws them once, all
round, as somebody at the table sees them. The haze is laid on afterwards by how far off each thing is.

    python3 kyoto_view.py render front|left|right OUT.npz [pixels a degree] [samples]

Units are the room's own (about 0.47 m), x to the right, y up, z toward whoever looks out.
"""
import math
import random
import sys

import bpy
import numpy as np

EYE = 3.7
SUN = (38.0, 25.0)                             # right of straight ahead, and up
SPAN = dict(front=(-45, 45, -18, 13), left=(-135, -45, -13, 13), right=(45, 135, -8, 13))
# What the polished floor mirrors: the same three sides seen from the floor itself, up to the tops of the near trees.
MIRROR = (-3, 45)
# The trees that stand close before the pavilion: where, how tall and wide, which way they grew, their leaves' four colours.
NEAR = dict(
    crimson=dict(at=(-20.5, -27.0), foot=-9.0, h=22.0, wide=11.0, seed=4, tones=('#6e0f12', '#b01c18', '#d63a1c', '#f08a34')),
    amber=dict(at=(18.5, -28.5), foot=-10.0, h=22.5, wide=11.5, seed=8, tones=('#a8380f', '#e0641a', '#f0962c', '#f7cf5a')),
    scarlet=dict(at=(28.0, -4.5), foot=-2.9, h=13.5, wide=8.6, seed=2, tones=('#7a1010', '#c4211a', '#e2481f', '#f4a03c')),
    # Taller than the eaves: only the floor shows it.
    over=dict(at=(-1.0, -36.0), foot=-14.0, h=35.0, wide=25.0, seed=12, tones=('#7a1210', '#b8261a', '#d8501c', '#f0a03a')))
CARD = dict(crimson=(9.0, -3.2, 12.0), amber=(9.0, -3.2, 12.0), scarlet=(8.6, -3.0, 11.4))    # half its width, foot and top
F = np.float32


def rgb(c):
    v = [int(c[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    return tuple(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in v)


# ------------------------------------------------------------ shapes

class Shape:
    """Faces gathered in arrays: points, faces of one length each, and a number at each point that the material reads."""

    def __init__(self):
        self.v, self.f, self.k, self.m, self.n = [], [], [], [], 0

    def add(self, v, f, k, m):
        v = np.asarray(v, F)
        self.v.append(v)
        self.k.append(np.broadcast_to(np.asarray(k, F), (len(v),)))
        for q in f:
            self.f.append(np.asarray(q) + self.n)
            self.m.append(np.full(len(q), m))
        self.n += len(v)

    def tube(self, pts, radii, seg, k, m):
        P = np.asarray(pts, F)
        n = len(P)
        t = np.gradient(P, axis=0)
        t /= np.linalg.norm(t, axis=1, keepdims=True) + 1e-9
        up = np.array([0.0, 0.0, 1.0], F) if abs(t[0][2]) < 0.9 else np.array([1.0, 0, 0], F)
        a = np.cross(t, up)
        a /= np.linalg.norm(a, axis=1, keepdims=True) + 1e-9
        b = np.cross(a, t)
        th = np.arange(seg) * 2 * math.pi / seg
        r = np.interp(np.linspace(0, 1, n), np.linspace(0, 1, len(radii)), radii)
        V = P[:, None] + (a[:, None] * np.cos(th)[None, :, None] + b[:, None] * np.sin(th)[None, :, None]) * r[:, None, None]
        i, j = np.meshgrid(np.arange(n - 1), np.arange(seg), indexing='ij')
        j1 = (j + 1) % seg
        q = np.stack([i * seg + j, i * seg + j1, (i + 1) * seg + j1, (i + 1) * seg + j], -1).reshape(-1, 4)
        self.add(V.reshape(-1, 3), [q], k, m)

    def leaves(self, at, out, size, k, m, form, rng):
        """One small flat shape (`form`: points round its middle) at each place, facing `out`, turned any way."""
        n = len(at)
        out = out / (np.linalg.norm(out, axis=1, keepdims=True) + 1e-9)
        r = rng.normal(size=(n, 3)).astype(F)
        a = np.cross(out, r)
        a /= np.linalg.norm(a, axis=1, keepdims=True) + 1e-9
        b = np.cross(out, a)
        c = len(form)
        s = np.broadcast_to(np.asarray(size, F), (n,))
        V = at[:, None] + (a[:, None] * form[None, :, 0, None] + b[:, None] * form[None, :, 1, None] + out[:, None] * form[None, :, 2, None]) * s[:, None, None]
        q = (np.arange(n)[:, None] * c + np.arange(c)[None]).astype(np.int64)
        self.add(V.reshape(-1, 3), [q], np.repeat(k, c), m)

    def mesh(self, name, mats):
        V, K = np.concatenate(self.v), np.concatenate(self.k)
        V = np.stack([V[:, 0], -V[:, 2], V[:, 1]], 1)
        me = bpy.data.meshes.new(name)
        size = np.concatenate([np.full(len(q), q.shape[1]) for q in self.f])
        loops = np.concatenate([q.ravel() for q in self.f])
        me.vertices.add(len(V))
        me.vertices.foreach_set('co', V.ravel())
        me.loops.add(len(loops))
        me.loops.foreach_set('vertex_index', loops.astype(np.int32))
        me.polygons.add(len(size))
        me.polygons.foreach_set('loop_start', np.concatenate([[0], np.cumsum(size)[:-1]]).astype(np.int32))
        me.polygons.foreach_set('material_index', np.concatenate(self.m).astype(np.int32))
        for m in mats:
            me.materials.append(m)
        a = me.attributes.new('k', 'FLOAT', 'POINT')
        a.data.foreach_set('value', K)
        me.update(calc_edges=True)
        return me


def star(lobes=5, deep=0.42, cup=0.10):
    """A maple leaf, or a twig's end of them: lobes round a middle, the longest ahead."""
    out = []
    for i in range(lobes * 2):
        a = math.pi * 2 * (i / (lobes * 2)) * 0.86 + math.pi * 0.14
        r = (1.0 if i % 2 == 0 else deep) * (0.72 + 0.28 * math.cos(a - math.pi))
        out.append((r * math.sin(a), r * math.cos(a), cup * r * r))
    return np.array(out, F)


BLADE = np.array([(0, -0.1, 0), (0.09, 0.25, 0.02), (0.07, 0.70, 0.0), (0.0, 1.15, -0.10), (-0.07, 0.70, 0.0), (-0.09, 0.25, 0.02)], F)
OVAL = np.array([(0.0, -0.55, 0), (0.34, -0.22, 0.06), (0.36, 0.22, 0.06), (0.0, 0.62, 0), (-0.36, 0.22, 0.06), (-0.34, -0.22, 0.06)], F)
TUFT = np.array([(0.0, -0.2, 0), (0.55, 0.30, 0.0), (0.16, 0.32, 0.05), (0.30, 0.95, 0.0), (0.0, 0.5, 0.08), (-0.30, 0.95, 0.0), (-0.16, 0.32, 0.05), (-0.55, 0.30, 0.0)], F)


def limb(rng, a, b, bend, n=7):
    """A crooked way from a to b."""
    a, b = np.asarray(a, F), np.asarray(b, F)
    t = np.linspace(0, 1, n)[:, None]
    w = np.sin(np.linspace(0, math.pi, n))[:, None]
    L = np.linalg.norm(b - a)
    side = rng.normal(size=3) * bend * L
    side2 = rng.normal(size=3) * bend * 0.5 * L
    return a + (b - a) * t + side * w + side2 * np.sin(np.linspace(0, 2 * math.pi, n))[:, None]


def smooth(P, k):
    """The same way in k steps for each one of P, without its corners."""
    P = np.asarray(P, F)
    Q = np.concatenate([[2 * P[0] - P[1]], P, [2 * P[-1] - P[-2]]])
    out = []
    for a, b, c, d in zip(Q, Q[1:], Q[2:], Q[3:]):
        for i in range(k):
            t = i / k
            out.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return np.array(out + [P[-1]], F)


def maple(seed, h=13.0, wide=8.5, leaves=9000, size=0.36, fine=False):
    """A Japanese maple: a short trunk that parts low, limbs that reach out, and flat clouds of leaves in tiers on them. `fine`:
    one to be seen from near by, its limbs round and its twigs drawn."""
    rng = np.random.default_rng(seed)
    S = Shape()
    if fine:
        own = np.random.default_rng(seed + 50)
        plain = S.tube

        def round_(pts, radii, seg, k, m):
            Q = smooth(pts, 5)
            n = len(Q)
            knots = 1 + 0.10 * np.sin(np.arange(n) * 1.3 + seed) * np.sin(np.arange(n) * 0.47)
            r = np.interp(np.linspace(0, 1, n), np.linspace(0, 1, len(radii)), radii) * knots
            plain(Q, r, max(8, seg * 2), np.clip(0.45 + own.normal(0, 0.16, n * max(8, seg * 2)), 0, 1), m)
        S.tube = round_
    fork = np.array([rng.normal() * 0.5, h * 0.24, rng.normal() * 0.5])
    S.tube(limb(rng, (0, -1.5, 0), fork, 0.06), [h * 0.032, h * 0.022, h * 0.020], 7, 0.5, 0)
    pads = []
    n = rng.integers(5, 7)
    for i in range(n):
        a = 2 * math.pi * (i + rng.uniform(-0.25, 0.25)) / n
        up = rng.uniform(0.48, 0.88)
        reach = wide * (1.12 - 0.62 * up) * rng.uniform(0.75, 1.05)
        tip = np.array([math.cos(a) * reach, h * up, math.sin(a) * reach])
        L = limb(rng, fork, tip, 0.10, 9)
        S.tube(L, [h * 0.015, h * 0.009, h * 0.004], 6, 0.5, 0)
        for j in range(rng.integers(5, 8)):
            t = rng.uniform(0.40, 1.0)
            p = L[int(t * 8)]
            b = a + rng.normal() * 0.9
            q = p + np.array([math.cos(b), rng.uniform(0.0, 0.42), math.sin(b)]) * wide * rng.uniform(0.18, 0.42)
            S.tube(limb(rng, p, q, 0.10, 5), [h * 0.005, h * 0.002], 4, 0.5, 0)
            pads.append((q, wide * rng.uniform(0.17, 0.30)))
            if fine:
                for _ in range(5):                                        # twigs, fanned out under the leaves
                    c = own.uniform(0, 6.28)
                    S.tube(limb(own, q, q + np.array([math.cos(c), own.uniform(-0.12, 0.10), math.sin(c)]) * pads[-1][1] * own.uniform(0.5, 0.85), 0.08, 4), [h * 0.0018, h * 0.0007], 3, 0.5, 0)
        pads.append((tip, wide * rng.uniform(0.22, 0.32)))
    top = fork + np.array([rng.normal() * 0.8, h * 0.72, rng.normal() * 0.8])
    S.tube(limb(rng, fork, top, 0.07, 8), [h * 0.014, h * 0.004], 6, 0.5, 0)
    pads.append((top, wide * 0.27))
    for j in range(6):
        b = rng.uniform(0, 6.28)
        pads.append((top + np.array([math.cos(b) * wide * 0.28, -h * rng.uniform(0.0, 0.14), math.sin(b) * wide * 0.28]), wide * rng.uniform(0.20, 0.30)))
    area = np.array([r * r for _, r in pads])
    pick = rng.choice(len(pads), leaves, p=area / area.sum())
    C, R = np.array([p for p, _ in pads], F)[pick], np.array([r for _, r in pads], F)[pick]
    th, ro = rng.uniform(0, 2 * math.pi, leaves), np.sqrt(rng.uniform(0, 1, leaves))
    edge = 1 + 0.22 * np.sin(th * 3 + pick) + 0.12 * np.sin(th * 7 + 2 * pick)
    y = rng.normal(0, 0.10, leaves) + 0.10 * (1 - ro ** 2) - 0.20 * ro ** 2.5
    at = C + np.stack([np.cos(th) * ro * edge, y, np.sin(th) * ro * edge], 1) * R[:, None]
    out = np.stack([np.cos(th) * ro * 0.5, np.ones(leaves), np.sin(th) * ro * 0.5], 1) + rng.normal(0, 0.42, (leaves, 3))
    k = np.clip(0.5 + 0.22 * rng.normal(size=leaves) + 0.25 * (at[:, 1] / h - 0.6) + 0.25 * np.sin(pick * 2.4), 0, 1)
    S.leaves(at.astype(F), out.astype(F), size * rng.uniform(0.7, 1.25, leaves), k, 1, star(), rng)
    return S


def round_tree(seed, h=15.0, wide=7.5, leaves=8000, size=0.42, form=OVAL):
    """An evergreen oak or a camphor: heaped crowns on a stout trunk."""
    rng = np.random.default_rng(seed)
    S = Shape()
    S.tube(limb(rng, (0, -2, 0), (rng.normal() * 0.4, h * 0.6, rng.normal() * 0.4), 0.04), [h * 0.035, h * 0.02], 7, 0.5, 0)
    heaps = []
    for i in range(16):
        a, u = 2.4 * i, (i + 0.5) / 16
        r = wide * math.sqrt(1 - (2 * abs(u - 0.45)) ** 2 * 0.72) * 0.62
        heaps.append((np.array([math.cos(a) * r, h * (0.36 + 0.55 * u), math.sin(a) * r]), wide * rng.uniform(0.30, 0.44)))
    pick = rng.integers(0, len(heaps), leaves)
    C, R = np.array([p for p, _ in heaps], F)[pick], np.array([r for _, r in heaps], F)[pick]
    d = rng.normal(size=(leaves, 3))
    d /= np.linalg.norm(d, axis=1, keepdims=True)
    d[:, 1] = np.abs(d[:, 1]) * 1.0 - 0.25 * (rng.random(leaves) < 0.3)
    at = C + d * R[:, None] * rng.uniform(0.78, 1.04, leaves)[:, None] * np.array([1, 0.80, 1])
    k = np.clip(0.45 + 0.2 * rng.normal(size=leaves) + 0.3 * d[:, 1], 0, 1)
    S.leaves(at.astype(F), (d + rng.normal(0, 0.45, (leaves, 3)) + np.array([0, 0.4, 0])).astype(F), size * rng.uniform(0.7, 1.3, leaves), k, 1, form, rng)
    return S


def cedar(seed, h=26.0, wide=4.6, leaves=9000):
    """A cedar, straight as a mast, its boughs hanging in short brushes."""
    rng = np.random.default_rng(seed)
    S = Shape()
    S.tube([(0, -2, 0), (0, h * 0.5, 0), (0, h, 0)], [h * 0.020, h * 0.012, h * 0.002], 7, 0.5, 0)
    u = rng.uniform(0, 1, leaves) ** 0.80
    bough = np.floor(u * 34)
    a = bough * 2.4 + rng.integers(0, 5, leaves) * 1.2566 + rng.normal(0, 0.20, leaves)
    r = wide * (1 - u) ** 0.80 * (0.82 + 0.3 * np.sin(bough * 5.1)) + 0.25
    ro = rng.uniform(0.25, 1.0, leaves) ** 0.6
    at = np.stack([np.cos(a) * r * ro, h * (0.20 + 0.80 * (bough / 34)) - 0.10 * r * ro ** 2 * 2.2 + rng.normal(0, 0.22, leaves), np.sin(a) * r * ro], 1)
    out = np.stack([np.cos(a) * 0.8, np.full(leaves, 0.7), np.sin(a) * 0.8], 1) + rng.normal(0, 0.35, (leaves, 3))
    k = np.clip(0.4 + 0.2 * rng.normal(size=leaves) + 0.35 * (ro - 0.5), 0, 1)
    S.leaves(at.astype(F), out.astype(F), 0.55 * rng.uniform(0.7, 1.3, leaves), k, 1, TUFT, rng)
    return S


def pine(seed, h=17.0, wide=7.0, leaves=9000):
    """A red pine: a trunk that has leaned with the years, dark flat clouds of needles far up it."""
    rng = np.random.default_rng(seed)
    S = Shape()
    lean = np.array([rng.normal() * 2.2, h * 0.94, rng.normal() * 2.2])
    T = limb(rng, (0, -2, 0), lean, 0.07, 12)
    S.tube(T, [h * 0.022, h * 0.016, h * 0.006], 7, 0.9, 0)
    pads = [(T[-1], wide * 0.34)]
    for i in range(13):
        t = rng.uniform(0.48, 0.98)
        p = T[int(t * 11)]
        a = 2.4 * i + rng.normal() * 0.3
        q = p + np.array([math.cos(a), rng.uniform(-0.05, 0.22), math.sin(a)]) * wide * (1.25 - 0.8 * t) * rng.uniform(0.7, 1.1)
        S.tube(limb(rng, p, q, 0.12, 6), [h * 0.007, h * 0.003], 5, 0.8, 0)
        pads.append((q, wide * rng.uniform(0.20, 0.33)))
        pads.append(((p * 0.35 + q * 0.65) + np.array([0, 0.3, 0]), wide * rng.uniform(0.16, 0.24)))
    area = np.array([r * r for _, r in pads])
    pick = rng.choice(len(pads), leaves, p=area / area.sum())
    C, R = np.array([p for p, _ in pads], F)[pick], np.array([r for _, r in pads], F)[pick]
    th, ro = rng.uniform(0, 2 * math.pi, leaves), np.sqrt(rng.uniform(0, 1, leaves))
    y = np.abs(rng.normal(0, 0.16, leaves)) * (1.1 - ro) + 0.12 * (1 - ro ** 2)
    at = C + np.stack([np.cos(th) * ro, y, np.sin(th) * ro], 1) * R[:, None]
    out = np.stack([np.cos(th) * ro, np.full(leaves, 1.1), np.sin(th) * ro], 1) + rng.normal(0, 0.35, (leaves, 3))
    S.leaves(at.astype(F), out.astype(F), 0.46 * rng.uniform(0.7, 1.3, leaves), np.clip(0.45 + 0.22 * rng.normal(size=leaves) + 0.8 * y, 0, 1), 1, TUFT, rng)
    return S


def culm(seed, h=30.0, r=0.20, leaves=3200):
    """One bamboo: a jointed pole that bows at its top, twigs in pairs, narrow leaves that hang."""
    rng = np.random.default_rng(seed)
    S = Shape()
    a = rng.uniform(0, 6.28)
    bow = np.array([math.cos(a), 0, math.sin(a)]) * h * rng.uniform(0.04, 0.14)
    at = lambda t: np.array([0, h * t - 0.06 * h * max(0, t - 0.6) ** 2 * 4, 0]) + bow * t ** 2.6
    n = 26
    pts, rad = [], []
    for i in range(n):                                                    # a ring at each joint
        t = i / n
        q = r * (1 - 0.86 * t ** 1.5)
        for d, k in ((0.0, 1.16), (0.004, 0.97), (0.5 / n, 0.98), (0.99 / n, 1.0)):
            pts.append(at(t + d))
            rad.append(q * k)
    P = np.array(pts, F)
    S.tube(P, rad, 7, np.repeat(np.interp(np.arange(len(P)), [0, len(P)], [0.35, 0.8]) - 0.3 * (np.arange(len(P)) % 4 == 1), 7), 0)
    where = []
    for i in range(84):
        t = rng.uniform(0.30, 1.0) ** 0.9
        b = rng.uniform(0, 6.28)
        L = h * rng.uniform(0.05, 0.12) * (1.25 - 0.6 * t)
        p = at(t)
        q = p + np.array([math.cos(b), rng.uniform(0.25, 0.8), math.sin(b)]) * L
        W = limb(rng, p, q - np.array([0, L * 0.25, 0]), 0.08, 5)
        S.tube(W, [0.035, 0.012], 3, 0.6, 0)
        where.append(W)
    W = np.concatenate(where)
    j = rng.integers(0, len(W), leaves)
    at_ = W[j] + rng.normal(0, 0.45, (leaves, 3)) * np.array([1, 0.7, 1])
    out = rng.normal(0, 0.8, (leaves, 3)) + np.array([0, 0.9, 0])
    S.leaves(at_.astype(F), out.astype(F), 0.50 * rng.uniform(0.7, 1.3, leaves), np.clip(0.5 + 0.25 * rng.normal(size=leaves), 0, 1), 1, BLADE, rng)
    return S


# ------------------------------------------------------------ colours

def shaded(name, low, high, through=0.0, own=False, rough=None):
    """A matt colour between two, by the number at each point; `through`: how much light comes out on the far side. `own`: times
    the colour each tree was given."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    N, L = m.node_tree.nodes, m.node_tree.links
    N.remove(N['Principled BSDF'])
    k = N.new('ShaderNodeAttribute')
    k.attribute_name = 'k'
    mix = N.new('ShaderNodeMix')
    mix.data_type = 'RGBA'
    L.new(k.outputs['Fac'], mix.inputs[0])
    mix.inputs[6].default_value = (*rgb(low), 1)
    mix.inputs[7].default_value = (*rgb(high), 1)
    col = mix.outputs[2]
    if own:
        info = N.new('ShaderNodeObjectInfo')
        mul = N.new('ShaderNodeMix')
        mul.data_type = 'RGBA'
        mul.blend_type = 'MULTIPLY'
        mul.inputs[0].default_value = 1.0
        L.new(col, mul.inputs[6])
        L.new(info.outputs['Color'], mul.inputs[7])
        col = mul.outputs[2]
    d = N.new('ShaderNodeBsdfDiffuse')
    L.new(col, d.inputs[0])
    out = d.outputs[0]
    if through:
        t = N.new('ShaderNodeBsdfTranslucent')
        L.new(col, t.inputs[0])
        s = N.new('ShaderNodeMixShader')
        s.inputs[0].default_value = through
        L.new(out, s.inputs[1])
        L.new(t.outputs[0], s.inputs[2])
        out = s.outputs[0]
    if rough is not None:
        g = N.new('ShaderNodeBsdfGlossy')
        g.inputs['Roughness'].default_value = rough
        s = N.new('ShaderNodeMixShader')
        s.inputs[0].default_value = 0.06
        L.new(out, s.inputs[1])
        L.new(g.outputs[0], s.inputs[2])
        out = s.outputs[0]
    L.new(out, N['Material Output'].inputs[0])
    return m


def flamed(name, tones, through=0.55):
    """The leaves of one tree seen close: four colours from the shaded ones to those the sun has turned most."""
    m = shaded(name, '#ffffff', '#ffffff', through)
    N, L = m.node_tree.nodes, m.node_tree.links
    k = next(n for n in N if n.type == 'ATTRIBUTE')
    r = N.new('ShaderNodeValToRGB')
    for i, c in enumerate(tones):
        e = r.color_ramp.elements[i] if i < 2 else r.color_ramp.elements.new(1.0)
        e.position, e.color = (0.12, 0.42, 0.72, 0.98)[i], (*rgb(c), 1)
    L.new(k.outputs['Fac'], r.inputs[0])
    for n in N:
        if n.type in ('BSDF_DIFFUSE', 'BSDF_TRANSLUCENT'):
            L.new(r.outputs[0], n.inputs[0])
    return m


# How each kind of tree is coloured this week: the leaf's colour, and how often.
MAPLES = (('#c3261a', 5), ('#a81c1c', 3), ('#d8431b', 5), ('#e2681f', 4), ('#e8912a', 3), ('#e6b93c', 2), ('#b9a23a', 1), ('#7f8d38', 1))
GREENS = (('#5d7036', 4), ('#4d6334', 4), ('#6f7c3a', 2), ('#8a8a3c', 1))
CEDARS = (('#41552f', 4), ('#4d5f34', 3), ('#5b6334', 1))
PINES = (('#48603a', 3), ('#567040', 2))


def choose(rnd, of):
    n = sum(w for _, w in of)
    q = rnd.random() * n
    for c, w in of:
        q -= w
        if q <= 0:
            return c
    return of[0][0]


# ------------------------------------------------------------ the land

def noise2(x, y, seed=3, octaves=5):
    rng = np.random.default_rng(seed)
    out, amp = np.zeros_like(x, dtype=np.float64), 1.0
    for o in range(octaves):
        g = rng.random((64, 64))
        i, j = np.floor(x).astype(int), np.floor(y).astype(int)
        a, b = x - i, y - j
        a, b = a * a * (3 - 2 * a), b * b * (3 - 2 * b)
        i, j = i % 64, j % 64
        i1, j1 = (i + 1) % 64, (j + 1) % 64
        out += amp * ((g[i, j] * (1 - a) + g[i1, j] * a) * (1 - b) + (g[i, j1] * (1 - a) + g[i1, j1] * a) * b - 0.5)
        x, y, amp = x * 2.03 + 7.1, y * 2.03 + 3.7, amp * 0.5
    return out


def step(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def land(x, z):
    """How high the ground is: the pavilion's hill falls away before it, a valley lies across, ridge behind ridge beyond it."""
    d = np.hypot(x, z)
    az = np.degrees(np.arctan2(x, -z))
    ahead = np.exp(-(az / 62.0) ** 4)
    roll = lambda k, o, seed: noise2(az / k + o, d / 900 + 3.0, seed, 4)
    front = (-15.0 - 27.0 * np.clip((d - 34) / 190, 0, 1) ** 0.8 + 5 * noise2(x / 70 + 3, z / 70 + 8, 6, 3)
             + 92 * step(380, 940, d) * (0.42 + 0.62 / (1 + np.exp((az + 6) / 8)) + 0.40 * roll(11, 4, 5))
             + 112 * step(1050, 1900, d) * (0.92 + 0.95 * roll(13, 9, 7)) + 330 * step(2700, 5200, d) * (0.86 + 0.9 * roll(16, 2, 9)))
    side = -2.6 + 0.17 * np.clip(d - 44, 0, 420) + 3 * noise2(x / 60, z / 60, 8, 3) * step(36, 80, d)
    return front * ahead + side * (1 - ahead)


def bird(x, z):
    return float(land(np.array([x], float), np.array([z], float))[0])


# ------------------------------------------------------------ what people built

def box(S, x0, x1, y0, y1, z0, z1, k, m):
    v = [(x, y, z) for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)]
    S.add(v, [[(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]], k, m)


def roof(S, w, y0, rise, top, lift, m, seg=10, rows=7):
    """A hipped roof on a square of half-width w: it sags as it falls and turns up at its corners. `top`: half its flat head."""
    for q in range(4):
        c, s = math.cos(q * math.pi / 2), math.sin(q * math.pi / 2)
        V = []
        for j in range(rows + 1):
            t = j / rows                                                  # 0 at the eave, 1 at the head
            r = w + (top - w) * t
            for i in range(seg + 1):
                u = 2 * i / seg - 1
                y = y0 + rise * (0.52 * t + 0.48 * t * t) + lift * abs(u) ** 3 * (1 - t) ** 2
                V.append((u * r * c + r * s, y, -u * r * s + r * c))
        n = seg + 1
        S.add(V, [[(j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i) for j in range(rows) for i in range(seg)]], [0.35 + 0.4 * ((i % 2) * 0.6 + 0.4 * j / rows) for j in range(rows + 1) for i in range(n)], m)
        V2 = [(v[0], v[1] - 0.05 * w, v[2]) for v in V[:n]] + [(v[0] * 0.66, y0 - 0.02 * w, v[2] * 0.66) for v in V[:n]]
        S.add(V[:n] + V2, [[(i, n + i, n + i + 1, i + 1) for i in range(seg)], [(n + i, 2 * n + i, 2 * n + i + 1, n + i + 1) for i in range(seg)]], 0.15, 2)


def pagoda():
    """Five storeys that grow narrower as they rise, each under its own roof, a tall bronze spire of nine rings."""
    S = Shape()
    y, w = 0.0, 7.2
    box(S, -10, 10, -5, 0, -10, 10, 0.6, 3)
    for i in range(5):
        h = 8.0 - 0.5 * i
        box(S, -w * 0.62, w * 0.62, y, y + h, -w * 0.62, w * 0.62, 0.7, 3)           # white plaster between dark timbers
        for q in range(4):
            c, s = math.cos(q * math.pi / 2), math.sin(q * math.pi / 2)
            T = lambda a, b, r: (a * c + r * s, b, -a * s + r * c)
            for x in (-0.62, -0.21, 0.21, 0.62):
                r = w * 0.635
                S.add([T((x - 0.035) * w, y, r), T((x + 0.035) * w, y, r), T((x + 0.035) * w, y + h, r), T((x - 0.035) * w, y + h, r)], [[(0, 1, 2, 3)]], 0.4, 2)
            for a, b in ((0.0, 0.10), (0.40, 0.46), (0.78, 1.0)):
                r = w * 0.64
                S.add([T(-0.66 * w, y + h * a, r), T(0.66 * w, y + h * a, r), T(0.66 * w, y + h * b, r), T(-0.66 * w, y + h * b, r)], [[(0, 1, 2, 3)]], 0.45, 2)
            r = w * 0.638
            S.add([T(-0.18 * w, y, r), T(0.18 * w, y, r), T(0.18 * w, y + h * 0.75, r), T(-0.18 * w, y + h * 0.75, r)], [[(0, 1, 2, 3)]], 0.9, 2)
            if i:                                                         # a railed gallery
                r = w * 0.80
                for a in (0.03, 0.17):
                    S.add([T(-r, y + h * a, r), T(r, y + h * a, r), T(r, y + h * (a + 0.03), r), T(-r, y + h * (a + 0.03), r)], [[(0, 1, 2, 3)]], 0.7, 2)
        roof(S, w * 1.42, y + h * 0.98, 4.4, w * 0.50, 1.5, 1)
        y += h + 2.9
        w *= 0.90
    S.tube([(0, y - 1, 0), (0, y + 22, 0)], [0.45, 0.18], 8, 0.6, 4)
    for i in range(9):
        q = y + 6.5 + 1.25 * i
        S.tube([(0, q - 0.18, 0), (0, q, 0), (0, q + 0.18, 0)], [0.5, 1.75 - 0.10 * i, 0.5], 12, 0.6, 4)
    return S


def hall(w=26.0, d=17.0, h=9.0):
    """A temple hall under a great curved roof of grey tiles."""
    S = Shape()
    box(S, -w, w, 0, h, -d, d, 0.75, 3)
    for i in range(-6, 7):
        for z in (-d - 0.1, d + 0.1):
            box(S, i * w / 6 - 0.35, i * w / 6 + 0.35, 0, h, z - 0.3, z + 0.3, 0.5, 2)
    box(S, -w - 0.2, w + 0.2, h * 0.80, h, -d - 0.3, d + 0.3, 0.4, 2)
    n, rows = 24, 10
    for s in (-1, 1):                                                     # two long slopes, sagging, their corners up
        V = []
        for j in range(rows + 1):
            t = j / rows
            z = (d + 6) * (1 - t) + 0.3 * t
            for i in range(n + 1):
                u = 2 * i / n - 1
                V.append((u * (w + 6.5 - 5.0 * t), h + 15.5 * (0.42 * t + 0.58 * t * t) + 2.0 * abs(u) ** 5 * (1 - t) ** 2, s * z))
        q = [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i) for j in range(rows) for i in range(n)]
        S.add(V, [q], [0.35 + 0.35 * (i % 2) + 0.2 * j / rows for j in range(rows + 1) for i in range(n + 1)], 1)
    for s in (-1, 1):
        S.add([(s * (w + 2.0), h + 4.0, -d * 0.6), (s * (w + 2.0), h + 4.0, d * 0.6), (s * (w + 1.6), h + 15.0, 0)], [[(0, 1, 2)]], 0.8, 3)
    box(S, -w - 2.0, w + 2.0, h + 15.0, h + 17.2, -0.8, 0.8, 0.2, 1)
    return S


# ------------------------------------------------------------ the picture

def scene(side, px, samples):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'
    sc.cycles.device = 'CPU'
    sc.cycles.samples = samples
    sc.cycles.use_adaptive_sampling = True
    sc.cycles.adaptive_threshold = 0.02
    sc.cycles.max_bounces, sc.cycles.diffuse_bounces, sc.cycles.transmission_bounces, sc.cycles.transparent_max_bounces = 5, 4, 4, 4
    sc.cycles.use_denoising = False
    az0, az1, el0, el1 = SPAN[side]
    sc.render.resolution_x, sc.render.resolution_y = round((az1 - az0) * px), round((el1 - el0) * px)
    cam = bpy.data.objects.new('eye', bpy.data.cameras.new('eye'))
    cam.data.type = 'PANO'
    cam.data.panorama_type = 'EQUIRECTANGULAR'
    cam.data.longitude_min, cam.data.longitude_max = math.radians(az0), math.radians(az1)
    cam.data.latitude_min, cam.data.latitude_max = math.radians(el0), math.radians(el1)
    cam.data.clip_end = 20000
    cam.location, cam.rotation_euler = (0, 0, EYE), (math.pi / 2, 0, 0)   # looks along +y of Blender, the room's -z
    sc.collection.objects.link(cam)
    sc.camera = cam
    a, e = (math.radians(v) for v in ((16.0, 30.0) if side == 'right' else SUN))   # a little cheating: or its trees would only show their shade
    sun = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN'))
    sun.data.energy, sun.data.angle, sun.data.color = 9.5, math.radians(1.2), rgb('#ffdcae')
    # a sun shines along its own -z: from where it stands toward the table
    from mathutils import Vector
    d = Vector((math.sin(a) * math.cos(e), math.cos(a) * math.cos(e), math.sin(e)))
    sun.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()
    sc.collection.objects.link(sun)
    w = bpy.data.worlds.new('sky')
    sc.world = w
    w.use_nodes = True
    w.node_tree.nodes['Background'].inputs[0].default_value = (*rgb('#b9cfe6'), 1)
    w.node_tree.nodes['Background'].inputs[1].default_value = dict(front=1.15, left=1.5, right=2.3)[side]
    return sc


def stand(sc, me, x, y, z, s, turn, colour=None):
    o = bpy.data.objects.new(me.name, me)
    o.location = (x, -z, y)
    o.rotation_euler = (0, 0, turn)
    o.scale = (s, s, s) if isinstance(s, (int, float)) else s
    if colour:
        o.color = (*rgb(colour), 1)
    sc.collection.objects.link(o)
    return o


def ground(sc, mat, r0, r1, a0, a1):
    n, k = 260, 200
    d = r0 * (r1 / r0) ** np.linspace(0, 1, n)
    a = np.radians(np.linspace(a0, a1, k))
    D, A = np.meshgrid(d, a, indexing='ij')
    x, z = D * np.sin(A), -D * np.cos(A)
    S = Shape()
    i, j = np.meshgrid(np.arange(n - 1), np.arange(k - 1), indexing='ij')
    q = np.stack([i * k + j, i * k + j + 1, (i + 1) * k + j + 1, (i + 1) * k + j], -1).reshape(-1, 4)
    S.add(np.stack([x, land(x, z), z], -1).reshape(-1, 3), [q], np.clip(0.5 + noise2(x / 9, z / 9, 11, 4), 0, 1).ravel(), 0)
    stand(sc, S.mesh('ground', [mat]), 0, 0, 0, 1.0, 0)


def grow(side, sc, dense=1.0):
    rnd = random.Random(17)
    bark, smooth = shaded('bark', '#4a4038', '#7a6a5a'), shaded('red bark', '#5a4234', '#9a6448')
    leaf = shaded('leaf', '#8c8c8c', '#ffffff', 0.52, True)
    dark = shaded('dark leaf', '#5a5a5a', '#ffffff', 0.25, True, 0.45)
    maples = [maple(s, h, w).mesh(f'maple{s}', [bark, leaf]) for s, h, w in ((1, 13, 8.6), (2, 12, 8.0), (3, 15, 9.4), (4, 11, 7.6), (5, 14, 8.2))]
    greens = [round_tree(s, h, w).mesh(f'green{s}', [bark, dark]) for s, h, w in ((11, 16, 7.6), (12, 19, 8.6), (13, 14, 7.0))]
    close = [maple(s, h, w, 30000, 0.20).mesh(f'close{s}', [bark, leaf]) for s, h, w in ((1, 13, 8.6), (2, 12, 8.0), (3, 15, 9.4), (4, 11, 7.6), (5, 14, 8.2))]
    # the same with fewer, larger leaves, for where nobody can tell
    thin = [maple(s, h, w, 1500, 0.95).mesh(f'thin{s}', [bark, leaf]) for s, h, w in ((1, 13, 8.6), (2, 12, 8.0), (3, 15, 9.4))]
    few = [round_tree(s, h, w, 1500, 1.0).mesh(f'few{s}', [bark, dark]) for s, h, w in ((11, 16, 7.6), (12, 19, 8.6), (13, 14, 7.0))]
    cedars = [cedar(s, h, w).mesh(f'cedar{s}', [bark, dark]) for s, h, w in ((21, 27, 4.8), (22, 32, 5.2), (23, 24, 4.4))]
    pines = [pine(s, h, w).mesh(f'pine{s}', [smooth, dark]) for s, h, w in ((31, 18, 7.4), (32, 21, 8.2))]
    earth = shaded('earth', '#23230f', '#474a22')
    a0, a1 = SPAN[side][:2]
    ground(sc, earth, 24, 9000, a0 - 25, a1 + 25)
    tile, wood, wall, bronze = shaded('tile', '#4a5056', '#8a9298', rough=0.4), shaded('wood', '#2c1e16', '#5e4230'), shaded('wall', '#c8b89c', '#efe6d4'), shaded('bronze', '#3c4a40', '#6a7a64')
    built = [tile, wood, wall, bronze]
    red = shaded('vermilion', '#7c2616', '#c8492a')
    put = lambda me, x, z, s, c, y=0.0: stand(sc, me, x, bird(x, z) + y, z, s, rnd.random() * 6.3, c)
    clear = []                                                            # nothing grows where somebody has built

    def at(az, d):
        return d * math.sin(math.radians(az)), -d * math.cos(math.radians(az))
    if side == 'front':
        x, z = at(-17.0, 455)
        stand(sc, pagoda().mesh('pagoda', [earth, tile, red, wall, bronze]), x, bird(x, z) + 9, z, 1.32, 0.45)
        clear += [(x * k, z * k, r) for k, r in ((1.0, 30), (0.94, 28), (0.88, 24))]
        x, z = at(15.5, 560)
        stand(sc, hall().mesh('hall', [earth, *built]), x, bird(x, z) + 9, z, 1.0, -0.62)
        clear += [(x * k, z * k, r) for k, r in ((1.0, 34), (0.92, 30), (0.85, 22))]
    # Trees, thinner on the ground the farther off, from the foot of the stage to the ridge.
    rings = ((42, 62, 40), (62, 95, 95), (95, 150, 220), (150, 240, 420), (240, 400, 800), (400, 700, 1900), (700, 1100, 2900), (1100, 2000, 6500), (2000, 5400, 2600))
    if side != 'front':
        rings = ((41, 58, 44), (58, 95, 110), (95, 160, 190), (160, 300, 330), (300, 700, 600), (700, 1500, 700))
    for d0, d1, n in rings:
        for _ in range(round(n * dense)):
            d = math.sqrt(rnd.uniform(d0 * d0, d1 * d1))
            az = rnd.uniform(a0 - 12, a1 + 12)
            x, z = at(az, d)
            if any(math.hypot(x - p, z - q) < r for p, q, r in clear):
                continue
            if side == 'right' and az < 66 and d < 200 and rnd.random() < 0.72:   # the sun comes in here
                continue
            far = min(1.0, d / 1200)
            copse = noise2(np.array([x / 160 + 4.0]), np.array([z / 160 + 1.0]), 21, 3)[0]
            t = rnd.random() + copse * 0.9
            s = rnd.uniform(0.8, 1.2) * (1.0 + 0.7 * far) * (1.0 if d < 2000 else 2.4)
            near = side == 'front' and d < 240
            if near:                                                      # below the stage nearly all are maples
                t = t * 0.62 if rnd.random() < 0.90 or d < 130 else t
                s *= 1.0 + 0.55 * step(110, 40, d)
            elif side == 'right' and d < 95 and rnd.random() < 0.72:
                t *= 0.5
            room = 9e9
            if near:                                                      # and they leave the middle of the view open
                low = -4.6 + 6.0 * step(9, 27, abs(az + 2)) + rnd.uniform(-1.2, 0.8)
                room = EYE + d * math.tan(math.radians(low)) - bird(x, z)
                if room < 5:
                    continue
            if t < 0.76 - 0.18 * far - (0.0 if d < 240 else 0.04):
                put(rnd.choice(thin if d > 400 else close if d < 260 else maples), x, z, min(s, room / 13), choose(rnd, MAPLES))
            elif t < 0.92:
                put(rnd.choice(few if d > 400 else greens), x, z, min(s, room / 16.5), choose(rnd, GREENS))
            elif t < 1.10:
                put(rnd.choice(cedars), x, z, min(s * 0.9, room / 24), choose(rnd, CEDARS))
            else:
                put(rnd.choice(pines), x, z, min(s, room / 18), choose(rnd, PINES))


def grove(sc, dense=1.0, near=False):
    """Bamboo, close as rain, on a bank that climbs away from the pavilion."""
    rnd = random.Random(5)
    skin, leaf = shaded('culm', '#4f6a2c', '#93a552', rough=0.3), shaded('blade', '#8a8a8a', '#ffffff', 0.55, True)
    kinds = [culm(s, h, r).mesh(f'culm{s}', [skin, leaf]) for s, h, r in ((1, 30, 0.21), (2, 34, 0.24), (3, 27, 0.18), (4, 32, 0.22), (5, 36, 0.25), (6, 29, 0.20))]
    earth = shaded('litter', '#2e2a16', '#6e6034')
    ground(sc, earth, 24, 1200, -160, -20)
    for d0, d1, n in (((24, 37, 70),) if near else ()) + ((37, 50, 130), (50, 70, 230), (70, 105, 480), (105, 170, 900), (170, 300, 1500)):
        for _ in range(round(n * dense)):
            d, az = math.sqrt(rnd.uniform(d0 * d0, d1 * d1)), rnd.uniform(-150, -30)
            x, z = d * math.sin(math.radians(az)), -d * math.cos(math.radians(az))
            c = rnd.choice(('#93a83c', '#a9b648', '#84993a', '#b9bd58', '#c9c268'))
            stand(sc, rnd.choice(kinds), x, bird(x, z) - 0.5, z, rnd.uniform(0.85, 1.15), rnd.random() * 6.3, c)


def close(name, leaves=70000, size=0.17):
    """One of the trees before the pavilion, leaf by leaf, where it stands."""
    q = NEAR[name]
    T = maple(q['seed'], q['h'], q['wide'], leaves, size, True)
    return T.mesh(name, [shaded(f'bark {name}', '#3a322b', '#6e6052'), flamed(f'leaf {name}', q['tones'])]), q


def put_close(sc, name, **kw):
    me, q = close(name, **kw)
    me.polygons.foreach_set('use_smooth', np.ones(len(me.polygons), bool))
    stand(sc, me, q['at'][0], q['foot'], q['at'][1], 1.0, 0.0)


def card(name, out, px=36.0, samples=64):
    """One near tree cut out, seen level from the table, in two halves: the boughs this side of its trunk and those behind it."""
    import os
    import tempfile
    from mathutils import Vector
    sc = scene('front', 1, samples)
    if os.environ.get('THREADS'):
        sc.render.threads_mode, sc.render.threads = 'FIXED', int(os.environ['THREADS'])
    put_close(sc, name)
    earth = shaded('earth', '#23230f', '#474a22')
    ground(sc, earth, 24, 300, -160, 160)
    for o in sc.collection.objects:
        if o.name.startswith('ground'):
            o.visible_camera = False
    (x, z), (half, y0, y1) = NEAR[name]['at'], CARD[name]
    d = Vector((x, -z, 0)).normalized()
    cam = sc.camera
    cam.data.type, cam.data.ortho_scale = 'ORTHO', max(2 * half, y1 - y0)
    cam.location = Vector((x, -z, (y0 + y1) / 2)) - d * 60
    cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    sc.render.resolution_x, sc.render.resolution_y = round(2 * half * px), round((y1 - y0) * px)
    sc.render.film_transparent = True
    sc.cycles.use_denoising = True
    sc.cycles.denoising_input_passes, sc.cycles.denoising_prefilter = 'RGB_ALBEDO_NORMAL', 'ACCURATE'
    tmp = tempfile.mkdtemp()
    sheets = []
    for a, b in ((60.0, 120.0), (20.0, 60.0)):                            # behind the trunk, then before it
        cam.data.clip_start, cam.data.clip_end = a, b
        sheets.append(shot(sc, os.path.join(tmp, f'{a}.exr')))
    np.savez(out, back=sheets[0].astype(np.float16), front=sheets[1].astype(np.float16))


def veil():
    """In place of every colour: how much haze lies before it. Red: what the distance alone lays there; green: the mist that lies in
    the low ground."""
    m = bpy.data.materials.new('veil')
    m.use_nodes = True
    N, L = m.node_tree.nodes, m.node_tree.links
    N.remove(N['Principled BSDF'])
    cam, geo, e = N.new('ShaderNodeCameraData'), N.new('ShaderNodeNewGeometry'), N.new('ShaderNodeEmission')

    def math_(op, a, b=None):
        q = N.new('ShaderNodeMath')
        q.operation = op
        for i, v in enumerate((a, b)):
            if v is None:
                continue
            if isinstance(v, (int, float)):
                q.inputs[i].default_value = v
            else:
                L.new(v, q.inputs[i])
        return q.outputs[0]
    d = cam.outputs['View Distance']
    far = math_('SUBTRACT', 1.0, math_('POWER', math.e, math_('MULTIPLY', d, -1 / 2600)))
    xyz, both = N.new('ShaderNodeSeparateXYZ'), N.new('ShaderNodeCombineXYZ')
    L.new(geo.outputs['Position'], xyz.inputs[0])
    low = math_('POWER', math.e, math_('MULTIPLY', math_('ADD', xyz.outputs[2], 34.0), -1 / 26))
    mist = math_('SUBTRACT', 1.0, math_('POWER', math.e, math_('MULTIPLY', math_('MULTIPLY', math_('MINIMUM', low, 2.0), d), -1 / 1500)))
    L.new(far, both.inputs[0])
    L.new(mist, both.inputs[1])
    L.new(both.outputs[0], e.inputs[0])
    L.new(e.outputs[0], N['Material Output'].inputs[0])
    return m


def shot(sc, path):
    im = sc.render.image_settings
    im.file_format, im.color_depth = 'OPEN_EXR', '32'
    sc.render.filepath = path
    bpy.ops.render.render(write_still=True)
    a = bpy.data.images.load(path, check_existing=False)
    w, h = a.size
    v = np.empty(w * h * 4, F)
    a.pixels.foreach_get(v)
    bpy.data.images.remove(a)
    return v.reshape(h, w, 4)[::-1]                                       # the top row first


def window(out, px=500, samples=96):
    """What stands behind the round window: maples close together, with the sun in their leaves."""
    import os
    import tempfile
    from mathutils import Vector
    sc = scene('front', 1, samples)
    if os.environ.get('THREADS'):
        sc.render.threads_mode, sc.render.threads = 'FIXED', int(os.environ['THREADS'])
    red, fire, green = ('#6e0f12', '#b01c18', '#d63a1c', '#f08a34'), ('#a8380f', '#e0641a', '#f0962c', '#f7cf5a'), ('#3e5a22', '#6f8a30', '#a9a83a', '#d8c050')
    for i, (x, z, h, w, tones) in enumerate(((-3.3, -6, 9.5, 6.0, red), (3.4, -10, 11, 6.6, fire), (-.4, -16, 13, 8.0, red), (-6.5, -20, 14, 9.0, green), (6.0, -23, 15, 9.0, red), (.5, -30, 18, 12.0, fire),
                                             (-9.0, -34, 18, 12.0, fire), (9.5, -36, 18, 12.0, green), (0, -46, 24, 16.0, red), (-14, -50, 24, 16.0, green), (14, -52, 24, 16.0, fire))):
        me = maple(21 + i, h, w, 50000, 0.17 if i < 4 else 0.24, True).mesh(f'w{i}', [shaded(f'bark w{i}', '#3a322b', '#6e6052'), flamed(f'leaf w{i}', tones)])
        me.polygons.foreach_set('use_smooth', np.ones(len(me.polygons), bool))
        stand(sc, me, x, -2.4, z, 1.0, 0.0)
    S = Shape()
    S.add([(-60, -2.4, 20), (60, -2.4, 20), (60, 3.0, -90), (-60, 3.0, -90)], [[(0, 1, 2, 3)]], [0.3, 0.6, 0.4, 0.5], 0)
    stand(sc, S.mesh('moss', [shaded('moss', '#3a4a1c', '#7f8f3a')]), 0, 0, 0, 1.0, 0.0)
    cam = sc.camera
    cam.data.type, cam.data.ortho_scale = 'ORTHO', 9.6
    cam.data.clip_start, cam.data.clip_end = 0.1, 300
    cam.location, cam.rotation_euler = Vector((0, -40, 2.6)), (math.pi / 2, 0, 0)
    sc.render.resolution_x = sc.render.resolution_y = px
    sc.cycles.use_denoising = True
    sc.cycles.denoising_input_passes, sc.cycles.denoising_prefilter = 'RGB_ALBEDO_NORMAL', 'ACCURATE'
    np.savez(out, lit=shot(sc, os.path.join(tempfile.mkdtemp(), 'w.exr')).astype(np.float16))


def render(side, out, px=6.0, samples=32, dense=1.0, low=False):
    """`low`: as the floor sees it, for its polish to mirror."""
    import os
    import tempfile
    import time
    t = time.time()
    span = (*SPAN[side][:2], *MIRROR) if low else SPAN[side]
    sc = scene(side, px, samples)
    sc.render.resolution_y = round((span[3] - span[2]) * px)
    sc.camera.data.latitude_min, sc.camera.data.latitude_max = math.radians(span[2]), math.radians(span[3])
    if low:
        sc.camera.location.z = -1.5
        for name in dict(front=('crimson', 'amber', 'over'), left=('crimson',), right=('scarlet', 'amber'))[side]:
            put_close(sc, name, leaves=30000, size=0.26)
    if os.environ.get('THREADS'):
        sc.render.threads_mode, sc.render.threads = 'FIXED', int(os.environ['THREADS'])
    grove(sc, dense, low) if side == 'left' else grow(side, sc, dense)
    sc.render.film_transparent = True
    print('grown in', round(time.time() - t), 's:', len(sc.collection.objects), 'things')
    t, d = time.time(), tempfile.mkdtemp()
    sc.cycles.use_denoising = samples < 1000
    sc.cycles.denoising_input_passes, sc.cycles.denoising_prefilter = 'RGB_ALBEDO_NORMAL', 'ACCURATE'
    lit = shot(sc, os.path.join(d, 'lit.exr'))
    print('lit in', round(time.time() - t), 's')
    t = time.time()
    sc.view_layers[0].material_override = veil()
    sc.cycles.use_denoising = False
    sc.cycles.samples, sc.cycles.max_bounces = max(8, samples // 3), 0
    sc.world.node_tree.nodes['Background'].inputs[1].default_value = 0.0
    haze = shot(sc, os.path.join(d, 'haze.exr'))
    print('hazed in', round(time.time() - t), 's')
    np.savez(out, lit=lit.astype(np.float16), haze=haze[..., :2].astype(np.float16), span=np.array(span))


def finish(side, npz):
    """The sky behind it, the haze before it: colours (linear) of the whole picture, the top row first."""
    import skies as S
    z = np.load(npz)
    lit, haze = z['lit'].astype(F), z['haze'].astype(F)
    az0, az1, el0, el1 = z['span']
    h, w = lit.shape[:2]
    az, el = az0 + (np.arange(w) + 0.5) * (az1 - az0) / w, el1 - (np.arange(h) + 0.5) * (el1 - el0) / h
    AZ, EL = np.meshgrid(np.radians(az), np.radians(el))
    sa, se = (math.radians(v) for v in SUN)
    to = np.sin(EL) * math.sin(se) + np.cos(EL) * math.cos(se) * np.cos(AZ - sa)
    near = np.exp(-np.arccos(np.clip(to, -1, 1)) / 0.55)[..., None]
    low, high, warm = (np.array(rgb(c), F) for c in ('#f0e2cc', '#86add6', '#ffdfa6'))
    up = np.clip(np.degrees(EL) / 26, 0, 1)[..., None] ** 0.75
    sky = (low * (1 - up) + high * up) * 0.96 + warm * near * 0.80
    air = np.array(rgb('#c3cede'), F) * 0.92 * (1 - near) + np.array(rgb('#ffe2b4'), F) * 1.10 * near
    if side == 'left':                                                    # among the bamboo the air itself is green and gold
        air = np.array(rgb('#b9c77e'), F) * 0.72 * (1 - near) + np.array(rgb('#f0e0a0'), F) * near
    a = lit[..., 3:4]
    far, mist = haze[..., :1], haze[..., 1:2]
    cover = np.clip(a, 1e-3, 1)
    thick = 1 - (1 - np.clip(far / cover, 0, 1) ** 0.86) * (1 - np.clip(mist / cover, 0, 1) * 0.62)
    c = lit[..., :3] / cover * 1.22
    if side == 'front':
        # The pagoda and the hall stand clear before a bank of mist that fills the valley behind them and thins as it climbs.
        d = -2600 * np.log(np.clip(1 - far / cover, 1e-4, 1))
        A_, E_ = np.degrees(AZ)[..., None], np.degrees(EL)[..., None]
        built = np.zeros_like(d)
        for at_, half, d0, d1, k, clear in ((-17.0, 2.9, 436, 474, 2.0, 0.45), (15.5, 5.2, 530, 592, 1.5, 0.7)):
            m = ((np.abs(A_ - at_) < half) & (d > d0) & (d < d1)).astype(F)
            c = c * (1 + (k - 1) * m)
            built = np.maximum(built, m)
            thick = thick * (1 - (1 - clear) * m)
        wisp = noise2(A_[..., 0] / 11 + 4, E_[..., 0] / 1.5 + 9, 13, 4)[..., None]
        bank = step(466, 610, d) * (1 - built) * np.clip(1.05 * np.exp(-(np.clip(E_ + 3.6 + 1.7 * wisp, 0, None) / 3.0) ** 1.6) + 0.14 * wisp, 0, 0.84)
        thick = 1 - (1 - thick) * (1 - bank * 0.92)
        air = air * (1 + 0.16 * bank)
    c = c * (1 - thick) + air * thick
    return c * a + sky * (1 - a)


if __name__ == '__main__':
    a = sys.argv[1:]
    jpg = a.pop() if a[-1].endswith('.jpg') else None
    more = [float(v) for v in a[3:]]
    if a[0] == 'window':                                                  # window - OUT.npz PX SAMPLES
        window(a[2], *(int(v) for v in more[:2]))
    elif a[0] == 'card':                                                  # card NAME OUT.npz PX SAMPLES
        card(a[1], a[2], *([more[0]] if more else []), *([int(more[1])] if len(more) > 1 else []))
    else:                                                                 # render | low SIDE OUT.npz PX SAMPLES DENSITY
        render(a[1], a[2], *([more[0]] if more else []), *([int(more[1])] if len(more) > 1 else []), *more[2:3], low=a[0] == 'low')
    if jpg:
        from PIL import Image
        import skies as S
        if a[0] == 'card':
            z = np.load(a[2])
            b, f = z['back'].astype(F), z['front'].astype(F)
            c = f + b * (1 - f[..., 3:4])
            c = c[..., :3] + np.array(rgb('#b9c4cc'), F) * (1 - c[..., 3:4])
        elif a[0] == 'window':
            c = np.load(a[2])['lit'].astype(F)[..., :3] * 1.22
        else:
            c = finish(a[1], a[2])
        Image.fromarray((S.srgb(S.soft(np.clip(c * 0.95, 0, None))) * 255).astype('u1')).save(jpg, quality=92)
