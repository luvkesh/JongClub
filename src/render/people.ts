// The regulars at the table (Mei, Rex, Hiro, Lucky, Amara), built by scripts/blender/people/ and published as
// public/models/people/NAME.person.json with a painted skin each. Hair and cloth share two grey pictures, which are dyed here.
//
// A figure is six draws at most: skin, eyes, hair with the lashes, cloth with everything hard that is worn, lenses, and the
// shadow of the hands on the table.
// Each corner carries how open it lies, how much of the lamp over the table it sees, how far it follows the head, and a number
// (hands: how red; hair: which lock; cloth: which of WEAR). There is no skeleton: the head turns about the top of the neck,
// lids and smiles are offsets, and breath moves the chest by where a point lies, so nothing that touches comes apart.

import * as THREE from 'three';
import type { AvatarSpec } from '../cosmetics/catalog';
import { castNameFor } from '../cosmetics/cast';
import { IRIS, aim, headOf, openings, type Eyeball, type Head, type Opening } from './gaze';
import { bytes, octets, shorts, triangles } from './packed';

type V3 = [number, number, number];
export interface PartFile {
  name: 'skin' | 'eyes' | 'hair' | 'cloth' | 'lens' | 'shade';
  n: number;
  tris: number;
  at: number;
  uv: number;
  blink?: [at: number, count: number];
  joy?: [at: number, count: number];
}
export interface PersonFile {
  name: string;
  eyes: Eyeball[];
  pivot: V3;
  /** The eyes are closed: `blink` opens them. */
  shut: boolean;
  step: number;
  parts: PartFile[];
  data: string;
}

const BASE = 'models/people/';
/** Table units to a metre of a seated figure, which is smaller than life beside the oversized tiles, and where it stands. */
const METRE = 2.92;

// ------------------------------------------------------------ what each one is dyed

/** What the cloth is cut from, in the order in which the builder numbers it. */
const WEAR = ['main', 'turn', 'tee', 'rib', 'button', 'hat', 'band', 'legs', 'shoe', 'metal', 'dark', 'stalk', 'jade', 'pearl', 'tie', 'fan'] as const;
export type Wear = (typeof WEAR)[number];
/** Layers of cloth.webp. */
const WEAVE = { twill: 0, knit: 1, rib: 2, jersey: 3, felt: 4, brocade: 5 } as const;
export interface Cloth {
  dye: string;
  weave?: keyof typeof WEAVE;
  /** Repeats of the weave to a metre. */
  fine?: number;
  rough?: number;
  /** The light that stands in the nap when it is seen along the surface. */
  nap?: number;
  metal?: number;
}
export interface Look {
  hair: string;
  roots: string;
  /** Lighter locks among the others. */
  streak: string;
  shine: number;
  iris: string;
  /** How much redder than green the skin is where the lips begin. */
  lips: number;
  /** How much of a smile there is when nothing has happened. */
  smile: number;
  /** How much of the iris shows between the lids when they look straight ahead (1: all of it). */
  open?: number;
  wear: Partial<Record<Wear, Cloth>>;
  tint?: number;
}

export const wool = (dye: string): Partial<Record<Wear, Cloth>> => ({ main: { dye, weave: 'twill', fine: 27, nap: 0.5 }, turn: { dye, weave: 'twill', fine: 27, nap: 0.5 }, button: { dye, rough: 0.32 } });
export const jumper = (dye: string, weave: 'knit' | 'rib', fine: number): Partial<Record<Wear, Cloth>> => ({ main: { dye, weave, fine, nap: 0.9 }, rib: { dye, weave: 'rib', fine: 26, nap: 0.9 } });
const SHARED: Record<Wear, Cloth> = {
  main: { dye: '#2c3550', weave: 'twill', fine: 26 },
  turn: { dye: '#2c3550', weave: 'twill', fine: 26 },
  tee: { dye: '#eae6de', weave: 'jersey', fine: 34, nap: 0.35 },
  rib: { dye: '#eae6de', weave: 'rib', fine: 60, nap: 0.35 },
  button: { dye: '#1b1614', rough: 0.3 },
  hat: { dye: '#4d3527', weave: 'felt', fine: 34, nap: 0.8 },
  band: { dye: '#9c7434', rough: 0.5, nap: 0.3 },
  legs: { dye: '#23211f', weave: 'twill', fine: 30, nap: 0.4 },
  shoe: { dye: '#16110e', rough: 0.35 },
  metal: { dye: '#e2b566', rough: 0.24, metal: 1 },
  dark: { dye: '#15130f', rough: 0.22, metal: 0.4 },
  stalk: { dye: '#5a3d24', weave: 'felt', fine: 40 },
  jade: { dye: '#3f8a63', rough: 0.2 },
  pearl: { dye: '#efe6da', rough: 0.22 },
  tie: { dye: '#2a2622', weave: 'rib', fine: 34, rough: 0.5, nap: 0.15 },
  fan: { dye: '#a3231c', weave: 'twill', fine: 90, rough: 0.5, nap: 0.5 },
};
/** Heavy silk: smooth, with a light of its own at the edges. */
export const silk = (dye: string, collar: string, sash: string): Partial<Record<Wear, Cloth>> => ({ main: { dye, weave: 'twill', fine: 66, nap: 0.7, rough: 0.56 }, turn: { dye: collar, weave: 'twill', fine: 66, nap: 0.6, rough: 0.56 }, tee: { dye: '#ece7dc', weave: 'twill', fine: 90, nap: 0.3, rough: 0.7 }, band: { dye: sash, weave: 'rib', fine: 40, nap: 0.4, rough: 0.6 }, legs: { dye: '#1f2a26', weave: 'twill', fine: 40, nap: 0.4 } });
/** A suit is worn with a shirt: its front and its collar are of one smooth cloth. */
export const suit = (dye: string, tie: string, shirt = '#eceae4'): Partial<Record<Wear, Cloth>> => ({ ...wool(dye), tee: { dye: shirt, weave: 'twill', fine: 90, nap: 0.2, rough: 0.8 }, rib: { dye: shirt, weave: 'twill', fine: 90, nap: 0.2, rough: 0.8 }, tie: { ...SHARED.tie, dye: tie } });
const LOOKS: Record<string, Look> = {
  mei: { hair: '#322016', roots: '#170d08', streak: '#52331f', shine: 1, iris: '#4e2a15', lips: 1.95, smile: 0.35, open: 0.84, wear: wool('#232a3f') },
  rex: { hair: '#b3aea6', roots: '#96918a', streak: '#d2cec6', shine: 0.55, iris: '#3a2013', lips: 2.15, smile: 0.18, wear: wool('#2f2d2b'), tint: 0.93 },
  hiro: { hair: '#241b17', roots: '#0f0b0a', streak: '#3a2a22', shine: 1.15, iris: '#3b2114', lips: 1.85, smile: 0.32, wear: { ...jumper('#e3d8c2', 'knit', 12), hat: { dye: '#c25f22', weave: 'felt', fine: 34, nap: 0.9 } } },
  lucky: { hair: '#2b1c14', roots: '#110a07', streak: '#4d3020', shine: 1.05, iris: '#4a2913', lips: 2.6, smile: 0.45, wear: { ...wool('#7f2f26'), hat: { dye: '#2e2622', weave: 'felt', fine: 34, nap: 0.7 } } },
  amara: { hair: '#8f8a83', roots: '#79746e', streak: '#b9b4ac', shine: 0.6, iris: '#4a2c1a', lips: 2.0, smile: 0.32, wear: jumper('#665d3c', 'rib', 15) },
  lau: { hair: '#a29d95', roots: '#827d76', streak: '#c9c5bd', shine: 0.55, iris: '#3a2214', lips: 2.2, smile: 0.35, open: 0.62, wear: suit('#4b372a', '#47191a') },
  vanessa: { hair: '#6b2a14', roots: '#3a150a', streak: '#96431f', shine: 1, iris: '#3d6a5a', lips: 2.1, smile: 0.25, wear: wool('#1a1a1e'), tint: 0.93 },
  greta: { hair: '#c39f68', roots: '#8f7047', streak: '#d3b27c', shine: 0.7, iris: '#3a5f92', lips: 1.75, smile: 0.32, open: 0.84, wear: jumper('#27503d', 'knit', 12) },
  dominic: { hair: '#15100d', roots: '#0b0807', streak: '#241b16', shine: 0.5, iris: '#2e1b10', lips: 2.9, smile: 0.4, open: 0.74, wear: { ...suit('#191d2c', '#6f5023'), hat: { dye: '#b58f56', weave: 'felt', fine: 34, nap: 0.9 }, band: { dye: '#2a2018', rough: 0.5, nap: 0.3 } } },
  sora: { hair: '#1c1512', roots: '#0c0908', streak: '#33261f', shine: 1.1, iris: '#331d11', lips: 1.9, smile: 0.25, open: 0.61, wear: silk('#2f5446', '#264438', '#8d7440') },
};

