"""The twenty mini-games as small pieces: carved tiles, a little gold, one idea each.

One light for all of them (objects.py's shop window), each framed by itself so that it fills its square. Rendered by
render.py like the scenes (mini-solitaire, mini-connect, ...), or all together on one sheet to look at (see look()):
    python minis.py SHEET.png [size=160] [samples=16] [names=a,b,c]
"""
import math
import os
import sys

import bpy
import numpy as np
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Euler, Matrix, Vector

import bench
import objects as O
import things as T
from bench import group, lathe, link, mesh, rounded, slab, stuff, sweep, tube, turned

W, H, D = 0.3, 0.4, 0.22                                    # a tile
C = 0.36                                                    # a cube of 3D Dimensions
RED, GREEN, WHITE = 31, 32, 33
char, dots, bamboo = (lambda n: n - 1), (lambda n: n + 8), (lambda n: n + 17)
EAST, SOUTH, WEST, NORTH = 27, 28, 29, 30
PLUM, ORCHID, MUM, REED, SPRING, SUMMER, AUTUMN, WINTER = range(34, 42)
rad = math.radians


# ---------------------------------------------------------------- pieces

class Set:
    """Tiles cut as finely as a small picture can show, and cubes from the same drawings."""

    def __init__(self, name='classic-ivory', fine=230):
        self.S, self.fine, self.kept = bench.tiles(name), fine, {}

    def sheets(self, key, parts):
        if key not in self.kept:
            co, uvs, quads, slot, mats, at = [], [], [], [], [], 0
            for i, ((p, uv), flip, mat) in enumerate(parts()):
                h, w = p.shape[:2]
                ix = np.arange(w * h).reshape(h, w) + at
                q = np.stack([ix[:-1, :-1], ix[:-1, 1:], ix[1:, 1:], ix[1:, :-1]], -1).reshape(-1, 4)
                quads.append(q[:, ::-1] if flip else q)
                slot.append(np.full(len(q), i, np.int32))
                co.append(p.reshape(-1, 3))
                uvs.append(uv.reshape(-1, 2))
                mats.append(mat)
                at += w * h
            self.kept[key] = mesh(f'piece_{key}', np.concatenate(co), np.concatenate(quads), mats, True, np.concatenate(uvs), np.concatenate(slot)).data
            bpy.data.objects.remove(bpy.data.objects[f'piece_{key}'])
        return link(bpy.data.objects.new(f'piece_{key}', self.kept[key]))

    def tile(self, kind):
        S, who = self.S, str(kind)
        n = self.fine

        def parts():
            L = lambda a, k: np.linspace(-a / 2, a / 2, k)
            X, Y = np.meshgrid(L(W, n), L(H, round(n * H / W)))
            # the other side of what is shown is plain: its own back, uncut
            if who[0] == 'b':
                yield S.patch(np.stack([X, Y, np.full_like(X, -D / 2)], -1), 'back', who), True, S.material(who, 'back')
            else:
                yield S.patch(np.stack([X, Y, np.full_like(X, D / 2)], -1), 'front', who), False, S.material(who, 'front')
            Z, X = np.meshgrid(L(D, 32), L(W, 60), indexing='ij')
            yield S.patch(np.stack([X, np.full_like(X, -H / 2), Z], -1), 'bottom'), False, S.material(who, 'bottom')
            yield S.patch(np.stack([X, np.full_like(X, H / 2), Z], -1), 'top'), True, S.material(who, 'top')
            Z, Y = np.meshgrid(L(D, 32), L(H, 80), indexing='ij')
            yield S.patch(np.stack([np.full_like(Y, W / 2), Y, Z], -1), 'right'), False, S.material(who, 'right')
            yield S.patch(np.stack([np.full_like(Y, -W / 2), Y, Z], -1), 'left'), True, S.material(who, 'left')
        return self.sheets(who, parts)

    def side(self, kind):
        """One side of a cube, facing up its own z, drawn in at the edges like the tiles."""
        S, r = self.S, 0.030

        def parts():
            from carved_tile import bilinear, picture
            a = np.linspace(-C / 2, C / 2, self.fine)
            X, Y = np.meshgrid(a, a)
            q = np.stack([X, Y, np.full_like(X, C / 2)], -1)
            c = np.clip(q, -(C / 2 - r), C / 2 - r)
            v = q - c
            v /= np.linalg.norm(v, axis=-1, keepdims=True)
            p = c + v * r
            k = 0.88                                        # the drawing sits a little inside the square
            d_ = picture(os.path.join(S.dir, f'cut-{kind}.png')) * S.m['span'] + S.m['min']
            x, y = p[..., 0] / k / S.m['w'] + 0.5, 0.5 - p[..., 1] / k / S.m['h']
            on = (x > 0) & (x < 1) & (y > 0) & (y < 1)
            ch, cw = d_.shape
            d = np.where(on, bilinear(d_, x * cw - 0.5, y * ch - 0.5), S.m['min'])
            g, texel = S.m['groove'], S.m['w'] / cw
            p = p - v * (g * (1 - np.exp(-np.maximum(d, 0) / (g * 0.62))) * texel)[..., None]
            uv = np.stack([np.clip(p[..., 0] / k / W + 0.5, 0.08, 0.92), np.clip(p[..., 1] / k / H + 0.5, 0.06, 0.94)], -1)
            yield (p, uv), False, S.material(str(kind), 'front')
        return self.sheets(f'side{kind}', parts)

    def cube(self, up, front, right, at=(0, 0, 0)):
        out = [self.side(up), self.side(front), self.side(right)]
        out[1].rotation_euler = (math.pi / 2, 0, 0)
        out[2].rotation_euler = (math.pi / 2, 0, math.pi / 2)
        back = slab('cubeback', rounded(C * 0.86, C * 0.86, 0.02, 4), -C * 0.43, C * 0.43, stuff('ivory_plain', '#f1ece0', 0.3), 0.01, 2)
        return group('cube', [*out, back], at)


