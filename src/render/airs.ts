// What hangs in the air of a lit room (litRoom.ts): the glow round its lamps, flames, fountains, steam, and the sun coming
// in through a window. All of it is light laid over the picture, so none of it hides anything, and each kind is one draw.

import * as THREE from 'three';
import type { QualitySpec } from './quality';
import { FLOOR_Y } from './room';

/** Where a room's airs are, from its file (lit_build.py). */
export interface Airs {
  /** `lively`: how much the glow trembles, 0 for a lamp behind glass, about 1 for a bare flame. */
  glows: [x: number, y: number, z: number, size: number, color: string, lively?: number][];
  flames: [x: number, y: number, z: number, height: number][];
  /** Jets of water: where, how high they rise, how far down they fall and how far out. */
  waters?: [x: number, y: number, z: number, rise: number, fall: number, out: number][];
  /** Steam: where it rises from, how high, how wide it grows and how thick it is. */
  steams?: [x: number, y: number, z: number, rise: number, wide: number, thick: number][];
  /**
   * Air lit by the sun behind a row of windows: a corner of the row, its two sides and the way the light falls (three
   * numbers each), how thick the air is, the light's colour, how many windows are in the row, into how many lights each is
   * cut across and up, how much of its width each post takes, and from what share of its height the glass is coloured.
   */
  shafts?: (number | string)[][];
}

type Shared = { uTime: THREE.IUniform<number>; uLevel: THREE.IUniform<number> };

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

/** Steam: puffs that rise, widen, curl and thin out to nothing. */
const STEAM_VERT = /* glsl */ `
attribute vec4 at;
attribute vec4 puff;
uniform float uTime;
varying vec2 vAt;
varying vec3 vRoll;
void main() {
  vAt = position.xy;
  float s = fract(puff.x + uTime * 0.17), seed = puff.w;
  vec3 c = at.xyz;
  c.y += at.w * s * (1.5 - 0.5 * s);
  // The air of the room takes it this way and that, the more the higher it is.
  c.x += puff.y * 0.55 * s * sin(uTime * 0.7 + seed + s * 4.0);
  c.z += puff.y * 0.45 * s * cos(uTime * 0.6 + seed * 1.7 + s * 3.0);
  float turn = seed + s * 1.6, r = puff.y * (0.32 + 0.68 * s);
  vec4 p = viewMatrix * vec4(c, 1.0);
  p.xy += mat2(cos(turn), sin(turn), -sin(turn), cos(turn)) * position.xy * r;
  gl_Position = projectionMatrix * p;
  vRoll = vec3(seed * 3.7, uTime * 0.28 + seed, puff.z * smoothstep(0.0, 0.2, s) * (1.0 - s) * (1.0 - s));
}`;
const STEAM_FRAG = /* glsl */ `
varying vec2 vAt;
varying vec3 vRoll;
uniform float uLevel;
float h(vec2 p) { vec3 q = fract(vec3(p.xyx) * 0.1031); q += dot(q, q.yzx + 33.33); return fract((q.x + q.y) * q.z); }
float noise(vec2 p) {
  vec2 i = floor(p), f = fract(p);
  f = f * f * (3.0 - 2.0 * f);
  return mix(mix(h(i), h(i + vec2(1.0, 0.0)), f.x), mix(h(i + vec2(0.0, 1.0)), h(i + vec2(1.0, 1.0)), f.x), f.y);
}
void main() {
  float d = 1.0 - dot(vAt, vAt);
  if (d <= 0.0) discard;
  vec2 p = vAt * 1.5 + vRoll.xy;
  p += (noise(p * 1.3) - 0.5) * 1.1;
  float n = noise(p) * 0.6 + noise(p * 2.3 + 5.0) * 0.28 + noise(p * 5.1 + 9.0) * 0.12;
  gl_FragColor = vec4(vec3(1.0, 0.97, 0.92) * (d * d * smoothstep(0.24, 0.82, n) * vRoll.z * uLevel), 1.0);
}`;

