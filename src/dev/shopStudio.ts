// The studio where The Atelier's pictures of tables and racks are taken (scripts/shop). It is not part of the game.
//
// The pieces are the game's own, in the game's own materials. A picture is the mean of many frames: from one to the next
// the lamp moves about its softbox, a second light walks over the whole ceiling, the eye moves across the lens and the
// polish of the floor tips a little. That gives soft shadows, shade where little light gets in, a depth of field,
// a dull reflection and clean edges.

import * as THREE from 'three';
import { Reflector } from 'three/examples/jsm/objects/Reflector.js';
import { RACK_CATALOG } from '../cosmetics/racks';
import { loadBack, loadCarved, loadGround } from '../render/carvedFaces';
import { CARVED_LOOKS } from '../render/carvedLooks';
import { CarvedPieces } from '../render/carvedTiles';
import { Pieces, WindDisc } from '../render/pieces';
import { OPP_RACK, Racks, SHELF_NORMAL, shelfHeight } from '../render/racks';
import { TABLE_DRESSES, TableFinish } from '../render/tableDress';
import { buildTableModel } from '../render/tableModel';
import { useSheet } from '../render/tableOrnament';
import { TD, TH, TW } from '../render/tileShape';

type V3 = readonly [number, number, number];

// ------------------------------------------------------------ light that adds up

/** The ceiling's light only colours: its thousand glints are in the room's reflection already, which in turn does not colour. */
function splitLight() {
  const C = THREE.ShaderChunk as Record<string, string>;
  const swap = (chunk: string, a: string, b: string) => {
    if (!C[chunk].includes(a)) throw new Error(`${chunk} has changed: ${a}`);
    C[chunk] = C[chunk].replace(a, b);
  };
  swap('lights_pars_begin', 'uniform bool receiveShadow;', 'uniform bool receiveShadow;\nfloat glints = 1.0;');
  swap('lights_fragment_begin', 'getDirectionalLightInfo( directionalLight, directLight );', 'getDirectionalLightInfo( directionalLight, directLight );\n\t\tglints = UNROLLED_LOOP_INDEX == 1 ? 0.0 : 1.0;');
  swap('lights_physical_pars_fragment', 'clearcoatSpecularDirect += ccIrradiance *', 'clearcoatSpecularDirect += glints * ccIrradiance *');
  swap('lights_physical_pars_fragment', 'reflectedLight.directSpecular += irradiance *', 'reflectedLight.directSpecular += glints * irradiance *');
  swap('lights_fragment_maps', 'iblIrradiance += getIBLIrradiance( geometryNormal );', 'iblIrradiance += getIBLIrradiance( geometryNormal ) * 0.06;');
}

/** Points that fill a square evenly, however many are taken: Halton's, each pair from its own two primes. */
const PRIMES = [2, 3, 5, 7, 11, 13, 17, 19, 23, 29];
function even(i: number, dim: number) {
  const b = PRIMES[dim];
  let f = 1, r = 0;
  for (let n = i + 1; n > 0; n = Math.floor(n / b)) r += (n % b) * (f /= b);
  return (r + dim * 0.37) % 1;
}
const onDisc = (u: number, v: number): [number, number] => [Math.sqrt(u) * Math.cos(v * Math.PI * 2), Math.sqrt(u) * Math.sin(v * Math.PI * 2)];

// ------------------------------------------------------------ the room

/** What polished things mirror: a dark studio with a broad lamp overhead, two tall windows of light and a warm wall behind. */
function studioLight(r: THREE.WebGLRenderer) {
  const s = new THREE.Scene();
  const lit = (c: string, k: number) => new THREE.MeshBasicMaterial({ color: new THREE.Color(c).multiplyScalar(k), side: THREE.DoubleSide });
  const add = (w: number, h: number, c: string, k: number, at: V3) => {
    const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), lit(c, k));
    m.position.set(...at);
    m.lookAt(0, 0, 0);
    s.add(m);
  };
  s.add(new THREE.Mesh(new THREE.BoxGeometry(40, 24, 40), lit('#15110e', 1)));
  add(8, 6, '#fff3e2', 1.6, [2, 12, 1]);
  add(2.2, 12, '#ffe2bd', 3.4, [-15, 4, 7]);
  add(2.2, 12, '#e4ecff', 2.2, [16, 5, -3]);
  add(26, 2, '#ffc98a', 0.7, [0, 2.5, -17]);
  add(14, 2, '#fff0dc', 1.4, [4, 8, 16]);
  // Broad and dim, for the metal: it mirrors all of it, polished wood next to nothing.
  add(16, 6, '#ffd8a6', 0.95, [-10, 8, -11]);
  // A board on the floor behind, for what stands upright.
  add(9, 9, '#ffd9a8', 1.1, [-6, -7, -12]);
  const pm = new THREE.PMREMGenerator(r);
  const t = pm.fromScene(s, 0.012).texture;
  pm.dispose();
  return t;
}

