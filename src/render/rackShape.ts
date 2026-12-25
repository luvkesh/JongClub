// The shape of a tile rack: mouldings that run along the table's edge between two cheeks. It is worked out here and not
// in Blender, as the table is, because your own rack is cut to the length of your hand. Every run of a moulding knows
// what it is made of and which band of ornament it carries (joinery.ts draws them); the shade that lies in its hollows
// is worked out once, as it is built.

import * as THREE from 'three';
import { RoundedBoxGeometry } from 'three/examples/jsm/geometries/RoundedBoxGeometry.js';
import { BANDS, SHEET } from './tableOrnament';

type P2 = readonly [number, number];

/** What a piece is made of. The first four are one mesh, told apart in its shader by these numbers. */
export type Part = 'wood' | 'cheek' | 'second' | 'gem' | 'metal' | 'lining';
const PART: Partial<Record<Part, number>> = { wood: 0, cheek: 1, second: 2, gem: 3 };

/** The bands of a rack's sheet: along the ledges, on the fronts, round the medallions, on the cheeks. */
export type BandName = 'ledge' | 'front' | 'ring' | 'cheek';
export const RACK_BANDS: Record<BandName, readonly [from: number, deep: number]> = { ledge: BANDS.frame, front: BANDS.border, ring: BANDS.ring, cheek: BANDS.mount };
export const BAND_ORDER: BandName[] = ['ledge', 'front', 'ring', 'cheek'];
/** Where on its band the ornament of a cheek starts: past the part that turns a table's corner. */
export const CHEEK_FROM = 0.36;

interface Step {
  to: P2;
  /** The corner at its end is rounded, or hollowed, this much. */
  r?: number;
  /** The run is an arc that stands out (or, below 0, lies in) this far. */
  bulge?: number;
  part?: Part;
  band?: BandName;
  /** The band's top edge lies where the run starts. */
  down?: boolean;
}

/** A point of a moulding, which way its surface faces, how far along the moulding it is and how much light reaches it. */
interface Spot {
  z: number;
  y: number;
  nz: number;
  ny: number;
  s: number;
  light: number;
}
interface Run {
  part: Part;
  band?: BandName;
  down?: boolean;
  spots: Spot[];
}

/** Round corners get this many flats to a quarter turn. */
export type Fine = 2 | 3 | 4;

/**
 * Walks a cross-section: up its inner side, over the top, down its outer side. What is solid lies to the right.
 * `z` runs away from the middle of the table and `y` up, or any two axes that lie to each other as these do.
 */
