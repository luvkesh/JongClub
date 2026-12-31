"""The loft's own furniture (see lit_set.py): a chair of black steel tube with a sling of saddle leather, laced down its back
like a boot; a table of oiled planks in an iron hoop on a cast crank base; coffee in a glass jug with a collar of wood, thick
mugs with a green line, cheesecake and black-and-white cookies; and a steel hoop hung with great filament bulbs.
"""
import math

from mathutils import Vector

import newyork_art
from lit_kit import FLOOR_Y, M, X, Build
from lit_rooms import round_
from lit_set import AT, SIDE_D, SIDE_T, corners, curve, disc, dyed, horn

ART = newyork_art.layout()[2]
STEEL = M('plain', '#26272a', 0.36)
IRON = M('plain', '#303132', 0.55)
WORN = M('plain', '#8a8780', 0.36, 1.0)
SADDLE = dyed('leather', '#a8683a', 0.80, fine=1.6)
FOLD = dyed('leather', '#a8683a', 0.72, fine=3.2)                                # the trays: the same hide, thinner, its grain finer
UNDER = dyed('leather', '#5e3a22', 0.95, fine=1.6)
HIDE = dyed('leather', '#4a2c1c', 0.85, fine=1.6)
THREAD = M('plain', '#e9d8b0', 0.8)
CORD = M('plain', '#2c1a10', 0.7)
BRASS = M('plain', '#d3a653', 0.26, 1.0)
CHROME = M('plain', '#dcdedf', 0.14, 1.0)
CHINA = M('plain', '#f6f1e4', 0.14)
GREEN = M('plain', '#1f5a3c', 0.16)
COFFEE = M('plain', '#1d0d05', 0.05)
BAIZE = M('plain', '#1d4f3c', 0.95)
GLASS = M('glass', '#e8f4f0', 0.04, emit=0.06)
AMBER = M('glass', '#ffb45c', 0.04, emit=0.30)


def stitches(B, F, path, step=0.030, long=0.017, r=0.0034, m=THREAD):
    """A line of thread through leather: short stitches with a gap between them."""
    at, need = 0.0, step / 2
    for a, b in zip(path, path[1:]):
        a, b = Vector(a), Vector(b)
        ln = (b - a).length
        d = (b - a).normalized() if ln else Vector((1, 0, 0))
        while at + ln >= need:
            p = a + d * (need - at)
            B.tube(m, F, [p - d * long / 2, p + d * long / 2], r, 3)
            need += step
        at += ln


