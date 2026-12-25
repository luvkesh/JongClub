// The cloth of a table: baize, suede or velvet, its pattern pressed into the pile, its borders sewn in gold thread
// and silk. It fills most of the view in play, more than one picture could cover sharply, so it is composed in the
// shader: a small tile of wool fibres, slow brushing over it, and the table's drawing (tableOrnament.ts).

import * as THREE from 'three';
import { CLOTH_DRAWING, ORNAMENT_HEAD, blankSheet } from './tableOrnament';
import { STUFF_HEAD, stuffNoise } from './tileStuff';

export interface ClothLook {
  kind: 'baize' | 'suede' | 'velvet';
  /** The cloth, and where the pattern is pressed into it. */
  c: string;
  tone: string;
  /** The metal thread. */
  gold: string;
  /** Up to two coloured silks. */
  silks?: readonly [string, string];
}

/** How slow brushing, brushed patches and the pile's own light show on each cloth, and how strongly the pattern is pressed. */
const KINDS: Record<ClothLook['kind'], [number, number, number, number]> = {
  baize: [0.16, 0.1, 0.0, 1.0],
  suede: [0.22, 0.42, 0.12, 0.8],
  velvet: [0.2, 0.26, 1.0, 1.25],
};

/**
 * One small tile of wool: thousands of short fibres lying every way. Red is how light the fibre is, green and
 * blue how it leans.
 */
let nap: THREE.Texture | undefined;
function woolNap() {
  if (nap) return nap;
  const N = 512;
  const c = document.createElement('canvas');
  c.width = c.height = N;
  const g = c.getContext('2d', { willReadFrequently: true })!;
  g.fillStyle = '#7a7a7a';
  g.fillRect(0, 0, N, N);
  let seed = 11;
  const r = () => ((seed = (seed * 16807) % 2147483647) / 2147483647);
  g.lineCap = 'round';
  for (let i = 0; i < 9000; i++) {
    const x = r() * N, y = r() * N, a = r() * Math.PI * 2, l = 5 + r() * 15, bend = (r() - 0.5) * 9;
    const v = Math.round(70 + r() * 120);
    g.strokeStyle = `rgba(${v},${v},${v},${0.35 + r() * 0.4})`;
    g.lineWidth = 0.7 + r() * 1.1;
    const ex = Math.cos(a) * l, ey = Math.sin(a) * l;
    // Drawn again past every edge it crosses, so the tile repeats without a seam.
    for (const ox of [0, x + ex < 0 || x < 20 ? N : x + ex > N || x > N - 20 ? -N : 0])
      for (const oy of [0, y + ey < 0 || y < 20 ? N : y + ey > N || y > N - 20 ? -N : 0]) {
        g.beginPath();
        g.moveTo(x + ox, y + oy);
        g.quadraticCurveTo(x + ox + ex / 2 - Math.sin(a) * bend, y + oy + ey / 2 + Math.cos(a) * bend, x + ox + ex, y + oy + ey);
        g.stroke();
      }
  }
  const src = g.getImageData(0, 0, N, N).data;
  const h = (x: number, y: number) => src[(((y + N) % N) * N + ((x + N) % N)) * 4];
  const out = new Uint8Array(N * N * 4);
  for (let y = 0; y < N; y++)
    for (let x = 0; x < N; x++) {
      const i = (y * N + x) * 4;
      out[i] = h(x, y);
      out[i + 1] = 128 + Math.max(-127, Math.min(127, (h(x - 1, y) - h(x + 1, y)) * 0.9));
      out[i + 2] = 128 + Math.max(-127, Math.min(127, (h(x, y - 1) - h(x, y + 1)) * 0.9));
      out[i + 3] = 255;
    }
  nap = new THREE.DataTexture(out, N, N, THREE.RGBAFormat);
  nap.wrapS = nap.wrapT = THREE.RepeatWrapping;
  nap.magFilter = THREE.LinearFilter;
  nap.minFilter = THREE.LinearMipmapLinearFilter;
  nap.generateMipmaps = true;
  nap.anisotropy = 8;
  nap.needsUpdate = true;
  return nap;
}

