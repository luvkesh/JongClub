"""The garden court of an old house in Taipei on the night of the lanterns (see lit_rooms.py). The moon gate before you gives on
the night market and the temple at its end; over the wall stand the tower, the full moon and the tips of a willow, as the
red boards on the gate's columns say. On your left is a snack counter, on your right a stage for glove puppets, behind you
the house itself with its wall of flower tiles. Strings of paper lanterns run from over the table to every side.
"""
import math

import numpy as np
from mathutils import Vector
from mathutils.geometry import tessellate_polygon

import taipei_art as art_
from arches import offset
from lit_kit import FLOOR_Y, M, X, segments
from lit_parts import combs, pictures, pillow, reveal, ring, screen
from lit_rooms import Room, round_, side
from lit_set import curve, horn

A = 18.2                                 # how far the garden wall and the fronts of the arcades stand from the table
G = -1.8                                 # the ground of the street
STEP = FLOOR_Y + 0.22                    # the floor of the arcades
DEEP = 5.2                               # and how far back they go
MID, OPEN, FOOT = (0.0, 1.95), 3.65, -1.35   # the moon gate: its middle, its radius, and where its threshold cuts it
EAVE, RIDGE = 7.35, 9.1                  # the roofs of the arcades
HUB = (0.0, 9.45, 0.0)                   # where the strings of lanterns meet, over the lamp
PLACES = {**art_.layout()[2], **art_.layout(art_.shine())[2]}
SKY = art_.SKY
MOON = (31.8, 19.6, -78.0)
pic = pictures(PLACES)

LIME = M('plaster', '#efe2cc', 1.0)      # limewashed walls
BRICK = M('brick', '#ffffff', 1.0)
GRANITE = M('plaster', '#a9a498', 0.9)
CARVED = M('gypsum', '#d6c6a6', 0.9)
REDWOOD = M('timber', '#a03624', 0.62)   # beams and doors under old red paint
LACQUER = M('plain', '#981c14', 0.20)    # columns
DARK = M('timber', '#4c2e20', 0.7)
PINE = M('timber', '#c89a66', 0.85)
BAMBOO = M('timber', '#d8b878', 0.8)
TILE = M('plain', '#1d6a47', 0.17)       # glazed roof tiles
BED = M('plain', '#12402e', 0.35)
JADE = M('plain', '#2f8f68', 0.16)       # glazed balusters
LEAF = M('plain', '#cfa24a', 0.34, 1.0)  # gilt metal
GILT = M('plain', '#c4933c', 0.42)       # broad gold leaf
IRON = M('plain', '#26282a', 0.5, 0.5)
STEEL = M('plain', '#a4a6a6', 0.34, 1.0)
CHINA = M('plain', '#f3f0e6', 0.12)
COBALT = M('plain', '#234a92', 0.13)
CLAY = M('plain', '#9c5434', 0.85)


def wave(x):
    """The top of the garden wall, which rises and falls like a cloud."""
    return 6.35 + 0.42 * math.cos(2 * math.pi * (abs(x) - 5.6) / 12.4)


