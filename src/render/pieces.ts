// The small things that lie among the tiles: the wind disc, the pointer over the newest discard, the wall's tokens,
// count chips, riichi sticks and the coins of a purse. All are turned or cast in the table's own metal, with jade,
// enamel or bone set into it, and share one material and one sheet of drawings (scripts/table/pieces.py).

import * as THREE from 'three';
import { FLAT_IOR, noLampInTops } from './polish';
import { Stock, lightUp, walk, type P2, type Run, type Step } from './moulding';
import { TABLE_DRESSES } from './tableDress';
import { ORNAMENT_HEAD, SHEET, blankSheet, useSheet } from './tableOrnament';
import { STUFF_HEAD, stuffNoise } from './tileStuff';

/** What a spot is made of, by the number its shader knows it by. `lamp` lights up for whose turn it is; `milled` is a coin's edge. */
const GROUND = { metal: 0, enamel: 1, stone: 2, bone: 3, lamp: 4, milled: 5 } as const;

/** The strips on the first square of the sheet, a quarter turn of the wind disc each: from where, how long, how deep, in units of the sheet. */
export const STRIPS = { track: [0, 326 / SHEET, 124 / SHEET], rim: [128 / SHEET, 454 / SHEET, 38 / SHEET], stick: [176 / SHEET, 461 / SHEET, 38 / SHEET] } as const;
/** The other squares, and how many cells lie along their sides. */
export const WINDS = { square: 1, cells: 2 },
  SIGNS = { square: 2, cells: 4 },
  COINS = { square: 3, cells: 2 };
/** The order of the signs: E S W N, 2 to 9 and an arrow that points away from its foot. */
export const SIGN = 'ESWN23456789^';

/** The middle of cell n of a square. */
const cell = (of: { cells: number }, n: number): P2 => [((n % of.cells) + 0.5) / of.cells, (Math.floor(n / of.cells) + 0.5) / of.cells];

/** Stands for the middle of the wind disc where a seat is asked for. */
const MIDDLE = 4;

interface Drawing {
  square: number;
  /** Where on the square a spot lies: x to the right and z toward the reader from the piece's middle, r away from it, t (0 to 1) through a quarter turn. */
  at: (x: number, z: number, r: number, t: number) => P2;
  /** It stands out (1), lies flush (0) or is cut in (-1). */
  relief: -1 | 0 | 1;
}

interface Turn extends Step {
  of: keyof typeof GROUND;
  art?: Drawing;
}

/** Everything a piece knows of itself. `art`: where on the sheet, and which square. `made`: its ground, its relief, how much light reaches it (what passes 1 it gives itself), whose seat. */
const stock = () => new Stock({ art: 3, made: 4 });
const UP = new THREE.Vector3(0, 1, 0);

interface Place {
  /** Its middle. */
  at?: THREE.Vector3;
  /** Which way its foot faces, as an angle round the table from the player's side. */
  facing?: number;
  seat?: number;
  /** Ridges on a milled edge. */
  ridges?: number;
  /** Light it gives by itself. */
  lift?: number;
  size?: number;
}

/** Turns a cross-section round an upright axis, in quarters, so that a strip of drawing starts afresh in each. */
function turn(S: Stock, runs: Run<Turn>[], flats: number, { at = new THREE.Vector3(), facing = 0, seat = -1, ridges = 0, lift = 0, size = 1 }: Place = {}) {
  const n = Math.max(3, Math.round(flats / 4));
  for (const { step, is, spots } of runs) {
    const art = is === 'corner' ? undefined : step.art;
    for (let q = 0; q < 4; q++) {
      const rows: number[][] = [];
      for (let i = 0; i <= n; i++) {
        const a = ((q + i / n) * Math.PI) / 2, x = Math.sin(a), z = Math.cos(a);
        const out = new THREE.Vector3(Math.sin(facing + a), 0, Math.cos(facing + a));
        // Along a strip each half belongs to the seat at its end, whose lamp may light it.
        const whose = art?.square === 0 ? (i / n < 0.5 ? q : (q + 1) % 4) : seat;
        rows.push(
          spots.map((p) => {
            const [u, v] = art ? art.at(x * p.z, z * p.z, p.z, i / n) : step.of === 'milled' ? [((q + i / n) * ridges) / 4, p.y * 40] : [0, 0];
            return S.spot(
              out.clone().multiplyScalar(p.z * size).addScaledVector(UP, p.y * size).add(at),
              out.clone().multiplyScalar(p.nz).addScaledVector(UP, p.ny).normalize(),
              [u, v, art ? art.square : -1],
              [GROUND[step.of], art?.relief ?? 0, p.light + lift, whose],
            );
          }),
        );
      }
      for (let i = 0; i < n; i++) for (let j = 0; j < spots.length - 1; j++) S.quad(rows[i][j], rows[i + 1][j], rows[i + 1][j + 1], rows[i][j + 1]);
    }
  }
}

