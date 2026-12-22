"""Builds a JongClub room in Blender, lights it with Cycles and carries it into the game.

    python room_build.py view ROOM OUTDIR [samples]      a few Cycles pictures of the room, to judge it
    python room_build.py bake ROOM OUTDIR [size samples]  the game's files:
        OUTDIR/ROOM.mesh.json        the room shell: vertices, atlas UVs and triangles (see pack())
        OUTDIR/ROOM.webp       its lighting, baked by Cycles into one atlas (and ROOM-2k.webp)
        OUTDIR/ROOM-floor.webp light the room's lamps throw on the floor (a light map)
        OUTDIR/ROOM.json       sizes and the soft halos the game draws over the lamps

Rooms are described in rooms.py with the kit in room_kit.py; the table is table_model.py's.
"""
import base64, sys, os, math, json, struct
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, bmesh
import numpy as np
from mathutils import Vector
import room_kit as K
import rooms as R
import table_model as T

FLOOR_HALF = 30.0   # the game's floor plane is 60 x 60


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    K._mats.clear()
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'
    sc.cycles.device = 'CPU'
    sc.cycles.use_denoising = True
    sc.cycles.max_bounces = 6
    sc.cycles.diffuse_bounces = 4
    sc.cycles.glossy_bounces = 3
    sc.cycles.sample_clamp_indirect = 6
    sc.cycles.caustics_reflective = False
    sc.cycles.caustics_refractive = False
    w = bpy.data.worlds.new('w')
    sc.world = w
    w.use_nodes = True
    w.node_tree.nodes['Background'].inputs[1].default_value = 0.0
    sc.view_settings.view_transform = 'Standard'
    return sc


def plane(name, half, y, mat, cx=0.0, cz=0.0):
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    vs = [bm.verts.new(K.to_blender(p)) for p in ((cx - half, y, cz + half), (cx + half, y, cz + half), (cx + half, y, cz - half), (cx - half, y, cz - half))]
    f = bm.faces.new(vs)
    uv = bm.loops.layers.uv.new('UVMap')
    for loop, t in zip(f.loops, ((0, 0), (1, 0), (1, 1), (0, 1))):
        loop[uv].uv = t
    bm.to_mesh(me)
    me.materials.append(mat)
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    return ob


def build(room_id):
    """The whole scene: the room shell, plus the floor, rug and table that shape its light."""
    sc = reset()
    spec = R.ROOMS[room_id]()
    shell = spec['builder'].finish('shell')
    floor_c, rug_c, rug_half = spec['floor']
    floor = plane('floor', FLOOR_HALF, K.FLOOR_Y, K.mat_plain('floor', floor_c, 0.45))
    if rug_c:
        plane('rug', rug_half, K.FLOOR_Y + 0.01, K.mat_plain('rug', rug_c, 0.95))
    t = T.build_table()
    t['wood'].data.materials.append(K.mat_plain('t_wood', '#3b2416', 0.3, coat=0.6))
    t['trim'].data.materials.append(K.mat_metal('t_trim'))
    t['brass'].data.materials.append(K.mat_metal('t_brass'))
    plane('felt', 4.4, 0.02, K.mat_plain('felt', '#17402f', 0.95))
    # the pendant over the table: a pool on the felt and a little spill to the room
    col, power = spec['pendant']
    d = bpy.data.lights.new('pendant', 'SPOT')
    d.energy = power
    d.color = K.srgb(col)
    d.spot_size = math.radians(118)
    d.spot_blend = 0.7
    d.shadow_soft_size = 0.5
    o = bpy.data.objects.new('pendant', d)
    o.location = K.to_blender((0, 5.3, 0))
    sc.collection.objects.link(o)
    d2 = bpy.data.lights.new('pendant_glow', 'POINT')
    d2.energy = power * 0.05
    d2.color = K.srgb(col)
    d2.shadow_soft_size = 0.8
    o2 = bpy.data.objects.new('pendant_glow', d2)
    o2.location = K.to_blender((0, 5.6, 0))
    sc.collection.objects.link(o2)
    # day rooms: the sky's light through the openings, and a sun
    if spec.get('world'):
        col, strength = spec['world']
        bg = sc.world.node_tree.nodes['Background']
        bg.inputs[0].default_value = (*K.srgb(col), 1)
        bg.inputs[1].default_value = strength
    if spec.get('sun'):
        direction, col, strength = spec['sun']
        sd = bpy.data.lights.new('sun', 'SUN')
        sd.energy = strength
        sd.color = K.srgb(col)
        sd.angle = math.radians(3)
        so = bpy.data.objects.new('sun', sd)
        so.rotation_euler = (K.to_blender((0, 0, 0)) - K.to_blender(direction)).to_track_quat('-Z', 'Y').to_euler()
        sc.collection.objects.link(so)
    return sc, spec, shell, floor


