"""Hats, glasses and small things. Each is worked out round the head: `head(H)` gives its middle, its axes and how wide it is."""
import math

import numpy as np

import wear

TAU = 2 * math.pi


def turned(profile, n=48, close=True):
    """A shape turned about the upright axis: `profile` gives (radius across, radius along, height) for each row."""
    a = np.arange(n) * TAU / n; return np.array([[(rx * math.sin(t), -ry * math.cos(t), z) for t in a] for rx, ry, z in profile])


def tube(points, r, k=8, close=False, cloth='metal'):
    """A wire along a line of points; `r` is a number or one for each point."""
    P = np.asarray(points, 'f8'); n = len(P); r = np.broadcast_to(r, n); t = (np.roll(P, -1, 0) - np.roll(P, 1, 0)) if close else np.gradient(P, axis=0); t /= np.linalg.norm(t, axis=1)[:, None]
    u = np.cross(t[0], [0.31, 0.17, 0.93]); g = []
    for i in range(n):
        u = u - t[i] * (u @ t[i]); u /= np.linalg.norm(u); w = np.cross(t[i], u); g.append([P[i] + (u * math.cos(a) + w * math.sin(a)) * r[i] for a in np.arange(k) * TAU / k])
    g = np.array(g)
    if close:                                                               # the frame has turned a little on its way round: undo it bit by bit
        s = min(range(k), key=lambda j: np.linalg.norm(np.roll(g[-1], -j, 0) - g[0], axis=1).sum()); g = np.concatenate([g, np.roll(g[0], s, 0)[None]])
    return wear.sheet(g, close=True, cloth=cloth)


