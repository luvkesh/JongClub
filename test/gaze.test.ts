import * as THREE from 'three';
import { describe, expect, it } from 'vitest';
// @ts-expect-error node:fs has no type declarations in this project
import { readdirSync, readFileSync } from 'node:fs';
import { CAST } from '../src/cosmetics/cast';
import { aim, headOf, IRIS, openings, type Eyeball, type Head, type Opening } from '../src/render/gaze';
import { bytes } from '../src/render/packed';
import { built, moves, PersonFigure, raw, type Look, type Person, type PersonFile, type Raw } from '../src/render/people';

const DIR = new URL('../public/models/people/', import.meta.url);
type Body = Omit<PersonFile, 'parts'> & { parts: (PersonFile['parts'][number] & { shapes?: Record<string, [number, number]> })[] };
const file = (name: string) => JSON.parse(readFileSync(new URL(name, DIR), 'utf8') as string) as Body;

/** Every face there is: the ten regulars, and both bodies with each shape of eyes a player can choose. */
const FACES: [string, () => Pick<Person, 'eyes' | 'shut' | 'parts'>][] = [];
const face = (f: Body, shape?: string) => {
  const buf = bytes(f.data), p = f.parts.find((q) => q.name === 'skin')!, r: Raw = raw(buf, p);
  if (shape) {
    const by = moves(buf, r.n, p.shapes![shape]);
    for (let i = 0; i < r.n; i++) for (let c = 0; c < 3; c++) r.places[i * 3 + c] += by[i * 4 + c];
  }
  return { eyes: f.eyes, shut: !!f.shut, parts: [{ name: 'skin' as const, geo: built('skin', r, f.step) }] };
};
for (const n of (readdirSync(DIR) as string[]).filter((n) => n.endsWith('.person.json'))) FACES.push([n.split('.')[0], () => face(file(n))]);
for (const b of ['she', 'he']) for (const s of ['', 'eyes-round', 'eyes-narrow', 'eyes-hooded', 'eyes-upturned']) FACES.push([`${b} ${s}`, () => face(file(`parts/${b}-body.json`), s)]);

interface Inside {
  who: unknown;
  head: Head;
  open: Opening[];
  ease: number;
  glances: object[];
  flick: THREE.Vector2;
  flickAt: number;
  blinkAt: number;
  body: THREE.Object3D;
  u: { uGaze: { value: THREE.Vector3[] }; uHead: { value: THREE.Matrix3 }; uPivot: { value: THREE.Vector3 }; uLids: { value: THREE.Vector2 }; uBlink: { value: number } };
  eye: THREE.Vector3;
  fit(p: object): void;
  update: PersonFigure['update'];
}
const figure = (p: Pick<Person, 'eyes' | 'shut' | 'parts'>, look: Partial<Look> = {}) => {
  const f = new PersonFigure({ ...CAST.Mei }, new Promise(() => {}), { smile: 0.3, ...look } as Look) as unknown as Inside;
  f.fit((f.who = p));
  f.eye.fromArray(p.eyes[0].c).add(new THREE.Vector3(...p.eyes[1].c)).multiplyScalar(0.5);
  f.u.uPivot.value.copy(f.eye).add(new THREE.Vector3(0, -0.09, -0.1));
  return f;
};
/** Look at a point of the figure's own space until the head has come to rest. */
const look = (f: Inside, x: number, y: number, z: number) => {
  f.body.updateWorldMatrix(true, true);
  f.glances = [{ at: f.body.localToWorld(new THREE.Vector3(x, y, z)), until: 1e9 }];
  f.flickAt = f.blinkAt = 1e9;
  for (let i = 0; i < 120; i++) f.update(1 + i * 0.05, 0.05, null);
};

