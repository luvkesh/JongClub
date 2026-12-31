"""The penthouse's own furniture (see lit_set.py): chairs of teak and woven cane that stand like a pair of compasses, after the
ones made for Chandigarh; round tables of white marble on a fluted drum; white porcelain, lime water, macarons and figs; and a
lamp like an armillary sphere, rings of lit alabaster round a small moon.
"""
import math
import random

from mathutils import Vector

import penthouse_art
from lit_kit import FLOOR_Y, M, X, Build
from lit_parts import fluted
from lit_rooms import round_
from lit_set import AT, SIDE_D, SIDE_T, beam, corners, curve, disc, dyed, horn, nail, rrect, soft, sweep

ART = penthouse_art.layout()[2]
TEAK = dyed('timber', '#8c5c36', 0.72, fine=1.6)
PEG = M('plain', '#4a2c18', 0.5)
CANE = M('paint', '#ffffff', 0.62)
LINEN = M('cloth', '#dfd9cc', 1.0, 1.0, fine=1.7)      # cloth that says it is metal is undyed linen
CORD = M('plain', '#cdbfa6', 0.9)
WAVE = M('wave', '#ffffff', 0.9)
STONE = M('travertine', '#ffffff', 1.0)
BRASS = M('plain', '#dcb56c', 0.24, 1.0)
CHINA = M('plain', '#f3f0e8', 0.12)
SEA = M('plain', '#3e86a0', 0.10)
FELT = M('cloth', '#3f6f86', 1.0, 1.0, fine=2.4)
TEA = M('plain', '#b9701f', 0.05)
CLEAR = M('glass', '#e9f4ef', 0.03, emit=0.06)


# ------------------------------------------------------------ a chair

# From the seat up into the back in one bent line: (height, depth), front to top.
STILE = [(0.850, -0.500), (0.850, -0.160), (0.850, 0.180), (0.880, 0.390), (1.060, 0.505), (1.400, 0.560), (1.850, 0.622), (2.330, 0.712)]


def paddle(B, m, T, line, wide, y, thick=0.052, r=0.016):
    """A flat arm along `line` (x, z), as wide as `wide` says at each point; its ends are round. `y` is its top at each point."""
    n = len(line)
    P = [Vector((a, 0, b)) for a, b in line]
    left, right = [], []
    for i, p in enumerate(P):
        t = (P[min(i + 1, n - 1)] - P[max(i - 1, 0)]).normalized()
        o = Vector((t.z, 0, -t.x))
        left.append((p + o * wide[i] / 2, o, y[i]))
        right.append((p - o * wide[i] / 2, -o, y[i]))
    cap = []
    for i, s in ((-1, 1), (0, -1)):
        t = (P[-1] - P[-2] if i else P[0] - P[1]).normalized()
        o = Vector((t.z, 0, -t.x)) * s
        cap.append([(P[i] + (o * math.cos(a) + t * math.sin(a) * 0.62) * wide[i] / 2, (o * math.cos(a) + t * math.sin(a)).normalized(), y[i]) for a in (math.pi * k / 8 for k in range(1, 8))])
    ring = left + cap[0] + right[::-1] + cap[1][::-1]
    sec = [(-r, 0.0, 0.25, 1.0), (-r * 0.3, -r * 0.3, 0.75, 0.75), (0.0, -r, 1.0, 0.2), (0.0, -thick + r, 1.0, -0.2), (-r, -thick, 0.25, -1.0)]
    at = lambda q, s: (q[0].x + q[1].x * s[0], q[2] + s[1], q[0].z + q[1].z * s[0])
    nr = lambda q, s: (q[1].x * s[2], s[3], q[1].z * s[2])
    k = len(ring)
    c, j = B.chart(1.0), B.jit()
    uv = lambda p: (p[2] + j[0], p[0] + j[1])
    for a, b in zip(sec, sec[1:]):
        for i in range(k):
            q, w = ring[i], ring[(i + 1) % k]
            pts = [at(q, a), at(w, a), at(w, b), at(q, b)]
            B.poly(m, T, pts, [nr(q, a), nr(w, a), nr(w, b), nr(q, b)], [(p[2] + j[0], p[0] + p[1] + j[1]) for p in pts], c, [(p[2], p[0] + p[1]) for p in pts])
    # the top and the under side, in strips between its two edges
    for s, up in ((sec[0], 1), (sec[-1], -1)):
        for i in range(n - 1):
            pts = [at(left[i], s), at(left[i + 1], s), at(right[i + 1], s), at(right[i], s)]
            B.poly(m, T, pts, (0, up, 0), [uv(p) for p in pts], c, [(p[2], p[0]) for p in pts])
        for i, e in ((-1, cap[0]), (0, cap[1])):
            pts = [at(q, s) for q in ([left[i], *e, right[i]])]
            B.poly(m, T, pts, (0, up, 0), [uv(p) for p in pts], c, [(p[2], p[0]) for p in pts])