interface Stage {
  /** The colour of the air behind. */
  air: string;
  /** Lights far behind, out of focus. */
  lamps: readonly string[];
  seed: number;
}

/** The far end of the room, long out of focus: air and round lights. Worked out in full depth, as so dark a wall would show its steps. */
function backdrop({ air, lamps, seed }: Stage) {
  const w = 960, h = 528, px = new Float32Array(w * h * 4);
  const wall = new THREE.Color(air);
  for (let y = 0; y < h; y++)
    for (let x = 0; x < w; x++) {
      const d = Math.hypot(x / w - 0.5, ((h - y) / h - 0.1) * 0.55) / 0.75, k = 0.1 + 0.9 * Math.exp(-d * d * 5);
      px.set([wall.r * k, wall.g * k, wall.b * k, 1], (y * w + x) * 4);
    }
  let s = seed;
  const rnd = () => (s = (s * 16807) % 2147483647) / 2147483647;
  for (let i = 0; i < 30; i++) {
    const cx = rnd() * w, cy = h * (1 - 0.02 - rnd() ** 1.4 * 0.42), r = w * (0.011 + rnd() * 0.018), k = 0.05 + rnd() * 0.3;
    const c = new THREE.Color(lamps[i % lamps.length]);
    for (let y = Math.max(0, Math.floor(cy - r - 2)); y < Math.min(h, cy + r + 2); y++)
      for (let x = Math.max(0, Math.floor(cx - r - 2)); x < Math.min(w, cx + r + 2); x++) {
        const d = Math.hypot(x - cx, y - cy) / r, on = Math.min(1, Math.max(0, (1 - d) * r * 0.4 + 0.5)) * (0.7 + 0.3 * Math.min(1, d) ** 4) * k, o = (y * w + x) * 4;
        px[o] += c.r * on;
        px[o + 1] += c.g * on;
        px[o + 2] += c.b * on;
      }
  }
  const t = new THREE.DataTexture(px, w, h, THREE.RGBAFormat, THREE.FloatType);
  t.minFilter = t.magFilter = THREE.LinearFilter;
  t.needsUpdate = true;
  return t;
}

// ------------------------------------------------------------ the camera

export interface Shot {
  eye: V3;
  at: V3;
  fov: number;
  /** What is sharp; where the lens looks, when nothing is said. */
  focus?: V3;
  /** How wide the lens is open. */
  lens: number;
  /** Where the lamp hangs, how bright it is and how wide its softbox is. */
  key?: V3;
  keyLight?: number;
  soft?: number;
  /** How bright the ceiling is. */
  sky?: number;
  exposure?: number;
  /** Half the width of what throws shadows, round `at`. */
  reach: number;
}

const FLAT_VERT = 'varying vec2 v; void main() { v = uv; gl_Position = vec4(position.xy, 0.0, 1.0); }';

