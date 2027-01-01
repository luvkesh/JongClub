"""The body under the clothes: a skeleton put through the base mesh's own joint marks, and how much each bone moves each
corner (worked out by Blender from the shape alone).   python body.py make skeleton.npz   once; then Body() reads it."""
import os, sys

import bpy                                                                  # mathutils comes with it
import numpy as np
from mathutils import Matrix, Vector

import human

HERE = os.path.dirname(os.path.abspath(__file__))
FINGERS = [f'finger-{f}-{k}' for f in range(1, 6) for k in range(1, 4)]
# name: (from joint, to joint, parent)
MIDDLE = dict(hips=('pelvis', 'spine-4', None), waist=('spine-4', 'spine-3', 'hips'), ribs=('spine-3', 'spine-2', 'waist'), chest=('spine-2', 'spine-1', 'ribs'),
              top=('spine-1', 'neck', 'chest'), neck=('neck', 'head', 'top'), head=('head', 'head-2', 'neck'))
SIDE = dict(collar=('clavicle', 'shoulder', 'top'), upper=('shoulder', 'elbow', 'collar'), lower=('elbow', 'hand', 'upper'), palm=('hand', 'finger-3-1', 'lower'),
            thigh=('upper-leg', 'knee', 'hips'), calf=('knee', 'ankle', 'thigh'),
            **{n: (n, n[:-1] + str(int(n[-1]) + 1), 'palm' if n[-1] == '1' else n[:-1] + str(int(n[-1]) - 1)) for n in FINGERS})


def bones():
    out = {}
    for n, (a, b, p) in MIDDLE.items(): out[n] = (a, b, p)
    for s in 'lr':
        for n, (a, b, p) in SIDE.items(): out[f'{n}.{s}'] = (f'{s}-{a}', f'{s}-{b}', p if p in MIDDLE or p is None else f'{p}.{s}')
    return out


BONES = bones()


