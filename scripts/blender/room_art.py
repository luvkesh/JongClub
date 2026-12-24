"""Pictures for the lit rooms, drawn in code: the art on the walls, the spines of the books, the view outside.

    python room_art.py OUTDIR [club-art club-books club-view]
"""
import math
import os
import random
import sys

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'tiles'))
import art as A   # noqa: E402  the tile faces' own drawings
import kit as K   # noqa: E402

JOST = os.path.join(HERE, '..', 'tiles', 'fonts', 'jost800.ttf')


def noise(w, h, cells, seed, octaves=5, keep=0.5, flat=1.0):
    """Soft noise, 0..1, tiling across. `flat` above 1 squashes it, as ripples are."""
    r = np.random.default_rng(seed)
    out, amp, tot = np.zeros((h, w), np.float32), 1.0, 0.0
    for o in range(octaves):
        cx, cy = max(2, int(cells * 2 ** o)), max(2, int(cells * 2 ** o * h / w * flat))
        g = r.random((cy + 2, cx)).astype(np.float32)
        g = np.concatenate([g, g[:, :2]], 1)
        im = Image.fromarray(g).resize((int(w * (cx + 2) / cx), int(h * (cy + 2) / cy)), Image.BICUBIC)
        out += np.asarray(im)[:h, :w] * amp
        tot += amp
        amp *= keep
    return np.clip(out / tot, 0, 1)


def mix(a, b, t):
    t = np.asarray(t, np.float32)[..., None]
    return np.asarray(a, np.float32) * (1 - t) + np.asarray(b, np.float32) * t


def rgb(h):
    h = h.lstrip('#')
    return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], np.float32)


def out(a):
    return Image.fromarray((np.clip(a, 0, 255) + 0.5).astype(np.uint8))


# ------------------------------------------------------------ the art sheet

