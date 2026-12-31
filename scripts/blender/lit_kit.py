"""The joiner's kit for rooms with their own light (lit_rooms.py, lit_build.py).

Unlike room_kit.py, whose rooms are baked down to one picture, these rooms keep real materials: every face
carries a tiling UV for its scanned wood, marble or leather, a colour to stain it with, and either a place in
the room's light map (big still surfaces) or a light of its own at each corner (books, bottles, leaves).

Units and axes are the game's: y up, floor at y = -1.6, the table at the origin. `X` places things: a wall's
own X has x along the wall (left to right seen from the room), y up and z out into the room.
"""
import math
import random

import numpy as np
from mathutils import Matrix, Vector
from mathutils.geometry import tessellate_polygon

FLOOR_Y = -1.6
T8 = math.tan(math.pi / 8)


class X:
    """A placement. X(p) takes a local point to the room, X.d(v) a direction."""

    def __init__(self, m=None):
        self.m = m if m is not None else Matrix.Identity(4)
        self.r = self.m.to_3x3()

    def __call__(self, p):
        return self.m @ Vector(p)

    def d(self, v):
        return self.r @ Vector(v)

    def at(self, x=0.0, y=0.0, z=0.0, yaw=0.0, pitch=0.0, roll=0.0, scale=1.0):
        m = self.m @ Matrix.Translation((x, y, z))
        if yaw:
            m = m @ Matrix.Rotation(yaw, 4, 'Y')
        if pitch:
            m = m @ Matrix.Rotation(pitch, 4, 'X')
        if roll:
            m = m @ Matrix.Rotation(roll, 4, 'Z')
        if scale != 1.0:
            m = m @ Matrix.Scale(scale, 4)
        return X(m)


def hexc(c):
    if isinstance(c, str):
        c = c.lstrip('#')
        return tuple(int(c[i:i + 2], 16) / 255 for i in (0, 2, 4))
    return tuple(c)


class M:
    """A finish: which picture it uses (`slot`), the stain over it, how rough it is and whether it is metal.
    `emit` makes it glow: such faces are drawn as they are and light nothing (real lamps do that). `fine` makes its
    picture smaller: the weave of a chair's velvet is closer than that of a curtain."""

    def __init__(self, slot, tint='#ffffff', rough=1.0, metal=0.0, emit=0.0, dens=1.0, fine=1.0):
        self.slot, self.tint, self.rough, self.metal, self.emit, self.dens, self.fine = slot, hexc(tint), rough, metal, emit, dens, fine

    def stain(self, k, **kw):
        k = k if isinstance(k, tuple) else (k, k, k)
        n = M(self.slot, tuple(min(1.0, a * b) for a, b in zip(self.tint, k)), self.rough, self.metal, self.emit, self.dens, self.fine)
        for a, v in kw.items():
            setattr(n, a, v)
        return n


def segments(prof, sign=1, hard=34):
    """A polyline's stretches with a normal at each end: smooth across shallow turns, crisp at sharp ones."""
    n = len(prof)
    N, L = [], []
    for i in range(n - 1):
        dp, dq = prof[i + 1][0] - prof[i][0], prof[i + 1][1] - prof[i][1]
        ln = math.hypot(dp, dq)
        L.append(ln)
        N.append((dq / ln * sign, -dp / ln * sign) if ln > 1e-9 else (0.0, 0.0))
    lim = math.cos(math.radians(hard))
    out, s = [], 0.0
    for i in range(n - 1):
        if L[i] <= 1e-9:
            continue
        a = b = N[i]
        if i > 0 and L[i - 1] > 1e-9 and N[i - 1][0] * a[0] + N[i - 1][1] * a[1] > lim:
            a = (a[0] + N[i - 1][0], a[1] + N[i - 1][1])
        if i < n - 2 and L[i + 1] > 1e-9 and N[i + 1][0] * b[0] + N[i + 1][1] * b[1] > lim:
            b = (b[0] + N[i + 1][0], b[1] + N[i + 1][1])
        out.append((prof[i], prof[i + 1], a, b, s, s + L[i]))
        s += L[i]
    return out


