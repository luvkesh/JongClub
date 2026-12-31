"""The imperial dragon, five claws to each foot, as the palace painted, carved and wove it: drawn along any way you give it,
its head from the side or looking straight at you; and what keeps it company, clouds, burning pearls and the sea.

A palette is dict(base, light, dark, line, belly, mane, fin, eye, claw, mouth).
"""
import math

from art_kit import blend, poly, random, skia, spline, tone, walk

GOLD = dict(base='#d29a34', light='#f7dc8e', dark='#8f5a16', line='#4a290b', belly='#f1d48a', mane='#e6b84e', fin='#c4842a', eye='#fff4d8', claw='#fae6b0', mouth='#8c2a14')
pi = math.pi


def flame(p, x, y, a, L, W, c, line, lw, bend=0.35):
    """A tongue of flame or a lock of hair, thick at its root, its tip bent over."""
    with p.at(x, y, a):
        b = bend * L
        q = skia.Path().moveTo(0, -W * .5).cubicTo(L * .40, -W * .75, L * .66, -W * .10 + b * .3, L, b)
        q.cubicTo(L * .62, W * .38 + b * .55, L * .34, W * .62, 0, W * .5)
        q.close()
        p.fill(q, c, 1, ('lin', [(0, 0), (L, b)], [tone(c, .82), tone(c, 1.28)]))
        if lw:
            p.line(q, lw, line)


def foot(p, x, y, a, r, q, lw, turn=1):
    """A paw with its five claws spread like the spokes of a wheel."""
    for i, t in enumerate((-1.28, -.62, 0.0, .62, 1.34)):
        b = a + t * turn
        L = r * (1.55 if i < 4 else 1.25)
        with p.at(x + math.cos(b) * r * .55, y + math.sin(b) * r * .55, b):
            s = 1 if t * turn >= 0 else -1
            c = skia.Path().moveTo(-r * .30, -r * .34).cubicTo(L * .30, -r * .40, L * .62, -r * .26, L * .96, s * r * .30)
            c.cubicTo(L * .55, r * .10, L * .30, r * .34, -r * .30, r * .34)
            c.close()
            p.fill(c, q['claw'])
            p.line(c, lw, q['line'])
            k = skia.Path().moveTo(-r * .35, -r * .36).quadTo(r * .42, -r * .42, r * .40, 0).quadTo(r * .42, r * .42, -r * .35, r * .36).close()
            p.fill(k, q['base'])
            p.line(k, lw, q['line'])
    p.dot(x, y, r * .72, q['line'])
    p.dot(x, y, r * .72 - lw, q['base'], 1, ('rad', [(x - r * .2, y - r * .25), r * .9], [q['light'], q['base']]))


def leg(p, x, y, a1, L1, a2, L2, w, q, lw, hair=1, turn=1):
    """A leg from the body at x, y: thigh, shin, a tuft of hair at the joint, the foot."""
    kx, ky = x + L1 * math.cos(a1), y + L1 * math.sin(a1)
    fx, fy = kx + L2 * math.cos(a2), ky + L2 * math.sin(a2)
    back = a1 + (1 if math.sin(a2 - a1) < 0 else -1) * .5
    for i in range(3):
        flame(p, kx, ky, back + (i - 1) * .42 * hair, w * (2.0 - .35 * abs(i - 1)), w * .62, q['mane'], q['line'], lw, .28 * hair)
    way = spline([(x, y), (kx, ky), (fx, fy)], k=.42)
    p.swell(way, w * 1.75 + 2 * lw, w * .70 + 2 * lw, q['line'], mid=w * 1.12 + 2 * lw)
    p.swell(way, w * 1.75, w * .70, q['base'], mid=w * 1.12)
    p.swell(way, w * .85, w * .22, q['light'], .55, mid=w * .42)
    P = walk(way, 9)
    for (u, v, t, s) in P[2:-1]:                                          # scales, in a few strokes
        r = w * (.62 - .34 * s)
        c = skia.Path()
        c.arcTo(skia.Rect(u - r * .5, v - r, u + r * .5, v + r), math.degrees(t) - 80 if False else 0, 0.1, True)
        nx, ny = -math.sin(t) * r * .8, math.cos(t) * r * .8
        p.line(skia.Path().moveTo(u - nx, v - ny).quadTo(u + math.cos(t) * r * .55, v + math.sin(t) * r * .55, u + nx, v + ny), lw * .8, q['line'], .55)
    foot(p, fx, fy, a2, w * .62, q, lw, turn)


