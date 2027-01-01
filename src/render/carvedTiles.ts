// Carved tiles in 3D: one rounded block, one material and one draw for every tile on the table. The block's
// face is cut by the shader from the distance maps in carvedFaces.ts, so an edge is as sharp in a close-up
// as the screen can show, and a small far tile reads from a heavier cut that is filtered to its size.

import * as THREE from 'three';
import { CARVE_H, CARVE_W, CUT_H, CUT_MIN, CUT_SPAN, CUT_W, FAR_H, FAR_W, GROOVE, TABLE_FACES, layFaces } from './carvedFaces';
import { backCells, type CarvedLook, type Cut } from './carvedLooks';
import { BY_COLOUR, noLampInTops } from './polish';
import type { QualityTier } from './quality';
import { TILE_FLOOR, TILE_WB } from './tileMaterials';
import { TD, TH, TW } from './tileShape';
import { STUFF_HEAD, needsNoise, stuffFunction, stuffNoise, type StuffName } from './tileStuff';

/** Radius of the block's rounded edges. */
const R = 0.04;
export const CARVED_R = R;
/** The gold seam between the white block and its coloured back (z of its lower and upper edge). */
export const SEAM = [-0.0315, -0.0195] as const;

/** The six sides of a block: the axis each lies across, the two axes along it, turned so that u x v points out, and which way it faces. */
const SIDES = [
  [2, 0, 1, 1],
  [2, 1, 0, -1],
  [0, 1, 2, 1],
  [0, 2, 1, -1],
  [1, 2, 0, 1],
  [1, 0, 2, -1],
] as const;

/**
 * The block: a box with every edge and corner rounded as part of one smooth skin, `m` steps from the middle of
 * an edge to its flat side. Flat sides are single quads, so a tile costs 588 triangles at m = 3 and 972 at m = 4.
 */
export const carvedGeometry = (m = 3) => skinOf([TW / 2, TH / 2, TD / 2], SIDES, m);
/** The block at m = 4 for many tiles at once: 300 triangles each while they stand far off (CarvedTiles.seen). */
export const farGeometry = () => {
  const g = carvedGeometry(4);
  g.userData.far = quads(SIDES.length, 4, 2);
  return g;
};

/**
 * Half the side of a cube with a face on all six sides (Mahjong Dimensions), in units of a tile: just the room a face
 * needs. Such a cube is six of its sides, each a tile's front to the shader.
 */
export const CUBE_HALF = 0.21;
export const cubeSideGeometry = (m = 3) => skinOf([CUBE_HALF, CUBE_HALF, TD / 2], [SIDES[0]], m);
/** Turns a cube's side round to each of its places. */
export const CUBE_SIDES = (
  [
    [0, 0],
    [0, Math.PI],
    [0, Math.PI / 2],
    [0, -Math.PI / 2],
    [-Math.PI / 2, 0],
    [Math.PI / 2, 0],
  ] as const
).map(([x, y]) => new THREE.Matrix4().makeRotationFromEuler(new THREE.Euler(x, y, 0)).multiply(new THREE.Matrix4().makeTranslation(0, 0, CUBE_HALF - TD / 2)));

/** The skin of a rounded box, `size` its half sides. */
function skinOf(size: readonly number[], sides: readonly (typeof SIDES)[number][], m: number) {
  const half = size.map((x) => x - R);
  // Along one axis of a side: the rounding, the flat, the rounding again.
  const t: { a: number; s: number }[] = [];
  for (let i = 0; i <= m; i++) t.push({ a: -Math.PI / 4 + (Math.PI / 4) * (i / m), s: -1 });
  for (let i = 0; i <= m; i++) t.push({ a: (Math.PI / 4) * (i / m), s: 1 });
  const pos: number[] = [],
    nor: number[] = [];
  for (const [w, u, v, out] of sides)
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
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  g.setAttribute('normal', new THREE.Float32BufferAttribute(nor, 3));
  g.setIndex(quads(sides.length, m));
  g.computeBoundingSphere();
  g.computeBoundingBox();
  return g;
}

/** The triangles of a skin with `sides` sides cut `m` steps fine, or every `step`th of them only. */
function quads(sides: number, m: number, step = 1) {
  const n = 2 * (m + 1), line = Array.from({ length: n }, (_, i) => i).filter((i) => (i % (m + 1)) % step === 0);
  const idx: number[] = [];
  for (let side = 0; side < sides; side++)
    for (let j = 1; j < line.length; j++)
      for (let i = 1; i < line.length; i++) {
        const at = (x: number, y: number) => side * n * n + line[y] * n + line[x];
        idx.push(at(i - 1, j - 1), at(i, j - 1), at(i, j), at(i - 1, j - 1), at(i, j), at(i - 1, j));
      }
  return new THREE.Uint16BufferAttribute(idx, 1);
}

// ------------------------------------------------------------ the maps on the graphics card

/** Laid-out faces as textures, one layer a face. After the faces comes the back of the set: a layer for every tile its picture is long. */
export class CarvedMaps {
  readonly cut: THREE.DataArrayTexture;
  readonly ink: THREE.DataArrayTexture;
  readonly far: THREE.DataArrayTexture;
  /** How many tiles long the picture on the back is. */
  readonly backCells: number;