function moulding(start: P2, steps: Step[], fine: Fine): Run[] {
  const n = steps.length;
  const at = [start, ...steps.map((s) => s.to)];
  const dir = (i: number): P2 => {
    const [z, y] = [at[i + 1][0] - at[i][0], at[i + 1][1] - at[i][1]];
    const l = Math.hypot(z, y) || 1;
    return [z / l, y / l];
  };
  const runs: Run[] = [];
  let from = start;
  let s = 0;
  const spot = (z: number, y: number, nz: number, ny: number): Spot => ({ z, y, nz, ny, s: 0, light: 1 });
  const push = (step: Step, spots: Spot[], band: boolean) => {
    let last: Spot | undefined;
    for (const p of spots) {
      if (last) s += Math.hypot(p.z - last.z, p.y - last.y);
      p.s = s;
      last = p;
    }
    runs.push({ part: step.part ?? 'wood', band: band ? step.band : undefined, down: step.down, spots });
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
    if (step.bulge) {
      // An arc over the chord from here to there.
      const c = Math.hypot(end[0] - from[0], end[1] - from[1]);
      const h = Math.abs(step.bulge), R = (c * c) / 8 / h + h / 2, half = 2 * Math.atan2(h, c / 2), out = Math.sign(step.bulge);
      const N: P2 = [-d[1], d[0]];
      const m: P2 = [(from[0] + end[0]) / 2 + N[0] * out * (h - R), (from[1] + end[1]) / 2 + N[1] * out * (h - R)];
      const k = Math.max(2, Math.ceil((half * 2) / (Math.PI / 2) * fine));
      const spots: Spot[] = [];
      for (let j = 0; j <= k; j++) {
        const a = half * ((2 * j) / k - 1);
        const q: P2 = [N[0] * Math.cos(a) * out + d[0] * Math.sin(a), N[1] * Math.cos(a) * out + d[1] * Math.sin(a)];
        spots.push(spot(m[0] + q[0] * R, m[1] + q[1] * R, q[0] * out, q[1] * out));
      }
      push(step, spots, false);
    } else {
      const l = Math.hypot(end[0] - from[0], end[1] - from[1]);
      if (l > 1e-5) {
        // Light falls off quickly into a corner, so long runs have a few more points near their ends.
        const cuts = [0, ...[0.012, 0.04, 0.09].filter((c) => c < l * 0.45)];
        const ts = [...cuts, ...cuts.map((c) => l - c).reverse()].map((c) => c / l);
        push(step, ts.map((t) => spot(from[0] + (end[0] - from[0]) * t, from[1] + (end[1] - from[1]) * t, -d[1], d[0])), true);
      }
    }
    if (r > 0 && Math.abs(turn) > 0.01) {
      const out = turn < 0 ? 1 : -1;
      const N: P2 = [-d[1], d[0]];
      const m: P2 = [end[0] - N[0] * r * out, end[1] - N[1] * r * out];
      const k = Math.max(1, Math.ceil((Math.abs(turn) / (Math.PI / 2)) * fine));
      const spots: Spot[] = [];
      for (let j = 0; j <= k; j++) {
        const a = (turn * j) / k, c = Math.cos(a), w = Math.sin(a);
        const q: P2 = [N[0] * c - N[1] * w, N[0] * w + N[1] * c];
        spots.push(spot(m[0] + q[0] * r * out, m[1] + q[1] * r * out, q[0], q[1]));
      }
      push(step, spots, false);
      from = [spots[k].z, spots[k].y];
    } else from = end;
  }
  return runs;
}

