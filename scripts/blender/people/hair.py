"""Hair the way game artists build it: a few hundred ribbons, each with a lock's worth of strands drawn on it (hair_art.py).
A lock grows from the scalp, runs away from the crown, is kept off the head by the locks under it, falls, and is cut where
the style says. Metres, z up, the face toward -y, the figure's left +x."""
import math
import random

import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

DOWN = Vector((0, 0, -1))


def lerp(a, b, t):
    return a + (b - a) * t


def ramp(x, a, b):
    t = min(1.0, max(0.0, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)


class Head:
    """The head's skin and where things are on it. `eyes` is the middle between the eyes, `top` the crown's height."""

    def __init__(self, v, f, eyes, chin):
        self.v = [Vector(p) for p in v]
        self.tree = BVHTree.FromPolygons(self.v, [tuple(int(i) for i in t) for t in f])
        self.eyes = Vector(eyes)
        self.chin = chin
        skull = np.array([p for p in v if p[2] > self.eyes.z])
        self.top = float(skull[:, 2].max())
        self.size = self.top - self.eyes.z                                  # from the eyes to the crown: about 0.11
        self.c = Vector((0, float((skull[:, 1].min() + skull[:, 1].max()) / 2), self.eyes.z + self.size * 0.12))
        self.back = float(skull[:, 1].max())
        self.wide = float(skull[:, 0].max())
        self.round = self._round()
        self.also = []                                                      # clothes that long hair lies on: (tree, how far off)

    def _round(self, na=72, ne=30, low=-62):
        """The head as hair sees it: without nose, brows or ears, on which locks would hang like coats."""
        R = np.zeros((ne + 1, na))
        for j in range(ne + 1):
            for i in range(na):
                p, _ = self.at(i * 360 / na - 180, lerp(low, 90, j / ne))
                R[j, i] = (p - self.c).length if p is not None else np.nan
        R = np.where(np.isnan(R), np.nanmedian(R), R)
        az = np.arange(na) * 360 / na - 180
        for j in range(ne + 1):
            if lerp(low, 90, j / ne) < 34:                                  # across the ears, from the temple to behind them
                for s_ in (-1, 1):
                    ear = (az * s_ > 72) & (az * s_ < 126)
                    a, b = R[j, np.argmin(abs(az - 70 * s_))], R[j, np.argmin(abs(az - 128 * s_))]
                    R[j, ear] = np.minimum(R[j, ear], a + (b - a) * (az[ear] * s_ - 70) / 58)
        for _ in range(5):
            m = (np.roll(R, 1, 1) + np.roll(R, -1, 1) + 2 * R) / 4
            u, d = np.vstack([m[:1], m[:-1]]), np.vstack([m[1:], m[-1:]])
            R = (u + d + 2 * m) / 4
        v, f = [], []
        for j in range(ne + 1):
            for i in range(na):
                a, e = math.radians(az[i]), math.radians(lerp(low, 90, j / ne))
                v.append(self.c + Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e))) * R[j, i])
        for j in range(ne):
            for i in range(na):
                k = (i + 1) % na
                f.append((j * na + i, j * na + k, (j + 1) * na + k, (j + 1) * na + i))
        return BVHTree.FromPolygons(v, f)

    def at(self, az, el):
        """The scalp in a direction: `az` from the face round to the back (the figure's left is positive), `el` up from level;
        degrees. The point and its normal."""
        a, e = math.radians(az), math.radians(el)
        d = Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)))
        p, n, _, _ = self.tree.ray_cast(self.c + d * 0.4, -d)
        if p is None:
            return None, None
        return p, (n if n.dot(d) > 0 else -n)

    def az(self, p):
        q = p - self.c
        return math.degrees(math.atan2(q.x, -q.y))

    def near(self, p):
        q, n, _, d = self.round.find_nearest(p)
        if n.dot(q - self.c) < 0:
            n = -n
        if (p - q).dot(n) < 0:
            d = -d
        return q, n, d


