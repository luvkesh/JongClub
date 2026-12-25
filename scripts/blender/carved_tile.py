"""A carved tile for the Cycles pictures (tile_render.py): the block and its cuts as real geometry.

The game shades a carved tile from a map of distances to the nearest cut edge (src/render/carvedTiles.ts), and works
out its stone, wood or metal in the same shader. Here the distances (perf/tiles3d/capture.cjs DIR dump-carved SET KINDS)
sink the surface of a finely divided block, so that every stroke has walls that catch the light and a floor that lies in
shade, wires stand proud of its edge, and the shader's own colours, polish and lean are laid on as pictures.
Runs in Blender's own Python: numpy and nothing else.
"""
import json, os
import numpy as np
import bpy

TW, TH, TD = 0.3, 0.4, 0.22
H = np.array([TW / 2, TH / 2, TD / 2])
# How far light goes into each stuff, and what colour it takes on the way: weight, radius by colour, scale.
DEEP = {
    'ivory': (0.32, (1.0, 0.86, 0.7), 0.005), 'bone': (0.32, (1.0, 0.8, 0.58), 0.006), 'jade': (0.6, (0.5, 1.0, 0.62), 0.016),
    'marble': (0.35, (1.0, 0.97, 0.92), 0.008), 'porcelain': (0.2, (1.0, 0.92, 0.84), 0.004), 'pearl': (0.25, (1.0, 0.85, 0.85), 0.005),
    'amethyst': (0.4, (0.7, 0.4, 1.0), 0.012), 'glass': (0.55, (0.6, 0.85, 1.0), 0.02),
}


def picture(path):
    """A grey picture as rows from the top, 0 to 1, exactly as stored."""
    im = bpy.data.images.load(path)
    im.colorspace_settings.name = 'Non-Color'
    w, h = im.size
    a = np.empty(w * h * im.channels, dtype=np.float32)
    im.pixels.foreach_get(a)
    a = a.reshape(h, w, im.channels)[::-1, :, 0].copy()
    bpy.data.images.remove(im)
    return a


def bilinear(a, x, y):
    h, w = a.shape
    x = np.clip(x, 0, w - 1.001)
    y = np.clip(y, 0, h - 1.001)
    x0, y0 = x.astype(int), y.astype(int)
    fx, fy = x - x0, y - y0
    return (a[y0, x0] * (1 - fx) + a[y0, x0 + 1] * fx) * (1 - fy) + (a[y0 + 1, x0] * (1 - fx) + a[y0 + 1, x0 + 1] * fx) * fy


# Each side of the block: which way its picture runs across it (as SIDES in perf/tiles3d/shot.ts turns it to the camera).
SIDES = {
    'front': lambda p: (p[..., 0] / TW, p[..., 1] / TH),
    'back': lambda p: (-p[..., 0] / TW, p[..., 1] / TH),
    'right': lambda p: (-p[..., 2] / TD, p[..., 1] / TH),
    'left': lambda p: (p[..., 2] / TD, p[..., 1] / TH),
    'top': lambda p: (p[..., 0] / TW, -p[..., 2] / TD),
    'bottom': lambda p: (p[..., 0] / TW, p[..., 2] / TD),
}


