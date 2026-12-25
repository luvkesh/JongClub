"""A carved tile for the Cycles pictures (tile_render.py): the block and its cuts as real geometry.

The game shades a carved tile from a map of distances to the nearest cut edge (src/render/carvedTiles.ts). Here the
same maps (perf/tiles3d/capture.cjs DIR dump-carved SET KINDS) sink the surface of a finely divided block, so that
every stroke has walls that catch the light and a floor that lies in shade, with the paint down in the groove.
"""
import json, os
import numpy as np
import bpy
from PIL import Image
import tile_model as tm

TW, TH, TD = tm.TW, tm.TH, tm.TD
H = np.array([TW / 2, TH / 2, TD / 2])


def linear(h):
    h = h.lstrip('#')
    c = np.array([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)])
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


def bilinear(a, x, y):
    h, w = a.shape
    x = np.clip(x, 0, w - 1.001)
    y = np.clip(y, 0, h - 1.001)
    x0, y0 = x.astype(int), y.astype(int)
    fx, fy = x - x0, y - y0
    return (a[y0, x0] * (1 - fx) + a[y0, x0 + 1] * fx) * (1 - fy) + (a[y0 + 1, x0] * (1 - fx) + a[y0 + 1, x0 + 1] * fx) * fy


class CarvedSet:
    def __init__(self, folder):
        self.dir = folder
        self.m = json.load(open(os.path.join(folder, 'carved.json')))
        self.mat = self.material()

    def maps(self, name):
        cut = np.asarray(Image.open(os.path.join(self.dir, f'cut-{name}.png')).convert('L'), dtype=np.float32) / 255
        ink = np.asarray(Image.open(os.path.join(self.dir, f'ink-{name}.png')).convert('L'))
        return cut * self.m['span'] + self.m['min'], np.round(ink / 64).astype(int)

    def material(self):
        m = bpy.data.materials.new('carved')
        m.use_nodes = True
        nt = m.node_tree
        b = nt.nodes['Principled BSDF']
        col = nt.nodes.new('ShaderNodeAttribute')
        col.attribute_name = 'Col'
        nt.links.new(col.outputs['Color'], b.inputs['Base Color'])
        surf = nt.nodes.new('ShaderNodeAttribute')
        surf.attribute_name = 'Surf'
        sep = nt.nodes.new('ShaderNodeSeparateColor')
        nt.links.new(surf.outputs['Color'], sep.inputs['Color'])
        nt.links.new(sep.outputs['Red'], b.inputs['Roughness'])
        nt.links.new(sep.outputs['Green'], b.inputs['Metallic'])
        nt.links.new(sep.outputs['Blue'], b.inputs['Coat Weight'])
        nt.links.new(surf.outputs['Alpha'], b.inputs['Subsurface Weight'])
        b.inputs['Coat Roughness'].default_value = 0.05
        b.inputs['Subsurface Radius'].default_value = (1.0, 0.86, 0.7)
        b.inputs['Subsurface Scale'].default_value = 0.005
        # Hand polishing: a ripple too faint to see but in a highlight.
        n = nt.nodes.new('ShaderNodeTexNoise')
        n.inputs['Scale'].default_value = 60
        n.inputs['Detail'].default_value = 3
        bp = nt.nodes.new('ShaderNodeBump')
        bp.inputs['Strength'].default_value = 0.03
        bp.inputs['Distance'].default_value = 0.002
        nt.links.new(n.outputs['Fac'], bp.inputs['Height'])
        nt.links.new(bp.outputs['Normal'], b.inputs['Coat Normal'])
        return m

    def patch(self, q, zone, face=None):
        """One sheet of the surface. `q` (rows, columns, 3) lies on the box round the tile and is drawn in to the rounded
        block; `zone` is body, seam or back; `face` names the maps cut into it."""
        r = self.m['r']
        c = np.clip(q, -(H - r), H - r)
        n = q - c
        n /= np.linalg.norm(n, axis=-1, keepdims=True)
        p = c + n * r
        look = self.m['look']
        base = {'body': look['body'], 'seam': look['seam'], 'back': look['back']}[zone]
        shape = q.shape[:2]
        col = np.ones((*shape, 4), dtype=np.float32)
        col[..., :3] = linear(base)
        surf = np.zeros((*shape, 4), dtype=np.float32)
        surf[...] = {'body': (0.3, 0, 0.8, 0.3), 'seam': (0.24, 1, 0.2, 0), 'back': (0.26, 0, 0.7, 0)}[zone]
        if face is not None:
            d_, ink_ = self.maps(face)
            u, v = p[..., 0] / self.m['w'] + 0.5, 0.5 - p[..., 1] / self.m['h']
            on = (u > 0) & (u < 1) & (v > 0) & (v < 1)
            ch, cw = d_.shape
            d = np.where(on, bilinear(d_, u * cw - 0.5, v * ch - 0.5), self.m['min'])
            ih, iw = ink_.shape
            ids = ink_[np.clip((v * ih).astype(int), 0, ih - 1), np.clip((u * iw).astype(int), 0, iw - 1)]
            g = self.m['groove']
            deep = g * (1 - np.exp(-np.maximum(d, 0) / (g * 0.62))) * self.m['w'] / cw
            p = p - n * deep[..., None]
            cover = np.clip(d / 0.9 + 0.5, 0, 1)[..., None]
            if zone == 'body':
                paint = np.stack([linear(c_) for c_ in look['inks']])[ids]
                sheen = np.array([0.42, 0, 0.25, 0], dtype=np.float32)
                sheen = np.broadcast_to(sheen, surf.shape)
            else:
                # Gold laid into the lotus and the border; the trellis between is only cut.
                gold = (ids == 1)[..., None]
                paint = np.where(gold, linear(look['seam']), linear(look['back']) * 0.5)
                sheen = np.where(gold, np.array([0.24, 1, 0.1, 0]), np.array([0.3, 0, 0.5, 0]))
            col[..., :3] = col[..., :3] * (1 - cover) + paint * cover
            surf = surf * (1 - cover) + sheen * cover
        return p, col, surf

    def tile(self, kind, back=False):
        """kind: a face to carve in the front, or None; back: carve the back too."""
        r = self.m['r']
        s0, s1 = self.m['seam']
        fine = lambda half, n: np.linspace(-half, half, n)
        nx, ny = (620, 826) if kind is not None else (90, 120)
        mx, my = (620, 826) if back else (90, 120)
        sheets = []

        add = lambda q, flip, zone, face=None: sheets.append((*self.patch(q, zone, face), flip))
        X, Y = np.meshgrid(fine(TW / 2, nx), fine(TH / 2, ny))
        add(np.stack([X, Y, np.full_like(X, TD / 2)], -1), False, 'body', None if kind is None else str(kind))
        X, Y = np.meshgrid(fine(TW / 2, mx), fine(TH / 2, my))
        add(np.stack([X, Y, np.full_like(X, -TD / 2)], -1), True, 'back', 'back' if back else None)
        round_ = lambda a, b: np.linspace(a, b, 16)
        zones = (('body', np.concatenate([[s1], round_(TD / 2 - r, TD / 2)])), ('seam', np.linspace(s0, s1, 3)), ('back', np.concatenate([round_(-TD / 2, -TD / 2 + r), [s0]])))
        for zone, zs in zones:
            Z, X = np.meshgrid(zs, fine(TW / 2, 240), indexing='ij')
            add(np.stack([X, np.full_like(X, -TH / 2), Z], -1), False, zone)
            add(np.stack([X, np.full_like(X, TH / 2), Z], -1), True, zone)
            Z, Y = np.meshgrid(zs, fine(TH / 2, 320), indexing='ij')
            add(np.stack([np.full_like(Y, TW / 2), Y, Z], -1), False, zone)
            add(np.stack([np.full_like(Y, -TW / 2), Y, Z], -1), True, zone)
        co, col, surf, quads, at = [], [], [], [], 0
        for p, c, s, flip in sheets:
            h, w = p.shape[:2]
            ix = np.arange(w * h).reshape(h, w) + at
            q = np.stack([ix[:-1, :-1], ix[:-1, 1:], ix[1:, 1:], ix[1:, :-1]], -1).reshape(-1, 4)
            quads.append(q[:, ::-1] if flip else q)
            co.append(p.reshape(-1, 3))
            col.append(c.reshape(-1, 4))
            surf.append(s.reshape(-1, 4))
            at += w * h
        co, col, surf, q = np.concatenate(co), np.concatenate(col), np.concatenate(surf), np.concatenate(quads)
        me = bpy.data.meshes.new('carved')
        me.vertices.add(len(co))
        me.vertices.foreach_set('co', co.astype(np.float32).ravel())
        me.loops.add(len(q) * 4)
        me.loops.foreach_set('vertex_index', q.astype(np.int32).ravel())
        me.polygons.add(len(q))
        me.polygons.foreach_set('loop_start', np.arange(0, len(q) * 4, 4, dtype=np.int32))
        me.polygons.foreach_set('use_smooth', np.ones(len(q), dtype=bool))
        me.update(calc_edges=True)
        for name, data in (('Col', col), ('Surf', surf)):
            a = me.attributes.new(name, 'FLOAT_COLOR', 'POINT')
            a.data.foreach_set('color', data.astype(np.float32).ravel())
        me.materials.append(self.mat)
        ob = bpy.data.objects.new('tile', me)
        bpy.context.scene.collection.objects.link(ob)
        return ob