// ------------------------------------------------------------ files

export const get = (file: string) =>
  fetch(BASE + file).then((r) => (r.ok ? r : Promise.reject(new Error(`${file}: ${r.status}`))));

export function picture(file: string): Promise<HTMLImageElement> {
  return new Promise((ok, no) => new THREE.ImageLoader().load(BASE + file, ok, undefined, no));
}

/** The dots of a picture, `w` across. */
export function dots(img: HTMLImageElement, w = img.width, h = img.height): Uint8ClampedArray {
  const c = document.createElement('canvas');
  c.width = w;
  c.height = h;
  const g = c.getContext('2d', { willReadFrequently: true })!;
  g.drawImage(img, 0, 0, w, h);
  return g.getImageData(0, 0, w, h).data;
}

interface Shared {
  hair: THREE.DataTexture;
  cloth: THREE.DataArrayTexture;
}
let sharedP: Promise<Shared> | null = null, curlsP: Promise<THREE.DataTexture> | null = null;

/** A sheet of hair: colours on the left, where there is hair on the right. */
function strands(h: HTMLImageElement): THREE.DataTexture {
  const w = h.width / 2, n = h.height, a = dots(h), px = new Uint8Array(w * n * 4);
  for (let y = 0; y < n; y++)
    for (let x = 0; x < w; x++) {
      const from = (y * w * 2 + x) * 4, to = (y * w + x) * 4;
      px[to] = a[from];
      px[to + 1] = a[from + 1];
      px[to + 2] = a[from + 2];
      px[to + 3] = a[from + w * 4];
    }
  const t = new THREE.DataTexture(px, w, n, THREE.RGBAFormat);
  t.anisotropy = 4;
  t.minFilter = THREE.LinearMipmapLinearFilter;
  t.magFilter = THREE.LinearFilter;
  t.generateMipmaps = true;
  t.needsUpdate = true;
  return t;
}
/** Tight coils, which only curly heads use. */
export const coils = () => (curlsP ??= picture('curls.webp').then(strands));

/** The sheet of locks and the weaves, which every figure uses. */
function shared(): Promise<Shared> {
  sharedP ??= Promise.all([picture('hair.webp'), picture('cloth.webp')]).then(([h, c]) => {
    const hair = strands(h);
    // The weaves under one another; height on the left, tone on the right.
    const s = c.width / 2, layers = c.height / s, b = dots(c), rg = new Uint8Array(s * s * layers * 2);
    for (let y = 0; y < c.height; y++)
      for (let x = 0; x < s; x++) {
        rg[(y * s + x) * 2] = b[(y * s * 2 + x) * 4];
        rg[(y * s + x) * 2 + 1] = b[(y * s * 2 + x + s) * 4];
      }
    const cloth = new THREE.DataArrayTexture(rg, s, s, layers);
    cloth.format = THREE.RGFormat;
    cloth.wrapS = cloth.wrapT = THREE.RepeatWrapping;
    cloth.anisotropy = 4;
    cloth.minFilter = THREE.LinearMipmapLinearFilter;
    cloth.magFilter = THREE.LinearFilter;
    cloth.generateMipmaps = true;
    cloth.needsUpdate = true;
    return { hair, cloth };
  });
  sharedP.catch(() => (sharedP = null));
  return sharedP;
}

export interface Person extends Omit<PersonFile, 'parts' | 'data'> {
  parts: { name: PartFile['name']; geo: THREE.BufferGeometry }[];
  skin: THREE.Texture;
  /** What they are dyed, where that is only known once the parts are here. */
  look?: Look;
  /** The second sheet of hair, for a curly head. */
  coils?: THREE.Texture;
}

/** A part's plain numbers, before they become a geometry. */
export interface Raw {
  n: number;
  /** In steps. */
  places: Int16Array<ArrayBuffer>;
  /** Four to a corner, the last of them empty. */
  normal: Int8Array<ArrayBuffer>;
  uv: Float32Array<ArrayBuffer>;
  /** How open, how much of the lamp, how far it follows the head, and a number. */
  mix: Uint8Array<ArrayBuffer>;
  index: Uint16Array<ArrayBuffer> | Uint32Array<ArrayBuffer>;
  /** Four to a corner, in steps. */
  blink: Int16Array<ArrayBuffer>;
  joy: Int16Array<ArrayBuffer>;
}

/** Offsets that are written only for the corners that move. */
export function moves(buf: Uint8Array, n: number, list?: [at: number, count: number]): Int16Array<ArrayBuffer> {
  const all = new Int16Array(n * 4);
  if (list) {
    const [from, count] = list, which = shorts(buf, from, count, 1), by = shorts(buf, from + count * 2, count, 3);
    for (let j = 0, i = 0; j < count; j++) {
      i += which[j];
      for (let c = 0; c < 3; c++) all[i * 4 + c] = by[j * 3 + c];
    }
  }
  return all;
}

export function raw(buf: Uint8Array, p: PartFile): Raw {
  const { n, tris } = p, nr = octets(buf, p.at + n * 6, n, 3), normal = new Int8Array(n * 4), face = p.name === 'skin' || p.name === 'hair';
  for (let i = 0; i < n; i++) for (let k = 0; k < 3; k++) normal[i * 4 + k] = nr[i * 3 + k];
  return {
    n,
    places: shorts(buf, p.at, n, 3),
    normal,
    uv: Float32Array.from(shorts(buf, p.at + n * 9, n, 2), (v) => v * p.uv),
    mix: octets(buf, p.at + n * 13, n, 4),
    index: triangles(buf, p.at + n * 17, tris, n),
    blink: face ? moves(buf, n, p.blink) : new Int16Array(0),
    joy: face ? moves(buf, n, p.joy) : new Int16Array(0),
  };
}

/** A part's corners and triangles, in metres. */
export function built(name: PartFile['name'], r: Raw, step: number): THREE.BufferGeometry {
  const g = new THREE.BufferGeometry(), at = Float32Array.from(r.places, (v) => v * step);
  g.setAttribute('position', new THREE.BufferAttribute(at, 3));
  g.setAttribute('normal', new THREE.BufferAttribute(r.normal, 4, true));
  g.setAttribute('uv', new THREE.BufferAttribute(r.uv, 2));
  g.setAttribute('aMix', new THREE.BufferAttribute(r.mix, 4, true));
  g.setIndex(new THREE.BufferAttribute(r.index, 1));
  if (name === 'shade') {
    // Black, as much of it as the net says.
    const ink = new Uint8Array(r.n * 4);
    for (let i = 0; i < r.n; i++) ink[i * 4 + 3] = r.mix[i * 4];
    g.setAttribute('color', new THREE.BufferAttribute(ink, 4, true));
  }
  if (name === 'skin' || name === 'hair') {
    g.setAttribute('aBlink', new THREE.BufferAttribute(r.blink, 4));
    g.setAttribute('aJoy', new THREE.BufferAttribute(r.joy, 4));
  }
  if (name === 'skin') g.setAttribute('aSmile', new THREE.BufferAttribute(smiling(r.places, r.joy, r.normal, r.index), 4, true));
  if (name === 'hair') g.setAttribute('aAlong', new THREE.BufferAttribute(along(at, r.uv, r.index), 4, true));
  g.computeBoundingSphere();
  return g;
}