const f = (v: number) => v.toFixed(5);

/** Makes `m` the cloth of a table `half` world units from its middle to its edge. Returns what dresses it in a look and its sheet. */
export function clothMaterial(m: THREE.MeshStandardMaterial, half: number) {
  const u = {
    uNap: { value: woolNap() },
    uNoise: { value: stuffNoise() },
    uOrn: { value: blankSheet() as THREE.DataArrayTexture },
    uDrawn: { value: 0 },
    uCloth: { value: new THREE.Color() },
    uTone: { value: new THREE.Color() },
    uThread: { value: [new THREE.Color(), new THREE.Color(), new THREE.Color()] },
    uKind: { value: new THREE.Vector4() },
  };
  m.map = null;
  m.onBeforeCompile = (shader) => {
    Object.assign(shader.uniforms, u);
    shader.vertexShader = shader.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vIn;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvIn = position;');
    shader.fragmentShader = shader.fragmentShader
      .replace(
        '#include <common>',
        /* glsl */ `#include <common>
varying vec3 vIn;
uniform mat3 normalMatrix;
uniform sampler2D uNap;
uniform vec3 uCloth;
uniform vec3 uTone;
uniform vec3 uThread[3];
uniform vec4 uKind;
vec3 clothN;
float clothRough, clothMetal;
${STUFF_HEAD}
${ORNAMENT_HEAD}
${CLOTH_DRAWING}`,
      )
      .replace(
        '#include <map_fragment>',
        /* glsl */ `{
  vec2 p = vIn.xz, gx = dFdx(p), gy = dFdy(p);
  float px = sqrt(max(dot(gx, gx), dot(gy, gy)));
  vec2 d = drawn(p, gx, gy);
  vec2 g = edgeOf(d.x, gx, gy);
  float on = covered(d.x, px);
  bool pressed = d.y < 0.5;
  float dent = pressed ? on : 0.0, sewn = on - dent;
  vec3 wool = texture2D(uNap, p * 0.85).rgb;
  // Where the pattern was pressed the pile lies flat, and shows less of its fibres.
  float fibre = mix(wool.r, 0.5, dent * 0.6);
  vec3 cloth = mix(uCloth, uTone, dent) * (0.62 + 0.8 * fibre);
  float brush = nz(vec3(p * 0.16, 0.3), 0.0).r - 0.5, hand = nz(vec3(p.x * 0.9 + p.y * 0.3, p.y * 0.55, 0.7), 0.0).g - 0.5;
  cloth *= 1.0 + brush * uKind.x + hand * uKind.y * (1.0 - 0.6 * dent);
  // The lamp hangs over the middle: the cloth deepens toward the rim, and lies in shade right under it.
  vec2 far = abs(p) / ${f(half)};
  cloth *= 1.0 - 0.26 * smoothstep(0.45, 1.35, length(far));
  cloth *= mix(0.5, 1.0, smoothstep(0.0, 0.14, ${f(half)} - max(abs(p.x), abs(p.y))));
  // The walls of the pressing: steep at the edge, and the foot of the thread, which throws a little shade.
  float near = exp(-d.x * d.x / 7.0) * step(-7.9, d.x);
  cloth *= 1.0 - (pressed ? 0.2 * uKind.w : 0.0) * near - (pressed ? 0.0 : 0.38 * smoothstep(-5.0, -0.5, d.x) * step(-7.9, d.x));
  vec2 lean = pressed ? g * near * 0.42 * uKind.w : -g * smoothstep(-0.8, 0.8, d.x) * exp(-max(d.x, 0.0) / 3.2) * 0.85;
  // Velvet stands on end: it is brightest where it is seen from the side.
  vec3 e = normalize(vViewPosition * normalMatrix);
  float slant = 1.0 - abs(e.y);
  cloth *= mix(1.0, mix(0.72, 1.75, pow(slant, 1.6)) + dent * 0.18, uKind.z);
  // Two strands laid round each other, or silk laid side by side.
  int who = clamp(int(d.y + 0.5) - 1, 0, 2);
  float fine = 1.0 - smoothstep(0.004, 0.011, px);
  float strand = sin((p.x + p.y) * 210.0 + d.x * 0.7) * fine;
  vec3 thread = uThread[who] * (who == 0 ? 0.84 + 0.3 * strand : 0.86 + 0.2 * strand);
  diffuseColor.rgb = mix(cloth, thread, sewn * (who == 0 ? 0.9 : 0.94));
  clothRough = mix(mix(1.0, 0.86, dent), who == 0 ? 0.46 : 0.62, sewn);
  clothMetal = who == 0 ? 0.55 * sewn : 0.0;
  clothN = normalize(vec3((wool.g - 0.5) * 0.9 * (1.0 - 0.6 * max(dent, sewn)) + lean.x + strand * sewn * 0.12, 1.0, (wool.b - 0.5) * 0.9 * (1.0 - 0.6 * max(dent, sewn)) + lean.y + strand * sewn * 0.12));
}`,
      )
      .replace('#include <roughnessmap_fragment>', 'float roughnessFactor = roughness * clothRough;')
      .replace('#include <metalnessmap_fragment>', 'float metalnessFactor = clothMetal;')
      .replace('#include <normal_fragment_maps>', 'normal = normalize(normalMatrix * clothN);');
  };
  m.customProgramCacheKey = () => `cloth-${half}`;
  m.needsUpdate = true;
  return {
    /** The cloth's colours, and its drawing (none: plain cloth with a gold line). */
    wear(look: ClothLook, sheet?: THREE.DataArrayTexture) {
      u.uCloth.value.set(look.c);
      u.uTone.value.set(look.tone);
      u.uThread.value[0].set(look.gold);
      u.uThread.value[1].set(look.silks?.[0] ?? look.gold);
      u.uThread.value[2].set(look.silks?.[1] ?? look.gold);
      u.uKind.value.set(...KINDS[look.kind]);
      u.uOrn.value = sheet ?? blankSheet();
      u.uDrawn.value = sheet ? 1 : 0;
    },
  };
}