def ball(c, r, k=10, cloth='metal', squash=1.0):
    th = np.linspace(0, math.pi, k // 2 + 2); g = [[(c[0] + r * math.sin(t) * math.cos(a), c[1] + r * math.sin(t) * math.sin(a), c[2] + r * squash * math.cos(t)) for a in np.arange(k) * TAU / k] for t in th[::-1]]
    return wear.sheet(np.array(g), close=True, cloth=cloth)


def place(piece, at, R):
    piece.v = np.asarray(at) + piece.v @ np.asarray(R).T; return piece


def rot(axis, degrees):
    a = math.radians(degrees); c, s = math.cos(a), math.sin(a)
    return np.array({'x': [[1, 0, 0], [0, c, -s], [0, s, c]], 'y': [[c, 0, s], [0, 1, 0], [-s, 0, c]], 'z': [[c, -s, 0], [s, c, 0], [0, 0, 1]]}[axis])


def outline(kind, w, h):
    """The edge of a lens: how far out (away from the nose) and up it lies at an angle."""
    def at(a):
        c, s = np.cos(a), np.sin(a)
        if kind == 'round': return w * c, h * s
        k = dict(panto=2.5, square=4.2, wayfarer=3.3, tear=2.3)[kind]; q = (np.abs(c) ** k + np.abs(s) ** k) ** (-1 / k); x, y = q * c, q * s
        if kind == 'panto': x = x * (1 + 0.05 * y)
        if kind == 'square': x = x * (1 + 0.03 * y)
        if kind == 'wayfarer': x = x * (1 + 0.10 * y); y = y + 0.10 * np.clip(x, 0, 1) ** 2 * (y > 0) * y
        if kind == 'tear': y = y - 0.16 * np.clip(-y, 0, 1) * (1 - np.clip(x, -1, 1) ** 2) * 0.6 - 0.12 * np.clip(x, -1, 1) * np.clip(-y, 0, 1) + 0.10 * np.clip(x, 0, 1) * np.clip(y, 0, 1); x = x * (1 + 0.06 * y)
        return w * x, h * y
    return at


def glasses(eyes, R, tree, r=0.0225, wire=0.00105, ear=0.092, tint=False, metal='metal', out=0.0165, drop=0.0015, shape=None, bars=1):
    """Frames on the nose, round ones or of another `shape` (an outline): two rims, a bridge, pads and arms that run over the ears.
    Returns pieces and the two lenses."""
    m = (eyes[0]['c'] + eyes[1]['c']) / 2; half = abs((eyes[0]['c'] - eyes[1]['c']) @ R[:, 0]) / 2 + 0.0012; L = lambda p: m + np.asarray(p, 'f8') @ R.T       # x to the left, y back, z up
    front = -(eyes[0]['r'] + out); tilt = math.radians(7); out_, lens = [], []; a = np.linspace(0, TAU, 40, endpoint=False)
    shape = shape or outline('round', r, r); X, Y = shape(a); X, Y = X / r, Y / r; r_out, r_in = float(shape(np.array([0.10]))[0][0]), -float(shape(np.array([math.pi - 0.10]))[0][0])
    def rim(s, q):
        x = s * (half + q * X); y = q * Y; return np.stack([x, front + 0.004 * (x / 0.05) ** 2 - math.sin(tilt) * y, -drop + y * math.cos(tilt)], 1)
    for s in (1, -1):
        out_.append(tube(L(rim(s, r)), wire, 8, close=True, cloth=metal)); g = []
        for q, b in ((1.0, 0.0), (0.8, 0.0006), (0.5, 0.0012), (0.0, 0.0016)): x = rim(s, r * q); x[:, 1] -= b; g.append(L(x))
        lens.append(wear.sheet(np.array(g) if s > 0 else np.array(g)[:, ::-1], close=True, cloth='lens'))
        hx = s * (half + r_out + 0.0006); hinge = np.array([hx, front + 0.004 * (hx / 0.05) ** 2, 0.004]); u = np.linspace(0, 1, 16)
        arm = np.stack([hinge[0] + s * (0.0045 * np.minimum(1, u * 6) + (0.0785 - abs(hx) - 0.0045) * u ** 0.8), hinge[1] + 0.001 + (ear - hinge[1]) * u, 0.004 + 0.004 * u - 0.020 * np.clip(u - 0.86, 0, 1) / 0.14 * (u > 0.86)], 1); arm = L(arm)
        for i in range(len(arm)):                                           # they rest on the temples
            c, n, _, d = tree.find_nearest(wear.Vector(arm[i]), 0.05)
            if c is not None and u[i] > 0.12:
                n = np.array(n); h = (arm[i] - np.array(c)) @ n
                if h < 0.0022: arm[i] = arm[i] + n * (0.0022 - h)
        out_ += [tube(wear.smooth_line(arm, 2), np.interp(u, [0, 0.8, 1], [wire * 0.95, wire * 0.95, wire * 1.5]), 6, cloth=metal), ball(L(hinge), wire * 1.7, 8, metal)]
        nose = L([s * 0.0085, front + 0.0065, -0.0075]); pad = ball((0, 0, 0), 0.0030, 8, 'dark' if tint else 'metal', 1.5); pad.v = pad.v * [0.45, 0.8, 1]; out_.append(place(pad, nose, R @ rot('y', 18 * s) @ rot('z', -24 * s)))
        out_.append(tube(L(np.array([[s * (half - r_in * 0.93), front, 0.0015], [s * 0.0098, front + 0.0022, -0.001], [s * 0.0088, front + 0.0055, -0.0055]])), wire * 0.6, 5, cloth=metal))
    x = np.linspace(-1, 1, 11); w = half - r_in; out_.append(tube(L(np.stack([x * w * 1.02, front - 0.0012 * (1 - x * x), 0.0036 + 0.0030 * (1 - x * x)], 1)), wire * 1.05, 7, cloth=metal))
    if bars > 1:                                                            # the second bar of a pair of aviators, along the brow
        up = float(shape(np.array([math.pi * 0.62]))[1][0]) - drop; out_.append(tube(L(np.stack([x * (w + 0.0075), front - 0.0010 * (1 - x * x) - 0.0012, np.full(11, up * 0.99) + 0.0008 * (1 - x * x)], 1)), wire * 1.05, 7, cloth=metal))
    return out_, lens


def boxes(list_, place_):
    """Blocks with sharp edges: each (middle, half its size, cloth), set down by `place_`."""
    out = {}
    for c, h, cloth in list_:
        V, F = out.setdefault(cloth, ([], []))
        for ax in range(3):
            for s in (1, -1):
                u, v = [np.eye(3)[(ax + k) % 3] * h[(ax + k) % 3] for k in (1, 2)]; m = np.array(c, 'f8') + np.eye(3)[ax] * h[ax] * s; at = len(V); V += [m - u - v, m + u - v, m + u + v, m - u + v]; F.append((at, at + 1, at + 2, at + 3) if s > 0 else (at + 3, at + 2, at + 1, at))
    done = []
    for cloth, (V, F) in out.items(): g = wear.Piece(place_(np.array(V)), np.array(F), np.zeros((len(V), 2)), cloth); g.sure = True; done.append(g)
    return done


def pixel(eyes, R, tree, g=0.0062):
    """Sunglasses made of little blocks."""
    m = (eyes[0]['c'] + eyes[1]['c']) / 2; front = -(eyes[0]['r'] + 0.021); L = lambda p: m + np.asarray(p, 'f8') @ R.T; rows = ['BBBBBBBBBBBBBBBBBB', '.BWBWBBB..BWBWBBB.'[:18], '.BBWBWBB..BBWBWBB.', '..BBBBB....BBBBB..', '...BBB......BBB...']; out = []
    for j, row in enumerate(rows):
        row = row.ljust(18, '.'); i = 0
        while i < 18:
            if row[i] == '.': i += 1; continue
            k = i
            while k < 18 and row[k] == row[i]: k += 1
            x = ((i + k) / 2 - 9) * g; out.append(((x, front - (0.0006 if row[i] == 'W' else 0), (1.5 - j) * g), ((k - i) * g / 2, 0.0026, g / 2), 'dark' if row[i] == 'B' else 'pearl')); i = k
    w = 9 * g
    for s in (1, -1):                                                       # its arms, in steps
        n = 7; ys = np.linspace(front, 0.088, n + 1)
        for i in range(n):
            y = (ys[i] + ys[i + 1]) / 2; x = s * (w - 0.0015 + (0.0785 + 0.004 - w) * min(1, (i + 0.5) / 3)); z = 1.5 * g if i < n - 1 else 0.7 * g; c, nr, _, d = tree.find_nearest(wear.Vector(L((x, y, z))), 0.05)
            if c is not None: h = (L((x, y, z)) - np.array(c)) @ np.array(nr); x += s * max(0, 0.0042 - h)
            out.append(((x, y, z), (0.0021, (ys[i + 1] - ys[i]) / 2, g * (0.42 if i < n - 1 else 0.62)), 'dark'))
    return boxes(out, L), []


def skull(H, el, hair_=0.010, k=48):
    """How far the head reaches from its middle at a height, all round (with the hair on it)."""
    return np.array([(H.round.ray_cast(H.c + _dir(a, el) * 0.4, -_dir(a, el))[0] - H.c).length + hair_ for a in np.arange(k) * TAU / k])


def _dir(a, el):
    e = math.radians(el); return wear.Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)))