def antler(p, x, y, k, q, lw, side=1):
    """A stag's horn, two prongs on it; `side` which way it leans."""
    for w, c in ((.20 * k + 2 * lw, q['line']), (.20 * k, q['belly'])):
        t = 1.0 if c == q['line'] else 0.35
        p.swell(spline([(x, y), (x + side * .30 * k, y - .55 * k), (x + side * .85 * k, y - .85 * k), (x + side * 1.28 * k, y - 1.20 * k)]), w, .05 * k + 2 * lw * t, c)
        p.swell(spline([(x + side * .26 * k, y - .48 * k), (x + side * .20 * k, y - .86 * k), (x + side * .36 * k, y - 1.16 * k)]), w * .66, .04 * k + 2 * lw * t, c)
        p.swell(spline([(x + side * .74 * k, y - .80 * k), (x + side * .82 * k, y - 1.12 * k), (x + side * 1.0 * k, y - 1.36 * k)]), w * .55, .03 * k + 2 * lw * t, c)


def profile_(p, x, y, a, k, q, lw, flip=False):
    """The head from the side, looking along `a`; `k`: how high it is. `flip` when it travels to the left."""
    with p.at(x, y, a, k, flip):
        w = lw / k
        r = random.Random(4)
        for i in range(9):                                                # the mane streams back
            t = pi - .95 + 1.9 * i / 8
            flame(p, -.10 + .05 * math.sin(i), -.05 + .30 * (i - 4) / 4, t, 1.15 + .30 * math.sin(i * 1.9 + .5), .30, q['mane'] if i % 2 else q['fin'], q['line'], w, .20 * (1 if i < 5 else -1))
        antler(p, -.02, -.34, .80, dict(q, belly=tone(q['belly'], .78)), w, -1)
        jaw = skia.Path().moveTo(-.18, .30).cubicTo(.10, .62, .55, .66, .98, .50).cubicTo(1.10, .44, 1.10, .28, .96, .30).cubicTo(.70, .34, .40, .30, .12, .12).close()
        for i in range(6):                                                # a beard under it
            flame(p, .06 + .15 * i, .46 + .05 * math.sin(i * 1.3), pi * .5 + .55 - .10 * i, .46 - .03 * i, .15, q['mane'], q['line'], w, .3)
        p.fill(jaw, q['base'], 1, ('lin', [(0, .1), (0, .66)], [q['light'], q['dark']]))
        p.line(jaw, w, q['line'])
        mouth = skia.Path().moveTo(.06, .16).cubicTo(.40, .34, .70, .38, 1.0, .32).lineTo(1.06, .02).cubicTo(.7, .04, .4, .02, .06, .10).close()
        p.fill(mouth, q['mouth'])
        tongue = spline([(.20, .20), (.55, .26), (.88, .16), (1.16, .20), (1.30, .08)])
        p.swell(tongue, .10, .02, '#d8604a', mid=.09)
        for i in range(5):
            u = .34 + .12 * i
            p.fill(poly([(u, .32 + .01 * i), (u + .07, .335), (u + .035, .235)]), q['eye'])
        skull = skia.Path().moveTo(-.34, .24).cubicTo(-.46, -.02, -.36, -.36, -.06, -.48).cubicTo(.10, -.56, .30, -.50, .40, -.36)
        skull.cubicTo(.50, -.26, .62, -.25, .74, -.34).cubicTo(.88, -.48, 1.14, -.46, 1.20, -.26).cubicTo(1.25, -.10, 1.20, .02, 1.08, .06)
        skull.cubicTo(.92, .02, .80, .00, .66, .04).cubicTo(.46, .10, .26, .06, .10, .16).cubicTo(.02, .34, -.18, .42, -.34, .24).close()
        p.fill(skull, q['base'], 1, ('lin', [(.1, -.55), (.25, .32)], [q['light'], q['base'], q['dark']], [0, .55, 1]))
        p.line(skull, w * 1.2, q['line'])
        for i in range(6):                                                # the upper teeth, the fang the longest
            u = .30 + .13 * i
            d = .11 if i < 5 else .26
            p.fill(poly([(u, .045), (u + .09, .035), (u + .05, .035 + d)]), q['eye'])
            p.line(poly([(u, .045), (u + .09, .035), (u + .05, .035 + d)]), w * .6, q['line'])
        p.line(spline([(.74, -.12), (.86, -.22), (1.0, -.20), (1.06, -.08), (.98, -.02), (.92, -.10)]), w * 1.3, q['line'])     # the nostril's curl
        p.line(spline([(.42, -.10), (.56, -.02), (.72, -.06)]), w, q['line'], .8)
        for i in range(3):
            p.line(spline([(.47 + .08 * i, -.24 - .01 * i), (.50 + .08 * i, -.16), (.47 + .08 * i, -.10)]), w * .8, q['line'], .7)
        p.dot(.22, -.20, .150, q['line']), p.dot(.22, -.20, .125, q['eye'], 1, ('rad', [(.24, -.18), .14], [q['eye'], q['claw'], q['base']])), p.dot(.255, -.185, .058, '#1a0e06'), p.dot(.275, -.21, .018, '#ffffff')
        p.line(spline([(.07, -.22), (.20, -.33), (.38, -.24)]), w * 2.2, q['line'])
        for i in range(4):                                                # a brow like a flame
            flame(p, .34 - .10 * i, -.36 - .03 * i, pi + .55 + .16 * i, .40, .15, q['fin'], q['line'], w * .8, -.25)
        flame(p, -.20, -.16, pi + .32, .52, .26, q['base'], q['line'], w, .20)                                                 # an ear
        for i in range(3):                                                # the spines of its cheek
            flame(p, -.12 + .02 * i, .16 + .10 * i, pi - .35 - .30 * i, .50, .17, q['belly'], q['line'], w * .9, -.18)
        antler(p, .02, -.42, .92, q, w, -1)
        for s, pts in ((1, [(1.12, -.06), (1.42, -.20), (1.62, .08), (1.92, -.06), (2.02, -.34)]), (1, [(1.10, .02), (1.30, .30), (1.12, .64), (1.36, .92), (1.20, 1.20)])):
            p.swell(spline(pts), .085 + 2 * w, .015 + w, q['line'])
            p.swell(spline(pts), .085, .010, q['belly'])


