"""What stands about in the emperor's hall (see lit_imperial.py): dragons that climb a column, cranes and elephants of enamel,
censers, silk lanterns, golden bells. Each is a few smooth skins over rows of points, its light taken at the corners."""
import math

from mathutils import Matrix, Vector

from lit_kit import M, X
from lit_set import horn

TAU = 2 * math.pi
GOLD = M('plain', '#dcae52', 0.25, 1.0)
OLD = M('plain', '#b4853a', 0.33, 1.0)
GILT = M('plain', '#cf9b3c', 0.36)                  # leaf over carved wood: broad pieces, which would mirror only the dark
WHITE = M('plain', '#f3ead2', 0.4)
PUPIL = M('plain', '#160e0a', 0.2)
IRIS = M('plain', '#c9761a', 0.2)
MOUTH = M('plain', '#a3231a', 0.5)
CORAL = M('plain', '#c2301e', 0.3)
TEAL = M('plain', '#1f7f8c', 0.26)
LAPIS = M('plain', '#1d4796', 0.26)
WOODR = M('timber', '#6d2b1b', 0.7)


def frame_at(V, p, fwd, up=(0, 1, 0), k=1.0):
    """A placement at p whose z looks along `fwd`."""
    z = Vector(fwd).normalized()
    x = Vector(up).cross(z).normalized()
    y = z.cross(x)
    m = Matrix.Identity(4)
    for i in range(3):
        m[i][0], m[i][1], m[i][2], m[i][3] = x[i] * k, y[i] * k, z[i] * k, p[i]
    return X(V.m @ m)


