"""Builds one cast character in Blender from MakeHuman CC0 data.
usage: python -I build.py NAME OUTDIR [render] [glb]"""
import sys, os, json, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, bpy
from mathutils import Vector, Matrix, Euler
import mhlib
from cast import CAST

MH = os.environ.get('MH_ROOT', '/home/user/mh')
D = MH + '/mpfb2/src/mpfb/data/'
A = MH + '/assets/'
NAME, OUT = sys.argv[1], sys.argv[2]
FLAGS = sys.argv[3:]
C = CAST[NAME]
os.makedirs(OUT, exist_ok=True)
TEX = os.path.join(OUT, 'tex_' + NAME.lower()); os.makedirs(TEX, exist_ok=True)

def conv(v):  # MakeHuman decimetres y-up -> Blender metres z-up
    return np.stack([v[:, 0], -v[:, 2], v[:, 1]], axis=1) * 0.1

bpy.ops.wm.read_factory_settings(use_empty=True)
base = mhlib.load_obj(D + '3dobjs/base.obj')
hv = mhlib.apply_targets(base.v, D + 'targets', C['targets'])
ground = mhlib.joint_positions(base, hv)['joint-ground']
hv = hv - ground

def tinted(path, key, fn, size=None):
    """Save a processed copy of a texture; fn(PIL RGBA image) -> image."""
    from PIL import Image
    out = os.path.join(TEX, key + '.png')
    im = Image.open(path).convert('RGBA')
    if size and max(im.size) > size:
        im = im.resize((size * im.size[0] // max(im.size), size * im.size[1] // max(im.size)), Image.LANCZOS)
    if fn: im = fn(im)
    im.save(out)
    return out

def recolour(rgb, keep_bright=None, gain=1.0, alpha_gain=None):
    def f(im):
        a = np.asarray(im).astype(np.float32) / 255
        lum = a[..., :3] @ np.array([0.299, 0.587, 0.114], dtype=np.float32)
        ref = np.percentile(lum[a[..., 3] > 0.3], 75) if (a[..., 3] > 0.3).any() else 0.5
        col = np.clip(lum[..., None] / max(ref, 1e-3) * gain, 0, 1.6) * np.array(rgb, dtype=np.float32)
        if keep_bright is not None:
            sat = a[..., :3].max(-1) - a[..., :3].min(-1)
            m = np.clip((lum - keep_bright) / 0.12, 0, 1) * np.clip(1 - sat / 0.25, 0, 1)
            col = col * (1 - m[..., None]) + a[..., :3] * m[..., None]
        a[..., :3] = np.clip(col, 0, 1)
        if alpha_gain: a[..., 3] = np.clip(a[..., 3] * alpha_gain, 0, 1)
        from PIL import Image
        return Image.fromarray((a * 255 + 0.5).astype(np.uint8), 'RGBA')
    return f

def glasses_tex(frame, lens_alpha, lens_rgb=(200, 215, 225)):
    def f(im):
        from PIL import Image
        a = np.asarray(im).copy()
        # the lens is the gradient strip across the top third of this asset's texture (opaque at its top edge,
        # so an alpha test alone leaves a tinted band across the upper lens)
        lens = np.zeros(a.shape[:2], bool); lens[:int(a.shape[0] * 0.335)] = True; lens |= a[..., 3] < 250
        a[~lens, :3] = (np.array(frame) * 255).astype(np.uint8)
        a[lens, :3] = lens_rgb; a[lens, 3] = int(lens_alpha * 255)
        return Image.fromarray(a, 'RGBA')
    return f

def strands_tex(rgb, seed=3, size=1024):
    """A fine strand texture in the original card layout (keeps the asset's alpha islands)."""
    def f(im):
        from PIL import Image, ImageFilter
        rng = np.random.default_rng(seed)
        big = im.resize((size, size), Image.BICUBIC)
        al = np.asarray(big)[..., 3].astype(np.float32) / 255
        x = np.arange(size)
        def noise(n):  # 1-D value noise with n cells, wrapped
            v = rng.random(n + 1); t = x / size * n; i = t.astype(int); fr = t - i; fr = fr * fr * (3 - 2 * fr)
            return v[i] * (1 - fr) + v[np.minimum(i + 1, n)] * fr
        col = 0.4 * noise(60) + 0.35 * noise(170) + 0.25 * noise(420)
        fine = noise(900)
        y = np.linspace(0, 1, size)[:, None]
        wob = (np.sin(y * 9 + noise(12)[None] * 6) * 3).astype(int)
        lum = np.take_along_axis(np.tile(col, (size, 1)), (x[None] + wob) % size, axis=1)
        lum = 0.55 + 0.32 * (lum - 0.5) + 0.14 * (np.tile(fine, (size, 1)) - 0.5)
        lum *= 0.96 + 0.06 * np.exp(-((y - 0.28) / 0.12) ** 2)          # soft sheen band
        out = np.zeros((size, size, 4), np.float32)
        out[..., :3] = np.clip(lum[..., None] * np.array(rgb) * 1.7, 0, 1)
        out[..., 3] = np.clip(al * 3.0, 0, 1) ** 0.5
        return Image.fromarray((out * 255).astype(np.uint8), 'RGBA')
    return f

def skin_mul(mul):
    def f(im):
        from PIL import Image
        a = np.asarray(im).astype(np.float32); a[..., :3] = np.clip(a[..., :3] * np.array(mul, dtype=np.float32), 0, 255)
        return Image.fromarray(a.astype(np.uint8), 'RGBA')
    return f

def material(name, tex=None, colour=(0.8, 0.8, 0.8), rough=0.6, metal=0.0, alpha=False, sss=0.0, normal=None, spec=0.5, alpha_val=1.0, coat=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; b = nt.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*colour, 1); b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal; b.inputs['Specular IOR Level'].default_value = spec
    b.inputs['Alpha'].default_value = alpha_val; b.inputs['Coat Weight'].default_value = coat
    if tex:
        t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(tex)
        nt.links.new(t.outputs['Color'], b.inputs['Base Color'])
        if alpha: nt.links.new(t.outputs['Alpha'], b.inputs['Alpha'])
    if normal:
        t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(normal); t.image.colorspace_settings.name = 'Non-Color'
        n = nt.nodes.new('ShaderNodeNormalMap'); n.inputs['Strength'].default_value = 1.0
        nt.links.new(t.outputs['Color'], n.inputs['Color']); nt.links.new(n.outputs['Normal'], b.inputs['Normal'])
    if sss and 'render' in FLAGS:
        b.inputs['Subsurface Weight'].default_value = sss; b.inputs['Subsurface Radius'].default_value = (1.0, 0.35, 0.2)
        b.inputs['Subsurface Scale'].default_value = 0.004
    if alpha or alpha_val < 1:
        m.surface_render_method = 'DITHERED' if alpha else 'BLENDED'
    m.use_backface_culling = False
    return m

def mesh_object(name, verts, faces, vt, fuv, mat):
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(p) for p in conv(verts)], [], faces)
    if len(vt):
        uv = me.uv_layers.new(name='UVMap')
        flat = [i for f in fuv for i in f]
        co = np.zeros((len(flat), 2)); ok = np.array(flat) >= 0
        co[ok] = vt[np.array(flat)[ok]]
        uv.data.foreach_set('uv', co.ravel())
    me.materials.append(mat)
    for p in me.polygons: p.use_smooth = True
    me.update()
    ob = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(ob)
    return ob