def chair():
    B = Build('corner', 71)
    F = X()
    side = curve([(0, y, z) for y, z in STILE], 30)
    half = lambda y: 0.535 + 0.035 * min(1.0, max(0.0, (y - 0.9) / 1.4))      # the back is a little wider at its top
    x_ = lambda y: half(y)
    zs = lambda y: next(a.z + (b.z - a.z) * (y - a.y) / max(1e-6, b.y - a.y) for a, b in zip(side[9:], side[10:]) if b.y >= y - 1e-6)
    top = STILE[-1][0]
    for s in (-1, 1):
        beam(B, TEAK, F, [(s * x_(p.y), p.y, p.z) for p in side], 0.066, 0.088, 0.026, (1, 0, 0), lambda t: 1.0 - 0.12 * t, 3)
        # two legs like a pair of compasses, thickest where the seat hangs between them, and the arm across their heads
        x = s * 0.640
        for zf, zt in ((-0.555, -0.055), (0.655, 0.085)):
            pts = [(x, 1.405 * t, zf + (zt - zf) * t) for t in (i / 8 for i in range(9))]
            beam(B, TEAK, F, pts, 0.078, 0.118, 0.024, (1, 0, 0), lambda t: 0.56 + 0.44 * min(1.0, t / 0.60) - 0.20 * max(0.0, (t - 0.60) / 0.40), 3)
            zq = zf + (zt - zf) * 0.850 / 1.405
            B.lathe(PEG, F.at(x + s * 0.039, 0.850, zq, yaw=s * math.pi / 2, pitch=0).at(0, 0, 0, pitch=math.pi / 2), [(0.022, 0.0), (0.022, 0.0035), (0.0, 0.0045)], seg=10)
            B.tube(TEAK, F, [(s * 0.60, 0.850, zq), (s * 0.50, 0.850, zq)], 0.030, 8)
        paddle(B, TEAK, F, [(x + s * (0.004 + 0.018 * math.sin(math.pi * t)), -0.470 + 0.985 * t) for t in (i / 12 for i in range(13))],
               [0.150 - 0.052 * t + 0.016 * math.sin(math.pi * t) for t in (i / 12 for i in range(13))], [1.452 - 0.030 * t for t in (i / 12 for i in range(13))])
    # rails: two under the seat, one at its front, two that hold the cane of the back, a little hollowed for whoever leans there
    for z, y, w, h in ((-0.470, 0.850, 0.066, 0.084), (0.330, 0.862, 0.060, 0.070)):
        beam(B, TEAK, F, [(-0.515 + 1.03 * i / 4, y, z) for i in range(5)], h, w, 0.022, (0, 1, 0))
    BOW = 0.070
    bow = lambda u: BOW * (1 - u * u)
    rails = (1.235, top - 0.010)
    for y, h in ((rails[0], 0.084), (rails[1], 0.098)):
        w, z = x_(y) - 0.012, zs(min(y, top - 0.02))
        beam(B, TEAK, F, [(w * u, y + (0.020 * (1 - u * u) if y > 2 else 0.0), z + bow(u)) for u in (-1 + 2 * i / 14 for i in range(15))], h, 0.066, 0.026, (0, 1, 0), None, 3)
    # the cane, drawn tight between them: one face to the sitter, one to the room
    u0, v0, u1, v1 = ART['cane']
    lo, hi = rails[0] + 0.030, rails[1] - 0.030

    def web(u, v):
        y = lo + (hi - lo) * v
        return ((x_(y) - 0.024) * (2 * u - 1), y, zs(y) + bow(2 * u - 1) * (0.97 + 0.0 * v))
    nu, nv = 10, 5
    for sg in (-1, 1):
        for i in range(nu):
            for j in range(nv):
                ix = ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))
                P = [Vector(web(a / nu, b / nv)) + Vector((0, 0, sg * 0.006)) for a, b in ix]
                N = [(-(2 * a / nu - 1) * 0.24 * sg * -1, 0.10 * -sg, sg) for a, b in ix]
                B.poly(CANE, F, P, N, [(u0 + (u1 - u0) * a / nu, v0 + (v1 - v0) * b / nv) for a, b in ix])
    # a spline of split cane lies in the groove all round it
    edge = [web(u, 0.0) for u in (i / 12 for i in range(13))] + [web(1.0, v) for v in (0.25, 0.5, 0.75)] + [web(u, 1.0) for u in (1 - i / 12 for i in range(13))] + [web(0.0, v) for v in (0.75, 0.5, 0.25)]
    for sg in (-1, 1):
        B.tube(M('plain', '#d3b07c', 0.6), F, [(a, b, c + sg * 0.012) for a, b, c in edge], 0.0085, 5, closed=True)
    # the seat: a board nobody sees, a full cushion of linen with a corded edge, tied to the back with two tapes
    B.block(TEAK, F, -0.505, 0.505, 0.828, 0.878, -0.44, 0.31, 0.01, 'x')
    ring = corners([(-0.500, 0.405), (0.500, 0.405), (0.520, -0.535), (-0.520, -0.535)], 0.105, 5)
    dome = [(0.0, 0.158), (0.35, 0.155), (0.62, 0.147), (0.80, 0.132), (0.91, 0.112), (0.97, 0.088), (0.992, 0.062)]
    soft(B, LINEN, F, ring, dome + [(1.0, 0.040), (0.992, 0.014), (0.965, 0.0)], 0.880)
    mid = Vector((sum(p[0] for p in ring) / len(ring), sum(p[1] for p in ring) / len(ring)))
    for k, h in ((0.978, 0.092), (0.978, 0.006)):
        B.tube(CORD, F, [(mid.x + (p[0] - mid.x) * k, 0.880 + h, mid.y + (p[1] - mid.y) * k) for p in ring], 0.0105, 6, closed=True)
    for s in (-1, 1):
        x, y, z = s * x_(0.97), 0.985, zs(0.985)
        B.tube(CORD, F, [(x + 0.050 * math.cos(t), y + 0.010 * math.sin(2 * t), z + 0.062 * math.sin(t)) for t in (math.tau * i / 12 for i in range(12))], 0.012, 5, closed=True)
        for d, l in ((-0.35, 0.115), (0.30, 0.135)):
            B.tube(CORD, F, [(x - s * 0.020, y, z - 0.062), (x - s * 0.020 + 0.03 * d, y - 0.045, z - 0.078), (x - s * 0.020 + 0.10 * d, y - l, z - 0.072)], 0.008, 4)
    return B


