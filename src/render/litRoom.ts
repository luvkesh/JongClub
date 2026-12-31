// Rooms at the new standard (scripts/blender/lit_rooms.py, lit_build.py): real surfaces rather than one
// picture of the whole room. The game holds the materials (scans.ts) at their full sharpness, and Blender
// supplies only the light: a map of it for the walls and big furniture, a colour at every corner of the small
// pieces, and the fire's own share kept apart so that it can flicker. Polish, brass and marble mirror the room.
//
//   rooms/<id>.room.json         the shapes, by material, packed and base64 (see write() in lit_build.py)
//   rooms/<id>-light.webp        the light map, <id>-fire.webp the fire's share of it, where anything burns
//   rooms/<id>-floor.webp        the same two for the floor (<id>-floor-fire.webp)
//   rooms/<id>-rug.webp          the rug, one flat colour a knot (surfaces.ts), where there is one
//   rooms/<id>-plan.webp         a mosaic floor, one flat colour a tile, where there is one
//   rooms/<id>-art.webp ...      paintings, book spines, and what is outside the windows; where the walls themselves are
//                                painted or inlaid, <id>-art-a.webp says how much of each place is (black: bare wall)
//   rooms/<id>.set.json          its chair, its side table and what stands on that, perhaps its lamp (furniture.ts)

import * as THREE from 'three';
import { airsOf, type Airs } from './airs';
import { DRAWN } from './drawOrder';
import { Piece, type PieceFile } from './furniture';
import { bytes, octets, shorts, triangles } from './packed';
import type { QualitySpec } from './quality';
import { LEAF, SCANS, asset, dataTexture, pixels, releaseScan, useScan, type Scan, type ScanId } from './scans';

/** Rooms made this way: all of them. */
export const LIT_ROOMS = new Set<string>(['private-club', 'jaipur', 'hk-teahouse', 'tokyo-janso', 'al-fahidi-majlis', 'tokyo', 'taipei', 'dubai', 'new-york', 'shanghai', 'modern-luxury', 'kyoto', 'imperial']);

/**
 * `paint` lies on a wall: colour and gold leaf from the art, bare where there is none. `water` lies still and dark under the
 * sky, or over a pool's light floor where its finish calls it metal; `street` is a wet road at night with the room's `signs` in
 * it; `glass` is clear, seen by its edges and what it mirrors; `dance` is the net of light that sun throws up off water, or,
 * called metal, the sun's sparks on a far sea; `cut` is cut out of the picture beyond the windows, a tree with its own light
 * on it.
 */
type Slot = ScanId | 'plain' | 'art' | 'books' | 'leaf' | 'stone' | 'glow' | 'view' | 'paint' | 'water' | 'street' | 'glass' | 'dance' | 'cut';

interface Group {
  slot: Slot;
  /** Which of the room's `moves` it goes with, from 1; none for what stands still. */
  part?: number;
  /** Its own steps a unit, where it reaches too far for the room's. */
  scale?: number;
  /** Where its light comes from: the map, its own corners, or none (lamps and the view shine by themselves). */
  lit: 'map' | 'corner' | 'none';
  n: number;
  tris: number;
  uv: number;
  pos: number;
  nrm: number;
  tex: number;
  light?: number;
  ink: number;
  index: number;
}

interface RoomFile extends Airs {
  id: string;
  scale: number;
  /** What full brightness stands for in the light maps: the lamps', the fire's and the floor's. */
  light: number;
  fire: number;
  floor: number;
  fireColor: string;
  floorHalf: number;
  /** Radius, floor and ceiling of the space its polish mirrors, where they are not the usual. */
  shell?: [radius: number, floor: number, ceiling: number];
  /** How far from the middle its polish still mirrors what is there, where that is more than the usual. */
  reach?: number;
  /** It has no rug on its floor. */
  bare?: boolean;
  /** Nothing in it burns, so there is no picture of a fire's light. */
  cold?: boolean;
  /** Half the width of <id>-plan.webp on the floor: a mosaic, one dot of the picture a tile. */
  plan?: number;
  /**
   * What moves: it swings `amp` radians each way about a line through `at`, or turns round it, one beat in `beat` seconds; or
   * it passes, `along` its way in `go` seconds, and is out of sight for the rest of the beat; the first time after `wait`
   * seconds.
   */
  moves?: { kind: 'swing' | 'spin' | 'pass' | 'far' | 'tip'; at?: [number, number, number]; axis?: [number, number, number]; amp?: number; beat?: number; along?: [number, number, number]; go?: number; wait?: number }[];
  /** The picture beyond the windows, for water to mirror: its distance, how far it runs to each side (radians), its foot and its top. */
  sky?: [radius: number, wide: number, foot: number, top: number];
  /** Another picture for water to mirror, where what lies beyond it stands nearer than the sky: the same measures, then its place on the sheet. */
  mirror?: [radius: number, wide: number, foot: number, top: number, u0: number, v0: number, u1: number, v1: number];
  /** What shines over a wet street, for it to mirror: each lit sign's middle, foot and top, half its width, colour and strength. */
  signs?: [x: number, foot: number, top: number, z: number, half: number, color: string, power: number][];
  groups: Group[];
  data: string;
}

export type RoomSet = Record<'chair' | 'side' | 'ware', Piece> & { lamp?: Piece };

export interface LitRoom {
  id: string;
  group: THREE.Group;
  floor: { light: THREE.Texture; fire: THREE.Texture; half: number; top: number; fireTop: number; fireColor: THREE.Color; plan?: { map: THREE.Texture; half: number } };
  /** The fire's present strength, about 1. */
  fire: { value: number };
  /** The room's radius, floor and ceiling, and the point its reflections were drawn from. */
  shell: { value: THREE.Vector3 };
  eye: { value: THREE.Vector3 };
  /** Where its lamps are: x, y, z. */
  lamps: number[][];
  scans: Map<string, Scan>;
  /** A picture of what lies outside as the floor itself sees it, for a floor polished enough to mirror it: `at` is `mirror` of its file. */
  beyond?: { map: THREE.Texture; at: number[] };
  rug: THREE.Texture | null;
  /** Its own chair, side table, what stands on the side tables and, where it has one, the lamp over the table. */
  set?: RoomSet;
  /** The room as polished things in it see it, drawn from `eye`. Also gives the room its own reflections. */
  reflect(renderer: THREE.WebGLRenderer, extras: THREE.Object3D[], eye: THREE.Vector3): THREE.WebGLRenderTarget;
  /** 0 with the lights out, 1 in full light. */
  level: { value: number };
  /** `calm` for players who asked for less motion: what swings hangs still. */
  update(now: number, calm?: boolean): void;
  dispose(): void;
}

