"""Building blocks for the JongClub rooms (Blender, bpy): a small joiner's kit of walls, panelling,
mouldings, niches, lattice screens, doors, columns, coffered ceilings, lamps and porcelain, each
made as real geometry in real materials so Cycles can light it (room_build.py bakes the result).

Everything is authored in the game's units and axes (y up, floor at y = -1.6, the table at the
origin, the player's seat on +z looking toward -z) and turned to Blender's z-up as it is added.
A `Wall` gives each wall its own frame: x along the wall (left to right seen from inside the room),
y up, z out of the wall into the room.
"""
import math, random
import bpy, bmesh
from mathutils import Vector, Matrix

FLOOR_Y = -1.6


def to_blender(p):
    return Vector((p[0], -p[2], p[1]))


# --------------------------------------------------------------------------- materials

_mats = {}


def _new(name):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes['Principled BSDF']
    return m, nt, b


def _set(b, **kw):
    names = {'color': 'Base Color', 'metal': 'Metallic', 'rough': 'Roughness', 'coat': 'Coat Weight', 'coat_rough': 'Coat Roughness',
             'sheen': 'Sheen Weight', 'emit': 'Emission Color', 'emit_strength': 'Emission Strength', 'spec': 'Specular IOR Level',
             'transmission': 'Transmission Weight', 'alpha': 'Alpha', 'ior': 'IOR'}
    for k, v in kw.items():
        inp = b.inputs[names[k]]
        if k in ('color', 'emit'):
            v = (*v, 1.0) if len(v) == 3 else v
        inp.default_value = v