# ------------------------------------------------------------ a side table

def drum(B, F, m, r, y0, y1, n=30, bite=0.030, rows=3):
    """A drum with hollow flutes, sharp between them."""
    per = 4
    k = n * per
    c, j = B.chart(m.dens), B.jit()

    def at(i):
        a = math.tau * i / k
        q = r - bite * math.sin(math.pi * (i % per) / per) ** 0.8
        return Vector((q * math.cos(a), 0, q * math.sin(a)))
    for i in range(k):
        p, q = at(i), at(i + 1)
        f = (i % per + 0.5) / per * 2 - 1
        a0, a1 = math.tau * i / k, math.tau * (i + 1) / k
        # inside a flute the way out swings over from one side to the other
        turn = lambda a, t: Vector((math.cos(a - t), 0, math.sin(a - t)))
        g = 0.95
        n0, n1 = turn(a0, -g * ((i % per) / per * 2 - 1)), turn(a1, -g * ((i % per + 1) / per * 2 - 1))
        for h in range(rows):
            ya, yb = y0 + (y1 - y0) * h / rows, y0 + (y1 - y0) * (h + 1) / rows
            pts = [(p.x, ya, p.z), (q.x, ya, q.z), (q.x, yb, q.z), (p.x, yb, p.z)]
            uv = [(math.tau * r * (i + e) / k + j[0], y + j[1]) for e, y in ((0, ya), (1, ya), (1, yb), (0, yb))]
            B.poly(m, F, pts, [tuple(n0), tuple(n1), tuple(n1), tuple(n0)], uv, c)


def side():
    """White marble, a hand thick, on a fluted drum of travertine that stands in a ring of brass."""
    B = Build('corner', 73)
    F = X()
    r, t = 1.140, SIDE_T
    disc(B, F, WAVE, 0.0, r * 0.45, t, 44, 1.0)
    disc(B, F, WAVE, r * 0.45, r - 0.020, t, 44, 1.0)
    B.lathe(WAVE, F, [(r - 0.020, t), (r - 0.006, t - 0.005), (r, t - 0.018), (r, t - 0.066), (r - 0.010, t - 0.080), (r - 0.060, t - 0.086)][::-1], seg=60, hard=55)
    B.lathe(WAVE, F, [(0.60, t - 0.0865), (r - 0.060, t - 0.086)], seg=40)
    B.lathe(BRASS, F, [(0.645, t - 0.122), (0.668, t - 0.118), (0.672, t - 0.104), (0.668, t - 0.090), (0.60, t - 0.0865)], seg=48, hard=50)
    drum(B, F, STONE, 0.645, 0.085, t - 0.120)
    B.lathe(BRASS, F, [(0.0, 0.0), (0.700, 0.0), (0.708, 0.010), (0.708, 0.050), (0.698, 0.064), (0.655, 0.070), (0.645, 0.088)][1:], seg=56, hard=50)
    # the purse: a tray of teak, its floor pale blue felt
    V = F.at(AT['purse'][0], t + 0.002, AT['purse'][1])
    w, d, h = 0.80, 0.68, 0.092
    out = [tuple(p) for p in corners([(w / 2, d / 2), (-w / 2, d / 2), (-w / 2, -d / 2), (w / 2, -d / 2)], 0.110, 6)][::-1]
    B.run(TEAK, V, [(-0.02, 0.0), (0.0, 0.0), (0.007, 0.006), (0.011, 0.020), (0.012, h - 0.014)] + round_(-0.002, h - 0.014, 0.014, 0, 180, 5) + [(-0.020, 0.040), (-0.026, 0.018)], out, closed=True)
    inn = [((abs(x) - 0.024) * (1 if x > 0 else -1), (abs(z) - 0.024) * (1 if z > 0 else -1)) for x, z in out]
    B.poly(FELT, V, [(x, 0.018, z) for x, z in inn], (0, 1, 0))
    B.run(BRASS, V, [(0.0118, 0.044), (0.0138, 0.048), (0.0118, 0.052)], out, closed=True)
    return B


