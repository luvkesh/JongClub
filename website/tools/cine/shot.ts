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
import { company, type Cue, sitter, type Sitter } from './people';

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
/** The room without its beams of light (src/render/airs.ts): they are boxes, and the side of one would be a straight line down whoever sits half in it. */
const noBeams = (r: any) => r.scene.traverse((o: any) => { if (o.material?.defines?.STEPS) o.layers.disableAll(); });
/** What the table does when the hand is won. */
const EFFECT = 'win-gold-dust';
/** Seconds in each room of the opening (films.py has the same). */
const BEAT = 2;
/** Who sits down opposite you, and when (seconds), and the tile each has brought: set and kind (hand.ts). */
const FRIENDS: [number, string, string, number][] = [
  [0, 'Rohan Kapoor', 'royal-gold', 27],
  [1.6, 'Hiro', 'sapphire', 28],
  [2.95, 'Professor Lau', 'jade', 29],
  [4.2, 'Anjali Perera', 'cinnabar', 30],
  [5.4, 'Dominic', 'emerald', 32],
  [6.5, 'Greta', 'amethyst', 31],
  [7.6, 'Mei', 'classic-ivory', 18],
];
const OPPOSITE = [false, false, true, false];

/** What somebody does in the two seconds that we are in a room, from `t` on: where they look, and when they see that it is you.
 *  `thrown`: the tile you throw 1.3 seconds in. `front`: they sit opposite you. */
