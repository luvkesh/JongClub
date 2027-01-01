// The website's films, shot in the game's own three.js room: what each camera does and what happens before it.
// films.py shoots, grades and packs them; capture.cjs plays one shot here and keeps its frames.
import * as THREE from 'three';
import { TableRenderer } from '../../../src/render/table3d';
import { loadBack } from '../../../src/render/carvedFaces';
import { CARVED_LOOKS } from '../../../src/render/carvedLooks';
import { CarvedPieces } from '../../../src/render/carvedTiles';
import { loadTileFonts, primeFaces, setTileSet } from '../../../src/render/tileFaces';
import { studio } from '../../src/live/studio';
import { hideChair, lay, sit, tableAt, TURNS, win } from './hand';

const TAU = Math.PI * 2;
const sm = (a: number, b: number, x: number) => { const t = Math.min(1, Math.max(0, (x - a) / (b - a))); return t * t * (3 - 2 * t); };
const V = (x: number, y: number, z: number) => new THREE.Vector3(x, y, z);

interface Shot {
  dur: number;
  fov: number;
  /** The camera `t` seconds into the shot (u: the same as a part of the whole, 0 to 1). `right`: how far the middle of the picture
   *  is moved to the right, as a part of its width (as a shift lens does: the room stays straight). A wide picture has the
   *  page's words on its left. */
  cam(u: number, t: number): { pos: THREE.Vector3; look: THREE.Vector3; fov?: number; right?: number };
  /** What must be there before the film begins. */
  ready?(r: any): Promise<void>;
  /** Scripted events and light at time t (seconds; may run past dur for the dissolve). */
  act?(r: any, t: number, u: number, s: Record<string, any>): void;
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
/** What the table does when the hand is won. */
const EFFECT = 'win-gold-dust';
/** Seconds in each room of the opening (films.py has the same). */
const BEAT = 2;
/** How far from the middle of the table the four friends stand. */
const RING = 0.42;

const SHOTS: Record<string, Shot> = {
  // The opening: your own tiles before you and a hand in play, one turn in every room of the club. The camera goes round one
  // slow path from the first room to the last and back to the first, so when the room changes only the world does.
  // Each room is filmed by itself (capture.cjs ... from its own second); `turn` says which.
  open: {
    dur: 26, fov: 71,
    cam(u) {
      const th = u * TAU, wide = r.camera.aspect > 1;
      const x = 0.62 * Math.sin(2 * th) + 0.18 * Math.sin(3 * th + 0.7), y = 0.18 * Math.cos(th + 0.6) + 0.06 * Math.sin(3 * th), z = -0.3 * Math.cos(2 * th + 0.4);
      const lx = 0.12 * Math.sin(2 * th + 0.5), ly = 0.1 * Math.cos(th + 0.6);
      // Upright, the picture's lowest third is table edge and floor: the page puts its words there.
      return wide ? { pos: V(x * 1.5, 2.45 + y, 8.7 + z), look: V(lx, 1.05 + ly, 0), fov: 47, right: 0.07 } : { pos: V(x, 2.3 + y, 8 + z), look: V(lx, 0.38 + ly, 0) };
    },
    act(r, t, _u, s) {
      const i = Math.min(TURNS.length - 1, Math.floor(t / BEAT + 1e-6)), k = t - i * BEAT;
      glow(r, 1, s);
      hideChair(r);
      if (s.turn !== i) { s.turn = i; s.done = 0; }
      const next = (at: number, step: number, go: () => void) => { if (s.done === step && k >= at - 1e-6) { s.done = step + 1; go(); } };
      next(0.1, 0, () => lay(r, i, 1));
      if (tableAt(i, 1).toss) {
        next(0.92, 1, () => { r.selectedId = tableAt(i, 1).toss!.id; lay(r, i, 1, {}, true); });
        next(1.28, 2, () => { r.selectedId = null; lay(r, i, 2); });
      }
    },
  },
  // A hand is won: the lamp comes up on your tiles, the last one is drawn, the hand lies open in gold light and the
  // table celebrates. The lamp goes down at the end, so the film begins again out of the dark.
  win: {
    dur: 9, fov: 58,
    cam(_u, t) {
      // The camera glides along the open hand, close enough to read every stroke. Upright, the hand lies across the middle:
      // the page puts its words on the table's edge below it.
      const k = sm(0.2, 9.4, t), wide = r.camera.aspect > 1, x = -2.3 + 3.1 * k;
      return wide ? { pos: V(-1.5 + 2.5 * k, 2.15, 7.3), look: V(-0.95 + 2.2 * k, 0.35, 1.6), fov: 37, right: 0.1 } : { pos: V(x, 1.95, 6.5), look: V(x + 1.35, -0.2, 2.2) };
    },
    act(r, t, _u, s) {
      const i = TURNS.length - 1;
      hideChair(r);
      glow(r, sm(-0.1, 0.8, t) * (1 - sm(8.35, 8.95, t)), s);
      if (!s.a && t >= 0.5) { s.a = 1; lay(r, i, 1); }
      if (s.a === 1 && t >= 1.3) { s.a = 2; win(r, i, EFFECT); }
      if (s.a === 2 && t >= 1.9) { s.a = 3; r.playWinAnimation('win-lanterns', V(0.2, 0.5, 2.4)); }
      if (s.a === 3 && t >= 4.3) { s.a = 4; r.playWinAnimation('win-lanterns', V(1.2, 0.5, 1.6)); r.playWinAnimation(EFFECT, V(1, 0.5, 3.2)); }
    },
  },
  // One room on a card held upright (the website's row of rooms): the table stands low in the picture, the room fills it.
  // The camera sways to one side and the other and comes back to where it began.
  deck: {
    dur: 8, fov: 66,
    cam(u) {
      const a = 0.17 * Math.sin(u * TAU), d = 11.6 - 0.5 * Math.cos(u * TAU);
      if (r.camera.aspect > 1) return { pos: V(Math.sin(a) * d, 3.3, Math.cos(a) * d), look: V(0, 2.2 + 0.06 * Math.cos(u * TAU), 0), fov: 44 };
      return { pos: V(Math.sin(a) * d, 3.5, Math.cos(a) * d), look: V(0, 2.7 + 0.1 * Math.cos(u * TAU), 0) };
    },
    act(r, _t, _u, s) { hideChair(r); glow(r, 1, s); },
  },
  // Four friends, each a wind and each in tiles of their own: East is there, the others hop in from their own side of the
  // table, one after another, and take their places on the compass. The lamp goes down at the end and the film begins again.
  club: {
    dur: 9, fov: 50,
    async ready(r) {
      const WHO: [string, number, number][] = [['royal-gold', 27, 0], ['sapphire', 28, 1], ['jade', 29, 2], ['cinnabar', 30, 3]];
      // what shines in them is the studio of the website's turntable, so gold is gold
      const env = studio(r.renderer);
      const ray = new THREE.Raycaster(V(0, 2, RING), V(0, -1, 0));
      ray.camera = r.camera;
      r.seatY = Math.max(0, ...ray.intersectObjects(r.scene.children, true).filter((h) => h.object.visible && h.point.y < 0.3).map((h) => h.point.y));
      console.log('the compass stands', r.seatY.toFixed(3));
      r.friends = [];
      for (const [set, kind, seat] of WHO) {
        if (!(await loadBack(set, 60_000))) throw new Error(`the back of ${set} did not come`);
        const tile = new CarvedPieces(CARVED_LOOKS[set], { labels: true, anisotropy: 8, seg: 8 }).tile(kind);
        tile.traverse((m: any) => { if (!m.isMesh) return; m.castShadow = m.receiveShadow = true; for (const x of [m.material].flat()) { x.envMap = env; x.envMapIntensity = 0.62; } });
        const place = new THREE.Group();
        place.add(tile);
        tile.position.y = 0.2;
        place.userData.seat = seat;
        r.scene.add(place);
        r.friends.push(place);
      }
    },
    cam(_u, t) {
      // from the side round to the front; upright, the lower half of the picture is cloth, for the page's words
      const k = sm(-1, 9.4, t), wide = r.camera.aspect > 1, a = 0.46 - 0.4 * k, d = 3.06 - 0.2 * k;
      return { pos: V(Math.sin(a) * d, 1.46, Math.cos(a) * d), look: V(0.04, wide ? 0.1 : -0.16, 0), fov: wide ? 27 : 50, right: wide ? 0.17 : 0 };
    },
    act(r, t, _u, s) {
      hideChair(r);
      const COMES = [-9, 1, 2, 3], HOP = 0.8;
      glow(r, 1, s);
      r.friends.forEach((g: THREE.Group, i: number) => {
        const seat = g.userData.seat, q = seat * (Math.PI / 2), x = t - COMES[i], k = Math.min(1, Math.max(0, x / HOP)), e = 1 - Math.pow(1 - k, 2);
        const far = (seat % 2 ? RING : RING * 1.12) + (1 - e) * 1.9, after = Math.max(0, x - HOP);
        g.visible = x > 0;
        // up and over in one bow, a small second hop, then it stands
        const bow = 0.62 * 4 * k * (1 - k) * (1 - 0.35 * k), again = after > 0 && after < 0.16 ? 0.028 * Math.sin((after / 0.16) * Math.PI) : 0;
        g.position.set(Math.sin(q) * far, r.seatY + bow + again, Math.cos(q) * far);
        const face = [0.06, 0.34, 0.16, 0.02][seat];
        g.rotation.set(0, face + (1 - e) * (seat === 3 ? -1 : 1) * Math.PI, 0);
        g.children[0].rotation.x = 0.16 * Math.sin(k * Math.PI);
      });
      if (!s.a && t >= 3.85) { s.a = 1; r.playWinAnimation(EFFECT, V(0, 0.3, -0.2)); }
      if (s.a === 1 && t >= 6) { s.a = 2; r.playWinAnimation(EFFECT, V(0, 0.3, -0.2)); }
    },
  },
};

/** The room's moving things, made ready for a film `dur` seconds long that goes round without end: what swings or turns does
 *  so a whole number of times in it, and whoever passes now and then stands still, or is out of sight. (Some fish take their
 *  time; those the last second, dissolved into the first, takes care of.) */
function rounds(moves: any[] | undefined, dur: number) {
  const mod = (a: number, b: number) => ((a % b) + b) % b;
  return moves?.map((m) => {
    if (m.kind === 'far') return m;
    if (m.kind === 'pass') {
      const way = Math.min(1, mod(-(m.wait ?? 0), m.beat ?? 6) / m.go), slow = 1e8;
      return { ...m, go: slow, beat: slow * 2, wait: -way * slow };
    }
    const beat = Math.abs(m.beat ?? 6);
    return beat > dur * 1.6 ? m : { ...m, beat: (Math.sign(m.beat ?? 6) * dur) / Math.max(1, Math.round(dur / beat)) };
  });
}

let r: any, shot: Shot, state: Record<string, any> = {}, n = 0, fps = 30;

/** `turn`: which of the opening's turns is played in this room. */
(window as any).setup = async (name: string, room: string, f = 30, turn = 0, table = 'classic-green', rack = 'rack-table', tiles = 'classic-ivory') => {
  await loadTileFonts();
  // The carved tiles, as the game itself fetches them before it lays a table: without this it shows the painted ones that stand in for them.
  setTileSet(tiles);
  await primeFaces(true, 60_000);
  shot = SHOTS[name]; fps = f;
  if (name === 'deck') {
    const get = window.fetch.bind(window);
    window.fetch = async (...a: Parameters<typeof fetch>) => {
      const res = await get(...a);
      if (!String(a[0]).includes(`${room}.room.json`)) return res;
      const file = await res.json();
      return new Response(JSON.stringify({ ...file, moves: rounds(file.moves, shot.dur) }));
    };
  }
  r = new TableRenderer(document.getElementById('stage')!);
  (window as any).r = r;
  r.setEnvironment(room);
  // The game's default loadout (cosmetics/catalog.ts): the green club table and the table-wood rack. The frame's
  // materials wait for a table to be worn, so a film must equip one as the game does.
  r.setTableStyle(table);
  r.setRackStyle(rack);
  r.setTileSet(tiles);
  if (!r.newLook.carved) throw new Error(`the carved tiles of ${tiles} did not come`);
  r.resize();
  r.idle();
  r.scatterTimer = -1e9;
  r.setSeatAvatars([null, null, null, null]);
  // Our camera, not the establishing orbit.
  r.applyCamera = () => {
    const t = n / fps, c = shot.cam((t / shot.dur) % 1, t);
    r.camera.fov = c.fov ?? shot.fov;
    if (c.right) { const { width, height } = r.renderer.domElement; r.camera.setViewOffset(width, height, -c.right * width, 0, width, height); }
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
  r.frame = () => {
    r.scatterTimer = -1e9; r.lastRender = -1e9; r.crawl.on = false;
    // The room keeps the film's time, however long it took to arrive.
    const lit = r.backdrop.lit;
    if (lit && !lit.filmed) {
      lit.filmed = true;
      const update = lit.update;
      lit.update = (_: number, calm: boolean) => update(n / fps, calm);
    }
    frame0();
  };
  r.renderer.setAnimationLoop(() => r.frame());
  await shot.ready?.(r);
  if (name === 'open' || name === 'win') { sit(r); lay(r, name === 'win' ? TURNS.length - 1 : turn, 0); }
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
/** capture.cjs waits for this. */
(window as any).ready = true;