# ------------------------------------------------------------ on the tables

def salver(B, V, r):
    """A tray turned from one piece of teak, a thin line of brass let into its rim."""
    B.lathe(TEAK, V, [(r - 0.050, 0.0), (r - 0.020, 0.004), (r - 0.002, 0.020), (r, 0.040)] + round_(r - 0.010, 0.040, 0.010, 10, 180, 5) + [(r - 0.026, 0.024), (r - 0.040, 0.016)], seg=48, hard=60)
    disc(B, V, TEAK, 0.0, (r - 0.040) * 0.5, 0.016, 40, 1.0)
    disc(B, V, TEAK, (r - 0.040) * 0.5, r - 0.040, 0.016, 40, 1.0)
    B.lathe(BRASS, V, [(r - 0.056, 0.0163), (r - 0.052, 0.0178), (r - 0.048, 0.0163)][::-1], seg=48)


def plate(B, F, r):
    B.lathe(CHINA, F, [(0.0, 0.0), (r * 0.56, 0.0), (r * 0.60, 0.008), (r * 0.94, 0.024), (r, 0.034), (r * 0.985, 0.0385)], seg=32, hard=60)
    B.lathe(SEA, F, [(r * 0.985, 0.0385), (r * 0.955, 0.0345)], seg=32)
    B.lathe(CHINA, F, [(r * 0.955, 0.0345), (r * 0.60, 0.015), (0.0, 0.013)], seg=32, hard=60)


def cup(B, F, x, y, z, over=False, full=True):
    """A cup without a handle, as thin as a shell: white outside, the sea within."""
    tall = 0.142
    T = F.at(x, y + (tall if over else 0), z, pitch=math.pi if over else 0)
    B.lathe(CHINA, T, [(0.0, 0.006), (0.040, 0.004), (0.043, 0.0), (0.049, 0.002), (0.051, 0.014), (0.074, 0.034), (0.093, 0.072), (0.100, 0.118), (0.1015, 0.138), (0.0990, 0.1425)], seg=24, hard=60)
    B.lathe(SEA, T, [(0.0990, 0.1425), (0.0960, 0.137), (0.0930, 0.105), (0.080, 0.062)], seg=24, hard=60)
    if not over:
        disc(B, T, TEA if full else SEA, 0.0, 0.0940 if full else 0.083, 0.112 if full else 0.066, 20)


POT_AT, POT_TURN, POT_TIP = (AT['service'][0] + 0.09, AT['service'][1] - 0.02), -math.pi / 2 + 0.55, (0.318, 0.262)


def pot(B, T):
    """A round white pot under a tall hoop of teak, one line of blue about its shoulder. Its spout points along +x."""
    B.lathe(CHINA, T, [(0.0, 0.0), (0.108, 0.0), (0.116, 0.008), (0.112, 0.020), (0.158, 0.046), (0.196, 0.092), (0.206, 0.140), (0.196, 0.186), (0.168, 0.224)], seg=36, hard=60)
    B.lathe(SEA, T, [(0.168, 0.224), (0.158, 0.2325)], seg=36)
    B.lathe(CHINA, T, [(0.158, 0.2325), (0.120, 0.2540), (0.112, 0.2560)], seg=36)
    B.lathe(CHINA, T, [(0.112, 0.2570), (0.118, 0.2610), (0.112, 0.2670), (0.070, 0.2830), (0.022, 0.2900), (0.018, 0.2960)], seg=30, hard=50)
    B.lathe(TEAK, T, [(0.016, 0.292), (0.018, 0.300), (0.030, 0.312), (0.033, 0.326), (0.024, 0.338), (0.0, 0.342)], seg=16, hard=60)
    horn(B, CHINA, T, [(0.168, 0.096, 0), (0.232, 0.122, 0), (0.272, 0.190, 0), (POT_TIP[0], POT_TIP[1], 0)], (0.050, 0.033, 0.023, 0.0175), 12, 11)
    for s in (-1, 1):                                                      # two ears hold the hoop
        B.ball(CHINA, T, 0, 0.226, s * 0.166, 0.024, 10, 6, 1.1)
        B.lathe(BRASS, T.at(0, 0.238, s * 0.170), [(0.0205, 0.0), (0.0225, 0.004), (0.0225, 0.022), (0.0205, 0.026)], seg=12)
    B.tube(TEAK, T, curve([(0, 0.262, -0.171), (0, 0.352, -0.178), (0, 0.440, -0.130), (0, 0.474, 0.0), (0, 0.440, 0.130), (0, 0.352, 0.178), (0, 0.262, 0.171)], 26), 0.0165, 9)


