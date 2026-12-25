// What a table's frame and the racks are made of: timber, lacquer, gold leaf, marble, terrazzo, leather. Like the tiles
// (tileStuff.ts) it is worked out in the shader from the spot inside the piece, so the grain follows every piece round
// its mouldings, meets at the mitres as a joiner would cut it, and stays sharp close up. The frame carries its table's
// inlay, level with the surface under one polish, and the brass its engraving (tableOrnament.ts).

import * as THREE from 'three';
import { noLampInTops } from './polish';
import type { Scan } from './scans';
import { BAND_ORDER, CHEEK_FROM, RACK_BANDS, type BandName } from './rackShape';
import { BANDS, BAND_SQUARE, INLAY, MOUNT, ORNAMENT_HEAD, SHEET, blankSheet, type SheetOf } from './tableOrnament';
import { STUFF, STUFF_HEAD, stuffNoise } from './tileStuff';

export type FrameStuff = 'timber' | 'walnut' | 'lacquer' | 'leaf' | 'nero' | 'marble' | 'terrazzo' | 'leather';

/** What is let into the frame: its colour, and whether it is metal, mother of pearl, eggshell set in lacquer or jade. */
export interface Inlay {
  c: string;
  as?: 'metal' | 'shell' | 'eggshell' | 'jade';
}
const INLAY_AS = { metal: 1, shell: 2, eggshell: 3, jade: 4 } as const;

export interface FrameLook {
  stuff: FrameStuff;
  c: readonly [string, string, string];
  /**
   * What makes one timber, lacquer or leaf differ from another. Timber: year rings to a world unit, how strongly
   * they show, dark streaks, weathering. Lacquer: how thick gold dust is sown in it.
   */
  grain?: readonly [number, number, number, number];
  /** How thick the polish is (0 bare, 1 mirror) and how rough what lies under it. */
  polish: number;
  rough: number;
  /** The four inks of the inlay: tone, gold and two more. */
  inlay: readonly [Inlay, Inlay, Inlay, Inlay];
  /** The inlay stands out as nail heads. */
  nails?: boolean;
  /** A row of saddle stitches along the outer edge. */
  stitch?: string;
}

/** How a band of a rack is worked. */
export interface Cut {
  /** World units its drawing stands out over a ground that is cut away; 0 lies flush, below 0 is cut in. */
  relief: number;
  /** For each ink, whether it is let in as the stuff of that ink (1) or carved from the rack itself (0). */
  inks: readonly [number, number, number, number];
  /** Every line in this ink, whatever the sheet says. */
  only?: number;
}

/** What a rack has that a table's frame has not. */
export interface RackWork {
  cuts: Record<BandName, Cut>;
  /** The three colours of the second wood, and its grain. */
  second?: readonly [string, string, string];
  gem?: string;
}

export interface MetalLook {
  c: string;
  rough: number;
  /** What has gathered in its hollows, and how much. */
  patina: string;
  age: number;
}

const f = (v: number) => v.toFixed(5);

/**
 * Each stuff as the body of a function (see tileStuff.ts). The piece's own axes: y along its grain, x away from the
 * middle of the table, z up. `g` is FrameLook.grain.
 */
