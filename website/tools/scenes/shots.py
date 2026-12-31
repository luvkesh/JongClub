"""The website's scenes: what stands where, how it is lit, and from where it is seen. See render.py."""
import math
import os

from mathutils import Matrix, Vector

import things as T
from bench import *   # noqa: F401,F403
from bench import MM, ROOM, ROOT, STAND, rgb


# The first picture of each film, for what its light throws on polished things.
SCREENS = {k: os.path.join(ROOT, 'website', 'video', f'screen-{k}-poster.jpg') for k in ('learn', 'club')}


def desk(w=16.0, d=8.0, inset=0.55, at=(0, 0, 0)):
    """A club desk: a walnut frame with a moulded edge, a green hide top tooled in gold. Its surface is at z = 0."""
    wood, skin, leaf = walnut(), hide(), gold()
    out = [slab('desktop', rounded(w, d, 0.10, 6), -0.42, -0.004, wood, 0.05, 4, 0.02)]
    out.append(sweep('moulding', rounded(w, d, 0.10, 6), [(0.0, -0.42), (0.05, -0.44), (0.09, -0.48), (0.10, -0.55), (0.06, -0.60), (0.0, -0.62)], wood))
    out.append(slab('skin', rounded(w - 2 * inset, d - 2 * inset, 0.05, 4), -0.02, 0.0, skin, 0.004, 2, 0))
    for a, b in ((0.16, 0.030), (0.24, 0.010)):
        o = rounded(w - 2 * inset - 2 * a, d - 2 * inset - 2 * a, 0.05, 4)
        out.append(sweep('tooling', o, [(0.0, 0.0012), (-b, 0.0012)], leaf))
    return group('desk', out, at)


def tile(S, kind, at, yaw=0.0, lean=0.0, lie=None):
    """A carved tile standing at `at` (its foot), or lying: 'up' shows its face, 'down' its back."""
    o = S.tile(kind)
    x, y, z = at
    if lie:
        o.location = (x, y, z + 0.11)
        o.rotation_euler = Euler((0 if lie == 'up' else math.pi, 0, yaw))
    else:
        o.location = (x, y, z + 0.2 * math.cos(lean) + 0.11 * abs(math.sin(lean)))
        o.rotation_euler = STAND(yaw, lean)
    return o


# Where the club's walls lie, as turns that bring each one behind the desk (game x and z -> the bench's x and y).
FIRE, STEPS, BAY, PRINTS, DOOR, BAR, BAY2, CASE = (math.radians(a) for a in (0, 45, 90, 135, 180, -135, -90, -45))


def before(wall, away, along=0.0, high=0.9):
    """The spot `away` from a wall and `along` it (to the right as you face it), at `high` on the game's scale."""
    out = {FIRE: (0, -1), STEPS: (1, -1), BAY: (1, 0), PRINTS: (1, 1), DOOR: (0, 1), BAR: (-1, 1), BAY2: (-1, 0), CASE: (-1, -1)}[wall]
    n = math.hypot(*out)
    ox, oz = out[0] / n, out[1] / n
    rx, rz = -oz, ox                                  # to the right of someone who faces it
    d = 18.0 - away
    return (ox * d + rx * along, high, oz * d + rz * along)


def lit(obs, name='lit'):
    """A set of things that a light can be kept to."""
    c = bpy.data.collections.new(name)
    for o in obs:
        for q in [o] + kids(o):
            if q.type == 'MESH':
                c.objects.link(q)
    return c


LEARN = dict(at=(0.25, -10.2, 2.62), to=(0.25, 0.0, 1.07), lens=42, fstop=0.75, focus=(-0.4, -0.9, 0.6))


