"""The JongClub mahjong table, modelled in Blender (bpy): a waisted table in the Ming manner. A mitred
top frame with a coved inner lip, brass stringing and brass corner mounts; an ice-plate edge and a
recessed waist; cusped aprons with a chip drawer and bail pull on every side; four corner legs that
taper to horse-hoof feet in brass sabots.

    python table_model.py export OUT.json   -> node scripts/blender/export-table.mjs OUT.json
        writes src/render/tableMesh.gen.ts (positions, normals, wood-grain UVs and baked ambient
        occlusion per vertex, split into wood / trim / brass parts)
    build_table() gives the same table as Blender objects for the Cycles room scenes (room_build.py).

Modelled in the game's units and axes (y up, the felt's top at y = 0.02, the rim's top at y = 0.1,
the floor at y = -1.6); `to_blender` turns a point to Blender's z-up when objects are made.
The felt (8.8 square) and everything standing on the table keep their places from table3d.ts.
"""
import math, json, sys
import bpy, bmesh
from mathutils import Vector

FLOOR_Y = -1.6
RIM_IN, RIM_OUT, RIM_TOP = 4.4, 4.85, 0.1
H0 = 4.5            # corners are mitred inside this half-width and rounded outside it
CORNER_SEG = 8
SIDE_SEG = 8       # cuts along each straight side, so vertex AO has something to hold on to
LEG_OUT = 4.71      # outer faces of the corner legs
GRAIN_U, GRAIN_V = 2.6, 1.3   # world units per repeat of the grain texture, along and across


def to_blender(p):
    return Vector((p[0], -p[2], p[1]))


class Part:
    """Triangle soup with per-corner uv, grown by the builders below."""

    def __init__(self):
        self.v, self.uv, self.faces = [], [], []

    def add(self, pts, uvs):
        i = len(self.v)
        self.v.extend(pts)
        self.uv.extend(uvs)
        return i

    def quad(self, a, b, c, d):
        self.faces.append((a, b, c, d))

    def grid(self, rows, wrap=False):
        """rows: list of lists of (point, uv); faces between neighbouring rows. Counter-clockwise seen
        from outside when rows run upward... callers flip by reversing the row order."""
        idx = [[self.add([p], [t]) for p, t in row] for row in rows]
        n = len(idx[0])
        for r in range(len(idx) - 1):
            for k in range(n - (0 if wrap else 1)):
                a, b = idx[r][k], idx[r][(k + 1) % n]
                c, d = idx[r + 1][(k + 1) % n], idx[r + 1][k]
                self.quad(a, b, c, d)


def ring(u, seg=CORNER_SEG, side=SIDE_SEG):
    """The table's outline at half-width `u`: (x, z, distance along) going counter-clockwise seen from
    above, square with mitred corners up to H0 and rounded beyond it. Same point count for every u."""
    h = min(u, H0)
    r = max(u - H0, 0.0)
    pts = []
    for q in range(4):
        a0 = q * math.pi / 2
        # corner q sits at angle a0 + 45deg
        cx, cz = h * (math.cos(a0) - math.sin(a0)), h * (math.sin(a0) + math.cos(a0))
        for i in range(seg + 1):
            a = a0 + (math.pi / 2) * i / seg
            pts.append((cx + r * math.cos(a), cz + r * math.sin(a)))
        # the straight side on to the next corner
        nx, nz = h * (math.cos(a0 + math.pi / 2) - math.sin(a0 + math.pi / 2)), h * (math.sin(a0 + math.pi / 2) + math.cos(a0 + math.pi / 2))
        ex, ez = cx + r * math.cos(a0 + math.pi / 2), cz + r * math.sin(a0 + math.pi / 2)
        fx, fz = nx + r * math.cos(a0 + math.pi / 2), nz + r * math.sin(a0 + math.pi / 2)
        for i in range(1, side):
            t = i / side
            pts.append((ex + (fx - ex) * t, ez + (fz - ez) * t))
    out, d = [], 0.0
    for i, (x, z) in enumerate(pts):
        if i:
            d += math.hypot(x - pts[i - 1][0], z - pts[i - 1][1])
        out.append((x, z, d))
    return out


