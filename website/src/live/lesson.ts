// The first hand, live in the page: three taps, and somebody who has never seen a mahjong tile has made a hand.
// Two tiles lie on the felt with a place beside them; three stand before you. You tap the one that belongs: three alike,
// three in a row, a pair. Then the whole hand stands up, four sets and a pair, in gold light.
// The page lays its own buttons over the three tiles (parts/20-live.js), so they work for fingers, keys and screen readers alike.
import * as THREE from 'three';
import { loadCarved } from '../../../src/render/carvedFaces';
import { CARVED_LOOKS } from '../../../src/render/carvedLooks';
import { CarvedPieces } from '../../../src/render/carvedTiles';
import { clothMaterial } from '../../../src/render/tableCloth';
import { TABLE_DRESSES } from '../../../src/render/tableDress';
import { useSheet } from '../../../src/render/tableOrnament';
import { TD, TH, TW } from '../../../src/render/tileShape';
import { Pace, onRestored, studio } from './studio';

/** Kinds: characters 0-8, dots 9-17, bamboo 18-26, winds 27-30, dragons 31-33. */
export const STEPS = [
  { have: [31, 31], want: 31, offer: [13, 31, 20] }, // three red dragons
  { have: [21, 22], want: 23, offer: [23, 32, 5] }, // 4 5 6 of bamboo
  { have: [18], want: 18, offer: [9, 27, 18] }, // two peacocks
] as const;
/** Two more sets that come by themselves, so the hand is whole. */
export const MORE = [
  [9, 10, 11],
  [27, 27, 27],
];

export interface Lesson {
  /** The visitor taps the nth tile from the left. Resolves true when it was the one. */
  choose(n: number): boolean;
  restart(): void;
  play(on: boolean): void;
  resize(): void;
  /** Where the three tiles stand, in the canvas's own pixels: the page lays its buttons there. */
  spots(): { x: number; y: number; w: number; h: number }[];
  /** For tests and stills: runs `s` seconds at once. */
  run(s: number): void;
}
export interface LessonOptions {
  /** Where in the picture the tiles stand: the middle of them, 0 top to 1 bottom (the page keeps room for its words). */
  mid?(): number;
  /** The same from side to side: 0 left, 1 right. */
  side?(): number;
  /** How much of the canvas lies below the screen, in CSS pixels: where a phone's browser bars fold away, the picture goes on. */
  below?(): number;
  still?: boolean;
  calm?: boolean;
  /** A new step's tiles stand ready. */
  onStep?(i: number): void;
  onPlace?(i: number): void;
  onWrong?(n: number): void;
  onWin?(): void;
}

interface Pose {
  p: THREE.Vector3;
  q: THREE.Quaternion;
  s: number;
}
interface Leg {
  from: Pose | null;
  to: Pose;
  t0: number;
  dur: number;
  arc: number;
  after?: () => void;
}
interface Tile {
  kind: number;
  mesh: THREE.InstancedMesh;
  at: Pose;
  legs: Leg[];
  glow: number;
  glowTo: number;
  shake: number;
}

const V = (x: number, y: number, z: number) => new THREE.Vector3(x, y, z);
const Q = (x: number, y = 0, z = 0) => new THREE.Quaternion().setFromEuler(new THREE.Euler(x, y, z, 'YXZ'));
const ease = (k: number) => (k < 0.5 ? 4 * k * k * k : 1 - Math.pow(-2 * k + 2, 3) / 2);

/** Lying on the felt with its face up; standing before you, leaning back a little. */
const LIE = Q(-Math.PI / 2),
  LEAN = 0.42,
  STAND = Q(-LEAN);
const PITCH = TW + 0.034;
const flat = (x: number, z: number): Pose => ({ p: V(x, TD / 2, z), q: LIE.clone(), s: 1 });
const stand = (x: number, z: number, s = 1): Pose => ({ p: V(x, ((TH / 2) * Math.cos(LEAN) + (TD / 2) * Math.sin(LEAN)) * s, z), q: STAND.clone(), s });
const SET_Z = -0.36,
  HAND_Z = 0.5;
