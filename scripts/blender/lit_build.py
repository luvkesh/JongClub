"""Lights a room (lit_club.py, lit_haveli.py ...) with Cycles and carries it into the game.

    python lit_build.py view ROOM OUTDIR TEXDIR samples names     pictures of the room, to judge it (VIEW_SIZE=1280x720)
    python lit_build.py bake ROOM OUTDIR TEXDIR [size samples]    the game's files:
        ROOM.room.json     the shell and everything in it, by material (see write())
        ROOM-light.webp    the light on its big still surfaces, and ROOM-fire.webp the fire's own share of it
        ROOM-floor.webp    the same for the floor (the fire's share in ROOM-floor-fire.webp)
        About forty minutes at full quality on 4 CPUs; `2048 6` gives a draft in ten. Every finished part is kept in
        OUTDIR, so a run that was cut off goes on from there (start it again with the same words).
    python lit_build.py floor ROOM OUTDIR TEXDIR [samples]        only the floor's light, after its furniture changed
    python lit_build.py finish ROOM OUTDIR TEXDIR                 those files again from the light kept in OUTDIR,
                                                                  after a change of colour or exposure

TEXDIR is where scans.py, rugs.py and the rooms' own drawings (room_art.py, haveli_art.py ...) put their pictures.
"""
import base64
import hashlib
import importlib
import json
import math
import os
import sys

import bpy
import numpy as np
from mathutils import Matrix, Vector
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import room_kit as OLD       # noqa: E402
import table_model as T      # noqa: E402
from lit_kit import FLOOR_Y  # noqa: E402

FLOOR_HALF = 20.0                             # how far the game's floor reaches, unless a room asks for more (`ground`)
# Each room: the file that builds it and the function in there. It returns dict(room, floor=(colour, the rug's colour,
# the rug's half width), pendant=(colour, power), exposure, sheets={slot: picture}[, fire=the flames' colour]).
ROOMS = {'private-club': ('lit_club', 'club'), 'jaipur': ('lit_haveli', 'haveli'), 'hk-teahouse': ('lit_teahouse', 'teahouse'), 'tokyo-janso': ('lit_janso', 'janso'),
         'al-fahidi-majlis': ('lit_fahidi', 'fahidi'), 'tokyo': ('lit_tokyo', 'tokyo'), 'taipei': ('lit_taipei', 'taipei'), 'dubai': ('lit_dubai', 'dubai'),
         'new-york': ('lit_newyork', 'newyork'), 'shanghai': ('lit_shanghai', 'shanghai'), 'modern-luxury': ('lit_penthouse', 'penthouse'),
         'kyoto': ('lit_kyoto', 'kyoto'), 'imperial': ('lit_imperial', 'imperial')}
# `street` is a wet road at night: the game draws it from the room's `signs`, here it is only dark. `dance` is light thrown up
# off water, which only the game can show: it is left out here altogether.
# `cut` is cut out of the sheet that shines: a tree drawn with its own light on it, which shades what is behind it like any other.
UNLIT = ('glow', 'view', 'street', 'dance', 'cut')
AIR = ('dance',)
CUT = ('cut',)
# Light passes through clear glass here; the game draws its edges and what it mirrors over whatever is behind it. How much
# colour of its own it has (0 to 1) stands where a lamp has its strength.
CLEAR = ('glass',)
PICTURES = ('art', 'paint', 'books', 'view', 'cut')
FIRE = '#ff8a3c'


def spec_of(room_id):
    file, make = ROOMS[room_id]
    return getattr(importlib.import_module(file), make)()


def lin(c):
    c = np.asarray(c, np.float64)
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


def enc(x):
    x = np.clip(x, 0, 1)
    return np.where(x <= 0.0031308, x * 12.92, 1.055 * np.power(x, 1 / 2.4) - 0.055)


def bl(p):
    return Vector((p[0], -p[2], p[1]))


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    OLD._mats.clear()
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'
    c = sc.cycles
    c.device = 'CPU'
    c.use_denoising = True
    c.max_bounces, c.diffuse_bounces, c.glossy_bounces, c.transmission_bounces = 6, 5, 3, 2
    c.transparent_max_bounces = 32                                   # plants are many cut-outs one behind another
    c.sample_clamp_indirect = 4
    c.caustics_reflective = c.caustics_refractive = False
    if os.environ.get('THREADS'):      # leave the rest of the machine some room during a long bake
        sc.render.threads_mode, sc.render.threads = 'FIXED', int(os.environ['THREADS'])
    w = bpy.data.worlds.new('w')
    sc.world = w
    w.use_nodes = True
    w.node_tree.nodes['Background'].inputs[1].default_value = 0.0
    return sc