def lime(B, T, r, rnd):
    """A slice of lime standing on edge: T looks along its middle."""
    rind, pith, flesh = M('plain', '#5f8f2c', 0.4), M('plain', '#eef0cf', 0.6), M('glass', '#b9d15c', 0.2, emit=0.74)
    B.lathe(rind, T, [(r, -0.008), (r * 1.03, 0.0), (r, 0.008)], seg=20)
    for s in (-1, 1):
        for i in range(20):
            a, b = math.tau * i / 20, math.tau * (i + 1) / 20
            p = [(q * math.cos(t), s * 0.008, q * math.sin(t)) for q, t in ((0, a), (r, a), (r, b))]
            B.poly(pith, T, p, (0, s, 0))
        for i in range(8):
            a = math.tau * i / 8
            e, q0, q1 = 0.30, r * 0.16, r * 0.84
            p = [(q * math.cos(a + t), s * 0.0092, q * math.sin(a + t)) for q, t in ((q0, 0), (q1, -e), (q1 * 1.03, 0), (q1, e))]
            B.poly(M('plain', '#a9c84a', 0.25), T, p, (0, s, 0))


def cooler(B, F, x, z, rnd, turn=0.0):
    """Lime water in a tall glass: ice, a slice on the rim, mint, and a straw of steel."""
    T = F.at(x, 0, z, yaw=turn)
    B.lathe(M('cloth', '#b9c9c8', 1.0, 1.0), T, [(0.0, 0.006), (0.128, 0.006), (0.132, 0.0)][::-1], seg=26)
    B.lathe(M('glass', '#e4f1ea', 0.03, emit=0.34), T, [(0.0, 0.020), (0.074, 0.020), (0.078, 0.010), (0.0, 0.008)][::-1], seg=18)
    B.lathe(CLEAR, T, [(0.078, 0.010), (0.082, 0.030), (0.092, 0.330)], seg=22, hard=70)
    B.lathe(M('glass', '#dcebb0', 0.04, emit=0.30), T, [(0.074, 0.030), (0.084, 0.262)], seg=22, hard=70)
    disc(B, T, M('glass', '#e4efbe', 0.03, emit=0.42), 0.0, 0.084, 0.262, 18)
    for i in range(5):                                                     # ice
        a = 2.4 * i + turn
        q = 0.034 if i else 0.0
        U = T.at(q * math.cos(a), (0.075, 0.130, 0.180, 0.225, 0.248)[i], q * math.sin(a), yaw=a, pitch=0.35 * math.sin(3.0 * i + turn), roll=0.4 * math.cos(2.0 * i))
        B.block(M('glass', '#f6fbf8', 0.05, emit=0.34), U, -0.030, 0.030, -0.030, 0.030, -0.030, 0.030, 0.008, 'x')
    B.tube(M('plain', '#dfe2e2', 0.16, 1.0), T, [(-0.030, 0.030, 0.012), (0.020, 0.210, -0.006), (0.066, 0.372, -0.024), (0.104, 0.430, -0.038)], 0.0068, 7)
    lime(B, T.at(-0.060, 0.330, 0.060, yaw=0.8, pitch=math.pi / 2), 0.058, rnd)
    leaf = M('plain', '#4f8a3c', 0.55)
    for i in range(9):                                                     # a sprig of mint: small leaves in pairs, folded along the middle
        a, up = 2.4 * i, 0.275 + 0.014 * i
        d, l = Vector((math.cos(a), 0.55 + 0.05 * i, math.sin(a))).normalized(), 0.056 - 0.0035 * i
        e = Vector((-math.sin(a), 0, math.cos(a)))
        o = Vector((0.026, up, -0.044))
        ctr = o + d * l * 0.5 - Vector((0, 0.005, 0))
        for s in (-1, 1):
            B.poly(leaf.stain(0.82 + 0.05 * i), T, [tuple(o), tuple(ctr + e * s * l * 0.40), tuple(o + d * l)], tuple(Vector((0, 1, 0)) + e * s * 0.3))
            B.poly(leaf.stain(0.72 + 0.04 * i), T, [tuple(o), tuple(o + d * l), tuple(ctr + e * s * l * 0.40)], tuple(-Vector((0, 1, 0)) - e * s * 0.3))