const JOINERY: Record<Exclude<FrameStuff, 'walnut'>, string> = {
  // A board sawn along the trunk. The heart lies under it and wanders, so long flames run along its top.
  timber: `
    vec3 q = p + s;
    float wander = nz(vec3(0.13, q.y * 0.045, s.x), 0.0).r - 0.5;
    vec2 r = vec2(p.x - 4.62 + wander * 1.5, p.z + 0.62 + (s.z - 1.5) * 0.12);
    float ring = length(r) + (nz(vec3(q.x * 0.45, q.y * 0.1, q.z * 0.45), 0.0).r - 0.5) * 0.22;
    float year = ring * g.x + nz(vec3(ring * 1.1, 0.2, 0.7), 0.0).r * 5.0;
    float soft = clamp(px * g.x * 1.3, 0.04, 0.5);
    float w = fract(year);
    float late = smoothstep(0.08, 0.84, w) * (1.0 - smoothstep(0.93 - soft, 0.97 + soft, w));
    late = mix(late, 0.4, smoothstep(0.3, 0.9, px * g.x));
    // Where the board is cut across, its rings show and its fibres end in dots.
    float end = smoothstep(0.45, 0.85, abs(n.y));
    float fibre = (nz(vec3(q.x * 11.0, q.y * 0.3, q.z * 11.0), log2(max(1.0, px * 700.0))).g - 0.5) * (1.0 - 0.6 * end);
    float flame = nz(vec3(q.x * 0.9, q.y * 0.16, q.z * 0.9) + 0.4, 0.0).r - 0.5;
    float d = clamp(0.3 + late * g.y + fibre * 0.75 + flame * 1.3 * (1.0 - end) + 0.25 * end, 0.0, 1.0);
    vec3 c = mix(c0, c1, d);
    // Streaks: whole bands of years that the tree laid down dark.
    if (g.z > 0.0) {
      float dark = nz(vec3(ring * 2.6, q.y * 0.02, s.y), 0.0).g + (late - 0.4) * 0.1 + fibre * 0.12;
      c = mix(c, c2, smoothstep(0.52, 0.62, dark) * g.z);
    }
    float pore = smoothstep(0.6, 0.72, nz(vec3(q.x * 13.0, q.y * 0.9, q.z * 13.0) + 0.6, log2(max(1.0, px * 830.0))).r) * (0.4 + 0.6 * late) * (1.0 - 0.7 * end);
    c = mix(c, c2, pore * 0.6);
    // Turned to the light, the fibres of a figured board shine in patches.
    c *= 1.0 + (nz(vec3(q.x * 0.7, q.y * 0.8, q.z * 0.7) + 0.8, 0.0).r - 0.5) * (0.5 + dot(e, vec3(0.3, 0.6, 0.0)));
    // Sun and salt open the soft wood between the rings into long checks, and leave it grey.
    float check = 0.5;
    if (g.w > 0.0) {
      check = nz(vec3(q.x * 5.0, q.y * 0.17, q.z * 5.0) + 0.3, log2(max(1.0, px * 320.0))).r;
      float open = smoothstep(0.6, 0.64 + px * 4.0, check + (0.5 - late) * 0.09) * g.w * (1.0 - end);
      c = mix(c, c2, open * 0.85);
      c *= 1.0 + (0.5 - late) * 0.25 * g.w;
    }
    return Skin(c, 1.0 + pore * 0.5, 0.0, 1.0 - pore * 0.6, vec3((fibre * (0.05 + 0.6 * g.w) + (check - 0.5) * g.w * 0.7) * (1.0 - end), 0.0, 0.0), 1.0);`,

  // Coat upon coat, deepest seen straight on. Dust of gold is sown into the last of them, thicker in some places.
  lacquer: `
    float slant = 1.0 - abs(dot(n, e));
    vec3 c = mix(c0, c1, smoothstep(0.1, 0.95, slant));
    float cloud = nz((p + s) * vec3(0.5, 0.22, 0.5), 0.0).g;
    // Turned out of line with the piece, and sown anew all along it, so no two hands of it look alike.
    vec3 q = (p + s) * 12.0;
    q = vec3(q.x * 0.8 + q.z * 0.6, q.y * 0.94 + q.x * 0.34, q.z * 0.8 - q.x * 0.6);
    vec4 v = nz(q, log2(max(1.0, px * 770.0)));
    v.a = fract(v.a + nz((p + s) * 1.9, 0.0).b * 3.0);
    float sown = g.x * smoothstep(0.36, 0.66, cloud);
    float speck = smoothstep(1.0 - sown, 1.02 - sown * 0.9, v.a) * smoothstep(0.16, 0.3, v.b);
    speck = mix(speck, sown * 0.13, smoothstep(0.003, 0.014, px));
    return Skin(mix(c, c2, speck), 1.0 + speck * 1.5, speck * 0.85, 1.0, vec3(0.0), 1.0);`,

  // Leaves a hand wide, laid edge over edge on red clay, which shows in the joints and where hands have worn it.
  leaf: `
    vec2 at = vec2(p.y, p.x + p.z) / 0.58 + s.xy;
    at.x += floor(at.y) * 0.37;
    vec2 id = floor(at), k = fract(at);
    float own = fract(sin(dot(id, vec2(12.9898, 78.233))) * 43758.5453);
    vec3 q = p + s;
    vec4 a = nz(q * 0.9, 0.0), b = nz(q * 4.0, log2(max(1.0, px * 256.0)));
    // The top leaf's edge is never quite straight.
    float lap = min(k.x, k.y) * 0.58 + (b.r - 0.5) * 0.02;
    float over_ = smoothstep(0.02, 0.026 + px, lap);
    vec3 c = mix(c0, c1, clamp(0.35 + (own - 0.5) * 0.45 + (a.r - 0.5) * 0.9 + (b.g - 0.5) * 0.35, 0.0, 1.0));
    c *= mix(1.1, 1.0, over_);
    float split = hair(b.b - 0.02, 0.015, px * 5.0) * smoothstep(0.58, 0.7, a.g);
    float bare = max(split * 0.5, smoothstep(0.012, 0.0, lap) * 0.35) * (1.0 - smoothstep(0.004, 0.02, px));
    c = mix(c, c2, bare);
    // Satin: it takes the lamp's own light, and not only what the room mirrors in it.
    return Skin(c, 1.0 + (b.g - 0.5) * 0.9 + bare, 0.7 - bare * 0.6, 1.0, vec3(b.r - 0.5, own - 0.5, b.g - 0.5) * 0.06, 1.0);`,

  // The tile's black and white marbles, from bigger blocks.
  nero: `p *= 0.42; px *= 0.42;${STUFF.nero}`,
  marble: `p *= 0.38; px *= 0.38;${STUFF.marble}`,

  // Chips of marble in cement, ground flat and polished: large ones first, small ones between them.
  terrazzo: `
    vec3 q = p + s;
    float l = log2(max(1.0, px * 120.0));
    vec4 a = nz(q * 2.6, l + 0.6), b = nz(q * 5.2 + 0.4, l + 1.6);
    float wob = (nz(q * 9.0, l + 2.4).r - 0.5) * 0.12;
    float big = smoothstep(0.15, 0.15 + max(0.03, px * 14.0), a.b + wob) * step(0.42, a.a);
    float small_ = smoothstep(0.2, 0.2 + max(0.05, px * 22.0), b.b + wob) * step(0.5, b.a) * (1.0 - smoothstep(0.0, 0.13, a.b + wob) * step(0.42, a.a));
    vec3 c = c0 * (0.94 + 0.12 * nz(q * 9.0, l + 2.0).g);
    float ia = fract(a.a * 7.31), ib = fract(b.a * 9.17);
    vec3 ca = ia < 0.38 ? c1 : ia < 0.66 ? c2 : ia < 0.84 ? c0 * 1.12 : mix(c1, c2, 0.5) * 0.55;
    vec3 cb = ib < 0.42 ? c2 : ib < 0.74 ? c1 : c0 * 0.6;
    c = mix(c, cb, small_ * 0.7);
    c = mix(c, ca * (0.92 + 0.2 * nz(q * 5.0, l).r), big * 0.78);
    return Skin(c, 1.0, 0.0, 1.0, vec3(0.0), 1.0);`,

  // Hide pulled over a padded rail: a skin of small pillows, darker in the creases, lighter where arms have rested.
  leather: `
    vec3 q = (p + s) * 6.0;
    float l = log2(max(1.0, px * 390.0));
    float h = nz(q, l).b, near = 1.0 - smoothstep(0.004, 0.012, px);
    vec3 lean = vec3(nz(q + vec3(0.03, 0.0, 0.0), l).b, nz(q + vec3(0.0, 0.03, 0.0), l).b, nz(q + vec3(0.0, 0.0, 0.03), l).b) - h;
    float crease = 1.0 - smoothstep(0.0, 0.3, h);
    float rest = nz((p + s) * vec3(0.6, 0.25, 0.6), 0.0).r;
    vec3 c = mix(c0, c1, smoothstep(0.4, 0.66, rest) * 0.8);
    c = mix(c, c2, crease * mix(0.45, 0.6, near));
    return Skin(c, 1.0 + crease * 0.35, 0.0, 1.0 - crease * 0.6, -lean * 1.7 * near, 1.0);`,
};

