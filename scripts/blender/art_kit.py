"""A pen for the rooms' painted ornament (haveli_art.py and the others): flowers, leaves, scrolls and borders drawn
as smooth curves with skia (`pip install skia-python`). Pictures have a height that runs down, angles run clockwise
from the right, and sizes are in the picture's own pixels.
"""
import math
import os
import random

import numpy as np
import skia
from PIL import Image, ImageFilter

TAU = 2 * math.pi
HERE = os.path.dirname(os.path.abspath(__file__))
FONTS = os.environ.get('ROOM_FONTS', os.path.join(HERE, 'fonts'))     # NAME.ttf (letters.py cuts them down to the letters used)


def argb(c, a=1.0):
    """'#rrggbb' or an (r, g, b) in 0..1 as a skia colour."""
    if isinstance(c, str):
        c = c.lstrip('#')
        c = tuple(int(c[i:i + 2], 16) / 255 for i in (0, 2, 4))
    return skia.Color4f(c[0], c[1], c[2], a)


def tone(c, k, sat=1.0):
    """A colour made lighter (k above 1) or darker, keeping its hue."""
    c = c.lstrip('#')
    v = [int(c[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    g = sum(v) / 3
    v = [g + (q - g) * sat for q in v]
    v = [1 - (1 - q) / k if k > 1 else q * k for q in v]
    return '#%02x%02x%02x' % tuple(int(255 * min(1, max(0, q)) + 0.5) for q in v)


def blend(a, b, t):
    p, q = ([int(c.lstrip('#')[i:i + 2], 16) for i in (0, 2, 4)] for c in (a, b))
    return '#%02x%02x%02x' % tuple(round(u + (v - u) * t) for u, v in zip(p, q))


def spline(pts, closed=False, k=0.5):
    """A smooth path through points."""
    p = skia.Path()
    n = len(pts)
    p.moveTo(*pts[0])
    for i in range(n if closed else n - 1):
        a, b, c, d = (pts[(i + j) % n] if closed else pts[min(max(i + j, 0), n - 1)] for j in (-1, 0, 1, 2))
        t = k / 3 * 1.0
        p.cubicTo(b[0] + (c[0] - a[0]) * t, b[1] + (c[1] - a[1]) * t, c[0] - (d[0] - b[0]) * t, c[1] - (d[1] - b[1]) * t, c[0], c[1])
    if closed:
        p.close()
    return p


def poly(pts, closed=True):
    p = skia.Path()
    p.moveTo(*pts[0])
    for q in pts[1:]:
        p.lineTo(*q)
    if closed:
        p.close()
    return p


def grown(path, d):
    """A closed shape made `d` bigger all round."""
    ring = skia.Path()
    skia.Paint(Style=skia.Paint.kStroke_Style, StrokeWidth=2 * d, StrokeJoin=skia.Paint.kRound_Join).getFillPath(path, ring)
    return skia.Op(path, ring, skia.PathOp.kUnion_PathOp)


def walk(path, n):
    """n + 1 even points along a path with the way it runs there: (x, y, angle, share of the way)."""
    m = skia.PathMeasure(path, False)
    ln = m.getLength()
    out = []
    for i in range(n + 1):
        pos, tan = m.getPosTan(ln * i / n)
        out.append((pos.x(), pos.y(), math.atan2(tan.y(), tan.x()), i / n))
    return out


_faces = {}


def _face(name):
    if name not in _faces:
        _faces[name] = skia.Typeface.MakeFromFile(os.path.join(FONTS, name + '.ttf'))
    return _faces[name]


def letters(text, font, size, x=0.0, y=0.0, down=False, gap=0.0, mid=True):
    """Writing as one shape. Across: it stands on the line `y`, its middle at `x` (its start without `mid`). `down`: one
    letter under the other from `y`, each middle at `x`. `gap` is the space between two, in letters. `font` may name
    several: each letter comes from the first that has it."""
    set_ = []
    for c in text:
        f = next((skia.Font(_face(n), size) for n in font.split() if c in ' \u3000' or _face(n).unicharToGlyph(ord(c))), None)
        assert f, f'{font} has no {c} ({text})'
        g = f.unicharToGlyph(ord(c))
        set_.append((f.getPath(g) or skia.Path(), f.getWidths([g])[0]))
    out = skia.Path()
    at = x - ((sum(w for _, w in set_) + gap * size * (len(set_) - 1)) / 2 if mid and not down else 0)
    for i, (q, w) in enumerate(set_):
        q = skia.Path(q)
        if down:
            q.offset(x - w / 2, y + size * 0.87 + i * size * (1 + gap))
        else:
            q.offset(at, y)
            at += w + gap * size
        out.addPath(q)
    return out


class Pen:
    """A picture `w` by `h` with nothing on it, or with a ground of `bg`. Drawn `ss` times finer, then brought down."""

    def __init__(self, w, h, bg=None, ss=2):
        self.w, self.h, self.ss = w, h, ss
        self.surface = skia.Surface(round(w * ss), round(h * ss))
        self.c = self.surface.getCanvas()
        self.c.clear(argb(bg) if bg else skia.ColorTRANSPARENT)
        self.c.scale(ss, ss)

    # ------------------------------------------------------------ placing

    def at(self, x=0.0, y=0.0, a=0.0, k=1.0, flip=False):
        return _At(self.c, x, y, a, k, flip)

    def clip(self, path):
        return _Clip(self.c, path)

    # ------------------------------------------------------------ marks

    def fill(self, path, color, a=1.0, grad=None, blur=0.0):
        """`grad` is ('lin' or 'rad', points, colours[, stops]) in the picture's own places."""
        p = skia.Paint(AntiAlias=True, Color4f=argb(color, a))
        if grad:
            kind, pts, cols = grad[:3]
            stops = list(grad[3]) if len(grad) > 3 else None
            cols = [argb(c, a).toColor() if not isinstance(c, tuple) else argb(c[0], c[1] * a).toColor() for c in cols]
            if kind == 'lin':
                p.setShader(skia.GradientShader.MakeLinear([skia.Point(*q) for q in pts], cols, stops))
            else:
                p.setShader(skia.GradientShader.MakeRadial(skia.Point(*pts[0]), pts[1], cols, stops))
        if blur:
            p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, blur))
        self.c.drawPath(path, p)

    def line(self, path, w, color, a=1.0, cap='round', dash=None, blur=0.0):
        p = skia.Paint(AntiAlias=True, Color4f=argb(color, a), Style=skia.Paint.kStroke_Style, StrokeWidth=w,
                       StrokeCap=dict(round=skia.Paint.kRound_Cap, butt=skia.Paint.kButt_Cap, square=skia.Paint.kSquare_Cap)[cap], StrokeJoin=skia.Paint.kRound_Join)
        if dash:
            p.setPathEffect(skia.DashPathEffect.Make(list(dash), 0))
        if blur:
            p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, blur))
        self.c.drawPath(path, p)

    def dot(self, x, y, r, color, a=1.0, grad=None, blur=0.0):
        self.fill(skia.Path().addCircle(x, y, r), color, a, grad, blur)

    def rect(self, x0, y0, x1, y1, color, a=1.0, grad=None, r=0.0, blur=0.0):
        p = skia.Path()
        if r:
            p.addRRect(skia.RRect.MakeRectXY(skia.Rect(x0, y0, x1, y1), r, r))
        else:
            p.addRect(skia.Rect(x0, y0, x1, y1))
        self.fill(p, color, a, grad, blur)

    def band(self, shape, d, wide, color, bed=None):
        """A line `wide` across that runs `d` outside a closed shape. Draw the outermost first; what lies nearer to
        the shape is wiped clear for the next (or filled with `bed`)."""
        self.line(shape, 2 * (d + wide / 2), color)
        inner = 2 * (d - wide / 2)
        if inner > 0:
            q = skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=inner, StrokeJoin=skia.Paint.kRound_Join, BlendMode=skia.BlendMode.kClear)
            self.c.drawPath(shape, q)
            if bed:
                self.line(shape, inner, bed)

    def wipe(self, shape):
        self.c.drawPath(shape, skia.Paint(AntiAlias=True, BlendMode=skia.BlendMode.kClear))

    def swell(self, path, w0, w1, color, a=1.0, n=40, mid=None):
        """A line that swells or thins along its way: from w0 to w1, by way of `mid`."""
        P = walk(path, n)
        L, R = [], []
        for x, y, t, s in P:
            w = w0 + (w1 - w0) * s if mid is None else (w0 + (mid - w0) * s * 2 if s < 0.5 else mid + (w1 - mid) * (s * 2 - 1))
            nx, ny = -math.sin(t) * w / 2, math.cos(t) * w / 2
            L.append((x + nx, y + ny))
            R.append((x - nx, y - ny))
        self.fill(poly(L + R[::-1]), color, a)
        self.dot(*L[0], 0, color)
        self.dot(P[0][0], P[0][1], w0 / 2, color, a)
        self.dot(P[-1][0], P[-1][1], w1 / 2, color, a)

    # ------------------------------------------------------------ leaves and flowers

    def leaf(self, x, y, a, L, W, color, bend=0.25, edge=None, vein=True, ew=0.0):
        """A pointed leaf that curls to one side, lighter on the half that takes the light."""
        with self.at(x, y, a):
            b = bend * L
            tip = (L, b)
            up = skia.Path().moveTo(0, 0).cubicTo(L * 0.22, -W * 0.72, L * 0.62, -W * 0.52 + b * 0.35, *tip)
            up.cubicTo(L * 0.66, b * 0.62, L * 0.34, b * 0.16, 0, 0)
            lo = skia.Path().moveTo(0, 0).cubicTo(L * 0.34, b * 0.16, L * 0.66, b * 0.62, *tip)
            lo.cubicTo(L * 0.56, W * 0.62 + b * 0.55, L * 0.2, W * 0.6, 0, 0)
            self.fill(up, tone(color, 1.22))
            self.fill(lo, tone(color, 0.86))
            if vein:
                self.line(skia.Path().moveTo(L * 0.04, 0).cubicTo(L * 0.34, b * 0.16, L * 0.66, b * 0.62, L * 0.94, b * 0.93), max(0.5, W * 0.05), edge or tone(color, 0.6))
            if edge:
                whole = skia.Path().moveTo(0, 0).cubicTo(L * 0.22, -W * 0.72, L * 0.62, -W * 0.52 + b * 0.35, *tip).cubicTo(L * 0.56, W * 0.62 + b * 0.55, L * 0.2, W * 0.6, 0, 0)
                self.line(whole, ew or max(0.6, W * 0.06), edge)

    def saz(self, x, y, a, L, W, color, edge, teeth=5, side=1):
        """The long feathered leaf of the carpets and tiles, toothed along its back."""
        with self.at(x, y, a, 1.0, side < 0):
            P = [(0, 0)]
            spine = lambda t: (L * t, -W * 0.9 * math.sin(math.pi * t * 0.92) * (0.55 + 0.45 * t))
            for i in range(1, teeth + 1):
                t = i / teeth
                px, py = spine(t - 0.42 / teeth)
                P += [(px - L * 0.01, py - W * 0.2), spine(t)]
            back = poly(P, False)
            path = skia.Path(back)
            tip = P[-1]
            path.cubicTo(L * 0.7, W * 0.42, L * 0.3, W * 0.4, 0, 0)
            path.close()
            self.fill(path, color, 1, ('lin', [(0, 0), (L, 0)], [tone(color, 0.8), tone(color, 1.25)]))
            self.line(skia.Path().moveTo(0, 0).cubicTo(L * 0.3, W * 0.02, L * 0.7, -W * 0.1, *tip), max(0.6, W * 0.06), edge)
            self.line(path, max(0.6, W * 0.05), edge)

    def petal(self, x, y, a, r0, r1, W, color, edge=None, tip=0.5, notch=0.0, light=1.35, dark=0.72, ew=None):
        """A petal from r0 to r1 out along `a`; `tip` moves its widest place, `notch` cuts its end like a cherry's."""
        with self.at(x, y, a):
            L = r1 - r0
            m = r0 + L * tip
            p = skia.Path().moveTo(r0, 0)
            p.cubicTo(r0 + L * 0.1, -W * 0.42, m - L * 0.12, -W * 0.5, m, -W * 0.5)
            if notch:
                p.cubicTo(m + L * 0.3, -W * 0.5, r1 + L * 0.02, -W * 0.3, r1, -W * 0.12)
                p.lineTo(r1 - L * notch, 0)
                p.lineTo(r1, W * 0.12)
                p.cubicTo(r1 + L * 0.02, W * 0.3, m + L * 0.3, W * 0.5, m, W * 0.5)
            else:
                p.cubicTo(m + L * 0.24, -W * 0.5, r1 - L * 0.08, -W * 0.16, r1, 0)
                p.cubicTo(r1 - L * 0.08, W * 0.16, m + L * 0.24, W * 0.5, m, W * 0.5)
            p.cubicTo(m - L * 0.12, W * 0.5, r0 + L * 0.1, W * 0.42, r0, 0)
            p.close()
            self.fill(p, color, 1, ('lin', [(r0, 0), (r1, 0)], [tone(color, dark), tone(color, light)]))
            if edge:
                self.line(p, ew or max(0.6, W * 0.055), edge)

    def rosette(self, x, y, r, color, edge, n=8, heart='#d9b25c', notch=0.12, rings=2, a0=0.0, inner=None):
        """A flower seen from the front."""
        for q in range(rings):
            k = 1 - 0.36 * q
            col = color if q == 0 else (inner or tone(color, 1.3))
            for i in range(n):
                self.petal(x, y, a0 + TAU * (i + 0.5 * q) / n, r * 0.12, r * k, r * k * 2.1 * math.sin(math.pi / n), col, edge, 0.6, notch if q == 0 else 0.0)
        self.dot(x, y, r * 0.24, tone(heart, 0.75))
        self.dot(x, y, r * 0.19, heart)
        for i in range(8):
            self.dot(x + r * 0.11 * math.cos(TAU * i / 8), y + r * 0.11 * math.sin(TAU * i / 8), r * 0.028, tone(heart, 0.6))

    def lotus(self, x, y, r, a, color, edge, calyx='#5d7f4a', full=1.0):
        """A lotus from the side, opening toward `a`."""
        for k, w, l in ((-1.32, .30, .74), (1.32, .30, .74), (-1.0, .34, .88), (1.0, .34, .88), (-.68, .36, .97), (.68, .36, .97), (-.35, .38, 1.03), (.35, .38, 1.03), (0, .40, 1.08)):
            self.petal(x, y, a + k * full, 0, r * l, r * w, color, edge, 0.58, 0, 1.5, 0.92)
        for k, w, l in ((-.5, .24, .66), (.5, .24, .66), (0, .28, .74)):
            self.petal(x, y, a + k * full, 0, r * l, r * w, tone(color, 1.35), edge, 0.55, 0, 1.6, 0.9)
        for k in (-0.75, 0.0, 0.75):
            self.petal(x, y, a + k * full * 1.4, -r * 0.05, r * 0.34, r * 0.2, calyx, edge, 0.5)

    def bud(self, x, y, r, a, color, edge, calyx='#5d7f4a'):
        for k in (-.3, .3, 0):
            self.petal(x, y, a + k, 0, r * (1.0 if k == 0 else .9), r * .46, color, edge, .5)
        for k in (-.42, .42):
            self.petal(x, y, a + k, -r * .06, r * .5, r * .24, calyx, edge, .5)

    def poppy(self, x, y, r, a, color, edge, heart='#2c2118'):
        """Four broad ruffled petals, half turned to you."""
        with self.at(x, y, a + math.pi / 2):
            def ruffled(cx, cy, w, h, sway, dark):
                P = []
                for i in range(33):
                    t = i / 32
                    ang = math.pi + math.pi * t
                    rr = 1 + 0.045 * math.sin(t * math.pi * 9 + sway) * math.sin(math.pi * t)
                    P.append((cx + math.cos(ang) * w * rr, cy + math.sin(ang) * h * rr))
                P += [(cx + w * 0.3, cy + h * 0.42), (cx, cy + h * 0.56), (cx - w * 0.3, cy + h * 0.42)]
                p = spline(P, True)
                self.fill(p, color, 1, ('lin', [(0, cy + h * 0.5), (0, cy - h)], [tone(color, dark * 0.66), tone(color, 1.3 * dark)]))
                self.line(p, r * 0.035, edge)
                for i in range(5):
                    t = (i + 0.5) / 5 - 0.5
                    self.line(skia.Path().moveTo(cx + t * w * 0.5, cy + h * 0.2).quadTo(cx + t * w * 1.2, cy - h * 0.3, cx + t * w * 1.5, cy - h * 0.7), r * 0.018, tone(color, 0.62), 0.7)
            ruffled(0, -r * 0.34, r * 0.62, r * 0.66, 0, 0.92)
            ruffled(-r * 0.48, -r * 0.05, r * 0.54, r * 0.6, 1.0, 1.0)
            ruffled(r * 0.48, -r * 0.05, r * 0.54, r * 0.6, 2.0, 1.0)
            for i in range(9):
                t = (i / 8 - 0.5) * 2.2
                self.line(skia.Path().moveTo(0, r * 0.12).lineTo(r * 0.27 * math.sin(t), r * 0.1 - r * 0.3 * math.cos(t)), r * 0.02, heart)
                self.dot(r * 0.27 * math.sin(t), r * 0.1 - r * 0.3 * math.cos(t), r * 0.035, '#e3c26a')
            ruffled(0, r * 0.18, r * 0.6, r * 0.44, 3.0, 1.08)

    def tulip(self, x, y, r, a, color, edge, stripe=None):
        for k, w, l in ((-.34, .5, .9), (.34, .5, .9), (0, .56, 1.0)):
            self.petal(x, y, a + k, 0, r * l, r * w, color, edge, .48, 0, 1.3, 0.8)
            if stripe:
                self.petal(x, y, a + k, r * .12, r * l * .82, r * w * .22, stripe, None, .5)

    def iris(self, x, y, r, a, color, edge, throat='#e6b84c'):
        """Three standards, three falls with a yellow throat."""
        for k, l in ((-.42, .9), (.42, .9), (0, 1.0)):
            self.petal(x, y, a + k, 0, r * l, r * .5, tone(color, 1.18), edge, .55, 0, 1.4, .85)
        for k, l in ((-1.95, .95), (1.95, .95), (math.pi, .8)):
            self.petal(x, y, a + k, 0, r * l, r * .52, color, edge, .62, 0, 1.15, .8)
            self.petal(x, y, a + k, r * .06, r * l * .55, r * .14, throat, None, .5)
        self.dot(x, y, r * .1, throat)

    def carnation(self, x, y, r, a, color, edge, calyx='#5d7f4a'):
        """A fan of toothed petals."""
        for q, k in ((0, 1.0), (1, .74), (2, .5)):
            P = [(x, y)]
            n = 9
            for i in range(n * 2 + 1):
                t = i / (n * 2)
                rr = r * k * (1.0 if i % 2 == 0 else .88)
                ang = a - 1.12 + 2.24 * t
                P.append((x + rr * math.cos(ang), y + rr * math.sin(ang)))
            p = poly(P)
            self.fill(p, color, 1, ('rad', [(x, y), r * k], [tone(color, .62), tone(color, 1.1 + .18 * q)]))
            self.line(p, r * .03, edge)
        for k in (-.3, .3):
            self.petal(x, y, a + k, -r * .3, r * .3, r * .24, calyx, edge, .5)

    def spray(self, x, y, a, r, color, edge, n=5, stem='#5d7f4a'):
        """A twig of small buds."""
        for i in range(n):
            t = a + (i / (n - 1) - .5) * 1.5
            l = r * (1 - .25 * abs(i / (n - 1) - .5) * 2)
            q = (x + l * math.cos(t), y + l * math.sin(t))
            self.line(skia.Path().moveTo(x, y).quadTo(x + l * .5 * math.cos((t + a) / 2), y + l * .5 * math.sin((t + a) / 2), *q), max(.6, r * .035), stem)
            self.petal(*q, t, -r * .1, r * .2, r * .2, color, edge, .55)

    def image(self):
        """RGBA, brought down to its own size."""
        im = Image.fromarray(self.surface.makeImageSnapshot().toarray(colorType=skia.ColorType.kRGBA_8888_ColorType))
        # premultiplied while it is made smaller, so that what is clear lends no colour
        a = np.asarray(im).astype(np.float32)
        if self.ss != 1:
            k = a[..., 3:] / 255
            a = np.concatenate([a[..., :3] * k, a[..., 3:]], -1)
            ch = [np.asarray(Image.fromarray(a[..., i]).resize((round(self.w), round(self.h)), Image.BOX if float(self.ss).is_integer() else Image.LANCZOS)) for i in range(4)]
            k = np.maximum(ch[3], 1e-3) / 255
            a = np.stack([ch[0] / k, ch[1] / k, ch[2] / k, ch[3]], -1)
        return Image.fromarray(np.clip(a + .5, 0, 255).astype(np.uint8), 'RGBA')


