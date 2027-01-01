"""The sheet that every regular's hair is cut from: seven locks side by side, roots at the top, and lashes in the eighth column
(roots on the left; the upper lid's in the top half, the lower lid's below). Grey only, since the game dyes them: red says how
bright a strand is, green is a number of its own, blue how far to the front it lies. Where there is hair at all is a picture of
its own on the right, because a browser may spoil the colours under what is see-through.   python hair_art.py OUT.webp"""
import math
import os
import random
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import skia                                                                 # noqa: E402

W, H, N = 1024, 1024, 8
# strands, their width in dots, tips (how many points the lock ends in, how far apart these are, how long the shortest is)
KINDS = [
    dict(n=92, w=2.7, points=3, short=0.90, close=0.72, fill=1),            # 0 a full lock
    dict(n=88, w=2.6, points=4, short=0.86, close=0.66, fill=1),            # 1 another
    dict(n=84, w=2.8, points=2, short=0.88, close=0.78, fill=1),            # 2 one that ends in two points
    dict(n=96, w=2.6, points=7, short=0.955, close=0.40, fill=1),           # 3 cut straight: a fringe
    dict(n=86, w=2.7, points=3, short=0.70, close=0.90, fill=1),            # 4 cut in steps
    dict(n=46, w=2.3, points=3, short=0.80, close=0.60, fill=0),            # 5 a thin lock
    dict(n=17, w=2.0, points=2, short=0.70, close=0.55, fill=0),            # 6 stray hairs
]


def lock(cv, x0, k, rnd):
    w = W / N
    mid = x0 + w / 2
    half = w * 0.445
    tips = [mid + half * (((i + 0.5) / k['points']) * 2 - 1) * 0.92 + rnd.uniform(-3, 3) for i in range(k['points'])]
    ends = [rnd.uniform(k['short'], 1.0) for _ in tips]
    ends[rnd.randrange(len(ends))] = 0.992
    strands = []
    for i in range(k['n']):
        u = (i + 0.5) / k['n'] * 2 - 1
        u += rnd.uniform(-0.05, 0.05)
        depth = rnd.random()
        strands.append((depth, u))
    strands.sort()
    if k['fill']:                                                           # the hair behind: no holes in the body of a lock
        for t, u in enumerate(tips):
            q = skia.Path()
            a = u - w * 0.5 / k['points'] - 3
            b = u + w * 0.5 / k['points'] + 3
            top = 0.022
            e = ends[t] * 0.93
            soft = half * 0.80                                              # its sides are single hairs
            q.moveTo(max(mid - soft, a), top * H)
            q.lineTo(min(mid + soft, b), top * H)
            q.cubicTo(min(mid + soft, b), H * e * 0.6, u + 10, H * e * 0.85, u + 2, H * e)
            q.lineTo(u - 2, H * e)
            q.cubicTo(u - 10, H * e * 0.85, max(mid - soft, a), H * e * 0.6, max(mid - soft, a), top * H)
            q.close()
            cv.drawPath(q, skia.Paint(Color=skia.Color(70, 128, 10), AntiAlias=True))
    for depth, u in strands:
        x = mid + half * max(-1, min(1, u))
        j = min(range(len(tips)), key=lambda i: abs(tips[i] - x))
        end = ends[j] * rnd.uniform(0.965, 1.0) if k['points'] > 1 else rnd.uniform(k['short'], 1.0)
        end -= 0.09 * abs(x - tips[j]) / w * (1 if k['points'] < 7 else 0.15)
        f, g, am = rnd.uniform(0, 6.3), rnd.uniform(1.5, 4), rnd.uniform(0.6, 2.4) * (1 if k['fill'] else 2.6)
        q = skia.Path()
        M = 26
        begin = rnd.random() ** 2 * (0.045 + 0.05 * abs(u)) if k['fill'] else 0
        pts = []
        for i in range(M + 1):
            t = i / M
            c = k['close'] * t ** 2.6
            xx = x * (1 - c) + tips[j] * c + am * math.sin(f + t * g * 2.2) * t ** 0.5
            pts.append((min(x0 + w - 2.5, max(x0 + 2.5, xx)), (begin + t * (end - begin)) * H))
        lum = 0.36 + 0.40 * depth + rnd.uniform(-0.10, 0.12)
        num = rnd.random()
        for i in range(M):                                                  # a strand thins toward its tip
            t = (i + 0.5) / M
            wd = k['w'] * (1.0 if t < 0.72 else 1.0 - 0.62 * (t - 0.72) / 0.28)
            l = lum * (0.96 + 0.08 * math.sin(f + t * 5))
            pt = skia.Paint(Color=skia.Color(*(int(255 * min(1, max(0, c))) for c in (l, num, 0.15 + 0.85 * depth))), AntiAlias=True,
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


def sheet():
    s = skia.Surface(W, H)
    cv = s.getCanvas()
    cv.clear(skia.Color4f(0, 0, 0, 0))
    rnd = random.Random(11)
    for i, k in enumerate(KINDS):
        cv.save()
        cv.clipRect(skia.Rect.MakeXYWH(i * W / N + 1, 0, W / N - 2, H))
        lock(cv, i * W / N, k, rnd)
        cv.restore()
    lashes(cv, 7 * W / N, rnd)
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
    a = sheet(); im = Image.fromarray((np.concatenate([a[..., :3], np.repeat(a[..., 3:], 3, 2)], 1) * 255 + 0.5).astype('u1'))
    im.save(sys.argv[1], quality=84, method=6)
    print(sys.argv[1], im.size, os.path.getsize(sys.argv[1]) // 1024, 'KB')