def hairline(az, high=0.0):
    """How low hair grows, in degrees above level, all the way round."""
    a = abs(az)
    pts = [(0, 41 + high), (24, 40 + high), (42, 33 + high), (56, 20), (68, 4), (82, -6), (96, 2), (112, -14), (140, -30), (180, -34)]
    for (a0, e0), (a1, e1) in zip(pts, pts[1:]):
        if a <= a1:
            return lerp(e0, e1, (a - a0) / (a1 - a0))
    return pts[-1][1]


def roots(H, n, rnd, line, gap=0.7):
    """Points spread evenly over the scalp above its hairline."""
    out, tries = [], 0
    step = math.sqrt(0.055 / n) * gap
    while len(out) < n and tries < n * 60:
        tries += 1
        az = rnd.uniform(-180, 180)
        el = math.degrees(math.asin(rnd.uniform(-0.6, 1)))
        if el < line(az):
            continue
        p, nr = H.at(az, el)
        if p is None or any((p - q[0]).length < step for q in out):
            continue
        out.append((p, nr, az, el))
    return out


class Locks:
    """The ribbons themselves: corners, normals, places on the sheet, how far down the lock (0 root, 1 tip), a number of its own
    and how much light reaches it."""

    def __init__(self):
        self.p, self.n, self.uv, self.t, self.id, self.f = [], [], [], [], [], []

    def ribbon(self, H, path, w0, w1, tile, rnd, tilt=0.0, seg=8, tiles=8, v=(0.0, 1.0), lift=0.65, mid=None):
        """`path` is a list of points; the ribbon is `w0` wide at its root and `w1` at its tip."""
        L = [0.0]
        for a, b in zip(path, path[1:]):
            L.append(L[-1] + (b - a).length)
        if L[-1] < 0.008:
            return
        pts = []
        for i in range(seg + 1):
            s = L[-1] * (i / seg)
            k = max(j for j in range(len(L)) if L[j] <= s + 1e-9)
            k = min(k, len(path) - 2)
            u = (s - L[k]) / max(1e-9, L[k + 1] - L[k])
            pts.append(path[k].lerp(path[k + 1], u))
        ident, base = rnd.random(), len(self.p)
        flip = rnd.random() < 0.5
        side0 = None
        for i, p in enumerate(pts):
            t = i / seg
            d = (pts[min(seg, i + 1)] - pts[max(0, i - 1)]).normalized()
            out = p - (mid or H.c)
            if mid is None:
                out.z *= 0.35 if p.z < H.c.z else 1.0
            out = (out - d * out.dot(d)).normalized()
            side = d.cross(out).normalized()
            if side0 is not None and side.dot(side0) < 0:
                side = -side
            side0 = side
            a = tilt * (0.4 + 0.6 * math.sin(math.pi * min(1, t * 1.2)))
            sd = side * math.cos(a) + out * math.sin(a)
            nr = out * math.cos(a) - side * math.sin(a)
            nr = (nr * (1 - lift) + (p - (mid or H.c)).normalized() * lift).normalized()
            w = lerp(w0, w1, t) * (0.55 + 0.45 * ramp(t, 0, 0.12))
            for s in (-1, 1):
                self.p.append(p + sd * (w * 0.5 * s))
                self.n.append((nr + sd * (0.35 * s)).normalized())
                x = (tile + 0.5 + 0.47 * s * (-1 if flip else 1)) / tiles
                self.uv.append((x, lerp(v[0], v[1], t)))
                self.t.append(t)
                self.id.append(ident)
        for i in range(seg):
            a = base + i * 2
            self.f += [(a, a + 1, a + 3), (a, a + 3, a + 2)]

    def shade(self, H, rays=24, reach=0.05, seed=3):
        """How open each corner lies to the light: rays that meet the head or other hair within `reach`. Locks let some through."""
        rnd = random.Random(seed)
        tree = BVHTree.FromPolygons(self.p, self.f)
        dirs = []
        while len(dirs) < rays:
            d = Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-1, 1)))
            if 0.1 < d.length < 1:
                dirs.append(d.normalized())
        ao = []
        for p, n in zip(self.p, self.n):
            sky = hit = 0.0
            o = p + n * 0.002
            for d in dirs:
                c = d.dot(n)
                if c <= 0:
                    continue
                c *= 1.25 if d.z > 0 else 0.8
                sky += c
                if H.tree.ray_cast(o, d, reach * 2)[0] is not None:
                    hit += c
                else:
                    q, _, _, dist = tree.ray_cast(o, d, reach)
                    if q is not None:
                        hit += c * 0.62 * (1 - 0.5 * dist / reach)
            ao.append(1 - hit / max(1e-6, sky))
        # neighbours along a ribbon share what they see, which a few rays cannot settle alone
        a = np.array(ao)
        self.ao = np.clip(a, 0, 1)
        return self.ao

    def arrays(self):
        return dict(v=np.array([tuple(p) for p in self.p]), n=np.array([tuple(p) for p in self.n]), uv=np.array(self.uv),
                    t=np.array(self.t), id=np.array(self.id), ao=getattr(self, 'ao', np.ones(len(self.p))), f=np.array(self.f))