def put(ob, x, y, z=0.0, yaw=0.0, lean=0.0, roll=0.0, lie=False, k=1.0):
    """A tile standing on its foot at (x, y, z), leaning back by `lean` and tilted by `roll`; or lying, face or back up."""
    ob.scale = (k,) * 3
    if lie:
        ob.location = (x, y, z + D / 2 * k)
        ob.rotation_euler = Euler((math.pi if lie == 'down' else 0, 0, yaw))
    else:
        ob.location = (x, y, z + k * (H / 2 * math.cos(lean) * math.cos(roll) + D / 2 * abs(math.sin(lean)) + W / 2 * abs(math.sin(roll))))
        ob.rotation_euler = (Matrix.Rotation(yaw, 3, 'Z') @ Matrix.Rotation(math.pi / 2 - lean, 3, 'X') @ Matrix.Rotation(roll, 3, 'Z')).to_euler()
    return ob


def rail(pts, r=0.020, closed=False):
    return tube('goldline', pts, r, T.gold(), 16, closed)


def head(at, way, r=0.055, h=0.11):
    """The point of an arrow."""
    o = lathe('head', turned([(0, 0, 1), (r * 0.92, 0, 1), (r, r * 0.12), (r * 0.94, r * 0.26), (r * 0.12, h * 0.93), (0, h, 1)], 5), T.gold(), 48)
    o.location = at
    o.rotation_euler = Vector(way).to_track_quat('Z', 'Y').to_euler()
    return o


def board(w, d, h, mat, rim=True, r=0.05, at=(0, 0, 0)):
    """A lacquered board with a gold line round its edge."""
    out = [slab('board', rounded(w, d, r, 8), 0, h, mat, 0.012, 4)]
    if rim:
        out.append(sweep('boardline', rounded(w - 0.045, d - 0.045, max(0.01, r - 0.02), 8), [(-0.008, h - 0.002), (-0.005, h + 0.006), (0.005, h + 0.006), (0.008, h - 0.002)], T.gold()))
    return group('board_', out, at)