def around(R, a):
    k = len(R); x = (a / TAU * k) % k; i = np.floor(x).astype(int); f = x - i; return R[i % k] * (1 - f) + R[(i + 1) % k] * f


def beret(H, R, seed=3, n=56, tilt=(-13, 13), low=22, hair_=0.012):
    """A felt beret pulled to one side: a band, a soft crown that hangs over it, and a stalk. With it, where its band runs round the
    head (a point of that level, and the way up from it)."""
    T = R @ rot('y', tilt[1]) @ rot('x', tilt[0]); a = np.arange(n) * TAU / n; C = np.array(H.c); e = math.radians(low); base = around(skull(H, low, hair_), a) * math.cos(e); z0 = np.mean(skull(H, low, hair_)) * math.sin(e)
    rnd = np.random.default_rng(seed); wave = sum(rnd.uniform(0.3, 1) * np.sin(a * k + rnd.uniform(0, TAU)) / k for k in (2, 3, 5, 7)); rows = []
    #        how far out, how far up, how much it leans to the side, how wavy
    for q, z, lean, w in ((0.985, -0.004, 0, 0), (1.030, -0.006, 0, 0), (1.045, 0.000, 0, 0), (1.040, 0.008, 0, 0), (1.045, 0.012, 0, 0), (1.12, 0.014, 0.04, 0.2), (1.25, 0.019, 0.14, 0.6), (1.355, 0.028, 0.26, 1), (1.395, 0.039, 0.36, 1),
                          (1.365, 0.050, 0.44, 1), (1.26, 0.0585, 0.50, 0.9), (1.08, 0.0640, 0.52, 0.7), (0.84, 0.0670, 0.50, 0.5), (0.56, 0.0680, 0.46, 0.3), (0.28, 0.0675, 0.42, 0.1), (0.06, 0.0665, 0.40, 0)):
        r = base * q + wave * 0.0035 * w; side = np.array([lean * 0.040, lean * 0.020, -lean * 0.012])
        sag = -0.016 * lean * np.clip(np.sin(a) * 0.9 - np.cos(a) * 0.35, -1, 1)
        rows.append(np.stack([r * np.sin(a) + side[0], -r * np.cos(a) + side[1], z0 + z + side[2] + sag], 1))
    g = np.array(rows); hat = wear.sheet(g, close=True, cloth='hat'); top = g[-1].mean(0)
    stalk = tube([top + [0, 0, -0.002], top + [0.0005, 0, 0.006], top + [0.002, 0.001, 0.012], top + [0.0035, 0.0015, 0.0165]], [0.0034, 0.0026, 0.0024, 0.0030], 8, cloth='stalk'); out = [hat, stalk]
    for i in range(5):                                                      # the little leaves at its foot, as on a persimmon
        b = i * TAU / 5 + 0.4; d = np.array([math.cos(b), math.sin(b), 0]); s = np.array([-d[1], d[0], 0]); u = np.linspace(0, 1, 6)
        leaf = np.array([[top + d * (0.002 + 0.019 * t) + s * (w * 0.0062 * math.sin(math.pi * min(1, 0.16 + 0.84 * t)) * (1 if t < 1 else 0)) + [0, 0, 0.0020 + 0.0024 * math.sin(math.pi * t) - 0.0012 * abs(w)] for w in (-1, 0, 1)] for t in u]); out.append(wear.sheet(leaf[:, ::-1], cloth='stalk'))
    return [place(x, C, T) for x in out], (C + T @ [0, 0, z0 - 0.004], T @ [0, 0, 1.0])