class Build:
    """Collects faces. `lit` is 'map' (a place in the light map) or 'corner' (a light at each corner)."""

    def __init__(self, lit, seed=1):
        self.lit = lit
        self.rnd = random.Random(seed)
        self.pos, self.nrm, self.uv, self.cuv, self.tint, self.fin = [], [], [], [], [], []
        self.count, self.slot, self.of = [], [], []
        self.charts = []
        self.part, self.parts = 0, []       # what a face moves with (lit_rooms.Room.moving), 0 for the room itself

    def chart(self, dens=1.0):
        self.charts.append(dens)
        return len(self.charts) - 1

    def jit(self):
        return self.rnd.uniform(0, 40), self.rnd.uniform(0, 40)

    def poly(self, m, X, pts, nrm=None, uv=None, chart=None, cuv=None):
        P = [X(p) for p in pts]
        n = len(P)
        g = Vector((0, 0, 0))
        for i in range(n):
            g += (P[i] - P[0]).cross(P[(i + 1) % n] - P[0])
        if g.length < 1e-10:
            return
        g.normalize()
        if nrm is None:
            N = [g] * n
        elif isinstance(nrm[0], (int, float)):
            N = [X.d(nrm).normalized()] * n
        else:
            N = [X.d(q).normalized() for q in nrm]
        if cuv is None:
            e = max(((P[(i + 1) % n] - P[i]) for i in range(n)), key=lambda v: v.length).normalized()
            f = g.cross(e)
            cuv = [((p - P[0]).dot(e), (p - P[0]).dot(f)) for p in P]
        if uv is None:
            a, b = self.jit()
            uv = [(u + a, v + b) for u, v in cuv]
        if chart is None:
            chart = self.chart(m.dens)
        s = Vector((0, 0, 0))
        for q in N:
            s += q
        if s.dot(g) < 0:
            P, N, uv, cuv = P[::-1], N[::-1], uv[::-1], cuv[::-1]
        for p, q, t, c in zip(P, N, uv, cuv):
            self.pos.append((p.x, p.y, p.z))
            self.nrm.append((q.x, q.y, q.z))
            self.uv.append(t if m.fine == 1.0 else (t[0] * m.fine, t[1] * m.fine))
            self.cuv.append(c)
            self.tint.append(m.tint)
            self.fin.append((m.rough, m.metal, m.emit))
        self.count.append(n)
        self.slot.append(m.slot)
        self.of.append(chart)
        self.parts.append(self.part)

    # ------------------------------------------------------------ flat work

    def quad(self, m, X, a, b, c, d, grain=None, nrm=None, chart=None, uv=None):
        """A flat piece from its corners. The grain runs along its longer side, or along 'x' (a to b) or 'y'."""
        A, B, D = Vector(a), Vector(b), Vector(d)
        w, h = (B - A).length, (D - A).length
        cuv = [(0, 0), (w, 0), (w, h), (0, h)]
        if len({round((Vector(c) - B).length - h, 5), round((Vector(c) - D).length - w, 5)}) > 1 or abs((Vector(c) - B).length - h) > 1e-4:
            cuv = None   # not a rectangle: poly() works its plane out
        if uv is None and cuv:
            j = self.jit()
            along = grain or ('x' if w >= h else 'y')
            uv = [((u if along == 'x' else v) + j[0], (v if along == 'x' else u) + j[1]) for u, v in cuv]
        self.poly(m, X, [a, b, c, d], nrm, uv, chart, cuv)

    def face(self, m, X, outline, z=0.0, holes=(), n=(0, 0, 1), grain='x', rough=None):
        """A flat piece of any outline in X's own upright plane at depth `z`, with holes of any outline cut in it.
        It is one place in the light map, measured in x and y: Room.paint() lays pictures over it by that place."""
        ring = [Vector((x, y, 0)) for x, y in outline]
        cut = [[Vector((x, y, 0)) for x, y in h] for h in holes]
        flat = [p for r in (ring, *cut) for p in r]
        c, j = self.chart(m.dens), self.jit()
        for t in tessellate_polygon([ring, *cut]):
            P = [flat[i] for i in t]
            uv = [((p.x if grain == 'x' else p.y) + j[0], (p.y if grain == 'x' else p.x) + j[1]) for p in P]
            self.poly(m, X, [(p.x, p.y, z) for p in P], n, uv, c, [(p.x, p.y) for p in P])
        return c

    def sheet(self, m, X, x0, x1, y0, y1, z, holes=(), grain=None):
        """A flat stretch of wall facing the room with rectangular holes (x0, x1, y0, y1) left in it."""
        xs = sorted({x0, x1, *(min(max(v, x0), x1) for h in holes for v in h[:2])})
        ys = sorted({y0, y1, *(min(max(v, y0), y1) for h in holes for v in h[2:])})
        for j in range(len(ys) - 1):
            run = None
            for i in range(len(xs) - 1):
                cx, cy = (xs[i] + xs[i + 1]) / 2, (ys[j] + ys[j + 1]) / 2
                hole = any(h[0] < cx < h[1] and h[2] < cy < h[3] for h in holes)
                if not hole:
                    run = (run[0] if run else xs[i], xs[i + 1])
                if run and (hole or i == len(xs) - 2):
                    self.quad(m, X, (run[0], ys[j], z), (run[1], ys[j], z), (run[1], ys[j + 1], z), (run[0], ys[j + 1], z), grain, (0, 0, 1))
                    run = None

    def block(self, m, X, x0, x1, y0, y1, z0, z1, b=0.03, grain=None, skip=''):
        """A block with eased edges `b` wide. `skip` leaves faces out: any of x- x+ y- y+ z- z+."""
        lo, hi = (x0, y0, z0), (x1, y1, z1)
        size = [hi[i] - lo[i] for i in range(3)]
        b = min(b, 0.45 * min(size))
        no = {('xyz'.index(skip[i]), 0 if skip[i + 1] == '-' else 1) for i in range(0, len(skip), 2)}
        g = max(range(3), key=lambda i: size[i]) if grain is None else 'xyz'.index(grain)
        has = lambda a, s: (a, s) not in no
        rim = [[(lo[i] if s == 0 else hi[i]) + (b if s == 0 else -b) * (1 if has(i, s) else 0) for s in (0, 1)] for i in range(3)]
        end = [[lo[i], hi[i]] for i in range(3)]
        j = self.jit()
        charts = {}

        def tex(a, p):
            q = [i for i in range(3) if i != a]
            u, v = (g, q[0] if q[1] == g else q[1]) if a != g else (q[0], q[1])
            return (p[u] + j[0], p[v] + j[1])

        def put(a, s, pts, normals):
            if (a, s) not in charts:
                charts[(a, s)] = self.chart(m.dens)
            q = [i for i in range(3) if i != a]
            self.poly(m, X, pts, normals, [tex(a, p) for p in pts], charts[(a, s)], [(p[q[0]], p[q[1]]) for p in pts])

        def unit(a, s):
            n = [0, 0, 0]
            n[a] = 1 if s else -1
            return tuple(n)

        area = [size[1] * size[2], size[0] * size[2], size[0] * size[1]]
        for a in range(3):
            p, q = [i for i in range(3) if i != a]
            for s in (0, 1):
                if not has(a, s):
                    continue
                pts = []
                for sp, sq in ((0, 0), (1, 0), (1, 1), (0, 1)):
                    v = [0, 0, 0]
                    v[a], v[p], v[q] = end[a][s], rim[p][sp], rim[q][sq]
                    pts.append(tuple(v))
                put(a, s, pts, [unit(a, s)] * 4)
        if b < 1e-4:
            return
        for a in range(3):
            for c in range(a + 1, 3):
                e = 3 - a - c
                for sa in (0, 1):
                    for sc in (0, 1):
                        if not (has(a, sa) and has(c, sc)):
                            continue
                        def pt(first, se):
                            v = [0, 0, 0]
                            v[e] = rim[e][se]
                            v[a] = end[a][sa] if first else rim[a][sa]
                            v[c] = rim[c][sc] if first else end[c][sc]
                            return tuple(v)
                        own = (a, sa) if area[a] >= area[c] else (c, sc)
                        put(*own, [pt(1, 0), pt(1, 1), pt(0, 1), pt(0, 0)], [unit(a, sa)] * 2 + [unit(c, sc)] * 2)
        big = max(range(3), key=lambda i: area[i])
        for sx in (0, 1):
            for sy in (0, 1):
                for sz in (0, 1):
                    s = (sx, sy, sz)
                    if all(has(i, s[i]) for i in range(3)):
                        pts = [tuple(end[i][s[i]] if i == k else rim[i][s[i]] for i in range(3)) for k in range(3)]
                        put(big, s[big], pts, [unit(k, s[k]) for k in range(3)])

    # ------------------------------------------------------------ mouldings

    def run(self, m, X, prof, path, ends=(None, None), closed=False, hard=34):
        """A moulding along a path in plan. `prof` is (depth from the wall, height) from the bottom up; `path` is
        (x, z) points with the room on the left of the way you walk (+x along a wall, room at +z). Corners are
        mitred; `ends` gives the mitre at each end, 'oct' for the corner of an eight-sided room."""
        n = len(path)
        T = [Vector((path[(i + 1) % n][0] - path[i][0], path[(i + 1) % n][1] - path[i][1])).normalized() for i in range(n if closed else n - 1)]
        N = [Vector((-t.y, t.x)) for t in T]
        mit = []
        for i in range(n):
            if closed or 0 < i < n - 1:
                a, b = N[i - 1], N[i % len(N)]
                mit.append((a + b) / (1 + a.dot(b)))
            else:
                k = 0 if i == 0 else -1
                e = ends[k]
                t = T[k] * (1 if i == 0 else -1)
                mit.append(N[k] + t * (T8 if e == 'oct' else (e or 0.0)))
        segs = segments(prof, 1, hard)
        for i in range(len(T)):
            a, b = Vector(path[i]), Vector(path[(i + 1) % n])
            ma, mb = mit[i], mit[(i + 1) % n]
            t, nn = T[i], N[i]
            c = self.chart(m.dens)
            j = self.jit()
            for (p, q, np_, nq, sp, sq) in segs:
                pts, uvs = [], []
                for d, y, base, mt, s in ((p[0], p[1], a, ma, sp), (p[0], p[1], b, mb, sp), (q[0], q[1], b, mb, sq), (q[0], q[1], a, ma, sq)):
                    w = base + mt * d
                    pts.append((w.x, y, w.y))
                    uvs.append((w.dot(t), s))
                nr = [(nn.x * v[0], v[1], nn.y * v[0]) for v in (np_, np_, nq, nq)]
                self.poly(m, X, pts, nr, [(u + j[0], v + j[1]) for u, v in uvs], c, uvs)

    def bar(self, m, X, prof, x0, x1, z=0.0, ends=(None, None), hard=34):
        """A straight moulding from x0 to x1 on the wall."""
        self.run(m, X, prof, [(x0, z), (x1, z)], ends, hard=hard)

    def post(self, m, X, prof, y0, y1, hard=34):
        """An upright moulding: `prof` is (x, z) points from left to right along its front."""
        c = self.chart(m.dens)
        j = self.jit()
        for (p, q, np_, nq, sp, sq) in segments(prof, -1, hard):
            pts = [(p[0], y0, p[1]), (q[0], y0, q[1]), (q[0], y1, q[1]), (p[0], y1, p[1])]
            nr = [(v[0], 0, v[1]) for v in (np_, nq, nq, np_)]
            uvs = [(y0, sp), (y0, sq), (y1, sq), (y1, sp)]
            self.poly(m, X, pts, nr, [(u + j[0], v + j[1]) for u, v in uvs], c, uvs)

    def frame(self, m, X, x0, x1, y0, y1, prof, hard=34, sides='bltr'):
        """Four mitred members round a rectangle: `prof` is (distance inward from the outer edge, z)."""
        segs = segments(prof, -1, hard)
        C = [((x0, y0), (1, 0), (0, 1), x1 - x0, 'b'), ((x1, y0), (0, 1), (-1, 0), y1 - y0, 'r'), ((x1, y1), (-1, 0), (0, -1), x1 - x0, 't'), ((x0, y1), (0, -1), (1, 0), y1 - y0, 'l')]
        for o, t, n, ln, name in C:
            if name not in sides:
                continue
            c = self.chart(m.dens)
            j = self.jit()
            for (p, q, np_, nq, sp, sq) in segs:
                pts, uvs = [], []
                for (d, z), far, s in ((p, 0, sp), (p, 1, sp), (q, 1, sq), (q, 0, sq)):
                    along = ln - d if far else d
                    pts.append((o[0] + t[0] * along + n[0] * d, o[1] + t[1] * along + n[1] * d, z))
                    uvs.append((along, s))
                nr = [(n[0] * v[0], n[1] * v[0], v[1]) for v in (np_, np_, nq, nq)]
                self.poly(m, X, pts, nr, [(u + j[0], v + j[1]) for u, v in uvs], c, uvs)

    # ------------------------------------------------------------ turned and soft work

    def lathe(self, m, X, prof, x=0.0, y=0.0, z=0.0, seg=20, k=1.0, hard=34, arc=(0.0, 2 * math.pi), region=None, tall=False):
        """Turned work: (radius, height) from the bottom up, times `k`. `region` (u0, v0, u1, v1) wraps a picture round `arc`,
        from the right as you look at it: swap u0 and u1 where there is writing on it. `tall` runs the grain up it, as in a leg, rather than round it."""
        prof = [(r * k, h * k) for r, h in prof]
        rmax = max(p[0] for p in prof)
        c = self.chart(m.dens)
        j = self.jit()
        a0, a1 = arc
        segs = segments(prof, 1, hard)
        total = segs[-1][5] or 1.0
        for (p, q, np_, nq, sp, sq) in segs:
            for i in range(seg):
                t0, t1 = a0 + (a1 - a0) * i / seg, a0 + (a1 - a0) * (i + 1) / seg
                co = []
                for (r, h), nn, t, s in ((p, np_, t0, sp), (p, np_, t1, sp), (q, nq, t1, sq), (q, nq, t0, sq)):
                    ca, sa = math.cos(t), math.sin(t)
                    co.append(((x + r * ca, y + h, z + r * sa), (nn[0] * ca, nn[1], nn[0] * sa), (t * rmax, s), ((t - a0) / (a1 - a0), s / total)))
                if p[0] < 1e-6:
                    co = co[1:]
                elif q[0] < 1e-6:
                    co = co[:3]
                uvs = [v[2] for v in co]
                if region:
                    tex = [(region[0] + (region[2] - region[0]) * v[3][0], region[1] + (region[3] - region[1]) * v[3][1]) for v in co]
                else:
                    tex = [((v if tall else u) + j[0], (u if tall else v) + j[1]) for u, v in uvs]
                self.poly(m, X, [v[0] for v in co], [v[1] for v in co], tex, c, uvs)

    def ball(self, m, X, x, y, z, r, seg=12, rings=7, sy=1.0):
        prof = [(r * math.sin(math.pi * i / rings), -r * sy * math.cos(math.pi * i / rings)) for i in range(rings + 1)]
        prof[0], prof[-1] = (0.0, prof[0][1]), (0.0, prof[-1][1])
        self.lathe(m, X, prof, x, y, z, seg, hard=70)

    def tube(self, m, X, path, r, seg=8, closed=False, caps=False):
        """A round rod along points."""
        P = [Vector(p) for p in path]
        n = len(P)
        up = None
        rings, s = [], [0.0]
        for i in range(n):
            a, b = (P[i - 1], P[(i + 1) % n]) if closed else (P[max(i - 1, 0)], P[min(i + 1, n - 1)])
            t = (b - a).normalized()
            if up is None:
                up = Vector((0, 1, 0)) if abs(t.y) < 0.9 else Vector((1, 0, 0))
            u = t.cross(up).normalized()
            up = u.cross(t).normalized()
            rings.append([(u * math.cos(2 * math.pi * k / seg) + up * math.sin(2 * math.pi * k / seg)) for k in range(seg)])
            if i:
                s.append(s[-1] + (P[i] - P[i - 1]).length)
        if closed:
            s.append(s[-1] + (P[0] - P[-1]).length)
        c = self.chart(m.dens)
        j = self.jit()
        g = 2 * math.pi * r
        for i in range(n if closed else n - 1):
            i1 = (i + 1) % n
            for k in range(seg):
                k1 = (k + 1) % seg
                pts = [P[i] + rings[i][k] * r, P[i] + rings[i][k1] * r, P[i1] + rings[i1][k1] * r, P[i1] + rings[i1][k] * r]
                uvs = [(s[i], g * k / seg), (s[i], g * (k + 1) / seg), (s[i + 1], g * (k + 1) / seg), (s[i + 1], g * k / seg)]
                self.poly(m, X, pts, [rings[i][k], rings[i][k1], rings[i1][k1], rings[i1][k]], [(u + j[0], v + j[1]) for u, v in uvs], c, uvs)
        if caps and not closed:
            for i, d in ((0, P[0] - P[1]), (n - 1, P[-1] - P[-2])):
                self.poly(m, X, [P[i] + q * r for q in rings[i]], tuple(d.normalized()))

    def grid(self, m, X, fn, nu, nv, lu, lv, out, uvs=None, rows=None):
        """A soft surface fn(u, v) over 0..1, lu by lv units. `out` is a direction it faces at its middle."""
        G = [[Vector(fn(i / nu, j / nv)) for i in range(nu + 1)] for j in range(nv + 1)]
        def nrm(i, j):
            a = G[j][min(i + 1, nu)] - G[j][max(i - 1, 0)]
            b = G[min(j + 1, nv)][i] - G[max(j - 1, 0)][i]
            return a.cross(b)
        N = [[nrm(i, j) for i in range(nu + 1)] for j in range(nv + 1)]
        if N[nv // 2][nu // 2].dot(Vector(out)) < 0:
            N = [[-q for q in row] for row in N]
        c = self.chart(m.dens)
        j0 = self.jit()
        for j in range(nv):
            for i in range(nu):
                ix = ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))
                cuv = [(a / nu * lu, b / nv * lv) for a, b in ix]
                self.poly(m, X, [G[b][a] for a, b in ix], [N[b][a] for a, b in ix], [(u + j0[0], v + j0[1]) for u, v in cuv], c, cuv)
        return G

    # ------------------------------------------------------------ the light map

    def pack(self, size, pad):
        """Lays every chart on one square of `size` texels, `pad` texels apart, at one scale. Returns corner UVs."""
        of = np.repeat(np.array(self.of), np.array(self.count))
        c = np.array(self.cuv, dtype=np.float64)
        n = len(self.charts)
        lo, hi = np.full((n, 2), 1e9), np.full((n, 2), -1e9)
        np.minimum.at(lo, of, c)
        np.maximum.at(hi, of, c)
        dens = np.array(self.charts)
        d = np.maximum(hi - lo, 0) * dens[:, None]      # a place nobody used takes no room
        turn = d[:, 1] > d[:, 0]
        W, H = np.where(turn, d[:, 1], d[:, 0]), np.where(turn, d[:, 0], d[:, 1])
        order = np.argsort(-H, kind='stable')
        k = math.sqrt(0.92 * size * size / float((W * H).sum()))

        def lay(k):
            at = np.zeros((n, 2))
            x = y = shelf = 0.0
            for i in order:
                w, h = math.ceil(W[i] * k) + 2 * pad, math.ceil(H[i] * k) + 2 * pad
                if w > size:
                    return None
                if x + w > size:
                    x, y, shelf = 0.0, y + shelf, 0.0
                if y + h > size:
                    return None
                at[i] = x + pad, y + pad
                x += w
                shelf = max(shelf, h)
            return at
        at = lay(k)
        while at is None:
            k *= 0.985
            at = lay(k)

        def place(of, c):
            q = (c - lo[of]) * (dens[of] * k)[:, None]
            q = np.where(turn[of][:, None], q[:, ::-1], q)
            return ((at[of] + q) / size).astype(np.float32)
        self.place = place
        print('light map: %d charts at %.1f texels a unit (%d)' % (n, k, size))
        return place(of, c), k