def learn(tall=False):
    """Half past seven: the first lesson, on a desk in the corner by the prints. `tall` is the same moment for a phone:
    the left half of the picture, a little deeper, with the tiles drawn up in front of the laptop."""
    sc, spec, room = club(3.4, before(PRINTS, 9.0, -1.2, 1.95), PRINTS)
    if tall:
        desk(20, 12, at=(0, -0.6, 0))
    else:
        desk(20, 9, at=(0, 0.9, 0))
    L, (lid, quad) = T.laptop()
    L.location, L.rotation_euler, L.scale = (-1.62, 0.35, 0), (0, 0, math.radians(7)), (1.14,) * 3
    C, (steam, r) = T.bowl()
    C.location, C.scale = ((-2.27, -2.42, 0) if tall else (-2.24, -2.38, 0)), (1.05,) * 3
    S = tiles()
    row = []
    stood = ((31, (-1.02, -3.02, 0), -0.20), (18, (-0.42, -3.17, 0), 0.05), (34, (0.20, -3.14, 0), 0.28)) if tall else ((31, (0.70, -1.80, 0), -0.20), (18, (1.32, -1.99, 0), 0.05), (34, (1.97, -2.02, 0), 0.28))
    for k, at, yaw in stood:
        o = tile(S, k, at, yaw)
        o.scale = (1.45,) * 3
        row.append(o)
    if tall:
        T.fallen([(-1.30, -3.72, 0, 0), (0.16, -3.86, 0, 1), (-2.30, -3.70, 0, 0)], 4)
    else:
        B = T.book()
        B.location, B.rotation_euler, B.scale = (3.85, -1.25, 0), (0, 0, math.radians(-66)), (1.05,) * 3
        T.fallen([(3.42, -1.62, 24 * MM * 1.05, 1), (2.66, -2.55, 0, 0), (2.98, -2.78, 0, 0), (0.05, -2.75, 0, 0), (-1.25, -2.95, 0, 0), (4.35, -2.55, 0, 0)], 4)
    camera(**LEARN)
    size = (1788, 920)
    if tall:
        size = window(size, -10, 60, 1000, 1000)
    area('key', (-6.5, -5.5, 6.5), (-1.5, 0, 0.4), (2.2, 2.2), 420, (1, 0.86, 0.66))
    area('back', (3.5, 6, 5.0), (-1, 0, 0.4), (2.5, 1.0), 240, (1, 0.78, 0.5), seen=False)
    area('rim', (-3.5, 4.6, 4.6), (-1.6, 1.4, 2.2), (4.0, 0.7), 90, (1, 0.80, 0.55), only=lit([L], 'laptop'))
    at = (-0.4, -3.1, 0.2) if tall else (1.2, -1.9, 0.2)
    area('faces', (at[0] - 0.2, at[1] - 6.1, 4.0), at, (3.0, 1.6), 130, (1, 0.97, 0.93), only=lit(row, 'tiles'))
    return dict(size=size, exposure=spec['exposure'] - 0.2, screen=(lid, quad), steam=[(C, steam, r)])


def window(size, x, y, w, h):
    """Turns the camera's picture (`size` pixels) into the part of it at x, y that is `w` by `h`: same lens, same place."""
    c = bpy.context.scene.camera.data
    W, H = size
    big = max(w, h)
    c.sensor_width = c.sensor_width * big / W
    c.shift_x, c.shift_y = (x + w / 2 - W / 2) / big, (H / 2 - y - h / 2) / big
    return (w, h)


def studio():
    """The same evening with no room round it, for the things that hang in front of a scene and move on their own."""
    sc = bare()
    bg = sc.world.node_tree.nodes['Background']
    bg.inputs[0].default_value, bg.inputs[1].default_value = (0.10, 0.075, 0.05, 1), 0.7
    return sc