objects = {}
src_index = {}   # object name -> for each vertex, (3 body refs, 3 weights) used for skin weights
deleted = set(); covered = set()
normal_maps = {}

def add_asset(kind, key, spec):
    path = spec['path']
    c = mhlib.load_mhclo(A + path); o = mhlib.load_obj(c.obj)
    v = mhlib.fit_mhclo(c, hv)
    if spec.get('offset'): v = v + np.array(spec['offset'])
    if spec.get('inflate'):
        ctr = v.mean(0); v = ctr + (v - ctr) * np.array(spec['inflate'])
    if spec.get('shrink'):
        # glasses: make the front smaller about its centre; the arms keep reaching the ears
        k = spec['shrink']; zf = v[:, 2].max(); F = 0.35; front = v[v[:, 2] > zf - F]
        cx, cy = front[:, 0].mean(), front[:, 1].mean()
        t = np.clip((zf - v[:, 2] - F) / max(zf - v[:, 2].min() - F, 1e-6), 0, 1)
        fx = k + (1 - k) * t; v = v.copy()
        v[:, 0] = cx + (v[:, 0] - cx) * fx; v[:, 1] = cy + (v[:, 1] - cy) * (k + (1 - k) * t * 0.5)
        # the rims are modelled deep (a short tube); thin them so no gold wall shows inside the lens from below
        d = zf - v[:, 2]; D0 = 0.1; thin = 0.35
        v[:, 2] = zf - np.where(d < D0, d * thin, np.where(d < F, D0 * thin + (d - D0) * (F - D0 * thin) / (F - D0), d))
    mm = mhlib.load_mhmat(spec.get('mhmat') and A + spec['mhmat'] or c.material) if (spec.get('mhmat') or c.material) else {}
    tex = mm.get('diffuseTexture'); alpha = kind in ('hair', 'eyebrows', 'eyelashes', 'eyes') or spec.get('alpha', False)
    if (tex and not os.path.exists(tex)) or spec.get('flat_only'): tex = None
    if tex:
        fn = recolour(spec['colour'], spec.get('keep_bright'), spec.get('gain', 1.0), spec.get('alpha_gain')) if spec.get('colour') else None
        if spec.get('mul'): fn = skin_mul(spec['mul'])
        if spec.get('strands'): fn = strands_tex(spec['strands'])
        if spec.get('frame'): fn = glasses_tex(spec['frame'], spec.get('lens', 0.08), spec.get('lens_rgb', (200, 215, 225)))
        tex = tinted(tex, key, fn, None if spec.get('strands') else spec.get('size', 1024))
    nrm = mm.get('normalmapTexture')
    if nrm and os.path.exists(nrm) and kind == 'clothes' and 'objnorm' not in nrm and not spec.get('flat_only'): nrm = tinted(nrm, key + '_n', None, spec.get('size', 1024))
    else: nrm = None
    mat = material(key, tex, colour=spec.get('flat', (0.8, 0.8, 0.8)), rough=spec.get('rough', 0.7), metal=spec.get('metal', 0.0),
                   alpha=alpha and bool(tex), normal=nrm, spec=spec.get('spec', 0.5), coat=spec.get('coat', 0.0), alpha_val=spec.get('opacity', 1.0))
    ob = mesh_object(key, v, o.faces, o.vt, o.fuv, mat)
    if kind == 'hair':
        md = ob.modifiers.new('sub', 'SUBSURF'); md.levels = 1; md.render_levels = 2
    objects[key] = ob; src_index[key] = (c.refs, c.wts)
    if spec.get('hide_body', kind == 'clothes'):
        deleted.update(c.delete); covered.update(int(i) for i in c.refs.ravel())
    return ob