def sweep(part, profile, v0=0.0):
    """Carry a profile of (half-width, y) points round the table. The profile runs so that the surface
    faces outward/upward: from the felt up over the rim and down the outside."""
    rows = []
    vd = v0
    ref = ring(RIM_OUT)
    for k, (u, y) in enumerate(profile):
        if k:
            vd += math.hypot(u - profile[k - 1][0], y - profile[k - 1][1])
        r = ring(u)
        row = [((x, y, z), (ref[i][2] / GRAIN_U, vd / GRAIN_V)) for i, (x, z, _) in enumerate(r)]
        row.append((row[0][0], ((ref[-1][2] + math.hypot(ref[0][0] - ref[-1][0], ref[0][1] - ref[-1][1])) / GRAIN_U, vd / GRAIN_V)))
        rows.append(row)
    part.grid(rows)


def arc(cx, cy, r, a0, a1, n):
    return [(cx + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)), cy + r * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]


# ---------------------------------------------------------------- the top frame, edge and waist

def top_profile():
    p = [(RIM_IN, 0.0), (RIM_IN, 0.04)]
    p += arc(RIM_IN + 0.06, 0.04, 0.06, 180, 90, 5)[1:]              # coved lip rising from the felt
    p += [(4.585, RIM_TOP), (4.588, RIM_TOP - 0.006)]                 # flat top, then the groove
    p += [(4.642, RIM_TOP - 0.006), (4.645, RIM_TOP), (4.74, RIM_TOP)]  # the brass stringing lies in
    p += arc(4.74, RIM_TOP - 0.11, 0.11, 90, 0, 6)[1:]                # bullnose
    p += [(4.85, -0.05)]
    p += arc(4.85, -0.085, 0.035, 90, 270, 4)[1:]                     # a quirk under the top
    p += [(4.80, -0.12), (4.80, -0.2)]
    p += arc(4.80, -0.29, 0.09, 90, -60, 6)[1:]                       # ice-plate edge swelling out
    p += [(4.70, -0.385), (4.56, -0.40)]
    p += [(4.56, -0.50)]                                              # the waist
    p += arc(4.60, -0.54, 0.055, 150, -90, 5)                        # bead over the apron
    p += [(4.52, -0.6)]
    return p


def stringing(part, u0, u1, y):
    """A flat brass line let into the rim's top."""
    a, b = ring(u0), ring(u1)
    rows = [[((x, y, z), (d / 1.0, 0.0)) for x, z, d in a], [((x, y, z), (d / 1.0, 1.0)) for x, z, d in b]]
    for r in rows:
        r.append(r[0])
    part.grid(rows)


def bead(part, u, y, rad, n=5):
    """A round brass bead where the felt meets the rim."""
    rows = []
    for i in range(n + 1):
        a = math.pi * (1.15 - 1.3 * i / n)
        r = ring(u + rad * math.cos(a))
        row = [((x, y + rad * math.sin(a), z), (d, i / n)) for x, z, d in r]
        row.append(row[0])
        rows.append(row)
    part.grid(rows)


# ---------------------------------------------------------------- per-side pieces

def side_xform(q):
    """Maps a point modelled on the +z side (x along, z outward) to side q."""
    c, s = math.cos(q * math.pi / 2), math.sin(q * math.pi / 2)
    return lambda p: (p[0] * c + p[2] * s, p[1], -p[0] * s + p[2] * c)


APRON_TOP = -0.58
APRON_Z = 4.63
LEG_IN = 4.08


def apron_bottom(x):
    """The cusped lower edge: level across the middle, sweeping down into the legs, with a small
    pendant cusp at the centre."""
    ax = abs(x)
    t = min(max((ax - 2.3) / (LEG_IN - 2.3), 0.0), 1.0)
    y = -0.93 - 0.2 * (t * t * (3 - 2 * t)) ** 1.3
    c = max(0.0, 1 - (ax / 0.55) ** 2)
    y -= 0.055 * c ** 1.5
    # two small ogee shoulders either side of the cusp
    s = max(0.0, 1 - ((ax - 0.95) / 0.4) ** 2)
    y += 0.025 * s ** 2
    return y