def fit(elev, azim=0.0, fill=0.97, size=(400, 400), lens=120):
    """Looks at everything on the bench from `elev` degrees up and `azim` round, as near as its square allows."""
    sc = bpy.context.scene
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    pts = []
    for o in sc.objects:
        if o.type not in ('MESH', 'CURVE') or o.hide_render:
            continue
        me = o.evaluated_get(dg).to_mesh()
        a = np.empty(len(me.vertices) * 3, np.float32)
        me.vertices.foreach_get('co', a)
        a = a.reshape(-1, 3)[::max(1, len(me.vertices) // 4000)]
        M = np.array(o.matrix_world)
        pts.append(a @ M[:3, :3].T + M[:3, 3])
        o.evaluated_get(dg).to_mesh_clear()
    P = np.concatenate(pts)
    e, a = rad(elev), rad(azim)
    way = Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)))
    at, dist = Vector((P.max(0) + P.min(0)) / 2), 9.0
    cam = bench.camera(at + way * dist, at, lens)
    t = math.tan(math.atan(18 / lens))
    for _ in range(12):
        R = np.array(cam.rotation_euler.to_matrix())
        q = (P - np.array(cam.location)) @ R
        x, y = q[:, 0] / -q[:, 2] / t, q[:, 1] / -q[:, 2] / t
        cx, cy = (x.max() + x.min()) / 2, (y.max() + y.min()) / 2
        s = max(x.max() - x.min(), y.max() - y.min()) / 2 / fill
        at = at + Vector(R[:, 0]) * float(cx * t * dist) + Vector(R[:, 1]) * float(cy * t * dist)
        dist *= float(s)
        cam.location = at + way * dist
    return dict(size=size)


def begin(power=0.62, front=60):
    O.light(power, front, low=2.2)
    return Set()


# ---------------------------------------------------------------- the twenty

def solitaire():
    """A small pyramid, faces up."""
    S = begin()
    w, h = W + 0.012, H + 0.012
    for i, k in ((-1, bamboo(4)), (0, dots(2)), (1, char(3))):
        put(S.tile(k), i * w, -h / 2, lie='up')
    for i, k in ((-1, EAST), (0, SUMMER), (1, dots(8))):
        put(S.tile(k), i * w, h / 2, lie='up')
    put(S.tile(dots(5)), -w / 2, 0, D, lie='up')
    put(S.tile(char(8)), w / 2, 0, D, lie='up')
    put(S.tile(bamboo(1)), 0, 0, 2 * D, lie='up')
    return fit(50, -14)


def connect():
    """Two of a kind, and the gold line that finds its way round what lies between."""
    S = begin()
    w, h = W + 0.014, H + 0.014
    for x, col in ((-0.5, (dots(1), RED, dots(1))), (0.5, (bamboo(6), EAST, char(5)))):
        for j, k in enumerate(col):
            put(S.tile(k), x * w, (1 - j) * h, lie='up')
    z, x0, x1, r = 0.05, -w + 0.01, -w - 0.17, 0.075
    arc = lambda cx, cy, a0, a1: [(cx + r * math.cos(rad(a0 + (a1 - a0) * i / 10)), cy + r * math.sin(rad(a0 + (a1 - a0) * i / 10)), z) for i in range(11)]
    rail([(x0, h, z), *arc(x1 + r, h - r, 90, 180), *arc(x1 + r, -h + r, 180, 270), (x0, -h, z)], 0.028)
    return fit(58, 0)


def cascade():
    """Three columns, and the tile that is still falling."""
    S = begin()
    w = W + 0.014
    for x, col in ((-1, (bamboo(6), char(1))), (0, (dots(3),)), (1, (GREEN, dots(7)))):
        for j, k in enumerate(col):
            put(S.tile(k), x * w, 0, j * (H + 0.012))
    put(S.tile(dots(3)), 0.01, -0.02, H + 0.115, roll=rad(-13), yaw=rad(-6))
    return fit(14, -22)


