"""What is woven, plaited and painted in the majlis at Al Fahidi, and the old town and the Creek beyond its yard.

    python fahidi_art.py OUTDIR [art view]     al-fahidi-majlis-art.webp, -art-a.webp and -view.webp

There is no writing in this room: its walls speak in patterns. GOLD is one exact colour, by which the game knows brass
from paint and makes it shine.
"""
import math
import os
import sys

GOLD = '#d9b05c'
RED, DEEP, BLACK, BONE, ORANGE, GREEN = '#a32020', '#6e1416', '#1d1614', '#e9ddc4', '#d0702a', '#33604a'
S = 100

SIZES = {
    'sadu0': (1024, 200), 'sadu1': (1024, 200), 'sadu2': (1024, 128), 'kilim': (640, 448), **{f'cush{i}': (280, 280) for i in range(3)},
    **{f'tray{i}': (256, 256) for i in range(6)}, 'dhow': (560, 380), 'falcon': (300, 380), 'nails': (640, 320), 'frond': (720, 190), 'bough': (300, 270), 'trail': (460, 200), 'green': (300, 200),
    'boat': (720, 512), 'gull': (120, 60), 'net': (300, 200), 'abra': (480, 225),
}
W = H = 2048


def layout():
    from art_kit import regions, shelves
    at, used = shelves(SIZES, W, 6)
    assert used <= H, used
    return at, regions(at, W, H)


# ------------------------------------------------------------ sadu: warp-faced weaving, in bands that run its whole length

DYES = [BONE, BLACK, RED, DEEP, ORANGE, GREEN]
B, K, R, D, O, G = range(6)
SIGNS = [                                       # the weaver's own marks: a comb, shears, a star, an hourglass, a palm, earrings
    ('.XXXXX.', 'XXXXXXX', 'X.X.X.X', 'X.X.X.X', 'X.X.X.X', 'X.X.X.X', 'X.X.X.X'),
    ('X.....X', '.X...X.', '..X.X..', '...X...', '..X.X..', '.X...X.', 'XX...XX'),
    ('...X...', '.X.X.X.', '..XXX..', 'XXX.XXX', '..XXX..', '.X.X.X.', '...X...'),
    ('XXXXXXX', '.X...X.', '..XXX..', '...X...', '..XXX..', '.X...X.', 'XXXXXXX'),
    ('.X.X.X.', 'X.XXX.X', '.XXXXX.', '...X...', '...X...', '...X...', '..XXX..'),
    ('.XX.XX.', 'X..X..X', 'X..X..X', '.XX.XX.', '.X...X.', 'X.X.X.X', '.X...X.'),
]


