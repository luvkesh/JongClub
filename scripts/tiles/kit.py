"""A small drawing kit for carved tile faces.

One unit is a hundredth of the face's width, so a face is 100 wide and 133.33 high, with y running down.
Every shape is cut in one of four inks. A shape can carry a rim: a ridge of uncut tile left round it, which
is how a real engraver keeps two cuts apart.
"""
import math

import numpy as np
from PIL import Image, ImageDraw, ImageFont

W, H = 1152, 1536
SS = 2
U = W * SS / 100.0
INKS = ('ink', 'red', 'green', 'blue')
FH = 133.333


class Plate:
    def __init__(self):
        self.im = {i: Image.new('L', (W * SS, H * SS), 0) for i in INKS}

    def _poly(self, im, pts, v):
        ImageDraw.Draw(im).polygon([(x * U, y * U) for x, y in pts], fill=v)

    def _path(self, im, pts, w, v, closed=False):
        """A round-ended line of even width."""
        q = [(x * U, y * U) for x, y in pts]
        if closed:
            q = q + q[:2]
        d = ImageDraw.Draw(im)
        d.line(q, fill=v, width=max(1, round(w * U)), joint='curve')
        r = w * U / 2
        for x, y in (q[0], q[-1]):
            d.ellipse([x - r, y - r, x + r, y + r], fill=v)

    def cut(self, pts):
        """Leaves this area uncut, whatever was there."""
        for im in self.im.values():
            self._poly(im, pts, 0)

    def ridge(self, pts, w, closed=False):
        """A thin uncut ridge along a line."""
        for im in self.im.values():
            self._path(im, pts, w, 0, closed)

    def fill(self, ink, pts, rim=0.0):
        if rim:
            for im in self.im.values():
                self._path(im, pts, rim * 2, 0, True)
        for i, im in self.im.items():
            self._poly(im, pts, 255 if i == ink else 0)

    def stroke(self, ink, pts, w, rim=0.0):
        """A brush stroke: `w` is one width, or a list of widths spread evenly along the line."""
        self.fill(ink, ribbon(pts, w), rim)

    def glyph(self, ink, ch, box, font, stretch=False, mend=0.0):
        im = letter(ch, font)
        x0, y0, x1, y1 = [v * U for v in box]
        k = min((x1 - x0) / im.width, (y1 - y0) / im.height)
        if stretch:
            k = (x1 - x0) / im.width
        im = im.resize((max(1, round(im.width * k)), max(1, round(im.height * k))), Image.LANCZOS)
        self.im[ink].paste(255, (round(x0 + (x1 - x0 - im.width) / 2), round(y0 + (y1 - y0 - im.height) / 2)), im)

    def text(self, ink, s, x, y, size, font='jost800', anchor='lt', track=0.0):
        """Words: `size` in units; `anchor` as in PIL; `track` adds space between letters (units)."""
        f = ImageFont.truetype(FONTS[font], round(size * U))
        d = ImageDraw.Draw(self.im[ink])
        if not track:
            d.text((x * U, y * U), s, fill=255, font=f, anchor=anchor)
            return
        wide = [f.getlength(c) + track * U for c in s]
        px = x * U - ((sum(wide) - track * U) / 2 if anchor[0] == 'm' else 0)
        for c, a in zip(s, wide):
            d.text((px, y * U), c, fill=255, font=f, anchor='l' + anchor[1])
            px += a

    def words(self, ink, s, x, y, wide, tall):
        """Capitals centred on x with their tops at y: as tall as `tall`, or less where they would pass `wide`."""
        f = ImageFont.truetype(FONTS['jost800'], 1000)
        d = ImageDraw.Draw(self.im[ink])
        x0, y0, x1, y1 = f.getbbox(s, anchor='lt')
        cap = f.getbbox('E', anchor='lt')[3]
        size = min(tall / cap, wide / (x1 - x0)) * 1000
        f = ImageFont.truetype(FONTS['jost800'], round(size * U))
        d.text((x * U, y * U), s, fill=255, font=f, anchor='mt')

    def masks(self):
        """Each ink's cut as a boolean picture at W x H."""
        return {i: np.asarray(im.resize((W, H), Image.BOX)) > 127 for i, im in self.im.items() if im.getbbox()}


import os

_D = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'fonts')
FONTS = {'brush': f'{_D}/yujiboku.ttf', 'kai': f'{_D}/wenkai.ttf', 'kai700': f'{_D}/wenkai700.ttf', 'jost800': f'{_D}/jost800.ttf', 'cinzel800': f'{_D}/cinzel800.ttf'}


def letter(ch, font):
    f = ImageFont.truetype(FONTS[font], 1700)
    m = Image.new('L', (2700, 2700), 0)
    ImageDraw.Draw(m).text((400, 300), ch, fill=255, font=f)
    return m.crop(m.getbbox())


# ------------------------------------------------------------ curves


def rot(p, a, c=(0, 0)):
    x, y = p[0] - c[0], p[1] - c[1]
    s, k = math.sin(a), math.cos(a)
    return (c[0] + x * k - y * s, c[1] + x * s + y * k)