/** A face's normals once it smiles: cheeks that rise catch the light. Corners that share a place turn together. */
export function smiling(at: ArrayLike<number>, by: Int16Array, normal: Int8Array, index: ArrayLike<number>): Int8Array<ArrayBuffer> {
  const n = at.length / 3, same = new Int32Array(n), first = new Map<number, number>();
  for (let i = 0; i < n; i++) {
    const key = ((at[i * 3] + 32768) * 65536 + at[i * 3 + 1] + 32768) * 65536 + at[i * 3 + 2] + 32768;
    if (!first.has(key)) first.set(key, i);
    same[i] = first.get(key)!;
  }
  const normals = (k: number) => {
    const v = new Float32Array(n * 3), sum = new Float32Array(n * 3);
    for (let i = 0; i < n; i++) for (let c = 0; c < 3; c++) v[i * 3 + c] = at[i * 3 + c] + k * by[i * 4 + c];
    for (let j = 0; j < index.length; j += 3) {
      const a = index[j] * 3, b = index[j + 1] * 3, c = index[j + 2] * 3;
      const ux = v[b] - v[a], uy = v[b + 1] - v[a + 1], uz = v[b + 2] - v[a + 2], wx = v[c] - v[a], wy = v[c + 1] - v[a + 1], wz = v[c + 2] - v[a + 2];
      const x = uy * wz - uz * wy, y = uz * wx - ux * wz, z = ux * wy - uy * wx;
      for (let e = 0; e < 3; e++) {
        const o = same[index[j + e]] * 3;
        sum[o] += x;
        sum[o + 1] += y;
        sum[o + 2] += z;
      }
    }
    for (let o = 0; o < sum.length; o += 3) {
      const l = Math.hypot(sum[o], sum[o + 1], sum[o + 2]) || 1;
      for (let c = 0; c < 3; c++) sum[o + c] /= l;
    }
    return sum;
  };
  const still = normals(0), glad = normals(1), out = new Int8Array(n * 4);
  for (let i = 0; i < n; i++) {
    const o = same[i] * 3, x = normal[i * 4] / 127 + glad[o] - still[o], y = normal[i * 4 + 1] / 127 + glad[o + 1] - still[o + 1], z = normal[i * 4 + 2] / 127 + glad[o + 2] - still[o + 2];
    const l = 127 / (Math.hypot(x, y, z) || 1);
    out[i * 4] = Math.round(x * l);
    out[i * 4 + 1] = Math.round(y * l);
    out[i * 4 + 2] = Math.round(z * l);
  }
  return out;
}

/** Which way the strands run at each corner: where the picture's own up and down goes. */
function along(at: Float32Array, uv: Float32Array, index: ArrayLike<number>): Int8Array<ArrayBuffer> {
  const sum = new Float32Array(at.length), out = new Int8Array((at.length / 3) * 4);
  for (let i = 0; i < index.length; i += 3) {
    const [a, b, c] = [index[i], index[i + 1], index[i + 2]];
    // Lashes lie across their column of the sheet.
    const lash = uv[a * 2] > 7 / 8 && uv[a * 2] < 1, u = lash ? 1 : 0, v = 1 - u;
    const u1 = uv[b * 2 + u] - uv[a * 2 + u], u2 = uv[c * 2 + u] - uv[a * 2 + u], v1 = uv[b * 2 + v] - uv[a * 2 + v], v2 = uv[c * 2 + v] - uv[a * 2 + v];
    const s = Math.sign(u1 * v2 - u2 * v1);
    for (let k = 0; k < 3; k++) {
      const d = s * (u1 * (at[c * 3 + k] - at[a * 3 + k]) - u2 * (at[b * 3 + k] - at[a * 3 + k]));
      for (const j of [a, b, c]) sum[j * 3 + k] += d;
    }
  }
  for (let i = 0; i < at.length / 3; i++) {
    const l = Math.hypot(sum[i * 3], sum[i * 3 + 1], sum[i * 3 + 2]) || 1;
    for (let k = 0; k < 3; k++) out[i * 4 + k] = Math.round((sum[i * 3 + k] / l) * 127);
  }
  return out;
}

const people = new Map<string, Promise<Person>>();

/** One of the ten, from a file of their own. */
export function load(name: string): Promise<Person> {
  let p = people.get(name);
  if (!p) {
    p = Promise.all([get(`${name}.person.json`).then((r) => r.json() as Promise<PersonFile>), picture(`${name}-skin.webp`)]).then(([f, img]) => {
      const buf = bytes(f.data), skin = new THREE.Texture(img);
      skin.colorSpace = THREE.SRGBColorSpace;
      skin.flipY = false;
      skin.anisotropy = 8;
      skin.needsUpdate = true;
      const { data: _, parts, ...rest } = f;
      return { ...rest, skin, parts: parts.map((q) => ({ name: q.name, geo: built(q.name, raw(buf, q), f.step) })) };
    });
    people.set(name, p);
    p.catch(() => people.delete(name));
  }
  return p;
}

// ------------------------------------------------------------ light

/** What the table gives everyone who sits at it. */
export const TABLE_LIGHT = {
  /** The lamp over the table, in the room's units, and its colour. */
  uLamp: { value: new THREE.Vector3(0, 5.7, 0) },
  uLampColor: { value: new THREE.Color('#ffeedb').multiplyScalar(2.35) },
  /** What the lit cloth throws back up. */
  uBounce: { value: new THREE.Color('#d9cbb0').multiplyScalar(0.5) },
};

const MOVE = /* glsl */ `
#include <common>
attribute vec4 aMix;
uniform mat3 uHead;
uniform vec3 uPivot, uChest;
uniform float uBreath, uStep;
varying vec4 vMix;
#ifdef FACE
attribute vec3 aBlink, aJoy;
uniform float uBlink, uJoy;
uniform vec4 uBall[2];
uniform vec3 uAcross;
uniform vec2 uLids, uMid;
#endif
#ifdef SMILE
attribute vec3 aSmile;
#endif
`;
const TURN = /* glsl */ `
mat3 turn = mat3(1.0) + (uHead - mat3(1.0)) * aMix.z;
vec3 objectNormal = turn * normal;
#ifdef SMILE
objectNormal = turn * mix(normal, aSmile, uJoy);
#endif
`;
const GO = /* glsl */ `
vMix = aMix;
vec3 transformed = position;
#ifdef FACE
transformed += (aBlink * uBlink + aJoy * uJoy) * uStep;
// Lids lie on the eye and go up and down with it, the lower one half as far; its corners stay. Lashes go with their lid.
for (int i = 0; i < 2; i++) {
  vec3 q = transformed - uBall[i].xyz, was = (position - uBall[i].xyz) / uBall[i].w;
#ifdef SMILE
  float near = 1.0 - smoothstep(1.25, 2.1, length(was));
#else
  float near = aMix.w > 0.95 ? step(length(was), 2.4) : 0.0;
#endif
  near *= (1.0 - smoothstep(0.45, 1.0, abs(dot(was, uAcross)))) * step(0.0, was.z);
  float upper = smoothstep(-0.25, 0.25, was.y - uMid[i]), by = -uLids[i] * near * mix(0.5, mix(0.95, 0.5, saturate(uBlink)), upper);
  transformed += cross(uAcross, q) * sin(by) + cross(uAcross, cross(uAcross, q)) * (1.0 - cos(by));
}
#endif
transformed = turn * (transformed - uPivot) + uPivot;
vec3 lung = (position - uChest) / vec3(0.22, 0.20, 0.19);
transformed += uBreath * (vec3(lung.x * 0.0014, 0.0, 0.0042) * exp(-dot(lung, lung)) + vec3(0.0, 0.0026 * smoothstep(-0.10, 0.14, position.y - uChest.y), 0.0));
#ifdef WIRE
// The wire of a pair of glasses is never drawn thinner than a dot and a half: thinner, it would fall apart into dashes.
if (vWear.w > 0.0) {
  float dot_ = -(modelViewMatrix * vec4(transformed, 1.0)).z * 2.0 / (projectionMatrix[1][1] * uDots * length(modelViewMatrix[1].xyz));
  transformed += objectNormal * clamp(0.8 * dot_ - 0.0010, 0.0, 0.0012);
}
#endif
`;
/** The lamp's way to a point of the figure and its light there, and the cloth's glow from below. */
const LIT = /* glsl */ `
vec3 toLamp = (viewMatrix * vec4(uLamp, 1.0)).xyz + vViewPosition;
float lampFar = length(toLamp);
toLamp /= lampFar;
vec3 lampLight = uLampColor * (40.0 / (lampFar * lampFar)) * smoothstep(0.0, 1.0, vMix.y);
vec3 fromCloth = normalize((viewMatrix * vec4(normalize(vec3(uSeat.x * -0.55, -0.62, uSeat.y * -0.55)), 0.0)).xyz);
`;
const LIGHTS = /* glsl */ `
#include <lights_physical_pars_fragment>
uniform vec3 uLamp, uLampColor, uBounce;
uniform vec2 uSeat;
varying vec4 vMix;
`;