  constructor(
    private labels: boolean,
    anisotropy: number,
    private set = 'classic-ivory',
    private faces: readonly { kind: number; red?: boolean }[] = TABLE_FACES,
  ) {
    this.backCells = backCells(set);
    const make = (w: number, h: number, format: THREE.PixelFormat, mips: boolean) => {
      const t = new THREE.DataArrayTexture(null, w, h, faces.length + this.backCells);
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
    return this.faces.length;
  }

  /** Lays the faces out again: the label options or the set changed (for one whose back is as long), or its own back has come. */
  lay(labels = this.labels, set = this.set) {
    this.labels = labels;
    this.set = set;
    const maps = layFaces(this.faces, labels, this.set);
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

const f = (v: number) => v.toFixed(5);
const v2 = (x: number, y: number) => `vec2(${f(x)}, ${f(y)})`;
const v3 = (x: number, y: number, z: number) => `vec3(${f(x)}, ${f(y)}, ${f(z)})`;

const VERT_HEAD = /* glsl */ `
attribute vec4 aFace;
attribute vec4 aGlow;
varying vec3 vTileP;
flat varying vec3 vTileX;
flat varying vec3 vTileY;
flat varying vec4 vFace;
flat varying vec3 vGlow;
flat varying float vTileS;
varying float vTileH;
#ifdef SKIN
flat varying vec3 vGrain;
flat varying float vTurn;
#ifdef CUBE
flat varying vec3 vStoneX;
flat varying vec3 vStoneY;
#endif
#endif
#ifdef BACK_RUN
uniform float uBackLayer;
flat varying float vBackLayer;
#endif`;

const VERT_BODY = /* glsl */ `
vTileP = position;
vFace = aFace;
vGlow = aGlow.rgb;
#ifdef SKIN
{
  // Tiles of one row are cut side by side from one piece; every row, and every tile by itself, from another.
  float cut = abs(aGlow.w), slot = floor(cut), piece = cut - slot;
  vGrain = vec3(slot * PITCH, 0.0, 0.0) + fract(piece * vec3(127.13, 311.71, 74.77)) * vec3(1.0, 3.0, 3.0);
  // Less than nothing: the picture on this back is laid the other way round (placeGrain).
  vTurn = aGlow.w < 0.0 ? -1.0 : 1.0;
  #ifdef BACK_RUN
  // The picture runs on from tile to tile; whoever looks at a back has the tile's x running to their left.
  vBackLayer = uBackLayer + mod(-slot * vTurn, BACK_RUN);
  #endif
}
#endif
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
#if defined(SKIN) && defined(CUBE)
  // How this side lies on its cube.
  vStoneX = CUBE_CLEAR ? vec3(1.0, 0.0, 0.0) : tm[0] / vTileS;
  vStoneY = CUBE_CLEAR ? vec3(0.0, 1.0, 0.0) : tm[1] / vTileS;
#endif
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
}
#ifdef SKIN
flat varying vec3 vGrain;
flat varying float vTurn;
#ifdef CUBE
flat varying vec3 vStoneX;
flat varying vec3 vStoneY;
#endif
uniform vec3 uFaceC[3];
uniform vec3 uSideC[3];
uniform vec3 uBackC[3];
#endif
#ifdef INK_METAL
uniform vec4 uInkMetal;
#endif
#ifdef WIRE
uniform vec3 uWire;
#endif
#ifdef FRAME
uniform vec3 uFrame;
uniform vec3 uGem;
#endif
#ifdef LAYERS
uniform vec3 uLayer[LAYERS];
#endif
#ifdef BACK_PENS
uniform vec3 uBackInk[4];
uniform vec4 uBackMetal;
#endif
#ifdef BACK_RUN
flat varying float vBackLayer;
#endif
`;

/** The frame round a face: half sizes of its middle line, its corners' radius, its half width by kind. It lies outside all a face can hold. */
const FRAME_X = 0.1318,
  FRAME_Y = 0.1778,
  FRAME_R = 0.0235;
const FRAMES = { line: { id: 1, w: 0.0032 }, beads: { id: 2, w: 0.0046 }, bezel: { id: 3, w: 0.005 } } as const;
const SEAM_MID = (SEAM[0] + SEAM[1]) / 2;

/** Works out the surface: colour, roughness, metal and how far the normal tilts (in tile space). */
const FRAG_SURFACE = /* glsl */ `
vec3 tileC = uBody;
float tileRough = 0.34;
float tileMetal = 0.0;
vec2 tileTilt = vec2(0.0);
float tileInk = 0.0;
float tileCoat = 1.0;
float tileGlow = 1.0;
vec3 tileBend = vec3(0.0);
// How much of the light coming off a pixel comes off paint rather than the white block.
vec3 tilePaint = vec3(0.0);
vec3 bodyC = uBody;
vec3 backB = uBack;
float backGilt = 0.0;
float backRough = 0.22;
float backSkinMetal = 0.0;
// The face and the back swell a hair toward the middle, so a highlight moves across them.
vec2 crown = vTileP.xy / BLOCK.xy;
crown *= (1.0 - pow(abs(crown), vec2(6.0))) * 0.055 * step(${f(TD / 2 - R * 0.6)}, abs(vTileP.z));
{
  vec3 eye = normalize(vViewPosition);
  vec3 tileZ = cross(vTileX, vTileY);
  vec3 e = vec3(dot(eye, vTileX), dot(eye, vTileY), dot(eye, tileZ));
  // The back is cut the same way, with gold laid into its lines.
  bool isBack = vTileP.z < 0.0;
  float side = isBack ? -1.0 : 1.0;
  // One pixel's reach on the face: round when seen square on, stretched away from the eye at a slant.
  float px = vViewPosition.z * uPx / vTileS;
  float ez = fwidth(vTileP.z) * 0.75 + 1e-5;

#ifdef SKIN
  // What the block is made of, at this spot.
  vec3 flat_ = vec3(BLOCK.xy, ${f(TD / 2)}) - ${f(R)};
  vec3 nt = normalize(vTileP - clamp(vTileP, -flat_, flat_));
  float reachPx = px / sqrt(max(abs(dot(nt, e)), 0.12));
  Skin skin;
  #ifdef CUBE
  // The stone runs on from side to side of a cube.
  mat3 turn = mat3(vStoneX, vStoneY, cross(vStoneX, vStoneY));
  #define SPOT turn * (vTileP + vec3(0.0, 0.0, CUBE)), vGrain, turn * e, turn * nt
  #else
  #define SPOT vTileP, vGrain, e, nt
  #endif
  if (vTileP.z > ${f(SEAM_MID)}) {
    float calm = smoothstep(${f(TD / 2 - R * 0.7)}, ${f(TD / 2 - R * 0.1)}, vTileP.z);
    #ifdef FRAME
    // Inside the frame lies the face, outside it the block.
    vec2 fq = abs(vTileP.xy) - ${v2(FRAME_X - FRAME_R, FRAME_Y - FRAME_R)};
    float fd = length(max(fq, 0.0)) + min(max(fq.x, fq.y), 0.0) - ${f(FRAME_R)};
    bool shoulder = vTileP.z > ${f(TD / 2 - R)};
    float plate = shoulder ? clamp(0.5 - fd / reachPx, 0.0, 1.0) : 0.0;
    #else
    float plate = smoothstep(-ez, ez, vTileP.z - ${f(TD / 2 - R * 0.42)});
    #endif
    #ifdef SIDE_STUFF
    if (plate > 0.5) skin = FACE_STUFF(SPOT, uFaceC[0], uFaceC[1], uFaceC[2], reachPx, calm);
    else skin = SIDE_STUFF(SPOT, uSideC[0], uSideC[1], uSideC[2], reachPx, 0.0);
    // The line between the two is one pixel soft.
    skin.c = mix(skin.c, plate > 0.5 ? uSideC[0] : uFaceC[0], min(plate, 1.0 - plate));
    #else
    skin = FACE_STUFF(SPOT, mix(uSideC[0], uFaceC[0], calm), mix(uSideC[1], uFaceC[1], calm), mix(uSideC[2], uFaceC[2], calm), reachPx, calm);
    #endif
    #ifdef CUBE
    skin.bend = skin.bend * turn;
    #endif
    #if defined(LAYERS) && !defined(CUBE)
    // The front is built up of sheets laid on one another.
    {
      float at = (vTileP.z - ${f(SEAM[1])}) / ${f((TD / 2 - R * 0.42 - SEAM[1]) / 1)} * float(LAYERS);
      float soft = ez / ${f(TD / 2 - R * 0.42 - SEAM[1])} * float(LAYERS);
      vec3 c = uLayer[0];
      for (int i = 1; i < LAYERS; i++) c = mix(c, uLayer[i], smoothstep(-soft, soft, at - float(i)));
      skin.c = mix(c, skin.c, plate);
    }
    #endif
    #ifdef FRAME
    if (shoulder) {
      vec2 dir = sign(vTileP.xy) * (fq.x > 0.0 && fq.y > 0.0 ? normalize(fq) : fq.x > fq.y ? vec2(1.0, 0.0) : vec2(0.0, 1.0));
      float on = clamp((FRAME_W - abs(fd)) / reachPx + 0.5, 0.0, 1.0);
      vec2 round_ = dir * clamp(fd / FRAME_W, -1.0, 1.0) * 0.85;
      vec3 metal = uFrame;
      #if FRAME == 2
      // A row of beads: along the sides, and three round each corner.
      {
        vec2 half_ = ${v2(FRAME_X - FRAME_R, FRAME_Y - FRAME_R)};
        float along_ = fq.x > 0.0 && fq.y > 0.0 ? atan(fq.y, fq.x) / 1.5708 * 3.0 + 0.5 : fq.x > fq.y ? vTileP.y / half_.y * 12.0 + 0.5 : vTileP.x / half_.x * 8.0 + 0.5;
        float a = (fract(along_) - 0.5) * ${f((FRAME_X - FRAME_R) / 8)};
        float r = length(vec2(a, fd));
        on = clamp((FRAME_W - r) / reachPx + 0.5, 0.0, 1.0);
        round_ = (dir * fd + vec2(-dir.y, dir.x) * a) / FRAME_W * 0.95;
        // Between the beads the setting lies in shadow.
        float bed = clamp((FRAME_W * 0.72 - abs(fd)) / reachPx + 0.5, 0.0, 1.0);
        metal *= mix(0.62, 1.0, on);
        on = max(on, bed);
      }
      #elif FRAME == 3
      // A bezel: two rims with a channel between them, and a stone at each corner.
      {
        float t = fd / FRAME_W;
        round_ = dir * sin(t * 6.2832) * -0.75 * step(abs(t), 1.0);
        metal *= mix(0.62, 1.0, smoothstep(0.0, 0.5, abs(t)));
        vec2 g = abs(vTileP.xy) - ${v2(FRAME_X - FRAME_R + FRAME_R * 0.7071, FRAME_Y - FRAME_R + FRAME_R * 0.7071)};
        float r = length(g);
        float stone = clamp((0.0092 - r) / reachPx + 0.5, 0.0, 1.0);
        float setting = clamp((0.0116 - r) / reachPx + 0.5, 0.0, 1.0);
        vec2 dome = sign(vTileP.xy) * g / 0.0092;
        round_ = mix(round_, sign(vTileP.xy) * normalize(g + 1e-6) * 0.7, setting * (1.0 - stone));
        metal = mix(metal, uFrame, setting);
        on = max(on, setting);
        skin.c = mix(skin.c, metal, on);
        skin.metal = mix(skin.metal, 1.0, on);
        // Light goes in at the top of the stone and lights it from the other side.
        float inner = 0.35 + 0.9 * pow(clamp(0.5 - 0.5 * dot(dome, normalize(vec2(-0.6, 0.8))), 0.0, 1.0), 1.5);
        skin.c = mix(skin.c, uGem * inner, stone);
        skin.metal *= 1.0 - stone;
        skin.rough = mix(skin.rough, 0.06, stone);
        skin.coat = mix(skin.coat, 1.0, stone);
        skin.glow = mix(skin.glow, 1.3, stone);
        round_ = mix(round_, dome * 0.8, stone);
        skin.bend = mix(skin.bend, vec3(round_, 0.0), on);
        skin.rough = mix(skin.rough, 0.2, on * (1.0 - stone));
        on = 0.0;
      }
      #endif
      skin.c = mix(skin.c, metal, on);
      skin.rough = mix(skin.rough, 0.2, on);
      skin.metal = mix(skin.metal, 1.0, on);
      skin.coat = mix(skin.coat, 0.3, on);
      skin.glow = mix(skin.glow, 0.5, on);
      skin.bend = mix(skin.bend, vec3(round_, 0.0), on);
    }
    #endif
    bodyC = skin.c;
  } else {
    skin = BACK_STUFF(SPOT, uBackC[0], uBackC[1], uBackC[2], reachPx, 0.0);
    backB = skin.c;
    backRough = skin.rough;
    backSkinMetal = skin.metal;
  }
  tileBend = skin.bend;
  tileGlow = skin.glow;
  tileRough = skin.rough;
  tileC = bodyC;
#endif
  vec3 backC = backB;

  // A set's own back is drawn as it is seen, from behind, and the right way up for the player.
  #ifdef SKIN
  float hand = isBack ? BACK_HAND * vTurn : 1.0, up = isBack ? vTurn : 1.0;
  #else
  float hand = isBack ? BACK_HAND : 1.0;
  const float up = 1.0;
  #endif
  vec2 uv = vec2(vTileP.x * hand / ${f(CARVE_W)} + 0.5, 0.5 - vTileP.y * up / ${f(CARVE_H)});
  if (vTileP.z * side > ${f(TD / 2 - R * 0.35)} && e.z * side > 0.02 && uv.x > 0.0 && uv.x < 1.0 && uv.y > 0.0 && uv.y < 1.0) {
    vec3 at = vec3(uv, isBack ? BACK_LAYER : vFace.x);
    vec3 pen[4];
    #ifdef BACK_PENS
    // A plain cut in the back is the stuff itself, in its own shade.
    for (int i = 0; i < 4; i++) pen[i] = isBack ? (i == 0 && uBackInk[0].r < 0.0 ? backB * 0.5 : uBackInk[i]) : uInk[i];
    vec4 penMetal = isBack ? uBackMetal : INK_METALS;
    #else
    for (int i = 0; i < 4; i++) pen[i] = isBack ? (i == 1 ? uSeam : backB * 0.5) : uInk[i];
    vec4 penMetal = isBack ? vec4(0.0, 1.0, 0.0, 0.0) : INK_METALS;
    #endif
    float slant = max(abs(e.z), 0.12);
    vec2 away = length(e.xy) > 1e-3 ? normalize(e.xy) : vec2(1.0, 0.0);
    vec2 gx = vec2(away.x * hand / ${f(CARVE_W)}, -away.y * up / ${f(CARVE_H)}) * px / slant;
    vec2 gy = vec2(-away.y * hand / ${f(CARVE_W)}, -away.x * up / ${f(CARVE_H)}) * px;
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
      vec3 mixed = (pen[0] * c.r + pen[1] * c.g + pen[2] * c.b + pen[3] * c.a) / sum;
      backC = mix(backB, mixed * 0.98, min(1.0, sum));
      float gilt = dot(c, penMetal);
      backGilt = min(gilt, gilt / sum);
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
      float over = cutAt(at + vec3(vec2(off.x * hand, -off.y * up) / sz, 0.0), lod);
      shade = (1.0 - smoothstep(-1.2, 1.6, over)) * smoothstep(0.0, 1.0, d);
    }
    #endif
    // How deep the work lies: a groove, or level with the face, or standing out of it.
    float dig = isBack ? BACK_DIG : FACE_DIG;
    shade *= max(dig, 0.0);
    vec3 ink = pen[id] * mix(1.12, 0.9, deep * abs(dig)) * (1.0 - 0.5 * shade);
    float gilt = penMetal[id];
    #ifdef GLAZE
    // Cobalt floats up into the glaze and runs: darker where the brush stopped, thin in the middle of a stroke.
    if (!isBack) {
      float wash = nz((vTileP + vGrain) * vec3(5.0, 5.0, 1.0), log2(max(1.0, px * 320.0))).r - 0.5;
      ink = pen[id] * (1.0 + 0.55 * (1.0 - smoothstep(0.0, 9.0, d)) * -0.55 + 0.35 * smoothstep(2.0, 11.0, d) + wash * 0.9);
    }
    #endif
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
      gilt = mix(gilt, dot(c, penMetal) / max(sum, 1e-3), farK);
    }
    // A hair of shade where the block turns over into the cut.
    float lip = (1.0 - cover) * smoothstep(-3.0, 0.0, d) * 0.15 * (1.0 - farK) * abs(dig);
    // The groove's walls: steep at the edge, easing into a rounded floor, and never thinner than a pixel.
    float wall = exp(-max(d, 0.0) / max(${f(GROOVE * 0.62)}, foot * 0.7)) * 1.75 * mix(1.0, 0.45, smoothstep(2.0, 7.0, foot)) * smoothstep(-0.6, 0.6, d) * dig;
    if (!isBack) {
      // How the lamp falls on them: the wall under the upper edge is in shade, the one across from it catches the light.
      // Strokes only a few pixels wide stay plain, to be read.
      vec2 lean = vec2(g.x, -g.y) * wall;
      float relief = clamp((1.0 + dot(lean, lamp)) * inversesqrt(1.0 + dot(lean, lean)), 0.5, 1.28) - 1.0;
      relief *= 1.0 - smoothstep(4.0, 8.0, foot);
      ink = ink * (1.0 + relief) + 0.22 * max(relief, 0.0);
    }
    if (isBack) {
      backC = mix(backB * (1.0 - lip), ink, cover);
      backGilt = gilt * cover;
      // The fine trellis would glitter once its lines are thinner than a pixel.
      wall *= 0.7 * mix(1.0 - smoothstep(0.55, 1.5, foot), 1.0, gilt);
    } else {
      tileC = mix(bodyC * (1.0 - lip), ink, cover);
      tilePaint = ink * cover / max(tileC, vec3(1e-3));
      tileInk = cover;
      tileRough = mix(BODY_ROUGH, INK_ROUGH, cover);
      #ifdef INK_METAL
      tileMetal = gilt * cover;
      tileInk *= 1.0 - gilt;
      tilePaint *= 1.0 - gilt;
      #endif
      #ifdef GEM
      tileGlow += 0.5 * cover;
      #endif
    }
    tileCoat = mix(1.0, INK_COAT, cover);
    tileTilt = vec2(g.x * hand, -g.y * up) * wall;
    #ifdef SKIN
    tileBend *= 1.0 - cover;
    #endif
    #ifdef WIRE
    if (!isBack && farK < 1.0) {
      // A fine wire set along the edge of every cut.
      float t = d / WIRE;
      float on = clamp((WIRE - abs(d)) / w + 0.5, 0.0, 1.0) * (1.0 - farK);
      tileC = mix(tileC, uWire, on);
      tileMetal = mix(tileMetal, 1.0, on);
      tileRough = mix(tileRough, 0.22, on);
      tileInk *= 1.0 - on;
      tilePaint *= 1.0 - on;
      tileTilt = mix(tileTilt, -vec2(along.x, -along.y) * clamp(t, -1.0, 1.0) * 0.8, on);
    }
    #endif
    }
  }
  #ifdef DOVETAIL
  // The two halves are let into one another at the short ends, as a carpenter joins a drawer.
  float tail = 0.0195 + (vTileP.z - ${f(SEAM_MID)}) * 0.42 - abs(fract(vTileP.x / 0.078 + 0.5) - 0.5) * 0.078;
  float sd = vTileP.z - ${f(SEAM_MID - 0.02)};
  if (abs(vTileP.y) > ${f(TH / 2 - R)}) sd = min(sd, max(vTileP.z - ${f(SEAM_MID + 0.02)}, -tail));
  float white = smoothstep(-ez, ez, sd - 0.0011), green = 1.0 - smoothstep(-ez, ez, sd + 0.0011);
  #else
  float white = smoothstep(-ez, ez, vTileP.z - (${f(SEAM[1])}));
  float green = 1.0 - smoothstep(-ez, ez, vTileP.z - (${f(SEAM[0])}));
  #endif
  float gold = 1.0 - white - green;
  #ifdef SKIN
  tileMetal = max(tileMetal, skin.metal * (1.0 - tileInk)) * white + SEAM_METAL * gold + max(backGilt, backSkinMetal) * 0.8 * green;
  tileCoat *= mix(1.0, skin.coat, 1.0 - tileInk);
  tileBend *= 1.0 - gold;
  tileGlow = mix(1.0, tileGlow, white);
  #else
  tileMetal = tileMetal * white + (SEAM_METAL * gold + backGilt * 0.8 * green);
  #endif
  tileC = tileC * white + uSeam * gold + backC * green;
  tileRough = tileRough * white + 0.27 * gold + mix(backRough, 0.3, backGilt) * green;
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
  /** For cubes (cubeSideGeometry). */
  cube?: boolean;
}

const vp = new THREE.Vector4();
const plain = (c: string): Cut => ({ stuff: 'ivory', c: [c, c, c] });
const colours = (c: readonly string[]) => c.map((x) => new THREE.Color(x));

/** What a look asks of the shader: its switches, the stuffs it is made of and the values that go with them. */
function lookParts(look: CarvedLook) {
  const d: Record<string, string> = { SEAM_METAL: f((look.seamMetal ?? 1) * 0.8), FACE_DIG: '1.0', BACK_DIG: look.raised ? '-1.0' : '1.0', BACK_HAND: '1.0', BACK_LAYER: 'uBackLayer', BODY_ROUGH: '0.34', INK_ROUGH: '0.46', INK_COAT: '0.1', INK_METALS: 'vec4(0.0)' };
  const u: Record<string, THREE.IUniform> = {
    uInk: { value: colours(look.inks) },
    uBody: { value: new THREE.Color(look.body) },
    uBack: { value: new THREE.Color(look.back) },
    uSeam: { value: new THREE.Color(look.seam) },
  };
  const stuffs = new Set<StuffName>();
  if (look.face || look.side || look.backCut || look.frame || look.layers) {
    const face = look.face ?? plain(look.body),
      side = look.side ?? face,
      back = look.backCut ?? { stuff: 'lacquer' as const, c: [look.back, look.back, look.back] as const };
    d.SKIN = '';
    d.BODY_ROUGH = 'skin.rough';
    d.FACE_STUFF = `s_${face.stuff}`;
    d.BACK_STUFF = `s_${back.stuff}`;
    if (side.stuff !== face.stuff || look.frame) d.SIDE_STUFF = `s_${side.stuff}`;
    for (const x of [face, side, back]) stuffs.add(x.stuff);
    u.uFaceC = { value: colours(face.c) };
    u.uSideC = { value: colours(side.c) };
    u.uBackC = { value: colours(back.c) };
  }
  if (look.metal) {
    d.INK_METAL = '';
    d.INK_METALS = 'uInkMetal';
    u.uInkMetal = { value: new THREE.Vector4(...look.metal) };
    d.INK_ROUGH = '0.28';
    d.INK_COAT = '0.3';
  }
  if (look.lay === 'inlay') Object.assign(d, { FACE_DIG: '0.0', INK_ROUGH: '0.3', INK_COAT: '0.8' });
  if (look.lay === 'glaze') Object.assign(d, { GLAZE: '', FACE_DIG: '0.0', INK_ROUGH: '0.14', INK_COAT: '1.0' });
  if (look.lay === 'gem') Object.assign(d, { GEM: '', INK_ROUGH: '0.12', INK_COAT: '1.0' });
  if (look.wire) {
    d.WIRE = '1.3';
    u.uWire = { value: new THREE.Color(look.wire) };
  }
  if (look.frame) {
    const x = FRAMES[look.frame.kind];
    d.FRAME = String(x.id);
    d.FRAME_W = f(x.w);
    u.uFrame = { value: new THREE.Color(look.frame.c) };
    u.uGem = { value: new THREE.Color(look.frame.gem ?? look.frame.c) };
  }
  if (look.layers) {
    d.LAYERS = String(look.layers.length);
    u.uLayer = { value: colours(look.layers) };
  }
  if (look.join === 'dovetail') d.DOVETAIL = '';
  if (look.id && look.id !== 'classic-ivory') d.BACK_HAND = '-1.0';
  if (look.run) Object.assign(d, { BACK_RUN: f(backCells(look.id!)), BACK_LAYER: 'vBackLayer' });
  if (look.backInks) {
    d.BACK_PENS = '';
    // No colour: a plain cut, in the back's own shade.
    u.uBackInk = { value: look.backInks.map((c) => (c ? new THREE.Color(c) : new THREE.Color(-1, 0, 0))) };
    u.uBackMetal = { value: new THREE.Vector4(...(look.backMetal ?? [0, 1, 1, 1])) };
  }
  if ([...stuffs].some(needsNoise) || look.lay === 'glaze') u.uNoise = { value: stuffNoise() };
  return { defines: d, uniforms: u, code: d.SKIN === undefined ? '' : STUFF_HEAD + [...stuffs].map(stuffFunction).join('') };
}

/** The material every carved tile shares. `maps` may be a function: it is then asked for them when first drawn. */
export function carvedMaterial(maps: CarvedMaps | (() => CarvedMaps), tier: QualityTier, look: CarvedLook, { contact = false, lift = 0.5, room = true, cube = false }: CarvedMaterialOptions = {}): THREE.MeshPhysicalMaterial {
  const m = new THREE.MeshPhysicalMaterial({ roughness: 0.34, metalness: 0, clearcoat: tier === 'low' ? 0 : 0.7, clearcoatRoughness: 0.09, envMapIntensity: 0.8 });
  // The white balance every tile shares (setTileLight); the back and the seam keep the room's own light.
  if (room) m.color = TILE_WB;
  const parts = lookParts(look);
  const u = {
    ...parts.uniforms,
    uCut: { value: null as THREE.Texture | null },
    uInkId: { value: null as THREE.Texture | null },
    uFar: { value: null as THREE.Texture | null },
    uBackLayer: { value: 0 },
    uLift: { value: new THREE.Color('#f6f7f8').multiplyScalar(lift * (look.lift ?? 1)) },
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
  // Three.js keeps the material's own defines (STANDARD, PHYSICAL): these are added to them.
  // What is seen through a clear cube is worked out for each side by itself, as if it were a tile's front.
  const clear = look.face?.stuff === 'glass',
    deep = cube && !clear ? CUBE_HALF : TD / 2;
  m.defines = { ...m.defines, ...parts.defines, BLOCK: cube ? v3(CUBE_HALF, CUBE_HALF, deep) : v3(TW / 2, TH / 2, deep), PITCH: f(cube ? 2 * CUBE_HALF : TW * 1.02) };
  if (cube) Object.assign(m.defines, { CUBE: f(deep - TD / 2), CUBE_CLEAR: String(clear) });
  m.onBeforeCompile = (sh) => {
    Object.assign(sh.uniforms, u);
    sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>' + VERT_HEAD).replace('#include <begin_vertex>', '#include <begin_vertex>' + VERT_BODY);
    sh.fragmentShader = sh.fragmentShader
      .replace('#include <common>', '#include <common>' + FRAG_HEAD + parts.code)
      .replace('#include <map_fragment>', FRAG_SURFACE.replace('white_()', `smoothstep(${f(SEAM[0])}, ${f(SEAM[1])}, vTileP.z)`))
      .replace('#include <roughnessmap_fragment>', 'float roughnessFactor = tileRough;')
      .replace('#include <metalnessmap_fragment>', 'float metalnessFactor = tileMetal;')
      .replace('#include <normal_fragment_maps>', `normal = normalize(normal + vTileX * (tileTilt.x + crown.x + tileBend.x) + vTileY * (tileTilt.y + crown.y + tileBend.y)${parts.code ? ' + cross(vTileX, vTileY) * tileBend.z' : ''});`)
      .replace('#include <clearcoat_normal_fragment_maps>', '#ifdef USE_CLEARCOAT\nclearcoatNormal = normalize(nonPerturbedNormal + vTileX * (tileTilt.x * 0.8 + crown.x + tileBend.x) + vTileY * (tileTilt.y * 0.8 + crown.y + tileBend.y));\n#endif')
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
          totalEmissiveRadiance = tileC * uLift * tileGlow * tint * (1.0 + vFace.z) * lit + vGlow * vFace.y * mix(0.2, 0.07, front) * (1.0 - tileInk * lit * 0.8);
        }`,
      );
    // Paint in a cut is duller than the polished block round it.
    sh.fragmentShader = sh.fragmentShader.replace('#include <lights_physical_fragment>', '#include <lights_physical_fragment>\n#ifdef USE_CLEARCOAT\nmaterial.clearcoat *= tileCoat;\n#endif\nmaterial.specularColor *= vTileP.z > 0.0 ? mix(1.0, 0.25, tileInk) : mix(0.5, 1.0, tileMetal);');
    sh.fragmentShader = sh.fragmentShader.replace('#include <lights_fragment_maps>', noLampInTops('tileMetal', BY_COLOUR));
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
  m.customProgramCacheKey = () => `carved21:${contact}`;
  return m;
}

// ------------------------------------------------------------ every tile in one draw

const rowX = new THREE.Vector3(),
  rowUp = new THREE.Vector3(),
  rowAt = new THREE.Vector3();
/**
 * A grain (CarvedTiles.add) told by a tile's place and nothing else, for tiles lying face down: no pattern on a back
 * can then be followed from one place to another. Tiles `pitch` apart in one row are cut side by side from one piece.
 * Below nothing when the tile lies head toward the player, whose side of the table is +z: its picture is turned round.
 */
export function placeGrain(pos: THREE.Vector3, quat: THREE.Quaternion, pitch = TW) {
  rowX.set(1, 0, 0).applyQuaternion(quat);
  const along = rowX.dot(pos);
  rowAt.copy(pos).addScaledVector(rowX, -along);
  const near = (v: number) => Math.round(v * 25);
  const h = Math.sin(near(rowAt.x) * 12.9898 + near(rowAt.y) * 78.233 + near(rowAt.z) * 37.719 + Math.round(rowX.x * 2) * 4.1414 + Math.round(rowX.z * 2) * 9.424) * 43758.5453;
  const v = Math.floor(along / pitch + 64.25) + 0.02 + (h - Math.floor(h)) * 0.96;
  return rowUp.set(0, 1, 0).applyQuaternion(quat).z > 0.5 ? -v : v;
}
/** The grain of a tile whose face is seen: a piece of its own, which it keeps wherever it goes. */
export const ownGrain = (id: number) => 0.02 + (((id + 1) * 0.6180339887) % 1) * 0.96;

type ParametersAfter<F> = F extends (first: never, ...rest: infer R) => unknown ? R : never;
const sideAt = new THREE.Matrix4();

/** Up to `max` carved tiles drawn together. Fill it each frame: begin(), add() per tile, end(). */
export class CarvedTiles {
  readonly mesh: THREE.InstancedMesh<THREE.BufferGeometry, THREE.MeshPhysicalMaterial>;
  private face: THREE.InstancedBufferAttribute;
  private glow: THREE.InstancedBufferAttribute;
  private n = 0;
  private moved = false;
  private changed = false;
  private near?: THREE.BufferAttribute;