def material(slot, tex, info, sheets=None):
    """The Cycles stand-in for a game material: its scan or sheet, stained by the corner colours."""
    m = bpy.data.materials.new(slot)
    m.use_nodes = True
    nt = m.node_tree
    N, L = nt.nodes, nt.links
    b = N['Principled BSDF']
    tint = N.new('ShaderNodeAttribute')
    tint.attribute_name = 'tint'
    fin = N.new('ShaderNodeAttribute')
    fin.attribute_name = 'fin'
    sep = N.new('ShaderNodeSeparateColor')
    L.new(fin.outputs['Color'], sep.inputs[0])
    col = tint.outputs['Color']
    name = slot if slot in info else (sheets or {}).get(dict(paint='art', cut='view').get(slot, slot))
    if name:
        im = N.new('ShaderNodeTexImage')
        im.image = bpy.data.images.load(os.path.join(tex, name + '.webp'), check_existing=True)
        uv = N.new('ShaderNodeUVMap')
        uv.uv_map = 'tile'
        L.new(uv.outputs[0], im.inputs[0])
        mul = N.new('ShaderNodeMix')
        mul.data_type = 'RGBA'
        mul.blend_type = 'MULTIPLY'
        mul.inputs[0].default_value = 1.0
        L.new(im.outputs[0], mul.inputs[6])
        L.new(col, mul.inputs[7])
        col = mul.outputs[2]
        if slot == 'brick':                                               # whitewashed bricks (`metal`), as litRoom.ts paints them, near enough
            worn, step, lime = N.new('ShaderNodeTexNoise'), N.new('ShaderNodeMapRange'), N.new('ShaderNodeMix')
            worn.inputs['Scale'].default_value = 0.55
            worn.inputs['Detail'].default_value = 3.0
            L.new(N.new('ShaderNodeNewGeometry').outputs['Position'], worn.inputs['Vector'])
            step.inputs['From Min'].default_value, step.inputs['From Max'].default_value = 0.66, 0.50
            L.new(worn.outputs[0], step.inputs['Value'])
            keep = N.new('ShaderNodeMath')
            keep.operation = 'MULTIPLY'
            L.new(step.outputs[0], keep.inputs[0])
            L.new(sep.outputs[1], keep.inputs[1])
            lime.data_type = 'RGBA'
            L.new(keep.outputs[0], lime.inputs[0])
            L.new(col, lime.inputs[6])
            L.new(tint.outputs['Color'], lime.inputs[7])
            col = lime.outputs[2]
        if slot == 'cloth':                                               # undyed linen (`metal`): the colour it was given
            own = N.new('ShaderNodeMix')
            own.data_type = 'RGBA'
            L.new(sep.outputs[1], own.inputs[0])
            L.new(col, own.inputs[6])
            L.new(tint.outputs['Color'], own.inputs[7])
            col = own.outputs[2]
    if slot in UNLIT:
        e = N.new('ShaderNodeEmission')
        L.new(col, e.inputs[0])
        L.new(sep.outputs[2], e.inputs[1])
        if slot in CUT:
            a, clear = N.new('ShaderNodeTexImage'), N.new('ShaderNodeMixShader')
            a.image = bpy.data.images.load(os.path.join(tex, name + '-a.webp'), check_existing=True)
            a.image.colorspace_settings.name = 'Non-Color'
            L.new(uv.outputs[0], a.inputs[0])
            L.new(a.outputs[0], clear.inputs[0])
            L.new(N.new('ShaderNodeBsdfTransparent').outputs[0], clear.inputs[1])
            L.new(e.outputs[0], clear.inputs[2])
            e = clear
        L.new(e.outputs[0], N['Material Output'].inputs[0])
        return m
    if slot in CLEAR:
        look, thin, thick = N.new('ShaderNodeLayerWeight'), N.new('ShaderNodeMixShader'), N.new('ShaderNodeMixShader')
        look.inputs[0].default_value = 0.35
        own = N.new('ShaderNodeBsdfDiffuse')
        L.new(col, own.inputs[0])
        L.new(sep.outputs[2], thin.inputs[0])
        L.new(N.new('ShaderNodeBsdfTransparent').outputs[0], thin.inputs[1])
        L.new(own.outputs[0], thin.inputs[2])
        shine = N.new('ShaderNodeBsdfGlossy')
        shine.inputs['Roughness'].default_value = 0.03
        L.new(look.outputs['Fresnel'], thick.inputs[0])
        L.new(thin.outputs[0], thick.inputs[1])
        L.new(shine.outputs[0], thick.inputs[2])
        L.new(thick.outputs[0], N['Material Output'].inputs[0])
        return m
    if slot == 'water':                                                   # little of what falls into it comes out again, and that greyer
        deep = N.new('ShaderNodeMix')
        deep.data_type = 'RGBA'
        deep.inputs[0].default_value = 0.72
        deep.inputs[7].default_value = (0.055, 0.075, 0.080, 1.0)
        L.new(col, deep.inputs[6])
        col = deep.outputs[2]
    L.new(col, b.inputs['Base Color'])
    rough = N.new('ShaderNodeMath')
    rough.operation = 'MULTIPLY'
    rough.inputs[1].default_value = info.get(slot, {}).get('rough', 1.0)
    L.new(sep.outputs[0], rough.inputs[0])
    L.new(rough.outputs[0], b.inputs['Roughness'])
    if slot not in ('brick', 'cloth', 'water'):                           # `metal` says something else of these: limewash, undyed linen, a pool with a light floor
        L.new(sep.outputs[1], b.inputs['Metallic'])
    if slot == 'paint':
        a = N.new('ShaderNodeTexImage')
        a.image = bpy.data.images.load(os.path.join(tex, name + '-a.webp'), check_existing=True)
        a.image.colorspace_settings.name = 'Non-Color'
        L.new(uv.outputs[0], a.inputs[0])
        L.new(a.outputs[0], b.inputs['Alpha'])
    return m


def units(slot, info):
    return info[slot]['units'] if slot in info else 1.0


