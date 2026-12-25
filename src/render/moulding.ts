// Cross-sections of things that are planed or turned: a table's rack, the wind disc, a pointer, a coin. A section is
// walked from corner to corner, its corners rounded and its beads and coves struck as arcs; the shade that lies in its
// hollows is worked out once, as the piece is built.

import * as THREE from 'three';

export type P2 = readonly [number, number];

export interface Step {
  to: P2;
  /** The corner at its end is rounded, or hollowed, this much. */
  r?: number;
  /** The run is an arc that stands out (or, below 0, lies in) this far. */
  bulge?: number;
  /** The run is a smooth curve through these points. */
  by?: readonly P2[];
}

/** A point of a section, which way its surface faces, how far along the section it is and how much light reaches it. */
export interface Spot {
  z: number;
  y: number;
  nz: number;
  ny: number;
  s: number;
  light: number;
}

/** What a step became: its straight part, its arc or curve, or the rounded corner at its end. */
export interface Run<S extends Step> {
  step: S;
  is: 'flat' | 'arc' | 'corner';
  spots: Spot[];
}

/**
 * How wide a flat should at least be, by how fine a piece is cut (`fine`: the most flats to a quarter turn). One that
 * is narrower than a pixel shows nothing, and costs as much as a whole pixel or two.
 */
const LEAST: Record<number, number> = { 2: 0.012, 3: 0.008, 4: 0.004 };

/**
 * Walks a cross-section: up its inner side, over the top, down its outer side. What is solid lies to the right.
 * `z` runs outward and `y` up, or any two axes that lie to each other as these do. `fine`: flats to a quarter turn;
 * `least`: how wide each should at least be.
 */
export function walk<S extends Step>(start: P2, steps: readonly S[], fine: number, least = LEAST[fine] ?? 0): Run<S>[] {
  const flats = (turn: number, r: number, min: number) => Math.max(min, Math.min(Math.ceil((turn / (Math.PI / 2)) * fine), least ? Math.round((turn * r) / least) : 99));
  const n = steps.length;
  const at = [start, ...steps.map((s) => s.to)];
  const dir = (i: number): P2 => {
    const [z, y] = [at[i + 1][0] - at[i][0], at[i + 1][1] - at[i][1]];
    const l = Math.hypot(z, y) || 1;
    return [z / l, y / l];
  };
  const runs: Run<S>[] = [];
  let from = start;
  let s = 0;
  const spot = (z: number, y: number, nz: number, ny: number): Spot => ({ z, y, nz, ny, s: 0, light: 1 });
  const push = (step: S, spots: Spot[], is: Run<S>['is']) => {
    let last: Spot | undefined;
    for (const p of spots) {
      if (last) s += Math.hypot(p.z - last.z, p.y - last.y);
      p.s = s;
      last = p;
    }
    runs.push({ step, is, spots });
  };
  for (let i = 0; i < n; i++) {
    const step = steps[i];
    const d = dir(i);
    const r = i < n - 1 ? (step.r ?? 0) : 0;
    let end: P2 = step.to;
    let turn = 0;
    let cut = 0;
    if (r > 0) {
      const e = dir(i + 1);
      turn = Math.atan2(d[0] * e[1] - d[1] * e[0], d[0] * e[0] + d[1] * e[1]);
      cut = r * Math.tan(Math.abs(turn) / 2);
      end = [step.to[0] - d[0] * cut, step.to[1] - d[1] * cut];
    }
    if (step.by) {
      // Catmull-Rom, so the curve has a slope of its own at every point.
      const via = [from, ...step.by, end], first = via[1], last = via[via.length - 2];
      const all: P2[] = [[2 * from[0] - first[0], 2 * from[1] - first[1]], ...via, [2 * end[0] - last[0], 2 * end[1] - last[1]]];
      const spots: Spot[] = [], k = fine + 1;
      for (let j = 1; j < all.length - 2; j++)
        for (let i = j === 1 ? 0 : 1; i <= k; i++) {
          const t = i / k;
          const [a, b, c, e] = [all[j - 1], all[j], all[j + 1], all[j + 2]];
          const q = [0, 1].map((x) => 0.5 * (2 * b[x] + (c[x] - a[x]) * t + (2 * a[x] - 5 * b[x] + 4 * c[x] - e[x]) * t * t + (3 * b[x] - a[x] - 3 * c[x] + e[x]) * t ** 3));
          const v = [0, 1].map((x) => 0.5 * (c[x] - a[x] + 2 * (2 * a[x] - 5 * b[x] + 4 * c[x] - e[x]) * t + 3 * (3 * b[x] - a[x] - 3 * c[x] + e[x]) * t * t));
          const l = Math.hypot(v[0], v[1]) || 1;
          spots.push(spot(q[0], q[1], -v[1] / l, v[0] / l));
        }
      push(step, spots, 'arc');
    } else if (step.bulge) {
      // An arc over the chord from here to there.
      const c = Math.hypot(end[0] - from[0], end[1] - from[1]);
      const h = Math.abs(step.bulge), R = (c * c) / 8 / h + h / 2, half = 2 * Math.atan2(h, c / 2), out = Math.sign(step.bulge);
      const N: P2 = [-d[1], d[0]];
      const m: P2 = [(from[0] + end[0]) / 2 + N[0] * out * (h - R), (from[1] + end[1]) / 2 + N[1] * out * (h - R)];
      const k = flats(half * 2, R, 2);
      const spots: Spot[] = [];
      for (let j = 0; j <= k; j++) {
        const a = half * ((2 * j) / k - 1);
        const q: P2 = [N[0] * Math.cos(a) * out + d[0] * Math.sin(a), N[1] * Math.cos(a) * out + d[1] * Math.sin(a)];
        spots.push(spot(m[0] + q[0] * R, m[1] + q[1] * R, q[0] * out, q[1] * out));
      }
      push(step, spots, 'arc');
    } else {
      const l = Math.hypot(end[0] - from[0], end[1] - from[1]);
      if (l > 1e-5) {
        // Light falls off quickly into a corner, so long runs have a few more points near their ends.
        const cuts = [0, ...(least > 0.006 ? [0.02, 0.08] : [0.012, 0.04, 0.09]).filter((c) => c < l * 0.45)];
        const ts = [...cuts, ...cuts.map((c) => l - c).reverse()].map((c) => c / l);
        push(step, ts.map((t) => spot(from[0] + (end[0] - from[0]) * t, from[1] + (end[1] - from[1]) * t, -d[1], d[0])), 'flat');
      }
    }
    if (r > 0 && Math.abs(turn) > 0.01) {
      const out = turn < 0 ? 1 : -1;
      const N: P2 = [-d[1], d[0]];
      const m: P2 = [end[0] - N[0] * r * out, end[1] - N[1] * r * out];
      const k = flats(Math.abs(turn), r, 1);
      const spots: Spot[] = [];
      for (let j = 0; j <= k; j++) {
        const a = (turn * j) / k, c = Math.cos(a), w = Math.sin(a);
        const q: P2 = [N[0] * c - N[1] * w, N[0] * w + N[1] * c];
        spots.push(spot(m[0] + q[0] * r * out, m[1] + q[1] * r * out, q[0], q[1]));
      }
      push(step, spots, 'corner');
      from = [spots[k].z, spots[k].y];
    } else from = end;
  }
  return runs;
}