def apron(wood, trim, q):
    X = side_xform(q)
    nx, ny = 44, 6
    xs = [-LEG_IN + 2 * LEG_IN * i / nx for i in range(nx + 1)]
    rows = []
    for j in range(ny + 1):
        t = j / ny
        row = []
        for x in xs:
            yb = apron_bottom(x)
            y = yb + (APRON_TOP - yb) * t
            row.append((X((x, y, APRON_Z)), (x / GRAIN_U, (y + q * 0.37) / GRAIN_V)))
        rows.append(row)
    wood.grid(rows)
    # the rounded lower edge, returning under the apron
    rows = []
    n = 3
    for i in range(n + 1):
        a = math.radians(-90 * i / n)
        row = []
        for x in xs:
            yb = apron_bottom(x)
            row.append((X((x, yb + 0.03 * math.sin(a) - 0.0, APRON_Z - 0.03 + 0.03 * math.cos(a))), (x / GRAIN_U, (yb - 0.03 * i / n + q * 0.37) / GRAIN_V)))
        rows.append(row)
    rows.append([(X((x, apron_bottom(x) - 0.03, APRON_Z - 0.16)), (x / GRAIN_U, (apron_bottom(x) - 0.2) / GRAIN_V)) for x in xs])
    wood.grid(rows[::-1])
    # a raised bead following the edge, and a brass line above it
    def follow(part, off, half, lift, uvk):
        rows = []
        n = 3
        for i in range(n + 1):
            a = math.pi * i / n
            row = []
            for x in xs:
                if abs(x) > LEG_IN - 0.02:
                    pass
                yb = apron_bottom(x) + off
                row.append((X((x, yb + half * math.cos(a), APRON_Z + lift * math.sin(a))), (x * uvk, i / n)))
            rows.append(row)
        part.grid(rows[::-1])
    follow(wood, 0.045, 0.022, 0.016, 1 / GRAIN_U)
    follow(trim, 0.115, 0.011, 0.004, 1.0)
    # the chip drawer: a fielded front standing a little proud, with a brass bail pull
    dw, dy0, dy1, proud, bev = 1.05, -0.875, -0.665, 0.014, 0.018
    outline = [(-dw, dy0), (dw, dy0), (dw, dy1), (-dw, dy1)]
    inner = [(-dw + bev, dy0 + bev), (dw - bev, dy0 + bev), (dw - bev, dy1 - bev), (-dw + bev, dy1 - bev)]
    for k in range(4):
        a, b = outline[k], outline[(k + 1) % 4]
        c, d = inner[(k + 1) % 4], inner[k]
        i = wood.add([X((a[0], a[1], APRON_Z - 0.004)), X((b[0], b[1], APRON_Z - 0.004)), X((c[0], c[1], APRON_Z + proud)), X((d[0], d[1], APRON_Z + proud))],
                     [(p[0] / GRAIN_U, p[1] / GRAIN_V + 0.5) for p in (a, b, c, d)])
        wood.quad(i, i + 1, i + 2, i + 3)
    # the field itself, cut into strips so AO varies along it
    n = 12
    rows = [[(X((inner[0][0] + (inner[1][0] - inner[0][0]) * i / n, y, APRON_Z + proud)), ((inner[0][0] + (inner[1][0] - inner[0][0]) * i / n) / GRAIN_U, y / GRAIN_V + 0.5)) for i in range(n + 1)] for y in (inner[0][1], (inner[0][1] + inner[3][1]) / 2, inner[3][1])]
    wood.grid(rows)
    # pull: an oval back plate and a hanging bail
    cy = (dy0 + dy1) / 2
    plate(trim_or_brass['brass'], X, 0.0, cy + 0.01, APRON_Z + proud, 0.2, 0.055, 0.008)
    for sx in (-0.13, 0.13):
        dome(trim_or_brass['brass'], X, sx, cy + 0.01, APRON_Z + proud + 0.006, 0.028)
    bail(trim_or_brass['brass'], X, 0.0, cy + 0.01, APRON_Z + proud + 0.022, 0.13, 0.075, 0.012)