def sheet(B, m, T, fn, nu, nv, lu, lv, out, thick=0.022, back=None):
    """Leather with a thickness: fn(u, v) is its face, the other side lies behind it, an edge runs all round."""
    G = B.grid(m, T, fn, nu, nv, lu, lv, out)
    o = Vector(out).normalized()

    def nrm(i, j):
        n = (G[j][min(i + 1, nu)] - G[j][max(i - 1, 0)]).cross(G[min(j + 1, nv)][i] - G[max(j - 1, 0)][i]).normalized()
        return n if n.dot(o) > -0.2 else -n
    H = [[G[j][i] - nrm(i, j) * thick for i in range(nu + 1)] for j in range(nv + 1)]
    B.grid(back or m, T, lambda u, v: H[round(v * nv)][round(u * nu)], nu, nv, lu, lv, tuple(-o))
    edge = [(i, 0) for i in range(nu)] + [(nu, j) for j in range(nv)] + [(i, nv) for i in range(nu, 0, -1)] + [(0, j) for j in range(nv, 0, -1)]
    mid = G[nv // 2][nu // 2]
    for (a, b), (c, d) in zip(edge, edge[1:] + edge[:1]):
        p, q, r_, s = G[b][a], G[d][c], H[d][c], H[b][a]
        n = (q - p).cross(s - p)
        if n.dot((p + q) / 2 - mid) < 0:
            n = -n
        B.poly(UNDER, T, [p, q, r_, s], tuple(n))
    return G


def chair():
    """Two bent tubes and a sling. The hide goes round the posts and is laced behind, with a gap that shows the lining."""
    B = Build('corner', 47)
    F = X()
    r = 0.031
    for s in (-1, 1):
        x = 0.565 * s
        front = [(x, 0.0, -0.560), (x, 0.30, -0.545), (x, 0.80, -0.520), (x * 0.995, 0.955, -0.470), (x * 0.985, 0.985, -0.330), (x * 0.98, 0.968, 0.05), (x * 0.975, 0.955, 0.300), (x * 0.97, 1.00, 0.430), (x * 0.965, 1.16, 0.490), (x * 0.96, 1.70, 0.600), (x * 0.955, 2.325, 0.728)]
        B.tube(STEEL, F, curve(front, 40), r, 10, caps=True)
        B.tube(STEEL, F, curve([(x * 0.975, 0.955, 0.250), (x * 0.985, 0.62, 0.400), (x, 0.0, 0.600)], 8), r * 0.94, 9)
        for z in (-0.560, 0.600):                                         # feet of rubber
            B.lathe(M('plain', '#121212', 0.8), F, [(0.0, 0.0), (0.043, 0.0), (0.045, 0.018), (0.040, 0.075), (0.033, 0.078)], x, 0, z, 10)
        B.tube(STEEL, F, [(x, 0.30, -0.545), (x * 0.99, 0.30, 0.508)], 0.018, 7)
        B.lathe(BRASS, F.at(*[(x * 0.955), 2.325, 0.728], pitch=0.2), [(0.034, -0.004), (0.036, 0.012), (0.024, 0.026), (0.0, 0.030)], seg=10)
    for y, z in ((0.30, 0.508), (0.30, -0.545), (0.915, 0.36)):
        B.tube(STEEL, F, [(-0.565, y, z), (0.565, y, z)], 0.021, 8)
    B.tube(STEEL, F, [(-0.555, 1.06, 0.470), (0.555, 1.06, 0.470)], 0.021, 8)

    # the seat: a sling that sags a little and rolls over the rails
    def seat(u, v):
        a = 2 * u - 1
        z = -0.545 + 0.930 * v
        y = 0.985 - 0.018 * v + 0.028
        sag = 0.085 * (1 - abs(a) ** 2.4) * (0.55 + 0.45 * math.sin(math.pi * min(1.0, 0.10 + 0.90 * v)))
        puff = 0.006 * math.sin(a * 9.0) * math.sin(v * 7.0)
        x = 0.612 * a
        over = max(0.0, abs(a) - 0.90) / 0.10
        nose = max(0.0, 0.10 - v) / 0.10
        return (x, y - sag + puff - 0.070 * over ** 2 - 0.055 * nose ** 2, z)
    G = sheet(B, SADDLE, F, seat, 20, 14, 1.25, 0.95, (0, 1, 0), 0.030)
    up = lambda i, j: G[j][i] + Vector((0, 0.0035, 0))
    for i in (2, 18):
        stitches(B, F, [up(i, j) for j in range(1, 14)])
    for j in (1, 13):
        stitches(B, F, [up(i, j) for i in range(2, 19)])

    # the back. T: x across, y up along the posts, +z behind
    lean = math.atan2(0.128, 0.625)
    T = F.at(0, 1.70, 0.600, pitch=lean)
    y0, y1, w = -0.395, 0.560, 0.545
    bow = lambda a: 0.060 * (1 - a * a)                                    # it gives where one leans on it

    def face(u, v):
        a = 2 * u - 1
        wrap = max(0.0, abs(a) - 0.93) / 0.07
        y = y0 + (y1 - y0) * v
        return ((w + 0.040) * a, y + 0.022 * (1 - a * a) * (2 * v - 1), -0.040 + bow(a) + 0.045 * wrap ** 2)
    G = sheet(B, SADDLE, T, face, 18, 10, 1.2, 0.96, (0, 0, -1), 0.018, HIDE)
    f = lambda i, j: G[j][i] + Vector((0, 0, -0.0035))
    for j in (1, 9):
        stitches(B, T, [f(i, j) for i in range(1, 18)])
    holes = 8
    for s in (-1, 1):                                                      # the two flaps behind, each with its row of eyes
        def flap(u, v, s=s):
            x = 0.070 + (w + 0.044 - 0.070) * u
            y = y0 + (y1 - y0) * v
            wrap = max(0.0, u - 0.90) / 0.10
            return (s * x, y + 0.020 * (1 - (x / w) ** 2) * (2 * v - 1), 0.046 + bow(x / w) * 0.72 - 0.050 * wrap ** 2 + 0.004 * math.sin(v * 21) * (1 - u))
        G = sheet(B, SADDLE, T, flap, 9, 12, 0.52, 0.96, (0, 0, 1), 0.018, HIDE)
        b = lambda i, j: G[j][i] + Vector((0, 0, 0.0035))
        stitches(B, T, [b(1, j) for j in range(1, 12)])
        for j in (1, 11):
            stitches(B, T, [b(i, j) for i in range(1, 9)])
        stitches(B, T, [b(8, j) for j in range(1, 12)])
        for k in range(5):                                                 # rivets along the post
            y = y0 + (y1 - y0) * (0.10 + 0.20 * k)
            B.ball(BRASS, T, s * (w - 0.055), y, 0.052 + bow((w - 0.055) / w) * 0.72, 0.017, 8, 5, 1.0)
    eye = lambda s, k: Vector((s * 0.108, y0 + (y1 - y0) * (0.075 + 0.85 * k / (holes - 1)), 0.050 + bow(0.2) * 0.72))
    for s in (-1, 1):
        for k in range(holes):
            p = eye(s, k)
            B.lathe(BRASS, T.at(*p, pitch=math.pi / 2), [(0.0215, 0.0), (0.0215, 0.007), (0.0150, 0.009), (0.0095, 0.004)], seg=12)
            B.lathe(M('plain', '#0c0806', 1.0), T.at(*p, pitch=math.pi / 2), [(0.0100, 0.0042), (0.0, 0.0042)], seg=8)
    for k in range(holes - 1):                                             # laced crosswise
        for s in (-1, 1):
            a, b = eye(s, k), eye(-s, k + 1)
            top = 0.018 if s > 0 else 0.007
            B.tube(CORD, T, [a + Vector((0, 0, 0.006)), a.lerp(b, 0.25) + Vector((0, 0, top)), a.lerp(b, 0.75) + Vector((0, 0, top)), b + Vector((0, 0, 0.006))], 0.0082, 5)
    a, b = eye(-1, 0), eye(1, 0)
    B.tube(CORD, T, [a + Vector((0, 0, 0.006)), a.lerp(b, 0.5) + Vector((0, 0, 0.012)), b + Vector((0, 0, 0.006))], 0.0082, 5)
    a, b = eye(-1, holes - 1), eye(1, holes - 1)                           # and tied at the top in a bow
    m = a.lerp(b, 0.5) + Vector((0, 0.004, 0.020))
    for s in (-1, 1):
        B.tube(CORD, T, [eye(s, holes - 1) + Vector((0, 0, 0.006)), m], 0.0082, 5)
        B.tube(CORD, T, curve([m, m + Vector((s * 0.060, 0.040, 0.012)), m + Vector((s * 0.108, 0.002, 0.012)), m + Vector((s * 0.050, -0.022, 0.012)), m], 9), 0.0075, 5)
        B.tube(CORD, T, curve([m, m + Vector((s * 0.035, -0.070, 0.012)), m + Vector((s * 0.062, -0.165, 0.004))], 6), 0.0075, 5, caps=True)
    B.ball(CORD, T, *m, 0.0165, 8, 5)
    return B


def side():
    """Six oiled planks in a hoop with bolts, on a crank a carpenter could wind up and down."""
    B = Build('corner', 49)
    F = X()
    R_, t0 = 1.130, SIDE_T
    n = 6
    cut = [-R_ + 2 * R_ * i / n for i in range(n + 1)]
    tones = ('#9a6a42', '#8a5a36', '#a87648', '#93623c', '#a06c40', '#865634')
    gap = 0.007
    rr = R_ - 0.012
    for i in range(n):
        z0, z1 = max(cut[i] + gap, -rr + 1e-3), min(cut[i + 1] - gap, rr - 1e-3)
        a0, a1 = math.asin(z0 / rr), math.asin(z1 / rr)
        arc = [a0 + (a1 - a0) * k / 6 for k in range(7)]
        pts = [(rr * math.cos(a), rr * math.sin(a)) for a in arc] + [(-rr * math.cos(a), rr * math.sin(a)) for a in arc[::-1]]
        j = B.jit()
        m = M('timber', tones[i], 0.46)
        for k in range(6):                                                 # across the plank, so that its corners take the light evenly
            z_, y_ = rr * math.sin(arc[k]), rr * math.sin(arc[k + 1])
            xa, xb = rr * math.cos(arc[k]), rr * math.cos(arc[k + 1])
            for q in range(4):
                u0, u1 = q / 4 * 2 - 1, (q + 1) / 4 * 2 - 1
                P = [(xa * u0, z_), (xa * u1, z_), (xb * u1, y_), (xb * u0, y_)]
                B.poly(m, F, [(x, t0, z) for x, z in P], (0, 1, 0), [(x + j[0], z + j[1]) for x, z in P])
        for e in (-0.90, 0.90):                                            # a pair of screws at each end
            zc = (z0 + z1) / 2
            x = e * math.sqrt(max(0.02, rr * rr - zc * zc)) * 0.93
            for d in (-0.055, 0.055):
                if (zc + d) ** 2 + x * x < (rr - 0.03) ** 2:
                    B.lathe(WORN, F, [(0.017, 0.0), (0.012, 0.0035), (0.0, 0.0045)], x, t0, zc + d, 8)
    B.lathe(M('plain', '#120d0a', 1.0), F, [(0.0, t0 - 0.010), (rr, t0 - 0.010)][::-1], seg=36)
    B.lathe(M('timber', '#5c3b24', 0.8), F, [(0.0, t0 - 0.100), (rr - 0.02, t0 - 0.100)], seg=28)
    B.lathe(STEEL, F, [(R_ - 0.012, t0 - 0.006), (R_ - 0.008, t0 + 0.006), (R_ + 0.006, t0 + 0.006), (R_ + 0.012, t0 - 0.004), (R_ + 0.012, t0 - 0.108), (R_ - 0.004, t0 - 0.114)], seg=56, hard=30)
    for i in range(20):
        a = 2 * math.pi * (i + 0.5) / 20
        B.lathe(WORN, F.at((R_ + 0.011) * math.cos(a), t0 - 0.054, (R_ + 0.011) * math.sin(a), yaw=math.pi / 2 - a, pitch=math.pi / 2), [(0.021, 0.0), (0.019, 0.009), (0.0, 0.014)], seg=6)
    # the crank: a post with a thread, a toothed crown, a hand wheel, three claw legs
    B.lathe(IRON, F, [(0.30, t0 - 0.100), (0.30, t0 - 0.125), (0.13, t0 - 0.160), (0.095, t0 - 0.21)][::-1], seg=24)
    th = []
    for i in range(12):
        y = 0.60 + 0.030 * i
        th += [(0.052, y), (0.066, y + 0.012), (0.052, y + 0.026)]
    B.lathe(WORN, F, th, seg=12)
    B.lathe(IRON, F, [(0.0, 0.20), (0.085, 0.20), (0.105, 0.24), (0.095, 0.34), (0.080, 0.44), (0.105, 0.52), (0.120, 0.56), (0.120, 0.60), (0.060, 0.62)], seg=20)
    for i in range(18):                                                    # teeth
        a = 2 * math.pi * i / 18
        B.block(IRON, F.at(0.205 * math.cos(a), 0.70, 0.205 * math.sin(a), yaw=math.pi / 2 - a), -0.018, 0.018, -0.022, 0.022, -0.02, 0.03, 0.004, 'z', 'z-')
    B.lathe(IRON, F, [(0.060, 0.672), (0.195, 0.672), (0.195, 0.728), (0.060, 0.728)], seg=24)
    V = F.at(0.0, 0.42, 0.335, pitch=math.pi / 2)                           # the wheel faces the player
    w = 0.205
    B.tube(IRON, V, [(w * math.cos(2 * math.pi * i / 24), 0, w * math.sin(2 * math.pi * i / 24)) for i in range(24)], 0.021, 7, closed=True)
    for i in range(5):
        a = 2 * math.pi * i / 5 + 0.3
        q = [(0.03 * math.cos(a), 0, 0.03 * math.sin(a)), (0.11 * math.cos(a + 0.28), 0, 0.11 * math.sin(a + 0.28)), (w * math.cos(a + 0.12), 0, w * math.sin(a + 0.12))]
        B.tube(IRON, V, curve(q, 5), 0.013, 5)
    B.lathe(IRON, V, [(0.0, -0.24), (0.034, -0.24), (0.034, 0.0), (0.045, 0.01), (0.040, 0.035), (0.0, 0.040)], seg=12)
    B.lathe(M('timber', '#8a5a36', 0.45), V, [(0.018, 0.0), (0.030, 0.03), (0.032, 0.09), (0.022, 0.125), (0.0, 0.130)], w * math.cos(0.9), 0.012, w * math.sin(0.9), 10)
    for i in range(4):
        a = math.pi / 4 + math.pi / 2 * i
        c, s = math.cos(a), math.sin(a)
        q = [(0.075 * c, 0.46, 0.075 * s), (0.25 * c, 0.42, 0.25 * s), (0.42 * c, 0.24, 0.42 * s), (0.56 * c, 0.075, 0.56 * s), (0.70 * c, 0.045, 0.70 * s)]
        horn(B, IRON, F, q, (0.060, 0.052, 0.040, 0.034, 0.030), 9, 12)
        B.ball(IRON, F, 0.715 * c, 0.050, 0.715 * s, 0.050, 10, 6, 0.95)
        B.lathe(IRON, F, [(0.0, 0.0), (0.055, 0.0), (0.050, 0.018)], 0.715 * c, 0, 0.715 * s, 10)
    # the purse: a tray of folded saddle leather with stitched corners, green baize in it
    V = F.at(AT['purse'][0], t0 + 0.002, AT['purse'][1])
    w, d, h = 0.80, 0.68, 0.092
    out = [tuple(p) for p in corners([(w / 2, d / 2), (-w / 2, d / 2), (-w / 2, -d / 2), (w / 2, -d / 2)], 0.060, 4)][::-1]
    B.run(FOLD, V, [(-0.02, 0.0), (0.0, 0.0), (0.012, 0.016), (0.016, h - 0.010)] + round_(0.004, h - 0.010, 0.012, 0, 180, 4) + [(-0.010, h - 0.014), (-0.026, 0.016)], out, closed=True)
    inn = [((abs(x) - 0.024) * (1 if x > 0 else -1), (abs(z) - 0.024) * (1 if z > 0 else -1)) for x, z in out]
    B.poly(BAIZE, V, [(x, 0.016, z) for x, z in inn], (0, 1, 0))
    for sx in (-1, 1):
        for sz in (-1, 1):                                                 # a brass stud where the leather is folded
            B.ball(BRASS, V, sx * (w / 2 - 0.004), h * 0.56, sz * (d / 2 - 0.004), 0.019, 9, 6)
    line = [(x * 1.047, h * 0.80, z * 1.055) for x, z in out[::-1]]
    stitches(B, V, line + line[:1], 0.034, 0.018, 0.0036)
    return B


# ------------------------------------------------------------ on the tables

def mug(B, F, x, y, z, turn=0.0, over=False, full=True):
    """A thick lunch-counter mug with a green line under its lip."""
    k = 1.12
    T = F.at(x, y + (0.205 * k if over else 0), z, yaw=turn, pitch=math.pi if over else 0, scale=k)
    B.lathe(CHINA, T, [(0.0, 0.006), (0.050, 0.006), (0.060, 0.0), (0.075, 0.004), (0.087, 0.022), (0.092, 0.060), (0.089, 0.110), (0.0905, 0.142)], seg=22, hard=60)
    B.lathe(GREEN, T, [(0.0905, 0.142), (0.0915, 0.152)], seg=22)
    B.lathe(CHINA, T, [(0.0915, 0.152), (0.0920, 0.158)], seg=22)
    B.lathe(GREEN, T, [(0.0920, 0.158), (0.0935, 0.176)], seg=22)
    B.lathe(CHINA, T, [(0.0935, 0.176), (0.0955, 0.192)] + round_(0.0885, 0.196, 0.0075, 0, 180, 4) + [(0.079, 0.170), (0.077, 0.120)], seg=22, hard=60)
    if not over and full:
        disc(B, T, M('plain', '#3a1d0c', 0.06), 0.0, 0.0785, 0.166, 20)
    horn(B, CHINA, T, [(0.084, 0.158, 0), (0.128, 0.166, 0), (0.152, 0.120, 0), (0.132, 0.066, 0), (0.086, 0.052, 0)], (0.017, 0.0145, 0.0135, 0.0145, 0.018), 8, 12)


def saucer(B, F, r=0.20):
    B.lathe(CHINA, F, [(0.0, 0.0), (r * 0.52, 0.0), (r * 0.56, 0.008), (r * 0.92, 0.026)], seg=30, hard=60)
    B.lathe(GREEN, F, [(r * 0.92, 0.026), (r * 0.965, 0.0295)], seg=30)
    B.lathe(CHINA, F, [(r * 0.965, 0.0295), (r, 0.034), (r * 0.985, 0.0375), (r * 0.90, 0.033), (r * 0.52, 0.014), (0.0, 0.013)], seg=30, hard=60)


JUG_AT, JUG_TURN, JUG_TIP = (AT['service'][0] + 0.09, AT['service'][1] - 0.02), -math.pi / 2 + 0.55, (0.225, 0.571)


def jug(B, T):
    """A coffee jug blown like an hourglass, a collar of wood round its waist and a leather lace to hold it. Its lip points
    along +x."""
    k = 1.16
    T = T.at(scale=k)
    B.lathe(COFFEE, T, [(0.0, 0.010), (0.120, 0.012), (0.150, 0.050), (0.146, 0.095), (0.126, 0.140), (0.120, 0.152), (0.0, 0.152)], seg=28)
    B.lathe(M('plain', '#5a2c10', 0.05), T, [(0.121, 0.1505), (0.108, 0.1535)], seg=28)
    n = 30
    prof = [(0.0, 0.0, 0), (0.118, 0.0, 0), (0.142, 0.012, 0), (0.160, 0.045, 0), (0.158, 0.095, 0), (0.132, 0.160, 0), (0.092, 0.225, 0), (0.060, 0.272, 0), (0.058, 0.300, 0), (0.086, 0.355, 0.1), (0.126, 0.430, 0.5), (0.158, 0.492, 1.0)]
    c = B.chart(1.0)

    def at(i, j):
        r, h, lip = prof[j]
        a = 2 * math.pi * i / n
        pull = max(0.0, math.cos(a)) ** 14 * lip
        return Vector(((r + 0.036 * pull) * math.cos(a), h - 0.004 * pull, (r + 0.036 * pull) * math.sin(a)))
    for j in range(len(prof) - 1):
        for i in range(n):
            ix = ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))
            N = []
            for a, b in ix:
                u = at(a + 0.2, b) - at(a - 0.2, b)
                v = at(a, min(b + 1, len(prof) - 1)) - at(a, max(b - 1, 0))
                q = v.cross(u)
                N.append(tuple(q.normalized()) if q.length > 1e-9 else (0, -1, 0))
            P = [tuple(at(*e)) for e in ix]
            if j == 0:
                P, N = P[1:], N[1:]
            B.poly(GLASS, T, P, N, chart=c)
    rim = [at(i, len(prof) - 1) for i in range(n)]
    B.tube(M('glass', '#dff0ea', 0.04, emit=0.35), T, rim, 0.0055, 5, closed=True)
    wood = M('timber', '#a56a3a', 0.35)
    B.lathe(wood, T, [(0.064, 0.215), (0.112, 0.206), (0.118, 0.214), (0.088, 0.262), (0.076, 0.286), (0.088, 0.312), (0.122, 0.366), (0.116, 0.376), (0.080, 0.372)], seg=26, hard=50, tall=True)
    B.lathe(HIDE, T, [(0.079, 0.278), (0.086, 0.280), (0.087, 0.292), (0.079, 0.295)], seg=22)
    for s in (-1, 1):
        B.tube(HIDE, T, curve([(-0.030, 0.287, 0.080), (-0.034 + s * 0.012, 0.250, 0.100), (-0.036 + s * 0.030, 0.190, 0.138)], 6), 0.0068, 5, caps=True)
    B.ball(M('timber', '#8a5430', 0.4), T, -0.030, 0.287, 0.086, 0.016, 9, 6)