// ------------------------------------------------------------ the wind disc

const DISC = {
  /** How far out the winds stand, and how wide the plate is that each stands on. */
  winds: 0.403,
  plate: 0.1065,
  /** The lamps in the outer ring: how far out, how long and how wide (half of each). */
  lamps: 0.569,
  lampLong: 0.256,
  lampWide: 0.0255,
} as const;

/** Its foot stands on y 0. The seat on the player's side is the first; the others follow to the right. */
function discGeometry(fine: number) {
  const S = stock();
  const flats = [0, 48, 72, 96, 128][fine] ?? 96;
  const middle: Drawing = { square: WINDS.square, at: (x, z) => [0.25 + x, 0.25 + z], relief: -1 };
  const track: Drawing = { square: 0, at: (_x, _z, r, t) => [t * STRIPS.track[1], STRIPS.track[0] + r - 0.282], relief: 1 };
  const rim: Drawing = { square: 0, at: (_x, _z, r, t) => [t * STRIPS.rim[1], STRIPS.rim[0] + r - 0.5319], relief: -1 };
  const body = lightUp(
    walk<Turn>(
      [0, 0.078],
      [
        { to: [0.25, 0.052], bulge: 0.0065, of: 'stone' },
        { to: [0.2535, 0.046], of: 'metal' },
        { to: [0.2835, 0.046], bulge: 0.013, of: 'metal' },
        { to: [0.2845, 0.031], of: 'metal' },
        { to: [0.5215, 0.031], of: 'enamel', art: track },
        { to: [0.5215, 0.0385], of: 'metal' },
        { to: [0.532, 0.0385], bulge: 0.0045, of: 'metal' },
        { to: [0.606, 0.0385], of: 'metal', art: rim },
        { to: [0.634, 0.036], bulge: 0.012, of: 'metal' },
        { to: [0.6435, 0.0145], bulge: -0.006, of: 'metal' },
        { to: [0.66, 0.0125], r: 0.002, of: 'metal' },
        { to: [0.66, 0], of: 'milled' },
      ],
      fine,
    ),
    0,
  );
  body[0].step = { ...body[0].step, art: middle };
  turn(S, body.slice(0, 1), flats, { seat: MIDDLE });
  turn(S, body.slice(1), flats, { ridges: 160 });
  for (let q = 0; q < 4; q++) {
    const a = (q * Math.PI) / 2;
    const down = new THREE.Vector3(Math.sin(a), 0, Math.cos(a)), right = new THREE.Vector3(Math.cos(a), 0, -Math.sin(a));
    // The plate its wind stands on. Which wind that is, the shader looks up.
    const [cx, cy] = cell(SIGNS, 0);
    const plate = lightUp(
      walk<Turn>(
        [0, 0.035],
        [
          { to: [DISC.plate, 0.035], of: 'enamel', art: { square: SIGNS.square, at: (x, z) => [cx + x, cy + z], relief: 1 } },
          { to: [DISC.plate + 0.013, 0.033], bulge: 0.0068, of: 'metal' },
        ],
        fine,
      ),
      0.03,
    );
    turn(S, plate, Math.round(flats * 0.42), { at: down.clone().multiplyScalar(DISC.winds), facing: a, seat: q });
    // Its lamp: a bar of glass bent to the ring, its ends round.
    const long = 26, wide = 6;
    const rows: number[][] = [];
    const spot = (s: number, k: number) => {
      const from = Math.max(0, Math.abs(s) - (DISC.lampLong - DISC.lampWide)), w = Math.sqrt(Math.max(0, DISC.lampWide ** 2 - from ** 2));
      const b = (k * Math.PI) / 2, r = DISC.lamps + Math.sin(b) * w, t = s / DISC.lamps;
      const h = 0.0375 + 0.0115 * (w / DISC.lampWide) * Math.cos(b);
      return new THREE.Vector3().addScaledVector(down, r * Math.cos(t)).addScaledVector(right, r * Math.sin(t)).setY(h);
    };
    for (let i = 0; i <= long; i++) {
      // More of them near the ends, where it is round.
      const k = (i / long) * 2 - 1, s = Math.sin((k * Math.PI) / 2) * DISC.lampLong * 0.9995;
      rows.push(
        Array.from({ length: wide + 1 }, (_, j) => {
          const c = (j / wide) * 2 - 1, d = 1e-3;
          const along = spot(Math.min(s + d, DISC.lampLong * 0.9995), c).sub(spot(Math.max(s - d, -DISC.lampLong * 0.9995), c));
          const across = spot(s, Math.min(1, c + d)).sub(spot(s, Math.max(-1, c - d)));
          const nor = across.cross(along).normalize();
          if (!(nor.lengthSq() > 0.5)) nor.copy(UP);
          if (nor.y < 0) nor.negate();
          return S.spot(spot(s, c), nor, [s / DISC.lampLong, c, -1], [GROUND.lamp, 0, 1, q]);
        }),
      );
    }
    for (let i = 0; i < long; i++) for (let j = 0; j < wide; j++) S.quad(rows[i][j], rows[i + 1][j], rows[i + 1][j + 1], rows[i][j + 1]);
  }
  return S.geometry();
}