def srgb(hexc):
    hexc = hexc.lstrip('#')
    c = [int(hexc[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(((x + 0.055) / 1.055) ** 2.4 if x > 0.04045 else x / 12.92 for x in c)


def mat_plain(name, color, rough=0.6, metal=0.0, coat=0.0, sheen=0.0):
    if name in _mats:
        return _mats[name]
    m, nt, b = _new(name)
    _set(b, color=srgb(color), rough=rough, metal=metal, coat=coat, sheen=sheen)
    _mats[name] = m
    return m


def mat_metal(name, color='#d9b36a', rough=0.28):
    return mat_plain(name, color, rough=rough, metal=1.0)


def mat_emit(name, color, strength, base='#000000'):
    if name in _mats:
        return _mats[name]
    m, nt, b = _new(name)
    _set(b, color=srgb(base), rough=0.8, emit=srgb(color), emit_strength=strength)
    _mats[name] = m
    return m


def mat_paper(name, paper, glow, at=(0.5, 0.35), strength=0.5, low=0.45, reach=0.75):
    """Shoji paper with a light behind it: brightest (and tinted by `glow`) round the point `at` of the
    panel's 0..1 UV, falling to `low` of that at the edges, so it reads as lit paper and not a flat card."""
    if name in _mats:
        return _mats[name]
    m, nt, b = _new(name)
    N, L = nt.nodes, nt.links
    uv = N.new('ShaderNodeUVMap')
    uv.uv_map = 'grain'
    dist = N.new('ShaderNodeVectorMath')
    dist.operation = 'DISTANCE'
    dist.inputs[1].default_value = (at[0], at[1], 0)
    L.new(uv.outputs['UV'], dist.inputs[0])
    fall = N.new('ShaderNodeMapRange')
    fall.interpolation_type = 'SMOOTHERSTEP'
    fall.inputs['From Min'].default_value = 0.0
    fall.inputs['From Max'].default_value = reach
    fall.inputs['To Min'].default_value = 1.0
    fall.inputs['To Max'].default_value = 0.0
    L.new(dist.outputs['Value'], fall.inputs['Value'])
    tint = N.new('ShaderNodeValToRGB')
    tint.color_ramp.elements[0].color = (*srgb(paper), 1)
    tint.color_ramp.elements[1].color = (*srgb(glow), 1)
    L.new(fall.outputs['Result'], tint.inputs['Fac'])
    power = N.new('ShaderNodeMapRange')
    power.inputs['To Min'].default_value = strength * low
    power.inputs['To Max'].default_value = strength
    L.new(fall.outputs['Result'], power.inputs['Value'])
    L.new(tint.outputs['Color'], b.inputs['Emission Color'])
    L.new(power.outputs['Result'], b.inputs['Emission Strength'])
    _set(b, color=srgb('#e8e2d8'), rough=0.85)
    _mats[name] = m
    return m


def mat_wood(name, dark, light, rough=0.36, coat=0.35, scale=1.0, contrast=1.0):
    """Polished timber: long figured grain along the 'grain' UV's u axis, with fine pores."""
    if name in _mats:
        return _mats[name]
    m, nt, b = _new(name)
    N, L = nt.nodes, nt.links
    uv = N.new('ShaderNodeUVMap')
    uv.uv_map = 'grain'
    mp = N.new('ShaderNodeMapping')
    mp.inputs['Scale'].default_value = (0.22 * scale, 2.6 * scale, 1)
    L.new(uv.outputs['UV'], mp.inputs['Vector'])
    n1 = N.new('ShaderNodeTexNoise')
    n1.inputs['Scale'].default_value = 3.0
    n1.inputs['Detail'].default_value = 6
    n1.inputs['Distortion'].default_value = 1.4
    L.new(mp.outputs['Vector'], n1.inputs['Vector'])
    mp2 = N.new('ShaderNodeMapping')
    mp2.inputs['Scale'].default_value = (0.6 * scale, 40 * scale, 1)
    L.new(uv.outputs['UV'], mp2.inputs['Vector'])
    n2 = N.new('ShaderNodeTexNoise')
    n2.inputs['Scale'].default_value = 4.0
    n2.inputs['Detail'].default_value = 3
    L.new(mp2.outputs['Vector'], n2.inputs['Vector'])
    mixf = N.new('ShaderNodeMath')
    mixf.operation = 'MULTIPLY_ADD'
    mixf.inputs[1].default_value = 0.7
    add = N.new('ShaderNodeMath')
    add.operation = 'MULTIPLY_ADD'
    add.inputs[1].default_value = 0.3
    L.new(n2.outputs['Fac'], add.inputs[0])
    add.inputs[2].default_value = 0.0
    L.new(n1.outputs['Fac'], mixf.inputs[0])
    L.new(add.outputs[0], mixf.inputs[2])
    ramp = N.new('ShaderNodeValToRGB')
    lo, hi = 0.5 - 0.22 * contrast, 0.5 + 0.22 * contrast
    ramp.color_ramp.elements[0].position = max(0.0, lo)
    ramp.color_ramp.elements[0].color = (*srgb(dark), 1)
    ramp.color_ramp.elements[1].position = min(1.0, hi)
    ramp.color_ramp.elements[1].color = (*srgb(light), 1)
    L.new(mixf.outputs[0], ramp.inputs['Fac'])
    L.new(ramp.outputs['Color'], b.inputs['Base Color'])
    bump = N.new('ShaderNodeBump')
    bump.inputs['Strength'].default_value = 0.06
    L.new(n2.outputs['Fac'], bump.inputs['Height'])
    L.new(bump.outputs['Normal'], b.inputs['Normal'])
    _set(b, rough=rough, coat=coat, coat_rough=0.12)
    _mats[name] = m
    return m


def mat_fabric(name, color, color2=None, scale=1.0, rough=0.92):
    """Wall silk or damask: a soft two-tone figure and a woven sheen."""
    if name in _mats:
        return _mats[name]
    m, nt, b = _new(name)
    N, L = nt.nodes, nt.links
    uv = N.new('ShaderNodeUVMap')
    uv.uv_map = 'grain'
    mp = N.new('ShaderNodeMapping')
    mp.inputs['Scale'].default_value = (1.1 * scale, 1.1 * scale, 1)
    L.new(uv.outputs['UV'], mp.inputs['Vector'])
    vor = N.new('ShaderNodeTexVoronoi')
    vor.feature = 'F2'
    vor.inputs['Scale'].default_value = 2.0
    vor.inputs['Randomness'].default_value = 0.0
    L.new(mp.outputs['Vector'], vor.inputs['Vector'])
    wave = N.new('ShaderNodeTexWave')
    wave.wave_type = 'RINGS'
    wave.inputs['Scale'].default_value = 3.0
    wave.inputs['Distortion'].default_value = 0.0
    L.new(vor.outputs['Distance'], wave.inputs['Vector'])
    ramp = N.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].position = 0.42
    ramp.color_ramp.elements[0].color = (*srgb(color), 1)
    ramp.color_ramp.elements[1].position = 0.58
    ramp.color_ramp.elements[1].color = (*srgb(color2 or color), 1)
    L.new(wave.outputs['Fac'], ramp.inputs['Fac'])
    L.new(ramp.outputs['Color'], b.inputs['Base Color'])
    _set(b, rough=rough, sheen=0.5)
    _mats[name] = m
    return m


def mat_porcelain(name, glaze, pattern=None, bands=3.0, rough=0.12, stripes=False):
    """Glazed porcelain; `pattern` paints a second colour in soft bands and sprays up the body."""
    if name in _mats:
        return _mats[name]
    m, nt, b = _new(name)
    N, L = nt.nodes, nt.links
    if pattern:
        tc = N.new('ShaderNodeTexCoord')
        mp = N.new('ShaderNodeMapping')
        mp.inputs['Scale'].default_value = (2.0, 2.0, bands)
        L.new(tc.outputs['Object'], mp.inputs['Vector'])
        n = N.new('ShaderNodeTexNoise')
        n.inputs['Scale'].default_value = 1.6
        n.inputs['Detail'].default_value = 2
        n.inputs['Distortion'].default_value = 2.0
        L.new(mp.outputs['Vector'], n.inputs['Vector'])
        ramp = N.new('ShaderNodeValToRGB')
        ramp.color_ramp.elements[0].position = 0.86 if stripes else 0.54
        ramp.color_ramp.elements[0].color = (*srgb(glaze), 1)
        ramp.color_ramp.elements[1].position = 0.9 if stripes else 0.6
        ramp.color_ramp.elements[1].color = (*srgb(pattern), 1)
        if stripes:
            # fine gilt lines round the body
            wv = N.new('ShaderNodeTexWave')
            wv.bands_direction = 'Z'
            wv.inputs['Scale'].default_value = bands
            L.new(tc.outputs['Object'], wv.inputs['Vector'])
            L.new(wv.outputs['Fac'], ramp.inputs['Fac'])
        else:
            L.new(n.outputs['Fac'], ramp.inputs['Fac'])
        L.new(ramp.outputs['Color'], b.inputs['Base Color'])
    else:
        _set(b, color=srgb(glaze))
    _set(b, rough=rough, coat=1.0, coat_rough=0.05)
    _mats[name] = m
    return m


def mat_stone(name, base, vein, rough=0.2, scale=1.0):
    if name in _mats:
        return _mats[name]
    m, nt, b = _new(name)
    N, L = nt.nodes, nt.links
    uv = N.new('ShaderNodeUVMap')
    uv.uv_map = 'grain'
    mp = N.new('ShaderNodeMapping')
    mp.inputs['Scale'].default_value = (0.5 * scale, 0.5 * scale, 1)
    L.new(uv.outputs['UV'], mp.inputs['Vector'])
    n = N.new('ShaderNodeTexNoise')
    n.inputs['Scale'].default_value = 2.5
    n.inputs['Detail'].default_value = 8
    n.inputs['Distortion'].default_value = 3.5
    L.new(mp.outputs['Vector'], n.inputs['Vector'])
    ramp = N.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].position = 0.485
    ramp.color_ramp.elements[0].color = (*srgb(base), 1)
    ramp.color_ramp.elements[1].position = 0.515
    ramp.color_ramp.elements[1].color = (*srgb(vein), 1)
    e = ramp.color_ramp.elements.new(0.545)
    e.color = (*srgb(base), 1)
    L.new(n.outputs['Fac'], ramp.inputs['Fac'])
    L.new(ramp.outputs['Color'], b.inputs['Base Color'])
    _set(b, rough=rough, coat=0.5)
    _mats[name] = m
    return m


def mat_image(name, path, emit=0.0, rough=0.7):
    """A painting or screen: an image on the 'grain' UV (0..1 across the piece)."""
    if name in _mats:
        return _mats[name]
    m, nt, b = _new(name)
    N, L = nt.nodes, nt.links
    uv = N.new('ShaderNodeUVMap')
    uv.uv_map = 'grain'
    tex = N.new('ShaderNodeTexImage')
    tex.image = bpy.data.images.load(path)
    tex.extension = 'EXTEND'
    L.new(uv.outputs['UV'], tex.inputs['Vector'])
    L.new(tex.outputs['Color'], b.inputs['Base Color'])
    if emit:
        L.new(tex.outputs['Color'], b.inputs['Emission Color'])
        b.inputs['Emission Strength'].default_value = emit
    _set(b, rough=rough)
    _mats[name] = m
    return m


def mat_glass(name, tint='#ffffff', rough=0.02):
    if name in _mats:
        return _mats[name]
    m, nt, b = _new(name)
    _set(b, color=srgb(tint), rough=rough, transmission=1.0, ior=1.45)
    _mats[name] = m
    return m


# --------------------------------------------------------------------------- the builder

class Frame:
    """A placement: local (x, y, z) -> game world. Right-handed: x along, y up, z toward the room."""

    def __init__(self, origin=(0, 0, 0), yaw=0.0):
        self.o = Vector(origin)
        self.yaw = yaw
        c, s = math.cos(yaw), math.sin(yaw)
        self.t = Vector((c, 0, -s))
        self.n = Vector((s, 0, c))

    def __call__(self, p):
        return self.o + self.t * p[0] + Vector((0, p[1], 0)) + self.n * p[2]

    def shifted(self, dx=0.0, dy=0.0, dz=0.0, yaw=0.0):
        return Frame(self((dx, dy, dz)), self.yaw + yaw)


IDENT = Frame()


class Builder:
    """Collects geometry into one mesh with a material per face and a 'grain' UV for the shaders."""

    def __init__(self):
        self.bm = bmesh.new()
        self.uv = self.bm.loops.layers.uv.new('grain')
        # The light-map atlas: every face belongs to a chart (a flat or unrolled patch measured in
        # world units), and finish() packs the charts into the unit square.
        self.bake = self.bm.loops.layers.uv.new('bake')
        self.chart = self.bm.faces.layers.int.new('chart')
        self.charts = []          # per chart: texel-density scale (lesser surfaces get fewer texels)
        self.mats = []
        self.lights = []

    def slot(self, mat):
        if mat not in self.mats:
            self.mats.append(mat)
        return self.mats.index(mat)

    def new_chart(self, minor=False):
        self.charts.append(0.5 if minor else 1.0)
        return len(self.charts) - 1

    def face(self, mat, pts, uvs=None, minor=False, smooth=False, chart=None):
        """pts: game-space points, counter-clockwise seen from the visible side. `chart` is
        (chart id, [(u, v) per point in world units]); without it the face is its own flat chart."""
        vs = [self.bm.verts.new(to_blender(p)) for p in pts]
        try:
            f = self.bm.faces.new(vs)
        except ValueError:
            return None
        f.material_index = self.slot(mat)
        f.smooth = smooth
        if uvs:
            for loop, t in zip(f.loops, uvs):
                loop[self.uv].uv = t
        if chart is None:
            P = [Vector(p) for p in pts]
            n = Vector((0, 0, 0))
            for i in range(len(P)):
                n += P[i].cross(P[(i + 1) % len(P)])
            if n.length < 1e-12:
                n = Vector((0, 1, 0))
            n.normalize()
            # the longest edge sets the chart's u axis, so long thin faces pack as long thin strips
            e = max(((P[(i + 1) % len(P)] - P[i]) for i in range(len(P))), key=lambda v: v.length)
            ux = e.normalized() if e.length > 1e-9 else Vector((1, 0, 0))
            vx = n.cross(ux)
            cuv = [((p - P[0]).dot(ux), (p - P[0]).dot(vx)) for p in P]
            cid = self.new_chart(minor)
        else:
            cid, cuv = chart
        f[self.chart] = cid
        for loop, t in zip(f.loops, cuv):
            loop[self.bake].uv = t
        return f

    def quad(self, mat, F, a, b, c, d, grain='x', minor=False, uv=None):
        """A flat quad from local corners (counter-clockwise from the visible side); grain along x or y."""
        pts = [F(p) for p in (a, b, c, d)]
        if uv is None:
            # project onto the quad's own plane
            e1 = (pts[1] - pts[0])
            e2 = (pts[3] - pts[0])
            l1, l2 = e1.length, e2.length
            if grain == 'x':
                uv = [(0, 0), (l1, 0), (l1, l2), (0, l2)] if l1 >= 0 else None
            else:
                uv = [(0, 0), (0, l1), (l2, l1), (l2, 0)]
            off = (pts[0].x * 0.37 + pts[0].y * 0.61 + pts[0].z * 0.23)
            uv = [(u + off, v + off * 0.7) for u, v in uv]
        return self.face(mat, pts, uv, minor)

    def picture(self, mat, F, x0, x1, y0, y1, z, u0=0.0, u1=1.0, detail=2.5):
        """An image (or the slice u0..u1 of a strip of them) flat on the wall, with extra texels for lettering."""
        f = self.quad(mat, F, (x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z), uv=[(u0, 0), (u1, 0), (u1, 1), (u0, 1)])
        self.charts[-1] = detail
        return f

    def box(self, mat, F, x0, x1, y0, y1, z0, z1, grain=None, minor=False, skip=''):
        """An axis-aligned block in frame F. `skip` lists faces to leave out: any of 'x-x+y-y+z-z+'
        ('z-' is the back against the wall). Grain runs along the block's longest side by default."""
        dx, dy, dz = abs(x1 - x0), abs(y1 - y0), abs(z1 - z0)
        if grain is None:
            grain = 'x' if dx >= dy and dx >= dz else ('y' if dy >= dz else 'z')
        P = lambda x, y, z: (x, y, z)
        faces = {
            'z+': ([P(x0, y0, z1), P(x1, y0, z1), P(x1, y1, z1), P(x0, y1, z1)], 'x' if grain == 'x' else 'y'),
            'z-': ([P(x1, y0, z0), P(x0, y0, z0), P(x0, y1, z0), P(x1, y1, z0)], 'x' if grain == 'x' else 'y'),
            'x+': ([P(x1, y0, z1), P(x1, y0, z0), P(x1, y1, z0), P(x1, y1, z1)], 'x' if grain == 'z' else 'y'),
            'x-': ([P(x0, y0, z0), P(x0, y0, z1), P(x0, y1, z1), P(x0, y1, z0)], 'x' if grain == 'z' else 'y'),
            'y+': ([P(x0, y1, z1), P(x1, y1, z1), P(x1, y1, z0), P(x0, y1, z0)], 'x' if grain == 'x' else 'y'),
            'y-': ([P(x0, y0, z0), P(x1, y0, z0), P(x1, y0, z1), P(x0, y0, z1)], 'x' if grain == 'x' else 'y'),
        }
        for k, (pts, g) in faces.items():
            if k in skip:
                continue
            self.quad(mat, F, *pts, grain=g, minor=minor or (k == 'y+' and y1 > 7.5))

    def moulding(self, mat, F, profile, x0, x1, caps=True, minor=False, smooth_angle=True):
        """A straight moulding along x: profile is (z, y) points running so that the visible side is on
        the left of the direction of travel... simply: listed from the bottom, up the room-facing side."""
        n = len(profile)
        d = 0.0
        ds = [0.0]
        for i in range(1, n):
            d += math.hypot(profile[i][0] - profile[i - 1][0], profile[i][1] - profile[i - 1][1])
            ds.append(d)
        L = abs(x1 - x0)
        off = F((x0, 0, 0)).x * 0.31 + F((x0, 0, 0)).z * 0.17
        c = self.new_chart(minor)
        for i in range(n - 1):
            (za, ya), (zb, yb) = profile[i], profile[i + 1]
            self.face(mat, [F((x0, ya, za)), F((x1, ya, za)), F((x1, yb, zb)), F((x0, yb, zb))],
                      [(off, ds[i]), (off + L, ds[i]), (off + L, ds[i + 1]), (off, ds[i + 1])], minor,
                      chart=(c, [(0, ds[i]), (L, ds[i]), (L, ds[i + 1]), (0, ds[i + 1])]))
        if caps:
            self.face(mat, [F((x0, y, z)) for z, y in profile], [(z, y) for z, y in profile], minor)
            self.face(mat, [F((x1, y, z)) for z, y in reversed(profile)], [(z, y) for z, y in reversed(profile)], minor)

    def moulding_y(self, mat, F, profile, y0, y1, minor=False):
        """A vertical moulding: profile is (x, z) points, counter-clockwise seen from above."""
        n = len(profile)
        d, ds = 0.0, [0.0]
        for i in range(1, n):
            d += math.hypot(profile[i][0] - profile[i - 1][0], profile[i][1] - profile[i - 1][1])
            ds.append(d)
        c = self.new_chart(minor)
        for i in range(n - 1):
            (xa, za), (xb, zb) = profile[i], profile[i + 1]
            self.face(mat, [F((xa, y0, za)), F((xb, y0, zb)), F((xb, y1, zb)), F((xa, y1, za))],
                      [(y0, ds[i]), (y0, ds[i + 1]), (y1, ds[i + 1]), (y1, ds[i])], minor,
                      chart=(c, [(0, ds[i]), (0, ds[i + 1]), (y1 - y0, ds[i + 1]), (y1 - y0, ds[i])]))

    def frame_rect(self, mat, F, x0, x1, y0, y1, w, z0, z1, profile=None):
        """A picture-frame of four mitred members round a rectangle (outer size given), width w."""
        prof = profile or [(z0, 0), (z1, 0.0), (z1, w * 0.55), (z0 + (z1 - z0) * 0.45, w)]
        # prof: (z, distance inward from the outer edge)
        def member(pa, pb, inward):
            # pa -> pb along the outer edge; inward = unit vector toward the centre (in xy)
            dirv = Vector((pb[0] - pa[0], pb[1] - pa[1]))
            ln = dirv.length
            dirv /= ln
            rows = []
            for z, d in prof:
                a = Vector(pa) + Vector(inward) * d + dirv * d
                b = Vector(pb) + Vector(inward) * d - dirv * d
                rows.append(((a.x, a.y, z), (b.x, b.y, z)))
            dd = 0.0
            c = self.new_chart()
            for i in range(len(rows) - 1):
                (a0, b0), (a1, b1) = rows[i], rows[i + 1]
                step = math.hypot(prof[i + 1][0] - prof[i][0], prof[i + 1][1] - prof[i][1])
                d0, d1 = prof[i][1], prof[i + 1][1]
                self.face(mat, [F(a0), F(b0), F(b1), F(a1)], [(0, dd), (ln, dd), (ln, dd + step), (0, dd + step)],
                          chart=(c, [(d0, dd), (ln - d0, dd), (ln - d1, dd + step), (d1, dd + step)]))
                dd += step
        member((x0, y0), (x1, y0), (0, 1))
        member((x1, y0), (x1, y1), (-1, 0))
        member((x1, y1), (x0, y1), (0, -1))
        member((x0, y1), (x0, y0), (1, 0))

    def lathe(self, mat, F, profile, cx, cy, cz, seg=20, a0=0.0, a1=2 * math.pi, minor=False, sy=1.0):
        """Turned work: profile is (radius, height) from the bottom up; closed at both ends."""
        full = abs(a1 - a0) >= 2 * math.pi - 1e-6
        n = seg
        d, ds = 0.0, [0.0]
        for i in range(1, len(profile)):
            d += math.hypot(profile[i][0] - profile[i - 1][0], profile[i][1] - profile[i - 1][1])
            ds.append(d)
        def pt(i, k):
            a = a0 + (a1 - a0) * k / n
            r, h = profile[i]
            return F((cx + r * math.cos(a), cy + h * sy, cz + r * math.sin(a)))
        rmax = max(p[0] for p in profile)
        girth = abs(a1 - a0) * rmax
        c = self.new_chart(minor)
        for i in range(len(profile) - 1):
            for k in range(n):
                pts = [pt(i, k + 1), pt(i, k), pt(i + 1, k), pt(i + 1, k + 1)]
                uvs = [((k + 1) / n * 3, ds[i]), (k / n * 3, ds[i]), (k / n * 3, ds[i + 1]), ((k + 1) / n * 3, ds[i + 1])]
                cuv = [((k + 1) / n * girth, ds[i] * sy), (k / n * girth, ds[i] * sy), (k / n * girth, ds[i + 1] * sy), ((k + 1) / n * girth, ds[i + 1] * sy)]
                if profile[i][0] < 1e-6:
                    pts, uvs, cuv = pts[1:], uvs[1:], cuv[1:]
                elif profile[i + 1][0] < 1e-6:
                    pts, uvs, cuv = pts[:3], uvs[:3], cuv[:3]
                self.face(mat, pts, uvs, minor, smooth=True, chart=(c, cuv))

    def sphere(self, mat, F, cx, cy, cz, r, seg=16, rings=10, sy=1.0):
        prof = [(r * math.sin(math.pi * i / rings), -r * math.cos(math.pi * i / rings)) for i in range(rings + 1)]
        prof[0] = (0.0, -r)
        prof[-1] = (0.0, r)
        self.lathe(mat, F, prof, cx, cy, cz, seg, sy=sy)

    def tube(self, mat, F, path, r, seg=8):
        """A round rod along local points."""
        pts = [Vector(p) for p in path]
        rings = []
        for i, p in enumerate(pts):
            a = pts[max(i - 1, 0)]
            b = pts[min(i + 1, len(pts) - 1)]
            t = (b - a).normalized()
            up = Vector((0, 1, 0)) if abs(t.y) < 0.9 else Vector((1, 0, 0))
            u = t.cross(up).normalized()
            v = t.cross(u)
            rings.append([p + (u * math.cos(2 * math.pi * k / seg) + v * math.sin(2 * math.pi * k / seg)) * r for k in range(seg)])
        cid = self.new_chart()
        girth = 2 * math.pi * r
        along = [0.0]
        for i in range(1, len(pts)):
            along.append(along[-1] + (pts[i] - pts[i - 1]).length)
        for i in range(len(rings) - 1):
            for k in range(seg):
                a, b = rings[i][k], rings[i][(k + 1) % seg]
                c, d = rings[i + 1][(k + 1) % seg], rings[i + 1][k]
                self.face(mat, [F(a), F(b), F(c), F(d)], [(0, 0), (1, 0), (1, 1), (0, 1)], smooth=True,
                          chart=(cid, [(along[i], k / seg * girth), (along[i], (k + 1) / seg * girth), (along[i + 1], (k + 1) / seg * girth), (along[i + 1], k / seg * girth)]))

    def light(self, F, p, color, power, radius=0.25, kind='POINT', spot=None, target=None):
        self.lights.append(dict(pos=F(p), color=srgb(color) if isinstance(color, str) else color, power=power, radius=radius, kind=kind, spot=spot,
                                target=F(target) if target else None))

    def area(self, F, p, target, color, power, sx, sy):
        self.lights.append(dict(pos=F(p), color=srgb(color), power=power, kind='AREA', size=(sx, sy), target=F(target)))

    def pack_atlas(self, size=4096, pad=3.0):
        """Packs the charts into the unit square as rectangles on shelves, at one texel density
        (scaled per chart), leaving `pad` texels round each at an atlas of `size`."""
        n = len(self.charts)
        lo = [[1e9, 1e9] for _ in range(n)]
        hi = [[-1e9, -1e9] for _ in range(n)]
        for f in self.bm.faces:
            c = f[self.chart]
            for l in f.loops:
                u, v = l[self.bake].uv
                lo[c][0] = min(lo[c][0], u); lo[c][1] = min(lo[c][1], v)
                hi[c][0] = max(hi[c][0], u); hi[c][1] = max(hi[c][1], v)
        dims = []
        for c in range(n):
            if hi[c][0] < lo[c][0]:
                dims.append(None)
                continue
            w, h = (hi[c][0] - lo[c][0]) * self.charts[c], (hi[c][1] - lo[c][1]) * self.charts[c]
            dims.append((w, h, h > w))        # lay each chart on its long side
        order = sorted((c for c in range(n) if dims[c]), key=lambda c: -min(dims[c][0], dims[c][1]))
        area = sum(d[0] * d[1] for d in dims if d)
        dens = math.sqrt(0.9 * size * size / max(area, 1e-9))

        def attempt(dens):
            place = {}
            x = y = shelf = 0.0
            for c in order:
                w, h, rot = dims[c]
                W, H = (max(w, h) * dens + 2 * pad, min(w, h) * dens + 2 * pad)
                if W > size:
                    return None
                if x + W > size:
                    x, y, shelf = 0.0, y + shelf, 0.0
                if y + H > size:
                    return None
                place[c] = (x + pad, y + pad)
                x += W
                shelf = max(shelf, H)
            return place
        place = attempt(dens)
        while place is None:
            dens *= 0.97
            place = attempt(dens)
        self.density = dens
        for f in self.bm.faces:
            c = f[self.chart]
            w, h, rot = dims[c]
            ox, oy = place[c]
            k = self.charts[c] * dens
            for l in f.loops:
                u, v = l[self.bake].uv
                u, v = (u - lo[c][0]) * k, (v - lo[c][1]) * k
                if rot:
                    u, v = v, u
                l[self.bake].uv = ((ox + u) / size, (oy + v) / size)
        print('ATLAS', n, 'charts at', round(dens, 1), 'texels per unit')

    def finish(self, name='room'):
        """Welds nothing, flips nothing: every builder above already winds its faces to be seen."""
        me = bpy.data.meshes.new(name)
        self.pack_atlas()
        bmesh.ops.remove_doubles(self.bm, verts=list(self.bm.verts), dist=1e-4)
        self.bm.normal_update()
        self.bm.to_mesh(me)
        for m in self.mats:
            me.materials.append(m)
        ob = bpy.data.objects.new(name, me)
        bpy.context.scene.collection.objects.link(ob)
        for L in self.lights:
            d = bpy.data.lights.new('l', L['kind'])
            d.energy = L['power']
            d.color = L['color']
            if L['kind'] == 'AREA':
                d.shape = 'RECTANGLE'
                d.size, d.size_y = L['size']
            else:
                d.shadow_soft_size = L['radius']
            if L['kind'] == 'SPOT' and L.get('spot'):
                d.spot_size, d.spot_blend = L['spot']
            o = bpy.data.objects.new('l', d)
            o.location = to_blender(L['pos'])
            if L.get('target') is not None:
                o.rotation_euler = (to_blender(L['target']) - to_blender(L['pos'])).to_track_quat('-Z', 'Y').to_euler()
            bpy.context.scene.collection.objects.link(o)
        return ob


# --------------------------------------------------------------------------- joinery

def cyma(z0, y0, depth, height, n=6, flip=False):
    """An ogee (cyma) curve as (z, y) points from (z0, y0) rising by height and stepping out by depth."""
    pts = []
    for i in range(n + 1):
        t = i / n
        s = t - math.sin(2 * math.pi * t) / (2 * math.pi)
        if flip:
            pts.append((z0 + depth * (1 - s), y0 + height * t))
        else:
            pts.append((z0 + depth * s, y0 + height * t))
    return pts


def cove(z0, y0, depth, height, n=5):
    """A quarter-round hollow from (z0, y0) up and out."""
    return [(z0 + depth * (1 - math.cos(math.pi / 2 * i / n)), y0 + height * math.sin(math.pi / 2 * i / n)) for i in range(n + 1)]


def baseboard(B, F, mat, x0, x1, h=0.62, d=0.16):
    y = FLOOR_Y
    prof = [(0, y), (d, y), (d, y + h * 0.62)] + cyma(d * 0.35, y + h * 0.62, d * 0.65, h * 0.3, 5, flip=True) + [(d * 0.35, y + h), (0, y + h)]
    B.moulding(mat, F, prof, x0, x1)


def rail(B, F, mat, x0, x1, y, h=0.26, d=0.2, minor=False):
    """A dado or picture rail: a bead, a fillet and a small ogee."""
    prof = [(0, y - h / 2), (d * 0.45, y - h / 2)] + cyma(d * 0.45, y - h / 2, d * 0.55, h * 0.55, 5) + [(d, y + h * 0.2), (d * 0.8, y + h * 0.5), (0, y + h / 2)]
    B.moulding(mat, F, prof, x0, x1, minor=minor)


def cornice(B, F, mat, x0, x1, y_top, h=1.1, d=0.9, minor=True):
    """A crown moulding under the ceiling: fascia, cyma and corona."""
    y0 = y_top - h
    prof = [(0, y0), (d * 0.12, y0), (d * 0.12, y0 + h * 0.14)] + cyma(d * 0.12, y0 + h * 0.14, d * 0.5, h * 0.46, 7) + \
           [(d * 0.62, y0 + h * 0.64), (d * 0.86, y0 + h * 0.64)] + cove(d * 0.86, y0 + h * 0.64, d * 0.14, h * 0.26, 4) + [(d, y_top), (0, y_top)]
    B.moulding(mat, F, prof, x0, x1, minor=minor)


def raised_panel(B, F, mat, x0, x1, y0, y1, z, field=None, depth=0.07, bevel=0.14, inlay=None, inlay_gap=0.2):
    """A fielded panel sunk into its frame: a sloped margin and a flat field standing a little proud."""
    field = field or mat
    xi0, xi1, yi0, yi1 = x0 + bevel, x1 - bevel, y0 + bevel, y1 - bevel
    zb, zf = z - depth, z - depth * 0.35
    o = [(x0, y0, zb), (x1, y0, zb), (x1, y1, zb), (x0, y1, zb)]
    i = [(xi0, yi0, zf), (xi1, yi0, zf), (xi1, yi1, zf), (xi0, yi1, zf)]
    # the reveal from the frame's face down to the panel
    r = [(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)]
    for k in range(4):
        B.quad(mat, F, r[k], r[(k + 1) % 4], o[(k + 1) % 4], o[k])
        B.quad(mat, F, o[k], o[(k + 1) % 4], i[(k + 1) % 4], i[k], grain='x' if k % 2 == 0 else 'y')
    B.quad(field, F, *i, grain='y' if (y1 - y0) > (x1 - x0) else 'x')
    if inlay is not None:
        g, w = inlay_gap, 0.035
        a0, a1, b0, b1 = xi0 + g, xi1 - g, yi0 + g, yi1 - g
        if a1 - a0 > 0.3 and b1 - b0 > 0.3:
            zz = zf + 0.004
            for (p, q, r2, s) in (((a0, b0), (a1, b0), (a1, b0 + w), (a0, b0 + w)), ((a0, b1 - w), (a1, b1 - w), (a1, b1), (a0, b1)),
                                  ((a0, b0), (a0 + w, b0), (a0 + w, b1), (a0, b1)), ((a1 - w, b0), (a1, b0), (a1, b1), (a1 - w, b1))):
                B.quad(inlay, F, (*p, zz), (*q, zz), (*r2, zz), (*s, zz))


def panelling(B, F, mat, x0, x1, y0, y1, z, n, field=None, stile=0.34, inlay=None, depth=0.07):
    """A run of n fielded panels with stiles between, filling x0..x1, y0..y1. The stiles and rails
    are the wall face itself at depth z (callers lay a backing quad there)."""
    w = (x1 - x0 - stile * (n + 1)) / n
    xs = []
    for k in range(n):
        a = x0 + stile + k * (w + stile)
        raised_panel(B, F, mat, a, a + w, y0 + stile, y1 - stile, z, field, depth=depth, inlay=inlay)
        xs.append((a, a + w))
    # the frame's face: stiles and rails as quads
    B.quad(mat, F, (x0, y0, z), (x1, y0, z), (x1, y0 + stile, z), (x0, y0 + stile, z))
    B.quad(mat, F, (x0, y1 - stile, z), (x1, y1 - stile, z), (x1, y1, z), (x0, y1, z))
    edges = [x0] + [v for a, b in xs for v in (a, b)] + [x1]
    for k in range(0, len(edges), 2):
        B.quad(mat, F, (edges[k], y0 + stile, z), (edges[k + 1], y0 + stile, z), (edges[k + 1], y1 - stile, z), (edges[k], y1 - stile, z), grain='y')


def pilaster(B, F, mat, x, w, y0, y1, d=0.28, flutes=4, cap=None, minor_top=True):
    """A fluted pilaster with a plinth and a moulded capital."""
    cap = cap or mat
    ph, ch = 1.0, 0.75
    B.box(mat, F, x - w / 2 - 0.1, x + w / 2 + 0.1, y0, y0 + ph, 0, d + 0.1, grain='y', skip='z-y-')
    # shaft with flutes: a zig of shallow hollows
    prof = [(x - w / 2, 0.0), (x - w / 2, d)]
    fw = (w - 0.2) / flutes
    for k in range(flutes):
        a = x - w / 2 + 0.1 + k * fw
        for i in range(1, 6):
            t = i / 6
            prof.append((a + fw * 0.12 + fw * 0.76 * t, d - 0.07 * math.sin(math.pi * t)))
        prof.insert(len(prof) - 5, (a + fw * 0.12, d))
        prof.append((a + fw * 0.88, d))
    prof += [(x + w / 2, d), (x + w / 2, 0.0)]
    B.moulding_y(mat, F, [(px, pz) for px, pz in prof], y0 + ph, y1 - ch)
    # capital: stepped mouldings
    yc = y1 - ch
    for k, (grow, hh) in enumerate(((0.06, 0.18), (0.14, 0.2), (0.22, 0.37))):
        B.box(cap if k == 1 else mat, F, x - w / 2 - grow, x + w / 2 + grow, yc, yc + hh, 0, d + grow, grain='x', skip='z-', minor=minor_top)
        yc += hh


def lattice_fret(B, F, mat, x0, x1, y0, y1, z, cell=0.62, bar=0.075, depth=0.09):
    """A Chinese window lattice: a square grid broken into the stepped 'wan' fret, as real bars."""
    nx = max(2, round((x1 - x0) / cell))
    ny = max(2, round((y1 - y0) / cell))
    cx, cy = (x1 - x0) / nx, (y1 - y0) / ny
    hb = bar / 2
    def hbar(xa, xb, y):
        B.box(mat, F, xa, xb, y - hb, y + hb, z, z + depth, grain='x', skip='z-')
    def vbar(x, ya, yb):
        B.box(mat, F, x - hb, x + hb, ya, yb, z, z + depth, grain='y', skip='z-')
    for j in range(ny + 1):
        y = y0 + j * cy
        hbar(x0, x1, y) if j in (0, ny) else None
    for i in range(nx + 1):
        x = x0 + i * cx
        vbar(x, y0, y1) if i in (0, nx) else None
    for j in range(ny):
        for i in range(nx):
            ax, ay = x0 + i * cx, y0 + j * cy
            # each cell: a pinwheel of four bars round a small square
            q = 0.3
            if (i + j) % 2 == 0:
                hbar(ax, ax + cx * (1 - q), ay + cy * q)
                vbar(ax + cx * (1 - q), ay, ay + cy * (1 - q)) if False else vbar(ax + cx * (1 - q), ay + cy * q, ay + cy)
                hbar(ax + cx * q, ax + cx, ay + cy * (1 - q))
                vbar(ax + cx * q, ay, ay + cy * (1 - q))
            else:
                hbar(ax + cx * q, ax + cx, ay + cy * q)
                vbar(ax + cx * q, ay + cy * q, ay + cy)
                hbar(ax, ax + cx * (1 - q), ay + cy * (1 - q))
                vbar(ax + cx * (1 - q), ay, ay + cy * (1 - q))


def lattice_grid(B, F, mat, x0, x1, y0, y1, z, nx, ny, bar=0.06, depth=0.07):
    """A plain glazing grid (shoji, casements)."""
    hb = bar / 2
    for i in range(nx + 1):
        x = x0 + (x1 - x0) * i / nx
        B.box(mat, F, x - hb, x + hb, y0, y1, z, z + depth, grain='y', skip='z-')
    for j in range(ny + 1):
        y = y0 + (y1 - y0) * j / ny
        B.box(mat, F, x0, x1, y - hb, y + hb, z, z + depth, grain='x', skip='z-')


# --------------------------------------------------------------------------- porcelain and props

VASES = {
    'meiping': [(0.0, 0.0), (0.2, 0.0), (0.22, 0.03), (0.2, 0.1), (0.24, 0.3), (0.36, 0.62), (0.4, 0.8), (0.34, 0.95), (0.16, 1.03), (0.11, 1.06), (0.12, 1.14), (0.15, 1.16), (0.11, 1.16), (0.0, 1.1)],
    'jar': [(0.0, 0.0), (0.24, 0.0), (0.26, 0.03), (0.3, 0.15), (0.42, 0.42), (0.43, 0.6), (0.34, 0.8), (0.22, 0.86), (0.22, 0.9), (0.25, 0.92), (0.25, 0.95), (0.18, 1.02), (0.06, 1.08), (0.07, 1.13), (0.0, 1.16)],
    'bottle': [(0.0, 0.0), (0.2, 0.0), (0.22, 0.03), (0.3, 0.16), (0.36, 0.34), (0.3, 0.52), (0.14, 0.68), (0.09, 0.9), (0.09, 1.1), (0.13, 1.18), (0.1, 1.18), (0.0, 1.1)],
    'gu': [(0.0, 0.0), (0.22, 0.0), (0.24, 0.04), (0.16, 0.2), (0.14, 0.4), (0.2, 0.5), (0.2, 0.58), (0.14, 0.68), (0.16, 0.9), (0.3, 1.14), (0.34, 1.18), (0.3, 1.18), (0.14, 0.95), (0.0, 0.9)],
    'moon': [(0.0, 0.0), (0.16, 0.0), (0.18, 0.04), (0.14, 0.1), (0.3, 0.22), (0.42, 0.45), (0.42, 0.62), (0.3, 0.84), (0.12, 0.96), (0.09, 1.08), (0.12, 1.14), (0.09, 1.14), (0.0, 1.08)],
    'bowl': [(0.0, 0.0), (0.2, 0.0), (0.2, 0.05), (0.26, 0.08), (0.44, 0.24), (0.52, 0.42), (0.54, 0.46), (0.5, 0.46), (0.4, 0.26), (0.0, 0.1)],
}


def vase(B, F, kind, mat, x, y, z, h=1.2, seg=20, stand=None):
    prof = [(r * h, yy * h) for r, yy in VASES[kind]]
    if stand is not None:
        r = max(p[0] for p in prof[:4]) * 1.25
        B.lathe(stand, F, [(0, 0), (r, 0), (r * 1.05, 0.03), (r, 0.08), (r * 0.8, 0.1), (0, 0.1)], x, y, z, 14)
        y += 0.1
    B.lathe(mat, F, prof, x, y, z, seg)


def sconce(B, F, x, y, brass, shade, z=0.0, power=60, color='#ffc98a', arms=1, light=True):
    """A wall light: a brass back plate and swan-neck arm carrying a silk shade."""
    B.lathe(brass, F.shifted(x, y, z, 0), [(0, 0), (0.2, 0), (0.22, 0.03), (0.16, 0.07), (0.07, 0.09), (0, 0.09)], 0, 0, 0, 14) if False else None
    # back plate: a shield
    B.box(brass, F, x - 0.13, x + 0.13, y - 0.42, y + 0.3, z, z + 0.05, grain='y', skip='z-')
    offs = [0.0] if arms == 1 else [-0.36, 0.36]
    for dx in offs:
        path = [(x, y - 0.2, z + 0.05), (x + dx * 0.4, y - 0.3, z + 0.25), (x + dx, y - 0.2, z + 0.48), (x + dx, y + 0.02, z + 0.5)]
        B.tube(brass, F, path, 0.03, 6)
        B.lathe(brass, F, [(0, 0), (0.1, 0), (0.12, 0.03), (0.05, 0.06), (0.04, 0.2), (0, 0.2)], x + dx, y + 0.0, z + 0.5, 10)
        # shade: a tapered silk drum, open top and bottom (two skins so it reads from inside too)
        B.lathe(shade, F, [(0.24, 0.0), (0.16, 0.44)], x + dx, y + 0.16, z + 0.5, 16)
        if light:
            B.light(F, (x + dx, y + 0.4, z + 0.5), color, power, 0.12)


def table_lamp(B, F, x, y, z, base, shade, h=1.5, power=40, color='#ffc98a'):
    B.lathe(base, F, [(0, 0), (0.2, 0), (0.22, 0.04), (0.1, 0.1), (0.16, 0.3), (0.2, 0.5), (0.1, 0.72), (0.04, 0.8), (0.04, 1.0), (0, 1.0)], x, y, z, 16, sy=h * 0.62)
    B.lathe(shade, F, [(0.48, 0.0), (0.3, 0.6)], x, y + h * 0.56, z, 20)
    B.light(F, (x, y + h * 0.75, z), color, power, 0.15)


def book_row(B, F, x0, x1, y, z0, depth, mats, rnd, hmin=0.7, hmax=1.0):
    x = x0
    while x < x1 - 0.08:
        w = rnd.uniform(0.09, 0.2)
        if x + w > x1:
            break
        h = rnd.uniform(hmin, hmax)
        B.box(rnd.choice(mats), F, x, x + w - 0.012, y, y + h, z0, z0 + depth * rnd.uniform(0.8, 1.0), grain='y', skip='z-y-')
        x += w


def console_table(B, F, x, w, wood, brass, y_top=1.0, d=1.3, z=0.0):
    """A sideboard against the wall: a top on four square legs with a shelf and brass feet."""
    y0 = FLOOR_Y
    B.box(wood, F, x - w / 2, x + w / 2, y_top - 0.16, y_top, z, z + d, grain='x', skip='z-')
    B.box(wood, F, x - w / 2 + 0.12, x + w / 2 - 0.12, y_top - 0.62, y_top - 0.16, z + 0.04, z + d - 0.1, grain='x', skip='z-y+')
    for sx in (-1, 1):
        for zz in (z + 0.14, z + d - 0.26):
            xx = x + sx * (w / 2 - 0.24)
            B.box(wood, F, xx - 0.09, xx + 0.09, y0 + 0.12, y_top - 0.62, zz, zz + 0.18, grain='y', skip='y+')
            B.box(brass, F, xx - 0.1, xx + 0.1, y0, y0 + 0.12, zz - 0.01, zz + 0.19, grain='y', skip='y-')
    B.box(wood, F, x - w / 2 + 0.2, x + w / 2 - 0.2, y0 + 0.5, y0 + 0.6, z + 0.12, z + d - 0.14, grain='x')
    # drawer fronts with brass knobs
    n = max(2, int(w / 1.6))
    dw = (w - 0.5) / n
    for k in range(n):
        a = x - w / 2 + 0.25 + k * dw
        B.box(wood, F, a + 0.04, a + dw - 0.04, y_top - 0.56, y_top - 0.22, z + d - 0.1, z + d - 0.07, grain='x', skip='z-')
        B.sphere(brass, F, a + dw / 2, y_top - 0.39, z + d - 0.04, 0.045, 10, 6)


# --------------------------------------------------------------------------- openings and more

def arch_points(x0, x1, y_spring, kind='round', n=14, rise=None):
    """The curve of an arch head from (x0, y_spring) over to (x1, y_spring)."""
    w = x1 - x0
    cx = (x0 + x1) / 2
    pts = []
    if kind == 'round':
        for i in range(n + 1):
            a = math.pi * (1 - i / n)
            pts.append((cx + w / 2 * math.cos(a), y_spring + (rise or w / 2) * math.sin(a)))
    elif kind == 'pointed':
        h = rise or w * 0.75
        for i in range(n + 1):
            t = i / n
            s = abs(2 * t - 1)                       # 1 at the feet, 0 at the point
            pts.append((x0 + w * t, y_spring + h * (1 - s ** 1.9) ** 0.62))
    elif kind == 'ogee':
        h = rise or w * 0.7
        for i in range(n + 1):
            t = i / n
            s = abs(2 * t - 1)
            pts.append((x0 + w * t, y_spring + h * ((1 - s ** 2.2) ** 0.5 * 0.72 + 0.28 * (1 - s) ** 3)))
    else:                                            # 'flat'
        pts = [(x0, y_spring), (x1, y_spring)]
    return pts


def wall_with_opening(B, F, mat, x0, x1, y0, y1, ox0, ox1, oy0, oy_spring, kind='flat', rise=None, z=0.0, depth=0.6, jamb=None, minor_above=None):
    """A stretch of wall (x0..x1, y0..y1) with an opening through it whose head is an arch, plus the
    opening's reveals running `depth` back through the wall. Returns the arch curve."""
    jamb = jamb or mat
    head = arch_points(ox0, ox1, oy_spring, kind, rise=rise)
    top = max(p[1] for p in head)
    B.quad(mat, F, (x0, y0, z), (ox0, y0, z), (ox0, y1, z), (x0, y1, z), grain='y')
    B.quad(mat, F, (ox1, y0, z), (x1, y0, z), (x1, y1, z), (ox1, y1, z), grain='y')
    if oy0 > y0:
        B.quad(mat, F, (ox0, y0, z), (ox1, y0, z), (ox1, oy0, z), (ox0, oy0, z))
    # above the springing: strips from the arch curve up to the top of the wall
    for i in range(len(head) - 1):
        (xa, ya), (xb, yb) = head[i], head[i + 1]
        B.face(mat, [F((xa, ya, z)), F((xb, yb, z)), F((xb, y1, z)), F((xa, y1, z))], [(xa, ya), (xb, yb), (xb, y1), (xa, y1)])
    # reveals: the two jambs, the sill and the soffit of the arch, as one chart
    c = B.new_chart()
    path = [(ox0, oy0), (ox0, oy_spring)] + head[1:-1] + [(ox1, oy_spring), (ox1, oy0), (ox0, oy0)]
    d = 0.0
    for i in range(len(path) - 1):
        (xa, ya), (xb, yb) = path[i], path[i + 1]
        step = math.hypot(xb - xa, yb - ya)
        if step < 1e-6:
            continue
        B.face(jamb, [F((xa, ya, z)), F((xa, ya, z - depth)), F((xb, yb, z - depth)), F((xb, yb, z))],
               [(d, 0), (d, depth), (d + step, depth), (d + step, 0)], chart=(c, [(d, 0), (d, depth), (d + step, depth), (d + step, 0)]))
        d += step
    return head


def fill_arch(B, F, mat, head, oy0, z, uv_box=None, emit=False):
    """A pane filling an arched opening (glass, paper, a screen), as a fan of strips."""
    x0, x1 = head[0][0], head[-1][0]
    top = max(p[1] for p in head)
    c = B.new_chart()
    for i in range(len(head) - 1):
        (xa, ya), (xb, yb) = head[i], head[i + 1]
        pts = [(xa, oy0, z), (xb, oy0, z), (xb, yb, z), (xa, ya, z)]
        uv = [((p[0] - x0) / (x1 - x0), (p[1] - oy0) / (top - oy0)) for p in pts]
        B.face(mat, [F(p) for p in pts], uv, chart=(c, [(p[0], p[1]) for p in pts]))


def drape(B, F, mat, x0, x1, y0, y1, z=0.25, folds=7, amp=0.12, minor=False):
    """A curtain hanging in soft folds."""
    n = folds * 6
    prof = []
    for i in range(n + 1):
        t = i / n
        prof.append((x0 + (x1 - x0) * t, z + amp * math.sin(t * folds * 2 * math.pi) * (0.6 + 0.4 * math.sin(t * 9.1))))
    B.moulding_y(mat, F, prof, y0, y1, minor)


def brick_wall(B, F, brick, mortar, x0, x1, y0, y1, z=0.0, bw=1.05, bh=0.34, rnd=None):
    """Brickwork in relief: a mortar bed with courses of bricks standing a little proud."""
    rnd = rnd or random.Random(3)
    B.quad(mortar, F, (x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z))
    rows = int((y1 - y0) / bh)
    c = B.new_chart()
    for r in range(rows):
        ya = y0 + r * bh + 0.03
        yb = ya + bh - 0.06
        x = x0 - (bw / 2 if r % 2 else 0)
        while x < x1:
            a, b = max(x + 0.03, x0), min(x + bw - 0.03, x1)
            if b - a > 0.1:
                zz = z + 0.035 + rnd.uniform(-0.008, 0.012)
                B.face(brick[rnd.randrange(len(brick))], [F((a, ya, zz)), F((b, ya, zz)), F((b, yb, zz)), F((a, yb, zz))],
                       [(a, ya), (b, ya), (b, yb), (a, yb)], chart=(c, [(a, ya), (b, ya), (b, yb), (a, yb)]))
            x += bw


def tile_wall(B, F, mats, grout, x0, x1, y0, y1, z=0.0, size=0.5, pattern='checker'):
    """Glazed wall tiles standing a hair proud of their grout, and the grout off the wall behind it (two faces in one
    plane bake black)."""
    B.quad(grout, F, (x0, y0, z + 0.008), (x1, y0, z + 0.008), (x1, y1, z + 0.008), (x0, y1, z + 0.008))
    nx, ny = max(1, round((x1 - x0) / size)), max(1, round((y1 - y0) / size))
    sx, sy = (x1 - x0) / nx, (y1 - y0) / ny
    c = B.new_chart()
    for j in range(ny):
        for i in range(nx):
            a, b = x0 + i * sx + 0.012, x0 + (i + 1) * sx - 0.012
            ya, yb = y0 + j * sy + 0.012, y0 + (j + 1) * sy - 0.012
            m = mats[(i + j) % len(mats)] if pattern == 'checker' else mats[j % len(mats)]
            B.face(m, [F((a, ya, z + 0.02)), F((b, ya, z + 0.02)), F((b, yb, z + 0.02)), F((a, yb, z + 0.02))],
                   [(a, ya), (b, ya), (b, yb), (a, yb)], chart=(c, [(a, ya), (b, ya), (b, yb), (a, yb)]))


def bottle(B, F, mat, x, y, z, h=0.9, r=0.11, seg=10):
    B.lathe(mat, F, [(0, 0), (r, 0), (r, h * 0.55), (r * 0.35, h * 0.72), (r * 0.3, h), (0, h)], x, y, z, seg)


def cushion(B, F, mat, x0, x1, y0, y1, z0, z1, r=0.12):
    """A soft block: a box with rounded long edges (seat pads, bolsters, banquettes)."""
    prof = [(z0, y0)]
    for (cz, cy, a0) in ((z1 - r, y0 + r, -90), (z1 - r, y1 - r, 0)):
        for i in range(5):
            a = math.radians(a0 + 90 * i / 4)
            prof.append((cz + r * math.cos(a), cy + r * math.sin(a)))
    prof.append((z0, y1))
    B.moulding(mat, F, prof, x0, x1)


def pendant_lantern(B, F, x, y, z, frame, shade, h=1.4, r=0.5, sides=6, power=0, color='#ffb070'):
    """A hanging lantern: a faceted silk body between two caps, on a rod from above."""
    B.lathe(shade, F, [(r * 0.62, 0), (r, h * 0.3), (r, h * 0.7), (r * 0.62, h)], x, y, z, sides)
    B.lathe(frame, F, [(0, -0.1), (r * 0.7, -0.08), (r * 0.72, 0.02), (0, 0.02)], x, y, z, sides)
    B.lathe(frame, F, [(0, 0), (r * 0.72, 0), (r * 0.7, 0.1), (r * 0.2, 0.22), (0, 0.22)], x, y + h, z, sides)
    B.tube(frame, F, [(x, y + h + 0.2, z), (x, y + h + 1.6, z)], 0.02, 5)
    if power:
        B.light(F, (x, y + h / 2, z), color, power, r * 0.6)
