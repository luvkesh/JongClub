"""What the rooms with real materials and their own light are furnished with (see lit_kit.py). Each room has a file of
its own, lit_club.py and so on; ROOMS in lit_build.py lists them."""
import math
import random
from contextlib import contextmanager

from mathutils import Matrix, Vector
from mathutils.geometry import tessellate_polygon

from lit_kit import FLOOR_Y, T8, M, X, Build, hexc

A = 18.0          # how far the eight walls stand from the table
HW = A * T8       # half the width of each
TOP = 11.6        # the top of the cornice
P8 = 6.35         # where the corner pilasters begin, from a wall's middle


def wall(k):
    """Wall k: 0 is the wall you face, then clockwise seen from above; 4 is behind you."""
    yaw = k * math.pi / 4
    n = Vector((math.sin(yaw), 0, math.cos(yaw)))
    return X(Matrix.Translation(-n * A) @ Matrix.Rotation(yaw, 4, 'Y'))


def side(k, a):
    """Wall k of a square room, `a` from its middle: 0 is the one you face, 2 on your left, 4 behind you, 6 on your right."""
    yaw = k * math.pi / 4
    n = Vector((math.sin(yaw), 0, math.cos(yaw)))
    return X(Matrix.Translation(-n * a) @ Matrix.Rotation(yaw, 4, 'Y'))


# ------------------------------------------------------------ finishes

WOOD = M('walnut', '#f4e6d8')
FIELD = M('walnut', '#fff4e8')
DEEP = M('walnut', '#a08a7c')            # mouldings and frames, a shade darker
EBONY = M('walnut', '#40352f', 0.8)
MARBLE = M('marble')
NERO = M('marble', '#5a6460')
SILK = M('silk', '#ffceda')
LEATHER = M('leather', '#ffffff')
BRASS = M('plain', '#dcb56c', 0.24, 1.0)
AGED = M('plain', '#a9824a', 0.38, 1.0)
IRON = M('plain', '#1c1b1a', 0.5, 0.6)
PLASTER = M('plain', '#e9dfcd', 0.9)
CREAM = M('plain', '#efe4cc', 0.8)
VELVET = M('cloth', '#1f6a4e')
LED = M('glow', '#ffd9a4', emit=5.0)


def cyma(x, y, dx, dy, n=7):
    """An ogee from (x, y): out by dx while it rises by dy."""
    return [(x + dx * (t - math.sin(2 * math.pi * t) / (2 * math.pi)), y + dy * t) for t in (i / n for i in range(n + 1))]


def round_(cx, cy, r, a0, a1, n=5):
    return [(cx + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)), cy + r * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]


SKIRT = [(0.2, FLOOR_Y), (0.2, FLOOR_Y + 0.5)] + [(0.2 - x, y) for x, y in cyma(0, FLOOR_Y + 0.5, 0.13, 0.2, 6)] + [(0.0, FLOOR_Y + 0.72)]
DADO = [(0.0, 1.2), (0.08, 1.2)] + cyma(0.08, 1.22, 0.12, 0.13, 6) + round_(0.2, 1.4, 0.05, -90, 90, 5) + [(0.0, 1.47)]
CORNICE = ([(0.0, 9.3), (0.3, 9.3), (0.3, 9.68)] + round_(0.3, 9.74, 0.06, -90, 90, 4) + [(0.3, 9.86), (0.27, 9.9), (0.27, 10.62), (0.33, 10.66), (0.33, 10.8)]
           + cyma(0.33, 10.8, 0.4, 0.42, 8) + [(0.86, 11.24), (0.86, 11.42)] + round_(0.86, 11.48, 0.06, -90, 90, 4) + [(0.86, 11.6), (0.0, 11.6)])
BOLECTION = [(0.0, 0.0), (0.0, 0.05)] + [(0.055 - 0.055 * math.cos(t), 0.05 + 0.045 * math.sin(t)) for t in (math.pi * i / 6 for i in range(1, 7))] + [(0.15, 0.03), (0.17, -0.05)]