describe('where eyes point', () => {
  it('finds the middle of an opening, however it was cut', () => {
    // A flat face close before two eyes, with a hole for each that lies towards the ear and up.
    const eyes: Eyeball[] = [1, -1].map((s) => ({ c: [0.03 * s, 0, 0], r: 0.015, d: [0, 0, 1] })), at: number[] = [], index: number[] = [];
    for (const s of [1, -1]) {
      const x = s * (0.03 + 0.0015), y = 0.001, quad = (x0: number, x1: number, y0: number, y1: number) => {
        const n = at.length / 3;
        for (const [a, b] of [[x0, y0], [x1, y0], [x1, y1], [x0, y1]]) at.push(a, b, 0.0151);
        index.push(n, n + 1, n + 2, n, n + 2, n + 3);
      };
      quad(x - 0.025, x - 0.011, -0.03, 0.03), quad(x + 0.011, x + 0.025, -0.03, 0.03), quad(x - 0.011, x + 0.011, y + 0.005, 0.03), quad(x - 0.011, x + 0.011, -0.03, y - 0.005);
    }
    for (const o of openings(eyes, at, index)) {
      expect(Math.sin(o.out) * 15).toBeCloseTo(1.5, 0);
      expect(Math.sin(o.up) * 15).toBeCloseTo(1, 0);
      expect(o.high * 15).toBeGreaterThan(9.3);
      expect(o.high * 15).toBeLessThan(10.7);
    }
  });

  for (const [name, of] of FACES)
    it(`nobody squints: ${name}`, () => {
      const p = of(), f = figure(p);
      if (p.shut) return expect(f.open.map((o) => o.high)).toEqual([0, 0]);
      const [l, r] = f.open;
      // Both halves of a face are the same, and the lids leave at least half of an iris to be seen.
      expect(Math.abs(l.out - r.out)).toBeLessThan(0.03);
      expect(Math.abs(l.up - r.up)).toBeLessThan(0.03);
      expect((l.high * (1 - f.ease)) / (2 * IRIS)).toBeGreaterThan(0.58);
      for (const [x, y, z] of [[0, 0.44, 1], [0, 0.44, 3], [0.9, 0.5, 1.2], [-0.9, 0.3, 1.2], [0.1, 0.16, 0.75], [0, 0.7, 2.5]]) {
        look(f, x, y, z);
        // Seen from where each eye really is, both lines of sight go through the one thing that is looked at.
        const to = new THREE.Vector3(x, y, z), lines = p.eyes.map((e, i) => {
          const g = f.u.uGaze.value[i].clone(), h = f.head, a = Math.atan2(g.dot(new THREE.Vector3(...h.x)), g.dot(new THREE.Vector3(...h.z))) - (i ? -1 : 1) * f.open[i].out, b = Math.asin(g.dot(new THREE.Vector3(...h.y)));
          const way = new THREE.Vector3().addScaledVector(new THREE.Vector3(...h.x), Math.sin(a) * Math.cos(b)).addScaledVector(new THREE.Vector3(...h.y), Math.sin(b)).addScaledVector(new THREE.Vector3(...h.z), Math.cos(a) * Math.cos(b));
          const turn = (v: THREE.Vector3) => v.applyMatrix3(f.u.uHead.value), from = turn(new THREE.Vector3(...e.c).sub(f.u.uPivot.value)).add(f.u.uPivot.value);
          return new THREE.Ray(from, turn(way).normalize()).distanceToPoint(to) / from.distanceTo(to);
        });
        for (const off of lines) expect(off).toBeLessThan(0.02);
      }
      // Straight ahead, each iris lies in the middle of its opening: as far from the nose's corner as from the ear's.
      const to = [new THREE.Vector3(), new THREE.Vector3()], z = f.head.z;
      aim(p.eyes, f.head, f.open, Math.atan2(z[0], z[2]), Math.asin(z[1]), 1e6, to);
      const side = to.map((g) => Math.asin(g.dot(new THREE.Vector3(...f.head.x))));
      expect(side[0]).toBeCloseTo(l.out, 2);
      expect(side[1]).toBeCloseTo(-r.out, 2);
    });

  it('lids go down and up with the eyes, and stay shut where eyes are shut', () => {
    const f = figure(face(file('mei.person.json'))), at = (y: number) => (look(f, 0, 0.44 + y, 1), f.u.uLids.value.x);
    const own = at(-0.6), ahead = at(0), up = at(0.5);
    expect(own).toBeLessThan(-0.15);
    expect(Math.abs(ahead)).toBeLessThan(0.15);
    expect(up).toBeGreaterThan(ahead + 0.1);
    expect(headOf(file('mei.person.json').eyes).z[2]).toBeGreaterThan(0.95);
    const amara = figure(face(file('amara.person.json')));
    look(amara, 0, 0, 0.6);
    expect(amara.u.uBlink.value).toBe(0);
    expect(amara.u.uLids.value.length()).toBe(0);
  });
});