class Studio {
  readonly r: THREE.WebGLRenderer;
  private env: THREE.Texture;
  private frame: THREE.WebGLRenderTarget | null = null;
  private sums: THREE.WebGLRenderTarget[] = [];
  private flat = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1);
  private quad = new THREE.Mesh(new THREE.PlaneGeometry(2, 2));
  private more = new THREE.ShaderMaterial({
    uniforms: { a: { value: null }, b: { value: null } },
    vertexShader: FLAT_VERT,
    fragmentShader: 'varying vec2 v; uniform sampler2D a, b; void main() { gl_FragColor = vec4(texture2D(a, v).rgb + min(texture2D(b, v).rgb, vec3(24.0)), 1.0); }',
    depthTest: false,
  });
  private print = new THREE.ShaderMaterial({
    uniforms: { sum: { value: null }, k: { value: 1 }, one: { value: new THREE.Vector2() }, toneMappingExposure: { value: 1 } },
    vertexShader: FLAT_VERT,
    fragmentShader: /* glsl */ `varying vec2 v; uniform sampler2D sum; uniform float k; uniform vec2 one;
#include <tonemapping_pars_fragment>
void main() {
  vec3 c = texture2D(sum, v).rgb * k;
  // What is brighter than white spills a little round itself, as in any lens.
  vec3 spill = vec3(0.0);
  for (int i = 0; i < 48; i++) {
    float a = float(i) * 2.39996, r = sqrt((float(i) + 0.5) / 48.0);
    spill += max(texture2D(sum, v + vec2(cos(a) * one.x / one.y, sin(a)) * r * r * 0.05).rgb * k - 1.0, 0.0) * (1.0 - r * 0.8);
  }
  c += min(spill / 48.0, vec3(1.0)) * 0.5;
  vec2 q = v - 0.5;
  c *= 1.0 - 0.75 * smoothstep(0.25, 0.95, dot(q, q) * 1.9);
  gl_FragColor = linearToOutputTexel(vec4(NeutralToneMapping(c), 1.0));
  // A grain finer than a step of the picture, so that the dark runs evenly.
  gl_FragColor.rgb += (fract(52.9829189 * fract(dot(gl_FragCoord.xy, vec2(0.06711056, 0.00583715)))) - 0.5) / 255.0;
}`,
    depthTest: false,
    toneMapped: false,
  });

  constructor() {
    splitLight();
    const r = (this.r = new THREE.WebGLRenderer({ antialias: false, preserveDrawingBuffer: true, powerPreference: 'high-performance' }));
    r.shadowMap.enabled = true;
    r.shadowMap.type = THREE.PCFShadowMap;
    r.toneMapping = THREE.NoToneMapping;
    r.setPixelRatio(1);
    document.body.append(r.domElement);
    this.env = studioLight(r);
  }

  private size(w: number, h: number) {
    if (this.frame?.width === w && this.frame.height === h) return;
    this.frame?.dispose();
    this.sums.forEach((t) => t.dispose());
    this.r.setSize(w, h, false);
    const target = (type: THREE.TextureDataType, depthBuffer: boolean) => new THREE.WebGLRenderTarget(w, h, { type, depthBuffer, minFilter: THREE.NearestFilter, magFilter: THREE.NearestFilter });
    this.frame = target(THREE.HalfFloatType, true);
    this.sums = [target(THREE.FloatType, false), target(THREE.FloatType, false)];
  }

  private pass(m: THREE.ShaderMaterial, to: THREE.WebGLRenderTarget | null) {
    this.quad.material = m;
    this.r.setRenderTarget(to);
    this.r.render(this.quad, this.flat);
  }

  /** Takes the picture of a scene, `w` by `h`: the mean of `n` frames, each `over` times as large. */
  async take(scene: THREE.Scene, shot: Shot, stage: Stage, w: number, h: number, n: number, over: number, floor?: THREE.Object3D) {
    const W = w * over, H = h * over;
    this.size(W, H);
    scene.background = backdrop(stage);
    scene.environment = this.env;
    const at = new THREE.Vector3(...shot.at), eye = new THREE.Vector3(...shot.eye);
    const lamp = (size: number) => {
      const l = new THREE.DirectionalLight();
      l.castShadow = true;
      l.shadow.mapSize.set(size, size);
      l.shadow.bias = -0.0006;
      l.shadow.normalBias = 0.012;
      Object.assign(l.shadow.camera, { left: -shot.reach, right: shot.reach, top: shot.reach, bottom: -shot.reach, near: 1, far: 60 });
      l.target.position.copy(at);
      scene.add(l, l.target);
      return l;
    };
    // The order counts: splitLight() knows the ceiling by its place.
    const key = lamp(2048), sky = lamp(1024);
    const bounce = new THREE.HemisphereLight('#000000', stage.air, 0.35);
    scene.add(bounce);
    const cam = new THREE.PerspectiveCamera(shot.fov, w / h, 0.1, 200);
    const keyDir = new THREE.Vector3(...(shot.key ?? [-0.62, 0.68, 0.38])).normalize();
    const kx = new THREE.Vector3(0, 1, 0).cross(keyDir).normalize(), ky = keyDir.clone().cross(kx);
    cam.position.copy(eye);
    cam.lookAt(at);
    cam.updateMatrixWorld();
    const axis = (i: number) => new THREE.Vector3().setFromMatrixColumn(cam.matrixWorld, i);
    const right = axis(0), up = axis(1), look = axis(2).negate();
    const deep = new THREE.Vector3(...(shot.focus ?? shot.at)).sub(eye).dot(look);
    this.r.setClearColor(0, 1);
    this.r.setRenderTarget(this.sums[0]);
    this.r.clear();
    for (let i = 0; i < n; i++) {
      // The lamp, somewhere on its softbox.
      const [a, b] = onDisc(even(i, 0), even(i, 1)).map((k) => k * (shot.soft ?? 0.16));
      key.position.copy(at).addScaledVector(keyDir.clone().addScaledVector(kx, a).addScaledVector(ky, b).normalize(), 30);
      key.color.set('#fff2e0');
      key.intensity = shot.keyLight ?? 2.3;
      // Somewhere on the ceiling, brighter overhead and toward the lamp than along the walls.
      const z = even(i, 2), t = even(i, 3) * Math.PI * 2, s = Math.sqrt(1 - z * z);
      const d = new THREE.Vector3(Math.cos(t) * s, Math.max(z, 0.04), Math.sin(t) * s);
      sky.position.copy(at).addScaledVector(d, 30);
      sky.color.set('#fdf4ea');
      sky.intensity = (shot.sky ?? 0.34) * Math.PI * 2 * (0.35 + 0.75 * z + 0.5 * Math.max(0, d.dot(keyDir)) ** 2);
      // The eye, somewhere on the lens, always turned so that the plane of focus stays put; and somewhere in a pixel.
      const [lx, ly] = onDisc(even(i, 4), even(i, 5)).map((k) => k * shot.lens);
      cam.position.copy(eye).addScaledVector(right, lx).addScaledVector(up, ly);
      cam.updateProjectionMatrix();
      const P = cam.projectionMatrix.elements;
      P[8] += (-lx * P[0]) / deep + (even(i, 6) + even(i, 7) - 1) * (1.5 / W);
      P[9] += (-ly * P[5]) / deep + (even(i, 8) + even(i, 9) - 1) * (1.5 / H);
      cam.projectionMatrixInverse.copy(cam.projectionMatrix).invert();
      cam.updateMatrixWorld();
      floor?.rotation.set(-Math.PI / 2 + (even(i, 7) - 0.5) * 0.05, (even(i, 9) - 0.5) * 0.05, 0);
      this.r.setRenderTarget(this.frame);
      this.r.render(scene, cam);
      this.more.uniforms.a.value = this.sums[i % 2].texture;
      this.more.uniforms.b.value = this.frame!.texture;
      this.pass(this.more, this.sums[(i + 1) % 2]);
      if (i % 8 === 7) await new Promise((ok) => setTimeout(ok, 0));
    }
    const p = this.print.uniforms;
    p.sum.value = this.sums[n % 2].texture;
    p.k.value = (shot.exposure ?? 1) / n;
    p.one.value.set(H, W);
    this.pass(this.print, null);
    scene.remove(key, key.target, sky, sky.target, bounce);
    (scene.background as THREE.Texture).dispose();
    key.shadow.map?.dispose();
    sky.shadow.map?.dispose();
    const c = document.createElement('canvas');
    c.width = w;
    c.height = h;
    const g = c.getContext('2d')!;
    g.imageSmoothingQuality = 'high';
    g.drawImage(this.r.domElement, 0, 0, w, h);
    return c.toDataURL('image/webp', 0.86);
  }
}