for key, spec in C['assets'].items():
    add_asset(spec['kind'], key, spec)

RIGID = {k: s['bone'] for k, s in C['assets'].items() if s.get('bone')}
if C.get('bun'):
    bn = C['bun']; hb = conv(hv[:13380]); head = hb[hb[:, 2] > hb[:, 2].max() - 0.2]
    top = np.array([head[:, 0].mean(), head[:, 1].mean(), hb[:, 2].max()])
    bpy.ops.mesh.primitive_uv_sphere_add(segments=20, ring_count=12, radius=bn.get('r', 0.045), location=tuple(top + np.array(bn['pos'])))
    ob = bpy.context.active_object; ob.name = 'hairbun'; ob.scale = bn.get('scale', (1, 1, 0.85));     bpy.ops.object.transform_apply(location=True, rotation=True, scale=True); bpy.ops.object.shade_smooth()
    from PIL import Image
    bt = os.path.join(TEX, 'hairbun.png'); strands_tex(C['assets'][bn.get('like', 'hair')].get('strands') or C['assets'][bn.get('like', 'hair')]['colour'], size=512)(Image.new('RGBA', (64, 64), (255, 255, 255, 255))).save(bt)
    ob.data.materials.append(material('hairbun', bt, rough=0.55, spec=0.25))
    objects['hairbun'] = ob; n = len(ob.data.vertices)
    src_index['hairbun'] = (np.zeros((n, 3), dtype=np.int64), np.tile([1.0, 0, 0], (n, 1))); RIGID['hairbun'] = 'head'
    bpy.context.view_layer.objects.active = None

# body (only what is not hidden under clothes)
skin = mhlib.load_mhmat(A + C['skin'])
skin_tex = tinted(skin['diffuseTexture'], 'skin', skin_mul(C.get('skin_mul', (1, 1, 1))), 2048)
if C.get('scalp'):
    from PIL import Image, ImageDraw, ImageFilter
    J = mhlib.joint_positions(base, hv)
    eye = J['joint-l-eye']; top = hv[:13380, 1].max(); headc = J['joint-head-2'] if 'joint-head-2' in J else J['joint-head']
    line = eye[1] + 0.52 * (top - eye[1])
    def is_scalp(p):
        front = p[2] - headc[2]
        return p[1] > line - min(0.0, front) * 1.3 - (0.0 if front > 0 else 0.25) and p[1] > eye[1] - 0.9
    im = Image.open(skin_tex).convert('RGB'); S = im.size[0]
    mask = Image.new('L', im.size, 0); dr = ImageDraw.Draw(mask)
    for i in mhlib.body_faces(base):
        f = base.faces[i]
        if all(is_scalp(hv[v]) for v in f):
            dr.polygon([(base.vt[t][0] * S, (1 - base.vt[t][1]) * S) for t in base.fuv[i]], fill=255)
    mask = mask.filter(ImageFilter.GaussianBlur(S / 180))
    im = Image.composite(Image.new('RGB', im.size, tuple(int(c * 255) for c in C['scalp'])), im, mask); im.save(skin_tex)
