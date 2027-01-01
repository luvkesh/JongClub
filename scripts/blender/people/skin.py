"""The skin of a head, painted corner by corner of the face: one picture a figure, most of it the face itself. Colour in
red, green and blue; in alpha how high each point stands (pores, the lines of the lips, the hairs of the brows), which the
game turns into relief.   Layout() is shared by every figure, so a mask found once fits all of them."""
import math
import random

import numpy as np
import skia
from scipy import ndimage as nd
from scipy.interpolate import LinearNDInterpolator, PchipInterpolator

import human
import landmarks as L

S = 2048                     # painted at this size, saved at half of it
STRIP = 0.045                # the foot of the picture: plain patches for what is not the head
SWATCH = dict(skin=(0.03, 0.47), mouth=(0.53, 0.67), teeth=(0.73, 0.82), nail=(0.88, 0.97))
# From the old picture's places to the new one's: the face is given most of the room, the scalp and the neck's back little.
DOWN = PchipInterpolator([0.60, 0.6251, 0.745, 0.775, 0.960, 0.9935, 1.01], [-0.01, 0.0, 0.07, 0.115, 0.885, 1.0, 1.05])
ACROSS = PchipInterpolator([0.09, 0.1129, 0.27, 0.304, 0.386, 0.40, 0.566, 0.58, 0.662, 0.70, 0.8535, 0.88],
                           [-0.01, 0.0, 0.045, 0.085, 0.155, 0.18, 0.82, 0.845, 0.915, 0.955, 1.0, 1.01])


def srgb(h):
    h = h.lstrip('#')
    return np.array([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)])


def smooth(x, a, b):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