def mesh(name, B, keep, mats, info, luv=None):
    """The faces of `B` whose material `keep` accepts, as one Blender object. Corners are never shared."""
    count = np.array(B.count)
    slots = np.array(B.slot)
    pick = np.array([keep(s) for s in slots])
    if not pick.any():
        return None, None
    corner = np.repeat(pick, count)
    cnt = count[pick]
    P = np.array(B.pos, np.float32)[corner]
    n = len(P)
    me = bpy.data.meshes.new(name)
    me.vertices.add(n)
    me.vertices.foreach_set('co', np.stack([P[:, 0], -P[:, 2], P[:, 1]], 1).ravel())
    me.loops.add(n)
    me.loops.foreach_set('vertex_index', np.arange(n, dtype=np.int32))
    me.polygons.add(len(cnt))
    me.polygons.foreach_set('loop_start', np.concatenate([[0], np.cumsum(cnt)[:-1]]).astype(np.int32))
    names = sorted(set(slots[pick]))
    for s in names:
        me.materials.append(mats[s])
    me.polygons.foreach_set('material_index', np.array([names.index(s) for s in slots[pick]], dtype=np.int32))
    per = np.repeat(np.array([units(s, info) for s in slots[pick]], np.float32), cnt)
    uv = np.array(B.uv, np.float32)[corner] / per[:, None]
    me.uv_layers.new(name='tile')
    me.uv_layers['tile'].data.foreach_set('uv', uv.ravel())
    if luv is not None:
        me.uv_layers.new(name='light')
        me.uv_layers['light'].data.foreach_set('uv', luv[corner].ravel())
    for a, v in (('tint', lin(np.array(B.tint)[corner])), ('fin', np.array(B.fin)[corner])):
        c = me.color_attributes.new(a, 'FLOAT_COLOR', 'CORNER')
        c.data.foreach_set('color', np.concatenate([v, np.ones((n, 1))], 1).astype(np.float32).ravel())
    me.update()
    N = np.array(B.nrm, np.float32)[corner]
    me.normals_split_custom_set(np.stack([N[:, 0], -N[:, 2], N[:, 1]], 1).tolist())
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    return ob, corner


def lamp(sc, d):
    L = bpy.data.lights.new('l', d['kind'])
    L.energy = d['power']
    L.color = OLD.srgb(d['color'])
    o = bpy.data.objects.new('fire' if d.get('fire') else 'lamp', L)
    if d['kind'] == 'AREA':
        L.shape = 'RECTANGLE'
        L.size, L.size_y = d['size']
        z = -(bl(d['to']) - bl(d['at'])).normalized()     # an area light shines down its -z
        x = bl(d['x'])
        x = (x - z * x.dot(z)).normalized()
        y = z.cross(x)
        m = Matrix((x, y, z)).transposed().to_4x4()
        m.translation = bl(d['at'])
        o.matrix_world = m
    elif d['kind'] == 'SUN':
        L.angle = math.radians(d['width'])
        o.rotation_euler = bl(d['to']).to_track_quat('-Z', 'Y').to_euler()
    else:
        L.shadow_soft_size = d['r']
        o.location = bl(d['at'])
    o.visible_camera = o.visible_glossy = False
    sc.collection.objects.link(o)
    return o


def panes(gels):
    """Coloured glass that only light passes: every pane lends the light behind it its own colour."""
    me = bpy.data.meshes.new('gel')
    ends = np.cumsum([0] + [len(p) for p, _ in gels])
    me.from_pydata([bl(p) for pts, _ in gels for p in pts], [], [list(range(a, b)) for a, b in zip(ends, ends[1:])])
    c = me.color_attributes.new('tint', 'FLOAT_COLOR', 'CORNER')
    c.data.foreach_set('color', np.concatenate([np.repeat([[*lin(q), 1.0]], len(p), 0) for p, q in gels]).astype(np.float32).ravel())
    m = bpy.data.materials.new('gel')
    m.use_nodes = True
    N, L = m.node_tree.nodes, m.node_tree.links
    a, t = N.new('ShaderNodeAttribute'), N.new('ShaderNodeBsdfTransparent')
    a.attribute_name = 'tint'
    L.new(a.outputs['Color'], t.inputs[0])
    L.new(t.outputs[0], N['Material Output'].inputs[0])
    me.materials.append(m)
    ob = bpy.data.objects.new('gel', me)
    bpy.context.scene.collection.objects.link(ob)
    ob.visible_camera = ob.visible_diffuse = ob.visible_glossy = ob.visible_transmission = False
    return ob


def unseen(ob):
    """No light falls on it or is stopped by it; only a camera and a mirror see it."""
    if ob:
        ob.visible_diffuse = ob.visible_shadow = ob.visible_transmission = False
    return ob


def build(room_id, tex, atlas=4096, pad=6):
    sc = reset()
    info = json.load(open(os.path.join(tex, 'scans.json')))
    spec = spec_of(room_id)
    room = spec['room']
    slots = set(room.S.slot) | set(room.P.slot) | set(room.D.slot)
    mats = {s: material(s, tex, info, spec['sheets']) for s in slots}
    luv, dens = room.S.pack(atlas, pad)
    ob = {'shell': mesh('shell', room.S, lambda s: s not in UNLIT, mats, info, luv)[0],
          'small': mesh('small', room.P, lambda s: s not in UNLIT and s not in CLEAR, mats, info)[0],
          'glow': unseen(mesh('glow', room.P, lambda s: s in UNLIT and s not in AIR + CUT, mats, info)[0]),
          'cut': mesh('cut', room.P, lambda s: s in CUT, mats, info)[0],
          'glass': unseen(mesh('glass', room.P, lambda s: s in CLEAR, mats, info)[0])}
    ob['paint'] = mesh('paint', room.D, lambda s: True, mats, info)[0]
    if ob['cut']:
        ob['cut'].visible_diffuse = False                                 # it lights nothing, but its leaves let the sun through or not
    if room.gels:
        ob['gel'] = panes(room.gels)
    for d in room.lights:
        lamp(sc, d)
    fc, rc, rh = spec['floor']
    from room_build import plane
    ob['floor'] = plane('floor', spec.get('ground', FLOOR_HALF), FLOOR_Y, OLD.mat_plain('floor', fc, 0.35))
    if rh:
        ob['rug'] = plane('rug', rh, FLOOR_Y + 0.02, OLD.mat_plain('rug', rc, 0.95))
    t = T.build_table()
    t['wood'].data.materials.append(OLD.mat_plain('t_wood', '#4a2c18', 0.3, coat=0.6))
    t['trim'].data.materials.append(OLD.mat_metal('t_trim'))
    t['brass'].data.materials.append(OLD.mat_metal('t_brass'))
    plane('felt', 4.4, 0.02, OLD.mat_plain('felt', '#17402f', 0.95))
    col, power = spec['pendant']
    for kind, k, y, r in (('SPOT', 1.0, 5.3, 0.5), ('POINT', 0.06, 5.6, 0.8)):
        d = bpy.data.lights.new('pendant', kind)
        d.energy, d.color, d.shadow_soft_size = power * k, OLD.srgb(col), r
        if kind == 'SPOT':
            d.spot_size, d.spot_blend = math.radians(118), 0.7
        o = bpy.data.objects.new('pendant', d)
        o.location = bl((0, y, 0))
        o.visible_glossy = False
        sc.collection.objects.link(o)
    return sc, spec, ob, luv, info


