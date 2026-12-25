// Rooms at the new standard (scripts/blender/lit_rooms.py, lit_build.py): real surfaces rather than one
// picture of the whole room. The game holds the materials (scans.ts) at their full sharpness, and Blender
// supplies only the light: a map of it for the walls and big furniture, a colour at every corner of the small
// pieces, and the fire's own share kept apart so that it can flicker. Polish, brass and marble mirror the room.
//
//   rooms/<id>.room.json         the shapes, by material, packed and base64 (see write() in lit_build.py)
//   rooms/<id>-light.webp        the light map, <id>-fire.webp the fire's share of it
//   rooms/<id>-floor.webp        the same two for the floor (<id>-floor-fire.webp)
//   rooms/<id>-rug.webp          the rug, one flat colour a knot (surfaces.ts)
//   rooms/<id>-art.webp ...      paintings, book spines, and what is outside the windows; where the walls themselves are
//                                painted or inlaid, <id>-art-a.webp says how much of each place is (black: bare wall)
//   rooms/<id>.set.json          its chair, its side table and what stands on that, perhaps its lamp (furniture.ts)

import * as THREE from 'three';
import { DRAWN } from './drawOrder';
import { Piece, type PieceFile } from './furniture';
import { bytes, octets, shorts, triangles } from './packed';
import type { QualitySpec } from './quality';
import { LEAF, SCANS, asset, dataTexture, pixels, releaseScan, useScan, type Scan, type ScanId } from './scans';

/** Rooms made this way. The others are drawn by bakedRoom.ts. */
export const LIT_ROOMS = new Set<string>(['private-club', 'jaipur']);

/** `paint` lies on a wall: colour and gold leaf from the art, bare where there is none. `water` lies still and dark under the sky. */
type Slot = ScanId | 'plain' | 'art' | 'books' | 'leaf' | 'stone' | 'glow' | 'view' | 'paint' | 'water';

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

interface RoomFile {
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
  /** `lively`: how much the glow trembles, 0 for a lamp behind glass, about 1 for a bare flame. */
  glows: [x: number, y: number, z: number, size: number, color: string, lively?: number][];
  flames: [x: number, y: number, z: number, height: number][];
  /** What moves: it swings `amp` radians each way about a line through `at`, or turns round it, one beat in `beat` seconds. */
  moves?: { kind: 'swing' | 'spin' | 'far'; at?: [number, number, number]; axis?: [number, number, number]; amp?: number; beat?: number }[];
  /** Jets of water: where, how high they rise, how far down they fall and how far out. */
  waters?: [x: number, y: number, z: number, rise: number, fall: number, out: number][];
  /** The picture beyond the windows, for water to mirror: its distance, how far it runs to each side (radians), its foot and its top. */
  sky?: [radius: number, wide: number, foot: number, top: number];
  groups: Group[];
  data: string;
}

export type RoomSet = Record<'chair' | 'side' | 'ware', Piece> & { lamp?: Piece };

