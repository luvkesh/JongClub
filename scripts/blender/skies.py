"""Skies and seas for the rooms by day.

The clouds are real ones in small: rays marched through a layer of air whose thickness comes from three-dimensional noise,
each step lit by the sun through the cloud that stands before it. The sea is a plane far below, seen as its waves really
show it from a height: sky by grazing light, deep water nearer by, and a path of sparks under the sun.

    sky(az, el, sun, ...)   colours (linear) for the directions az x el, degrees: right of straight ahead, and up
    sea(az, dep, sun, ...)  the same for directions below the horizon
"""
import math
import numpy as np

N = 96                                         # a side of the box of noise, which repeats
F = np.float32


def _values(c, rng, n=N):
    """Smooth random hills, c to a side of the box."""
    g = rng.random((c, c, c)).astype(F)
    t = np.arange(n, dtype=F) * c / n
    i = t.astype(int)
    f = t - i
    f = f * f * (3 - 2 * f)
    for ax in range(3):
        s = [1, 1, 1]
        s[ax] = n
        w = f.reshape(s)
        g = np.take(g, i % c, axis=ax) * (1 - w) + np.take(g, (i + 1) % c, axis=ax) * w
    return g


def _cells(c, rng, n=N):
    """Round heaps, c to a side: 1 at the middle of each, 0 where two meet far from both."""
    p = rng.random((c, c, c, 3)).astype(F)
    t = (np.arange(n, dtype=F) + 0.5) * c / n
    i = t.astype(int)
    best = np.full((n, n, n), 9.0, F)
    for a in (-1, 0, 1):
        for b in (-1, 0, 1):
            for d in (-1, 0, 1):
                q = p[np.ix_((i + a) % c, (i + b) % c, (i + d) % c)]
                dx = (i + a)[:, None, None] + q[..., 0] - t[:, None, None]
                dy = (i + b)[None, :, None] + q[..., 1] - t[None, :, None]
                dz = (i + d)[None, None, :] + q[..., 2] - t[None, None, :]
                np.minimum(best, dx * dx + dy * dy + dz * dz, out=best)
    return np.clip(1 - np.sqrt(best), 0, 1)


_BOX = {}


def _box(seed):
    if seed not in _BOX:
        rng = np.random.default_rng(seed)
        soft = 0.55 * _values(4, rng) + 0.30 * _values(8, rng) + 0.15 * _values(16, rng)
        heap = 0.60 * _cells(5, rng) + 0.28 * _cells(10, rng) + 0.12 * _cells(20, rng)
        fine = 0.55 * _cells(8, rng) + 0.30 * _cells(16, rng) + 0.15 * _cells(32, rng)
        norm = lambda a: (a - a.min()) / (a.max() - a.min())
        _BOX[seed] = (norm(norm(soft) * 0.55 + norm(heap) * 0.45).ravel(), norm(fine).ravel())
    return _BOX[seed]


def _look(vol, x, y, z, near=False):
    """The noise at x, y, z, which count boxes."""
    x, y, z = x * N, y * N, z * N
    if near:
        i, j, k = (np.floor(v).astype(np.int32) % N for v in (x, y, z))
        return vol[(i * N + j) * N + k]
    i, j, k = (np.floor(v).astype(np.int32) for v in (x, y, z))
    a, b, c = (x - i).astype(F), (y - j).astype(F), (z - k).astype(F)
    i0, i1, j0, j1, k0, k1 = i % N * N, (i + 1) % N * N, j % N, (j + 1) % N, k % N, (k + 1) % N
    g = lambda p, q, r: vol[(p + q) * N + r]
    u = (g(i0, j0, k0) * (1 - c) + g(i0, j0, k1) * c) * (1 - b) + (g(i0, j1, k0) * (1 - c) + g(i0, j1, k1) * c) * b
    v = (g(i1, j0, k0) * (1 - c) + g(i1, j0, k1) * c) * (1 - b) + (g(i1, j1, k0) * (1 - c) + g(i1, j1, k1) * c) * b
    return u * (1 - a) + v * a


