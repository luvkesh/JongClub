"""Stonework, screens, lamps and soft goods that several rooms share (see lit_rooms.py for the rest)."""
import math

from mathutils import Vector

from arches import cusped, offset
from lit_kit import FLOOR_Y, M, X, segments
from lit_rooms import BRASS, Room, round_

FLAME = '#ffc56e'


def hole(cx, y0, w, spring, rise, foils=4, deep=0.3, **kw):
    """The outline of an arched opening or niche: from its left foot, up over the arch and down again."""
    top = [(cx + x, spring + y) for x, y in cusped(w, rise, foils, deep, **kw)]
    return ([(cx - w / 2, y0)] if y0 < spring - 1e-6 else []) + top + ([(cx + w / 2, y0)] if y0 < spring - 1e-6 else [])


def little(cx, y0, w, spring, rise, foils=4, k=6.9, **kw):
    """The same arch on furniture: drawn as wide as a door (`k`) and made small whole, cusps and all."""
    q = k / w
    return [(cx + (x - cx) / q if x != cx else cx, y / q) for x, y in hole(cx, y0 * q, k, spring * q, rise * q, foils, **kw)]


def shine(B, X, prof, x, y, z, seg, r, color, ribs=0.0):
    """Lit glass, turned: `prof` is (radius, height, how brightly it glows there), and between two heights the glow runs
    over smoothly. `ribs` darkens it between its flutes."""
    turn = [2 * math.pi * i / seg for i in range(seg + 1)]
    for a, b in zip(prof, prof[1:]):
        for i in range(seg):
            P = [(x + r * q[0] * math.cos(t), y + r * q[1], z + r * q[0] * math.sin(t)) for q, t in ((a, turn[i]), (a, turn[i + 1]), (b, turn[i + 1]), (b, turn[i]))]
            k = [q[2] * (1 - ribs * (j % 2)) for q, j in ((a, i), (a, i + 1), (b, i + 1), (b, i))]
            n = len(B.fin)
            # the way out, so that the face is turned toward whoever looks at it
            m = (turn[i] + turn[i + 1]) / 2
            B.poly(M('glow', color, emit=1.0), X, P, (math.cos(m), 0.35 * (a[1] + b[1]), math.sin(m)))
            for j in range(n, len(B.fin)):
                d = min(range(4), key=lambda e: (Vector(B.pos[j]) - X(P[e])).length)
                B.fin[j] = (1.0, 0.0, k[d])


def reveal(B, m, X, out, z0, z1, edge=0.08, closed=False, em=None, uvk=1.0):
    """The inside of an opening whose outline is `out` (left foot, over, right foot): an eased edge where it meets the
    wall's face at z0, then straight back to z1. The wall's own hole should be offset(out, edge)."""
    n = len(out)
    segs = segments(out + ([out[0]] if closed else []), -1, 30)
    big = offset(out, edge) if not closed else ring(out, edge)
    c, j = B.chart(m.dens), B.jit()
    ce = B.chart((em or m).dens)
    k = 0
    pts = out + ([out[0]] if closed else [])
    bg = big + ([big[0]] if closed else [])
    for i in range(len(pts) - 1):
        p, q = pts[i], pts[i + 1]
        if math.dist(p, q) < 1e-9:
            continue
        _, _, a, b, s0, s1 = segs[k]
        k += 1
        # the normals of segments() point out of the opening for a line that runs this way round
        na, nb = ((-v[0], -v[1], 0.0) for v in (a, b))
        uv = [(s0, 0), (s1, 0), (s1, z0 - edge - z1), (s0, z0 - edge - z1)]
        B.poly(m, X, [(*p, z0 - edge), (*q, z0 - edge), (*q, z1), (*p, z1)], [na, nb, nb, na], [(u * uvk + j[0], v * uvk + j[1]) for u, v in uv], c, uv)
        if edge:
            uv = [(s0, 0), (s1, 0), (s1, edge * 1.4), (s0, edge * 1.4)]
            f = (0, 0, 1)
            B.poly(em or m, X, [(*bg[i], z0), (*bg[i + 1], z0), (*q, z0 - edge), (*p, z0 - edge)], [f, f, nb, na], [(u + j[0], v + j[1]) for u, v in uv], ce, uv)