class _At:
    def __init__(self, c, x, y, a, k, flip):
        self.c, self.v = c, (x, y, a, k, flip)

    def __enter__(self):
        x, y, a, k, flip = self.v
        self.c.save()
        self.c.translate(x, y)
        self.c.rotate(math.degrees(a))
        self.c.scale(k, -k if flip else k)

    def __exit__(self, *_):
        self.c.restore()


class _Clip:
    def __init__(self, c, path):
        self.c, self.p = c, path

    def __enter__(self):
        self.c.save()
        self.c.clipPath(self.p, True)

    def __exit__(self, *_):
        self.c.restore()


def box(a, r):
    """The mean over a square 2r + 1 wide, for float pictures."""
    for ax in (0, 1):
        pad = [(r + 1, r) if i == ax else (0, 0) for i in range(a.ndim)]
        c = np.cumsum(np.pad(a, pad, mode='edge'), axis=ax, dtype=np.float64)
        n = a.shape[ax]
        a = ((np.take(c, range(2 * r + 1, n + 2 * r + 1), ax) - np.take(c, range(n), ax)) / (2 * r + 1)).astype(np.float32)
    return a


def spread(rgba, reach=16):
    """Colour carried out under the clear places round each shape, so its edges keep their own colour when it is
    drawn small. Returns the picture without its alpha, and the alpha."""
    a = np.asarray(rgba).astype(np.float32)
    w = a[..., 3] / 255
    col = a[..., :3] * w[..., None]
    out = col / np.maximum(w, 1e-3)[..., None]
    have = w > 0.02
    r = 1
    while r <= reach:
        wb = box(w, r)
        take = ~have & (wb > 1e-4)
        cb = box(col, r)
        out[take] = cb[take] / wb[take][:, None]
        have |= take
        r *= 2
    return Image.fromarray(np.clip(out + .5, 0, 255).astype(np.uint8)), Image.fromarray((w * 255 + .5).astype(np.uint8))


