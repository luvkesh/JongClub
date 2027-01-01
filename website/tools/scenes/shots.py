"""The picture that goes with a link to the site: what stands where, how it is lit, and from where it is seen. See render.py."""
import math

from mathutils import Matrix

import things as T
from bench import *   # noqa: F401,F403
from bench import ROOM, STAND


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


def lit(obs, name='lit'):
    """A set of things that a light can be kept to."""
    c = bpy.data.collections.new(name)
    for o in obs:
        for q in [o] + kids(o):
            if q.type == 'MESH':
                c.objects.link(q)
    return c


# The bright strips of the shelves to the left of the fire, taken out where words are set over them.
SHELF = [('glow', ('glow',), (-18, 5.5, -2), (-5.8, 18, 11))]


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


SCENES = {'share': share}
