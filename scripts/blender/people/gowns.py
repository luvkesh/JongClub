"""Clothes that only the wardrobe has: a qipao (for the man's body a tang jacket), a kandura, and the bow of a dinner suit. They are
laid on settled cloth like the pieces in wear.py."""
import math

import numpy as np
from mathutils import Vector

import props
import wear


def neckline(B, S, chain):
    """Where an opening runs round the neck: a function that gives its height (in lengths of the neck) at an angle from the front; and the neck."""
    a, b = np.array(B.at('neck')), np.array(B.at('neck', 1)); L = np.linalg.norm(b - a); d = (b - a) / L; x = np.array([0, -1.0, 0]); x -= d * (x @ d); x /= np.linalg.norm(x); y = np.cross(d, x)
    P = wear.smooth_line(S.v[np.asarray(chain[:-1])], 8, close=True) - a; th = np.arctan2(P @ y, P @ x); t = P @ d / L; i = np.argsort(th); th, t = th[i], t[i]; T = 2 * math.pi
    return (lambda q: np.interp(q, np.r_[th - T, th, th + T], np.r_[t, t, t])), a, b, L


def standing(B, S, chain, high=0.040, off=0.0030, thick=0.0026, gap=2.5, corner=26, sink=0.007, cloth='turn', slant=0.06):
    """A collar that stands round the neck and meets in front, where its two corners are rounded. With it, the line of its edge from the foot of one front round to the other."""
    low, a, b, L = neckline(B, S, chain); p = B.posed(); skin = wear.tree(p, B.H.quads[B.H.faces('body')]); n = 36; out, edge = [], []; g0 = math.radians(gap)
    for k in (1, -1):
        u = np.linspace(0, 1, n) ** 1.4; th = g0 + (math.pi - g0) * u; r = np.clip((th - g0) / math.radians(corner), 0, 1); tall = high * (1 - slant * np.cos(th)) * (0.45 + 0.55 * np.sqrt(1 - (1 - r) ** 2)); base = low(th * k) - sink / L
        rows = [(th * k, base + (sink + tall) * v / L, np.full(n, o)) for v, o in ((0, off + thick * 0.9), (0.14, off + thick), (0.36, off + thick), (0.60, off + thick), (0.84, off + thick), (0.96, off + thick * 0.95), (1.0, off + thick * 0.5), (0.965, off), (0.75, off - 0.0006), (0.45, off - 0.0008))]
        g = wear.polar(skin, a, b, *(np.array([q[i] for q in rows]) for i in range(3)), even=5); e = g[6]; foot = wear.polar(skin, a, b, [[g0 * k] * 4], [list(np.linspace(base[0] + sink / L * 0.6, base[0] + (sink + tall[0]) * 0.9 / L, 4))], [[off + thick * 0.5] * 4])[0]
        edge.append(np.r_[foot, e]); g = np.concatenate([g[:, :1] * 0.15 + g[-1:, :1] * 0.85, g], 1); out.append(wear.sheet(g[:, ::-1] if k > 0 else g, cloth=cloth))
    return out, np.r_[edge[0], edge[1][::-1][1:]]


def high(G, zn, *xs):
    """How far under the neck joint the front of the cloth begins at all of these places."""
    def there(x, z):
        try: G.front(x, zn + z); return True
        except ValueError: return False
    return next(z for z in np.arange(0.0, -0.08, -0.001) if all(there(x, z) and there(x, z - 0.004) for x in xs))


def laid(G, pts, h):
    """Points brought to `h` above the settled cloth."""
    out = []
    for q in np.asarray(pts, 'f8'):
        c, n, j, _ = G.now.find_nearest(Vector(q)); w = wear.weights_in(np.array(c), G.S.v[G.S.f[j]]); m = w @ G.n[G.S.f[j]]; out.append(np.array(c) + m / np.linalg.norm(m) * h)
    return np.array(out)