const VERT = /* glsl */ `
attribute float fin;
attribute vec2 oct;
attribute vec2 tex;
attribute vec4 ink;
uniform float uTile;
uniform float uTurn;
varying vec2 vTex;
varying vec3 vPos;
varying vec3 vNor;
varying vec3 vInk;
varying vec2 vFin;
#ifdef LIT_MAP
attribute vec2 spot;
varying vec2 vSpot;
#endif
#ifdef LIT_CORNER
attribute vec4 lamp;
uniform vec2 uTop;
varying vec4 vLamp;
#endif
#if defined(UNLIT) || defined(CLEARGLASS)
varying float vGlow;
#endif
vec3 toLinear(vec3 c) { return mix(c / 12.92, pow((c + 0.055) / 1.055, vec3(2.4)), step(0.04045, c)); }
void main() {
  vec4 world = modelMatrix * vec4(position, 1.0);
  vPos = world.xyz;
  vec3 n = vec3(oct.x, 1.0 - abs(oct.x) - abs(oct.y), oct.y);
  float under = max(-n.y, 0.0);
  n.x += n.x >= 0.0 ? -under : under;
  n.z += n.z >= 0.0 ? -under : under;
#ifdef MOVES
  n = mat3(modelMatrix) * n;
#endif
  vNor = normalize(n);
  // Pictures run downward, places in them upward.
  vTex = vec2(tex.x, uTurn - tex.y) * uTile;
  vInk = toLinear(ink.rgb);
  float metal = step(4000.0, fin);
  vFin = vec2((fin - 4000.0 * metal) * 0.001, metal);
#ifdef LIT_MAP
  vSpot = vec2(spot.x, 1.0 - spot.y);
#endif
#ifdef LIT_CORNER
  vLamp = vec4(toLinear(lamp.rgb) * uTop.x, toLinear(lamp.aaa).x * uTop.y);
#endif
#if defined(UNLIT) || defined(CLEARGLASS)
  vGlow = ink.a * 8.0;
#endif
  gl_Position = projectionMatrix * viewMatrix * world;
}`;