def macaron(B, T, hue, k=1.0):
    """Two smooth shells with a ruffled foot, cream between them."""
    c = M('plain', hue, 0.55)
    r = 0.072 * k
    B.lathe(c, T, [(0.0, 0.0), (r * 0.72, 0.003), (r * 0.96, 0.014), (r * 0.98, 0.021)], seg=18, hard=70)
    B.lathe(c.stain(0.86), T, [(r * 0.98, 0.021), (r * 1.04, 0.025), (r * 1.00, 0.030)], seg=18, hard=80)
    B.lathe(M('plain', '#f3e7cf', 0.5), T, [(r * 0.92, 0.030), (r * 0.95, 0.036), (r * 0.92, 0.043)], seg=16)
    B.lathe(c.stain(0.86), T, [(r * 1.00, 0.043), (r * 1.04, 0.048), (r * 0.98, 0.052)], seg=18, hard=80)
    B.lathe(c, T, [(r * 0.98, 0.052), (r * 0.94, 0.063), (r * 0.70, 0.075), (r * 0.36, 0.080), (0.0, 0.0815)], seg=18, hard=70)


def macarons(B, F, rnd):
    """On a small stand of marble, one leaning on another."""
    r = 0.262
    B.lathe(BRASS, F, [(0.0, 0.0), (0.105, 0.0), (0.110, 0.008), (0.040, 0.022), (0.026, 0.045), (0.040, 0.066)][1:], seg=24, hard=50)
    B.lathe(WAVE, F, [(0.030, 0.066), (r - 0.012, 0.068), (r, 0.076), (r, 0.090), (r - 0.010, 0.098)], seg=36, hard=50)
    disc(B, F, WAVE, 0.0, r - 0.010, 0.098, 36, 1.0)
    hues = ('#b7c68c', '#e6aeb0', '#efd884', '#9fc6d2', '#c39a72', '#f0ead8', '#d9a0b6')
    spots = [(0.150 * math.cos(math.tau * i / 6 + 0.3), 0.150 * math.sin(math.tau * i / 6 + 0.3)) for i in range(6)]
    for i, (x, z) in enumerate(spots):
        macaron(B, F.at(x, 0.098, z, yaw=i), hues[i])
    macaron(B, F.at(0.0, 0.098, 0.0), hues[6])
    for i, a in enumerate((0.8, 2.9, 5.0)):
        macaron(B, F.at(0.078 * math.cos(a), 0.180, 0.078 * math.sin(a), yaw=a), hues[(i * 2 + 3) % 7])
    macaron(B, F.at(0.012, 0.300, 0.006, pitch=1.22, roll=0.25), hues[1])


def figs(B, F, rnd):
    """Figs on a white plate, one cut open, with green pistachios and a spoon of honey."""
    plate(B, F, 0.262)
    skin = ('#4b2a47', '#5b3452', '#3d2440')
    whole = [(0.0, 0.0), (0.030, 0.002), (0.056, 0.018), (0.068, 0.046), (0.060, 0.078), (0.038, 0.104), (0.016, 0.124), (0.011, 0.142), (0.0, 0.144)]
    for i, (x, z, tip, a) in enumerate(((-0.100, -0.030, 0.0, 0.3), (-0.020, -0.115, 0.25, 2.0), (0.030, 0.000, -0.15, 4.0))):
        B.lathe(M('plain', skin[i], 0.42), F.at(x, 0.018, z, yaw=a, pitch=tip), whole, seg=16, hard=80)
    for x, z, a in ((0.120, 0.070, 0.5), (0.020, 0.125, 2.2), (0.130, -0.070, -0.6)):      # halves, their hearts up
        T = F.at(x, 0.030, z, yaw=a, pitch=-1.35)
        n = 16
        rim = []
        for i in range(n):
            t = math.pi * 2 * i / n
            w, l = 0.062 * math.sin(t), 0.066 * -math.cos(t)
            rim.append((w * (1.0 - 0.30 * max(0.0, l / 0.066)), 0.062 + l * (1.0 if l < 0 else 1.22), 0.0))
        c = (0.0, 0.056, 0.0)
        for k0, k1, h0, h1, m in ((1.0, 0.86, 0.0, 0.002, M('plain', '#e9dcc0', 0.6)), (0.86, 0.62, 0.002, 0.004, M('plain', '#c9606a', 0.35)), (0.62, 0.0, 0.004, 0.006, M('plain', '#a53146', 0.28))):
            for i in range(n):
                p, q = rim[i], rim[(i + 1) % n]
                f = lambda e, k, h: (c[0] + (e[0] - c[0]) * k, c[1] + (e[1] - c[1]) * k, h)
                P = [f(p, k0, h0), f(q, k0, h0)] + ([f(q, k1, h1), f(p, k1, h1)] if k1 else [f(c, 0, h1)])
                B.poly(m, T, P, (0, 0, 1))
        for i in range(n):                                                 # the skin beneath
            p, q = rim[i], rim[(i + 1) % n]
            B.poly(M('plain', skin[1], 0.45), T, [p, q, (c[0], c[1], -0.045)], ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2 - c[1], -0.04))
        for i in range(14):                                                # seeds
            t, k = 2.4 * i, 0.030 * math.sqrt((i + 0.5) / 14)
            B.ball(M('plain', '#edc987', 0.4), T, k * math.cos(t), 0.056 + k * 1.1 * math.sin(t), 0.005, 0.0040, 5, 3)
    for i in range(11):
        a, r = 2.4 * i, 0.150 + 0.045 * rnd.random()
        T = F.at(r * math.cos(a), 0.022, r * math.sin(a), yaw=rnd.random() * 6)
        B.ball(M('plain', ('#9aae52', '#86994a', '#a9b866')[i % 3], 0.6), T.at(0, 0, 0, pitch=math.pi / 2), 0, 0, 0, 0.0115, 7, 4, 1.5)