trim_or_brass = {}


def plate(part, X, cx, cy, z, rx, ry, th, n=20):
    """An oval plate lying on a vertical face (facing +z before X)."""
    top = [(cx + rx * math.cos(2 * math.pi * i / n), cy + ry * math.sin(2 * math.pi * i / n)) for i in range(n)]
    k = 0.8
    rows = [
        [(X((x, y, z)), (i / n, 0)) for i, (x, y) in enumerate(top)],
        [(X((x, y, z + th * 0.7)), (i / n, 0.4)) for i, (x, y) in enumerate(top)],
        [(X((cx + (x - cx) * k, cy + (y - cy) * k, z + th)), (i / n, 0.8)) for i, (x, y) in enumerate(top)],
        [(X((cx, cy, z + th)), (i / n, 1)) for i in range(n)],
    ]
    part.grid(rows, wrap=True)


def dome(part, X, cx, cy, z, r, n=10, m=4, flip=False):
    rows = []
    for j in range(m + 1):
        a = (math.pi / 2) * j / m
        rows.append([(X((cx + r * math.cos(a) * math.cos(2 * math.pi * i / n), cy + r * math.cos(a) * math.sin(2 * math.pi * i / n), z + r * 0.8 * math.sin(a))), (i / n, j / m)) for i in range(n)])
    part.grid(rows[::-1] if flip else rows, wrap=True)


def bail(part, X, cx, cy, z, w, drop, rad, n=14, m=6):
    """A drop handle: a half ring hanging from two posts."""
    path = []
    for i in range(n + 1):
        a = math.pi + math.pi * i / n
        path.append((cx + w * math.cos(a), cy + drop * math.sin(a) * 1.0))
    rows = []
    for j in range(m):
        b = 2 * math.pi * j / m
        row = []
        for i, (x, y) in enumerate(path):
            # tube normal in the plane: radial from the ellipse centre, plus z
            a = math.pi + math.pi * i / n
            rx, ry = math.cos(a), math.sin(a)
            row.append((X((x + rad * math.cos(b) * rx, y + rad * math.cos(b) * ry, z + rad * math.sin(b))), (i / n, j / m)))
        rows.append(row)
    rows.append(rows[0])
    part.grid(rows)


# ---------------------------------------------------------------- legs

def leg_section(y):
    """Outer face position and section size of a leg at height y."""
    top, foot = -0.385, FLOOR_Y
    t = (top - y) / (top - foot)       # 0 at the top, 1 at the floor
    out = LEG_OUT - 0.12 * math.sin(math.pi * min(t / 0.82, 1.0)) ** 1.2
    size = 0.66 - 0.2 * min(t / 0.8, 1.0) ** 1.1
    if t > 0.8:                         # the hoof: swelling and turning inward
        h = (t - 0.8) / 0.2
        size += 0.2 * math.sin(h * math.pi / 2) ** 1.5
        out += 0.035 * math.sin(h * math.pi)
    return out, size