def dimensions():
    """Cubes cut on every side."""
    S = begin()
    g = C + 0.012
    U, F, R = (bamboo(1), dots(5), char(7), PLUM), (RED, dots(3), char(2), EAST), (GREEN, bamboo(8), NORTH, dots(9))
    n = 0
    for x in (0, 1):
        for y in (0, 1):
            for z in (0, 1):
                if (x, y, z) == (0, 1, 0):
                    continue
                S.cube(U[(x + 2 * y) % 4], F[(x + 2 * z) % 4], R[(y + 2 * z) % 4], ((x - 0.5) * g, (y - 0.5) * g, (z + 0.5) * g))
                n += 1
    return fit(28, 42)


def triple():
    """Three of a kind in the tray, a fourth tile on its way."""
    S = begin()
    w = W + 0.02
    lac = T.lacquer('#7a1016', 'lac_red')
    board(3 * w + 0.16, 0.40, 0.06, lac)
    for i in (-1, 0, 1):
        put(S.tile(bamboo(3)), i * w, 0.03, 0.06, lean=rad(7))
    put(S.tile(ORCHID), 0.20, -0.02, 0.60, yaw=rad(-8), roll=rad(-15), lean=rad(4))
    return fit(18, 10)


def slide():
    """Three columns, the middle one pushed along until two of a kind meet."""
    S = begin()
    w, h = W + 0.014, H + 0.014
    for x, col, off in ((-1, (dots(4), WEST), 0), (0, (char(5), dots(4)), 0.5 * h), (1, (bamboo(7), RED), 0)):
        for j, k in enumerate(col):
            put(S.tile(k), x * w, (0.5 - j) * h + off, lie='up')
    y, z = -h - 0.20, 0.11
    rail([(0, y, z), (0, y + 0.22, z)], 0.036)
    head((0, y + 0.20, z), (0, 1, 0), 0.095, 0.15)
    return fit(56, 0)


def tower():
    """Tile on tile."""
    S = begin()
    w = W + 0.01
    ks = [dots(2), bamboo(5), char(4), dots(6), SOUTH, bamboo(2), char(9), dots(8)]
    for z in range(4):
        for i in (-1, 1):
            o = S.tile(ks[z * 2 + (i > 0)])
            if z % 2:
                put(o, 0, i * w / 2, z * (D + 0.004), yaw=math.pi / 2, lie='up')
            else:
                put(o, i * w / 2, 0, z * (D + 0.004), lie='up')
    put(S.tile(RED), 0, 0, 4 * (D + 0.004), yaw=rad(14), lean=rad(4))
    return fit(22, 28)


def arrows(at, r, spans, thick=0.030):
    """Arrows chasing each other round a ring that faces the eye."""
    for a0, a1 in spans:
        P = [Vector(at) + Vector((r * math.cos(rad(a)), 0, r * math.sin(rad(a)))) for a in np.linspace(a0, a1, 40)]
        rail(P, thick)
        head(P[-1], P[-1] - P[-3], thick * 2.6, thick * 4.6)


def shuffle():
    """Two tiles changing places."""
    S = begin()
    put(S.tile(MUM), -0.175, 0.02, 0.06, yaw=rad(10), roll=rad(5))
    put(S.tile(char(6)), 0.175, -0.02, 0.0, yaw=rad(10), roll=rad(5))
    arrows((0, 0, 0.235), 0.43, ((160, 62), (-20, -118)))
    return fit(10, 0)


def memory():
    """One turned up, its twin remembered, one still face down."""
    S = begin()
    put(S.tile('b0'), 0, 0.30, 0, yaw=math.pi)
    put(S.tile(PLUM), -0.25, 0, 0, yaw=rad(20), lean=rad(6))
    put(S.tile(PLUM), 0.25, 0, 0, yaw=rad(-20), lean=rad(6))
    return fit(20, 0)