def seam(G, zn, line, m=70, h=0.0009, r=0.0017, cloth='band'):
    """A piped edge along a line on the front of the cut cloth, given as (across, under the neck joint)."""
    line = np.array(line); line[0, 1] = min(line[0, 1], high(G, zn, line[0, 0]) - 0.001); q = wear.smooth_line(wear.even_line(np.c_[line, np.zeros(len(line))], m), 6)[:, :2]; P = np.array([G.front(x, zn + z)[0] for x, z in q]); P = wear.smooth_line(laid(G, P, h), 4)
    return props.tube(P, r, 6, cloth=cloth), P


def knot(G, p, along, size=1.0, cloth='band'):
    """A knot button and its loop: a small ball where two edges meet, and a doubled cord to either side of it."""
    c, n, *_ = G.now.find_nearest(Vector(p)); n = np.array(n); n = n if n[1] < 0 else -n; t = along - n * (along @ n); t /= np.linalg.norm(t); w = np.cross(n, t); out = [props.ball(np.array(p) + n * 0.0026, 0.0036 * size, 10, cloth, 0.95)]
    for s in (1, -1):
        a = np.linspace(-math.pi / 2, math.pi / 2, 7); path = [(x, -0.00135) for x in np.linspace(0.002, 0.0135, 5)] + [(0.0135 + 0.0026 * math.cos(q), 0.00235 * math.sin(q)) for q in a] + [(x, 0.00135) for x in np.linspace(0.0135, 0.002, 5)]
        out.append(props.tube(laid(G, [np.array(p) + w * (s * x * size) + t * (y * size) for x, y in path], 0.0011), 0.00115 * size, 5, cloth=cloth))
    return out


def qipao(B, she=True, **kw):
    """A silk gown close to the body with a standing collar, its opening aslant across the breast; for the man's body a tang jacket, which opens down the front."""
    how = dict(ease=0.0085, sleeve=0.0095, wrist=-0.50, long=1.02, drop=1.01, bend=0.5) if she else dict(ease=0.016, sleeve=0.012, wrist=-0.06, long=1.04, drop=1.02, bend=0.45); return wear.sweater(B, **{**how, 'high': -0.004, 'low': 0.10, 'free': True, 'bell': 0.006 if she else 0.008, **kw})