def ware():
    """What stands on the four tables: a teak tray with the pot and two cups; a bowl of turned teak lined with felt for the dice;
    cups turned over; lime water in tall glasses; macarons, or figs."""
    B = Build('corner', 9)
    rnd = random.Random(12)
    for q in range(4):
        a = q * math.pi / 2
        c = (math.sin(a) + math.cos(a)) * SIDE_D, (math.cos(a) - math.sin(a)) * SIDE_D
        F = X().at(c[0], FLOOR_Y + SIDE_T + 0.0015, c[1], yaw=a)
        (figs if q % 2 else macarons)(B, F.at(AT['side'][0], 0, AT['side'][1], yaw=0.35), rnd)
        if q == 1:
            V = F.at(AT['service'][0], 0, AT['service'][1])
            salver(B, V, 0.452)
            pot(B, F.at(POT_AT[0], 0.0165, POT_AT[1], yaw=POT_TURN))
            for x, z in ((-0.265, 0.150), (-0.250, -0.150)):
                cup(B, V, x, 0.0165, z, False, z > 0)
        elif q == 2:
            V = F.at(AT['dice'][0] - 0.02, 0, AT['dice'][1])
            r = 0.430
            B.lathe(TEAK, V, [(r - 0.150, 0.0), (r - 0.110, 0.006), (r - 0.040, 0.034), (r - 0.006, 0.080), (r + 0.002, 0.126)] + round_(r - 0.010, 0.128, 0.012, 0, 180, 6) + [(r - 0.024, 0.118)], seg=48, hard=60)
            B.lathe(BRASS, V, [(r - 0.005, 0.082), (r + 0.001, 0.088), (r - 0.002, 0.094)], seg=48)
            B.lathe(FELT, V, [(r - 0.024, 0.120), (r - 0.032, 0.060), (r - 0.046, 0.030), (r - 0.078, 0.0165), (0.20, 0.0160), (0.0, 0.0160)], seg=48)
        else:
            V = F.at(AT['service'][0], 0, AT['service'][1])
            salver(B, V, 0.285)
            for i in range(3):
                t = math.tau * i / 3 + 0.4
                cup(B, V, 0.138 * math.cos(t), 0.0165, 0.138 * math.sin(t), True)
        if q != 2:
            cooler(B, F, -0.04, -0.76, rnd, 0.9 * q)
    return B