def step(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


class Clouds:
    """A layer of cumulus between `base` and `top` metres. `cover`: the share of the sky it takes, `size`: how wide one is."""

    def __init__(self, seed=7, base=900.0, top=2300.0, cover=0.42, size=3600.0, patch=17000.0, thick=0.022, rise=0.75, drift=(0.0, 0.0)):
        self.__dict__.update(locals())
        self.body, self.fine = _box(seed)

    def density(self, x, y, z, near=False):
        """How thick the cloud is here. Each one stands on the same level floor and heaps up from it, highest over the middle
        of its foot; the air eats into its sides and its crown, and leaves its foot flat."""
        h = (y - self.base) / (self.top - self.base)
        x, z = x + self.drift[0], z + self.drift[1]
        s = self.size
        field = _look(self.body, x / self.patch, np.full_like(x, 0.37), z / self.patch, near)
        foot = 0.62 * _look(self.body, x / s, np.full_like(x, 0.21), z / s) + 0.38 * _look(self.fine, x / (s * 0.80), np.full_like(x, 0.66), z / (s * 0.80))
        core = (foot + 0.55 * (field - 0.5) - (1 - self.cover)) / self.cover
        lump = _look(self.fine, x / (s * 0.55), np.full_like(x, 0.13), z / (s * 0.55))
        tall = np.clip((0.10 + self.rise * np.maximum(core, 0) ** 0.7) * (0.62 + 0.62 * lump), 0.04, 1.0)
        d = np.where((h > 0) & (h < tall) & (core > 0), np.minimum(core * 2.6, 1.0) * (1 - (np.clip(h, 0, 1) / tall) ** 1.7), -1.0)
        if near:
            return np.clip(d * 1.6 - 0.35, 0, 1)
        at = d > 0
        if at.any():
            look = lambda k, o: _look(self.fine, x[at] / (s * k) + o, y[at] / (s * k), z[at] / (s * k))
            q = 0.46 * look(0.50, 0.0) + 0.34 * look(0.21, 0.3) + 0.20 * look(0.08, 0.6)
            k = step(0.0, 0.14, h[at] / tall[at])
            d[at] -= (1 - q) * (0.66 + 0.40 * k)
        return np.clip(d * 3.4, 0, 1) * step(0.0, 0.03, h)

    def march(self, az, el, sun, eye=200.0, reach=70000.0, steps=52, rows=24):
        """For directions az x el: how much of the sky shows (share), the cloud's light from the sun, from the sky, and how far off it is."""
        sa, se = (math.radians(v) for v in sun)
        s = np.array([math.sin(sa) * math.cos(se), math.sin(se), math.cos(sa) * math.cos(se)], F)
        W, H = len(az), len(el)
        out = np.zeros((H, W, 4), F)
        out[..., 0] = 1
        rng = np.random.default_rng(5)
        a = np.radians(az).astype(F)
        for r0 in range(0, H, rows):
            e = np.radians(np.maximum(el[r0:r0 + rows], 0.05)).astype(F)
            n = len(e)
            d = np.stack([np.outer(np.cos(e), np.sin(a)), np.repeat(np.sin(e)[:, None], W, 1), np.outer(np.cos(e), np.cos(a))], -1).reshape(-1, 3)
            t0, t1 = (self.base - eye) / d[:, 1], (self.top - eye) / d[:, 1]
            t1 = np.minimum(t1, reach)
            live = np.nonzero(t1 > t0)[0]
            if not len(live):
                continue
            d, t0, t1 = d[live], t0[live], t1[live]
            dt = (t1 - t0) / steps
            T, sunny, airy, dist = np.ones(len(live), F), np.zeros(len(live), F), np.zeros(len(live), F), np.zeros(len(live), F)
            cosa = d @ s
            hg = lambda g: (1 - g * g) / (1 + g * g - 2 * g * cosa) ** 1.5
            phase = 0.55 * hg(0.55) + 0.45 * hg(-0.15)
            u = rng.random(len(live)).astype(F)
            for i in range(steps):
                t = t0 + (i + u) * dt
                at = np.nonzero(T > 0.015)[0]
                if not len(at):
                    break
                p = d[at] * t[at, None]
                p[:, 1] += eye
                q = self.density(p[:, 0], p[:, 1], p[:, 2])
                on = q > 0.004
                if not on.any():
                    continue
                at, p, q = at[on], p[on], q[on]
                deep = np.zeros(len(at), F)
                for L, w in ((45, 90), (140, 130), (320, 240), (720, 520)):
                    deep += self.density(p[:, 0] + s[0] * L, p[:, 1] + s[1] * L, p[:, 2] + s[2] * L, True) * w
                deep *= self.thick
                lit = np.zeros(len(at), F)
                for k in range(3):                                        # light that has turned once, twice, many times
                    lit += 0.52 ** k * np.exp(-deep * 0.36 ** k) * (phase[at] * 0.5 ** k + (1 - 0.5 ** k))
                h = np.clip((p[:, 1] - self.base) / (self.top - self.base), 0, 1)
                a_ = 1 - np.exp(-q * self.thick * np.minimum(dt[at], 420.0))
                w = T[at] * a_
                sunny[at] += w * lit
                airy[at] += w * (0.34 + 0.66 * h ** 0.6)
                dist[at] += w * t[at]
                T[at] *= 1 - a_
            k = np.arange(r0 * W, (r0 + n) * W)[live]
            o = out.reshape(-1, 4)
            o[k, 0], o[k, 1], o[k, 2], o[k, 3] = T, sunny, airy, dist / np.maximum(1 - T, 1e-4)
        return out


def lin(h):
    """A colour of the screen as light."""
    c = np.array([int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)], F)
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