def cheesecake(B, F):
    """A slice as tall as it is long, a strawberry on it, a fork beside it."""
    saucer(B, F, 0.262)
    T = F.at(0.02, 0.016, 0.0, yaw=0.5)
    a, L, h = 0.36, 0.300, 0.118
    arc = [a / 2 - a * i / 6 for i in range(7)]
    tip = (-0.150, 0.0)
    edge = [(tip[0] + L * math.cos(t), L * math.sin(t)) for t in arc]
    crumb, cream, skin = M('plain', '#9a5c28', 0.9), M('plain', '#f6e6bb', 0.55), M('plain', '#dca75a', 0.5)
    plan = [tip, *edge]
    mid = (0.03, 0.0)
    for (y0, y1, m) in ((0.0, 0.020, crumb), (0.020, h, cream)):
        for p, q in zip(plan, plan[1:] + plan[:1]):
            n = (q[1] - p[1], 0, -(q[0] - p[0]))
            if n[0] * ((p[0] + q[0]) / 2 - mid[0]) + n[2] * ((p[1] + q[1]) / 2 - mid[1]) < 0:
                n = (-n[0], 0, -n[2])
            on = p in edge and q in edge
            B.poly(crumb if on and y0 == 0 else skin if on else m, T, [(p[0], y0, p[1]), (q[0], y0, q[1]), (q[0], y1, q[1]), (p[0], y1, p[1])], n)
    B.poly(skin, T, [(p[0], h, p[1]) for p in plan], (0, 1, 0))
    U = T.at(0.085, h - 0.004, 0.0, roll=-0.25)
    B.lathe(M('plain', '#c21f1e', 0.22), U, [(0.0, 0.0), (0.026, 0.006), (0.040, 0.026), (0.036, 0.048), (0.018, 0.072), (0.0, 0.080)], seg=14, hard=80)
    for i in range(18):
        t, y = 2.4 * i, 0.016 + 0.045 * i / 18
        r = 0.0405 * math.sin(math.pi * min(1.0, 0.25 + 0.72 * (1 - (y - 0.01) / 0.075)))
        B.ball(M('plain', '#e8c45a', 0.5), U, r * math.cos(t), y, r * math.sin(t), 0.0026, 4, 3)
    for i in range(3):                                                     # a run of its syrup
        B.ball(M('plain', '#a3191a', 0.08), T, 0.05 - 0.05 * i, h + 0.001, 0.028 * (-1) ** i, 0.021 - 0.004 * i, 9, 5, 0.22)
    V = F.at(-0.01, 0.034, 0.200, yaw=0.12)
    B.tube(CHROME, V, curve([(-0.20, 0.004, 0), (-0.06, 0.012, 0), (0.07, 0.004, 0)], 8), 0.0085, 6, caps=True)
    B.block(CHROME, V, 0.065, 0.105, 0.0, 0.007, -0.022, 0.022, 0.002)
    for i in range(4):
        z = -0.0185 + 0.0123 * i
        B.block(CHROME, V, 0.103, 0.165, 0.001, 0.006, z - 0.0033, z + 0.0033, 0.001)


