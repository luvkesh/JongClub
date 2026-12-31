// The website's films, shot in the game's own three.js room (website/tools/cine).
//   npx vite --port 4437 &   then   node website/tools/cine/capture.cjs <shot> <outdir> [room]
// Each shot is a closed loop: the camera path is periodic and the capture script dissolves the tail into the head.
import * as THREE from 'three';
import { TableRenderer } from '../../../src/render/table3d';
import { CAST } from '../../../src/cosmetics/cast';
import { loadTileFonts } from '../../../src/render/tileFaces';

const TAU = Math.PI * 2;
const sm = (a: number, b: number, x: number) => { const t = Math.min(1, Math.max(0, (x - a) / (b - a))); return t * t * (3 - 2 * t); };
const V = (x: number, y: number, z: number) => new THREE.Vector3(x, y, z);

interface Shot {
  dur: number;
  fov: number;
  seats: (string | null)[];
  fx?: string;
  /** Camera at loop phase u (0..1, periodic). */
  cam(u: number, t: number): { pos: THREE.Vector3; look: THREE.Vector3; fov?: number };
  /** Scripted events and light at time t (seconds; may run past dur for the dissolve). */
  act?(r: any, t: number, u: number, s: Record<string, any>): void;
}

/** A chair eases out from the table and, late in the loop, back in. */
function chair(r: any, q: number, out: number) {
  const c = r.room.chairSet.group.children[q];
  if (!c) return;
  c.userData.r0 ??= Math.hypot(c.position.x, c.position.z);
  const a = (q * Math.PI) / 2, rad = c.userData.r0 + out * 1.25;
  c.position.x = Math.sin(a) * rad; c.position.z = Math.cos(a) * rad;
  c.rotation.y = a + out * 0.2;
}
/** The room's light: 0 dim .. 1 full. */
function glow(r: any, k: number, s: Record<string, any>) {
  s.key ??= r.keyLight.intensity; s.fill ??= r.fillLight.intensity;
  r.keyLight.intensity = s.key * (0.3 + 0.78 * k);
  r.fillLight.intensity = s.fill * (0.4 + 0.6 * k);
  r.renderer.toneMappingExposure = 0.62 + 0.46 * k;
  r.room.glowBase = 0.22 + 0.34 * k;
  r.room.diffuser.color.setScalar(0.5 + 0.5 * k);
}
const shuffle = (r: any) => r.ambientShuffle();

const SHOTS: Record<string, Shot> = {
  // The hero: behind the empty seat as it slides back for you, under a lamp that is already warm and bright. The camera
  // drifts on three unequal swells (side, height, distance), so it never retraces a move inside the loop, while the table
  // washes its tiles and builds the walls.
  hero: {
    dur: 26, fov: 36, seats: [null, 'Rex', 'Mei', 'Hiro'],
    cam(u) {
      const th = u * TAU;
      const a = 0.05 + 0.15 * Math.sin(th) + 0.045 * Math.sin(2 * th + 1.3) + 0.018 * Math.sin(3 * th + 0.4);
      const d = 13.9 - 0.55 * Math.cos(th + 0.9) + 0.22 * Math.sin(2 * th + 2.1);
      const y = 2.85 - 0.62 * Math.cos(th + 0.5) + 0.1 * Math.sin(3 * th + 1.1);
      return { pos: V(Math.sin(a) * d, y, Math.cos(a) * d), look: V(0.22 * Math.sin(2 * th + 0.7), 1.9 + 0.14 * Math.cos(th + 0.5), 0) };
    },
    act(r, t, u, s) {
      const T = 26, tt = t % T;
      if (!s.sh && t >= 9) { s.sh = 1; shuffle(r); }
      if (s.sh === 1 && t >= T + 9) { s.sh = 2; shuffle(r); }
      chair(r, 0, sm(1.5, 6.5, tt) - sm(20, 25, tt));
      glow(r, 1.08 + 0.14 * Math.sin(u * TAU - 0.6) + 0.02 * Math.sin(t * 3.1) * Math.sin(t * 1.3), s);
    },
  },
  // The prologue: close on the felt, hands at the rim, tea going round, a candle and the lantern breathing.
  prologue: {
    dur: 12, fov: 33, seats: [null, 'Amara', 'Mei', 'Lucky'], fx: 'fx-candle',
    cam(u) {
      const a = -0.32 + Math.sin(u * TAU) * 0.16;
      const d = 8.6 + Math.cos(u * TAU) * 0.6;
      return { pos: V(Math.sin(a) * d, 1.95 + Math.sin(u * TAU) * 0.28, Math.cos(a) * d), look: V(3.1, 0.75, -2.3) };
    },
    act(r, t, u, s) {
      const T = 12;
      if (!s.tea && t >= 1.5) { s.tea = 1; r.passTea(2, 1); }
      if (s.tea === 1 && t >= 6.2) { s.tea = 2; r.passTea(3, 2); }
      if (s.tea === 2 && t >= T + 1.5) { s.tea = 3; r.passTea(2, 1); }
      glow(r, 0.7 + 0.12 * Math.sin(u * TAU) + 0.05 * Math.sin(t * 6.3) * Math.sin(t * 2.1), s);
    },
  },
  // One room of the tour: a slow arc and push toward the table with the room behind it, the tiles standing in their walls;
  // odd rooms sweep the other way. The page dissolves room to room.
  room: {
    dur: 5.6, fov: 40, seats: [null, null, null, null],
    cam(u, t) {
      const k = sm(-1.5, 7.2, t), dir = variant % 2 ? -1 : 1, a = dir * (-0.4 + k * 0.62), d = 13.4 - k * 2.4;
      return { pos: V(Math.sin(a) * d, 3.9 - k * 1.2, Math.cos(a) * d), look: V(0, 1.5 + k * 0.5, 0) };
    },
    act(r, t, u, s) { glow(r, 0.8 + 0.2 * sm(0, 3, t), s); },
  },
  // A room on show in the Atelier: a slow sway to either side of the table and back, the lamp steady.
  orbit: {
    dur: 8, fov: 40, seats: [null, null, null, null],
    cam(u) {
      const a = 0.32 * Math.sin(u * TAU) + 0.05, d = 12.6 + 0.4 * Math.cos(u * TAU);
      return { pos: V(Math.sin(a) * d, 4.3 + 0.2 * Math.cos(u * TAU), Math.cos(a) * d), look: V(0, 1.25, 0) };
    },
    act(r, t, u, s) { glow(r, 0.9, s); },
  },
  // The close: the lamp over a set table, a slow breath of the camera.
  final: {
    dur: 10, fov: 30, seats: [null, null, null, null], fx: 'fx-candle',
    cam(u) {
      const a = Math.sin(u * TAU) * 0.14;
      return { pos: V(Math.sin(a) * 15.5, 1.5 + Math.cos(u * TAU) * 0.2, Math.cos(a) * 15.5), look: V(0, 2.9, 0) };
    },
    act(r, t, u, s) { glow(r, 0.42 + 0.14 * Math.sin(u * TAU) + 0.03 * Math.sin(t * 5.3), s); },
  },
};

