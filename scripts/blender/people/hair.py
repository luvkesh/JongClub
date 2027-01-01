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
        bare = R.copy()
        for _ in range(5):
            m = (np.roll(R, 1, 1) + np.roll(R, -1, 1) + 2 * R) / 4
            u, d = np.vstack([m[:1], m[:-1]]), np.vstack([m[1:], m[-1:]])
            R = (u + d + 2 * m) / 4
        grown = np.array([[lerp(low, 90, j / ne) > hairline(a) for a in az] for j in range(ne + 1)])
        R = np.where(grown, np.maximum(R, bare + 0.0006), R)                # smoothing sinks the back of the head, and hair must not sink with it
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
        self.p, self.n, self.uv, self.t, self.id, self.f, self.strips = [], [], [], [], [], [], []

    def ribbon(self, H, path, w0, w1, tile, rnd, tilt=0.0, seg=8, tiles=8, v=(0.0, 1.0), lift=0.65, mid=None, full=True, soft=None, early=1.0):
        """`path` is a list of points; the ribbon is `w0` wide at its root and `w1` at its tip. One that starts where no other lies
        over it must be `full` from there on; the rest begin hair by hair, as they are drawn, so that no edge shows. It faces away
        from the middle of the head, or from `mid`: a point, or one for each place along it (a function of 0 to 1). Where its root
        shows, `soft` says over how many metres the single hairs grow into a lock. Over 1, `early` gives its beginning the finer steps,
        where it goes round the head, and what hangs the longer ones."""
        L = [0.0]
        for a, b in zip(path, path[1:]):
            L.append(L[-1] + (b - a).length)
        if L[-1] < 0.008:
            return
        if soft:
            soft = min(soft, L[-1] * 0.4); places = [0.0] + [soft + (L[-1] - soft) * (i / (seg - 1)) ** early for i in range(seg)]
            down = lambda s: lerp(v[0], max(v[0], 0.095), s / soft) if s <= soft else lerp(max(v[0], 0.095), v[1], (s - soft) / (L[-1] - soft))
        else:
            r = min(0.5, 0.007 / L[-1]); places = [L[-1] * i / seg for i in range(seg + 1)]      # single hairs begin a lock on the sheet: on a long one that would be a thin stretch
            v = (max(v[0], (0.09 - r * v[1]) / (1 - r) if full else 0), v[1]); down = lambda s: lerp(v[0], v[1], s / L[-1])
        pts = []
        for s in places:
            k = max(j for j in range(len(L)) if L[j] <= s + 1e-9)
            k = min(k, len(path) - 2)
            u = (s - L[k]) / max(1e-9, L[k + 1] - L[k])
            pts.append(path[k].lerp(path[k + 1], u))
        ident, base, tilt = rnd.random(), len(self.p), tilt * 0.6
        self.strips.append((base, seg + 1))
        flip = rnd.random() < 0.5
        side0 = None
        for i, p in enumerate(pts):
            t = places[i] / L[-1]
            d = (pts[min(seg, i + 1)] - pts[max(0, i - 1)]).normalized()
            c = mid(t) if callable(mid) else mid or H.c
            out = p - c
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
            nr = (nr * (1 - lift) + (p - c).normalized() * lift).normalized()
            w = lerp(w0, w1, t) * (0.55 + 0.45 * ramp(t, 0, 0.12))
            for s in (-1, 1):
                self.p.append(p + sd * (w * 0.5 * s))
                self.n.append((nr + sd * (0.35 * s)).normalized())
                x = (tile + 0.5 + 0.47 * s * (-1 if flip else 1)) / tiles
                self.uv.append((x, down(places[i])))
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
        for base, n in self.strips:
            s = a[base:base + 2 * n].reshape(n, 2); s = s * 0.7 + s[:, ::-1] * 0.3
            for _ in range(2):
                s = (np.vstack([s[:1], s[:-1]]) + 2 * s + np.vstack([s[1:], s[-1:]])) / 4
            a[base:base + 2 * n] = s.ravel()
        self.ao = np.clip(a, 0, 1)
        return self.ao

    def arrays(self):
        return dict(v=np.array([tuple(p) for p in self.p]), n=np.array([tuple(p) for p in self.n]), uv=np.array(self.uv),
                    t=np.array(self.t), id=np.array(self.id), ao=getattr(self, 'ao', np.ones(len(self.p))), f=np.array(self.f))


def grow(H, p, n, first, off, stop, rnd, pull=0.16, wave=0.0, comb=None, ds=0.007, longest=0.6, curl=0.0, stiff=0.0, rise=0.035, cling=0.0):
    """One lock's way: it starts along `first`, turns toward the ground (or where `comb` sends it) by `pull` a step, and is kept
    `off` clear of the skin, which it reaches after `rise`. `stop(p, s)` cuts it. One that starts nearer to the crown lies over
    those that start lower, so it must be the one further `off`: where locks change places a hard step shows across them. Short
    hair goes round the head with it, as much as it does `cling`."""
    path = [p - n * 0.001]
    d = (first + n * 0.35).normalized()
    q, s = p.copy(), 0.0
    f1, f2 = rnd.uniform(0, 6.28), rnd.uniform(0, 6.28)
    while s < longest:
        q0, nr, dist = H.near(q)
        want = comb(q, s) if comb else DOWN
        k = pull * (1 - stiff * math.exp(-s / 0.04))
        d = (d * (1 - k) + want * k).normalized()
        clear = off * ramp(s, 0, rise)
        if dist < clear + 0.004:                                            # near the head it follows it round
            d = (d - nr * min(0, d.dot(nr))).normalized()
        q = q + d * ds
        q0, nr, dist = H.near(q)
        if dist < clear:
            q = q + nr * (clear - dist)
        elif cling and s > rise * 0.6:
            q = q - nr * ((dist - clear) * cling)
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
    W, up = H.at(*whorl)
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
        off = lerp(0.004, full, rank ** 0.8) * (0.72 if front else 1.0) + rnd.uniform(-0.0004, 0.0004)
        jag = rnd.uniform(-0.004, 0.004) * (2.6 if choppy else 1.0)
        path = grow(H, p, nr, first, off, lambda q, s: s > 0.03 and q.z < cut(q) + jag, rnd, pull=0.10 + 0.10 * (1 - rank), wave=wave, curl=curl, rise=0.035 - 0.020 * rank)
        size = sum((b - a).length for a, b in zip(path, path[1:]))
        short = size < 0.115
        if front:
            tile = rnd.choice((4, 2, 1)) if choppy else rnd.choice((3, 3, 3, 1))
        else:
            tile = rnd.choice((0, 1, 2, 4) if choppy else (0, 1, 3, 0))
        K.ribbon(H, path, width * rnd.uniform(0.9, 1.2), width * rnd.uniform(0.72, 0.95) * (0.9 if short else 1), tile, rnd,
                 tilt=rnd.uniform(-0.30, 0.30), seg=6 if short else 9, full=rank > 0.86)
    for i in range(18 if cap > 89 else 0):                                  # right at the crown, from which all the others run away, a ring of them starts
        f = 6.283 * (i + rnd.random()) / 18; first = Vector((math.cos(f), math.sin(f), 0.0)); first = (first - up * first.dot(up)).normalized(); p, nr, _ = H.near(W + first * rnd.uniform(0.0, 0.004))
        path = grow(H, p, nr, first, full * rnd.uniform(0.85, 1.0), lambda q, s: s > 0.11 or q.z < cut(q), rnd, pull=0.22, wave=wave, rise=0.012)
        K.ribbon(H, path, width * 1.15, width * 0.9, rnd.choice((0, 1, 3)), rnd, tilt=rnd.uniform(-0.2, 0.2), seg=8)
    rn = random.Random(11)
    for i in range(34 if cap > 89 else 0):                                  # under them a closed ring: in white hair, seen from above, the head and even the room showed between those
        f = 6.283 * (i + 0.5 * rn.random()) / 34; first = Vector((math.cos(f), math.sin(f), 0.0)); first = (first - up * first.dot(up)).normalized(); p, nr, _ = H.near(W + first * 0.001)
        path = grow(H, p, nr, first, full * (0.50 + 0.08 * (i % 2)), lambda q, s: s > 0.125 or q.z < cut(q) + 0.012, rn, pull=0.16, rise=0.010)
        K.ribbon(H, path, width * 1.3, width * 1.9, rn.choice((0, 1, 2, 3)), rn, seg=6, v=(0.13, 0.62))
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