def grow(H, p, n, first, off, stop, rnd, pull=0.16, wave=0.0, comb=None, ds=0.007, longest=0.6, curl=0.0, stiff=0.0):
    """One lock's way: it starts along `first`, turns toward the ground (or where `comb` sends it) by `pull` a step, and is kept
    `off` clear of the skin. `stop(p, s)` cuts it."""
    path = [p - n * 0.001]
    d = (first + n * 0.35).normalized()
    q, s = p.copy(), 0.0
    f1, f2 = rnd.uniform(0, 6.28), rnd.uniform(0, 6.28)
    while s < longest:
        q0, nr, dist = H.near(q)
        want = comb(q, s) if comb else DOWN
        k = pull * (1 - stiff * math.exp(-s / 0.04))
        d = (d * (1 - k) + want * k).normalized()
        clear = off * ramp(s, 0, 0.035)
        if dist < clear + 0.004:                                            # near the head it follows it round
            d = (d - nr * min(0, d.dot(nr))).normalized()
        q = q + d * ds
        q0, nr, dist = H.near(q)
        if dist < clear:
            q = q + nr * (clear - dist)
        if wave:
            side = d.cross(nr)
            q = q + side * (wave * ds * math.sin(s * 38 + f1)) + nr * (wave * 0.5 * ds * math.sin(s * 31 + f2))
        if curl and s > 0.05:
            q = q - nr * (curl * ds * ramp(s, 0.05, 0.2))
        s += ds
        path.append(q.copy())
        if stop(q, s):
            break
    return path


# ---------------------------------------------------------------- the styles

