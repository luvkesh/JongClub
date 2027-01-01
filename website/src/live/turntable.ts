// One tile on a turntable, live in the page: the game's own carved tile (src/render/carvedTiles.ts), turned with a finger.
// It is drawn only while it is on screen, and at the sharpness the device can keep up with.
import * as THREE from 'three';
import { loadBack, loadCarved } from '../../../src/render/carvedFaces';
import { CARVED_LOOKS } from '../../../src/render/carvedLooks';
import { CarvedPieces } from '../../../src/render/carvedTiles';
import { TH, TW } from '../../../src/render/tileShape';
import { Pace, onRestored, studio } from './studio';

export interface Piece {
  /** The set and the face shown. */
  set: string;
  kind: number;
  /** The room's colour behind it: the wall, and its light. */
  wall: string;
  glow: string;
}
export interface Turntable {
  show(p: Piece): Promise<void>;
  /** Draws one picture as it would be `t` seconds from now, turned to `yaw` if told (tests and stills). */
  still(yaw?: number): void;
  play(on: boolean): void;
  resize(): void;
  dispose(): void;
}

const TAU = Math.PI * 2;
/** Radians a second the table goes round by itself. */
const IDLE = 0.42;

/** A soft round light on the wall behind, as a picture: the same in every browser. */
function halo() {
  const c = document.createElement('canvas');
  c.width = c.height = 256;
  const g = c.getContext('2d')!;
  const r = g.createRadialGradient(128, 128, 0, 128, 128, 128);
  for (let i = 0; i <= 16; i++) {
    const k = i / 16;
    r.addColorStop(k, `rgba(255,255,255,${(Math.pow(1 - k, 2.2) * 1).toFixed(4)})`);
  }
  g.fillStyle = r;
  g.fillRect(0, 0, 256, 256);
  const t = new THREE.CanvasTexture(c);
  t.colorSpace = THREE.SRGBColorSpace;
  return t;
}

