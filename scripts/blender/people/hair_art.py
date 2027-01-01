"""The sheet that every regular's hair is cut from: seven locks side by side, roots at the top, and lashes in the eighth column
(roots on the left; the upper lid's in the top half, the lower lid's below). Grey only, since the game dyes them: red says how
bright a strand is, green is a number of its own, blue which way it faces across the lock (half is straight ahead). Where there is hair at all is a picture of
its own on the right, because a browser may spoil the colours under what is see-through.   python hair_art.py OUT.webp

`python hair_art.py --curls OUT.webp` draws the second sheet, for curly hair: four columns of eight tufts of tight coils, of which the
upper two are close, for the inside of a head of hair."""
import math
import os
import random
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import skia                                                                 # noqa: E402

W, H, N = 1024, 1024, 8
# How many clumps a lock falls into and how many strands each has, a strand's width in dots, how far the shortest clump reaches,
# how close a clump draws together at its tip, and where the hair behind (which fills the holes) ends.
KINDS = [
    dict(clumps=8, n=13, w=2.5, short=0.88, close=0.80, fill=0.84),         # 0 a full lock
    dict(clumps=10, n=10, w=2.4, short=0.84, close=0.74, fill=0.80),        # 1 another
    dict(clumps=6, n=17, w=2.6, short=0.86, close=0.84, fill=0.82),         # 2 one in fewer, thicker clumps
    dict(clumps=13, n=8, w=2.2, short=0.945, close=0.50, fill=0.90),        # 3 cut straight: a fringe
    dict(clumps=9, n=11, w=2.5, short=0.70, close=0.86, fill=0.66),         # 4 cut in steps
    dict(clumps=5, n=9, w=2.1, short=0.78, close=0.70, fill=0),             # 5 a thin lock
    dict(clumps=7, n=2, w=1.9, short=0.66, close=0.55, fill=0),             # 6 stray hairs
]


def lock(cv, x0, k, rnd):
    """Hair keeps together at every size: strands in clumps, clumps in a lock. Each clump is round, so its middle lies to the
    front and is the brightest, and each has a tone, a number and a tip of its own."""
    w = W / N
    mid, half = x0 + w / 2, w * 0.455
    m = k['clumps']
    clumps = []
    for i in range(m):
        u = ((i + 0.5 + rnd.uniform(-0.3, 0.3)) / m * 2 - 1) * 0.93
        clumps.append(dict(u=u, wide=rnd.uniform(0.85, 1.55) / m, deep=rnd.random(), tone=rnd.gauss(0, 0.075), num=rnd.random(), end=rnd.uniform(k['short'], 1.0),
                           f=rnd.uniform(0, 6.3), g=rnd.uniform(1.2, 2.6), sway=rnd.uniform(1.0, 4.5), begin=rnd.random() * 0.045, tip=u * 0.94 + rnd.uniform(-0.5, 0.5) / m))
    clumps[rnd.randrange(m)]['end'] = 0.995
    clumps.sort(key=lambda c: c['deep'])
    way = lambda c, t: c['sway'] * math.sin(c['f'] + t * c['g'] * 2.4) * t ** 0.5
    inside = lambda x: min(x0 + w - 2.5, max(x0 + 2.5, x))
    if k['fill']:                                                           # the hair behind: no holes in the body of a lock
        for c in clumps:
            q = skia.Path()
            side = [(1, [t / 12 for t in range(13)]), (-1, [1 - t / 12 for t in range(13)])]
            top, end, r = 0.012 + 0.045 * rnd.random(), c['end'] * k['fill'], half * c['wide'] * 1.5
            pts = [(inside(mid + half * c['u'] + way(c, t) + s * r * (1 - 0.75 * max(0.0, (t - 0.7) / 0.3)) * min(1, 0.3 + t * 6)), (top + t * (end - top)) * H) for s, ts in side for t in ts]
            q.moveTo(*pts[0]); [q.lineTo(*p) for p in pts[1:]]; q.close()
            cv.drawPath(q, skia.Paint(Color=skia.Color(52, 128, 128), AntiAlias=True))
    for c in clumps:
        strands = sorted((rnd.triangular(-1, 1, 0) * 1.05 for _ in range(k['n'])), key=lambda s: -abs(s) + rnd.uniform(-0.35, 0.35))
        for s in strands:
            high = 0.20 + 0.45 * c['deep'] + 0.33 * (1 - min(1.0, abs(s)) ** 2) + rnd.uniform(-0.03, 0.03)
            lum, face = 0.16 + 0.56 * high + c['tone'] + rnd.uniform(-0.075, 0.085), 0.5 + 0.40 * max(-1, min(1, s)) + rnd.uniform(-0.09, 0.09)
            num = 0.72 * c['num'] + 0.28 * rnd.random()
            end, begin = c['end'] * (1 - abs(rnd.gauss(0, 0.022))), c['begin'] + rnd.random() ** 1.6 * 0.085
            f, g, am = rnd.uniform(0, 6.3), rnd.uniform(1.5, 4), rnd.uniform(0.4, 1.5) * (1 if k['fill'] else 2.4)
            M, pts = 26, []
            for i in range(M + 1):
                t = i / M
                shut = k['close'] * t ** 2.4
                x = mid + half * (c['u'] * (1 - t * t) + c['tip'] * t * t) + half * c['wide'] * s * (1 - shut) * (0.55 + 0.45 * min(1, t * 5)) + way(c, t) + am * math.sin(f + t * g * 2.2) * t ** 0.5
                pts.append((inside(x), (begin + t * (end - begin)) * H))
            for i in range(M):                                              # a strand is thin at its root and thins again toward its tip
                t = (i + 0.5) / M
                wd = k['w'] * (1.0 if t < 0.66 else 1.0 - 0.68 * (t - 0.66) / 0.34) * min(1.0, 0.55 + t * 5)
                l = lum * (0.95 + 0.10 * math.sin(f + t * 4))
                pt = skia.Paint(Color=skia.Color(*(int(255 * min(1, max(0, z))) for z in (l, num, face))), AntiAlias=True,
                                Style=skia.Paint.kStroke_Style, StrokeWidth=wd, StrokeCap=skia.Paint.kButt_Cap if i < M - 1 else skia.Paint.kRound_Cap)
                cv.drawLine(*pts[i], pts[i + 1][0], pts[i + 1][1] + 0.6, pt)


