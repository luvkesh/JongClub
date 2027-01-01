// Looking down on the table, nothing of the room may hang between you and the tiles: no beam of a low ceiling, no lamp, no
// string of lanterns. On a phone held upright and in the mini-games the camera stands above them (src/render/clearView.ts).

// @ts-expect-error node:fs has no type declarations in this project
import { readFileSync } from 'node:fs';
import * as THREE from 'three';
import { describe, expect, it } from 'vitest';
import { clearNear, NEAR, ROUND, TABLE } from '../src/render/clearView';
import { LIT_ROOMS } from '../src/render/litRoom';
import { bytes, shorts, triangles } from '../src/render/packed';

interface Group { slot: string; pos: number; index: number; n: number; tris: number; scale?: number }

const look = (at: [number, number, number], to: [number, number, number], fov: number, aspect: number) => {
  const c = new THREE.PerspectiveCamera(fov, aspect, NEAR, 160);
  c.position.set(...at);
  c.lookAt(...to);
  return c;
};
/** From `far` away, `up` degrees over the table, `round` degrees aside. */
const from = (far: number, up: number, round: number, fov: number, aspect: number) => {
  const p = THREE.MathUtils.degToRad(up), y = THREE.MathUtils.degToRad(round);
  return look([Math.sin(y) * Math.cos(p) * far, Math.sin(p) * far, Math.cos(y) * Math.cos(p) * far], [0, 0, 0], fov, aspect);
};
const VIEWS: Record<string, THREE.PerspectiveCamera> = {
  // As the game sets them, on five screens.
  'a match on a phone held upright': look([0, 13.9, 3.8], [0, 0, -0.4], 50, 390 / 844),
  'a match on a phone held upright, the discards spread': look([0, 16, 5.2], [0, 0, 0.75], 50, 390 / 844),
  'a match on an iPad held upright': look([0, 13.3, 3.6], [0, 0, -0.2], 50, 820 / 1180),
  'a match on a phone held sideways': look([0, 14.4, 3.9], [0, 0, -1.1], 38, 844 / 390),
  'a match on an iPad': look([0, 10.3, 10.1], [0, 0, 2.3], 38, 1.07),
  'a match on a desktop': look([0, 10.5, 8.4], [0, 0, 0.6], 38, 1.2),
  // And as a player may set them: from straight above, from far, and turned.
  'a match seen from straight above': look([0, 17.8, 4.7], [0, 0, 1.3], 38, 1.2),
  'a match seen from far': look([0, 14.6, 11.5], [0, 0, 0.6], 38, 1.2),
  'a match turned and tilted': look([4.6, 25.3, 11.2], [0, 0, 1.9], 38, 1.07),
  'a mini-game on a phone held upright': from(15.1, 78, 0, 50, 390 / 844),
  'a mini-game on an iPad': from(12.5, 62, 0, 38, 1180 / 820),
  'a mini-game on a desktop': from(12, 58, 0, 38, 1.6),
  'the table from high up after a hand': from(15, 80, 140, 38, 1.6),
};
const whose = (name: string) => (name.includes('after a hand') ? ROUND : TABLE);
/** Higher than this nothing stands on the table, and nobody sits at it. */
const TOP = Math.max(...TABLE.map((b) => b.max.y));

/** Cuts a flat polygon off where `side` is below nought. */
const cut = (poly: THREE.Vector3[], side: (p: THREE.Vector3) => number) => {
  const out: THREE.Vector3[] = [];
  poly.forEach((a, i) => {
    const b = poly[(i + 1) % poly.length], da = side(a), db = side(b);
    if (da >= 0) out.push(a);
    if (da >= 0 !== db >= 0) out.push(a.clone().lerp(b, da / (da - db)));
  });
  return out;
};

