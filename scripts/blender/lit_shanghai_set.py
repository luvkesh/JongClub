"""The ballroom's own furniture (see lit_set.py): a tub of plum velvet in channels inside a shell of black lacquer, a sunrise in
gold on its back; a round lacquer table on stepped feet; tea in ivory porcelain with a black handle, butterfly pastries and
osmanthus cake; and a lamp of frosted glass blades in three tiers, like a tower hung upside down.
"""
import math

from mathutils import Vector

import shanghai_art
from arches import even
from lit_kit import FLOOR_Y, M, X, Build
from lit_parts import pictures
from lit_rooms import lotus, round_
from lit_set import AT, SIDE_D, SIDE_T, corners, curve, disc, dyed, horn, soft

ART = shanghai_art.layout()[2]
pic = pictures(ART)
LACQUER = M('plain', '#150e0d', 0.12)
GILT = M('plain', '#c9973f', 0.36)
BRASS = M('plain', '#dcb56c', 0.24, 1.0)
SILVER = M('plain', '#dedbd3', 0.17, 1.0)
PLUM = dyed('cloth', '#5f2144', 0.80, fine=2.6)                              # velvet: the scan's weave drawn in until it is a nap
CHINA = M('plain', '#f4ecdb', 0.12)
JET = M('plain', '#14100f', 0.10)
TEA = M('plain', '#a4561a', 0.05)


def shell(B, F, line, h, y0, m, nv=5, lean=None, out=0.0):
    """The outside of a tub: up from `y0` to the height h(u) along `line` in plan, which runs from its left front to its right."""
    n = len(line) - 1
    G, U = [], []
    for j in range(nv + 1):
        v = j / nv
        row = []
        for i, (x, z) in enumerate(line):
            u = i / n
            a, b = line[max(0, i - 1)], line[min(n, i + 1)]
            d = Vector((b[0] - a[0], 0, b[1] - a[1])).normalized()
            o = Vector((d.z, 0, -d.x)) * -1                               # away from the seat
            y = y0 + (h(u) - y0) * v
            row.append(Vector((x, y, z)) + o * (out + (lean(u, y) if lean else 0)))
        G.append(row)
    run = [0.0]
    for a, b in zip(line, line[1:]):
        run.append(run[-1] + math.dist(a, b))

    def nrm(j, i):
        du = G[j][min(i + 1, n)] - G[j][max(i - 1, 0)]
        dv = G[min(j + 1, nv)][i] - G[max(j - 1, 0)][i]
        q = du.cross(dv)
        w = Vector((G[j][i].x, 0, G[j][i].z - 0.0))
        return q if q.dot(w) > 0 else -q
    c = B.chart(m.dens)
    for j in range(nv):
        for i in range(n):
            ix = ((j, i), (j, i + 1), (j + 1, i + 1), (j + 1, i))
            P, N = [G[a][b] for a, b in ix], [nrm(a, b) for a, b in ix]
            uv = [(run[b], G[a][b].y) for a, b in ix]
            if (P[1] - P[0]).cross(P[2] - P[0]).dot(N[0] + N[2]) < 0:
                P, N, uv = P[::-1], N[::-1], uv[::-1]
            B.poly(m, F, P, N, uv, c, uv)
    return G