/** How much of the sky each spot of a moulding sees past the rest of it and the cloth it stands on. */
function lightUp(runs: Run[], cloth = 0.02) {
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

const spotsOf = (runs: Run[]) => {
  const out: Spot[] = [];
  for (const r of runs) for (const p of r.spots) {
    const last = out[out.length - 1];
    if (last && Math.hypot(last.z - p.z, last.y - p.y) < 1e-5 && last.nz * p.nz + last.ny * p.ny > 0.999) continue;
    out.push(p);
  }
  return out;
};

/** Collects triangles for one mesh. */
class Stock {
  private pos: number[] = [];
  private nor: number[] = [];
  private uv: number[] = [];
  private col: number[] = [];
  private band: number[] = [];
  private idx: number[] = [];

  /** `b`: where on its band the spot lies (across, along), which band (-1: none), and what it is made of. */
  spot(p: THREE.Vector3, n: THREE.Vector3, uv: P2, light: number, b: readonly [number, number, number, number]) {
    this.pos.push(p.x, p.y, p.z);
    this.nor.push(n.x, n.y, n.z);
    this.uv.push(uv[0], uv[1]);
    this.col.push(light, light, light);
    this.band.push(...b);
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
    g.setAttribute('uv', new THREE.Float32BufferAttribute(this.uv, 2));
    g.setAttribute('color', new THREE.Float32BufferAttribute(this.col, 3));
    g.setAttribute('band', new THREE.Float32BufferAttribute(this.band, 4));
    g.setIndex(this.idx);
    return g;
  }
}

/** World units to a unit of a band's sheet, when the band is `deep` high; stretched a little so that it ends past a whole emblem. */
function fit(name: BandName, deep: number, half: number) {
  const units = (deep * SHEET) / RACK_BANDS[name][1];
  const n = Math.max(1, Math.round((half / units - 0.11) * 2));
  return { units, along: (n / 2 + 0.11) / half };
}

const V = (x: number, y: number, z: number) => new THREE.Vector3(x, y, z);

class Builder {
  readonly wood = new Stock();
  readonly metal = new Stock();
  readonly lining = new Stock();

  constructor(
    readonly fine: Fine,
    private hasSecond: boolean,
  ) {}

  private stock(part: Part) {
    return part === 'metal' ? this.metal : part === 'lining' ? this.lining : this.wood;
  }

  private no(part: Part) {
    return PART[part === 'second' && !this.hasSecond ? 'wood' : part] ?? 0;
  }

  /** Runs mouldings along the rack from one cheek to the other. */
  sweep(runs: Run[], half: number) {
    for (const r of runs) {
      const S = this.stock(r.part);
      const a = r.spots[0].s, len = r.spots[r.spots.length - 1].s - a;
      if (r.part === 'lining') {
        // A cloth knows how far each of its spots is from its edges.
        const p = r.spots[0], q = r.spots[r.spots.length - 1];
        const rows = [-half, 0, half].map((x) =>
          [0, 0.5, 1].map((t) =>
            S.spot(V(x, p.y + (q.y - p.y) * t, p.z + (q.z - p.z) * t), V(0, p.ny, p.nz), [x, len * t], 1, [half - Math.abs(x), len * (t === 0.5 ? 0.5 : 0), 0, 0]),
          ),
        );
        for (let i = 0; i < 2; i++) for (let j = 0; j < 2; j++) S.quad(rows[i][j], rows[i + 1][j], rows[i + 1][j + 1], rows[i][j + 1]);
        continue;
      }
      const band = r.band && RACK_BANDS[r.band];
      const f = r.band ? fit(r.band, len, half) : null;
      const kind = r.band ? BAND_ORDER.indexOf(r.band) : -1;
      const xs: P2[] = [[-half, 0.6], [-half + 0.06, 1], [half - 0.06, 1], [half, 0.6]];
      const rows = xs.map(([x, dim]) =>
        r.spots.map((p) => {
          const t = len ? (p.s - a) / len : 0;
          return S.spot(V(x, p.y, p.z), V(0, p.ny, p.nz), [x, p.s], p.light * dim, [f ? x * f.along : 0, band ? ((r.down ? t : 1 - t) * band[1]) / SHEET : 0, kind, this.no(r.part)]);
        }),
      );
      for (let i = 0; i < rows.length - 1; i++) for (let j = 0; j < r.spots.length - 1; j++) S.quad(rows[i][j], rows[i + 1][j], rows[i + 1][j + 1], rows[i][j + 1]);
    }
  }

  /**
   * One cheek: a board (or a casting) with its own outline, rounded on both sides, its outer face a little sunk inside
   * a raised edge. `x` is where it starts, `sx` which end of the rack it closes, `mid` where its ornament is centred.
   */
  cheek(outline: Run[], x: number, sx: number, part: 'cheek' | 'metal', mid: P2, scale: number) {
    const S = this.stock(part), no = this.no(part);
    const ring = spotsOf(outline);
    const path = spotsOf(moulding([0, -0.007], [{ to: [0, 0], r: 0.0069 }, { to: [0.053, 0], r: 0.007 }, { to: [0.053, -0.02], r: 0.004 }, { to: [0.0475, -0.027] }], this.fine));
    const none = [0, 0, -1, no] as const;
    const at = (p: Spot, q: Spot) => S.spot(V(sx * (x + q.z), p.y + p.ny * q.y, p.z + p.nz * q.y), V(sx * q.nz, p.ny * q.ny, p.nz * q.ny), [p.z, p.y], p.light * (q.y < -0.02 ? 0.82 : 1), none);
    const grid = path.map((q) => ring.map((p) => at(p, q)));
    for (let i = 0; i < path.length - 1; i++) for (let j = 0; j < ring.length - 1; j++) S.quad(grid[i][j], grid[i][j + 1], grid[i + 1][j + 1], grid[i + 1][j]);
    // The two flat faces.
    const deep = RACK_BANDS.cheek[1] / SHEET;
    for (const [q, n] of [
      [path[0], -sx],
      [path[path.length - 1], sx],
    ] as const) {
      const flat = ring.map((p) => new THREE.Vector2(p.z + p.nz * q.y, p.y + p.ny * q.y));
      const ids = flat.map((p) => S.spot(V(sx * (x + q.z), p.y, p.x), V(n, 0, 0), [p.x, p.y], n === sx ? 0.94 : 0.8, n === sx ? [(p.x - mid[0]) / scale, (mid[1] - p.y) / scale + deep / 2, 3, no] : none));
      for (const [a, b, c] of THREE.ShapeUtils.triangulateShape(flat, [])) S.tri(ids[a], ids[b], ids[c]);
    }
  }

  /** Something turned on a lathe: `path` runs from its foot (height, radius) to its middle, on `foot`, facing `axis`. */
  turned(path: Run[], foot: THREE.Vector3, axis: THREE.Vector3, flats: number) {
    const side = Math.abs(axis.y) > 0.9 ? V(1, 0, 0) : V(0, 1, 0);
    const u = new THREE.Vector3().crossVectors(axis, side).normalize(), w = new THREE.Vector3().crossVectors(axis, u);
    for (const r of path) {
      const S = this.stock(r.part), no = this.no(r.part);
      const a = r.spots[0].s, len = r.spots[r.spots.length - 1].s - a;
      const rows: number[][] = [];
      for (let i = 0; i <= flats; i++) {
        const t = (i / flats) * Math.PI * 2, out = u.clone().multiplyScalar(Math.cos(t)).addScaledVector(w, Math.sin(t));
        rows.push(
          r.spots.map((p) =>
            S.spot(
              foot.clone().addScaledVector(axis, p.z).addScaledVector(out, p.y),
              axis.clone().multiplyScalar(p.nz).addScaledVector(out, p.ny).normalize(),
              [p.y, i / flats],
              p.light,
              r.band ? [i / flats, ((r.down ? p.s - a : len - (p.s - a)) / len) * (RACK_BANDS.ring[1] / SHEET), 2, no] : [0, 0, -1, no],
            ),
          ),
        );
      }
      for (let i = 0; i < flats; i++) for (let j = 0; j < r.spots.length - 1; j++) S.quad(rows[i][j], rows[i + 1][j], rows[i + 1][j + 1], rows[i][j + 1]);
    }
  }

  /** A small block with soft edges, turned about the rack's length by `lean`. */
  block(part: Part, w: number, h: number, d: number, at: P2, lean: number, x = 0) {
    const g = new RoundedBoxGeometry(w, h, d, 2, Math.min(0.018, h * 0.4, d * 0.4));
    const p = g.attributes.position, n = g.attributes.normal, S = this.stock(part);
    // The grain runs up one face, over the edge and down the other.
    const round = Array.from({ length: p.count }, (_, i) => p.getY(i) + p.getZ(i));
    g.rotateX(-lean);
    const ids: number[] = [];
    for (let i = 0; i < p.count; i++) ids.push(S.spot(V(p.getX(i) + x, p.getY(i) + at[1], p.getZ(i) + at[0]), V(n.getX(i), n.getY(i), n.getZ(i)), [p.getX(i), round[i]], 0.8, [0, 0, -1, this.no(part)]));
    const ix = g.index;
    for (let i = 0; i < (ix ? ix.count : p.count); i += 3) S.tri(ids[ix ? ix.getX(i) : i], ids[ix ? ix.getX(i + 1) : i + 1], ids[ix ? ix.getX(i + 2) : i + 2]);
    g.dispose();
  }
}

// ------------------------------------------------------------ the racks

export interface RackPlan {
  /** Cheeks cast in metal instead of cut from the rack's own stuff. */
  castCheeks: boolean;
  /** Rivets along the lip and the rail in place of the bead and the frieze, and corner plates. */
  studs: boolean;
  /** Cabochons in the medallions. */
  gem: boolean;
  /** Lip, rail and plinth of another wood. */
  second: boolean;
}

export interface RackMeshes {
  wood: THREE.BufferGeometry;
  metal: THREE.BufferGeometry;
  lining: THREE.BufferGeometry;
}

const finish = (b: Builder): RackMeshes => ({ wood: b.wood.geometry(), metal: b.metal.geometry(), lining: b.lining.geometry() });

/** The front of a rack, from the cloth up to where its lip begins: a plinth, a sunk panel, a cove. `s`: 1 faces the middle of the table, -1 away. */
const FRONT = (z: number, s: 1 | -1): Step[] => [
  { to: [z, 0.084], r: 0.006, part: 'second' },
  { to: [z + s * 0.022, 0.096], r: 0.005 },
  { to: [z + s * 0.022, 0.1045] },
  { to: [z + s * 0.022, 0.3855], band: 'front' },
  { to: [z + s * 0.022, 0.392] },
  { to: [z + s * 0.009, 0.405], bulge: -0.0045 },
  { to: [z + s * 0.009, 0.416] },
  { to: [z, 0.422], r: 0.003, part: 'second' },
];

/** Where the front's own steps turn round, for a side that is walked from the top down. */
function backwards(start: P2, steps: Step[]): Step[] {
  const at = [start, ...steps.map((s) => s.to)];
  return steps
    .map((s, i) => ({ ...s, to: at[i], r: steps[i - 1]?.r, down: s.band ? true : undefined }))
    .reverse();
}

/** A bead of metal let into a run, `w` wide and standing out `h`, or (studs) just the run. */
const bead = (from: P2, to: P2, h: number, studs: boolean): Step[] => (studs ? [{ to, part: 'second' }] : [{ to: from, part: 'second' }, { to, bulge: h, part: 'metal' }]);

export interface OppShape {
  length: number;
  z0: number;
  shelfZ: number;
  shelfY: number;
  slope: number;
  stepZ: number;
  stepY: number;
  z1: number;
}

const RIVET = (r: number) => (fine: Fine) => moulding([0, r], [{ to: [r * 0.8, 0], bulge: r * 0.3, part: 'metal' }], fine);

/** A medallion: a turned plate with a ring of engraving, a rope of light round it, and a boss or a stone in the middle. */
const MEDALLION = (r: number, gem: boolean, fine: Fine) =>
  lightUp(
    moulding(
      [-0.002, r],
      [
        { to: [0.007, r], r: 0.004, part: 'metal' },
        { to: [0.007, r * 0.86], bulge: 0.0035, part: 'metal' },
        { to: [0.005, r * 0.84], part: 'metal' },
        { to: [0.005, r * 0.44], part: 'metal', band: 'ring' },
        { to: [0.009, r * 0.42], r: 0.002, part: 'metal' },
        { to: [0.009, r * 0.34], r: 0.002, part: 'metal' },
        { to: [0.005, r * 0.32], part: 'metal' },
        { to: [0.0175, 0], bulge: r * 0.085, part: gem ? 'gem' : 'metal' },
      ],
      fine,
    ),
    -1,
  );

function studRow(b: Builder, half: number, y: number, z: number, facing: number, r: number, every: number) {
  const n = Math.max(6, Math.round((half * 2) / every));
  const dome = RIVET(r)(2);
  for (let i = 0; i < n; i++) b.turned(dome, V(-half + ((i + 0.5) * half * 2) / n, y, z), V(0, 0, facing), b.fine * 2 + 6);
}

/** Brass plates at the four corners of a front, each held by a rivet. */
function cornerPlates(b: Builder, half: number, z: number, facing: number, y0: number, y1: number) {
  const arm = 0.075, w = 0.02;
  for (const sx of [-1, 1])
    for (const [y, sy] of [
      [y0, 1],
      [y1, -1],
    ]) {
      b.block('metal', w, arm, 0.006, [z, y + (sy * arm) / 2], 0, sx * (half - w / 2));
      b.block('metal', arm, w, 0.006, [z, y + (sy * w) / 2], 0, sx * (half - arm / 2));
      b.turned(RIVET(0.007)(2), V(sx * (half - w / 2), y + (sy * w) / 2, z + facing * 0.002), V(0, 0, facing), b.fine * 2 + 6);
    }
}

/** The rack of a player across the table or beside you, in that seat's own frame. */
export function oppRack(R: OppShape, plan: RackPlan, fine: Fine): RackMeshes {
  const b = new Builder(fine, plan.second);
  const half = R.length / 2;
  const up = (z: number): P2 => [z, R.shelfY + (z - R.shelfZ) * Math.tan(R.slope)];
  const zi = R.z0 - 0.01, zo = R.z1 + 0.014, lip = R.shelfY + 0.035;
  const front = FRONT(zi, 1), back = FRONT(zo, -1);
  const runs = moulding(
    [zi, 0],
    [
      ...front,
      ...bead([zi, 0.4545], [zi, 0.4695], 0.0065, plan.studs),
      { to: [zi, lip], r: 0.011, part: 'second' },
      { to: [R.shelfZ - 0.006, lip], r: 0.007, part: 'second' },
      { to: up(R.shelfZ) },
      { to: up(R.shelfZ + 0.01) },
      { to: up(R.shelfZ + 0.121), band: 'ledge' },
      { to: up(R.shelfZ + 0.134) },
      { to: up(R.stepZ - 0.024), part: 'lining' },
      { to: up(R.stepZ - 0.012) },
      { to: [R.stepZ, R.stepY], bulge: 0.004, part: 'metal' },
      { to: [zo - 0.034, R.stepY] },
      { to: [zo - 0.026, R.stepY], part: 'metal' },
      { to: [zo, R.stepY], r: 0.014 },
      { to: [zo, R.stepY - 0.05] },
      { to: [zo, R.stepY - 0.062], bulge: 0.0055, part: 'metal' },
      { to: [zo, 0.422] },
      ...backwards([zo, 0], back),
    ],
    fine,
  );
  b.sweep(lightUp(runs), half);
  if (plan.studs) {
    studRow(b, half, 0.462, zi, -1, 0.0145, 0.2);
    cornerPlates(b, half - 0.002, zi + 0.021, -1, 0.1, 0.39);
  }
  const outline = moulding(
    [zi - 0.012, 0],
    [
      { to: [zi - 0.012, 0.538], r: 0.03 },
      { to: [R.shelfZ + 0.03, 0.538], r: 0.05 },
      { to: [R.stepZ - 0.02, R.stepY + 0.036], r: 0.12 },
      { to: [zo + 0.012, R.stepY + 0.036], r: 0.03 },
      { to: [zo + 0.012, 0] },
    ],
    fine,
  );
  lightUp(outline);
  const mid: P2 = [(R.z0 + R.z1) / 2, 0.3];
  for (const sx of [-1, 1]) {
    b.cheek(outline, half - 0.002, sx, plan.castCheeks ? 'metal' : 'cheek', mid, 0.7);
    b.turned(MEDALLION(0.07, plan.gem, fine), V(sx * (half + 0.0455), mid[1], mid[0]), V(sx, 0, 0), fine * 10);
  }
  return finish(b);
}

export interface HandShape {
  /** Where the ledge in front of your hand starts, how high it is there, and how it leans toward you. */
  ledge: { z0: number; y0: number; tilt: number } | null;
  /** The base your tiles stand on. */
  z0: number;
  z1: number;
  top: number;
  /** Where the tiles' backs meet it. */
  back: number;
  /** The board they lean on: how high and thick it is, where its middle is, how it leans. */
  rest: { h: number; t: number; at: P2; lean: number };
  length: number;
}

/** Your own rack: a ledge for your sets, a base and a board for your hand, and a rail on your side. */
export function handRack(H: HandShape, plan: RackPlan, fine: Fine): RackMeshes {
  const b = new Builder(fine, plan.second);
  const half = H.length / 2;
  const railD = 0.075, rail = H.top - 0.01 + 0.12, zr = H.z1 - railD;
  b.sweep(
    lightUp(
      moulding(
        [H.z0, 0],
        [
          { to: [H.z0, H.top], r: 0.014 },
          { to: [H.back + 0.012, H.top] },
          { to: [zr - 0.012, H.top], part: 'lining' },
          { to: [zr, H.top], r: 0.004 },
          { to: [zr, rail], r: 0.014, part: 'second' },
          { to: [zr + 0.031, rail], part: 'second' },
          { to: [zr + 0.044, rail], bulge: 0.0045, part: 'metal' },
          { to: [H.z1, rail], r: 0.016, part: 'second' },
          ...(plan.studs
            ? ([{ to: [H.z1, 0.06], part: 'second' }] as Step[])
            : ([
                { to: [H.z1, 0.146], part: 'second' },
                { to: [H.z1, 0.07], band: 'ledge', down: true, part: 'second' },
                { to: [H.z1, 0.06], part: 'second' },
              ] as Step[])),
          { to: [H.z1 + 0.01, 0.048], bulge: -0.003 },
          { to: [H.z1 + 0.01, 0] },
        ],
        fine,
      ),
    ),
    half,
  );
  if (plan.studs) studRow(b, half, 0.112, H.z1, 1, 0.0155, 0.2);
  b.block('wood', H.length - 0.004, H.rest.h, H.rest.t, H.rest.at, H.rest.lean);

  const L = H.ledge;
  const outline: Step[] = [];
  let start: P2;
  let mid: P2 = [(H.z0 + H.z1) / 2, 0.1];
  if (L) {
    const at = (z: number): P2 => [z, L.y0 - (z - L.z0 - 0.03) * Math.tan(L.tilt)];
    const zi = L.z0 - 0.01, zb = H.z0 + 0.02, lip = at(zb - 0.05);
    b.sweep(
      lightUp(
        moulding(
          [zi, 0],
          [
            ...FRONT(zi, 1),
            ...bead([zi, 0.4445], [zi, 0.4595], 0.0065, plan.studs),
            { to: [zi, L.y0], r: 0.014, part: 'second' },
            { to: [L.z0 + 0.03, L.y0], part: 'second' },
            { to: at(L.z0 + 0.04) },
            { to: at(L.z0 + 0.151), band: 'ledge', down: true },
            { to: at(L.z0 + 0.164) },
            { to: at(zb - 0.064), part: 'lining' },
            { to: lip, r: 0.003 },
            { to: [lip[0] + 0.004, lip[1] + 0.045], r: 0.009 },
            { to: [lip[0] + 0.02, lip[1] + 0.045] },
            { to: [lip[0] + 0.032, lip[1] + 0.045], bulge: 0.004, part: 'metal' },
            { to: [zb, lip[1] + 0.045], r: 0.012 },
            { to: [zb, 0] },
          ],
          fine,
        ),
      ),
      half,
    );
    if (plan.studs) {
      studRow(b, half, 0.452, zi, -1, 0.0145, 0.2);
      cornerPlates(b, half - 0.002, zi + 0.021, -1, 0.1, 0.39);
    }
    start = [zi - 0.012, 0];
    outline.push({ to: [zi - 0.012, L.y0 + 0.032], r: 0.03 }, { to: [L.z0 + 0.06, L.y0 + 0.032], r: 0.05 }, { to: [zb + 0.004, lip[1] + 0.066], r: 0.045 }, { to: [zb + 0.05, rail + 0.036], r: 0.05 });
    mid = [(zi + zb) / 2, 0.25];
  } else {
    start = [H.z0 - 0.012, 0];
    outline.push({ to: [H.z0 - 0.012, H.top + 0.05], r: 0.03 }, { to: [H.z0 + 0.12, rail + 0.036], r: 0.06 });
  }
  outline.push({ to: [H.z1 + 0.022, rail + 0.036], r: 0.03 }, { to: [H.z1 + 0.022, 0] });
  const ring = lightUp(moulding(start, outline, fine));
  for (const sx of [-1, 1]) {
    b.cheek(ring, half - 0.002, sx, plan.castCheeks ? 'metal' : 'cheek', mid, L ? 0.6 : 0.45);
    b.turned(MEDALLION(L ? 0.06 : 0.045, plan.gem, fine), V(sx * (half + 0.0455), mid[1], mid[0]), V(sx, 0, 0), fine * 10);
  }
  return finish(b);
}