/** What the ledges of a rack are lined with. */
export interface LiningLook {
  kind: ClothLook['kind'] | 'leather';
  c: string;
  /** The line that runs round it: thread on cloth, gold leaf pressed into leather. */
  gold: string;
}

/**
 * Makes `m` the lining of a rack's ledges, a strip sunk into the wood. The mesh's `band` says how far a spot is from
 * the strip's ends and from its long edges; `uv` runs along it and across, in world units.
 */
export function liningMaterial(m: THREE.MeshStandardMaterial) {
  const u = {
    uNap: { value: woolNap() },
    uNoise: { value: stuffNoise() },
    uCloth: { value: new THREE.Color() },
    uGold: { value: new THREE.Color() },
    uKind: { value: new THREE.Vector4() },
    uHide: { value: 0 },
  };
  m.map = null;
  m.onBeforeCompile = (shader) => {
    Object.assign(shader.uniforms, u);
    shader.vertexShader = shader.vertexShader
      .replace('#include <common>', '#include <common>\nattribute vec4 band;\nvarying vec2 vFrom;\nvarying vec2 vOn;\nvarying vec3 vInN;')
      .replace('#include <begin_vertex>', '#include <begin_vertex>\nvFrom = band.xy;\nvOn = uv;\nvInN = normal;');
    shader.fragmentShader = shader.fragmentShader
      .replace(
        '#include <common>',
        /* glsl */ `#include <common>
varying vec2 vFrom;
varying vec2 vOn;
varying vec3 vInN;
uniform mat3 normalMatrix;
uniform sampler2D uNap;
uniform vec3 uCloth;
uniform vec3 uGold;
uniform vec4 uKind;
uniform float uHide;
vec3 liningBend;
float liningRough, liningMetal;
${STUFF_HEAD}
// A line w wide whose middle is e away.
float lined(float e, float w, float px) { return smoothstep(max(px, 0.0008) * 0.7, -max(px, 0.0008) * 0.7, abs(e) - w * 0.5); }`,
      )
      .replace(
        '#include <map_fragment>',
        /* glsl */ `{
  vec2 p = vOn, gx = dFdx(p), gy = dFdy(p);
  float px = sqrt(max(dot(gx, gx), dot(gy, gy)));
  vec3 n = normalize(vInN), T = vec3(1.0, 0.0, 0.0), B = cross(T, n), e = normalize(vViewPosition * normalMatrix);
  vec3 wool = texture2D(uNap, p * 0.85).rgb;
  float l = log2(max(1.0, px * 576.0));
  // The grain of the hide never comes round again: it is cut aslant through the noise.
  float h = 0.0;
  vec2 hide = vec2(0.0);
  if (uHide > 0.5) {
    vec3 at = vec3(p.x * 7.2 + p.y * 5.4, p.y * 7.2 - p.x * 5.4, p.x * 1.7 + p.y * 1.3);
    h = nz(at, l).b;
    hide = vec2(nz(at + vec3(0.03, 0.0, 0.0), l).b, nz(at + vec3(0.0, 0.03, 0.0), l).b) - h;
  }
  float nearby = 1.0 - smoothstep(0.003, 0.009, px);
  // The rule stops short of the corners and steps in round them.
  float edge = min(vFrom.x, vFrom.y), rim = mix(edge, min(edge, length(vFrom) - 0.045), uHide);
  float line = max(lined(rim - 0.021, 0.0062, px), lined(rim - 0.0325, 0.0028, px) * 0.85);
  float brush = nz(vec3(p.x * 0.5, p.y * 0.9, 0.3), 0.0).r - 0.5, hand = nz(vec3(p.x * 1.3 + p.y * 0.4, p.y * 1.1, 0.7), 0.0).g - 0.5;
  vec3 cloth = uCloth * (0.62 + 0.8 * wool.r) * (1.0 + brush * uKind.x + hand * uKind.y);
  // Velvet stands on end: it is brightest where it is seen from the side.
  cloth *= mix(1.0, mix(0.5, 1.15, pow(1.0 - abs(dot(e, n)), 1.6)), uKind.z);
  // Leather: small pillows with dark creases, waxed brighter where tiles have slid over it.
  vec3 skin = uCloth * (1.0 + brush * 0.5 + hand * 0.3) * (1.0 - 0.42 * (1.0 - smoothstep(0.0, 0.3, h)) * mix(0.6, 1.0, nearby));
  vec3 c = mix(cloth, skin, uHide);
  // It lies in the shade of the wood round it, and dips a little under the rule.
  c *= mix(0.42, 1.0, smoothstep(-0.004, 0.03, edge));
  c *= 1.0 - 0.3 * exp(-abs(rim - 0.021) / 0.006) * (1.0 - line);
  float strand = sin((p.x + p.y) * 260.0) * (1.0 - smoothstep(0.004, 0.011, px)) * (1.0 - uHide);
  diffuseColor.rgb = mix(c, uGold * (0.9 + 0.2 * strand), line);
  liningRough = mix(mix(1.0, 0.62 + 0.25 * (1.0 - smoothstep(0.0, 0.3, h)), uHide), mix(0.46, 0.3, uHide), line);
  liningMetal = line * mix(0.55, 0.9, uHide);
  vec2 lean = mix((wool.gb - 0.5) * 0.9, -hide * 1.5 * nearby, uHide) * (1.0 - 0.7 * line);
  liningBend = T * lean.x + B * lean.y;
}`,
      )
      .replace('#include <roughnessmap_fragment>', 'float roughnessFactor = roughness * liningRough;')
      .replace('#include <metalnessmap_fragment>', 'float metalnessFactor = liningMetal;')
      .replace('#include <normal_fragment_maps>', 'normal = normalize(normal + normalMatrix * liningBend);');
  };
  m.customProgramCacheKey = () => 'rack-lining';
  m.needsUpdate = true;
  return {
    wear(look: LiningLook) {
      u.uCloth.value.set(look.c);
      u.uGold.value.set(look.gold);
      u.uHide.value = look.kind === 'leather' ? 1 : 0;
      u.uKind.value.set(...KINDS[look.kind === 'leather' ? 'baize' : look.kind]);
    },
  };
}