const FRAG = /* glsl */ `
varying vec2 vTex;
varying vec3 vPos;
varying vec3 vNor;
varying vec3 vInk;
varying vec2 vFin;
uniform float uLevel;
#ifdef PICTURE
uniform sampler2D uColor;
#endif
#ifdef SCAN
uniform sampler2D uLean;
uniform float uBump;
#endif
#ifdef LIT_MAP
uniform sampler2D uLight;
uniform sampler2D uFireMap;
uniform vec2 uTop;
varying vec2 vSpot;
#endif
#ifdef LIT_CORNER
varying vec4 vLamp;
#endif
uniform vec3 uFireColor;
uniform float uFire;
uniform float uGain;
uniform vec3 uLamp;
#if defined(UNLIT) || defined(CLEARGLASS)
varying float vGlow;
uniform float uLift;
#endif
#ifdef USE_ENVMAP
uniform sampler2D envMap;
uniform vec3 uShell;
uniform vec3 uEye;
uniform float uMirror;
#include <cube_uv_reflection_fragment>
#endif
#if defined(SPARKS) || defined(WATER) || defined(STREET)
uniform float uTime;
#endif
#ifdef SPARKS
uniform vec4 uSpark[SPARKS];
uniform vec3 uSparkColor[SPARKS];
/** The room's flames in a polished piece that mirrors along r: each its own point of light, trembling as a flame does. */
vec3 sparks(vec3 r, float sharp) {
  vec3 sum = vec3(0.0);
  for (int i = 0; i < SPARKS; i++) {
    float f = float(i) * 2.4, t = uTime * 3.1 + f;
    vec3 at = uSpark[i].xyz + vec3(sin(t), 0.6 * sin(t * 1.7 + 1.0), cos(t * 1.3)) * 0.12;
    float s = dot(r, normalize(at - vPos)) - 1.0;
    sum += uSparkColor[i] * (uSpark[i].w * exp2(s * sharp));
  }
  return sum;
}
#endif
#ifdef PAINT
uniform vec3 uGold;
#endif
#ifdef WATER
uniform sampler2D uSky;
uniform vec4 uBeyond;
uniform vec4 uPlace;
#endif
#if defined(WATER) || defined(DANCE)
uniform float uSway;
vec2 strew(vec2 p) { vec3 q = fract(vec3(p.xyx) * vec3(0.1031, 0.1030, 0.0973)); q += dot(q, q.yzx + 33.33); return fract((q.xx + q.yz) * q.zy); }
/** The net that small waves gather the sun into, one mesh about 1 wide: 0.98 on average, 3 in its brightest knots. */
float net(vec2 p, float soft) {
  p += 0.25 * sin(p.yx * vec2(1.7, 1.9) + uSway * vec2(0.50, 0.43)) + 0.12 * sin(p.yx * 4.0 + uSway * vec2(-0.80, 0.90));
  float sum = 0.25;
  for (int k = 0; k < 2; k++) {
    vec2 q = k == 0 ? p : p * 1.7 + 7.3, cell = floor(q);
    float a = 9.0, b = 9.0;
    for (int i = -1; i <= 1; i++)
      for (int j = -1; j <= 1; j++) {
        vec2 g = cell + vec2(float(i), float(j)), h = strew(g);
        vec2 o = g + 0.5 + 0.42 * sin(6.2831 * h + uSway * (0.55 + 0.5 * h.yx)) - q;
        float d = dot(o, o);
        b = min(b, max(a, d));
        a = min(a, d);
      }
    float e = sqrt(b) - sqrt(a);
    sum += k == 0 ? 1.5 * soft * exp(-13.0 * soft * e) + 0.55 * exp(-3.2 * e) : 0.6 * soft * exp(-15.0 * soft * e) + 0.2 * exp(-4.0 * e);
  }
  return sum;
}
#endif
#ifdef DANCE
vec3 dance() {
  if (vFin.y > 0.5) {
    // Every wave out there that leans just so throws the sun at you for a moment. Nearer ones look larger.
    // Those by the horizon are too small to tell apart, and run together into one shimmer.
    float deep = log(max((3.7 - vPos.y) / length(vPos.xz), 1e-3)) * 20.0, sum = 0.0, az = atan(vPos.x, -vPos.z);
    float fine = 1.0 - smoothstep(0.30, 0.85, fwidth(deep));
    for (int k = 0; k < 2; k++) {
      float y = deep + 0.5 * float(k), row = floor(y), x = az / (0.17 * exp((row + 0.5) / 20.0)) + 91.0 * strew(vec2(row, 3.0 + float(k))).x;
      vec2 cell = vec2(floor(x), row + 200.0 * float(k)), h = strew(cell), g = strew(cell + 0.37);
      float beat = max(sin(uSway * (0.7 + 1.5 * h.y) + 40.0 * h.x), 0.0), size = 0.40 + 0.60 * g.x * g.y;
      beat *= beat; beat *= beat; beat *= beat;
      vec2 d = (vec2(fract(x), fract(y)) - 0.5 - 0.5 * (g - 0.5)) / (vec2(0.24, 0.20) * size);
      sum += beat * beat * exp(-dot(d, d));
    }
    float path = vGlow * vGlow * (3.0 - 2.0 * vGlow);
    return vInk * (path * (mix(0.09, 1.7 * sum, fine) + 0.03));
  }
  vec3 side = abs(vNor);
  vec2 p = side.y > 0.5 ? vPos.xz : side.x > 0.5 ? vPos.zy : vPos.xy;
  float wide = length(fwidth(p));
  return vInk * (vGlow * 0.15 * mix(max(net(p * 0.55, 0.62) - 0.42, 0.0), 0.36, smoothstep(0.5, 1.6, wide)));
}
#endif
#ifdef STREET
uniform vec4 uSign[STREET];
uniform vec4 uSignColor[STREET];
#endif
#if defined(STREET) || defined(LIME)
vec2 toss(vec2 p) { vec3 q = fract(vec3(p.xyx) * vec3(0.1031, 0.1030, 0.0973)); q += dot(q, q.yzx + 33.33); return fract((q.xx + q.yz) * q.zy); }
float patches(vec2 p) {
  vec2 i = floor(p), f = fract(p);
  f = f * f * (3.0 - 2.0 * f);
  return mix(mix(toss(i).x, toss(i + vec2(1.0, 0.0)).x, f.x), mix(toss(i + vec2(0.0, 1.0)).x, toss(i + 1.0).x, f.x), f.y);
}
#endif
#ifdef STREET
/** Asphalt in the rain: puddles that mirror the signs, and between them a rough wet skin that draws each one out toward you. */
vec3 street() {
  vec3 d = vPos - cameraPosition;
  float far = length(d);
  d /= far;
  vec2 p = vPos.xz;
  float wide = 0.7 * (length(dFdx(p)) + length(dFdy(p)));
  vec2 tip = vec2(0.0);
  float near = 1.0 - smoothstep(0.03, 0.14, wide), slab = 1.0;
#ifdef RAIN
  float pool = smoothstep(0.47, 0.60, 0.62 * patches(p * 0.23 + 3.0) + 0.38 * patches(p * 0.71));
  // Every drop leaves a ring that spreads and dies. Too far away to be seen as rings, they only make the puddles tremble.
  for (int k = 0; k < 2; k++) {
    vec2 q = p * (0.95 + 0.4 * float(k)) + 5.3 * float(k), cell = floor(q);
    float beat = uTime * 1.15 + toss(cell + 9.0).x * 5.0, age = fract(beat);
    vec2 away = q - cell - 0.5 - 0.42 * (toss(cell + floor(beat) * 3.1) - 0.5);
    float r = length(away), w = r - 0.46 * age;
    tip += away / max(r, 1e-3) * (sin(w * 62.0) * exp(-abs(w) * 26.0) * (1.0 - age) * near);
  }
#else
  // Dry: slabs of granite that feet have polished, each to its own degree. They lie lengthwise down the street, so that seen
  // low along it they still look like stone and not like boards.
  const float pool = 0.0;
  const vec2 LAID = vec2(1.15, 2.2);
  vec2 q = p / LAID;
  q.y += 0.5 * mod(floor(q.x), 2.0);
  vec2 e = (0.5 - abs(fract(q) - 0.5)) * LAID;
  slab = (0.62 + 0.76 * toss(floor(q)).x) * (1.0 - 0.75 * clamp((0.035 - min(e.x, e.y)) / wide + 0.5, 0.0, 1.0) * min(1.0, 0.07 / wide));
#endif
  float rough = mix(0.115, 0.012 + 0.03 * (1.0 - near), pool);
  vec3 n = normalize(vec3(tip.x * 0.11, 1.0, tip.y * 0.11));
  vec3 r = reflect(d, n);
  r.y = max(r.y, 0.004);
  float down = max(-d.y, 0.0), turn = pow(1.0 - down, 5.0);
  float grit = slab * mix(1.0, 0.62 + 0.76 * patches(p * 11.0), (1.0 - pool) * (1.0 - smoothstep(0.03, 0.10, wide)));
  vec3 mirror = mix(vec3(0.012, 0.010, 0.026), vec3(0.075, 0.045, 0.110), exp(-6.0 * r.y)), lying = vec3(0.004, 0.0035, 0.007);
  for (int i = 0; i < STREET; i++) {
    vec4 s = uSign[i], c = uSignColor[i];
    float t = (s.z - vPos.z) / (abs(r.z) < 1e-4 ? 1e-4 : r.z);
    vec3 to = vec3(s.x, s.y, s.z) - vPos;
    // the light it throws on the ground, whatever way it is seen
    lying += c.rgb * (s.w * c.w / (6.0 + dot(to, to)));
    if (t < 0.0) continue;
    vec2 off = abs(vPos.xy + r.xy * t - s.xy);
    float up = 2.0 * rough * t + 0.05, side = up * (down + 0.05) + 0.03 + 0.5 * max(0.0, s.w - 1.5);
    vec2 k = vec2(1.6 / side, 1.6 / up);
    vec2 in0 = tanh(clamp((off + vec2(s.w, c.w)) * k, -8.0, 8.0)), in1 = tanh(clamp((off - vec2(s.w, c.w)) * k, -8.0, 8.0));
    mirror += c.rgb * (0.25 * (in0.x - in1.x) * (in0.y - in1.y));
  }
#ifdef RAIN
  const float skin = 0.055;       // asphalt
#else
  const float skin = 0.34;        // pale stone
#endif
  return mirror * ((0.03 + 0.97 * turn) * mix(0.72, 1.0, pool) * grit) + lying * mix(skin, 0.02, pool) * grit;
}
#endif
float grain(vec2 p) { return fract(52.9829189 * fract(dot(p, vec2(0.06711056, 0.00583715)))); }
void main() {
  vec3 color = vInk;
  float rough = vFin.x, metal = vFin.y, cover = 1.0;
#ifdef PICTURE
  vec4 s = texture2D(uColor, vTex);
#ifdef CUT
  cover = s.a;
  if (cover < 0.2) discard;
#endif
#ifdef PAINT
  cover = s.a;
  if (cover < CLEAR) discard;
  // One colour of the art stands for gold leaf, and shines as it would.
  float gold = 1.0 - smoothstep(0.05, 0.17, distance(sqrt(s.rgb), sqrt(uGold)));
  metal = max(metal, gold);
  rough = mix(rough, 0.36, gold);
#endif
  color *= s.rgb;
#ifdef LIME
  // Whitewash, where the finish calls these bricks metal: it has stayed in the joints and gone from the faces, in patches.
  vec2 lie = vec2(vPos.x + vPos.z, vPos.y);
  float worn = 0.56 * patches(lie * 0.42 + 3.0) + 0.29 * patches(lie * 1.9) + 0.15 * patches(lie * 5.3);
  float gone = smoothstep(0.52, 0.60, worn) * (0.16 + 0.84 * smoothstep(0.05, 0.20, s.r - s.b));
  gone = max(gone, 0.45 * smoothstep(0.40, 0.56, worn) * smoothstep(0.10, 0.26, s.r - s.b));
  color = mix(color, mix(vInk * (0.74 + 0.62 * s.g), s.rgb * 0.94, gone), metal);
  metal = 0.0;
#endif
#ifdef UNDYED
  // Linen, where the finish calls this cloth metal: its colour is the one it was given, and the weave only just shows.
  color = mix(color, vInk * (0.78 + 0.62 * s.g), metal);
  metal = 0.0;
#endif
#ifdef SCAN
  rough = clamp(rough * s.a, 0.04, 1.0);
#ifdef GLASS
  // Silvered glass between ribs of stucco: whatever is polished in this scan is a mirror.
  metal = max(metal, 1.0 - smoothstep(0.2, 0.5, s.a));
#endif
#endif
#endif
  rough = min(rough, 1.0);
#ifdef WATER
  vec3 up = vec3(0.0, 1.0, 0.0);
  vec3 eye = normalize(cameraPosition - vPos);
  // How stirred it is: 1 under a fountain, less in a long still pool, whose waves are wide, low and never quite alike.
  float stir = clamp(vFin.x / 0.06, 0.0, 1.0);
  vec2 q = vPos.xz * 2.3;
  q = mix(vec2(q.x * 0.16, q.y * 0.42) + 1.1 * sin(q.yx * vec2(0.11, 0.23) + uTime * vec2(0.21, 0.17)), q, stir);
  // Rings from the fountain and the evening air, flattened with distance so that they never shimmer.
  float far = 1.0 / (1.0 + 0.02 * dot(cameraPosition - vPos, cameraPosition - vPos));
  vec2 w = vec2(sin(q.x * 1.7 + q.y * 2.9 + uTime * 1.9) + 0.6 * sin(q.x * 4.1 - q.y * 2.3 - uTime * 2.7), sin(q.y * 2.1 - q.x * 2.2 + uTime * 1.6) + 0.6 * sin(q.y * 4.7 + q.x * 1.9 + uTime * 2.3)) * (0.018 + 0.05 * far) * (0.45 + 0.55 * stir);
  vec3 r = reflect(-eye, normalize(up + vec3(w.x, 0.0, w.y)));
  r.y = abs(r.y) + 0.004;
  float a = max(dot(r.xz, r.xz), 1e-5), b = dot(vPos.xz, r.xz);
  vec3 hit = vPos + r * ((-b + sqrt(max(b * b - a * (dot(vPos.xz, vPos.xz) - uBeyond.x * uBeyond.x), 0.0))) / a);
  vec2 at = vec2(0.5 + 0.5 * atan(hit.x, -hit.z) / uBeyond.y, (hit.y - uBeyond.z) / uBeyond.w);
  at = mix(uPlace.xy, uPlace.zw, clamp(at, vec2(0.003, 0.02), vec2(0.997, 0.98)));
  float turn = pow(1.0 - clamp(dot(eye, up), 0.0, 1.0), 5.0);
  if (metal > 0.5) {
    // A pool: through the water one sees its floor of small glass tiles, and the net the sun throws over them.
    const float DEEP = 2.5;
    vec3 into = refract(-eye, normalize(up + vec3(w.x, 0.0, w.y) * 1.5), 0.75);
    vec2 p = vPos.xz + into.xz / max(-into.y, 0.3) * DEEP, tile = p / 0.17;
    float wide = max(length(fwidth(p)), 1e-4), near = 1.0 - smoothstep(0.06, 0.17, wide);
    vec2 e = 0.5 - abs(fract(tile) - 0.5);
    float tone = mix(1.0, (0.80 + 0.40 * strew(floor(tile)).x) * mix(1.25, 1.0, smoothstep(0.03, 0.09, min(e.x, e.y))), near);
    float sun = mix(net(p * 0.60, 0.9), 0.98, 0.9 * smoothstep(0.10, 0.60, wide));
    color = (color * tone * (0.56 + 0.44 * sun) + vec3(0.050, 0.047, 0.040) * max(sun - 1.3, 0.0)) * exp(-vec3(0.34, 0.05, 0.03) * DEEP * (1.0 / max(-into.y, 0.3) - 1.0));
  }
  color = mix(color, textureLod(uSky, vec2(at.x, 1.0 - at.y), 1.0).rgb, 0.05 + 0.95 * turn);
#ifdef SPARKS
  color += sparks(r, 260.0) * (0.2 + 0.8 * turn);
#endif
#else
#ifdef UNLIT
#if defined(STREET)
  color = street();
#elif defined(DANCE)
  color = dance();
#elif defined(PICTURE)
  color *= vGlow;
#else
  color *= vGlow * uLift;
#endif
#else
  vec3 N = normalize(vNor);
  vec3 V = normalize(cameraPosition - vPos);
#ifdef BOTH_SIDES
  N = dot(N, V) < 0.0 ? -N : N;
#endif
  vec3 n = N;
  float bend = 1.0;
#ifdef SCAN
  vec2 lean = (texture2D(uLean, vTex).rg * 2.0 - 1.0) * uBump;
  vec3 px = dFdx(vPos), py = dFdy(vPos);
  vec2 tx = dFdx(vTex), ty = dFdy(vTex);
  vec3 across = px * ty.y - py * tx.y;
  vec3 down = py * tx.x - px * ty.x;
  float turn = tx.x * ty.y - ty.x * tx.y < 0.0 ? -1.0 : 1.0;
  n = normalize(N + (across * (lean.x * turn) / max(length(across), 1e-9)) - (down * (lean.y * turn) / max(length(down), 1e-9)));
  vec3 toLamp = normalize(uLamp - vPos);
  bend = clamp(1.0 + 1.3 * (dot(n, toLamp) - dot(N, toLamp)), 0.35, 1.7);
#endif
  vec3 light = vec3(0.0);
#ifdef LIT_MAP
  light = texture2D(uLight, vSpot).rgb * uTop.x;
  light += uFireColor * (texture2D(uFireMap, vSpot).r * uTop.y * uFire);
#endif
#ifdef LIT_CORNER
  light = vLamp.rgb + uFireColor * (vLamp.a * uFire);
#endif
  light *= bend * uGain;
  vec3 f0 = mix(vec3(0.04), color, metal);
  color *= light * (1.0 - metal);
#ifdef CLEARGLASS
  // Over what is behind it lies only its own faint colour, deeper toward its edges where one looks through more of it.
  float rim = 1.0 - clamp(dot(n, V), 0.0, 1.0);
  cover = min(vGlow * (0.4 + 2.4 * rim * rim), 0.9);
#endif
#ifdef USE_ENVMAP
  // What the surface mirrors: the ray is followed to the room's own walls, so reflections sit where they should.
  vec3 r = reflect(-V, n);
  float a = max(dot(r.xz, r.xz), 1e-5);
  float b = dot(vPos.xz, r.xz);
  float side = (-b + sqrt(max(b * b - a * (dot(vPos.xz, vPos.xz) - uShell.x * uShell.x), 0.0))) / a;
  float ends = ((r.y > 0.0 ? uShell.z : uShell.y) - vPos.y) / (abs(r.y) < 1e-4 ? 1e-4 : r.y);
  vec3 hit = normalize(vPos + r * max(min(side, ends), 0.0) - uEye);
  // Beyond the walls, in the street or the garden, there are none to follow it to.
  hit = mix(hit, r, smoothstep(1.02, 1.12, length(vPos.xz) / uShell.x));
  vec3 seen = textureCubeUV(envMap, normalize(hit), rough).rgb;
#ifdef CLEARGLASS
  seen *= (0.04 + 0.96 * pow(rim, 5.0)) * uMirror;
  float whole = clamp(cover + max(seen.r, max(seen.g, seen.b)), 0.0, 1.0);
  color = (color * cover + seen) / max(whole, 1e-3);
  cover = whole;
#else
#ifdef GLASS
  // A piece of mirror is blown, never flat: all of it gathers some of the light that falls on the wall round it, the side toward the lamps most.
  float toward = max(dot(r, normalize(vec3(0.0, 5.0, 0.0) - vPos)), 0.0);
  seen = mix(seen, seen * 0.8 + light * (0.05 + 0.55 * toward * toward * toward), metal);
#else
  // An upright face has a shelf or a cornice between it and the ceiling.
  seen *= mix(1.0, 0.2, clamp(r.y * 3.5, 0.0, 1.0) * (1.0 - abs(N.y)));
#endif
  float nv = clamp(dot(n, V), 0.0, 1.0);
  vec4 k = rough * vec4(-1.0, -0.0275, -0.572, 0.022) + vec4(1.0, 0.0425, 1.04, -0.04);
  float g = min(k.x * k.x, exp2(-9.28 * nv)) * k.x + k.y;
  vec2 ab = vec2(-1.04, 1.04) * g + k.zw;
  // Corners the light does not reach do not shine either.
  float open = smoothstep(0.0, 0.3, dot(light, vec3(0.2126, 0.7152, 0.0722)));
  color += seen * (f0 * ab.x + ab.y) * (uMirror * mix(0.12, 1.0, open));
#if defined(GLASS) && defined(SPARKS)
  color += (2.2 * sparks(r, 700.0) + 0.09 * sparks(r, 60.0)) * f0 * (metal * uMirror);
#endif
#endif
#endif
#endif
#endif
  gl_FragColor = vec4(color * uLevel, cover);
  #include <tonemapping_fragment>
  #include <colorspace_fragment>
  gl_FragColor.rgb += (grain(gl_FragCoord.xy) - 0.5) / 255.0;
}`;