def press(K, H, at, up, deep=0.062):
    """Under a hat: what lies above its band is left out, and below it the hair is held to the head, less and less."""
    at, up = Vector(at), Vector(up); gone = []
    for i, p in enumerate(K.p):
        h = (p - at).dot(up); gone.append(h > 0.006)
        if h > -deep:
            q, nr, dist = H.near(p); low = max(0.0, -h); most = 0.0035 + 0.30 * low + 5.0 * low * low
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
        t0, t1 = math.radians(rnd.uniform(108, 122)), math.radians(rnd.uniform(3, 12) if i % 3 == 0 else rnd.uniform(14, 32))
        path = []
        for j in range(15):
            u = j / 14
            th, fi = lerp(t0, t1, u), f0 + 6.283 * turns * u
            path.append(c + (a * math.cos(fi) + b * math.sin(fi)) * (r * k * math.sin(th)) + axis * (r * k * flat * math.cos(th)))
        K.ribbon(None, path, width * rnd.uniform(0.9, 1.25), width * 0.8, rnd.choice((0, 1, 3, 2)), rnd, tilt=rnd.uniform(-0.25, 0.25), seg=8, mid=c, v=(0.02, 0.8), lift=0.5)


def half_up(H, rnd, bun, r, out, length, fringe=0.004, n=600, sides=46, width=0.0115, full=0.014, split=18, wave=0.10, lie=None, locks=True,
            high=0.0, fly=26, crown=74, turns=0.8, fall=0.0, curtain=False):
    """Hair with its upper half drawn back into a knot at `bun` (degrees), a fringe, and the rest hanging: `length` under the chin,
    and behind the shoulders by `fall`. `lie` is what is worn, and the foot of the neck. A knot high on
    the head draws hair up from all round, so there what is drawn up needs a `curtain` of its own where it starts."""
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
            for e in (-4, 3, 11) if curtain else ():
                a1, e1 = a + rnd.uniform(-1.5, 1.5), split + e + rnd.uniform(-2, 2) - 26 * ramp(a, 60, 100) * (a < 100)
                p, nr = H.at(s_ * a1, max(e1, line(a1) + 1))
                if p is not None: seam.append((p, nr, 180.0, 88.0))
    # The fringe parts from the rest along a line over the head and down before the ears. Locks of both start on either side of it.
    edge = [(a, crown - 16 * abs(a / sides) ** 2) for a in np.linspace(-sides, sides, 30)] + [(s_ * sides, e) for s_ in (-1, 1) for e in np.linspace(line(sides) + 4, crown - 18, 9)]
    for a, e in edge:
        up = abs(a) < sides - 0.5
        for back_, far in ((1, -2.0), (1, 4.0), (0, 4.5)):
            p, nr = H.at(a + rnd.uniform(-1.5, 1.5) + (0 if up else math.copysign(far, a)), e + rnd.uniform(-1.2, 1.2) + (far if up else 0))
            if p is not None: seam.append((p, nr, 180.0 if back_ else 0.0, 88.0 if back_ else min(e, crown - 2)))
    # Hair that is drawn back runs all the way from where it starts at the edge: no lock may begin in the middle of it.
    def inner(az, el):
        a = abs(az)
        return el > crown + 7 if a < sides else a > sides + 9 and el > split + 12 - 26 * ramp(a, 60, 100) * (a < 100)

    grown = [g for g in roots(H, n, rnd, line) if not inner(g[2], g[3])]
    for j, (p, nr, az, el) in enumerate(grown + seam):
        a = abs(az)
        if a < sides and el < crown and (p.y < H.c.y or not az):            # the fringe
            first = Vector((p.x * 1.6, -1, -0.2))
            first = (first - nr * first.dot(nr)).normalized()
            off = lerp(0.003, full, (el - line(az)) / (crown - line(az))) + rnd.uniform(-0.0004, 0.0004)
            jag = rnd.uniform(-0.003, 0.003)
            path = grow(H, p, nr, first, off, lambda q, s: s > 0.03 and q.z < brow + 0.006 * ramp(abs(H.az(q)), sides * 0.6, sides) + jag, rnd, pull=0.16, wave=wave)
            K.ribbon(H, path, width * rnd.uniform(0.9, 1.2), width * rnd.uniform(0.75, 0.95), rnd.choice((3, 3, 3, 1)), rnd, tilt=rnd.uniform(-0.28, 0.28), seg=6, full=j >= len(grown))
        elif el > split or (a < 100 and el > split - 26 * ramp(a, 60, 100) and a > sides + 12):     # drawn back
            first = B - p
            first = (first - nr * first.dot(nr)).normalized()
            off = 0.0042 + 0.0050 * min(1, max(0, (B - p).length - r) / 0.14) + 0.0007 * rnd.randrange(6)      # here the way is up: what starts furthest off lies on top, and as all draw together each keeps to a layer
            path = grow(H, p, nr, first, off, lambda q, s: (q - B).length < r * 0.6, rnd, pull=0.45, wave=wave * 0.4, comb=back, rise=0.012)
            K.ribbon(H, path, width * rnd.uniform(0.95, 1.25), width * 0.85, rnd.choice((0, 1, 3)), rnd, tilt=rnd.uniform(-0.14, 0.14), seg=6, v=(0.0, 0.72), full=j >= len(grown))
        else:                                                               # left to hang
            first = (DOWN - nr * DOWN.dot(nr)).normalized()
            off = 0.006 + 0.012 * max(0, (el - line(az))) / 50 + rnd.uniform(-0.0005, 0.0007)
            jag = rnd.uniform(-0.012, 0.012) if length > 0.06 else rnd.uniform(-0.004, 0.004)
            side = a < sides + 22
            cut = lerp(H.chin + 0.012, low, ramp(a, sides + 8, sides + 34) if not fall else 0.22 * ramp(a, sides + 8, 92) + 0.78 * ramp(a, 104, 142)) if locks else low      # what would lie on the shoulders ends above them
            behind = (lambda q, s: (DOWN + Vector((0, fall * ramp(s, 0.03, 0.12), 0)) * (1 if q.y < H.c.y + 0.075 else 0.1) - Vector((math.copysign(1.1 * ramp(abs(q.x), 0.042, 0.085) * ramp(-q.z, -H.chin - 0.045, -H.chin + 0.02), q.x), 0, 0))).normalized()) if fall else None      # and drawn together at the nape
            path = grow(H, p, nr, first, off, lambda q, s: s > 0.03 and q.z < cut + jag, rnd, pull=0.2, wave=wave, comb=behind, rise=0.016)
            if lie: over(path, *lie, clear=0.007 + rnd.uniform(0, 0.007))
            K.ribbon(H, path, width * rnd.uniform(1.0, 1.35), width * rnd.uniform(0.7, 0.9), rnd.choice((0, 1, 0, 2)), rnd, tilt=rnd.uniform(-0.3, 0.3), seg=12 if length > 0.06 else 8, full=j >= len(grown))
    for i in range(96):                                                     # a second fringe under the first, so that nothing dark shows between its locks
        az = lerp(-sides, sides, (i % 48 + rnd.random()) / 48); p, nr = H.at(az, line(az) + rnd.uniform(1, 14) if i < 48 else lerp(line(az), crown, rnd.uniform(0.35, 0.95))); first = Vector((p.x * 1.6, -1, -0.2)); first = (first - nr * first.dot(nr)).normalized(); jag = rnd.uniform(-0.003, 0.004)
        path = grow(H, p, nr, first, rnd.uniform(0.002, 0.004), lambda q, s: s > 0.02 and q.z < brow + 0.006 * ramp(abs(H.az(q)), sides * 0.6, sides) + jag, rnd, pull=0.16, wave=wave * 0.6)
        K.ribbon(H, path, width, width * 0.85, rnd.choice((3, 1)), rnd, tilt=rnd.uniform(-0.2, 0.2), seg=5)
    if locks:                                                               # a lock before each ear
        for s_ in (-1, 1):
            for i in range(18):
                u, hi = i / 17, rnd.random(); p, nr = H.at(s_ * (sides - 7 + 20 * u + rnd.uniform(-1, 1)), 30 + 26 * hi - 18 * u)
                if p is None: continue
                first = (DOWN - nr * DOWN.dot(nr)).normalized()
                end = lerp(H.eyes.z - 0.012, H.chin + 0.004, ramp(u, 0.0, 0.55)) + rnd.uniform(-0.005, 0.005)      # shorter towards the fringe
                path = grow(H, p, nr, first, 0.0075 + 0.004 * hi, lambda q, s: q.z < end, rnd, pull=0.2, wave=wave)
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