def match3():
    """Three in a line, framed in gold."""
    S = begin()
    w, h = W + 0.014, H + 0.014
    for i, k in ((-1, char(2)), (0, bamboo(9)), (1, NORTH)):
        put(S.tile(k), i * w, h, lie='up')
    for i in (-1, 0, 1):
        put(S.tile(dots(3)), i * w, 0, 0.09, lie='up')
    f = rounded(3 * w + 0.09, H + 0.10, 0.07, 10)
    rail([(x, y, 0.09 + D * 0.50) for x, y in f], 0.024, True)
    return fit(54, 0)


def hourglass(at, k=1.0):
    g = T.gold()
    glass = stuff('blown', '#ffffff', 0.0, glass=1.0, ior=1.18)
    sand = O.ripple(stuff('sand', '#f2c25a', 0.8, emit='#e09a30', power=0.22), 260, 0.4, 0.004)
    p = [(0.030, 0.0), (0.150, 0.012), (0.172, 0.075), (0.160, 0.150), (0.085, 0.232), (0.030, 0.290), (0.030, 0.310), (0.085, 0.368), (0.160, 0.450), (0.172, 0.525), (0.150, 0.588), (0.030, 0.600)]
    out = [lathe('bulb', turned(p, 8), glass, 96)]
    low = [(0.0, 0.150), (0.03, 0.145), (0.10, 0.100), (0.150, 0.060), (0.158, 0.040), (0.140, 0.018), (0.03, 0.010), (0, 0.010)]
    top = [(0.0, 0.450), (0.06, 0.455), (0.148, 0.468), (0.142, 0.440), (0.078, 0.372), (0.026, 0.312), (0, 0.300)]
    out += [lathe('heap', turned(low[::-1], 5), sand, 72), lathe('left', turned(top[::-1], 5), sand, 72), tube('fall', [(0, 0, 0.30), (0, 0, 0.14)], 0.006, sand, 8)]
    for z, s in ((0, -1), (0.600, 1)):
        out.append(lathe('cap', [(r, z + s * q) for r, q in turned([(0, 0.0, 1), (0.195, 0.0, 1), (0.212, 0.012), (0.212, 0.034), (0.195, 0.048), (0.150, 0.056), (0.110, 0.072, 1), (0, 0.072, 1)], 5)], g, 96))
    for i in range(4):
        a = rad(45 + 90 * i)
        post = lathe('post', turned([(0.014, -0.01), (0.014, 0.18), (0.022, 0.24), (0.028, 0.30), (0.022, 0.36), (0.014, 0.42), (0.014, 0.61)], 6), g, 24)
        post.location = (0.190 * math.cos(a), 0.190 * math.sin(a), 0)
        out.append(post)
    return group('hourglass', out, (at[0], at[1], at[2] + 0.072 * k), scale=k)


def timed():
    """Sand running beside a tile."""
    S = begin()
    hourglass((-0.20, 0.06, 0), 0.92)
    put(S.tile(GREEN), 0.22, -0.06, 0, yaw=rad(-16), lean=rad(5), k=1.22)
    return fit(14, 0)


def blitz():
    """A bolt of gold through a fan of tiles."""
    S = begin()
    for i, k in ((-1, char(7)), (1, bamboo(5)), (0, dots(6))):
        o = S.tile(k)
        a = rad(-21 * i)
        o.location = (0.27 * i, 0.05 * abs(i) + 0.10, 0.50 - 0.055 * abs(i))
        o.rotation_euler = (Matrix.Rotation(rad(84), 3, 'X') @ Matrix.Rotation(a, 3, 'Z')).to_euler()
    p = [(0.075, 0.50), (-0.215, -0.035), (-0.030, -0.035), (-0.115, -0.50), (0.225, 0.090), (0.035, 0.090), (0.205, 0.50)]
    b = slab('bolt', p, -0.035, 0.035, T.gold(), 0.016, 3)
    b.scale = (0.74,) * 3
    b.location, b.rotation_euler = (0.05, -0.20, 0.23), (rad(58), rad(6), rad(-6))
    return fit(12, 0)