def look(sc, pos, to, fov):
    cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam'))
    sc.collection.objects.link(cam)
    cam.location = bl(pos)
    cam.rotation_euler = (bl(to) - bl(pos)).to_track_quat('-Z', 'Y').to_euler()
    cam.data.sensor_fit = 'VERTICAL'
    cam.data.angle = math.radians(fov)
    cam.data.clip_start, cam.data.clip_end = 0.05, 300
    sc.camera = cam
    return cam


def home(a, r=16.0):
    a = math.radians(a)
    return (math.sin(a) * r, 3.7, math.cos(a) * r), (0, 1.5, 0), 38


VIEWS = {'pane': ((1.5, 2.6, -8), (0, 3.6, -40), 50), 'shop': ((2, 3.2, -3), (18.4, 2.6, -11), 48), 'yakus': ((-3, 3.2, -4), (-18.4, 3.0, -11), 48), 'table': ((-1.5, 3.4, -5), (-9, 0.6, -13), 44),
         'lane': ((0, 3.4, -9), (0, 3.6, -40), 46), 'booth': ((-4, 2.4, -7), (-12, 1.0, -18.4), 44), 'counter': ((3, 3.0, 1), (18.4, 2.6, 0), 50), 'sill': ((-9, 2.6, 6), (-18.4, 2.6, -3), 50), 'stairs': ((0, 3.2, 3), (0, 3.2, 18.4), 52),
         'court': ((0, 4.2, -6), (0, 3.2, -40), 40), 'yard': ((-6, 3.2, 6), (6, 2.6, -40), 38), 'west': ((4, 3.4, 0), (-20, 2.6, 0), 48), 'east': ((-4, 3.4, 0), (20, 2.6, 0), 48),
         'ne': ((0, 3.4, 0), (14, 3.4, -14), 44), 'se': ((0, 3.4, 0), (14, 3.4, 14), 44), 'south': ((0, 3.6, -4), (0, 3.8, 18), 44), 'arch': ((0, 4.0, -2), (0, 5.4, -18), 50),
         'near': ((-6, 3.0, -10), (-4, 3.6, -18), 40), **{f'h{a}': home(a) for a in range(0, 360, 45)},
         'seat': ((0, 4.4, 14.2), (0, 2.5, -4), 48), 'fire': ((1.5, 3.4, -4), (0, 2.6, -18), 34), 'case': ((4, 4, -4), (12.7, 3.6, -12.7), 40),
         'window': ((3, 3.6, 2), (18, 2.8, 0), 40), 'bar': ((3, 3.8, 3), (12.7, 2.4, 12.7), 42), 'sofa': ((-3, 3.6, 3), (-12.7, 2.4, 12.7), 42),
         'door': ((0, 3.8, 2), (0, 3.0, 18), 42), 'up': ((0, 2.0, 12), (0, 12.0, -4), 60), 'ceil': ((0, 1.5, 4), (0, 12, -9), 46), 'walk': ((0.3, 2.1, 16.9), (0, 1.5, 0), 38),
         'wnear': ((-5.5, 2.6, 1.0), (-18, 1.7, 0), 48), 'enear': ((6.5, 2.6, -2.0), (18, 1.9, 0.6), 50), 'snear': ((5.0, 2.4, 8.0), (8.6, 1.9, 18), 46), 'sleft': ((-5.0, 2.2, 8.0), (-9.4, 1.7, 18), 46)}


def view(room_id, out, tex, samples, names, exposure=0.0):
    sc, spec, ob, *_ = build(room_id, tex)
    sc.cycles.samples = samples
    sc.render.resolution_x, sc.render.resolution_y = (int(v) for v in os.environ.get('VIEW_SIZE', '1280x720').split('x'))
    sc.render.image_settings.file_format = 'JPEG'
    sc.view_settings.view_transform = 'Standard'
    sc.view_settings.exposure = spec['exposure'] + exposure
    # What shines by itself keeps its own colour in the game, whatever the room's exposure.
    for s in UNLIT:
        m = bpy.data.materials.get(s)
        for e in (n for n in (m.node_tree.nodes if m else ()) if n.type == 'EMISSION'):
            k = m.node_tree.nodes.new('ShaderNodeMath')
            k.operation = 'MULTIPLY'
            k.inputs[1].default_value = 2.0 ** -(spec['exposure'] + exposure)
            m.node_tree.links.new(e.inputs[1].links[0].from_socket, k.inputs[0])
            m.node_tree.links.new(k.outputs[0], e.inputs[1])
    os.makedirs(out, exist_ok=True)
    for n in names:
        cam = look(sc, *VIEWS[n])
        sc.render.filepath = os.path.join(out, f'{room_id}-{n}.jpg')
        bpy.ops.render.render(write_still=True)
        bpy.data.objects.remove(cam)


# ------------------------------------------------------------ baking

def only(fire):
    """Leaves just the fire burning, or everything but."""
    for o in bpy.data.objects:
        if o.type == 'LIGHT':
            o.hide_render = (o.name.split('.')[0] == 'fire') != fire


