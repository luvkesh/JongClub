// What the carved tiles are cut from: ivory, stone, shell, glass, wood, metal, lacquer. Each stuff is worked out
// in the shader from the spot inside the block, never from a picture on its skin, so a vein or a year ring runs
// through the tile and round its edges, and stays sharp however near the camera comes. Every tile is cut from
// another part of the stone (its grain, see CarvedTiles.add), and tiles standing in a row from one piece.

import * as THREE from 'three';
import { TD, TH, TW } from './tileShape';

export type StuffName = 'ivory' | 'bone' | 'jade' | 'malachite' | 'marble' | 'nero' | 'obsidian' | 'amethyst' | 'glass' | 'pearl' | 'porcelain' | 'lacquer' | 'gold' | 'wood' | 'bamboo';

// ------------------------------------------------------------ noise, as a small block of it

const N = 64;
let noise: THREE.Data3DTexture | null = null;

/**
 * A block of noise that repeats on every side, 64 texels a side: two kinds of cloud (red, green), the nearness of
 * a crystal's planes (blue) and which crystal it is (alpha). Made once, when the first set that needs it is worn.
 */
export function stuffNoise(): THREE.Data3DTexture {
  if (noise) return noise;
  const data = new Uint8Array(N * N * N * 4);
  const rnd = mulberry(20261225);
  const cloud = (channel: number, octaves: [number, number][]) => {
    const sum = new Float32Array(N * N * N);
    for (const [cells, amp] of octaves) {
      const g = new Float32Array(cells * cells * cells * 3);
      for (let i = 0; i < g.length; i += 3) {
        const z = rnd() * 2 - 1,
          a = rnd() * Math.PI * 2,
          r = Math.sqrt(1 - z * z);
        g[i] = r * Math.cos(a);
        g[i + 1] = r * Math.sin(a);
        g[i + 2] = z;
      }
      // Along one side: the two lattice points round a texel, how far it lies between them, and the smooth blend.
      const i0 = new Int32Array(N),
        i1 = new Int32Array(N),
        f = new Float32Array(N),
        s = new Float32Array(N);
      for (let i = 0; i < N; i++) {
        const v = ((i + 0.5) * cells) / N;
        i0[i] = Math.floor(v) % cells;
        i1[i] = (i0[i] + 1) % cells;
        f[i] = v - Math.floor(v);
        s[i] = f[i] * f[i] * f[i] * (f[i] * (f[i] * 6 - 15) + 10);
      }
      let o = 0;
      for (let z = 0; z < N; z++)
        for (let y = 0; y < N; y++) {
          const a = (i0[z] * cells + i0[y]) * cells,
            b = (i0[z] * cells + i1[y]) * cells,
            c = (i1[z] * cells + i0[y]) * cells,
            d = (i1[z] * cells + i1[y]) * cells;
          const fy = f[y],
            fz = f[z],
            sy = s[y],
            sz = s[z];
          for (let x = 0; x < N; x++) {
            const fx = f[x],
              sx = s[x];
            const at = (q: number, dx: number, dy: number, dz: number) => g[q] * dx + g[q + 1] * dy + g[q + 2] * dz;
            const p0 = i0[x],
              p1 = i1[x];
            const v00 = at((a + p0) * 3, fx, fy, fz) * (1 - sx) + at((a + p1) * 3, fx - 1, fy, fz) * sx,
              v10 = at((b + p0) * 3, fx, fy - 1, fz) * (1 - sx) + at((b + p1) * 3, fx - 1, fy - 1, fz) * sx,
              v01 = at((c + p0) * 3, fx, fy, fz - 1) * (1 - sx) + at((c + p1) * 3, fx - 1, fy, fz - 1) * sx,
              v11 = at((d + p0) * 3, fx, fy - 1, fz - 1) * (1 - sx) + at((d + p1) * 3, fx - 1, fy - 1, fz - 1) * sx;
            sum[o++] += ((v00 * (1 - sy) + v10 * sy) * (1 - sz) + (v01 * (1 - sy) + v11 * sy) * sz) * amp;
          }
        }
    }
    for (let i = 0; i < sum.length; i++) data[i * 4 + channel] = Math.max(0, Math.min(255, Math.round((sum[i] * 0.95 + 0.5) * 255)));
  };
  cloud(0, [
    [4, 0.62],
    [8, 0.31],
    [16, 0.16],
  ]);
  cloud(1, [
    [5, 0.62],
    [11, 0.36],
    [23, 0.2],
  ]);
  crystals(data, rnd, 6);
  noise = new THREE.Data3DTexture(data, N, N, N);
  noise.format = THREE.RGBAFormat;
  noise.type = THREE.UnsignedByteType;
  noise.wrapS = noise.wrapT = noise.wrapR = THREE.RepeatWrapping;
  noise.minFilter = THREE.LinearMipmapLinearFilter;
  noise.magFilter = THREE.LinearFilter;
  noise.generateMipmaps = true;
  noise.unpackAlignment = 1;
  noise.needsUpdate = true;
  return noise;
}