def fedora(H, R, n=64, tilt=(-7, 5), low=27, hair_=0.013, brim=0.062, tall=0.108):
    """A felt hat with a pinched crown, a brim that dips in front and lifts behind, and a gold band. With it, where it sits, as for the beret."""
    T = R @ rot('y', tilt[1]) @ rot('x', tilt[0]); a = np.arange(n) * TAU / n; C = np.array(H.c); e = math.radians(low); base = around(skull(H, low, hair_), a) * math.cos(e); base = (np.roll(base, 1) + 2 * base + np.roll(base, -1)) / 4
    z0 = np.mean(skull(H, low, hair_)) * math.sin(e); s, c = np.sin(a), np.cos(a); front = np.clip(c, 0, 1)
    def brim_at(q, lift=0.0):                                               # q: 0 at the crown, 1 at the edge
        r = base + brim * q * (1.0 + 0.06 * np.abs(c)); z = -0.004 * q - 0.013 * q ** 1.6 * front ** 1.5 + 0.013 * q ** 2 * np.abs(s) ** 1.6 + 0.014 * q ** 2 * np.clip(-c, 0, 1) ** 1.4; return np.stack([r * s, -r * c, z0 + z + lift], 1)
    under = [brim_at(q, -0.0014) for q in (-0.12, 0.0, 0.25, 0.5, 0.75, 0.95)]; edge = [brim_at(1.0, -0.0012), brim_at(1.022, 0.0), brim_at(1.0, 0.0014)]; over = [brim_at(q, 0.0014) for q in (0.95, 0.75, 0.5, 0.25, 0.06)]
    rows = under + edge + over
    for t in (0.02, 0.10, 0.22, 0.36, 0.50, 0.64, 0.77, 0.87, 0.94, 0.985, 1.0, 0.99, 0.955, 0.925):
        k = [0.02, 0.10, 0.22, 0.36, 0.50, 0.64, 0.77, 0.87, 0.94, 0.985, 1.0, 0.99, 0.955, 0.925].index(t); inner = [1, 1, 0.995, 0.985, 0.97, 0.95, 0.925, 0.895, 0.86, 0.80, 0.70, 0.52, 0.30, 0.05][k]
        up = t * tall; r = base * inner; x, y = r * s, -r * c; h = t ** 2.2
        pinch = np.exp(-((a - 0.62) / 0.34) ** 2) + np.exp(-((TAU - a - 0.62) / 0.34) ** 2); x = x * (1 - 0.38 * h * pinch); y = y + 0.010 * h * pinch
        x = x * (1 - 0.10 * h * np.clip(c, 0, 1)); z = z0 + up + 0.010 * h * np.clip(c, 0, 1) - 0.006 * h * np.clip(-c, 0, 1)
        if k >= 9: z = z - (0.0, 0.004, 0.013, 0.020, 0.0225)[k - 9] * np.exp(-(x / 0.030) ** 2)       # the crease along the top
        rows.append(np.stack([x, y, z], 1))
    hat = wear.sheet(np.array(rows), close=True, cloth='hat'); b = []
    for z, o in ((0.0030, 0.0002), (0.0032, 0.0014), (0.0205, 0.0012), (0.0210, 0.0002)):
        k = z / tall; b.append(np.stack([(base * (1 - 0.03 * k) + o) * s, -(base * (1 - 0.03 * k) + o) * c, np.full(n, z0 + z + 0.0014)], 1))
    band = wear.sheet(np.array(b), close=True, cloth='band'); out = [hat, band]
    w = around(base, np.array([TAU * 0.25]))[0]                             # the bow, on the left
    for q, l in ((1, 0.020), (-1, 0.020)):
        g = [[(w + 0.0016 + 0.0036 * math.sin(math.pi * min(1, u * 1.05)) - 0.0, q * l * u * 1.0, z0 + 0.0040 + (0.009 + v * 0.0080 * (0.55 + 0.45 * u))) for v in (-1, -0.5, 0, 0.5, 1)] for u in np.linspace(0, 1, 6)]; g = np.array(g); out.append(wear.sheet(g if q < 0 else g[:, ::-1], cloth='band'))
    knot = ball((w + 0.0035, 0, z0 + 0.0130), 0.0038, 10, 'band', 2.0); knot.v[:, 0] = w + 0.0025 + (knot.v[:, 0] - w - 0.0035) * 0.6; out.append(knot)
    return [place(x, C, T) for x in out], (C + T @ [0, 0, z0 - 0.001], T @ [0, 0, 1.0])