def bough(path, seed, twigs=13, spread=0.66, size=0.172, density=1.12, white=False, frame=(1788, 920), thick=0.050):
    """A plum bough on its own, seen by the lesson's lens. `path` is in that picture's own pixels."""
    studio()
    W, H = frame
    k = 222.0                                           # its pixels to the unit, where the bough hangs
    at = lambda x, y, d: (0.25 + (x - W / 2) / k, -0.8 + d, 1.07 + 0.09 + (H / 2 - y) / k)
    T.branch([at(x, y, 0.1 * (-1) ** i) for i, (x, y) in enumerate(path)], thick, seed, twigs, spread, size, density, white=white)
    camera(**LEARN)
    bpy.context.scene.camera.data.lens = 42 * W / 1788 if W < 1788 else 42
    if W < 1788:
        bpy.context.scene.camera.data.sensor_width = 36 * W / 1788
        bpy.context.scene.camera.data.lens = 42
    mid = at(*path[len(path) // 2], 0)
    x, y, z = mid
    area('key', (x - 0.6, y - 6.7, z + 2.9), mid, (2.0, 2.0), 520, (1, 0.93, 0.86))
    area('lamp', (x - 2.2, y + 4.3, z - 1.4), mid, (1.2, 1.2), 300, (1, 0.70, 0.40))
    area('sky', (x + 3.9, y + 1.8, z + 3.4), mid, (3.0, 3.0), 120, (0.75, 0.88, 1.0))
    return dict(size=frame)


CLUB = dict(at=(0.55, -10.2, 2.35), to=(0.55, 0.0, 1.02), lens=42, fstop=0.75, focus=(-0.6, -1.0, 0.6))


def console(w=24.0, d=8.0, at=(0, 0, 0)):
    """A green marble top on a gilt moulding, polished enough to hold the lights of the city."""
    o = rounded(w, d, 0.12, 6)
    out = [slab('top', o, -0.34, 0.0, T.verde('verde_top', 3.0, '#12503a', (0.10, 0.34), 0.35), 0.09, 6, 0.05),
           sweep('gilt', rounded(w - 0.2, d - 0.2, 0.1, 6), [(0.0, -0.34), (0.05, -0.36), (0.075, -0.41), (0.05, -0.46), (0.0, -0.48)], gold()),
           slab('apron', rounded(w - 0.4, d - 0.4, 0.1, 6), -1.4, -0.47, walnut(), 0.02, 2)]
    return group('console', out, at)


def night():
    """Midnight: the club's own page on a tablet, in the bay with the city behind it, and the Season Finals cup."""
    ties = [('small', ('cloth', 'plain', 'metal', 'brass'), (15.4, y, 2.2), (18.6, y + 3.4, 3.1)) for y in (-6.4, 3.0)]
    sc, spec, room = club(3.4, before(BAY, 9.0, 2.2, 1.95), BAY, lights=True, without=ties)
    console(at=(0, 0.7, 0))
    A, (lid, quad) = T.tablet(film=SCREENS['club'])
    A.location, A.rotation_euler, A.scale = (-1.58, -0.2, 0), (0, 0, math.radians(7)), (1.12,) * 3
    U = T.trophy(0.112)
    U.location, U.rotation_euler = (0.70, -1.0, 0), (0, 0, 0.25)
    T.fallen([(-0.35, -2.35, 0, 0), (-0.10, -2.55, 0, 0), (1.75, -2.15, 0, 1), (2.35, -2.45, 0, 0), (-3.6, -2.2, 0, 0)], 9)
    camera(**CLUB)
    ROOM.append(area('wash', (8.0, 21.0, 7.0), (10.0, 31.0, 2.5), (7.0, 2.0), 520, (1, 0.82, 0.60)))
    area('key', (-6.0, -6.5, 6.0), (-1.5, 0, 0.8), (2.4, 2.4), 420, (1, 0.90, 0.74))
    area('moon', (2.0, 8.0, 6.0), (-0.5, 0, 0.6), (5.0, 2.0), 260, (0.55, 0.72, 1.0), seen=False)
    area('rim', (-3.6, 4.2, 4.0), (-1.6, 0.4, 1.6), (4.0, 0.7), 120, (0.70, 0.82, 1.0), only=lit([A], 'slate_'))
    area('cup', (2.6, -5.5, 3.4), (0.62, -0.9, 0.8), (1.2, 2.0), 130, (1, 0.92, 0.78), only=lit([U], 'cup_'))
    return dict(size=(1700, 850), screen=(lid, quad), soft=0.22)


def side_table(w=17.0, d=7.6, at=(0, 0, 0)):
    """The club's side table: rosewood with a brass line let into its top."""
    wood, line = rosewood(), brass()
    o = rounded(w, d, 0.16, 8)
    out = [slab('sidetop', o, -0.30, 0.0, wood, 0.05, 5, 0.03),
           sweep('sidemould', rounded(w - 0.1, d - 0.1, 0.12, 6), [(0.0, -0.30), (0.04, -0.33), (0.05, -0.38), (0.0, -0.42)], wood)]
    for a, b in ((0.36, 0.035), (0.44, 0.012)):
        out.append(sweep('sideline', rounded(w - 2 * a, d - 2 * a, 0.10, 5), [(0.0, 0.0010), (-b, 0.0010)], line))
    return group('sidetable', out, at)


def ritual():
    """Half past nine: tea goes round. The tray by the fire, with the pot, the winnings and the dice."""
    pot = [('small', None, (-8.2, 12.0, -1.7), (-2.5, 17.95, 5.0))]
    sc, spec, room = club(3.4, before(FIRE, 9.0, -3.0, 0.95), FIRE, without=pot)
    side_table(at=(1.0, -0.2, 0))
    B, floor = T.tray()
    B.location, B.rotation_euler = (1.62, 0.02, 0), (0, 0, math.radians(-6))
    on = lambda x, y, z=0.0: Matrix.Rotation(math.radians(-6), 3, 'Z') @ Vector((x, y, 0)) + Vector((1.62, 0.02, floor + z))
    P, tip = T.teapot()
    P.location, P.rotation_euler = on(-1.05, 0.72), (0, 0, math.radians(-16))
    C, (steam, r) = T.bowl()
    C.location, C.scale = on(-0.86, -0.78), (0.80,) * 3
    J = T.jar()
    J.location, J.rotation_euler = on(0.55, 0.88), (0, 0, 0.45)
    D, deep = T.dish()
    D.location, D.scale = on(1.56, 0.48), (1.1,) * 3
    dice = T.die()
    dice.location, dice.rotation_euler = on(1.32, 0.36, deep * 1.1 + 11.5 * MM), (0, 0, 0.5)
    for x, y, turn in ((1.70, 0.30, (math.pi / 2, 0, 0.2)), (1.56, 0.76, (0, math.pi / 2, 0.95))):
        o = link(dice.copy())
        o.location, o.rotation_euler = on(x, y, deep * 1.1 + 11.5 * MM), turn
    c = T.coin()
    import random
    rnd = random.Random(7)
    thick = 2.6 * MM
    first = True

    def put(x, y, z, turn):
        nonlocal first
        o = c if first else link(c.copy())
        first = False
        o.location, o.rotation_euler = on(x, y, z), turn
    for x, y, n in ((0.26, -0.44, 6), (0.64, -0.62, 9), (0.28, -0.86, 4)):
        for i in range(n):
            put(x + rnd.gauss(0, 0.010), y + rnd.gauss(0, 0.010), i * thick, (0, 0, rnd.uniform(0, 6.28)))
    put(0.99, -0.50, 0.075, (math.radians(-38), math.radians(24), 1.0))
    put(-0.02, -1.10, 0, (0, 0, 0.6))
    put(0.70, -1.06, 0, (0, 0, 2.2))
    g = T.ingot()
    for i, (x, y, z, turn) in enumerate(((1.42, -0.62, 0, (0, 0, 0.35)), (1.86, -0.92, 0, (0, 0, -0.5)), (1.30, -1.06, 0, (0, 0, 0.1)), (1.62, -0.84, 0.17, (0.05, -0.04, 0.9)))):
        o = g if not i else link(g.copy())
        o.location, o.rotation_euler = on(x, y, z), turn
    T.fallen([(-2.1, -1.35, 0, 0), (-1.75, -1.75, 0, 0), (-3.4, -0.7, 0, 1), (4.75, -1.5, 0, 0)], 21)
    camera((0.0, -12.05, 4.87), (0.0, 0.0, 0.0), 50, 0.75, (1.6, -0.6, 0.2))
    area('key', (-3.5, -4.5, 7.0), (1.2, 0, 0.2), (2.6, 2.6), 760, (1, 0.88, 0.70))
    area('hearth', (8.5, 6.5, 2.2), (2.0, 0, 0.3), (3.0, 2.0), 420, (1, 0.50, 0.20), seen=False)
    area('sky', (1.5, 1.5, 9.0), (1.8, 0, 0), (4, 4), 260, (1, 0.93, 0.84))
    return dict(size=(1570, 600), steam=[(C, steam, r), (P, tip, 0.05)], soft=0.25)


def oval(w, d, n=160, p=2.6):
    """A long oval, squarer than an ellipse."""
    out = []
    for i in range(n):
        a = 2 * math.pi * i / n
        c, q = math.cos(a), math.sin(a)
        out.append((w / 2 * math.copysign(abs(c) ** (2 / p), c), d / 2 * math.copysign(abs(q) ** (2 / p), q)))
    return out


def notched(w, h, r, n=5):
    """A plate whose corners are cut out round, as on a name board."""
    out = []
    for sx, sy, a0 in ((1, 1, 270), (-1, 1, 0), (-1, -1, 90), (1, -1, 180)):
        for i in range(n + 1):
            a = math.radians(a0 - 90 * i / n)
            out.append((sx * w / 2 + r * math.cos(a), sy * h / 2 + r * math.sin(a)))
    return out


# The bright strips of the shelves to the left of the fire, taken out where words are set over them.
SHELF = [('glow', ('glow',), (-18, 5.5, -2), (-5.8, 18, 11))]
WIND_X = [0.0, 0.405, 0.81, 1.215]


def winds(lit=False):
    """Nine o'clock: the four winds on their stand beside the table in play. `lit` gives each its own lamp."""
    sc, spec, room = club(3.4, (-2.0, 1.55, 6.5), 0.0, table=True, without=SHELF)
    side_table(9.0, 5.0, at=(0.3, 1.1, 0))
    wood, line, green = walnut(), brass(), hide('#0f3a2a', 'hide_stand')
    x0 = 0.055
    st = []
    o = oval(1.90, 0.74)
    st.append(slab('stand', o, 0.012, 0.105, wood, 0.022, 6, 0.012))
    st.append(sweep('standline', oval(1.904, 0.744), [(0, 0.052), (0.006, 0.056), (0.006, 0.066), (0, 0.070)], line))
    st.append(slab('standtop', oval(1.80, 0.64), 0.100, 0.1075, green, 0.004, 2, 0))
    st.append(sweep('standring', oval(1.815, 0.655), [(0.004, 0.105), (0.003, 0.109), (-0.003, 0.109), (-0.005, 0.107)], line))
    for x in (-0.8, 0.8):
        for y in (-0.2, 0.2):
            st.append(lathe('standfoot', [(0, 0), (0.04, 0), (0.045, 0.006), (0.036, 0.014), (0, 0.014)], line, 32, (x, y, 0)))
    group('stand_', st, (x0 + 0.60, 0.02, 0))
    S = tiles()
    row, marks = [], {}
    for i, x in enumerate(WIND_X):
        base = Vector((x0 + x, 0.10, 0.1075))
        hold = [slab('holder', rounded(0.345, 0.275, 0.02, 5), 0, 0.022, line, 0.006, 4, 0.002)]
        group('holder_', hold, base, (0, 0, -0.30))
        t = tile(S, 27 + i, base + Vector((0, 0, 0.0225)), -0.30, 0.0)
        row.append(t)
        P = [slab('plate', notched(0.36, 0.098, 0.018), 0, 0.012, stuff('enamel', '#0a2018', 0.12, coat=1.0, coat_rough=0.03), 0.002, 2, 0),
             sweep('plateline', notched(0.336, 0.074, 0.014), [(0.0, 0.0125), (0.0035, 0.0140), (0.007, 0.0125)], line)]
        P[1].data.materials[0] = line
        g = group('plate_', P, Vector(((x0 + x) * 0.94, -0.165, 0.1375)), (math.radians(66), 0, 0))        # under its tile, seen from the lens
        marks[('east', 'south', 'west', 'north')[i]] = (g, (0, 0, 0.0135))
    T.fallen([(-0.62, -0.42, 0, 0), (-0.38, -0.52, 0, 0), None, (0.02, -0.56, 0, 0)], 33, 0.105)      # none under the words
    camera((0.0, -3.98, 0.66), (0.0, 0.0, 0.295), 42, 0.26, (0.7, -0.04, 0.3))
    area('key', (-2.2, -3.4, 3.2), (0.7, 0, 0.2), (1.2, 1.2), 88, (1, 0.93, 0.82))
    area('rim', (2.6, 2.4, 1.8), (0.8, 0, 0.25), (1.2, 0.6), 60, (1, 0.72, 0.42), seen=False)
    area('low', (0.7, -2.6, 0.5), (0.7, 0, 0.12), (2.4, 0.3), 9, (1, 0.80, 0.55))
    if lit:
        for x in WIND_X:
            spot('lamp', (x0 + x - 0.10, -1.5, 1.6), (x0 + x, 0.03, 0.28), 74, 15, 0.8, 0.05, (1, 0.94, 0.84))
    return dict(size=(1570, 540), marks=marks, soft=0.2)


def walls(S, off=2.86, stacks=18):
    """The four walls, built and ready: tiles face down, two high."""
    backs = []
    for i in range(3):
        o = tile(S, f'b{i}', (0, 0, 0), 0, 0, 'down')
        backs.append(o)
        bpy.context.scene.collection.objects.unlink(o)
    import random
    rnd = random.Random(12)
    out = []
    for q in range(4):
        R = Matrix.Rotation(q * math.pi / 2, 4, 'Z')
        for i in range(stacks):
            for lay in (0, 1):
                o = link(rnd.choice(backs).copy())
                x = (i - (stacks - 1) / 2) * 0.302 - 0.26
                M = Matrix.Translation((x + rnd.gauss(0, 0.002), -off + rnd.gauss(0, 0.004), 0.11 + 0.2205 * lay + 0.001))
                o.matrix_world = R @ M @ Euler((math.pi, 0, rnd.gauss(0, 0.006))).to_matrix().to_4x4()
                out.append(o)
    return out


def arrive():
    """Seven o'clock: the table is built and waiting, and the first tile stands ready."""
    sc, spec, room = club(1.0, (0, 0, 0), 0.0, table=True, without=SHELF)
    S = tiles()
    walls(S)
    e = tile(S, 27, (-1.30, -3.50, 0.0), 0.24, 0.08)
    T.fallen([(-0.72, -3.42, 0, 0), (-0.42, -3.72, 0, 0), (0.35, -3.55, 0, 1)], 41, 0.085)
    camera((0.42, -9.0, 1.35), (0.42, 0.0, 1.35), 40, 0.45, (-1.2, -3.3, 0.3))
    area('key', (-4.2, -6.4, 4.2), (-1.0, -3.0, 0.1), (1.6, 1.6), 170, (1, 0.90, 0.74))
    area('faces', (-1.6, -8.5, 1.6), (-1.30, -3.5, 0.2), (0.8, 0.8), 34, (1, 0.96, 0.90), only=lit([e], 'east'))
    # the table belongs to what is near, the walls and shelves to what is far
    for o in list(ROOM):
        if o.name.startswith(('felt', 'table')):
            ROOM.remove(o)
    return dict(size=(1672, 1045), soft=0.30)


def share():
    """The picture that goes with a link: five tiles before the waiting table, room over the fire for the crest and the name."""
    sc, spec, room = club(1.0, (0, 0, 0), 0.0, table=True, without=SHELF)
    S = tiles()
    for o in walls(S):                                       # the near wall would stand behind the five
        if o.matrix_world.translation.y < -2.7:
            bpy.data.objects.remove(o)
    five = [tile(S, k, (x, -3.30 - 0.10 * abs(x) ** 2, 0.0), yaw, 0.07) for k, x, yaw in ((4, -0.76, 0.20), (18, -0.38, 0.09), (31, 0.0, 0.0), (13, 0.38, -0.09), (34, 0.76, -0.20))]
    T.fallen([(-1.14, -3.52, 0, 0), (1.13, -3.42, 0, 1), (1.02, -3.72, 0, 0)], 23, 0.075)
    camera((0, -6.08, 0.68), (0, -3.3, 0.65), 34, 0.55, (0, -3.36, 0.2))
    area('key', (-3.4, -6.6, 3.8), (0, -3.3, 0.2), (1.8, 1.8), 150, (1, 0.90, 0.74))
    area('faces', (0.4, -7.6, 1.5), (0, -3.3, 0.2), (1.4, 0.8), 42, (1, 0.96, 0.90), only=lit(five, 'five'))
    for o in list(ROOM):
        if o.name.startswith(('felt', 'table')):
            ROOM.remove(o)
    return dict(size=(1200, 630), soft=0.30)


def play_top():
    """Eight o'clock: the shelves and the fire across the room, over the first hand."""
    sc, spec, room = club(1.0, (0, 0, 0), 0.0)
    camera((-5.2, -7.0, 3.0), (3.4, 14.0, 3.6), 30, 0.9, (3.0, 8.0, 3.4))
    return dict(size=(1500, 440), soft=0.9)


def house():
    """The studio's own shelf: a green marble mantel, a candle, and the East tile the club is named under."""
    sc, spec, room = club(3.4, before(FIRE, 9.0, -1.9, 2.4), FIRE)
    console(at=(0, 0.7, 0))
    S = tiles()
    wood, metal_ = walnut(), brass()
    x, y = 2.45, -1.25
    st = [lathe('base', turned([(0, 0, 1), (0.92, 0, 1), (0.95, 0.02), (0.95, 0.07), (0.90, 0.11), (0.84, 0.125, 1), (0.84, 0.150, 1), (0.80, 0.175), (0.77, 0.180, 1), (0, 0.180, 1)], 6), wood, 160),
          lathe('basering', turned([(0.842, 0.124, 1), (0.862, 0.130), (0.862, 0.142), (0.842, 0.149, 1)], 4), metal_, 160)]
    group('round', st, (x, y, 0))
    e = tile(S, 27, (x, y, 0.180), -0.30)
    e.scale = (2.9,) * 3
    e.location.z = 0.180 + 0.2 * 2.9
    candle((4.35, -0.55, 0))
    T.fallen([(1.30, -2.35, 0, 0), (0.95, -2.10, 0, 0), (3.55, -2.35, 0, 1), (4.35, -2.45, 0, 0)], 51)
    camera((0.55, -10.2, 2.55), (0.55, 0.0, 1.72), 42, 0.75, (2.0, -1.2, 0.8))
    bpy.data.objects['glow'].visible_glossy = False          # no lamps mirrored under the words
    area('key', (-2.5, -6.5, 5.5), (2.4, -1.2, 0.8), (2.2, 2.2), 430, (1, 0.90, 0.76))
    area('faces', (0.8, -8.0, 2.6), (2.45, -1.25, 0.8), (1.4, 1.4), 70, (1, 0.96, 0.90), only=lit([e], 'east'))
    return dict(size=(1746, 1060), soft=0.22, marks=dict(flame=(None, (4.35, -0.55, 1.86))))


def candle(at):
    """A candle in a brass stick, burning."""
    g = brass()
    x, y, z = at
    lathe('stick', turned([(0, 0, 1), (0.34, 0, 1), (0.36, 0.02), (0.34, 0.06), (0.24, 0.10), (0.10, 0.16), (0.07, 0.24), (0.06, 0.36), (0.10, 0.42), (0.12, 0.47), (0.08, 0.52), (0.055, 0.62), (0.055, 0.84), (0.10, 0.90), (0.22, 0.95), (0.235, 0.985), (0.21, 0.995, 1), (0.12, 0.975, 1), (0.12, 1.02, 1), (0.098, 1.02, 1), (0.098, 0.98, 1), (0, 0.98, 1)], 6), g, 96, at)
    wax = stuff('wax', '#f3e6cc', 0.35, coat=0.3, sss=0.5, sss_radius=(1.0, 0.55, 0.28), sss_scale=0.16)
    lathe('wax', turned([(0.090, 0.99, 1), (0.090, 1.66), (0.086, 1.69), (0.072, 1.70), (0.045, 1.68), (0, 1.672, 1)], 5), wax, 64, at)
    tube('wick', [(x, y, z + 1.66), (x + 0.004, y, z + 1.72), (x + 0.010, y, z + 1.752)], 0.007, stuff('wick', '#1a0f08', 0.9), 8)
    d = bpy.data.lights.new('flame', 'POINT')
    d.energy, d.color, d.shadow_soft_size = 95, (1, 0.56, 0.22), 0.05
    o = link(bpy.data.objects.new('flame', d))
    o.location = (x, y, z + 1.86)
    o.visible_camera = False


BOUGHS = {
    'learn': dict(path=[(-85, 293), (59, 176), (226, 91), (405, 56), (582, 49), (759, 65)], seed=23),
    'club': dict(path=[(-70, 300), (50, 190), (200, 112), (370, 74), (540, 66)], seed=44, twigs=9, frame=(900, 460)),
    'arrive': dict(path=[(-70, 250), (90, 150), (270, 92), (470, 70), (680, 84), (880, 60)], seed=5, white=True, frame=(1200, 520)),
    'house': dict(path=[(1270, 300), (1120, 190), (950, 110), (760, 84), (560, 100), (380, 70)], seed=11, white=True, frame=(1200, 560)),
    'play': dict(path=[(1370, 330), (1230, 210), (1050, 130), (850, 90), (640, 100), (440, 66)], seed=31, frame=(1300, 560)),
}
SCENES = {'learn': learn, 'learn-tall': lambda: learn(True), 'club': night, 'ritual': ritual, 'rounds': winds, 'rounds-lit': lambda: winds(True), 'arrive': arrive, 'share': share, 'play-top': play_top, 'house': house,
          **{f'{n}-bough': (lambda k=k: bough(**k)) for n, k in BOUGHS.items()}}