def camera(sc, pos, target, lens=24):
    cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam'))
    sc.collection.objects.link(cam)
    cam.location = K.to_blender(pos)
    cam.rotation_euler = (K.to_blender(target) - K.to_blender(pos)).to_track_quat('-Z', 'Y').to_euler()
    cam.data.lens = lens
    cam.data.clip_start = 0.05
    cam.data.clip_end = 200
    sc.camera = cam
    return cam


VIEWS = {
    'seat': ((0, 4.2, 12.5), (0, 3.4, -18), 22),
    'left': ((6, 3.0, 9), (-18, 4.0, -6), 22),
    'right': ((-6, 3.0, 9), (18, 4.0, -6), 22),
    'back': ((0, 3.5, -10), (0, 3.5, 18), 20),
    'niche': ((-5, 4.5, -5), (-12.7, 5.0, -12.7), 40),
}


def view(room_id, out, samples=48, names=None, exposure=None):
    sc, spec, shell, floor = build(room_id)
    sc.cycles.samples = samples
    sc.render.resolution_x, sc.render.resolution_y = (int(v) for v in os.environ.get('VIEW_SIZE', '1280x720').split('x'))
    sc.render.image_settings.file_format = 'JPEG'
    sc.view_settings.view_transform = 'Standard'
    sc.view_settings.exposure = spec['exposure'] if exposure is None else exposure
    os.makedirs(out, exist_ok=True)
    for name in (names or VIEWS):
        pos, target, lens = VIEWS[name]
        cam = camera(sc, pos, target, lens)
        sc.render.filepath = os.path.join(out, f'{room_id}-{name}.jpg')
        bpy.ops.render.render(write_still=True)
        bpy.data.objects.remove(cam)


# --------------------------------------------------------------------------- baking

def unwrap(shell):
    """The shell's atlas is packed as it is built (room_kit.Builder.pack_atlas): make it the bake's."""
    me = shell.data
    me.uv_layers.active = me.uv_layers['bake']
    me.uv_layers['grain'].active_render = True


def bake_target(ob, image):
    for m in ob.data.materials:
        nt = m.node_tree
        n = nt.nodes.new('ShaderNodeTexImage')
        n.image = image
        n.select = True
        nt.nodes.active = n


def pixels(image):
    w, h = image.size
    a = np.empty(w * h * 4, dtype=np.float32)
    image.pixels.foreach_get(a)
    return a.reshape(h, w, 4)[::-1]


def tonemap(lin, exposure):
    """Scene light to display: exposure, a soft shoulder so lamps roll off instead of clipping, sRGB."""
    x = lin * (2.0 ** exposure)
    x = np.where(x > 0.6, 0.6 + (1 - 0.6) * np.tanh((x - 0.6) / (1 - 0.6)), x)
    x = np.clip(x, 0, 1)
    return np.where(x <= 0.0031308, x * 12.92, 1.055 * np.power(x, 1 / 2.4) - 0.055)