def circle(cx, cy, r, n=72, ry=None, a=0.0):
    ry = r if ry is None else ry
    return [rot((cx + r * math.cos(t * 2 * math.pi / n), cy + ry * math.sin(t * 2 * math.pi / n)), a, (cx, cy)) for t in range(n)]


def spline(pts, closed=False, n=14):
    """A smooth curve through every point (centripetal Catmull-Rom)."""
    p = [np.array(q, float) for q in pts]
    if closed:
        p = [p[-1]] + p + [p[0], p[1]]
    else:
        p = [2 * p[0] - p[1]] + p + [2 * p[-1] - p[-2]]
    out = []
    for i in range(len(p) - 3):
        a, b, c, d = p[i : i + 4]
        t0 = 0.0
        t1 = t0 + max(1e-6, np.linalg.norm(b - a)) ** 0.5
        t2 = t1 + max(1e-6, np.linalg.norm(c - b)) ** 0.5
        t3 = t2 + max(1e-6, np.linalg.norm(d - c)) ** 0.5
        for t in np.linspace(t1, t2, n, endpoint=False):
            A1 = (t1 - t) / (t1 - t0) * a + (t - t0) / (t1 - t0) * b
            A2 = (t2 - t) / (t2 - t1) * b + (t - t1) / (t2 - t1) * c
            A3 = (t3 - t) / (t3 - t2) * c + (t - t2) / (t3 - t2) * d
            B1 = (t2 - t) / (t2 - t0) * A1 + (t - t0) / (t2 - t0) * A2
            B2 = (t3 - t) / (t3 - t1) * A2 + (t - t1) / (t3 - t1) * A3
            out.append(tuple((t2 - t) / (t2 - t1) * B1 + (t - t1) / (t2 - t1) * B2))
    if not closed:
        out.append(tuple(p[-2]))
    return out


def widths(w, n):
    if isinstance(w, (int, float)):
        return [float(w)] * n
    xs = np.linspace(0, 1, len(w))
    return list(np.interp(np.linspace(0, 1, n), xs, w))


def ribbon(pts, w, cap=True):
    """The outline of a line drawn with changing width, with round ends."""
    p = np.array(pts, float)
    seg = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]
    n = max(24, int(seg[-1] * 2.5))
    s = np.linspace(0, seg[-1], n)
    x, y = np.interp(s, seg, p[:, 0]), np.interp(s, seg, p[:, 1])
    tx, ty = np.gradient(x), np.gradient(y)
    ln = np.hypot(tx, ty) + 1e-9
    tx, ty = tx / ln, ty / ln
    ws = np.array(widths(w, n)) / 2
    left = [(x[i] - ty[i] * ws[i], y[i] + tx[i] * ws[i]) for i in range(n)]
    right = [(x[i] + ty[i] * ws[i], y[i] - tx[i] * ws[i]) for i in range(n)]
    if not cap:
        return left + right[::-1]
    end = [(x[-1] + ws[-1] * math.cos(a), y[-1] + ws[-1] * math.sin(a)) for a in np.linspace(math.atan2(ty[-1], tx[-1]) + math.pi / 2, math.atan2(ty[-1], tx[-1]) - math.pi / 2, 10)]
    a0 = math.atan2(-ty[0], -tx[0])
    beg = [(x[0] + ws[0] * math.cos(a), y[0] + ws[0] * math.sin(a)) for a in np.linspace(a0 + math.pi / 2, a0 - math.pi / 2, 10)]
    return left + end + right[::-1] + beg


def leaf(a, b, w, bend=0.0, fat=0.42, n=30):
    """A pointed leaf from a to b, `w` wide, widest at `fat` of its length, bowed sideways by `bend`."""
    ax, ay = a
    bx, by = b
    dx, dy = bx - ax, by - ay
    ln = math.hypot(dx, dy)
    nx, ny = -dy / ln, dx / ln
    L, R = [], []
    for i in range(n + 1):
        t = i / n
        u = t ** (math.log(0.5) / math.log(fat))
        hw = w / 2 * math.sin(math.pi * u) ** 0.85 if 0 < t < 1 else 0
        o = bend * math.sin(math.pi * t)
        cx, cy = ax + dx * t + nx * o, ay + dy * t + ny * o
        L.append((cx + nx * hw, cy + ny * hw))
        R.append((cx - nx * hw, cy - ny * hw))
    return L + R[::-1]


def along(a, b, t, bend=0.0):
    dx, dy = b[0] - a[0], b[1] - a[1]
    ln = math.hypot(dx, dy)
    o = bend * math.sin(math.pi * t)
    return (a[0] + dx * t - dy / ln * o, a[1] + dy * t + dx / ln * o)


def polar(c, r, deg):
    a = math.radians(deg)
    return (c[0] + r * math.cos(a), c[1] + r * math.sin(a))


def rrect(x0, y0, x1, y1, r, n=10):
    out = []
    for cx, cy, a in ((x1 - r, y0 + r, -90), (x1 - r, y1 - r, 0), (x0 + r, y1 - r, 90), (x0 + r, y0 + r, 180)):
        out += [polar((cx, cy), r, a + 90 * i / n) for i in range(n + 1)]
    return out