def hexes():
    """A honeycomb of seven."""
    S = begin()
    w, h = W + 0.016, H + 0.016
    for (x, y), k in zip(((-1, 0), (0, 0), (1, 0), (-0.5, 1), (0.5, 1), (-0.5, -1), (0.5, -1)), (dots(1), RED, bamboo(3), EAST, dots(9), char(4), SPRING)):
        put(S.tile(k), x * w, y * h, 0.07 if (x, y) == (0, 0) else 0, lie='up')
    return fit(56, 0)


def colour():
    """Three lanes, each sorted to a suit."""
    S = begin()
    w, h = W + 0.10, H + 0.014
    for x, c, ks in ((-1, '#0c4a34', (dots(2), dots(5), dots(8))), (0, '#7a1016', (char(1), char(6), char(9))), (1, '#142c66', (bamboo(2), bamboo(4), bamboo(6)))):
        board(W + 0.075, 3 * h + 0.07, 0.05, T.lacquer(c, 'lac' + c), at=(x * w, 0, 0))
        for j, k in enumerate(ks):
            put(S.tile(k), x * w, (1 - j) * h, 0.05, lie='up')
    return fit(58, 0)


def survival():
    """Rows on the march, and the rope they must not cross."""
    S = begin()
    w = W + 0.03
    for y, ks in ((0.76, (bamboo(8), WEST, dots(4))), (0.38, (dots(7), GREEN, bamboo(2))), (0.0, (char(8), dots(1), SPRING))):
        for i, k in enumerate(ks):
            put(S.tile(k), (i - 1) * w, y)
    g = T.gold()
    for x in (-0.50, 0.50):
        o = lathe('postlet', turned([(0, 0, 1), (0.070, 0, 1), (0.074, 0.012), (0.056, 0.026), (0.026, 0.036), (0.021, 0.17), (0.034, 0.182), (0.047, 0.205), (0.034, 0.232), (0, 0.244)], 5), g, 40)
        o.location = (x, -0.36, 0)
    rope = T.lacquer('#8a0f1c', 'rope')
    tube('rope', [(x, -0.36, 0.175 - 0.080 * (1 - (x / 0.50) ** 2)) for x in np.linspace(-0.50, 0.50, 40)], 0.024, rope, 16)
    return fit(32, 0)


def treasure():
    """Backs, a clue in dots, and the flower that was under one of them."""
    S = begin()
    w, h = W + 0.014, H + 0.014
    for x, y in ((-1, 1), (0, 1), (1, 1), (1, 0)):
        put(S.tile('b0'), x * w, (y - 0.5) * h, yaw=math.pi, lie='down')
    put(S.tile(dots(2)), -w, -0.5 * h, lie='up')
    put(S.tile(AUTUMN), 0, -0.62 * h, 0.05, lean=rad(16), k=1.12)
    c = O.points_coin(0.105, 0.028)
    for x, y, z, tip in ((0.36, -0.52, 0, 0), (0.50, -0.44, 0, 0), (0.42, -0.47, 0.028, 0), (-0.36, -0.54, 0, 0)):
        q = O.again(c)
        q.location, q.rotation_euler = (x, y, z), (tip, 0, x * 9)
    for o in [c, *bench.kids(c)]:
        o.hide_render = True
    return fit(36, 0)