let studio: Studio | null = null;
const theStudio = () => (studio ??= new Studio());

// ------------------------------------------------------------ what is shown

const UP = new THREE.Vector3(0, 1, 0);
const turned = (x: number, y: number, z: number) => new THREE.Quaternion().setFromEuler(new THREE.Euler(x, y, z, 'YXZ'));
/** Lying face down or face up, its top away from whoever sits at `side` (quarter turns from the near side to the right). */
const lying = (up: boolean, side: number) => turned(up ? -Math.PI / 2 : Math.PI / 2, (side * Math.PI) / 2, up ? 0 : Math.PI);
const seated = (side: number, x: number, y: number, z: number) => new THREE.Vector3(x, y, z).applyAxisAngle(UP, (side * Math.PI) / 2);

/** Tiles of the set in a scene of their own. */
class Tiles {
  private pieces: CarvedPieces;

  constructor(
    private to: THREE.Object3D,
    set: string,
  ) {
    this.pieces = new CarvedPieces(CARVED_LOOKS[set], { anisotropy: 16, seg: 5, lift: 0.05 });
  }

  put(kind: number | null, at: THREE.Vector3, q: THREE.Quaternion, scale = 1, slot = 0) {
    const m = this.pieces.tile(kind, slot);
    m.position.copy(at);
    m.quaternion.copy(q);
    m.scale.setScalar(scale);
    this.to.add(m);
  }
}