def frontal(p, x, y, k, q, lw):
    """The head looking straight at you; `k`: half how broad it is."""
    with p.at(x, y, 0, k):
        w = lw / k
        for i in range(17):                                               # the mane stands round it
            t = -pi / 2 + (i - 8) * .33
            L = 1.05 + .14 * math.sin(i * 2.3)
            flame(p, .42 * math.cos(t), .06 + .40 * math.sin(t), t, L, .34, q['mane'] if i % 2 else q['fin'], q['line'], w, .20 * (1 if i > 8 else -1))
        for s in (-1, 1):
            antler(p, s * .30, -.62, .74, q, w, s)
            flame(p, s * .70, -.30, (-.25 if s > 0 else pi + .25), .58, .32, q['base'], q['line'], w, .18 * -s)
        for i in range(7):                                                # the beard
            u = (i - 3) / 3
            flame(p, u * .42, .78 - .10 * abs(u), pi / 2 - u * .35, .66 - .16 * abs(u), .22, q['mane'], q['line'], w, .18 * (1 if i % 2 else -1))
        face = skia.Path().moveTo(0, -.80).cubicTo(.40, -.86, .82, -.62, .82, -.26).cubicTo(.82, -.04, .64, .06, .66, .22).cubicTo(.84, .30, .84, .62, .56, .74)
        face.cubicTo(.32, .88, .12, .88, 0, .88).cubicTo(-.12, .88, -.32, .88, -.56, .74).cubicTo(-.84, .62, -.84, .30, -.66, .22).cubicTo(-.64, .06, -.82, -.04, -.82, -.26).cubicTo(-.82, -.62, -.40, -.86, 0, -.80).close()
        p.fill(face, q['base'], 1, ('rad', [(0, -.25), 1.15], [q['light'], q['base'], q['dark']], [0, .55, 1]))
        p.line(face, w * 1.3, q['line'])
        mouth = skia.Path().moveTo(-.60, .40).cubicTo(-.36, .30, -.18, .42, 0, .42).cubicTo(.18, .42, .36, .30, .60, .40).cubicTo(.56, .66, .30, .72, 0, .72).cubicTo(-.30, .72, -.56, .66, -.60, .40).close()
        p.fill(mouth, q['mouth'])
        p.fill(skia.Path().addOval(skia.Rect(-.24, .54, .24, .76)), '#d8604a')
        for i in range(7):
            u = (i - 3) * .125
            p.fill(poly([(u - .055, .405), (u + .055, .405), (u, .53)]), q['eye'])
        for s in (-1, 1):
            p.fill(poly([(s * .44, .37), (s * .58, .40), (s * .47, .68)]), q['eye'])
            p.line(poly([(s * .44, .37), (s * .58, .40), (s * .47, .68)]), w * .7, q['line'])
        p.line(mouth, w * 1.1, q['line'])
        nose = skia.Path().moveTo(0, .02).cubicTo(.16, -.04, .20, .10, .34, .10).cubicTo(.52, .12, .48, .36, .30, .36).cubicTo(.18, .36, .10, .40, 0, .40).cubicTo(-.10, .40, -.18, .36, -.30, .36).cubicTo(-.48, .36, -.52, .12, -.34, .10).cubicTo(-.20, .10, -.16, -.04, 0, .02).close()
        p.fill(nose, q['base'], 1, ('lin', [(0, 0), (0, .42)], [q['light'], q['dark']]))
        p.line(nose, w, q['line'])
        for s in (-1, 1):
            p.line(spline([(s * .18, .24), (s * .26, .16), (s * .38, .20), (s * .37, .30), (s * .27, .29)]), w * 1.2, q['line'])
            p.fill(skia.Path().addOval(skia.Rect(s * .38 - .215, -.36, s * .38 + .215, -.01)), q['line'])
            p.fill(skia.Path().addOval(skia.Rect(s * .38 - .19, -.335, s * .38 + .19, -.035)), q['eye'], 1, ('rad', [(s * .36, -.16), .20], [q['eye'], q['claw'], q['base']]))
            p.dot(s * .35, -.165, .078, '#1a0e06'), p.dot(s * .35 + .025, -.195, .022, '#ffffff')
            p.line(spline([(s * .15, -.17), (s * .30, -.335), (s * .62, -.27)]), w * 3.0, q['line'])
            for i in range(4):
                flame(p, s * (.16 + .15 * i), -.40 - .035 * i, (-.45 - .16 * i if s > 0 else pi + .45 + .16 * i), .36, .15, q['fin'], q['line'], w * .8, .22 * -s)
            p.swell(spline([(s * .34, .26), (s * .84, .10), (s * 1.22, .36), (s * 1.62, .16), (s * 1.82, -.22)]), .10 + 2 * w, .02 + w, q['line'])
            p.swell(spline([(s * .34, .26), (s * .84, .10), (s * 1.22, .36), (s * 1.62, .16), (s * 1.82, -.22)]), .10, .012, q['belly'])
        for i in range(3):
            p.line(spline([(-.16 + .03 * i, -.50 - .10 * i), (0, -.45 - .10 * i), (.16 - .03 * i, -.50 - .10 * i)]), w, q['line'], .8)
        p.dot(0, -.27, .075, q['line']), p.dot(0, -.27, .055, q['light'])