/** The painted view beyond a room's windows, out of focus as it is behind a table filmed from this near (`soft`: how much, in
 *  hundredths of the picture's height). The rooms lit in Blender have a view of their own. */
function soften(r: any, soft: number) {
  const map = r.backdrop.band.material.map, im = map?.image as HTMLCanvasElement | undefined;
  if (!im?.width || !soft) return;
  const c = document.createElement('canvas'), x = c.getContext('2d')!;
  c.width = im.width; c.height = im.height;
  x.filter = `blur(${((soft / 100) * im.height).toFixed(1)}px)`;
  for (const k of [-1, 0, 1]) x.drawImage(im, k * im.width, 0);      // it runs all the way round
  map.image = c;
  map.needsUpdate = true;
}

let r: any, shot: Shot, state: Record<string, any> = {}, n = 0, fps = 30;
let variant = 0;

(window as any).setup = async (name: string, room: string, f = 30, v = 0, table = 'classic-green', rack = 'rack-table', tiles = 'classic-ivory', soft = 0) => {
  variant = v;
  await loadTileFonts();
  shot = SHOTS[name]; fps = f;
  r = new TableRenderer(document.getElementById('stage')!);
  (window as any).r = r;
  r.setEnvironment(room);
  soften(r, soft);
  // The game's default loadout (cosmetics/catalog.ts): the green club table and the table-wood rack. The frame's
  // materials wait for a table to be worn, so a film must equip one as the game does.
  r.setTableStyle(table);
  r.setRackStyle(rack);
  r.setTileSet(tiles);
  if (shot.fx) r.setTableEffect(shot.fx);
  r.resize();
  r.idle();
  r.scatterTimer = -1e9;
  r.setSeatAvatars(shot.seats.map((s) => (s ? { ...CAST[s] } : null)));
  // Our camera, not the establishing orbit.
  r.applyCamera = () => {
    const t = n / fps, c = shot.cam((t / shot.dur) % 1, t);
    r.camera.fov = c.fov ?? shot.fov;
    r.camera.updateProjectionMatrix();
    r.camera.position.copy(c.pos);
    r.camera.lookAt(c.look);
  };
  // A film frame is drawn on every tick at the full picture size: the game's frame pacing and its
  // small-picture mode for slow devices (the software renderer here looks like one) are for play, not filming.
  r.noteGap = () => {};
  r.pixelRatioFor = () => 1;
  r.resize();
  const frame0 = r.frame.bind(r);
  r.frame = () => { r.scatterTimer = -1e9; r.lastRender = -1e9; r.crawl.on = false; frame0(); };
  r.renderer.setAnimationLoop(() => r.frame());
  return shot.dur;
};
/** Let the first wash finish and the faces load: the film starts on standing walls. */
(window as any).warm = (secs: number) => { for (let i = 0; i < secs * 4; i++) (window as any).__tick(250); };
(window as any).seek = (t: number) => { n = Math.round(t * fps); };
(window as any).step = (q = 0.93) => {
  const t = n / fps;
  shot.act?.(r, t, (t / shot.dur) % 1, state);
  r.renderer.shadowMap.needsUpdate = true;
  (window as any).__tick(1000 / fps);
  n++;
  return r.renderer.domElement.toDataURL('image/jpeg', q);
};
(window as any).ready = true;