def leg(wood, brass, q):
    sgn = [(1, 1), (-1, 1), (-1, -1), (1, -1)][q]
    R, n = 0.07, 4
    ys = [-0.385 + (FLOOR_Y + 0.385) * (i / 18) for i in range(19)]
    SABOT = FLOOR_Y + 0.15

    def section(y, grow=0.0):
        out, size = leg_section(y)
        out += grow
        size += grow * 2
        lo, hi = out - size, out
        pts = []
        for cx, cz, a0 in ((hi - R, hi - R, 0), (lo + R, hi - R, 90), (lo + R, lo + R, 180), (hi - R, lo + R, 270)):
            for i in range(n + 1):
                a = math.radians(a0 + 90 * i / n)
                pts.append((cx + R * math.cos(a), cz + R * math.sin(a)))
        return pts

    def loft(part, heights, grow, u_of):
        rows = []
        for y in heights:
            pts = section(y, grow)
            row, d = [], 0.0
            for i, (x, z) in enumerate(pts + [pts[0]]):
                if i:
                    px, pz = (pts + [pts[0]])[i - 1]
                    d += math.hypot(x - px, z - pz)
                p = (x * sgn[0], y, z * sgn[1])
                row.append((p, (u_of(y), d / GRAIN_V + q * 0.21)))
            rows.append(row)
        if sgn[0] * sgn[1] < 0:
            rows = rows[::-1]
        part.grid(rows)

    loft(wood, [y for y in ys if y >= SABOT - 1e-6] + [SABOT], 0.0, lambda y: y / GRAIN_U * 1.0)
    # the brass sabot wrapping the hoof, a hair proud of the wood, with a rolled top edge
    sy = [SABOT + 0.012, SABOT + 0.02, SABOT + 0.012, SABOT - 0.05, SABOT - 0.1, FLOOR_Y + 0.012, FLOOR_Y]
    gr = [0.004, 0.014, 0.02, 0.012, 0.012, 0.012, 0.0]
    rows = []
    for y, g in zip(sy, gr):
        pts = section(y, g)
        rows.append([((x * sgn[0], y, z * sgn[1]), (i / len(pts), y)) for i, (x, z) in enumerate(pts + [pts[0]])])
    if sgn[0] * sgn[1] < 0:
        rows = rows[::-1]
    brass.grid(rows)


# ---------------------------------------------------------------- corner mounts

def corner_mount(brass, q):
    """A brass mount capping each corner of the rim: an L following the rounded corner, with studs."""
    a0 = q * math.pi / 2
    y0, th = RIM_TOP, 0.007
    u0, u1 = 4.50, 4.80
    arm = 0.62

    def pt(u, s):
        """s runs along the corner: -arm..0 along one side, 0..90deg round the corner, then +arm."""
        r = max(u - H0, 0.0)
        h = min(u, H0)
        if s < 0:
            x, z = h + r, h + s
        elif s <= 1:
            a = s * math.pi / 2
            x, z = h + r * math.cos(a), h + r * math.sin(a)
        else:
            x, z = h - (s - 1), h + r
        return (x * math.cos(a0) - z * math.sin(a0), z * math.cos(a0) + x * math.sin(a0))

    ss = [-arm + arm * i / 6 for i in range(6)] + [i / 10 for i in range(11)] + [1 + arm * (i + 1) / 6 for i in range(6)]
    # a gentle cupid's-bow at the ends: the plate narrows to a point there
    def width(s):
        e = min(abs(s + arm), abs(1 + arm - s)) / 0.14
        return min(1.0, e) ** 0.6
    rows = []
    for u, y in ((u0, y0), (u0, y0 + th * 0.6), (u0 + 0.02, y0 + th), (u1 - 0.02, y0 + th), (u1, y0 + th * 0.6), (u1, y0)):
        row = []
        for s in ss:
            w = width(s)
            um = (u0 + u1) / 2
            uu = um + (u - um) * w
            x, z = pt(uu, s)
            row.append(((x, y, z), (s, u)))
        rows.append(row)
    brass.grid(rows)
    for s in (-arm * 0.55, 0.5, 1 + arm * 0.55):
        x, z = pt((u0 + u1) / 2, s)
        dome(brass, lambda p: (p[0], p[2], p[1]), x, z, y0 + th, 0.03, n=10, m=4, flip=True)


def build_parts():
    wood, trim, brass = Part(), Part(), Part()
    trim_or_brass['brass'] = brass
    sweep(wood, top_profile())
    stringing(trim, 4.5885, 4.6415, RIM_TOP - 0.0015)
    bead(brass, RIM_IN - 0.004, 0.032, 0.018)
    # a brass line in the waist
    r0, r1 = ring(4.563), ring(4.563)
    rows = [[((x, -0.438, z), (d, 0)) for x, z, d in r0], [((x, -0.462, z), (d, 1)) for x, z, d in r1]]
    for r in rows:
        r.append(r[0])
    trim.grid(rows[::-1])
    for q in range(4):
        apron(wood, trim, q)
        leg(wood, brass, q)
        corner_mount(brass, q)
    return {'wood': wood, 'trim': trim, 'brass': brass}


def dome_fix(part):
    pass