def body(p, pts, W, q, lw, closed=False, neck=.86, fins=True, back=-1):
    """The long body from its tail to its neck: spines along its back, rows of scales, a jointed belly."""
    way = spline(pts, k=.5)
    m = skia.PathMeasure(way, False).getLength()
    n = max(24, round(m / (W * .20)))
    P = walk(way, n)

    def wide(s):
        return W * (.12 + .88 * math.sin(pi / 2 * min(1, s / .52)) ** .85) * (1 if s < .72 else 1 - (1 - neck) * (s - .72) / .28)
    if fins:
        for i in range(2, n - 1, 2):
            x, y, a, s = P[i]
            w = wide(s)
            nx, ny = -math.sin(a) * back, math.cos(a) * back
            flame(p, x + nx * w * .42, y + ny * w * .42, a + back * (pi / 2 + .62), w * .52 + W * .06, w * .42, q['fin'], q['line'], lw * .8, -.25 * back)

    def strip(o0, o1, c, a_=1.0):
        L = [(x - math.sin(a) * wide(s) * o0 * back, y + math.cos(a) * wide(s) * o0 * back) for x, y, a, s in P]
        R = [(x - math.sin(a) * wide(s) * o1 * back, y + math.cos(a) * wide(s) * o1 * back) for x, y, a, s in P]
        p.fill(poly(L + R[::-1]), c, a_)
    k = lw / W
    strip(.5 + k, -.5 - k, q['line'])
    strip(.5, -.5, q['base'])
    strip(.5, .30, q['dark'])
    strip(.22, -.06, q['light'], .75)
    for i in range(1, n):                                                 # scales, each over the one behind it
        x, y, a, s = P[i]
        w = wide(s)
        for j in range(4):
            o = (.42 - .165 * (j + (.5 if i % 2 else 0))) * back
            u, v = x - math.sin(a) * w * o, y + math.cos(a) * w * o
            r = w * .125
            with p.at(u, v, a + pi):
                e = skia.Path().moveTo(-r * .5, -r).cubicTo(r * 1.0, -r * 1.05, r * 1.75, -r * .4, r * 1.8, 0).cubicTo(r * 1.75, r * .4, r * 1.0, r * 1.05, -r * .5, r).close()
                c = blend(q['light'], q['base'], min(1, abs(j - 1.4) / 1.8))
                p.fill(e, c, 1, ('lin', [(-r * .5, 0), (r * 1.8, 0)], [q['dark'], tone(c, 1.12)]))
                p.line(e, lw * .55, q['line'], .75)
    strip(-.20, -.5, q['belly'])
    strip(-.40, -.5, tone(q['belly'], .72), .8)
    for i in range(1, n):
        x, y, a, s = P[i]
        w = wide(s)
        f = lambda o: (x - math.sin(a) * w * o * back, y + math.cos(a) * w * o * back)
        p.line(skia.Path().moveTo(*f(-.20)).lineTo(*f(-.49)), lw * .7, q['line'], .8)
    strip(-.18, -.21, q['line'])
    return P, wide