class Layout:
    """Which faces of the body are the head, and where each of their corners lies in the new picture (across, down)."""

    def __init__(self, H):
        self.H = H
        f = H.faces('body')
        t = H.tuv[f]
        c = H.uv[t].mean(1)
        self.head = (c[:, 0] > 0.61) & (c[:, 1] > 0.10) & (c[:, 1] < 0.87)
        self.quads = H.quads[f]
        old = H.uv[t]
        self.uv = np.stack([0.004 + 0.992 * ACROSS(old[..., 1]), (0.004 + 0.99 * DOWN(old[..., 0])) * (1 - STRIP)], -1)
        self.neutral = human.blender(H.base)
        at = {}
        for q, w in zip(self.quads[self.head], self.uv[self.head]):
            for i, p in zip(q, w): at.setdefault(int(i), p)
        self.at = at
        # how many dots a millimetre takes, along and across the face
        self.mm = (0.77 * 0.99 * (1 - STRIP) * S / (0.185 * 830), 0.64 * S / (0.166 * 830))

    def line(self, corners):
        return np.array([self.at[int(i)] for i in corners]) * S

    def raster(self, *values):
        """Each corner value drawn over the picture: arrays S x S x k, and where the head is."""
        A = np.concatenate([v if v.ndim == 2 else v[:, None] for v in values], 1)
        out = np.zeros((S, S, A.shape[1]), 'f4'); got = np.zeros((S, S), bool)
        P = self.uv[self.head] * S; Q = self.quads[self.head]
        for p, q in zip(P, Q):
            for tri in ((0, 1, 2), (0, 2, 3)):
                a, b, c = p[tri[0]], p[tri[1]], p[tri[2]]
                x0, y0 = np.floor(np.minimum(np.minimum(a, b), c) - 0.5).astype(int); x1, y1 = np.ceil(np.maximum(np.maximum(a, b), c) + 0.5).astype(int)
                x0, y0, x1, y1 = max(0, x0), max(0, y0), min(S - 1, x1), min(S - 1, y1)
                d = (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
                if abs(d) < 1e-9 or x1 < x0 or y1 < y0: continue
                X, Y = np.meshgrid(np.arange(x0, x1 + 1) + 0.5, np.arange(y0, y1 + 1) + 0.5)
                v = ((X - a[0]) * (c[1] - a[1]) - (Y - a[1]) * (c[0] - a[0])) / d
                w = ((b[0] - a[0]) * (Y - a[1]) - (b[1] - a[1]) * (X - a[0])) / d
                e = 0.6 / max(1.0, math.sqrt(abs(d)))
                m = (v >= -e) & (w >= -e) & (v + w <= 1 + e)
                if not m.any(): continue
                v, w = v[m][:, None], w[m][:, None]
                ys, xs = np.nonzero(m)
                out[ys + y0, xs + x0] = A[q[tri[0]]] * (1 - v - w) + A[q[tri[1]]] * v + A[q[tri[2]]] * w
                got[ys + y0, xs + x0] = True
        return out, got


def noise(size, seed, octaves=1, aspect=1.0):
    """Soft noise about 0, `size` dots across; `aspect` above 1 draws it out downwards."""
    rng = np.random.default_rng(seed)
    out = np.zeros((S, S), 'f4'); amp = 1.0
    for _ in range(octaves):
        n = max(2, int(round(S / size))); m = max(2, int(round(S / (size * aspect))))
        g = rng.standard_normal((m + 3, n + 3)).astype('f4')
        z = nd.zoom(g, (S / m, S / n), order=3, mode='nearest', prefilter=False)[:S, :S]
        out += z * amp; amp *= 0.5; size /= 2
    return out / out.std()


def stroke(cv, pts, w, col, alpha, taper=(0.4, 0.15)):
    """A hair or a fine line: thick in the middle of its length, thin at the ends."""
    n = len(pts) - 1
    for i in range(n):
        t = (i + 0.5) / n
        k = min(1.0, taper[0] + (1 - taper[0]) * t / 0.25) if t < 0.25 else (1.0 if t < 0.6 else 1 - (1 - taper[1]) * (t - 0.6) / 0.4)
        p = skia.Paint(Color=skia.Color4f(float(col[0]), float(col[1]), float(col[2]), float(alpha)), AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=max(0.5, w * k), StrokeCap=skia.Paint.kButt_Cap)
        cv.drawLine(float(pts[i][0]), float(pts[i][1]), float(pts[i + 1][0]), float(pts[i + 1][1]), p)


def layer():
    s = skia.Surface(S, S); cv = s.getCanvas(); cv.clear(skia.Color4f(0, 0, 0, 0))
    return s, cv


def pixels(s):
    a = s.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType).astype('f4') / 255
    al = a[..., 3]
    return np.where(al[..., None] > 0, a[..., :3] / np.maximum(al[..., None], 1e-3), 0), al


def poly(pts):
    s, cv = layer(); p = skia.Path(); p.moveTo(*map(float, pts[0]))
    for q in pts[1:]: p.lineTo(*map(float, q))
    p.close(); cv.drawPath(p, skia.Paint(Color=skia.ColorWHITE, AntiAlias=True))
    return pixels(s)[1]


def curve(pts, w):
    s, cv = layer(); p = skia.Path(); p.moveTo(*map(float, pts[0]))
    for q in pts[1:]: p.lineTo(*map(float, q))
    cv.drawPath(p, skia.Paint(Color=skia.ColorWHITE, AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=float(w), StrokeCap=skia.Paint.kRound_Cap, StrokeJoin=skia.Paint.kRound_Join))
    return pixels(s)[1]


def bend(pts, n=40):
    """A smooth line through a few points."""
    pts = np.asarray(pts, 'f8'); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))]
    t = np.linspace(0, d[-1], n)
    return np.stack([PchipInterpolator(d, pts[:, k])(t) for k in range(pts.shape[1])], 1)