/** One place in the air of a shaft, in the shaft's own measure (0 to 1 across, up and along): how much sun reaches it. */
const SUNLIT = /* glsl */ `
uniform vec4 uBars;
uniform float uGlass;
vec3 sunlit(vec3 q) {
  // The further from the window, the softer its bars.
  float soft = 0.05 + 0.32 * q.z;
  float at = q.x * uBars.x, w = fract(at), post = uBars.w;
  float open = smoothstep(post - soft * 0.12, post + soft * 0.12, min(w, 1.0 - w));
  float a = (w - post) / (1.0 - 2.0 * post) * uBars.y, b = q.y * uBars.z;
  vec2 bar = abs(fract(vec2(a, b) + 0.5) - 0.5);
  open *= mix(0.45, 1.0, smoothstep(0.0, 0.08 + soft, bar.x)) * mix(0.55, 1.0, smoothstep(0.0, 0.08 + soft, bar.y));
  open *= smoothstep(0.0, 0.04, q.y) * smoothstep(1.0, 0.96, q.y);
  // Coloured lights over the clear ones.
  float tall = smoothstep(uGlass - 0.02, uGlass + 0.02, q.y);
  vec3 stain = 0.5 + 0.5 * cos(6.2831853 * (floor(a) * 0.37 + floor(at) * 0.21 + vec3(0.0, 0.33, 0.67)));
  return mix(vec3(1.0), stain * 0.9 + 0.08, tall) * open;
}`;

/** The sun in the air: the ray to each pixel is followed through the slanting box of light behind the windows. */
const SHAFT_VERT = /* glsl */ `
varying vec3 vAir;
void main() {
  vec4 world = modelMatrix * vec4(position, 1.0);
  vAir = world.xyz;
  gl_Position = projectionMatrix * viewMatrix * world;
}`;
const SHAFT_FRAG = /* glsl */ `
varying vec3 vAir;
uniform mat4 uInto;
uniform vec3 uTone;
uniform vec3 uFall;
uniform float uThick;
uniform float uGround;
uniform float uLevel;
uniform float uTime;
${SUNLIT}
float grain(vec2 p) { return fract(52.9829189 * fract(dot(p, vec2(0.06711056, 0.00583715)))); }
void main() {
  vec3 ray = vAir - cameraPosition;
  vec3 o = (uInto * vec4(cameraPosition, 1.0)).xyz, d = mat3(uInto) * ray;
  d = mix(d, vec3(1e-5), lessThan(abs(d), vec3(1e-5)));
  vec3 t0 = -o / d, t1 = (1.0 - o) / d, lo = min(t0, t1), hi = max(t0, t1);
  float a = max(max(lo.x, lo.y), max(lo.z, 0.0)), b = min(min(hi.x, hi.y), hi.z);
  // It ends on the floor.
  if (ray.y < -1e-4) b = min(b, (uGround - cameraPosition.y) / ray.y);
  if (b <= a) discard;
  vec3 sum = vec3(0.0);
  float j = grain(gl_FragCoord.xy);
  for (int i = 0; i < STEPS; i++) {
    vec3 q = o + d * mix(a, b, (float(i) + j) / float(STEPS));
    // Dust drifts through it in slow clouds.
    float dust = 0.8 + 0.2 * sin(q.x * 19.0 + uTime * 0.13 + 2.0 * sin(q.y * 7.0 - uTime * 0.09)) * sin(q.y * 9.0 + q.z * 5.0 + uTime * 0.11);
    sum += sunlit(q) * (dust * smoothstep(0.0, 0.03, q.z) * (1.0 - 0.45 * q.z));
  }
  float far = length(ray);
  // Air is brightest looked at toward the sun.
  float toward = 0.45 + 1.1 * pow(0.5 - 0.5 * dot(ray / far, uFall), 3.0);
  gl_FragColor = vec4(uTone * (sum / float(STEPS)) * ((1.0 - exp(-(b - a) * far * uThick)) * toward * uLevel), 1.0);
  gl_FragColor.rgb += (grain(gl_FragCoord.xy + 7.0) - 0.5) / 255.0;
}`;