def bands(n, plan, seed=1):
    """A cloth `n` threads long: `plan` is a list of (how it is woven, how many threads high, its dyes)."""
    import numpy as np
    x = np.arange(n)
    rnd = np.random.default_rng(seed)
    rows = []
    for kind, h, dyes in plan:
        a = np.full((h, n), dyes[0])
        y = np.arange(h)[:, None]
        if kind == 'teeth':                                              # horse's teeth
            a[:] = np.where((x // 3) % 2 == 0, dyes[0], dyes[1])
        elif kind == 'seeds':
            a[:] = np.where((x // 2 + y) % 4 == 0, dyes[1], dyes[0])
        elif kind == 'hills':                                            # two rows of triangles whose points meet
            p = np.abs(x % h - (h - 1) / 2)
            a = np.where(p <= np.abs(y - (h - 1) / 2) + .2, dyes[1], dyes[0])
            a = np.where((p <= np.abs(y - (h - 1) / 2) - 2.2), dyes[2 % len(dyes)], a)
        elif kind == 'steps':                                            # a stepped zigzag
            t = np.abs((x // 2 * 2) % (2 * h) - h)
            a = np.where(np.abs(t - y) < h * .28, dyes[1], dyes[0])
            a = np.where(np.abs(t - y) < 1.2, dyes[2 % len(dyes)], a)
        elif kind == 'eyes':                                             # lozenges one inside the other
            per = 2 * h - 2
            d = np.abs((x % per) - per / 2) * .5 + np.abs(y - (h - 1) / 2)
            ring = (d // 2).astype(int)
            a = np.choose(ring % len(dyes), dyes)
            a = np.where(d > (h - 1) / 2 + .4, dyes[0], a)
        elif kind == 'tree':                                             # the broad band in the middle, with the weaver's marks
            per = 22
            for i in range(n // per + 1):
                if i % 2:
                    g = SIGNS[rnd.integers(0, len(SIGNS))]
                    y0, x0 = (h - 7) // 2, i * per + 7
                    for j, row in enumerate(g):
                        for k, c in enumerate(row):
                            if c == 'X' and x0 + k < n:
                                a[y0 + j, x0 + k] = dyes[1]
                else:
                    d = np.abs(x - (i * per + 10)) + np.abs(y - (h - 1) / 2) * 1.35
                    a = np.where(d < 9.5, dyes[1], a)
                    a = np.where(d < 7.2, dyes[0], a)
                    a = np.where(d < 5.0, dyes[2 % len(dyes)], a)
                    a = np.where(d < 2.4, dyes[1], a)
            for i in range(n // per + 1):                                # a pair of small marks between two of them
                for s in (1, h - 2):
                    for q in (0, 1, 2):
                        if i * per + 20 + q < n:
                            a[s, i * per + 20 + q] = dyes[1]
        rows.append(a)
    return np.concatenate(rows, 0)


def woven(a, size, seed=0):
    """The threads as cloth: a warp thread lies over two of the weft, so every place is a small standing rib."""
    import numpy as np
    from PIL import Image
    w, h = size
    k = 4
    rnd = np.random.default_rng(seed)
    dye = np.array([[int(c[i:i + 2], 16) for i in (1, 3, 5)] for c in DYES], np.float32)
    c = dye[a] * (1 + rnd.normal(0, .045, a.shape)[..., None]) * (1 + rnd.normal(0, .03, (1, a.shape[1], 1)))
    c = c.repeat(k, 0).repeat(k, 1)
    x, y = np.arange(c.shape[1]) % k, np.arange(c.shape[0]) % k
    rib = np.array([.80, 1.05, 1.10, .90])[x][None, :, None]
    dip = np.array([.86, 1.03, 1.06, .97])[(y[:, None] + (np.arange(c.shape[1]) // k % 2) * 2) % k][..., None]
    im = Image.fromarray(np.clip(c * rib * dip, 0, 255).astype(np.uint8))
    return (im if im.size == (w, h) else im.crop((0, 0, min(w, im.width), min(h, im.height))).resize((w, h), Image.LANCZOS)).convert('RGBA')


SADU = (
    [('plain', 3, (K,)), ('teeth', 2, (B, K)), ('plain', 4, (R,)), ('hills', 9, (R, K, B)), ('plain', 2, (O,)), ('teeth', 2, (B, K))]
    + [('tree', 11, (K, B, R))] + [('teeth', 2, (B, K)), ('plain', 2, (O,)), ('hills', 9, (R, K, B))] + [('plain', 2, (R,)), ('teeth', 2, (B, K))],
    [('plain', 2, (K,)), ('teeth', 2, (K, B)), ('eyes', 13, (K, B, R)), ('teeth', 2, (K, B)), ('plain', 3, (D,)), ('steps', 7, (R, B, K)), ('plain', 3, (D,)), ('teeth', 2, (K, B)), ('eyes', 13, (K, B, R)), ('teeth', 2, (K, B)), ('plain', 1, (K,))],
    [('plain', 2, (K,)), ('teeth', 2, (B, K)), ('plain', 2, (R,)), ('steps', 7, (K, B, O)), ('plain', 6, (R,)), ('steps', 7, (K, B, O)), ('plain', 2, (R,)), ('teeth', 2, (B, K)), ('plain', 2, (K,))],
)


def sadu(i):
    return lambda size: woven(bands(size[0] // 4, SADU[i], 3 + i), size, i)


def cushion(i):
    def draw(size):
        """A cushion's face: bands across it, or one great star of lozenges."""
        import numpy as np
        n = size[0] // 4
        if i == 0:
            a = bands(n, [('plain', 4, (K,)), ('teeth', 2, (B, K)), ('plain', 5, (R,)), ('hills', 9, (R, K, B)), ('teeth', 2, (B, K)), ('plain', 3, (O,)), ('tree', 19, (K, B, R)), ('plain', 3, (O,)), ('teeth', 2, (B, K)), ('hills', 9, (R, K, B)), ('plain', 6, (R,)), ('teeth', 2, (B, K)), ('plain', 4, (K,))], 9)
        elif i == 1:
            y, x = np.mgrid[0:n, 0:n] - (n - 1) / 2
            d = np.abs(x) + np.abs(y)
            a = np.choose((d // 5).astype(int) % 6, (B, K, R, R, K, O))
            q = np.maximum(np.abs(x), np.abs(y))
            a = np.where(d > n * .52, R, a)
            a = np.where((d > n * .52) & ((np.abs(x) % 7 + np.abs(y) % 7) < 2.6), B, a)
            a = np.where(q > n / 2 - 7, K, a)
            a = np.where((q > n / 2 - 5) & (q < n / 2 - 2), np.where(((x + y) // 3) % 2 == 0, B, K), a)
        else:
            a = bands(n, [('plain', 5, (D,)), ('teeth', 2, (B, K)), ('eyes', 17, (K, B, R)), ('teeth', 2, (B, K)), ('plain', 4, (D,)), ('steps', 10, (R, B, K)), ('plain', 4, (D,)), ('teeth', 2, (B, K)), ('eyes', 17, (K, B, R)), ('teeth', 2, (B, K)), ('plain', 5, (D,))], 11)
        a = np.asarray(a)
        a = np.pad(a, ((0, max(0, n - a.shape[0])), (0, 0)), mode='edge')[:n]
        return woven(a, size, 20 + i)
    return draw


def kilim(size):
    """The small rug of the alcove: sadu in the field, a border of teeth and steps, a fringe at either end."""
    import numpy as np
    from PIL import Image
    w, h = size[0] // 4, size[1] // 4
    f = bands(w, [('plain', 3, (R,)), ('teeth', 2, (B, K)), ('eyes', 21, (K, B, R)), ('teeth', 2, (B, K)), ('hills', 11, (R, K, B)), ('tree', 15, (K, B, O)), ('hills', 11, (R, K, B)), ('teeth', 2, (B, K)), ('eyes', 21, (K, B, R)), ('teeth', 2, (B, K)), ('plain', 30, (R,))], 5)[:h - 22]
    a = np.full((h, w), K)
    a[11:11 + f.shape[0], 11:-11] = f[:, 11:-11]
    y, x = np.mgrid[0:h, 0:w]
    e = np.minimum(np.minimum(x, w - 1 - x), np.minimum(y, h - 1 - y))
    run = np.where(np.minimum(x, w - 1 - x) < np.minimum(y, h - 1 - y), y, x)
    a = np.where(e < 2, D, np.where(e < 4, np.where((run // 3) % 2 == 0, B, K), np.where(e < 9, np.where(np.abs(run % 10 - 5) < (e - 3), R, K), np.where(e < 11, B, a))))
    return woven(a, size, 6)


# ------------------------------------------------------------ plaited and carved

def tray(i):
    def draw(size):
        """A tray coiled from palm leaf, some of it dyed: every coil is sewn to the last with stitches one can count."""
        import numpy as np
        from PIL import Image
        n = size[0] * 2
        v = (np.arange(n) + .5) / n * 2 - 1
        x, y = np.meshgrid(v, v)
        r, t = np.hypot(x, y), np.arctan2(y, x) / math.tau % 1
        coils = 17
        c = r / .985 * coils
        ring, f = np.floor(c).astype(int), c % 1
        per = np.maximum(6, ring * 7)
        cell = np.floor(t * per + ring * .5) / per
        rnd = np.random.default_rng(40 + i)
        straw, plum, green, red, orange, blue = '#d9bd84', '#6b2452', '#2f7a4c', '#b02a24', '#d97a26', '#2a5f8c'
        pal = [straw, *((plum, orange, green), (red, green, plum), (blue, orange, red), (green, plum, orange), (red, blue, orange), (plum, green, red))[i]]
        q = ring / coils
        saw = lambda k, o=0.0: np.abs(((cell * k + o) % 1) - .5) * 2
        which = np.zeros_like(ring)
        if i % 3 == 0:                                                   # a star of eight, and a border of teeth
            which = np.where(saw(8) > .35 + q * .75, 1, which)
            which = np.where((q > .62) & (saw(16) < (q - .62) * 2.6), 2, which)
            which = np.where((ring == 3) | (ring == 11), 3, which)
        elif i % 3 == 1:                                                 # whirling arms
            arm = (cell * 8 + q * 1.3) % 1
            which = np.where(arm < .20, 1, which)
            which = np.where((arm > .32) & (arm < .44), 2, which)
            which = np.where((arm > .56) & (arm < .64), 1, which)
            which = np.where((ring < 2) | (ring == 16), 3, which)
        else:                                                            # rings of lozenges
            z = np.abs((q * 3.2 + .1) % 1 - .5) * 2
            which = np.where(saw(12, np.floor(q * 3.2 + .1) * .5) + z < .92, 1, which)
            which = np.where(saw(12, np.floor(q * 3.2 + .1) * .5) + z < .46, 2, which)
            which = np.where((ring == 0) | (ring == 15), 3, which)
        dye = np.array([[int(s[k:k + 2], 16) for k in (1, 3, 5)] for s in pal], np.float32)
        tone = rnd.uniform(.88, 1.08, 4096)[(np.floor(t * per + ring * .5).astype(int) * 31 + ring * 977) % 4096]
        col = dye[which] * tone[..., None]
        s = (t * per + ring * .5) % 1
        coil = np.sqrt(np.clip(1 - (2 * f - 1) ** 2, 0, 1))
        k = (.42 + .62 * coil + .10 * (f - .5)) * (.80 + .24 * np.sin(np.pi * s) ** .5)
        out = np.clip(col * k[..., None], 0, 255)
        a = np.clip((.985 - r) * n / 2, 0, 1) * 255
        im = Image.fromarray(np.concatenate([out, a[..., None]], -1).astype(np.uint8), 'RGBA')
        return im.resize(size, Image.LANCZOS)
    return draw


def nails(size):
    """Brass on a dowry chest: sheet cut in stars, and nails by the hundred. Clear between them, for the wood to show."""
    from art_kit import Pen, poly
    w, h = size
    p = Pen(w, h)
    dot = lambda x, y, r: p.dot(x, y, r, GOLD)
    for d in (14, 32):
        n, m = round((w - 2 * d) / 13), round((h - 2 * d) / 13)
        for i in range(n + 1):
            for y in (d, h - d):
                dot(d + (w - 2 * d) * i / n, y, 4.0 if d == 14 else 2.6)
        for j in range(1, m):
            for x in (d, w - d):
                dot(x, d + (h - 2 * d) * j / m, 4.0 if d == 14 else 2.6)

    def star(cx, cy, r, n=8):
        pts = []
        for i in range(n * 2):
            a, q = math.pi * i / n - math.pi / 2, r if i % 2 == 0 else r * .52
            pts.append((cx + q * math.cos(a), cy + q * math.sin(a)))
        p.fill(poly(pts), GOLD)
        for i in range(n):                                               # drilled through, the wood dark behind
            a = math.tau * i / n - math.pi / 2
            p.dot(cx + r * .60 * math.cos(a), cy + r * .60 * math.sin(a), r * .075, '#3a1a10')
        p.dot(cx, cy, r * .25, '#3a1a10')
        p.dot(cx, cy, r * .17, GOLD)
        for i in range(24):
            a = math.tau * i / 24
            dot(cx + r * 1.22 * math.cos(a), cy + r * 1.22 * math.sin(a), 2.6)
        for i in range(8):
            a = math.tau * i / 8
            for k in range(3):
                dot(cx + r * (1.42 + k * .16) * math.cos(a), cy + r * (1.42 + k * .16) * math.sin(a), 2.8 - k * .5)
    for cx in (.17, .5, .83):
        star(w * cx, h * .5, 58 if cx == .5 else 48)
    for cx in (.335, .665):                                              # lozenges of nails between them
        for i in range(-5, 6):
            for j in range(-8, 9):
                if abs(i) / 5 + abs(j) / 8 <= 1.001 and (i + j) % 2 == 0:
                    dot(w * cx + i * 9, h * .5 + j * 11, 2.8)
    for cx in (.10, .24, .43, .57, .76, .90):                            # and small fans in the corners
        for cy, s in ((.17, 1), (.83, -1)):
            for i in range(7):
                a = math.pi * i / 6
                dot(w * cx + 20 * math.cos(a), h * cy + s * (20 * math.sin(a) - 8), 2.6)
            dot(w * cx, h * cy - s * 6, 4)
    return p.image()


def net(size):
    """Fishing net, hung to dry: knotted cord, clear between."""
    from art_kit import Pen, spline
    w, h = size
    p = Pen(w, h)
    n = 13
    for i in range(-n, 2 * n):
        for s in (1, -1):
            pts = [(w * (i + s * t * n * .66) / n + 3 * math.sin(t * 9 + i), h * t + 10 * math.sin(math.pi * max(0, min(1, (i + s * t * n * .66) / n))) * (1 - t)) for t in [k / 14 for k in range(15)]]
            p.line(spline(pts), 1.5, '#b9a57e')
    for i in range(9):
        p.dot(w * (i + .5) / 9, 8, 6, '#c98a4a', 1, ('rad', [(w * (i + .5) / 9 - 2, 6), 8], ['#e6b070', '#a86a34']))
    return p.image()


# ------------------------------------------------------------ growing and sailing

def frond(size):
    """A leaf of the date palm from its foot at the left to its tip: narrow blades in a deep V, the light on their upper sides."""
    from art_kit import Pen, blend, poly, random, spline
    w, h = size
    p = Pen(w, h)
    r = random.Random(5)
    mid = lambda t: (12 + (w - 46) * t, h * .5 + 7 * math.sin(t * 3))
    n = 46
    for back in (True, False):
        for i in range(n):
            t = .07 + .91 * (i + (.5 if back else 0)) / n
            x, y = mid(t)
            l = h * .52 * math.sin(math.pi * min(1, .20 + t * .72)) ** .8 * r.uniform(.86, 1.04)
            for s in (1, -1):
                a = s * (1.02 - .62 * t) + r.uniform(-.07, .07)
                q = (x + l * math.cos(a), y + l * math.sin(a))
                b = 4.4 * (1 - .35 * t)
                nx, ny = -math.sin(a) * b, math.cos(a) * b
                m = (x + l * .42 * math.cos(a), y + l * .42 * math.sin(a))
                c = blend(('#5c7a3c', '#6f8c44', '#4c6c38', '#86a050')[r.randrange(4)], '#3e5a34', .5 if back else 0)
                p.fill(poly([(x, y), (m[0] + nx, m[1] + ny), q, (m[0] - nx, m[1] - ny)]), c, 1, ('lin', [(x, y), q], [blend(c, '#2c4426', .35), blend(c, '#d2cf7c', .38)]))
                p.line(poly([(x, y), q], False), .8, blend(c, '#e6e2a0', .5), .8)
    p.line(spline([mid(t / 10) for t in range(11)]), 5.5, '#8a8a48')
    p.line(spline([(mid(t / 10)[0], mid(t / 10)[1] - 1.4) for t in range(11)]), 2, '#c9c57e')
    return p.image()


def bough(size):
    """Bougainvillea: papery bracts in threes among small leaves."""
    from art_kit import Pen, blend, random, spline
    w, h = size
    p = Pen(w, h)
    r = random.Random(8)
    stems = [[(w * .5, h * .98), (w * (.5 + k * .25), h * .62), (w * (.5 + k * .8), h * (.30 + abs(k) * .5))] for k in (-.5, -.22, .05, .3, .52)]
    for s in stems:
        p.line(spline(s), 3, '#6d5a3c')
    spots = [(w * (.5 + .43 * math.cos(a) * q), h * (.47 + .42 * math.sin(a) * q)) for a, q in ((2.39996 * i, math.sqrt((i + .5) / 62)) for i in range(62))]
    r.shuffle(spots)
    for i, (x, y) in enumerate(spots):
        if i % 3 == 0:
            p.leaf(x, y, r.uniform(0, 6.3), r.uniform(20, 30), r.uniform(9, 13), blend('#4e7a3c', '#87a552', r.random()), .2, '#35562c')
    for i, (x, y) in enumerate(spots):
        c = blend(('#c4206c', '#d8337e', '#b01a60', '#e85a98')[r.randrange(4)], '#ffb0cc', max(0, .5 - y / h) * .5)
        a0 = r.uniform(0, 6.3)
        for k in range(3):
            p.petal(x, y, a0 + k * math.tau / 3, 0, r.uniform(13, 18), r.uniform(12, 15), c, blend(c, '#5a0a34', .5), .55)
        p.dot(x, y, 2, '#f6ecc4')
    return p.image()


def _climber(p, r, at, n, wide, bloom):
    """Leaves and bracts along `at(t)`, a line with the way it runs: dark ones behind, lit ones before. `wide(t)` is how far
    they stand out from it, `bloom(t)` how many of them are flowers."""
    from art_kit import blend
    for layer in (0, 1, 2):
        for i in range(n):
            t = (i + r.random()) / n
            x, y, a = at(t)
            q = r.uniform(-1, 1)
            o = wide(t) * (1.0, .92, .72)[layer] * math.copysign(abs(q) ** .7, q)
            x, y = x - math.sin(a) * o + r.uniform(-6, 6), y + math.cos(a) * o
            lit = max(0.0, min(1.0, .62 - .55 * o / max(1, wide(t)))) * (.25, .7, 1.0)[layer]
            if r.random() < bloom(t):
                c = blend(blend('#6e1040', '#c22570', lit), '#f57fb0', max(0, lit - .55) * 1.1)
                b = r.uniform(0, 6.3)
                for k in range(3):
                    p.petal(x, y, b + k * math.tau / 3, 0, r.uniform(10, 14), r.uniform(9, 12), c, blend(c, '#4a0a2c', .45), .5)
                if layer == 2 and r.random() < .7:
                    p.dot(x, y, 1.5, '#f6ecc4')
            else:
                c = blend('#2c4a26', blend('#4e7a3c', '#96b35a', r.random()), lit)
                p.leaf(x, y, a + r.uniform(-1.4, 1.4), r.uniform(15, 23), r.uniform(7, 11), c, .2, '#26401f')


def trail(size):
    """A long spray of bougainvillea, its root at the left, thinning toward its tip."""
    from art_kit import Pen, random, spline
    w, h = size
    p = Pen(w, h)
    r = random.Random(12)
    y = lambda t: h * (.50 + .10 * math.sin(3.4 * t + .4))
    p.line(spline([(4 + (w - 12) * t, y(t)) for t in (0, .2, .4, .6, .8, 1)]), 4, '#5d4a30')
    at = lambda t: (12 + (w - 30) * t, y(t), math.atan2((y(t + .02) - y(t - .02)), (w - 30) * .04))
    _climber(p, r, at, 105, lambda t: h * (.40 * (1 - t) ** .55 * min(1, .45 + 3 * t) + .02), lambda t: .56 + .3 * t)
    return p.image()


def green(size):
    """A bushy piece of the same climber, more leaf than flower."""
    from art_kit import Pen, random
    w, h = size
    p = Pen(w, h)
    r = random.Random(4)
    at = lambda t: (w * (.08 + .84 * t), h * (.50 + .06 * math.sin(7 * t)), .1 * math.cos(7 * t))
    _climber(p, r, at, 120, lambda t: h * .44 * math.sin(math.pi * (.10 + .80 * t)) ** .6, lambda t: .26)
    return p.image()


def boat(size):
    """A dhow at her mooring: high carved stern, long raked stem, one mast with the yard lowered and the sail furled along it."""
    from art_kit import Pen, blend, poly, spline
    w, h = size
    p = Pen(w, h)
    wood, light, dark = '#8a5630', '#b8804a', '#4a2c18'
    deck = [(70, 440), (200, 482), (400, 500), (600, 486), (760, 440), (872, 366)]
    keel = [(872, 366), (820, 470), (700, 590), (560, 622), (200, 622), (96, 560), (70, 440)]
    hull = poly([*_pts(spline(deck), 40), *_pts(spline(keel), 40)])
    p.fill(hull, wood, 1, ('lin', [(0, 380), (0, 630)], [light, wood, dark]))
    with p.clip(hull):
        for k in range(1, 6):                                            # strakes
            t = k / 6.5
            p.line(spline([(x, y + (600 - y) * t) for x, y in deck]), 2, dark, .55)
    for k, c in ((0, '#e8dcc0'), (9, '#2c7f86'), (20, '#e8dcc0')):       # painted rails
        p.line(spline([(x, y + k) for x, y in deck]), 7, c)
    p.fill(poly([(62, 356), (212, 398), (206, 486), (74, 446)]), light, 1, ('lin', [(60, 0), (212, 0)], [wood, light]))
    for i in range(5):                                                   # the carved stern
        p.rect(80 + i * 26, 384 + i * 7, 96 + i * 26, 424 + i * 8, dark, 1, None, 6)
    p.line(poly([(60, 354), (214, 398)], False), 8, '#e8dcc0')
    p.fill(poly([(872, 366), (892, 330), (904, 336), (880, 384)]), dark)
    # an awning over the stern, bales on deck
    p.fill(spline([(96, 330), (200, 316), (330, 372), (330, 380), (200, 336), (96, 346)], True), '#d8c49c', 1, ('lin', [(90, 0), (330, 0)], ['#f0e2c0', '#b89c6c']))
    for x, y in ((110, 344), (212, 330), (322, 376)):
        p.line(poly([(x, y), (x, y + 110)], False), 4, dark)
    for i, (x, y, a, b, c) in enumerate(((560, 462, 54, 30, '#c9a468'), (612, 450, 48, 34, '#a8874e'), (580, 434, 46, 28, '#b9965a'), (430, 474, 40, 24, '#7a4a2a'))):
        p.rect(x, y, x + a, y + b, c, 1, ('lin', [(0, y), (0, y + b)], [blend(c, '#ffffff', .25), blend(c, '#000000', .25)]), 7)
    # mast, yard, the sail along it, and the stays
    p.line(poly([(470, 500), (500, 34)], False), 13, dark)
    p.line(poly([(467, 500), (497, 34)], False), 6, light)
    a, b = (250, 330), (842, 84)
    p.line(poly([a, b], False), 9, dark)
    P = [(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t + 11 + 12 * math.sin(math.pi * t) * (1 + .3 * math.sin(t * 60))) for t in [i / 60 for i in range(61)]]
    Q = [(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t - 6 - 3 * math.sin(math.pi * t)) for t in [i / 60 for i in range(60, -1, -1)]]
    p.fill(poly(P + Q), '#e9dcbc', 1, ('lin', [(546, 190), (562, 232)], ['#fff4d8', '#b8a276']))
    for i in range(1, 15):
        t = i / 15
        x, y = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t
        p.line(poly([(x - 3, y - 8), (x + 5, y + 22)], False), 2.4, '#8a744a')
    for q in ((130, 430), (300, 488), (640, 480), (860, 372), (780, 432)):
        p.line(poly([(499, 44), q], False), 1.8, '#4a3a2a', .9)
    p.fill(poly([(500, 34), (548, 44), (540, 54), (500, 58)]), '#b8281e')
    return p.image()


def abra(size):
    """A ferry on the Creek: a low wooden boat, an awning on posts, people on the bench down its middle."""
    from art_kit import Pen, blend, poly, random, spline
    w, h = size
    p = Pen(w, h)
    r = random.Random(12)
    wood, light, dark = '#7d5030', '#b07c4c', '#432818'
    p.fill(spline([(40, 262), (180, 282), (420, 282), (610, 262), (560, 292), (90, 292)], True), '#e8f2ea', .75)
    robes = ('#f6f1e6', '#f6f1e6', '#2a2a34', '#c98a3a', '#f0eadc', '#3f7f8c', '#f6f1e6', '#8a2f3c', '#efe6d2', '#40604a')
    for i in range(10):                                                  # passengers, seen from the side
        x, y = 118 + i * 42 + r.uniform(-5, 5), 214 + r.uniform(-3, 3)
        c = robes[i]
        p.fill(spline([(x - 17, y + 36), (x - 15, y - 6), (x - 6, y - 18), (x + 6, y - 18), (x + 15, y - 6), (x + 17, y + 36)], True), c, 1, ('lin', [(x - 17, 0), (x + 17, 0)], [blend(c, '#ffffff', .15), blend(c, '#000000', .18)]))
        p.dot(x + 1, y - 29, 10.5, ('#8a5a3c', '#a9714a', '#6e432a')[i % 3])
        if i % 3 != 1:
            p.fill(spline([(x - 12, y - 14), (x - 13, y - 32), (x, y - 43), (x + 12, y - 33), (x + 7, y - 30), (x - 3, y - 32), (x - 4, y - 14)], True), ('#fbf7ee', '#fbf7ee', '#1f1d22', '#c23a34')[i % 4])
            p.line(poly([(x - 11, y - 35), (x + 10, y - 36)], False), 3, '#1d1a1a')
        else:
            p.fill(spline([(x - 10, y - 30), (x - 6, y - 41), (x + 6, y - 41), (x + 10, y - 31), (x, y - 35)], True), '#2a1c16')
    hull = poly(_pts(spline([(14, 178), (60, 226), (180, 246), (420, 246), (560, 230), (628, 186)]), 30) + _pts(spline([(628, 186), (590, 262), (500, 284), (150, 284), (62, 262), (14, 178)]), 40))
    p.fill(hull, wood, 1, ('lin', [(0, 200), (0, 286)], [light, wood, dark]))
    with p.clip(hull):
        for k in (18, 32):
            p.line(spline([(14, 178 + k), (60, 226 + k), (180, 246 + k), (420, 246 + k), (560, 230 + k), (628, 186 + k)]), 2, dark, .6)
    p.line(spline([(14, 178), (60, 226), (180, 246), (420, 246), (560, 230), (628, 186)]), 6, '#e8d8b4')
    for x in (96, 210, 324, 438, 530):
        p.rect(x - 3, 120, x + 3, 242, dark)
    roof = spline([(66, 118), (120, 100), (320, 92), (520, 100), (566, 118), (520, 126), (320, 122), (110, 126)], True)
    p.fill(roof, '#c9a468', 1, ('lin', [(0, 92), (0, 126)], ['#efdcae', '#c9a468', '#7e5e36']))
    p.line(spline([(66, 118), (320, 124), (566, 118)]), 3, '#5a3a22')
    for i in range(18):                                                  # a fringe under it
        p.rect(76 + i * 27, 121, 96 + i * 27, 130, ('#3f8f96', '#f0e4c8')[i % 2])
    p.line(poly([(596, 208), (604, 96)], False), 3, dark)
    p.fill(poly([(604, 96), (636, 104), (604, 114)]), '#b8281e')
    return p.image()


def _pts(path, n):
    from art_kit import walk
    return [q[:2] for q in walk(path, n)]


def gull(size):
    from art_kit import Pen, spline
    w, h = size
    p = Pen(w, h)
    p.fill(spline([(4, 22), (28, 12), (56, 30), (62, 28), (92, 10), (116, 24), (92, 20), (66, 40), (58, 42), (30, 22)], True), '#fbf8f0', 1, ('lin', [(0, 8), (0, 46)], ['#ffffff', '#c3c4c0']))
    p.dot(5, 22.5, 3, '#4a4a48')
    p.dot(115, 24, 3, '#4a4a48')
    return p.image()


# ------------------------------------------------------------ two pictures on the wall

def dhow(size):
    """Dhows under sail at sunrise, in the flat colours of a print."""
    from art_kit import Pen, blend, poly, random, spline
    w, h = size
    p = Pen(w, h, '#f2d9a6')
    p.rect(0, 0, w, h, '#f2d9a6', 1, ('lin', [(0, 0), (0, h * .62)], ['#e9b872', '#f3cf96', '#f8e6c0']))
    p.dot(w * .62, h * .40, 44, '#fbf0d2', 1, ('rad', [(w * .62, h * .40), 48], ['#fffbea', '#fbe6b4']))
    for y, c, k in ((.56, '#d8a878', .9), (.585, '#c08e66', 1.0)):       # the far shore, its towers
        r = random.Random(int(y * 1000))
        P = [(0, h * .62)]
        x = 0
        while x < w:
            a, b = r.uniform(12, 34), h * y - r.uniform(0, 9) - (r.uniform(10, 18) if r.random() < .2 else 0)
            if h * y - b > 10:
                a = 9
            P += [(x, b), (x + a, b)]
            x += a
        p.fill(poly(P + [(w, h * .62)]), c)
    p.rect(0, h * .61, w, h, '#4f8f90', 1, ('lin', [(0, h * .61), (0, h)], ['#e8c48c', '#5f9c98', '#235a62']))
    r = random.Random(4)
    for i in range(150):
        y = h * (.62 + .38 * r.random() ** 1.3)
        k = (y / h - .6) / .4
        x = r.gauss(w * .62, w * (.05 + .30 * k)) if i % 2 else r.uniform(0, w)
        l = 5 + 26 * k
        p.line(poly([(x - l, y), (x + l, y)], False), .8 + 2.0 * k, '#fff0c8' if i % 2 else '#1f4e56', .75 if i % 2 else .4)

    def ship(x, y, k, sail, hull):
        with p.at(x, y, 0, k):
            p.fill(spline([(-70, -8), (-40, 4), (30, 4), (84, -20), (64, 16), (30, 26), (-46, 26), (-66, 14)], True), hull)
            p.line(spline([(-70, -8), (-40, 4), (30, 4), (84, -20)]), 3, '#e9dcc0')
            p.line(poly([(-4, 6), (4, -112)], False), 3.4, '#4a2c1c')
            p.line(poly([(-62, -40), (62, -150)], False), 2.8, '#4a2c1c')
            p.fill(poly([(-62, -40), *_pts(spline([(-62, -40), (0, -112), (62, -150)]), 16), *_pts(spline([(62, -150), (66, -70), (34, -4)]), 16), *_pts(spline([(34, -4), (-14, -8), (-62, -40)]), 16)]), sail, 1, ('lin', [(-60, -60), (60, -40)], [blend(sail, '#ffffff', .4), sail, blend(sail, '#7a4a28', .28)]))
            p.fill(spline([(-60, 28), (0, 32), (70, 28), (40, 40), (-30, 42)], True), '#1c4a50', .4)
    ship(w * .84, h * .655, .42, '#f0d8a8', '#5a3420')
    ship(w * .16, h * .67, .52, '#f3e2bc', '#6a3c22')
    ship(w * .42, h * .80, 1.28, '#f8ecd0', '#6e3d20')
    for x, y in ((.74, .16), (.79, .20), (.70, .22), (.28, .12)):
        p.line(spline([(w * x - 9, h * y - 3), (w * x - 4, h * y - 6), (w * x, h * y), (w * x + 4, h * y - 6), (w * x + 9, h * y - 3)]), 1.8, '#6a4a34')
    return p.image()


def falcon(size):
    """A falcon on the glove's own colours, as a printmaker would cut it."""
    from art_kit import Pen, blend, poly, spline
    w, h = size
    p = Pen(w, h, '#e9d6ac')
    p.rect(0, 0, w, h, '#e9d6ac', 1, ('lin', [(0, 0), (0, h)], ['#d9b47c', '#efdfba', '#e2c592']))
    p.dot(w * .52, h * .40, 118, '#c04a24', 1, ('rad', [(w * .5, h * .36), 122], ['#d8683a', '#a83a1c']))
    # dunes
    p.fill(spline([(-10, h * .80), (w * .3, h * .74), (w * .7, h * .82), (w + 10, h * .75), (w + 10, h + 10), (-10, h + 10)], True), '#c98f54')
    p.fill(spline([(-10, h * .90), (w * .4, h * .86), (w + 10, h * .92), (w + 10, h + 10), (-10, h + 10)], True), '#a96e3a')
    slate, pale, bar = '#4c5358', '#f3e8d2', '#6a5444'
    cx = w * .52
    p.fill(spline([(cx - 26, 262), (cx + 10, 268), (cx + 4, 350), (cx - 30, 346)], True), slate)      # tail
    p.fill(spline([(cx - 46, 118), (cx + 8, 98), (cx + 46, 140), (cx + 44, 210), (cx + 14, 280), (cx - 26, 276), (cx - 50, 210)], True), pale, 1, ('lin', [(cx - 50, 0), (cx + 46, 0)], [blend(pale, '#b89a70', .3), pale]))
    for j in range(9):
        for i in range(6):
            x, y = cx - 28 + i * 13 + (j % 2) * 6, 142 + j * 14
            if (x - cx + 2) ** 2 / 44 ** 2 + (y - 195) ** 2 / 84 ** 2 < .85:
                p.fill(poly([(x - 4, y), (x, y + 6), (x + 4, y), (x, y + 2)]), bar)
    p.fill(spline([(cx - 48, 122), (cx - 18, 130), (cx - 14, 190), (cx - 26, 262), (cx - 38, 318), (cx - 62, 236), (cx - 64, 160)], True), slate, 1, ('lin', [(cx - 66, 0), (cx - 14, 0)], ['#2c3236', '#626b70']))
    for i in range(7):
        p.line(spline([(cx - 58 + i * 5, 176 + i * 9), (cx - 40 + i * 3, 196 + i * 10), (cx - 24, 192 + i * 11)]), 1.8, '#aab0ae', .7)
    p.fill(spline([(cx - 30, 118), (cx - 38, 84), (cx - 12, 54), (cx + 22, 60), (cx + 36, 88), (cx + 26, 116), (cx, 128)], True), pale)
    p.fill(spline([(cx - 32, 116), (cx - 40, 82), (cx - 12, 52), (cx + 24, 60), (cx + 34, 80), (cx + 8, 78), (cx - 6, 92), (cx - 14, 120)], True), slate)
    p.fill(spline([(cx + 12, 86), (cx + 20, 88), (cx + 16, 118), (cx + 9, 112)], True), slate)
    p.dot(cx + 12, 82, 8.5, '#e6b53c')
    p.dot(cx + 12.5, 82, 6, '#120d0a')
    p.dot(cx + 14.5, 79.8, 1.8, '#ffffff')
    p.fill(spline([(cx + 30, 82), (cx + 50, 90), (cx + 46, 108), (cx + 40, 98), (cx + 28, 97)], True), '#e6b53c', 1, ('lin', [(cx + 30, 0), (cx + 50, 0)], ['#e6b53c', '#3a3430']))
    p.rect(cx - 62, 286, cx + 62, 304, '#5a3018', 1, ('lin', [(0, 286), (0, 304)], ['#8a5630', '#3e2010']), 9)
    for s in (-22, 14):
        for k in (-7, 0, 7):
            p.line(spline([(cx + s + k * .4, 270), (cx + s + k, 288), (cx + s + k * 1.3, 298)]), 6, '#d9a83a')
    return p.image()


# ------------------------------------------------------------ beyond the yard

SKY = (84.0, 62, -14.0, 32.0)                  # the picture of the town: how far off, how many degrees to each side, its foot and its top


def view(out, w=2048, h=512):
    """Noon over the Creek: houses the colour of sand on the far bank, wind towers over their roofs, palms, haze."""
    import numpy as np
    from PIL import Image
    from art_kit import Pen, blend, poly, random, spline, tone
    from room_art import noise
    y = np.linspace(0, 1, h, dtype=np.float32)
    stops = [(0.0, (92, 152, 198)), (.26, (138, 186, 214)), (.46, (190, 214, 220)), (.60, (232, 226, 204)), (1, (240, 228, 200))]
    sky = np.stack([np.interp(y, [a for a, _ in stops], [c[k] for _, c in stops]) for k in range(3)], -1)[:, None].repeat(w, 1).astype(np.float32)
    n = np.clip((noise(w, h, 5, 9, 5, .5, 2.2) - .52) / .2, 0, 1) * np.clip(1 - np.abs(y[:, None] - .22) / .26, 0, 1)
    sky += n[..., None] * np.array([54, 40, 30], np.float32) * .55                       # a breath of high cloud
    im = Image.fromarray(np.clip(sky, 0, 255).astype(np.uint8)).convert('RGBA')
    p = Pen(w, h, ss=2)
    r = random.Random(27)
    line = lambda t: h * (1 - (t - SKY[2]) / (SKY[3] - SKY[2]))
    u = h / (SKY[3] - SKY[2])                                                # one unit of the room
    shore = line(1.9)
    p.rect(0, shore, w, h, '#4e9aa2', 1, ('lin', [(0, shore), (0, line(-10))], ['#9fc6c0', '#58a3a8', '#2c7480']))
    for i in range(900):
        q = r.random() ** 1.6
        yy = shore + 2 + (h - shore) * q
        l = 3 + 22 * q
        x = r.uniform(0, w)
        p.line(poly([(x - l, yy), (x + l, yy)], False), .7 + 1.6 * q, ('#d8ece4', '#24606c', '#8cc4c2')[i % 3], .5)

    def tower(x, top, wide, c, haze):
        """A wind tower: slots on every side of its head, poles through its corners."""
        c = blend(c, '#e6dcc4', haze)
        dark = blend('#6a4a30', '#e6dcc4', haze * .9)
        x0, y0 = x - wide / 2, line(top)
        p.rect(x0, y0, x0 + wide, shore, tone(c, 1.05))
        p.rect(x0 + wide * .74, y0, x0 + wide, shore, tone(c, .78))
        n_ = 3 if wide > 22 else 2
        hh = wide * 1.35
        for i in range(n_):
            a = x0 + wide * (.12 + i * .76 / n_ + .04)
            p.rect(a, y0 + wide * .20, a + wide * .76 / n_ - wide * .08, y0 + wide * .20 + hh, dark, 1, ('lin', [(0, y0), (0, y0 + hh)], [tone(dark, .8), dark]), min(3, wide * .06))
        p.rect(x0 - wide * .06, y0, x0 + wide * 1.06, y0 + wide * .10, tone(c, 1.08))
        p.rect(x0 - wide * .05, y0 + wide * .22 + hh, x0 + wide * 1.05, y0 + wide * .30 + hh, tone(c, 1.05))
        for k in (.5, 1.0):
            for q in (.1, .9):
                p.line(poly([(x0 + wide * q, y0 + hh * k), (x0 + wide * (q + (-.24 if q < .5 else .24)), y0 + hh * k)], False), max(1, wide * .045), dark)
        for i in range(5):                                               # its crown of small merlons
            a = x0 + wide * (i + .5) / 5
            p.fill(poly([(a - wide * .07, y0), (a, y0 - wide * .13), (a + wide * .07, y0)]), tone(c, 1.04))

    def palm(x, top, k, haze):
        y0 = line(top)
        trunk = blend('#7a6040', '#e6dcc4', haze)
        p.line(spline([(x + 3 * k, shore), (x - 2 * k, (y0 + shore) / 2), (x, y0)]), 3.2 * k, trunk)
        for i in range(17):
            a = -math.pi / 2 + (i / 16 - .5) * 4.4 + r.uniform(-.1, .1)
            l = r.uniform(17, 22) * k
            q = (x + l * math.cos(a), y0 + l * math.sin(a) * .8 + (6 + 5 * abs(math.cos(a))) * k * .8)
            c = blend(('#5c7a48', '#7a944e', '#48663e')[i % 3], '#e6dcc4', haze)
            p.swell(spline([(x, y0), (x + l * .55 * math.cos(a), y0 + l * .62 * math.sin(a) - 2 * k), q]), 3.4 * k, .6, c)
        for i in range(3):
            p.dot(x + (i - 1) * 3 * k, y0 + 5 * k, 2.4 * k, blend('#c07a2c', '#e6dcc4', haze))
    for row, (n_, haze, tall, wide) in enumerate(((60, .52, 4.6, 40), (44, .30, 5.2, 56), (30, .08, 5.0, 84))):
        for i in range(n_):
            x = (i + r.uniform(-.4, .4)) / n_ * w
            b, top = wide * r.uniform(.6, 1.25), 1.9 + tall * r.uniform(.45, 1.0) - row * .15
            c = blend(r.choice(('#dcc096', '#d2b084', '#e6d0a8', '#c9a87e', '#e0c4a0')), '#e6dcc4', haze)
            x0, y0 = x - b / 2, line(top)
            p.rect(x0, y0, x0 + b, shore, c, 1, ('lin', [(x0, 0), (x0 + b, 0)], [tone(c, 1.06), tone(c, .92)]))
            p.rect(x0 - 1, y0, x0 + b + 1, y0 + 2, tone(c, 1.12))
            d = blend('#7a5636', '#e6dcc4', haze)
            for j in range(int((shore - y0) / (1.7 * u))):
                for k in range(max(2, int(b / 14))):
                    if r.random() < .8:
                        a = x0 + b * (k + .32) / max(2, int(b / 14))
                        p.rect(a, y0 + (.5 + j * 1.7) * u, a + 4.4, y0 + (1.25 + j * 1.7) * u, d, .85, None, 1.5)
            for k in range(int(b / 7)):                                  # the ends of the roof's poles
                p.rect(x0 + 4 + k * 7, y0 + 5, x0 + 6 + k * 7, y0 + 7, d, .8)
            if r.random() < (.26, .27, .27)[row]:
                tower(x + r.uniform(-.2, .2) * b, top + r.uniform(4.0, 6.6) * (.8 + .22 * row), (17, 23, 31)[row], c, haze * .4)
        for i in range((9, 8, 7)[row]):
            palm(r.uniform(0, w), 1.9 + tall * r.uniform(1.0, 1.75), (.62, .85, 1.15)[row], haze)
        p.rect(0, line(12), w, shore, '#eee2c6', 1, ('lin', [(0, line(9)), (0, shore)], [('#eee2c6', 0.0), ('#eee2c6', (.34, .20, .06)[row])]))
    # the quay, and small boats along it
    p.rect(0, shore - 2.4, w, shore + 2, '#b89a70')
    for i in range(34):
        x, k = (i + r.uniform(.2, .8)) / 34 * w, r.uniform(.7, 1.3)
        if i % 7 == 3:
            continue
        p.fill(spline([(x - 15 * k, shore + 1), (x - 6 * k, shore + 5 * k), (x + 8 * k, shore + 5 * k), (x + 19 * k, shore - 3 * k), (x + 12 * k, shore + 9 * k), (x - 9 * k, shore + 9 * k)], True), ('#6a4026', '#7d5230', '#54331f')[i % 3])
        if i % 3 == 0:
            p.line(poly([(x, shore + 3), (x + 1.5 * k, shore - 24 * k)], False), 1.5, '#5a3a24')
            p.line(poly([(x - 13 * k, shore - 8 * k), (x + 15 * k, shore - 21 * k)], False), 2.4, '#e6d8b8')
        else:
            p.rect(x - 8 * k, shore - 6 * k, x + 7 * k, shore - 4.5 * k, '#e9dcc0')
            for q in (-7, 6):
                p.line(poly([(x + q * k, shore - 5 * k), (x + q * k, shore + 3 * k)], False), 1, '#5a3a24')
    im.alpha_composite(p.image())
    im = im.convert('RGB')
    im.save(f'{out}/al-fahidi-majlis-view.webp', 'WEBP', quality=88, method=6)
    print('al-fahidi-majlis-view', im.size, os.path.getsize(f'{out}/al-fahidi-majlis-view.webp') // 1024, 'KB')


def drawn(what, w, h):
    """Drawn larger than it is kept."""
    from PIL import Image
    return lambda size: what((w, h)).resize(size, Image.LANCZOS)


PICS = {
    **{f'sadu{i}': sadu(i) for i in range(3)}, 'kilim': kilim, **{f'cush{i}': cushion(i) for i in range(3)}, **{f'tray{i}': tray(i) for i in range(6)}, 'dhow': dhow, 'falcon': falcon,
    'nails': nails, 'frond': frond, 'bough': bough, 'trail': trail, 'green': green, 'boat': drawn(boat, 900, 640), 'gull': gull, 'net': net, 'abra': drawn(abra, 640, 300),
}


def art(out):
    from art_kit import sheet
    at, _ = layout()
    return sheet({k: PICS[k](SIZES[k]) for k in SIZES}, at, W, H, f'{out}/al-fahidi-majlis-art', 80)


if __name__ == '__main__':
    out, what = sys.argv[1], sys.argv[2:] or ['art', 'view']
    os.makedirs(out, exist_ok=True)
    for w in what:
        globals()[w](out)