/** Eyes and cameras take most of a room's colour away from a face: what comes from all round is made a good part whiter. */
const CAST = (keep: number): Hook => [
  'lights_fragment_end',
  /* glsl */ `
#ifdef USE_ENVMAP
radiance = mix(vec3(dot(radiance, vec3(0.3, 0.59, 0.11))), radiance, ${keep.toFixed(2)});
#endif
irradiance = mix(vec3(dot(irradiance, vec3(0.3, 0.59, 0.11))), irradiance, ${keep.toFixed(2)});
iblIrradiance = mix(vec3(dot(iblIrradiance, vec3(0.3, 0.59, 0.11))), iblIrradiance, ${keep.toFixed(2)});
#include <lights_fragment_end>
`,
];

type Hook = [from: string, to: string];
interface Finish {
  vertex?: Hook[];
  fragment: Hook[];
  uniforms?: Record<string, THREE.IUniform>;
  defines?: Record<string, string | number>;
}

function finished<M extends THREE.Material>(m: M, key: string, u: Record<string, THREE.IUniform>, f: Finish): M {
  m.defines = { ...m.defines, ...f.defines };
  m.onBeforeCompile = (sh) => {
    Object.assign(sh.uniforms, TABLE_LIGHT, u, f.uniforms);
    const swap = (text: string, hooks: Hook[]) => hooks.reduce((t, [a, b]) => t.replace(`#include <${a}>`, b), text);
    sh.vertexShader = swap(sh.vertexShader, [...(f.vertex ?? []), ['common', MOVE], ['beginnormal_vertex', TURN], ['begin_vertex', GO]]);
    sh.fragmentShader = swap(sh.fragmentShader, [...f.fragment, ['lights_physical_pars_fragment', LIGHTS]]);
  };
  m.customProgramCacheKey = () => `person-${key}`;
  return m;
}

// ------------------------------------------------------------ skin

const SKIN: Finish = {
  defines: { FACE: '', SMILE: '' },
  fragment: [
    CAST(0.5),
    ['map_fragment', /* glsl */ `
vec4 paint = texture2D(map, vMapUv);
float nail = smoothstep(0.62, 0.85, vMix.w), rosy = min(vMix.w, 0.5) * 2.0 * (1.0 - nail);
diffuseColor.rgb = paint.rgb * mix(vec3(1.0), vec3(1.03, 0.80, 0.75), rosy) * mix(vec3(1.0), vec3(1.10, 0.92, 0.92), nail);
float lip = smoothstep(uLips, uLips * 1.15, paint.r / max(paint.g, 0.01)) * (1.0 - nail);
`],
    ['roughnessmap_fragment', 'float roughnessFactor = mix(mix(0.47, 0.36, lip), 0.26, nail);'],
    ['normal_fragment_maps', /* glsl */ `
vec3 smoothNormal = normal;
{
  // Pores, the lines of the lips and the hairs of the brows, as high as the picture says.
  vec2 dx = dFdx(vMapUv), dy = dFdy(vMapUv);
  vec2 rise = vec2(texture2D(map, vMapUv + dx).a, texture2D(map, vMapUv + dy).a) - paint.a;
  vec3 px = dFdx(-vViewPosition), py = dFdy(-vViewPosition), r1 = cross(py, normal), r2 = cross(normal, px);
  float area = dot(px, r1);
  normal = normalize(abs(area) * normal - sign(area) * (rise.x * r1 + rise.y * r2) * uRelief);
}
`],
    ['lights_physical_fragment', /* glsl */ `
#include <lights_physical_fragment>
material.specularColor = vec3(0.028);
`],
    ['lights_fragment_begin', /* glsl */ `
#include <lights_fragment_begin>
${LIT}
{
  // Light goes in, wanders and comes out redder a little way off: the edge of a shadow glows, and pores fill with it.
  float s = dot(smoothNormal, toLamp), d = dot(normal, toLamp);
  vec3 wide = vec3(0.34, 0.16, 0.10), n3 = vec3(mix(d, s, 0.85), mix(d, s, 0.5), mix(d, s, 0.3));
  vec3 soft = clamp((n3 + wide) / (1.0 + wide), 0.0, 1.0);
  soft *= mix(soft, vec3(1.0), 0.45);
  vec3 seen = pow(vec3(clamp(vMix.y, 0.0, 1.0)), vec3(0.75, 1.0, 1.12));
  vec3 lamp = lampLight / max(vMix.y, 0.02) * seen;
  if (vMix.y < 0.02) lamp *= 0.0;
  reflectedLight.directDiffuse += lamp * soft * BRDF_Lambert(material.diffuseColor);
  vec3 h = normalize(toLamp + geometryViewDir);
  float nh = saturate(dot(normal, h)), nv = saturate(dot(normal, geometryViewDir)) + 0.001, nl = saturate(d), vh = saturate(dot(geometryViewDir, h));
  float a1 = material.roughness * material.roughness, a2 = a1 * 0.36;
  float shine = 0.75 * D_GGX(a1, nh) * V_GGX_SmithCorrelated(a1, nl, nv) + 0.25 * D_GGX(a2, nh) * V_GGX_SmithCorrelated(a2, nl, nv);
  reflectedLight.directSpecular += lamp * nl * shine * F_Schlick(material.specularColor, 1.0, vh);
  float up = saturate(dot(smoothNormal, fromCloth) * 0.6 + 0.4);
  reflectedLight.indirectDiffuse += uBounce * up * up * BRDF_Lambert(material.diffuseColor) * 3.0;
}
`],
    ['aomap_fragment', /* glsl */ `
{
  float open = saturate(vMix.x);
  reflectedLight.indirectDiffuse *= pow(vec3(open), vec3(0.72, 1.0, 1.12));
  reflectedLight.indirectSpecular *= open * open * 0.8;
}
`],
  ],
};

// ------------------------------------------------------------ eyes