def _plane(H, R, tilt, low, hair_):
    T = R @ rot('y', tilt[1]) @ rot('x', tilt[0]); z0 = np.mean(skull(H, low, hair_)) * math.sin(math.radians(low)); return T, np.array(H.c), z0


def peak(base, z0, n=33, long=0.071, span=66, thick=0.0026, dip=0.016):
    """The stiff peak of a cap: it grows out of the band in front, longest in the middle, and bends down at its sides."""
    a = np.radians(np.linspace(-span, span, n)); r = around(base, a % TAU); foot = np.stack([r * np.sin(a), -r * np.cos(a)], 1); x = a / math.radians(span); reach = long * np.clip(1 - np.abs(x) ** 2.6, 0, 1) ** 0.62
    def at(q, lift):
        y = foot[:, 1] - reach * q; xx = foot[:, 0] * (1 + 0.06 * q); return np.stack([xx, y, z0 - 0.001 - dip * (np.abs(xx) / 0.07) ** 2 * (0.35 + 0.65 * q) - 0.011 * q ** 1.5 + lift], 1)
    return wear.sheet(np.array([at(q, -thick / 2) for q in (0.0, 0.25, 0.5, 0.75, 0.96)] + [at(1.0, -thick * 0.3), at(1.012, 0), at(1.0, thick * 0.3)] + [at(q, thick / 2) for q in (0.96, 0.75, 0.5, 0.25, 0.0)]), cloth='hat')