const FOV = 30;
/** How wide the picture is on the table: three tiles while learning, six at the win. */
const NEAR = 1.36,
  WHOLE = 2.18;

/** The table: Classic Green, the cloth the game begins with. The set is laid in the ring at its middle. */
const TABLE = 'classic-green';
/** Soft light lying on the cloth round the tile that belongs. */
function halo() {
  const c = document.createElement('canvas');
  c.width = c.height = 128;
  const g = c.getContext('2d')!;
  const r = g.createRadialGradient(64, 64, 0, 64, 64, 64);
  for (let i = 0; i <= 12; i++) r.addColorStop(i / 12, `rgba(255,214,130,${(Math.pow(1 - i / 12, 1.7) * 0.9).toFixed(4)})`);
  g.fillStyle = r;
  g.fillRect(0, 0, 128, 128);
  const t = new THREE.CanvasTexture(c);
  t.colorSpace = THREE.SRGBColorSpace;
  return t;
}
/** The empty place: a rounded gold line with light inside it. */
function place() {
  const c = document.createElement('canvas');
  c.width = 192;
  c.height = 240;
  const g = c.getContext('2d')!;
  const box = (m: number, r: number) => {
    g.beginPath();
    g.roundRect(m, m, 192 - 2 * m, 240 - 2 * m, r);
  };
  g.shadowColor = '#ffd98a';
  g.shadowBlur = 22;
  g.strokeStyle = '#ffdf9c';
  g.lineWidth = 5;
  box(26, 22);
  g.stroke();
  g.shadowBlur = 0;
  g.fillStyle = 'rgba(255,214,130,.14)';
  box(26, 22);
  g.fill();
  const t = new THREE.CanvasTexture(c);
  t.colorSpace = THREE.SRGBColorSpace;
  return t;
}
function mote() {
  const c = document.createElement('canvas');
  c.width = c.height = 64;
  const g = c.getContext('2d')!;
  const r = g.createRadialGradient(32, 32, 0, 32, 32, 32);
  r.addColorStop(0, 'rgba(255,255,255,1)');
  r.addColorStop(0.18, 'rgba(255,240,205,.9)');
  r.addColorStop(0.5, 'rgba(255,205,120,.22)');
  r.addColorStop(1, 'rgba(255,190,90,0)');
  g.fillStyle = r;
  g.fillRect(0, 0, 64, 64);
  return new THREE.CanvasTexture(c);
}