  constructor(max: number, material: THREE.MeshPhysicalMaterial, geometry = carvedGeometry()) {
    this.face = new THREE.InstancedBufferAttribute(new Float32Array(max * 4), 4).setUsage(THREE.DynamicDrawUsage);
    this.glow = new THREE.InstancedBufferAttribute(new Float32Array(max * 4), 4).setUsage(THREE.DynamicDrawUsage);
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
   * that much of it on the face. `grain` says where in its stone or wood the tile was cut: the fraction which
   * piece, the whole part how many tiles along it, below nothing with the picture on its back turned round
   * (ownGrain; placeGrain for a tile lying face down).
   */
  add(at: THREE.Matrix4, layer: number, glow?: THREE.Color, strength = 0, lift = 0, faceShare = -1, grain = 0.5) {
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
    this.put(this.glow, i * 4, glow?.r ?? 1);
    this.put(this.glow, i * 4 + 1, glow?.g ?? 1);
    this.put(this.glow, i * 4 + 2, glow?.b ?? 1);
    this.put(this.glow, i * 4 + 3, grain);
  }

  /**
   * How large the nearest tile stands on the screen: `px`, the pixels that the rounding of its edges spans. Strips that
   * are narrower than a pixel show nothing and cost as much as a whole one, so far off there are half as many.
   */
  seen(px: number) {
    const g = this.mesh.geometry, far: THREE.BufferAttribute | undefined = g.userData.far;
    if (!far) return;
    this.near ??= g.index!;
    const cut = px > 14 ? this.near : far;
    if (g.index !== cut) g.setIndex(cut);
  }

  /** A cube, six of a batch made for them (cubeSideGeometry): its middle is where `at` puts it. The rest as in add(). */
  addCube(at: THREE.Matrix4, ...rest: ParametersAfter<CarvedTiles['add']>) {
    for (const side of CUBE_SIDES) this.add(sideAt.multiplyMatrices(at, side), ...rest);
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
 * `tile(kind)` builds one, standing like the table's; null is a tile whose face nobody sees. `cube(kind)` has its
 * face on all six sides. Make them all before the first picture is taken: the maps hold just their faces, and are
 * laid out then.
 */
export class CarvedPieces {
  private faces: { kind: number }[] = [];
  private meshes: THREE.InstancedMesh[] = [];
  private maps: CarvedMaps | null = null;
  /** What tiles are cut from, and what cubes are, once there are any. */
  private blocks: { [k in 'tile' | 'cube']?: { shape: THREE.BufferGeometry; material: THREE.MeshPhysicalMaterial } } = {};

  constructor(
    private look: CarvedLook,
    private opts: { labels?: boolean; anisotropy?: number; seg?: number; lift?: number } = {},
  ) {}

  /** `slot`: how many tiles along its row this one lies, for a picture that runs over several backs. */
  tile(kind: number | null, slot = 0) {
    return this.make('tile', kind ?? 0, slot, [new THREE.Matrix4()]);
  }

  /** Its sides are 2 CUBE_HALF long. */
  cube(kind: number) {
    return this.make('cube', kind, 0, CUBE_SIDES);
  }

  private make(what: 'tile' | 'cube', kind: number, slot: number, places: THREE.Matrix4[]): THREE.InstancedMesh {
    const { labels = false, anisotropy = 8, seg = 5, lift = 0.05 } = this.opts;
    const block = (this.blocks[what] ??= {
      shape: what === 'cube' ? cubeSideGeometry(seg) : carvedGeometry(seg),
      material: carvedMaterial(() => (this.maps ??= new CarvedMaps(labels, anisotropy, this.look.id, this.faces)), 'high', this.look, { lift, room: false, cube: what === 'cube' }),
    });
    let layer = this.faces.findIndex((x) => x.kind === kind);
    if (layer < 0) layer = this.faces.push({ kind }) - 1;
    const g = new THREE.BufferGeometry();
    g.setIndex(block.shape.index);
    for (const key of ['position', 'normal']) g.setAttribute(key, block.shape.getAttribute(key));
    const each = (v: number[]) => new THREE.InstancedBufferAttribute(new Float32Array(places.flatMap(() => v)), 4);
    g.setAttribute('aFace', each([layer, 0, 0, 0]));
    g.setAttribute('aGlow', each([1, 1, 1, slot + (((this.meshes.length + 1) * 0.618) % 1)]));
    const m = new THREE.InstancedMesh(g, block.material, places.length);
    places.forEach((at, i) => m.setMatrixAt(i, at));
    m.castShadow = m.receiveShadow = true;
    m.frustumCulled = false;
    this.meshes.push(m);
    return m;
  }

  /** The graphics card lost everything (a phone takes its memory back while the page is away): lays the maps out for it again. */
  restore() {
    this.maps?.lay();
  }

  dispose() {
    this.maps?.dispose();
    for (const b of Object.values(this.blocks)) {
      b.shape.dispose();
      b.material.dispose();
    }
    for (const m of this.meshes) {
      m.geometry.dispose();
      m.dispose();
    }
  }
}