// ------------------------------------------------------------ pointer, tokens, chips, sticks, coins

/** A plumb bob: a brass point under a drop of jade. Its point is at the origin; it gives a little light of its own, to be found at a glance. */
export function pointerGeometry(fine: number) {
  const S = stock();
  const bob = lightUp(
    walk<Turn>(
      [0, 0.302],
      [
        { to: [0.0065, 0.266], by: [[0.0085, 0.296], [0.0145, 0.283]], of: 'metal' },
        { to: [0.0185, 0.262], of: 'metal' },
        { to: [0.0185, 0.253], bulge: 0.004, of: 'metal' },
        { to: [0.036, 0.133], by: [[0.034, 0.24], [0.0555, 0.209], [0.0615, 0.178], [0.053, 0.15]], of: 'stone' },
        { to: [0.0405, 0.132], of: 'metal' },
        { to: [0.0405, 0.118], bulge: 0.0062, of: 'metal' },
        { to: [0.031, 0.113], of: 'metal' },
        { to: [0, 0], by: [[0.0295, 0.09], [0.0175, 0.043]], of: 'metal' },
      ],
      fine,
    ),
    -1,
  );
  turn(S, bob, 24 + fine * 4, { lift: 0.55 });
  return S.geometry();
}

/** A disc like a coin: its rim, and a face sunk inside it. `heart`: a stone in its middle. */
const COIN = (r: number, h: number, of: Turn['of'], art: Drawing, heart?: number): Turn[] => [
  ...(heart ? ([{ to: [heart, h * 0.92], bulge: heart * 0.16, of: 'stone' }, { to: [heart * 1.12, h * 0.94], bulge: h * 0.12, of: 'metal' }, { to: [heart * 1.16, h * 0.8], of: 'metal' }] as Turn[]) : []),
  { to: [r * 0.87, h * 0.8], of, art },
  { to: [r * 0.965, h * 0.86], bulge: r * 0.035, of: 'metal' },
  { to: [r, h * 0.7], r: h * 0.1, of: 'metal' },
  { to: [r, 0], of: 'milled' },
];

/** The face of coin n, whose drawing fills a circle r wide. */
const face = (n: number, r: number, relief: Drawing['relief']): Drawing => {
  const [cx, cy] = cell(COINS, n);
  const k = 0.25 / r;
  return { square: COINS.square, at: (x, z) => [cx + x * k, cy + z * k], relief };
};

const FRONT = 0, BACK = 1, PART = 2, PURSE = 3;

/** Tokens set down on the wall: where the live wall begins, where it ends, and the part that is marked. */
export function tokenGeometry(which: 'front' | 'back' | 'seg', r: number, h: number, fine: number) {
  const S = stock();
  const n = { front: FRONT, back: BACK, seg: PART }[which];
  const steps = COIN(r, h, which === 'seg' ? 'bone' : 'metal', face(n, r, which === 'seg' ? 0 : 1), which === 'front' ? r * 0.34 : undefined);
  turn(S, lightUp(walk<Turn>([0, which === 'front' ? h * 1.18 : h * 0.8], steps, fine), 0), 24 + fine * 6, { ridges: 40 });
  return S.geometry();
}

/** A coin of a purse, as one of many: few triangles. */
export function purseCoinGeometry(r: number, h: number) {
  const S = stock();
  turn(S, lightUp(walk<Turn>([0, h * 0.42], [{ to: [r * 0.88, h * 0.42], of: 'metal', art: face(PURSE, r, 1) }, { to: [r * 0.93, h * 0.5], of: 'metal' }, { to: [r, h * 0.44], of: 'metal' }, { to: [r, -h * 0.5], of: 'milled' }], 2), -1), 32, { ridges: 48 });
  return S.geometry();
}