/** Blue: how near the plane between two crystals is. Alpha: a shade of its own for each crystal. */
function crystals(data: Uint8Array, rnd: () => number, cells: number) {
  const at = new Float32Array(cells ** 3 * 4);
  for (let i = 0; i < at.length; i++) at[i] = rnd();
  let o = 0;
  for (let z = 0; z < N; z++)
    for (let y = 0; y < N; y++)
      for (let x = 0; x < N; x++, o += 4) {
        const px = ((x + 0.5) * cells) / N,
          py = ((y + 0.5) * cells) / N,
          pz = ((z + 0.5) * cells) / N;
        const cx = Math.floor(px),
          cy = Math.floor(py),
          cz = Math.floor(pz);
        let d1 = 9,
          d2 = 9,
          who = 0;
        for (let k = -1; k <= 1; k++)
          for (let j = -1; j <= 1; j++)
            for (let i = -1; i <= 1; i++) {
              const q = ((((cz + k + cells) % cells) * cells + ((cy + j + cells) % cells)) * cells + ((cx + i + cells) % cells)) * 4;
              const dx = cx + i + at[q] - px,
                dy = cy + j + at[q + 1] - py,
                dz = cz + k + at[q + 2] - pz;
              const d = Math.sqrt(dx * dx + dy * dy + dz * dz);
              if (d < d1) {
                d2 = d1;
                d1 = d;
                who = at[q + 3];
              } else if (d < d2) d2 = d;
            }
        data[o + 2] = Math.min(255, Math.round((d2 - d1) * 255));
        data[o + 3] = Math.round(who * 255);
      }
}