class Face:
    """What every face shares: where each dot lies on the plain head, and the masks of lips, lids and the rest."""

    def __init__(self, lay):
        self.lay = lay; H = lay.H; P = lay.neutral
        q = lay.quads
        n = np.zeros_like(P); fn = np.cross(P[q[:, 2]] - P[q[:, 0]], P[q[:, 3]] - P[q[:, 1]])
        for k in range(4): np.add.at(n, q[:, k], fn)
        n /= np.linalg.norm(n, axis=1)[:, None] + 1e-12
        a, self.on = lay.raster(P, n)
        self.p, self.n = a[..., :3], a[..., 3:6]
        self.mir = L.Mirror(H.base)
        from mathutils import Vector
        from mathutils.bvhtree import BVHTree
        T = BVHTree.FromPolygons([tuple(x) for x in P], [tuple(int(i) for i in f) for f in q[lay.head]]); front = Vector((0, -1, 0))
        ids = np.array([i for i in lay.at if n[i, 1] < -0.15 and P[i, 2] > 0.60 and T.ray_cast(Vector(P[i]) + front * 0.0006, front)[0] is None])       # not what lies behind, inside the mouth
        self.to = LinearNDInterpolator(P[ids][:, [0, 2]], np.array([lay.at[i] for i in ids]) * S)       # from (across, up) on the plain face to dots
        self.my, self.mx = lay.mm

    def spot(self, x, z):
        return np.asarray(self.to(np.asarray(x, 'f8'), np.asarray(z, 'f8')))

    def near(self, c, r):
        """1 at a place on the plain head, fading out by `r` metres; the same on both sides."""
        out = 0
        for s in ((1, -1) if abs(c[0]) > 1e-4 else (1,)):
            d2 = ((self.p - np.array([c[0] * s, c[1], c[2]], 'f4')) ** 2).sum(-1)
            out = out + np.exp(-d2 / (2 * (r * 0.5) ** 2))
        return np.clip(out, 0, 1) * self.on


def brows(face, b, rnd, tone=None):
    """The brows, hair by hair: the soft ground under them (0 to 1), and their hairs (colour, how much of it)."""
    mm = sum(face.lay.mm) / 2; bc = srgb(b['colour']); wide = b.get('wide', 1.0); lift = b.get('lift', 0.0); ground = np.zeros((S, S), 'f4'); s_, cv = layer(); hs, hcv = layer(); first = []
    for s in (1, -1):
        arch = b.get('arch', 1.0); up = lift + (b.get('cock', 0.0) if s > 0 else 0.0)
        mid = bend([(0.0125, 0.7505 + up), (0.0225, 0.7535 + 0.0022 * arch + up), (0.0335, 0.7560 + 0.0036 * arch + up), (0.0425, 0.7560 + 0.0030 * arch + up), (0.0535, 0.7490 + 0.0010 * arch + up * 0.8)], 60)
        half_w = np.interp(np.linspace(0, 1, 60), [0, 0.12, 0.45, 0.75, 1], [0.0024, 0.0033, 0.0031, 0.0021, 0.0004]) * wide
        shape = np.r_[np.c_[mid[:, 0], mid[:, 1] + half_w], np.c_[mid[:, 0], mid[:, 1] - half_w][::-1]]
        q = face.spot(shape[:, 0] * s, shape[:, 1])
        if np.isnan(q).any(): raise ValueError('a brow runs off the face')
        ground = np.maximum(ground, np.clip(nd.gaussian_filter(poly(q), 0.75 * mm), 0, 1)); first.append(q[0])
        n_ = int(330 * b.get('thick', 1.0))
        for i in range(n_):
            u = rnd.random() ** 0.92; j = int(u * 59); v_ = rnd.uniform(-1, 1)
            x, z = mid[j, 0], mid[j, 1] + v_ * half_w[j] * 0.92
            along = math.atan2(mid[min(59, j + 2), 1] - mid[max(0, j - 2), 1], mid[min(59, j + 2), 0] - mid[max(0, j - 2), 0])
            a = along + math.radians(np.interp(u, [0, 0.10, 0.3, 0.7, 1], [72, 52, 30, 14, 4]) * (1 if v_ < 0.2 else 0.35)) + rnd.gauss(0, 0.10)
            l = np.interp(u, [0, 0.2, 0.7, 1], [0.0052, 0.0066, 0.0060, 0.0040]) * rnd.uniform(0.7, 1.1)
            pts = [(x + math.cos(a - 0.35 * t_) * l * t_, z + math.sin(a - 0.35 * t_) * l * t_) for t_ in np.linspace(0, 1, 7)]
            q = face.spot([c * s for c, _ in pts], [c for _, c in pts])
            if np.isnan(q).any(): continue
            k_ = rnd.uniform(0.75, 1.25)
            stroke(cv, q, 0.20 * mm * rnd.uniform(0.8, 1.2), np.clip(bc * k_, 0, 1), rnd.uniform(0.55, 0.92)); stroke(hcv, q, 0.2 * mm, (1, 1, 1), 0.8)
    c_, a_ = pixels(s_); return ground, c_, a_, pixels(hs)[1], first