export interface LitRoom {
  id: string;
  group: THREE.Group;
  floor: { light: THREE.Texture; fire: THREE.Texture; half: number; top: number; fireTop: number; fireColor: THREE.Color };
  /** The fire's present strength, about 1. */
  fire: { value: number };
  /** The room's radius, floor and ceiling, and the point its reflections were drawn from. */
  shell: { value: THREE.Vector3 };
  eye: { value: THREE.Vector3 };
  /** Where its lamps are: x, y, z. */
  lamps: number[][];
  scans: Map<string, Scan>;
  rug: THREE.Texture;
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
#ifdef UNLIT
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
#ifdef UNLIT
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
#ifdef UNLIT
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
#if defined(SPARKS) || defined(WATER)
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
#endif
float grain(vec2 p) { return fract(52.9829189 * fract(dot(p, vec2(0.06711056, 0.00583715)))); }
void main() {
  vec3 color = vInk;
  float rough = vFin.x, metal = vFin.y, cover = 1.0;
#ifdef PICTURE
  vec4 s = texture2D(uColor, vTex);
#ifdef PAINT
  cover = s.a;
  if (cover < CLEAR) discard;
  // One colour of the art stands for gold leaf, and shines as it would.
  float gold = 1.0 - smoothstep(0.05, 0.17, distance(sqrt(s.rgb), sqrt(uGold)));
  metal = max(metal, gold);
  rough = mix(rough, 0.36, gold);
#endif
  color *= s.rgb;
#ifdef SCAN
  rough = clamp(rough * s.a, 0.04, 1.0);
#ifdef GLASS
  // Silvered glass between ribs of stucco: whatever is polished in this scan is a mirror.
  metal = max(metal, 1.0 - smoothstep(0.2, 0.5, s.a));
#endif
#endif
#endif
#ifdef WATER
  vec3 up = vec3(0.0, 1.0, 0.0);
  vec3 eye = normalize(cameraPosition - vPos);
  vec2 q = vPos.xz * 2.3;
  // Rings from the fountain and the evening air, flattened with distance so that they never shimmer.
  float far = 1.0 / (1.0 + 0.02 * dot(cameraPosition - vPos, cameraPosition - vPos));
  vec2 w = vec2(sin(q.x * 1.7 + q.y * 2.9 + uTime * 1.9) + 0.6 * sin(q.x * 4.1 - q.y * 2.3 - uTime * 2.7), sin(q.y * 2.1 - q.x * 2.2 + uTime * 1.6) + 0.6 * sin(q.y * 4.7 + q.x * 1.9 + uTime * 2.3)) * (0.018 + 0.05 * far);
  vec3 r = reflect(-eye, normalize(up + vec3(w.x, 0.0, w.y)));
  r.y = abs(r.y) + 0.004;
  float a = max(dot(r.xz, r.xz), 1e-5), b = dot(vPos.xz, r.xz);
  vec3 hit = vPos + r * ((-b + sqrt(max(b * b - a * (dot(vPos.xz, vPos.xz) - uBeyond.x * uBeyond.x), 0.0))) / a);
  vec2 at = vec2(0.5 + 0.5 * atan(hit.x, -hit.z) / uBeyond.y, clamp((hit.y - uBeyond.z) / uBeyond.w, 0.02, 0.98));
  float turn = pow(1.0 - clamp(dot(eye, up), 0.0, 1.0), 5.0);
  color = mix(color, textureLod(uSky, vec2(at.x, 1.0 - at.y), 1.0).rgb, 0.05 + 0.95 * turn);
#ifdef SPARKS
  color += sparks(r, 260.0) * (0.2 + 0.8 * turn);
#endif
#else
#ifdef UNLIT
#ifdef PICTURE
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
#ifdef USE_ENVMAP
  // What the surface mirrors: the ray is followed to the room's own walls, so reflections sit where they should.
  vec3 r = reflect(-V, n);
  float a = max(dot(r.xz, r.xz), 1e-5);
  float b = dot(vPos.xz, r.xz);
  float side = (-b + sqrt(max(b * b - a * (dot(vPos.xz, vPos.xz) - uShell.x * uShell.x), 0.0))) / a;
  float ends = ((r.y > 0.0 ? uShell.z : uShell.y) - vPos.y) / (abs(r.y) < 1e-4 ? 1e-4 : r.y);
  vec3 hit = vPos + r * max(min(side, ends), 0.0) - uEye;
  vec3 seen = textureCubeUV(envMap, normalize(hit), rough).rgb;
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
  gl_FragColor = vec4(color * uLevel, cover);
  #include <tonemapping_fragment>
  #include <colorspace_fragment>
  gl_FragColor.rgb += (grain(gl_FragCoord.xy) - 0.5) / 255.0;
}`;

/** Soft light round every lamp, all in one draw: the bloom a lens would give it. */
const HALO_VERT = /* glsl */ `
attribute vec4 at;
attribute vec3 tone;
attribute float lively;
uniform float uTime;
varying vec2 vAt;
varying vec3 vTone;
void main() {
  vAt = position.xy;
  // A bare flame breathes, each in its own time.
  float t = uTime + dot(at.xyz, vec3(3.7, 1.9, 5.3));
  vTone = tone * (1.0 + lively * (0.13 * sin(t * 5.1) * sin(t * 2.7 + 1.0) + 0.09 * sin(t * 11.3) * sin(t * 3.9)));
  vec4 p = viewMatrix * vec4(at.xyz, 1.0);
  p.xy += position.xy * at.w * 0.5;
  // Far enough toward the player to clear the lampshade it surrounds.
  p.z += at.w * 0.45;
  gl_Position = projectionMatrix * p;
}`;
const HALO_FRAG = /* glsl */ `
varying vec2 vAt;
varying vec3 vTone;
uniform float uLevel;
void main() {
  float d = 1.0 - min(length(vAt), 1.0);
  gl_FragColor = vec4(vTone * (d * d * d * 0.55 + d * d * 0.1) * uLevel, 1.0);
  #include <colorspace_fragment>
}`;

/** The fire: sheets of flame that climb, fold over each other and tear off at the top. */
const FLAME_VERT = /* glsl */ `
attribute vec4 at;
varying vec2 vAt;
varying float vSeed;
void main() {
  vAt = position.xy;
  vSeed = fract(at.x * 3.7 + at.z * 1.9 + at.w * 5.3) * 40.0;
  vec3 c = at.xyz;
  vec3 look = cameraPosition - c;
  vec2 f = normalize(look.xz + vec2(1e-4));
  vec3 p = c + vec3(f.y, 0.0, -f.x) * position.x * at.w * 0.7 + vec3(0.0, (position.y * 0.5 + 0.5) * at.w * 1.5, 0.0);
  gl_Position = projectionMatrix * viewMatrix * vec4(p, 1.0);
}`;
const FLAME_FRAG = /* glsl */ `
varying vec2 vAt;
varying float vSeed;
uniform float uTime;
uniform float uLevel;
float h(vec2 p) { vec3 q = fract(vec3(p.xyx) * 0.1031); q += dot(q, q.yzx + 33.33); return fract((q.x + q.y) * q.z); }
float noise(vec2 p) {
  vec2 i = floor(p), f = fract(p);
  f = f * f * f * (f * (f * 6.0 - 15.0) + 10.0);
  return mix(mix(h(i), h(i + vec2(1.0, 0.0)), f.x), mix(h(i + vec2(0.0, 1.0)), h(i + vec2(1.0, 1.0)), f.x), f.y);
}
float fbm(vec2 p) {
  float v = 0.0, a = 0.5;
  for (int i = 0; i < 4; i++) { v += a * noise(p); p = mat2(1.6, 1.2, -1.2, 1.6) * p + 7.3; a *= 0.5; }
  return v;
}
void main() {
  float y = vAt.y * 0.5 + 0.5;
  float t = uTime * 1.25;
  vec2 p = vec2(vAt.x * 1.7 + vSeed, y * 1.9);
  // The air folds the flame: slow and wide low down, quick and fine toward the tips.
  vec2 fold = vec2(fbm(p * 1.6 - vec2(0.0, t * 1.5)), fbm(p * 1.6 + vec2(5.2, -t * 1.7))) - 0.47;
  float x = vAt.x + fold.x * (0.35 + 1.15 * y);
  float n = fbm(vec2(x * 2.6 + vSeed, y * 1.7 - t * 2.1) + fold * 1.4);
  // Tongues rise to different heights across the hearth.
  float reach = 0.5 + 0.5 * noise(vec2(x * 2.3 + vSeed * 1.7, t * 0.9));
  float side = 1.0 - smoothstep(0.18, 0.92, abs(x) + 0.16 * y);
  float v = side * (1.12 - y / (0.34 + 0.62 * reach)) + (n - 0.5) * (0.75 + 1.1 * y);
  v *= smoothstep(0.0, 0.1, y) * smoothstep(0.98, 0.62, y) * smoothstep(1.0, 0.8, abs(vAt.x));
  float a = clamp(v, 0.0, 1.0);
  // Embers' red at the thin edges, through orange, to the pale yellow heart low down.
  vec3 c = vec3(0.95, 0.17, 0.014) * smoothstep(0.02, 0.5, a) + vec3(0.6, 0.32, 0.06) * smoothstep(0.22, 0.75, a) + vec3(0.42, 0.42, 0.24) * smoothstep(0.55, 1.0, a) * (1.0 - 0.6 * y);
  gl_FragColor = vec4(c * uLevel, 1.0);
  #include <tonemapping_fragment>
  #include <colorspace_fragment>
}`;

/** Falling water: drops thrown from the nozzle that rise, turn over and fall, each round its own side of the bowl. */
const WATER_VERT = /* glsl */ `
attribute vec4 at;
attribute vec4 way;
uniform float uTime;
uniform float uPixels;
varying float vLit;
void main() {
  // way: which way it goes, how far out for its size, when it sets off. position: how high it rises, how far it falls, how far out.
  float peak = sqrt(position.x) / (sqrt(position.x) + sqrt(position.x + position.y));
  float s = fract(way.w + uTime * 0.62);
  float y = position.x * (1.0 - (s - peak) * (s - peak) / (peak * peak));
  float r = position.z * way.z * s;
  vec4 p = viewMatrix * vec4(at.xyz + vec3(cos(way.x) * r, y, sin(way.x) * r), 1.0);
  gl_Position = projectionMatrix * p;
  gl_PointSize = clamp(uPixels * at.w * (0.6 + 0.8 * way.y) / -p.z, 1.0, 9.0);
  vLit = (0.35 + 0.65 * way.y) * smoothstep(0.0, 0.05, s) * smoothstep(1.0, 0.86, s);
}`;
const WATER_FRAG = /* glsl */ `
varying float vLit;
uniform float uLevel;
void main() {
  vec2 d = gl_PointCoord * 2.0 - 1.0;
  float a = max(0.0, 1.0 - dot(d, d));
  gl_FragColor = vec4(vec3(0.86, 0.82, 0.95) * (a * a * vLit * 0.42 * uLevel), 1.0);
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

/** Every jet's drops, in one draw. */
function drops(waters: NonNullable<RoomFile['waters']>, each: number, material: THREE.ShaderMaterial) {
  const place: number[] = [], way: number[] = [], jet: number[] = [];
  let seed = 7;
  const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
  for (const [x, y, z, rise, fall, out] of waters)
    for (let i = 0; i < each; i++) {
      place.push(x, y, z, 0.05);
      way.push(rnd() * Math.PI * 2, rnd(), 0.35 + 0.65 * Math.sqrt(rnd()), rnd());
      jet.push(rise, fall, out);
    }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(jet, 3));
  g.setAttribute('at', new THREE.Float32BufferAttribute(place, 4));
  g.setAttribute('way', new THREE.Float32BufferAttribute(way, 4));
  const p = new THREE.Points(g, material);
  p.frustumCulled = false;
  p.onBeforeRender = (renderer, _scene, camera) => {
    material.uniforms.uPixels.value = renderer.domElement.height * (camera as THREE.PerspectiveCamera).projectionMatrix.elements[5] * 0.5;
  };
  return p;
}

/** Four-cornered cards that face the player, one for each of `at` (x, y, z, size). */
function cards(at: number[][], tones: string[] | null, material: THREE.ShaderMaterial, lively?: number[]) {
  const g = new THREE.InstancedBufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute([-1, -1, 0, 1, -1, 0, 1, 1, 0, -1, 1, 0], 3));
  g.setIndex([0, 1, 2, 0, 2, 3]);
  g.setAttribute('at', new THREE.InstancedBufferAttribute(new Float32Array(at.flat()), 4));
  if (tones) g.setAttribute('tone', new THREE.InstancedBufferAttribute(new Float32Array(tones.flatMap((t) => new THREE.Color(t).toArray())), 3));
  if (lively) g.setAttribute('lively', new THREE.InstancedBufferAttribute(new Float32Array(lively), 1));
  g.instanceCount = at.length;
  const m = new THREE.Mesh(g, material);
  m.frustumCulled = false;
  return m;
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
const DETAIL: Partial<Record<Slot, { bump?: number; gain?: number }>> = { walnut: { bump: 0.7 }, marble: { bump: 0.15 }, silk: { bump: 0.35 }, books: { gain: 1.6 }, pale: { bump: 0.15 }, plaster: { bump: 0.8 } };

/** How many flames a mirror or a pool gives back. */
const SPARKS = 8;

/** The flames that show best in a piece of mirror or water: the largest and nearest to it, and `over`, the lamp above the table. */
function flamesFor(at: THREE.Vector3, glows: RoomFile['glows'], over: THREE.Vector3 | null) {
  const near = glows
    .map((g) => ({ at: new THREE.Vector3(g[0], g[1], g[2]), size: g[3], color: new THREE.Color(g[4]) }))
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
  const sheet = async (name: string, w: number, repeat = false) => {
    const d = await pixels(asset('rooms', `${id}-${name}.webp`), w);
    return dataTexture(new Uint8Array(d.data.buffer), d.width, d.height, THREE.RGBAFormat, { srgb: true, repeat, anisotropy: Math.min(8, anisotropy) });
  };
  const fires = async (name: string, w: number) => {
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
  const names = [...slots].filter((s): s is ScanId => s in SCANS);
  const [light, fireMap, floorLight, floorFire, rug, art, books, view, ...scans] = await Promise.all([
    sheet('light', 2048 * k),
    fires('fire', 1024 * k),
    sheet('floor', 1024 * k),
    fires('floor-fire', 512 * k),
    sheet('rug', 1024),
    slots.has('art') || slots.has('paint') ? drawings() : null,
    slots.has('books') ? sheet('books', 2048 * k) : null,
    slots.has('view') ? sheet('outside', spec.sky ? 2048 : 2048 * k) : null,
    ...names.map((n) => useScan(n, half, anisotropy)),
  ]);
  const scan = new Map<Slot, Scan>(names.map((n, i) => [n, scans[i]]));
  const pictures: Partial<Record<Slot, THREE.Texture | null>> = { art, paint: art, books, view };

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
  };
  const group = new THREE.Group();
  const buf = bytes(spec.data);
  const materials: THREE.ShaderMaterial[] = [];
  const moving: { mesh: THREE.Mesh; at: THREE.Vector3; axis: THREE.Vector3; amp: number; beat: number; spin: boolean }[] = [];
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
    const own: Record<string, THREE.IUniform> = {};
    const geo = geometry(g, buf);
    if (g.slot === 'sheesh' || g.slot === 'water') {
      if (g.slot === 'sheesh') defines.GLASS = '';
      geo.computeBoundingBox();
      const { spark, color } = flamesFor(geo.boundingBox!.getCenter(new THREE.Vector3()).divideScalar(g.scale ?? spec.scale), spec.glows, g.slot === 'sheesh' ? new THREE.Vector3(0, 6.6, 0) : null);
      if (spark.length) {
        defines.SPARKS = String(spark.length);
        own.uSpark = { value: spark };
        own.uSparkColor = { value: color };
      }
    }
    if (g.slot === 'paint') own.uGold = { value: new THREE.Color(LEAF) };
    if (g.slot === 'water') {
      const [r, wide, foot, top] = spec.sky ?? [80, 1, -16, 27];
      own.uSky = { value: view };
      own.uBeyond = { value: new THREE.Vector4(r, wide, foot, top - foot) };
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
      ...(card ? { transparent: true } : g.slot === 'paint' ? { transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -1, polygonOffsetUnits: -2 } : {}),
    });
    materials.push(m);
    const mesh = new THREE.Mesh(geo, m);
    mesh.scale.setScalar(1 / (g.scale ?? spec.scale));
    mesh.frustumCulled = false;
    mesh.matrixAutoUpdate = false;
    mesh.updateMatrix();
    // The view and the lamps go last: most of them stand behind something. Paint comes before every glow and mist, and what
    // is cut out of a picture (a spray of flowers, a tree) after the paint on the walls behind it.
    mesh.renderOrder = g.slot === 'paint' ? (g.lit === 'map' ? -9 : -8) : g.lit === 'none' ? DRAWN.view : g.lit === 'map' ? DRAWN.walls : DRAWN.walls + 1;
    if (moves) moving.push({ mesh, at: new THREE.Vector3(...(moves.at ?? [0, 0, 0])), axis: new THREE.Vector3(...(moves.axis ?? [0, 1, 0])), amp: moves.amp ?? 0, beat: moves.beat ?? 6, spin: moves.kind === 'spin' });
    group.add(mesh);
  }
  const still = moving.map((m) => m.mesh.matrix.clone());
  const turn = new THREE.Matrix4(), away = new THREE.Matrix4();
  /** Puts everything that moves where it is at `now`; at rest it hangs as it was lit. */
  const sway = (now: number) =>
    moving.forEach((m, i) => {
      turn.makeRotationAxis(m.axis, m.spin ? (now / m.beat) * Math.PI * 2 : m.amp * Math.sin((now / m.beat) * Math.PI * 2));
      m.mesh.matrix.makeTranslation(m.at).multiply(turn).multiply(away.makeTranslation(-m.at.x, -m.at.y, -m.at.z)).multiply(still[i]);
      m.mesh.matrixWorldNeedsUpdate = true;
    });
  const add = (vertexShader: string, fragmentShader: string) =>
    new THREE.ShaderMaterial({ vertexShader, fragmentShader, uniforms: { uTime: shared.uTime, uLevel: shared.uLevel }, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending });
  const airs: (THREE.Mesh | THREE.Points)[] = [];
  if (spec.glows.length) airs.push(cards(spec.glows.map((g) => g.slice(0, 4) as number[]), spec.glows.map((g) => g[4]), add(HALO_VERT, HALO_FRAG), spec.glows.map((g) => g[5] ?? 0)));
  if (spec.flames.length) airs.push(cards(spec.flames, null, add(FLAME_VERT, FLAME_FRAG)));
  if (spec.waters?.length && q.props) {
    const m = add(WATER_VERT, WATER_FRAG);
    m.uniforms = { ...m.uniforms, uPixels: { value: 500 } };
    airs.push(drops(spec.waters, q.tier === 'high' ? 420 : 260, m));
  }
  for (const a of airs) {
    a.renderOrder = -7;
    group.add(a);
  }

  let mirror: THREE.WebGLRenderTarget | undefined;
  /** three.js reads a material's `envMap` to set up its lookups (the picture itself is the shared uniform). */
  const wear = (map: THREE.Texture | null) => {
    for (const m of materials) if (!('UNLIT' in m.defines || 'WATER' in m.defines)) (m as THREE.ShaderMaterial & { envMap: THREE.Texture | null }).envMap = map;
  };
  wear(env);
  const own: RoomSet | undefined = set ? { chair: new Piece(set.chair, scan, art), side: new Piece(set.side, scan, art), ware: new Piece(set.ware, scan, art, 1), ...(set.lamp ? { lamp: new Piece(set.lamp, scan, art, 1) } : {}) } : undefined;
  return {
    id,
    group,
    set: own,
    floor: { light: floorLight, fire: floorFire, half: spec.floorHalf, top: spec.floor, fireTop: spec.fire, fireColor: shared.uFireColor.value },
    fire: shared.uFire,
    level: shared.uLevel,
    lamps: spec.glows.map((g) => g.slice(0, 3) as number[]),
    shell: shared.uShell,
    eye: shared.uEye,
    scans: scan,
    rug,
    reflect(renderer, extras, eye) {
      const cube = new THREE.WebGLCubeRenderTarget(256, { type: THREE.HalfFloatType });
      const cam = new THREE.CubeCamera(0.2, 60, cube);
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
      if (!calm) sway(now);
      shared.uTime.value = now;
      shared.uFire.value = 1 + 0.1 * Math.sin(now * 5.3) * Math.sin(now * 3.1 + 1.3) + 0.06 * Math.sin(now * 11.7 + 0.4) * Math.sin(now * 2.3) + 0.03 * Math.sin(now * 19.1);
    },
    dispose() {
      for (const p of Object.values(own ?? {})) p.dispose();
      for (const o of group.children) (o as THREE.Mesh).geometry.dispose();
      for (const m of materials) m.dispose();
      for (const a of airs) (a.material as THREE.Material).dispose();
      for (const t of [light, fireMap, floorLight, floorFire, rug, art, books, view]) t?.dispose();
      for (const n of names) releaseScan(n, half);
      mirror?.dispose();
    },
  };
}