_W = json.load(open(D + 'rigs/standard/weights.game_engine.json'))['weights']
hand = set()
for bn_, lst in _W.items():
    if any(k in bn_ for k in ('hand', 'thumb', 'index', 'middle', 'ring', 'pinky')): hand.update(int(v) for v, w in lst if w > 0.25)
neck_y = (mhlib.rig_bones(D + 'rigs/standard/rig.game_engine.json', base, hv)['neck_01']['head'])[1] + C.get('neckline', 0.0)
def under_clothes(f):
    return all(hv[v][1] < neck_y - 1.0 and v not in hand for v in f)
def collar(f):   # skin seen inside an open collar stays, whatever the garment's own hide list says
    return 'collar' in C and any(hv[v][1] > neck_y + C['collar'] for v in f)
keep = [i for i in mhlib.body_faces(base) if collar(base.faces[i]) or (not any(vi in deleted for vi in base.faces[i]) and not all(vi in covered for vi in base.faces[i]) and not (C.get('cover_all') and under_clothes(base.faces[i])))]
used = sorted({vi for i in keep for vi in base.faces[i]}); remap = {v: i for i, v in enumerate(used)}
body = mesh_object('body', hv[used], [[remap[v] for v in base.faces[i]] for i in keep], base.vt, [base.fuv[i] for i in keep],
                   material('skin', skin_tex, rough=0.5, sss=0.12, spec=0.35))
if any(s['kind'] == 'clothes' and s.get('hide_body', True) for s in C['assets'].values()):
    body.data.update()
    for i, v in enumerate(body.data.vertices):   # tuck the skin that is left under clothing just inside it
        o = used[i]
        if hv[o][1] < neck_y + 0.3 and o not in hand: v.co -= v.normal * 0.007
objects['body'] = body
src_index['body'] = (np.array([[v, v, v] for v in used]), np.tile([1.0, 0, 0], (len(used), 1)))

# ---- rig -------------------------------------------------------------
bones = mhlib.rig_bones(D + 'rigs/standard/rig.game_engine.json', base, hv + ground)
W = json.load(open(D + 'rigs/standard/weights.game_engine.json'))['weights']
arm = bpy.data.armatures.new('rig'); rig = bpy.data.objects.new('rig', arm); bpy.context.collection.objects.link(rig)
bpy.context.view_layer.objects.active = rig; bpy.ops.object.mode_set(mode='EDIT')
def c1(p): return Vector(conv((np.array(p) - ground)[None])[0])
for n, b in bones.items():
    eb = arm.edit_bones.new(n); eb.head = c1(b['head']); eb.tail = c1(b['tail']); eb.roll = b['roll'] or 0
for n, b in bones.items():
    if b['parent']: arm.edit_bones[n].parent = arm.edit_bones[b['parent']]
bpy.ops.object.mode_set(mode='OBJECT')
dense = {}
for bn, lst in W.items():
    if lst:
        a = np.zeros(len(base.v)); l = np.array(lst); a[l[:, 0].astype(int)] = l[:, 1]; dense[bn] = a
for key, ob in objects.items():
    refs, wts = src_index[key]
    rigid = RIGID.get(key)
    for bn, a in dense.items():
        w = np.ones(len(refs)) * (1.0 if bn == rigid else 0.0) if rigid else (a[refs] * wts).sum(1)
        nz = np.nonzero(w > 1e-4)[0]
        if not len(nz): continue
        g = ob.vertex_groups.new(name=bn)
        for i in nz: g.add([int(i)], float(w[i]), 'REPLACE')
    md = ob.modifiers.new('rig', 'ARMATURE'); md.object = rig
    ob.parent = rig

# ---- pose: seated at the table, by aiming bones along world directions ----
def aim(name, direction):
    pb = rig.pose.bones[name]; bpy.context.view_layer.update()
    cur = (pb.tail - pb.head).normalized(); q = cur.rotation_difference(Vector(direction).normalized())
    h = pb.head.copy()
    pb.matrix = Matrix.Translation(h) @ q.to_matrix().to_4x4() @ Matrix.Translation(-h) @ pb.matrix
    bpy.context.view_layer.update()
for name, d in C.get('pose', []):
    aim(name, d)
bpy.context.view_layer.update()

rig['head_z'] = (rig.matrix_world @ rig.pose.bones['head'].head).z
print('HEADZ', rig['head_z'])
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, NAME.lower() + '.blend'))
print('BUILT', NAME, {k: len(o.data.vertices) for k, o in objects.items()})