def mountains(w, h, seed=5):
    """Blue-green peaks over cloud on gold leaf, in the manner of the old court landscapes."""
    S = 2
    W, H = w * S, h * S
    leaf = noise(W, H, 5, seed, 6, 0.6)
    a = mix(rgb('#a77f38'), rgb('#dcbb74'), leaf)
    # The squares the leaf was laid in, each a shade of its own.
    q = W // 9
    r = np.random.default_rng(seed)
    tone = 1 + (r.random((H // q + 2, W // q + 2)) - 0.5) * 0.1
    yy, xx = np.mgrid[0:H, 0:W]
    a *= tone[yy // q, xx // q][..., None]
    edge = np.minimum(np.minimum(xx % q, q - xx % q), np.minimum(yy % q, q - yy % q))
    a *= (0.93 + 0.07 * np.clip(edge / 3.0, 0, 1))[..., None]
    d = np.hypot(xx - W * 0.71, yy - H * 0.25)
    sun = np.clip((H * 0.082 - d) / 2.5, 0, 1)
    a = mix(a, rgb('#b5341f') * (0.92 + 0.12 * leaf[..., None]), sun * 0.93)
    x = np.arange(W) / W
    def ridge(base, amp, cells, sd, sharp):
        n = noise(W, 8, cells, sd, 7, 0.52)[3]
        n = (n - n.min()) / (n.max() - n.min())
        return base - amp * n ** sharp
    layers = [(0.60, 0.34, 3, 21, 1.5, '#8f9c74', 0.45), (0.70, 0.42, 4, 33, 1.7, '#5e8c72', 0.72), (0.80, 0.5, 5, 47, 1.9, '#2f7663', 0.92),
              (0.93, 0.44, 4, 58, 1.5, '#1c5a58', 1.0), (1.04, 0.36, 6, 64, 1.3, '#12403e', 1.0)]
    rock = noise(W, H, 14, seed + 3, 6, 0.62)
    for i, (base, amp, cells, sd, sharp, col, op) in enumerate(layers):
        line = ridge(base, amp, cells, sd, sharp) * H
        line -= H * 0.2 * np.exp(-((x - (0.2, 0.52, 0.33, 0.86, 0.1)[i]) / 0.09) ** 2) * (1, 1, 1, 0.9, 0.5)[i]
        depth = (yy - line[None, :]) / H
        inside = np.clip((yy - line[None, :]) / 2.0, 0, 1)
        fade = np.clip(1 - depth / (0.16 + 0.06 * i), 0, 1) ** 0.8 if i < 4 else np.ones_like(depth)
        c = mix(rgb(col), rgb('#275f86'), np.clip(0.9 - depth * 9, 0, 1) * (0.75 if i in (1, 2, 3) else 0.35))
        # Ink folds in the rock, and a gold line along the crest.
        fold = np.abs(((rock * 5 + depth * 6) % 1) - 0.5) * 2
        c *= (0.72 + 0.4 * fold)[..., None]
        a = mix(a, c, inside * fade * op)
        crest = np.exp(-((yy - line[None, :] - 2.5) / 1.8) ** 2)
        a = mix(a, rgb('#e6c77c'), crest * 0.75 * op)
    im = out(a)
    dr = ImageDraw.Draw(im)
    rnd = random.Random(8)
    def pine(px, py, s, col):
        dr.line([(px, py), (px + s * 0.05, py - s)], fill=col, width=max(2, int(s * 0.05)))
        for k in range(6):
            y = py - s * (0.32 + 0.13 * k)
            l = s * (0.46 - 0.055 * k) * rnd.uniform(0.85, 1.1)
            o = rnd.uniform(-0.05, 0.05) * s
            dr.ellipse([px - l + o, y - s * 0.055, px + l + o, y + s * 0.045], fill=col)
    near = ridge(1.04, 0.36, 6, 64, 1.3) * H
    near -= H * 0.2 * 0.5 * np.exp(-((x - 0.1) / 0.09) ** 2)
    for _ in range(30):
        px = rnd.uniform(0.01, 0.99)
        pine(px * W, near[int(px * (W - 1))] + rnd.uniform(4, 40), rnd.uniform(0.06, 0.13) * H, rnd.choice(('#0d2f2c', '#12403a', '#0a2624')))
    # Cranes crossing the sun.
    for cx, cy, s in ((0.60, 0.2, 1.0), (0.655, 0.275, 0.8), (0.55, 0.3, 0.7), (0.52, 0.17, 0.55)):
        X, Y, u = cx * W, cy * H, s * H * 0.055
        for sg in (-1, 1):
            dr.polygon([(X, Y), (X + sg * u * 0.6, Y - u * 0.62), (X + sg * u * 1.35, Y - u * 0.5), (X + sg * u * 0.75, Y - u * 0.16)], fill='#f6efdc')
            dr.line([(X + sg * u * 0.75, Y - u * 0.42), (X + sg * u * 1.38, Y - u * 0.5)], fill='#1d1a18', width=max(2, int(u * 0.09)))
        dr.line([(X - u * 0.75, Y + u * 0.28), (X, Y), (X + u * 0.75, Y - u * 0.1)], fill='#f6efdc', width=max(2, int(u * 0.13)))
        dr.ellipse([X + u * 0.72, Y - u * 0.18, X + u * 0.9, Y - u * 0.02], fill='#b5341f')
    a = np.asarray(im.resize((w, h), Image.LANCZOS), np.float32)
    return out(a * (0.9 + 0.12 * noise(w, h, 40, 2, 3)[..., None]))


INKS = {'ink': '#2a2a33', 'red': '#a8322a', 'green': '#2c6b4b', 'blue': '#2f5a8c'}


def printed(plate, w, h, wash=True):
    """One of the tile drawings as a hand-coloured engraving on laid paper."""
    paper = mix(rgb('#e6dabd'), rgb('#f3ead4'), noise(w, h, 6, 3, 6, 0.6))
    paper *= (0.985 + 0.015 * np.sin(np.arange(h) * 1.1))[:, None, None]
    m = plate.masks()
    # The drawing alone, centred on the sheet a little above the middle.
    some = np.any(list(m.values()), 0)
    ys, xs = np.where(some.any(1))[0], np.where(some.any(0))[0]
    cut = (xs[0], ys[0], xs[-1] + 1, ys[-1] + 1)
    k = min(w * 0.72 / (cut[2] - cut[0]), h * 0.66 / (cut[3] - cut[1]))
    bw, bh = int((cut[2] - cut[0]) * k), int((cut[3] - cut[1]) * k)
    x0, y0 = (w - bw) / 2, (h - bh) / 2 - h * 0.015
    for i, (ink, a) in enumerate(m.items()):
        im = Image.fromarray((a * 255).astype(np.uint8)).crop(cut).resize((bw, bh), Image.LANCZOS)
        full = Image.new('L', (w, h), 0)
        full.paste(im, (int(x0), int(y0)))
        k = np.asarray(full, np.float32) / 255
        body = np.asarray(full.filter(ImageFilter.GaussianBlur(w / 90)), np.float32) / 255
        rim = np.clip(k - body, 0, 1)
        tone = rgb(INKS[ink]) * (0.95 + 0.35 * (noise(w, h, 9, 30 + i, 4)[..., None] - 0.5))
        paper = mix(paper, tone, k * (0.72 + 0.28 * rim / max(1e-3, rim.max())))
    im = out(paper)
    d = ImageDraw.Draw(im)
    for o, wd in ((0.05, 2), (0.064, 1)):
        d.rectangle([w * o, w * o, w - w * o, h - w * o], outline='#8a7448', width=wd)
    return im


def porcelain(w, h):
    """Blue and white: a band of lotus petals at the foot, a lotus scroll, a key fret at the neck. It wraps round."""
    S = 3
    W, H = w * S, h * S
    im = Image.new('L', (W, H), 0)
    d = ImageDraw.Draw(im)
    line = lambda y, t: d.rectangle([0, y * H, W, (y + t) * H], fill=255)
    for y, t in ((0.975, 0.012), (0.955, 0.006), (0.765, 0.008), (0.79, 0.004), (0.235, 0.008), (0.215, 0.004), (0.1, 0.008), (0.03, 0.014)):
        line(y, t)
    n = 18
    for i in range(n):   # upright petals round the foot
        cx, b, p = (i + 0.5) / n * W, 0.945 * H, W / n
        for k, v in ((1.0, 255), (0.8, 0), (0.62, 150), (0.4, 0)):
            pts = [(cx + p * 0.47 * k * s * math.sin(math.pi * min(1, t * 1.15) ** 0.7) ** 0.6, b - (H * 0.135) * k * t) for s in (1, -1) for t in ([j / 16 for j in range(17)] if s > 0 else [1 - j / 16 for j in range(17)])]
            d.polygon(pts, fill=v)
    n = 24
    for i in range(n):   # the fret
        a, s, y0, y1 = i / n * W, W / n, 0.12 * H, 0.2 * H
        q = (y1 - y0) / 5
        p = [(a, y1), (a, y0), (a + s * 0.8, y0), (a + s * 0.8, y1 - q), (a + s * 0.34, y1 - q), (a + s * 0.34, y0 + q * 2)]
        d.line(p, fill=255, width=int(q * 0.8))
        d.line([(a, y1), (a + s, y1)], fill=255, width=int(q * 0.8))
    # The scroll: a winding stem with a lotus in every bend.
    n, mid, amp = 6, 0.5, 0.13
    pts = [(t / 400 * W, (mid + amp * math.sin(t / 400 * n * math.pi)) * H) for t in range(-10, 411)]
    d.line(pts, fill=255, width=int(H * 0.012), joint='curve')
    for i in range(-1, n + 1):
        cx, up = (i + 0.5) / n * W, -1 if i % 2 else 1
        cy = (mid - amp * 0.62 * up * -1) * H if False else (mid - 0.045 * up) * H
        R = H * 0.13
        for k, m_ in ((9, 1.0), (7, 0.7), (5, 0.42)):
            for j in range(k):
                t = math.pi * ((j + 0.5) / k)
                ax, ay = math.cos(t), -math.sin(t) * up
                tip = (cx + ax * R * m_ * 1.15, cy + ay * R * m_)
                side = (-ay, ax)
                b = R * m_ * 0.2
                poly = [(cx, cy), (cx + (tip[0] - cx) * 0.55 + side[0] * b, cy + (tip[1] - cy) * 0.55 + side[1] * b), tip, (cx + (tip[0] - cx) * 0.55 - side[0] * b, cy + (tip[1] - cy) * 0.55 - side[1] * b)]
                d.polygon(poly, fill=235 if k != 7 else 120, outline=0)
        for s in (-1, 1):   # curling leaves
            for g in (0.24, 0.36):
                q = [(cx + s * W / n * g + s * R * 0.5 * (1 - t) * math.cos(t * 4.2), (mid + up * 0.14) * H + up * R * 0.55 * (1 - t) * math.sin(t * 4.2)) for t in (j / 24 for j in range(25))]
                d.line(q, fill=255, width=int(H * 0.011), joint='curve')
    m = np.asarray(im.resize((w, h), Image.LANCZOS), np.float32) / 255
    soft = np.asarray(im.filter(ImageFilter.GaussianBlur(4 * S)).resize((w, h), Image.LANCZOS), np.float32) / 255
    pool = noise(w, h, 24, 6, 4)
    white = mix(rgb('#e9edf0'), rgb('#f6f6f2'), noise(w, h, 5, 9, 3))
    white = mix(white, rgb('#c3d2ea'), soft * 0.35)
    return out(mix(white, mix(rgb('#16307e'), rgb('#3f66b8'), pool), m * 0.95))


def dial(s):
    S = s * 3
    im = Image.new('RGB', (S, S), '#c79d52')
    d = ImageDraw.Draw(im)
    c = S / 2
    d.ellipse([S * 0.04, S * 0.04, S * 0.96, S * 0.96], fill='#8f6a2c')
    d.ellipse([S * 0.07, S * 0.07, S * 0.93, S * 0.93], fill='#f7f0dd')
    f = ImageFont.truetype(JOST, int(S * 0.085))
    for i, t in enumerate(('XII', 'I', 'II', 'III', 'IIII', 'V', 'VI', 'VII', 'VIII', 'IX', 'X', 'XI')):
        a = math.radians(i * 30)
        g = Image.new('L', (int(S * 0.3), int(S * 0.14)), 0)
        ImageDraw.Draw(g).text((S * 0.15, S * 0.07), t, font=f, fill=255, anchor='mm')
        g = g.rotate(-i * 30, resample=Image.BICUBIC, expand=True)
        im.paste('#1d1a16', (int(c + math.sin(a) * S * 0.33 - g.width / 2), int(c - math.cos(a) * S * 0.33 - g.height / 2)), g)
    for i in range(60):
        a = math.radians(i * 6)
        d.line([(c + math.sin(a) * S * 0.4, c - math.cos(a) * S * 0.4), (c + math.sin(a) * S * 0.417, c - math.cos(a) * S * 0.417)], fill='#1d1a16', width=S // (90 if i % 5 == 0 else 200))
    for a, ln, w in ((math.radians(305), 0.2, 60), (math.radians(50), 0.31, 85)):
        d.line([(c - math.sin(a) * S * 0.05, c + math.cos(a) * S * 0.05), (c + math.sin(a) * S * ln, c - math.cos(a) * S * ln)], fill='#16243c', width=S // w)
    d.ellipse([c - S * 0.022, c - S * 0.022, c + S * 0.022, c + S * 0.022], fill='#c79d52')
    return im.resize((s, s), Image.LANCZOS)


def club_art():
    W, H = 2048, 1024
    sheet = Image.new('RGB', (W, H), '#d8ae62')
    sheet.paste(mountains(1024, 683), (0, 0))
    sheet.paste(porcelain(1024, 341), (0, 683))
    P = {}
    P['peacock'] = A.bird()
    for name in ('plum', 'orchid', 'chrysanthemum', 'bamboo'):
        P[name] = K.Plate()
        getattr(A, name)(P[name], False)
    for i, name in enumerate(('peacock', 'plum', 'orchid', 'chrysanthemum', 'bamboo')):
        x, y = 1024 + 341 * (i % 3), 512 * (i // 3)
        sheet.paste(printed(P[name], 341, 496), (x, y))
    sheet.paste(dial(256), (1706, 512))
    return sheet


# ------------------------------------------------------------ books

def club_books():
    """64 leather spines, 32 to a row, each 64 x 256."""
    rnd = random.Random(4)
    w, h, S = 64, 256, 3
    sheet = Image.new('RGB', (w * 32, h * 2))
    skins = ['#5b1c18', '#6b2a1c', '#24402f', '#1b2f48', '#3b2417', '#74492a', '#8a5f36', '#2a1b16', '#4a1326', '#30423a', '#5c4326', '#1f2430', '#7a3320', '#a58a5e', '#3f2a4a', '#18332f']
    labels = ['#7a1b15', '#14211b', '#1a2a4a', '#2a1a12', '#0f3a2a']
    gold, dark = '#e0bd72', '#8a6a30'
    for i in range(64):
        W, H = w * S, h * S
        base = rgb(rnd.choice(skins)) * rnd.uniform(0.85, 1.15)
        t = noise(W, H, 5, 100 + i, 6, 0.62)
        a = mix(base * 0.72, base * 1.28, t)
        im = out(a)
        d = ImageDraw.Draw(im)
        kind = rnd.random()
        n = rnd.choice((4, 5, 5, 6))
        edge = 0.05
        ys = [edge + (1 - 2 * edge) * k / n for k in range(n + 1)]
        L = lambda y, t, c: d.rectangle([W * 0.05, y * H, W * 0.95, y * H + max(1, t * H)], fill=c)
        for y in (0.012, 0.03, 0.965, 0.983):
            L(y, 0.0055, gold)
        if kind < 0.72:
            for y in ys[1:-1]:   # raised bands, gilt either side
                hi, lo = tuple(int(min(255, v * 1.55)) for v in base), tuple(int(v * 0.45) for v in base)
                d.rectangle([0, y * H - H * 0.011, W, y * H + H * 0.011], fill=tuple(int(v * 1.08) for v in base))
                d.rectangle([0, y * H - H * 0.011, W, y * H - H * 0.005], fill=hi)
                d.rectangle([0, y * H + H * 0.006, W, y * H + H * 0.013], fill=lo)
                for s in (-1, 1):
                    L(y + s * 0.019 - 0.002, 0.0045, gold)
        lab = rnd.choice(labels)
        def words(k, lines):
            y0, y1 = ys[k] * H + H * 0.028, ys[k + 1] * H - H * 0.028
            if rnd.random() < 0.7:
                d.rectangle([W * 0.07, y0, W * 0.93, y1], fill=lab, outline=gold, width=S)
            for j in range(lines):
                yy = y0 + (y1 - y0) * (j + 0.9) / (lines + 0.8)
                ww = rnd.uniform(0.22, 0.36)
                x = W * (0.5 - ww)
                while x < W * (0.5 + ww):   # letters, as gilt ticks
                    b = W * rnd.uniform(0.035, 0.06)
                    d.rectangle([x, yy - H * 0.0085, x + b * 0.62, yy + H * 0.0085], fill=gold)
                    d.rectangle([x + b * 0.18, yy - H * 0.003, x + b * 0.44, yy + H * 0.0085], fill=lab)
                    x += b
        words(1, rnd.choice((2, 3)))
        if n > 4 and rnd.random() < 0.6:
            words(3, 1)
        for k in range(n):
            if k in (1, 3):
                continue
            cy, r = (ys[k] + ys[k + 1]) / 2 * H, W * 0.24
            m = (i * 7 + 1) % 4
            if m == 0:
                for q in range(8):
                    an = q * math.pi / 4
                    d.ellipse([W / 2 + math.cos(an) * r * 0.7 - S * 3, cy + math.sin(an) * r * 0.7 - S * 3, W / 2 + math.cos(an) * r * 0.7 + S * 3, cy + math.sin(an) * r * 0.7 + S * 3], fill=gold)
            elif m == 1:
                d.polygon([(W / 2, cy - r), (W / 2 + r * 0.7, cy), (W / 2, cy + r), (W / 2 - r * 0.7, cy)], outline=gold, width=S)
                d.ellipse([W / 2 - S * 4, cy - S * 4, W / 2 + S * 4, cy + S * 4], fill=gold)
            elif m == 2:
                for q in (-1, 0, 1):
                    an = math.radians(q * 32)
                    d.polygon([(W / 2, cy + r * 0.7), (W / 2 + math.sin(an - 0.16) * r, cy - math.cos(an) * r * 0.45), (W / 2 + math.sin(an) * r * 1.3, cy - math.cos(an) * r), (W / 2 + math.sin(an + 0.16) * r, cy - math.cos(an) * r * 0.45)], fill=gold)
        a = np.asarray(im.resize((w, h), Image.LANCZOS), np.float32)
        worn = noise(w, h, 9, 300 + i, 4)[..., None]
        a = a * (0.86 + 0.28 * worn)
        sheet.paste(out(a), ((i % 32) * w, (i // 32) * h))
    return sheet


# ------------------------------------------------------------ the bay at night

def club_view(w=2048, h=1024, seed=12):
    """A bay after dark: a string of lamps along its curve, towers behind, their light on the water."""
    S = 1
    W, H = w * S, h * S
    r = np.random.default_rng(seed)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    v = yy / H
    hz = 0.655     # the water's far edge
    sky = mix(rgb('#0a1228'), rgb('#1d2a4a'), np.clip(v / hz, 0, 1) ** 1.4)
    glow = np.exp(-((v - hz) / 0.13) ** 2) * (0.62 + 0.38 * np.exp(-((xx / W - 0.42) / 0.3) ** 2))
    a = mix(sky, rgb('#c08a5c'), np.clip(glow * 0.5, 0, 1))
    cl = noise(W, H, 4, seed, 6, 0.55)
    a = mix(a, rgb('#4a4e68'), np.clip((cl - 0.52) * 3, 0, 1) * np.clip(1 - np.abs(v - 0.3) * 3, 0, 1) * 0.5)
    stars = (r.random((H, W)) > 0.99965) & (v < hz * 0.7)
    a[stars] += 120
    mx, my, mr = W * 0.24, H * 0.2, H * 0.03
    d = np.hypot(xx - mx, yy - my)
    a = mix(a, rgb('#fff4d8'), np.clip((mr - d) / 1.5, 0, 1))
    a += np.exp(-(d / (H * 0.07)) ** 1.1)[..., None] * rgb('#4a4c50')
    a += np.exp(-(d / (H * 0.2)) ** 1.0)[..., None] * rgb('#20242c')
    lights = np.zeros((H, W, 3), np.float32)
    rnd = random.Random(seed)
    warm = [rgb(c) for c in ('#ffd08a', '#ffc070', '#ffe3b4', '#ffb35a', '#e8f0ff', '#bfd8ff')]
    # Three ranks of towers, each nearer, darker and brighter lit.
    for rank, (lo, hi, body, lit, bright) in enumerate(((0.045, 0.17, '#27304a', 0.18, 0.42), (0.04, 0.24, '#182036', 0.24, 0.7), (0.02, 0.15, '#0d1322', 0.32, 1.0))):
        x = -10.0
        while x < W:
            bw = rnd.uniform(14, 46) * (1 + 0.35 * rank)
            u = x / W
            town = 0.35 + 0.65 * math.exp(-((u - 0.40) / 0.2) ** 2) + 0.5 * math.exp(-((u - 0.86) / 0.1) ** 2)
            bh = rnd.uniform(lo, hi) * H * town * rnd.uniform(0.6, 1.0)
            x0, x1, y0, y1 = int(max(0, x)), int(min(W, x + bw)), int(hz * H - bh), int(hz * H) + 3
            if x1 > x0:
                a[y0:y1, x0:x1] = rgb(body) * rnd.uniform(0.8, 1.2)
                if rnd.random() < 0.25:
                    a[int(y0 - bh * 0.12):y0, x0 + int(bw * 0.42):x0 + int(bw * 0.42) + 3] = rgb(body)
                    lights[max(0, int(y0 - bh * 0.13)), min(W - 1, x0 + int(bw * 0.43))] += rgb('#ff5038') * 2
                step, p = 5, 0.55 * lit + 0.45 * lit * rnd.random()
                c = rnd.choice(warm)
                for yy_ in range(y0 + 4, y1 - 4, step):
                    whole = rnd.random() < 0.06
                    for xx_ in range(x0 + 2, x1 - 3, 4):
                        if whole or rnd.random() < p:
                            lights[yy_:yy_ + 2, xx_:xx_ + 2] += c * bright * rnd.uniform(0.35, 1.0)
            x += bw * rnd.uniform(0.75, 1.15)
    # The water: dark, with the sky's glow and every light drawn out down it.
    wt = v > hz
    ripple = noise(W, H, 22, 77, 3, 0.7, 14)
    t = np.clip((v - hz) / (1 - hz), 0, 1)
    water = mix(rgb('#46485a'), rgb('#070c18'), t ** 0.45)
    a[wt] = water[wt]
    # The promenade: lamps along the curve of the bay, sweeping round and toward us.
    lamp = []
    for i in range(150):
        s = i / 149
        ang = math.pi * (1.02 - 1.13 * s)
        px = 0.52 + 0.56 * math.cos(ang) * (1 + 0.1 * s)
        py = hz + 0.012 + 0.235 * (1 - math.sin(max(0, ang))) ** 1.25 * (1 if s > 0.5 else 0.5)
        lamp.append((px * W, py * H, 1 + 2.4 * (py - hz) / 0.24))
    road = Image.new('L', (W, H), 0)
    dr = ImageDraw.Draw(road)
    for (x0, y0, s0), (x1, y1, s1) in zip(lamp, lamp[1:]):
        dr.line([(x0, y0 + 4 * s0), (x1, y1 + 4 * s1)], fill=255, width=int(5 * s0))
    k = np.asarray(road.filter(ImageFilter.GaussianBlur(1.2)), np.float32) / 255
    a = mix(a, rgb('#241c18'), k * 0.9)
    dots = Image.new('RGB', (W, H))
    dr = ImageDraw.Draw(dots)
    for x, y, s in lamp:
        q = 1.15 * s
        dr.ellipse([x - q, y - q, x + q, y + q], fill='#fff0cc')
    lights += np.asarray(dots, np.float32)
    # Light on the water: the lights above it, smeared downward and broken by ripples.
    src = Image.fromarray(np.clip(lights, 0, 255).astype(np.uint8))
    top = np.asarray(src, np.float32)
    refl = np.zeros_like(top)
    H0 = int(hz * H)
    band = top[:H0].sum(0) / 255.0
    band = np.asarray(Image.fromarray(np.clip(band * 10, 0, 255).astype(np.uint8)[None]).resize((W, 1)), np.float32)[0]
    for x, y, s in lamp[::2]:
        x0 = int(np.clip(x, 0, W - 1))
        band_y = int(y)
        ln = int(60 * s)
        for j in range(ln):
            yb = band_y + 8 + j
            if yb < H and 2 <= x0 < W - 2:
                refl[yb, x0 - 1:x0 + 2] += rgb('#ffc878') * 0.5 * (1 - j / ln)
    fall = np.exp(-np.clip(v - hz, 0, 1) * 9)[..., None]
    refl += band[None] * fall * 0.9 * wt[..., None]
    refl *= (0.35 + 1.3 * np.clip((ripple - 0.42) * 4, 0, 1))[..., None]
    a += refl * wt[..., None] * 0.55
    moon = np.exp(-((xx - mx) / (W * (0.012 + 0.05 * t))) ** 2) * np.clip(0.25 + (v - hz) * 6, 0, 1) * np.clip((ripple - 0.48) * 5, 0, 1) * (1 - 0.6 * t)
    a += moon[..., None] * rgb('#9fb0c8') * 0.8
    a += lights
    b = Image.fromarray(np.clip(lights, 0, 255).astype(np.uint8))
    for rad, k in ((3, 0.9), (10, 0.75), (34, 0.6)):
        a += np.asarray(b.filter(ImageFilter.GaussianBlur(rad)), np.float32) * k
    return out(a)


MADE = {'club-art': club_art, 'club-books': club_books, 'club-view': club_view}

if __name__ == '__main__':
    os.makedirs(sys.argv[1], exist_ok=True)
    for name in sys.argv[2:] or MADE:
        im = MADE[name]()
        f = os.path.join(sys.argv[1], name + '.webp')
        im.save(f, 'WEBP', quality=86, method=6)
        print(name, im.size, os.path.getsize(f) // 1024, 'KB')
