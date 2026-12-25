// Carved tiles in 3D: one rounded block, one material and one draw for every tile on the table. The block's
// face is cut by the shader from the distance maps in carvedFaces.ts, so an edge is as sharp in a close-up
// as the screen can show, and a small far tile reads from a heavier cut that is filtered to its size.

import * as THREE from 'three';
import { CARVE_H, CARVE_W, CUT_H, CUT_MIN, CUT_SPAN, CUT_W, FAR_H, FAR_W, GROOVE, TABLE_FACES, layFaces } from './carvedFaces';
import type { QualityTier } from './quality';
import { TILE_FLOOR, TILE_WB } from './tileMaterials';
import { TD, TH, TW } from './tileShape';

/** Radius of the block's rounded edges. */
const R = 0.04;
export const CARVED_R = R;
/** The gold seam between the white block and its coloured back (z of its lower and upper edge). */
export const SEAM = [-0.0315, -0.0195] as const;

/**
 * The block: a box with every edge and corner rounded as part of one smooth skin, `m` steps from the middle of
 * an edge to its flat side. Flat sides are single quads, so a tile costs 588 triangles at m = 3.
 */
export function carvedGeometry(m = 3) {
  const half = [TW / 2 - R, TH / 2 - R, TD / 2 - R];
  // Along one axis of a side: the rounding, the flat, the rounding again.
  const t: { a: number; s: number }[] = [];
  for (let i = 0; i <= m; i++) t.push({ a: -Math.PI / 4 + (Math.PI / 4) * (i / m), s: -1 });
  for (let i = 0; i <= m; i++) t.push({ a: (Math.PI / 4) * (i / m), s: 1 });
  const n = t.length;
  const pos: number[] = [],
    nor: number[] = [],
    idx: number[] = [];
  // Each side: its own axis and the two axes along it, turned so that u x v points out.
  for (const [w, u, v, out] of [
    [2, 0, 1, 1],
    [2, 1, 0, -1],
    [0, 1, 2, 1],
    [0, 2, 1, -1],
    [1, 2, 0, 1],
    [1, 0, 2, -1],
  ] as const) {
    const base = pos.length / 3;
    for (const q of t)
      for (const p of t) {
        const d = [0, 0, 0];
        d[w] = out;
        d[u] = Math.tan(p.a);
        d[v] = Math.tan(q.a);
        const l = Math.hypot(d[0], d[1], d[2]);
        const c = [0, 0, 0];
        c[w] = out * half[w];
        c[u] = p.s * half[u];
        c[v] = q.s * half[v];
        for (let k = 0; k < 3; k++) {
          pos.push(c[k] + (d[k] / l) * R);
          nor.push(d[k] / l);
        }
      }
    for (let j = 0; j < n - 1; j++)
      for (let i = 0; i < n - 1; i++) {
        const a = base + j * n + i;
        idx.push(a, a + 1, a + n + 1, a, a + n + 1, a + n);
      }
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  g.setAttribute('normal', new THREE.Float32BufferAttribute(nor, 3));
  g.setIndex(idx);
  g.computeBoundingSphere();
  g.computeBoundingBox();
  return g;
}

// ------------------------------------------------------------ the maps on the graphics card

/** Laid-out faces as textures, one layer a face. The last face is the tile's back. */
export class CarvedMaps {
  readonly cut: THREE.DataArrayTexture;
  readonly ink: THREE.DataArrayTexture;
  readonly far: THREE.DataArrayTexture;

  constructor(
    private labels: boolean,
    anisotropy: number,
    private faces = TABLE_FACES,
  ) {
    const make = (w: number, h: number, format: THREE.PixelFormat, mips: boolean) => {
      const t = new THREE.DataArrayTexture(null, w, h, faces.length);
      t.format = format;
      t.type = THREE.UnsignedByteType;
      t.colorSpace = THREE.NoColorSpace;
      t.unpackAlignment = 1;
      t.magFilter = mips ? THREE.LinearFilter : THREE.NearestFilter;
      t.minFilter = mips ? THREE.LinearMipmapLinearFilter : THREE.NearestFilter;
      t.generateMipmaps = mips;
      t.anisotropy = mips ? anisotropy : 1;
      return t;
    };
    this.cut = make(CUT_W, CUT_H, THREE.RedFormat, true);
    this.ink = make(FAR_W, FAR_H, THREE.RedFormat, false);
    this.far = make(FAR_W, FAR_H, THREE.RGBAFormat, true);
    this.lay();
  }

  get backLayer() {
    return this.faces.length - 1;
  }

  /** Lays the faces out again: the label options changed, or the graphics card lost its copy. */
  lay(labels = this.labels) {
    this.labels = labels;
    const maps = layFaces(this.faces, labels);
    for (const k of ['cut', 'ink', 'far'] as const) {
      const t = this[k];
      (t.image as { data: Uint8Array | null }).data = maps[k];
      t.needsUpdate = true;
      // The card has them now: 24 MB the page need not hold twice. They are laid out again when needed.
      t.onUpdate = () => {
        (t.image as { data: Uint8Array | null }).data = null;
        t.onUpdate = null as unknown as () => void;
      };
    }
  }

  dispose() {
    this.cut.dispose();
    this.ink.dispose();
    this.far.dispose();
  }
}

// ------------------------------------------------------------ the material

export interface CarvedLook {
  /** Ink, red, green, blue. */
  inks: readonly string[];
  body: string;
  back: string;
  seam: string;
}

const f = (v: number) => v.toFixed(5);

const VERT_HEAD = /* glsl */ `
attribute vec4 aFace;
attribute vec3 aGlow;
varying vec3 vTileP;
flat varying vec3 vTileX;
flat varying vec3 vTileY;
flat varying vec4 vFace;
flat varying vec3 vGlow;
flat varying float vTileS;
varying float vTileH;`;

const VERT_BODY = /* glsl */ `
vTileP = position;
vFace = aFace;
vGlow = aGlow;
{
#ifdef USE_INSTANCING
  mat3 tm = mat3(instanceMatrix);
  vTileH = (modelMatrix * instanceMatrix * vec4(position, 1.0)).y;
#else
  mat3 tm = mat3(1.0);
  vTileH = (modelMatrix * vec4(position, 1.0)).y;
#endif
  vTileS = max(length(tm[0]), 1e-4);
  vTileX = normalize(normalMatrix * tm[0]);
  vTileY = normalize(normalMatrix * tm[1]);
}`;

const FRAG_HEAD = /* glsl */ `
varying vec3 vTileP;
flat varying vec3 vTileX;
flat varying vec3 vTileY;
flat varying vec4 vFace;
flat varying vec3 vGlow;
flat varying float vTileS;
varying float vTileH;
uniform sampler2DArray uCut;
uniform sampler2DArray uInkId;
uniform sampler2DArray uFar;
uniform vec3 uInk[4];
uniform vec3 uBody;
uniform vec3 uBack;
uniform vec3 uSeam;
uniform vec3 uLift;
uniform float uBackLayer;
uniform float uPx;
uniform float uTileFloor;
uniform float uInkTop;
float cutAt(vec3 at, float lod) {
  return textureLod(uCut, at, lod).r * ${f(CUT_SPAN)} + ${f(CUT_MIN)};
}`;

/** Works out the surface: colour, roughness, metal and how far the normal tilts (in tile space). */
const FRAG_SURFACE = /* glsl */ `
vec3 tileC = uBody;
float tileRough = 0.34;
float tileMetal = 0.0;
vec2 tileTilt = vec2(0.0);
float tileInk = 0.0;
float tileCoat = 1.0;
// How much of the light coming off a pixel comes off paint rather than the white block.
vec3 tilePaint = vec3(0.0);
vec3 backC = uBack;
float backGilt = 0.0;
// The face and the back swell a hair toward the middle, so a highlight moves across them.
vec2 crown = vec2(vTileP.x / ${f(TW / 2)}, vTileP.y / ${f(TH / 2)});
crown *= (1.0 - pow(abs(crown), vec2(6.0))) * 0.055 * step(${f(TD / 2 - R * 0.6)}, abs(vTileP.z));
{
  vec3 eye = normalize(vViewPosition);
  vec3 tileZ = cross(vTileX, vTileY);
  vec3 e = vec3(dot(eye, vTileX), dot(eye, vTileY), dot(eye, tileZ));
  // The back is cut the same way, with gold laid into its lines.
  bool isBack = vTileP.z < 0.0;
  float side = isBack ? -1.0 : 1.0;
  vec2 uv = vec2(vTileP.x / ${f(CARVE_W)} + 0.5, 0.5 - vTileP.y / ${f(CARVE_H)});
  if (vTileP.z * side > ${f(TD / 2 - R * 0.35)} && e.z * side > 0.02 && uv.x > 0.0 && uv.x < 1.0 && uv.y > 0.0 && uv.y < 1.0) {
    vec3 at = vec3(uv, isBack ? uBackLayer : vFace.x);
    vec3 pen[4];
    for (int i = 0; i < 4; i++) pen[i] = isBack ? (i == 1 ? uSeam : uBack * 0.5) : uInk[i];
    // One pixel's reach on the face: round when seen square on, stretched away from the eye at a slant.
    float px = vViewPosition.z * uPx / vTileS;
    float slant = max(abs(e.z), 0.12);
    vec2 away = length(e.xy) > 1e-3 ? normalize(e.xy) : vec2(1.0, 0.0);
    vec2 gx = vec2(away.x / ${f(CARVE_W)}, -away.y / ${f(CARVE_H)}) * px / slant;
    vec2 gy = vec2(-away.y / ${f(CARVE_W)}, -away.x / ${f(CARVE_H)}) * px;
    float foot = px * ${f(CUT_W / CARVE_W)} / sqrt(slant);
    float farK = smoothstep(1.5, 2.5, foot);
    // The distances change slowly, so one reading is as good as many laid along a slant.
    float lod = log2(max(foot, 1.0));

    // A back seen small is its pattern and no more: there is no relief to find in lines thinner than a pixel.
    bool small = isBack && farK >= 1.0;
    // Most of a face is blank, and then there is no more to work out. Seen near, the distance says so: no cut is within
    // reach. Seen small, the heavier picture is asked, one size coarser than it is drawn from.
    float d = small || farK >= 1.0 ? 0.0 : cutAt(at, lod);
    bool blank = d <= ${f(CUT_MIN + 0.4)};
    if (!small && farK > 0.0) {
      bool clear = dot(textureLod(uFar, at, lod), vec4(1.0)) < 0.004;
      blank = clear && (farK >= 1.0 || blank);
      if (farK >= 1.0 && !clear) d = cutAt(at, lod);
    }
    if (small) {
      vec4 c = textureGrad(uFar, at, gx, gy);
      float sum = max(c.r + c.g + c.b + c.a, 1e-3);
      backC = mix(uBack, (pen[0] * (sum - c.g) + pen[1] * c.g) / sum * 0.98, min(1.0, sum));
      backGilt = min(c.g, c.g / sum);
    }
    else if (!blank) {
    float reach = max(1.5, foot * 0.55);
    vec2 h = vec2(${f(1 / CUT_W)}, ${f(1 / CUT_H)}) * reach;
    vec2 g = vec2(cutAt(at + vec3(h.x, 0.0, 0.0), lod), cutAt(at + vec3(0.0, h.y, 0.0), lod));
    g = vec2(g.x - cutAt(at - vec3(h.x, 0.0, 0.0), lod), g.y - cutAt(at - vec3(0.0, h.y, 0.0), lod)) / (2.0 * reach);
    float gl = length(g);
    g /= max(gl, 1.0);
    vec2 along = gl > 1e-3 ? g / min(gl, 1.0) : vec2(1.0, 0.0);
    // Seen near: the edge from the distance itself, one pixel wide whatever the size on screen.
    vec2 sz = vec2(${f(CUT_W)}, ${f(CUT_H)});
    float w = max(length(vec2(dot(along, gx * sz), dot(along, gy * sz))), 0.35);
    float cover = clamp((d + 0.8 * smoothstep(0.9, 2.0, foot)) / w + 0.5, 0.0, 1.0);
    int id = int(texelFetch(uInkId, ivec3(uv * vec2(${f(FAR_W)}, ${f(FAR_H)}), int(at.z + 0.5)), 0).r * 255.0 + 0.5) & 3;
    float deep = 1.0 - exp(-max(d, 0.0) / ${f(GROOVE * 0.62)});
    // The rim of the cut shades the floor on the side the lamp comes from.
    float shade = 0.0;
    vec2 lamp = vec2(0.0);
    #if NUM_SPOT_LIGHTS > 0
    vec3 l = normalize(spotLights[0].position + vViewPosition);
    lamp = clamp(vec2(dot(l, vTileX), dot(l, vTileY)) / max(dot(l, tileZ) * side, 0.25), -1.6, 1.6);
    if (d > 0.0 && farK < 1.0) {
      vec2 off = lamp * deep * ${f(GROOVE)};
      float over = cutAt(at + vec3(vec2(off.x, -off.y) / sz, 0.0), lod);
      shade = (1.0 - smoothstep(-1.2, 1.6, over)) * smoothstep(0.0, 1.0, d);
    }
    #endif
    vec3 ink = pen[id] * mix(1.12, 0.9, deep) * (1.0 - 0.5 * shade);
    float gilt = isBack && id == 1 ? 1.0 : 0.0;
    if (farK > 0.0) {
      // Seen small: how much of the pixel each ink covers, from the heavier cut, in four taps.
      vec2 fx = gx * 0.5, fy = gy * 0.5;
      vec4 c = textureGrad(uFar, at + vec3(gx * 0.125 + gy * 0.375, 0.0), fx, fy) + textureGrad(uFar, at - vec3(gx * 0.125 + gy * 0.375, 0.0), fx, fy)
        + textureGrad(uFar, at + vec3(gx * 0.375 - gy * 0.125, 0.0), fx, fy) + textureGrad(uFar, at - vec3(gx * 0.375 - gy * 0.125, 0.0), fx, fy);
      c *= 0.25;
      float sum = c.r + c.g + c.b + c.a;
      vec3 mixed = (pen[0] * c.r + pen[1] * c.g + pen[2] * c.b + pen[3] * c.a) / max(sum, 1e-3);
      cover = mix(cover, min(1.0, sum), farK);
      ink = mix(ink, mixed * 0.98, farK);
      if (isBack) gilt = mix(gilt, c.g / max(sum, 1e-3), farK);
    }
    // A hair of shade where the block turns over into the cut.
    float lip = (1.0 - cover) * smoothstep(-3.0, 0.0, d) * 0.15 * (1.0 - farK);
    // The groove's walls: steep at the edge, easing into a rounded floor, and never thinner than a pixel.
    float wall = exp(-max(d, 0.0) / max(${f(GROOVE * 0.62)}, foot * 0.7)) * 1.75 * mix(1.0, 0.45, smoothstep(2.0, 7.0, foot)) * smoothstep(-0.6, 0.6, d);
    if (!isBack) {
      // How the lamp falls on them: the wall under the upper edge is in shade, the one across from it catches the light.
      // Strokes only a few pixels wide stay plain, to be read.
      vec2 lean = vec2(g.x, -g.y) * wall;
      float relief = clamp((1.0 + dot(lean, lamp)) * inversesqrt(1.0 + dot(lean, lean)), 0.5, 1.28) - 1.0;
      relief *= 1.0 - smoothstep(4.0, 8.0, foot);
      ink = ink * (1.0 + relief) + 0.22 * max(relief, 0.0);
    }
    if (isBack) {
      backC = mix(uBack * (1.0 - lip), ink, cover);
      backGilt = gilt * cover;
      // The fine trellis would glitter once its lines are thinner than a pixel.
      wall *= 0.7 * mix(1.0 - smoothstep(0.55, 1.5, foot), 1.0, gilt);
    } else {
      tileC = mix(uBody * (1.0 - lip), ink, cover);
      tilePaint = ink * cover / max(tileC, vec3(1e-3));
      tileInk = cover;
      tileRough = mix(0.34, 0.46, cover);
    }
    tileCoat = mix(1.0, 0.1, cover);
    tileTilt = vec2(g.x, -g.y) * wall;
    }
  }
  float ez = fwidth(vTileP.z) * 0.75 + 1e-5;
  float white = smoothstep(-ez, ez, vTileP.z - (${f(SEAM[1])}));
  float green = 1.0 - smoothstep(-ez, ez, vTileP.z - (${f(SEAM[0])}));
  float gold = 1.0 - white - green;
  tileC = tileC * white + uSeam * gold + backC * green;
  tileRough = tileRough * white + 0.27 * gold + mix(0.22, 0.3, backGilt) * green;
  tileMetal = (gold + backGilt * green) * 0.8;
  tileInk *= white;
  tileInk += 1.0 - white;
  // Backs lie face up under the ceiling in every wall: a full polish would mirror it and grey the emerald.
  tileCoat = mix(0.4, tileCoat, white);
  tilePaint = mix(vec3(0.6), tilePaint, white);
}
diffuseColor.rgb = tileC * mix(vec3(1.0), diffuseColor.rgb, white_());`;

export interface CarvedMaterialOptions {
  /**
   * On the table: the last few millimetres above the felt darken, as light cannot reach in under a block
   * (TILE_FLOOR is the felt's height).
   */
  contact?: boolean;
  /** Light from within the white, so ink stays crisp in a dim room. Studio pictures need far less. */
  lift?: number;
  /** Lit by the room, so it takes the table's white balance; studio light is neutral already. */
  room?: boolean;
}

const vp = new THREE.Vector4();

/** The material every carved tile shares. `maps` may be a function: it is then asked for them when first drawn. */
export function carvedMaterial(maps: CarvedMaps | (() => CarvedMaps), tier: QualityTier, look: CarvedLook, { contact = false, lift = 0.5, room = true }: CarvedMaterialOptions = {}): THREE.MeshPhysicalMaterial {
  const m = new THREE.MeshPhysicalMaterial({ roughness: 0.34, metalness: 0, clearcoat: tier === 'low' ? 0 : 0.7, clearcoatRoughness: 0.09, envMapIntensity: 0.8 });
  // The white balance every tile shares (setTileLight); the back and the seam keep the room's own light.
  if (room) m.color = TILE_WB;
  const u = {
    uCut: { value: null as THREE.Texture | null },
    uInkId: { value: null as THREE.Texture | null },
    uFar: { value: null as THREE.Texture | null },
    uBackLayer: { value: 0 },
    uInk: { value: look.inks.map((c) => new THREE.Color(c)) },
    uBody: { value: new THREE.Color(look.body) },
    uBack: { value: new THREE.Color(look.back) },
    uSeam: { value: new THREE.Color(look.seam) },
    uLift: { value: new THREE.Color('#f6f7f8').multiplyScalar(lift) },
    uInkTop: { value: 1.22 - lift },
    uPx: { value: 0.001 },
    uTileFloor: TILE_FLOOR,
  };
  const wear = (x: CarvedMaps) => {
    u.uCut.value = x.cut;
    u.uInkId.value = x.ink;
    u.uFar.value = x.far;
    u.uBackLayer.value = x.backLayer;
  };
  if (typeof maps !== 'function') wear(maps);
  m.onBeforeRender = (r, _scene, cam) => {
    if (!u.uCut.value && typeof maps === 'function') wear(maps());
    // The size of a pixel one unit from the camera, for the picture being drawn.
    u.uPx.value = 2 / Math.max(1, cam.projectionMatrix.elements[5] * r.getCurrentViewport(vp).w);
  };
  m.onBeforeCompile = (sh) => {
    Object.assign(sh.uniforms, u);
    sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>' + VERT_HEAD).replace('#include <begin_vertex>', '#include <begin_vertex>' + VERT_BODY);
    sh.fragmentShader = sh.fragmentShader
      .replace('#include <common>', '#include <common>' + FRAG_HEAD)
      .replace('#include <map_fragment>', FRAG_SURFACE.replace('white_()', `smoothstep(${f(SEAM[0])}, ${f(SEAM[1])}, vTileP.z)`))
      .replace('#include <roughnessmap_fragment>', 'float roughnessFactor = tileRough;')
      .replace('#include <metalnessmap_fragment>', 'float metalnessFactor = tileMetal;')
      .replace('#include <normal_fragment_maps>', 'normal = normalize(normal + vTileX * (tileTilt.x + crown.x) + vTileY * (tileTilt.y + crown.y));')
      .replace('#include <clearcoat_normal_fragment_maps>', '#ifdef USE_CLEARCOAT\nclearcoatNormal = normalize(nonPerturbedNormal + vTileX * (tileTilt.x * 0.8 + crown.x) + vTileY * (tileTilt.y * 0.8 + crown.y));\n#endif')
      .replace(
        '#include <emissivemap_fragment>',
        `{
          float lit = smoothstep(${f(SEAM[0])}, ${f(SEAM[1])}, vTileP.z);
          // A marked tile keeps a white face with a breath of the mark's colour; its sides carry the colour.
          float front = smoothstep(${f(TD / 2 - R)}, ${f(TD / 2 - R * 0.25)}, vTileP.z);
          vec3 tint = mix(vec3(1.0), 0.5 + 0.5 * vGlow, min(1.0, vFace.y * mix(1.5, 0.75, front)));
          // A mini-game's look: the whole block in one shade, the face in as much of it as asked.
          if (vFace.w > 0.5) tint = mix(vec3(1.0), vGlow, mix(1.0, vFace.w - 1.0, front));
          diffuseColor.rgb *= mix(vec3(1.0), tint, lit);
          totalEmissiveRadiance = tileC * uLift * tint * (1.0 + vFace.z) * lit + vGlow * vFace.y * mix(0.2, 0.07, front) * (1.0 - tileInk * lit * 0.8);
        }`,
      );
    // Paint in a cut is duller than the polished block round it.
    sh.fragmentShader = sh.fragmentShader.replace('#include <lights_physical_fragment>', '#include <lights_physical_fragment>\n#ifdef USE_CLEARCOAT\nmaterial.clearcoat *= tileCoat;\n#endif\nmaterial.specularColor *= vTileP.z > 0.0 ? mix(1.0, 0.25, tileInk) : mix(0.5, 1.0, tileMetal);');
    // The lamp lights the block past white, which is right for the block. It would bleach the inks and the emerald,
    // so they are lit no brighter than the flat faces in the menus show them.
    sh.fragmentShader = sh.fragmentShader.replace(
      '#include <lights_fragment_end>',
      `#include <lights_fragment_end>
      {
        vec3 off = reflectedLight.directDiffuse + reflectedLight.indirectDiffuse;
        float lit = (off.r + off.g + off.b) / max(material.diffuseColor.r + material.diffuseColor.g + material.diffuseColor.b, 1e-3);
        vec3 keep = 1.0 - tilePaint * (1.0 - min(1.0, uInkTop / max(lit, 1e-3)));
        reflectedLight.directDiffuse *= keep;
        reflectedLight.indirectDiffuse *= keep;
      }`,
    );
    if (contact)
      sh.fragmentShader = sh.fragmentShader.replace(
        '#include <aomap_fragment>',
        `#include <aomap_fragment>
        { float near = smoothstep(0.0, 0.07, vTileH - uTileFloor); float k = mix(0.45, 1.0, near * near * (3.0 - 2.0 * near)); reflectedLight.indirectDiffuse *= k; reflectedLight.directDiffuse *= mix(0.7, 1.0, near); reflectedLight.indirectSpecular *= k; totalEmissiveRadiance *= mix(0.55, 1.0, near); }`,
      );
  };
  m.customProgramCacheKey = () => `carved16:${contact}`;
  return m;
}

// ------------------------------------------------------------ every tile in one draw

/** Up to `max` carved tiles drawn together. Fill it each frame: begin(), add() per tile, end(). */
export class CarvedTiles {
  readonly mesh: THREE.InstancedMesh<THREE.BufferGeometry, THREE.MeshPhysicalMaterial>;
  private face: THREE.InstancedBufferAttribute;
  private glow: THREE.InstancedBufferAttribute;
  private n = 0;
  private moved = false;
  private changed = false;

  constructor(max: number, material: THREE.MeshPhysicalMaterial, geometry = carvedGeometry()) {
    this.face = new THREE.InstancedBufferAttribute(new Float32Array(max * 4), 4).setUsage(THREE.DynamicDrawUsage);
    this.glow = new THREE.InstancedBufferAttribute(new Float32Array(max * 3), 3).setUsage(THREE.DynamicDrawUsage);
    geometry.setAttribute('aFace', this.face);
    geometry.setAttribute('aGlow', this.glow);
    this.mesh = new THREE.InstancedMesh(geometry, material, max);
    this.mesh.instanceMatrix.setUsage(THREE.DynamicDrawUsage);
    this.mesh.castShadow = this.mesh.receiveShadow = true;
    // Tiles fly about the whole table: the batch is always drawn.
    this.mesh.frustumCulled = false;
    this.mesh.count = 0;
    this.mesh.raycast = () => {};
  }

  begin() {
    this.n = 0;
  }

  /**
   * One tile: where it stands, which face it shows (carvedLayer), its glow (colour, 0..1) and a little extra
   * light on the face. With `faceShare` (0..1) the colour is a plain shade instead: all of it on the block,
   * that much of it on the face.
   */
  add(at: THREE.Matrix4, layer: number, glow?: THREE.Color, strength = 0, lift = 0, faceShare = -1) {
    const i = this.n++;
    const a = this.mesh.instanceMatrix.array as Float32Array,
      e = at.elements;
    for (let k = 0, o = i * 16; k < 16; k++, o++)
      if (Math.abs(a[o] - e[k]) > 1e-7) {
        a[o] = e[k];
        this.moved = true;
      }
    this.put(this.face, i * 4, layer);
    this.put(this.face, i * 4 + 1, strength);
    this.put(this.face, i * 4 + 2, lift);
    this.put(this.face, i * 4 + 3, faceShare < 0 ? 0 : 1 + faceShare);
    this.put(this.glow, i * 3, glow?.r ?? 1);
    this.put(this.glow, i * 3 + 1, glow?.g ?? 1);
    this.put(this.glow, i * 3 + 2, glow?.b ?? 1);
  }

  private put(b: THREE.InstancedBufferAttribute, i: number, v: number) {
    const a = b.array as Float32Array;
    if (Math.abs(a[i] - v) > 1e-5) {
      a[i] = v;
      this.changed = true;
    }
  }

  end() {
    this.mesh.count = this.n;
    if (this.moved) this.mesh.instanceMatrix.needsUpdate = true;
    if (this.changed) this.face.needsUpdate = this.glow.needsUpdate = true;
    this.moved = this.changed = false;
  }

  dispose() {
    this.mesh.geometry.dispose();
    this.mesh.material.dispose();
    this.mesh.dispose();
  }
}

// ------------------------------------------------------------ single tiles for pictures

/**
 * A few carved tiles for a picture drawn in a studio of its own (portraits, rack and table pictures, icons).
 * `tile(kind)` builds one, standing like the table's; null is a tile whose face nobody sees. Make every tile
 * before the first picture is taken: the maps hold just their faces, and are laid out then.
 */
export class CarvedPieces {
  private faces: { kind: number }[] = [];
  private meshes: THREE.InstancedMesh[] = [];
  private maps: CarvedMaps | null = null;
  private material: THREE.MeshPhysicalMaterial;
  private block: THREE.BufferGeometry;

  constructor(look: CarvedLook, opts: { labels?: boolean; anisotropy?: number; seg?: number; lift?: number } = {}) {
    this.block = carvedGeometry(opts.seg ?? 5);
    this.material = carvedMaterial(() => (this.maps = new CarvedMaps(opts.labels ?? false, opts.anisotropy ?? 8, [...this.faces, { kind: -1 }])), 'high', look, { lift: opts.lift ?? 0.05, room: false });
  }

  tile(kind: number | null): THREE.InstancedMesh {
    const k = kind ?? 0;
    let layer = this.faces.findIndex((x) => x.kind === k);
    if (layer < 0) layer = this.faces.push({ kind: k }) - 1;
    const g = new THREE.BufferGeometry();
    g.setIndex(this.block.index);
    for (const key of ['position', 'normal']) g.setAttribute(key, this.block.getAttribute(key));
    g.setAttribute('aFace', new THREE.InstancedBufferAttribute(new Float32Array([layer, 0, 0, 0]), 4));
    g.setAttribute('aGlow', new THREE.InstancedBufferAttribute(new Float32Array([1, 1, 1]), 3));
    const m = new THREE.InstancedMesh(g, this.material, 1);
    m.setMatrixAt(0, new THREE.Matrix4());
    m.castShadow = m.receiveShadow = true;
    m.frustumCulled = false;
    this.meshes.push(m);
    return m;
  }

  dispose() {
    this.maps?.dispose();
    this.material.dispose();
    this.block.dispose();
    for (const m of this.meshes) {
      m.geometry.dispose();
      m.dispose();
    }
  }
}