def lashes(cv, x0, rnd):
    """Fringes of the two lids: fine at the tips, in little clumps, longest towards the outer corner."""
    w = W / N; a, L = x0 + w * 0.03, w * 0.94
    for top, n, thick, long in ((0.012 * H, 96, 3.3, 1.0), (0.512 * H, 38, 1.9, 0.92)):
        for i in range(n):
            u = (i + rnd.uniform(0.15, 0.85)) / n; clump = (math.floor(u * n / 3.2) + 0.5) * 3.2 / n; y = top + 0.476 * H * u; l = L * long * rnd.uniform(0.70, 1.0) * (0.55 + 0.45 * math.sin(math.pi * min(1, 0.12 + u * 0.95)) ** 0.6)
            to = top + 0.476 * H * (u + (clump - u) * 0.55) + (u - 0.35) * 26 + rnd.gauss(0, 5); lum = rnd.uniform(0.25, 0.6); M = 14
            for j in range(M):
                s, e = j / M, (j + 1) / M; f = lambda q: (a + l * q, y + (to - y) * q ** 1.5)
                cv.drawLine(*f(s), *f(e + 0.02), skia.Paint(Color=skia.Color(int(255 * lum), int(255 * rnd.random()), 200), AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=max(0.9, thick * (1 - s) ** 0.8), StrokeCap=skia.Paint.kButt_Cap))


def strand(cv, pts, wide, tones, num):
    """One hair through `pts`, each piece with a brightness and a side of its own."""
    for (a, b, (l, face)) in zip(pts, pts[1:], tones):
        cv.drawLine(*a, *b, skia.Paint(Color=skia.Color(*(int(255 * min(1, max(0, z))) for z in (l, num, face))), AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=wide, StrokeCap=skia.Paint.kRound_Cap))