def to_mesh(name, part):
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    vs = [bm.verts.new(to_blender(p)) for p in part.v]
    uvl = bm.loops.layers.uv.new('UVMap')
    for f in part.faces:
        ids = [i for k, i in enumerate(f) if (Vector(part.v[i]) - Vector(part.v[f[k - 1]])).length > 1e-7]
        if len(set(ids)) < 3:
            continue
        try:
            face = bm.faces.new([vs[i] for i in ids])
        except ValueError:
            continue
        for loop, i in zip(face.loops, ids):
            loop[uvl].uv = part.uv[i]
        face.smooth = True
    # weld coincident points that share a uv seam-free neighbourhood (keeps shading smooth round the sweep)
    bmesh.ops.remove_doubles(bm, verts=list(bm.verts), dist=1e-5)
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces)) if False else None
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    return ob


def build_table():
    """The table as three Blender objects (wood, trim, brass), smooth shaded with sharp creases kept."""
    obs = {}
    for name, part in build_parts().items():
        ob = to_mesh('table_' + name, part)
        bpy.context.view_layer.objects.active = ob
        ob.select_set(True)
        try:
            bpy.ops.object.shade_auto_smooth(angle=math.radians(38))
        except Exception:
            pass
        ob.select_set(False)
        obs[name] = ob
    return obs


def bake_ao(obs, samples=96):
    """Ambient occlusion per vertex (Cycles), with the floor and the felt as occluders."""
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'
    sc.cycles.samples = samples
    sc.cycles.device = 'CPU'
    if sc.world is None:
        sc.world = bpy.data.worlds.new('w')
    sc.world.light_settings.distance = 0.9

    def plane(name, size, z):
        me = bpy.data.meshes.new(name)
        bm = bmesh.new()
        bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=size)
        for v in bm.verts:
            v.co.z = z
        bm.to_mesh(me)
        ob = bpy.data.objects.new(name, me)
        sc.collection.objects.link(ob)
        return ob
    occ = [plane('floor', 30, FLOOR_Y), plane('felt', 4.4, 0.02), plane('under', 4.45, -0.62)]
    for ob in obs.values():
        me = ob.data
        if not me.color_attributes:
            me.color_attributes.new('ao', 'FLOAT_COLOR', 'POINT')
        me.attributes.active_color = me.color_attributes['ao']
        mat = bpy.data.materials.new('bake_' + ob.name)
        mat.use_nodes = True
        me.materials.append(mat)
        for o in bpy.context.selected_objects:
            o.select_set(False)
        ob.select_set(True)
        bpy.context.view_layer.objects.active = ob
        bpy.ops.object.bake(type='AO', target='VERTEX_COLORS')
        ob.select_set(False)
    for o in occ:
        bpy.data.objects.remove(o)


def export(path):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    obs = build_table()
    bake_ao(obs)
    out = {}
    for name, ob in obs.items():
        me = ob.data
        me.calc_loop_triangles()
        uv = me.uv_layers[0].data
        col = me.color_attributes['ao'].data
        try:
            normals = me.corner_normals
        except AttributeError:
            normals = None
        seen, P, N, T, A, I = {}, [], [], [], [], []
        for tri in me.loop_triangles:
            for li in tri.loops:
                vi = me.loops[li].vertex_index
                co = me.vertices[vi].co
                n = normals[li].vector if normals is not None else me.loops[li].normal
                t = uv[li].uv
                key = (vi, round(n.x, 3), round(n.y, 3), round(n.z, 3), round(t.x, 4), round(t.y, 4))
                k = seen.get(key)
                if k is None:
                    k = seen[key] = len(P)
                    P.append((co.x, co.z, -co.y))
                    N.append((n.x, n.z, -n.y))
                    T.append((t.x, t.y))
                    A.append(col[vi].color[0])
                I.append(k)
        out[name] = {'p': P, 'n': N, 't': T, 'a': A, 'i': I}
        print(name, 'verts', len(P), 'tris', len(I) // 3)
    with open(path, 'w') as f:
        json.dump(out, f)


if __name__ == '__main__':
    args = sys.argv[1:]
    if args and args[0] == 'export':
        export(args[1])