def bake(sc, ob, samples, w, h=None, part=None):
    """The light falling on `ob`, whatever its own colour, as a `w` by `h` picture (top row first). `part`: only some of
    the samples, as (the first one, how many); all the parts together are the same light."""
    for o in bpy.context.selected_objects:
        o.select_set(False)
    ob.select_set(True)
    bpy.context.view_layer.objects.active = ob
    c = sc.cycles
    c.samples, c.use_sample_subset = samples, bool(part)
    if part:
        c.sample_offset, c.sample_subset_length = part
    b = sc.render.bake
    b.margin, b.use_clear = 8, True
    image = bpy.data.images.new('light', w, h or w, alpha=False, float_buffer=True)
    for m in ob.data.materials:
        nt = m.node_tree
        n = nt.nodes.get('bake') or nt.nodes.new('ShaderNodeTexImage')
        n.name = 'bake'
        n.image = image
        nt.nodes.active = n
    bpy.ops.object.bake(type='DIFFUSE', pass_filter={'DIRECT', 'INDIRECT'})
    a = np.empty(image.size[0] * image.size[1] * 4, np.float32)
    image.pixels.foreach_get(a)
    a = a.reshape(image.size[1], image.size[0], 4)[::-1, :, :3].copy()
    bpy.data.images.remove(image)
    return a


def smooth(a):
    """Takes the grain out of a baked picture (Open Image Denoise, through Blender's compositor)."""
    h, w = a.shape[:2]
    im = bpy.data.images.new('grain', w, h, alpha=False, float_buffer=True)
    im.pixels.foreach_set(np.concatenate([a[::-1], np.ones((h, w, 1), np.float32)], 2).astype(np.float32).ravel())
    ng = bpy.data.node_groups.new('smooth', 'CompositorNodeTree')
    ng.interface.new_socket('Image', in_out='OUTPUT', socket_type='NodeSocketColor')
    n, d, o = (ng.nodes.new(k) for k in ('CompositorNodeImage', 'CompositorNodeDenoise', 'NodeGroupOutput'))
    n.image = im
    ng.links.new(n.outputs[0], d.inputs[0])
    ng.links.new(d.outputs[0], o.inputs[0])
    sc = bpy.data.scenes.new('smooth')
    r = sc.render
    r.engine = 'CYCLES'
    sc.compositing_node_group = ng
    r.use_compositing = True
    r.compositor_device = r.compositor_denoise_device = 'CPU'
    r.resolution_x, r.resolution_y, r.resolution_percentage = w, h, 100
    r.image_settings.file_format, r.image_settings.color_depth = 'OPEN_EXR', '32'
    r.filepath = os.path.join(bpy.app.tempdir, 'smooth.exr')
    bpy.ops.render.render(write_still=True, scene=sc.name)
    got = bpy.data.images.load(r.filepath)
    b = np.empty(w * h * 4, np.float32)
    got.pixels.foreach_get(b)
    for i in (im, got):
        bpy.data.images.remove(i)
    bpy.data.scenes.remove(sc)
    bpy.data.node_groups.remove(ng)
    return np.maximum(b.reshape(h, w, 4)[::-1, :, :3], 0)


class Shelf:
    """What a bake has finished, kept on disk. `mark` says what was baked: another room, light or size starts afresh."""

    def __init__(self, out, room_id, mark):
        self.at = lambda name: os.path.join(out, f'{room_id}-{name}.npy')
        note = os.path.join(out, f'{room_id}-mark.txt')
        self.same = os.path.exists(note) and open(note).read() == mark
        with open(note, 'w') as f:
            f.write(mark)

    def put(self, name, a):
        with open(self.at(name) + '.new', 'wb') as f:
            np.save(f, a)
        os.replace(self.at(name) + '.new', self.at(name))

    def get(self, name, make):
        """The part `name`, from the shelf or made now."""
        if self.same and os.path.exists(self.at(name)):
            return np.load(self.at(name)).astype(np.float32)
        a = make()
        self.put(name, a.astype(np.float16))
        return a

    def baked(self, name, sc, ob, samples, w, each=8):
        """A long bake, `each` samples at a time."""
        part, done, total = name + '-part', 0, None
        if self.same and os.path.exists(self.at(part)):
            total = np.load(self.at(part))
            done = round(float(total[0, 0, 0]))         # its first pixel lies in the margin: it counts the samples
        while done < samples:
            n = min(each, samples - done)
            a = bake(sc, ob, samples, w, None, (done, n)) * n
            total = a if total is None else total + a
            done += n
            total[0, 0] = done
            self.put(part, total)
            print('  ', name, done, 'of', samples, flush=True)
        total[0, 0] = total[0, 1]
        return total / samples

    def tidy(self, name):
        if os.path.exists(self.at(name + '-part')):
            os.remove(self.at(name + '-part'))


def mark_of(room, spec, *how):
    """A short name for everything a bake depends on."""
    h = hashlib.sha1(repr((how, spec['floor'], spec['pendant'], spec['sheets'], room.lights, room.gels)).encode())
    for B in (room.S, room.P):
        for v in (B.pos, B.nrm, B.uv, B.tint, B.fin):
            h.update(np.array(v, np.float32).tobytes())
        h.update(','.join(B.slot).encode())
    return h.hexdigest()


WIDE = 1024