def crown(at, r=0.17, h=0.17):
    g = T.gold()
    n, seg = 5, 20
    V, F = [], []
    for i in range(n * seg):
        t = (i / seg) % 1
        a = 2 * math.pi * i / (n * seg) - math.pi / 2
        up = h * (0.42 + 0.58 * abs(2 * t - 1) ** 1.35)
        flare = 1 + 0.16 * up / h
        V += [(r * math.cos(a), r * math.sin(a), 0), (r * flare * math.cos(a), r * flare * math.sin(a), up)]
    for i in range(n * seg):
        j = (i + 1) % (n * seg)
        F.append((2 * i, 2 * j, 2 * j + 1, 2 * i + 1))
    wall = mesh('crown', V, F, g, True, angle=50)
    so = wall.modifiers.new('thick', 'SOLIDIFY')
    so.thickness = 0.020
    out = [wall, sweep('crownband', [(r * math.cos(a), r * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 96, endpoint=False)], [(-0.012, -0.004), (0.012, -0.006), (0.020, 0.006), (0.020, 0.030), (0.010, 0.040), (-0.012, 0.036)], g)]
    ruby = O.enamel('ruby', '#a50f24')
    for i in range(n):
        a = 2 * math.pi * i / n - math.pi / 2
        ball = lathe('ball', turned([(0, -0.026), (0.018, -0.019), (0.026, 0), (0.018, 0.019), (0, 0.026)], 5), g, 32)
        ball.location = (r * 1.16 * math.cos(a), r * 1.16 * math.sin(a), h + 0.012)
        gem = lathe('stud', turned([(0, 0.020), (0.014, 0.015), (0.020, 0, 1)], 5), ruby, 24)
        b = a + math.pi / n
        gem.location = (r * 1.10 * math.cos(b), r * 1.10 * math.sin(b), 0.018)
        gem.rotation_euler = Vector((math.cos(b), math.sin(b), 0)).to_track_quat('Z', 'Y').to_euler()
        out += [ball, gem]
    return group('crown_', out, at)


def boss():
    """A great tile in a crown, over three small ones."""
    S = begin()
    board(0.84, 0.52, 0.20, T.lacquer('#7a1016', 'lac_red'), r=0.06, at=(0, 0.36, 0))
    put(S.tile(RED), 0, 0.36, 0.20, k=1.75)
    c = crown((0, 0.36, 0.20 + H * 1.75 + 0.002), 0.225, 0.21)
    c.rotation_euler = (rad(10), 0, 0)
    for i, k in enumerate((dots(5), bamboo(6), SOUTH)):
        put(S.tile(k), (i - 1) * (W + 0.014) * 0.95, -0.12, lean=rad(8), k=0.95)
    return fit(14, -14)


def oval_link(a, b, turn, k=1.0):
    P = [(0.115 * k * math.cos(t) * 1.45, 0.075 * k * math.sin(t), 0) for t in np.linspace(0, 2 * math.pi, 48, endpoint=False)]
    o = tube('link', P, 0.021 * k, T.gold(), 16, True)
    o.location = (Vector(a) + Vector(b)) / 2
    o.rotation_euler = ((Vector(b) - Vector(a)).to_track_quat('X', 'Z').to_matrix() @ Matrix.Rotation(turn, 3, 'X')).to_euler()
    return o


def chain():
    """One suit, linked."""
    S = begin()
    w, h = 0.185, 0.235
    for x, z, k in ((-1, 1, dots(4)), (1, 1, dots(7)), (-1, -1, dots(3)), (1, -1, dots(6))):
        put(S.tile(k), x * w, 0, 0.5 + z * h - H / 2)
    y = -0.045
    for z in (-1, 1):
        oval_link((-0.06, y, 0.5 + z * h), (0.06, y, 0.5 + z * h), rad(62), 0.86)
    for x in (-1, 1):
        oval_link((x * w, y, 0.44), (x * w, y, 0.56), rad(62), 0.86)
    return fit(10, -16)


def rush():
    """Four, five, and the six flying in."""
    S = begin()
    put(S.tile(bamboo(4)), -0.24, 0.02, 0, lean=rad(5))
    put(S.tile(bamboo(5)), 0.075, 0.02, 0, lean=rad(5))
    put(S.tile(bamboo(6)), 0.30, -0.05, 0.40, yaw=rad(-12), roll=rad(-17))
    for z, a, b in ((0.88, 0.04, 0.30), (0.74, -0.24, 0.10), (0.60, -0.16, 0.12)):
        P = [Vector((x, 0.0, z + (x - a) * 0.10)) for x in np.linspace(a, b, 16)]
        tube('dash', P, 0.024, T.gold(), 14, False, [max(0.12, math.sin(math.pi * i / 15) ** 0.55) for i in range(16)])
    return fit(12, 0)