def srgb(a):
    a = np.clip(a, 0, 1)
    return np.where(a <= 0.0031308, a * 12.92, 1.055 * a ** (1 / 2.4) - 0.055)


def soft(a, knee=0.72):
    """Lets the brightest places roll off instead of burning out."""
    return np.where(a < knee, a, knee + (1 - knee) * (1 - np.exp(-(a - knee) / (1 - knee))))


def grade(x, stops):
    """Colours between (place, '#hex') stops, blended as light."""
    ks = [k for k, _ in stops]
    cs = np.stack([lin(c) for _, c in stops])
    return np.stack([np.interp(x, ks, cs[:, i]) for i in range(3)], -1)


DAY = [(0, '#d9e4e6'), (2, '#cbdde6'), (6, '#a9c9e2'), (14, '#7eb0dc'), (30, '#4f8dcb'), (60, '#2f6cb0'), (90, '#2459a0')]


def angle(az, el, sun):
    a, e, sa, se = np.radians(az), np.radians(el), math.radians(sun[0]), math.radians(sun[1])
    return np.degrees(np.arccos(np.clip(np.sin(e) * math.sin(se) + np.cos(e) * math.cos(se) * np.cos(a - sa), -1, 1)))


def air(az, el, sun, stops=DAY, warm='#fff0d2', glow=1.0):
    """The clear sky."""
    A, E = np.meshgrid(az, el)
    c = grade(E, stops)
    d = angle(A, E, sun)
    k = glow * (0.20 * np.exp(-d / 26) + 0.45 * np.exp(-d / 7.5) + 3.0 * np.exp(-(d / 1.3) ** 2))
    return c * (1 - 0.35 * np.clip(k, 0, 1))[..., None] + lin(warm) * k[..., None]


def sky(az, el, sun, clouds=None, stops=DAY, warm='#fff0d2', glow=1.0, haze=26000.0, light=1.0, shade='#8fa9c9', side=None, **how):
    """The sky with its clouds, as light. `side`: where the light on the clouds comes from, when it flatters them more than the
    sun behind them would."""
    c = air(az, el, sun, stops, warm, glow)
    if clouds is None:
        return c
    m = clouds.march(az, el, side or sun, **how)
    T, s, a, far = (m[..., i] for i in range(4))
    body = lin(warm) * (0.92 * light * s)[..., None] + lin(shade) * (1.05 * a)[..., None]
    k = np.exp(-far / haze)[..., None]
    low = air(az, np.zeros(1), sun, stops, warm, glow)
    return c * T[..., None] + body * k + low * (1 - k) * (1 - T)[..., None]


# ------------------------------------------------------------ the sea

def _flat(x, y, seed):
    """Smooth random values at x, y, which count hills."""
    i, j = np.floor(x), np.floor(y)
    a, b = x - i, y - j
    a, b = a * a * (3 - 2 * a), b * b * (3 - 2 * b)

    def g(p, q):
        v = np.sin(p * 127.1 + q * 311.7 + seed * 74.7) * 43758.5453
        return v - np.floor(v)
    return (g(i, j) * (1 - a) + g(i + 1, j) * a) * (1 - b) + (g(i, j + 1) * (1 - a) + g(i + 1, j + 1) * a) * b