const EYES: Finish = {
  vertex: [
    ['uv_vertex', 'vEye = normal;\nvGaze = distance(position, uBall[0].xyz) < distance(position, uBall[1].xyz) ? uGaze[0] : uGaze[1];\n#include <uv_vertex>'],
    ['uv_pars_vertex', 'varying vec3 vEye, vGaze;\nuniform vec3 uGaze[2];\nuniform vec4 uBall[2];'],
  ],
  fragment: [
    CAST(0.5),
    ['map_pars_fragment', /* glsl */ `
varying vec3 vEye, vGaze;
uniform vec3 uIris;
uniform mat3 uHead, normalMatrix;
`],
    ['map_fragment', /* glsl */ `
vec3 eye = normalize(vEye), gaze = normalize(vGaze);
vec3 across = (eye - gaze * dot(eye, gaze)) * ${(0.483 / IRIS).toFixed(3)};
float out_ = length(across), px = fwidth(out_) + 0.004;
vec3 side = normalize(cross(vec3(0.0, 1.0, 0.0), gaze)), top = cross(gaze, side);
vec2 at = vec2(dot(across, side), dot(across, top));
float iris = 1.0 - smoothstep(0.478 - px, 0.488 + px, out_), pupil = 1.0 - smoothstep(0.176 - px, 0.186 + px, out_);
{
  float turnAt = atan(at.y, at.x);
  float fibre = 0.5 + 0.25 * sin(turnAt * 41.0 + 3.0 * sin(turnAt * 7.0) + out_ * 9.0) + 0.25 * sin(turnAt * 67.0 - 2.0 * sin(turnAt * 5.0));
  vec3 colour = uIris * mix(0.65, 1.5, fibre) * mix(1.5, 0.85, smoothstep(0.18, 0.40, out_));
  colour *= 1.0 - 0.88 * smoothstep(0.385, 0.478, out_);
  colour *= 1.0 - 0.45 * smoothstep(0.0, 0.42, at.y);
  vec3 white = mix(vec3(0.70, 0.62, 0.57), vec3(0.62, 0.40, 0.34), smoothstep(0.55, 1.0, abs(at.x)));
  diffuseColor.rgb = mix(white * (1.0 - 0.30 * smoothstep(0.62, 0.45, out_)), mix(colour, vec3(0.004), pupil), iris);
}
`],
    ['roughnessmap_fragment', 'float roughnessFactor = mix(0.16, 0.07, iris);'],
    ['normal_fragment_maps', 'normal = normalize(normalMatrix * (uHead * normalize(eye - gaze * 0.39 * (1.0 - smoothstep(0.44, 0.56, out_)))));'],
    ['lights_fragment_begin', /* glsl */ `
#include <lights_fragment_begin>
${LIT}
{
  vec3 ball = normalize(normalMatrix * (uHead * eye));
  // Under the clear front the iris is a shallow bowl: the light gathers on the side away from the lamp.
  float s = mix(dot(ball, toLamp), 0.55 - 0.9 * dot(normalize(normalMatrix * (uHead * (across + 0.0001))), toLamp) * out_, iris);
  reflectedLight.directDiffuse += lampLight * saturate(s * 0.75 + 0.25) * BRDF_Lambert(material.diffuseColor);
  vec3 h = normalize(toLamp + geometryViewDir);
  float a = pow2(max(material.roughness, 0.09)), nl = saturate(dot(normal, toLamp)), nv = saturate(dot(normal, geometryViewDir)) + 0.001;
  reflectedLight.directSpecular += lampLight * nl * 0.03 * D_GGX(a, saturate(dot(normal, h))) * V_GGX_SmithCorrelated(a, nl, nv);
  // The spark that makes an eye alive: the lit table, a little above and beside whoever looks.
  vec3 spark = normalize(geometryViewDir + vec3(-0.20, 0.34, 0.0));
  reflectedLight.directSpecular += uLampColor * smoothstep(0.988 - px * 0.05, 0.997, dot(normal, spark)) * 0.42 * smoothstep(0.05, 0.35, vMix.x);
  float up = saturate(dot(ball, fromCloth) * 0.6 + 0.4);
  reflectedLight.indirectDiffuse += uBounce * up * up * BRDF_Lambert(material.diffuseColor) * 3.0;
}
`],
    ['aomap_fragment', /* glsl */ `
{
  float open = saturate(vMix.x);
  reflectedLight.indirectDiffuse *= pow(vec3(open), vec3(0.85, 1.05, 1.15));
  reflectedLight.indirectSpecular *= smoothstep(0.1, 0.8, open);
}
`],
  ],
};

// ------------------------------------------------------------ hair

/** How much of a dot a hair covers is told by its alpha, which must not stay in the picture: the page would shine through there. */
const SOLID = { blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.ZeroFactor, blendSrcAlpha: THREE.ZeroFactor, blendDstAlpha: THREE.OneFactor } as const;

const HAIR: Finish = {
  defines: { FACE: '' },
  vertex: [
    ['uv_pars_vertex', '#include <uv_pars_vertex>\nattribute vec3 aAlong;\nvarying vec3 vAlong;'],
    ['defaultnormal_vertex', '#include <defaultnormal_vertex>\nvAlong = normalMatrix * (turn * aAlong);'],
  ],
  fragment: [
    CAST(0.6),
    ['map_pars_fragment', /* glsl */ `
#include <map_pars_fragment>
varying vec3 vAlong;
uniform vec3 uHair, uRoots, uStreak;
uniform float uShine;
#ifdef COILS
uniform sampler2D uCoils;
#endif
`],
    ['map_fragment', /* glsl */ `
vec4 lock = texture2D(map, vMapUv);
#ifdef COILS
// Curls lie on a sheet of their own, beside the first.
vec4 curl = texture2D(uCoils, vMapUv - vec2(1.0, 0.0));
if (vMapUv.x > 1.0) lock = curl;
#endif
bool lash = vMix.w > 0.95;
float own = fract(vMix.w * 47.0), tone = fract(vMix.w * 13.0);
// Drawn small, thin hairs would fade away.
vec2 fine = fwidth(vMapUv * 1024.0);
diffuseColor.a = min(1.0, lock.a * (1.0 + 0.22 * max(0.0, log2(max(fine.x, fine.y)))));
{
  vec3 dye = mix(uRoots, uHair, smoothstep(0.0, 0.24, vMapUv.y));
  dye = mix(dye, uStreak, 0.40 * smoothstep(0.55, 1.0, tone) * smoothstep(0.1, 0.6, vMapUv.y) * (0.5 + lock.g));
  // Light wanders on through fair hair: its hollows are never as dark as those of dark hair.
  float fair = smoothstep(0.02, 0.35, uHair.g);
  diffuseColor.rgb = lash ? vec3(0.015, 0.010, 0.008) : dye * (0.90 + 0.20 * own) * mix(0.30 + 1.30 * lock.r, 0.52 + 0.82 * lock.r, fair);
}
`],
    // A lash is finer than a dot: a fringe is a soft shade along the lid, dark where it grows, and not a row of specks.
    ['alphatest_fragment', /* glsl */ `
if (lash) {
  diffuseColor.a = min(1.0, lock.a * mix(1.9, 0.9, smoothstep(0.0, 0.6, vMapUv.x * 8.0 - 7.0)) * (vMapUv.y > 0.5 ? 0.6 : 1.0));
  if (diffuseColor.a < 0.04) discard;
} else {
#include <alphatest_fragment>
}
`],
    ['roughnessmap_fragment', 'float roughnessFactor = 0.55;'],
    ['normal_fragment_maps', /* glsl */ `
vec3 strand = normalize(vAlong);
vec3 lockNormal = dot(normal, normalize(vViewPosition)) < 0.0 ? -normal : normal;
if (!lash) {
  // The clumps of a lock are round: light from one side leaves the other darker. Blue says which way each strand of them faces.
  vec3 across = cross(dFdy(-vViewPosition), lockNormal) * dFdx(vMapUv.x) + cross(lockNormal, dFdx(-vViewPosition)) * dFdy(vMapUv.x);
  lockNormal = normalize(lockNormal + across * ((lock.b - 0.5) * 1.7 / max(length(across), 1e-9)));
}
{
  // Light runs round a hair, so what it mirrors is spread along it.
  vec3 v = normalize(vViewPosition), n = normalize(cross(cross(strand, v), strand));
  normal = normalize(mix(lockNormal, n, 0.35));
}
`],
    ['lights_physical_fragment', /* glsl */ `
#include <lights_physical_fragment>
material.specularColor = vec3(lash ? 0.01 : 0.035);
`],
    ['lights_fragment_begin', /* glsl */ `
#include <lights_fragment_begin>
${LIT}
{
  vec3 h = normalize(toLamp + geometryViewDir);
  float n = dot(lockNormal, toLamp), wave = (lock.g - 0.5) * 0.22 + (own - 0.5) * 0.10;
  float t1 = dot(normalize(strand + lockNormal * (-0.07 + wave)), h), t2 = dot(normalize(strand + lockNormal * (0.13 + wave)), h);
  float s1 = sqrt(max(0.0, 1.0 - t1 * t1)), s2 = sqrt(max(0.0, 1.0 - t2 * t2)), face = smoothstep(-0.15, 0.55, n);
  // A lock of fair hair glows when the light is behind it, and the lamp finds its way to the locks that lie under others.
  float fair = smoothstep(0.02, 0.35, uHair.g), turned = max(saturate(n * 0.75 + 0.25), 0.75 * fair * saturate(0.3 - n));
  vec3 body = max(lampLight * (0.16 + 0.84 * turned), uLampColor * (40.0 / (lampFar * lampFar)) * 0.24 * fair) * sqrt(max(0.0, 1.0 - pow2(dot(strand, toLamp))));
  reflectedLight.directDiffuse += body * BRDF_Lambert(material.diffuseColor);
  if (!lash) reflectedLight.directSpecular += lampLight * face * uShine * (vec3(0.045) * smoothstep(0.0, 0.18, vMapUv.y) * pow(s1, 110.0) * (0.4 + 1.2 * lock.r) + (material.diffuseColor * 1.1 + 0.004) * pow(s2, 18.0) * 0.55);
  float up = saturate(dot(lockNormal, fromCloth) * 0.6 + 0.4);
  reflectedLight.indirectDiffuse += uBounce * up * up * BRDF_Lambert(material.diffuseColor) * 2.0;
}
`],
    ['aomap_fragment', /* glsl */ `
{
  // Light wanders on through fair hair: its hollows are never as dark as those of dark hair.
  float open = pow(saturate(vMix.x), 1.0 - 0.8 * sqrt(saturate(material.diffuseColor.g)));
  if (!lash) open = mix(open, 1.0, 0.25 * smoothstep(0.05, 0.6, uHair.g));
  reflectedLight.indirectDiffuse *= open * (0.35 + 0.65 * open);
  reflectedLight.directDiffuse *= 0.35 + 0.65 * open;
  reflectedLight.directSpecular *= open;
  reflectedLight.indirectSpecular *= open * open * 0.5 * (0.4 + 0.6 * material.diffuseColor / max(max(material.diffuseColor.r, material.diffuseColor.g), 0.02));
  // On dark skin a lash that mirrored the room would be lighter than the lid.
  if (lash) reflectedLight.indirectSpecular *= 0.12;
}
`],
  ],
};