def shelves(sizes, w, pad=8):
    """Places for pictures of the given sizes on a sheet `w` wide: {name: (x0, y0, x1, y1)} and the height used.
    The tallest go first; each later one takes the first shelf with room for it."""
    rows, out = [], {}                         # a row: [its top, its height, how far it is filled]
    for name, (a, b) in sorted(sizes.items(), key=lambda kv: (-kv[1][1], kv[0])):
        row = next((r for r in rows if r[2] + a + pad <= w), None)
        if row is None:
            row = [rows[-1][0] + rows[-1][1] if rows else 0, b + pad, 0]
            rows.append(row)
        x, y = row[2] + pad // 2, row[0] + pad // 2
        out[name] = (x, y, x + a, y + b)
        row[2] += a + pad
    return out, rows[-1][0] + rows[-1][1]


def regions(at, w, h):
    """The same places as shares of the sheet, u to the right and v up, as the rooms want them."""
    return {k: (x0 / w, 1 - y1 / h, x1 / w, 1 - y0 / h) for k, (x0, y0, x1, y1) in at.items()}


def sheet(pics, at, w, h, path, quality=90, alpha=True):
    """Lays the pictures on their places. Writes PATH.webp and, for its clear places, PATH-a.webp (grey)."""
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    for name, p in pics.items():
        x0, y0, x1, y1 = at[name]
        if p.size != (x1 - x0, y1 - y0):
            p = p.resize((x1 - x0, y1 - y0), Image.LANCZOS)
        im.paste(p, (x0, y0))
    rgb, a = spread(im)
    rgb.save(path + '.webp', 'WEBP', quality=quality, method=6, exact=True)
    size = os.path.getsize(path + '.webp')
    if alpha:
        a.convert('RGB').save(path + '-a.webp', 'WEBP', quality=88, method=6)
        size += os.path.getsize(path + '-a.webp')
    print(os.path.basename(path), (w, h), size // 1024, 'KB')
    return im


__all__ = ['Pen', 'letters', 'argb', 'tone', 'blend', 'spline', 'poly', 'walk', 'grown', 'spread', 'shelves', 'regions', 'sheet', 'skia', 'math', 'random', 'np', 'Image', 'ImageFilter', 'TAU', 'os']