class Room:
    """What a room is made of. `far` things lie outside its windows, further away than the room's own measure reaches."""

    def __init__(self, seed):
        self.S = Build('map', seed)         # big still surfaces, in the light map
        self.P = Build('corner', seed + 1)  # small pieces, lit at their corners
        self.D = Build('map', seed + 3)     # painting and inlay that lies on S and shares its light
        self.rnd = random.Random(seed + 2)
        self.lights, self.glows, self.flames, self.waters = [], [], [], []
        self.gels, self.steams, self.shafts, self.wets = [], [], [], []
        self.rains = []
        self.falls = []
        self.moves = [None]                 # how each part moves: [None, dict(...), ...]; see moving()

    # ------------------------------------------------------------ parts

    @contextmanager
    def moving(self, **how):
        """Everything made inside this moves as one: kind='swing' (about `at` along `axis`, `amp` radians, a `beat` in
        seconds), kind='spin' (about `at` along `axis`, one turn in `beat`), kind='pass' (made at one end of its way, it
        runs `along` in `go` seconds, once every `beat`; both ends lie out of sight) or kind='far' (stands still, far
        away)."""
        n = next((i for i, m in enumerate(self.moves) if m == how), None)
        if n is None:
            n = len(self.moves)
            self.moves.append(how)
        was = [B.part for B in (self.S, self.P, self.D)]
        for B in (self.S, self.P, self.D):
            B.part = n
        yield n
        for B, w in zip((self.S, self.P, self.D), was):
            B.part = w

    def paint(self, X, chart, region, x0, x1, y0, y1, z=0.0, flip=False, outline=None, m=None, turn=False):
        """Lays a picture over a piece of wall made with S.face(): `region` of the sheet over x0..x1, y0..y1 of the
        wall's plane, cut to `outline`. It takes the wall's own light by its place there. `turn` lays it on its side."""
        u0, v0, u1, v1 = region
        if flip:
            u0, u1 = u1, u0
        m = m or M('paint', rough=0.4)
        pts = outline or [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
        ring = [Vector((x, y, 0)) for x, y in pts]
        for t in tessellate_polygon([ring]):
            q = [ring[i] for i in t]
            uv = []
            for p in q:
                a, b = (p.x - x0) / (x1 - x0), (p.y - y0) / (y1 - y0)
                if turn:
                    a, b = b, 1 - a
                uv.append((u0 + (u1 - u0) * a, v0 + (v1 - v0) * b))
            self.D.poly(m, X, [(p.x, p.y, z + 0.006) for p in q], (0, 0, 1), uv, chart, [(p.x, p.y) for p in q])

    # ------------------------------------------------------------ light

    def lamp(self, X, p, color='#ffcd94', power=40, r=0.14, fire=False):
        self.lights.append(dict(kind='POINT', at=X(p), color=color, power=power, r=r, fire=fire))

    def area(self, X, p, to, color, power, sx, sy, fire=False):
        self.lights.append(dict(kind='AREA', at=X(p), to=X(to), color=color, power=power, size=(sx, sy), fire=fire, x=X.d((1, 0, 0))))

    def sun(self, to, color='#ffe3bd', power=6.0, width=0.6):
        """The sun, shining along `to`. `power` is what a square metre that faces it gets, `width` how wide it looks, in
        degrees: a wider one has softer shadows."""
        self.lights.append(dict(kind='SUN', at=Vector((0, 0, 0)), to=Vector(to), color=color, power=power, width=width, fire=False))

    def gel(self, X, pts, color):
        """A pane of coloured glass as the lamps and the sun see it: what falls through takes its colour. It is never seen
        itself, so a face that glows stands in the same place."""
        self.gels.append(([tuple(X(p)) for p in pts], hexc(color)))

    def steam(self, X, p, h=2.0, w=0.6, k=1.0, color=None):
        """Steam that rises `h` from `p`, `w` wide where it is widest; `k` is how thick it is. `color` is how it looks on
        the screen where no daylight falls on it."""
        q = X(p)
        self.steams.append((q.x, q.y, q.z, h, w, k) + ((color,) if color else ()))

    def shaft(self, X, corner, across, up, to, k=1.0, color='#ffe9c8', row=1, bars=(1, 1), post=0.0, glass=2.0):
        """The air lit by the sun behind a `row` of windows: from its `corner`, `across` and `up` along its sides, all the
        way along `to` (in the room's own directions). `bars` says into how many lights each window is cut each way, `post`
        what share of its width the post on either side takes, `glass` from what share of its height the lights are coloured."""
        self.shafts.append((*X(corner), *X.d(across), *X.d(up), *to, k, color, row, *bars, post, glass))

    def wet(self, X, corner, across, up, k=1.0):
        """A window with the rain on it: drops that sit, gather and run, over glass fogged by `k`. Outside it is dark, and
        the room's `view` sheet is what the drops show upside down."""
        self.wets.append((*X(corner), *X.d(across), *X.d(up), k))

    def rain(self, x0, x1, y0, y1, z0, z1, k=1.0):
        """Rain falling in a box of air, `k` times a steady shower."""
        self.rains.append((x0, x1, y0, y1, z0, z1, k))

    def fall(self, x0, x1, y0, y1, z0, z1, n, *colors):
        """`n` leaves on their way down in a box of air."""
        self.falls.append((x0, x1, y0, y1, z0, z1, n, *colors))

    def halo(self, X, p, size, color='#ffb866', lively=0.0):
        """`lively` is how much a small flame's light trembles."""
        q = X(p)
        self.glows.append((q.x, q.y, q.z, size, color, lively))

    # ------------------------------------------------------------ walls

    def fielded(self, X, x0, x1, y0, y1, z=0.0, k=1.0, line=True, book=True, field=None, frame=None):
        """A raised panel in its moulding, the veneer opened like a book from the middle."""
        S = self.S
        field, frame = field or FIELD, frame or DEEP
        S.frame(frame, X, x0, x1, y0, y1, [(d * k, z + h * k) for d, h in BOLECTION])
        i = 0.17 * k
        g = (0.2 * k, 0.4 * k)
        S.frame(field, X, x0 + i, x1 - i, y0 + i, y1 - i, [(0, z - 0.05 * k), (g[0] - i, z - 0.05 * k), (g[1] - i, z - 0.005)])
        a, b, c, d = x0 + g[1], x1 - g[1], y0 + g[1], y1 - g[1]
        m = (a + b) / 2
        j = S.jit()
        if book and d - c > (b - a) * 0.6:
            for s, e in ((a, m), (m, b)):
                S.poly(field, X, [(s, c, z - 0.005), (e, c, z - 0.005), (e, d, z - 0.005), (s, d, z - 0.005)], (0, 0, 1),
                       [(c + j[0], abs(s - m) + j[1]), (c + j[0], abs(e - m) + j[1]), (d + j[0], abs(e - m) + j[1]), (d + j[0], abs(s - m) + j[1])])
        else:
            S.quad(field, X, (a, c, z - 0.005), (b, c, z - 0.005), (b, d, z - 0.005), (a, d, z - 0.005), None, (0, 0, 1))
        if line and min(b - a, d - c) > 0.5:
            o, w = 0.12 * k + 0.05, 0.035
            zz = z + 0.006
            for p in ((a + o, b - o, c + o, c + o + w), (a + o, b - o, d - o - w, d - o), (a + o, a + o + w, c + o, d - o), (b - o - w, b - o, c + o, d - o)):
                self.P.quad(BRASS, X, (p[0], p[2], zz), (p[1], p[2], zz), (p[1], p[3], zz), (p[0], p[3], zz), None, (0, 0, 1))

    def panels(self, X, x0, x1, y0, y1, n, z=0.0, stile=0.3, k=1.0, holes=(), **kw):
        """A run of n raised panels in their framing."""
        w = (x1 - x0 - stile * (n + 1)) / n
        cells = [(x0 + stile + i * (w + stile), x0 + stile + i * (w + stile) + w, y0 + stile, y1 - stile) for i in range(n)]
        self.S.sheet(WOOD, X, x0, x1, y0, y1, z, [*cells, *holes])
        for c in cells:
            self.fielded(X, *c, z=z, k=k, **kw)

    def dado(self, X, spans, z=0.0):
        """Skirting to dado rail: panels between the given x spans [(x0, x1, panels)]."""
        for a, b, n in spans:
            self.panels(X, a, b, FLOOR_Y + 0.55, 1.22, n, z, 0.28, 0.85)

    def pilasters(self, X):
        """Half a fluted pilaster at each end of the wall; two walls' halves meet in the corner."""
        for s in (-1, 1):
            e = HW - 0.28 * T8
            f = 0.28
            w = (e - P8 - 0.16) / 2
            prof = [(P8, 0.0), (P8, f)]
            for i in range(2):
                a = P8 + 0.1 + i * (w + 0.0)
                prof += [(a + 0.03, f)] + [(a + 0.03 + (w - 0.1) * t, f - 0.075 * math.sin(math.pi * t)) for t in (0.12, 0.3, 0.5, 0.7, 0.88)] + [(a + w - 0.07, f)]
            prof += [(e, f)]
            flat = lambda d: [(P8 - d, 0.0), (P8 - d, f + d), (HW - (f + d) * T8, f + d)]
            put = lambda p, y0, y1, m=WOOD: self.S.post(m, X, [(s * x, z) for x, z in (p if s > 0 else p[::-1])], y0, y1)
            put(prof, -0.35, 8.55)
            put(flat(0.07), FLOOR_Y, -0.5)
            put(flat(0.0), 8.75, 9.3)
            path = [(P8, 0.0), (P8, f), (HW - f * T8, f)]
            if s < 0:
                path = [(-x, z) for x, z in path][::-1]
            # The base and the neck: the same turned rings round the shaft, the neck's in brass.
            ends = ('oct', None) if s < 0 else (None, 'oct')
            for m, y, h, d in ((DEEP, -0.5, 0.15, 0.08), (BRASS, 8.55, 0.09, 0.05), (DEEP, 8.64, 0.11, 0.09)):
                r = h / 2
                self.S.run(m, X, [(0.0, y)] + [(d * 0.4 + d * 0.6 * math.cos(t), y + r + r * math.sin(t)) for t in (math.pi * (i / 6 - 0.5) for i in range(7))] + [(0.0, y + h)], path, ends)

    def crown(self, X, plan=None):
        """Architrave, frieze and cornice along the wall, with a brass key fret in the frieze and small dentils."""
        plan = plan or [(-HW, 0.0), (HW, 0.0)]
        self.S.run(DEEP, X, CORNICE, plan, ('oct', 'oct'))
        for i in range(len(plan) - 1):
            a, b = Vector(plan[i]), Vector(plan[i + 1])
            t = (b - a).normalized()
            n = Vector((-t.y, t.x))
            ln = (b - a).length
            turn = X.at(a.x, 0, a.y, yaw=-math.atan2(t.y, t.x))
            i0 = 0.14 if i == 0 else (0.0 if (Vector(plan[i]) - Vector(plan[i - 1])).normalized().dot(n) < 0 else 0.33)
            i1 = 0.14 if i == len(plan) - 2 else (0.0 if (Vector(plan[i + 2]) - b).normalized().dot(n) < 0 else 0.33)
            if i > 0 and i0 == 0.0:
                i0 = -0.27
            if i < len(plan) - 2 and i1 == 0.0:
                i1 = -0.27
            u0, u1 = i0 + 0.12, ln - i1 - 0.12
            if u1 - u0 > 0.9:
                self.fret(turn, u0, u1, 9.98, 10.54, 0.278)
                k = max(1, round((u1 - u0) / 0.3))
                for q in range(k):
                    c = u0 + (u1 - u0) * (q + 0.5) / k
                    self.P.block(DEEP, turn, c - 0.085, c + 0.085, 10.68, 10.8, 0.33, 0.46, 0.0, 'x', 'z-y+')

    def fret(self, X, x0, x1, y0, y1, z, m=BRASS):
        """A running key fret between two lines."""
        h = y1 - y0
        w = h * 0.085
        P = self.P
        def bar(a, b, c, d):
            P.quad(m, X, (a, c, z), (b, c, z), (b, d, z), (a, d, z), None, (0, 0, 1))
        bar(x0, x1, y0, y0 + w)
        bar(x0, x1, y1 - w, y1)
        lo, hi = y0 + 2.2 * w, y1 - 2.2 * w
        t = hi - lo
        n = max(1, round((x1 - x0) / (t * 1.55)))
        s = (x1 - x0) / n
        for i in range(n):
            a = x0 + i * s
            g = s * 0.8
            bar(a, a + w, lo, hi)
            bar(a + w, a + g, hi - w, hi)
            bar(a + g - w, a + g, lo + t * 0.28, hi - w)
            bar(a + s * 0.3, a + g - w, lo + t * 0.28, lo + t * 0.28 + w)
            bar(a + s * 0.3, a + s * 0.3 + w, lo + t * 0.28 + w, lo + t * 0.62)
            bar(a + g, a + s, lo, lo + w)
            bar(a + g - w * 0.0, a + g + w * 0.0 + 1e-3, lo, lo + w)

    def picture(self, X, x0, x1, y0, y1, region, w=0.34, z=0.0, mat=0.0, lamp=True, gilt=None, power=120):
        """A framed picture: `region` is its place on the art sheet. `mat` is the width of an ivory mount."""
        gilt = gilt or BRASS
        S = self.S
        S.frame(gilt, X, x0 - w, x1 + w, y0 - w, y1 + w,
                [(0, z), (0.0, z + 0.1), (w * 0.14, z + 0.17)] + [(w * (0.14 + 0.46 * t), z + 0.17 - 0.08 * math.sin(math.pi * t)) for t in (0.2, 0.4, 0.6, 0.8, 1.0)] + [(w * 0.74, z + 0.13), (w * 0.8, z + 0.13), (w, z + 0.05)])
        if mat:
            S.frame(CREAM, X, x0, x1, y0, y1, [(0, z + 0.05), (mat, z + 0.05), (mat + 0.02, z + 0.035)])
        q = 1e-3
        a, b, c, d = x0 + mat, x1 - mat, y0 + mat, y1 - mat
        u0, v0, u1, v1 = region
        S.poly(M('art', rough=0.75), X, [(a, c, z + 0.035), (b, c, z + 0.035), (b, d, z + 0.035), (a, d, z + 0.035)], (0, 0, 1),
               [(u0 + q, v0 + q), (u1 - q, v0 + q), (u1 - q, v1 - q), (u0 + q, v1 - q)])
        if lamp:
            m = (x0 + x1) / 2
            r = min(2.2, (x1 - x0) * 0.36)
            y = y1 + w + 0.28
            for s in (-0.4, 0.4):
                self.P.tube(BRASS, X, [(m + s * r, y - 0.3, z), (m + s * r, y + 0.12, z + 0.35), (m + s * r, y, z + 0.62)], 0.03, 6)
            self.P.tube(BRASS, X, [(m - r, y, z + 0.64), (m + r, y, z + 0.64)], 0.085, 10, caps=True)
            self.area(X, (m, y - 0.1, z + 0.64), (m, (y0 + y1) / 2 - 0.3, z), '#ffdcae', power, r * 2, 0.1)

    def sconce(self, X, x, y, z=0.0, arms=2, power=34, shade='#ffcf95'):
        """A brass bracket with small silk shades."""
        P = self.P
        P.lathe(BRASS, X.at(x, y - 0.1, z, pitch=math.pi / 2), [(0.0, 0.1), (0.05, 0.1), (0.1, 0.08), (0.17, 0.05), (0.19, 0.0)][::-1], seg=16)
        P.block(BRASS, X, x - 0.07, x + 0.07, y - 0.62, y + 0.42, z, z + 0.05, 0.02)
        P.ball(BRASS, X, x, y + 0.5, z + 0.04, 0.08, 10, 6)
        P.ball(BRASS, X, x, y - 0.7, z + 0.04, 0.07, 10, 6)
        for s in ((-1, 1) if arms == 2 else (0,)):
            dx = s * 0.42
            q = [(x, y - 0.1, z + 0.06), (x + dx * 0.25, y - 0.28, z + 0.24), (x + dx * 0.7, y - 0.34, z + 0.42), (x + dx, y - 0.2, z + 0.5), (x + dx, y + 0.02, z + 0.5)]
            P.tube(BRASS, X, q, 0.032, 7)
            P.lathe(BRASS, X, [(0.0, -0.02), (0.05, 0.0), (0.12, 0.05), (0.13, 0.08), (0.05, 0.09), (0.035, 0.12), (0.035, 0.3), (0.0, 0.31)], x + dx, y, z + 0.5, 10)
            self.shade(X, x + dx, y + 0.2, z + 0.5, 0.27, 0.17, 0.46, shade)
            self.lamp(X, (x + dx, y + 0.44, z + 0.5), power=power)
        self.halo(X, (x, y + 0.4, z + 0.6), 1.9 if arms == 2 else 1.3)

    def shade(self, X, x, y, z, r0, r1, h, color='#ffcf95', seg=18, k=2.0):
        """A silk shade lit from inside: brightest at its middle, with brass rims."""
        G = self.P
        n = 5
        prof = [(r0 + (r1 - r0) * i / n, h * i / n) for i in range(n + 1)]
        for i in range(n):
            t = (i + 0.5) / n
            e = 0.55 + 0.75 * math.sin(math.pi * (0.12 + 0.76 * t))
            G.lathe(M('glow', color, emit=k * e), X, [prof[i], prof[i + 1]], x, y, z, seg)
        G.lathe(M('glow', '#fff0d2', emit=k * 1.6), X, [(0.0, h * 0.35), (r1 * 0.86, h * 0.36)][::-1], x, y, z, seg)
        for r, hh in ((r0, 0.0), (r1, h)):
            G.tube(BRASS, X.at(x, y + hh, z), [(r * math.cos(a), 0, r * math.sin(a)) for a in (2 * math.pi * i / seg for i in range(seg))], 0.014, 4, closed=True)

    # ------------------------------------------------------------ furniture

    def cap(self, m, X, pts, nrm, B=None):
        B = B or self.S
        for t in tessellate_polygon([[Vector(p) for p in pts]]):
            B.poly(m, X, [pts[i] for i in t], nrm)

    def chesterfield(self, X, w=6.9, d=2.75, seats=3, leather=None, feet=EBONY):
        """A buttoned leather sofa (or, narrow, an armchair) with its back at z = 0."""
        L = leather or LEATHER
        S = self.S
        F = X.at(0, FLOOR_Y, 0)
        th, r = 0.6, 0.4                      # the thickness of the arms, and the inner corners' curve
        wi, z0 = w / 2 - th, th
        ln = [d - z0 - r, math.pi / 2 * r, 2 * (wi - r), math.pi / 2 * r, d - z0 - r]
        full = sum(ln)

        def plan(s):
            """A point on the inner face and the way out of the seat there."""
            if s < ln[0]:
                return -wi, d - s, -1.0, 0.0
            s -= ln[0]
            if s < ln[1]:
                a = s / r
                return -wi + r - r * math.cos(a), z0 + r - r * math.sin(a), -math.cos(a), -math.sin(a)
            s -= ln[1]
            if s < ln[2]:
                return -wi + r + s, z0, 0.0, -1.0
            s -= ln[2]
            if s < ln[3]:
                a = s / r
                return wi - r + r * math.sin(a), z0 + r - r * math.cos(a), math.sin(a), -math.cos(a)
            s -= ln[3]
            return wi, z0 + r + s, 1.0, 0.0

        prof = [(-0.02, 0.95), (0.0, 1.35), (0.05, 1.8)]
        cx, cy, R = 0.34, 2.06, 0.3
        prof += [(cx + R * math.cos(math.radians(a)), cy + R * math.sin(math.radians(a))) for a in range(188, -61, -16)]
        prof += [(0.47, 1.6), (0.5, 0.9), (0.5, 0.28)]
        cum = [0.0]
        for a, b in zip(prof, prof[1:]):
            cum.append(cum[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))
        top = cum[-1]
        n = round(full / 0.62)                # buttons along the back
        a_, nu = full / n, n * 6
        b_ = 0.36
        soft = cum[2] + R * math.pi * 0.78    # the buttoning ends as the roll turns down
        def at(s):
            i = max(0, min(len(cum) - 2, next((k for k in range(len(cum) - 1) if s <= cum[k + 1]), len(cum) - 2)))
            t = (s - cum[i]) / max(1e-6, cum[i + 1] - cum[i])
            p, q = prof[i], prof[i + 1]
            return p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t, (q[0] - p[0], q[1] - p[1])
        steps = [soft * j / 22 for j in range(23)] + [soft + (top - soft) * j / 4 for j in range(1, 5)]
        def fn(u, v):
            s = u * full
            t = steps[round(v * (len(steps) - 1))]
            o, y, tan = at(t)
            k = math.hypot(*tan) or 1
            no = (-tan[1] / k, tan[0] / k)    # out of the padding, toward the seat and over the roll
            px, pz, nx, nz = plan(s)
            p, q = s / a_ + (t - 0.4) / (2 * b_), s / a_ - (t - 0.4) / (2 * b_)
            h = (abs(math.sin(math.pi * p)) * abs(math.sin(math.pi * q))) ** 0.45
            fade = min(1, max(0, (soft - t) / 0.35)) * min(1, max(0, (t - 0.1) / 0.25))
            h = (h - 0.75) * 0.13 * fade
            return px + nx * (o + no[0] * h), y + no[1] * h, pz + nz * (o + no[0] * h)
        S.grid(L, F, fn, nu, len(steps) - 1, full, top, (0, 0.4, 1))
        # The fronts of the arms, edged with brass nails.
        for s in (-1, 1):
            pts = [(s * (wi + o), y, d) for o, y in prof]
            pts = [(s * (wi - 0.02), 0.28, d)] + pts
            self.cap(L, F, pts, (0, 0, 1))
            q = [(wi + o * 0.9 + 0.02, y - (0.05 if y > 2 else 0)) for o, y in prof[2:-1]]
            for (x, y) in q[::1]:
                self.P.ball(BRASS, F, s * x, y, d + 0.012, 0.028, 6, 4)
        cw = (2 * wi) / seats
        for i in range(seats):
            a = -wi + i * cw
            S.block(L, F, a + 0.012, a + cw - 0.012, 0.86, 1.36, z0 - 0.1, d - 0.06, 0.13, 'x', 'z-')
        S.block(L, F, -wi, wi, 0.3, 0.86, d - 0.4, d - 0.1, 0.05, 'x', 'x-x+z-')
        for sx in (-1, 1):
            for z in (0.4, d - 0.32):
                self.P.lathe(feet, F, [(0.0, 0.0), (0.09, 0.0), (0.15, 0.08), (0.16, 0.16), (0.1, 0.25), (0.12, 0.3)], sx * (w / 2 - 0.34), 0, z, 12)

    def cushion(self, X, w, m, puff=0.26):
        """A square scatter cushion standing on its edge, its front at z = 0."""
        def side(s):
            def fn(u, v):
                a, b = u * 2 - 1, v * 2 - 1
                k = (1 - abs(a) ** 2.6) * (1 - abs(b) ** 2.6)
                pinch = 1 - 0.07 * (1 - abs(a)) * abs(b) ** 3 - 0.07 * (1 - abs(b)) * abs(a) ** 3
                return a * w / 2 * pinch, b * w / 2 * pinch, s * puff * max(0.0, k) ** 0.55
            return fn
        self.P.grid(m, X, side(1), 10, 10, w, w, (0, 0, 1))
        self.P.grid(m, X, side(-1), 6, 6, w, w, (0, 0, -1))

    def round_table(self, X, r=0.95, h=1.75, top=None):
        self.S.lathe(top or MARBLE, X, [(0.0, h - 0.09), (r - 0.04, h - 0.09), (r, h - 0.05), (r, h - 0.02), (r - 0.03, h), (0.0, h)], 0, FLOOR_Y, 0, 32)
        self.P.lathe(BRASS, X, [(0.0, 0.0), (r * 0.55, 0.0), (r * 0.55, 0.05), (r * 0.2, 0.12), (0.07, 0.3), (0.05, 0.6), (0.09, 0.8), (0.05, 1.0), (0.05, h - 0.3), (0.2, h - 0.09)], 0, FLOOR_Y, 0, 18)

    def table_lamp(self, X, x, y, z, base, region=None, h=1.55, power=30):
        k = h / 1.55
        self.P.lathe(BRASS, X, [(0.0, 0.0), (0.24 * k, 0.0), (0.24 * k, 0.05), (0.18 * k, 0.07)], x, y, z, 14)
        self.P.lathe(base, X, [(0.12 * k, 0.07), (0.16 * k, 0.12), (0.26 * k, 0.36 * k), (0.27 * k, 0.5 * k), (0.2 * k, 0.68 * k), (0.09 * k, 0.76 * k), (0.08 * k, 0.8 * k)], x, y, z, 16, region=region)
        self.P.lathe(BRASS, X, [(0.09 * k, 0.8 * k), (0.03, 0.85 * k), (0.03, 1.0 * k)], x, y, z, 8)
        self.shade(X, x, y + 0.92 * k, z, 0.52 * k, 0.33 * k, 0.66 * k, seg=22)
        self.lamp(X, (x, y + 1.2 * k, z), power=power, r=0.2)
        self.halo(X, (x, y + 1.25 * k, z), 2.2 * k)

    def palm(self, X, h=3.6, pot=None, fronds=10, spread=0.55, region=None, green=1.0):
        """A parlour palm in a pot. `green`: how light its leaves are."""
        P, rnd = self.P, self.rnd
        P.lathe(pot or BRASS, X, [(0.0, 0.0), (0.42, 0.0), (0.46, 0.05), (0.62, 0.55), (0.66, 0.95), (0.6, 1.12), (0.64, 1.18), (0.58, 1.18), (0.54, 1.02), (0.0, 1.0)], 0, FLOOR_Y, 0, 20, region=region)
        P.lathe(M('plain', '#1a120c', 1.0), X, [(0.0, 1.07), (0.55, 1.03)][::-1], 0, FLOOR_Y, 0, 14)
        for i in range(fronds):
            az = 2 * math.pi * i / fronds * 2.4 + rnd.uniform(-0.3, 0.3)
            ring = i / fronds
            L = h * (0.72 + 0.3 * ring) * rnd.uniform(0.92, 1.05)
            up = math.radians(84 - 38 * (1 - ring) - rnd.uniform(0, 8))
            droop = L * (0.42 + 0.22 * (1 - ring))
            ca, sa = math.cos(az), math.sin(az)
            def rib(t):
                o = L * spread * 1.35 * t * math.cos(up) + droop * 0.42 * t * t
                return Vector((ca * (0.06 + o), FLOOR_Y + 1.05 + L * t * math.sin(up) - droop * t ** 3 * 0.75, sa * (0.06 + o)))
            pts = [rib(k / 9) for k in range(10)]
            g = rnd.uniform(0.85, 1.12) * green
            stem = M('plain', (0.22 * g, 0.34 * g, 0.12 * g), 0.55)
            P.tube(stem, X, pts, 0.028, 5)
            n = 15
            for k in range(n):
                t = 0.3 + 0.7 * k / (n - 1)
                p, q = rib(t), rib(min(1.0, t + 0.04))
                f = (q - p).normalized() if t < 0.97 else (rib(1.0) - rib(0.95)).normalized()
                side = Vector((-sa, 0, ca))
                long = L * 0.32 * (math.sin(math.pi * (0.18 + 0.78 * (t - 0.3) / 0.7)) ** 0.7)
                for s in (1, -1):
                    dr = (f * 0.75 + side * s * 0.8 + Vector((0, 0.12, 0))).normalized()
                    tip = p + dr * long - Vector((0, long * 0.26, 0))
                    mid = p + dr * long * 0.45 + Vector((0, long * 0.03, 0))
                    wid = f.cross(dr).cross(dr).normalized() * long * 0.075
                    c = g * rnd.uniform(0.85, 1.15)
                    leaf = M('leaf', (0.13 * c, 0.27 * c, 0.09 * c), 0.45)
                    nn = f.cross(dr) * (1 if s > 0 else -1)
                    nn = nn if nn.y > 0 else -nn
                    P.poly(leaf, X, [tuple(p), tuple(mid + wid), tuple(tip), tuple(mid - wid)], tuple(nn.normalized()))

    # ------------------------------------------------------------ things on shelves

    def books(self, X, x0, x1, y, front, deep, hmax=1.2):
        """A row of bound books. Sets share one binding; `books` is the sheet of 64 spines."""
        P, rnd = self.P, self.rnd
        x, last = x0, 0.0
        while x < x1 - 0.1:
            n = rnd.choice((1, 1, 2, 3, 5, 6, 8, 10))
            c = rnd.randrange(64)
            w0, h0, d0 = rnd.uniform(0.1, 0.19), rnd.uniform(0.62, 1.0) * hmax, rnd.uniform(0.7, 0.98) * deep
            for _ in range(n):
                w = w0 * rnd.uniform(0.94, 1.06)
                if x + w > x1:
                    x = x1
                    break
                h = h0 * rnd.uniform(0.985, 1.01)
                f = front - rnd.uniform(0.0, 0.05)
                u0, v0 = (c % 32) / 32, 0.5 if c < 32 else 0.0
                uv = lambda a, b: (u0 + (0.04 + 0.92 * a) / 32, v0 + (0.02 + 0.96 * b) / 2)
                m = M('books', rough=0.62)
                k = 3
                g = 0.004
                for i in range(k):
                    a, b = i / k, (i + 1) / k
                    bow = lambda t: w * 0.2 * (1 - (2 * t - 1) ** 2)
                    na, nb = ((2 * t - 1) * 0.62 for t in (a, b))
                    P.poly(m, X, [(x + g + (w - 2 * g) * a, y, f + bow(a)), (x + g + (w - 2 * g) * b, y, f + bow(b)), (x + g + (w - 2 * g) * b, y + h, f + bow(b)), (x + g + (w - 2 * g) * a, y + h, f + bow(a))],
                           [(na, 0, 1), (nb, 0, 1), (nb, 0, 1), (na, 0, 1)], [uv(a, 0), uv(b, 0), uv(b, 1), uv(a, 1)])
                flat = [uv(0.12, 0.5)] * 4
                if h > last + 0.03:
                    P.poly(m, X, [(x + g, y + last, f - d0), (x + g, y + last, f), (x + g, y + h, f), (x + g, y + h, f - d0)], (-1, 0, 0), flat)
                if last > h + 0.03:
                    P.poly(m, X, [(x - g, y + h, f - d0), (x - g, y + h, f), (x - g, y + last, f), (x - g, y + last, f - d0)], (1, 0, 0), flat)
                if y + h < 5.5:
                    P.quad(CREAM, X, (x + 0.02, y + h - 0.015, f - d0), (x + w - 0.02, y + h - 0.015, f - d0), (x + w - 0.02, y + h - 0.015, f), (x + 0.02, y + h - 0.015, f), None, (0, 1, 0))
                last = h
                x += w
        P.poly(M('books', rough=0.62), X, [(x, y, front - deep * 0.8), (x, y, front), (x, y + last, front), (x, y + last, front - deep * 0.8)], (1, 0, 0), [(0.004, 0.75)] * 4)

    def stack(self, X, x, y, z, n=4):
        """A few books lying flat."""
        P, rnd = self.P, self.rnd
        for _ in range(n):
            c = rnd.randrange(64)
            w, h, d = rnd.uniform(0.8, 1.05), rnd.uniform(0.1, 0.17), rnd.uniform(0.62, 0.78)
            T = X.at(x, y, z, yaw=rnd.uniform(-0.12, 0.12))
            u0, v0 = (c % 32) / 32, 0.5 if c < 32 else 0.0
            uv = [(u0 + a / 32, v0 + b / 2) for a, b in ((0.96, 0.02), (0.96, 0.98), (0.04, 0.98), (0.04, 0.02))]
            m = M('books', rough=0.6)
            P.poly(m, T, [(-w / 2, 0, d / 2), (w / 2, 0, d / 2), (w / 2, h, d / 2), (-w / 2, h, d / 2)], (0, 0, 1), [(uv[0][0], uv[0][1]), (uv[1][0], uv[1][1]), (uv[2][0], uv[2][1]), (uv[3][0], uv[3][1])])
            flat = [(u0 + 0.12 / 32, v0 + 0.25)] * 4
            P.poly(m, T, [(-w / 2, h, d / 2), (w / 2, h, d / 2), (w / 2, h, -d / 2), (-w / 2, h, -d / 2)], (0, 1, 0), flat)
            for s in (-1, 1):
                P.quad(CREAM, T, (s * w / 2 * 0.99, 0.01, -d / 2), (s * w / 2 * 0.99, 0.01, d / 2), (s * w / 2 * 0.99, h - 0.01, d / 2), (s * w / 2 * 0.99, h - 0.01, -d / 2), None, (s, 0, 0))
            y += h
        return y

    def vase(self, X, kind, m, x, y, z, h=1.2, region=None, seg=15, stand=True):
        prof = VASES[kind]
        if stand:
            r = max(p[0] for p in prof[:4]) * 1.2 * h
            self.P.lathe(EBONY, X, [(r * 0.8, 0.0), (r, 0.02), (r, 0.06), (r * 0.86, 0.09), (0.0, 0.09)], x, y, z, 12)
            y += 0.09
        self.P.lathe(m, X, prof, x, y, z, seg, h, 60, region=region)

    def bottles(self, X, x0, x1, y, z, rows=2):
        """Bottles shoulder to shoulder, the back row a little higher in tone."""
        P, rnd = self.P, self.rnd
        glass = ['#4a2206', '#5e2c06', '#7e4a10', '#0d3018', '#8a5a18', '#6a360c', '#a89a78', '#300806', '#0e2c3a', '#3a1c08', '#0b2614']
        shapes = ([(0.13, 0.0), (0.13, 0.58), (0.05, 0.74), (0.045, 1.0), (0.0, 1.01)],
                  [(0.15, 0.0), (0.15, 0.46), (0.05, 0.66), (0.05, 0.86), (0.072, 0.88), (0.066, 0.95), (0.0, 0.955)],
                  [(0.1, 0.0), (0.18, 0.2), (0.14, 0.44), (0.05, 0.6), (0.045, 0.82), (0.08, 0.84), (0.08, 0.92), (0.0, 0.925)],
                  [(0.12, 0.0), (0.12, 0.7), (0.05, 0.86), (0.05, 1.05), (0.0, 1.06)])
        for r in range(rows):
            x = x0 + rnd.uniform(0.05, 0.2)
            while x < x1 - 0.12:
                s = rnd.choice(shapes)
                k = rnd.uniform(0.92, 1.12)
                c = rnd.choice(glass)
                zz = z - r * 0.36 + rnd.uniform(-0.03, 0.03)
                P.lathe(M('plain', c, 0.08), X, s, x, y, zz, 8, k, 50)
                if rnd.random() < 0.8:
                    w = max(p[0] for p in s) + 0.004
                    P.lathe(M('plain', rnd.choice(('#efe3c4', '#e8d9b0', '#1c1a18', '#7a1712', '#d8b46a')), 0.7), X, [(w, 0.16), (w, 0.4)], x, y, zz, 5, k, arc=(math.radians(15), math.radians(165)))
                x += rnd.uniform(0.3, 0.44)


VASES = {
    'meiping': [(0.2, 0.0), (0.22, 0.03), (0.2, 0.1), (0.24, 0.3), (0.31, 0.47), (0.36, 0.62), (0.4, 0.8), (0.385, 0.88), (0.34, 0.95), (0.25, 1.0), (0.16, 1.03), (0.11, 1.06), (0.12, 1.14), (0.15, 1.16), (0.11, 1.15)],
    'jar': [(0.24, 0.0), (0.26, 0.03), (0.3, 0.15), (0.37, 0.28), (0.42, 0.42), (0.43, 0.6), (0.4, 0.71), (0.34, 0.8), (0.22, 0.86), (0.22, 0.9), (0.25, 0.92), (0.25, 0.95), (0.18, 1.02), (0.06, 1.08), (0.07, 1.13), (0.0, 1.16)],
    'bottle': [(0.2, 0.0), (0.22, 0.03), (0.3, 0.16), (0.36, 0.34), (0.345, 0.44), (0.3, 0.52), (0.21, 0.61), (0.14, 0.68), (0.1, 0.78), (0.09, 0.9), (0.09, 1.1), (0.13, 1.18), (0.1, 1.17)],
    'gu': [(0.22, 0.0), (0.24, 0.04), (0.16, 0.2), (0.14, 0.4), (0.2, 0.5), (0.2, 0.58), (0.14, 0.68), (0.16, 0.9), (0.23, 1.05), (0.34, 1.18), (0.31, 1.18)],
    'moon': [(0.16, 0.0), (0.18, 0.04), (0.14, 0.1), (0.3, 0.22), (0.38, 0.33), (0.42, 0.45), (0.42, 0.62), (0.38, 0.74), (0.3, 0.84), (0.12, 0.96), (0.09, 1.08), (0.12, 1.14), (0.1, 1.13)],
    'bowl': [(0.2, 0.0), (0.2, 0.05), (0.26, 0.08), (0.36, 0.15), (0.44, 0.24), (0.52, 0.42), (0.54, 0.46), (0.5, 0.45), (0.4, 0.26), (0.0, 0.12)],
}


def lotus(P, m, X, r):
    """The club's lotus in relief: three rows of petals over a stem line, facing the room from z = 0."""
    for row, (ln, w, lift, angles) in enumerate(((1.0, 0.36, 0.0, (-72, -48, -24, 0, 24, 48, 72)), (0.76, 0.32, 0.035, (-58, -36, -12, 12, 36, 58)), (0.52, 0.28, 0.07, (-34, 0, 34)))):
        for a in angles:
            t = math.radians(a)
            d, s = (math.sin(t), math.cos(t)), (math.cos(t), -math.sin(t))
            L = r * ln * (1 - 0.18 * abs(a) / 90)
            n = 5
            mid = [(d[0] * L * k / n, d[1] * L * k / n) for k in range(n + 1)]
            half = [r * w * 0.5 * (math.sin(math.pi * (k / n) ** 0.8) ** 0.8 if 0 < k < n else 0.0) for k in range(n + 1)]
            crest = [r * (lift + 0.1 * math.sin(math.pi * min(1, 0.15 + k / n * 0.85)) + 0.02) for k in range(n + 1)]
            for side in (1, -1):
                for k in range(n):
                    e = lambda i: (mid[i][0] + side * s[0] * half[i], mid[i][1] + side * s[1] * half[i], r * lift)
                    c = lambda i: (mid[i][0], mid[i][1], crest[i])
                    out = (side * s[0] * 0.55, side * s[1] * 0.55, 1)
                    P.poly(m, X, [c(k), e(k), e(k + 1), c(k + 1)], [(side * s[0] * 0.25, side * s[1] * 0.25, 1), out, out, (side * s[0] * 0.25, side * s[1] * 0.25, 1)])


def stool(R, X):
    """A bar stool: a buttoned leather seat on four brass legs with a foot ring."""
    F = X.at(0, FLOOR_Y, 0)
    R.S.lathe(LEATHER, F, [(0.58, 2.2), (0.64, 2.28), (0.64, 2.42), (0.56, 2.52), (0.3, 2.56), (0.0, 2.54)], seg=20, hard=70)
    R.P.lathe(BRASS, F, [(0.0, 2.12), (0.59, 2.12), (0.61, 2.16), (0.59, 2.2)], seg=20)
    for i in range(4):
        a = math.pi / 4 + i * math.pi / 2
        c, s = math.cos(a), math.sin(a)
        R.P.tube(BRASS, F, [(0.62 * c, 0.0, 0.62 * s), (0.42 * c, 2.14, 0.42 * s)], 0.045, 7)
    R.P.tube(BRASS, F, [(0.56 * math.cos(t), 0.7, 0.56 * math.sin(t)) for t in (2 * math.pi * i / 20 for i in range(20))], 0.035, 6, closed=True)


def console(R, X, w):
    """A half-table against the wall: a marble top on two brass scrolls."""
    F = X.at(0, FLOOR_Y, 0)
    R.S.block(MARBLE, F, -w / 2, w / 2, 2.42, 2.55, 0.0, 1.25, 0.04, 'x', 'z-')
    R.S.block(DEEP, F, -w / 2 + 0.12, w / 2 - 0.12, 2.12, 2.42, 0.0, 1.1, 0.03, 'x', 'z-y+')
    for s in (-1, 1):
        x = s * (w / 2 - 0.3)
        path = [(x, 2.12, 0.95), (x, 1.75, 1.05), (x, 1.3, 0.92), (x, 0.8, 0.6), (x, 0.35, 0.55), (x, 0.0, 0.8)]
        R.P.tube(BRASS, F, path, 0.065, 8)
    R.P.tube(BRASS, F, [(-w / 2 + 0.3, 0.5, 0.56), (w / 2 - 0.3, 0.5, 0.56)], 0.035, 6)


def bench(R, X, w, d, leather=LEATHER, rail=DEEP):
    """A long leather bench on brass feet, buttoned in squares."""
    F = X.at(0, FLOOR_Y, 0)
    n = round(w / 0.55)
    def fn(u, v):
        x, z = u * n, v * 3
        h = (abs(math.sin(math.pi * x)) * abs(math.sin(math.pi * z))) ** 0.4
        e = min(1, min(u, 1 - u) * w / 0.14) ** 0.5 * min(1, min(v, 1 - v) * d / 0.14) ** 0.5
        return -w / 2 + u * w, 1.0 + 0.22 * e + 0.06 * h * e, -d / 2 + v * d
    R.S.grid(leather, F, fn, n * 6, 18, w, d, (0, 1, 0))
    R.S.run(leather, F, [(0.0, 0.62), (0.03, 0.65), (0.03, 0.95), (0.0, 1.0)], [(-w / 2, -d / 2), (-w / 2, d / 2), (w / 2, d / 2), (w / 2, -d / 2)], (None, None))
    R.S.run(rail, F, [(-0.04, 0.45), (-0.04, 0.62)], [(-w / 2, -d / 2), (-w / 2, d / 2), (w / 2, d / 2), (w / 2, -d / 2)], (None, None))
    for sx in (-1, 0, 1):
        for sz in (-1, 1):
            R.P.lathe(BRASS, F, [(0.05, 0.0), (0.07, 0.04), (0.05, 0.1), (0.09, 0.45)], sx * (w / 2 - 0.25), 0, sz * (d / 2 - 0.2), 10)