export async function lesson(canvas: HTMLCanvasElement, o: LessonOptions = {}): Promise<Lesson> {
  if (!(await loadCarved(30000))) throw new Error('the tiles did not come');
  const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, alpha: false, powerPreference: 'high-performance', preserveDrawingBuffer: !!o.still });
  renderer.outputColorSpace = THREE.SRGBColorSpace;
  renderer.toneMapping = THREE.NeutralToneMapping;
  renderer.toneMappingExposure = 1;
  renderer.shadowMap.enabled = true;
  renderer.shadowMap.type = THREE.PCFSoftShadowMap;
  const scene = new THREE.Scene();
  scene.background = new THREE.Color('#04140f');
  scene.fog = new THREE.Fog('#04140f', 5.5, 12);
  scene.environment = studio(renderer);
  scene.environmentIntensity = 0.55;
  const cam = new THREE.PerspectiveCamera(FOV, 1, 0.1, 30);
  const anisotropy = Math.min(8, renderer.capabilities.getMaxAnisotropy());

  const clothMat = new THREE.MeshStandardMaterial({ roughness: 1, envMapIntensity: 0.4 });
  const cloth = clothMaterial(clothMat, 4.6);
  cloth.wear(TABLE_DRESSES[TABLE].cloth);
  void useSheet('tables', TABLE, anisotropy).then(
    (sheet) => {
      cloth.wear(TABLE_DRESSES[TABLE].cloth, sheet);
      if (!playing) draw();
    },
    () => {},
  );
  const felt = new THREE.Mesh(new THREE.PlaneGeometry(9.2, 9.2).rotateX(-Math.PI / 2), clothMat);
  felt.receiveShadow = true;
  scene.add(felt);
  const haloMat = new THREE.MeshBasicMaterial({ map: halo(), transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, toneMapped: false, opacity: 0 });
  const around = new THREE.Mesh(new THREE.PlaneGeometry(0.92, 0.92), haloMat);
  around.rotation.x = -Math.PI / 2;
  around.position.y = 0.003;
  scene.add(around);
  const gapMat = new THREE.MeshBasicMaterial({ map: place(), transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, toneMapped: false });
  const gap = new THREE.Mesh(new THREE.PlaneGeometry((TW * 192) / 140, (TH * 240) / 188), gapMat);
  gap.rotation.x = -Math.PI / 2;
  gap.position.y = 0.004;
  scene.add(gap);

  const key = new THREE.SpotLight('#fff8ee', 34, 14, 0.62, 1, 2);
  key.position.set(-1.5, 3.9, 1.5);
  key.target.position.set(0.02, 0, 0);
  key.castShadow = true;
  key.shadow.mapSize.set(1024, 1024);
  key.shadow.radius = 5;
  key.shadow.bias = -0.0004;
  key.shadow.normalBias = 0.006;
  key.shadow.camera.near = 1;
  key.shadow.camera.far = 8;
  const fill = new THREE.DirectionalLight('#ffffff', 0.8);
  fill.position.set(1.4, 1.6, 2.6);
  /** The gold light that runs along a finished set. */
  const sweep = new THREE.PointLight('#ffe9c4', 0, 2.2, 1.6);
  scene.add(key, key.target, fill, sweep);

  // ---- the tiles: all cut from one block of maps, made before the first picture
  const pieces = new CarvedPieces(CARVED_LOOKS['classic-ivory'], { labels: true, anisotropy, seg: 5 });
  const box: Tile[] = [];
  const away = (): Pose => ({ p: V(0, -1, 0), q: STAND.clone(), s: 0.001 });
  const need = [...STEPS.flatMap((s) => [...s.have, ...s.offer]), ...MORE.flat()];
  for (const kind of need) {
    const mesh = pieces.tile(kind);
    mesh.visible = false;
    scene.add(mesh);
    box.push({ kind, mesh, at: away(), legs: [], glow: 0, glowTo: 0, shake: 0 });
  }
  let used = new Set<Tile>();
  const take = (kind: number) => {
    const t = box.find((x) => x.kind === kind && !used.has(x));
    if (!t) throw new Error(`no tile of kind ${kind}`);
    used.add(t);
    return t;
  };

  // ---- gold dust for the win
  const DUST = 260;
  const dust = new THREE.Points(
    new THREE.BufferGeometry(),
    new THREE.PointsMaterial({ map: mote(), size: 0.12, vertexColors: true, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, color: '#ffd68a', toneMapped: false, opacity: 0 }),
  );
  const at = new Float32Array(DUST * 3).fill(-9),
    vel = new Float32Array(DUST * 3),
    life = new Float32Array(DUST);
  dust.geometry.setAttribute('position', new THREE.BufferAttribute(at, 3));
  // some grains bright, most of them faint
  const shade = new Float32Array(DUST * 3);
  for (let i = 0; i < DUST; i++) shade.fill(0.18 + Math.pow(((i * 0.618) % 1), 3) * 0.9, i * 3, i * 3 + 3);
  dust.geometry.setAttribute('color', new THREE.BufferAttribute(shade, 3));
  dust.frustumCulled = false;
  scene.add(dust);
  let dusting = false;
  const puff = () => {
    dusting = true;
    for (let i = 0; i < DUST; i++) {
      at[i * 3] = (Math.random() - 0.5) * 2.1;
      at[i * 3 + 1] = 0.05 + Math.random() * 0.4;
      at[i * 3 + 2] = -0.75 + Math.random() * 1.3;
      vel[i * 3] = (Math.random() - 0.5) * 0.34;
      vel[i * 3 + 1] = 0.35 + Math.random() * 0.85;
      vel[i * 3 + 2] = (Math.random() - 0.5) * 0.3;
      life[i] = -Math.random() * 1.3;
    }
  };

  // ---- time and movement
  let now = 0;
  const later: { t: number; go: () => void }[] = [];
  const wait = (s: number, go: () => void) => void later.push({ t: now + s, go });
  const go = (t: Tile, to: Pose, dur: number, delay = 0, arc = 0, after?: () => void) => t.legs.push({ from: null, to, t0: now + delay, dur, arc, after });
  const put = (t: Tile, p: Pose) => {
    t.legs = [];
    t.at = { p: p.p.clone(), q: p.q.clone(), s: p.s };
  };
  const step3 = V(0, 0, 0),
    m4 = new THREE.Matrix4(),
    qq = new THREE.Quaternion(),
    sc = V(1, 1, 1);
  /** The camera: where it is, and where it is going. */
  const beside = () => (o.side?.() ?? 0.5) !== 0.5;
  const view = { fit: NEAR, fitTo: NEAR, midZ: 0, midZTo: 0, up: 0.9, upTo: 0.9 };
  let W = 1,
    H = 1,
    below = 0;
  const pace = new Pace(() => resize());
  const aim = () => {
    // The three tiles fill the width of a phone; on wide pictures the height decides, with room for the words if they stand above and below.
    const aspect = W / H;
    const half = Math.tan(THREE.MathUtils.degToRad(FOV / 2));
    const near = THREE.MathUtils.clamp((WHOLE - view.fit) / (WHOLE - NEAR), 0, 1);
    const d = Math.max(view.fit / 2 / (half * aspect), (view.fit * (beside() ? 1.22 : 1.3 + 0.13 * near)) / 2 / half);
    cam.aspect = aspect;
    cam.position.set(0, Math.sin(view.up) * d, view.midZ + Math.cos(view.up) * d);
    cam.lookAt(0, 0.06, view.midZ);
    cam.setViewOffset(W, H, (0.5 - (o.side?.() ?? 0.5)) * W, (0.5 - (o.mid?.() ?? 0.5)) * H, W, H + below);
    cam.updateProjectionMatrix();
  };
  const resize = () => {
    W = Math.max(1, canvas.clientWidth);
    below = o.below?.() ?? 0;
    H = Math.max(1, canvas.clientHeight - below);
    renderer.setPixelRatio(pace.sharp);
    renderer.setSize(W, H + below, false);
    aim();
  };

  // ---- the lesson
  let i = -1,
    ready = false,
    won = false;
  let lying: Tile[] = [],
    hand: Tile[] = [];
  const done: Tile[][] = [];
  const spots = (n: number) => Array.from({ length: n }, (_, k) => (k - (n - 1) / 2) * PITCH);
  const begin = (k: number) => {
    i = k;
    ready = false;
    const s = STEPS[k],
      size = s.have.length + 1,
      xs = spots(size);
    lying = s.have.map((kind) => take(kind));
    hand = s.offer.map((kind) => take(kind));
    lying.forEach((t, n) => {
      put(t, { p: V(xs[n] + 1.9, 0.5, SET_Z - 0.3), q: Q(-Math.PI / 2, 0, -0.5), s: 1 });
      t.glow = t.glowTo = 0;
      go(t, flat(xs[n], SET_Z), 0.62, 0.05 + n * 0.09, 0.12, () => o.onPlace?.(-1));
    });
    const hx = spots(hand.length).map((x) => x * 1.16);
    hand.forEach((t, n) => {
      put(t, { p: V(hx[n], 0.1, HAND_Z + 1.5), q: Q(0.5), s: 1 });
      t.glow = t.glowTo = 0;
      go(t, stand(hx[n], HAND_Z), 0.6, 0.35 + n * 0.09);
    });
    gap.position.x = xs[size - 1];
    gap.position.z = SET_Z;
    gapOn = 1;
    wait(o.calm ? 0.1 : 0.9, () => {
      ready = true;
      o.onStep?.(k);
    });
    // Nobody is left waiting for an idea: after a while the right tile begins to glow.
    const mine = i;
    wait(o.calm ? 1.5 : 3.2, () => i === mine && hint());
  };
  /** The tile that belongs rises a little, and light lies round it. */
  const hint = () => {
    if (!ready) return;
    const s = STEPS[i];
    hinted = hand[(s.offer as readonly number[]).indexOf(s.want)];
  };
  let hinted: Tile | null = null,
    lift = 0;
  let gapOn = 0,
    gapNow = 0;
  const clear = (list: Tile[], dz: number) =>
    list.forEach((t, n) => {
      go(t, { p: V(t.at.p.x * 1.1, 0.05, t.at.p.z + dz), q: Q(0.4), s: 1 }, 0.42, n * 0.04, 0, () => put(t, away()));
    });
  const run = (set: Tile[], delay = 0) => {
    // the light runs along the set
    const a = Math.min(...set.map((t) => t.at.p.x)),
      b = Math.max(...set.map((t) => t.at.p.x));
    light = { t0: now + delay, dur: 0.8, a: V(a - 0.3, 0.34, SET_Z + 0.3), b: V(b + 0.3, 0.34, SET_Z + 0.3), power: 1.1 };
    ringed = 1;
    set.forEach((t, n) => wait(delay + n * 0.12, () => ((t.glowTo = 0.06), wait(0.4, () => (t.glowTo = 0)))));
  };
  let light: { t0: number; dur: number; a: THREE.Vector3; b: THREE.Vector3; power: number } | null = null;

  const win = () => {
    won = true;
    // The whole hand is laid open: four sets and a pair, the pair in front.
    for (const kinds of MORE) done.push(kinds.map((k) => take(k)));
    const [dragons, bamboo, pair, dots, winds] = done;
    const rows: [Tile[][], number][] = [
      [[dragons, bamboo], -0.5],
      [[dots, winds], 0],
      [[pair], 0.5],
    ];
    view.fitTo = beside() ? 1.9 : WHOLE;
    view.upTo = 1.02;
    let n = 0;
    for (const [sets, z] of rows) {
      const all = sets.reduce((a, s) => a + s.length * (TW + 0.012), 0) + (sets.length - 1) * 0.09;
      let x = -all / 2 + (TW + 0.012) / 2;
      for (const set of sets) {
        for (const t of set) {
          if (set === pair) go(t, flat(x, z), 0.55, 0, 0.3);
          else {
            // the rest slides in face down from both sides, and turns over one tile after another
            const down = Q(Math.PI / 2),
              side = Math.sign(sets.indexOf(set) - 0.5);
            put(t, { p: V(x + side * 1.7, TD / 2, z), q: down, s: 1 });
            go(t, { p: V(x, TD / 2, z), q: down, s: 1 }, 0.5, 0.12);
            go(t, flat(x, z), 0.5, 0.62 + n * 0.055, 0.34, () => o.onPlace?.(-2));
          }
          x += TW + 0.012;
          n++;
        }
        x += 0.09;
      }
    }
    glory = 1;
    light = { t0: now + 1.5, dur: 1.4, a: V(-1.4, 0.5, 0.8), b: V(1.4, 0.5, 0.2), power: 2.2 };
    if (!o.calm) wait(1.35, puff);
    wait(1.3, () => o.onWin?.());
  };
  /** 0 while learning, 1 at the win: the lamp opens and gold light lies on the cloth. */
  let glory = 0,
    shine = 0,
    ringed = 0;

  const me: Lesson = {
    choose(n) {
      if (!ready || won) return false;
      const s = STEPS[i],
        t = hand[n];
      if (!t) return false;
      if (s.offer[n] !== s.want) {
        t.shake = 1;
        o.onWrong?.(n);
        // the right one shows itself a little sooner
        wait(0.5, hint);
        return false;
      }
      ready = false;
      hinted = null;
      gapOn = 0;
      const at = i;
      go(t, flat(gap.position.x, SET_Z), 0.46, 0, 0.42, () => {
        o.onPlace?.(at);
        const set = [...lying, t];
        run(set, 0.02);
        done.push(set);
        clear(hand.filter((x) => x !== t), 1.5);
        if (at + 1 < STEPS.length) {
          wait(0.95, () => {
            set.forEach((x, k) => go(x, { p: V(x.at.p.x - 1.9, 0.3, SET_Z - 0.3), q: Q(-Math.PI / 2, 0, 0.4), s: 1 }, 0.5, k * 0.05, 0.1, () => ((x.at.s = 0.001), (x.at.p.y = -1))));
            wait(0.42, () => begin(at + 1));
          });
        } else wait(0.75, win);
      });
      return true;
    },
    restart() {
      later.length = 0;
      used = new Set();
      box.forEach((t) => (put(t, away()), (t.glow = t.glowTo = 0)));
      done.length = 0;
      won = false;
      light = null;
      view.fitTo = NEAR;
      view.midZTo = 0;
      view.upTo = 0.9;
      glory = ringed = 0;
      hinted = null;
      gapOn = 0;
      life.fill(-9);
      dusting = false;
      (dust.material as THREE.PointsMaterial).opacity = 0;
      begin(0);
    },
    play(on) {
      if (on === playing) return;
      playing = on;
      cancelAnimationFrame(raf);
      if (on) {
        pace.rest();
        clock = performance.now();
        raf = requestAnimationFrame(tick);
      }
    },
    resize() {
      resize();
      if (!playing) draw();
    },
    spots() {
      const v = V(0, 0, 0);
      return hand.map((t) => {
        let a = 1e9,
          b = 1e9,
          c = -1e9,
          d = -1e9;
        const to = t.legs.length ? t.legs[t.legs.length - 1].to : t.at;
        for (const sx of [-1, 1])
          for (const sy of [-1, 1])
            for (const sz of [-1, 1]) {
              v.set((sx * TW) / 2, (sy * TH) / 2, (sz * TD) / 2).applyQuaternion(to.q).add(to.p).project(cam);
              const x = (v.x * 0.5 + 0.5) * W,
                y = (0.5 - v.y * 0.5) * (H + below);
              a = Math.min(a, x);
              b = Math.min(b, y);
              c = Math.max(c, x);
              d = Math.max(d, y);
            }
        return { x: a, y: b, w: c - a, h: d - b };
      });
    },
    run(s) {
      for (let k = 0; k < Math.round(s * 60); k++) advance(1 / 60);
      draw();
    },
  };

  const advance = (dt: number) => {
    now += dt;
    for (let k = 0; k < later.length; k++)
      if (later[k].t <= now) {
        const x = later.splice(k--, 1)[0];
        x.go();
      }
    const k5 = 1 - Math.exp(-dt * 5);
    const k3 = 1 - Math.exp(-dt * 3);
    view.fit += (view.fitTo - view.fit) * k3;
    view.midZ += (view.midZTo - view.midZ) * k3;
    view.up += (view.upTo - view.up) * k3;
    shine += (glory - shine) * (1 - Math.exp(-dt * 2.2));
    key.angle = 0.62 + shine * 0.32;
    key.intensity = 34 + shine * 16;
    fill.intensity = 0.8 + shine * 0.7;
    lift += ((hinted ? 1 : 0) - lift) * k5;
    const breath = 0.5 + 0.5 * Math.sin(now * 3.1);
    ringed = Math.max(0, ringed - dt * 0.9);
    if (hinted) around.position.set(hinted.at.p.x, 0.003, hinted.at.p.z + 0.02), around.scale.setScalar(1);
    else if (ringed > 0) around.position.set(0, 0.003, SET_Z + 0.04), around.scale.set(2.1, 1.35, 1);
    else if (shine > 0.02) around.position.set(0, 0.003, 0), around.scale.set(3.6, 3, 1);
    haloMat.opacity = Math.max(hinted ? lift * (0.45 + 0.4 * breath) : 0, Math.sin(Math.min(1, ringed) * Math.PI) * 0.8, ringed > 0 ? 0 : shine * 0.4);
    aim();
    gapNow += (gapOn - gapNow) * k5;
    gapMat.opacity = gapNow * (0.72 + 0.28 * Math.sin(now * 3.4));
    for (const t of box) {
      const leg = t.legs[0];
      if (leg && now >= leg.t0) {
        leg.from ??= { p: t.at.p.clone(), q: t.at.q.clone(), s: t.at.s };
        const k = Math.min(1, (now - leg.t0) / leg.dur),
          e = ease(k);
        t.at.p.lerpVectors(leg.from.p, leg.to.p, e);
        t.at.p.y += Math.sin(Math.PI * e) * leg.arc;
        t.at.q.slerpQuaternions(leg.from.q, leg.to.q, e);
        t.at.s = THREE.MathUtils.lerp(leg.from.s, leg.to.s, e);
        if (k >= 1) {
          t.legs.shift();
          leg.after?.();
        }
      }
      t.glow += (t.glowTo - t.glow) * k5;
      t.shake = Math.max(0, t.shake - dt * 2.2);
      const wob = t.shake ? Math.sin(t.shake * 26) * 0.09 * t.shake : 0;
      t.mesh.visible = t.at.s > 0.01;
      if (!t.mesh.visible) continue;
      qq.setFromAxisAngle(V(0, 1, 0), wob).multiply(t.at.q);
      step3.copy(t.at.p);
      if (t === hinted) step3.y += lift * (0.05 + 0.035 * breath);
      m4.compose(step3, qq, sc.setScalar(t.at.s));
      t.mesh.setMatrixAt(0, m4);
      t.mesh.instanceMatrix.needsUpdate = true;
      const f = t.mesh.geometry.getAttribute('aFace') as THREE.InstancedBufferAttribute,
        g = t.mesh.geometry.getAttribute('aGlow') as THREE.InstancedBufferAttribute;
      f.setY(0, t.glow);
      f.needsUpdate = true;
      g.setXYZ(0, 1, 0.78, 0.36);
      g.needsUpdate = true;
    }
    sweep.intensity = 0;
    if (light) {
      const k = (now - light.t0) / light.dur;
      if (k >= 1) light = null;
      else if (k > 0) {
        sweep.position.lerpVectors(light.a, light.b, ease(k));
        sweep.intensity = light.power * Math.sin(Math.PI * k);
      }
    }
    if (dusting) {
      let any = false;
      for (let k = 0; k < DUST; k++) {
        life[k] += dt * 0.42;
        if (life[k] < 0) {
          any = true;
          continue;
        }
        if (life[k] > 1) {
          at[k * 3 + 1] = -9;
          continue;
        }
        any = true;
        const f = 1 - life[k];
        at[k * 3] += (vel[k * 3] + Math.sin(now * 2 + k) * 0.05) * dt * f;
        at[k * 3 + 1] += vel[k * 3 + 1] * dt * f;
        at[k * 3 + 2] += vel[k * 3 + 2] * dt * f;
      }
      dust.geometry.attributes.position.needsUpdate = true;
      const m = dust.material as THREE.PointsMaterial;
      m.opacity = any ? Math.min(1, m.opacity + dt * 3) : Math.max(0, m.opacity - dt * 2);
      if (!any && m.opacity <= 0) dusting = false;
    }
  };
  const draw = () => renderer.render(scene, cam);
  let clock = 0,
    raf = 0,
    playing = false;
  const tick = (t: number) => {
    raf = requestAnimationFrame(tick);
    const ms = t - clock,
      dt = Math.min(0.05, ms / 1000);
    clock = t;
    pace.tick(ms);
    advance(dt);
    draw();
  };
  resize();
  me.restart();
  try {
    box.forEach((t) => (t.mesh.visible = true));
    await renderer.compileAsync(scene, cam);
    box.forEach((t) => (t.mesh.visible = false));
  } catch {
    /* compiled when first drawn */
  }
  draw();
  onRestored(renderer, scene, [pieces], () => playing || draw());
  return me;
}