/** Everything of a room that reaches higher than the table's own things do, as triangles. */
function overhead(id: string) {
  const room = JSON.parse(readFileSync(`public/rooms/${id}.room.json`, 'utf8')) as { scale: number; groups: Group[]; data: string };
  const buf = bytes(room.data), out: { slot: string; at: THREE.Vector3[] }[] = [];
  for (const g of room.groups) {
    const pos = shorts(buf, g.pos, g.n, 4), ix = triangles(buf, g.index, g.tris, g.n), s = 1 / (g.scale ?? room.scale);
    for (let t = 0; t < ix.length; t += 3) {
      const at = [0, 1, 2].map((k) => ix[t + k] * 4);
      if (at.every((i) => pos[i + 1] * s < TOP)) continue;
      // Out at the walls nothing hangs over the table, seen from anywhere.
      if (at.every((i) => pos[i] * s > 9) || at.every((i) => pos[i] * s < -9) || at.every((i) => pos[i + 2] * s > 9) || at.every((i) => pos[i + 2] * s < -9)) continue;
      out.push({ slot: g.slot, at: at.map((i) => new THREE.Vector3(pos[i], pos[i + 1], pos[i + 2]).multiplyScalar(s)) });
    }
  }
  return out;
}

/** The part of the table that `tris` hide from `cam`, when nothing nearer than `near` is drawn. */
function hidden(cam: THREE.PerspectiveCamera, near: number, tris: ReturnType<typeof overhead>) {
  const f = cam.getWorldDirection(new THREE.Vector3()), c = cam.position, found = new Set<string>();
  for (const { slot, at } of tris) {
    let p = cut(at, (v) => v.clone().sub(c).dot(f) - near);
    if (p.length) p = cut(p, (v) => c.y - 0.01 - v.y);
    if (p.length) p = cut(p, (v) => v.y - TOP);
    // Where its shadow would fall on the table, were the eye a lamp.
    p = p.map((v) => v.clone().sub(c).multiplyScalar(c.y / (c.y - v.y)).add(c));
    for (const [axis, way] of [['x', 1], ['x', -1], ['z', 1], ['z', -1]] as const) if (p.length) p = cut(p, (v) => 5.3 - way * v[axis]);
    if (p.length) found.add(slot);
  }
  return [...found];
}

describe('the view onto the table from above', () => {
  for (const id of LIT_ROOMS)
    it(`is clear in ${id}`, () => {
      const tris = overhead(id);
      for (const [name, cam] of Object.entries(VIEWS)) expect(hidden(cam, clearNear(cam, whose(name)), tris), name).toEqual([]);
    });

  it('has to be kept clear: a beam or a lamp would hang there otherwise', () => {
    for (const name of ['a match on a phone held upright', 'a match on a desktop']) for (const id of ['al-fahidi-majlis', 'tokyo']) expect(hidden(VIEWS[name], NEAR, overhead(id)).length, `${id}, ${name}`).toBeGreaterThan(0);
  });

  it('never cuts into what stands on the table or sits at it', () => {
    for (const [name, cam] of Object.entries(VIEWS)) {
      const f = cam.getWorldDirection(new THREE.Vector3()), near = clearNear(cam, whose(name));
      for (const b of whose(name))
        for (let i = 0; i < 8; i++) {
          const v = new THREE.Vector3(i & 1 ? b.max.x : b.min.x, i & 2 ? b.max.y : b.min.y, i & 4 ? b.max.z : b.min.z);
          expect(v.sub(cam.position).dot(f), name).toBeGreaterThan(near);
        }
    }
  });

  it('leaves a level view and a close one as they are', () => {
    // Home's round of the room, a look at someone's hand from close by, and your own tiles from right over them.
    expect(clearNear(look([0, 3.7, 13], [0, 1.5, 0], 38, 1.6))).toBe(NEAR);
    expect(clearNear(look([0, 2.5, 3], [0, 0.4, 1], 38, 1.6))).toBe(NEAR);
    expect(clearNear(look([0, 3.5, 5.6], [0, 0.4, 4.6], 38, 1.6))).toBeLessThan(0.5);
  });
});