def bob(H, rnd, length, fringe=0.004, n=560, sides=48, width=0.0115, full=0.020, curl=0.0, wave=0.10, choppy=False, whorl=(172, 58), part=None,
        high=0.0, behind=None, fly=30, cap=90):
    """A bob with a fringe. `length` is how far under the chin the sides are cut (a height in metres, negative above it),
    `fringe` how far above the brows, `sides` where the fringe ends and the sides begin (degrees), `full` how far the top hair
    stands off the head; no lock starts higher than `cap` (degrees)."""
    K = Locks()
    W, _ = H.at(*whorl)
    line = lambda az: hairline(az, high)
    brow = H.eyes.z + 0.021 + fringe
    low = H.chin - length

    def cut(p):
        a = abs(H.az(p))
        if p.y > H.c.y - 0.02:
            return low - (behind or 0.0) * ramp(p.y, H.c.y - 0.02, H.back)
        if a < sides:
            return brow + 0.006 * ramp(a, sides * 0.6, sides)
        return lerp(brow, low, ramp(a, sides, sides + 13))

    for p, nr, az, el in roots(H, n, rnd, line):
        if el > cap: continue                                               # what a hat hides
        first = p - W
        first = first - nr * first.dot(nr)
        if first.length < 1e-4:
            first = Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), 0))
        first = first.normalized()
        rank = min(1.0, max(0.0, (el - line(az)) / (88 - line(az))))
        front = abs(az) < sides and p.y < H.c.y
        off = lerp(0.004, full, rank ** 0.8) * (0.72 if front else 1.0) + rnd.uniform(-0.0012, 0.0022)
        jag = rnd.uniform(-0.004, 0.004) * (2.6 if choppy else 1.0)
        path = grow(H, p, nr, first, off, lambda q, s: s > 0.03 and q.z < cut(q) + jag, rnd, pull=0.10 + 0.10 * (1 - rank), wave=wave, curl=curl)
        size = sum((b - a).length for a, b in zip(path, path[1:]))
        short = size < 0.115
        if front:
            tile = rnd.choice((4, 2, 1)) if choppy else rnd.choice((3, 3, 3, 1))
        else:
            tile = rnd.choice((0, 1, 2, 4) if choppy else (0, 1, 3, 0))
        K.ribbon(H, path, width * rnd.uniform(0.9, 1.2), width * rnd.uniform(0.72, 0.95) * (0.9 if short else 1), tile, rnd,
                 tilt=rnd.uniform(-0.30, 0.30), seg=6 if short else 9)
    for i in range(64 if fringe is not None else 0):                        # under the fringe a second one, so that no forehead shows between its locks
        az = lerp(-sides, sides, (i + rnd.random()) / 64); p, nr = H.at(az, line(az) + rnd.uniform(1, 13)); first = (p - W); first = (first - nr * first.dot(nr)).normalized(); jag = rnd.uniform(-0.003, 0.004)
        path = grow(H, p, nr, first, rnd.uniform(0.002, 0.004), lambda q, s: s > 0.02 and q.z < cut(q) + jag, rnd, pull=0.16, wave=wave * 0.6)
        K.ribbon(H, path, width * 1.0, width * 0.85, rnd.choice((3, 1, 2)) if not choppy else rnd.choice((4, 1)), rnd, tilt=rnd.uniform(-0.2, 0.2), seg=5)
    for p, nr, az, el in roots(H, fly, rnd, line, 0.4) if fly else ():      # a few hairs that do as they please
        first = p - W
        first = (first - nr * first.dot(nr) + nr * 0.25 * first.length).normalized()
        path = grow(H, p, nr, first, full + rnd.uniform(0.000, 0.004), lambda q, s: s > 0.03 and q.z < cut(q) + rnd.uniform(0, 0.03), rnd, pull=0.14, wave=0.4)
        K.ribbon(H, path, width * 0.7, width * 0.5, 6, rnd, tilt=rnd.uniform(-0.4, 0.4), seg=7)
    return K


def press(K, H, at, up, deep=0.024):
    """Under a hat: what lies above its band is left out, and just below it the hair is still held to the head."""
    at, up = Vector(at), Vector(up); gone = []
    for i, p in enumerate(K.p):
        h = (p - at).dot(up); gone.append(h > 0.006)
        if h > -deep:
            q, nr, dist = H.near(p); most = 0.0035 + 0.010 * max(0.0, -h / deep)
            if dist > most: K.p[i] = q + nr * most
    K.f = [f for f in K.f if not all(gone[i] for i in f)]


def over(path, tree, neck, clear):
    """Long hair lies on what is worn: whatever of a lock is inside the clothes comes out of them, straight away from the neck."""
    neck = Vector(neck)
    for k, p in enumerate(path):
        d = p - neck; d.z = 0; r = d.length
        if r < 1e-4 or p.z > neck.z + 0.06: continue
        d /= r; c = Vector((neck.x, neck.y, p.z)); hit = tree.ray_cast(c + d * 0.30, -d, 0.30)
        if hit[0] is not None and r < 0.30 - hit[3] + clear: path[k] = c + d * (0.30 - hit[3] + clear)
    for _ in range(2): path[1:-1] = [(a + b * 2 + c) / 4 for a, b, c in zip(path, path[1:], path[2:])]


def coil(K, c, axis, r, rnd, n=30, turns=0.8, width=0.012, flat=0.86):
    """A knot of hair: locks wound round a ball, from its foot up over its shoulder and in at the top."""
    axis = Vector(axis).normalized()
    a = axis.cross(Vector((0.3, 0.2, 1)) if abs(axis.z) < 0.9 else Vector((0, 1, 0))).normalized()
    b = axis.cross(a)
    for i in range(n):
        f0, k = 6.283 * (i + rnd.uniform(-0.3, 0.3)) / n, rnd.uniform(0.95, 1.06)
        t0, t1 = math.radians(rnd.uniform(108, 122)), math.radians(rnd.uniform(14, 34))
        path = []
        for j in range(15):
            u = j / 14
            th, fi = lerp(t0, t1, u), f0 + 6.283 * turns * u
            path.append(c + (a * math.cos(fi) + b * math.sin(fi)) * (r * k * math.sin(th)) + axis * (r * k * flat * math.cos(th)))
        K.ribbon(None, path, width * rnd.uniform(0.9, 1.25), width * 0.8, rnd.choice((0, 1, 3, 2)), rnd, tilt=rnd.uniform(-0.25, 0.25), seg=8, mid=c, v=(0.02, 0.8), lift=0.5)