def probes(B):
    """The small pieces take their light corner by corner. A speck stands at every one, a little in from the edge and
    off the surface, so that a corner tucked into another piece is not read as black; each speck is one texel."""
    lit = np.array([s not in UNLIT for s in B.slot])
    count = np.array(B.count)
    of = np.repeat(np.arange(len(count)), count)
    P, N = np.array(B.pos, np.float64), np.array(B.nrm, np.float64)
    mid = np.stack([np.bincount(of, P[:, k]) for k in range(3)], 1) / count[:, None]
    keep = lit[of]
    of, P, N = of[keep], P[keep], N[keep]
    N /= np.maximum(1e-9, np.linalg.norm(N, axis=1, keepdims=True))
    way = mid[of] - P
    far = np.linalg.norm(way, axis=1, keepdims=True)
    P = P + way * np.minimum(0.25, 0.03 / np.maximum(1e-6, far)) + N * 0.004
    side = np.where(np.abs(N[:, 1:2]) < 0.9, [[0, 1, 0]], [[1, 0, 0]])
    u = np.cross(side, N)
    u /= np.linalg.norm(u, axis=1, keepdims=True)
    v = np.cross(N, u)
    n = len(P)
    h = -(-n // WIDE)
    V = np.stack([P - 0.002 * u - 0.001 * v, P + 0.002 * u - 0.001 * v, P + 0.002 * v], 1).reshape(-1, 3)
    cell = np.stack([np.arange(n) % WIDE + 0.5, np.arange(n) // WIDE + 0.5], 1)
    uv = (cell[:, None] + np.array([[-0.8, -0.4], [0.8, -0.4], [0, 0.8]])[None]).reshape(-1, 2) / (WIDE, h)
    me = bpy.data.meshes.new('probes')
    me.vertices.add(3 * n)
    me.vertices.foreach_set('co', np.stack([V[:, 0], -V[:, 2], V[:, 1]], 1).astype(np.float32).ravel())
    me.loops.add(3 * n)
    me.loops.foreach_set('vertex_index', np.arange(3 * n, dtype=np.int32))
    me.polygons.add(n)
    me.polygons.foreach_set('loop_start', np.arange(0, 3 * n, 3, dtype=np.int32))
    me.uv_layers.new(name='light')
    me.uv_layers['light'].data.foreach_set('uv', uv.astype(np.float32).ravel())
    me.materials.append(OLD.mat_plain('probe', '#ffffff', 1.0))
    me.update()
    ob = bpy.data.objects.new('probes', me)
    bpy.context.scene.collection.objects.link(ob)
    ob.visible_camera = ob.visible_diffuse = ob.visible_glossy = ob.visible_shadow = ob.visible_transmission = False
    return ob, n, h


def even(B, a):
    """Corners that share a place and a direction share their light."""
    keep = np.repeat(np.array([s not in UNLIT for s in B.slot]), np.array(B.count))
    key = np.round(np.concatenate([np.array(B.pos)[keep] * 500, np.array(B.nrm)[keep] * 20], 1)).astype(np.int32)
    _, inv = np.unique(key, axis=0, return_inverse=True)
    inv = inv.ravel()
    n = np.bincount(inv)
    return np.stack([np.bincount(inv, a[:, k])[inv] / n[inv] for k in range(3)], 1).astype(np.float32)


def save(a, path, size, top, quality=88):
    """Light to a picture: square-root-like steps up to `top`, brighter light held there."""
    x = (enc(np.clip(a / top, 0, 1)) * 255 + 0.5).astype(np.uint8)
    im = Image.fromarray(x)
    if im.size[0] != size:
        im = im.resize((size, size), Image.BOX if im.size[0] % size == 0 else Image.LANCZOS)
    im.save(path, 'WEBP', quality=quality, method=6)


def oct16(n):
    """Directions as two numbers (an octahedron unfolded on a square)."""
    n = n / np.maximum(1e-9, np.abs(n).sum(1, keepdims=True))
    s = np.where(n >= 0, 1.0, -1.0)
    low = n[:, 1] < 0
    x, z = n[:, 0].copy(), n[:, 2].copy()
    x[low], z[low] = ((1 - np.abs(n[:, 2])) * s[:, 0])[low], ((1 - np.abs(n[:, 0])) * s[:, 2])[low]
    return np.round(np.stack([x, z], 1) * 32767).astype('<i2')


SCALE = 900.0


def write(path, room, info, luv, corner_light, meta):
    """ROOM.room.json: {..., groups: [...], data: base64}. A group is one material (and one moving part); its numbers
    follow one another in `data`: position and finish (int16 x 4: x, y, z at SCALE a unit, or at the group's own `scale`,
    then roughness in thousandths, +4000 for metal), direction (int16 x 2, octahedral, in steps of 16), tiling (int16 x 2
    at `uv` a repeat), light (its place in the light map as uint16 x 2, or its own colour as bytes, the fire's share
    last), stain (bytes; the last is glow, in eighths) and triangles. Each number is written as its step from the one in the row above, each byte of it in a run of its own
    (src/render/packed.ts reads them): that is what a server's compression packs best."""
    groups, blob = [], bytearray()

    def put(a, bits, q=1):
        at = len(blob)
        half = 1 << (bits - 1)
        a = np.round(a.astype(np.float64) / q).astype(np.int64)
        if q > 1:
            a = np.clip(a, -((half - 1) // q), (half - 1) // q)
        step = (np.diff(a, axis=0, prepend=np.zeros((1, a.shape[1]), np.int64)) + half) % (2 * half) - half
        z = (step << 1) ^ (step >> 63)
        for k in range(bits // 8):
            blob.extend(((z.T >> (8 * k)) & 255).astype('u1').tobytes())
        return at

    def corners(ix):
        """How far back each corner is from the newest so far."""
        at = len(blob)
        newest = np.maximum.accumulate(np.concatenate([[-1], ix[:-1]])) + 1
        for k in range(3):
            blob.extend((((newest - ix) >> (8 * k)) & 255).astype('u1').tobytes())
        return at
    paint = getattr(room, 'D', None)
    if paint and paint.count:
        painted = room.S.place(np.repeat(np.array(paint.of), np.array(paint.count)), np.array(paint.cuv, np.float64))
    for B, name in ((room.S, 'map'), (room.P, 'corner'), (paint, 'paint')):
        if not B or not B.count:
            continue
        count, slots, parts = np.array(B.count), np.array(B.slot), np.array(B.parts)
        start = np.concatenate([[0], np.cumsum(count)[:-1]])
        P, N, U, K, F = (np.array(v, np.float64) for v in (B.pos, B.nrm, B.uv, B.tint, B.fin))
        for part, slot in sorted(set(zip(parts.tolist(), slots.tolist()))):
            f = np.where((slots == slot) & (parts == part))[0]
            tri = np.concatenate([np.stack([start[f[count[f] > k + 1]], start[f[count[f] > k + 1]] + k, start[f[count[f] > k + 1]] + k + 1], 1) for k in range(1, count[f].max() - 1)])
            if slot in CUT:                                  # whole face after whole face: what stands farther back is drawn first
                tri = tri[np.argsort(tri[:, 0], kind='stable')]
            ids = tri.ravel()
            uv = U[ids] / units(slot, info)
            # Each chart's tiling starts near zero, so the numbers stay small.
            of = np.repeat(np.array(B.of), count)[ids]
            if slot in info:
                lo = np.full((of.max() + 1, 2), 1e9)
                np.minimum.at(lo, of, uv)
                uv = uv - np.floor(lo[of])
            # Only a picture or a scan needs to know where on it a corner lies: a scan to half of one of its pixels.
            if slot not in info and slot not in PICTURES:
                uv = np.zeros_like(uv)
            k = min(32000 / max(1.0, np.abs(uv).max()), 2048 if slot in info else 32000)
            size = SCALE if np.abs(P[ids]).max() * SCALE < 32700 else 32700 / np.abs(P[ids]).max()
            # The game knows metal or no metal. Where a preview mixes the two, a dark tint is iron under paint or soot.
            metal = np.where(F[ids, 1:2] < 1, (F[ids, 1:2] >= 0.5) & (K[ids].mean(1, keepdims=True) > 0.35), 1)
            pos = np.concatenate([np.round(P[ids] * size), np.round(np.minimum(F[ids, :1], 3.99) * 1000 + metal * 4000)], 1).astype('<i2')
            nr = oct16(N[ids])
            tx = np.round(uv * k).astype('<i2')
            if name != 'corner':
                lt = np.round((luv if name == 'map' else painted)[ids] * 65535).astype('<u2')
            else:
                lt = corner_light[ids].astype('u1')
            ink = np.concatenate([np.round(np.clip(K[ids], 0, 1) * 255), np.round(np.clip(F[ids, 2:3] / 8, 0, 1) * 255)], 1).astype('u1')
            row = np.concatenate([pos.astype('<i8'), nr.astype('<i8'), tx.astype('<i8'), lt.astype('<i8'), ink.astype('<i8')], 1)
            _, first, inv = np.unique(row, axis=0, return_index=True, return_inverse=True)
            # Keep the order they are used in: neighbours stay together, and the file packs smaller.
            order = np.argsort(first, kind='stable')
            rank = np.empty_like(order)
            rank[order] = np.arange(len(order))
            first, inv = first[order], rank[inv.ravel()]
            n = len(first)
            g = dict(slot=slot, lit='none' if slot in UNLIT else 'corner' if name == 'corner' else 'map', n=n, tris=len(inv) // 3, uv=float(k))
            if part:
                g['part'] = int(part)
            if size != SCALE:
                g['scale'] = float(size)
            g['pos'], g['nrm'], g['tex'] = put(pos[first], 16), put(nr[first], 16, 16), put(tx[first], 16)
            if slot not in UNLIT:
                g['light'] = put(lt[first], 8 if name == 'corner' else 16)
            g['ink'] = put(ink[first], 8)
            g['index'] = corners(inv.astype(np.int64))
            groups.append(g)
    meta = dict(meta, scale=SCALE, groups=groups)
    with open(path, 'w') as f:
        json.dump(dict(meta, data=base64.b64encode(bytes(blob)).decode()), f, separators=(',', ':'))
    print('room: %d corners, %d triangles, %d draws, %d KB' % (sum(g['n'] for g in groups), sum(g['tris'] for g in groups), len(groups), len(blob) // 1024))


def burns(room):
    """Whether anything in the room is lit by an open flame."""
    return any(d.get('fire') for d in room.lights)


def ground(sc, ob, fire, samples):
    """The light on the bare floor from everything but the lamp over the table, which the game itself puts there."""
    was = {o: o.hide_render for o in bpy.data.objects}
    for o in bpy.data.objects:
        if o.name.startswith('pendant') or o.name.startswith('rug'):
            o.hide_render = True
        elif o.name.startswith('standing'):
            o.hide_render = False
    a = smooth(bake(sc, ob['floor'], max(32, samples * 2), 1024))
    for o, h in was.items():
        o.hide_render = h
    return a


def furnish(room_id, tex, info):
    """The room's chairs and side tables where they stand (lit_set.py). Only the floor is baked with them there."""
    import lit_set
    for o in lit_set.standing(room_id, {}, dict(info, tex=tex)):
        o.name = 'standing'
        o.hide_render = True


def floor(room_id, out, tex, samples=48):
    sc, spec, ob, luv, info = build(room_id, tex)
    furnish(room_id, tex, info)
    for fire in (False, True)[:1 + burns(spec['room'])]:
        only(fire)
        np.save(os.path.join(out, f"{room_id}-floor-{'fire' if fire else 'light'}.npy"), ground(sc, ob, fire, samples).astype(np.float16))
    finish(room_id, out, tex)


def carry(room_id, out, tex, size=4096, samples=32):
    """Bakes the room and writes the game's files."""
    import time
    t0 = time.time()
    sc, spec, ob, luv, info = build(room_id, tex, size, 6 if size > 2048 else 4)
    room = spec['room']
    os.makedirs(out, exist_ok=True)
    for m in bpy.data.materials:   # metal and gloss take their light like anything else while it is measured
        b = m.node_tree and m.node_tree.nodes.get('Principled BSDF')
        if b and m.name in set(room.S.slot) | set(room.P.slot):
            for l in list(b.inputs['Metallic'].links):
                m.node_tree.links.remove(l)
            b.inputs['Metallic'].default_value = 0.0
    shell = ob['shell']
    if ob['paint']:
        ob['paint'].hide_render = True
    furnish(room_id, tex, info)
    shell.data.uv_layers.active = shell.data.uv_layers['light']
    specks, count, rows = probes(room.P)
    shelf = Shelf(out, room_id, mark_of(room, spec, size, samples))
    for fire in (False, True)[:1 + burns(room)]:
        k = 'fire' if fire else 'light'
        only(fire)
        n, w = (max(8, samples * 3 // 4), size // 2) if fire else (samples, size)
        shelf.get(f'shell-{k}', lambda: smooth(shelf.baked(f'shell-{k}', sc, shell, n, w)))
        shelf.tidy(f'shell-{k}')
        print('BAKED walls', k, round(time.time() - t0), 's', flush=True)
        # Specks are counted from the picture's foot.
        shelf.get(f'small-{k}', lambda: even(room.P, bake(sc, specks, max(48, samples * 6), WIDE, rows)[::-1].reshape(-1, 3)[:count]))
        shelf.get(f'floor-{k}', lambda: ground(sc, ob, fire, samples))
        print('BAKED rest', k, round(time.time() - t0), 's', flush=True)
    finish(room_id, out, tex, (spec, luv, info))


def finish(room_id, out, tex, made=None, size=2048):
    """Turns the kept light into the game's files (again, after a change to colours or exposure)."""
    if made is None:
        spec = spec_of(room_id)
        info = json.load(open(os.path.join(tex, 'scans.json')))
        full = np.load(os.path.join(out, f'{room_id}-shell-light.npy'), mmap_mode='r').shape[0]
        made = spec, spec['room'].S.pack(full, 6 if full > 2048 else 4)[0], info
    spec, luv, info = made
    room = spec['room']
    get = lambda n: np.load(os.path.join(out, f'{room_id}-{n}.npy')).astype(np.float32)
    ex = 2.0 ** spec['exposure']
    grey = lambda a: a @ np.array([0.2126, 0.7152, 0.0722], np.float32)
    flame = spec.get('fire', FIRE)
    amber = float(np.dot(OLD.srgb(flame), (0.2126, 0.7152, 0.0722)))
    # The eye takes the lamps it sits under for white, a camera does not: `balance` is how far the room meets it.
    white = ex * np.array(spec.get('balance', (1, 1, 1)), np.float32)
    light, small, floor = (get(f'{n}-light') * white for n in ('shell', 'small', 'floor'))
    hot = burns(room)
    # Without a flame there is no second set of light, nor pictures of it.
    fire, sfire, ffire = (grey(get(f'{n}-fire')) * ex / amber if hot else np.zeros_like(a[..., 0]) for n, a in (('shell', light), ('small', small), ('floor', floor)))
    top = float(np.clip(np.percentile(light, 99.7), 1.0, 4.0))
    ftop = float(np.clip(np.percentile(fire, 99.8), 0.5, 3.0))
    gtop = float(np.clip(np.percentile(floor, 99.7), 0.3, 3.0))
    save(light, os.path.join(out, f'{room_id}-light.webp'), min(size, light.shape[0]), top)
    save(floor, os.path.join(out, f'{room_id}-floor.webp'), 1024, gtop, 86)
    if hot:
        save(fire, os.path.join(out, f'{room_id}-fire.webp'), min(size // 2, fire.shape[0]), ftop, 82)
        save(ffire, os.path.join(out, f'{room_id}-floor-fire.webp'), 512, ftop, 82)
    # Only the lit small pieces were baked; the glowing ones have no light of their own.
    lit = np.repeat(np.array([s not in UNLIT for s in room.P.slot]), np.array(room.P.count))
    corner = np.zeros((len(lit), 4), np.float32)
    corner[lit] = np.concatenate([enc(small / top), enc(sfire / ftop)[:, None]], 1)
    write(os.path.join(out, f'{room_id}.room.json'), room, info, luv, np.round(corner * 255), dict(
        id=room_id, light=top, fire=ftop, floor=gtop, fireColor=flame, floorHalf=spec.get('ground', FLOOR_HALF), moves=room.moves[1:], waters=room.waters,
        **{k: spec[k] for k in ('shell', 'sky', 'mirror') if k in spec},
        **({'steams': [[v if isinstance(v, str) else round(v, 3) for v in s] for s in room.steams]} if room.steams else {}),
        **({'shafts': [[round(v, 3) if isinstance(v, float) else v for v in s] for s in room.shafts]} if room.shafts else {}),
        **({'wets': [[round(v, 3) for v in s] for s in room.wets]} if room.wets else {}),
        **({'rains': [[round(v, 3) for v in s] for s in room.rains]} if room.rains else {}),
        **({'falls': [[v if isinstance(v, str) else round(v, 3) for v in s] for s in room.falls]} if room.falls else {}),
        **{k: spec[k] for k in ('plan', 'reach', 'signs') if k in spec}, **({} if spec['floor'][2] else {'bare': True}), **({} if hot else {'cold': True}),
        glows=[[round(v, 3) if isinstance(v, float) else v for v in g] for g in room.glows], flames=[[round(v, 3) for v in f] for f in room.flames]))
    for f in ('light', 'floor', 'fire', 'floor-fire')[:4 if hot else 2]:
        print(f, os.path.getsize(os.path.join(out, f'{room_id}-{f}.webp')) // 1024, 'KB')


if __name__ == '__main__':
    a = sys.argv[1:]
    if a[0] == 'view':
        view(a[1], a[2], a[3], int(a[4]), a[5].split(','), float(os.environ.get('EXPOSURE', 0)))
    elif a[0] == 'bake':
        carry(a[1], a[2], a[3], *(int(v) for v in a[4:]))
    elif a[0] == 'floor':
        floor(a[1], a[2], a[3], *(int(v) for v in a[4:]))
    elif a[0] == 'finish':
        finish(a[1], a[2], a[3])