function geometry(g: Group, buf: Uint8Array) {
  const geo = new THREE.BufferGeometry();
  const place = new THREE.InterleavedBuffer(shorts(buf, g.pos, g.n, 4), 4);
  geo.setAttribute('position', new THREE.InterleavedBufferAttribute(place, 3, 0));
  geo.setAttribute('fin', new THREE.InterleavedBufferAttribute(place, 1, 3));
  geo.setAttribute('oct', new THREE.BufferAttribute(shorts(buf, g.nrm, g.n, 2, 16), 2, true));
  geo.setAttribute('tex', new THREE.BufferAttribute(shorts(buf, g.tex, g.n, 2), 2));
  geo.setAttribute('ink', new THREE.BufferAttribute(octets(buf, g.ink, g.n, 4), 4, true));
  if (g.lit === 'map') geo.setAttribute('spot', new THREE.BufferAttribute(new Uint16Array(shorts(buf, g.light!, g.n, 2).buffer), 2, true));
  if (g.lit === 'corner') geo.setAttribute('lamp', new THREE.BufferAttribute(octets(buf, g.light!, g.n, 4), 4, true));
  geo.setIndex(new THREE.BufferAttribute(triangles(buf, g.index, g.tris, g.n), 1));
  // The whole room surrounds the player: never culled, so it needs no bounds.
  return geo;
}