# ---------------------------------------------------------------- hair that leaves the forehead bare

def edge(H, line, rows, gap=0.0052, deep=4.5, rnd=random, span=(-180, 180)):
    """Places along the line where hair starts, `gap` metres from each other, and as many `rows` behind it, `deep` degrees apart:
    (row, point, normal, az, el)."""
    out = []
    for k in range(rows):
        az, last = span[0] + rnd.uniform(0, 2), None
        while az < span[1]:
            el = line(az) + deep * (k + rnd.uniform(-0.35, 0.35))
            p, n = H.at(az, el)
            if p is not None: out.append((k, p, n, az, el))
            q, _ = H.at(az + 1, el)
            az += gap * rnd.uniform(0.8, 1.2) / max(0.0006, (q - p).length if p is not None and q is not None else 0.0014)
    return out


def along(H, line, rnd, gap=0.0044, aside=0.0014):
    """Places on both sides of a line over the head, given by points in (az, el): (+1 on its right as it runs or -1, point, normal, az, el)."""
    P = [H.at(*q) for q in line]; out = []; C = H.c
    for (p, _), (q, _) in zip(P, P[1:]):
        n = max(1, round((q - p).length / gap))
        for i in range(n):
            for s in (1, -1):
                d = p.lerp(q, (i + rnd.random()) / n) - C; d += d.cross(q - p).normalized() * (-s * aside * rnd.uniform(0.6, 1.5)); d.normalize(); az, el = math.degrees(math.atan2(d.x, -d.y)), math.degrees(math.asin(d.z)); x, nr = H.at(az, el)
                if x is not None: out.append((s, x, nr, az, el))
    return out


def drawn(H, rnd, B, bn, r, line, width=0.0098, wave=0.05, rows=4, deep=4.0, gap=0.0044, low=0.0024, high=0.0058, K=None, spans=((-180, 180),), parting=(), wisps=0.5, pull=0.45, seg=8):
    """Hair drawn from its edge to one place on the head, `B`. What starts at the edge lies on top and runs all the way; the rows
    behind it only fill. Where it starts it begins hair by hair, thin and close to the skin, as it does on a forehead. Places on
    a `parting` begin full."""
    K = K or Locks(); to = lambda q, s: (B + bn * 0.006 - q).normalized(); starts = [(-1, *e[1:]) for e in parting]
    for span in spans: starts += edge(H, line, 1, gap * 0.52, 1.6, rnd, span) + [(k + 1, *e) for k, *e in edge(H, lambda a: line(a) + deep * 0.8, rows - 1, gap, deep, rnd, span)]
    for k, p, nr, az, el in starts:
        first = to(p, 0); first = (first - nr * first.dot(nr)).normalized(); fine = k == 0
        off = lerp(high, low, max(0, k) / max(1, rows - 1)) + 0.0006 * rnd.randrange(4)
        end = lambda q, s, near=max(r * 0.6, off + 0.0065): (q - B).length < near      # a lock is never nearer to a place on the skin than it lies off it
        path = grow(H, p, nr, first, off, end, rnd, pull=pull, wave=wave * rnd.uniform(0.4, 1.3), comb=to, rise=0.050 if fine else 0.016)
        K.ribbon(H, path, width * (rnd.uniform(0.62, 0.95) if fine else rnd.uniform(0.9, 1.25)), width * 0.9, rnd.choice((0, 1, 3, 1)), rnd, tilt=rnd.uniform(-0.16, 0.16), seg=seg, v=(0.0, 0.74), soft=rnd.uniform(0.008, 0.016) if fine else 0.004)
    for span in spans if wisps else ():                                     # single short hairs before the rest
        for _, p, nr, az, el in edge(H, lambda a: line(a) - 1.2, 1, gap * 0.8 / max(0.05, wisps), 2.0, rnd, span):
            first = to(p, 0); first = (first - nr * first.dot(nr)).normalized(); long = rnd.uniform(0.022, 0.050)
            path = grow(H, p, nr, first, rnd.uniform(0.0010, 0.0026), lambda q, s: s > long or (q - B).length < r, rnd, pull=pull * 0.7, wave=0.25, comb=to, rise=0.012)
            K.ribbon(H, path, width * 0.85, width * 0.6, rnd.choice((5, 6, 5)), rnd, tilt=rnd.uniform(-0.2, 0.2), seg=4, soft=0.006)
    return K


def knot(K, H, B, bn, r, out, rnd, turns=0.8):
    coil(K, B + bn * out, bn, r, rnd, turns=turns); return K


def bound(K, c, axis, r, rnd, n=9, width=0.006):
    """A lock wound round where hair is tied."""
    axis = Vector(axis).normalized(); a = axis.cross(Vector((0.3, 0.2, 1)) if abs(axis.z) < 0.9 else Vector((0, 1, 0))).normalized(); b = axis.cross(a)
    for i in range(n):
        f0, h = 6.283 * i / n, rnd.uniform(-0.004, 0.004)
        path = [c + axis * (h + 0.0015 * math.sin(j * 0.5)) + (a * math.cos(f0 + j * 0.28) + b * math.sin(f0 + j * 0.28)) * (r * (1 + 0.06 * math.sin(j * 0.24))) for j in range(13)]
        K.ribbon(None, path, width, width, rnd.choice((0, 1)), rnd, seg=8, mid=c, v=(0.12, 0.66), lift=0.3)


def tail(K, H, B, bn, rnd, length, n=92, r0=0.009, wide=0.021, width=0.0125, wave=0.25, lie=None, rise=0.35, slow=0.055, round_=None):
    """A tail of hair from where it is tied: it springs out, falls, and lies on what is worn; `round_` brings it forward over a
    shoulder: the angle from the front (degrees, the figure's left positive) that its tip comes to."""
    up = Vector((0, 0, 1)); d = (bn * 0.95 + up * rise).normalized(); mid = [B.copy()]; ds = 0.006; s = 0.0
    size = lambda u: lerp(r0, wide, ramp(u, 0, 0.30)) * (1 - 0.62 * ramp(u, 0.55, 1.0))
    while s < length:
        k = 1 - math.exp(-ds / slow * (0.5 + 2.2 * ramp(s, 0, 0.06))); d = (d * (1 - k) + DOWN * k).normalized(); p = mid[-1] + d * ds; s += ds
        q, nr, dist = H.near(p); clear = size(s / length) * 0.9 + 0.004
        if s > 0.02 and dist < clear: p = p + nr * (clear - dist)
        if round_ is not None and lie:                                      # round the neck's axis as it falls
            nk = Vector(lie[1]); k2 = ramp(H.c.z - 0.010 - p.z, 0.0, 0.090); a = math.atan2(p.x - nk.x, -(p.y - nk.y)); goal = math.radians(round_); a = a if a * goal >= 0 else a + math.copysign(6.283, goal); q_ = Vector((p.x - nk.x, p.y - nk.y, 0)).length
            turn_ = (goal - a) * 0.13 * k2; q_ = lerp(q_, 0.062 if p.z > nk.z else 0.050, 0.16 * k2); p = Vector((nk.x + math.sin(a + turn_) * q_, nk.y - math.cos(a + turn_) * q_, p.z))
        mid.append(p)
    if lie: over(mid, *lie, clear=wide * 0.55)
    for _ in range(3): mid[1:-1] = [(a + b * 2 + c) / 4 for a, b, c in zip(mid, mid[1:], mid[2:])]
    m = len(mid); side = Vector((1, 0, 0)); frame = []
    for i in range(m):
        t = (mid[min(m - 1, i + 1)] - mid[max(0, i - 1)]).normalized(); side = (side - t * side.dot(t)).normalized(); frame.append((side.copy(), t.cross(side)))
    at = lambda u: mid[min(m - 1, max(0, round(u * (m - 1))))]
    for i in range(n):
        a0, f = 6.283 * (i * 0.618 % 1), rnd.uniform(0.45, 1.0) ** 0.6; long = rnd.uniform(0.74, 1.0) if f > 0.8 else rnd.uniform(0.86, 1.0); turn, f1 = rnd.uniform(-0.5, 0.5), rnd.uniform(0, 6.28); path = []; e = max(3, int(long * (m - 1)))
        for j in range(e + 1):
            u = j / (m - 1); a = a0 + turn * u; x, y = frame[j]; w = wave * 0.010 * ramp(u, 0.05, 0.4)
            path.append(mid[j] + (x * math.cos(a) * 1.12 + y * math.sin(a) * 0.86) * (size(u) * f) + x * (w * math.sin(u * 9 + f1)) + y * (w * 0.6 * math.sin(u * 7 + f1 * 1.7)))
        if lie: over(path, *lie, clear=0.004 + 0.008 * rnd.random())
        K.ribbon(H, path, width * rnd.uniform(0.9, 1.2), width * 0.62, rnd.choice((0, 1, 0, 2)), rnd, tilt=rnd.uniform(-0.35, 0.35), seg=13, mid=lambda t, k=e: mid[round(t * k)], v=(0.05, 1.0), lift=0.5)
    return K


