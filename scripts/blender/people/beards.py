"""Hair on the face: where each kind of beard grows on the plain head (metres, as skin.Layout gives it), and the locks it is made of."""
import math

import numpy as np
from mathutils import Vector

import hair

KINDS = ('moustache', 'goatee', 'beard')                                  # and 'stubble', which is only painted
UP = np.array([(0, .6698), (.005, .6710), (.011, .6720), (.018, .6690), (.024, .6650), (.026, .6630), (.030, .6590), (.09, .60)])      # the outer edge of the upper lip, by how far from the middle
LOW = np.array([(0, .6485), (.0057, .6492), (.013, .6510), (.0186, .6540), (.0228, .6564), (.0264, .6595), (.09, .70)])
CHEEK = np.array([(0, .6685), (.031, .6685), (.040, .6700), (.050, .6755), (.058, .6860), (.064, .7020), (.069, .7200), (.073, .7450), (.1, .76)])


def _in(x, a, b):
    t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)


def region(kind, p, soft=0.0028):
    """How much of a beard grows at places on the plain head, 0 to 1."""
    if kind == 'stubble':                                                   # no edges shaved into it, and no bare places within
        a, z = np.abs(p[..., 0]), p[..., 2]; lips = _in(z, np.interp(a, *LOW.T) - .0065, np.interp(a, *LOW.T) - .0015) * (1 - _in(z, np.interp(a, *UP.T) - .0005, np.interp(a, *UP.T) + .0035)) * (1 - _in(a, .024, .031)); low = (1 - _in(z, np.interp(a, *CHEEK.T) - .012, np.interp(a, *CHEEK.T) + .004)) * _in(z, .594, .618) * (1 - _in(p[..., 1], -.074, -.056)); upper = (1 - _in(z, .674, .6825)) * (1 - _in(a, .026, .038)) * (p[..., 1] < -.085) * (z > .640); return np.clip(np.maximum(low, upper) * (1 - lips), 0, 1)
    a, y, z = np.abs(p[..., 0]), p[..., 1], p[..., 2]; up, low = np.interp(a, *UP.T), np.interp(a, *LOW.T); s = soft
    lip = _in(z, up + 0.0004, up + 0.0004 + s) * (1 - _in(z, .6815 - .42 * np.clip(a - .009, 0, 1) - s, .6815 - .42 * np.clip(a - .009, 0, 1))) * (1 - _in(a, .029 - s, .029)) * (1 - 0.45 * np.exp(-(a / .0022) ** 2))
    ends = _in(a, .0258, .0258 + s) * (1 - _in(a, .0335 - s * .5, .0335 + s * .5)) * _in(z, .640, .648) * (1 - _in(z, .6690 - s, .6690))
    front = y < -.085
    if kind == 'moustache': return lip * front
    lip = np.maximum(lip, ends)
    chin = (1 - _in(z, low - .0040 - s, low - .0040)) * (1 - _in(a, .0235, .0290)) * _in(z, .6065, .6120) * (1 - 0.75 * _in(a, .004, .008) * (1 - _in(a, .016, .020)) * _in(z, .6400, .6440)); round_ = np.maximum(lip, chin) * front
    if kind == 'goatee': return round_
    jaw = (1 - _in(z, np.interp(a, *CHEEK.T) - s * 1.6, np.interp(a, *CHEEK.T))) * _in(a, .0265, .0300) * _in(z, .604, .612) * (1 - _in(y, -.066, -.060)); under = (1 - _in(z, .6200, .6260)) * _in(z, .600, .608) * (1 - _in(y, -.094, -.080)); return np.clip(np.maximum(np.maximum(round_, jaw), under), 0, 1)