async function loaded(set: string) {
  await loadCarved(60_000);
  await Promise.all([loadBack(set, 60_000), loadGround(set)]);
}

/** The gleam of a dark polished floor, `how` much of it straight down. It fades between two distances (z) from what stands on it. */
function polished(size: number, y: number, how: number, [from, to]: readonly [number, number]) {
  const m = new Reflector(new THREE.PlaneGeometry(size, size), {
    textureWidth: 1024,
    textureHeight: 1024,
    clipBias: 0.001,
    shader: {
      name: 'polish',
      uniforms: { color: { value: null }, tDiffuse: { value: null }, textureMatrix: { value: null }, how: { value: how }, fade: { value: new THREE.Vector2(from, to) } },
      vertexShader: 'uniform mat4 textureMatrix; varying vec4 vUv; varying vec3 vE; varying vec3 vN; varying float vZ; void main() { vUv = textureMatrix * vec4(position, 1.0); vZ = (modelMatrix * vec4(position, 1.0)).z; vec4 p = modelViewMatrix * vec4(position, 1.0); vE = -p.xyz; vN = normalMatrix * normal; gl_Position = projectionMatrix * p; }',
      fragmentShader: 'uniform sampler2D tDiffuse; uniform float how; uniform vec2 fade; varying vec4 vUv; varying vec3 vE; varying vec3 vN; varying float vZ; void main() { float f = (how + (1.0 - how) * pow(1.0 - abs(dot(normalize(vE), normalize(vN))), 5.0)) * (1.0 - smoothstep(fade.x, fade.y, vZ)); gl_FragColor = vec4(texture2DProj(tDiffuse, vUv).rgb * f, 1.0); }',
    },
  });
  m.position.y = y;
  m.rotation.x = -Math.PI / 2;
  Object.assign(m.material as THREE.ShaderMaterial, { transparent: true, blending: THREE.AdditiveBlending, depthWrite: false });
  return m;
}

/** What each side has thrown away (engine/tiles.ts numbers the kinds). */
const RIVER: number[][] = [
  [27, 8, 18, 29, 14, 3, 32, 25, 11],
  [30, 0, 20, 9, 26, 5, 28, 16],
  [31, 17, 6, 19, 24, 10, 2],
  [33, 7, 21, 13, 1, 22, 15, 4],
];
/** Where each side's wall begins by now: whole on the far sides, half drawn on the right, all but gone in front. */
const DRAWN = [13, 6, 0, 0];