const grey = (d: ImageData) => {
  const out = new Uint8Array(d.width * d.height);
  for (let i = 0; i < out.length; i++) out[i] = d.data[i * 4];
  return out;
};

/** The fire's share of a light map: one grey channel, in the same steps as the colour (undone in the shader). */
function fireTexture(d: ImageData) {
  // Kept linear on the card so that it can be one byte a texel; the picture itself is stored in even steps to the eye.
  const src = grey(d);
  const out = new Uint8Array(src.length);
  for (let i = 0; i < src.length; i++) out[i] = Math.round(255 * new THREE.Color().setRGB(src[i] / 255, 0, 0, THREE.SRGBColorSpace).r);
  return out;
}

/** How deep each scan's relief is; and book spines a little lighter than the lamps leave them, so they can be told apart from across the room. */
const DETAIL: Partial<Record<Slot, { bump?: number; gain?: number }>> = { walnut: { bump: 0.7 }, marble: { bump: 0.15 }, silk: { bump: 0.35 }, books: { gain: 1.6 }, pale: { bump: 0.15 }, plaster: { bump: 0.8 }, timber: { bump: 0.7 }, brick: { bump: 0.9 }, glaze: { bump: 0.8 }, coral: { bump: 0.9 }, mat: { bump: 0.8 }, wave: { bump: 0.15 }, travertine: { bump: 0.5 }, moss: { bump: 1 }, gravel: { bump: 1 } };