/** How much of the sky each spot of a section sees past the rest of it and the cloth it stands on. */
export function lightUp<R extends { spots: Spot[] }>(runs: R[], cloth = 0.02) {
  const walls: [number, number, number, number][] = [[-9, cloth, 9, cloth]];
  for (const r of runs) for (let i = 1; i < r.spots.length; i++) walls.push([r.spots[i - 1].z, r.spots[i - 1].y, r.spots[i].z, r.spots[i].y]);
  const FAR = 0.17, RAYS = 11;
  for (const r of runs)
    for (const p of r.spots) {
      const oz = p.z + p.nz * 1.5e-3, oy = p.y + p.ny * 1.5e-3;
      let sum = 0, all = 0;
      for (let k = 0; k < RAYS; k++) {
        const a = ((k + 0.5) / RAYS - 0.5) * 2.9, c = Math.cos(a), s = Math.sin(a);
        const dz = p.nz * c - p.ny * s, dy = p.nz * s + p.ny * c;
        let t = FAR;
        for (const [az, ay, bz, by] of walls) {
          const ez = bz - az, ey = by - ay, det = dz * ey - dy * ez;
          if (Math.abs(det) < 1e-9) continue;
          const u = ((az - oz) * ey - (ay - oy) * ez) / det, v = ((az - oz) * dy - (ay - oy) * dz) / det;
          if (u > 1e-4 && u < t && v >= 0 && v <= 1) t = u;
        }
        sum += c * Math.min(1, t / FAR) ** 0.7;
        all += c;
      }
      p.light = 0.34 + 0.66 * (sum / all);
    }
  return runs;
}

/** Collects the triangles of one mesh, whose corners carry a few numbers of their own (`carry`: their names, and how many each has). */
export class Stock {
  private pos: number[] = [];
  private nor: number[] = [];
  private own: number[][];
  private idx: number[] = [];

  constructor(private carry: Record<string, number>) {
    this.own = Object.keys(carry).map(() => []);
  }

  /** A corner, and what it carries, in the order of `carry`. */
  spot(p: THREE.Vector3, n: THREE.Vector3, ...own: (readonly number[])[]) {
    this.pos.push(p.x, p.y, p.z);
    this.nor.push(n.x, n.y, n.z);
    own.forEach((v, i) => this.own[i].push(...v));
    return this.pos.length / 3 - 1;
  }

  /** A triangle, turned so that it faces the way its corners do. */
  tri(a: number, b: number, c: number) {
    const v = (i: number, k: number) => this.pos[i * 3 + k];
    const ux = v(b, 0) - v(a, 0), uy = v(b, 1) - v(a, 1), uz = v(b, 2) - v(a, 2), wx = v(c, 0) - v(a, 0), wy = v(c, 1) - v(a, 1), wz = v(c, 2) - v(a, 2);
    const nx = uy * wz - uz * wy, ny = uz * wx - ux * wz, nz = ux * wy - uy * wx;
    if (nx * nx + ny * ny + nz * nz < 1e-16) return;
    let k = 0;
    for (const i of [a, b, c]) k += nx * this.nor[i * 3] + ny * this.nor[i * 3 + 1] + nz * this.nor[i * 3 + 2];
    if (k >= 0) this.idx.push(a, b, c);
    else this.idx.push(a, c, b);
  }

  quad(a: number, b: number, c: number, d: number) {
    this.tri(a, b, c);
    this.tri(a, c, d);
  }

  get empty() {
    return !this.idx.length;
  }

  geometry() {
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.Float32BufferAttribute(this.pos, 3));
    g.setAttribute('normal', new THREE.Float32BufferAttribute(this.nor, 3));
    Object.entries(this.carry).forEach(([name, size], i) => g.setAttribute(name, new THREE.Float32BufferAttribute(this.own[i], size)));
    g.setIndex(this.idx);
    return g;
  }
}