// ------------------------------------------------------------ cloth

const CLOTH: Finish = {
  defines: { WIRE: '' },
  vertex: [
    ['uv_pars_vertex', `uniform float uDots;\nuniform vec3 uDye[${WEAR.length}];\nuniform vec4 uWear[${WEAR.length}];\nuniform float uWeave[${WEAR.length}];\nvarying vec3 vDye;\nvarying vec4 vWear;\nvarying vec3 vWeave;`],
    ['uv_vertex', 'int worn = int(aMix.w * 15.0 + 0.5);\nvDye = uDye[worn];\nvWear = uWear[worn];\nvWeave = vec3(uv * vWear.x, uWeave[worn]);'],
  ],
  fragment: [
    CAST(0.65),
    ['map_pars_fragment', /* glsl */ `
precision highp sampler2DArray;
uniform sampler2DArray uCloth;
varying vec3 vDye, vWeave;
varying vec4 vWear;
`],
    ['map_fragment', /* glsl */ `
bool woven = vWeave.z > -0.5;
vec3 yarn = vec3(vWeave.xy, floor(vWeave.z + 0.5));
vec2 thread = woven ? texture(uCloth, yarn).rg : vec2(0.5);
// Threads finer than a dot are left to their average.
float close = 1.0 - smoothstep(0.7, 2.7, log2(max(length(dFdx(vWeave.xy)), length(dFdy(vWeave.xy))) * 256.0));
bool silk = vWeave.z > 4.5;
// On silk the tone says where the blossoms lie, which are worked in a pale gold.
if (silk) diffuseColor.rgb = mix(vDye, vec3(0.56, 0.38, 0.16), 0.66 * thread.g);
else if (woven) diffuseColor.rgb = vDye * mix(1.0, (0.72 + 0.34 * smoothstep(0.0, 0.7, thread.r)) * (0.72 + 0.56 * thread.g), 0.35 + 0.65 * close);
else diffuseColor.rgb = vDye;
`],
    ['roughnessmap_fragment', 'float roughnessFactor = silk ? mix(vWear.y, 0.55, thread.g) : vWear.y;'],
    ['metalnessmap_fragment', 'float metalnessFactor = vWear.w;'],
    // At an outline the far side of a sleeve shows for a dot: it is turned over only where one really looks into the cloth.
    ['normal_fragment_begin', 'vec3 normal = normalize(vNormal);\nif (dot(normal, normalize(vViewPosition)) < -0.3) normal = -normal;\nvec3 nonPerturbedNormal = normal;'],
    ['normal_fragment_maps', /* glsl */ `
vec3 smoothNormal = normal;
if (woven) {
  vec2 dx = dFdx(vWeave.xy), dy = dFdy(vWeave.xy);
  vec2 rise = vec2(texture(uCloth, vec3(yarn.xy + dx, yarn.z)).r, texture(uCloth, vec3(yarn.xy + dy, yarn.z)).r) - thread.r;
  vec3 px = dFdx(-vViewPosition), py = dFdy(-vViewPosition), r1 = cross(py, normal), r2 = cross(normal, px);
  float area = dot(px, r1);
  normal = normalize(abs(area) * normal - sign(area) * (rise.x * r1 + rise.y * r2) * ((silk ? 0.03 : 0.13) * close / max(vWear.x, 1.0)));
}
`],
    ['lights_fragment_begin', /* glsl */ `
#include <lights_fragment_begin>
${LIT}
{
  directLight.color = lampLight;
  directLight.direction = toLamp;
  RE_Direct(directLight, geometryPosition, geometryNormal, geometryViewDir, geometryClearcoatNormal, material, reflectedLight);
  // A little light goes round into the folds, and the nap catches it at the edges.
  float n = dot(smoothNormal, toLamp), edge = pow(1.0 - saturate(dot(smoothNormal, geometryViewDir)), 3.0);
  reflectedLight.directDiffuse += lampLight * (saturate(n + 0.25) * 0.14 + edge * vWear.z * (0.35 + 0.65 * saturate(n * 0.5 + 0.5))) * BRDF_Lambert(material.diffuseColor + 0.03 * vWear.z);
  float up = saturate(dot(normal, fromCloth) * 0.6 + 0.4);
  reflectedLight.indirectDiffuse += uBounce * up * up * BRDF_Lambert(material.diffuseColor) * 3.0;
}
`],
    ['aomap_fragment', /* glsl */ `
{
  float open = saturate(vMix.x);
  reflectedLight.indirectDiffuse *= open;
  reflectedLight.indirectSpecular *= open * open;
}
`],
  ],
};

const LENS: Finish = {
  fragment: [
    ['lights_fragment_begin', /* glsl */ `
#include <lights_fragment_begin>
${LIT}
{
  directLight.color = lampLight;
  directLight.direction = toLamp;
  RE_Direct(directLight, geometryPosition, geometryNormal, geometryViewDir, geometryClearcoatNormal, material, reflectedLight);
}
`],
    // What glass mirrors is not dimmed by how clear it is.
    ['premultiplied_alpha_fragment', 'gl_FragColor.rgb = max(gl_FragColor.rgb, 0.0);'],
  ],
};