const pieceOfTable = /* glsl */ `
  // Which piece this is. The frame's four sides run along the table, the legs stand.
  bool leg = p.y < -0.385 && min(a.x, a.z) > 3.9;
  bool side = a.x > a.z;
  float sx = p.x < 0.0 ? -1.0 : 1.0, sz = p.z < 0.0 ? -1.0 : 1.0;
  vec3 X = leg ? vec3(sx, 0.0, 0.0) : side ? vec3(sx, 0.0, 0.0) : vec3(0.0, 0.0, sz);
  vec3 Y = leg ? vec3(0.0, 1.0, 0.0) : side ? vec3(0.0, 0.0, -sx) : vec3(sz, 0.0, 0.0);
  vec3 Z = leg ? vec3(0.0, 0.0, sz) : vec3(0.0, 1.0, 0.0);
  float piece = (leg ? 7.0 : side ? 2.0 : 0.0) + (leg ? sx + sz * 2.0 : side ? sx * 0.5 : sz * 0.5);`;

const pieceOfRack = /* glsl */ `
  // A rack lies along its own x; the grain of its cheeks runs from front to back.
  int part = int(vBand.w + 0.5), kind = int(floor(vBand.z + 0.5));
  vec3 X = part == 1 ? vec3(0.0, 1.0, 0.0) : vec3(0.0, 0.0, 1.0), Y = part == 1 ? vec3(0.0, 0.0, 1.0) : vec3(1.0, 0.0, 0.0), Z = part == 1 ? vec3(1.0, 0.0, 0.0) : vec3(0.0, 1.0, 0.0);
  float piece = part == 1 ? (p.x < 0.0 ? 13.0 : 14.0) : part == 2 ? 17.0 : 11.0;`;

/** The rows of a rack's four bands on its sheet, from where and how deep, in units of the sheet. */
const RACK_ROWS = `const vec2 ROWS[4] = vec2[4](${BAND_ORDER.map((b) => `vec2(${f(RACK_BANDS[b][0] / SHEET)}, ${f(RACK_BANDS[b][1] / SHEET)})`).join(', ')});`;

/**
 * Finds the drawing under a spot of a rack: `at` on its band, `gx` and `gy` how that changes over a pixel, and which
 * way the band runs over the piece (T along it, B across it, each a unit of the sheet long).
 */
const ON_BAND = /* glsl */ `
  vec2 at = vBand.xy;
  if (kind == 3) {
    // A cheek is drawn once and seen twice, from its middle to either side.
    float s = at.x < 0.0 ? -1.0 : 1.0;
    at.x = at.x * s + ${f(CHEEK_FROM)};
    gx.x *= s;
    gy.x *= s;
  }
  float det = gx.x * gy.y - gx.y * gy.x;
  det = abs(det) < 1e-14 ? 1e-14 : det;
  vec3 T = kind < 0 ? vec3(1.0, 0.0, 0.0) : (dx * gy.y - dy * gx.y) / det, B = kind < 0 ? vec3(0.0, 1.0, 0.0) : (dy * gx.x - dx * gy.x) / det;
  float unit = max(length(T), 1e-3);
  vec2 rows = ROWS[max(kind, 0)];
  bool banded = kind >= 0 && at.y > 0.0 && at.y < rows.y;`;

/**
 * Makes `m` the frame of a table, or a rack cut from the same stuff. Everything that differs from look to look is
 * either a uniform that is always there or part of the program's own key, so looks can be changed back and forth.
 */