def tail(p, P, W, q, lw):
    x, y, a, _ = P[0]
    for i in range(7):
        t = (i - 3) / 3
        flame(p, x, y, a + pi + t * .95, W * (1.55 - .45 * abs(t)), W * .46, q['mane'] if i % 2 else q['fin'], q['line'], lw, .22 * (1 if t > 0 else -1))


def dragon(p, pts, W, q=GOLD, legs=(), head='side', k=1.0, lw=None, back=-1, flip=False, neck=.86, turn=0.0):
    """A whole dragon. `pts`: its way from tail to neck. `legs`: (share of the way, thigh's angle and length, shin's angle and
    length[, 1 if it lies behind the body]) with lengths in widths of the body. `head`: 'side', 'front' or None."""
    lw = lw or max(.8, W * .045)
    P = walk(spline(pts, k=.5), 60)

    def put(e):
        x, y, a, s = P[min(59, int(e[0] * 60))]
        leg(p, x, y, e[1], e[2] * W, e[3], e[4] * W, W * .42, q, lw, turn=e[6] if len(e) > 6 else 1)
    for e in legs:
        if len(e) > 5 and e[5]:
            put(e)
    tail(p, P, W, q, lw)
    body(p, pts, W, q, lw, neck=neck, back=back)
    for e in legs:
        if not (len(e) > 5 and e[5]):
            put(e)
    x, y, a, _ = P[-1]
    if head == 'side':
        profile_(p, x + math.cos(a) * W * .15, y + math.sin(a) * W * .15, a + turn, W * 1.18 * k, q, lw, flip)
    elif head == 'front':
        frontal(p, x, y, W * 1.05 * k, q, lw)