/** A yuanbao: a boat of gold with its ends turned up and a dome amidships, 0.23 long, standing on y 0. */
export function ingotGeometry() {
  // Ovals from the foot up to the rim, in over it, down to the deck and up the dome: length, width, height, how far the ends rise, and how much light gets there.
  const OVALS = [
    [0, 0, 0, 0, 0.5], [0.034, 0.02, 0, 0, 0.5], [0.041, 0.026, 0.004, 0.002, 0.6], [0.056, 0.037, 0.02, 0.012, 0.85], [0.071, 0.044, 0.035, 0.032, 1], [0.079, 0.0465, 0.042, 0.046, 1], [0.0785, 0.045, 0.0455, 0.049, 1],
    [0.074, 0.0415, 0.044, 0.045, 0.95], [0.062, 0.036, 0.036, 0.022, 0.7], [0.043, 0.031, 0.033, 0.006, 0.45], [0.0365, 0.029, 0.0365, 0.001, 0.5], [0.031, 0.0255, 0.049, 0, 0.85], [0.018, 0.015, 0.0575, 0, 1], [0, 0, 0.06, 0, 1],
  ] as const;
  const N = 28;
  const g = new THREE.BufferGeometry();
  const pos: number[] = [], made: number[] = [], idx: number[] = [];
  OVALS.forEach(([a, b, y, rise, light], j) => {
    for (let i = 0; i < N; i++) {
      const t = (i / N) * Math.PI * 2, c = Math.cos(t);
      pos.push(a * c, y + rise * Math.abs(c) ** 2.6, b * Math.sin(t));
      made.push(GROUND.metal, 0, light, -1);
      if (!j) continue;
      const p = (j - 1) * N + i, q = (j - 1) * N + ((i + 1) % N);
      idx.push(p, p + N, q, q, p + N, q + N);
    }
  });
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  g.setAttribute('art', new THREE.Float32BufferAttribute(pos.map((_, i) => (i % 3 === 2 ? -1 : 0)), 3));
  g.setAttribute('made', new THREE.Float32BufferAttribute(made, 4));
  g.setIndex(idx);
  g.computeVertexNormals();
  g.scale(1.45, 1.45, 1.45);
  return g;
}

/** A chip one unit wide from its middle to its edge, lying on y 0: an arrow that points along -z, or a number that reads from +z. */
export function chipGeometry(sign: number | 'arrow', fine: number) {
  const S = stock();
  const [cx, cy] = cell(SIGNS, SIGN.indexOf(sign === 'arrow' ? '^' : String(sign)));
  const art: Drawing = { square: SIGNS.square, at: (x, z) => [cx + x * 0.118, cy + z * 0.118], relief: 1 };
  turn(S, lightUp(walk<Turn>([0, 0.13], [{ to: [0.8, 0.13], of: 'enamel', art }, { to: [0.96, 0.14], bulge: 0.07, of: 'metal' }, { to: [1, 0.09], r: 0.02, of: 'metal' }, { to: [1, 0], of: 'metal' }], fine), 0), 28 + fine * 4, { lift: 0.25 });
  return S.geometry();
}

/** A riichi stick, lying along x on y 0: bone, with one round pit painted red. */
export function stickGeometry(long: number, high: number, wide: number, fine: number) {
  const S = stock();
  // A flat bar with round edges and round ends: rounded rectangles laid on one another.
  const r = high * 0.42, n = fine * 2;
  const ring = (inset: number, y: number, up: number) => {
    const out: number[] = [];
    for (let i = 0; i < n * 4; i++) {
      const q = Math.floor(i / n), a = ((q + (i % n) / (n - 1)) * Math.PI) / 2;
      const c = wide * 0.32, sx = q === 0 || q === 3 ? 1 : -1, sz = q < 2 ? 1 : -1;
      const x = sx * (long / 2 - c) + Math.cos(a) * (c - inset), z = sz * (wide / 2 - c) + Math.sin(a) * (c - inset);
      const flat = Math.sqrt(Math.max(0, 1 - up * up));
      const top = up > 0.999 && y > high / 2;
      out.push(S.spot(new THREE.Vector3(x, y, z), new THREE.Vector3(Math.cos(a) * flat, up, Math.sin(a) * flat), top ? [x + STRIPS.stick[1] / 2, STRIPS.stick[0] + STRIPS.stick[2] / 2 + z, 0] : [0, 0, -1], [GROUND.bone, top ? -1 : 0, 1, -1]));
    }
    return out;
  };
  const rings: number[][] = [ring(r * 0.6, 0, -0.6), ring(0, r, 0)];
  for (let i = 0; i <= fine; i++) {
    const a = ((i / fine) * Math.PI) / 2;
    rings.push(ring(r * (1 - Math.cos(a)), high - r + r * Math.sin(a), Math.sin(a)));
  }
  for (let k = 0; k < rings.length - 1; k++) for (let i = 0; i < n * 4; i++) S.quad(rings[k][i], rings[k][(i + 1) % (n * 4)], rings[k + 1][(i + 1) % (n * 4)], rings[k + 1][i]);
  const top = ring(r, high, 1);
  for (let i = 1; i < n * 4 - 1; i++) S.tri(top[0], top[i], top[i + 1]);
  return S.geometry();
}