def cookies(B, F):
    """Two black-and-white cookies: one half iced with chocolate, the other with vanilla."""
    saucer(B, F, 0.255)
    cake, black, white = M('plain', '#d8a860', 0.75), M('plain', '#2a130b', 0.16), M('plain', '#fbf5e8', 0.20)
    r = 0.122
    for x, y, z, yaw, pitch in ((-0.055, 0.016, 0.045, 0.5, 0.0), (0.068, 0.020, -0.050, -0.7, 0.30)):
        T = F.at(x, y, z, yaw=yaw, pitch=pitch)
        B.lathe(cake, T, [(0.0, 0.0), (r * 0.93, 0.0), (r, 0.014), (r * 0.985, 0.030)], seg=28, hard=60)
        for m, a0 in ((black, 0.0), (white, math.pi)):
            B.lathe(m, T, [(r * 0.985, 0.030), (r * 0.95, 0.038), (r * 0.80, 0.0425), (0.0, 0.044)], seg=14, hard=70, arc=(a0, a0 + math.pi))


def ware():
    """What stands on the four tables: a zinc tray with the jug and two mugs; a bowl of saddle leather lined with baize for the
    dice; mugs turned over beside one that is full. Cheesecake, or two cookies."""
    B = Build('corner', 9)
    for q in range(4):
        a = q * math.pi / 2
        c = (math.sin(a) + math.cos(a)) * SIDE_D, (math.cos(a) - math.sin(a)) * SIDE_D
        F = X().at(c[0], FLOOR_Y + SIDE_T + 0.0015, c[1], yaw=a)
        (cookies if q % 2 else cheesecake)(B, F.at(AT['side'][0], 0, AT['side'][1], yaw=0.35))
        if q == 1:
            V = F.at(AT['service'][0], 0, AT['service'][1])
            tray(B, V, 0.452)
            jug(B, F.at(JUG_AT[0], 0.014, JUG_AT[1], yaw=JUG_TURN))
            mug(B, V, -0.255, 0.014, 0.150, 2.6)
            mug(B, V, -0.240, 0.014, -0.150, 3.5, False, False)
        elif q == 2:
            V = F.at(AT['dice'][0] - 0.02, 0, AT['dice'][1])
            r = 0.430
            B.lathe(FOLD, V, [(r - 0.02, 0.0), (r, 0.004), (r + 0.004, 0.020), (r + 0.004, 0.128)], seg=48, hard=50)
            B.lathe(FOLD, V, [(r + 0.004, 0.128)] + round_(r - 0.010, 0.130, 0.014, 0, 180, 6) + [(r - 0.026, 0.120)], seg=48, hard=60)
            B.lathe(BAIZE, V, [(r - 0.026, 0.122), (r - 0.032, 0.060), (r - 0.044, 0.026), (r - 0.070, 0.0155), (0.20, 0.0150), (0.0, 0.0150)], seg=48)
            for y in (0.024, 0.112):
                stitches(B, V, [((r + 0.006) * math.cos(2 * math.pi * i / 72), y, (r + 0.006) * math.sin(2 * math.pi * i / 72)) for i in range(73)], 0.036, 0.020, 0.0038)
        else:
            V = F.at(AT['service'][0], 0, AT['service'][1])
            tray(B, V, 0.285)
            for i in range(3):
                t = math.tau * i / 3 + 0.4
                mug(B, V, 0.135 * math.cos(t), 0.014, 0.135 * math.sin(t), -t + 0.7, True)
            mug(B, F, -0.02, 0, -0.76, 0.9 + q)
    return B