export function frameMaterial(m: THREE.MeshPhysicalMaterial, of: 'table' | 'rack') {
  const u = {
    uNoise: { value: stuffNoise() },
    uOrn: { value: blankSheet() as THREE.DataArrayTexture },
    uDrawn: { value: 0 },
    uStuff: { value: [new THREE.Color(), new THREE.Color(), new THREE.Color()] },
    uGrain: { value: new THREE.Vector4() },
    uInlay: { value: [0, 1, 2, 3].map(() => new THREE.Color()) },
    uInlayAs: { value: [0, 0, 0, 0] },
    uStitch: { value: new THREE.Color() },
    uSquare: { value: 0 },
    uCut: { value: BAND_ORDER.map(() => new THREE.Vector2(0, -1)) },
    uLay: { value: BAND_ORDER.map(() => new THREE.Vector4()) },
    uSecond: { value: [new THREE.Color(), new THREE.Color(), new THREE.Color()] },
    uGem: { value: new THREE.Color() },
    uWood: { value: null as THREE.Texture | null },
    uLean: { value: null as THREE.Texture | null },
    uWoodMean: { value: new THREE.Color() },
    uWoodRough: { value: 1 },
    // World units a unit of the mesh's uv covers, along the grain and across it.
    uPerUv: { value: of === 'table' ? new THREE.Vector2(2.6, 1.3) : new THREE.Vector2(1, 1) },
  };
  let look: FrameLook | null = null;
  let scanned = false;
  const key = () => `joinery-${of}-${look?.stuff}-${scanned}-${!!look?.nails}-${!!look?.stitch}`;
  m.map = null;
  m.onBeforeCompile = (shader) => {
    Object.assign(shader.uniforms, u);
    const stuff = look!.stuff === 'walnut' ? 'timber' : look!.stuff;
    shader.vertexShader = shader.vertexShader
      .replace('#include <common>', `#include <common>\nvarying vec3 vIn;\nvarying vec3 vInN;\nvarying vec2 vRound;\nuniform vec2 uPerUv;${of === 'rack' ? '\nattribute vec4 band;\nvarying vec4 vBand;' : ''}`)
      .replace('#include <begin_vertex>', `#include <begin_vertex>\nvIn = position;\nvInN = normal;\nvRound = uv * uPerUv;${of === 'rack' ? '\nvBand = band;' : ''}`);
    shader.fragmentShader = shader.fragmentShader
      .replace(
        '#include <common>',
        /* glsl */ `#include <common>
varying vec3 vIn;
varying vec3 vInN;
varying vec2 vRound;
uniform mat3 normalMatrix;
uniform vec3 uStuff[3];
uniform vec4 uGrain;
uniform vec3 uInlay[4];
uniform float uInlayAs[4];
uniform vec3 uStitch;
uniform sampler2D uWood;
uniform sampler2D uLean;
uniform vec3 uWoodMean;
uniform float uWoodRough;
float frameRough, frameMetal, frameCoat;
vec3 frameBend, frameGlow;
${STUFF_HEAD}
${ORNAMENT_HEAD}
#ifdef OF_RACK
varying vec4 vBand;
uniform float uSquare;
uniform vec2 uCut[4];
uniform vec4 uLay[4];
uniform vec3 uSecond[3];
uniform vec3 uGem;
${RACK_ROWS}
// How high a drawing stands d texels inside its edge: its shoulders are rounded.
float raised(float d) { float t = 1.0 - clamp((d + 1.5) / 5.5, 0.0, 1.0); return 1.0 - t * t; }
#endif
// What lies at p in one of the inks, let into something of colour c: q is p in the piece's own axes.
vec3 inkOf(int who, vec3 c, vec3 p, vec3 q, vec3 n, vec3 e, float px, out float metal, out float rough) {
  float as = uInlayAs[who];
  vec3 ink = uInlay[who];
  metal = as > 0.5 && as < 1.5 ? SHEEN : 0.0;
  rough = metal > 0.5 ? 0.26 : 0.4;
  if (as > 3.5) {
    // Jade: cloudy, and lit a little from within.
    float cloud = nz(p * 2.4, log2(max(1.0, px * 154.0))).r * 0.6 + nz(p * 5.0 + 0.3, log2(max(1.0, px * 320.0))).g * 0.4;
    ink *= mix(0.62, 1.32, smoothstep(0.36, 0.64, cloud));
    rough = 0.2;
  } else if (as > 1.5) {
    vec4 v = nz(p * (as > 2.5 ? 4.6 : 2.0), log2(max(1.0, px * (as > 2.5 ? 300.0 : 128.0))));
    if (as > 2.5) {
      // Eggshell, pressed into the wet lacquer until it cracked.
      ink = mix(c, ink * (0.86 + 0.2 * v.a), smoothstep(0.05, 0.05 + max(0.05, px * 24.0), v.b));
    } else {
      // Mother of pearl, whose colours turn with the light.
      vec3 hue = cos(6.28319 * (v.r * 1.6 + (1.0 - abs(dot(n, e))) * 1.5 + vec3(0.0, 0.33, 0.67)));
      ink *= 1.0 + hue * 0.2;
    }
    rough = 0.22;
  } else if (metal < 0.5) ink *= 0.9 + 0.25 * nz(vec3(q.x * 9.0, q.y * 0.5, q.z * 9.0), log2(max(1.0, px * 570.0))).g;
  return ink;
}
Skin stuff_(vec3 p, vec3 s, vec3 e, vec3 n, vec3 c0, vec3 c1, vec3 c2, float px, float calm) {
  vec4 g = uGrain;${JOINERY[stuff]}
}`,
      )
      .replace(
        '#include <map_fragment>',
        /* glsl */ `{
  vec3 p = vIn, n = normalize(vInN), a = abs(p), e = normalize(vViewPosition * normalMatrix);
  vec3 dx = dFdx(p), dy = dFdy(p);
  float px = sqrt(max(dot(dx, dx), dot(dy, dy)));
  ${of === 'table' ? pieceOfTable : pieceOfRack}
  vec3 q = vec3(dot(p, X), dot(p, Y), dot(p, Z));
  vec3 cut = fract(sin(piece * vec3(12.9898, 78.233, 37.719)) * 43.7585) * 3.0;
  vec3 c0 = uStuff[0], c1 = uStuff[1], c2 = uStuff[2];
  #ifdef OF_RACK
  vec2 gx = dFdx(vBand.xy), gy = dFdy(vBand.xy);
  if (part == 2) c0 = uSecond[0], c1 = uSecond[1], c2 = uSecond[2];
  #endif
  bool scan = ${!scanned ? 'false' : of === 'table' ? 'true' : 'part < 2'};
  Skin skin;
  if (!scan) skin = stuff_(q, cut, vec3(dot(e, X), dot(e, Y), dot(e, Z)), vec3(dot(n, X), dot(n, Y), dot(n, Z)), c0, c1, c2, px, 0.0);
  #ifdef SCANNED
  else {
    // The walnut scan, laid along each piece and round its mouldings, stained to the first colour. The noise adds
    // the finest fibres, which a scan of a whole board is too coarse to hold.
    vec4 wood = texture2D(uWood, vRound / ${f(3.4)});
    vec2 lean = texture2D(uLean, vRound / ${f(3.4)}).rg * 2.0 - 1.0;
    float fibre = nz(vec3(q.x * 11.0, q.y * 0.3, q.z * 11.0), log2(max(1.0, px * 700.0))).g - 0.5;
    skin = Skin(uStuff[0] * wood.rgb / uWoodMean * (1.0 + fibre * 0.3), wood.a / uWoodRough, 0.0, 1.0, vec3(lean.y * 0.35 + fibre * 0.03, lean.x * 0.35, 0.0), 1.0);
  }
  #endif
  frameBend = X * skin.bend.x + Y * skin.bend.y + Z * skin.bend.z;
  frameRough = roughness * skin.rough;
  frameMetal = skin.metal;
  frameCoat = skin.coat;
  frameGlow = vec3(0.0);
  vec3 c = skin.c;
  #ifdef OF_RACK
  {
    ${ON_BAND}
    vec2 how = uCut[max(kind, 0)];
    vec2 d = NOTHING;
    float rise = 1.0, deep = abs(how.x) * uDrawn, texel = px / unit * ${f(SHEET)};
    if (banded) {
      vec3 spot = vec3(at.x, at.y + rows.x, uSquare);
      d = orn(spot, gx, gy);
      if (how.x > 0.0) {
        // It stands in relief. Where the ground is cut away the eye meets it a little further on.
        rise = raised(d.x);
        if (rise < 1.0) {
          spot.xy -= vec2(dot(e, T), dot(e, B)) / (unit * unit) * deep * (1.0 - rise) / max(dot(e, n), 0.3);
          spot.y = clamp(spot.y, rows.x + 0.004, rows.x + rows.y - 0.004);
          d = orn(spot, gx, gy);
          rise = raised(d.x);
        }
      }
    }
    vec2 hill = edgeOf(d.x, gx, gy);
    if (d.x > -7.9 && uDrawn > 0.5) {
      int who = how.y > -0.5 ? int(how.y + 0.5) : clamp(int(d.y + 0.5), 0, 3);
      float w = max(0.35, texel * 0.6), on = smoothstep(-w, w, d.x), lay = on * uLay[max(kind, 0)][who];
      float metal = 0.0, rough = 1.0;
      vec3 ink = c, lean = (T * hill.x + B * hill.y) / unit;
      if (lay > 0.0) ink = inkOf(who, c, p, q, n, e, px, metal, rough);
      // Seen from afar the slopes of the carving are smaller than a pixel, and even out.
      float close = 1.0 - smoothstep(1.6, 5.0, texel);
      if (how.x > 0.0) {
        float t = clamp((d.x + 1.5) / 5.5, 0.0, 1.0), foot = exp(-max(-d.x - 0.5, 0.0) / 3.0);
        frameBend = frameBend * mix(0.6, 1.0, rise) - lean * min(1.5, deep / unit * ${f(SHEET)} * 2.0 * (1.0 - t) / 5.5) * step(-1.5, d.x) * close;
        // The ground is matted with a punch, and lies in the shade of what stands over it.
        float dot_ = rise < 1.0 ? smoothstep(0.24, 0.1, nz(p * 7.0, log2(max(1.0, px * 448.0))).b) * (1.0 - rise) : 0.0;
        c *= mix(0.58 - 0.28 * foot, 1.0, rise) * (1.0 - 0.3 * dot_);
        ink *= mix(0.6, 1.0, rise);
        frameRough *= mix(1.6, 1.0, rise);
        frameCoat *= mix(0.3, 1.0, rise);
      } else if (how.x < 0.0) {
        // A cut with two sloping walls.
        float t = clamp((d.x + 0.6) / 4.0, 0.0, 1.0);
        frameBend += lean * min(1.3, deep / unit * ${f(SHEET)} * 2.0 * (1.0 - t) / 4.0) * step(-0.6, d.x) * close;
        c *= 1.0 - 0.45 * on * (0.4 + 0.6 * t);
      } else {
        // Flush, with the knife line round each piece.
        c *= 1.0 - 0.45 * (1.0 - on) * smoothstep(-3.5, -0.4, d.x);
        frameBend *= 1.0 - on * 0.8;
      }
      c = mix(c, ink, lay);
      frameMetal = mix(frameMetal, metal, lay);
      frameRough = mix(frameRough, rough, lay);
      frameCoat = mix(frameCoat, 1.0, lay);
      if (uInlayAs[who] > 3.5) frameGlow = ink * 0.05 * lay;
    }
    if (part == 3) {
      // A stone cut round and high, lit from within where the light leaves it.
      float cloud = nz(p * 6.0, log2(max(1.0, px * 384.0))).r;
      c = uGem * (0.75 + 0.5 * cloud);
      frameBend = vec3(0.0);
      frameRough = 0.06;
      frameMetal = 0.0;
      frameCoat = 1.0;
      frameGlow = c * (0.12 + 0.3 * pow(1.0 - abs(dot(n, e)), 2.0));
    }
  }
  #endif
  #ifdef OF_TABLE
  float far = max(a.x, a.z), near = min(a.x, a.z);
  if (p.y > -0.4) {
    // The mitre: a hair of glue where two sides of the frame meet.
    float seam = (far - near) * 0.70711;
    c *= 1.0 - JOINT * (1.0 - smoothstep(0.0015, 0.0015 + max(px, 0.001), seam)) * min(1.0, 0.003 / px + 0.2);
  }
  bool top = p.y > 0.085 && n.y > 0.8, banded = top && far > ${f(INLAY[0])} && far < ${f(INLAY[1])};
  vec2 gx = side ? vec2(dx.z * sz, dx.x * sx) : vec2(dx.x * sx, dx.z * sz), gy = side ? vec2(dy.z * sz, dy.x * sx) : vec2(dy.x * sx, dy.z * sz);
  vec2 d = NOTHING;
  if (banded) d = orn(vec3(near - 4.5, far - ${f(INLAY[0])} + ${f(BANDS.frame[0] / SHEET)}, 1.0), gx, gy);
  #ifdef NAILS
  vec2 edge = edgeOf(d.x, gx, gy);
  #endif
  if (top) {
    if (banded) {
      float w = max(0.35, px * ${f(SHEET * 0.6)});
      float on = smoothstep(-w, w, d.x) * uDrawn;
      int who = clamp(int(d.y + 0.5), 0, 3);
      float metal = 0.0, rough = 1.0;
      vec3 ink = c;
      if (on > 0.0) ink = inkOf(who, c, p, q, n, e, px, metal, rough);
      // The knife line round each piece.
      c *= 1.0 - 0.45 * (1.0 - on) * smoothstep(-3.5, -0.4, d.x) * uDrawn;
      #ifdef NAILS
      // Nail heads: domes that stand in their own shade.
      float t = clamp(d.x / 8.0, 0.0, 1.0);
      c *= 1.0 - 0.5 * (1.0 - on) * smoothstep(-7.0, -0.5, d.x) * uDrawn;
      vec2 lean = edge * -(1.0 - t) * 1.25;
      frameBend = mix(frameBend, side ? vec3(lean.y * sx, 0.0, lean.x * sz) : vec3(lean.x * sx, 0.0, lean.y * sz), on);
      #else
      frameBend *= 1.0 - on * 0.8;
      #endif
      c = mix(c, ink, on);
      frameMetal = mix(frameMetal, metal, on);
      frameRough = mix(frameRough, rough, on);
      frameCoat = mix(frameCoat, 1.0, on);
    }
    #ifdef STITCH
    // Two rows of saddle stitches, drawn down into the hide.
    float row = min(abs(far - 4.668), abs(far - 4.722)), run = near / 0.062;
    float k = abs(fract(run) - 0.5);
    if (row < 0.03) {
      float thread = (1.0 - smoothstep(0.0035, 0.0035 + max(px, 0.001), row)) * (1.0 - smoothstep(0.30, 0.34, k));
      c *= 1.0 - 0.42 * exp(-row * row / 0.00006);
      c = mix(c, uStitch * (0.85 + 0.3 * smoothstep(0.34, 0.0, k)), thread);
      frameRough = mix(frameRough, 0.6, thread);
      frameCoat *= 1.0 - thread;
    }
    #endif
  }
  #endif
  diffuseColor.rgb = c;
}`,
      )
      .replace('#include <roughnessmap_fragment>', 'float roughnessFactor = clamp(frameRough, 0.05, 1.0);')
      .replace('#include <metalnessmap_fragment>', 'float metalnessFactor = frameMetal;')
      .replace('#include <normal_fragment_maps>', 'normal = normalize(normal + normalMatrix * frameBend);')
      .replace('#include <emissivemap_fragment>', '#include <emissivemap_fragment>\ntotalEmissiveRadiance += frameGlow;')
      .replace('#include <lights_fragment_maps>', noLampInTops('frameMetal'))
      .replace('#include <lights_physical_fragment>', '#include <lights_physical_fragment>\n#ifdef USE_CLEARCOAT\nmaterial.clearcoat *= frameCoat;\n#endif');
    const defines = [
      scanned ? 'SCANNED' : '',
      of === 'table' ? 'OF_TABLE' : 'OF_RACK',
      look!.nails ? 'NAILS' : '',
      look!.stitch ? 'STITCH' : '',
      // Metal let into the upright faces of a rack is satin, so that it takes the lamps' own light as well.
      `SHEEN ${f(of === 'rack' ? 0.68 : 1)}`,
      `JOINT ${f({ timber: 0.55, nero: 0.5, marble: 0.35, terrazzo: 0.4, leather: 0.6, lacquer: 0, leaf: 0 }[stuff])}`,
    ].filter(Boolean);
    shader.fragmentShader = defines.map((d) => `#define ${d}\n`).join('') + shader.fragmentShader;
  };
  m.customProgramCacheKey = key;
  return {
    /**
     * Dresses the piece. `sheet` brings the inlay, `walnut` the scan for looks made of it (until then a timber like it).
     * A rack also says how each of its bands is worked, and whose sheet it is.
     */
    wear(next: FrameLook, sheet?: THREE.DataArrayTexture, walnut?: Scan, rack?: RackWork & { sheetOf: SheetOf }) {
      const before = look ? key() : '';
      look = next;
      scanned = next.stuff === 'walnut' && !!walnut;
      next.c.forEach((c, i) => u.uStuff.value[i].set(c));
      u.uGrain.value.set(...(next.grain ?? [0, 0, 0, 0]));
      next.inlay.forEach((x, i) => {
        u.uInlay.value[i].set(x.c);
        u.uInlayAs.value[i] = x.as ? INLAY_AS[x.as] : 0;
      });
      if (rack) {
        BAND_ORDER.forEach((b, i) => {
          u.uCut.value[i].set(rack.cuts[b].relief, rack.cuts[b].only ?? -1);
          u.uLay.value[i].set(...rack.cuts[b].inks);
        });
        (rack.second ?? next.c).forEach((c, i) => u.uSecond.value[i].set(c));
        u.uGem.value.set(rack.gem ?? '#ffffff');
        u.uSquare.value = BAND_SQUARE[rack.sheetOf];
      }
      u.uStitch.value.set(next.stitch ?? '#000000');
      u.uOrn.value = sheet ?? blankSheet();
      u.uDrawn.value = sheet ? 1 : 0;
      if (walnut) {
        u.uWood.value = walnut.color;
        u.uLean.value = walnut.lean;
        u.uWoodMean.value.set(walnut.mean);
        u.uWoodRough.value = walnut.rough;
      } else u.uWood.value = u.uLean.value = null;
      m.color.set('#ffffff');
      m.metalness = 0;
      m.roughness = next.rough;
      m.clearcoat = next.polish;
      m.clearcoatRoughness = 0.04 + (1 - next.polish) * 0.12;
      if (key() !== before) m.needsUpdate = true;
    },
  };
}