def save_webp(arr, path, quality=90, size=None):
    from PIL import Image
    im = Image.fromarray((np.clip(arr, 0, 1) * 255 + 0.5).astype(np.uint8))
    if size and size != im.size[0]:
        im = im.resize((size, size * im.size[1] // im.size[0]), Image.LANCZOS)
    im.save(path, 'WEBP', quality=quality, method=6)


def pack(shell, path):
    """ROOM.mesh.json: {"data": base64 of} 'JCRM', u32 vertex count, u32 index count, then positions (int16 x 3, 1/1000 unit, game
    axes), atlas UVs (uint16 x 2, 0..65535, v up), and indices (uint32)."""
    me = shell.data
    me.calc_loop_triangles()
    uv = me.uv_layers['bake'].data
    seen, P, Tt, I = {}, [], [], []
    for tri in me.loop_triangles:
        for li in tri.loops:
            vi = me.loops[li].vertex_index
            t = uv[li].uv
            key = (vi, round(t.x * 65535), round(t.y * 65535))
            k = seen.get(key)
            if k is None:
                k = seen[key] = len(P)
                co = me.vertices[vi].co
                P.append((co.x, co.z, -co.y))
                Tt.append((t.x, t.y))
            I.append(k)
    p = np.clip(np.round(np.array(P) * 1000), -32767, 32767).astype('<i2')
    t = np.clip(np.round(np.array(Tt) * 65535), 0, 65535).astype('<u2')
    i = np.array(I, dtype='<u4')
    raw = b'JCRM' + struct.pack('<II', len(P), len(I)) + p.tobytes()
    raw += b'\0' * (-len(raw) % 4) + t.tobytes() + i.tobytes()
    with open(path, 'w') as f:
        json.dump({'data': base64.b64encode(raw).decode()}, f)
    return len(P), len(I) // 3


def bake(room_id, out, size=4096, samples=96):
    sc, spec, shell, floor = build(room_id)
    os.makedirs(out, exist_ok=True)
    unwrap(shell)
    sc.cycles.samples = samples
    # highlights as seen from the player's seat
    camera(sc, (0, 4.0, 9.0), (0, 2.0, -18), 24)
    sc.render.bake.view_from = 'ACTIVE_CAMERA'
    sc.render.bake.margin = max(4, size // 512)
    sc.render.bake.use_clear = True
    img = bpy.data.images.new('atlas', size, size, alpha=False, float_buffer=True)
    bake_target(shell, img)
    for o in bpy.context.selected_objects:
        o.select_set(False)
    shell.select_set(True)
    bpy.context.view_layer.objects.active = shell
    bpy.ops.object.bake(type='COMBINED')
    lin = pixels(img)[..., :3]
    np.save(os.path.join(out, f'{room_id}-atlas.npy'), lin.astype(np.float16))
    disp = tonemap(lin, spec['exposure'])
    save_webp(disp, os.path.join(out, f'{room_id}.webp'), 88)
    save_webp(disp, os.path.join(out, f'{room_id}-2k.webp'), 88, size // 2)
    nv, nt = pack(shell, os.path.join(out, f'{room_id}.mesh.json'))

    # the floor's share of the room's lamps: everything but the pendant, which the game lights live
    for name in ('pendant', 'pendant_glow'):
        bpy.data.objects[name].hide_render = True
    fimg = bpy.data.images.new('floorlight', 512, 512, alpha=False, float_buffer=True)
    bake_target(floor, fimg)
    shell.select_set(False)
    if 'rug' in bpy.data.objects:
        bpy.data.objects['rug'].hide_render = True
    floor.select_set(True)
    bpy.context.view_layer.objects.active = floor
    sc.cycles.samples = max(64, samples)
    sc.render.bake.use_pass_direct = True
    sc.render.bake.use_pass_indirect = True
    sc.render.bake.use_pass_color = False
    sc.render.bake.margin = 2
    bpy.ops.object.bake(type='DIFFUSE')
    fl = pixels(fimg)[..., :3]
    np.save(os.path.join(out, f'{room_id}-floor.npy'), fl.astype(np.float16))
    fmax = float(np.percentile(fl, 99.9)) or 1.0
    x = np.clip(fl / fmax, 0, 1)
    save_webp(np.where(x <= 0.0031308, x * 12.92, 1.055 * np.power(x, 1 / 2.4) - 0.055), os.path.join(out, f'{room_id}-floor.webp'), 86)
    meta = dict(id=room_id, vertices=nv, triangles=nt, atlas=size, floorScale=fmax * (2.0 ** spec['exposure']), floorHalf=FLOOR_HALF,
                glows=[[round(v, 3) if isinstance(v, float) else v for v in g] for g in spec['glows']])
    with open(os.path.join(out, f'{room_id}.json'), 'w') as f:
        json.dump(meta, f)
    print('BAKED', room_id, nv, 'verts', nt, 'tris')


if __name__ == '__main__':
    a = sys.argv[1:]
    if a[0] == 'view':
        view(a[1], a[2], int(a[3]) if len(a) > 3 else 48, a[4].split(',') if len(a) > 4 else None)
    elif a[0] == 'bake':
        bake(a[1], a[2], int(a[3]) if len(a) > 3 else 4096, int(a[4]) if len(a) > 4 else 96)