function mulberry(seed: number) {
  let a = seed >>> 0;
  return () => {
    a = (a + 0x6d2b79f5) >>> 0;
    let t = a;
    t = Math.imul(t ^ (t >>> 15), t | 1);
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

// ------------------------------------------------------------ the stuffs, in the shader

const f = (v: number) => v.toFixed(5);

/**
 * `Skin` is what a stuff looks like at a spot: colour, roughness, metal, how much of the clear coat it takes, how far
 * its surface leans (tile space), and how much of the tile's own light it gives (CarvedMaterialOptions.lift).
 */
export const STUFF_HEAD = /* glsl */ `
struct Skin { vec3 c; float rough; float metal; float coat; vec3 bend; float glow; };
uniform highp sampler3D uNoise;
// Noise at p (one unit is one repeat) in texels no finer than 2^lod, and the same with its texels rounded off,
// for lines drawn from it near the camera.
vec4 nz(vec3 p, float lod) { return textureLod(uNoise, p, lod); }
vec4 nzs(vec3 p, float lod) {
  lod = floor(max(lod, 0.0) + 0.5);
  float size = ${f(N)} * exp2(-lod);
  p = p * size + 0.5;
  vec3 i = floor(p), k = p - i;
  k = k * k * k * (k * (k * 6.0 - 15.0) + 10.0);
  return textureLod(uNoise, (i + k - 0.5) / size, lod);
}
// A line where v is 0: w wide, soft by what a pixel covers.
float hair(float v, float w, float soft) { return 1.0 - smoothstep(max(w - soft, 0.0), w + soft, abs(v)); }
// Flat planes inside a crystal. Four families of them cross; every slab between two planes has a shade of its own (-1 to 1),
// which turns as the tile does.
float facets(vec3 q, vec3 e, float soft) {
  vec4 t = vec4(dot(q, vec3(5.1, 1.7, 2.3)), dot(q, vec3(-3.3, 3.9, 1.4)), dot(q, vec3(1.2, -4.4, 3.1)), dot(q, vec3(2.6, 2.9, -4.7)));
  vec4 i = floor(t), k = smoothstep(vec4(1.0 - soft), vec4(1.0), t - i);
  vec4 turn = vec4(e.x + e.y, e.y - e.x, e.x * 1.4, e.y * 1.4) * 2.2;
  return dot(mix(sin(i * 12.9898 + turn), sin((i + 1.0) * 12.9898 + turn), k), vec4(0.34, 0.28, 0.22, 0.16));
}
// Half the block, a tile unless said otherwise.
#ifndef BLOCK
#define BLOCK vec3(${f(TW / 2)}, ${f(TH / 2)}, ${f(TD / 2)})
#endif
// How far a ray that has entered the block at p runs before it comes out.
float wayOut(vec3 p, vec3 d) {
  vec3 t = (sign(d) * BLOCK - p) / (d + sign(d) * 1e-5);
  return max(0.0, min(t.x, min(t.y, t.z)));
}`;

/**
 * Each stuff as the body of a function: p the spot in the block, s where in the stone the tile was cut (added to p),
 * e the way to the eye, n the surface, all in tile space; c0, c1, c2 its colours; px what a pixel covers there; calm
 * is 1 on the face, whose symbols come first, and 0 on the sides and the back.
 */
export const STUFF: Record<StuffName, string> = {
  ivory: `
    return Skin(c0, 0.34, 0.0, 1.0, vec3(0.0), 1.0);`,

  // Fine long pores and a breath of cloud.
  bone: `
    vec3 q = p + s;
    float grain = nz(vec3(q.x * 9.0, q.y * 0.8, q.z * 9.0), log2(max(1.0, px * 400.0))).g - 0.5;
    float cloud = nz(q * 1.4, 1.0).r - 0.5;
    float pore = smoothstep(0.62, 0.72, nz(vec3(q.x * 14.0, q.y * 1.5, q.z * 14.0) + 0.37, log2(max(1.0, px * 700.0))).g);
    vec3 c = mix(c0, c1, clamp(0.35 + grain * 1.5 + cloud * 1.1, 0.0, 1.0) * mix(1.0, 0.38, calm));
    c = mix(c, c2, pore * mix(0.5, 0.2, calm));
    return Skin(c, 0.36 + pore * 0.1, 0.0, 0.75 - pore * 0.3, vec3(grain * 0.03, 0.0, 0.0), 1.0);`,

  // Light goes into the stone, so its clouds are seen at the skin and again further in.
  jade: `
    vec3 q = p + s;
    float l = log2(max(1.0, px * 96.0));
    vec3 r = refract(-e, n, 0.64);
    float way = wayOut(p, r);
    float near = nz(q * 1.5, l).r;
    float mid = nz((q + r * min(0.05, way)) * 1.5, l).g;
    float far = nz((q + r * min(0.12, way)) * 0.9, l).r;
    float cloud = near * 0.4 + mid * 0.3 + far * 0.3;
    vec3 c = mix(c0, c1, smoothstep(0.38, 0.62, cloud) * mix(1.0, 0.75, calm));
    c = mix(c, c2, smoothstep(0.55, 0.74, mid) * mix(0.75, 0.55, calm));
    // Thin places let the light through.
    float thin = exp(-way * 11.0);
    c *= mix(0.93, 1.16, thin);
    return Skin(c, 0.2, 0.0, 1.0, vec3(0.0), 1.0 + thin * 0.5);`,

  // Rings laid one on another round a few hearts, wide and narrow, light and dark, with a silk that turns with the tile.
  malachite: `
    vec3 q = (p + s) * 1.25;
    float l = log2(max(1.0, px * 80.0));
    float a = nzs(q, max(l, 2.0)).r + (nzs(q * 2.0 + 0.4, max(l, 3.0)).r - 0.5) * 0.2;
    float t = a * 17.0;
    t += 0.45 * sin(t * 1.7) + 0.22 * sin(t * 4.3 + 1.0);
    float soft = clamp(px * 38.0, 0.03, 0.6);
    float w = abs(fract(t) - 0.5) * 2.0;
    float who = fract(sin(floor(t + 0.5) * 12.989) * 437.58);
    vec3 c = mix(c0, c1, smoothstep(0.15 - soft, 0.8 + soft, w) * (0.35 + 0.65 * who));
    c = mix(c, c2, smoothstep(0.7 - soft, 0.98 + soft, w) * smoothstep(0.5, 0.95, who) * 0.7);
    c = mix(c, c0 * 0.45, hair(fract(t * 2.0 + 0.25) - 0.5, 0.05, soft * 1.5) * 0.5 * (1.0 - soft));
    float silk = 0.5 + 0.5 * sin(t * 6.2832 + dot(e, vec3(3.0, 2.0, 1.0)) * 2.5);
    return Skin(c * mix(0.84, 1.16, silk), 0.2, 0.0, 1.0, vec3(0.0), 1.0);`,

  // White stone with grey veins that run one way, a haze on one side of each, and finer ones across.
  marble: `
    vec3 q = p + s;
    float l = log2(max(1.0, px * 90.0));
    float w = nz(q * 0.5, 1.0).r - 0.5, j = nz(q * 1.6 + 0.62, l).r - 0.5;
    float v = fract(dot(q, vec3(1.9, 2.3, 1.2)) + w * 0.9 + j * 0.13) - 0.5;
    float u = fract(dot(q, vec3(-3.1, 2.6, 1.7)) + w * 1.3 + j * 0.3) - 0.5;
    float strong = smoothstep(0.38, 0.62, nz(q * 1.1 + 0.5, l).g);
    float soft = px * 3.6;
    float vein = hair(v, 0.004 + 0.016 * strong * strong, soft + 0.014) * (0.3 + 0.7 * strong);
    float haze = v > 0.0 ? exp(-v * 8.0) : exp(v * 24.0);
    float fine = hair(u, 0.003, soft * 1.3 + 0.012) * smoothstep(0.5, 0.68, nz(q * 1.7, l).r);
    vec3 c = mix(c0, c1, clamp(haze * (0.2 + 0.7 * strong) + max(0.0, nz(q * 0.8 + 0.31, 1.0).g - 0.5) * 1.6, 0.0, 1.0) * mix(1.0, 0.65, calm));
    c = mix(c, c2, max(vein, fine * 0.55) * mix(0.9, 0.55, calm));
    return Skin(c, 0.24, 0.0, 1.0, vec3(0.0), 1.0);`,

  // Black stone, white veins like lightning.
  nero: `
    vec3 q = p + s;
    float l = log2(max(1.0, px * 110.0));
    float w = nz(q * 0.5, 1.0).r - 0.5, j = nz(q * 1.7 + 0.62, l).r - 0.5;
    float v = fract(dot(q, vec3(2.0, -1.7, 1.0)) + w * 0.9 + j * 0.3) - 0.5;
    float u = fract(dot(q, vec3(2.9, 2.5, -1.4)) + w * 1.4 + j * 0.5 + 0.3) - 0.5;
    float strong = smoothstep(0.42, 0.66, nz(q * 1.25 + 0.5, l).g);
    float soft = px * 3.6;
    float vein = hair(v, 0.0025 + 0.017 * strong * strong, soft + 0.005) * (0.25 + 0.75 * strong);
    float fine = hair(u, 0.002, soft * 1.3 + 0.006) * smoothstep(0.46, 0.62, nz(q * 1.9, l).r) * 0.6;
    vec3 c = mix(c0, c1, smoothstep(0.42, 0.7, nz(q * 1.5, l).r));
    c = mix(c, c1 * 1.8, exp(-abs(v) * 18.0) * strong * 0.7);
    c = mix(c, c2, max(vein, fine));
    return Skin(c, 0.2, 0.0, 1.0, vec3(0.0), 1.0);`,

  // Bubbles drawn out while the glass still ran: a sheen that is only there from some sides.
  obsidian: `
    vec3 q = p + s + refract(-e, n, 0.66) * 0.05;
    float l = log2(max(1.0, px * 96.0));
    float flow = nz(vec3(q.x * 1.3, q.y * 0.5, q.z * 1.3) + nz(q * 0.7, l).g * 0.3, l).r;
    float band = 0.5 + 0.5 * sin(flow * 34.0 + dot(e, vec3(2.0, 1.4, 1.0)) * 2.0);
    float sheen = smoothstep(0.45, 0.66, flow) * band * mix(0.6, 0.4, calm);
    return Skin(mix(c0, c1, sheen), 0.12, 0.0, 1.0, vec3(0.0), 1.0);`,

  // Zones of deep and pale purple, and planes inside the stone, each lit from its own side.
  amethyst: `
    float l = log2(max(1.0, px * 70.0));
    vec3 r = refract(-e, n, 0.65);
    float way = wayOut(p, r);
    vec3 q = p + s + r * min(0.03, way), k = p + s + r * min(0.11, way);
    vec3 c = mix(c0, c1, smoothstep(0.36, 0.64, nz(k * 0.7, l).r));
    float soft = px * 9.0;
    float near = facets(q, e, 0.03 + soft), deep = facets(k * 1.3 + 0.37, e, 0.12 + soft);
    float lit = min(near * 0.7 + deep * 0.6, 0.8);
    c = lit > 0.0 ? mix(c, c2, lit * mix(0.62, 0.2, calm)) : c * (1.0 + lit * mix(0.8, 0.7, calm));
    c *= mix(0.9, 1.35, exp(-way * 10.0));
    return Skin(c, 0.14, 0.0, 1.0, vec3(0.0), 1.0);`,

  // What is seen in clear glass is its far side: here a star cut into the back, tinted by the way through.
  glass: `
    vec3 r = refract(-e, n, 0.66);
    float way = wayOut(p, r);
    vec3 q = p + r * way;
    float turn = atan(q.y, q.x) / 6.28319;
    float cut = abs(fract(turn * 12.0 + length(q.xy) * 5.0) - 0.5) * 2.0;
    float cut2 = abs(fract(turn * 12.0 - length(q.xy) * 5.0) - 0.5) * 2.0;
    vec3 c = mix(c0, c1, 1.0 - exp(-way * 4.2));
    c *= 1.0 + (cut + cut2 - 1.0) * mix(0.3, 0.13, calm);
    // The far edges bend the light: a pale band with a darker one inside it, which moves against the near edge.
    float in_ = max(abs(q.x) - BLOCK.x, abs(q.y) - BLOCK.y) + 0.05;
    c = mix(c, c1 * 0.86, exp(-pow((in_ - 0.004) / 0.012, 2.0)) * 0.6);
    c = mix(c, c2, smoothstep(0.014, 0.045, in_) * 0.75);
    // Veils of ice, and the light of the room gathered by the near edges.
    float veil = facets((p + s + r * min(0.05, way)) * 0.8, e, 0.05 + px * 7.0);
    c = veil > 0.0 ? mix(c, c2, veil * mix(0.45, 0.25, calm)) : c * (1.0 + veil * mix(0.42, 0.2, calm));
    float slant = 1.0 - abs(dot(n, e));
    c = mix(c, c2, clamp(pow(slant, 2.5) * 0.7 + exp(-way * 26.0) * 0.4, 0.0, 1.0));
    return Skin(c, 0.07, 0.0, 1.0, vec3(0.0), 1.15);`,

  // Nacre is laid down in skins thinner than light: their steps show as lines, and their colours turn with the tile.
  pearl: `
    vec3 q = p + s;
    float l = log2(max(1.0, px * 90.0));
    float lay = nzs(q * vec3(1.0, 0.7, 1.0), max(l, 2.0)).r * 2.2 + nz(q * 2.4, l).g * 0.22;
    float slant = 1.0 - abs(dot(n, e));
    vec3 hue = cos(6.28319 * (lay * 1.3 + slant * 1.3 + vec3(0.0, 0.33, 0.67)));
    vec3 c = mix(c0, c1, smoothstep(0.42, 0.66, nz(q * 1.2 + 0.4, l).g));
    c *= 1.0 + hue * c2.r * mix(1.0, 0.55, calm) * (0.7 + slant * 1.2);
    float edge = fract(lay * 13.0);
    c *= 1.0 - (1.0 - smoothstep(0.0, 0.25, edge)) * mix(0.08, 0.045, calm) * (1.0 - smoothstep(0.003, 0.009, px));
    return Skin(c, 0.2, 0.0, 1.0, vec3(0.0), 1.0);`,

  // The glaze is never quite level, and runs a little thicker, and bluer, off the edges.
  porcelain: `
    vec3 wave = nz((p + s) * 2.6, log2(max(1.0, px * 166.0))).rgr - 0.5;
    float edge = 1.0 - max(abs(n.x), max(abs(n.y), abs(n.z)));
    vec3 c = mix(c0, c1, smoothstep(0.02, 0.3, edge) * 0.8 + 0.06);
    return Skin(c, 0.12, 0.0, 1.0, wave * vec3(0.035, 0.035, 0.0), 1.0);`,

  // Dozens of clear coats over colour: deepest seen straight on, brighter at a slant.
  lacquer: `
    float slant = 1.0 - abs(dot(n, e));
    return Skin(mix(c0, c1, smoothstep(0.15, 0.95, slant)), 0.2, 0.0, 1.0, vec3(0.0), 1.0);`,

  // Satin, brushed along the tile and never quite even, and cushioned like a bar of it: every side finds the lamp somewhere.
  gold: `
    vec3 q = p + s;
    float brush = nz(vec3(q.x * 14.0, q.y * 0.7, q.z * 14.0), log2(max(1.0, px * 600.0))).g - 0.5;
    float dent = nz(q * 1.7, 0.0).r - 0.5;
    vec3 c = mix(c0, c1, clamp(0.4 + brush * 0.35 + dent * 0.7, 0.0, 1.0));
    // On the face it is satin: it takes the lamp's light and not only what the room mirrors in it, so the symbols stand on something bright.
    return Skin(c, 0.25 + brush * 0.16, mix(1.0, 0.55, calm), 0.35, vec3(brush * 0.05 + dent * 0.04, dent * 0.04, 0.0) + p * vec3(1.5, 1.3, 2.0) * (1.0 - 0.7 * calm), mix(1.0, 1.15, calm));`,

  // The trunk stands along the tile, its heart off to one side: rings on the ends, long flames on the face.
  wood: `
    vec3 q = p + s;
    float bow = nz(vec3(q.x * 0.8, q.y * 0.35, q.z * 0.8), 0.0).r - 0.5;
    float ring = length(vec2(q.x + 0.3, p.z + 0.3)) + bow * 0.14 + p.y * 0.018;
    float year = ring * 34.0 + nz(vec3(ring * 1.9, 0.2, 0.7), 0.0).r * 5.0;
    float soft = clamp(px * 34.0, 0.03, 0.5);
    float w = fract(year);
    float late = smoothstep(0.1, 0.84, w) * (1.0 - smoothstep(0.93 - soft, 0.97 + soft, w));
    float strong = 0.45 + 0.9 * nz(vec3(ring * 2.7, q.y * 0.15, 0.3), 0.0).g;
    float fibre = nz(vec3(q.x * 15.0, q.y * 0.5, q.z * 15.0), log2(max(1.0, px * 660.0))).g - 0.5;
    float flame = nz(vec3(q.x * 2.0, q.y * 0.55, q.z * 2.0) + 0.4, 0.0).r - 0.5;
    float d = clamp(0.3 + late * 0.34 * strong + fibre * 0.8 + flame * 1.5, 0.0, 1.0);
    vec3 c = mix(c0, c1, d);
    float pore = smoothstep(0.6, 0.7, nz(vec3(q.x * 17.0, q.y * 1.3, q.z * 17.0) + 0.6, log2(max(1.0, px * 800.0))).r) * (0.35 + 0.65 * late);
    c = mix(c, c2, pore * mix(0.7, 0.55, calm));
    // Turned to the light, the fibres of a figured board shine in patches.
    c *= 1.0 + (nz(vec3(q.x * 1.6, q.y * 2.6, q.z * 1.6) + 0.8, 0.0).r - 0.5) * (0.35 + dot(e, vec3(0.3, 0.5, 0.0)));
    return Skin(c, 0.34 + pore * 0.2, 0.0, 0.75 - pore * 0.45, vec3(fibre * 0.04 - pore * 0.03, 0.0, 0.0), 1.0);`,

  // Long fibres, dots where they end, and now and then a joint of the cane.
  bamboo: `
    vec3 q = p + s;
    float fibre = nz(vec3(q.x * 15.0, q.y * 0.25, q.z * 15.0), log2(max(1.0, px * 640.0))).g - 0.5;
    float broad = nz(vec3(q.x * 3.0, q.y * 0.2, q.z * 3.0) + 0.4, 0.0).r - 0.5;
    vec3 c = mix(c0, c1, clamp(0.4 + fibre * 1.5 + broad * 0.9, 0.0, 1.0));
    float dark = smoothstep(0.6, 0.7, nz(vec3(q.x * 11.0, q.y * 0.2, q.z * 11.0) + 0.6, log2(max(1.0, px * 500.0))).r);
    c = mix(c, c2, dark * 0.42);
    float joint = abs(p.y - (fract(s.y * 7.3) - 0.5) * 0.6) / 0.012;
    c = mix(c, c2, (1.0 - smoothstep(0.1, 0.7, joint)) * 0.55);
    c = mix(c, c0 * 1.06, smoothstep(0.7, 1.0, joint) * (1.0 - smoothstep(1.0, 2.4, joint)) * 0.6);
    if (abs(n.y) > 0.8) c = mix(mix(c0, c1, 0.4), c2, smoothstep(0.42, 0.6, nz(vec3(q.x * 7.0, 0.3, q.z * 7.0), log2(max(1.0, px * 440.0))).b) * 0.5);
    return Skin(c, 0.36, 0.0, 0.6, vec3(fibre * 0.05, 0.0, 0.0), 1.0);`,
};

/** A stuff as a GLSL function named after it. */
export const stuffFunction = (stuff: StuffName) => `
Skin s_${stuff}(vec3 p, vec3 s, vec3 e, vec3 n, vec3 c0, vec3 c1, vec3 c2, float px, float calm) {${STUFF[stuff]}
}`;

/** Whether a stuff is drawn from the block of noise. */
export const needsNoise = (stuff: StuffName) => /\bnzs?\(/.test(STUFF[stuff]);