/** Makes `m` the metal of a table (its stringing, or its engraved corner mounts, shoes and drawer pulls) or of a rack. */
export function metalMaterial(m: THREE.MeshStandardMaterial, of: 'strings' | 'mounts' | 'rack') {
  const u = {
    uNoise: { value: stuffNoise() },
    uOrn: { value: blankSheet() as THREE.DataArrayTexture },
    uDrawn: { value: 0 },
    uMetal: { value: new THREE.Color() },
    uPatina: { value: new THREE.Color() },
    uAge: { value: 0 },
    uSquare: { value: 0 },
  };
  const rack = of === 'rack';
  m.onBeforeCompile = (shader) => {
    Object.assign(shader.uniforms, u);
    shader.vertexShader = shader.vertexShader
      .replace('#include <common>', `#include <common>\nvarying vec3 vIn;\nvarying vec3 vInN;${rack ? '\nattribute vec4 band;\nvarying vec4 vBand;' : ''}`)
      .replace('#include <begin_vertex>', `#include <begin_vertex>\nvIn = position;\nvInN = normal;${rack ? '\nvBand = band;' : ''}`);
    shader.fragmentShader = shader.fragmentShader
      .replace(
        '#include <common>',
        /* glsl */ `#include <common>
varying vec3 vIn;
varying vec3 vInN;
uniform mat3 normalMatrix;
uniform vec3 uMetal;
uniform vec3 uPatina;
uniform float uAge;
float metalRough, metalBare;
vec3 metalBend;
${STUFF_HEAD}
${ORNAMENT_HEAD}
#ifdef OF_RACK
varying vec4 vBand;
uniform float uSquare;
${RACK_ROWS}
#endif`,
      )
      .replace(
        '#include <map_fragment>',
        /* glsl */ `{
  vec3 p = vIn, n = normalize(vInN), dx = dFdx(p), dy = dFdy(p);
  float px = sqrt(max(dot(dx, dx), dot(dy, dy)));
  // Fine marks of the polishing cloth, a cloud of handling, and what has gathered in the hollows.
  #ifdef OF_RACK
  vec3 rubbed = abs(n.x) > 0.7 ? vec3(p.x * 13.0, p.y * 13.0, p.z * 0.5) : vec3(p.z * 13.0, p.y * 13.0, p.x * 0.5);
  #else
  vec3 rubbed = abs(p.x) > abs(p.z) ? vec3(p.x * 13.0, p.y * 13.0, p.z * 0.5) : vec3(p.z * 13.0, p.y * 13.0, p.x * 0.5);
  #endif
  float rub = nz(rubbed, log2(max(1.0, px * 830.0))).g - 0.5;
  float cloud = nz(p * 0.8, 0.0).r - 0.5;
  float old = uAge * (0.25 + 1.3 * max(0.0, cloud));
  #ifdef USE_COLOR
  old = max(old, uAge * smoothstep(0.75, 0.35, vColor.r));
  #endif
  metalBend = vec3(rub * 0.04 + cloud * 0.05, 0.0, rub * 0.03 - cloud * 0.05);
  #ifdef ENGRAVED
  vec3 a = abs(p);
  float far = max(a.x, a.z), near = min(a.x, a.z);
  bool side = a.x > a.z;
  float sx = p.x < 0.0 ? -1.0 : 1.0, sz = p.z < 0.0 ? -1.0 : 1.0;
  vec2 gx = side ? vec2(-dx.z * sz, dx.x * sx) : vec2(-dx.x * sx, dx.z * sz), gy = side ? vec2(-dy.z * sz, dy.x * sx) : vec2(-dy.x * sx, dy.z * sz);
  vec2 d = NOTHING;
  if (p.y > 0.09 && n.y > 0.7 && near > ${f(MOUNT.out - MOUNT.arm)} && far > ${f(MOUNT.in)})
    d = orn(vec3(${f(MOUNT.out)} - near, far - ${f(MOUNT.in)} + ${f(BANDS.mount[0] / SHEET)}, 1.0), gx, gy);
  // A burin's cut: two bright walls that meet in a dark line.
  vec2 lean = edgeOf(d.x, gx, gy) * smoothstep(-1.2, 0.6, d.x) * exp(-max(d.x, 0.0) / 3.0) * 0.9 * uDrawn;
  metalBend += side ? vec3(lean.y * sx, 0.0, -lean.x * sz) : vec3(-lean.x * sx, 0.0, lean.y * sz);
  float w = max(0.35, px * ${f(SHEET * 0.6)});
  old = max(old, smoothstep(-w, w, d.x) * uDrawn * mix(0.5, 0.95, clamp(d.x / 3.0, 0.0, 1.0)) * mix(0.8, 1.0, uAge));
  #endif
  #ifdef OF_RACK
  {
    int kind = int(floor(vBand.z + 0.5));
    vec2 gx = dFdx(vBand.xy), gy = dFdy(vBand.xy);
    ${ON_BAND}
    vec2 d = NOTHING;
    if (banded) d = orn(vec3(at.x, at.y + rows.x, uSquare), gx, gy);
    vec2 hill = edgeOf(d.x, gx, gy);
    float texel = px / unit * ${f(SHEET)}, w = max(0.35, texel * 0.6), cut = smoothstep(-w, w, d.x) * uDrawn;
    metalBend += (T * hill.x + B * hill.y) / unit * smoothstep(-1.2, 0.6, d.x) * exp(-max(d.x, 0.0) / 3.0) * 0.9 * uDrawn * (1.0 - smoothstep(1.6, 5.0, texel));
    old = max(old, cut * mix(0.5, 0.95, clamp(d.x / 3.0, 0.0, 1.0)) * mix(0.8, 1.0, uAge));
  }
  #endif
  diffuseColor.rgb = mix(uMetal * (1.0 + rub * 0.12), uPatina, clamp(old, 0.0, 1.0));
  metalRough = roughness * (1.0 + rub * 0.6) + old * 0.3;
  metalBare = 1.0 - old * 0.35;
  #ifdef OF_RACK
  // The cheeks' flat faces are matted, and take the lamps' own light.
  float flat_ = smoothstep(0.96, 0.995, abs(n.x));
  metalRough += 0.16 * flat_;
  metalBare *= 1.0 - 0.38 * flat_;
  #endif
}`,
      )
      .replace('#include <roughnessmap_fragment>', 'float roughnessFactor = clamp(metalRough, 0.05, 1.0);')
      .replace('#include <metalnessmap_fragment>', 'float metalnessFactor = metalBare;')
      .replace('#include <normal_fragment_maps>', 'normal = normalize(normal + normalMatrix * metalBend);');
    if (of !== 'strings') shader.fragmentShader = `#define ${rack ? 'OF_RACK' : 'ENGRAVED'}\n` + shader.fragmentShader;
  };
  m.customProgramCacheKey = () => `table-metal-${of}`;
  m.needsUpdate = true;
  return {
    wear(look: MetalLook, sheet?: THREE.DataArrayTexture, sheetOf: SheetOf = 'tables') {
      u.uSquare.value = BAND_SQUARE[sheetOf];
      u.uMetal.value.set(look.c);
      u.uPatina.value.set(look.patina);
      u.uAge.value = look.age;
      u.uOrn.value = sheet ?? blankSheet();
      u.uDrawn.value = sheet ? 1 : 0;
      m.color.set('#ffffff');
      m.metalness = 1;
      m.roughness = look.rough;
    },
  };
}