/** The rim of the opening the tiles are swept into (machine.ts), `r` from its middle. */
export function holeRimGeometry(r: number, fine: number) {
  const S = stock();
  turn(S, lightUp(walk<Turn>([r - 0.012, 0], [{ to: [r - 0.012, 0.012], of: 'metal' }, { to: [r + 0.02, 0.012], bulge: 0.01, of: 'metal' }, { to: [r + 0.026, 0], of: 'metal' }], fine), 0), 48 + fine * 16);
  return S.geometry();
}

/** The column that lifts the disc, one unit high. */
export function columnGeometry(fine: number) {
  const S = stock();
  turn(S, walk<Turn>([0.13, 1], [{ to: [0.13, 0.12], of: 'metal' }, { to: [0.165, 0], of: 'metal' }], fine), 24 + fine * 8);
  return S.geometry();
}

// ------------------------------------------------------------ the material

/** The stone each table wears in its disc and pointer: dark enough for a gilded wind to read on it. Jade, where nothing is said. */
const JADE = ['#083726', '#1f7352'] as const;
const LAPIS = ['#0e1e58', '#28489c'] as const;
const STONES: Record<string, readonly [string, string]> = {
  'tokyo-night': LAPIS,
  ocean: ['#0c4257', '#2c8494'],
  'midnight-club': ['#3a1a5e', '#7a4aa8'],
  'dubai-gold': ['#0b4a52', '#218a8c'],
  'season-dubai': ['#5e1420', '#a33a3c'],
  'season-tokyo': LAPIS,
};

const f = (v: number) => v.toFixed(5);

const VERT_HEAD = /* glsl */ `
attribute vec3 art;
attribute vec4 made;
uniform vec4 uWinds;
uniform vec3 uNow;
varying vec3 vIn;
varying vec3 vInN;
varying vec3 vArt;
varying vec3 vMade;
varying vec2 vState;`;

const VERT = /* glsl */ `
vIn = position;
vInN = normal;
vArt = art;
vMade = made.xyz;
vState = vec2(0.0);
if (made.w > ${f(MIDDLE - 0.5)}) vArt.xy += vec2(mod(uNow.x, 2.0), floor(uNow.x * 0.5)) * 0.5;
else if (made.w > -0.5) {
  // Whose seat this is, which wind sits there, whether it is their turn and whether they deal.
  int q = int(made.w + 0.5);
  vState = vec2(abs(made.w - uNow.y) < 0.5 ? 1.0 : 0.0, abs(made.w - uNow.z) < 0.5 ? 1.0 : 0.0);
  if (art.z > 1.5) {
    if (uWinds[q] < -0.5) vArt.z = -1.0;
    else vArt.x += uWinds[q] * 0.25;
  }
}`;

const FRAG_HEAD = /* glsl */ `
varying vec3 vIn;
varying vec3 vInN;
varying vec3 vArt;
varying vec3 vMade;
varying vec2 vState;
uniform mat3 normalMatrix;
uniform vec3 uMetal;
uniform vec3 uPatina;
uniform float uAge;
uniform float uShine;
uniform float uOwn;
uniform vec3 uEnamel;
uniform vec3 uRed;
uniform vec3 uGreen;
uniform vec3 uStone[2];
uniform vec3 uBone[2];
uniform vec3 uLamp;
float pieceRough, pieceMetal, pieceCoat;
vec3 pieceBend, pieceGlow;
${STUFF_HEAD}
${ORNAMENT_HEAD}`;