const MANNERS: ((p: Sitter, t: number, thrown: Cue['at'], front: boolean) => void)[] = [
  // glad that it is you, then the tile
  (p, t, thrown) => { p.cues = [{ t: -9, at: 'me', joy: 0.8 }, { t: t + 1.45, at: thrown, joy: 0.5 }]; p.blinks = [t + 1.43]; },
  // from their own tiles up to you
  (p, t) => { p.cues = [{ t: -9, at: 'row', joy: 0.2 }, { t: t + 0.3, at: 'me', joy: 0.85 }]; p.blinks = [t + 0.28]; },
  // on the game, then you
  (p, t, _thrown, front) => { p.cues = [{ t: -9, at: front ? 'row' : () => V(0, 0.2, 1.4), joy: 0.3 }, { t: t + 0.7, at: 'me', joy: 0.85 }]; p.blinks = [t + 0.68]; },
];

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
      return wide ? { pos: V(x, 2.6 + y, 9.5 + z), look: V(lx, 1.2 + ly, 0), fov: 50 } : { pos: V(x, 3.7 + y, 11.3 + z), look: V(lx, 0.62 + ly, 0), fov: 51 };
    },
    act(r, t, _u, s) {
      const i = Math.min(TURNS.length - 1, Math.floor(t / BEAT + 1e-6)), k = t - i * BEAT;
      glow(r, 1, s);
      hideChair(r);
      if (s.turn !== i) {
        s.turn = i; s.done = 0;
        const mine = tableAt(i, 1).toss?.id, thrown = () => r.tiles.get(mine)?.group.position;
        r.company.forEach((p: Sitter, q: number) => MANNERS[(i + q * 2) % MANNERS.length](p, t, mine === undefined ? 'row' : thrown, q === 1));
      }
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
      // The camera glides along the open hand, close enough to read every stroke, and never loses sight of who sits opposite.
      // Upright, the hand lies across the middle: the page puts its words on the table's edge below it.
      const k = sm(0.2, 9.4, t), wide = r.camera.aspect > 1, x = wide ? 2.6 * k : -2.2 + 3 * k;
      return wide ? { pos: V(x, 2.3, 7.5), look: V(0.25 * x, -1.3, -5.6), fov: 37, right: 0.13 } : { pos: V(x, 2.2, 6.9), look: V(0.25 * x, -3.1, -5.6), fov: 56 };
    },
    act(r, t, _u, s) {
      const i = TURNS.length - 1;
      hideChair(r);
      glow(r, sm(-0.1, 0.8, t) * (1 - sm(8.35, 8.95, t)), s);
      if (!s.cued) {
        s.cued = true;
        const hand = () => V(0.3, 0.2, 4.2);
        r.company.forEach((p: Sitter, q: number) => {
          const late = q * 0.17;
          p.cues = [{ t: -9, at: 'row', joy: 0.1 }, { t: 0.7 + late, at: hand, joy: 0.2 }, { t: 2.1 + late, at: 'me', joy: 0.8 }, { t: 4.4 + late, at: hand, joy: 0.6 }, { t: 5.7 + late * 2, at: 'me', joy: 0.75 }];
          p.blinks = [0.68 + late, 2.08 + late, 4.38 + late, 7.1 + late];
          p.nods = [2.8 + late * 2];
        });
      }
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
  // The page's last picture: your seat is ready, and Mei sits across the table. She looks down at her tiles once and up at you
  // again; camera and company end as they began.
  last: {
    dur: 9, fov: 44,
    async ready(r) {
      r.seatChairs = () => OPPOSITE;
      noBeams(r);
      const mei = await sitter(r, 2, 'Mei');
      mei.cues = [{ t: -9, at: 'me', joy: 0.5 }, { t: 2.9, at: 'row', joy: 0.3 }, { t: 4.5, at: 'me', joy: 0.6 }, { t: 6.9, at: 'me', joy: 0.5 }];
      mei.blinks = [1.2, 2.88, 4.48, 7.4];
      mei.nods = [5.3];
      mei.breath = 4.5;
      mei.round = this.dur;
      r.company = [mei];
    },
    cam(u) {
      const a = Math.sin(u * TAU), b = Math.cos(u * TAU);
      return r.camera.aspect > 1 ? { pos: V(0.35 * a, 2.25, 2.1 - 0.12 * b), look: V(0.05 * a, 0.66, -5.6), fov: 36, right: 0.17 } : { pos: V(0.3 * a, 2.5, 3.4 - 0.15 * b), look: V(0.04 * a, 1.0, -5.6) };
    },
    act(r, _t, _u, s) { hideChair(r); glow(r, 1, s); },
  },
  // The chair opposite you: a friend, then another, each in turn looking up from the table to find you there, and each with a tile
  // of their own set before them. Mei is the last ("If a chair stays empty, I'll take it."). The camera comes slowly nearer, so the
  // cuts are only in who sits there. The lamp goes down at the end and the film begins again.
  club: {
    dur: 10, fov: 40,
    async ready(r) {
      // what shines in the tiles is the studio of the website's turntable, so gold is gold
      const env = studio(r.renderer);
      r.seatChairs = () => OPPOSITE;
      // their tile stands on the wall before them
      const wall = [...r.tiles.values()].map((t: any) => t.group.position).filter((p) => p.z < -2 && Math.abs(p.x) < 0.4), top = Math.max(...wall.map((p) => p.y));
      r.onWall = V(0.02, top + 0.38, wall.reduce((z, p) => z + p.z / wall.length, 0));
      console.log('the wall', JSON.stringify(r.onWall));
      r.friends = [];
      const all = await Promise.all(FRIENDS.map(([, name]) => sitter(r, 2, name)));
      for (const [i, [at, , set, kind]] of FRIENDS.entries()) {
        if (!(await loadBack(set, 60_000))) throw new Error(`the back of ${set} did not come`);
        const tile = new CarvedPieces(CARVED_LOOKS[set], { labels: true, anisotropy: 8, seg: 8 }).tile(kind), place = new THREE.Group();
        tile.traverse((m: any) => { if (!m.isMesh) return; m.castShadow = m.receiveShadow = true; for (const x of [m.material].flat()) { x.envMap = env; x.envMapIntensity = 0.62; } });
        place.add(tile);
        r.scene.add(place);
        const p = all[i], up = at + (i ? 0.3 : 0.45);
        p.cues = [{ t: -9, at: () => place.position, joy: 0.1 }, { t: up, at: 'me', joy: 0.6 }];
        p.blinks = [up - 0.03, up + 1.7];
        if (i === FRIENDS.length - 1) p.nods = [up + 0.9];
        r.friends.push({ at, p, place });
      }
    },
    cam(u) {
      const wide = r.camera.aspect > 1, k = u - 0.5;
      return wide ? { pos: V(0.5 * k, 2.2, 1.5 - 1.1 * k), look: V(0.1 * k, 0.62, -5.6), fov: 32, right: 0.17 } : { pos: V(0.4 * k, 2.3, 1.9 - 1.1 * k), look: V(0.1 * k, 0.08, -5.6), fov: 35 };
    },
    act(r, t, u) {
      hideChair(r);
      glow(r, 1, state);
      const now = r.friends.findLastIndex((f: any) => t >= f.at - 1e-6), { pos } = this.cam(u, t);
      r.friends.forEach(({ p, place }: any, i: number) => {
        p.f.group.visible = place.visible = i === now;
        place.position.copy(r.onWall);
        if (i === now) p.act(t, pos);
      });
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

/** `turn`: which of the opening's turns is played in this room. `who`: the company, "right, opposite, left". */
(window as any).setup = async (name: string, room: string, f = 30, turn = 0, table = 'classic-green', rack = 'rack-table', tiles = 'classic-ivory', who = '') => {
  await loadTileFonts();
  // The carved tiles, as the game itself fetches them before it lays a table: without this it shows the painted ones that stand in for them.
  setTileSet(tiles);
  await primeFaces(true, 60_000);
  shot = SHOTS[name]; fps = f;
  if (name === 'deck' || name === 'last') {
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
  r.company = who ? await company(r, who.split(',').map((w) => w.trim())) : [];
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
  const { pos } = shot.cam((t / shot.dur) % 1, t);
  for (const p of r.company as Sitter[]) p.act(t, pos);
  r.renderer.shadowMap.needsUpdate = true;
  (window as any).__tick(1000 / fps);
  n++;
  return r.renderer.domElement.toDataURL('image/jpeg', q);
};
/** capture.cjs waits for this. */
(window as any).ready = true;