export async function turntable(canvas: HTMLCanvasElement, first: Piece, o: { still?: boolean; frame?: () => { x?: number; y: number; h: number }; below?: () => number } = {}): Promise<Turntable> {
  if (!(await loadCarved(30000))) throw new Error('the tiles did not come');
  const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, alpha: false, powerPreference: 'high-performance', preserveDrawingBuffer: !!o.still });
  renderer.outputColorSpace = THREE.SRGBColorSpace;
  renderer.toneMapping = THREE.NeutralToneMapping;
  renderer.toneMappingExposure = 1;
  renderer.shadowMap.enabled = true;
  renderer.shadowMap.type = THREE.PCFSoftShadowMap;
  const scene = new THREE.Scene();
  scene.environment = studio(renderer);
  scene.environmentIntensity = 0.74;
  const wall = new THREE.Color(first.wall),
    glow = new THREE.Color(first.glow),
    wallTo = wall.clone(),
    glowTo = glow.clone();
  scene.background = wall;
  const cam = new THREE.PerspectiveCamera(24, 1, 0.05, 20);

  // ---- the turntable: a disc of dark marble with a gold rim, standing on a polished floor that mirrors all of it
  const R = 0.236,
    DISC = 0.028;
  const spin = new THREE.Group();
  const mirror = new THREE.Group();
  mirror.scale.y = -1;
  const mirrored = new THREE.Group();
  mirror.add(mirrored);
  scene.add(spin, mirror);
  const marble = new THREE.MeshPhysicalMaterial({ color: '#0e0d0d', roughness: 0.22, clearcoat: 1, clearcoatRoughness: 0.08, envMapIntensity: 0.8 });
  const gold = new THREE.MeshPhysicalMaterial({ color: '#dba94f', metalness: 1, roughness: 0.2, envMapIntensity: 1.25 });
  const disc = new THREE.Group();
  const top = new THREE.Mesh(new THREE.CylinderGeometry(R, R, DISC, 96), marble);
  top.position.y = DISC / 2;
  top.receiveShadow = true;
  const rim = new THREE.Mesh(new THREE.TorusGeometry(R, 0.0055, 12, 128), gold);
  rim.rotation.x = Math.PI / 2;
  rim.position.y = DISC - 0.004;
  const foot = rim.clone();
  foot.scale.setScalar(1.012);
  foot.position.y = 0.006;
  disc.add(top, rim, foot);
  scene.add(disc);
  const disc2 = disc.clone();
  mirror.add(disc2);
  // polished stone: near the tile it hides most of what it mirrors, far off (seen flat along) it mirrors all of the wall, so no line parts them
  const floorTint = { value: new THREE.Color() };
  const floorMat = new THREE.ShaderMaterial({
    uniforms: { tint: floorTint },
    transparent: true,
    depthWrite: false,
    vertexShader: 'varying vec2 at; void main() { at = position.xy; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }',
    fragmentShader: `uniform vec3 tint; varying vec2 at;
      void main() { float d = length(at * vec2(1.0, 0.8)); gl_FragColor = vec4(tint, mix(0.86, 0.0, smoothstep(0.12, 1.5, d)));
      #include <colorspace_fragment>
      }`,
  });
  const floor = new THREE.Mesh(new THREE.PlaneGeometry(14, 14), floorMat);
  floor.rotation.x = -Math.PI / 2;
  floor.renderOrder = 1;
  scene.add(floor);
  const haloMat = new THREE.MeshBasicMaterial({ map: halo(), color: glow, transparent: true, depthWrite: false, toneMapped: false });
  const back = new THREE.Mesh(new THREE.PlaneGeometry(3.4, 3.4), haloMat);
  back.position.set(0, 0.34, -1.5);
  scene.add(back);
  const back2 = back.clone();
  back2.position.set(0, 0.34, -1.5);
  mirror.add(back2);

  const key = new THREE.DirectionalLight('#ffffff', 2.3);
  key.position.set(-1.3, 2.1, 1.9);
  key.castShadow = true;
  key.shadow.mapSize.set(1024, 1024);
  key.shadow.radius = 5;
  key.shadow.bias = -0.0003;
  key.shadow.normalBias = 0.003;
  const sc = key.shadow.camera;
  sc.left = sc.bottom = -0.5;
  sc.right = sc.top = 0.5;
  sc.near = 0.5;
  sc.far = 6;
  const fill = new THREE.DirectionalLight('#ffffff', 0.9);
  fill.position.set(1.6, 0.8, 2.4);
  const rimLight = new THREE.DirectionalLight('#dfe8ff', 1.3);
  rimLight.position.set(1.2, 1.2, -2.2);
  scene.add(key, fill, rimLight);

  // ---- the tiles: each set is cut once and kept
  const made = new Map<string, { a: THREE.Object3D; b: THREE.Object3D }>();
  const blocks: CarvedPieces[] = [];
  let on: { a: THREE.Object3D; b: THREE.Object3D } | null = null;
  const cut = async (p: Piece) => {
    const id = `${p.set}:${p.kind}`;
    const have = made.get(id);
    if (have) return have;
    await loadBack(p.set, 12000);
    const look = CARVED_LOOKS[p.set] ?? CARVED_LOOKS['classic-ivory'];
    const pieces = new CarvedPieces(look, { labels: false, anisotropy: Math.min(8, renderer.capabilities.getMaxAnisotropy()), seg: 6 });
    blocks.push(pieces);
    const a = pieces.tile(p.kind);
    const b = a.clone();
    b.castShadow = b.receiveShadow = false;
    for (const x of [a, b]) {
      x.position.y = DISC + TH / 2;
      x.visible = false;
    }
    spin.add(a);
    mirrored.add(b);
    const pair = { a, b };
    made.set(id, pair);
    // its material is prepared while the last tile still turns: no stutter when they change places
    a.visible = true;
    try {
      await renderer.compileAsync(a, cam, scene);
    } catch {
      /* drawn when first seen, then */
    }
    a.visible = false;
    return pair;
  };

  // ---- size: the tile stands where the page leaves room for it
  let W = 1,
    H = 1;
  const pace = new Pace(() => resize());
  const resize = () => {
    W = Math.max(1, canvas.clientWidth);
    // `below`: how much of the canvas lies below the screen (where a phone's browser bars fold away, the picture goes on)
    const below = o.below?.() ?? 0;
    H = Math.max(1, canvas.clientHeight - below);
    renderer.setPixelRatio(pace.sharp);
    renderer.setSize(W, H + below, false);
    // `x`, `y`: where the middle of the tile stands (0 left or top, 1 right or bottom); `h`: how much of the picture's height it takes
    const f = { x: 0.5, ...(o.frame?.() ?? { y: 0.46, h: 0.46 }) };
    const tall = TH / f.h,
      wide = (TW * 1.75) / (W / H);
    const see = Math.max(tall, wide); // units the picture is high at the tile
    const fov = 24;
    const d = see / 2 / Math.tan(THREE.MathUtils.degToRad(fov / 2));
    cam.fov = fov;
    cam.aspect = W / H;
    const mid = DISC + TH / 2;
    const up = 0.13; // looking a little down on it
    cam.position.set(0, mid + Math.sin(up) * d, Math.cos(up) * d);
    cam.lookAt(0, mid, 0);
    cam.setViewOffset(W, H, (0.5 - f.x) * W, (0.5 - f.y) * H, W, H + below);
    cam.updateProjectionMatrix();
  };

  // ---- the finger
  let yaw = -0.5,
    speed = IDLE,
    tilt = 0,
    tiltTo = 0,
    held = false,
    lastX = 0,
    lastT = 0,
    push = 0;
  const down = (e: PointerEvent) => {
    if (e.button) return;
    held = true;
    lastX = e.clientX;
    lastT = e.timeStamp;
    push = 0;
    canvas.setPointerCapture?.(e.pointerId);
    canvas.dispatchEvent(new CustomEvent('turned', { bubbles: true }));
  };
  const move = (e: PointerEvent) => {
    if (!held) return;
    const dx = e.clientX - lastX,
      dt = Math.max(1, e.timeStamp - lastT) / 1000;
    const by = (dx / Math.max(260, Math.min(W, 640))) * Math.PI * 1.15;
    yaw += by;
    push = THREE.MathUtils.lerp(push, by / dt, 0.45);
    lastX = e.clientX;
    lastT = e.timeStamp;
    if (e.pointerType === 'mouse') tiltTo = THREE.MathUtils.clamp(tiltTo + e.movementY * 0.004, -0.12, 0.5);
  };
  const up = (e: PointerEvent) => {
    if (!held) return;
    held = false;
    speed = e.timeStamp - lastT > 90 ? 0 : THREE.MathUtils.clamp(push, -14, 14);
    tiltTo = 0;
  };
  canvas.addEventListener('pointerdown', down);
  canvas.addEventListener('pointermove', move);
  canvas.addEventListener('pointerup', up);
  canvas.addEventListener('pointercancel', up);

  // ---- changing sets: the tile whirls once round, and it is another when it comes back
  let whirl = 0,
    next: { a: THREE.Object3D; b: THREE.Object3D } | null = null;
  const WHIRL = 0.7;
  const wear = (p: { a: THREE.Object3D; b: THREE.Object3D }) => {
    if (on) on.a.visible = on.b.visible = false;
    on = p;
    on.a.visible = on.b.visible = true;
  };

  let clock = 0,
    raf = 0,
    playing = false;
  const pose = (dt: number) => {
    if (!held) {
      yaw += speed * dt;
      // what the finger gave it dies away into the table's own slow turn
      const home = speed < -0.02 && Math.abs(speed) > IDLE ? -IDLE : IDLE;
      speed += (home - speed) * (1 - Math.exp(-dt * 1.5));
    }
    tilt += (tiltTo - tilt) * (1 - Math.exp(-dt * 6));
    let extra = 0;
    if (whirl > 0) {
      const was = whirl;
      whirl = Math.max(0, whirl - dt / WHIRL);
      const e = (k: number) => k * k * (3 - 2 * k);
      extra = e(1 - whirl) * TAU;
      if (was > 0.5 && whirl <= 0.5 && next) {
        wear(next);
        next = null;
      }
    }
    wall.lerp(wallTo, 1 - Math.exp(-dt * 5));
    glow.lerp(glowTo, 1 - Math.exp(-dt * 5));
    (haloMat.color as THREE.Color).copy(glow);
    floorTint.value.copy(wall).multiplyScalar(0.42);
    spin.rotation.set(0, yaw + extra, 0);
    mirrored.rotation.copy(spin.rotation);
    spin.position.y = 0;
    scene.rotation.x = tilt;
  };
  const draw = () => renderer.render(scene, cam);
  const tick = (now: number) => {
    raf = requestAnimationFrame(tick);
    const ms = now - clock,
      gap = Math.min(0.1, ms / 1000);
    clock = now;
    pace.tick(ms);
    pose(gap);
    draw();
  };

  const table: Turntable = {
    async show(p) {
      const pair = await cut(p);
      wallTo.set(p.wall);
      glowTo.set(p.glow);
      if (pair === on) return;
      if (!on || !playing) {
        wear(pair);
        next = null;
        whirl = 0;
        if (!playing) {
          wall.copy(wallTo);
          glow.copy(glowTo);
          pose(0);
          draw();
        }
        return;
      }
      next = pair;
      if (whirl <= 0) whirl = 1;
      else if (whirl <= 0.5) wear(pair);
    },
    still(y) {
      if (y !== undefined) yaw = y;
      pose(0);
      draw();
    },
    play(go) {
      if (go === playing) return;
      playing = go;
      cancelAnimationFrame(raf);
      if (go) {
        pace.rest();
        clock = performance.now();
        raf = requestAnimationFrame(tick);
      }
    },
    resize() {
      resize();
      if (!playing) {
        pose(0);
        draw();
      }
    },
    dispose() {
      table.play(false);
      renderer.dispose();
      renderer.forceContextLoss();
    },
  };
  resize();
  await table.show(first);
  onRestored(renderer, scene, blocks, () => playing || draw());
  return table;
}