def tray(B, V, r):
    """A round tray of spun zinc with a rolled edge."""
    z = M('plain', '#b9bdbd', 0.30, 1.0)
    B.lathe(z, V, [(r * 0.94, 0.0), (r * 0.975, 0.006), (r * 0.99, 0.026)] + round_(r * 0.985, 0.034, 0.008, -60, 190, 5) + [(r * 0.965, 0.018), (r * 0.935, 0.0135)], seg=48, hard=60)
    for k0, k1 in ((0.0, 0.34), (0.34, 0.66), (0.66, 0.935)):
        disc(B, V, z, r * k0, r * k1, 0.0135, 40)
    for k in (0.34, 0.66, 0.86):
        B.lathe(z, V, [(r * k - 0.004, 0.0135), (r * k, 0.0160), (r * k + 0.004, 0.0135)], seg=40)


def bulb(B, F, x, y, z, k, kind=0, cord=None):
    """A great filament bulb, cap up at (x, y, z): a pear, a globe or a long tube, its thread of light going up and down inside."""
    T = F.at(x, y, z, scale=k)
    shapes = ([(0.0, -0.600), (0.060, -0.588), (0.128, -0.540), (0.170, -0.455), (0.172, -0.375), (0.140, -0.265), (0.092, -0.165), (0.060, -0.095)],
              [(0.0, -0.560), (0.080, -0.545), (0.158, -0.490), (0.205, -0.400), (0.208, -0.315), (0.165, -0.215), (0.100, -0.145), (0.060, -0.095)],
              [(0.0, -0.760), (0.048, -0.750), (0.088, -0.715), (0.100, -0.660), (0.100, -0.260), (0.084, -0.170), (0.060, -0.095)])[kind]
    B.lathe(BRASS, T, [(0.055, -0.115), (0.070, -0.105), (0.074, 0.000), (0.078, 0.004), (0.078, 0.030), (0.068, 0.036), (0.066, 0.085), (0.034, 0.120), (0.020, 0.135), (0.0, 0.136)], seg=16)
    B.lathe(AMBER, T, shapes, seg=18, hard=80)
    lo, hi, n, rr = ((-0.470, -0.250, 6, 0.070), (-0.440, -0.230, 7, 0.088), (-0.660, -0.230, 5, 0.044))[kind]
    fire = M('glow', '#ff9a34', emit=3.4)
    pts = []
    for i in range(n):
        a, b = 2 * math.pi * i / n, 2 * math.pi * (i + 0.5) / n
        pts += [(rr * math.cos(a), hi, rr * math.sin(a)), (rr * 0.72 * math.cos(b), lo, rr * 0.72 * math.sin(b))]
    B.tube(fire, T, pts, 0.0068, 4)
    for p in pts[::2]:
        B.tube(WORN, T, [p, (0.012, hi + 0.012, 0)], 0.0026, 3)
    B.tube(M('glass', '#eef6f2', 0.05, emit=0.22), T, [(0, lo - 0.005, 0), (0, hi, 0), (0, -0.10, 0)], 0.011, 6)
    if cord:
        B.tube(M('plain', '#6a3a1e', 0.8), F, cord, 0.0125, 5)