def lamp():
    """An armillary sphere: a brass meridian, three rings of lit alabaster that cross inside one another, and a small moon in the
    middle. Its origin is where the game hangs a lamp."""
    B = Build('corner', 5)
    F = X()
    rnd = random.Random(8)
    top, big = 3.72, 0.785
    veins = [(rnd.uniform(2, 9), rnd.uniform(0, 6.3), rnd.uniform(-2.5, 2.5)) for _ in range(6)]

    def ring(T, r, h, w, n, e):
        """A hoop of alabaster `h` high and `w` thick, held between two flat hoops of brass."""
        for i in range(n):
            a, b = math.tau * i / n, math.tau * (i + 1) / n
            for r_, s in ((r + w / 2, 1), (r - w / 2, -1)):
                k0 = len(B.fin)
                for y0, y1 in ((-h / 2, -h / 6), (-h / 6, h / 6), (h / 6, h / 2)):
                    P = [(r_ * math.cos(t), y, r_ * math.sin(t)) for t, y in ((a, y0), (b, y0), (b, y1), (a, y1))]
                    N = [(math.cos(t) * s, 0, math.sin(t) * s) for t in (a, b, b, a)]
                    B.poly(M('glow', '#ffe4bc', emit=1.0), T, P, N)
                for q in range(k0, len(B.fin)):                            # cloudy, as the stone is, and brightest along its middle
                    p = T.d((0, 1, 0))
                    v = Vector(B.pos[q])
                    t = v.dot(p) / h * 2
                    f = sum(math.sin(k * math.atan2(v.z, v.x) + o + d * v.dot(p) * 9) for k, o, d in veins) / 6
                    vein = max(0.0, 1.0 - 3.2 * abs(f + 0.04))                 # thin clouds of amber in it
                    B.tint[q] = (1.0, 0.905 - 0.115 * vein, 0.765 - 0.235 * vein)
                    B.fin[q] = (B.fin[q][0], B.fin[q][1], e * (1.0 + 0.30 * f - 0.22 * vein - 0.16 * t * t) * (1.0 if s > 0 else 1.12))
        for s in (-1, 1):
            y = s * h / 2
            c = w / 2 + 0.007
            B.lathe(BRASS, T, [(r - c * math.cos(t), y + s * (0.017 * math.sin(t) - 0.004)) for t in (math.pi * k / 6 for k in range(7))][::-s], seg=n, hard=70)
    tilt = math.radians(23.4)
    ring(F.at(0, 0, 0, yaw=0.5, roll=tilt), 0.700, 0.150, 0.042, 60, 1.08)
    ring(F.at(0, 0, 0, yaw=0.5 + 2.2, roll=math.radians(52)), 0.545, 0.105, 0.036, 48, 1.12)
    ring(F.at(0, 0, 0, yaw=0.5 + 4.1, roll=math.radians(-68)), 0.415, 0.080, 0.032, 40, 1.16)
    # the meridian that carries them, marked in degrees, and the pin through its poles
    for yaw in (0.35, 0.35 + math.pi / 2):
        T = F.at(0, 0, 0, yaw=yaw)
        n = 56
        sec = rrect(0.030, 0.016, 0.005, 2)
        frames = []
        for i in range(n + 1):
            a = math.tau * i / n
            o = Vector((math.cos(a), math.sin(a), 0))
            frames.append((o * big, o, Vector((0, 0, 1)), (0.55, 2.6) if yaw < 1 else (0.42, 1.2)))
        sweep(B, BRASS, T, sec, frames, False)
        if yaw < 1:
            for i in range(36):
                a = math.tau * i / 36
                o = Vector((math.cos(a), math.sin(a), 0))
                t = Vector((-math.sin(a), math.cos(a), 0))
                for z in (-0.0215, 0.0215):
                    l = 0.0055 if i % 3 else 0.0075
                    c = o * (big + 0.0088)
                    P = [c + t * 0.0016 + Vector((0, 0, z - 0.004)), c - t * 0.0016 + Vector((0, 0, z - 0.004)), c - t * 0.0016 + Vector((0, 0, z + 0.004)), c + t * 0.0016 + Vector((0, 0, z + 0.004))]
                    B.poly(PEG, T, [tuple(p) for p in P], tuple(o))
    # the moon
    for h0, h1 in zip([math.pi * i / 10 for i in range(10)], [math.pi * i / 10 for i in range(1, 11)]):
        n = 22
        for i in range(n):
            a, b = math.tau * i / n, math.tau * (i + 1) / n
            P = [Vector((math.sin(h) * math.cos(t), math.cos(h), math.sin(h) * math.sin(t))) for h, t in ((h0, a), (h0, b), (h1, b), (h1, a))]
            Q = P[1:] if h0 == 0 else P[:3] if h1 > 3.14 else P
            k0 = len(B.fin)
            B.poly(M('glow', '#fff3dc', emit=1.0), F, [tuple(p * 0.205) for p in Q], [tuple(p) for p in Q])
            for q in range(k0, len(B.fin)):
                v = Vector(B.pos[q]) / 0.205
                f = math.sin(5 * v.x + 2) * math.sin(4 * v.y + 1) * math.sin(6 * v.z)
                B.fin[q] = (B.fin[q][0], B.fin[q][1], 1.62 + 0.28 * f)
    for s in (-1, 1):
        B.tube(BRASS, F, [(0, s * 0.200, 0), (0, s * (big + 0.01), 0)], 0.0085, 8)
        B.lathe(BRASS, F.at(0, s * 0.205, 0, pitch=0 if s > 0 else math.pi), [(0.034, -0.004), (0.034, 0.006), (0.014, 0.020), (0.0, 0.022)], seg=16, hard=50)
    B.lathe(BRASS, F, [(0.0, -big - 0.075), (0.016, -big - 0.062), (0.026, -big - 0.040), (0.016, -big - 0.018), (0.030, -big - 0.004), (0.030, -big + 0.012), (0.010, -big + 0.020)], seg=16, hard=60)
    B.lathe(BRASS, F, [(0.010, big - 0.020), (0.032, big - 0.012), (0.032, big + 0.006), (0.018, big + 0.024), (0.042, big + 0.050), (0.018, big + 0.080), (0.024, big + 0.100), (0.024, big + 0.130), (0.012, big + 0.145)], seg=16, hard=60)
    B.tube(BRASS, F, [(0, big + 0.130, 0), (0, 1.8, 0), (0, top, 0)], 0.0165, 9)
    for y in (1.62, 2.60):
        B.lathe(BRASS, F, [(0.0165, y - 0.030), (0.030, y - 0.018), (0.030, y + 0.018), (0.0165, y + 0.030)], seg=14, hard=50)
    return B


SET = dict(chair=chair, side=side, ware=ware, lamp=lamp)
SAYS = dict(chair=dict(solid=True), ware=dict(spout=[round(v, 3) for v in (POT_AT[0] + POT_TIP[0] * math.cos(POT_TURN), FLOOR_Y + SIDE_T + 0.018 + POT_TIP[1], POT_AT[1] - POT_TIP[0] * math.sin(POT_TURN))]))