def half_up(H, rnd, bun, r, out, length, fringe=0.004, n=600, sides=46, width=0.0115, full=0.014, split=18, wave=0.10, lie=None, locks=True,
            high=0.0, fly=26, crown=74, turns=0.8, fall=0.0):
    """Hair with its upper half drawn back into a knot at `bun` (degrees), a fringe, and the rest hanging: `length` under the chin,
    and behind the shoulders by `fall`. `lie` is what is worn, and the foot of the neck."""
    K = Locks()
    B, bn = H.at(*bun)
    line = lambda az: hairline(az, high)
    brow, low = H.eyes.z + 0.021 + fringe, H.chin - length

    def back(q, s):
        d = B + bn * 0.006 - q
        return d.normalized()

    # Where the hair parts into what is drawn back and what hangs, both start: a curtain of locks, so that no skin shows.
    seam = []
    for s_ in (-1, 1):
        for a in np.linspace(sides + 16, 180, 34):
            for e in (split - 3, split - 13):
                a1, e1 = a + rnd.uniform(-2, 2), e + rnd.uniform(-3, 3) - 26 * ramp(a, 60, 100) * (a < 100)
                p, nr = H.at(s_ * a1, max(e1, line(a1) + 1))
                if p is not None:
                    seam.append((p, nr, s_ * a1, max(e1, line(a1) + 1)))
    for a in np.linspace(-sides - 6, sides + 6, 26):                         # and along the top of the fringe
        for e in (crown - 1, crown + 5):
            p, nr = H.at(a + rnd.uniform(-1.5, 1.5), e + rnd.uniform(-1.5, 1.5) - 16 * abs(a / sides) ** 2)
            if p is not None: seam.append((p, nr, 180.0, 88.0))
    for p, nr, az, el in roots(H, n, rnd, line) + seam:
        a = abs(az)
        if a < sides and el < crown and p.y < H.c.y:                        # the fringe
            first = Vector((p.x * 1.6, -1, -0.2))
            first = (first - nr * first.dot(nr)).normalized()
            off = lerp(0.004, full * 0.8, (el - line(az)) / (crown - line(az))) + rnd.uniform(-0.001, 0.002)
            jag = rnd.uniform(-0.003, 0.003)
            path = grow(H, p, nr, first, off, lambda q, s: s > 0.03 and q.z < brow + 0.006 * ramp(abs(H.az(q)), sides * 0.6, sides) + jag, rnd, pull=0.16, wave=wave)
            K.ribbon(H, path, width * rnd.uniform(0.9, 1.2), width * rnd.uniform(0.75, 0.95), rnd.choice((3, 3, 3, 1)), rnd, tilt=rnd.uniform(-0.28, 0.28), seg=6)
        elif el > split or (a < 100 and el > split - 26 * ramp(a, 60, 100) and a > sides + 12):     # drawn back
            first = B - p
            first = (first - nr * first.dot(nr)).normalized()
            off = lerp(0.0035, 0.010, min(1, (el - split) / 60)) + rnd.uniform(-0.001, 0.0015)
            path = grow(H, p, nr, first, off, lambda q, s: (q - B).length < r * 0.6, rnd, pull=0.45, wave=wave * 0.4, comb=back)
            K.ribbon(H, path, width * rnd.uniform(0.95, 1.25), width * 0.85, rnd.choice((0, 1, 3)), rnd, tilt=rnd.uniform(-0.14, 0.14), seg=6, v=(0.0, 0.72))
        else:                                                               # left to hang
            first = (DOWN - nr * DOWN.dot(nr)).normalized()
            off = 0.006 + 0.010 * max(0, (el - line(az))) / 50 + rnd.uniform(-0.001, 0.003)
            jag = rnd.uniform(-0.012, 0.012) if length > 0.06 else rnd.uniform(-0.004, 0.004)
            side = a < sides + 22
            cut = lerp(H.chin + 0.012, low, ramp(a, sides + 8, sides + 34) if not fall else 0.22 * ramp(a, sides + 8, 92) + 0.78 * ramp(a, 104, 142)) if locks else low      # what would lie on the shoulders ends above them
            behind = (lambda q, s: (DOWN + Vector((0, fall * ramp(s, 0.03, 0.12), 0)) * (1 if q.y < H.c.y + 0.075 else 0.1) - Vector((math.copysign(1.1 * ramp(abs(q.x), 0.042, 0.085) * ramp(-q.z, -H.chin - 0.045, -H.chin + 0.02), q.x), 0, 0))).normalized()) if fall else None      # and drawn together at the nape
            path = grow(H, p, nr, first, off, lambda q, s: s > 0.03 and q.z < cut + jag, rnd, pull=0.2, wave=wave, comb=behind)
            if lie: over(path, *lie, clear=0.007 + rnd.uniform(0, 0.007))
            K.ribbon(H, path, width * rnd.uniform(1.0, 1.35), width * rnd.uniform(0.7, 0.9), rnd.choice((0, 1, 0, 2)), rnd, tilt=rnd.uniform(-0.3, 0.3), seg=12 if length > 0.06 else 8)
    for i in range(96):                                                     # a second fringe under the first, so that nothing dark shows between its locks
        az = lerp(-sides, sides, (i % 48 + rnd.random()) / 48); p, nr = H.at(az, line(az) + rnd.uniform(1, 14) if i < 48 else lerp(line(az), crown, rnd.uniform(0.35, 0.95))); first = Vector((p.x * 1.6, -1, -0.2)); first = (first - nr * first.dot(nr)).normalized(); jag = rnd.uniform(-0.003, 0.004)
        path = grow(H, p, nr, first, rnd.uniform(0.002, 0.004), lambda q, s: s > 0.02 and q.z < brow + 0.006 * ramp(abs(H.az(q)), sides * 0.6, sides) + jag, rnd, pull=0.16, wave=wave * 0.6)
        K.ribbon(H, path, width, width * 0.85, rnd.choice((3, 1)), rnd, tilt=rnd.uniform(-0.2, 0.2), seg=5)
    if locks:                                                               # a lock before each ear
        for s_ in (-1, 1):
            for i in range(18):
                u = i / 17; p, nr = H.at(s_ * (sides - 7 + 20 * u + rnd.uniform(-1, 1)), rnd.uniform(30, 56) - 18 * u)
                if p is None: continue
                first = (DOWN - nr * DOWN.dot(nr)).normalized()
                end = lerp(H.eyes.z - 0.012, H.chin + 0.004, ramp(u, 0.0, 0.55)) + rnd.uniform(-0.005, 0.005)      # shorter towards the fringe
                path = grow(H, p, nr, first, rnd.uniform(0.007, 0.012), lambda q, s: q.z < end, rnd, pull=0.2, wave=wave)
                K.ribbon(H, path, width * 1.05, width * 0.8, rnd.choice((3, 1, 1)), rnd, tilt=rnd.uniform(-0.3, 0.3), seg=8)
    coil(K, B + bn * out, bn, r, rnd, turns=turns)
    for p, nr, az, el in roots(H, fly, rnd, line, 0.4) if fly else ():
        first = B - p if el > split and abs(az) > sides else DOWN
        first = (first - nr * first.dot(nr) + nr * 0.03).normalized()
        end = brow if abs(az) < sides and p.y < H.c.y else low if abs(az) > 120 else max(low, H.chin)
        path = grow(H, p, nr, first, full * 0.7 + rnd.uniform(0.001, 0.005), lambda q, s: s > 0.03 and (q.z < end + rnd.uniform(0, 0.03) or (q - B).length < r), rnd,
                    pull=0.2, wave=0.4, comb=back if el > split and abs(az) > sides else None)
        K.ribbon(H, path, width * 0.7, width * 0.5, 6, rnd, tilt=rnd.uniform(-0.4, 0.4), seg=7)
    return K