/** Motes of dust adrift in it, that show only where the sun reaches them. */
const MOTE_VERT = /* glsl */ `
attribute vec4 seed;
uniform mat4 uBox;
uniform float uGround;
uniform float uTime;
uniform float uPixels;
varying vec3 vMote;
${SUNLIT}
void main() {
  float t = uTime * 0.006 * (0.5 + seed.w);
  vec3 q = fract(position + vec3(0.012 * sin(uTime * 0.21 + seed.x), -t + 0.02 * sin(uTime * 0.17 + seed.y), t * 0.7 + 0.01 * sin(uTime * 0.13 + seed.z)));
  vec4 world = uBox * vec4(q, 1.0);
  vec4 p = viewMatrix * world;
  gl_Position = projectionMatrix * p;
  float px = uPixels * 0.014 * (0.6 + 0.8 * seed.w) / -p.z;
  gl_PointSize = clamp(px, 1.0, 4.0) + 1.0;
  // A speck smaller than a pixel is a fainter pixel.
  vMote = sunlit(q) * (min(1.0, px * px) * (0.5 + 0.5 * sin(uTime * (0.5 + seed.w) + seed.x * 9.0)) * step(uGround + 0.05, world.y));
}`;
const MOTE_FRAG = /* glsl */ `
varying vec3 vMote;
uniform vec3 uTone;
uniform float uLevel;
void main() {
  vec2 d = gl_PointCoord * 2.0 - 1.0;
  float a = max(0.0, 1.0 - dot(d, d));
  gl_FragColor = vec4(uTone * vMote * (a * 0.55 * uLevel), 1.0);
}`;

/** The same numbers every time, so a room looks the same whenever it is drawn. */
function dice(seed: number) {
  return () => (seed = (seed * 16807) % 2147483647) / 2147483647;
}

/** A point's size on the screen depends on how many pixels the picture has. */
function scaled(p: THREE.Points<THREE.BufferGeometry, THREE.ShaderMaterial>) {
  p.frustumCulled = false;
  p.onBeforeRender = (renderer, _scene, camera) => {
    p.material.uniforms.uPixels.value = renderer.domElement.height * (camera as THREE.PerspectiveCamera).projectionMatrix.elements[5] * 0.5;
  };
  return p;
}

/** Every jet's drops, in one draw. */
function drops(waters: NonNullable<Airs['waters']>, each: number, material: THREE.ShaderMaterial) {
  const place: number[] = [], way: number[] = [], jet: number[] = [];
  const rnd = dice(7);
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
  return scaled(new THREE.Points(g, material));
}

/** Four-cornered cards that face the player, one for each of `at` (x, y, z, size), with whatever else each has of its own. */
function cards(at: number[][], material: THREE.ShaderMaterial, more: Record<string, { each: number; of: number[] }> = {}) {
  const g = new THREE.InstancedBufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute([-1, -1, 0, 1, -1, 0, 1, 1, 0, -1, 1, 0], 3));
  g.setIndex([0, 1, 2, 0, 2, 3]);
  g.setAttribute('at', new THREE.InstancedBufferAttribute(new Float32Array(at.flat()), 4));
  for (const [name, a] of Object.entries(more)) g.setAttribute(name, new THREE.InstancedBufferAttribute(new Float32Array(a.of), a.each));
  g.instanceCount = at.length;
  const m = new THREE.Mesh(g, material);
  m.frustumCulled = false;
  return m;
}