def coiled(p, x, y, R, q=GOLD, lw=None):
    """The dragon seated in a round, looking at you, its body wound about it."""
    f = lambda u, v: (x + u * R, y + v * R)
    W = R * .215
    lw = lw or max(.8, W * .045)
    pts = [f(*e) for e in ((-.26, .90), (.12, .80), (.55, .60), (.80, .16), (.68, -.38), (.26, -.70), (-.28, -.70), (-.70, -.36), (-.76, .14), (-.50, .46), (-.16, .42), (0, .20))]
    P = walk(spline(pts, k=.5), 60)
    at = lambda s: P[int(s * 60)][:2]
    for s, a1, L1, a2, L2, t in ((.23, .35, .9, 1.25, .75, 1), (.44, -1.05, .75, -.25, .75, 1), (.60, -2.1, .75, -2.95, .75, -1), (.80, 2.75, .8, 1.95, .8, -1)):
        leg(p, *at(s), a1, L1 * W, a2, L2 * W, W * .42, q, lw, turn=t)
    tail(p, P, W, q, lw)
    body(p, pts, W, q, lw, back=1)
    frontal(p, *f(0, -.02), R * .29, q, lw)


def cloud(p, x, y, s, cols, line, lw, flip=False, tail_=1.0):
    """A cloud like the head of a ruyi, its tail blown out behind it. `cols`: from its rim inward."""
    with p.at(x, y, pi if flip else 0, s, flip):
        w = lw / s

        def puff(cx, cy, r, a0, a1):
            """One curl."""
            for i, c in enumerate(cols):
                t = r * (1 - .27 * i)
                p.dot(cx, cy, t, c)
            pts = [(cx + r * (1 - .62 * i / 12) * math.cos(a0 + (a1 - a0) * i / 12), cy + r * (1 - .62 * i / 12) * math.sin(a0 + (a1 - a0) * i / 12)) for i in range(13)]
            p.line(spline(pts), w, line)
        if tail_:
            for i, (dy, L, th) in enumerate(((.10, 2.5, .34), (.34, 1.9, .28), (-.10, 1.6, .24))):
                q = skia.Path().moveTo(0, dy - th * .5).cubicTo(L * .3 * tail_, dy - th * 1.4, L * .6 * tail_, dy + th, L * tail_, dy - th * .3).cubicTo(L * .6 * tail_, dy + th * 1.7, L * .3 * tail_, dy + th * .3, 0, dy + th * .7).close()
                p.fill(q, cols[i % len(cols)])
                p.line(q, w * .8, line)
        puff(1.02, .26, .30, -1.2, 4.0)
        puff(-1.02, .26, .30, 4.34, -.9)
        puff(.52, .16, .44, -1.2, 4.2)
        puff(-.52, .16, .44, 4.34, -1.0)
        puff(0, -.26, .56, pi * 1.02, pi * 1.02 + 5.2)