def make(out):
    """Blender's heat method on the plain mesh; the four strongest bones of each corner are kept."""
    import bpy
    H = human.Human(); v = human.blender(H.base); J = lambda n: Vector(human.blender(H.joint(n, H.base)))
    q = H.quads[H.faces('body')]; used = np.unique(q); at = np.full(len(v), -1); at[used] = np.arange(len(used))
    bpy.ops.wm.read_factory_settings(use_empty=True)
    me = bpy.data.meshes.new('b'); me.from_pydata([tuple(p) for p in v[used]], [], [tuple(int(i) for i in f) for f in at[q]]); me.update()
    ob = bpy.data.objects.new('b', me); bpy.context.collection.objects.link(ob)
    arm = bpy.data.armatures.new('a'); rig = bpy.data.objects.new('a', arm); bpy.context.collection.objects.link(rig)
    bpy.context.view_layer.objects.active = rig; bpy.ops.object.mode_set(mode='EDIT')
    for n, (a, b, p) in BONES.items():
        e = arm.edit_bones.new(n); e.head, e.tail = J(a), J(b)
        if p: e.parent = arm.edit_bones[p]
    bpy.ops.object.mode_set(mode='OBJECT')
    ob.select_set(True); rig.select_set(True); bpy.context.view_layer.objects.active = rig
    print(bpy.ops.object.parent_set(type='ARMATURE_AUTO'))
    names = list(BONES); W = np.zeros((len(v), len(names)), 'f4')
    col = {ob.vertex_groups[n].index: k for k, n in enumerate(names) if n in ob.vertex_groups}
    for i, x in enumerate(me.vertices):
        for g in x.groups: W[used[i], col[g.group]] = g.weight
    none = [int(i) for i in used if W[i].sum() < 1e-3]; print('corners without a bone', len(none))
    # what is inside the head (mouth, eye sockets) goes with it
    k = names.index('head')
    for i in none: W[i, k] = 1
    top = np.argsort(-W, 1)[:, :4]; w = np.take_along_axis(W, top, 1); w /= np.maximum(w.sum(1, keepdims=True), 1e-6)
    np.savez_compressed(out, bone=top.astype('u1'), weight=(w * 65535 + 0.5).astype('u2'), used=used.astype('u2'))
    print(os.path.getsize(out) // 1024, 'KB')


class Body:
    """A shape with its skeleton. `v` in metres; pose with aim() and turn(), then posed()."""

    def __init__(self, H, v, pose=None):
        self.H, self.v, self._pose = H, human.blender(v), pose
        n = np.load(os.path.join(HERE, 'skeleton.npz')); self.names = list(BONES)
        self.W = np.zeros((len(self.v), len(self.names)), 'f4')
        np.put_along_axis(self.W, n['bone'].astype('i8'), n['weight'].astype('f4') / 65535, 1)
        J = {j[6:]: self.v[H.corners(j)].mean(0) for j in H.names if j.startswith('joint-')}
        self.head = {k: Vector(J[a]) for k, (a, b, p) in BONES.items()}; self.tail = {k: Vector(J[b]) for k, (a, b, p) in BONES.items()}
        self.M = {k: Matrix.Identity(4) for k in BONES}
        # A skull does not bend: all above the jaw and the nape goes with the head, which turns where it sits on the neck.
        self.head['head'] = self.tail['neck'] = self.head['neck'].lerp(self.head['head'], 0.5)
        n0 = J['neck']; d = (self.v[:, 2] - (n0[2] + 0.068)) - 0.25 * (self.v[:, 1] - n0[1]); k = self.names.index('head'); h = np.clip((d + 0.046) / 0.050, 0, 1); h = h * h * (3 - 2 * h)
        h *= np.hypot(self.v[:, 0], self.v[:, 1] - n0[1]) < 0.25; self.W *= (1 - h)[:, None]; self.W[:, k] += h
        # helper geometry (eyes, lashes, clothes' first shapes) goes with the nearest skin
        self.J = J
        self.lost = [i for i in range(len(self.v)) if self.W[i].sum() < 0.5]
        if self.lost:
            from mathutils import kdtree
            ok = [i for i in range(len(self.v)) if self.W[i].sum() >= 0.5]; t = kdtree.KDTree(len(ok))
            for k, i in enumerate(ok): t.insert(self.v[i], k)
            t.balance()
            for i in self.lost: self.W[i] = self.W[ok[t.find(self.v[i])[1]]]
        for g in ('helper-l-eye', 'helper-r-eye'):
            self.W[np.unique(H.quads[np.char.startswith(np.array(H.names)[H.group], g)])] = np.eye(len(self.names), dtype='f4')[self.names.index('head')]

    def pose(self):
        """Take the pose this body was made with (once)."""
        if self._pose: self._pose(self); self._pose = None

    def below(self, bone):
        out = {bone}
        for k, (_, _, p) in BONES.items():
            if p in out: out.add(k)
        return out

    def at(self, bone, end=0):
        return self.M[bone] @ (self.tail if end else self.head)[bone]

    def turn(self, bone, R):
        """Turn a bone, and all that hangs on it, by a rotation about its own root."""
        h = self.at(bone); T = Matrix.Translation(h) @ R.to_4x4() @ Matrix.Translation(-h)
        for k in self.below(bone): self.M[k] = T @ self.M[k]

    def aim(self, bone, to, share=1.0):
        d = (self.at(bone, 1) - self.at(bone)).normalized(); q = d.rotation_difference(Vector(to).normalized())
        if share < 1: q = Matrix.Identity(3).to_quaternion().slerp(q, share)
        self.turn(bone, q.to_matrix())

    def scale(self, bone, k):
        h = self.at(bone); T = Matrix.Translation(h) @ Matrix.Diagonal((k, k, k, 1)) @ Matrix.Translation(-h)
        for b in self.below(bone): self.M[b] = T @ self.M[b]

    def twist(self, bone, degrees):
        import math
        d = (self.at(bone, 1) - self.at(bone)).normalized(); self.turn(bone, Matrix.Rotation(math.radians(degrees), 3, d))

    def move(self, v, W=None):
        """Points that follow the bones by their weights (n x bones)."""
        W = self.W if W is None else W
        A = np.array([[list(r) for r in self.M[k]] for k in self.names])
        T = np.einsum('ij,jkl->ikl', W, A)
        return np.einsum('ikl,il->ik', T[:, :3, :3], v) + T[:, :3, 3]

    def posed(self):
        return self.move(self.v)


if __name__ == '__main__' and sys.argv[1:2] == ['make']:
    make(sys.argv[2])