def plait(K, path, rnd, r0=0.0125, r1=0.0075, beat=0.046, each=7, width=0.0085, tuft=0.045, band=None):
    """Three strands laid over each other along a line of points, each a bundle of locks; below the tie a tuft is left free."""
    L = [0.0]
    for a, b in zip(path, path[1:]): L.append(L[-1] + (b - a).length)
    M = int(L[-1] / 0.0045); P = []
    for i in range(M + 1):
        s = L[-1] * i / M; k = min(len(path) - 2, max(j for j in range(len(L)) if L[j] <= s + 1e-9)); P.append(path[k].lerp(path[k + 1], (s - L[k]) / max(1e-9, L[k + 1] - L[k])))
    flat = []; side = None                                                  # which way is across, and which out of the body
    for i in range(M + 1):
        t = (P[min(M, i + 1)] - P[max(0, i - 1)]).normalized(); o = band(P[i]) if band else Vector((0, -1, 0)); o = (o - t * o.dot(t)).normalized(); flat.append((t.cross(o), o))
    for s in range(3):
        mid = []
        for i in range(M + 1):
            u = i / M; r = lerp(r0, r1, u); f = 6.283 * (L[-1] * u / beat + s / 3); x, o = flat[i]
            mid.append(P[i] + x * (r * 0.92 * math.sin(f)) + o * (r * 0.50 * math.sin(2 * f)))
        for j in range(each):
            a0 = 6.283 * (j + rnd.uniform(-0.25, 0.25)) / each; way = []
            for i in range(M + 1):
                u = i / M; r = lerp(r0, r1, u) * 0.66; f = 6.283 * (L[-1] * u / beat + s / 3); x, o = flat[i]; t = (mid[min(M, i + 1)] - mid[max(0, i - 1)]).normalized(); y = t.cross(o).normalized(); z = y.cross(t); a = a0 + 0.9 * u
                way.append(mid[i] + (y * math.cos(a) + z * math.sin(a)) * r)
            K.ribbon(None, way, width * 1.1, width * 0.8, rnd.choice((0, 1, 3)), rnd, tilt=0.0, seg=max(10, M * 2 // 3), mid=lambda t, m=mid: m[round(t * M)], v=(0.10, 0.70), lift=0.35)
    c, t = P[-1], (P[-1] - P[-3]).normalized(); x, o = flat[-1]
    for i in range(20):                                                     # the tuft
        a, f, l = 6.283 * i / 20, rnd.uniform(0.3, 1.0), tuft * rnd.uniform(0.7, 1.0)
        way = [c - t * 0.004 + t * (l * u) + (x * math.cos(a) + o * math.sin(a)) * (r1 * f * (0.75 + 0.75 * math.sin(math.pi * min(1, u * 0.8)))) for u in (0, 0.2, 0.4, 0.6, 0.8, 1.0)]
        K.ribbon(None, way, width, width * 0.6, rnd.choice((0, 1, 2)), rnd, tilt=rnd.uniform(-0.3, 0.3), seg=5, mid=lambda u_, c=c, t=t, l=l: c + t * (l * u_ - 0.002), v=(0.2, 1.0), lift=0.4)
    return c, t


def front(K, H, rnd, line, brow, sides=46, crown=66, width=0.0115, full=0.010, wave=0.10, gap=0.0054, rows=5, airy=0.0):
    """A fringe down to the brows, laid from the crown forward. An `airy` one (0 to 1) is uneven, falls into thin locks and is longer at its sides."""
    top = lambda a: crown - 16 * abs(a / sides) ** 2; low = lambda a: brow + (0.006 - 0.040 * airy) * ramp(abs(a), sides * 0.55, sides) + 0.003 * airy
    starts = [(0, *e[1:]) for e in edge(H, lambda a: top(a) + 0.5, 2, gap * 0.8, 2.2, rnd, (-sides, sides))] + edge(H, lambda a: top(a) - 7.0, rows, gap * (1 + 0.5 * airy), -(crown - 46) / rows, rnd, (-sides, sides))
    for k, p, nr, az, el in starts:
        if el < line(az) + 0.5: continue
        first = Vector((p.x * (1.6 + 0.8 * airy), -1, -0.2)); first = (first - nr * first.dot(nr)).normalized(); u = (el - line(az)) / max(1, crown - line(az)); jag = rnd.uniform(-0.003, 0.003) * (1 + 1.6 * airy) + (rnd.choice((0, 0, 0.010)) * airy)
        path = grow(H, p, nr, first, lerp(0.0028, full, u) + rnd.uniform(-0.0004, 0.0004), lambda q, s: s > 0.02 and q.z < low(H.az(q)) + jag, rnd, pull=0.16, wave=wave * (1 + airy))
        K.ribbon(H, path, width * rnd.uniform(0.9, 1.2), width * rnd.uniform(0.75, 0.95) * (1 - 0.35 * airy), rnd.choice((3, 3, 3, 1) if rnd.random() > airy else (1, 0, 2, 1)), rnd, tilt=rnd.uniform(-0.28, 0.28), seg=8, soft=0.005)
    return K


def man(az, high=1.0, temples=5.0, burns=-9.0):
    """A man's hairline: higher at the temples, and down before the ears."""
    a = abs(az)
    pts = [(0, 42 + high), (16, 43 + high), (32, 42 + high + temples * 0.5), (44, 33 + high + temples), (54, 20 + temples), (64, 8), (72, burns), (79, burns - 2), (86, -1), (97, 5), (112, -12), (140, -31), (180, -35)]
    for (a0, e0), (a1, e1) in zip(pts, pts[1:]):
        if a <= a1: return lerp(e0, e1, (a - a0) / (a1 - a0))
    return pts[-1][1]


def parted(H, rnd, line=man, at=27, whorl=(166, 60), top=0.084, side=0.034, nape=0.018, n=600, width=0.0105, full=0.010, wave=0.14, quiff=0.007):
    """Short hair with a parting on the figure's left: over the top to the other side, down and back everywhere else. What starts at
    the parting lies highest; in front it stands up a little before it goes over."""
    K = Locks(); W, _ = H.at(*whorl); F, _ = H.at(at, line(at)); a, b = math.radians(at), math.radians(whorl[0])
    def part(y):                                                            # how far to the left the parting is at a depth
        u = min(1, max(0, (y - F.y) / (W.y - F.y))); return lerp(F.x, W.x, u) - 0.004 * math.sin(math.pi * u)
    def way(q, s, left, back):
        if back: return (DOWN + (q - W) * 4.0).normalized()
        g = ramp(-q.x / H.wide, 0.35, 0.96)
        if left: return Vector((0.30, 0.50, -0.85)).normalized()
        return Vector((-1.0 + 0.75 * g, 0.30 + 0.25 * g, -0.95 * g)).normalized()
    starts = [(None, p, nr, az, el) for p, nr, az, el in roots(H, n, rnd, line)] + edge(H, line, 2, 0.0050, 3.5, rnd)
    for i in range(46):                                                     # along the parting, on both sides of it
        u = (i + rnd.random()) / 46; y = lerp(F.y + 0.003, W.y, u)
        for s_ in (-1, -1, 1):
            hit = H.tree.ray_cast(Vector((part(y) + s_ * rnd.uniform(0.0012, 0.0030), y, H.top + 0.1)), DOWN)
            if hit[0] is not None: nr = hit[1] if hit[1].z > 0 else -hit[1]; starts.append((-1, hit[0], nr, H.az(hit[0]), 80.0))
    for k, p, nr, az, el in starts:
        back = p.y > W.y - 0.004 or (abs(az) > 128 and el < 40); left = not back and p.x > part(p.y) and k != -1 or k == -1 and p.x > part(p.y); up = min(1.0, max(0.0, (el - line(az)) / (80 - line(az)))); over_ = not back and not left and p.x > -0.80 * H.wide
        fore = 1 - ramp(p.y, F.y - 0.012, F.y + 0.055); long = top * lerp(0.80, 1.0, fore) if over_ else lerp(nape if back else side * 0.55, side * (1.25 if back else 1.0), up); long *= rnd.uniform(0.82, 1.08) * (0.55 if 96 < abs(az) and el < line(az) + 9 else 1)
        d = max(0.0, part(p.y) - p.x); off = (0.0052 + full * max(0.0, 1 - d / 0.105) + quiff * fore * (1 - 0.5 * min(1, d / 0.10)) if over_ else 0.0030 + 0.0055 * up) + 0.0007 * rnd.randrange(3)
        first = way(p, 0, left, back); first = (first - nr * first.dot(nr)).normalized(); first = (first + nr * (0.75 if over_ and (fore > 0.5 or k == -1) else 0.25)).normalized()
        path = grow(H, p, nr, first, off, lambda q, s: s > long, rnd, pull=0.20, wave=wave, comb=lambda q, s: way(q, s, left, back), rise=0.012 if over_ else 0.016, ds=0.0055, cling=0.16 if over_ else 0.5)
        K.ribbon(H, path, width * rnd.uniform(0.85, 1.2), width * rnd.uniform(0.6, 0.85), rnd.choice((0, 1, 2, 1) if over_ else (1, 1, 0, 2)), rnd, tilt=rnd.uniform(-0.28, 0.28), seg=9 if over_ else 6, v=(0.0, 1.0), soft=0.003 if k == -1 else 0.006)
    up_ = H.at(*whorl)[1]
    for i in range(30):                                                     # the whorl, from which they all run away
        f = 6.283 * (i + rnd.random()) / 30; first = Vector((math.cos(f), math.sin(f), 0.0)); first = (first - up_ * first.dot(up_)).normalized(); p, nr, _ = H.near(W + first * rnd.uniform(0.0, 0.006)); l = rnd.uniform(0.040, 0.060)
        K.ribbon(H, grow(H, p, nr, first, 0.0085 + 0.0007 * rnd.randrange(4), lambda q, s: s > l, rnd, pull=0.14, wave=wave, rise=0.010, cling=0.3), width * 1.15, width * 0.8, rnd.choice((0, 1, 2)), rnd, tilt=rnd.uniform(-0.2, 0.2), seg=7, soft=0.003)
    for _, p, nr, az, el in edge(H, lambda a_: line(a_) - 1.8, 1, 0.0085, 2.0, rnd):
        back, left = abs(az) > 128, az > at; first = way(p, 0, left, back); first = (first - nr * first.dot(nr) + nr * 0.2).normalized(); long = rnd.uniform(0.014, 0.030) * (0.5 if abs(az) > 88 else 1)
        path = grow(H, p, nr, first, 0.0022, lambda q, s: s > long, rnd, pull=0.2, wave=0.3, comb=lambda q, s: way(q, s, left, back), rise=0.014, cling=0.5)
        K.ribbon(H, path, width * 0.8, width * 0.5, rnd.choice((5, 6)), rnd, seg=4, full=False)
    return K


def cropped(H, rnd, line=man, n=900, long=0.0085, width=0.0062, full=0.0024, below=None):
    """Hair cut close to the head all over: short tufts that lie down and back."""
    K = Locks(); W, _ = H.at(170, 60)
    for p, nr, az, el in roots(H, n, rnd, line):
        if below is not None and el > below: continue
        first = ((p - W).normalized() * 0.5 + DOWN * 0.7 + Vector((0, 0.5, 0)) * (abs(az) < 120)); first = (first - nr * first.dot(nr) + nr * 0.35).normalized(); l = long * rnd.uniform(0.7, 1.2); up = ramp(el - line(az), 0, 40)
        path = grow(H, p, nr, first, full * (0.45 + 0.55 * up), lambda q, s: s > l, rnd, pull=0.15, wave=0.5, rise=0.008, ds=0.003, cling=0.5)
        K.ribbon(H, path, width, width * 0.7, rnd.choice((4, 2, 1)), rnd, tilt=rnd.uniform(-0.4, 0.4), seg=2, full=False, v=(0.25, 1.0))
    return K


def buzzed(H, rnd, line=man, n=1500, long=0.0068, width=0.0080, full=0.0011):
    """Hair cut close to the head all over: the ends of single hairs over a head that is painted dark."""
    K = Locks(); W, _ = H.at(170, 60)
    for p, nr, az, el in roots(H, n, rnd, lambda a: line(a) + 2):
        first = ((p - W).normalized() * 0.5 + DOWN * 0.7 + Vector((0, 0.5, 0)) * (abs(az) < 120)); first = (first - nr * first.dot(nr) + nr * 0.45).normalized(); l = long * rnd.uniform(0.75, 1.2); up = ramp(el - line(az), 0, 20); t = rnd.uniform(0.60, 0.70)
        path = grow(H, p - nr * 0.0006, nr, first, full * (0.4 + 0.6 * up) + 0.0006, lambda q, s: s > max(l, 0.0083), rnd, pull=0.15, wave=0.5, rise=0.008, ds=0.003, cling=0.5)
        K.ribbon(H, path, width, width * 0.9, rnd.choice((4, 1, 0, 4)), rnd, tilt=rnd.uniform(-0.3, 0.3), seg=2, full=False, v=(t, 0.97), lift=0.85)
    return K


def plaited(H, rnd, line=hairline, sides=44, crown=64, width=0.0110, lie=None, foot=(112, -24), long=0.245, r0=0.0128, r1=0.0076, fringe=0.010, airy=0.7, wave=0.06):
    """Two plaits over the shoulders: a parting from the crown down to the nape, everything drawn down to behind the ears, a fringe."""
    K = Locks(); brow = H.eyes.z + 0.021 + fringe; B = {s: H.at(foot[0] * s, foot[1]) for s in (1, -1)}
    top = lambda a: crown - 16 * abs(a / sides) ** 2; arc = [(a, top(a)) for a in np.linspace(-sides, sides, 20)]; starts = []
    # where the fringe begins the rest begins too, and from there a parting runs over the head and down to the nape
    for s in (-1, 1): starts += [(0, *e[1:]) for e in along(H, [(s * sides, line(sides) + 1), (s * sides, top(sides))] if s > 0 else [(s * sides, top(sides)), (s * sides, line(sides) + 1)], rnd, 0.0034) if abs(e[3]) > sides]
    for far in (0.0, 0.003): starts += [(0, *e[1:]) for e in along(H, arc, rnd, 0.0036, 0.0014 + far) if e[0] < 0]
    mid = [(0.01, e) for e in np.arange(crown, 89, 6)] + [(179.99, e) for e in np.arange(88, line(180) - 1, -6)]
    for k in (0, 1): starts += [(k, *e[1:]) for e in along(H, mid, rnd, 0.0034, 0.0012 + 0.0016 * k)]
    for s in (-1, 1): starts += [(k, p, nr, az, el) for k, p, nr, az, el in edge(H, line, 3, 0.0052, 4.0, rnd, (sides + 2, 176) if s > 0 else (-176, -sides - 2))]
    for k, p, nr, az, el in starts:
        b, bn = B[1 if az > 0 else -1]; to = lambda q, s_, b=b, bn=bn: (b + bn * 0.006 - q).normalized(); first = to(p, 0); first = (first - nr * first.dot(nr)).normalized(); far = (b - p).length
        off = 0.0026 + 0.0060 * min(1, far / 0.17) * (1 if k == 0 else 0.55) + 0.0006 * rnd.randrange(4)
        path = grow(H, p, nr, first, off, lambda q, s_: (q - b).length < off + 0.0065, rnd, pull=0.42, wave=wave, comb=to, rise=0.014)
        K.ribbon(H, path, width * rnd.uniform(1.0, 1.35), width * 0.85, rnd.choice((0, 1, 3, 1)), rnd, tilt=rnd.uniform(-0.15, 0.15), seg=9, v=(0.0, 0.74), soft=0.004)
    for s in (-1, 1):
        for _, p, nr, az, el in edge(H, lambda a: line(a) - 1.5, 1, 0.009, 2.0, rnd, (sides + 2, 176) if s > 0 else (-176, -sides - 2)):
            b, bn = B[s]; to = lambda q, s_, b=b: (b - q).normalized(); first = to(p, 0); first = (first - nr * first.dot(nr)).normalized(); l = rnd.uniform(0.02, 0.045)
            K.ribbon(H, grow(H, p, nr, first, 0.002, lambda q, s_: s_ > l, rnd, pull=0.3, wave=0.3, comb=to, rise=0.012), width * 0.8, width * 0.5, rnd.choice((5, 6)), rnd, seg=4, full=False)
    front(K, H, rnd, line, brow, sides, crown, width, airy=airy)
    tree, neck = lie if lie else (None, Vector((0, H.c.y, H.chin - 0.06))); neck = Vector(neck)
    for s in (-1, 1):
        b, bn = B[s]; c0 = b + bn * 0.004; r = Vector((c0.x - neck.x, c0.y - neck.y, 0)); a0 = math.degrees(math.atan2(r.x * s, -r.y)); way = []
        for i in range(34):
            u = i / 33; a = math.radians(lerp(a0, 40, ramp(u, 0.04, 0.52))); q = lerp(r.length, 0.050, ramp(u, 0.12, 0.50)); way.append(Vector((neck.x + s * math.sin(a) * q, neck.y - math.cos(a) * q, c0.z - long * u)))
        if tree: over(way, tree, neck, r0 * 0.55 + 0.002)
        for _ in range(6): way[1:-1] = [(x + y * 2 + z) / 4 for x, y, z in zip(way, way[1:], way[2:])]
        end, t = plait(K, way, rnd, r0, r1, band=lambda p: Vector((p.x - neck.x, p.y - neck.y, 0)).normalized()); K.ties = getattr(K, 'ties', []) + [(end, t, r1)]
    return K


def swept(K, H, rnd, line, part, back, width=0.0115, full=0.013, wave=0.10, long=0.185):
    """A long fringe from a parting on the figure's left, over the forehead and back along the other temple to behind the ear. `part` is the
    parting and `back` the line behind which hair is drawn back, as points in (az, el). What the rest must start from: those two lines."""
    eye = H.eyes.z; x0 = H.at(*part[0])[0].x; behind = lambda a: float(np.interp(a, [q[0] for q in back], [q[1] for q in back]))
    def way(q, s):
        g = ramp(-q.x / H.wide, 0.25, 0.92); return Vector((-1.0 + 0.85 * g, -0.10 + 0.95 * g, -0.42 - 0.20 * g)).normalized()
    P, E = along(H, part, rnd, 0.0032), along(H, back, rnd, 0.0040); starts = [(0, *e[1:]) for _ in (0, 1) for e in along(H, part, rnd, 0.0032) if e[0] < 0] + [(2, *e[1:]) for e in E if e[0] > 0]
    starts += [(1, *e[1:]) for e in edge(H, line, 2, 0.0036, 2.0, rnd, (back[0][0], part[0][0] - 1))] + [(3, *e[1:]) for e in edge(H, lambda a: line(a) + 6, 4, 0.0060, 5.0, rnd, (back[0][0], part[0][0] - 2)) if e[4] < behind(e[3])]
    for k, p, nr, az, el in starts:
        d = max(0.0, x0 - p.x); first = way(p, 0); first = (first - nr * first.dot(nr)).normalized(); first = (first + nr * (0.7 if k == 0 else 0.25)).normalized(); l = max(0.045, long * rnd.uniform(0.84, 1.0) - d * 0.9)
        path = grow(H, p, nr, first, lerp(full, 0.0045, ramp(d, 0.0, 0.085)) + 0.0006 * rnd.randrange(4), lambda q, s: s > l, rnd, pull=0.20, wave=wave, comb=way, rise=0.018 if k else 0.012, cling=0.05)
        K.ribbon(H, path, width * rnd.uniform(0.9, 1.2), width * 0.8, rnd.choice((0, 1, 1, 2)), rnd, tilt=rnd.uniform(-0.2, 0.2), seg=11, soft=0.010 if k == 1 else 0.004, v=(0.0, 0.95))
    return [e for e in P if e[0] > 0] + [e for e in E if e[0] < 0]


# ---------------------------------------------------------------- hair for everyone else

def round_neck(path, neck, goal, top, by=0.09):
    """Hanging hair goes round the neck as it falls, to the angle `goal` (radians from the front, the figure's left positive)."""
    for k, p in enumerate(path):
        u = ramp(top - p.z, 0.0, by)
        if u <= 0: continue
        x, y = p.x - neck.x, p.y - neck.y; r = math.hypot(x, y); a = math.atan2(x, -y); a = a if a * goal >= 0 else a + math.copysign(6.283, goal); a = lerp(a, goal, u); path[k] = Vector((neck.x + math.sin(a) * r, neck.y - math.cos(a) * r, p.z))


def flowing(H, rnd, line, part, low, wave=0.10, lie=None, width=0.0118, full=0.0105, n=190, seg=13, curl=0.0, sweep=0.30, front_=0.018, open_=0.0, puff=0.0, waves=None):
    """Hair that falls from a parting to both sides and down to the height `low`; what reaches the shoulders lies on them, in front and
    behind. The foremost locks go along the hairline and hang before the temples, so that no root shows there; `open_` draws them back
    from the face by so many metres. `waves` (how far, how long) go through all of it: neighbours swing together. `part` is where the parting begins (degrees from the middle, the figure's left positive)."""
    K = Locks(); W = (172, 64); P = [(part, line(part) - 0.5), (part, 52), (part * 0.95, 64), (part * 0.8 + 0.01, 76), (part * 0.5 + 179.9 * (abs(part) < 1), 87), W]; seam = along(H, P, rnd, 0.0030); w, _ = H.at(*W); neck = Vector(lie[1]) if lie else Vector((0, H.c.y, H.chin - 0.06))
    F = [H.at(*q)[0] for q in P]; ys = [q.y for q in F]; xs = [q.x for q in F]; order = sorted(range(len(F)), key=lambda i: ys[i]); at = lambda y: float(np.interp(y, [ys[i] for i in order], [xs[i] for i in order]))
    # where the foremost locks run: a little before the hairline, down past the temple to the cheekbone
    edge_ = {}
    for s in (1, -1):
        q = [(part * 1.0, line(part) - 1)] + [(s * a_, line(s * a_) - d) for a_, d in ((30, 2.0), (40, 3.0), (50, 4.5), (58, 6.0), (65, 7.0), (71, 8.0))]; pts = [H.at(*c) for c in q if c[0] * s > part * s - 1]; edge_[s] = [p_ + nr_ * 0.006 for p_, nr_ in pts]
    def way(q, side):
        g = ramp(q.x * side / H.wide, 0.45, 0.98); behind = ramp(q.y, H.c.y - 0.005, H.c.y + 0.055)
        a = Vector((side * (1.0 - 0.95 * g), sweep * (1 - g) + 0.10 * g, -0.40 - 0.80 * g)); b = Vector((side * 0.25 * (1 - g), 0.45 * ramp(q.z, H.eyes.z + 0.03, H.top), -1.0)); a = a.lerp(b, behind).normalized(); E = edge_[side]
        if q.z > E[-1].z and q.y < H.c.y:
            i = min(range(len(E)), key=lambda j: (E[j] - q).length_squared); d = (E[i] - q).length; k = 1 - ramp(d, 0.006, 0.040)
            if k > 0: t = E[min(i + 1, len(E) - 1)] - E[max(i - 1, 0)]; a = a.lerp((t.normalized() + (E[i] - q) * (18 * ramp(d, 0.002, 0.012))).normalized(), k).normalized()
        return a
    starts = [(0, -s, *e) for s, *e in seam] + [(1, 1 if p.x > at(p.y) else -1, p, nr, az, el) for p, nr, az, el in roots(H, n, rnd, lambda a: line(a) + 7)]
    starts += [(2 + k, 1 if p.x > at(p.y) else -1, p, nr, az, el) for k, p, nr, az, el in edge(H, line, 2, 0.0056, 4.5, rnd, ((-180, -60)))] + [(2 + k, 1, p, nr, az, el) for k, p, nr, az, el in edge(H, line, 2, 0.0056, 4.5, rnd, ((60, 180)))]
    up_ = H.at(*W)[1]
    for i in range(26):                                                     # the whorl at the foot of the parting
        f = 6.283 * (i + rnd.random()) / 26; d = Vector((math.cos(f), math.sin(f), 0.0)); d = (d - up_ * d.dot(up_)).normalized(); p, nr, _ = H.near(w + d * rnd.uniform(0.0, 0.006)); starts.append((0, 1 if d.x > 0 else -1, p, nr, 180.0, 88.0))
    for k, side, p, nr, az, el in starts:
        first = way(p, side); first = (first - nr * first.dot(nr)).normalized(); up = ramp(el - line(az), 0, 26); rank = min(1, max(0, (el - line(az)) / (86 - line(az)))) if k else 0.30 + 0.70 * up; first = (first + nr * ((0.22 + 0.34 * up) if k == 0 else 0.22)).normalized()
        off = lerp(0.0036, full, rank ** 0.8) + 0.0007 * rnd.randrange(3); jag = rnd.uniform(-0.010, 0.010) if lie else rnd.uniform(-0.004, 0.004); fore = ramp(H.c.y - 0.015 - p.y, -0.01, 0.04); cut = low + front_ * fore + jag
        path = grow(H, p, nr, first, off, lambda q, s: s > 0.03 and q.z < cut, rnd, pull=0.20, wave=wave, comb=lambda q, s: way(q, side), rise=0.014 if k == 0 else 0.022, curl=curl)
        if puff or open_:                                                   # fuller below the cheekbones, and drawn back from the face
            for i, q in enumerate(path):
                u = ramp(H.eyes.z - q.z, -0.01, 0.07); d = Vector((q.x, q.y - H.c.y, 0)); r = d.length or 1; path[i] = q + d / r * (puff * u) + Vector((0, open_ * u * ramp(H.c.y - q.y, 0, 0.05), 0))
        if waves:
            far, long_ = waves; az0 = math.atan2(p.x, H.c.y - p.y); f = 1.9 * math.sin(az0 * 2.0 + side) + 0.9 * math.sin(az0 * 5.0) + rnd.gauss(0, 0.30)
            for i, q in enumerate(path):
                u = ramp(H.top - q.z, 0.022, 0.085); d = Vector((q.x, q.y - H.c.y, 0)); d = d.normalized() if d.length > 1e-4 else Vector((0, -1, 0)); t = Vector((-d.y, d.x, 0)); c = 6.283 * q.z / long_ + f; path[i] = q + t * (far * u * math.sin(c)) + d * (far * u * (0.75 + 0.60 * math.sin(c + 1.3)))
        if lie:
            q = path[min(len(path) - 1, next((i for i, x in enumerate(path) if x.z < H.chin + 0.01), len(path) - 1))]; a = math.degrees(math.atan2((q.x - neck.x) * side, -(q.y - neck.y))); goal = 34 + (a - 34) * 0.45 if a < 92 else 128 + (a - 92) * 0.55
            round_neck(path, neck, math.radians(goal + rnd.uniform(-7, 7)) * side, H.chin + 0.012); over(path, *lie, clear=0.005 + rnd.uniform(0, 0.008))
        K.ribbon(H, path, width * rnd.uniform(0.95, 1.3), width * rnd.uniform(0.66, 0.9), rnd.choice((0, 1, 0, 2)), rnd, tilt=rnd.uniform(-0.25, 0.25), seg=seg, soft=0.003 if k == 0 else 0.007, lift=0.55, early=1.45 if lie else 1.0)
    return K


def slicked(H, rnd, line, top=0.125, side=0.070, width=0.0104, full=0.0070, n=430, wave=0.05):
    """Combed straight back from the forehead, close to the head, down to the nape."""
    K = Locks()
    def way(q, s):
        g = ramp(q.y, H.c.y + 0.030, H.back - 0.004); low = ramp(H.eyes.z + 0.045 - q.z, 0, 0.05); return Vector((q.x * (-1.5 if q.y > H.c.y else 0.6), 1.0 - 0.95 * g, (0.30 if q.y < H.c.y - 0.05 else 0.0) * (1 - low) - 0.10 - 1.1 * g - 0.10 * low)).normalized()
    starts = [(0, *e[1:]) for e in edge(H, line, 1, 0.0030, 1.5, rnd)] + [(1 + k, *e) for k, *e in edge(H, lambda a: line(a) + 4, 2, 0.0052, 4.0, rnd)] + [(3, *e) for e in roots(H, n, rnd, lambda a: line(a) + 10)]
    for k, p, nr, az, el in starts:
        first = way(p, 0); first = (first - nr * first.dot(nr)).normalized(); up = ramp(el, 15, 50); long = lerp(side, top, up) * rnd.uniform(0.85, 1.05) * (0.45 if abs(az) > 130 and el < line(az) + 14 else 1); off = lerp(full, 0.0030, 0 if k == 0 else 0.35 + 0.2 * k) + 0.0006 * rnd.randrange(3)
        first = (first + nr * (0.45 if k == 0 and abs(az) < 50 else 0.1)).normalized(); path = grow(H, p, nr, first, off, lambda q, s: s > long or q.z < H.chin + 0.012, rnd, pull=0.24, wave=wave, comb=way, rise=0.030 if k == 0 else 0.016, cling=0.35, ds=0.006)
        K.ribbon(H, path, width * rnd.uniform(0.85, 1.2), width * rnd.uniform(0.7, 0.95), rnd.choice((0, 1, 3, 1)), rnd, tilt=rnd.uniform(-0.16, 0.16), seg=9, soft=rnd.uniform(0.006, 0.013) if k == 0 else 0.004)
    return K


def tuft(K, p, out, size, cell, rnd, turn=None, lean=0.0, bulge=0.16, soft=0.25, tall=1.0):
    """A small picture of hair that lies across `out` (or `lean`s out of it), a little domed. `cell`: column, top and foot on the sheet for
    curls, whose columns are counted on from those of the first sheet."""
    a = out.cross(Vector((0.3, 0.2, 0.9))).normalized(); b = out.cross(a); f = rnd.uniform(0, 6.283) if turn is None else turn; d = a * math.cos(f) + b * math.sin(f); side = d.cross(out).normalized(); d = (d * math.cos(lean) + out * math.sin(lean)).normalized(); nr = side.cross(d).normalized(); nr = nr if nr.dot(out) >= 0 else -nr
    face = (out * (1 - soft) + nr * soft).normalized(); col, v0, v1 = cell; base, ident, flip = len(K.p), rnd.random(), rnd.choice((1, -1)); K.strips.append((base, 3))
    for i, t in enumerate((0.0, 0.5, 1.0)):
        for s in (-1, 1): K.p.append(p + d * ((t - 0.5) * size * tall) + side * (s * size * 0.5) + nr * (size * bulge * (1 if i == 1 else -0.35))); K.n.append((face + side * (0.45 * s) + d * (t - 0.5) * 0.9).normalized()); K.uv.append((1 + (col + 0.5 + 0.48 * s * flip) / 4, lerp(v0, v1, t))); K.t.append(0.5); K.id.append(ident)
    for i in range(2): c = base + i * 2; K.f += [(c, c + 1, c + 3), (c, c + 3, c + 2)]


CLOSE = [(c, r / 8 + 0.003, (r + 1) / 8 - 0.003) for c in range(4) for r in (0, 1)]
LOOSE = [(c, r / 8 + 0.003, (r + 1) / 8 - 0.003) for c in range(4) for r in range(2, 8)]


def curls(H, rnd, line, n=560, long=0.034, r=0.0066, width=0.0058, whorl=(170, 60), big=1.0):
    """Short curls all over the head, fuller on top than at the sides: single locks that wind about their own way out of the head and
    droop, over a close dark layer of tufts."""
    K = Locks(); W, _ = H.at(*whorl); ao = []
    for p, nr, az, el in roots(H, 460, rnd, lambda a: line(a) + 1.5):
        k = ramp(el - line(az), 0, 16); tuft(K, p + nr * lerp(0.002, 0.010 * big, k), nr, lerp(0.013, 0.028, k), rnd.choice(CLOSE), rnd)
    ao += [0.40] * len(K.p); places = [(0, *e[1:]) for e in edge(H, line, 1, 0.0062, 2.0, rnd)] + [(1, *e) for e in roots(H, n, rnd, lambda a: line(a) + 3, 0.8)]
    for k, p, nr, az, el in places:
        up = min(1, max(0, (el - line(az)) / (70 - line(az)))); back = p - W; back = back - nr * back.dot(nr); back = back.normalized() if back.length > 1e-4 else nr
        d = (nr * (0.55 + 0.45 * up) + back * 0.6 + DOWN * 0.3 * (1 - up) + Vector([rnd.uniform(-1, 1) for _ in range(3)]) * 0.35).normalized(); b = big * lerp(0.62, 1.0, up) * rnd.uniform(0.78, 1.2) * (0.72 if k == 0 else 1); R = r * (0.62 + 0.38 * b); m = 22; q = p + nr * 0.0015; way, mid = [], []
        a = d.cross(Vector((0.31, 0.17, 0.93))).normalized(); f0 = rnd.uniform(0, 6.283); hand = rnd.choice((1, -1)); turns = rnd.uniform(1.3, 2.1)
        for j in range(m + 1):
            u = j / m; a = (a - d * a.dot(d)).normalized(); c = d.cross(a); f = f0 + hand * 6.283 * turns * u; w = R * (0.20 + 0.80 * ramp(u, 0, 0.22)) * (1 - 0.30 * ramp(u, 0.7, 1)); x = q + (a * math.cos(f) + c * math.sin(f)) * w; s, sn, far = H.near(x); x = x + sn * max(0, 0.0025 - far); way.append(x); mid.append(q.copy()); d = (d + DOWN * (0.045 * (1.3 - up)) - sn * 0.03).normalized(); q = q + d * (long * b / m)
        base = len(K.p); K.ribbon(H, way, width * rnd.uniform(0.85, 1.2), width * 0.75, rnd.choice((0, 1, 2, 3)), rnd, tilt=0.0, seg=11, mid=lambda t: mid[round(t * m)], v=(0.10, 1.0), lift=0.2)
        for i in range(base, len(K.p)): s, sn, far = H.near(K.p[i]); K.n[i] = (K.n[i] * 0.55 + sn * 0.62).normalized(); ao.append(lerp(0.42, 1.0, ramp(far, 0.004, 0.020 * b)) * (0.82 + 0.18 * up))
    K.ao = np.array(ao); return K


def afro(H, rnd, line, deep=0.052, n=1250):
    """A round cloud of tight coils: tufts in layers, dark within and light without, and some that stand out of it."""
    K = Locks(); ao = []; full = lambda az, el: deep * (1 - (1 - ramp(el - line(az), -2, 26 if abs(az) < 60 else 20)) ** 2.2) * (1 + 0.08 * ramp(el, 30, 80)) * (1 - 0.18 * ramp(abs(az), 120, 180) * (1 - ramp(el, 0, 40)))
    def places(n, low=-0.5):
        k = 0; g = math.pi * (3 - math.sqrt(5)); total = 2 * n
        for i in range(total):                                              # even over a ball, then shaken
            z = 1 - (i + 0.5) * (1 - low) / total; az = math.degrees((i * g) % 6.283) - 180 + rnd.uniform(-3, 3); el = math.degrees(math.asin(max(-1, min(1, z)))) + rnd.uniform(-2, 2)
            if el > line(az) - 1 and i % 2 == 0: yield az, el
    def put(az, el, k, size, cells, light, **how):
        p, nr = H.at(az, el)
        if p is None: return
        d = (p - H.c).normalized(); f = full(az, el); size *= 0.40 + 0.60 * ramp(f, 0.004, 0.030); q = p + d * (0.0015 + f * k); out = (d + nr * 0.5 + Vector([rnd.uniform(-1, 1) for _ in range(3)]) * 0.30).normalized(); b = len(K.p); tuft(K, q, out, size, rnd.choice(cells), rnd, **how); ao.extend([light * (0.80 + 0.20 * ramp(el, -5, 40))] * (len(K.p) - b))
    for az, el in places(620): put(az, el, 0.60, 0.034, CLOSE, 0.34)
    for az, el in places(n): put(az, el, rnd.uniform(0.74, 0.96), rnd.uniform(0.019, 0.027), LOOSE, 0.78, lean=rnd.uniform(-0.5, 0.5))
    for az, el in places(n // 2): put(az, el, rnd.uniform(0.94, 1.06), rnd.uniform(0.014, 0.021), LOOSE, 1.0, lean=rnd.uniform(-1.2, 1.2))
    for _, p, nr, az, el in edge(H, lambda a: line(a) - 0.3, 2, 0.0050, 3.0, rnd): b = len(K.p); tuft(K, p + nr * 0.0015, (nr + Vector([rnd.uniform(-1, 1) for _ in range(3)]) * 0.25).normalized(), rnd.uniform(0.008, 0.012), rnd.choice(LOOSE), rnd); ao.extend([0.8] * (len(K.p) - b))
    K.ao = np.array(ao); return K


STYLES = ('short-left', 'sidepart-left', 'sidepart-centre', 'slicked', 'buzz', 'curly', 'afro', 'wavy-left', 'wavy-centre', 'bob-left', 'bob-centre', 'long-left', 'long-centre', 'ponytail-left', 'ponytail-centre', 'braids', 'bun', 'topknot')


def style(name, H, rnd, she, lie):
    """One of the styles that a player can choose, for a woman's or a man's hairline. Those parted on the left are mirrored by the game for the right."""
    line = hairline if she else man; kind, _, side = name.partition('-'); at = 0.0 if side == 'centre' else 24.0
    if kind == 'short': return parted(H, rnd, line, at=30, top=0.092, side=0.050, nape=0.026, quiff=0.004, full=0.012, n=520) if she else parted(H, rnd, line, at=34, top=0.050, side=0.021, nape=0.013, n=620, width=0.0092, full=0.0085, wave=0.30, quiff=0.009)
    if kind == 'sidepart': return parted(H, rnd, line, top=0.088 if she else 0.080, side=0.040 if she else 0.030, n=520) if side == 'left' else flowing(H, rnd, line, 0.0, H.eyes.z - 0.030, 0.16, width=0.0112, full=0.0125, seg=9, sweep=0.55, front_=-0.004)
    if kind == 'slicked': return slicked(H, rnd, line)
    if kind == 'buzz': return buzzed(H, rnd, line)
    if kind == 'curly': return curls(H, rnd, line, big=1.15 if she else 0.95)
    if kind == 'afro': return afro(H, rnd, line)
    if kind == 'wavy': return flowing(H, rnd, line, at, H.chin - 0.085, 0.12, lie, seg=18, full=0.0125, n=200, width=0.0128, waves=(0.0085, 0.060))
    if kind == 'long': return flowing(H, rnd, line, at, H.chin - 0.165, 0.10, lie, seg=14)
    if kind == 'bob': return flowing(H, rnd, line, at, H.chin + 0.004, 0.08, full=0.013, seg=9, curl=0.22, front_=-0.006) if side == 'left' else bob(H, rnd, 0.000, fringe=0.012, curl=0.30, full=0.013, n=520, fly=8)
    if kind == 'ponytail' and side == 'left':
        part, back = [(22, line(22)), (20, 50), (15, 62)], [(-68, line(-68)), (-54, 34), (-36, 51), (-10, 61), (15, 62)]
        B, bn = H.at(180, 44); K = Locks(); seam = swept(K, H, rnd, line, part, back); drawn(H, rnd, B, bn, 0.016, line, K=K, wisps=0.12, spans=((-180, -67), (21, 180)), parting=seam); tail(K, H, B, bn, rnd, 0.34, n=80, lie=lie, wide=0.022); bound(K, B + bn * 0.010, bn, 0.0125, rnd); return K
    if kind == 'ponytail': B, bn = H.at(180, 56); K = drawn(H, rnd, B, bn, 0.016, line, wisps=0.12); tail(K, H, B, bn, rnd, 0.34, n=80, lie=lie, wide=0.023, rise=0.55); bound(K, B + bn * 0.010, bn, 0.0125, rnd); return K
    if kind == 'braids': return plaited(H, rnd, line=line, lie=lie)
    if kind == 'bun': B, bn = H.at(180, 30); K = drawn(H, rnd, B, bn, 0.024, line, wisps=0.12); return knot(K, H, B, bn, 0.030, 0.024, rnd)
    if kind == 'topknot': B, bn = H.at(180, 66); K = drawn(H, rnd, B, bn, 0.024, line, wisps=0.12); bound(K, B + bn * 0.006, bn, 0.014, rnd); return knot(K, H, B, bn, 0.026, 0.026, rnd)
    raise ValueError(name)