def pearl(p, x, y, r, q=GOLD, fire=('#e2542a', '#f6a63a'), lw=1.0, a0=-pi / 2):
    """The burning pearl every one of them is after."""
    for i in range(7):
        t = (i - 3) / 3
        flame(p, x, y, a0 + t * 1.15, r * (3.1 - .9 * abs(t)), r * .95, fire[i % 2], q['line'], lw, .20 * (1 if t > 0 else -1))
    p.dot(x, y, r + lw, q['line'])
    p.dot(x, y, r, '#f4ead2', 1, ('rad', [(x - r * .3, y - r * .35), r * 1.4], ['#ffffff', '#f2dcae', '#c8842e']))
    p.line(spline([(x + r * .7 * (1 - i / 14) * math.cos(i * .62), y + r * .7 * (1 - i / 14) * math.sin(i * .62)) for i in range(11)]), lw, q['line'], .7)


def sea(p, x0, x1, y0, y1, cols, line, lw, foam='#f6efdc', rocks=(), stripes=.55, step=None, stone=('#1c3f86', '#3f86bc', '#a8d0d8', '#f2ead2')):
    """What stands at the foot of a dragon robe: slanting bands of water in every colour, waves rolling above them, and the
    peaks of the world rising out of it. `rocks`: places along x."""
    H = y1 - y0
    base = y1 - H * stripes
    step = step or H * .62
    n = max(2, round((x1 - x0) / step / 2) * 2)
    step = (x1 - x0) / n
    with p.clip(skia.Path().addRect(skia.Rect(x0, y0 - H * 2, x1, y1))):
        for i in range(-1, n + 1):
            x = x0 + step * i
            up = i % 2 == 0
            m = len(cols)
            for j in range(m):
                a, b = j / m, (j + 1) / m
                s = (1 if up else -1) * step * .55
                g = lambda t: skia.Path().moveTo(x + step * t, y1).cubicTo(x + step * t + s * .1, y1 - (y1 - base) * .5, x + step * t + s * .5, base, x + step * t + s, base - 2)
                q = g(a)
                q.lineTo(x + step * b + s, base - 2)
                q.cubicTo(x + step * b + s * .5, base, x + step * b + s * .1, y1 - (y1 - base) * .5, x + step * b, y1).close()
                p.fill(q, cols[j if up else m - 1 - j])
                p.line(q, lw * .7, line, .7)
        for r in rocks:
            for k, (dx, h, w) in enumerate(((-.62, .9, .42), (.62, .9, .42), (0, 1.55, .5))):
                X, w_, h_ = r + dx * H * .5, w * H * .5, h * H
                for i, c in enumerate(stone):
                    with p.at(X, base + H * .1, 0, 1 - .24 * i):
                        q2 = skia.Path().moveTo(-w_, 0).cubicTo(-w_ * 1.05, -h_ * .62, -w_ * .5, -h_ * 1.05, 0, -h_ * 1.05).cubicTo(w_ * .5, -h_ * 1.05, w_ * 1.05, -h_ * .62, w_, 0).close()
                        p.fill(q2, c)
                        p.line(q2, lw, line)
        for row in range(2):
            m = n * 2 + 1
            for i in range(-1, m + 1):
                x = x0 + (x1 - x0) * (i + .5 * row) / (n * 2)
                r = step * .30
                y = base - H * .10 + H * .16 * row
                for k in range(4):
                    e = r * (1 - .24 * k)
                    p.fill(skia.Path().addArc(skia.Rect(x - e, y - e, x + e, y + e), 180, 180).close(), foam if k % 2 == 0 else cols[(i + k) % len(cols)])
                    p.line(skia.Path().addArc(skia.Rect(x - e, y - e, x + e, y + e), 180, 180), lw * .8, line)


def key(p, x0, x1, y0, y1, c, lw, unit=None):
    """A band of the meander, two strokes to a turn."""
    H = y1 - y0
    unit = unit or H * 1.12
    n = max(1, round((x1 - x0) / unit))
    u = (x1 - x0) / n
    for i in range(n):
        x = x0 + u * i
        f = lambda a, b: (x + u * a, y0 + H * b)
        p.line(poly([f(0, .86), f(0, .14), f(.80, .14), f(.80, .70), f(.36, .70), f(.36, .44), f(.56, .44)], False), lw, c, 1, 'square')
        p.line(poly([f(0, .86), f(1, .86)], False), lw, c, 1, 'square')