def paint(face, look, scalp=None):
    """One skin. `look`: tone, flush, lips, brows and what makes the face that one's own; `scalp` where hair grows (0 to 1), and the short
    hairs at its edge."""
    lay, my, mx = face.lay, face.my, face.mx
    mm = (my + mx) / 2
    rnd = random.Random(look.get('seed', 1)); seed = look.get('seed', 1) * 100
    p, n, on = face.p, face.n, face.on
    tone = srgb(look['tone'])
    col = np.ones((S, S, 3), 'f4') * tone.astype('f4')
    high = np.zeros((S, S), 'f4')

    def tint(m, rgb, k=1.0):
        """Multiply towards a colour where the mask is."""
        nonlocal col
        col *= 1 - (m * k)[..., None] * (1 - np.asarray(rgb, 'f4'))

    def cover(m, rgb):
        nonlocal col
        col = col * (1 - m[..., None]) + np.asarray(rgb, 'f4') * m[..., None]

    flush = np.asarray(look.get('flush', (1.0, 0.80, 0.77)), 'f4')
    # ------------------------------------------------ the large, soft differences
    col *= (1 + 0.010 * noise(9 * mm, seed + 1, 3)[..., None])
    warm = noise(16 * mm, seed + 2, 2)[..., None]
    col *= 1 + np.array([0.004, -0.004, -0.012], 'f4') * warm
    tint(face.near((0, -0.150, 0.790), 0.050), (1.0, 0.985, 0.93), 0.8)                              # the forehead is a little yellow
    k = look.get('rosy', 1.0)
    tint(face.near((0.044, -0.133, 0.694), 0.036), flush, 0.44 * k)                                  # cheeks
    tint(face.near((0.030, -0.146, 0.700), 0.022), flush, 0.18 * k)
    tint(face.near((0, -0.168, 0.694), 0.017), flush, 0.42 * k)                                      # the nose's tip and wings
    tint(face.near((0.014, -0.150, 0.688), 0.012), flush, 0.36 * k)
    tint(face.near((0, -0.150, 0.630), 0.022), flush, 0.22 * k)                                      # the chin
    ear = smooth(np.abs(p[..., 0]), 0.064, 0.078) * smooth(p[..., 2], 0.655, 0.685) * (1 - smooth(p[..., 2], 0.735, 0.765))
    tint(nd.gaussian_filter(ear.astype('f4'), 2.0 * mm), flush, 0.55 * k)
    tint(smooth(-p[..., 2], -0.615, -0.585) * 0.5, (0.985, 0.95, 0.92), 1.0)                          # the neck is a shade deeper
    # ------------------------------------------------ round the eyes
    upper = {s: lay.line(l) for s, l in ((1, L.UPPER_LID), (-1, [face.mir.other[i] for i in L.UPPER_LID]))}
    lower = {s: lay.line(l) for s, l in ((1, L.LOWER_LID), (-1, [face.mir.other[i] for i in L.LOWER_LID]))}
    fold = {s: lay.line(l) for s, l in ((1, L.CREASE), (-1, [face.mir.other[i] for i in L.CREASE]))}
    lid = np.zeros((S, S), 'f4'); under = lid.copy(); crease = lid.copy(); liner = lid.copy(); low = lid.copy()
    for s in (1, -1):
        up, lo, fo = bend(upper[s]), bend(lower[s]), bend(fold[s])
        lid = np.maximum(lid, poly(np.r_[up, fo[::-1]]))
        crease = np.maximum(crease, curve(fo, 0.75 * mm))
        m = curve(lo + np.array([0, 4.6 * my]), 7.0 * mm); under = np.maximum(under, m)
        # the lash line grows wider outwards
        a, cv = layer(); q = skia.Path(); w = np.interp(np.linspace(0, 1, len(up)), [0, 0.15, 0.7, 1], [0.25, 0.5, 0.95, 0.7]) * mm * look.get('liner', 1.0)
        q.moveTo(*map(float, up[0]))
        for (x, y), d in zip(up, w): q.lineTo(float(x), float(y - d))
        for (x, y) in up[::-1]: q.lineTo(float(x), float(y + look.get('rim', 0.9) * mm))           # and a little way in under the lid
        q.close(); cv.drawPath(q, skia.Paint(Color=skia.ColorWHITE, AntiAlias=True)); liner = np.maximum(liner, pixels(a)[1])
        low = np.maximum(low, curve(lo[6:] + np.array([0, 0.25 * my]), 0.7 * mm))
    G = lambda m, r: nd.gaussian_filter(m, r * mm)
    lid = G(lid, 0.7)
    tint(lid, look.get('lid', (0.95, 0.86, 0.85)), 0.75)
    tint(G(under, 2.2), (0.945, 0.875, 0.895), look.get('tired', 0.55))
    tint(face.near((0.016, -0.138, 0.727), 0.014), (0.93, 0.80, 0.80), 0.55)                         # the inner corners
    tint(G(crease, 0.35), (0.62, 0.46, 0.42), 0.55 * look.get('crease', 1.0)); high -= 0.5 * G(crease, 0.3)
    if look.get('shadow'): tint(G(np.maximum(lid, 0.6 * G(lid, 2.5)), 0.8), srgb(look['shadow']) / tone, look.get('shadow_k', 0.4))
    # ------------------------------------------------ the lips
    half = [*L.UPPER_RED, 10404, 7182]
    near_up, far_up = lay.line(L.UPPER_RED), lay.line(L.UPPER_LIP)
    top = near_up * 0.62 + far_up * 0.38
    right = lambda l: np.array([lay.at[int(face.mir.other[i])] for i in l]) * S
    topr = right(L.UPPER_RED) * 0.62 + right(L.UPPER_LIP) * 0.38
    end, endr = lay.line([7182]), right([7182])
    bot, botr = lay.line(L.LOWER_RED[:-1]), right(L.LOWER_RED[:-1])
    ring = np.r_[topr[::-1][:-1], top, end, bot[::-1], botr[1:], endr]
    red = poly(ring)
    mouth = (red > 0.5) & ~on                                                                        # the picture has a hole where the lips turn in
    to_line = nd.distance_transform_edt(~mouth) / mm; to_edge = nd.distance_transform_edt(red > 0.5) / mm
    t = to_line / np.maximum(to_line + to_edge, 1e-3)
    lips = srgb(look['lips']) * 0.66 + tone * np.array([0.94, 0.74, 0.74]) * 0.34
    soft = G(red, 0.45) * smooth(G(red, 0.2), 0.05, 0.8)
    lc = np.ones((S, S, 3), 'f4') * lips.astype('f4')
    lc *= (0.42 + 0.58 * smooth(t, 0.02, 0.40))[..., None]                                           # deeper where they meet and turn in
    lc *= (1 + 0.10 * np.exp(-((t - 0.52) / 0.24) ** 2) * (p[..., 2] < 0.662))[..., None]             # the lower lip catches light
    wr = noise(0.55 * mm, seed + 5, 2, aspect=6)
    env = smooth(t, 0.12, 0.35) * (1 - smooth(t, 0.80, 1.0))
    lc *= (1 - 0.045 * np.clip(wr, -1.5, 2) * env)[..., None]
    col = col * (1 - soft[..., None] * look.get('lip_k', 0.9)) + lc * soft[..., None] * look.get('lip_k', 0.9)
    high += soft * (0.25 - 0.22 * np.clip(wr, -1, 2) * env)
    tint(face.near((0, -0.149, 0.643), 0.011), (0.93, 0.86, 0.84), 0.55)                              # the hollow under the lower lip
    # ------------------------------------------------ pores, freckles, years
    pore = np.clip(noise(0.42 * mm, seed + 7), 0, 3) * (0.55 + 0.45 * np.clip(noise(5 * mm, seed + 8), -1, 1))
    where = 0.35 + 0.65 * np.clip(face.near((0, -0.160, 0.705), 0.030) + face.near((0.034, -0.143, 0.698), 0.030) + 0.5 * face.near((0, -0.150, 0.785), 0.05), 0, 1)
    pore *= where * (1 - soft) * (1 - 0.7 * lid)
    col *= 1 - 0.022 * look.get('pores', 1.0) * pore[..., None]; high -= 0.10 * pore * look.get('pores', 1.0)
    fine = noise(0.9 * mm, seed + 9, 2); high += 0.035 * fine * (1 - soft); col *= 1 + 0.006 * fine[..., None]
    if look.get('freckles'):
        s_, cv = layer()
        for _ in range(int(420 * look['freckles'])):
            x = rnd.gauss(0, 0.030); z = rnd.gauss(0.704, 0.012)
            at = face.spot(x, z)
            if np.isnan(at).any(): continue
            r = rnd.uniform(0.18, 0.62) * mm; a_ = rnd.uniform(0.12, 0.42)
            cv.drawCircle(float(at[0]), float(at[1]), r, skia.Paint(Color=skia.Color4f(0.36, 0.17, 0.09, a_), AntiAlias=True))
        c_, a_ = pixels(s_); a_ = nd.gaussian_filter(a_, 0.12 * mm); cover(a_ * 0.8, (0.40, 0.20, 0.11))
    for x, z, r in look.get('moles', ()):
        at = face.spot(x, z); yy, xx = np.ogrid[:S, :S]
        m = np.exp(-(((xx - at[0]) ** 2 + (yy - at[1]) ** 2) / (r * mm) ** 2) ** 1.6).astype('f4'); cover(m * 0.85, (0.20, 0.10, 0.07)); high += 0.4 * m
    years = look.get('years', 0)
    if years:
        lines = np.zeros((S, S), 'f4')
        for s in (1, -1):
            sets = [([(0.0195, 0.688), (0.0265, 0.678), (0.0315, 0.665), (0.0335, 0.652)], 0.9, 0.85),        # from the nose to the mouth's corners
                    ([(0.0185, 0.7185), (0.027, 0.7125), (0.036, 0.7120), (0.0445, 0.7160)], 0.7, 0.6),       # under the eyes
                    ([(0.0510, 0.7310), (0.0565, 0.7345), (0.0615, 0.7360)], 0.45, 0.6), ([(0.0512, 0.7285), (0.0575, 0.7285), (0.0630, 0.7280)], 0.45, 0.65),
                    ([(0.0508, 0.7260), (0.0565, 0.7230), (0.0615, 0.7195)], 0.45, 0.55), ([(0.0300, 0.6540), (0.0320, 0.6440), (0.0310, 0.6360)], 0.7, 0.35)]
            for pts, w, k_ in sets:
                q = face.spot([x * s for x, _ in pts], [z for _, z in pts])
                if not np.isnan(q).any(): lines = np.maximum(lines, G(curve(bend(q), w * 1.6 * mm), 0.9) * k_)
        for z, k_ in ((0.776, 0.5), (0.785, 0.55), (0.794, 0.4)):
            x = np.linspace(-0.036, 0.036, 13); q = face.spot(x, z + 0.0016 * np.sin(x * 160 + z * 900) - 1.6 * x ** 2)
            if not np.isnan(q).any(): lines = np.maximum(lines, G(curve(bend(q), 0.9 * mm), 0.8) * k_)
        lines *= smooth(noise(7 * mm, seed + 15, 2), -1.6, 0.6)                              # broken here and there, as they are on a face
        tint(G(np.clip(lines, 0, 1), 0.5), (0.80, 0.68, 0.64), 0.42 * years); tint(G(lines, 3.2), (0.91, 0.83, 0.80), 0.9 * years); high -= 0.28 * years * lines
        spots = np.clip(noise(2.2 * mm, seed + 12) - 1.9, 0, 1); tint(spots, (0.86, 0.76, 0.68), 0.40 * years)
    # ------------------------------------------------ the lash line, last of all but the brows
    tint(G(low, 0.35), (0.52, 0.36, 0.34), 0.42); tint(G(liner, 0.22), (0.20, 0.12, 0.11), 0.86)
    # ------------------------------------------------ the brows, hair by hair
    if look.get('brows'):
        b = look['brows']; ground, c_, a_, stand, at = brows(face, b, rnd); q = at[-1]
        cover(ground * b.get('fill', 0.40), srgb(b['colour']) * 0.85 + col[int(q[1]), int(q[0])] * 0.15)
        col = col * (1 - a_[..., None]) + c_ * a_[..., None]; high += 0.5 * stand
    # ------------------------------------------------ the scalp under the hair, with a soft edge of short hairs
    if scalp is not None:
        root = srgb(look['roots']); scalp, short = scalp
        m = np.clip(scalp + 0.16 * noise(1.1 * mm, seed + 21, 2, aspect=3) * (scalp > 0.02) * (scalp < 0.98) * (0 if short else 1), 0, 1)
        cover(m * look.get('scalp_k', 0.93), root); high *= 1 - m
        if short:                                                           # single short hairs, before the locks begin
            s_, cv = layer()
            for pts, w, k_ in short: stroke(cv, pts, w * mm, np.clip(root * rnd.uniform(0.8, 1.45), 0, 1), k_, taper=(0.5, 0.2))
            c_, a_ = pixels(s_); col = col * (1 - a_[..., None]) + c_ * a_[..., None]; high += 0.25 * a_ * (1 - m)
    # ------------------------------------------------ plain patches, and colour run on past the edges
    col = np.clip(col, 0, 1)
    i = nd.distance_transform_edt(~on, return_distances=False, return_indices=True)
    col, high = col[tuple(i)], high[tuple(i)]
    y0 = int(S * (1 - STRIP)) + 3
    for name, c in (('skin', tone), ('mouth', srgb('#5a1c1c')), ('teeth', srgb('#e9e1d2')), ('nail', tone * np.array([1.05, 0.88, 0.86]))):
        a, b_ = SWATCH[name]; col[y0:, int((a - 0.03) * S):int((b_ + 0.03) * S)] = np.clip(c, 0, 1); high[y0:, int((a - 0.03) * S):int((b_ + 0.03) * S)] = 0
    out = np.dstack([col, np.clip(0.5 + 0.30 * high, 0, 1)])
    out = out.reshape(S // 2, 2, S // 2, 2, 4).mean((1, 3))
    return (out * 255 + 0.5).astype('u1')