def skin(B, m, V, G, closed=True, shade=None, out=None, uvs=None, wrap=None):
    """A smooth surface over rows of points. `closed`: each row is a ring. `shade`(i, j) is how bright the finish is there, or a
    colour of its own. `out`: a way that it faces in its middle, where it is open. `uvs`(i, j): its place on a picture. `wrap` (a picture's place, n):
    the picture goes once round each `n` rows."""
    n, k = len(G), len(G[0])
    Q = [[Vector(p) for p in row] for row in G]
    mid = [sum(row, Vector()) / k for row in Q]

    def nrm(i, j):
        a = Q[min(i + 1, n - 1)][j] - Q[max(i - 1, 0)][j]
        b = Q[i][(j + 1) % k] - Q[i][j - 1] if closed else Q[i][min(j + 1, k - 1)] - Q[i][max(j - 1, 0)]
        return a.cross(b)
    N = [[nrm(i, j) for j in range(k)] for i in range(n)]
    if closed:
        s = sum(N[i][j].normalized().dot(Q[i][j] - mid[i]) for i in range(n) for j in range(k))
    else:
        s = N[n // 2][k // 2].dot(Vector(out))
    sign = -1 if s < 0 else 1
    for i in range(n):
        for j in range(k):
            if N[i][j].length < 1e-9:                                     # the point it ends in
                N[i][j] = (mid[i] - mid[i - 1 if i else 1]).normalized() * sign
            N[i][j] = N[i][j].normalized() * sign
    L, W = [0.0], [0.0]
    for i in range(1, n):
        L.append(L[-1] + max((Q[i][j] - Q[i - 1][j]).length for j in range(0, k, max(1, k // 4))))
    w = max(range(n), key=lambda i: max((p - mid[i]).length for p in Q[i]))
    for j in range(1, k + 1):
        W.append(W[-1] + (Q[w][j % k] - Q[w][j - 1]).length)
    c, jx = B.chart(m.dens), B.jit()
    base = m.tint
    for i in range(n - 1):
        for j in range(k if closed else k - 1):
            ids = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]
            pts, keep = [], []
            for a, b in ids:
                p = Q[a][b % k]
                if not any((p - q).length < 1e-6 for q in pts):
                    pts.append(p), keep.append((a, b))
            if len(pts) < 3:
                continue
            lay = [(L[a], W[b]) for a, b in keep]
            if wrap:
                (u0, v0, u1, v1), of = wrap
                uv = [(u0 + (u1 - u0) * (.004 + .992 * b / k), v0 + (v1 - v0) * (.01 + .98 * (i % of + a - i) / of)) for a, b in keep]
            else:
                uv = [uvs(a, b) for a, b in keep] if uvs else [(u + jx[0], v + jx[1]) for u, v in lay]
            n0 = len(B.tint)
            B.poly(m, V, pts, [N[a][b % k] for a, b in keep], uv, c, lay)
            if shade:
                at = [V(p) for p in pts]
                for q in range(n0, len(B.tint)):
                    e = min(range(len(at)), key=lambda e: (Vector(B.pos[q]) - at[e]).length_squared)
                    v = shade(*keep[e])
                    B.tint[q] = tuple(min(1.0, base[h] * v) for h in range(3)) if isinstance(v, (int, float)) else v


def loft(B, m, V, rows, seg=10, shade=None, sq=1.0, **kw):
    """A body through rings (x, y, z, half its width, half its height) that stand across the way they follow. `sq` below 1 makes
    them squarer."""
    C = [Vector(r[:3]) for r in rows]
    G = []
    for i, r in enumerate(rows):
        t = (C[min(i + 1, len(C) - 1)] - C[max(i - 1, 0)]).normalized()
        a = Vector((1, 0, 0))
        a = (a - t * a.dot(t)).normalized()
        b = t.cross(a)
        b = b if b.y > -0.001 else -b
        row = []
        for j in range(seg):
            c, s = math.cos(TAU * j / seg), math.sin(TAU * j / seg)
            c, s = math.copysign(abs(c) ** sq, c), math.copysign(abs(s) ** sq, s)
            row.append(C[i] + a * c * r[3] + b * s * r[4])
        G.append(row)
    skin(B, m, V, G, True, shade, **kw)


def both(B, m, V, pts, nrm):
    """A thin leaf, seen from either side."""
    n = Vector(nrm)
    B.poly(m, V, pts, tuple(n))
    B.poly(m, V, pts[::-1], tuple(-n))


def prism(B, m, V, prof, n=6, a0=0.0, skip=(), arc=None):
    """Turned work with `n` flat sides: (how far out the middle of a side lies, height) from the bottom up."""
    k = 1 / math.cos(math.pi / n)
    for i in range(n) if arc is None else arc:
        a, b = a0 + TAU * (i - 0.5) / n, a0 + TAU * (i + 0.5) / n
        m_ = (a + b) / 2
        for q, ((r0, y0), (r1, y1)) in enumerate(zip(prof, prof[1:])):
            if q in skip:
                continue
            pts = [(r0 * k * math.sin(a), y0, r0 * k * math.cos(a)), (r0 * k * math.sin(b), y0, r0 * k * math.cos(b)),
                   (r1 * k * math.sin(b), y1, r1 * k * math.cos(b)), (r1 * k * math.sin(a), y1, r1 * k * math.cos(a))]
            if r0 < 1e-6:
                pts = pts[1:]
            elif r1 < 1e-6:
                pts = pts[:3]
            h = (y1 - y0, r0 - r1)
            B.poly(m, V, pts, (math.sin(m_) * h[0], h[1], math.cos(m_) * h[0]))


def corners(n=6, a0=0.0, r=1.0):
    """Where the corners of such a piece stand, and which way they point."""
    k = 1 / math.cos(math.pi / n)
    return [(r * k * math.sin(a), r * k * math.cos(a), a) for a in (a0 + TAU * (i + 0.5) / n for i in range(n))]


# ------------------------------------------------------------ dragons

def flame(P, V, a, d, e, up, L, w, m):
    """A lick of flame, folded along its middle: from `a` along `d`, as wide as `w` along `e`, dark at its root and light at its
    tip."""
    a, d, e, up = (Vector(v) for v in (a, d, e, up))
    d, e = d.normalized(), e.normalized()
    c = a + d * L * .46 + up * w * .34
    tip = a + d * L + e * w * .10
    p, q = a - e * w * .5, a + e * w * .5
    p1, q1 = a + d * L * .40 - e * w * .62, a + d * L * .48 + e * w * .50
    for pts, side in (([p, p1, tip, c], -1), ([q, c, tip, q1], 1)):
        n0 = len(P.tint)
        P.poly(m, V, pts + ([] if side < 0 else []), tuple(up + e * side * .55))
        at = [V(v) for v in pts]
        for k in range(n0, len(P.tint)):
            i = min(range(4), key=lambda i: (Vector(P.pos[k]) - at[i]).length_squared)
            g = {0: .52, 1: .84, 2: 1.34, 3: 1.12}[i] if side < 0 else {0: .52, 1: 1.12, 2: 1.34, 3: .84}[i]
            P.tint[k] = tuple(min(1.0, v * g) for v in m.tint)


def head(P, V, m=GILT, fine=True, mane=None, tongue=True, hide=None):
    """A dragon's head, a pace long, looking along z: brows like flames, antlers, a mane, whiskers. `hide`: where the picture of
    its scales lies."""
    mane = mane or m
    dark, lite = m.stain(0.80), m.stain(1.16)
    s8 = 10 if fine else 8
    dim = lambda i, j: 1.0 if hide else (1.10 if (i + j) % 2 else 0.86)
    loft(P, M('art', '#ffffff', .36) if hide else m, V, [(0, -0.02, -0.55, .20, .20), (0, 0.02, -0.34, .27, .27), (0, 0.06, -0.12, .315, .30), (0, 0.065, 0.02, .305, .27)], s8, dim, **(dict(wrap=(hide, 3)) if hide else {}))
    deep = lambda i, j: (.70 if i in (0, 3) else 1.0) * (1.12 if j in (2, 3) else .92 if j < 6 else .78)
    loft(P, m, V, [(0, 0.065, 0.02, .300, .265), (0, 0.045, 0.13, .255, .205), (0, 0.02, 0.24, .205, .155), (0, 0.00, 0.33, .180, .120), (0, 0.00, 0.42, .188, .124), (0, 0.015, 0.52, .205, .138), (0, 0.00, 0.61, .15, .09), (0, -0.01, 0.64, 0, 0)], s8, deep)
    loft(P, dark, V, [(0, -0.20, -0.16, .16, .08), (0, -0.25, 0.06, .165, .075), (0, -0.315, 0.28, .145, .06), (0, -0.345, 0.44, .115, .055), (0, -0.33, 0.52, 0, 0)], 6)
    P.poly(MOUTH, V, [(-.14, -.10, .0), (.14, -.10, .0), (.13, -.27, .30), (-.13, -.27, .30)], (0, .6, .8))
    P.poly(MOUTH, V, [(-.15, -.12, .44), (.15, -.12, .44), (.16, -.10, .02), (-.16, -.10, .02)], (0, -1, .1))
    if tongue:
        horn(P, M('plain', '#d8482f', 0.35), V, [(0, -.20, .08), (0, -.22, .36), (0, -.17, .56)], [.07, .06, .012], 5, 3)
    for s in (-1, 1):
        P.ball(WHITE, V, s * .180, .170, .165, .070, 7 if fine else 5, 4)
        P.ball(IRIS, V, s * .196, .166, .205, .041, 6, 4)
        P.ball(PUPIL, V, s * .204, .164, .229, .022, 5, 3)
        horn(P, lite, V, [(s * .045, .215, .235), (s * .15, .262, .195), (s * .27, .335, .07), (s * .33, .43, -.06)], [.040, .060, .052, .010], 6, 5)   # a brow, fierce
        horn(P, m, V, [(s * .10, .105, .245), (s * .20, .088, .205), (s * .28, .13, .10)], [.018, .034, .014], 5, 3)
        if fine:                                                         # and the flames that spring from it
            for q, L in ((.30, .26), (.62, .32), (.92, .26)):
                flame(P, V, (s * (.06 + .24 * q), .25 + .10 * q, .20 - .20 * q), (s * (.10 + .4 * q), .75, -.72), (s * .8, -.2, .3), (0, .5, .8), L, .09, mane)
        P.ball(lite, V, s * .085, .120, .535, .065, 6, 4, .8)               # a nostril
        horn(P, lite, V, [(s * .11, .29, -.06), (s * .17, .50, -.26), (s * .24, .66, -.52), (s * .20, .86, -.70)], [.058, .050, .036, .010], 5, 5 if fine else 3)
        horn(P, lite, V, [(s * .20, .56, -.36), (s * .32, .74, -.34)], [.036, .008], 4, 2)
        flame(P, V, (s * .28, .16, -.12), (s * .62, .22, -.62), (0, 1, .1), (s * .3, .1, 1), .44, .17, dark)      # an ear
        for y, z, L in ((-.02, .10, .34), (-.12, .0, .40)):                  # what grows from its cheeks
            flame(P, V, (s * .24, y, z), (s * .52, -.10, -.80), (0, 1, 0), (s * 1, 0, .4), L, .15, mane)
        if fine:
            horn(P, lite, V, [(s * .15, .0, .56), (s * .34, -.02, .70), (s * .50, -.16, .62), (s * .56, -.36, .44), (s * .50, -.50, .34)], [.020, .017, .013, .008, .003], 4, 7)
        for x, z, h in ((.135, .50, .13), (.155, .34, .07), (.155, .22, .06)):  # its teeth
            P.lathe(WHITE, V, [(0.0, -h), (.020 if h < .1 else .026, 0.0)], s * x, -.10, z, 4)
        for x, z, h in ((.095, .46, .09), (.125, .32, .06)):
            P.lathe(WHITE, V, [(.018, 0.0), (0.0, h)], s * x, -.30 + (.46 - z) * .2, z, 4)
    n = 13 if fine else 7
    for i in range(n):                                                    # the mane
        a = -2.55 + 5.1 * i / (n - 1)
        d, e = Vector((math.sin(a), math.cos(a), 0)), Vector((math.cos(a), -math.sin(a), 0))
        long = .74 + .20 * (i % 2)
        flame(P, V, d * .24 + Vector((0, .02, -.24 - .06 * (i % 2))), d * (.52 - .12 * (i % 2)) + Vector((0, 0, -1)), e, d * .9 + Vector((0, 0, .5)), long, .23, mane)
    for x in (-.07, 0, .07):                                              # and the beard
        flame(P, V, (x, -.36, .34), (x * 1.2, -1, -.55), (1, 0, 0), (0, -.3, 1), .32 + .08 * (x == 0), .09, mane)


def leg(P, V, pts, r, m=GILT, up=(0, 0, 1), spread=1.0):
    """A leg along points, five claws on it. `up`: the back of the foot."""
    pts = [Vector(p) for p in pts]
    horn(P, m, V, pts, [r, r * .92, r * .60, r * .46], 6, 5)
    f = pts[-1]
    d = (pts[-1] - pts[-2]).normalized()
    u = Vector(up)
    u = (u - d * u.dot(d)).normalized()
    b = d.cross(u)
    P.ball(m.stain(1.08), V, *f, r * .62, 6, 4)
    for q, a in enumerate((-1.15, -.45, .28, 1.0, 2.9)):
        c = d * math.cos(a * spread) + b * math.sin(a * spread)
        L = r * (1.75 if q < 4 else 1.15)
        horn(P, m.stain(1.2), V, [f + c * r * .3, f + c * L * .62 + u * r * .42, f + c * L - u * r * .10], [r * .27, r * .20, r * .02], 4, 2)


def serpent(P, V, C, out, R, m=GILT, seg=8, fin=1.0, fins=None, hide=None, of=4):
    """A scaled body along points, its back turned the way of `out`, and the comb that stands on it. The way it goes, the way of
    its back and of its side at each point."""
    C = [Vector(c) for c in C]
    n = len(C)
    fr = []
    for i in range(n):
        t = (C[min(i + 1, n - 1)] - C[max(i - 1, 0)]).normalized()
        a = Vector(out[i])
        a = (a - t * a.dot(t)).normalized()
        fr.append((C[i], t, a, t.cross(a)))
    G = [[c + (a * math.cos(TAU * j / seg) + b * math.sin(TAU * j / seg)) * R[i] for j in range(seg)] for i, (c, t, a, b) in enumerate(fr)]
    if hide:
        skin(P, M('art', '#ffffff', .36), V, G, True, wrap=(hide, of))
    else:
        skin(P, m, V, G, True, lambda i, j: 1.20 if (i + j) % 2 else 0.74)
    fm = fins or m.stain(1.12)
    for i in range(1, n - 1):
        (p, t, a, b), (q, t1, a1, _) = fr[i], fr[i + 1]
        h = R[i] * .85 * fin
        p, q = p + a * R[i] * .90, q + a1 * R[i + 1] * .90
        both(P, fm, V, [p, q, (p + q) / 2 + a * h - t * h * .55], tuple(b))
    return fr


def climber(P, V, rc, y0, y1, turns=2.7, hand=1, a1=0.0, k=1.0, m=GILT, steps=78, reach=1.05, hide=None):
    """A dragon coiled up a column of radius `rc`, its head thrust out toward `a1` (0: along z)."""
    C, out, R = [], [], []
    for i in range(steps + 1):
        u = i / steps
        a = a1 - hand * TAU * turns * (1 - u) ** 1.02
        w = max(0.0, (u - 0.90) / 0.10)
        r = k * (0.055 + 0.215 * math.sin(math.pi * min(1.0, u * 1.02) ** 0.80) ** 0.75 * (1 - 0.18 * w))
        far = rc + r * 0.80 + reach * w ** 1.5
        y = y0 + (y1 - y0) * (u + 0.018 * math.sin(u * 21)) + 0.35 * k * math.sin(math.pi * w) * 0.6
        C.append((far * math.sin(a), y, far * math.cos(a)))
        out.append((math.sin(a) * (1 - w), w * 1.4 + 0.10, math.cos(a) * (1 - w)))
        R.append(r)
    fr = serpent(P, V, C, out, R, m, hide=hide)
    c, t, a, b = fr[-1]
    head(P, frame_at(V, c + t * 0.42 * k, t + Vector((0, -0.12, 0)), a, 0.98 * k), m, hide=hide)
    for u, s in ((0.30, 1), (0.42, -1), (0.68, 1), (0.80, -1)):              # four legs that hold on to the column
        i = round(u * steps)
        c, t, a, b = fr[i]
        a_ = math.atan2(c.x, c.z)
        on = lambda da, y, d: Vector(((rc + d) * math.sin(a_ + da), y, (rc + d) * math.cos(a_ + da)))
        up = 1 if s > 0 else -1
        y = c.y
        leg(P, V, [c + a * R[i] * .3, on(0.16 * hand, y + up * .34 * k, .42 * k), on(0.42 * hand, y + up * .56 * k, .26 * k), on(0.62 * hand, y + up * .82 * k, .13 * k)], .135 * k, m, tuple(on(0.62 * hand, 0, 1) - on(0.62 * hand, 0, 0)))
        for q in range(3):                                               # flames at its shoulder
            p = c + b * up * R[i] * .7 + a * R[i] * .5
            flame(P, V, p - t * .04 * q * k, -t + b * up * (.25 + .35 * q) + a * .2, a.cross(t), a, (.52 + .08 * q) * k, .17 * k, m)
    c, t, a, b = fr[0]                                                    # the tail: a tuft of blades
    for q in range(5):
        w = (q - 2) * .42
        d = -t * math.cos(w) + Vector((0, 1, 0)) * math.sin(w) * .8
        flame(P, V, c, d, d.cross(a), a, (.74 - .10 * (q % 2)) * k, .16 * k, m)


# ------------------------------------------------------------ beasts and birds

def crane(R, V, k=1.0, body=TEAL, base=None):
    """A crane of enamel on a rock of gold, a candle on the lotus it holds."""
    P = R.P
    T = V.at(0, 0, 0, scale=k)
    P.lathe(base or GOLD, T, [(.60, 0), (.62, .06), (.52, .13), (.40, .20), (.44, .34), (.52, .42), (.40, .50), (.0, .52)], seg=14, hard=50)
    for s, z in ((-1, .06), (1, -.10)):
        horn(P, GOLD, T, [(s * .11, .50, z), (s * .12, 1.15, z - .05), (s * .12, 1.24, z - .06), (s * .11, 1.86, z + .02)], [.034, .028, .046, .060], 5, 6)
        for a in (-.7, 0, .7):
            horn(P, GOLD, T, [(s * .11, .53, z), (s * .11 + .20 * math.sin(a), .525, z + .20 * math.cos(a))], [.022, .010], 3, 1)
    loft(P, body, T, [(0, 1.98, -.86, 0, 0), (0, 2.00, -.74, .09, .06), (0, 2.02, -.48, .24, .20), (0, 2.08, -.14, .34, .33), (0, 2.20, .20, .33, .36), (0, 2.42, .44, .21, .27), (0, 2.66, .55, .13, .16)], 10,
         lambda i, j: 1.25 if (i + j) % 2 else 0.86)
    horn(P, body.stain(1.12), T, [(0, 2.50, .47), (0, 2.96, .70), (0, 3.44, .54), (0, 3.88, .48), (0, 4.16, .62)], [.18, .115, .085, .078, .085], 7, 9)
    P.ball(body.stain(1.2), T, 0, 4.22, .68, .125, 8, 5, .86)
    P.ball(CORAL, T, 0, 4.325, .655, .066, 6, 4, .7)
    horn(P, GOLD, T, [(0, 4.22, .76), (0, 4.18, 1.18)], [.046, .008], 5, 2)
    for s in (-1, 1):
        P.ball(PUPIL, T, s * .105, 4.25, .735, .02, 4, 3)
        G = []                                                           # a folded wing: long feathers, gold between them
        for i in range(7):
            u = i / 6
            G.append([(s * (.375 * math.cos((v - .30) * 1.15) * (1 - .60 * u) + .012), 2.50 - .34 * u - .50 * v * (1 - .50 * u) - .06 * u * u, .40 - 1.42 * u + .10 * v) for v in (0, .25, .5, .75, 1)])
        skin(P, M('plain', '#ffffff', 0.3), T, G, False, lambda i, j: [(.86, .67, .30), (.14, .44, .56), (.10, .26, .56), (.86, .67, .30), (.60, .16, .12), (.12, .38, .50), (.10, .24, .50)][i] if j != 4 else (.80, .60, .25), out=(s, .2, 0))
    horn(P, GOLD, T, [(0, 4.17, 1.04), (0, 4.42, 1.22), (0, 4.80, 1.16)], [.018, .018, .022], 4, 4)
    P.lathe(GOLD, T, [(.03, 0), (.14, .05), (.17, .11), (.13, .08), (.0, .07)], 0, 4.79, 1.16, 9, hard=60)
    P.lathe(CORAL, T, [(.052, 0), (.052, .30), (.0, .31)], 0, 4.86, 1.16, 7)
    R.flames.append((*(round(v, 3) for v in T((0, 5.17, 1.16))), .16 * k)) if hasattr(R, 'flames') else None
    R.halo(T, (0, 5.26, 1.16), 1.3 * k, '#ff9c46', 0.6)
    return T((0, 5.3, 1.16))


def elephant(R, pic_at, V, k=1.0, skin_='#bfccb4', vase=None):
    """An elephant of pale jade with a vase on its back: peace over the realm. `pic_at`(name): where a picture lies."""
    P = R.P
    T = V.at(0, 0, 0, scale=k)
    J = M('plain', skin_, 0.24)
    P.block(CORAL.stain(.62), T, -.92, .92, 0, .16, -1.30, 1.30, .03, 'x', 'y-')
    P.block(GOLD, T, -.86, .86, .16, .22, -1.24, 1.24, .02, 'x', 'y-')
    Y = .22
    T = T.at(0, Y, 0)
    loft(P, J, T, [(0, 1.46, -1.04, 0, 0), (0, 1.44, -.98, .26, .34), (0, 1.44, -.80, .52, .56), (0, 1.46, -.46, .64, .66), (0, 1.44, .0, .67, .68), (0, 1.50, .40, .63, .66), (0, 1.58, .70, .47, .54), (0, 1.66, .92, .34, .42)], 14,
         lambda i, j: 1.0 - .10 * (j % 7 > 4))
    for s in (-1, 1):
        for z, r in ((-.60, .235), (.46, .225)):
            P.lathe(J, T, [(r * 1.12, 0), (r * 1.14, .10), (r * .92, .24), (r * .90, .60), (r * 1.12, 1.10)], s * .36, 0, z, 10)
            P.lathe(GOLD, T, [(r * 1.0, .30), (r * 1.10, .335), (r * 1.0, .37)], s * .36, 0, z, 10)
    loft(P, J, T, [(0, 1.72, .80, .30, .40), (0, 1.84, .98, .39, .47), (0, 1.90, 1.16, .375, .46), (0, 1.80, 1.32, .30, .38), (0, 1.62, 1.44, .215, .26), (0, 1.46, 1.50, .16, .16)], 12)
    for s in (-1, 1):                                                     # the two domes of its brow
        P.ball(J.stain(1.04), T, s * .155, 2.20, 1.08, .20, 9, 6, .9)
    horn(P, J, T, [(0, 1.58, 1.44), (0, 1.18, 1.62), (0, .74, 1.62), (0, .38, 1.56), (0, .20, 1.72), (0, .32, 1.90)], [.175, .135, .108, .092, .076, .058], 8, 14)
    for s in (-1, 1):
        horn(P, WHITE, T, [(s * .20, 1.44, 1.46), (s * .30, 1.20, 1.76), (s * .28, 1.26, 2.06)], [.058, .044, .006], 6, 5)
        P.ball(PUPIL, T, s * .335, 1.86, 1.36, .036, 5, 3)
        G = [[(s * (.34 + .62 * u * (1 - .30 * v * v)), 2.16 - .10 * u + .10 * math.sin(3.0 * u) - v * (1.02 - .36 * u * u), .98 - .30 * u + .12 * math.sin(v * 3.1) - .10 * v) for v in (0, .2, .45, .72, 1)] for u in (0, .28, .56, .82, 1)]
        skin(P, J, T, G, False, lambda i, j: 1.10 if i == 4 or j in (0, 4) else .84, out=(s * .35, 0, .9))
        skin(P, J.stain(.86), T, [[(x, y, z - .02) for x, y, z in row] for row in G], False, None, out=(-s * .35, 0, -.9))
    # its cloth, waves along the edge, and the saddle
    u0, v0, u1, v1 = pic_at('brocade')
    a0, a1, b0, b1 = pic_at('hem')
    cloth = lambda i, j, n: (math.sin(-2.02 + 4.04 * j / n) * .725, 1.47 + math.cos(-2.02 + 4.04 * j / n) * .735)
    n = 12
    G = [[(*cloth(i, j, n), z) for j in range(n + 1)] for i, z in enumerate((-.62, -.28, .06, .40))]
    skin(P, M('art', '#ffffff', 0.8), T, G, False, None, out=(0, 1, 0), uvs=lambda i, j: (u0 + (u1 - u0) * (.02 + .96 * j / n), v0 + (v1 - v0) * (.02 + .60 * i / 3)))
    for z0, z1 in ((-.68, -.62), (.40, .46)):
        skin(P, GOLD, T, [[(cloth(0, j, n)[0] * 1.02, 1.47 + (cloth(0, j, n)[1] - 1.47) * 1.02, z) for j in range(n + 1)] for z in (z0, z1)], False, None, out=(0, 1, 0))
    for s in (-1, 1):                                                     # tassels along its lower edge
        for i in range(4):
            x, y = cloth(0, 0, n)
            P.lathe(CORAL, T, [(.0, -.20), (.045, -.19), (.028, -.04), (.036, .0)], s * abs(x) * 1.0, y + .02, -.55 + .315 * i, 5)
    P.lathe(GOLD, T, [(.44, 0), (.46, .05), (.34, .12), (.30, .20), (.42, .27), (.0, .28)], 0, 2.17, -.10, 14, hard=50)
    for a in range(9):                                                    # a string of gilt drops across its brow
        t = -1.0 + 2.0 * a / 8
        P.ball(GILT.stain(1.15), T, .36 * math.sin(t * 1.2), 2.06 - .10 * abs(t), 1.20 + .20 * math.cos(t * 1.4), .046, 5, 3)
    P.lathe(CORAL, T, [(.0, 0), (.07, .02), (.05, .08), (.0, .10)], 0, 2.34, 1.06, 7)
    if vase:
        vase(T.at(0, 2.45, -.10))


def luduan(R, V, k=1.0, m=GOLD, coat=LAPIS):
    """The beast that knows every tongue and answers only to the just: seated, one horn on its brow, incense in its breast."""
    P = R.P
    T = V.at(0, 0, 0, scale=k)
    prism(P, CORAL.stain(.60), T, [(.60, 0), (.60, .12), (.50, .17), (.50, .30), (.58, .35), (.58, .42), (.0, .43)], 4)
    prism(P, m, T, [(.515, .17), (.53, .235), (.515, .30)], 4)
    T = T.at(0, .42, 0)
    tone = lambda i, j: 1.22 if (i + j) % 2 else 0.84
    loft(P, coat, T, [(0, .30, -.50, 0, 0), (0, .32, -.44, .24, .24), (0, .42, -.26, .37, .36), (0, .66, -.04, .36, .38), (0, .98, .12, .32, .32), (0, 1.26, .18, .25, .25), (0, 1.44, .20, .20, .20)], 12, tone)
    for s in (-1, 1):
        horn(P, coat.stain(1.1), T, [(s * .24, .86, .20), (s * .27, .44, .34), (s * .26, .06, .36)], [.15, .105, .085], 7, 5)
        P.ball(m, T, s * .26, .07, .42, .105, 7, 4, .7)
        P.ball(coat.stain(1.05), T, s * .31, .30, -.10, .25, 9, 6, 1.1)       # a haunch
        P.ball(m, T, s * .34, .07, .16, .10, 7, 4, .7)
        for q in range(3):
            both(P, m, T, [(s * .30, .84 + .10 * q, .10), (s * .32, .96 + .10 * q, .06), (s * .60, 1.10 + .12 * q, -.16)], (s * .4, 0, 1))
    head(P, frame_at(T, Vector((0, 1.62, .34)), (0, -.02, 1), (0, 1, 0), .80), coat.stain(1.1), False, m)
    horn(P, m, T, [(0, 1.88, .40), (0, 2.12, .38), (0, 2.34, .48)], [.05, .036, .006], 5, 4)
    for q in range(4):                                                    # its tail stands up behind
        w = (q - 1.5) * .34
        both(P, m.stain(1.1 if q % 2 else .95), T, [(w * .3 - .05, .34, -.46), (w * .3 + .05, .34, -.46), (w * 1.0 + .07, .82, -.62), (w * 1.3, 1.16 - .12 * abs(w), -.54), (w * 1.0 - .07, .82, -.62)], (0, .1, -1))


def cat(R, V, k=1.0, coat='#d08a3c', beat=5.4, at=None):
    """A ginger cat asleep, curled round; the tip of its tail cannot keep still."""
    P = R.P
    T = V.at(0, 0, 0, scale=k)
    C = M('plain', coat, 1.0)
    rows = []
    for i in range(13):
        u = i / 12
        a = -2.35 + 4.3 * u
        r = [.0, .15, .22, .26, .275, .27, .25, .235, .23, .22, .19, .15, .12][i]
        q = .42 - .03 * u
        rows.append((Vector((q * math.sin(a), r * .92, q * math.cos(a))), a, r))
    G = [[c + (Vector((math.sin(a), 0, math.cos(a))) * math.cos(TAU * j / 10) * 1.0 + Vector((0, 1, 0)) * math.sin(TAU * j / 10) * .92) * r for j in range(10)] for c, a, r in rows]
    skin(P, C, T, G, True, lambda i, j: (1.12 if j in (1, 2, 3, 4) else .96) * (.72 if i % 2 and j in (1, 2, 3, 4) else 1.05))
    c, a, _ = rows[-1]
    U = T.at(c.x * .92, .20, c.z * .92, yaw=a + 1.9)
    P.ball(C.stain(1.05), U, 0, .03, .08, .185, 9, 6, .86)
    P.ball(M('plain', '#f1dcbc', 1.0), U, 0, -.035, .225, .078, 6, 4, .8)
    P.ball(CORAL, U, 0, .0, .30, .018, 4, 3)
    for s in (-1, 1):
        both(P, C.stain(.9), U, [(s * .05, .14, .08), (s * .16, .10, .05), (s * .15, .30, .04)], (0, .2, 1))
        horn(P, M('plain', '#5a3416', 1.0), U, [(s * .055, .055, .235), (s * .095, .040, .225), (s * .13, .058, .195)], [.007, .008, .006], 3, 2)
    way = [(-.30, .10, -.36), (-.02, .08, -.62), (.32, .07, -.60), (.52, .07, -.36)]
    horn(P, C, T, way, [.085, .08, .07, .062], 7, 6)
    e = Vector(way[-1])
    how = dict(kind='swing', at=tuple(round(v, 3) for v in T(e)), axis=(0, 1, 0), amp=0.32, beat=beat)
    with R.moving(**how):
        horn(P, C, T, [e, (.60, .08, -.12), (.52, .12, .10)], [.062, .058, .030], 7, 4)
        P.ball(C.stain(.62), T, .52, .12, .10, .034, 6, 4)


# ------------------------------------------------------------ lanterns, censers, bells

def tassel6(P, V, x, y, z, k=1.0, m=CORAL):
    P.lathe(GOLD, V, [(.0, -.10), (.032, -.06), (.018, .0)], x, y, z, 5, k)
    P.lathe(m, V, [(.0, -.44), (.052, -.43), (.034, -.14), (.022, -.09)], x, y, z, 5, k)


def lantern6(R, silk, V, k=1.0, name='silk0', emit=1.12, drops=True, arms=True, wood=None, r=.52, h=.98, up=0.0):
    """A palace lantern: six panes of painted silk in a carved frame, a dragon's neck curling out over each corner with a
    tassel on it. V is at its middle; `up`: how long the rod above it is. `silk`(name): where its picture lies."""
    P = R.P
    T = V.at(0, 0, 0, scale=k)
    W = wood or WOODR
    u0, v0, u1, v1 = silk(name)
    for i in range(6):
        a, b = TAU * (i - .5) / 6, TAU * (i + .5) / 6
        q = r / math.cos(math.pi / 6)
        P.poly(M('view', emit=emit), T, [(q * math.sin(a), -h / 2, q * math.cos(a)), (q * math.sin(b), -h / 2, q * math.cos(b)), (q * math.sin(b), h / 2, q * math.cos(b)), (q * math.sin(a), h / 2, q * math.cos(a))],
               (math.sin((a + b) / 2), 0, math.cos((a + b) / 2)), [(u0, v0), (u1, v0), (u1, v1), (u0, v1)])
    for x, z, a in corners(6, 0, r + .015):
        P.lathe(W, T, [(.040, -h / 2 - .04), (.040, h / 2 + .04)], x, 0, z, 5)
    prism(P, W, T, [(r - .02, -h / 2 - .10), (r + .055, -h / 2 - .10), (r + .055, -h / 2 + .03), (r - .01, -h / 2 + .03)])
    prism(P, W, T, [(r - .01, h / 2 - .03), (r + .055, h / 2 - .03), (r + .055, h / 2 + .06), (r + .20, h / 2 + .14), (r + .20, h / 2 + .19)])
    prism(P, GOLD, T, [(r + .20, h / 2 + .19), (r + .215, h / 2 + .215), (r + .19, h / 2 + .24)])
    prism(P, W.stain(1.1), T, [(r + .19, h / 2 + .24), (r - .10, h / 2 + .36), (r - .22, h / 2 + .38), (r - .22, h / 2 + .56), (r - .12, h / 2 + .60), (r - .13, h / 2 + .64), (.10, h / 2 + .78), (.05, h / 2 + .92)])
    prism(P, GOLD, T, [(r - .225, h / 2 + .42), (r - .195, h / 2 + .47), (r - .225, h / 2 + .52)])
    prism(P, GOLD, T, [(r - .20, -h / 2 - .20), (r - .06, -h / 2 - .14), (r - .02, -h / 2 - .10)])
    prism(P, W, T, [(.0, -h / 2 - .30), (.16, -h / 2 - .28), (r - .20, -h / 2 - .20)])
    if arms:
        for x, z, a in corners(6, 0, r + .20):
            d = Vector((math.sin(a), 0, math.cos(a)))
            p = Vector((x, h / 2 + .20, z))
            horn(P, GOLD, T, [p - d * .10, p + d * .16 + Vector((0, .02, 0)), p + d * .30 + Vector((0, .16, 0)), p + d * .22 + Vector((0, .28, 0))], [.036, .032, .026, .012], 4, 4)
            if drops:
                q = p + d * .20
                P.lathe(GOLD, T, [(.007, -.22), (.007, .0)], q.x, q.y, q.z, 3)
                tassel6(P, T, q.x, q.y - .20, q.z, 1.0)
    if drops:
        tassel6(P, T, 0, -h / 2 - .28, 0, 1.55)
    if up:
        P.lathe(GOLD, T, [(.022, h / 2 + .90), (.022, h / 2 + .92 + up)], seg=5)
        P.lathe(GOLD, T, [(.07, 0), (.10, .06), (.05, .14), (.022, .16)], 0, h / 2 + .88, 0, 8)


def censer(R, wrap, V, k=1.0, smoke=True):
    """A tall burner for incense like a little tower: smoke comes out under its two roofs."""
    P = R.P
    T = V.at(0, 0, 0, scale=k)
    prism(P, CORAL.stain(.62), T, [(.62, 0), (.62, .10), (.52, .16), (.52, .26), (.60, .32), (.60, .38), (.0, .39)], 6)
    P.lathe(GOLD, T, [(.44, .38), (.50, .44), (.46, .54), (.32, .62), (.28, .70)], seg=12, hard=60)
    u0, v0, u1, v1 = wrap('cloi')
    P.lathe(M('art', '#ffffff', 0.3), T, [(.27, .70), (.30, .95), (.31, 1.45), (.30, 1.95), (.27, 2.20)], seg=12, region=(u1, v0, u0, v1))
    P.lathe(GOLD, T, [(.27, 2.20), (.38, 2.26), (.40, 2.34), (.30, 2.40)], seg=12, hard=60)
    for i in range(6):                                                    # its lantern storey: little posts, and the smoke between
        a = TAU * i / 6
        P.lathe(GOLD, T, [(.030, 2.38), (.030, 2.84)], .27 * math.sin(a), 0, .27 * math.cos(a), 5)
    P.lathe(M('plain', '#2a130c', 0.8), T, [(.19, 2.38), (.19, 2.84)], seg=8)
    for y, r in ((2.82, .56), (3.20, .42)):
        prism(P, LAPIS, T, [(r, y + .06), (r * .62, y + .17), (r * .34, y + .34)], 6)
        prism(P, GOLD, T, [(r - .06, y), (r + .02, y + .01), (r + .02, y + .06), (r, y + .065)], 6)
        for x, z, a in corners(6, 0, r):
            d = Vector((math.sin(a), 0, math.cos(a)))
            horn(P, GOLD, T, [Vector((x, y + .03, z)) - d * .08, Vector((x, y + .06, z)) + d * .06, Vector((x, y + .17, z)) + d * .10], [.030, .024, .006], 4, 2)
    P.lathe(GOLD, T, [(.13, 3.52), (.15, 3.58), (.07, 3.66), (.09, 3.76), (.05, 3.88), (.0, 4.02)], seg=8, hard=60)
    if smoke:
        R.steam(T, (0, 3.55, .12), 2.6 * k, .62 * k, .55, '#d9d4cc')


BELL = [(.0, .02), (.345, .02), (.352, .0), (.375, .03), (.378, .10), (.352, .15), (.344, .30), (.352, .31), (.352, .35), (.342, .36), (.334, .56), (.342, .57), (.342, .61), (.330, .62), (.300, .78), (.235, .88), (.0, .91)]


def bell(P, V, k=1.0, m=M('plain', '#d29d3a', 0.24)):
    """One of the sixteen golden bells, hung from two dragons' necks."""
    P.lathe(m, V, [(r, h - 1.12) for r, h in BELL], seg=14, k=k, hard=26)
    P.tube(m, V, [(-.17 * k, -.24 * k, 0), (-.20 * k, -.10 * k, 0), (-.08 * k, .0, 0), (.08 * k, .0, 0), (.20 * k, -.10 * k, 0), (.17 * k, -.24 * k, 0)], .042 * k, 5)
    for i in range(6):                                                    # studs round its shoulder
        a = TAU * (i + .5) / 6
        U = V.at(.342 * k * math.sin(a), (.46 - 1.12) * k, .342 * k * math.cos(a), yaw=a, pitch=math.pi / 2)
        P.lathe(m.stain(1.1), U, [(.060 * k, -.01 * k), (.045 * k, .018 * k), (.0, .030 * k)], seg=6)


def fan(R, pic, V, r=1.25, up=7.4, name='fan'):
    """A round fan of peacock feathers on a tall pole, as carried behind a throne."""
    P = R.P
    P.lathe(CORAL.stain(.9), V, [(.055, .5), (.055, .62), (.055, up * .45), (.055, up - r - .24), (.055, up - r * .9)], seg=7)
    P.lathe(GOLD, V, [(.34, 0), (.36, .08), (.20, .18), (.10, .42), (.07, .50)], seg=12, hard=60)
    P.lathe(GOLD, V, [(.07, 0), (.16, .10), (.20, .22), (.10, .30), (.06, .34)], 0, up - r - .14, 0, 9, hard=60)
    pic(P, V, name, -r, r, up - r, up + r, .07, .6, back=True, slot='paint')