/** How many flames a mirror or a pool gives back. */
const SPARKS = 8;

/** The flames that show best in a piece of mirror or water: the largest and nearest to it, and `over`, the lamp above the table. */
function flamesFor(at: THREE.Vector3, glows: RoomFile['glows'], over: THREE.Vector3 | null) {
  const near = glows
    .filter((g) => g[3] < 20) // haze is no lamp
    .map((g) => ({ at: new THREE.Vector3(g[0], g[1], g[2]), size: g[3] > 12 ? 4 : g[3], color: new THREE.Color(g[4]) }))
    .sort((a, b) => b.size / (4 + b.at.distanceTo(at)) - a.size / (4 + a.at.distanceTo(at)))
    .slice(0, over ? SPARKS - 1 : SPARKS);
  const spark = near.map((g) => new THREE.Vector4(g.at.x, g.at.y, g.at.z, 1.6 + g.size));
  const color = near.map((g) => g.color.lerp(new THREE.Color('#ffffff'), 0.35));
  if (over) {
    spark.push(new THREE.Vector4(over.x, over.y, over.z, 7));
    color.push(new THREE.Color('#ffe9c8'));
  }
  return { spark, color };
}

/** Neither brick nor cloth is ever metal: a room whose finish says so has whitewashed that wall, or left its linen undyed. */
const metallic = (geo: THREE.BufferGeometry) => {
  const fin = geo.getAttribute('fin');
  for (let i = 0; i < fin.count; i++) if (fin.getX(i) >= 4000) return true;
  return false;
};

/** A bamboo that fills with water: `t` seconds after it can hold no more it tips, stands empty, and drops back on its stone with a knock. */
function tipping(t: number) {
  if (t < 0) return 0;
  if (t < 0.55) return (t / 0.55) ** 2;
  if (t < 1.1) return 1 - 0.03 * Math.sin((t - 0.55) * 12) * (1.1 - t);
  if (t < 1.45) return 1 - ((t - 1.1) / 0.35) ** 2;
  return Math.max(0, 0.07 * Math.sin((t - 1.45) * 11) * (1.75 - t) * 3);
}