async function tableScene(id: string) {
  const s = new THREE.Scene();
  const metal = () => new THREE.MeshStandardMaterial({ metalness: 1, roughness: 0.2, envMapIntensity: 1.35 });
  const wood = new THREE.MeshPhysicalMaterial({ roughness: 0.34, metalness: 0, clearcoat: 0.65, clearcoatRoughness: 0.09 }), trim = metal(), brass = metal();
  for (const m of [wood, trim, brass]) m.vertexColors = true;
  s.add(buildTableModel(wood, trim, brass));
  const cloth = new THREE.MeshPhysicalMaterial({ roughness: 0.92, sheen: 0.35, sheenRoughness: 0.7, envMapIntensity: 0.4 });
  const pieces = new Pieces('high', 16);
  const finish = new TableFinish({ cloth, wood, trim, brass }, 4.4, false, 16, (t) => pieces.wear(t));
  const felt = new THREE.Mesh(new THREE.BoxGeometry(8.8, 0.04, 8.8), cloth);
  felt.receiveShadow = true;
  s.add(felt);
  const disc = new WindDisc(pieces);
  disc.group.position.y = 0.02;
  disc.group.traverse((o) => (o.castShadow = true));
  disc.show({ winds: [0, 1, 2, 3], round: 0, dealer: 0, turn: 0 });
  s.add(disc.group);
  const racks = new Racks('high', false, 16);
  racks.setTable(id);
  await Promise.all([finish.wear(id), pieces.ready, loaded('classic-ivory'), useSheet('tables', id, 16).catch(() => undefined)]);
  await new Promise((ok) => setTimeout(ok, 300));

  // Laid for a game that is well under way.
  const tiles = new Tiles(s, 'classic-ivory');
  const step = TW + 0.006;
  RIVER.forEach((kinds, side) =>
    kinds.forEach((k, i) => {
      const row = Math.floor(i / 6);
      tiles.put(k, seated(side, ((i % 6) - 2.5) * step, 0.02 + TD / 2, 1.0 + row * (TH + 0.012)), lying(true, side));
    }),
  );
  DRAWN.forEach((from, side) => {
    for (let i = from; i < 17; i++) for (let up = 0; up < 2; up++) tiles.put(null, seated(side, (8 - i) * step - 0.16, 0.02 + TD * (up + 0.5), 2.86), lying(false, side), 1, i);
  });
  // The far seats' racks with their hands; the near ones would hide the cloth.
  for (const side of [2, 3]) {
    s.add(racks.group.children.find((g) => Math.abs(g.rotation.y - (side * Math.PI) / 2) < 1e-6)!);
    for (let i = 0; i < 13; i++) tiles.put(null, seated(side, (6 - i) * step, OPP_RACK.stepY + TH / 2 + 0.004, OPP_RACK.handZ), turned(0, (side * Math.PI) / 2, 0), 1, i);
  }
  return s;
}

const CANDLE = '#ffb45e',
  LAMP = '#ffdcae',
  PALE = '#fff3e0';
/** Where each table stands: a room in the colour of its cloth, or a night in its own city. */
const STAGES: Record<string, { air: string; lamps: readonly string[] }> = {
  'classic-green': { air: '#12382a', lamps: [LAMP, CANDLE, PALE] },
  'black-marble': { air: '#26282e', lamps: [PALE, '#cfdcf2', LAMP] },
  'jade-palace': { air: '#0f3f3b', lamps: [CANDLE, LAMP, '#ffd27a'] },
  'tokyo-night': { air: '#172350', lamps: ['#cfe0ff', '#ff9ecb', LAMP, '#8fc4ff'] },
  'dubai-gold': { air: '#4f3512', lamps: [LAMP, '#ffcf70', PALE] },
  manhattan: { air: '#3d2414', lamps: [LAMP, PALE, '#ffc27a'] },
  ocean: { air: '#0d3c50', lamps: ['#c9f2ff', PALE, '#8fe0ea'] },
  'art-deco': { air: '#1c3a2c', lamps: ['#ffd27a', PALE, LAMP] },
  'midnight-club': { air: '#33154c', lamps: ['#e3c4ff', '#ff9ad8', PALE] },
  'saigon-lacquer': { air: '#4a130c', lamps: [CANDLE, '#ff7a4a', LAMP] },
  'calcutta-club': { air: '#451222', lamps: [CANDLE, LAMP, '#ffd27a'] },
  'marina-teal': { air: '#0e4450', lamps: ['#c9f2ff', LAMP, PALE] },
  'season-hongkong': { air: '#0f403e', lamps: ['#ff8fae', '#7fe8dc', LAMP] },
  'season-tokyo': { air: '#1f2450', lamps: ['#ff9a5e', '#ffc4d8', '#a9c4ff'] },
  'season-dubai': { air: '#54281a', lamps: [LAMP, '#ffb48a', PALE] },
  'season-taipei': { air: '#4c120c', lamps: ['#ff8a5a', LAMP, CANDLE] },
  'season-singapore': { air: '#0f3d1e', lamps: ['#e3a8ff', '#b8ffcf', PALE] },
  'season-hanoi': { air: '#25301c', lamps: ['#ffa9c0', LAMP, '#ffd9e2'] },
  'rack-table': { air: '#12382a', lamps: [LAMP, CANDLE, PALE] },
  'rack-walnut': { air: '#43260f', lamps: [LAMP, CANDLE, PALE] },
  'rack-rosewood': { air: '#421412', lamps: [CANDLE, LAMP, '#ffb0a0'] },
  'rack-trunk': { air: '#26351c', lamps: [LAMP, PALE, CANDLE] },
  'rack-lacquer': { air: '#3c0f0c', lamps: ['#ffd27a', CANDLE, LAMP] },
  'rack-pearl': { air: '#1d2550', lamps: ['#dfe6ff', '#ffc4ea', '#b8f0e8'] },
  'rack-jade': { air: '#0f3b2c', lamps: ['#ffd27a', '#bff0cf', LAMP] },
  'rack-gilt': { air: '#4a1020', lamps: ['#ffd27a', LAMP, '#ff9aa8'] },
};
const stage = (id: string): Stage => ({ ...(STAGES[id] ?? STAGES['classic-green']), seed: 7 + [...id].reduce((n, c) => (n * 31 + c.charCodeAt(0)) % 9973, 1) });