def grown(kind, skin, neutral, head, seed=6):
    """The locks of a beard on the posed skin. With them, for each lock, the corner of the skin that it stands nearest to and its corners."""
    rnd = np.random.default_rng(seed); import random; r2 = random.Random(seed); K = hair.Locks(); m = region(kind, neutral[skin.corner]); f = skin.f[(m[skin.f].max(1) > 0.02) & (skin.head[skin.f].min(1) > 0.5)]; v, n = skin.v, skin.n
    area = np.linalg.norm(np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]), axis=1) / 2; rest = neutral[skin.corner]; total = float((area * m[f].mean(1)).sum()) * 1e4; count = int(total * (24 if kind == 'moustache' else 12)); j = rnd.choice(len(f), count * 4, p=area / area.sum()); w = rnd.dirichlet([1, 1, 1], count * 4)
    P = np.einsum('ik,ikc->ic', w, v[f[j]]); N = np.einsum('ik,ikc->ic', w, n[f[j]]); N /= np.linalg.norm(N, axis=1)[:, None]; Q = np.einsum('ik,ikc->ic', w, rest[f[j]]); M = region(kind, Q); ok = np.nonzero(rnd.random(len(M)) < M * np.where(Q[:, 2] > np.interp(abs(Q[:, 0]), *UP.T) - .001, 1.0, 0.55))[0][:count]; root, spans = [], []
    for i in ok[np.argsort(-Q[ok][:, 2])]:                                  # from the top down, so that the lower ones lie under
        x, y, z = Q[i]; s = np.sign(x) or 1; a = abs(x); lip = z > np.interp(a, *UP.T) - .001 and a < .030; p, nr = P[i], N[i]
        if lip: k = min(1, a / .009); way = np.array([s * (0.20 + 1.10 * k), -0.05 + 0.10 * k, -0.80 + 0.10 * k]); long = 0.0074 + 0.0026 * min(1, a / .018)
        elif z < .626: way = np.array([-s * 0.12, -0.75, -0.55]); long = 0.0125
        elif a < .026: way = np.array([-s * 0.22 * min(1, a / .012), -0.20, -1.0]); long = 0.0125 if z < .640 else 0.0085
        else: way = np.array([-s * 0.05, -0.34, -1.0]); long = 0.0090 if z > .665 else 0.0115
        long *= rnd.uniform(0.80, 1.15) * (0.66 + 0.34 * M[i]); way += rnd.normal(0, 0.16, 3); way /= np.linalg.norm(way); way -= nr * (way @ nr) * 0.95; way /= np.linalg.norm(way); base = len(K.p); ident = r2.random(); tile = int(rnd.choice([0, 1, 4, 4])); flip = rnd.random() < 0.5; bend = np.cross(nr, way) * rnd.normal(0, 0.18); wide = rnd.uniform(0.0056, 0.0074) * (0.82 if lip else 1); v0 = rnd.uniform(0.58, 0.68)
        for k in range(3):                                                  # the ends of single hairs, as the sheet has them at a lock's tip, over skin that is painted dark
            t = k / 2; q = p + nr * (-0.0003 + long * (0.30 * t - 0.13 * t * t)) + (way + bend * t) * (long * t * (0.82 + 0.18 * t)); d = way + nr * (0.30 - 0.26 * t); d /= np.linalg.norm(d); side = np.cross(d, nr); side /= np.linalg.norm(side); nn = nr * 0.90 + way * 0.10
            for e in (-1, 1): K.p.append(Vector(q + side * (wide * 0.5 * e))); K.n.append(Vector(nn + side * 0.15 * e).normalized()); K.uv.append(((tile + 0.5 + 0.47 * e * (-1 if flip else 1)) / 8, v0 + (0.97 - v0) * t)); K.t.append(t); K.id.append(ident)
        for k in range(2): c = base + k * 2; K.f += [(c, c + 1, c + 3), (c, c + 3, c + 2)]
        root.append(int(f[j[i]][np.argmax(w[i])])); spans.append((base, len(K.p)))
    K.strips = [(a, 3) for a, _ in spans]; K.ao = np.array([0.72 + 0.28 * t for t in K.t]); return K, root, spans
