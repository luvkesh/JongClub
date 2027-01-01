"""The human shape that every figure starts from: MakeHuman's base mesh (hm08) and its shape targets, both CC0.

    python human.py pack BASE.json TARGETS.npz human.npz     once, from the downloads (see README.md)

human.npz is small and stays in the repository, so nothing has to be downloaded to build a figure. Lengths are
decimetres with y up and z forward, as MakeHuman writes them; everything here hands out metres in Blender's axes
(z up, the face towards -y, the figure's own left at +x)."""
import json, os, re, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
WANT = re.compile(r'^(head|eyes|nose|mouth|chin|cheek|ears|neck|eyebrows|forehead)/'
                  r'|^expression/units/(asian|caucasian|african)/'
                  r'|^macrodetails/(asian|caucasian|african)-(female|male)-(young|old)$'
                  r'|^macrodetails/universal-(female|male)-(young|old)-averagemuscle-(average|min|max)weight$')


def pack(base, targets, out):
    j = json.load(open(base))
    v = np.array(j['vertices'], 'f8').reshape(-1, 3); uv = np.array(j['uvs'][0], 'f8').reshape(-1, 2)
    names = [m['DbgName'] for m in j['materials']]
    f = j['faces']; i = 0; quads, tuv, group = [], [], []
    while i < len(f):          # three.js's old model format: a type, four corners, a material, four picture places
        t = f[i]; i += 1
        n = 4 if t & 1 else 3
        q = f[i:i + n]; i += n
        m = f[i] if t & 2 else 0; i += 1 if t & 2 else 0
        w = f[i:i + n] if t & 8 else [0] * n; i += n if t & 8 else 0
        if t & ~11: raise ValueError(t)
        quads.append(q + q[:1] * (4 - n)); tuv.append(w + w[:1] * (4 - n)); group.append(m)
    n = np.load(targets, allow_pickle=False)
    keys = sorted(k[8:-6] for k in n.files if k.endswith('.index') and WANT.match(k[8:-6]))
    at, idx, vec = [0], [], []
    for k in keys:
        a, b = n[f'targets/{k}.index'], n[f'targets/{k}.vector']
        idx.append(a); vec.append(b); at.append(at[-1] + len(a))
    np.savez_compressed(out, v=v.astype('f4'), uv=uv.astype('f4'), quads=np.array(quads, 'u2'), tuv=np.array(tuv, 'u2'), group=np.array(group, 'u1'),
                        names=np.array(names), keys=np.array(keys), at=np.array(at, 'i4'), idx=np.concatenate(idx).astype('u2'), vec=np.concatenate(vec).astype('i2'))
    print(len(v), 'corners', len(quads), 'faces', len(names), 'groups', len(keys), 'targets', os.path.getsize(out) // 1024, 'KB')


class Human:
    """The base mesh with weights of its targets put on."""

    def __init__(self, path=None):
        n = np.load(path or os.path.join(HERE, 'human.npz'), allow_pickle=False)
        self.base = n['v'].astype('f8'); self.uv = n['uv'].astype('f8'); self.quads = n['quads'].astype('i4'); self.tuv = n['tuv'].astype('i4')
        self.group = n['group']; self.names = [str(s) for s in n['names']]
        self._at, self._idx, self._vec = n['at'], n['idx'].astype('i4'), n['vec']
        self._key = {str(k): i for i, k in enumerate(n['keys'])}
        self.targets = list(self._key)

    def delta(self, name):
        i = self._key[name]; a, b = self._at[i], self._at[i + 1]
        return self._idx[a:b], self._vec[a:b] * 1e-3

    def shape(self, weights, on=None):
        v = (self.base if on is None else on).copy()
        for k, w in weights.items():
            if w:
                i, d = self.delta(k); v[i] += d * w
        return v

    def faces(self, *names):
        """The faces of the groups whose name begins with one of these."""
        g = [i for i, n in enumerate(self.names) if n.startswith(names)]
        return np.nonzero(np.isin(self.group, g))[0]

    def corners(self, *names):
        return np.unique(self.quads[self.faces(*names)])

    def joint(self, name, v):
        return v[self.corners('joint-' + name)].mean(0)


def blender(v):
    """Decimetres with y up to metres with z up."""
    v = np.asarray(v, 'f8')
    return np.stack([v[..., 0], -v[..., 2], v[..., 1]], -1) * 0.1


if __name__ == '__main__' and sys.argv[1:2] == ['pack']:
    pack(*sys.argv[2:5])