// ------------------------------------------------------------ a figure

const tmp = new THREE.Vector3();
const size = new THREE.Vector2();
/** How many dots high the picture is. */
const uDots = { value: 900 };
const way = new THREE.Vector3();
const turn = new THREE.Matrix4();
const back = new THREE.Matrix3();
const angle = new THREE.Vector2();
/** A place `far` metres off, `yaw` to the left and `pitch` up. */
const towards = (yaw: number, pitch: number, far: number) => way.set(Math.sin(yaw) * Math.cos(pitch), Math.sin(pitch), Math.cos(yaw) * Math.cos(pitch)).multiplyScalar(far);
const angles = new THREE.Euler();
const clamp = THREE.MathUtils.clamp;

/** A value that moves the way a body does: it speeds up, slows down and comes to rest. */
class Eased {
  private v = 0;
  constructor(public x = 0) {}
  to(want: number, dt: number, quick: number) {
    // A spring that does not swing past, solved exactly so that a slow device cannot make it shake.
    const d = this.x - want, e = Math.exp(-quick * dt), k = this.v + quick * d;
    this.x = want + (d + k * dt) * e;
    this.v = (this.v - quick * k * dt) * e;
    return this.x;
  }
}

/** Someone at the table. */
export class PersonFigure {
  readonly group = new THREE.Group();
  private body = new THREE.Group();
  private mats: THREE.Material[] = [];
  private who: Person | null = null;
  private gone = false;
  private u = {
    uHead: { value: new THREE.Matrix3() },
    uPivot: { value: new THREE.Vector3() },
    uChest: { value: new THREE.Vector3() },
    uSeat: { value: new THREE.Vector2(0, 1) },
    uBreath: { value: 0 },
    uBlink: { value: 0 },
    uJoy: { value: 0 },
    /** Each eye: where it looks, its middle and how large it is, and how far up it looks from the middle of its opening. */
    uGaze: { value: [new THREE.Vector3(0, 0, 1), new THREE.Vector3(0, 0, 1)] },
    uBall: { value: [new THREE.Vector4(0, 0, 0, 1), new THREE.Vector4(0, 0, 0, 1)] },
    uLids: { value: new THREE.Vector2() },
    /** How far up that middle lies, and which way the head's left is. */
    uMid: { value: new THREE.Vector2() },
    uAcross: { value: new THREE.Vector3(1, 0, 0) },
    uStep: { value: 1 / 16000 },
    uRelief: { value: 0.0026 },
  };
  private eye = new THREE.Vector3();
  private yaw = new Eased();
  private pitch = new Eased();
  private roll = new Eased();
  private joy = new Eased();
  private gaze = new THREE.Vector2();
  /** How near what they look at is (one over metres). */
  private near = 1;
  private head!: Head;
  private open!: Opening[];
  /** How far the lids come down, or go further up than they were built, when the eyes look straight ahead. */
  private ease = 0;
  private flick = new THREE.Vector2();
  private flickAt = 0;
  private blinkAt = 1;
  private seed = Math.random() * 10;
  private glances: { at: THREE.Vector3; until: number }[] = [];
  private joyful = { k: 0, until: 0 };
  private nodT = -1;
  private now = 0;
  /** Sit still: no breath, no blinking, no looking round. */
  calm = false;

  constructor(readonly spec: AvatarSpec, person: Promise<Person>, private look: Look, private done?: () => void) {
    this.body.scale.setScalar(METRE / 0.68);
    this.body.position.y = -0.04 / 0.68;
    this.group.add(this.body);
    Promise.all([person, shared()]).then(
      ([p, s]) => (this.gone ? this.sat(false) : this.seat(p, s)),
      () => this.sat(false),
    );
  }

  /** Resolves once the figure is on its chair, or cannot come (false). */
  readonly ready = new Promise<boolean>((ok) => (this.sat = ok));
  private sat!: (here: boolean) => void;

  private seat(p: Person, s: Shared) {
    const look = (this.look = p.look ?? this.look), u = this.u, c = (v: string) => new THREE.Color(v);
    this.who = p;
    u.uPivot.value.fromArray(p.pivot);
    u.uChest.value.fromArray(p.pivot).add(tmp.set(0, -0.25, 0.02));
    u.uStep.value = p.step;
    this.eye.fromArray(p.eyes[0].c).add(tmp.fromArray(p.eyes[1].c)).multiplyScalar(0.5);
    this.fit(p);
    const wear = WEAR.map((k) => ({ ...SHARED[k], ...look.wear[k] }));
    const made: Record<PartFile['name'], () => THREE.Material> = {
      skin: () => finished(new THREE.MeshStandardMaterial({ map: p.skin }), 'skin', u, { ...SKIN, fragment: [['map_pars_fragment', '#include <map_pars_fragment>\nuniform float uRelief, uLips;'], ...SKIN.fragment], uniforms: { uLips: { value: look.lips } } }),
      eyes: () => finished(new THREE.MeshStandardMaterial({ envMapIntensity: 1.6 }), 'eyes', u, { ...EYES, uniforms: { uIris: { value: c(look.iris) } } }),
      hair: () =>
        finished(new THREE.MeshStandardMaterial({ map: s.hair, side: THREE.DoubleSide, alphaTest: 0.42, alphaToCoverage: true, ...SOLID }), 'hair', u, {
          ...HAIR,
          ...(p.coils && { defines: { ...HAIR.defines, COILS: '' } }),
          uniforms: { uHair: { value: c(look.hair) }, uRoots: { value: c(look.roots) }, uStreak: { value: c(look.streak) }, uShine: { value: look.shine }, ...(p.coils && { uCoils: { value: p.coils } }) },
        }),
      cloth: () =>
        finished(new THREE.MeshStandardMaterial({ side: THREE.DoubleSide }), 'cloth', u, {
          ...CLOTH,
          uniforms: {
            uCloth: { value: s.cloth },
            uDots,
            uDye: { value: wear.map((w) => c(w.dye)) },
            uWear: { value: wear.map((w) => new THREE.Vector4(w.fine ?? 1, w.rough ?? 0.92, w.nap ?? 0, w.metal ?? 0)) },
            uWeave: { value: wear.map((w) => (w.weave ? WEAVE[w.weave] : -1)) },
          },
        }),
      shade: () => new THREE.MeshBasicMaterial({ vertexColors: true, transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2 }),
      lens: () =>
        finished(new THREE.MeshStandardMaterial({ color: look.tint ? '#050506' : '#000000', roughness: 0.04, metalness: 0, transparent: true, opacity: look.tint ?? 0.05, premultipliedAlpha: true, depthWrite: false, side: THREE.DoubleSide }), 'lens', u, LENS),
    };
    for (const { name, geo } of p.parts) {
      const m = made[name](), mesh = new THREE.Mesh(geo, m);
      mesh.name = name;
      if (name === 'cloth') mesh.onBeforeRender = (r) => void (uDots.value = r.getRenderTarget()?.height ?? r.getDrawingBufferSize(size).y);
      this.mats.push(m);
      this.body.add(mesh);
    }
    // Which way the table lies, for the light that its cloth throws up.
    this.group.updateWorldMatrix(true, false);
    this.sat(true);
  }

  /** Where this face has its eyes, and how far its lids have to open. */
  private fit(p: Pick<Person, 'eyes' | 'shut' | 'parts'>) {
    const face = p.parts.find((q) => q.name === 'skin')!.geo, u = this.u;
    this.head = headOf(p.eyes);
    this.open = openings(p.eyes, face.attributes.position.array, face.index!.array);
    this.ease = p.shut ? 0 : clamp(1 - ((this.look.open ?? 0.8) * 2 * IRIS * 2) / (this.open[0].high + this.open[1].high || 1), -0.45, 0.5);
    p.eyes.forEach((e, i) => u.uBall.value[i].set(...e.c, e.r));
    u.uAcross.value.set(...this.head.x);
    u.uMid.value.set(...(this.open.map((o) => Math.sin(o.up)) as [number, number]));
  }