const FRAG = /* glsl */ `{
  vec3 p = vIn, n = normalize(vInN), e = normalize(vViewPosition * normalMatrix);
  vec3 dx = dFdx(p), dy = dFdy(p), vx = dFdx(vViewPosition), vy = dFdy(vViewPosition);
  float px = sqrt(max(dot(dx, dx), dot(dy, dy)));
  vec2 gx = dFdx(vArt.xy), gy = dFdy(vArt.xy);
  float det = gx.x * gy.y - gx.y * gy.x;
  det = abs(det) < 1e-12 ? 1e-12 : det;
  // Which way the drawing runs over the piece, and how much of the world a unit of the sheet covers on it.
  vec3 T = (vy * gx.y - vx * gy.y) / det, B = (vx * gy.x - vy * gx.x) / det;
  float unit = max(length(T), 1e-4), texel = sqrt(max(dot(vx, vx), dot(vy, vy))) / unit * ${f(SHEET)};
  int of = int(vMade.x + 0.5);
  bool worked = vArt.z > -0.5;
  float relief = vMade.y, light = min(vMade.z, 1.0), lift = max(vMade.z - 1.0, 0.0) + uOwn, lit = vState.x;
  vec2 d = NOTHING;
  if (worked) d = orn(vec3(vArt.xy, floor(vArt.z + 0.5)), gx, gy);
  vec2 hill = edgeOf(d.x, gx, gy);
  float w = max(0.35, texel * 0.6), on = smoothstep(-w, w, d.x), close = 1.0 - smoothstep(1.6, 5.0, texel);
  int ink = clamp(int(d.y + 0.5), 0, 3);
  // The shoulders of the drawing, and the shade at its foot.
  float slope = (1.0 - clamp((d.x + 0.5) / 4.5, 0.0, 1.0)) * step(-0.5, d.x) * close, foot = exp(min(d.x, 0.0) / 2.5) * (1.0 - on);
  vec3 lean = (T * hill.x + B * hill.y) / unit * slope;
  // The metal: marks of the lathe that run round it, a cloud of handling, and what has gathered in its hollows.
  float far = length(p.xz);
  float rub = nz(vec3(far * 17.0, p.y * 17.0, 0.37), log2(max(1.0, px * 1088.0))).g - 0.5, cloud = nz(p * 0.9 + 0.2, 0.0).r - 0.5;
  float old = clamp(max(uAge * (0.25 + 1.3 * max(0.0, cloud)), uAge * smoothstep(0.8, 0.35, light)), 0.0, 1.0);
  vec3 bright = uMetal * (1.0 + rub * 0.12);
  vec3 c = mix(bright, uPatina, old);
  pieceBend = normalMatrix * (vec3(p.x, 0.0, p.z) / max(far, 1e-3)) * rub * 0.05;
  pieceRough = uShine * (1.0 + rub * 0.6) + old * 0.3;
  pieceMetal = 1.0 - old * 0.35;
  pieceCoat = 0.0;
  // Its own light comes from over the reader's left shoulder, so a small piece keeps its shape in the shade.
  float side = 0.5 + 0.5 * dot(n, vec3(-0.42, 0.56, 0.71)), own = lift * (0.12 + 0.9 * side * side);
  // What the lit lamp throws on the ring beside it.
  float beside = worked && vArt.z < 0.5 ? lit * exp(-min(vArt.x, (vArt.y < ${f(STRIPS.rim[0])} ? ${f(STRIPS.track[1])} : ${f(STRIPS.rim[1])}) - vArt.x) * 7.0) : 0.0;
  if (of == 5) {
    float phase = vArt.x * 6.28319, wide = max(abs(gx.x), abs(gy.x));
    pieceBend += normalize(T) * sin(phase) * 0.7 * (1.0 - smoothstep(0.15, 0.5, wide));
    c = mix(c, uPatina, (0.5 - 0.5 * cos(phase)) * 0.4);
    pieceGlow = c * own;
  } else if (of == 0) {
    if (worked && relief > 0.5) {
      // Struck: the ground lies lower, matted and dark, and what stands on it is rubbed bright.
      float dull = 1.0 - on;
      c = mix(c, uPatina, dull * (0.64 + 0.26 * foot));
      pieceRough += 0.06 + dull * 0.16;
      pieceBend -= lean * 1.1;
    } else if (worked) {
      // Engraved: a burin's cut.
      pieceBend += lean * 1.0;
      c = mix(c, uPatina, on * mix(0.55, 0.9, clamp(d.x / 3.0, 0.0, 1.0)));
      pieceRough += on * 0.2;
    }
    if (worked && ink == 2) {
      // A hole right through it.
      c = mix(c, vec3(0.004), on);
      pieceMetal *= 1.0 - on;
      pieceRough = mix(pieceRough, 1.0, on);
    }
    pieceGlow = c * own + uLamp * uMetal * beside * 0.3;
  } else {
    float l = log2(max(1.0, px * 160.0));
    pieceBend = vec3(0.0);
    pieceMetal = 0.0;
    pieceCoat = 1.0;
    pieceGlow = vec3(0.0);
    if (of == 1) {
      c = mix(uEnamel, uRed, vArt.z > 0.5 ? vState.y : 0.0) * (0.8 + 0.4 * nz(p * 2.3, l).r);
      pieceRough = 0.24;
      pieceGlow = uLamp * (lit * 0.018 * step(1.5, vArt.z) + beside * 0.03) + c * lift * 0.4;
    } else if (of == 2) {
      // Jade: clouds at the skin and further in, and light that comes back out of it.
      vec3 q = p * 1.1 + 0.21, r = refract(-e, n, 0.64);
      float deep = nzs(q * 1.3, l + 1.0).r * 0.5 + nzs((q + r * 0.12) * 0.9, l + 1.0).g * 0.5;
      c = mix(uStone[0], uStone[1], smoothstep(0.4, 0.66, deep)) * mix(0.55, 1.0, light);
      c = mix(c, uStone[1] * 1.9, lift * 0.6);
      pieceRough = 0.12;
      pieceGlow = c * (0.05 + 0.28 * pow(1.0 - abs(dot(n, e)), 2.0) + lift * 0.8);
    } else if (of == 3) {
      float grain = nz(vec3(p.x * 1.2, p.y * 11.0, p.z * 14.0), log2(max(1.0, px * 900.0))).g - 0.5;
      c = mix(uBone[0], uBone[1], clamp(0.35 + grain * 1.6 + cloud, 0.0, 1.0));
      pieceRough = 0.34;
      pieceCoat = 0.7;
    } else {
      // A lamp: glass, brightest along its middle when it is lit.
      c = mix(uStone[0] * 0.7, uLamp, lit);
      pieceRough = 0.1;
      pieceGlow = mix(uStone[1] * 0.05, uLamp * mix(0.75, 1.5, 1.0 - vArt.y * vArt.y), lit);
    }
    if (worked) {
      vec3 k = ink == 1 ? (of == 3 ? mix(bright, uPatina, 0.25) : mix(bright, vec3(1.0, 0.93, 0.78), 0.35)) : ink == 0 ? mix(bright, uPatina, 0.55) : ink == 2 ? uGreen : uRed;
      float hard = ink == 1 ? 0.6 : ink == 0 ? 0.78 : 0.0;
      // Gold leaf in stone has the light of the page, so that the wind reads in any room.
      vec3 leaf = ink == 1 && of != 3 ? k * (0.2 + 0.45 * lit) : vec3(0.0);
      c *= 1.0 - 0.45 * foot;
      c = mix(c, k, on);
      pieceMetal = mix(pieceMetal, hard, on);
      pieceRough = mix(pieceRough, ink < 2 ? 0.27 : 0.2, on);
      pieceCoat = mix(pieceCoat, ink < 2 ? 0.0 : 1.0, on);
      pieceGlow = mix(pieceGlow, leaf + bright * beside * 0.25, on);
      pieceBend += lean * relief * (relief < 0.0 ? -1.15 : -1.1);
    }
  }
  diffuseColor.rgb = c * mix(0.6, 1.0, light);
}`;