def ring(poly, d):
    """A closed outline made `d` bigger (or, below zero, smaller) all round, whichever way it runs."""
    area = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(poly, poly[1:] + poly[:1]))
    s = -1 if area > 0 else 1
    out, n = [], len(poly)
    for i in range(n):
        a, b, c = poly[i - 1], poly[i], poly[(i + 1) % n]
        u, v = (b[0] - a[0], b[1] - a[1]), (c[0] - b[0], c[1] - b[1])
        lu, lv = math.hypot(*u) or 1, math.hypot(*v) or 1
        nx, ny = -u[1] / lu - v[1] / lv, u[0] / lu + v[0] / lv
        k = max(nx * nx + ny * ny, 0.35)
        out.append((b[0] + nx * 2 / k * d * s, b[1] + ny * 2 / k * d * s))
    return out


def niche(R, X, out, z, deep, m, back, edge=0.05, B=None):
    """A recess behind an opening of a closed outline: its sides, its floor and its back."""
    B = B or R.S
    reveal(B, m, X, out, z, z - deep, edge, closed=True)
    return B.face(back, X, out, z - deep)


def pictures(places):
    """How a room sets down the pictures of its sheet, which lie at `places`: pic(B, V, name, x0, x1, y0, y1, z) puts one on a
    flat piece of its own; `at` takes a share of it. `back`: on the far side too."""
    def pic(B, V, name, x0, x1, y0, y1, z=0.0, rough=0.6, back=False, tint='#ffffff', dens=1.0, slot='art', at=(0, 0, 1, 1), nrm=(0, 0, 1), emit=0.0):
        u0, v0, u1, v1 = places[name]
        u0, v0, u1, v1 = u0 + (u1 - u0) * at[0], v0 + (v1 - v0) * at[1], u0 + (u1 - u0) * at[2], v0 + (v1 - v0) * at[3]
        m = M(slot, tint, rough, dens=dens, emit=emit)
        B.poly(m, V, [(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], nrm, [(u0, v0), (u1, v0), (u1, v1), (u0, v1)])
        if back:
            B.poly(m, V, [(x0, y0, z - 0.01), (x1, y0, z - 0.01), (x1, y1, z - 0.01), (x0, y1, z - 0.01)], (0, 0, -1), [(u1, v0), (u0, v0), (u0, v1), (u1, v1)])
    return pic


# ------------------------------------------------------------ pierced screens

def star_cross(x0, x1, y0, y1, s):
    """Eight-pointed stars that touch at their points, and the crosses between them."""
    a = s / (2 * math.sqrt(2))
    t = a * (math.sqrt(2) - 1)
    tip = a * math.sqrt(2)
    quarter = [(tip, 0.0), (a, t), (a, a), (t, a)]
    star = []
    for k in range(4):
        c, d = (1, 0, -1, 0)[k], (0, 1, 0, -1)[k]
        star += [(x * c - y * d, x * d + y * c) for x, y in quarter]
    h = s / 2
    cross = []
    # round the middle of four stars: from each touching point along the edge of the star between it and the next
    for k in range(4):
        c, d = (1, 0, -1, 0)[k], (0, 1, 0, -1)[k]
        for x, y in ((0.0, -h), (h - a, -h + t), (h - a, -h + a), (h - t, -h + a)):
            cross.append((x * c - y * d, x * d + y * c))
    nx, ny = round((x1 - x0) / s), round((y1 - y0) / s)
    ox, oy = (x0 + x1) / 2 - nx * s / 2, (y0 + y1) / 2 - ny * s / 2
    for i in range(nx + 1):
        for j in range(ny + 1):
            yield (ox + i * s, oy + j * s), [(ox + i * s + x, oy + j * s + y) for x, y in star]
            if i < nx and j < ny:
                yield (ox + (i + .5) * s, oy + (j + .5) * s), [(ox + (i + .5) * s + x, oy + (j + .5) * s + y) for x, y in cross]


def combs(x0, x1, y0, y1, s):
    """A honeycomb, `s` from flat to flat."""
    r = s / math.sqrt(3)
    dy = r * 1.5
    ny = math.ceil((y1 - y0) / dy) + 1
    nx = math.ceil((x1 - x0) / s) + 1
    for j in range(ny):
        for i in range(nx):
            c = (x0 + (i + (.5 if j % 2 else 0)) * s, y0 + j * dy)
            yield c, [(c[0] + r * math.sin(math.pi / 3 * k), c[1] + r * math.cos(math.pi / 3 * k)) for k in range(6)]


def screen(B, m, X, cells, z=0.0, thick=0.14, bar=0.07, ease=0.02, keep=None):
    """A slab of stone or wood cut through in a pattern: every cell of a tiling is a hole, the stone between two holes
    `bar` wide, its edges eased by `ease` (0 for none). `keep(x, y)` says which cells are wanted (the rest lie behind the
    frame)."""
    f = (0, 0, 1)
    for mid, cell in cells:
        if keep and not keep(*mid):
            continue
        q = ring(cell, -bar / 2)
        i0 = ring(cell, -bar / 2 + ease) if ease else q
        n = len(cell)
        for i in range(n):
            j = (i + 1) % n
            B.poly(m, X, [(*cell[i], z), (*cell[j], z), (*i0[j], z), (*i0[i], z)], f)
            dx, dy = q[j][0] - q[i][0], q[j][1] - q[i][1]
            l = math.hypot(dx, dy)
            if l < 1e-6:
                continue
            inn = (mid[0] - (q[i][0] + q[j][0]) / 2, mid[1] - (q[i][1] + q[j][1]) / 2)
            nn = (-dy / l, dx / l, 0.0)
            if nn[0] * inn[0] + nn[1] * inn[1] < 0:
                nn = (-nn[0], -nn[1], 0.0)
            if ease:
                B.poly(m, X, [(*i0[i], z), (*i0[j], z), (*q[j], z - ease), (*q[i], z - ease)], [f, f, nn, nn])
            B.poly(m, X, [(*q[i], z - ease), (*q[j], z - ease), (*q[j], z - thick), (*q[i], z - thick)], nn)


# ------------------------------------------------------------ columns and petals

def petals(B, m, X, x, y, z, r, h, n, out=0.25, wide=1.0, turn=0.0, tip=0.0, k=3):
    """A ring of upright petals round something of radius `r`: they lean out by `out` of their height and curl back."""
    for i in range(n):
        a = 2 * math.pi * (i + turn) / n
        w = math.pi * r / n * wide
        ca, sa = math.cos(a), math.sin(a)

        def at(u, v):
            """u -1..1 across, v 0..1 up."""
            ww = w * (math.sin(math.pi * (0.22 + 0.78 * v)) ** 0.75 if v < 1 else 0.0) * 1.05
            o = r + h * out * math.sin(math.pi * 0.62 * v) * (1 - 0.25 * u * u) + tip * v * v
            s = u * ww
            return Vector((x + ca * o - sa * s, y + h * v, z + sa * o + ca * s))
        G = [[at(u, v / k) for u in (-1, 0, 1)] for v in range(k + 1)]
        for v in range(k):
            for u in (0, 1):
                P = [G[v][u], G[v][u + 1], G[v + 1][u + 1], G[v + 1][u]]
                N = []
                for uu in (u - 1, u, u, u - 1):
                    b = a + (uu + 0.0) * math.pi / n * 0.9
                    N.append((math.cos(b), -0.15, math.sin(b)))
                B.poly(m, X, P, N)


def fluted(B, m, X, x, z, y0, y1, r0, r1, n=10, per=3, rows=4, bite=0.10):
    """A shaft with hollow flutes, swelling a little below its middle."""
    sec = []
    for i in range(n * per):
        a = 2 * math.pi * i / (n * per)
        f = (i % per) / per
        k = 1 - bite * math.sin(math.pi * f) ** 0.8
        sec.append((k * math.cos(a), k * math.sin(a), a, f))
    c, j = B.chart(m.dens), B.jit()
    N = []
    for i, (px, pz, a, f) in enumerate(sec):
        lean = -0.55 * math.cos(math.pi * f) if f else 0.0
        N.append((math.cos(a + lean * 0.9), 0.0, math.sin(a + lean * 0.9)))
    prof = [(r0 + (r1 - r0) * t + 0.03 * r0 * math.sin(math.pi * t), y0 + (y1 - y0) * t) for t in (i / rows for i in range(rows + 1))]
    for (ra, ya), (rb, yb) in zip(prof, prof[1:]):
        for i in range(len(sec)):
            k = (i + 1) % len(sec)
            p, q = sec[i], sec[k]
            uv = [(ya, i * 0.05), (ya, (i + 1) * 0.05), (yb, (i + 1) * 0.05), (yb, i * 0.05)]
            # the arris between two flutes is crisp: its normal belongs to neither side alone
            B.poly(m, X, [(x + p[0] * ra, ya, z + p[1] * ra), (x + q[0] * ra, ya, z + q[1] * ra), (x + q[0] * rb, yb, z + q[1] * rb), (x + p[0] * rb, yb, z + p[1] * rb)],
                   [N[i], N[k], N[k], N[i]], [(u + j[0], v + j[1]) for u, v in uv], c, uv)


def column(R, m, X, x, z, y0, y1, r=0.22, gilt=BRASS):
    """A Mughal column: lotus base, fluted shaft, a capital of petals under its slab."""
    P = R.P
    P.block(m, X, x - r * 1.45, x + r * 1.45, y0, y0 + 0.26, z - r * 1.45, z + r * 1.45, 0.025, 'x', 'y-')
    b = y0 + 0.26
    P.lathe(m, X, [(r * 1.3, 0.0), (r * 1.36, 0.05), (r * 1.2, 0.11), (r * 0.9, 0.15), (r * 1.1, 0.27), (r * 1.22, 0.42), (r * 1.12, 0.58), (r * 0.86, 0.68), (r * 0.8, 0.74)], x, b, z, 12)
    petals(P, m, X, x, b + 0.16, z, r * 1.0, 0.5, 8, 0.2, 1.05)
    P.lathe(gilt, X, [(r * 0.8, 0.0), (r * 1.04, 0.03), (r * 1.04, 0.08), (r * 0.8, 0.11)], x, b + 0.73, z, 12, hard=80)
    top = y1 - 0.12
    fluted(P, m, X, x, z, b + 0.83, top - 0.72, r, r * 0.8)
    P.lathe(gilt, X, [(r * 0.76, 0.0), (r * 0.99, 0.028), (r * 0.99, 0.072), (r * 0.76, 0.1)], x, top - 0.73, z, 12, hard=80)
    P.lathe(m, X, [(r * 0.78, 0.0), (r * 0.84, 0.1), (r * 1.15, 0.3), (r * 1.4, 0.46), (r * 1.5, 0.56), (r * 1.5, 0.63)], x, top - 0.63, z, 12)
    petals(P, m, X, x, top - 0.62, z, r * 0.84, 0.56, 8, 0.52, 1.25, 0.5)
    P.block(m, X, x - r * 1.5, x + r * 1.5, top, y1, z - r * 1.5, z + r * 1.5, 0.02, 'x', 'y+')


# ------------------------------------------------------------ lamps

def hundi(R, X, x, y, z, r=0.42, drop=1.6, glass='#ffc98a', power=60, k=2.4, light='#ffc27c', halo=True, fire=False, seg=18, rod=5):
    """A bell of blown glass with a flame in it, hung on three chains. `y` is the middle of the glass, its hook `drop`
    higher."""
    P = R.P
    prof = [(0.16, -0.78), (0.34, -0.72), (0.62, -0.52), (0.82, -0.2), (0.88, 0.12), (0.84, 0.42), (0.74, 0.66), (0.72, 0.8), (0.86, 0.98), (0.98, 1.06)]
    shine(P, X, [(a, b, k * (0.22 + 1.05 * math.exp(-((b - 0.02) / 0.4) ** 2) - 0.1 * max(0.0, b - 0.6))) for a, b in prof], x, y, z, seg, r, glass, 0.13)
    P.lathe(BRASS, X, [(0.0, -1.12), (0.05, -1.08), (0.09, -1.0), (0.05, -0.93), (0.16, -0.86), (0.2, -0.77), (0.17, -0.74)], x, y, z, 2 * seg // 3, r)
    rim = r * 0.99
    P.tube(BRASS, X.at(x, y + 1.07 * r, z), [(rim * math.cos(a), 0, rim * math.sin(a)) for a in (2 * math.pi * i / seg for i in range(seg))], 0.03 * r + 0.008, rod, closed=True)
    P.tube(BRASS, X.at(x, y + 0.66 * r, z), [(0.75 * r * math.cos(a), 0, 0.75 * r * math.sin(a)) for a in (2 * math.pi * i / seg for i in range(seg))], 0.02 * r + 0.006, rod, closed=True)
    # the smoke bell, and the chains that pass it
    hook = y + drop
    P.lathe(BRASS, X, [(0.36, 0.0), (0.34, 0.03), (0.2, 0.12), (0.07, 0.2), (0.05, 0.3), (0.0, 0.31)], x, y + min(drop * 0.62, 2.6 * r), z, 2 * seg // 3, r * 1.6)
    knot = y + min(drop * 0.62, 2.6 * r) + 0.45 * r
    for i in range(3):
        a = 2 * math.pi * i / 3 + 0.5
        p = (x + rim * math.cos(a), y + 1.07 * r, z + rim * math.sin(a))
        P.tube(BRASS, X, [p, (x + 0.1 * r * math.cos(a), knot, z + 0.1 * r * math.sin(a))], 0.013, min(rod, 4))
        P.ball(BRASS, X, *p, 0.055 * r + 0.012, 6, 4)
    P.tube(BRASS, X, [(x, knot - 0.1 * r, z), (x, hook, z)], 0.016, 4)
    if power:
        R.lamp(X, (x, y, z), light, power, r * 0.5, fire)
    if halo:
        R.halo(X, (x, y, z), r * 5.2, light, 0.35)


def diya(R, X, x, y, z, k=1.0, m=None, power=4.0, glow=0.9, seg=10):
    """A little oil lamp: a pinched bowl and its flame."""
    P = R.P
    P.lathe(m or BRASS, X, [(0.0, 0.0), (0.07, 0.0), (0.13, 0.035), (0.17, 0.085), (0.15, 0.08), (0.1, 0.05), (0.0, 0.045)][:: 1 if seg > 8 else 2], x, y, z, seg, k, 60)
    P.ball(M('glow', FLAME, emit=7.0), X, x, y + 0.155 * k, z, 0.034 * k, 6 if seg > 8 else 5, 5 if seg > 8 else 4, 2.3)
    if glow:
        R.halo(X, (x, y + 0.16 * k, z + 0.04), glow * k, '#ffb45a', 1.0)
    if power:
        R.lamp(X, (x, y + 0.22 * k, z), '#ffab54', power, 0.05, True)


# ------------------------------------------------------------ soft goods

def bolster(R, X, w, r, m, region=None, end=None, sag=0.06):
    """A round bolster lying along x, its ends gathered to a button."""
    P = R.P
    T = X.at(-w / 2, 0, 0, roll=-math.pi / 2)       # the lathe's height runs along x
    n = 8
    prof = [(r * (1 - sag * math.cos(2 * math.pi * i / n) * 0.5), w * i / n) for i in range(n + 1)]
    P.lathe(m, T, prof, seg=18, region=region)
    e = end or m
    for s in (0, 1):
        P.lathe(e, T, [(r * prof[0][0] / r, w * s), (r * 0.8, w * s + (0.07 if s else -0.07) * r * 2), (r * 0.3, w * s + (0.08 if s else -0.08) * r * 2), (0.0, w * s + (0.03 if s else -0.03) * r)][::1 if s else -1], seg=18, hard=60)


def pillow(R, X, w, h, m, region=None, puff=0.2, n=8):
    """A square cushion on its edge, its front at z = 0, a picture over its face."""
    P = R.P

    def fn(u, v, s=1):
        a, b = u * 2 - 1, v * 2 - 1
        k = max(0.0, (1 - abs(a) ** 2.6) * (1 - abs(b) ** 2.6)) ** 0.55
        pa, pb = 1 - 0.06 * (1 - abs(a)) * abs(b) ** 3, 1 - 0.06 * (1 - abs(b)) * abs(a) ** 3
        return (a * w / 2 * pb, b * h / 2 * pa, s * puff * k)
    c = P.chart(m.dens)
    for s, q in ((1, n), (-1, 5)):
        G = [[Vector(fn(i / q, j / q, s)) for i in range(q + 1)] for j in range(q + 1)]
        N = [[(G[j][min(i + 1, q)] - G[j][max(i - 1, 0)]).cross(G[min(j + 1, q)][i] - G[max(j - 1, 0)][i]) * s for i in range(q + 1)] for j in range(q + 1)]
        for j in range(q):
            for i in range(q):
                ix = ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))
                if region:
                    u0, v0, u1, v1 = region
                    uv = [(u0 + (u1 - u0) * (0.01 + 0.98 * a / q), v0 + (v1 - v0) * (0.01 + 0.98 * b / q)) for a, b in ix]
                else:
                    uv = [(a / q * w, b / q * h) for a, b in ix]
                P.poly(m, X, [G[b][a] for a, b in ix], [N[b][a] for a, b in ix], uv, c, [(a / q * w, b / q * h) for a, b in ix])


def tassel(P, m, X, x, y, z, k=1.0):
    P.ball(m, X, x, y, z, 0.05 * k, 7, 5)
    P.lathe(m, X, [(0.062, -0.3), (0.05, -0.12), (0.035, -0.04), (0.0, -0.02)], x, y, z, 8, k)


def slab(B, m, X, x0, x1, y0, y1, z0, z1, r=0.1, n=4, skip=''):
    """A mattress or a cushioned seat: a block with full, rounded top edges."""
    B.block(m, X, x0, x1, y0, y1, z0, z1, r, 'x', skip)


def blooms(R, X, x, y, z, r, n, colors, size=0.09, leaf=None, squash=0.8, B=None, fine=(6, 4)):
    """A close bunch of round flowers (marigolds, roses) heaped on something."""
    P, rnd = B or R.P, R.rnd
    ga = math.pi * (3 - math.sqrt(5))
    for i in range(n):
        t = (i + 0.5) / n
        up = 1 - t * 1.12
        rr = math.sqrt(max(0.0, 1 - up * up))
        a = i * ga
        p = (x + r * rr * math.cos(a), y + r * up * squash, z + r * rr * math.sin(a))
        c = rnd.choice(colors)
        g = rnd.uniform(0.82, 1.1)
        P.ball(M('plain', tuple(min(1, v * g) for v in rgb(c)), 0.85), X, *p, size * rnd.uniform(0.85, 1.15), *fine, 0.8)
        if leaf and i % 2 == 0:
            b = a + rnd.uniform(-0.5, 0.5)
            q = Vector((math.cos(b), 0.1, math.sin(b)))
            side = Vector((-math.sin(b), 0.0, math.cos(b)))
            o = Vector((x, y, z)) + Vector((math.cos(b) * r * rr, r * up * squash, math.sin(b) * r * rr)) * 0.95
            L = size * 2.6
            g = rnd.uniform(0.8, 1.2)
            P.poly(M('leaf', tuple(v * g for v in rgb(leaf)), 0.5), X, [tuple(o), tuple(o + q * L * 0.5 + side * L * 0.22), tuple(o + q * L - Vector((0, L * 0.2, 0))), tuple(o + q * L * 0.5 - side * L * 0.22)], (0, 1, 0))


def rgb(c):
    c = c.lstrip('#')
    return tuple(int(c[i:i + 2], 16) / 255 for i in (0, 2, 4))


def garland(R, X, a, b, sag, colors, r=0.06, step=0.105, B=None):
    """Marigolds on a string from a to b."""
    P = B or R.P
    a, b = Vector(a), Vector(b)
    n = max(3, round(((b - a).length + sag) / step))
    for i in range(n + 1):
        t = i / n
        p = a.lerp(b, t) - Vector((0, sag * 4 * t * (1 - t), 0))
        P.ball(M('plain', colors[(i // 3) % len(colors)], 0.9), X, p.x, p.y, p.z, r * (0.92 + 0.16 * ((i * 7) % 5) / 4), 5, 3, 0.85)