def cap(H, R, n=60, tilt=(-7, 0), low=27, hair_=0.013):
    """A cap of six panels with a peak. With it, where it sits."""
    T, C, z0 = _plane(H, R, tilt, low, hair_); a = np.arange(n) * TAU / n; base = around(skull(H, low, hair_), a) * math.cos(math.radians(low)); s, c = np.sin(a), np.cos(a); rows = [np.stack([base * q * s, -base * q * c, np.full(n, z0 + z)], 1) for q, z in ((0.975, 0.016), (0.975, -0.002), (0.995, -0.0035), (1.0, -0.001))]
    seams = 1 - 0.010 * np.exp(-((np.abs(((a + TAU / 12) % (TAU / 6)) - TAU / 12)) / 0.035) ** 2)
    for e in (31, 36, 42, 49, 56, 63, 70, 77, 84, 88.5):
        r = around(skull(H, e, hair_ + 0.001), a); r = (np.roll(r, 1) + 2 * r + np.roll(r, -1)) / 4; r = r * seams * (1 + 0.055 * np.clip(c, 0, 1) ** 1.5 * math.exp(-((e - 52) / 17) ** 2)); f = math.radians(e); rows.append(np.stack([r * math.cos(f) * s, -r * math.cos(f) * c, r * math.sin(f) + (z0 - np.mean(around(skull(H, low, hair_), a)) * math.sin(math.radians(low)))], 1))
    top = rows[-1].mean(0); out = [wear.sheet(np.array(rows), close=True, cloth='hat'), peak(skull(H, low, hair_) * math.cos(math.radians(low)), z0), ball(top + [0, 0, 0.001], 0.0062, 12, 'hat', 0.45)]
    return [place(x, C, T) for x in out], (C + T @ [0, 0, z0 - 0.002], T @ [0, 0, 1.0])


def visor(H, R, n=60, tilt=(-7, 0), low=27, hair_=0.013, tall=0.030):
    """A sun visor: a band round the head with a peak, and the crown left open."""
    T, C, z0 = _plane(H, R, tilt, low, hair_); a = np.arange(n) * TAU / n; base = around(skull(H, low, hair_), a) * math.cos(math.radians(low)); s, c = np.sin(a), np.cos(a); h = tall * (0.62 + 0.38 * np.clip(c, 0, 1) ** 0.7)
    rows = [np.stack([(base * (1 - 0.055 * (q * h / 0.03)) + o) * s, -(base * (1 - 0.055 * (q * h / 0.03)) + o) * c, z0 + q * h], 1) for q, o in ((0.5, -0.0030), (0.02, -0.0030), (-0.03, -0.0015), (0.0, 0.0006), (0.08, 0.0012), (0.5, 0.0014), (0.92, 0.0012), (1.0, 0.0004), (1.01, -0.0015), (0.97, -0.0030), (0.5, -0.0030))]
    return [place(x, C, T) for x in (wear.sheet(np.array(rows), close=True, cloth='hat'), peak(skull(H, low, hair_) * math.cos(math.radians(low)), z0))], (C + T @ [0, 0, z0 + tall * 0.45], T @ [0, 0, 1.0])


def beanie(H, R, n=60, tilt=(-7, 0), low=24, hair_=0.012, seed=4):
    """A knitted cap with its edge turned up, a little loose at the crown."""
    T, C, z0 = _plane(H, R, tilt, low, hair_); a = np.arange(n) * TAU / n; S = lambda e: around(skull(H, e, hair_), a); base = S(low) * math.cos(math.radians(low)); s, c = np.sin(a), np.cos(a); rnd = np.random.default_rng(seed); k = 1 - 0.045 / 0.09
    at = lambda q, h, o: np.stack([(base * q + o) * s, -(base * q + o) * c, np.full(n, z0 + h)], 1); rows = [at(0.97, 0.012, 0), at(0.975, -0.001, 0), at(0.99, -0.004, 0.0005), at(1.0, -0.003, 0.0032), at(1.0, 0.004, 0.0052), at(0.995, 0.016, 0.0058), at(0.985, 0.030, 0.0056), at(0.972, 0.039, 0.0050), at(0.965, 0.0425, 0.0034), at(0.962, 0.0405, 0.0014)]
    wob = sum(rnd.uniform(0.4, 1) * np.sin(a * j + rnd.uniform(0, TAU)) / j for j in (3, 5, 7))
    for e, loose in ((52, 0.002), (58, 0.005), (64, 0.008), (70, 0.011), (76, 0.013), (82, 0.0145), (86, 0.015), (89, 0.015)):
        r = S(e) + loose + 0.0016 * wob * min(1, loose / 0.008); f = math.radians(e); rows.append(np.stack([r * math.cos(f) * s, -r * math.cos(f) * c + 0.006 * loose / 0.015, r * math.sin(f) + (z0 - np.mean(S(low)) * math.sin(math.radians(low)))], 1))
    return [place(x, C, T) for x in (wear.sheet(np.array(rows), close=True, cloth='hat'),)], (C + T @ [0, 0, z0 - 0.002], T @ [0, 0, 1.0])