class CarvedSet:
    def __init__(self, folder):
        self.dir = folder
        self.m = json.load(open(os.path.join(folder, 'carved.json')))
        look = self.m['look']
        self.face = (look.get('face') or {}).get('stuff', 'ivory')
        self.behind = (look.get('backCut') or {}).get('stuff', 'lacquer')
        self.mats = {}

    def material(self, tile, side):
        """The side of a tile as the shader has it: colour, roughness, metal and coat, and how far it leans."""
        key = f'{tile}-{side}'
        if key in self.mats:
            return self.mats[key]
        m = bpy.data.materials.new(key)
        m.use_nodes = True
        nt = m.node_tree
        b = nt.nodes['Principled BSDF']

        def tex(name, colour):
            im = bpy.data.images.load(os.path.join(self.dir, f'{key}-{name}.png'), check_existing=True)
            im.colorspace_settings.name = 'sRGB' if colour else 'Non-Color'
            t = nt.nodes.new('ShaderNodeTexImage')
            t.image = im
            t.interpolation = 'Cubic'
            t.extension = 'EXTEND'
            return t.outputs['Color']

        nt.links.new(tex('c', True), b.inputs['Base Color'])
        sep = nt.nodes.new('ShaderNodeSeparateColor')
        nt.links.new(tex('s', False), sep.inputs['Color'])
        nt.links.new(sep.outputs['Red'], b.inputs['Roughness'])
        nt.links.new(sep.outputs['Green'], b.inputs['Metallic'])
        nt.links.new(sep.outputs['Blue'], b.inputs['Coat Weight'])
        b.inputs['Coat Roughness'].default_value = 0.05
        # Light goes into the block, but not into metal or paint.
        deep = DEEP.get(self.behind if side == 'back' else self.face)
        if deep:
            inv = nt.nodes.new('ShaderNodeMath')
            inv.operation = 'MULTIPLY_ADD'
            nt.links.new(sep.outputs['Green'], inv.inputs[0])
            inv.inputs[1].default_value = -deep[0]
            inv.inputs[2].default_value = deep[0]
            nt.links.new(inv.outputs['Value'], b.inputs['Subsurface Weight'])
            b.inputs['Subsurface Radius'].default_value = deep[1]
            b.inputs['Subsurface Scale'].default_value = deep[2]
        # The lean is told in the tile's own space.
        scale = nt.nodes.new('ShaderNodeVectorMath')
        scale.operation = 'MULTIPLY_ADD'
        nt.links.new(tex('n', False), scale.inputs[0])
        scale.inputs[1].default_value = (2, 2, 2)
        scale.inputs[2].default_value = (-256 / 255,) * 3
        turn = nt.nodes.new('ShaderNodeVectorTransform')
        turn.vector_type = 'VECTOR'
        turn.convert_from, turn.convert_to = 'OBJECT', 'WORLD'
        nt.links.new(scale.outputs['Vector'], turn.inputs['Vector'])
        geo = nt.nodes.new('ShaderNodeNewGeometry')
        add = nt.nodes.new('ShaderNodeVectorMath')
        nt.links.new(geo.outputs['Normal'], add.inputs[0])
        nt.links.new(turn.outputs['Vector'], add.inputs[1])
        unit = nt.nodes.new('ShaderNodeVectorMath')
        unit.operation = 'NORMALIZE'
        nt.links.new(add.outputs['Vector'], unit.inputs[0])
        # Hand polishing: a ripple too faint to see but in a highlight.
        n = nt.nodes.new('ShaderNodeTexNoise')
        n.inputs['Scale'].default_value = 60
        n.inputs['Detail'].default_value = 3
        bp = nt.nodes.new('ShaderNodeBump')
        bp.inputs['Strength'].default_value = 0.03
        bp.inputs['Distance'].default_value = 0.002
        nt.links.new(n.outputs['Fac'], bp.inputs['Height'])
        nt.links.new(unit.outputs['Vector'], bp.inputs['Normal'])
        nt.links.new(unit.outputs['Vector'], b.inputs['Normal'])
        nt.links.new(bp.outputs['Normal'], b.inputs['Coat Normal'])
        self.mats[key] = m
        return m

    def patch(self, q, side, cut=None):
        """One sheet of the surface. `q` (rows, columns, 3) lies on the box round the tile and is drawn in to the rounded
        block; `cut` names the map of distances cut into it."""
        r = self.m['r']
        c = np.clip(q, -(H - r), H - r)
        n = q - c
        n /= np.linalg.norm(n, axis=-1, keepdims=True)
        p = c + n * r
        u, v = SIDES[side](p)
        uv = np.stack([u + 0.5, v + 0.5], -1)
        if cut is not None:
            look, back = self.m['look'], side == 'back'
            d_ = picture(os.path.join(self.dir, f'cut-{cut}.png')) * self.m['span'] + self.m['min']
            # A set's own back is drawn as it is seen, from behind.
            hand = -1 if back and look.get('id') != 'classic-ivory' else 1
            x, y = p[..., 0] * hand / self.m['w'] + 0.5, 0.5 - p[..., 1] / self.m['h']
            on = (x > 0) & (x < 1) & (y > 0) & (y < 1)
            ch, cw = d_.shape
            d = np.where(on, bilinear(d_, x * cw - 0.5, y * ch - 0.5), self.m['min'])
            g, texel = self.m['groove'], self.m['w'] / cw
            dig = (-1 if look.get('raised') else 1) if back else 0 if look.get('lay') in ('inlay', 'glaze') else 1
            sink = g * (1 - np.exp(-np.maximum(d, 0) / (g * 0.62))) * dig
            if look.get('wire') and not back:
                # A wire stands along the edge of every cut.
                sink = sink - 1.1 * np.sqrt(np.maximum(0, 1 - (d / 1.3) ** 2))
            p = p - n * (sink * texel)[..., None]
        return p, uv

    def tile(self, kind):
        """kind: the face to carve in the front; b0, b1, ... for a tile that shows its back and that part of its picture."""
        fine = lambda half, n: np.linspace(-half, half, n)
        who = str(kind)
        behind = who[0] == 'b'
        sheets = []
        add = lambda q, flip, side, cut=None: sheets.append((*self.patch(q, side, cut), flip, side))
        X, Y = np.meshgrid(fine(TW / 2, 620), fine(TH / 2, 826))
        if behind:
            add(np.stack([X, Y, np.full_like(X, -TD / 2)], -1), True, 'back', who)
        else:
            add(np.stack([X, Y, np.full_like(X, TD / 2)], -1), False, 'front', who)
        zs = fine(TD / 2, 48)
        Z, X = np.meshgrid(zs, fine(TW / 2, 120), indexing='ij')
        add(np.stack([X, np.full_like(X, -TH / 2), Z], -1), False, 'bottom')
        add(np.stack([X, np.full_like(X, TH / 2), Z], -1), True, 'top')
        Z, Y = np.meshgrid(zs, fine(TH / 2, 160), indexing='ij')
        add(np.stack([np.full_like(Y, TW / 2), Y, Z], -1), False, 'right')
        add(np.stack([np.full_like(Y, -TW / 2), Y, Z], -1), True, 'left')
        co, uvs, quads, slot, at = [], [], [], [], 0
        me = bpy.data.meshes.new('carved')
        for i, (p, uv, flip, side) in enumerate(sheets):
            h, w = p.shape[:2]
            ix = np.arange(w * h).reshape(h, w) + at
            q = np.stack([ix[:-1, :-1], ix[:-1, 1:], ix[1:, 1:], ix[1:, :-1]], -1).reshape(-1, 4)
            quads.append(q[:, ::-1] if flip else q)
            slot.append(np.full(len(q), i, dtype=np.int32))
            co.append(p.reshape(-1, 3))
            uvs.append(uv.reshape(-1, 2))
            me.materials.append(self.material(who, side))
            at += w * h
        co, uvs, q, slot = np.concatenate(co), np.concatenate(uvs), np.concatenate(quads), np.concatenate(slot)
        me.vertices.add(len(co))
        me.vertices.foreach_set('co', co.astype(np.float32).ravel())
        me.loops.add(len(q) * 4)
        me.loops.foreach_set('vertex_index', q.astype(np.int32).ravel())
        me.polygons.add(len(q))
        me.polygons.foreach_set('loop_start', np.arange(0, len(q) * 4, 4, dtype=np.int32))
        me.polygons.foreach_set('use_smooth', np.ones(len(q), dtype=bool))
        me.polygons.foreach_set('material_index', slot)
        me.update(calc_edges=True)
        me.uv_layers.new(name='UV').data.foreach_set('uv', uvs[q.ravel()].astype(np.float32).ravel())
        ob = bpy.data.objects.new('tile', me)
        bpy.context.scene.collection.objects.link(ob)
        return ob