/** What the wind disc shows, by where the seats lie round the table: 0 the player's side, then to the right. */
export interface DiscState {
  /** Each side's wind, 0 to 3 for east, south, west, north; -1 where nobody sits. */
  winds: readonly [number, number, number, number];
  /** The round's wind. */
  round: number;
  dealer: number;
  /** Whose turn it is; -1 for nobody's. */
  turn: number;
}

/** What every piece is drawn with. */
function pieceMaterial(coated: boolean, uniforms: Record<string, THREE.IUniform>) {
  const m = new THREE.MeshPhysicalMaterial({ metalness: 1, clearcoat: coated ? 1 : 0, clearcoatRoughness: 0.05, envMapIntensity: 1.25, ior: FLAT_IOR });
  m.onBeforeCompile = (sh) => {
    Object.assign(sh.uniforms, uniforms);
    sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>' + VERT_HEAD).replace('#include <begin_vertex>', '#include <begin_vertex>' + VERT);
    sh.fragmentShader = sh.fragmentShader
      .replace('#include <common>', '#include <common>' + FRAG_HEAD)
      .replace('#include <map_fragment>', FRAG)
      .replace('#include <roughnessmap_fragment>', 'float roughnessFactor = clamp(pieceRough, 0.05, 1.0);')
      .replace('#include <metalnessmap_fragment>', 'float metalnessFactor = pieceMetal;')
      .replace('#include <normal_fragment_maps>', 'normal = normalize(normal + pieceBend);')
      .replace('#include <emissivemap_fragment>', '#include <emissivemap_fragment>\ntotalEmissiveRadiance += pieceGlow;')
      .replace('#include <lights_fragment_maps>', noLampInTops('pieceMetal'))
      .replace('#include <lights_physical_fragment>', '#include <lights_physical_fragment>\n#ifdef USE_CLEARCOAT\nmaterial.clearcoat *= pieceCoat;\n#endif');
  };
  m.customProgramCacheKey = () => 'pieces';
  return m;
}

/** The pieces of one table: their material, and what the wind disc shows. */
export class Pieces {
  readonly material: THREE.MeshPhysicalMaterial;
  /** The same for a purse: gold, whatever metal the table wears. */
  readonly gold: THREE.MeshPhysicalMaterial;
  /** How round their curves are. */
  readonly fine: number;
  private u;