def tuft(cv, x0, y0, rnd, close, w=W / N):
    """A handful of tight coils, seen from all sides. What lies deep is dark."""
    mid = (x0 + w / 2, y0 + w / 2); q = skia.Path(); r = w * (0.43 if close else 0.27); f = rnd.uniform(0, 6)
    for i in range(24): a = 6.283 * i / 24; k = r * (1 + 0.10 * math.sin(3 * a + f) + rnd.uniform(-0.06, 0.06)); (q.lineTo if i else q.moveTo)(mid[0] + math.cos(a) * k, mid[1] + math.sin(a) * k)
    q.close(); cv.drawPath(q, skia.Paint(Color=skia.Color(44, 128, 128), AntiAlias=True)); n = 46 if close else 26
    for i in range(n):
        deep = (i + rnd.random()) / n; R = rnd.uniform(0.065, 0.125) * w; a = rnd.uniform(0, 6.283); far = (w * 0.47 - R * (0.9 if close else 1.5)) * rnd.random() ** 0.55; c = (mid[0] + math.cos(a) * far, mid[1] + math.sin(a) * far); th = rnd.uniform(0, 6.283); flat = rnd.uniform(0.42, 0.95); turns = rnd.uniform(1.0, 2.1); f0 = rnd.uniform(0, 6.283); M = int(16 * turns); num = rnd.random(); tone = rnd.gauss(0, 0.05)
        for k in range(6):
            s = (k - 2.5) / 2.5; rr = R * (1 + 0.17 * s + rnd.uniform(-0.03, 0.03)); pts, tones = [], []
            for j in range(M + 1):
                t = j / M; f = f0 + 6.283 * turns * t; x, y = rr * math.cos(f) * (1 - 0.35 * t), rr * flat * math.sin(f) * (1 - 0.35 * t) + (t - 0.5) * R * 1.5; pts.append((c[0] + x * math.cos(th) - y * math.sin(th), c[1] + x * math.sin(th) + y * math.cos(th)))
                front = 0.5 + 0.5 * math.sin(f); tones.append((0.10 + 0.34 * deep + 0.34 * front * (1 - 0.5 * abs(s)) + tone, 0.5 + 0.36 * math.cos(f + th)))
            strand(cv, pts, 2.0 - 0.3 * abs(s), tones, 0.7 * num + 0.3 * rnd.random())


def locks_and_lashes(cv, rnd):
    for i, k in enumerate(KINDS):
        cv.save()
        cv.clipRect(skia.Rect.MakeXYWH(i * W / N + 1, 0, W / N - 2, H))
        lock(cv, i * W / N, k, rnd)
        cv.restore()
    lashes(cv, 7 * W / N, rnd)


def coils(cv, rnd):
    c = W // N
    for i in range(N // 2):
        for j in range(8): tuft(cv, i * c, j * c, rnd, j < 2)


def sheet(what=locks_and_lashes, seed=11):
    s = skia.Surface(W, H)
    cv = s.getCanvas()
    cv.clear(skia.Color4f(0, 0, 0, 0))
    what(cv, random.Random(seed))
    a = s.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType).astype('f4') / 255
    al = a[..., 3:4]
    rgb = np.where(al > 0, a[..., :3] / np.maximum(al, 1e-3), 0)            # unpremultiplied
    rgb = np.clip(rgb, 0, 1)
    # colour runs on under what is see-through, so that no edge shows when it is drawn small (and where a strand only brushes
    # a dot its colour cannot be told from eight bits: that is filled in from the strand itself, or edges would glitter)
    wt = np.where(al > 0.6, al, 0)
    fill = rgb * wt
    out, got = np.where(wt > 0, rgb, 0), (wt > 0).astype('f4')
    for r in (1, 2, 4, 8, 16, 32):
        def blur(z):
            z = (np.roll(z, r, 0) + z + np.roll(z, -r, 0)) / 3
            return (np.roll(z, r, 1) + z + np.roll(z, -r, 1)) / 3
        fill, wt = blur(fill), blur(wt)
        new = np.where(wt > 1e-4, fill / np.maximum(wt, 1e-4), 0)
        m = (got < 0.5) & (wt > 1e-4)
        out = np.where(m, new, out)
        got = np.maximum(got, m.astype('f4'))
    return np.concatenate([out, al], -1)


if __name__ == '__main__':
    from PIL import Image
    curly = sys.argv[1] == '--curls'; to = sys.argv[-1]; a = sheet(coils, 5) if curly else sheet()
    if curly: a = a[:, :W // 2].reshape(H // 2, 2, W // 4, 2, 4).mean((1, 3))           # half of it is empty, and it is seen smaller: half as large is fine enough
    im = Image.fromarray((np.concatenate([a[..., :3], np.repeat(a[..., 3:], 3, 2)], 1) * 255 + 0.5).astype('u1'))
    im.save(to, quality=84, method=6)
    print(to, im.size, os.path.getsize(to) // 1024, 'KB')