  /** Hold still for a picture, the face turned to the left and up by so many radians. Gives the place between the eyes. */
  pose([yaw, pitch]: [number, number], joy: number): THREE.Vector3 {
    const u = this.u, [hy, hp] = turned(yaw, pitch), smile = this.look.smile;
    u.uJoy.value = smile + (1 - smile) * joy;
    u.uBreath.value = 0;
    u.uHead.value.setFromMatrix4(turn.makeRotationFromEuler(angles.set(-hp, hy, 0.02, 'YXZ')));
    this.near = this.left(towards(yaw, pitch, 3).add(this.eye), this.gaze);
    this.gazing();
    this.lids();
    this.group.updateWorldMatrix(true, true);
    return this.body.localToWorld(this.eye.clone());
  }

  /** Look at something for a moment (a point in the room). */
  glance(at: THREE.Vector3, seconds = 1.3) {
    if (this.calm) return;
    // People do not all look up at the same instant.
    const from = this.now + 0.12 + Math.random() * 0.35;
    this.glances = [{ at: at.clone(), until: from + seconds + Math.random() * 0.6 }];
  }

  /** Someone has won: `k` is how glad this one is (1 the winner, less for the others). The winner looks up at `at`, which may move, and is glad for a while after. */
  cheer(k: number, seconds = 6, at?: THREE.Vector3) {
    this.joyful = { k, until: this.now + seconds * 2 };
    if (at && !this.calm) this.glances = [{ at, until: this.now + seconds }];
    if (k > 0.6 && !this.calm) this.nodT = -0.25;
  }

  /** Breathe and look (a world point, or null to look down at one's own tiles). */
  update(t: number, dt: number, look: THREE.Vector3 | null) {
    this.now = t;
    const p = this.who, u = this.u, s = this.seed;
    if (!p) return;
    const m = this.group.matrixWorld.elements, l = Math.hypot(m[8], m[10]) || 1;
    u.uSeat.value.set(-m[8] / l, -m[10] / l);
    this.joy.to(t < this.joyful.until ? this.joyful.k : 0, dt, 5);
    const smile = this.look.smile;
    u.uJoy.value = smile + (1 - smile) * this.joy.x;
    if (this.calm) return this.rest();
    const x = (t + s) * 1.45;
    u.uBreath.value = Math.sin(x + 0.35 * Math.sin(x)) * (1 + 0.5 * this.joy.x);
    // What to look at: something that has just happened, whoever plays, or one's own tiles.
    while (this.glances.length && this.glances[0].until < t) this.glances.shift();
    const wander = Math.sin(t * 0.37 + s) + Math.sin(t * 0.231 + s * 2.1);
    // Mostly at what lies on the table, and now and then down at one's own row.
    const own = Math.sin(t * 0.29 + s * 1.7) > 0.45;
    let yaw = Math.sin(t * 0.19 + s) * 0.16, pitch = own ? -0.50 : -0.20 + Math.sin(t * 0.13 + s) * 0.07;
    const far = own ? 0.5 : 0.9;
    const at = this.glances[0]?.at ?? (look && wander > -0.35 ? look : null), thing = at && this.body.worldToLocal(tmp.copy(at));
    if (thing) {
      const q = way.copy(thing).sub(this.eye);
      yaw = clamp(Math.atan2(q.x, q.z), -1.1, 1.1);
      pitch = clamp(Math.atan2(q.y, Math.hypot(q.x, q.z)), -0.7, 0.35 + 0.3 * this.joy.x);
    }
    // The eyes go first and furthest; the head follows part of the way.
    let nod = 0;
    if (this.nodT > -1) {
      this.nodT += dt;
      nod = this.nodT > 0 ? Math.sin(Math.min(1, this.nodT / 0.85) * Math.PI * 2) * 0.10 * (1 - this.nodT / 1.1) : 0;
      if (this.nodT > 0.85) this.nodT = -1;
    }
    const to = turned(yaw, pitch, this.joy.x), hy = this.yaw.to(to[0], dt, 5.5), hp = this.pitch.to(to[1], dt, 5);
    const hr = this.roll.to(Math.sin(t * 0.27 + s) * 0.03 - yaw * 0.05 + 0.04 * this.joy.x, dt, 3);
    angles.set(-hp + nod, hy, hr, 'YXZ');
    u.uHead.value.setFromMatrix4(turn.makeRotationFromEuler(angles));
    if (t > this.flickAt) {
      this.flickAt = t + 0.5 + Math.random() * 1.9;
      this.flick.set((Math.random() - 0.5) * 0.06, (Math.random() - 0.5) * 0.035);
    }
    const k = 1 - Math.exp(-dt * 26), was = this.gaze.x, rest = this.left(thing ?? towards(yaw, pitch, far).add(this.eye), angle);
    this.gaze.x += (clamp(angle.x, -0.5, 0.5) + this.flick.x - this.gaze.x) * k;
    this.gaze.y += (clamp(angle.y, -0.5, 0.3) + this.flick.y - this.gaze.y) * k;
    this.near += (rest - this.near) * k;
    this.gazing();
    // Lids: a blink every few seconds, and one with every quick look elsewhere.
    if (Math.abs(this.gaze.x - was) > 0.12 && this.blinkAt > t + 0.5) this.blinkAt = t;
    const b = t - this.blinkAt;
    if (b > 0.24) this.blinkAt = t + (Math.random() < 0.14 ? 0.12 : 2.2 + Math.random() * 3.6);
    const shut = b < 0 ? 0 : b < 0.07 ? b / 0.07 : Math.max(0, 1 - (b - 0.09) / 0.14);
    this.lids(Math.min(1, shut));
  }

  /** The still figure: eyes on their own tiles. */
  private rest() {
    this.gaze.set(0, -0.2);
    this.near = 1.5;
    this.gazing();
    this.lids();
  }

  /** What the turned head leaves to the eyes: how far to the left and up of it a thing at `at` (in the figure's own space) lies. Gives how near it is. */
  private left(at: THREE.Vector3, out: THREE.Vector2): number {
    const u = this.u, q = at.sub(u.uPivot.value).applyMatrix3(back.copy(u.uHead.value).transpose()).add(u.uPivot.value).sub(this.eye);
    out.set(Math.atan2(q.x, q.z), Math.atan2(q.y, Math.hypot(q.x, q.z)));
    return 1 / Math.max(0.3, q.length());
  }

  /** Both eyes on one thing, and the lids with them: where the white shows above an iris people look startled, and where half of it is covered they squint. */
  private gazing() {
    const { who, head, open, u } = this, up = aim(who!.eyes, head, open, this.gaze.x, this.gaze.y, 1 / this.near, u.uGaze.value);
    // An upper lid covers more of the iris than a lower one does.
    u.uLids.value.set(up[0] - 0.045, up[1] - 0.045).multiplyScalar(who!.shut ? 0 : 1);
  }

  private lids(shut = 0) {
    this.u.uBlink.value = this.who?.shut ? 0 : this.ease + (1 - this.ease) * shut;
  }

  nod() {
    if (!this.calm) this.nodT = 0;
  }

  dispose() {
    this.gone = true;
    this.group.removeFromParent();
    for (const m of this.mats) m.dispose();
    this.done?.();
  }
}

/** How far the head goes with a look, `yaw` to the left and `pitch` up; the eyes do the rest. */
const turned = (yaw: number, pitch: number, joy = 0): [number, number] => [yaw * 0.7, clamp((pitch + 0.14) * 0.58, -0.22, 0.18 + 0.2 * joy)];

/** One of the ten regulars, where the look is theirs. */
export function regular(spec: AvatarSpec): PersonFigure | null {
  // Professor Lau's files go by his last name.
  const name = castNameFor(spec)?.toLowerCase().split(' ').pop();
  return name && LOOKS[name] ? new PersonFigure(spec, load(name), LOOKS[name]) : null;
}