def sea(az, dep, sun, high=190.0, stops=DAY, warm='#fff0d2', deep='#0b3a5e', shoal='#15607a', sparks=1.0, calm=1.0, seed=3, haze=30000.0):
    """The sea from `high` metres above it, `dep` degrees below the horizon."""
    rng = np.random.default_rng(seed)
    A, E = np.meshgrid(np.radians(az), np.radians(np.maximum(dep, 0.03)))
    H, W = A.shape
    D = high / np.tan(E)
    X, Z = D * np.sin(A), D * np.cos(A)
    # Patches where a breath of wind has roughened it, and long lanes between them that lie smooth.
    paws = 0.5 * _flat(X / 1500 + 0.3 * Z / 1500, Z / 700, seed) + 0.3 * _flat(X / 520, Z / 260 + X / 900, seed + 1) + 0.2 * _flat(X / 190, Z / 90, seed + 2)
    # The swell: long low lines that show only near by.
    turn = 0.35
    p = (Z * math.cos(turn) + X * math.sin(turn)) / 74 + 1.6 * _flat(X / 420, Z / 300, seed + 5)
    swell = np.sin(2 * math.pi * p) * np.exp(-(D / 1900.0) ** 1.2)
    chop = (_flat(X / 26, Z / 11, seed + 7) - 0.5) * np.exp(-(D / 1100.0)) + (_flat(X / 9, Z / 4, seed + 8) - 0.5) * np.exp(-(D / 420.0))
    # What it mirrors comes from well above the horizon, since its waves lean toward us.
    lean = np.degrees(E) + 9 + 22 * paws
    seen = np.stack([np.interp(lean, [k for k, _ in stops], np.stack([lin(c) for _, c in stops])[:, i]) for i in range(3)], -1)
    f = 0.06 + 0.52 * np.exp(-np.degrees(E) / 6.5)
    f = f * (0.80 + 0.45 * (paws - 0.5)) + 0.10 * swell * f + 0.35 * chop * f
    body = lin(deep) + (lin(shoal) - lin(deep)) * np.clip((np.degrees(E) - 4) / 22, 0, 1)[..., None]
    c = body * (0.90 + 0.25 * swell + 0.7 * chop + 0.25 * (paws - 0.5))[..., None] * (1 - f)[..., None] + seen * f[..., None]
    # Sparks: every facet that leans just so throws the sun at us.
    sa, se = math.radians(sun[0]), math.radians(sun[1])
    to = np.array([math.sin(sa) * math.cos(se), math.sin(se), math.cos(sa) * math.cos(se)])
    h = np.stack([to[0] - np.sin(A) * np.cos(E), to[1] + np.sin(E), to[2] - np.cos(A) * np.cos(E)], -1)
    n = np.linalg.norm(h, axis=-1)
    up = h[..., 1] / n
    tilt = (1 - up * up) / np.maximum(up * up, 1e-6)
    s2 = 0.012 * calm * (0.65 + 0.9 * paws)
    g = np.exp(-tilt / (2 * s2)) / (s2 * up ** 4)
    g *= sparks * 0.020
    rows = np.arange(H)
    px = abs(az[1] - az[0])
    dash = np.zeros((H, W))
    for k, (wide, share, much) in enumerate(((0.16, 0.10, 6.0), (0.42, 0.06, 7.5))):
        w = np.maximum(wide * (0.25 + np.degrees(E[:, 0]) / 6.0) / px, 1.6)           # how long a spark is, in pixels
        x = np.arange(W)[None] / w[:, None] + rng.random((H, 1)) * 977
        v = _flat(x, rows[:, None] * 1.0 + 0.5 * k, seed + 11 + k)
        dash += much * np.clip((v - (1 - share * 2.2)) / (share * 2.2), 0, 1) ** 1.5
    near = np.clip(np.degrees(E) / 1.6, 0, 1)
    g = g * ((1 - near) + near * dash)
    c = c + lin(warm) * np.clip(g, 0, 3.0)[..., None]
    k = (1 - np.exp(-D / haze))[..., None]
    low = air(az, np.zeros(1), sun, stops, warm)
    return c * (1 - k) + low * k


def isles(img, az, el, hills, tone='#8fb0c8', low='#cfdde2', seed=5):
    """Far islands on the horizon: `hills` holds (middle, half width, height), in degrees. Paints into `img` (light)."""
    px = np.asarray(az)
    e = np.asarray(el)
    for i, (m, w, h) in enumerate(hills):
        t = (px - m) / w
        base = np.clip(1 - np.abs(t) ** 1.7, 0, 1)
        rough = 0.62 + 0.55 * _flat(px * 0.9 + 31 * i, np.zeros_like(px) + i, seed) + 0.22 * _flat(px * 3.1 + 7 * i, np.zeros_like(px) + i, seed + 1) + 0.08 * _flat(px * 9.0, np.zeros_like(px) + i, seed + 2)
        top = h * base * rough * 0.8
        d = abs(e[1] - e[0]) if len(e) > 1 else 0.05
        cover = np.clip((top[None] - e[:, None]) / d + 0.5, 0, 1) * (base[None] > 0)
        k = np.clip(e[:, None] / np.maximum(top[None], 1e-3), 0, 1)
        slope = 0.86 + 0.30 * _flat(px[None] * 2.3 + e[:, None] * 5, e[:, None] * 3 + i, seed + 3)
        col = lin(low) * (1 - k ** 0.7)[..., None] + lin(tone) * (k ** 0.7 * slope)[..., None]
        img[:] = img * (1 - cover[..., None]) + col * cover[..., None]
    return img