def lamp():
    """Ten bulbs from a hoop that once held a barrel, each on its own cloth flex. Its origin is where the game hangs a lamp."""
    B = Build('corner', 5)
    F = X()
    r, y = 0.560, 0.98
    top = 3.72
    B.lathe(STEEL, F, [(r - 0.012, y - 0.055), (r + 0.012, y - 0.055), (r + 0.012, y + 0.055), (r - 0.012, y + 0.055), (r - 0.012, y - 0.055)], seg=40, hard=30)
    for i in range(3):
        a = 2 * math.pi * i / 3 + 0.5
        B.tube(STEEL, F, [(r * math.cos(a), y + 0.04, r * math.sin(a)), (0.04 * math.cos(a), y + 1.10, 0.04 * math.sin(a))], 0.011, 6)
        B.ball(STEEL, F, r * math.cos(a), y + 0.05, r * math.sin(a), 0.026, 8, 5)
    B.lathe(STEEL, F, [(0.0, y + 1.02), (0.075, y + 1.05), (0.085, y + 1.12), (0.050, y + 1.20), (0.026, y + 1.24), (0.024, top)], seg=14)
    n = 9
    drops = (0.20, 0.44, 0.10, 0.34, 0.02, 0.48, 0.16, 0.38, 0.06)
    for i in range(n):
        a = 2 * math.pi * (i + 0.25) / n
        x, z = r * math.cos(a), r * math.sin(a)
        yy = y - 0.10 - drops[i]
        cord = curve([(x, yy + 0.10, z), (x, y + 0.02, z), (x * 0.86, y + 0.36, z * 0.86), (0.05 * math.cos(a), y + 1.08, 0.05 * math.sin(a))], 9)
        bulb(B, F, x, yy, z, 0.98, (0, 1, 2, 0, 1, 0, 2, 0, 1)[i], cord)
    bulb(B, F, 0, y - 0.62, 0, 1.22, 1, [(0, y - 0.50, 0), (0, y + 1.05, 0)])
    return B


SET = dict(chair=chair, side=side, ware=ware, lamp=lamp)
SAYS = dict(chair=dict(solid=True), ware=dict(spout=[round(v, 3) for v in (JUG_AT[0] + JUG_TIP[0] * math.cos(JUG_TURN), FLOOR_Y + SIDE_T + 0.0155 + JUG_TIP[1], JUG_AT[1] - JUG_TIP[0] * math.sin(JUG_TURN))]))
