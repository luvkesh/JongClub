"""Reads MakeHuman (CC0) data files with plain numpy: base mesh, shape targets,
fitted assets (.mhclo), materials (.mhmat) and the game rig. No MakeHuman code runs."""
import gzip, json, os, re
import numpy as np

class Obj:
    pass

def load_obj(path):
    v, vt, faces, fuv, fgrp, groups = [], [], [], [], [], []
    g = -1
    with open(path, encoding='utf-8', errors='replace') as f:
        for line in f:
            if line.startswith('v '):
                p = line.split(); v.append((float(p[1]), float(p[2]), float(p[3])))
            elif line.startswith('vt '):
                p = line.split(); vt.append((float(p[1]), float(p[2])))
            elif line.startswith('g '):
                name = line.split()[1]
                if name in groups: g = groups.index(name)
                else: groups.append(name); g = len(groups) - 1
            elif line.startswith('f '):
                vi, ti = [], []
                for c in line.split()[1:]:
                    s = c.split('/')
                    vi.append(int(s[0]) - 1)
                    ti.append(int(s[1]) - 1 if len(s) > 1 and s[1] else -1)
                faces.append(vi); fuv.append(ti); fgrp.append(g)
    o = Obj()
    o.v = np.array(v, dtype=np.float64); o.vt = np.array(vt, dtype=np.float64) if vt else np.zeros((0, 2))
    o.faces, o.fuv, o.fgrp, o.groups = faces, fuv, np.array(fgrp), groups
    return o

def load_target(path):
    idx, d = [], []
    with gzip.open(path, 'rt') if path.endswith('.gz') else open(path) as f:
        for line in f:
            if not line.strip() or line[0] == '#': continue
            p = line.split()
            idx.append(int(p[0])); d.append((float(p[1]), float(p[2]), float(p[3])))
    return np.array(idx, dtype=np.int64), np.array(d, dtype=np.float64).reshape(-1, 3)

def apply_targets(base_v, root, weights):
    """weights: {relative target name without .target.gz: weight}"""
    v = base_v.copy()
    for name, w in weights.items():
        if not w: continue
        p = os.path.join(root, name + '.target.gz')
        if not os.path.exists(p):
            print('MISSING TARGET', name); continue
        i, d = load_target(p)
        v[i] += d * w
    return v

def load_mhmat(path):
    m = {'dir': os.path.dirname(path)}
    with open(path, encoding='utf-8', errors='replace') as f:
        for line in f:
            p = line.split()
            if len(p) < 2 or p[0].startswith('#') or p[0].startswith('//'): continue
            m[p[0]] = p[1] if len(p) == 2 else p[1:]
    for k in list(m):
        if k.endswith('Texture') and isinstance(m[k], str):
            m[k] = os.path.join(m['dir'], m[k])
    return m

def load_mhclo(path):
    folder = os.path.dirname(path)
    c = Obj(); c.scale = [None] * 3; c.shear = [None] * 3; c.delete = []; c.material = None; c.obj = None; c.z_depth = 50
    refs, wts, offs = [], [], []
    mode = None
    with open(path, encoding='utf-8', errors='replace') as f:
        for line in f:
            p = line.split()
            if not p or p[0].startswith('#'): continue
            k = p[0]
            if k == 'verts': mode = 'verts'; continue
            if k == 'weights': mode = 'weights'; continue
            if k == 'delete_verts': mode = 'del'; continue
            if k in ('x_scale', 'y_scale', 'z_scale'):
                c.scale['xyz'.index(k[0])] = (int(p[1]), int(p[2]), float(p[3])); continue
            if k in ('shear_x', 'shear_y', 'shear_z'):
                c.shear['xyz'.index(k[-1])] = (int(p[1]), int(p[2]), float(p[3]), float(p[4])); continue
            if k == 'obj_file': c.obj = os.path.join(folder, p[1]); continue
            if k == 'material': c.material = os.path.join(folder, p[1]); continue
            if k == 'z_depth': c.z_depth = int(p[1]); continue
            if re.match(r'^[a-zA-Z_]', k): 
                if mode != 'verts' or not re.match(r'^-?\d', k): mode = None if mode != 'del' else mode
                if mode is None: continue
            if mode == 'verts':
                if len(p) == 1:
                    refs.append((int(p[0]),) * 3); wts.append((1.0, 0, 0)); offs.append((0, 0, 0))
                else:
                    refs.append((int(p[0]), int(p[1]), int(p[2]))); wts.append((float(p[3]), float(p[4]), float(p[5])))
                    offs.append((float(p[6]), float(p[7]), float(p[8])) if len(p) >= 9 else (0, 0, 0))
            elif mode == 'del':
                i = 0
                while i < len(p):
                    if i + 2 < len(p) and p[i + 1] == '-':
                        c.delete.extend(range(int(p[i]), int(p[i + 2]) + 1)); i += 3
                    else:
                        c.delete.append(int(p[i])); i += 1
    c.refs = np.array(refs, dtype=np.int64); c.wts = np.array(wts); c.offs = np.array(offs)
    return c

def fit_mhclo(c, hv):
    m = np.ones(3)
    for n in range(3):
        if c.scale[n]:
            a, b, den = c.scale[n]; m[n] = abs(hv[a][n] - hv[b][n]) / den
        elif c.shear[n]:
            a, b, s0, s1 = c.shear[n]; m[n] = (hv[b][n] - hv[a][n]) / (s1 - s0)
    r, w = c.refs, c.wts
    return hv[r[:, 0]] * w[:, 0:1] + hv[r[:, 1]] * w[:, 1:2] + hv[r[:, 2]] * w[:, 2:3] + c.offs * m

def joint_positions(base, v):
    out = {}
    for gi, name in enumerate(base.groups):
        if name.startswith('joint-'):
            idx = sorted({i for f, g in zip(base.faces, base.fgrp) if g == gi for i in f})
            out[name] = v[idx].mean(axis=0)
    return out

def rig_bones(rig_json, base, v):
    rig = json.load(open(rig_json)); J = joint_positions(base, v)
    def pos(e):
        s = e.get('strategy')
        if s == 'CUBE': return J[e['cube_name']]
        if s == 'MEAN': return v[e['vertex_indices']].mean(axis=0)
        if s == 'VERTEX': return v[e['vertex_index']]
        return None
    bones = {}
    for name, b in rig.items():
        bones[name] = dict(head=pos(b['head']), tail=pos(b['tail']), parent=b.get('parent') or None, roll=b.get('roll', 0),
                           head_def=b['head'].get('default_position'), tail_def=b['tail'].get('default_position'))
    return bones

def body_faces(base):
    keep = [i for i, g in enumerate(base.fgrp) if not (base.groups[g].startswith('helper') or base.groups[g].startswith('joint'))]
    return keep