def chair():
    B = Build('corner', 53)
    F = X()
    r, z0, zc = 0.70, -0.47, 0.02
    n = 13                                                                 # channels
    arc = [(-r * math.cos(t), zc + r * math.sin(t)) for t in (math.pi * i / 24 for i in range(25))]
    plan = [(-r, z0), (-r, (z0 + zc) / 2)] + arc + [(r, (z0 + zc) / 2), (r, z0)]
    line = even(plan, n * 5)
    N = len(line) - 1
    ln = sum(math.dist(a, b) for a, b in zip(line, line[1:]))
    seat = 0.985

    def h(u):
        q = abs(2 * u - 1)
        return 1.36 + 0.92 * (1 - q ** 2.3) ** 1.15 + 0.030 * abs(math.sin(math.pi * n * u)) ** 0.8

    def lean(u, y):
        q = abs(2 * u - 1)
        return 0.13 * (1 - q ** 2.0) * max(0.0, (y - 0.9) / 1.35) ** 1.2
    smooth = even(plan, 34)
    outer = shell(B, F, smooth, lambda u: h(u) - 0.02 - 0.030 * abs(math.sin(math.pi * n * u)) ** 0.8, 0.40, LACQUER, 9, lean)

    # the velvet: up the inside in channels, over the edge, down to the lacquer
    def inside(u, k):
        i = min(N, max(0, round(u * N)))
        a, b = line[max(0, i - 1)], line[min(N, i + 1)]
        d = Vector((b[0] - a[0], 0, b[1] - a[1])).normalized()
        o = Vector((d.z, 0, -d.x)) * -1
        t = 0.082 + 0.052 * abs(math.sin(math.pi * n * u)) ** 0.7          # how thick it is here
        y1 = h(u)
        s, y = ((1.0, 0.86), (1.0, seat + 0.10), (1.0, seat + (y1 - seat) * 0.42), (0.97, seat + (y1 - seat) * 0.76), (0.90, y1 - 0.055), (0.66, y1 - 0.012), (0.36, y1), (0.10, y1 - 0.016), (-0.02, y1 - 0.045))[k]
        return Vector((line[i][0], y, line[i][1])) + o * (lean(u, y) - t * s)
    K = 9
    G = [[inside(i / N, k) for i in range(N + 1)] for k in range(K)]
    run = [0.0]
    for k in range(1, K):
        run.append(run[-1] + (G[k][N // 2] - G[k - 1][N // 2]).length)

    def nrm(k, i):
        du = G[k][min(i + 1, N)] - G[k][max(i - 1, 0)]
        dv = G[min(k + 1, K - 1)][i] - G[max(k - 1, 0)][i]
        return dv.cross(du) * -1
    c = B.chart(PLUM.dens)
    for k in range(K - 1):
        for i in range(N):
            ix = ((k, i), (k, i + 1), (k + 1, i + 1), (k + 1, i))
            uv = [(b / N * ln, run[a]) for a, b in ix]
            P, Q = [G[a][b] for a, b in ix], [nrm(a, b) for a, b in ix]
            if (P[1] - P[0]).cross(P[2] - P[0]).dot(Q[0] + Q[2]) < 0:
                Q = [-q for q in Q]
            B.poly(PLUM, F, P, Q, uv, c, uv)
    # gold piping where velvet meets lacquer
    edge = [outer[-1][i] + (outer[-1][i] - Vector((0, outer[-1][i].y, zc))).normalized() * 0.004 for i in range(len(smooth))]
    B.tube(BRASS, F, edge, 0.0115, 6)

    # the front of each arm: a round post of lacquer with a gold cap
    for s in (-1, 1):
        x, top = s * (r - 0.050), h(0) - 0.01
        B.lathe(LACQUER, F, [(0.074, 0.40), (0.074, top - 0.03)], x, 0, z0 - 0.006, 16)
        B.lathe(BRASS, F, [(0.076, 0.0), (0.082, 0.010), (0.076, 0.022), (0.058, 0.040), (0.0, 0.052)], x, top - 0.035, z0 - 0.006, 16)
        for y in (0.52, 0.56, 0.60):
            B.lathe(BRASS, F, [(0.074, y - 0.007), (0.079, y), (0.074, y + 0.007)], x, 0, z0 - 0.006, 16)
    # the foot: black, gold, black, set back below, on four little drums of brass
    foot = [*smooth] + [(r - 0.10, z0 - 0.05), (-r + 0.10, z0 - 0.05)]
    prof = [(-0.060, 0.09), (-0.060, 0.185), (-0.022, 0.19)]
    B.run(LACQUER, F, prof, foot, closed=True)
    B.run(GILT, F, [(-0.022, 0.19), (-0.020, 0.235), (-0.030, 0.24)], foot, closed=True)
    B.run(LACQUER, F, [(-0.030, 0.24), (0.004, 0.245), (0.010, 0.26), (0.010, 0.385), (0.0, 0.40)], foot, closed=True)
    B.run(BRASS, F, [(0.010, 0.300), (0.016, 0.306), (0.010, 0.312)], foot, closed=True)
    for x, z in ((-0.50, -0.38), (0.50, -0.38), (-0.44, 0.44), (0.44, 0.44)):
        B.lathe(BRASS, F, [(0.0, 0.0), (0.050, 0.0), (0.052, 0.02), (0.046, 0.03), (0.046, 0.10)], x, 0, z, 12)

    # the seat: full, its front rolled over
    w, zf = 0.572, z0 - 0.055
    ring = [(-w, zf), (w, zf)] + [(0.575 * math.cos(t), 0.02 + 0.545 * math.sin(t)) for t in (math.pi * i / 14 for i in range(15))]
    ring = corners(ring, 0.05, 3)
    soft(B, PLUM, F, ring, [(0.0, 0.0), (0.35, -0.001), (0.62, -0.006), (0.82, -0.020), (0.93, -0.045), (0.985, -0.085), (1.0, -0.135), (0.995, -0.30), (0.985, -0.585)], seat + 0.018)

    # a sunrise on its back: rays of gold leaf let into the lacquer, the hall's lotus at their root
    ys, arcs = 0.60, [0.0]
    for a, b in zip(smooth, smooth[1:]):
        arcs.append(arcs[-1] + math.dist(a, b))
    half = arcs[-1] / 2

    def on(s, y, out=0.009):
        """The point `s` round from the middle of the back at the height y, a hair outside the lacquer."""
        q = min(max(s + half, 0.0), arcs[-1] - 1e-6)
        i = next(k for k in range(len(arcs) - 1) if arcs[k + 1] > q)
        t = (q - arcs[i]) / (arcs[i + 1] - arcs[i])
        x, z = (smooth[i][e] + (smooth[i + 1][e] - smooth[i][e]) * t for e in (0, 1))
        u = q / arcs[-1]
        o = Vector((x, 0, z - zc)).normalized() if z > zc else Vector((1 if x > 0 else -1, 0, 0))
        return Vector((x, y, z)) + o * (lean(u, y) + out), o
    rays = 13
    for i in range(rays):
        a = math.radians(-78 + 156 * i / (rays - 1))
        far = 0.27
        while far < 2.0:
            s, y = far * math.sin(a), ys + far * math.cos(a)
            if abs(s) > half - 0.10 or y > h((s + half) / arcs[-1]) - 0.17:
                break
            far += 0.02
        far *= 1.0 if i % 2 == 0 else 0.80
        steps = 8
        for k in range(steps):
            q = []
            for e, sgn in ((k, -1), (k, 1), (k + 1, 1), (k + 1, -1)):
                d = 0.27 + (far - 0.27) * e / steps
                w_ = (0.010 + 0.022 * d) * sgn * (1.0 if i % 2 == 0 else 0.6)
                q.append(on(d * math.sin(a) + w_ * math.cos(a), ys + d * math.cos(a) - w_ * math.sin(a)))
            B.poly(GILT, F, [p for p, _ in q][::-1], [o for _, o in q][::-1])
    for rr in (0.235, 0.255):
        B.tube(BRASS, F, [on(rr * math.sin(t), ys + rr * math.cos(t), 0.004)[0] for t in (math.radians(-90 + 180 * i / 18) for i in range(19))], 0.0065, 5)
    lotus(B, GILT, F.at(0, ys - 0.02, zc + r + lean(0.5, ys) + 0.004), 0.205)
    return B


def side():
    """Black lacquer polished until it holds the lamps; a star of thin gold in its top, brass round its edge, stepped feet."""
    B = Build('corner', 55)
    F = X()
    R_, t0 = 1.130, SIDE_T
    for a, b in ((0.0, 0.36), (0.36, 0.72), (0.72, R_ - 0.02)):
        disc(B, F, LACQUER, a, b, t0, 44)
    for q, k in ((R_ - 0.075, 0.0075), (R_ - 0.115, 0.0035)):
        B.lathe(GILT, F, [(q - k, t0 + 0.0012), (q + k, t0 + 0.0012)][::-1], seg=56)
    for i in range(32):
        a = 2 * math.pi * i / 32
        d, e = (math.cos(a), math.sin(a)), (-math.sin(a), math.cos(a))
        r0, r1 = (0.30, R_ - 0.13) if i % 2 == 0 else (0.62, R_ - 0.13)
        w0, w1 = 0.0012, 0.0062
        P = [(d[0] * r_ + e[0] * w, t0 + 0.0010, d[1] * r_ + e[1] * w) for r_, w in ((r0, -w0), (r0, w0), (r1, w1), (r1, -w1))]
        B.poly(GILT, F, P, (0, 1, 0))
    B.lathe(BRASS, F, [(R_ - 0.020, t0 + 0.0008), (R_ - 0.006, t0 + 0.005), (R_ + 0.010, t0 - 0.004), (R_ + 0.012, t0 - 0.020)], seg=56, hard=60)
    B.lathe(LACQUER, F, [(R_ + 0.012, t0 - 0.020), (R_ + 0.012, t0 - 0.070)], seg=56)
    B.lathe(BRASS, F, [(R_ + 0.012, t0 - 0.070), (R_ + 0.010, t0 - 0.084), (R_ - 0.010, t0 - 0.090)], seg=56, hard=60)
    for a, b, y in ((R_ - 0.010, 0.86, 0.090), (0.84, 0.62, 0.150), (0.60, 0.36, 0.205)):              # it narrows in steps
        B.lathe(LACQUER, F, [(a, t0 - y), (b, t0 - y - 0.004)][::-1], seg=40)
    for a, y0, y1 in ((0.85, 0.092, 0.150), (0.61, 0.152, 0.206), (0.36, 0.206, 0.262)):
        B.lathe(LACQUER, F, [(a, t0 - y0), (a - 0.01, t0 - y1)], seg=40)
        B.lathe(BRASS, F, [(a, t0 - y1 + 0.004), (a + 0.004, t0 - y1 + 0.012), (a, t0 - y1 + 0.020)], seg=40)
    B.lathe(LACQUER, F, [(0.36, t0 - 0.262), (0.12, t0 - 0.266)][::-1], seg=30)
    # a sheaf of three fins, each edged with brass, round a post
    B.lathe(LACQUER, F, [(0.115, 0.22), (0.115, t0 - 0.26)], seg=18)
    for i in range(6):
        a = 2 * math.pi * i / 6
        T = F.at(0, 0, 0, yaw=a)
        edge = [(0.34, 0.22), (0.235, 0.34), (0.195, 0.52), (0.215, 0.72), (0.31, t0 - 0.262)]
        for (r0, y0), (r1, y1) in zip(edge, edge[1:]):
            for s in (-1, 1):
                P = [(0.10, y0, s * 0.016), (r0, y0, s * 0.016), (r1, y1, s * 0.016), (0.10, y1, s * 0.016)]
                B.poly(LACQUER, T, P if s > 0 else P[::-1], (0, 0, s))
        B.tube(BRASS, T, curve([(r_, y_, 0) for r_, y_ in edge], 9), 0.0185, 6)
    for r_, y0, y1 in ((0.72, 0.0, 0.075), (0.56, 0.075, 0.150), (0.40, 0.150, 0.225)):
        B.lathe(LACQUER, F, [(r_, y0), (r_, y1 - 0.008), (r_ - 0.008, y1), (r_ - 0.17, y1)], seg=40, hard=50)
        B.lathe(BRASS, F, [(r_, y1 - 0.026), (r_ + 0.005, y1 - 0.018), (r_, y1 - 0.010)], seg=40)
    # the purse: a lacquer tray lined with plum velvet, its corners stepped in gold
    V = F.at(AT['purse'][0], t0 + 0.002, AT['purse'][1])
    w, d, hh = 0.80, 0.68, 0.092
    out = [tuple(p) for p in corners([(w / 2, d / 2), (-w / 2, d / 2), (-w / 2, -d / 2), (w / 2, -d / 2)], 0.075, 5)][::-1]
    B.run(LACQUER, V, [(-0.02, 0.0), (0.0, 0.0), (0.008, 0.010), (0.010, hh - 0.012)], out, closed=True)
    B.run(BRASS, V, [(0.010, hh - 0.012)] + round_(-0.002, hh - 0.010, 0.013, 0, 180, 4) + [(-0.016, hh - 0.018)], out, closed=True)
    B.run(LACQUER, V, [(-0.016, hh - 0.018), (-0.024, 0.018)], out, closed=True)
    inn = [((abs(x) - 0.022) * (1 if x > 0 else -1), (abs(z) - 0.022) * (1 if z > 0 else -1)) for x, z in out]
    B.poly(PLUM, V, [(x, 0.018, z) for x, z in inn], (0, 1, 0))
    B.run(GILT, V, [(0.0098, 0.040), (0.0118, 0.044), (0.0098, 0.048)], out, closed=True)
    return B


# ------------------------------------------------------------ on the tables

def tray(B, V, r):
    """Silver, with a gallery of beads."""
    B.lathe(SILVER, V, [(r * 0.94, 0.0), (r * 0.975, 0.006), (r * 0.99, 0.022)] + round_(r * 0.985, 0.030, 0.008, -60, 190, 5) + [(r * 0.965, 0.018), (r * 0.935, 0.0135)], seg=48, hard=60)
    for k0, k1 in ((0.0, 0.34), (0.34, 0.66), (0.66, 0.935)):
        disc(B, V, SILVER, r * k0, r * k1, 0.0135, 40)
    for k in (0.60, 0.80, 0.86):
        B.lathe(SILVER, V, [(r * k - 0.004, 0.0135), (r * k, 0.0165), (r * k + 0.004, 0.0135)], seg=40)


def saucer(B, F, r=0.16):
    B.lathe(CHINA, F, [(0.0, 0.0), (r * 0.50, 0.0), (r * 0.55, 0.008), (r * 0.92, 0.024)], seg=28, hard=60)
    B.lathe(GILT, F, [(r * 0.92, 0.024), (r, 0.031), (r * 0.985, 0.0345), (r * 0.93, 0.031)], seg=28, hard=60)
    B.lathe(CHINA, F, [(r * 0.93, 0.031), (r * 0.52, 0.013), (0.0, 0.012)], seg=28, hard=60)


def cup(B, F, x, y, z, turn=0.0, over=False, full=True):
    """A cone of ivory porcelain on a small foot, a black disc for a handle, gold at its lip."""
    k, tall = 1.0, 0.170
    T = F.at(x, y + (tall * k if over else 0), z, yaw=turn, pitch=math.pi if over else 0, scale=k)
    B.lathe(JET, T, [(0.0, 0.004), (0.046, 0.0), (0.052, 0.006), (0.044, 0.018)], seg=20, hard=50)
    B.lathe(CHINA, T, [(0.044, 0.018), (0.062, 0.042), (0.088, 0.100), (0.104, 0.156)], seg=24, hard=60)
    B.lathe(GILT, T, [(0.104, 0.156), (0.1065, 0.166), (0.1045, 0.1705), (0.1010, 0.166)], seg=24, hard=60)
    B.lathe(CHINA, T, [(0.1010, 0.166), (0.092, 0.135), (0.084, 0.118)], seg=24, hard=60)
    if not over:
        disc(B, T, TEA if full else CHINA, 0.0, 0.0915 if full else 0.086, 0.134 if full else 0.120, 20)
    B.lathe(JET, T.at(0.122, 0.104, 0, pitch=math.pi / 2), [(0.0, -0.0085), (0.040, -0.0085), (0.044, 0.0), (0.040, 0.0085), (0.0, 0.0085)], seg=18, hard=40)


POT_AT, POT_TURN, POT_TIP = (AT['service'][0] + 0.09, AT['service'][1] - 0.02), -math.pi / 2 + 0.55, (0.292, 0.262)


def pot(B, T):
    """A teapot of its time: half a disc of ivory porcelain, thick as a hand, bands of black and gold, a handle and a knob of
    jet. Its spout points along +x."""
    r, w = 0.205, 0.092
    n = 26
    base = 0.040

    def body(a, s):
        return (r * math.cos(a), base + r * math.sin(a) * 1.18, s)
    arc = [math.pi * i / n for i in range(n + 1)]
    for s in (-1, 1):                                                      # its two flat faces, a little full
        c = B.chart(1.0)
        for q0, q1, b0, b1 in ((0.0, 0.5, 1.10, 1.07), (0.5, 0.86, 1.07, 0.96), (0.86, 1.0, 0.96, 0.72)):
            for a, b in zip(arc, arc[1:]):
                P = []
                Nn = []
                for q, k, t in ((q0, b0, a), (q0, b0, b), (q1, b1, b), (q1, b1, a)):
                    P.append((r * q * math.cos(t), base + r * 1.18 * q * math.sin(t), s * w * k))
                    lean = 0.10 + 1.6 * max(0.0, q - 0.80)
                    Nn.append((math.cos(t) * lean, math.sin(t) * lean, s))
                if q0 == 0.0:
                    P, Nn = P[1:], Nn[1:]
                B.poly(CHINA, T, P if s < 0 else P[::-1], Nn if s < 0 else Nn[::-1], chart=c)
        for q in (0.60, 0.68):
            B.tube(GILT if q > 0.62 else JET, T, [(r * q * math.cos(t), base + r * 1.18 * q * math.sin(t), s * w * 1.045) for t in arc[1:-1]], 0.0046, 4)
        lotus(B, GILT, T.at(0, base + 0.020, s * w * 1.085, yaw=0 if s > 0 else math.pi), 0.088)
    for a, b in zip(arc, arc[1:]):                                         # the rim that joins them
        for z0, z1, m in ((-0.72, -0.30, CHINA), (-0.30, 0.30, JET), (0.30, 0.72, CHINA)):
            P = [(r * math.cos(t), base + r * 1.18 * math.sin(t), z * w) for t, z in ((a, z0), (a, z1), (b, z1), (b, z0))]
            Nn = [(math.cos(t), math.sin(t), z * 0.9) for t, z in ((a, z0), (a, z1), (b, z1), (b, z0))]
            B.poly(m, T, P[::-1], Nn[::-1])
    B.block(JET, T, -r - 0.006, r + 0.006, 0.0, base, -w * 0.80, w * 0.80, 0.008, 'x', 'y-')
    B.block(GILT, T, -r - 0.010, r + 0.010, base - 0.010, base + 0.002, -w * 0.84, w * 0.84, 0.003, 'x')
    top = base + r * 1.18
    B.block(JET, T, -0.060, 0.060, top - 0.012, top + 0.018, -0.040, 0.040, 0.006, 'x')
    B.lathe(GILT, T.at(0, top + 0.046, 0, pitch=math.pi / 2), [(0.0, -0.012), (0.030, -0.012), (0.033, 0.0), (0.030, 0.012), (0.0, 0.012)], seg=18, hard=40)
    horn(B, CHINA, T, [(r * 0.84, base + 0.075, 0), (r + 0.030, base + 0.105, 0), (r + 0.062, base + 0.165, 0), (POT_TIP[0], POT_TIP[1], 0)], (0.036, 0.027, 0.020, 0.0165), 10, 10)
    B.lathe(GILT, T.at(POT_TIP[0] - 0.004, POT_TIP[1] - 0.006, 0, roll=-0.42), [(0.0165, -0.010), (0.0195, 0.0), (0.0175, 0.008), (0.012, 0.006)], seg=12)
    horn(B, JET, T, [(-r * 0.80, top - 0.075, 0), (-r - 0.075, top - 0.060, 0), (-r - 0.120, top - 0.115, 0), (-r - 0.110, base + 0.062, 0), (-r + 0.012, base + 0.036, 0)], (0.015, 0.0165, 0.0175, 0.0165, 0.014), 8, 14)


def butterflies(B, F):
    """Palmiers, which Shanghai calls butterflies: ribbons of sugared pastry rolled in from both ends."""
    saucer(B, F, 0.262)
    bake, dark = M('plain', '#e0a850', 0.55), M('plain', '#b06f28', 0.5)
    for x, y, z, yaw, tip in ((-0.085, 0.030, 0.055, 0.35, 0.10), (0.080, 0.030, 0.070, -0.5, 0.12), (0.005, 0.046, -0.050, 0.05, 0.34)):
        T = F.at(x, y, z, yaw=yaw, pitch=tip)
        half = [(0.0, 0.088), (0.046, 0.062), (0.092, 0.016), (0.100, -0.034), (0.070, -0.074), (0.030, -0.068), (0.012, -0.030), (0.024, 0.012), (0.052, 0.014), (0.068, -0.016), (0.052, -0.042), (0.038, -0.026)]
        for s in (-1, 1):
            for m, wide, dy, seg in ((bake, 0.0145, 0.0, 6), (dark, 0.0056, 0.0112, 4)):
                B.tube(m, T, curve([(s * a, dy, b) for a, b in half], 24), wide, seg, caps=True)


def osmanthus(B, F):
    """Osmanthus jelly cut in lozenges, amber and clear, with the small gold flowers in it, a wolfberry on each."""
    saucer(B, F, 0.255)
    jelly, milk = M('glass', '#f0b040', 0.05, emit=0.62), M('plain', '#f6ead0', 0.35)
    for i, (x, z, yaw) in enumerate(((-0.082, 0.050, 0.2), (0.078, 0.058, -0.3), (-0.010, -0.066, 0.9), (0.116, -0.062, 0.4))):
        T = F.at(x, 0.030, z, yaw=yaw)
        q = [(-0.080, 0.0), (0.0, -0.050), (0.080, 0.0), (0.0, 0.050)]
        for y0, y1, m in ((0.0, 0.022, milk), (0.022, 0.062, jelly)):
            for (x0, z0), (x1, z1) in zip(q, q[1:] + q[:1]):
                B.poly(m, T, [(x0, y0, z0), (x1, y0, z1), (x1, y1, z1), (x0, y1, z0)][::-1], ((z1 - z0), 0, -(x1 - x0)))
            B.poly(m, T, [(a, y1, b) for a, b in q][::-1], (0, 1, 0))
        for k in range(5):
            a = 2.4 * k + i
            B.ball(M('plain', '#e89a1c', 0.5), T, 0.030 * math.cos(a), 0.030 + 0.007 * k, 0.018 * math.sin(a), 0.0052, 5, 3)
        B.ball(M('plain', '#c22a1c', 0.25), T, 0, 0.066, 0, 0.011, 8, 5, 0.8)


def ware():
    """What stands on the four tables: a silver tray with the pot and two cups; a lacquer bowl lined with velvet for the dice;
    cups turned over beside one that is full; butterfly pastries, or osmanthus jelly."""
    B = Build('corner', 9)
    for q in range(4):
        a = q * math.pi / 2
        c = (math.sin(a) + math.cos(a)) * SIDE_D, (math.cos(a) - math.sin(a)) * SIDE_D
        F = X().at(c[0], FLOOR_Y + SIDE_T + 0.0015, c[1], yaw=a)
        (osmanthus if q % 2 else butterflies)(B, F.at(AT['side'][0], 0, AT['side'][1], yaw=0.35))
        if q == 1:
            V = F.at(AT['service'][0], 0, AT['service'][1])
            tray(B, V, 0.452)
            pot(B, F.at(POT_AT[0], 0.014, POT_AT[1], yaw=POT_TURN))
            for x, z, t in ((-0.265, 0.150, 2.6), (-0.250, -0.150, 3.5)):
                saucer(B, V.at(x, 0.014, z), 0.135)
                cup(B, V, x, 0.026, z, t, False, z > 0)
        elif q == 2:
            V = F.at(AT['dice'][0] - 0.02, 0, AT['dice'][1])
            r = 0.430
            B.lathe(LACQUER, V, [(r - 0.10, 0.0), (r - 0.09, 0.012), (r - 0.02, 0.030), (r + 0.002, 0.070), (r + 0.004, 0.128)], seg=48, hard=50)
            for y, rr in ((0.052, r - 0.004), (0.066, r + 0.002)):
                B.lathe(GILT, V, [(rr, y - 0.004), (rr + 0.005, y), (rr, y + 0.004)], seg=48)
            B.lathe(BRASS, V, [(r + 0.004, 0.128)] + round_(r - 0.008, 0.130, 0.012, 0, 180, 6) + [(r - 0.022, 0.120)], seg=48, hard=60)
            B.lathe(PLUM, V, [(r - 0.022, 0.122), (r - 0.030, 0.060), (r - 0.044, 0.030), (r - 0.075, 0.0165), (0.20, 0.0160), (0.0, 0.0160)], seg=48)
        else:
            V = F.at(AT['service'][0], 0, AT['service'][1])
            tray(B, V, 0.285)
            for i in range(3):
                t = math.tau * i / 3 + 0.4
                cup(B, V, 0.140 * math.cos(t), 0.014, 0.140 * math.sin(t), -t + 0.7, True)
            saucer(B, F.at(-0.02, 0, -0.76), 0.150)
            cup(B, F, -0.02, 0.013, -0.76, 0.9 + q)
    return B


def lamp():
    """Three tiers of frosted glass blades in brass, the widest above, a drop of crystal below. Its origin is where the game hangs
    a lamp."""
    B = Build('corner', 5)
    F = X()
    top = 3.72
    tiers = ((0.78, 0.36, 1.02, 22), (0.56, -0.18, 0.40, 16), (0.35, -0.64, -0.14, 11))
    for r, y0, y1, n in tiers:
        for i in range(n):
            a = 2 * math.pi * i / n
            T = F.at(r * math.cos(a), 0, r * math.sin(a), yaw=math.pi / 2 - a)
            w = math.pi * r / n * 0.80
            k0 = len(B.fin)
            lo, hi = y0 - 0.075, y1 + 0.055
            m = M('glow', '#ffe0b0', emit=1.0)
            ym = (lo + hi) / 2
            for q0, q1 in ((lo, ym), (ym, hi)):                            # a blade with a fold down its middle, open top and bottom
                for s in (-1, 1):
                    P = [(0, q0, 0.034), (s * w, q0, 0.0), (s * w, q1, 0.0), (0, q1, 0.034)]
                    B.poly(m, T, P if s > 0 else P[::-1], (s * 0.5, 0, 1))
                    P = [(0, q0, -0.004), (s * w, q0, -0.010), (s * w, q1, -0.010), (0, q1, -0.004)]
                    B.poly(m, T, P[::-1] if s > 0 else P, (0, 0, -1))
            for e in range(k0, len(B.fin)):
                t = abs(B.pos[e][1] - ym) / ((hi - lo) / 2)
                B.fin[e] = (B.fin[e][0], B.fin[e][1], 1.75 - 0.95 * t)
        for y, d in ((y0, 0.030), (y1, 0.030)):
            B.lathe(BRASS, F, [(r - 0.030, y - 0.022), (r + 0.052, y - 0.022), (r + 0.056, y), (r + 0.052, y + 0.022), (r - 0.030, y + 0.022), (r - 0.030, y - 0.022)], seg=40, hard=30)
        for i in range(3):
            a = 2 * math.pi * i / 3 + r
            B.tube(BRASS, F, [(r * math.cos(a), y0, r * math.sin(a)), (0.05 * math.cos(a), y0, 0.05 * math.sin(a))], 0.012, 5)
        B.lathe(M('glow', '#fff0d4', emit=1.6), F, [(0.0, y0 + 0.03), (r - 0.04, y0 + 0.03)], seg=24)      # what one sees looking up into it
    y = -0.72                                                              # the drop
    B.lathe(BRASS, F, [(0.0, y + 0.02), (0.16, y + 0.02), (0.17, y - 0.02), (0.10, y - 0.04), (0.05, y - 0.08), (0.0, y - 0.09)][::-1], seg=20, hard=40)
    B.lathe(M('glass', '#fff2d8', 0.03, emit=0.30), F, [(0.0, y - 0.27), (0.055, y - 0.17), (0.0, y - 0.08)], seg=8, hard=20)
    for r, y0, y1 in ((0.60, 1.06, 1.12), (0.42, 1.12, 1.18), (0.25, 1.18, 1.26), (0.12, 1.26, 1.40)):                               # its crown goes up in steps
        B.lathe(BRASS if r != 0.42 else LACQUER, F, [(r, y0), (r, y1 - 0.01), (r - 0.012, y1), (r - 0.19 if r > 0.2 else 0.03, y1)], seg=36, hard=40)
        B.lathe(BRASS, F, [(r - 0.16 if r > 0.2 else 0.0, y0), (r, y0)], seg=36)
    B.tube(BRASS, F, [(0, 1.38, 0), (0, top, 0)], 0.030, 10)
    for y in (1.70, 2.70):
        for d, r in ((-0.05, 0.05), (0.0, 0.075), (0.05, 0.05)):
            B.lathe(BRASS, F, [(0.03, y + d - 0.022), (r, y + d - 0.012), (r, y + d + 0.012), (0.03, y + d + 0.022)], seg=14, hard=40)
    return B


SET = dict(chair=chair, side=side, ware=ware, lamp=lamp)
SAYS = dict(chair=dict(solid=True), ware=dict(spout=[round(v, 3) for v in (POT_AT[0] + POT_TIP[0] * math.cos(POT_TURN), FLOOR_Y + SIDE_T + 0.0155 + POT_TIP[1], POT_AT[1] - POT_TIP[0] * math.sin(POT_TURN))]))