def piped(S, neck, cuffs, B, she=True):
    """What is laid on a settled qipao: collar, piping, knots and turned cuffs."""
    G = wear.Settled(S); zn = B.J['neck'][2]; out = [wear.main(S)]; collar, edge = standing(B, S, neck, 0.043 if she else 0.036); out += collar + [props.tube(wear.smooth_line(edge, 1), 0.0016, 6, cloth='band')]
    line = [(0.0, -0.010), (-0.012, -0.030), (-0.040, -0.049), (-0.073, -0.066), (-0.102, -0.096), (-0.118, -0.140), (-0.124, -0.185)] if she else [(0.0, -0.010), (0.0, -0.10), (0.0, -0.20), (0.0, -0.30), (0.0, -0.37)]
    pipe, P = seam(G, zn, line); out.append(pipe); at = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    for s in ((0.020, 0.088, 0.150) if she else (0.018, 0.082, 0.146, 0.210, 0.274)):
        i = int(np.argmin(np.abs(at - s))); out += knot(G, P[i], P[min(i + 2, len(P) - 1)] - P[max(i - 2, 0)], 1.0 if she else 1.15)
    a = edge[len(edge) // 2 * 0 + 2]; b = edge[-3]; m = (a + b) / 2; out.append(props.ball(m + np.array([0, -0.0022, 0]), 0.0034, 10, 'band', 0.95))                     # and one where the collar meets
    for c in cuffs: out += [wear.turned(G, c), props.tube(wear.smooth_line(S.v[np.asarray(c[:-1])], 4, close=True), 0.0015, 6, close=True, cloth='band')]
    return out


def kandura(B, **kw):
    """A long white robe of pressed cotton, cut straight and wide."""
    return wear.sweater(B, **{**dict(ease=0.026, sleeve=0.022, wrist=-0.03, high=-0.003, low=0.10, long=1.04, drop=1.03, bell=0.012, bend=0.9, free=True), **kw})


def pressed(S, neck, cuffs, B):
    """What is laid on a settled kandura: a low collar, the band down the front with its buttons, and the tassel."""
    G = wear.Settled(S); zn = B.J['neck'][2]; out = [wear.main(S)]; collar, edge = standing(B, S, neck, 0.026, corner=12, slant=0.03, thick=0.0022); out += collar
    z0 = high(G, zn, -0.0145, 0.0, 0.0145) - 0.001; out.append(wear.patch(G, ((-0.0145, zn - 0.285), (0.0145, zn - 0.285), (0.0145, zn + z0), (-0.0145, zn + z0)), h=0.0016, nu=5, nv=26, cloth='turn'))
    for z in (z0 - 0.018, -0.100, -0.170, -0.240): p, n = G.front(0.0, zn + z); out.append(wear.disc(p + n * 0.0014, n, 0.0046, 0.0016, 12, 'button'))
    # the tassel hangs from the foot of the collar
    P = laid(G, [G.front(-0.0205 + 0.006 * math.exp(-(i / 3) ** 2), zn + z)[0] for i, z in enumerate(np.linspace(high(G, zn, -0.0145, -0.0205) - 0.001, -0.096, 12))], 0.0024); out.append(props.tube(wear.smooth_line(P, 3), 0.0017, 6, cloth='tie')); end = P[-1]
    c, n, *_ = G.now.find_nearest(Vector(end)); n = np.array(n); n = n if n[1] < 0 else -n; down = np.array([0, 0, -1.0]); down -= n * (down @ n); down /= np.linalg.norm(down); w = np.cross(n, down); k = 16; rows = []
    for t, r in ((-0.0005, 0.0012), (0.0008, 0.0036), (0.004, 0.0046), (0.0075, 0.0044), (0.0095, 0.0032), (0.0110, 0.0033), (0.0140, 0.0044), (0.026, 0.0050), (0.042, 0.0057), (0.050, 0.0060), (0.0505, 0.0030)):
        q = np.arange(k) * 2 * math.pi / k; rr = r * (1 + (0.10 * (-1) ** np.arange(k) if t > 0.012 else 0)); rows.append(end + down * t + n * 0.0046 + np.outer(np.cos(q) * rr, w) + np.outer(np.sin(q) * rr * 0.85, n))
    g = wear.sheet(np.array(rows), close=True, cloth='tie'); a = g.v[g.f]; m = np.cross(a[:, 2] - a[:, 0], a[:, 3] - a[:, 1]); o = a.mean(1) - (end + down * 0.02 + n * 0.0046)
    if (m * o).sum(1).mean() < 0: g.f = g.f[:, ::-1]
    out.append(g); return out + [wear.turned(G, c) for c in cuffs]


def bow(skin, a, b, top, L, half=0.056, tall=0.0225):
    """A bow tie, tied by hand: two wings on either side with a second pair showing behind them, and the knot."""
    ax = (b - a) / L; m = wear.polar(skin, a, b, [[0.0]], [[top - 0.016 / L]], [[0.0125]])[0, 0]; n = np.array([0, -1.0, 0]); n -= ax * (n @ ax); n /= np.linalg.norm(n); x = np.cross(ax, n); out = []
    for k in (1, -1):
        for lift, long, high, turn in ((0.0030, 1.0, 1.0, 0.03 * k), (-0.0024, 1.05, 0.94, -0.10 * k)):
            g = []
            for u in np.linspace(0, 1, 11):
                h = (0.0085 + (tall - 0.0085) * wear.smooth01(u ** 0.9, 0.0, 0.95)) * high; row = []
                for side in (1, -1):
                    for v in (np.linspace(-1, 1, 9) if side > 0 else np.linspace(1, -1, 9)[1:-1]):
                        puff = 0.0058 * math.sin(math.pi * min(1.0, 0.10 + 0.86 * u)) * (1 - v * v) ** 0.8 + 0.0011 * math.cos(v * 7) * math.exp(-u * 3.2); d = lift + (puff if side > 0 else puff * 0.45 - 0.0016)
                        q = 0.0055 + half * long * u * (1 - 0.035 * (1 - v * v) * u); y = v * h; row.append(m + x * (k * q * math.cos(turn) - y * math.sin(turn)) + ax * (y * math.cos(turn) + k * q * math.sin(turn)) + n * d)
                g.append(row)
            g = np.array(g); s = wear.sheet(g, close=True, cloth='tie'); f = s.v[s.f]; c = np.cross(f[:, 2] - f[:, 0], f[:, 3] - f[:, 1]); o = f.mean(1) - g.mean((0, 1))
            if (c * o).sum(1).mean() < 0: s.f = s.f[:, ::-1]
            out.append(s)
    c, s = np.cos(np.arange(16) * math.pi / 8), np.sin(np.arange(16) * math.pi / 8); sq = lambda q: np.sign(q) * np.abs(q) ** 0.75
    rows = [m + ax * z + np.outer(sq(s) * 0.0072 * w, x) + np.outer(sq(c) * 0.0068 * d, n) + n * 0.003 for z, w, d in ((-0.0118, 0.25, 0.2), (-0.0115, 0.80, 0.7), (-0.0085, 1.02, 1.05), (0.0, 0.92, 1.15), (0.0085, 1.02, 1.05), (0.0115, 0.80, 0.7), (0.0118, 0.25, 0.2))]
    k = wear.sheet(np.array(rows), close=True, cloth='tie'); f = k.v[k.f]; c = np.cross(f[:, 2] - f[:, 0], f[:, 3] - f[:, 1])
    if (c * (f.mean(1) - m)).sum(1).mean() < 0: k.f = k.f[:, ::-1]
    return out + [k]


def pearls(B, skin, under, k, r=0.0040):
    """A string of `k` pearls that hangs by its own weight on `under` (corners and faces). It falls from a ring held round the
    neck, lower in front; a wide collar that nobody sees keeps it from being caught by those that are worn, and goes at the end."""
    a, b = np.array(B.at('neck')), np.array(B.at('neck', 1)); d = (b - a) / np.linalg.norm(b - a); x = np.array([0, -1.0, 0]); x -= d * (x @ d); x /= np.linalg.norm(x); y = np.cross(d, x)
    th = np.linspace(0, 2 * math.pi, 49); u = np.outer(np.cos(th), x) + np.outer(np.sin(th), y); wide = np.array([skin.ray_cast(Vector(a + d * 0.02), Vector(w))[3] or np.nan for w in u[:-1]]); wide = wear.smooth_line(np.where(np.isnan(wide), np.nanmedian(wide), wide)[:, None], 3, close=True)
    wide = np.r_[wide, wide[:1]]; foot, top = (a + d * h + u * (wide + o) for h, o in ((-0.040, 0.022), (0.055, 0.004))); v, f = under; i = np.arange(48); bare, kept = wear.tree(v, f), wear.tree(np.concatenate([v, foot, top]), np.concatenate([f, len(v) + np.stack([i, i + 1, i + 50, i + 49], 1)]))
    gap = 2.06 * r; R = k * gap / (2 * math.pi); th = (np.arange(k) + 0.5) / k * 2 * math.pi; c, s = np.cos(th)[:, None], np.sin(th)[:, None]; P = a + d * 0.030 + (c * (x * 1.12 - 0.42 * d) + s * y * 0.95 - 0.10 * d) * R; was = P.copy()
    for step in range(420):
        P, was = P + np.clip((P - was) * 0.93, -0.0015, 0.0015) + np.array([0, 0, -0.00012]), P
        for _ in range(12):                                                   # the string is no longer than it is, and pearls do not go into each other
            for i in (np.arange(0, k - 1, 2), np.arange(1, k - 1, 2), np.arange(k - 1, k)):
                j = (i + 1) % k; q = P[j] - P[i]; l = np.maximum(np.linalg.norm(q, axis=1, keepdims=True), 1e-6); q *= 0.5 * (l - gap) / l; P[i] += q; P[j] -= q
        Q = wear.push(P, kept if step < 340 else bare, r * 0.95, inward=0.012); on = np.linalg.norm(Q - P, axis=1, keepdims=True) > 1e-6; P, was = Q, np.where(on, Q - (Q - was) * 0.2, was)          # cloth holds what lies on it
    return [props.ball(q, r, 8, 'pearl') for q in P]