def ice(x0, x1, y0, y1, size, rnd):
    """Cracked ice: a pane split again and again by slanting lines until no piece of it is larger than `size` squared."""
    todo, out = [[(x0, y0), (x1, y0), (x1, y1), (x0, y1)]], []
    while todo:
        q = todo.pop()
        n = len(q)
        area = abs(sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(q, q[1:] + q[:1]))) / 2
        mid = (sum(p[0] for p in q) / n, sum(p[1] for p in q) / n)
        if area < size * size:
            out.append((mid, q))
            continue
        a, b = max(((p, r) for p in q for r in q), key=lambda e: math.dist(*e))
        t = rnd.uniform(0.40, 0.60)
        p = (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
        w = math.atan2(b[1] - a[1], b[0] - a[0]) + rnd.uniform(-0.55, 0.55)
        f = lambda v: (v[0] - p[0]) * math.cos(w) + (v[1] - p[1]) * math.sin(w)
        parts = ([], [])
        for i in range(n):
            u, v = q[i], q[(i + 1) % n]
            fu, fv = f(u), f(v)
            parts[fu > 0].append(u)
            if (fu > 0) != (fv > 0):
                k = fu / (fu - fv)
                m = (u[0] + (v[0] - u[0]) * k, u[1] + (v[1] - u[1]) * k)
                parts[0].append(m)
                parts[1].append(m)
        todo += [e for e in parts if len(e) > 2]
    return out


def taipei(seed=37):
    R = Room(seed)
    S, P, rnd = R.S, R.P, R.rnd
    F = X()
    glow = lambda c, k=1.0: M('glow', c, emit=k)

    def shine(B, V, name, *a, emit=1.0, **kw):
        """A picture that is lit from behind."""
        pic(B, V, name, *a, slot='view', emit=emit, **kw)

    def patch(c):
        """A spot of one plain colour on the sheet that shines."""
        u0, v0, u1, v1 = PLACES['patches']
        a = u0 + (u1 - u0) * (list(art_.PATCH).index(c) + 0.5) / len(art_.PATCH)
        return (a, (v0 + v1) / 2, a, (v0 + v1) / 2)

    # ---------------------------------------------------------------- joinery and masonry

    def rim(B, m, V, out, prof, hard=35):
        """A moulding round a closed outline: `prof` is (how far out from it, z), from the outside in."""
        n = len(out)
        s = 1 if sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(out, out[1:] + out[:1])) > 0 else -1
        E = [Vector((b[1] - a[1], a[0] - b[0])).normalized() * s for a, b in zip(out, out[1:] + out[:1])]
        lim = math.cos(math.radians(hard))
        rings = {d: ring(out, d) for d, _ in prof}
        c, j, at = B.chart(m.dens), B.jit(), 0.0
        for i in range(n):
            k = (i + 1) % n
            na, nb = ((E[i] + e).normalized() if E[i].dot(e) > lim else E[i] for e in (E[i - 1], E[k]))
            ln = math.dist(out[i], out[k])
            for p, q, np_, nq, sp, sq in segments(prof, 1):
                pts = [(*rings[p[0]][i], p[1]), (*rings[p[0]][k], p[1]), (*rings[q[0]][k], q[1]), (*rings[q[0]][i], q[1])]
                nr = [(e.x * v[0], e.y * v[0], v[1]) for e, v in ((na, np_), (nb, np_), (nb, nq), (na, nq))]
                uv = [(at, sp), (at + ln, sp), (at + ln, sq), (at, sq)]
                B.poly(m, V, pts, nr, [(u + j[0], v + j[1]) for u, v in uv], c, uv)
            at += ln

    def cut(m, V, out, z0, z1, B=None, back=False):
        """A piece sawn out of a board."""
        B = B or P
        B.face(m, V, out, z1)
        if back:
            B.face(m, V, out, z0, n=(0, 0, -1))
        s = 1 if sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(out, out[1:] + out[:1])) > 0 else -1
        for a, b in zip(out, out[1:] + out[:1]):
            B.poly(m, V, [(*a, z0), (*b, z0), (*b, z1), (*a, z1)], ((b[1] - a[1]) * s, (a[0] - b[0]) * s, 0))

    def roof(V, x0, x1, at, step=0.40, r=0.13, rows=2, arc=4, low=None, wide=None, drip=True):
        """A slope of glazed tiles. `at(x, s)` is (y, z) on it, from the eave (s = 0) up to the ridge (1). Half-round tiles
        run down over a darker bed, a round end to each and a pointed drip between two. `low(x)` is where a row begins that
        meets another roof, `wide(s)` how far the bed goes there."""
        n = round((x1 - x0) / step)
        step = (x1 - x0) / n
        for i in range(n + 1):
            x = x0 + i * step
            s0 = low(x) if low else 0.0
            if s0 > 0.96:
                continue
            p = [Vector((x, *at(x, s0 + (1 - s0) * j / rows))) for j in range(rows + 1)]
            up = [Vector((0, -d.z, d.y)).normalized() for d in (p[min(j + 1, rows)] - p[max(j - 1, 0)] for j in range(rows + 1))]
            q = lambda j, t: p[j] + Vector((math.cos(t) * r, 0, 0)) + up[j] * (math.sin(t) * r)
            nr = lambda j, t: Vector((math.cos(t), 0, 0)) + up[j] * math.sin(t)
            for j in range(rows):
                for k in range(arc):
                    a, b = math.pi * k / arc, math.pi * (k + 1) / arc
                    P.poly(TILE, V, [q(j, a), q(j, b), q(j + 1, b), q(j + 1, a)], [nr(j, a), nr(j, b), nr(j + 1, b), nr(j + 1, a)])
            if s0 == 0.0:
                P.poly(JADE, V, [(x + r * 1.05 * math.cos(t), p[0].y + 0.02 + r * 1.05 * math.sin(t), p[0].z + 0.012) for t in (math.tau * k / 8 for k in range(8))], (0, -0.15, 1))
                if drip and i < n and not (low and low(x + step)):
                    y, z = at(x + step / 2, 0.0)
                    P.poly(TILE, V, [(x + r, y + 0.03, z), (x + step / 2, y - 0.15, z + 0.01), (x + step - r, y + 0.03, z)], (0, 0, 1))
        w = wide or (lambda s: (x0, x1))
        m = max(2, n // 4)

        def bed(u, v):
            a, b = w(v)
            x = a + (b - a) * u
            return (x, *at(x, v))
        P.grid(BED, V, bed, m, rows, x1 - x0, 3.0, (0, 0.7, 0.7))

    def pillar(V, x, z, y0, y1, r=0.34, seg=18, at=()):
        """A round column in red lacquer on its granite drum, with gold at its neck. The light is taken at the corners of the
        faces: none may hide in the drum, in a band or behind a board, whose edges are given by `at`."""
        P.lathe(GRANITE, V, [(r * 1.45, 0.0), (r * 1.45, 0.10), (r * 1.30, 0.13), (r * 1.52, 0.26), (r * 1.58, 0.38), (r * 1.42, 0.52), (r * 1.12, 0.60), (r * 1.02, 0.60)], x, y0, z, seg, hard=40)
        rows = sorted([y0 + 0.735, y0 + (y1 - y0) * 0.35, y1 - 0.70, y1 - 0.54, y1 - 0.20, y1 - 0.045, y1, *at])
        P.lathe(LACQUER, V, [(r * float(np.interp((y - y0) / (y1 - y0), (0, 0.35, 1), (1.0, 1.03, 0.94))), y) for y in rows], x, 0, z, seg)
        for y in (y0 + 0.66, y1 - 0.62, y1 - 0.12):
            P.lathe(LEAF, V, [(r * 0.98, -0.06), (r * 1.07, -0.04), (r * 1.07, 0.04), (r * 0.98, 0.06)], x, y, z, seg, hard=70)

    def brace(V, x, y, z, s, k=1.0, m=GILT):
        """The curled bracket under a beam, on the `s` side of its column."""
        q = [(0.0, 0.0), (1.30, 0.0), (1.22, -0.12), (1.02, -0.16), (0.96, -0.30), (0.74, -0.30), (0.62, -0.50), (0.44, -0.52), (0.36, -0.78), (0.18, -0.86), (0.12, -1.12), (0.0, -1.18)]
        out = [(x + s * a * k, y + b * k) for a, b in q]
        cut(m, V, out if s > 0 else out[::-1], z - 0.07, z + 0.07)
        for a, b, r in ((0.84, -0.15, 0.10), (0.48, -0.30, 0.12), (0.18, -0.52, 0.12)):          # its scrolls
            T = V.at(x + s * a * k, y + b * k, z + 0.07, pitch=math.pi / 2)
            P.lathe(JADE, T, [(r * k, 0.0), (r * k * 0.8, 0.03), (r * k * 0.4, 0.035), (0.0, 0.02)], seg=9, hard=70)

    def lintel(V, x0, x1, y0, y1, z, n, d=0.17, cuts=(0, 1)):
        """A painted beam, its picture `n` times along it, each cut where something hides a part of it."""
        S.block(REDWOOD, V, x0, x1, y0, y1, z - d, z + d, 0.03, 'x', 'x-x+')
        w = (x1 - x0) / n
        for i in range(n):
            for a, b in zip(cuts, cuts[1:]):
                pic(P, V, 'frieze', x0 + (i + a) * w, x0 + (i + b) * w, y0 + 0.05, y1 - 0.05, z + d + 0.006, 0.45, at=(a, 0, b, 1))

    # ---------------------------------------------------------------- lanterns

    def lantern(T, name='red', r=0.46, k=0.80, seg=12, rings=6, tail=0.55, emit=1.15, cap='gold'):
        """A paper lantern, `k` of its width high; T is at its middle. All of it is on the sheet that shines, so that a string of
        them is drawn at one stroke."""
        h = 2 * r * k
        prof = [(r * (0.42 + 0.58 * math.sin(math.pi * (0.10 + 0.80 * i / rings)) ** 0.75), -h / 2 + h * i / rings) for i in range(rings + 1)]
        u0, v0, u1, v1 = PLACES[name]
        P.lathe(M('view', emit=emit), T, prof, seg=seg, region=(u1, v0, u0, v1))
        e = prof[0][0]
        for s in (-1, 1):          # its rims, the lower one closed: nobody looks down on a lantern
            y = s * h / 2
            P.lathe(M('view', emit=0.42), T, [(0.0, y - 0.045)] * (s < 0) + [(e * 1.04, y - 0.045), (e * 1.04, y + 0.045)], seg=max(6, seg - 3), region=patch(cap))
        if tail:
            P.lathe(M('view', emit=0.75), T, [(0.055, -h / 2 - tail), (0.045, -h / 2 - tail * 0.45), (0.02, -h / 2)], seg=5, region=patch('red'))
        return h / 2

    def wire(pts, w=0.016):
        """A cable along points: three narrow faces, on the sheet that shines."""
        u, v, _, _ = patch('wire')
        for a, b in zip(pts, pts[1:]):
            a, b = Vector(a), Vector(b)
            d = (b - a).normalized()
            i = d.cross(Vector((0, 1, 0))).normalized()
            k = i.cross(d)
            c = [i * math.cos(t) * w + k * math.sin(t) * w for t in (0.52, 2.62, 4.71)]
            for q in range(3):
                e, f = c[q], c[(q + 1) % 3]
                P.poly(M('view', emit=0.5), F, [a + e, a + f, b + f, b + e], tuple(e + f), [(u, v)] * 4)

    def string(p, q, sag, n, first=0, t0=0.10, t1=0.90, r=0.46, beat=None):
        """Lanterns on a cable from p to q, red and painted by turns."""
        p, q = Vector(p), Vector(q)
        at = lambda t: p.lerp(q, t) - Vector((0, 4 * sag * t * (1 - t), 0))

        def make():
            wire([at(i / 12) for i in range(13)])
            for i in range(n):
                c = at(t0 + (t1 - t0) * i / (n - 1))
                k = i + first
                name = 'red' if k % 2 == 0 else 'paper%d' % (k // 2 % 6)
                tall = 0.80 if k % 2 == 0 else (0.80, 1.02, 0.72)[k // 2 % 3]
                e = r * (1.0 if k % 2 == 0 else 0.94)
                y = c.y - 0.10 - e * tall
                lantern(F.at(c.x, y, c.z, yaw=rnd.uniform(0, 6.28)), name, e, tall, 11, 5)
                wire([c, (c.x, y + e * tall, c.z)])
                R.halo(F, (c.x, y, c.z), 2.0, '#8a3a14')
                if i % 2 == 0:
                    R.lamp(F, (c.x, y - 0.1, c.z), '#ffab62', 26, 0.40)
        if beat:
            with R.moving(kind='swing', at=tuple(p), axis=tuple((q - p).normalized()), amp=0.055, beat=beat):
                make()
        else:
            make()

    # ---------------------------------------------------------------- things that stand about

    def jar(T, k=1.0, m=COBALT, band=CHINA, r=0.50):
        """A glazed jar for a plant."""
        P.lathe(m, T, [(0.0, 0.0), (r * 0.62, 0.0), (r * 0.66, 0.05), (r * 0.86, 0.32), (r, 0.62), (r * 0.98, 0.78), (r * 0.86, 0.88), (r * 1.02, 0.94), (r * 1.02, 0.99), (r * 0.88, 0.99), (r * 0.84, 0.90)], seg=18, k=k, hard=50)
        for a, b, c in ((0.24, 0.30, 0.815), (0.74, 0.80, 1.0)):
            P.lathe(band, T, [(r * c * 0.99, a), (r * c * 1.025, (a + b) / 2), (r * c * 0.99, b)], seg=18, k=k)
        P.lathe(M('plain', '#1c130c', 1.0), T, [(0.0, 0.90), (r * 0.86, 0.90)][::-1], seg=14, k=k)

    def cards(T, name, r, n, w, h, y=0.0, squash=1.0):
        """A round head of leaves made of `n` cut-out twigs."""
        u0, v0, u1, v1 = PLACES[name]
        for i in range(n):
            up = 1 - 2 * (i + 0.5) / n
            a = i * 2.399963
            c = math.sqrt(1 - up * up)
            d = Vector((c * math.cos(a), up * squash, c * math.sin(a)))
            p = Vector((0, y, 0)) + d * r * 0.72
            U = T.at(*p, yaw=math.pi / 2 - a, pitch=-0.75 * up, roll=rnd.uniform(-0.6, 0.6))
            f = i % 2
            P.poly(M('paint', rough=0.6), U, [(-w / 2, -h / 2, 0), (w / 2, -h / 2, 0), (w / 2, h / 2, 0), (-w / 2, h / 2, 0)], (0, 0.35, 1), [((u1 if f else u0), v0), ((u0 if f else u1), v0), ((u0 if f else u1), v1), ((u1 if f else u0), v1)])

    def kumquat(T, k=1.0):
        jar(T, 1.0, COBALT, CHINA, 0.54)
        P.tube(M('timber', '#5c4030', 1.0), T, [(0, 0.85, 0), (0.05, 1.15, 0.02), (0.0, 1.5, 0)], 0.05, 6)
        P.ball(M('leaf', '#23401f', 0.8), T, 0, 1.92, 0, 0.60 * k, 10, 6)
        cards(T, 'citrus', 1.02 * k, 26, 0.86 * k, 0.86 * k, 1.95)

    def peonies(T, color, k=1.0, m=JADE):
        """A pot of peonies."""
        jar(T, 0.72 * k, m, CHINA, 0.62)
        for i in range(9):
            a, u = i * 2.4, 0.30 + 0.70 * ((i * 5) % 9) / 9
            p = (0.46 * k * math.cos(a) * math.sqrt(1 - 0.55 * u * u), 0.86 * k + 0.62 * k * u, 0.46 * k * math.sin(a) * math.sqrt(1 - 0.55 * u * u))
            c = rnd.uniform(0.86, 1.08)
            q = M('plain', color, 0.8).stain(c)
            U = T.at(*p, yaw=-a, roll=-0.4)
            for e, (r0, y0) in enumerate(((0.20, 0.0), (0.145, 0.045), (0.085, 0.085))):
                P.lathe(q.stain((1.0, 1.10 - 0.03 * e, 1.10)[e] if e else 1.0), U, [(0.02, y0 - 0.02), (r0 * 0.75, y0), (r0, y0 + 0.08), (r0 * 0.60, y0 + 0.06)] + [(0.0, y0 + 0.03)] * (e == 2), seg=8, k=k, hard=80)
        for i in range(26):
            a, L = i * 2.4 + 0.5, rnd.uniform(0.34, 0.52) * k
            y = 0.72 * k + 0.62 * k * ((i * 7) % 26) / 26
            c, s = math.cos(a), math.sin(a)
            o = 0.18 * k
            g = rnd.uniform(0.75, 1.25)
            P.poly(M('leaf', (0.13 * g, 0.31 * g, 0.12 * g), 0.5), T, [(c * o, y, s * o), (c * (o + L * 0.5) - s * L * 0.20, y + 0.10, s * (o + L * 0.5) + c * L * 0.20), (c * (o + L), y - 0.02, s * (o + L)), (c * (o + L * 0.5) + s * L * 0.20, y + 0.10, s * (o + L * 0.5) - c * L * 0.20)], (c * 0.25, 1, s * 0.25))

    def drum_stool(T, m=JADE, h=1.0, r=0.44):
        """A garden seat of porcelain, shaped like a drum with its rows of studs."""
        P.lathe(m, T, [(0.0, 0.0), (r * 0.78, 0.0), (r * 0.84, 0.05)] + [(r * (0.84 + 0.16 * math.sin(math.pi * t)), 0.05 + (h - 0.10) * t) for t in (0.25, 0.5, 0.75)] + [(r * 0.84, h - 0.05), (r * 0.76, h), (0.0, h)], seg=18, hard=50)
        for y in (0.17, h - 0.17):
            for i in range(13):
                a = math.tau * i / 13
                q = r * 0.915
                U = T.at(q * math.cos(a), y, q * math.sin(a), yaw=math.pi / 2 - a, pitch=math.pi / 2)
                P.lathe(CHINA, U, [(0.036, 0.0), (0.024, 0.026), (0.0, 0.034)], seg=5)
        P.lathe(CHINA, T, [(r * 0.985, h * 0.40), (r * 1.012, h * 0.42), (r * 1.012, h * 0.58), (r * 0.985, h * 0.60)], seg=18)

    def bamboo(T, n, wide, tall, leaves):
        """A clump of green bamboo."""
        spots = []
        for i in range(n):
            a = i * 2.4
            q = math.sqrt((i + 0.5) / n) * wide
            x, z = q * math.cos(a), q * math.sin(a) * 0.55
            h = tall * rnd.uniform(0.72, 1.0)
            lx, lz = rnd.uniform(-0.5, 0.5), rnd.uniform(0.0, 0.45)
            g = rnd.uniform(0.85, 1.12)
            m = M('plain', (0.30 * g, 0.44 * g, 0.16 * g), 0.35)
            at = lambda t: (x + lx * t * t, h * t, z + lz * t * t)
            P.tube(m, T, [at(j / 6) for j in range(7)], 0.062, 6)
            for j in range(1, 9):
                p = at(j / 9)
                P.lathe(M('plain', '#c9c68a', 0.5), T, [(0.060, -0.02), (0.074, 0.0), (0.060, 0.02)], *p, seg=6)
            spots += [at(t) for t in (0.52, 0.68, 0.84, 0.98)]
        u0, v0, u1, v1 = PLACES['bamboo']
        for i in range(leaves):
            p = spots[i % len(spots)]
            f = i % 2
            U = T.at(p[0] + rnd.uniform(-0.35, 0.35), p[1] + rnd.uniform(-0.3, 0.3), p[2] + rnd.uniform(0.0, 0.35), yaw=rnd.uniform(-0.9, 0.9), pitch=rnd.uniform(-0.3, 0.2))
            w, h = 1.35, 1.2
            P.poly(M('paint', rough=0.55), U, [(-w / 2, -h, 0), (w / 2, -h, 0), (w / 2, 0.15, 0), (-w / 2, 0.15, 0)], (0, 0.4, 0.9), [((u1 if f else u0), v0), ((u0 if f else u1), v0), ((u0 if f else u1), v1), ((u1 if f else u0), v1)])

    # ---------------------------------------------------------------- before you: the garden wall and its moon gate

    def shapes():
        """The four ornamental windows: outline (clockwise, from the left), lattice, colour."""
        cy = 2.75
        cx, R0, r0, a = -8.95, 2.05, 0.82, math.radians(36)
        y = cy - (R0 + r0 * math.sin(a)) / 2
        fan = [(cx + R0 * math.cos(t), y + R0 * math.sin(t)) for t in (math.pi - a - (math.pi - 2 * a) * i / 14 for i in range(15))]
        fan += [(cx + r0 * math.cos(t), y + r0 * math.sin(t)) for t in (a + (math.pi - 2 * a) * i / 8 for i in range(9))]
        cx, d, r = -13.95, 0.84, 0.78
        plum = []
        t = d * math.cos(math.pi / 5) + math.sqrt(r * r - (d * math.sin(math.pi / 5)) ** 2)
        w = math.atan2(t * math.sin(math.pi / 5), t * math.cos(math.pi / 5) - d)
        for k in range(5):
            b = math.pi / 2 - math.tau * k / 5
            plum += [(cx + d * math.cos(b) + r * math.cos(b + e), cy + d * math.sin(b) + r * math.sin(b + e)) for e in (w - 2 * w * i / 8 for i in range(8))]
        cx, r = 8.95, 1.55
        six = [(cx + r * math.cos(t), cy + r * math.sin(t)) for t in (math.pi - math.pi * i / 3 for i in range(6))]
        cx = 13.95
        right = [tuple(p)[:2] for p in curve([(x, y, 0) for x, y in ((0.70, 1.52), (0.52, 1.28), (0.50, 1.00), (0.86, 0.62), (1.14, 0.05), (1.06, -0.55), (0.62, -1.15), (0.60, -1.36), (0.74, -1.52))], 22)]
        vase = [(cx - x, cy + y) for x, y in right[::-1]] + [(cx + x, cy + y) for x, y in right]
        return dict(plum=plum, fan=fan, six=six, vase=vase)

    def wall():
        V = side(0, A)
        a0 = math.asin((FOOT - MID[1]) / OPEN)
        n = 44
        gate = [(MID[0] + OPEN * math.cos(t), MID[1] + OPEN * math.sin(t)) for t in (math.pi - a0 - (math.pi - 2 * a0) * i / n for i in range(n + 1))]
        win = shapes()
        k = 46
        right = [(6.9 + (A - 6.9) * i / k, wave(6.9 + (A - 6.9) * i / k)) for i in range(k + 1)]
        outline = [(-A, FLOOR_Y), (A, FLOOR_Y)] + right[::-1] + [(6.9, 7.5), (-6.9, 7.5)] + [(-x, y) for x, y in right]
        S.face(LIME, V, outline, 0.0, [offset(gate, 0.05), *(ring(w, 0.05) for w in win.values())])
        reveal(S, GRANITE, V, gate, 0.0, -0.9, 0.05)
        # round the gate: a gilt bead, a band of carving, a roll of green glaze
        T = V.at(*MID, 0.0, pitch=math.pi / 2)
        arc = (math.radians(-237), math.radians(57))
        P.lathe(GILT, T, [(3.86, 0.05)] + round_(3.77, 0.06, 0.09, 0, 180, 6) + [(3.68, 0.0)], seg=60, arc=arc)
        S.lathe(CARVED, T, [(4.20, 0.06), (3.84, 0.06)], seg=60, arc=arc)
        P.lathe(JADE, T, [(4.42, 0.0)] + round_(4.30, 0.05, 0.12, 0, 180, 6) + [(4.18, 0.05)], seg=60, arc=arc)
        # its threshold, and the step down into the street
        S.block(GRANITE, V, -2.05, 2.05, FLOOR_Y, FOOT, -1.0, 0.50, 0.05, 'x', 'y-')
        S.block(GRANITE, V, -2.6, 2.6, FLOOR_Y, FLOOR_Y + 0.11, 0.42, 1.95, 0.04, 'x', 'y-z-')
        # the foot of the wall: granite, then old brick up to a moulding that stops at the gate's ring
        for s in (-1, 1):
            x0, x1 = (-A, -2.05) if s < 0 else (2.05, A)
            S.bar(GRANITE, V, [(0.17, FLOOR_Y), (0.17, -1.20), (0.11, -1.12), (0.0, -1.10)], x0, x1)
            e = [(4.34 * math.cos(t), MID[1] + 4.34 * math.sin(t)) for t in (math.asin((-1.12 - MID[1]) / 4.34) + (math.asin((0.36 - MID[1]) / 4.34) - math.asin((-1.12 - MID[1]) / 4.34)) * i / 6 for i in range(7))]
            out = [(A, -1.12), (A, 0.36)] + e[::-1]
            S.face(BRICK, V, [(s * x, y) for x, y in out], 0.055)
            b0, b1 = (-A, -4.0) if s < 0 else (4.0, A)
            S.bar(GRANITE, V, [(0.055, 0.34), (0.12, 0.36), (0.14, 0.42), (0.12, 0.50), (0.05, 0.54), (0.0, 0.56)], b0, b1)
            # drum stones beside the gate
            T = V.at(s * 2.62, 0, 0.62)
            S.block(GRANITE, T, -0.34, 0.34, FLOOR_Y, -1.02, -0.62, 0.52, 0.04, 'z', 'y-z-')
            U = T.at(0, -0.44, -0.02, roll=math.pi / 2)
            P.lathe(GRANITE, U, [(0.0, -0.19), (0.44, -0.19), (0.52, -0.17), (0.60, -0.10), (0.60, 0.10), (0.52, 0.17), (0.44, 0.19), (0.0, 0.19)], seg=26, hard=30)
            for f in (-1, 1):
                P.lathe(CARVED.stain(0.80), U, [(0.42, f * 0.195), (0.0, f * 0.215)][::1 if f > 0 else -1], seg=26)
                for i in range(18):
                    b = math.tau * i / 18
                    P.ball(GRANITE, U, 0.545 * math.cos(b), f * 0.145, 0.545 * math.sin(b), 0.030, 5, 4)
        # a small cornice under the coping, and the coping's green tiles
        for s in (-1, 1):
            m = 30
            xs = [s * (6.7 + (A - 6.7) * i / m) for i in range(m + 1)]
            prof = [(0.0, -0.46), (0.09, -0.42), (0.09, -0.30), (0.20, -0.22), (0.20, -0.08), (0.34, 0.0), (0.42, 0.02)]
            c, j = S.chart(0.8), S.jit()
            for p, q, np_, nq, sp, sq in segments(prof, 1):
                for a, b in zip(xs, xs[1:]):
                    uv = [(a, sp), (b, sp), (b, sq), (a, sq)]
                    S.poly(LIME.stain((0.98, 0.94, 0.86)), V, [(a, wave(a) + p[1], p[0]), (b, wave(b) + p[1], p[0]), (b, wave(b) + q[1], q[0]), (a, wave(a) + q[1], q[0])], [(0, np_[1], np_[0])] * 2 + [(0, nq[1], nq[0])] * 2, [(u + j[0], v + j[1]) for u, v in uv], c, uv)
            at = lambda x, t: (wave(x) + 0.04 + 0.66 * t, 0.50 - 0.92 * t)
            roof(V, min(xs), max(xs), at, 0.40, 0.125, 1, 4)
            top = [(x, wave(x) + 0.82, -0.42) for x in xs]
            P.tube(TILE, V, top, 0.15, 7)
            P.tube(JADE, V, [(x, y - 0.17, z + 0.10) for x, y, z in top], 0.055, 5)
        # the windows: a moulded ring, the depth of the wall, a lattice
        for name, w in win.items():
            rim(S, GRANITE.stain((1.10, 1.06, 0.98)), V, w, [(0.26, 0.0), (0.26, 0.05), (0.22, 0.10), (0.15, 0.10), (0.12, 0.06), (0.05, 0.05), (0.04, -0.02)])
            reveal(S, LIME, V, w, 0.0, -0.9, 0.05, closed=True)
            x0, x1, y0, y1 = min(p[0] for p in w), max(p[0] for p in w), min(p[1] for p in w), max(p[1] for p in w)
            if name == 'six':
                q = 7
                for i in range(q):                              # balusters of glazed bamboo
                    x = x0 + (x1 - x0) * (i + 0.5) / q
                    h = (y1 - y0) / 2 * min(1.0, 2 - 2 * abs(x - (x0 + x1) / 2) / ((x1 - x0) / 2)) + 0.05
                    y = (y0 + y1) / 2
                    prof, seg = [], 0.52
                    z = -h
                    while z < h - 0.01:
                        prof += [(0.105, z), (0.135, z + 0.03), (0.105, z + 0.06), (0.112, z + seg * 0.5)]
                        z += seg
                    prof.append((0.105, h))
                    P.lathe(JADE, V, prof, x, y, -0.42, 9, hard=60)
            elif name == 'plum':
                cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
                screen(P, JADE, V, combs(cx - 1.8, cx + 1.8, cy - 1.75, cy + 1.75, 0.60), -0.36, 0.12, 0.10, 0.0, lambda x, y: math.hypot(x - cx, y - cy) < 1.75)
            else:
                screen(P, M('plain', '#8a2418', 0.32), V, ice(x0 - 0.1, x1 + 0.1, y0 - 0.1, y1 + 0.1, 0.50 if name == 'fan' else 0.46, rnd), -0.36, 0.12, 0.085, 0.0)

    def porch():
        """The little roof before the gate, on two red columns that bear the couplet."""
        V = side(0, A)
        z = 0.85
        for s, name in ((-1, 'line1'), (1, 'line0')):
            x = s * 5.6
            pillar(V, x, z, FLOOR_Y, 6.22, 0.30, at=(1.05, 1.19, 4.58, 4.72))
            u0, v0, u1, v1 = PLACES[name]
            P.lathe(M('art', rough=0.30), V, [(0.335, 1.15), (0.335, 4.62)], x, 0, z, 12, arc=(math.radians(27), math.radians(153)), region=(u1, v0, u0, v1))
            for y in (1.12, 4.65):
                P.lathe(LEAF, V, [(0.32, -0.035), (0.36, -0.02), (0.36, 0.02), (0.32, 0.035)], x, y, z, 12, arc=(math.radians(25), math.radians(155)))
            brace(V, x - s * 0.24, 6.20, z, -s, 0.92)
            brace(V, x + s * 0.24, 6.20, z, s, 0.62)
            S.block(REDWOOD, V, x - 0.15, x + 0.15, 6.22, 6.78, 0.0, z - 0.17, 0.02, 'z', 'z-z+')
            T = V.at(s * 4.42, 5.05, 1.02)
            with R.moving(kind='swing', at=(s * 4.42, 6.2, -A + 1.02), axis=(1.0, 0.0, 0.3), amp=0.04, beat=5.7 + s * 0.4):
                q = lantern(T, 'red', 0.52, 0.86, 16, 8, 0.7)
                wire([(s * 4.42, 5.05 + q, -A + 1.02), (s * 4.42, 6.2, -A + 1.02)], 0.02)
            R.halo(V, (s * 4.42, 5.05, 1.1), 3.0, '#b0481c')
            R.lamp(V, (s * 4.42, 5.05, 1.02), '#ff9a50', 60, 0.45)
        lintel(V, -6.3, 6.3, 6.22, 6.92, z, 2, cuts=(0, 0.025, 0.20, 0.35, 0.65, 0.80, 0.975, 1))
        for x, y0, y1 in ((-6.3, 6.22, 6.92), (6.3, 6.22, 6.92)):
            P.block(GILT, V, x - 0.06, x + 0.06, y0 - 0.03, y1 + 0.03, z - 0.20, z + 0.20, 0.02, 'y', '')
        # the board: 'to ask the moon in'
        T = V.at(0, 6.10, z + 0.30, pitch=0.16)
        S.frame(GILT, T, -1.16, 1.16, -0.04, 0.98, [(0.0, 0.0), (0.0, 0.09), (0.05, 0.12), (0.11, 0.08), (0.12, 0.03)])
        pic(P, T, 'plaque', -1.05, 1.05, 0.07, 0.87, 0.035, 0.35)
        P.quad(DARK, T, (-1.16, -0.04, 0.0), (1.16, -0.04, 0.0), (1.16, 0.98, 0.0), (-1.16, 0.98, 0.0), None, (0, 0, -1))

        def at(x, s):
            q = (abs(x) / 7.2) ** 4
            y0, y1 = 7.00 + 0.55 * q, 8.05 + 0.80 * q
            return y0 + (y1 - y0) * (0.62 * s + 0.38 * s * s), 1.35 - 1.8 * s
        roof(V, -7.2, 7.2, at, 0.40, 0.13, 3, 4)
        top = lambda x: at(x, 1.0)[0]
        # under it: boards and round rafters
        n = 28
        for i in range(n):
            a, b = -7.2 + 14.4 * i / n, -7.2 + 14.4 * (i + 1) / n
            lo, hi = (lambda x, s: at(x, s)[0] - 0.07), 0.62
            P.poly(REDWOOD, V, [(a, lo(a, 0), 1.33), (b, lo(b, 0), 1.33), (b, lo(b, hi), 1.35 - 1.8 * hi), (a, lo(a, hi), 1.35 - 1.8 * hi)], (0, -1, 0.4))
            x = (a + b) / 2
            P.tube(GILT if i % 2 else JADE, V, [(x, lo(x, 0) - 0.06, 1.24), (x, lo(x, hi) - 0.06, 1.35 - 1.8 * hi)], 0.055, 6, caps=True)
        S.sheet(REDWOOD, V, -7.0, 7.0, 6.92, 7.35, z - 0.05, (), 'x')
        # the ridge: porcelain flowers on it, forked tails at its ends
        k = 24
        u0, v0, u1, v1 = PLACES['ridge']
        zr = -0.45
        for i in range(k):
            a, b = -7.2 + 14.4 * i / k, -7.2 + 14.4 * (i + 1) / k
            ua, ub = (u0 + (u1 - u0) * ((i % 8) + e) / 8 for e in (0, 1))
            for z_, nz in ((zr + 0.16, 1), (zr - 0.16, -1)):
                P.poly(M('art', rough=0.25), V, [(a, top(a) - 0.05, z_), (b, top(b) - 0.05, z_), (b, top(b) + 0.50, z_), (a, top(a) + 0.50, z_)], (0, 0, nz), [(ua, v0), (ub, v0), (ub, v1), (ua, v1)])
            P.poly(JADE, V, [(a, top(a) + 0.50, zr - 0.16), (b, top(b) + 0.50, zr - 0.16), (b, top(b) + 0.50, zr + 0.16), (a, top(a) + 0.50, zr + 0.16)], (0, 1, 0))
        P.tube(TILE, V, [(-7.2 + 14.4 * i / k, top(-7.2 + 14.4 * i / k) + 0.55, zr) for i in range(k + 1)], 0.13, 8)
        for s in (-1, 1):
            y = top(7.2) + 0.40
            for dz in (-0.13, 0.13):
                horn(P, TILE, V, [(s * 6.9, y - 0.1, zr + dz * 0.4), (s * 7.6, y + 0.14, zr + dz), (s * 8.2, y + 0.52, zr + dz * 1.9), (s * 8.55, y + 0.95, zr + dz * 2.6)], (0.17, 0.10, 0.03), 7, 9)
            gable = [(1.35 - 1.8 * q, at(7.2, q)[0]) for q in (0, 0.33, 0.66, 1.0)]
            for (za, ya), (zb, yb) in zip(gable, gable[1:]):
                for f in (-1, 1):
                    P.poly(GILT, V, [(s * 7.25 + f * 0.05, ya - 0.34, za), (s * 7.25 + f * 0.05, yb - 0.34, zb), (s * 7.25 + f * 0.05, yb + 0.10, zb), (s * 7.25 + f * 0.05, ya + 0.10, za)], (f, 0, 0))
            u0_, v0_, u1_, v1_ = PLACES['dragon']
            w, h = 2.7, 1.35
            x = s * 3.05
            y = top(3.0) + 0.60
            uv = [(u0_, v0_), (u1_, v0_), (u1_, v1_), (u0_, v1_)] if s < 0 else [(u1_, v0_), (u0_, v0_), (u0_, v1_), (u1_, v1_)]
            P.poly(M('paint', rough=0.3), V, [(x - w / 2, y, zr), (x + w / 2, y, zr), (x + w / 2, y + h, zr), (x - w / 2, y + h, zr)], (0, 0.2, 1), uv)
        pic(P, V, 'pearl', -0.42, 0.42, top(0) + 0.60, top(0) + 1.51, zr, 0.3, slot='paint', nrm=(0, 0.2, 1))
        # what lights it all: a lamp hidden behind the beam, and two that wash the wall
        R.area(V, (0, 6.1, 0.55), (0, 2.0, 0.0), '#ffd9a4', 120, 9.6, 0.3)
        R.area(V, (0, 7.75, 2.3), (0, 9.2, zr), '#ffdcae', 130, 11.0, 0.3)
        R.area(V, (0, 5.4, 2.2), (0, 6.6, z), '#ffe2bc', 46, 7.0, 0.3)

    def garden():
        V = side(0, A)
        for s in (-1, 1):                                       # lamps under the coping
            R.area(V, (s * 11.6, 6.0, 0.62), (s * 11.6, 1.6, -0.1), '#ffe0b4', 170, 8.8, 0.12)
        for s in (-1, 1):
            kumquat(V.at(s * 4.25, FLOOR_Y, 1.55), 1.0)
        for x, z, c, k, m in ((-7.3, 1.2, '#e2587c', 1.05, JADE), (-10.9, 1.1, '#f1dfd8', 0.95, COBALT), (-12.2, 1.6, '#c9283a', 1.10, JADE), (7.4, 1.25, '#f1dfd8', 1.05, JADE), (10.8, 1.1, '#e2587c', 1.0, COBALT), (12.3, 1.55, '#c9283a', 1.05, JADE)):
            peonies(V.at(x, FLOOR_Y, z), c, k, m)
        drum_stool(V.at(-9.0, FLOOR_Y, 1.75), COBALT)
        drum_stool(V.at(9.1, FLOOR_Y, 1.75), JADE)
        for s in (-1, 1):
            T = V.at(s * 16.6, FLOOR_Y, 1.35)
            S.block(GRANITE, T, -1.35, 1.35, 0.0, 0.42, -1.1, 0.95, 0.05, 'x', 'y-z-')
            P.quad(M('plain', '#20160e', 1.0), T, (-1.2, 0.425, 0.82), (1.2, 0.425, 0.82), (1.2, 0.425, -1.0), (-1.2, 0.425, -1.0), None, (0, 1, 0))
            bamboo(T.at(0, 0.4, -0.15), 9, 0.95, 6.6, 34)
            for i in range(3):
                P.ball(GRANITE.stain(0.85), T, -0.9 + 0.75 * i, 0.46, 0.62, 0.22, 9, 5, 0.7)
            R.area(T, (0.0, 0.6, 1.2), (-s * 0.4, 4.6, -0.2), '#ffe2a8', 60, 1.6, 0.3)

    # ---------------------------------------------------------------- the arcades

    def tiled(V, x0, x1, z0, z1, y, t, tint='#a5583a', m=None):
        """A floor of square clay tiles, no two quite alike, with dark joints."""
        S.quad(M('plain', '#3a2a22', 1.0), V, (x0, y - 0.012, z1), (x1, y - 0.012, z1), (x1, y - 0.012, z0), (x0, y - 0.012, z0), None, (0, 1, 0))
        c, j = S.chart(0.8), S.jit()
        nx, nz = max(1, round((x1 - x0) / t)), max(1, round((z1 - z0) / t))
        a, b, g = (x1 - x0) / nx, (z1 - z0) / nz, 0.018
        base = m or M('plaster', tint, 0.62)
        for i in range(nx):
            for k in range(nz):
                p = [(x0 + i * a + g, z0 + k * b + b - g), (x0 + i * a + a - g, z0 + k * b + b - g), (x0 + i * a + a - g, z0 + k * b + g), (x0 + i * a + g, z0 + k * b + g)]
                e = rnd.uniform(0, 30)
                S.poly(base.stain(rnd.uniform(0.82, 1.12)), V, [(x, y, z) for x, z in p], (0, 1, 0), [(x + j[0] + e, z + j[1]) for x, z in p], c, p)

    def soffit(V, x0, x1, at, hi, z1, step=0.62):
        """Boards and round rafters under an eave."""
        n = round((x1 - x0) / step)
        w = (x1 - x0) / n
        c = P.chart(0.6)
        a, b = at(0, 0.0), at(0, hi)
        P.quad(REDWOOD, V, (x0, a[0] - 0.07, a[1] - 0.02), (x1, a[0] - 0.07, a[1] - 0.02), (x1, b[0] - 0.07, b[1]), (x0, b[0] - 0.07, b[1]), 'y', (0, -1, 0.4), c)
        for i in range(n):
            x = x0 + (i + 0.5) * w
            P.tube(GILT if i % 2 else JADE, V, [(x, a[0] - 0.13, a[1] - 0.10), (x, b[0] - 0.13, b[1])], 0.055, 6, caps=True)

    def slope(x, s):
        return EAVE + (RIDGE - EAVE) * (0.62 * s + 0.38 * s * s), 1.0 - 3.4 * s

    def arcade(k, bays, deep=DEEP):
        """A covered walk along one side of the court: columns, a painted beam, a tiled roof; `bays` furnish it. `far` is the way to
        the garden wall, or 0 along the house, whose roof meets both the others."""
        V = side(k, A)
        far = {2: 1, 4: 0, 6: -1}[k]
        lo, hi = (-A - 0.7 if far < 0 else -20.6), (A + 0.7 if far > 0 else 20.6)
        S.block(GRANITE, V, -A, A, FLOOR_Y, STEP, -0.62, 0.24, 0.05, 'x', 'x-x+y-z-')
        tiled(V, -A, A, -deep, -0.62, STEP - 0.004, 0.93)
        for x in (-15.4, -5.6, 5.6, 15.4):
            pillar(V, x, -0.18, STEP, 6.35)
            for s in (-1, 1):
                brace(V, x + s * 0.27, 6.33, -0.18, s, 0.86)
            S.block(REDWOOD, V, x - 0.16, x + 0.16, 5.9, 6.72, -deep, -0.4, 0.03, 'z', 'z-z+y+')
        lintel(V, -A, A, 6.33, 6.98, -0.18, 7)
        S.sheet(REDWOOD, V, -A, A, 6.98, 7.75, -0.20, (), 'x')
        soffit(V, max(lo, -17.2 if far >= 0 else lo + 0.1), min(hi, 17.2 if far <= 0 else hi - 0.1), slope, 0.34, 0)
        low = lambda x: max(0.0, (abs(x) - 17.2) / 3.4) if far == 0 or far * x < 0 else 0.0
        wide = lambda s: (lo if far < 0 else -17.2 - 3.4 * s, hi if far > 0 else 17.2 + 3.4 * s)
        roof(V, lo, hi, slope, 0.40, 0.13, 2, 3, low, wide)
        P.tube(TILE, V, [(lo, RIDGE + 0.12, -2.42), (hi, RIDGE + 0.12, -2.42)], 0.17, 8)
        P.quad(JADE, V, (lo, RIDGE - 0.06, -2.34), (hi, RIDGE - 0.06, -2.34), (hi, RIDGE + 0.08, -2.34), (lo, RIDGE + 0.08, -2.34), None, (0, 0, 1))
        S.quad(PINE.stain((0.80, 0.62, 0.50)), V, (-A, 6.72, -0.35), (A, 6.72, -0.35), (A, 6.72, -deep), (-A, 6.72, -deep), 'y', (0, -1, 0))
        for x in (-10.5, 0.0, 10.5):
            S.block(REDWOOD, V, x - 0.11, x + 0.11, 6.42, 6.72, -deep, -0.4, 0.02, 'z', 'z-z+y+')
        # the walls inside: brick to the height of a chair, lime above
        W = V.at(0, 0, -deep)
        spans = ((-A, A),) if far else ((-A, -2.62), (2.62, A))
        S.sheet(LIME, W, -A, A, 0.52, 6.72, 0.0, () if far else ((-2.5, 2.5, 0.0, 5.05),), 'x')
        for x0, x1 in spans:
            S.sheet(BRICK, W, x0, x1, STEP, 0.40, 0.055, (), 'x')
            S.bar(GRANITE, W, [(0.055, 0.38), (0.12, 0.40), (0.14, 0.46), (0.12, 0.54), (0.0, 0.60)], x0, x1)
        for s in (-1, 1):
            E = V.at(s * A, 0, -deep / 2, yaw=-s * math.pi / 2)
            S.sheet(LIME, E, -deep / 2, deep / 2, 0.52, 7.4, 0.0, (), 'x')
            S.sheet(BRICK, E, -deep / 2, deep / 2, STEP, 0.40, 0.055, (), 'x')
            S.bar(GRANITE, E, [(0.055, 0.38), (0.12, 0.40), (0.14, 0.46), (0.12, 0.54), (0.0, 0.60)], -deep / 2, deep / 2)
        R.area(V, (0, 7.05, 2.1), (0, 8.4, -1.2), '#ffd9b0', 170, 30.0, 0.3)
        bays(V, W, far)

    def shade(T, k=1.0, m=None, power=52, drop=2.4):
        """A lamp of green enamel over a counter; T is at its rim."""
        m = m or M('plain', '#1f5a3e', 0.22)
        P.lathe(m, T, [(0.60, 0.0), (0.585, 0.045), (0.36, 0.20), (0.15, 0.28), (0.12, 0.42), (0.0, 0.45)], seg=18, k=k, hard=50)
        P.lathe(glow('#ffe6bc', 1.7), T, [(0.0, 0.13), (0.55, 0.035)], seg=18, k=k)
        P.ball(glow('#fff2d6', 3.0), T, 0, -0.01, 0, 0.13 * k, 9, 6)
        P.tube(IRON, T, [(0, 0.44 * k, 0), (0, drop, 0)], 0.016, 4)
        R.lamp(T, (0, -0.10, 0), '#ffcf92', power, 0.16)
        R.halo(T, (0, 0.0, 0.05), 2.4 * k, '#ffb870')

    def steamer(T, x, y, z, r=0.42, n=2, lid=True):
        """Bamboo baskets one on the other; an open one has buns in it."""
        for i in range(n):
            P.lathe(BAMBOO, T, [(r * 0.96, 0.0), (r, 0.02), (r, 0.20), (r * 0.94, 0.22)], x, y + i * 0.235, z, 14, hard=40)
            for h in (0.045, 0.165):
                P.lathe(BAMBOO.stain(0.72), T, [(r * 1.004, h - 0.016), (r * 1.03, h), (r * 1.004, h + 0.016)], x, y + i * 0.235, z, 14)
        t = y + n * 0.235
        if lid:
            P.lathe(BAMBOO, T, [(r * 1.02, -0.02), (r * 1.03, 0.05), (r * 0.8, 0.10), (r * 0.3, 0.14), (0.0, 0.145)], x, t, z, 14, hard=60)
            P.tube(BAMBOO.stain(0.72), T, [(x - 0.10, t + 0.12, z), (x - 0.06, t + 0.20, z), (x + 0.06, t + 0.20, z), (x + 0.10, t + 0.12, z)], 0.018, 5)
        else:
            P.lathe(M('plain', '#e9dfc4', 0.9), T, [(0.0, -0.10), (r * 0.93, -0.10)][::-1], x, t, z, 14)
            for i in range(6):
                a, q = math.tau * i / 5, (0.0 if i == 5 else r * 0.56)
                P.lathe(M('plain', '#f3ece0', 0.5), T, [(0.10, 0.0), (0.135, 0.05), (0.11, 0.11), (0.04, 0.15), (0.0, 0.14)], x + q * math.cos(a), t - 0.095, z + q * math.sin(a), 8, hard=70)

    def bowl(T, x, y, z, k=1.0, m=CHINA, inside='#f3f0e6', full=None):
        P.lathe(m, T, [(0.0, 0.0), (0.10, 0.0), (0.11, 0.03), (0.20, 0.10), (0.25, 0.19), (0.235, 0.19), (0.17, 0.10), (0.0, 0.05)], x, y, z, 9, k, 50)
        P.lathe(COBALT, T, [(0.234, 0.145), (0.251, 0.180)], x, y, z, 9, k)
        if full:
            P.lathe(M('plain', full, 0.25), T, [(0.0, 0.155), (0.222, 0.155)][::-1], x, y, z, 9, k)

    def seat(T, c='#b3241c', h=1.32):
        """A round stool."""
        P.lathe(M('plain', c, 0.28), T, [(0.0, h - 0.11), (0.34, h - 0.11), (0.375, h - 0.06), (0.36, h), (0.28, h + 0.02), (0.0, h + 0.02)], seg=18, hard=50)
        for i in range(4):
            a = math.pi / 4 + i * math.pi / 2
            P.tube(STEEL, T, [(0.24 * math.cos(a), h - 0.10, 0.24 * math.sin(a)), (0.36 * math.cos(a), 0.0, 0.36 * math.sin(a))], 0.030, 6)
        P.tube(STEEL, T, [(0.315 * math.cos(t), 0.40, 0.315 * math.sin(t)) for t in (math.tau * i / 14 for i in range(14))], 0.020, 5, closed=True)

    def haws(T, n=13):
        """Sugared haws on sticks, stuck in a bundle of straw on a pole."""
        P.tube(BAMBOO, T, [(0, 0, 0), (0, 1.0, 0)], 0.035, 6)
        P.lathe(M('mat', '#e8c884', 1.0, dens=1.0), T, [(0.0, 0.92), (0.15, 0.94), (0.19, 1.05), (0.19, 1.62), (0.13, 1.72), (0.0, 1.74)], seg=12)
        for y in (1.10, 1.56):
            P.lathe(M('plain', '#a02a1c', 0.8), T, [(0.19, -0.02), (0.205, 0.0), (0.19, 0.02)], 0, y, 0, 12)
        for i in range(n):
            a, y = i * 2.4, 1.12 + 0.46 * ((i * 5) % n) / n
            d = Vector((math.cos(a) * 0.80, 0.60, math.sin(a) * 0.80))
            o = Vector((math.cos(a) * 0.17, y, math.sin(a) * 0.17))
            P.tube(BAMBOO, T, [tuple(o), tuple(o + d * 0.62)], 0.010, 4)
            for q in range(4):
                P.ball(M('plain', '#c0141c', 0.08), T, *(o + d * (0.20 + 0.115 * q)), 0.060, 6, 5)

    def crate(T, w, d, kind, seg=(6, 4)):
        """A slatted crate tipped toward you, heaped with one kind of fruit."""
        for i in range(3):
            P.block(PINE, T, -w / 2, w / 2, 0.02 + 0.10 * i, 0.10 + 0.10 * i, d / 2 - 0.03, d / 2, 0.0, 'x', 'z-')
        for s in (-1, 1):
            P.block(PINE, T, s * w / 2 - 0.025, s * w / 2 + 0.025, 0.0, 0.34, -d / 2, d / 2 + 0.01, 0.0, 'z', 'z-')
        P.quad(DARK, T, (-w / 2, 0.10, d / 2 - 0.03), (w / 2, 0.10, d / 2 - 0.03), (w / 2, 0.14, -d / 2), (-w / 2, 0.14, -d / 2), None, (0, 1, 0))
        if kind == 'pine':
            for i in range(3):
                x = (i - 1) * w * 0.31
                U = T.at(x, 0.24, 0.10, pitch=1.15, yaw=rnd.uniform(-0.2, 0.2))
                P.lathe(M('gypsum', '#d8902a', 0.55, fine=2.2), U, [(0.0, -0.30), (0.12, -0.28), (0.19, -0.14), (0.205, 0.02), (0.18, 0.17), (0.10, 0.27), (0.0, 0.29)], seg=10, hard=70)
                for q in range(9):
                    b, e = q * 2.4, 0.10 + 0.045 * (q % 4)
                    c, n = math.cos(b), math.sin(b)
                    P.poly(M('leaf', (0.16, 0.36, 0.18), 0.5), U, [(c * 0.03 - n * 0.035, 0.27, n * 0.03 + c * 0.035), (c * 0.03 + n * 0.035, 0.27, n * 0.03 - c * 0.035), (c * (0.10 + e * 0.5), 0.60 - e, n * (0.10 + e * 0.5))], (c, 0.3, n))
            return
        if kind == 'banana':
            for i in range(3):
                for q in range(5):
                    x = (i - 1) * w * 0.31 + (q - 2) * 0.075
                    horn(P, M('plain', '#ecc02a', 0.45), T, [(x * 0.96, 0.44, -0.22), (x, 0.36, -0.02), (x * 1.02, 0.22, 0.12), (x * 1.04, 0.20, 0.28)], (0.03, 0.055, 0.05, 0.02), 6, 6)
            return
        c, r, sy, c2 = dict(mango=('#e8952a', 0.150, 0.82, '#d84a26'), dragon=('#cf2a62', 0.155, 1.15, '#e2487c'), apple=('#c22438', 0.130, 1.05, '#e0586a'), guava=('#9fc04a', 0.150, 1.0, '#c2d46a'), orange=('#ee8420', 0.140, 0.95, '#f29a2e'), melon=('#2f6a34', 0.200, 1.0, '#3f7e3e'))[kind]
        nx, nz = max(2, int(w / (2.05 * r))), max(2, int((d - 0.1) / (2.0 * r)))
        for j in range(nz):
            for i in range(nx - (j % 2)):
                x = -w / 2 + r + 0.03 + (w - 2 * r - 0.06) * (i + 0.5 * (j % 2)) / (nx - 1)
                z = d / 2 - r - 0.05 - j * r * 1.9
                y = 0.27 + 0.10 * j + rnd.uniform(-0.015, 0.02)
                P.ball(M('plain', (c, c2)[rnd.random() < 0.35], 0.28), T, x, y, z, r, *seg, sy)
                if kind == 'dragon':
                    for q in range(5):
                        b = q * 1.3
                        P.poly(M('leaf', (0.42, 0.62, 0.20), 0.5), T, [(x + 0.10 * math.cos(b), y + 0.08, z + 0.10 * math.sin(b)), (x + 0.10 * math.cos(b + 0.6), y + 0.08, z + 0.10 * math.sin(b + 0.6)), (x + 0.19 * math.cos(b + 0.3), y + 0.24, z + 0.19 * math.sin(b + 0.3))], (math.cos(b), 0.6, math.sin(b)))

    def grille(V, w, h):
        """An old window of Taipei: warm panes, and before them iron bent into waves, a sun and a mountain."""
        P.quad(glow('#ffa646', 1.35), V, (-w / 2, 0, -0.30), (w / 2, 0, -0.30), (w / 2, h, -0.30), (-w / 2, h, -0.30), None, (0, 0, 1))
        S.frame(REDWOOD, V, -w / 2 - 0.16, w / 2 + 0.16, -0.16, h + 0.16, [(0.0, 0.0), (0.0, 0.10), (0.04, 0.13), (0.13, 0.13), (0.16, 0.08), (0.17, -0.30)])
        for x in (-w / 6, w / 6):
            P.block(REDWOOD, V, x - 0.045, x + 0.045, 0.0, h, -0.28, -0.20, 0.0, 'y', 'z-y-y+')
        P.block(REDWOOD, V, -w / 2, w / 2, h * 0.70 - 0.04, h * 0.70 + 0.04, -0.28, -0.20, 0.0, 'x', 'z-x-x+')
        z, m = 0.05, M('plain', '#1f3a34', 0.4)
        bar_ = lambda pts, r=0.020, closed=False: P.tube(m, V, [(x, y, z) for x, y in pts], r, 5, closed=closed)
        n = 9
        for i in range(1, n):
            x = -w / 2 + w * i / n
            bar_([(x, 0.0), (x, h)], 0.019)
        cx, cy, q = w * 0.17, h * 0.66, h * 0.19
        bar_([(cx + q * math.cos(t), cy + q * math.sin(t)) for t in (math.tau * i / 20 for i in range(20))], 0.024, True)
        for i in range(12):
            t = math.tau * i / 12
            bar_([(cx + q * 1.12 * math.cos(t), cy + q * 1.12 * math.sin(t)), (cx + q * 1.42 * math.cos(t), cy + q * 1.42 * math.sin(t))], 0.016)
        bar_([(-w / 2, h * 0.34), (-w * 0.30, h * 0.72), (-w * 0.17, h * 0.50), (-w * 0.05, h * 0.62), (w * 0.12, h * 0.34)], 0.026)
        for j in range(2):
            for i in range(6):
                x, y = -w / 2 + w * (i + 0.5) / 6, h * (0.10 + 0.13 * j)
                e = w / 12
                bar_([(x + e * math.cos(t), y + e * 0.75 * math.sin(t)) for t in (math.pi * k / 7 for k in range(8))], 0.020)
        R.area(V, (0, h / 2, 0.15), (0, h * 0.2, 3), '#ffc480', 34, w, h)

    def long_seat(T, w):
        """A long bamboo seat with a back."""
        for x in (-w / 2, 0.0, w / 2):
            for z, y in ((0.42, 0.92), (-0.42, 2.25)):
                P.tube(BAMBOO, T, [(x, 0, z), (x, y, z - (0.16 if z < 0 else 0.0))], 0.055, 7)
        for i in range(7):
            z = -0.40 + 0.80 * i / 6
            P.tube(BAMBOO, T, [(-w / 2 - 0.08, 0.92, z), (w / 2 + 0.08, 0.92, z)], 0.060, 6)
        for y in (1.42, 2.20):
            z = -0.42 - 0.16 * (y / 2.25)
            P.tube(BAMBOO, T, [(-w / 2 - 0.10, y, z), (w / 2 + 0.10, y, z)], 0.055, 7)
        n = round(w / 0.17)
        for i in range(1, n):
            x = -w / 2 + w * i / n
            P.tube(BAMBOO, T, [(x, 1.42, -0.52), (x, 2.20, -0.575)], 0.022, 4)

    def tea_table(T, r=0.62, h=1.02):
        P.lathe(DARK, T, [(0.0, h - 0.07), (r - 0.03, h - 0.07), (r, h - 0.04), (r - 0.02, h), (0.0, h)], seg=22)
        for i in range(3):
            a = 0.5 + i * math.tau / 3
            horn(P, DARK, T, [(r * 0.6 * math.cos(a), h - 0.06, r * 0.6 * math.sin(a)), (r * 0.72 * math.cos(a), h * 0.5, r * 0.72 * math.sin(a)), (r * 0.62 * math.cos(a), 0.0, r * 0.62 * math.sin(a))], (0.055, 0.035), 6, 5)
        pot = M('plain', '#7a3a24', 0.5)
        P.lathe(pot, T, [(0.0, 0.0), (0.11, 0.0), (0.17, 0.07), (0.175, 0.13), (0.10, 0.20), (0.0, 0.205)], 0.0, h, 0.0, 12, hard=70)
        P.ball(pot, T, 0, h + 0.225, 0, 0.025, 6, 4)
        P.tube(pot, T, [(0.15, h + 0.08, 0), (0.22, h + 0.12, 0), (0.26, h + 0.18, 0)], 0.022, 5)
        P.tube(pot, T, [(-0.14, h + 0.15, 0), (-0.23, h + 0.14, 0), (-0.22, h + 0.06, 0), (-0.15, h + 0.05, 0)], 0.016, 5)
        for a in (0.8, 2.2, 4.0):
            P.lathe(CHINA, T, [(0.0, 0.0), (0.04, 0.0), (0.065, 0.06), (0.058, 0.06), (0.0, 0.015)], 0.36 * math.cos(a), h, 0.36 * math.sin(a), 9)

    def snacks(V, W, far):
        """On your left: the counter of an old snack shop, with a fruit stand to one side of it and a bench under a window to the
        other."""
        y, w, t = STEP, 4.55, STEP + 1.98
        z0, z1 = -1.80, -0.66
        S.block(REDWOOD, V, -w, w, y, t - 0.09, z0, z1, 0.03, 'x', 'y-y+')
        for i in range(14):
            for j in range(2):
                x = -4.24 + 0.6057 * i
                pic(P, V, 'tile%d' % ((i * 2 + j * 3) % 6), x, x + 0.59, y + 0.42 + 0.61 * j, y + 1.01 + 0.61 * j, z1 + 0.012, 0.18)
        S.block(STEEL, V, -w - 0.08, w + 0.08, t - 0.09, t, z0 - 0.05, z1 + 0.12, 0.02, 'x', '')
        zc = -1.12
        steamer(V, -3.95, t, zc - 0.05, 0.44, 3)
        steamer(V, -3.02, t, zc + 0.05, 0.42, 2, False)
        R.steam(V, (-3.02, t + 0.45, zc), 2.0, 0.55, 0.75, '#e8d2bc')
        haws(V.at(-1.95, t, zc - 0.25))
        # the griddle with oysters and egg, and three plates of them
        P.lathe(M('plain', '#2a2a2c', 0.35, 0.8), V, [(0.0, 0.0), (0.74, 0.0), (0.80, 0.07), (0.77, 0.07), (0.72, 0.025), (0.0, 0.025)], -0.62, t, zc, 26)
        for a, b in ((-0.88, -0.10), (-0.34, 0.12), (-0.62, 0.30)):
            P.lathe(M('plain', '#e0a838', 0.35), V, [(0.27, 0.0), (0.24, 0.035), (0.12, 0.05), (0.0, 0.045)], a, t + 0.027, zc + b, 13)
            for i in range(7):
                e = i * 2.4
                P.ball(M('plain', ('#4a7a34', '#8a8f86')[i % 2], 0.35), V, a + 0.05 * (1 + i % 3) * math.cos(e), t + 0.078, zc + b + 0.05 * (1 + i % 3) * math.sin(e), 0.030, 5, 3, 0.7)
        R.steam(V, (-0.62, t + 0.1, zc), 1.7, 0.6, 0.55, '#e8d2bc')
        for i, x in enumerate((0.62, 1.30, 1.98)):
            z = z1 - 0.24 - 0.10 * (i % 2)
            P.lathe(CHINA, V, [(0.0, 0.0), (0.18, 0.0), (0.30, 0.045), (0.295, 0.055), (0.17, 0.018), (0.0, 0.016)], x, t, z, 20)
            u0, v0, u1, v1 = PLACES['dish']
            e = 0.285
            P.poly(M('paint', rough=0.3), V, [(x - e, t + 0.052, z + e), (x + e, t + 0.052, z + e), (x + e, t + 0.052, z - e), (x - e, t + 0.052, z - e)], (0, 1, 0), [(u0, v0), (u1, v0), (u1, v1), (u0, v1)])
        for i, c in enumerate(('#b02018', '#3a1a10', '#d8a030')):
            P.lathe(M('plain', c, 0.15), V, [(0.0, 0.0), (0.07, 0.0), (0.07, 0.24), (0.03, 0.31), (0.03, 0.36), (0.0, 0.37)], 0.70 + 0.19 * i, t, zc - 0.36, 9, hard=50)
        P.lathe(BAMBOO, V, [(0.0, 0.0), (0.10, 0.0), (0.10, 0.24), (0.09, 0.24), (0.0, 0.05)], 1.36, t, zc - 0.34, 10)
        for i in range(9):
            a = i * 0.7
            P.tube(BAMBOO.stain(0.8), V, [(1.36 + 0.04 * math.cos(a), t + 0.05, zc - 0.34 + 0.04 * math.sin(a)), (1.36 + 0.09 * math.cos(a), t + 0.50, zc - 0.34 + 0.09 * math.sin(a))], 0.009, 4)
        for x, q in ((2.75, 5), (3.02, 4)):
            for i in range(q):
                bowl(V, x + 0.25 * (q == 4), t + 0.062 * i, zc - 0.28, 0.86)
        # the great pot of broth
        P.lathe(STEEL, V, [(0.0, 0.0), (0.56, 0.0), (0.60, 0.04), (0.60, 0.72), (0.64, 0.75), (0.58, 0.75), (0.57, 0.60)], 3.75, t, zc, 26, hard=40)
        P.lathe(M('plain', '#7a3414', 0.12), V, [(0.0, 0.62), (0.58, 0.62)][::-1], 3.75, t, zc, 22)
        P.tube(BAMBOO, V, [(3.55, t + 0.60, zc + 0.1), (3.30, t + 1.35, zc + 0.35)], 0.028, 6)
        for i in range(6):
            P.ball(M('plain', ('#c89050', '#e8d8b8', '#6a3a1a')[i % 3], 0.4), V, 3.75 + 0.33 * math.cos(i * 2.4), t + 0.62, zc + 0.33 * math.sin(i * 2.4), 0.09, 7, 4, 0.7)
        R.steam(V, (3.75, t + 0.8, zc), 2.4, 0.75, 0.95, '#e8d2bc')
        # over it the board of the shop, and three lamps
        T = V.at(0, 4.52, -0.95)
        S.frame(REDWOOD, T, -4.22, 4.22, -0.12, 1.62, [(0.0, -0.18), (0.0, 0.14), (0.05, 0.17), (0.12, 0.13), (0.13, 0.02)])
        shine(P, T, 'header', -4.1, 4.1, 0.0, 1.50, 0.03, emit=1.10)
        S.quad(REDWOOD, T, (-4.2, -0.12, -0.18), (4.2, -0.12, -0.18), (4.2, 1.62, -0.18), (-4.2, 1.62, -0.18), 'x', (0, 0, -1))
        R.area(V, (0, 5.2, -0.60), (0, 2.6, 3.5), '#ffe0b0', 85, 8.0, 1.4)
        for x in (-2.9, 0.0, 2.9):
            shade(V.at(x, 2.95, -1.05), 1.0, power=60, drop=1.45)
        # behind: shelves, and what there is to eat on slips of bamboo
        for y_ in (1.30, 2.45):
            S.block(PINE, W, -4.9, 4.9, y_ - 0.08, y_, 0.0, 0.72, 0.02, 'x', 'z-')
            for x in (-4.6, -1.6, 1.6, 4.6):
                P.block(PINE, W, x - 0.05, x + 0.05, y_ - 0.42, y_ - 0.08, 0.0, 0.52, 0.02, 'y', 'z-y+')
        for y_, first in ((1.30, 0), (2.45, 3)):
            x, i = -4.6, first
            while x < 4.6:
                q = i % 6
                if q in (0, 3):
                    for e in range(3 + i % 3):
                        bowl(W, x, y_ + 0.062 * e, 0.36, 0.95)
                    x += 0.62
                elif q in (1, 4):
                    c = ('#8a2f1c', '#c98a2a', '#3f6a3a')[i % 3]
                    P.lathe(M('plain', c, 0.12), W, [(0.0, 0.0), (0.19, 0.0), (0.21, 0.05), (0.21, 0.48), (0.15, 0.56), (0.0, 0.56)], x, y_, 0.36, 14, hard=50)
                    P.lathe(M('plain', '#b8241c', 0.4), W, [(0.16, 0.555), (0.17, 0.57), (0.17, 0.66), (0.0, 0.67)], x, y_, 0.36, 14, hard=50)
                    x += 0.56
                else:
                    P.lathe(CLAY, W, [(0.0, 0.0), (0.18, 0.0), (0.27, 0.16), (0.26, 0.36), (0.15, 0.48), (0.17, 0.52), (0.0, 0.52)], x, y_, 0.36, 14, hard=50)
                    P.lathe(M('plain', '#b8241c', 0.8), W, [(0.17, 0.49), (0.18, 0.55), (0.10, 0.60), (0.0, 0.60)], x, y_, 0.36, 12)
                    x += 0.66
                i += 1
        for s in (-1, 1):
            pic(P, W, 'slips', s * 2.55 - 2.05, s * 2.55 + 2.05, 3.05, 3.05 + 4.1 * 150 / 400, 0.06, 0.7, slot='paint')
            P.tube(BAMBOO, W, [(s * 2.55 - 2.15, 4.60, 0.05), (s * 2.55 + 2.15, 4.60, 0.05)], 0.035, 6)
        S.block(REDWOOD, W, -4.6, 4.6, STEP, 0.62, 0.0, 1.05, 0.03, 'x', 'z-y-')
        for i in range(5):
            seat(V.at(-3.5 + 1.75 * i, FLOOR_Y, 1.02), '#b3241c')
        # toward the garden wall: a bench under a window of wrought iron
        c = far * 10.5
        grille(W.at(c, 1.28, 0.02), 4.4, 2.9)
        T = V.at(c, STEP, -DEEP + 1.15)
        long_seat(T, 3.8)
        pillow(R, T.at(-1.25, 1.42, -0.28, pitch=-0.16), 0.95, 0.90, M('art', rough=0.95), PLACES['hakka'], 0.15, 7)
        pillow(R, T.at(1.30, 1.42, -0.28, pitch=-0.16, roll=0.10), 0.95, 0.90, M('art', rough=0.95), PLACES['hakka'], 0.15, 7)
        tea_table(V.at(c + 0.3, STEP, -2.35))
        for x, z, m in ((-1.25, -2.1, JADE), (1.85, -2.2, COBALT)):
            drum_stool(V.at(c + x, STEP, z), m)
        for x, k, m in ((-3.6, 1.0, COBALT), (3.7, 0.9, JADE)):
            T = V.at(c + x, STEP, -4.1)
            jar(T, 1.05 * k, m, CHINA, 0.5)
            cards(T, 'bamboo', 0.85, 14, 1.3, 1.17, 1.75, 1.1)
        shade(V.at(c, 4.9, -2.4), 0.9, M('plain', '#e9e2cf', 0.3), 64, 1.8)
        # toward you: fruit, on three steps
        c = -far * 10.5
        kinds = (('mango', 'dragon', 'guava', 'apple'), ('pine', 'orange', 'banana', 'mango'), ('apple', 'pine', 'melon', 'orange'))
        for j in range(3):
            y_, z = STEP + 0.62 + 0.52 * j, -1.05 - 0.92 * j
            S.block(PINE.stain(0.8), V, c - 3.6, c + 3.6, y_ - 0.10, y_, z - 0.46, z + 0.46, 0.02, 'x', '')
            for i in range(4):
                crate(V.at(c - 2.62 + 1.745 * i, y_, z, pitch=0.24), 1.62, 0.92, kinds[j][i])
        for x in (-3.5, 3.5):
            for z in (-0.72, -2.0, -3.2):
                S.block(PINE.stain(0.8), V, c + x - 0.06, c + x + 0.06, STEP, STEP + 0.55 + (0 if z > -1 else 0.52 if z > -2.5 else 1.04), z - 0.06, z + 0.06, 0.0, 'y', 'y-y+')
        n = 12
        for i in range(n):                                       # its striped cloth
            a, b = c - 3.9 + 7.8 * i / n, c - 3.9 + 7.8 * (i + 1) / n
            m = M('cloth', ('#c22a20', '#f2e8d4')[i % 2])
            P.poly(m, V, [(a, 5.55, -0.45), (b, 5.55, -0.45), (b, 4.75, 0.55), (a, 4.75, 0.55)], (0, 0.75, 0.66))
            P.poly(m, V, [(a, 5.53, -0.45), (b, 5.53, -0.45), (b, 4.73, 0.55), (a, 4.73, 0.55)], (0, -0.75, -0.66))
            P.poly(m, V, [(a, 4.75, 0.55), (b, 4.75, 0.55), (b, 4.50, 0.56), ((a + b) / 2, 4.42, 0.56), (a, 4.50, 0.56)], (0, 0, 1))
        for x in (-1.9, 1.9):
            shade(V.at(c + x, 3.95, -1.35), 0.9, None, 74, 2.7)
        S.frame(DARK, W, c - 0.92, c + 0.92, 1.60, 4.08, [(0.0, 0.0), (0.0, 0.07), (0.07, 0.07), (0.08, 0.03)])
        pic(P, W, 'poster0', c - 0.85, c + 0.85, 1.67, 4.01, 0.035, 0.5)
        for s in (-1, 1):
            pic(P, W, 'slips', c + s * 2.45 - 1.35, c + s * 2.45 + 1.35, 2.35, 2.35 + 2.7 * 150 / 400, 0.06, 0.7, slot='paint')
            P.tube(BAMBOO, W, [(c + s * 2.45 - 1.42, 3.37, 0.05), (c + s * 2.45 + 1.42, 3.37, 0.05)], 0.03, 6)
        # the corners: a tall jar by the garden wall, lanterns over both
        T = V.at(far * 16.9, STEP, -2.9)
        jar(T, 1.5, JADE, CHINA, 0.52)
        bamboo(T.at(0, 1.3, 0), 5, 0.42, 3.4, 12)
        for s, name in ((far, 'paper2'), (-far, 'paper4')):
            q = lantern(V.at(s * 16.85, 4.9, -1.5), name, 0.62, 0.92, 16, 8, 0.8)
            a = V((s * 16.85, 4.9 + q, -1.5))
            wire([tuple(a), (a.x, 6.72, a.z)])
            R.lamp(V, (s * 16.85, 4.9, -1.5), '#ffab62', 70, 0.5)
            R.halo(V, (s * 16.85, 4.9, -1.4), 3.2, '#a8501e')

    # ---------------------------------------------------------------- the house

    deep_house = 2.8

    def house(V, W, far):
        """Behind you: the door of the house, a wall of flower tiles over a carved bench, and a window with two posters."""
        # the door: four leaves, cracked ice over carved panels, the lamps of the hall behind it
        w, h, y = 2.5, 5.05, STEP
        S.frame(REDWOOD, W, -w - 0.30, w + 0.30, y - 0.30, h + 0.30, [(0.0, 0.0), (0.0, 0.14), (0.05, 0.18), (0.22, 0.18), (0.28, 0.12), (0.30, -0.30)])
        S.block(GRANITE, W, -w - 0.3, w + 0.3, y - 0.01, y + 0.16, -0.3, 0.36, 0.03, 'x', 'y-z-')
        for i in range(4):
            x0, x1 = -w + 0.03 + 1.235 * i, -w + 0.03 + 1.235 * i + 1.205
            b0, b1, m0 = y + 0.17, h - 0.02, y + 2.05
            S.frame(REDWOOD, W, x0, x1, b0, b1, [(0.0, -0.20), (0.0, -0.06), (0.13, -0.06), (0.15, -0.12)])
            S.block(REDWOOD, W, x0 + 0.12, x1 - 0.12, m0 - 0.13, m0, -0.18, -0.06, 0.01, 'x', 'x-x+z-')
            P.quad(CARVED.stain((0.86, 0.36, 0.22)), W, (x0 + 0.14, b0 + 0.12, -0.12), (x1 - 0.14, b0 + 0.12, -0.12), (x1 - 0.14, m0 - 0.12, -0.12), (x0 + 0.14, m0 - 0.12, -0.12), 'y', (0, 0, 1))
            P.frame(GILT, W, x0 + 0.20, x1 - 0.20, b0 + 0.18, m0 - 0.18, [(0.0, -0.12), (0.0, -0.095), (0.035, -0.095), (0.035, -0.12)])
            P.quad(glow('#ffc47a', 1.0), W, (x0 + 0.12, m0, -0.19), (x1 - 0.12, m0, -0.19), (x1 - 0.12, b1 - 0.12, -0.19), (x0 + 0.12, b1 - 0.12, -0.19), None, (0, 0, 1))
            a0, a1, c0, c1 = x0 + 0.13, x1 - 0.13, m0, b1 - 0.13
            screen(P, REDWOOD, W, ice(a0, a1, c0, c1, 0.33, rnd), -0.09, 0.07, 0.055, 0.0)
        for s in (-1, 1):                                       # ring handles
            T = W.at(s * 0.30, 0.62, -0.05, pitch=math.pi / 2)
            P.lathe(LEAF, T, [(0.17, 0.0), (0.17, 0.02), (0.09, 0.05), (0.05, 0.10), (0.0, 0.11)], seg=16, hard=60)
            P.tube(LEAF, W, [(s * 0.30 + 0.13 * math.cos(t), 0.50 + 0.13 * math.sin(t), 0.04) for t in (math.tau * i / 16 for i in range(16))], 0.018, 5, closed=True)
        R.area(W, (0, 2.8, 0.05), (0, -1.0, 4.0), '#ffc488', 70, 4.4, 3.4)
        for s in (-1, 1):
            T = V.at(s * 3.9, 4.75, -1.5)
            q = lantern(T, 'red', 0.64, 0.90, 16, 8, 0.9)
            a = T((0, q, 0))
            wire([tuple(a), (a.x, 6.72, a.z)])
            R.halo(T, (0, 0, 0.1), 3.2, '#b0481c')
            R.lamp(T, (0, 0, 0), '#ff9a50', 85, 0.5)
            U = W.at(s * 3.9, 0, 0.75)
            U = U.at(0, STEP, 0)
            peonies(U, ('#e2587c', '#c9283a')[s > 0], 1.25, COBALT)
        # flower tiles, and the bench beneath them
        c, t = -10.5, 0.62
        x0, y0 = c - 6.5 * t, 1.02
        for i in range(13):
            for j in range(5):
                k = ((i + 2 * j) % 4, 4 + (i // 2 + j) % 2)[(i + j) % 2] if (i + j) % 3 else 0
                pic(P, W, 'tile%d' % k, x0 + t * i + 0.012, x0 + t * (i + 1) - 0.012, y0 + t * j + 0.012, y0 + t * (j + 1) - 0.012, 0.045, 0.16)
        P.quad(M('plain', '#d8cdb8', 0.7), W, (x0, y0, 0.03), (x0 + 13 * t, y0, 0.03), (x0 + 13 * t, y0 + 5 * t, 0.03), (x0, y0 + 5 * t, 0.03), None, (0, 0, 1))
        S.frame(GRANITE, W, x0 - 0.26, x0 + 13 * t + 0.26, y0 - 0.26, y0 + 5 * t + 0.26, [(0.0, 0.0), (0.0, 0.10), (0.05, 0.14), (0.20, 0.14), (0.26, 0.08), (0.27, 0.03)])
        R.area(W, (c, 5.9, 1.3), (c, 2.0, 0.0), '#ffe2ba', 130, 8.0, 0.3)
        T = V.at(c, STEP, -deep_house + 1.05)
        b = 3.3
        wood = M('timber', '#6a3424', 0.42)
        S.block(wood, T, -b, b, 0.86, 1.02, -0.72, 0.78, 0.04, 'x', '')
        S.block(wood, T, -b + 0.05, b - 0.05, 0.66, 0.86, 0.60, 0.72, 0.03, 'x', 'x-x+y+')
        for s in (-1, 0, 1):
            for z in (-0.6, 0.64):
                horn(P, wood, T, [(s * (b - 0.2), 0.88, z), (s * (b - 0.16), 0.42, z + 0.05), (s * (b - 0.2), 0.0, z + 0.02)], (0.10, 0.065), 8, 6)
        for s in (-1, 1):                                       # arms and a back of cracked ice
            P.frame(wood, T.at(s * b, 1.02, 0.03, yaw=-s * math.pi / 2), -0.72, 0.72, 0.0, 0.72, [(0.0, -0.045), (0.0, 0.045), (0.09, 0.045), (0.09, -0.045)])
            screen(P, wood, T.at(s * b, 1.02, 0.03, yaw=-s * math.pi / 2), ice(-0.64, 0.64, 0.08, 0.64, 0.24, rnd), 0.02, 0.04, 0.04, 0.0)
        P.frame(wood, T.at(0, 1.02, -0.70), -b, b, 0.0, 1.12, [(0.0, -0.045), (0.0, 0.045), (0.09, 0.045), (0.09, -0.045)])
        screen(P, wood, T.at(0, 1.02, -0.70), ice(-b + 0.08, b - 0.08, 0.08, 1.04, 0.36, rnd), 0.02, 0.04, 0.045, 0.0)
        S.block(M('cloth', '#a8262a'), T, -b + 0.10, b - 0.10, 1.02, 1.20, -0.60, 0.70, 0.07, 'x', 'y-')
        for x, r_ in ((-2.55, 0.05), (-1.55, -0.04), (1.6, 0.06), (2.6, -0.05)):
            pillow(R, T.at(x, 1.66, -0.40, pitch=-0.20, roll=r_), 1.05, 0.98, M('art', rough=0.95), PLACES['hakka'], 0.17, 7)
        # the window, a poster on either side of it, and things that grow
        c = 10.5
        grille(W.at(c, 1.28, 0.02), 4.0, 2.9)
        for s, name in ((-1, 'poster0'), (1, 'poster1')):
            x = c + s * 3.35
            S.frame(DARK, W, x - 0.84, x + 0.84, 1.45, 3.73, [(0.0, 0.0), (0.0, 0.07), (0.07, 0.07), (0.08, 0.03)])
            pic(P, W, name, x - 0.77, x + 0.77, 1.52, 3.66, 0.035, 0.5)
        T = V.at(c - 0.2, STEP, -1.55)
        tea_table(T, 0.72, 1.0)
        for x, m in ((-1.35, COBALT), (1.35, JADE)):
            drum_stool(V.at(c - 0.2 + x, STEP, -1.5), m)
        for x, m, k in ((-4.1, JADE, 1.05), (4.2, COBALT, 1.0)):
            T = V.at(c + x, STEP, -1.95)
            jar(T, 1.05 * k, m, CHINA, 0.5)
            cards(T, 'bamboo', 0.85, 14, 1.3, 1.17, 1.75, 1.1)
        shade(V.at(c, 4.7, -1.3), 0.9, M('plain', '#e9e2cf', 0.3), 64, 2.0)
        for s, name in ((-1, 'paper5'), (1, 'paper0')):
            q = lantern(V.at(s * 16.85, 4.9, -1.4), name, 0.60, 0.92, 16, 8, 0.8)
            a = V((s * 16.85, 4.9 + q, -1.4))
            wire([tuple(a), (a.x, 6.72, a.z)])
            R.lamp(V, (s * 16.85, 4.9, -1.4), '#ffab62', 60, 0.5)

    # ---------------------------------------------------------------- the puppets

    def puppet(T, k, h=1.0, beat=4.0, axis=(0, 0, 1), amp=0.14):
        """A glove puppet, as if a hand were in it."""
        def make():
            U = T.at(scale=h)
            u0, v0, u1, v1 = PLACES['robe%d' % k]
            robe = [(0.46, 0.0), (0.42, 0.22), (0.33, 0.55), (0.24, 0.84), (0.14, 0.98), (0.09, 1.02)]
            P.lathe(M('art', rough=0.7), U, robe, seg=12, arc=(0.0, math.pi), region=(u1, v0, u0, v1))
            col = ('#3a72b4', '#e06a94', '#1f6a44', '#dda032', '#6a4a9a')[k]
            P.lathe(M('plain', col, 0.7), U, robe, seg=10, arc=(math.pi, math.tau))
            for s in (-1, 1):                                   # sleeves, and a hand at the end of each
                e = (0.20, 0.05, 0.28)[(k + (s > 0)) % 3]
                horn(P, M('plain', col, 0.7), U, [(s * 0.10, 0.93, 0.02), (s * 0.34, 0.88 + e * 0.4, 0.10), (s * 0.56, 0.80 + e, 0.20)], (0.10, 0.13, 0.17), 9, 5)
                P.ball(M('plain', '#f0d8c4', 0.4), U, s * 0.61, 0.81 + e, 0.23, 0.065, 7, 5)
            u0, v0, u1, v1 = PLACES['face%d' % k]
            q = 0.225
            P.lathe(M('art', rough=0.32), U, [(0.05, 0.99), (0.13, 1.03), (0.19, 1.14), (0.225, 1.28), (0.215, 1.41), (0.13, 1.51), (0.0, 1.54)], seg=18, arc=(-math.pi / 2, 1.5 * math.pi), region=(u1, v0, u0, v1), hard=80)
            # what each wears on its head
            if k == 0:                                         # the scholar's black cap with its two wings
                P.lathe(M('cloth', '#15151c'), U, [(0.225, 1.36), (0.24, 1.42), (0.22, 1.62), (0.0, 1.66)], seg=14, hard=50)
                P.lathe(LEAF, U, [(0.232, 1.37), (0.246, 1.385), (0.244, 1.42)], seg=14)
                for s in (-1, 1):
                    P.poly(M('plain', '#15151c', 0.6), U, [(s * 0.2, 1.46, -0.1), (s * 0.58, 1.44, -0.12), (s * 0.60, 1.53, -0.12), (s * 0.2, 1.52, -0.1)], (0, 0, 1))
            elif k == 1:                                       # the heroine's hair, gold and flowers in it
                for x, y, r in ((0, 1.60, 0.16), (-0.17, 1.52, 0.11), (0.17, 1.52, 0.11)):
                    P.ball(M('plain', '#120e10', 0.35), U, x, y, -0.03, r, 10, 6)
                for i in range(7):
                    a = math.pi * (0.12 + 0.76 * i / 6)
                    P.ball(LEAF if i % 2 else M('plain', '#e8557c', 0.4), U, 0.225 * math.cos(a), 1.47 + 0.16 * math.sin(a), 0.11, 0.036, 6, 4)
                for s in (-1, 1):
                    P.tube(LEAF, U, [(s * 0.21, 1.42, 0.08), (s * 0.25, 1.30, 0.09), (s * 0.245, 1.16, 0.09)], 0.011, 4)
            elif k == 2:                                       # the general's helmet with its two long feathers
                P.lathe(LEAF, U, [(0.235, 1.36), (0.27, 1.40), (0.24, 1.46), (0.16, 1.62), (0.05, 1.70), (0.03, 1.80), (0.0, 1.82)], seg=14, hard=60)
                P.ball(M('plain', '#c8241c', 0.4), U, 0, 1.84, 0, 0.055, 7, 5)
                for s in (-1, 1):
                    horn(P, M('plain', '#8a4a1c', 0.7), U, [(s * 0.10, 1.62, -0.05), (s * 0.34, 2.05, -0.10), (s * 0.66, 2.20, -0.16), (s * 0.92, 2.02, -0.20)], (0.022, 0.030, 0.012), 5, 9)
                    P.ball(M('plain', '#3a72b4', 0.4), U, s * 0.25, 1.46, 0.04, 0.05, 7, 5)
            elif k == 3:                                       # the monkey king's gold band
                P.lathe(M('plain', '#c8241c', 0.6), U, [(0.225, 1.38), (0.24, 1.44), (0.17, 1.58), (0.0, 1.62)], seg=14, hard=60)
                P.lathe(LEAF, U, [(0.232, 1.36), (0.252, 1.385), (0.236, 1.41)], seg=16)
                for s in (-1, 1):
                    horn(P, LEAF, U, [(s * 0.06, 1.42, 0.22), (s * 0.12, 1.56, 0.24), (s * 0.04, 1.62, 0.24)], (0.020, 0.008), 5, 5)
                P.tube(LEAF, U, [(0.42, 0.55, 0.30), (0.78, 1.42, 0.22)], 0.028, 7, caps=True)
            else:                                              # the clown's round felt hat
                P.lathe(M('cloth', '#3a3a52'), U, [(0.30, 1.40), (0.31, 1.43), (0.23, 1.45), (0.20, 1.60), (0.0, 1.66)], seg=14, hard=50)
                P.ball(M('plain', '#c8241c', 0.5), U, 0, 1.68, 0, 0.045, 7, 5)
        if beat:
            with R.moving(kind='swing', at=tuple(T((0, 0.1, 0))), axis=tuple(T.d(axis)), amp=amp, beat=beat):
                make()
        else:
            make()

    def theatre(V, W, far):
        """On your right: a stage for glove puppets, carved and gilt, the troupe that waits its turn, drums and a lantern stall."""
        y = STEP
        z = -1.0                                               # the plane of its front
        # its table under embroidered satin
        S.block(REDWOOD, V, -3.55, 3.55, y, y + 2.36, z - 2.3, z - 0.02, 0.03, 'x', 'y-')
        n = 16
        u0, v0, u1, v1 = PLACES['skirt']
        w, h = 6.9, 6.9 * 236 / 620
        wavy = lambda e: 0.035 * math.sin(e * 38.0)
        for i in range(n * 2):
            a, b = i / (n * 2), (i + 1) / (n * 2)
            nr = lambda e: (-1.33 * math.cos(e * 38.0) * 0.19, 0, 1)
            P.poly(M('art', rough=0.62), V, [(-w / 2 + w * a, y + 2.42 - h, z + 0.06 + wavy(a)), (-w / 2 + w * b, y + 2.42 - h, z + 0.06 + wavy(b)), (-w / 2 + w * b, y + 2.42, z + 0.04), (-w / 2 + w * a, y + 2.42, z + 0.04)],
                   [nr(a), nr(b), (0, 0, 1), (0, 0, 1)], [(u0 + (u1 - u0) * a, v0), (u0 + (u1 - u0) * b, v0), (u0 + (u1 - u0) * b, v1), (u0 + (u1 - u0) * a, v1)])
        f = y + 2.40                                           # the floor of the little stage
        S.block(GILT, V, -3.75, 3.75, f, f + 0.14, z - 2.3, z + 0.16, 0.04, 'x', '')
        # what is behind them, and the wings
        shine(P, V, 'scene', -2.75, 2.75, f + 0.14, f + 3.05, z - 1.55, emit=0.95, at=(0.0, 0.0, 1.0, 0.94))
        for s in (-1, 1):
            P.quad(REDWOOD, V, (s * 2.75, f + 0.14, z - 1.55), (s * 2.75, f + 0.14, z - 0.05), (s * 2.75, f + 3.05, z - 0.05), (s * 2.75, f + 3.05, z - 1.55), 'y', (-s, 0, 0.2))
        P.quad(REDWOOD, V, (-2.75, f + 3.05, z - 0.05), (2.75, f + 3.05, z - 0.05), (2.75, f + 3.05, z - 1.55), (-2.75, f + 3.05, z - 1.55), 'x', (0, -1, 0))
        # columns with gilt dragons' coils, panels of carving, a beam, a roof
        for s in (-1, 1):
            for x in (2.62, 3.52):
                P.lathe(LACQUER, V, [(0.13, 0.0), (0.13, 0.08), (0.095, 0.12), (0.095, 2.62), (0.14, 2.70), (0.14, 2.80)], s * x, f + 0.14, z, 12, hard=50)
                P.tube(LEAF, V, [(s * x + 0.115 * math.cos(q * 0.9), f + 0.40 + q * 0.075, z + 0.115 * math.sin(q * 0.9)) for q in range(29)], 0.032, 5)
            a, b = sorted((s * 2.76, s * 3.40))
            S.frame(GILT, V, a, b, f + 0.20, f + 2.86, [(0.0, z - 0.05), (0.0, z + 0.03), (0.05, z + 0.05), (0.08, z - 0.02)])
            screen(P, GILT, V, combs(a + 0.05, b - 0.05, f + 1.15, f + 2.80, 0.21), z - 0.02, 0.05, 0.05, 0.0, lambda x_, y_: a + 0.12 < x_ < b - 0.12 and f + 1.2 < y_ < f + 2.76)
            P.quad(M('plain', '#8a1c14', 0.6), V, (a, f + 0.2, z - 0.10), (b, f + 0.2, z - 0.10), (b, f + 2.86, z - 0.10), (a, f + 2.86, z - 0.10), None, (0, 0, 1))
            P.quad(CARVED.stain((1.0, 0.72, 0.36)), V, (a + 0.08, f + 0.28, z - 0.015), (b - 0.08, f + 0.28, z - 0.015), (b - 0.08, f + 1.12, z - 0.015), (a + 0.08, f + 1.12, z - 0.015), None, (0, 0, 1))
        lintel(V, -3.75, 3.75, f + 2.94, f + 3.46, z + 0.02, 2, 0.13)
        for s in (-1, 1):                                       # curled brackets in the corners of the opening
            brace(V, s * 2.50, f + 2.92, z, -s, 0.72)

        def at(x, s):
            q = (abs(x) / 4.2) ** 4
            y0, y1 = f + 3.52 + 0.30 * q, f + 4.10 + 0.45 * q
            return y0 + (y1 - y0) * (0.6 * s + 0.4 * s * s), z + 0.62 - 1.15 * s
        roof(V, -4.2, 4.2, at, 0.24, 0.078, 2, 3)
        soffit(V, -4.2, 4.2, lambda x, s: (f + 3.52 + 0.1 * s, z + 0.62 - 1.15 * s), 0.8, 0, 0.30)
        u0, v0, u1, v1 = PLACES['ridge']
        k = 16
        for i in range(k):
            a, b = -4.2 + 8.4 * i / k, -4.2 + 8.4 * (i + 1) / k
            ta, tb = at(a, 1.0), at(b, 1.0)
            ua, ub = (u0 + (u1 - u0) * ((i % 8) + e) / 8 for e in (0, 1))
            P.poly(M('art', rough=0.25), V, [(a, ta[0] - 0.03, ta[1] + 0.09), (b, tb[0] - 0.03, tb[1] + 0.09), (b, tb[0] + 0.44, tb[1] + 0.09), (a, ta[0] + 0.44, ta[1] + 0.09)], (0, 0, 1), [(ua, v0), (ub, v0), (ub, v1), (ua, v1)])
        P.tube(TILE, V, [(-4.2 + 8.4 * i / k, at(-4.2 + 8.4 * i / k, 1.0)[0] + 0.48, at(0, 1.0)[1]) for i in range(k + 1)], 0.09, 7)
        for s in (-1, 1):
            q = at(4.2, 1.0)
            horn(P, TILE, V, [(s * 4.05, q[0] + 0.36, q[1]), (s * 4.5, q[0] + 0.50, q[1]), (s * 4.95, q[0] + 0.86, q[1])], (0.12, 0.03), 6, 7)
        # the play
        for k_, x, q, beat, axis in ((1, -1.75, 1.10, 3.7, (0, 0, 1)), (0, -0.55, 1.12, 5.1, (1, 0, 0.2)), (3, 0.72, 1.12, 2.3, (0.2, 0, 1)), (2, 1.90, 1.16, 4.3, (1, 0, 0.6))):
            puppet(V.at(x, f + 0.02, z - 0.62 + 0.12 * (k_ % 2), yaw=(0.45, -0.35, -0.55, 0.30)[k_] * (1 if x < 0 else -1)), k_, q, beat, axis)
        R.area(V, (0, f + 2.85, z - 0.12), (0, f + 0.9, z - 0.9), '#ffe2b4', 60, 4.8, 0.1)
        R.area(V, (0, f + 0.25, z + 0.02), (0, f + 1.4, z - 1.0), '#ffd9a0', 22, 4.6, 0.1)
        R.area(V, (0, 5.7, 1.5), (0, 2.4, -1.0), '#ffdcae', 130, 6.4, 0.3)
        for i in range(11):
            P.ball(glow('#ffe9c0', 2.4), V, -2.4 + 0.48 * i, f + 0.20, z + 0.10, 0.045, 7, 5)
        for s in (-1, 1):
            V2 = V.at(s * 4.35, 3.15, z + 0.35)
            q = lantern(V2, 'red', 0.42, 0.84, 13, 6, 0.6)
            a = V2((0, q, 0))
            wire([tuple(a), (a.x, 6.3, a.z)])
            R.halo(V2, (0, 0, 0.1), 2.4, '#a84a1e')
            R.lamp(V2, (0, 0, 0), '#ffa35a', 40, 0.4)
        # three benches for those who watch
        for i, (x, zz) in enumerate(((-1.9, 1.05), (1.9, 1.05))):
            T = V.at(x, FLOOR_Y, zz)
            S.block(PINE.stain((0.78, 0.60, 0.48)), T, -1.35, 1.35, 0.86, 0.98, -0.24, 0.24, 0.03, 'x', '')
            for s in (-1, 1):
                for q in (-1, 1):
                    horn(P, PINE.stain((0.70, 0.54, 0.44)), T, [(s * 1.05, 0.88, q * 0.13), (s * 1.14, 0.0, q * 0.27)], (0.05, 0.045), 6, 2)
        # those who wait their turn, on a rail
        c = far * 10.5
        for y_ in (1.55, 4.05):
            P.tube(BAMBOO, W, [(c - 4.3, y_, 0.42), (c + 4.3, y_, 0.42)], 0.05, 7)
        for s in (-1, 0, 1):
            P.tube(BAMBOO, W, [(c + s * 4.2, STEP, 0.42), (c + s * 4.2, 4.25, 0.42)], 0.06, 7)
        for i in range(12):
            r_, q = divmod(i, 6)
            puppet(W.at(c - 3.5 + 1.4 * q + 0.35 * r_, (1.58, -0.05)[r_], 0.50 + 0.10 * r_, yaw=rnd.uniform(-0.3, 0.3)), (i * 3 + r_) % 5, 0.98, None)
        P.tube(BAMBOO, W, [(c - 4.3, -0.02, 0.52), (c + 4.3, -0.02, 0.52)], 0.05, 7)
        R.area(W, (c, 5.4, 1.9), (c, 1.6, 0.3), '#ffe0b4', 95, 7.0, 0.3)
        # drum and gong
        T = V.at(c - far * 2.9, STEP, -2.3, yaw=far * 0.35)
        U = T.at(0, 1.85, 0, pitch=math.pi / 2)
        body = [(0.92, -0.62), (1.04, -0.36), (1.08, 0.0), (1.04, 0.36), (0.92, 0.62)]
        P.lathe(LACQUER, U, body, seg=26)
        for e in (-1, 1):
            P.lathe(M('plain', '#e6d2ac', 0.7), U, [(0.90, e * 0.63), (0.0, e * 0.66)][::1 if e > 0 else -1], seg=26)
            for i in range(28):
                b = math.tau * i / 28
                P.ball(LEAF, U, 0.955 * math.cos(b), e * 0.55, 0.955 * math.sin(b), 0.036, 5, 4)
        for s in (-1, 1):
            horn(P, REDWOOD, T, [(s * 0.55, 1.0, 0), (s * 0.85, 0.5, 0), (s * 0.70, 0.0, 0)], (0.085, 0.07), 7, 6)
            S.block(REDWOOD, T, s * 0.70 - 0.10, s * 0.70 + 0.10, 0.0, 0.14, -0.62, 0.62, 0.03, 'z', 'y-')
        S.block(REDWOOD, T, -0.75, 0.75, 0.42, 0.54, -0.06, 0.06, 0.02, 'x', '')
        T = V.at(c + far * 2.7, STEP, -2.2, yaw=-far * 0.25)
        for s in (-1, 1):
            S.block(REDWOOD, T, s * 0.95 - 0.06, s * 0.95 + 0.06, 0.0, 3.0, -0.06, 0.06, 0.02, 'y', 'y-')
            S.block(REDWOOD, T, s * 0.95 - 0.08, s * 0.95 + 0.08, 0.0, 0.12, -0.5, 0.5, 0.02, 'z', 'y-')
        S.block(REDWOOD, T, -1.2, 1.2, 2.84, 3.0, -0.08, 0.08, 0.03, 'x', '')
        with R.moving(kind='swing', at=tuple(T((0, 2.84, 0))), axis=tuple(T.d((1, 0, 0))), amp=0.05, beat=5.3):
            U = T.at(0, 1.78, 0, pitch=math.pi / 2)
            P.lathe(LEAF.stain(0.92), U, [(0.70, -0.10), (0.74, 0.0), (0.72, 0.06), (0.52, 0.07), (0.50, 0.055), (0.24, 0.065), (0.20, 0.13), (0.0, 0.15)], seg=30, hard=40)
            P.lathe(LEAF.stain(0.6), U, [(0.0, -0.06), (0.70, -0.09)], seg=20)
            for s in (-1, 1):
                P.tube(M('plain', '#b8241c', 0.8), T, [(s * 0.34, 2.40, 0.02), (s * 0.42, 2.84, 0.0)], 0.025, 5)
        # toward you: a stall of painted lanterns
        c = -far * 10.5
        for y_ in (2.05, 4.55):
            P.tube(BAMBOO, V, [(c - 4.2, y_ + 1.05, -2.0), (c + 4.2, y_ + 1.05, -2.0)], 0.05, 7)
        for s in (-1, 0, 1):
            P.tube(BAMBOO, V, [(c + s * 4.1, STEP, -2.0), (c + s * 4.1, 5.8, -2.0)], 0.065, 7)
        for i in range(12):
            r_, q = divmod(i, 6)
            name = 'paper%d' % ((i * 5 + r_ * 2) % 6) if (i + r_) % 3 else 'red'
            e = (0.50, 0.42, 0.56, 0.46, 0.52, 0.44)[q]
            tall = (0.84, 1.15, 0.80, 1.05, 0.74, 1.2)[(q + r_ * 2) % 6]
            x, y_ = c - 3.45 + 1.38 * q, (4.72, 2.22)[r_] + 0.10 * math.sin(i * 2.1)
            T = V.at(x, y_, -2.0 + 0.05 * (i % 3), yaw=rnd.uniform(-0.5, 0.5))
            q = lantern(T, name, e, tall, 14, 7, 0.45, 1.05)
            a = T((0, q, 0))
            wire([tuple(a), (a.x, (5.60, 3.10)[r_], a.z)])
            R.halo(T, (0, 0, 0.1), 2.0, '#a85a2a')
            if i % 2 == r_:
                R.lamp(T, (0, 0, 0.1), '#ffb272', 34, 0.4)
        S.block(PINE, V, c - 3.9, c + 3.9, STEP + 1.42, STEP + 1.52, -2.4, -1.2, 0.03, 'x', '')
        for x in (-3.7, 0.0, 3.7):
            for zz in (-2.3, -1.3):
                S.block(PINE, V, c + x - 0.07, c + x + 0.07, STEP, STEP + 1.42, zz - 0.07, zz + 0.07, 0.0, 'y', 'y-y+')
        P.quad(M('cloth', '#1f4a78'), V, (c - 3.9, STEP + 0.35, -1.18), (c + 3.9, STEP + 0.35, -1.18), (c + 3.9, STEP + 1.52, -1.18), (c - 3.9, STEP + 1.52, -1.18), None, (0, 0, 1))
        for i in range(7):                                       # pots of colour and brushes on its table
            x = c - 3.0 + 0.55 * i
            P.lathe(CHINA, V, [(0.0, 0.0), (0.09, 0.0), (0.12, 0.10), (0.11, 0.10), (0.0, 0.03)], x, STEP + 1.52, -1.7, 10)
            P.lathe(M('plain', ('#c8241c', '#1f6a9a', '#e0a02a', '#2f8a4a', '#e0668a', '#1a1a1c', '#7a4aa0')[i], 0.3), V, [(0.0, 0.07), (0.108, 0.07)][::-1], x, STEP + 1.52, -1.7, 10)
        T = V.at(-far * 16.8, STEP, -2.6)
        jar(T, 1.4, COBALT, CHINA, 0.52)
        cards(T, 'bamboo', 1.0, 18, 1.4, 1.26, 2.5, 1.2)
        T = V.at(far * 16.9, STEP, -2.9)
        jar(T, 1.5, COBALT, CHINA, 0.52)
        bamboo(T.at(0, 1.3, 0), 5, 0.42, 3.4, 12)
        for s, name in ((far, 'paper3'), (-far, 'paper1')):
            q = lantern(V.at(s * 16.85, 4.9, -1.5), name, 0.62, 0.92, 16, 8, 0.8)
            a = V((s * 16.85, 4.9 + q, -1.5))
            wire([tuple(a), (a.x, 6.72, a.z)])
            R.lamp(V, (s * 16.85, 4.9, -1.5), '#ffab62', 70, 0.5)
            R.halo(V, (s * 16.85, 4.9, -1.4), 3.2, '#a8501e')

    # ---------------------------------------------------------------- the market beyond the wall

    signs = []

    def market():
        with R.moving(kind='far'):
            r, wide, foot, top = SKY
            pt = lambda t: (r * math.sin(math.radians(t)), -r * math.cos(math.radians(t)))
            for name, t0, t1, n in (('sky', -wide, wide, 18), ('dusk', wide, 180.0, 14), ('dusk', 180.0, 360.0 - wide, 14)):
                u0, v0, u1, v1 = PLACES[name]
                for i in range(n):
                    a, b = (t0 + (t1 - t0) * j / n for j in (i, i + 1))
                    p, q = pt(a), pt(b)
                    ua, ub = (u0 + (u1 - u0) * j / n for j in (i, i + 1))
                    P.poly(M('view', emit=1.0), F, [(p[0], foot, p[1]), (q[0], foot, q[1]), (q[0], top, q[1]), (p[0], top, p[1])], (-(p[0] + q[0]), 0, -(p[1] + q[1])), [(ua, v0), (ub, v0), (ub, v1), (ua, v1)])
            # over it plain night, and a few stars
            n = 24
            for i in range(n):
                a, b = pt(360 * i / n), pt(360 * (i + 1) / n)
                P.poly(glow('#0d102c', 1.0), F, [(a[0] * 1.02, top - 0.3, a[1] * 1.02), (b[0] * 1.02, top - 0.3, b[1] * 1.02), (0, top + 34, 0)], (-(a[0] + b[0]), -40, -(a[1] + b[1])))
            for i in range(70):
                a, e = rnd.uniform(0, 360), math.radians(rnd.uniform(24, 80))
                q = Vector((math.sin(math.radians(a)) * math.cos(e), math.sin(e), -math.cos(math.radians(a)) * math.cos(e)))
                c = q * 46 + Vector((0, 4, 0))
                i_, j_ = q.cross(Vector((0, 1, 0))).normalized() * 0.07, q.cross(Vector((0, 1, 0))).cross(q).normalized() * 0.07
                P.poly(glow('#cfd6ff', rnd.uniform(0.5, 1.3)), F, [c + i_, c + j_, c - i_, c - j_], tuple(-q))
            def shape(name, half, w, h, T, width, emit):
                """A picture cut to its outline, half of which is `half`, in pixels of its `w` by `h`."""
                out = [(x, y) for x, y in half] + [(w - x, y) for x, y in half[::-1] if x < w / 2 - 0.01]
                u0, v0, u1, v1 = PLACES[name]
                k = width / w
                pts = [Vector((x, y, 0)) for x, y in out]
                for t in tessellate_polygon([pts]):
                    q = [pts[i] for i in t]
                    P.poly(M('view', emit=emit), T, [((p.x - w / 2) * k, (h - p.y) * k, 0) for p in q], (0, 0, 1), [(u0 + (u1 - u0) * p.x / w, v1 + (v0 - v1) * p.y / h) for p in q])

            # the moon and the tower
            T = F.at(*MOON, yaw=-math.atan2(MOON[0], 96.0))
            shape('moon', [(70 - 69 * math.sin(t), 70 + 69 * math.cos(t)) for t in (math.pi * i / 14 for i in range(15))], 140, 140, T.at(0, -2.45, 0), 4.9, 0.86)
            R.halo(T, (0, 0, 0.5), 17.0, '#8088c0')

            shape('tower', art_.TOWER, 160, 420, F.at(42.2, 2.0, -73.0), 7.8, 1.25)
            shape('temple', art_.TEMPLE, 640, 640, F.at(0, G, -54.0), 9.8, 0.88)
            R.halo(F, (0, 2.6, -52.5), 14.0, '#7a2c10')
            # the ground
            P.quad(M('street', '#17161c', 0.3), F, (-46, G, -A - 0.9), (46, G, -A - 0.9), (46, G, -58), (-46, G, -58), None, (0, 1, 0))
            signs.append((0.0, G + 0.4, 5.6, -54.0, 4.0, '#ff8a3c', 0.90))

            def stall(T, k, w, stripes, lamps_=True):
                """A stall: its lit picture, a striped awning over it with bulbs along the edge."""
                h = w * 240 / 340
                shine(P, T, 'stall%d' % k, -w / 2, w / 2, 0.0, h, 0.0, emit=1.12)
                n = 9
                for i in range(n):
                    a, b = -w / 2 - 0.08 + (w + 0.16) * i / n, -w / 2 - 0.08 + (w + 0.16) * (i + 1) / n
                    c = stripes[i % 2]
                    P.poly(glow(c, 0.62), T, [(a, h + 0.62, 0.0), (b, h + 0.62, 0.0), (b, h + 0.05, 1.15), (a, h + 0.05, 1.15)], (0, 0.6, 1))
                    P.poly(glow(c, 0.95), T, [(a, h + 0.05, 1.15), (b, h + 0.05, 1.15), (b, h - 0.20, 1.17), (a, h - 0.20, 1.17)], (0, 0, 1))
                    P.poly(glow(c, 0.36), T, [(a, h + 0.60, 0.0), (b, h + 0.60, 0.0), (b, h + 0.03, 1.13), (a, h + 0.03, 1.13)], (0, -0.6, -0.2))
                if lamps_:
                    u, v, _, _ = patch('bulb')
                    for i in range(7):
                        x, y, e = -w / 2 + w * (i + 0.5) / 7, h - 0.34, 0.085
                        P.poly(M('view', emit=2.2), T, [(x - e, y, 1.2), (x, y - e * 1.2, 1.2), (x + e, y, 1.2), (x, y + e, 1.2)], (0, 0, 1), [(u, v)] * 4)
                return h

            def house(T, k, w, y0, y1, at, emit=0.72):
                shine(P, T, 'flats%d' % k, -w / 2, w / 2, y0, y1, 0.0, emit=emit, at=at)

            def sign(name, T, w, emit=1.15, halo_=None, both=True):
                """A lit box with a sign on it."""
                u0, v0, u1, v1 = PLACES[name]
                h = w * ((v1 - v0) * SHINE_H) / ((u1 - u0) * art_.W)
                P.block(glow('#2a1c1a', 0.7), T, -w / 2 - 0.05, w / 2 + 0.05, -0.05, h + 0.05, -0.14, 0.14, 0.0, 'y', 'z-z+')
                shine(P, T, name, -w / 2, w / 2, 0.0, h, 0.145, emit=emit)
                if both:
                    shine(P, T.at(yaw=math.pi), name, -w / 2, w / 2, 0.0, h, 0.145, emit=emit)
                if halo_:
                    R.halo(T, (0, h / 2, 0.4), max(w, h) * 1.7, halo_)
                return h
            red, green, blue, gold = ('#c8281c', '#f4e4c4'), ('#1f7a4c', '#f4e4c4'), ('#2a62a8', '#f4ead6'), ('#e0a02a', '#c8281c')
            # the street that crosses before the gate: stalls with houses over them
            for s in (-1, 1):
                for i, (k, c) in enumerate((((3, red), (1, green), (5, gold)), ((0, gold), (6, red), (2, blue)))[s > 0]):
                    x = s * (3.95 + 2.85 + 5.95 * i)
                    stall(F.at(x, G, -27.0), k, 5.7, c)
                    signs.append((x, G + 0.3, G + 3.8, -27.0, 2.6, ('#ff9a4a', '#ffb45c', '#ff8a5a')[i], 0.58))
                for i, k in enumerate((1, 0) if s < 0 else (2, 1)):
                    x = s * (4.0 + 5.1 + 10.4 * i)
                    house(F.at(x, 0, -29.6), k, 10.3, G, 8.3 - 1.1 * i, (0, 0, 1, 1 - 0.11 * i))
                    P.block(glow('#141222', 0.8), F, x - 5.2, x + 5.2, 8.3 - 1.1 * i, 8.45 - 1.1 * i, -36, -29.4, 0.0, 'x', 'y-z-')
            # the lane to the temple, stalls and houses along both sides
            for s in (-1, 1):
                for i, (k, c) in enumerate((((4, red), (6, green), (2, gold), (0, red)), ((5, green), (3, red), (1, blue), (4, gold)))[s > 0]):
                    z = -29.6 - 2.75 - 5.55 * i
                    T = F.at(s * 3.95, G, z, yaw=-s * math.pi / 2)
                    stall(T, k, 5.3, c)
                    house(F.at(s * 4.0, 0, z, yaw=-s * math.pi / 2), (i + (s > 0)) % 3, 5.55, G + 4.2, 6.9 + (i * 7 % 4) * 0.45, (0.06, 0.42, 0.60, 0.98), 0.62)
            # signs over the lane, one behind another, and along the crossing street
            for name, x, y, z, w, h_ in (('tofu', -3.15, 1.55, -30.6, 1.12, '#ff5a3a'), ('beef', 3.15, 1.35, -31.2, 1.16, '#ff4a34'), ('ice', -2.95, 1.7, -36.4, 1.10, '#3aa0ff'), ('rice', 2.95, 1.5, -37.0, 1.14, '#ffc23a'),
                                         ('bun', -2.9, 1.5, -42.0, 1.10, '#ff8a3a'), ('herb', 2.9, 1.7, -42.6, 1.10, '#3ad07a'), ('squid', -2.85, 1.6, -47.4, 1.06, None)):
                h = sign(name, F.at(x, y, z), w, 1.12, h_)
                if h_:
                    signs.append((x, y, y + h, z, w / 2, h_, 0.62))
            for name, x, y, w, h_ in (('mochi', -7.0, 3.05, 2.5, '#ff8ad0'), ('play', 7.1, 3.0, 2.6, '#5affa0'), ('sweet', -13.2, 3.0, 2.4, '#ff8aa0'), ('squid', 12.6, 2.9, 1.1, '#ff9a5a'), ('herb', -10.0, 2.7, 1.1, '#3ad07a'), ('bun', 10.0, 2.8, 1.1, '#ff8a3a')):
                sign(name, F.at(x, y, -26.0), w, 1.05, h_, False)
            # the market's own sign, on a roof
            T = F.at(-18.7, 8.35, -29.0)
            shine(P, T, 'banner', -4.9, 4.9, 0.0, 9.8 * 220 / 920, 0.0, emit=1.22)
            R.halo(T, (-2.4, 1.2, 0.5), 7.0, '#8a1e28')
            R.halo(T, (2.4, 1.2, 0.5), 7.0, '#8a3a18')
            for x in (-4.4, -2.2, 0.0, 2.2, 4.4):
                P.block(glow('#26202c', 0.8), T, x - 0.05, x + 0.05, -1.4, 0.05, -0.2, -0.1, 0.0, 'y', 'z-')
            # rows of small lanterns lead to the temple
            for s in (-1, 1):
                for i in range(11):
                    z = -30.3 - 1.85 * i
                    lantern(F.at(s * 2.35, 3.95 + 0.10 * math.cos(i * 1.7), z), 'red', 0.34, 0.86, 8, 4, 0.0, 1.2)
                wire([(s * 2.35, 4.38, -28.6), (s * 2.35, 4.30, -40.0), (s * 2.35, 4.38, -52.0)], 0.02)
                for z in (-32.0, -38.0, -44.0):
                    R.halo(F, (s * 2.35, 3.95, z), 3.2, '#8a2a12')
            # those who stand and eat
            for s, name in ((-1, 'crowd0'), (1, 'crowd1')):
                x0, x1 = sorted((s * 4.4, s * 19.6))
                pic(P, F, name, x0, x1, G, G + 5.2, -25.35, 0.7, slot='paint', nrm=(0, 0.3, 1))
                for i in range(3):
                    R.lamp(F, (s * (6.5 + 5.6 * i), 2.6, -24.6), '#ffb878', 110, 0.6)
        # steam over the stalls, incense before the temple
        for x, z, h, k in ((-6.4, -26.2, 3.6, 0.50), (6.2, -26.2, 3.2, 0.45), (-12.6, -26.2, 3.0, 0.4), (3.2, -33.5, 2.8, 0.40), (-3.2, -39.0, 2.8, 0.36)):
            R.steam(F, (x, 1.2, z), h, 1.0, k, '#d8a27c')
        R.steam(F, (0, -0.6, -50.0), 4.2, 1.6, 0.42, '#b88468')
        # who strolls by: made where they set out
        for i, (x, z, go, beat, flip) in enumerate(((-17, -22.4, 26, 41, False), (17, -24.0, 31, 53, True), (-17, -23.2, 24, 67, False), (17, -21.8, 29, 79, True), (-17, -24.2, 30, 97, False), (17, -22.8, 27, 89, True))):
            # the first is half way across as you arrive, the others follow
            with R.moving(kind='pass', along=(-2 * x, 0, 0), go=go, beat=beat, wait=beat - 0.44 * go if i == 0 else 9.0 * i - 2.0):
                h = 5.05
                w = h * 190 / 330
                u0, v0, u1, v1 = PLACES['walk%d' % i]
                uv = [(u1, v0), (u0, v0), (u0, v1), (u1, v1)] if flip else [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]
                P.poly(M('paint', rough=0.7), F, [(x - w / 2, G, z), (x + w / 2, G, z), (x + w / 2, G + h, z), (x - w / 2, G + h, z)], (0, 0.3, 1), uv)
        for s in (-1, 1):
            R.lamp(F, (s * 16.4, 2.4, -20.6), '#ffc48a', 190, 0.8)
        # paper lanterns with a wish on each go up behind the temple
        for i, (x, z, go, beat, up) in enumerate(((-7.0, -62.0, 74, 83, 0.20), (9.0, -66.0, 90, 104, 0.25), (-16.0, -70.0, 82, 127, 0.13))):
            with R.moving(kind='pass', along=(4.0 - 2.5 * i, 74.0, -4.0), go=go, beat=beat, wait=round(beat - up * go, 1)):
                for q in range(3):
                    T = F.at(x + (0.0, 3.4, -2.6)[q], -3.0 - (0.0, 3.6, 6.4)[q], z + (0, 2.0, -1.5)[q])
                    k = (1.0, 0.86, 0.92)[q]
                    prof = [(0.44, 0.0), (0.60, 0.40), (0.72, 0.95), (0.66, 1.35), (0.36, 1.62), (0.0, 1.70)]
                    for (ra, ha), (rb, hb), e in zip(prof, prof[1:], (1.75, 1.25, 0.85, 0.62, 0.5)):
                        P.lathe(M('view', emit=e), T, [(ra, ha), (rb, hb)], seg=7, k=k, region=patch('amber'))
        # the willow whose tips the moon has reached, and another behind it
        u0, v0, u1, v1 = PLACES['willow']
        for x, y, z, w, h, f in ((13.3, 5.35, -20.6, 6.8, 4.6, False), (18.3, 5.2, -22.6, 6.2, 4.2, True)):
            P.tube(M('timber', '#4a3a2a', 1.0), F, [(x + 0.4, 3.6, z - 0.1), (x + 0.2, 6.4, z - 0.1)], 0.20, 6)
            a, b = (u1, u0) if f else (u0, u1)
            P.poly(M('paint', rough=0.7), F, [(x - w / 2, y, z), (x + w / 2, y, z), (x + w / 2, y + h, z), (x - w / 2, y + h, z)], (0, 0.4, 0.9), [(a, v0), (b, v0), (b, v1), (a, v1)])
        R.area(F, (12.0, 13.0, -16.4), (15.4, 7.6, -21.4), '#dfe8ff', 620, 6.0, 2.0)

    # ---------------------------------------------------------------- light

    def lanterns():
        """The strings over the court."""
        k = 0
        for x, y, z, sag, n, beat in ((-17.1, 7.55, -13.6, 2.2, 9, 6.7), (17.1, 7.55, -13.6, 2.2, 9, 5.9), (-17.1, 7.55, 0.0, 1.7, 7, 7.3), (17.1, 7.55, 0.0, 1.7, 7, 6.3),
                                      (-17.1, 7.55, 13.6, 2.0, 9, None), (17.1, 7.55, 13.6, 2.0, 9, None), (-5.6, 7.55, 17.1, 1.6, 7, None), (5.6, 7.55, 17.1, 1.6, 7, None)):
            a = math.atan2(z, x)
            p = (HUB[0] + 0.32 * math.cos(a), HUB[1], HUB[2] + 0.32 * math.sin(a))
            string(p, (x, y, z), sag, n, k, 0.13, 0.87, 0.46, beat)
            k += 3
        P.tube(IRON, F, [(0.32 * math.cos(t), HUB[1], 0.32 * math.sin(t)) for t in (math.tau * i / 16 for i in range(16))], 0.03, 5, closed=True)

    wall()
    porch()
    garden()
    arcade(2, snacks)
    arcade(6, theatre)
    arcade(4, house, deep_house)
    market()
    lanterns()
    R.area(F, (0, 24.0, 0), (0, 0, 0), '#6a70b8', 900, 30.0, 30.0)             # the night sky itself
    R.lamp(F, (0, 8.6, 0), '#ffc88c', 420, 1.6)
    return dict(room=R, sheets=dict(art='taipei-art', view='taipei-view'), floor=('#8a5038', '#8a5038', 0), pendant=('#ffcf94', 620), exposure=1.15,
                shell=(19.2, FLOOR_Y, 14.0), sky=(SKY[0], round(math.radians(SKY[1]), 4), *SKY[2:]), signs=signs, reach=120)


SHINE_H = art_.layout(art_.shine())[1]