/** One row of windows' worth of lit air, and the motes in it. */
function sunbeam(row: (number | string)[], shared: Shared, q: QualitySpec): (THREE.Mesh | THREE.Points)[] {
  const n = row as number[];
  const [corner, across, up, fall] = [0, 3, 6, 9].map((i) => new THREE.Vector3(n[i], n[i + 1], n[i + 2]));
  const box = new THREE.Matrix4().makeBasis(across, up, fall).setPosition(corner);
  const into = box.clone().invert();
  const uniforms = {
    ...shared,
    uBox: { value: box },
    uInto: { value: into },
    uFall: { value: fall.clone().normalize() },
    uThick: { value: n[12] * 0.05 },
    uTone: { value: new THREE.Color(row[13] as string) },
    uBars: { value: new THREE.Vector4(n[14], n[15], n[16], n[17]) },
    uGlass: { value: n[18] },
    uGround: { value: FLOOR_Y },
    uPixels: { value: 500 },
  };
  const material = (vertexShader: string, fragmentShader: string, defines = {}) =>
    new THREE.ShaderMaterial({ vertexShader, fragmentShader, defines, uniforms, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending });
  const air = new THREE.Mesh(new THREE.BoxGeometry(1, 1, 1).translate(0.5, 0.5, 0.5).applyMatrix4(box), material(SHAFT_VERT, SHAFT_FRAG, { STEPS: q.tier === 'high' ? 14 : 7 }));
  air.frustumCulled = false;
  const flipped = box.determinant() < 0;
  const eye = new THREE.Vector3();
  air.onBeforeRender = (_renderer, _scene, camera) => {
    // From outside, what stands in front of the lit air hides it; from inside it is all round.
    const p = eye.setFromMatrixPosition(camera.matrixWorld).applyMatrix4(into);
    const inside = [p.x, p.y, p.z].every((v) => v > -0.03 && v < 1.03);
    air.material.side = inside !== flipped ? THREE.BackSide : THREE.FrontSide;
    air.material.depthTest = !inside;
  };
  const rnd = dice(11), at: number[] = [], seed: number[] = [];
  for (let i = 0; i < (q.tier === 'high' ? 420 : 240); i++) {
    at.push(rnd(), rnd(), rnd());
    seed.push(rnd() * 6.28, rnd() * 6.28, rnd() * 6.28, rnd());
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(at, 3));
  g.setAttribute('seed', new THREE.Float32BufferAttribute(seed, 4));
  return [air, scaled(new THREE.Points(g, material(MOTE_VERT, MOTE_FRAG)))];
}

/** Everything a room has in its air. */
export function airsOf(room: Airs, q: QualitySpec, shared: Shared): (THREE.Mesh | THREE.Points)[] {
  const add = (vertexShader: string, fragmentShader: string) =>
    new THREE.ShaderMaterial({ vertexShader, fragmentShader, uniforms: { uTime: shared.uTime, uLevel: shared.uLevel }, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending });
  const out: (THREE.Mesh | THREE.Points)[] = [];
  if (room.glows.length)
    out.push(
      cards(room.glows.map((g) => g.slice(0, 4) as number[]), add(HALO_VERT, HALO_FRAG), {
        tone: { each: 3, of: room.glows.flatMap((g) => new THREE.Color(g[4]).toArray()) },
        lively: { each: 1, of: room.glows.map((g) => g[5] ?? 0) },
      }),
    );
  if (room.flames.length) out.push(cards(room.flames, add(FLAME_VERT, FLAME_FRAG)));
  if (!q.props) return out;
  if (room.waters?.length) {
    const m = add(WATER_VERT, WATER_FRAG);
    m.uniforms = { ...m.uniforms, uPixels: { value: 500 } };
    out.push(drops(room.waters, q.tier === 'high' ? 420 : 260, m));
  }
  if (room.steams?.length) {
    const rnd = dice(5), each = q.tier === 'high' ? 10 : 7, at: number[][] = [], puff: number[] = [];
    for (const [x, y, z, rise, wide, thick] of room.steams)
      for (let i = 0; i < each; i++) {
        at.push([x + (rnd() - 0.5) * wide * 0.5, y, z + (rnd() - 0.5) * wide * 0.5, rise * (0.75 + 0.5 * rnd())]);
        puff.push((i + rnd() * 0.6) / each, wide * (0.8 + 0.4 * rnd()), thick * 0.34, rnd() * 20);
      }
    out.push(cards(at, add(STEAM_VERT, STEAM_FRAG), { puff: { each: 4, of: puff } }));
  }
  for (const row of room.shafts ?? []) out.push(...sunbeam(row, shared, q));
  return out;
}