def dungeon():
    """The Red Dragon, the key, and the door at the end."""
    S = begin()
    stone = O.ripple(stuff('flag', '#4a5550', 0.55), 30, 0.5, 0.01)
    dark = stuff('dark', '#020504', 0.9)
    # an arched gate in stone, with a gold edge
    def arch(w, h, n=24):
        r = w / 2
        return [(-r, 0), (r, 0)] + [(r * math.cos(math.pi * i / n), h - r + r * math.sin(math.pi * i / n)) for i in range(n + 1)]
    gate = slab('gate', arch(1.04, 0.98), 0, 0.10, stone, 0.02, 4)
    door = slab('doorway', arch(0.74, 0.80), 0.09, 0.112, dark, 0.004, 2)
    line = sweep('gateline', arch(0.76, 0.81), [(-0.004, 0.10), (0.0, 0.124), (0.018, 0.128), (0.030, 0.112), (0.030, 0.096)], T.gold())
    G = group('gate_', [gate, door, line], (0, 0.42, 0.0), (math.pi / 2, 0, 0))
    put(S.tile(RED), -0.16, 0.06, 0.0, yaw=rad(12), lean=rad(4), k=1.35)
    K = O.key()
    K.scale = (0.40,) * 3
    K.rotation_euler = (Matrix.Rotation(rad(-8), 3, 'Z') @ Matrix.Rotation(rad(74), 3, 'X') @ Matrix.Rotation(rad(16), 3, 'Z')).to_euler()
    K.location = (0.33, -0.12, 0.33)
    return fit(14, 0)


NAMES = dict(solitaire=solitaire, connect=connect, cascade=cascade, dimensions=dimensions, triple=triple, slide=slide, tower=tower, shuffle=shuffle, memory=memory, match3=match3,
             timed=timed, blitz=blitz, hex=hexes, colour=colour, survival=survival, treasure=treasure, boss=boss, chain=chain, rush=rush, dungeon=dungeon)
SCENES = {f'mini-{k}': f for k, f in NAMES.items()}


def look(scenes, argv):
    """All of `scenes`, small and quick, on one sheet: SHEET.png [size=160] [samples=16] [names=a,b,c]"""
    import time
    from PIL import Image, ImageDraw
    from finish import develop, load
    from publish import PIECE
    o = dict(v.split('=', 1) for v in argv[1:])
    names = o['names'].split(',') if 'names' in o else list(scenes)
    n, cols = int(o.get('size', 160)), min(5, len(names))
    page = Image.new('RGB', (cols * (n + 10), math.ceil(len(names) / cols) * (n + 26)), (13, 38, 28))
    for i, k in enumerate(names):
        t = time.time()
        scenes[k]()
        sc = bpy.context.scene
        r, c = sc.render, sc.cycles
        r.resolution_x = r.resolution_y = n
        r.film_transparent = True
        c.samples, c.use_adaptive_sampling, c.use_denoising = int(o.get('samples', 16)), True, True
        c.max_bounces, c.transmission_bounces, c.caustics_reflective, c.caustics_refractive = 8, 8, False, False
        c.film_transparent_glass = True
        r.image_settings.file_format, r.image_settings.color_mode, r.image_settings.color_depth = 'OPEN_EXR', 'RGBA', '16'
        r.filepath = f'/tmp/look-{os.getpid()}.exr'
        bpy.ops.render.render(write_still=True)
        im = np.clip(develop(load(r.filepath), **PIECE), 0, 1)
        os.remove(r.filepath)
        p = Image.fromarray((im * 255 + 0.5).astype(np.uint8), 'RGBA')
        at = (i % cols * (n + 10) + 5, i // cols * (n + 26) + 5)
        page.paste(p, at, p)
        ImageDraw.Draw(page).text((at[0] + 2, at[1] + n + 4), k, fill=(233, 207, 132))
        page.save(argv[0])
        print(k, '%.1f s' % (time.time() - t), flush=True)


if __name__ == '__main__':
    look(NAMES, sys.argv[1:])