export interface Options {
  w?: number;
  h?: number;
  frames?: number;
  over?: number;
  shot?: Partial<Shot>;
}
const take = (s: THREE.Scene, shot: Shot, stage: Stage, o: Options, floor?: THREE.Object3D) => theStudio().take(s, { ...shot, ...o.shot }, stage, o.w ?? 1280, o.h ?? 704, o.frames ?? 64, o.over ?? 1, floor);

async function table(id: string, o: Options = {}) {
  theStudio();
  const s = await tableScene(id);
  return take(s, { eye: [8.4, 6.2, 11.0], at: [0.95, -0.35, 1.25], fov: 26, focus: [2.2, 0, 2.6], lens: 0.035, sky: 0.8, keyLight: 3.2, exposure: 1.25, reach: 7.5 }, stage(id), o);
}

async function rack(id: string, o: Options = {}) {
  theStudio();
  const s = new THREE.Scene();
  const racks = new Racks('high', false, 16);
  racks.setTable('classic-green');
  racks.setStyle(id);
  const own = id !== 'rack-table';
  await useSheet(own ? 'racks' : 'tables', own ? id : 'classic-green', 16).catch(() => undefined);
  await loaded('classic-ivory');
  await new Promise((ok) => setTimeout(ok, 300));
  // The rack of the seat across: its carved front looks at the reader. It stands on the floor, its middle on the middle.
  const g = new THREE.Group();
  g.add(racks.group.children[2]);
  g.position.z = (OPP_RACK.z0 + OPP_RACK.z1) / 2;
  s.add(g);
  const tiles = new Tiles(g, 'classic-ivory');
  const step = TW + 0.006, seat = 2;
  for (let i = 0; i < 13; i++) tiles.put(null, seated(seat, (6 - i) * step, OPP_RACK.stepY + TH / 2 + 0.004, OPP_RACK.handZ), turned(0, Math.PI, 0), 1, i);
  // Two called sets on the shelf.
  const lay = Racks.shelfQuat(seat, false);
  [
    [31, 31, 31],
    [18, 19, 20],
  ].forEach((set, j) =>
    set.forEach((k, i) => {
      const z = OPP_RACK.shelfZ + TH / 2 + 0.03;
      const p = new THREE.Vector3(2.45 - j * 1.12 - i * step, shelfHeight(z), z).addScaledVector(SHELF_NORMAL, TD / 2 + 0.002);
      tiles.put(k, seated(seat, p.x, p.y, p.z), lay);
    }),
  );
  const { air } = stage(id);
  const ground = new THREE.Mesh(new THREE.PlaneGeometry(60, 60), new THREE.MeshPhysicalMaterial({ color: new THREE.Color(air).multiplyScalar(0.55), roughness: 0.55, envMapIntensity: 0.15 }));
  s.fog = new THREE.Fog(new THREE.Color(air).multiplyScalar(0.5), 7, 20);
  ground.rotation.x = -Math.PI / 2;
  ground.receiveShadow = true;
  const shine = polished(60, 0.001, 0.06, [0.7, 1.15]);
  s.add(ground, shine);
  return take(s, { eye: [-4.55, 2.15, 4.2], at: [-1.22, 0.5, -0.05], fov: 24, focus: [-2.0, 0.35, 0.2], lens: 0.045, key: [-0.35, 0.75, 0.55], sky: 0.7, keyLight: 3.2, exposure: 1.2, reach: 4.6 }, stage(id), o, shine);
}

Object.assign(window, { shop: { take: (what: 'tables' | 'racks', id: string, o?: Options) => (what === 'tables' ? table : rack)(id, o), tables: Object.keys(TABLE_DRESSES), racks: RACK_CATALOG.map((r) => r.id) } });