  constructor(tier: 'low' | 'medium' | 'high', anisotropy: number) {
    this.fine = { low: 2, medium: 3, high: 4 }[tier];
    const u = (this.u = {
      uNoise: { value: stuffNoise() },
      uOrn: { value: blankSheet() as THREE.DataArrayTexture },
      uDrawn: { value: 1 },
      uWinds: { value: new THREE.Vector4(0, 1, 2, 3) },
      uNow: { value: new THREE.Vector3(0, -1, -1) },
      uMetal: { value: new THREE.Color() },
      uPatina: { value: new THREE.Color() },
      uAge: { value: 0 },
      uShine: { value: 0.2 },
      /** Light that all of a piece gives by itself. */
      uOwn: { value: 0 },
      uEnamel: { value: new THREE.Color() },
      uRed: { value: new THREE.Color('#a81f16') },
      uGreen: { value: new THREE.Color('#0f4a36') },
      uStone: { value: [new THREE.Color(), new THREE.Color()] },
      uBone: { value: [new THREE.Color('#f4ead4'), new THREE.Color('#dfcda6')] },
      uLamp: { value: new THREE.Color('#ffd48a') },
    });
    this.material = pieceMaterial(tier !== 'low', u);
    this.gold = pieceMaterial(tier !== 'low', { ...u, uMetal: { value: new THREE.Color('#f0be55') }, uPatina: { value: new THREE.Color('#2e1a02') }, uAge: { value: 0.12 }, uShine: { value: 0.2 }, uOwn: { value: 0.3 } });
    this.ready = useSheet('tables', 'pieces', anisotropy).then(
      (t) => {
        u.uOrn.value = t;
        return true;
      },
      () => false,
    );
  }

  /** Whether the drawings came; without them the disc shows its winds another way (WindDisc). */
  readonly ready: Promise<boolean>;

  /** Turns them in the metal of a table, with its stone. */
  wear(tableId: string) {
    const look = TABLE_DRESSES[tableId], stone = STONES[tableId] ?? JADE;
    this.u.uMetal.value.set(look.metal.c);
    this.u.uPatina.value.set(look.metal.patina);
    this.u.uAge.value = look.metal.age;
    this.u.uShine.value = look.metal.rough;
    this.u.uEnamel.value.set('#0b0a0d').lerp(new THREE.Color(look.cloth.c), 0.16);
    stone.forEach((c, i) => this.u.uStone.value[i].set(c));
  }

  show(s: DiscState) {
    this.u.uWinds.value.set(...s.winds);
    this.u.uNow.value.set(s.round, s.turn, s.dealer);
  }
}

/** The disc in the middle of the table: each side's wind, a red plate for the dealer's, a lamp for whose turn it is, and the round's wind in the stone. */
export class WindDisc {
  readonly group = new THREE.Group();
  private plain: { canvas: HTMLCanvasElement; tex: THREE.CanvasTexture } | null = null;
  private state: DiscState = { winds: [0, 1, 2, 3], round: 0, dealer: -1, turn: -1 };

  constructor(private pieces: Pieces) {
    const disc = new THREE.Mesh(discGeometry(pieces.fine), pieces.material);
    disc.receiveShadow = true;
    this.group.add(disc);
    void pieces.ready.then((ok) => ok || this.write());
  }

  show(s: DiscState) {
    this.state = s;
    this.pieces.show(s);
    if (this.plain) this.write();
  }

  /** The winds in the page's own letters, for when the drawings do not come. */
  private write() {
    if (!this.plain) {
      const canvas = document.createElement('canvas');
      canvas.width = canvas.height = 512;
      const tex = new THREE.CanvasTexture(canvas);
      tex.colorSpace = THREE.SRGBColorSpace;
      const m = new THREE.Mesh(new THREE.PlaneGeometry(1.04, 1.04).rotateX(-Math.PI / 2), new THREE.MeshBasicMaterial({ map: tex, transparent: true, depthWrite: false, toneMapped: false }));
      m.position.y = 0.082;
      m.renderOrder = 1;
      this.group.add(m);
      this.plain = { canvas, tex };
    }
    const g = this.plain.canvas.getContext('2d')!;
    const { winds, round, turn } = this.state;
    g.setTransform(1, 0, 0, 1, 0, 0);
    g.clearRect(0, 0, 512, 512);
    g.textAlign = 'center';
    g.textBaseline = 'middle';
    g.translate(256, 256);
    g.fillStyle = '#f0d9a4';
    g.font = '700 170px "Noto Serif SC", serif';
    g.fillText('東南西北'[round], 0, 0);
    g.font = '700 74px Cinzel, Georgia, serif';
    for (let q = 0; q < 4; q++) {
      g.fillStyle = q === turn ? '#fff0c4' : '#d9b878';
      if (winds[q] >= 0) g.fillText('ESWN'[winds[q]], 0, (DISC.winds / 1.04) * 512);
      g.rotate(-Math.PI / 2);
    }
    this.plain.tex.needsUpdate = true;
  }
}