def fan(B, pleats=22, span=150, r0=0.088, r1=0.212):
    """An open folding fan of silk in the right hand, its leaf standing in front of the breast and leaning back."""
    tip, mid = np.array(B.at('finger-1-3.r', 1)), np.array(B.at('finger-2-2.r')); P = (tip + mid) / 2 + np.array([0.0, -0.006, 0.010]); N = np.array([0.10, -0.94, 0.34]); N /= np.linalg.norm(N); up = np.array([0.10, 0, 1.0]); up -= N * (up @ N); up /= np.linalg.norm(up); x = np.cross(up, N)
    a = np.radians(np.linspace(-span / 2, span / 2, pleats * 2 + 1)); d = np.outer(np.sin(a), x) + np.outer(np.cos(a), up); zig = np.where(np.arange(len(a)) % 2, 1.0, -1.0); at = lambda r, k=1.0, o=0.0: P + d * r + N * ((0.0036 * zig * (r / r1) * k) + o)[:, None]
    V, F = [], []                                                           # every pleat is flat, with an edge between it and the next
    rs = np.linspace(r0, r1, 4); grid = np.array([at(r, 1.0, np.zeros(len(a))) for r in rs])
    for j in range(3):
        for i in range(len(a) - 1): k = len(V); V += [grid[j, i], grid[j, i + 1], grid[j + 1, i + 1], grid[j + 1, i]]; F.append((k, k + 1, k + 2, k + 3))
    q = a[:-1, None] * 0.11; leaf = wear.Piece(np.array(V), np.array(F), np.concatenate([np.stack([np.r_[a[i], a[i + 1], a[i + 1], a[i]] * 0.11, np.r_[rs[j], rs[j], rs[j + 1], rs[j + 1]]], 1) for j in range(3) for i in range(len(a) - 1)]), 'fan'); leaf.sure = True
    e = at(r1 + 0.0004, 1.0, np.zeros(len(a))); f = at(r0 - 0.0002, 1.0, np.zeros(len(a))); out = [leaf, tube(e, 0.00115, 5, cloth='metal'), tube(f, 0.0007, 4, cloth='metal')]
    for i in range(0, len(a), 2):
        w = 0.0032 if i in (0, len(a) - 1) else 0.0017; t = np.cross(N, d[i]); rr = np.linspace(-0.012, r1 - 0.002 if i in (0, len(a) - 1) else r0 + 0.030, 5); ring = lambda r, k: [P + d[i] * r + t * (w * k * u) + N * (v * 0.0009 - 0.0024 * (r / r1) - 0.0011) for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; out.append(wear.sheet(np.array([ring(r, 0.75 if j == 0 else 1.0) for j, r in enumerate(rr)]), close=True, cloth='stalk'))
    out.append(ball(P - N * 0.0006, 0.0028, 8, 'metal', 1.0)); return out


def earrings(B, p, kind):
    """Small things in the lobes: 'stud' (a pearl), 'hoop' (gold) or 'drop' (a bead under a stud)."""
    v = B.v; h = B.W[:, B.names.index('head')] > 0.9; out = []; n = wear.normals(p, B.H.quads[B.H.faces('body')]); J = B.J
    for s in (1, -1):
        m = h & (v[:, 0] * s > 0.064) & (np.abs(v[:, 2] - J['l-eye'][2]) < 0.06) & (v[:, 1] > J['l-eye'][1] + 0.050); i = np.nonzero(m)[0]; i = i[np.argsort(v[i, 2])[:6]]; c = p[i].mean(0); o = np.array([s * 1.0, -0.25, 0]); o /= np.linalg.norm(o)
        c = c + np.array([0, 0, 0.0030]) + o * 0.0022
        if kind == 'stud': out.append(ball(c + o * 0.0018, 0.0034, 12, 'pearl'))
        elif kind == 'hoop': r = 0.0095; a = np.linspace(0, TAU, 26, endpoint=False); out.append(tube(np.stack([c[0] + o[0] * 0.002 + 0 * a, c[1] + r * np.sin(a) * 0.96, c[2] - r + 0.001 + r * np.cos(a)], 1), 0.00095, 7, close=True))
        else: out += [ball(c + o * 0.0012, 0.0019, 10), tube([c + o * 0.0014, c + o * 0.0016 + [0, 0, -0.0095]], 0.0005, 5), ball(c + o * 0.0016 + np.array([0, 0, -0.0135]), 0.0042, 12, 'jade', 1.12)]
    return out


def _ring(r, n=28, x=0.0, y=0.0): return [(x + r * math.cos(a), y + r * math.sin(a)) for a in np.arange(n) * TAU / n]


def _spade():
    """A spade: two round shoulders under a point, and a foot."""
    a = np.linspace(0, 1, 9); right = [(0.62 * math.sin(math.pi * 0.5 * t) ** 1.25 * 1.0, 0.86 - 0.98 * t) for t in a] + [(0.60, -0.28), (0.46, -0.40), (0.28, -0.40), (0.11, -0.28), (0.13, -0.50), (0.28, -0.70)]; return right + [(-x, y) for x, y in right[::-1][:-1]]


def _knight():
    """The head of a chess knight, looking to the figure's right, on its foot."""
    return [(0.52, -0.62), (0.50, -0.34), (0.56, 0.02), (0.44, 0.40), (0.18, 0.66), (0.10, 0.86), (-0.04, 0.68), (-0.24, 0.54), (-0.46, 0.24), (-0.62, -0.02), (-0.52, -0.18), (-0.34, -0.14), (-0.16, 0.00), (0.00, 0.00), (-0.10, -0.20), (-0.30, -0.42), (-0.34, -0.62)][::-1]


def _petal(d, l, w, y=-0.42): a = math.radians(d); s, c = math.sin(a), math.cos(a); return [(x * c + h * s, y + h * c - x * s) for x, h in [(0, 0), (w * 0.7, l * 0.25), (w, l * 0.52), (w * 0.62, l * 0.80), (0, l), (-w * 0.62, l * 0.80), (-w, l * 0.52), (-w * 0.7, l * 0.25)]]


# each: outlines, how far they stand out from what is under them, and how much their edge is bevelled
BADGES = dict(pin=[(_ring(1.0), 0.0, 0.10), (_ring(0.80), 0.25, 0.06), (_petal(0, 0.78, 0.15, 0.0), 1.0, 0.04), (_petal(72, 0.78, 0.15, 0.0), 1.0, 0.04), (_petal(144, 0.78, 0.15, 0.0), 1.0, 0.04), (_petal(-72, 0.78, 0.15, 0.0), 1.0, 0.04), (_petal(-144, 0.78, 0.15, 0.0), 1.0, 0.04)],
              spade=[(_ring(1.0), 0.0, 0.07), (_spade(), 1.0, 0.05)], knight=[([(-0.80, -1.0), (0.80, -1.0), (0.80, 1.0), (-0.80, 1.0)], 0.0, 0.07), (_knight(), 1.0, 0.05), ([(-0.52, -0.84), (0.66, -0.84), (0.66, -0.68), (-0.52, -0.68)], 1.0, 0.04)],
              lotus=[(_petal(d, l, w), h, 0.05) for d, l, w, h in ((78, 1.00, 0.17, 0.0), (-78, 1.00, 0.17, 0.0), (48, 1.16, 0.21, 0.35), (-48, 1.16, 0.21, 0.35), (21, 1.30, 0.23, 0.7), (-21, 1.30, 0.23, 0.7), (0, 1.42, 0.24, 1.05))])