/** `env` is what its polish mirrors until `reflect` has drawn the room itself. */
export async function loadLitRoom(id: string, q: QualitySpec, anisotropy: number, env: THREE.Texture | null): Promise<LitRoom> {
  // Tablets and phones hold every picture at half size: their screens show no more of it.
  const touch = typeof navigator !== 'undefined' && navigator.maxTouchPoints > 0;
  const half = q.tier !== 'high' || touch;
  const file = async (): Promise<RoomFile> => {
    const res = await fetch(asset('rooms', `${id}.room.json`));
    if (!res.ok) throw new Error(`room ${id} missing`);
    return res.json() as Promise<RoomFile>;
  };
  const sheet = async (name: string, w?: number, of = id) => {
    const d = await pixels(asset('rooms', `${of}-${name}.webp`), w);
    return dataTexture(new Uint8Array(d.data.buffer), d.width, d.height, THREE.RGBAFormat, { srgb: true, anisotropy: Math.min(8, anisotropy) });
  };
  const fires = async (name: string, w: number) => {
    if (spec.cold) return dataTexture(new Uint8Array(1), 1, 1, THREE.RedFormat, {});
    const d = await pixels(asset('rooms', `${id}-${name}.webp`), w);
    return dataTexture(fireTexture(d), d.width, d.height, THREE.RedFormat, {});
  };
  const [spec, set] = await Promise.all([
    file(),
    // Without it the room keeps the plain chairs and tables.
    fetch(asset('rooms', `${id}.set.json`)).then((r) => (r.ok ? (r.json() as Promise<Record<keyof RoomSet, PieceFile>>) : null)).catch(() => null),
  ]);
  const slots = new Set(spec.groups.map((g) => g.slot));
  const k = half ? 0.5 : 1;
  /** The room's own drawings; what is painted on its walls comes with how much of each place it covers. */
  const drawings = async () => {
    const url = (name: string) => asset('rooms', `${id}-${name}.webp`);
    const [d, a] = await Promise.all([pixels(url('art'), 2048 * k), slots.has('paint') ? pixels(url('art-a'), 2048 * k) : null]);
    if (a) for (let i = 0; i < d.data.length; i += 4) d.data[i + 3] = a.data[i];
    return dataTexture(new Uint8Array(d.data.buffer), d.width, d.height, THREE.RGBAFormat, { srgb: true, anisotropy: Math.min(8, anisotropy) });
  };
  /** What lies beyond the windows, whole wherever the room is open to it; and how much of each place is there, where trees are cut out of it. */
  const outside = async () => {
    const url = (name: string) => asset('rooms', `${id}-${name}.webp`), w = spec.sky ? 2048 : 2048 * k;
    const [d, a] = await Promise.all([pixels(url('outside'), w), slots.has('cut') ? pixels(url('outside-a'), w) : null]);
    if (a) for (let i = 0; i < d.data.length; i += 4) d.data[i + 3] = a.data[i];
    return dataTexture(new Uint8Array(d.data.buffer), d.width, d.height, THREE.RGBAFormat, { srgb: true, anisotropy: Math.min(8, anisotropy) });
  };
  const names = [...slots].filter((s): s is ScanId => s in SCANS);
  const [light, fireMap, floorLight, floorFire, rug, plan, art, books, view, ...scans] = await Promise.all([
    sheet('light', 2048 * k),
    fires('fire', 1024 * k),
    sheet('floor', 1024 * k),
    fires('floor-fire', 512 * k),
    spec.bare ? null : sheet('rug', 1024),
    // One dot a tile: never resampled.
    spec.plan ? sheet('plan') : null,
    slots.has('art') || slots.has('paint') ? drawings() : null,
    // The same good bindings stand on every shelf.
    slots.has('books') ? sheet('books', 2048 * k, 'private-club') : null,
    slots.has('view') || slots.has('cut') ? outside() : null,
    ...names.map((n) => useScan(n, half, anisotropy)),
  ]);
  const scan = new Map<Slot, Scan>(names.map((n, i) => [n, scans[i]]));
  const pictures: Partial<Record<Slot, THREE.Texture | null>> = { art, paint: art, books, view, cut: view };

  const shared = {
    uLight: { value: light },
    uFireMap: { value: fireMap },
    uTop: { value: new THREE.Vector2(spec.light, spec.fire) },
    uFireColor: { value: new THREE.Color(spec.fireColor) },
    uFire: { value: 1 },
    uLamp: { value: new THREE.Vector3(0, 9, 0) },
    uLevel: { value: 0 },
    uLift: { value: 1 },
    envMap: { value: env },
    uShell: { value: new THREE.Vector3(...(spec.shell ?? [18.6, -4.5, 13])) },
    uEye: { value: new THREE.Vector3() },
    uMirror: { value: 1 },
    uTime: { value: 0 },
    /** The time, for light that dances: it stands still for those who asked for less motion. */
    uSway: { value: 0 },
  };
  const group = new THREE.Group();
  const buf = bytes(spec.data);
  const materials: THREE.ShaderMaterial[] = [];
  const moving: { mesh: THREE.Mesh; at: THREE.Vector3; axis: THREE.Vector3; amp: number; beat: number; spin: boolean; tip: boolean; go: number; wait: number }[] = [];
  for (const g of spec.groups) {
    const s = scan.get(g.slot);
    const picture = s?.color ?? pictures[g.slot] ?? null;
    const defines: Record<string, string> = {};
    if (g.lit === 'map') defines.LIT_MAP = '';
    else if (g.lit === 'corner') defines.LIT_CORNER = '';
    else defines.UNLIT = '';
    if (picture) defines.PICTURE = '';
    if (s) defines.SCAN = '';
    if (g.slot === 'leaf') defines.BOTH_SIDES = '';
    // A picture cut out and stood up hides what is behind it, lamps' glow included, so it is let go of a little sooner at its edge.
    const card = g.slot === 'paint' && g.lit === 'corner';
    if (g.slot === 'paint') {
      defines.PAINT = '';
      defines.CLEAR = card ? '0.25' : '0.01';
    }
    if (g.slot === 'water') defines.WATER = '';
    if (g.slot === 'glass') defines.CLEARGLASS = '';
    if (g.slot === 'dance') defines.DANCE = '';
    if (g.slot === 'cut') defines.CUT = '';
    const own: Record<string, THREE.IUniform> = {};
    const geo = geometry(g, buf);
    if (g.slot === 'brick' && metallic(geo)) defines.LIME = '';
    if (g.slot === 'cloth' && metallic(geo)) defines.UNDYED = '';
    if (g.slot === 'sheesh' || g.slot === 'water') {
      if (g.slot === 'sheesh') defines.GLASS = '';
      geo.computeBoundingBox();
      const { spark, color } = flamesFor(geo.boundingBox!.getCenter(new THREE.Vector3()).divideScalar(g.scale ?? spec.scale), spec.glows, g.slot === 'sheesh' ? new THREE.Vector3(0, 6.6, 0) : null);
      // A river has its lights drawn in the picture it mirrors.
      if (spark.length && !(g.slot === 'water' && spec.mirror)) {
        defines.SPARKS = String(spark.length);
        own.uSpark = { value: spark };
        own.uSparkColor = { value: color };
      }
    }
    if (g.slot === 'paint') own.uGold = { value: new THREE.Color(LEAF) };
    if (g.slot === 'water') {
      const [r, wide, foot, top, ...place] = spec.mirror ?? spec.sky ?? [80, 1, -16, 27];
      own.uSky = { value: view };
      own.uBeyond = { value: new THREE.Vector4(r, wide, foot, top - foot) };
      own.uPlace = { value: new THREE.Vector4(...(place.length ? place : [0, 0, 1, 1])) };
    }
    if (g.slot === 'street' && spec.signs?.length) {
      defines.STREET = String(spec.signs.length);
      if (spec.rains?.length) defines.RAIN = '';
      own.uSign = { value: spec.signs.map(([x, foot, top, z, half]) => new THREE.Vector4(x, (foot + top) / 2, z, half)) };
      own.uSignColor = { value: spec.signs.map(([, foot, top, , , color, power]) => ((c) => new THREE.Vector4(c.r * power, c.g * power, c.b * power, (top - foot) / 2))(new THREE.Color(color))) };
    }
    const move = g.part ? spec.moves?.[g.part - 1] : undefined;
    const moves = move && move.kind !== 'far' ? move : undefined;
    if (moves) defines.MOVES = '';
    const m = new THREE.ShaderMaterial({
      name: `room ${g.slot} ${g.lit}`,
      vertexShader: VERT,
      fragmentShader: FRAG,
      defines,
      uniforms: { ...shared, ...own, uTile: { value: 1 / g.uv }, uTurn: { value: g.uv }, uColor: { value: picture }, uLean: { value: s?.lean ?? null }, uBump: { value: DETAIL[g.slot]?.bump ?? 1 }, uGain: { value: DETAIL[g.slot]?.gain ?? 1 } },
      side: g.slot === 'leaf' ? THREE.DoubleSide : THREE.FrontSide,
      // Paint lies on the wall it was drawn for: over it, and never between it and itself.
      ...(card || g.slot === 'cut' ? { transparent: true } : g.slot === 'dance' ? { transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, toneMapped: false, polygonOffset: true, polygonOffsetFactor: -1, polygonOffsetUnits: -2 } : g.slot === 'glass' ? { transparent: true, depthWrite: false } : g.slot === 'paint' ? { transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -1, polygonOffsetUnits: -2 } : {}),
    });
    materials.push(m);
    const mesh = new THREE.Mesh(geo, m);
    mesh.scale.setScalar(1 / (g.scale ?? spec.scale));
    mesh.frustumCulled = false;
    mesh.matrixAutoUpdate = false;
    mesh.updateMatrix();
    // The view and the lamps go last: most of them stand behind something. The trees cut out of the view come first of what
    // lets something show through, for they stand outside. Paint comes before every glow and mist, and what
    // is cut out of a picture (a spray of flowers, a tree) after the paint on the walls behind it; clear glass after both.
    mesh.renderOrder = g.slot === 'cut' ? -9.5 : g.slot === 'dance' ? -7.6 : g.slot === 'glass' ? -7.5 : g.slot === 'paint' ? (g.lit === 'map' ? -9 : -8) : g.lit === 'none' ? DRAWN.view : g.lit === 'map' ? DRAWN.walls : DRAWN.walls + 1;
    if (moves) moving.push({ mesh, at: new THREE.Vector3(...(moves.at ?? [0, 0, 0])), axis: new THREE.Vector3(...(moves.along ?? moves.axis ?? [0, 1, 0])), amp: moves.amp ?? 0, beat: moves.beat ?? 6, spin: moves.kind === 'spin', tip: moves.kind === 'tip', go: moves.kind === 'pass' ? moves.go ?? 10 : 0, wait: moves.wait ?? 0 });
    group.add(mesh);
  }
  const still = moving.map((m) => m.mesh.matrix.clone());
  const turn = new THREE.Matrix4(), away = new THREE.Matrix4();
  /** Puts everything that moves where it is at `now`; at rest it hangs as it was lit. */
  const sway = (now: number) =>
    moving.forEach((m, i) => {
      if (m.go) {
        // It sets out now and then, and waits out of sight.
        const s = Math.min(1, (((now - m.wait) % m.beat) + m.beat) % m.beat / m.go);
        m.mesh.matrix.makeTranslation(m.axis.x * s, m.axis.y * s, m.axis.z * s).multiply(still[i]);
        m.mesh.matrixWorldNeedsUpdate = true;
        return;
      }
      turn.makeRotationAxis(m.axis, m.spin ? (now / m.beat) * Math.PI * 2 : m.amp * (m.tip ? tipping(((now % m.beat) + m.beat) % m.beat - m.beat + 2) : Math.sin((now / m.beat) * Math.PI * 2)));
      m.mesh.matrix.makeTranslation(m.at).multiply(turn).multiply(away.makeTranslation(-m.at.x, -m.at.y, -m.at.z)).multiply(still[i]);
      m.mesh.matrixWorldNeedsUpdate = true;
    });
  const airs = airsOf(spec, q, shared);
  for (const a of airs) {
    a.renderOrder = -7;
    group.add(a);
  }

  let mirror: THREE.WebGLRenderTarget | undefined;
  /** three.js reads a material's `envMap` to set up its lookups (the picture itself is the shared uniform). */
  const wear = (map: THREE.Texture | null) => {
    for (const m of [...materials, ...airs.map((a) => a.material as THREE.ShaderMaterial).filter((m) => 'WET' in m.defines)])
      if (!('UNLIT' in m.defines || 'WATER' in m.defines)) (m as THREE.ShaderMaterial & { envMap: THREE.Texture | null }).envMap = map;
  };
  wear(env);
  const own: RoomSet | undefined = set ? { chair: new Piece(set.chair, scan, art), side: new Piece(set.side, scan, art), ware: new Piece(set.ware, scan, art, 1), ...(set.lamp ? { lamp: new Piece(set.lamp, scan, art, 1) } : {}) } : undefined;
  // The light that draws the table's shadows hangs over the lamp: the lamp stays out of it, or its frame would lie across the tiles.
  own?.lamp?.group.children.forEach((o) => (o.castShadow = false));
  return {
    id,
    group,
    set: own,
    floor: { light: floorLight, fire: floorFire, half: spec.floorHalf, top: spec.floor, fireTop: spec.fire, fireColor: shared.uFireColor.value, ...(plan ? { plan: { map: plan, half: spec.plan! } } : {}) },
    fire: shared.uFire,
    level: shared.uLevel,
    lamps: spec.glows.map((g) => g.slice(0, 3) as number[]),
    shell: shared.uShell,
    eye: shared.uEye,
    scans: scan,
    ...(view && spec.mirror ? { beyond: { map: view, at: spec.mirror } } : {}),
    rug,
    reflect(renderer, extras, eye) {
      const cube = new THREE.WebGLCubeRenderTarget(256, { type: THREE.HalfFloatType });
      const cam = new THREE.CubeCamera(0.2, spec.reach ?? 60, cube);
      cam.position.copy(eye);
      const scene = new THREE.Scene();
      const parent = group.parent;
      // Bare of reflections while its picture is taken.
      shared.uMirror.value = 0;
      for (const a of airs) a.visible = false;
      const level = shared.uLevel.value;
      shared.uLevel.value = 1;
      // Lamps are far brighter than a screen can show them; what they put on polish and brass is that brightness.
      shared.uLift.value = 5;
      scene.add(group, ...extras);
      const shadows = renderer.shadowMap.needsUpdate;
      cam.update(renderer, scene);
      renderer.shadowMap.needsUpdate = shadows;
      scene.remove(group, ...extras);
      parent?.add(group);
      shared.uLift.value = 1;
      shared.uMirror.value = 1;
      shared.uLevel.value = level;
      for (const a of airs) a.visible = true;
      const pmrem = new THREE.PMREMGenerator(renderer);
      mirror?.dispose();
      mirror = pmrem.fromCubemap(cube.texture);
      pmrem.dispose();
      cube.dispose();
      shared.envMap.value = mirror.texture;
      shared.uEye.value.copy(eye);
      wear(mirror.texture);
      return mirror;
    },
    update(now, calm) {
      // What only drifts about for its beauty stays away from those who asked for less motion.
      for (const a of airs) if (a.userData.drifts) a.visible = !calm;
      if (!calm) {
        sway(now);
        shared.uSway.value = now;
      }
      shared.uTime.value = now;
      shared.uFire.value = 1 + 0.1 * Math.sin(now * 5.3) * Math.sin(now * 3.1 + 1.3) + 0.06 * Math.sin(now * 11.7 + 0.4) * Math.sin(now * 2.3) + 0.03 * Math.sin(now * 19.1);
    },
    dispose() {
      for (const p of Object.values(own ?? {})) p.dispose();
      for (const o of group.children) (o as THREE.Mesh).geometry.dispose();
      for (const m of materials) m.dispose();
      for (const a of airs) (a.material as THREE.Material).dispose();
      for (const t of [light, fireMap, floorLight, floorFire, rug, plan, art, books, view]) t?.dispose();
      for (const n of names) releaseScan(n, half);
      mirror?.dispose();
    },
  };
}
