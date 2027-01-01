// The picture of a player: their own figure's head and shoulders in the lamplight, before the club's green. The table's renderer
// draws it between two of its frames, one at a time, so no second WebGL context is needed; the screens show the flat drawing
// until it is there (ui/face.ts). The ten regulars and the club's members have pictures that were made beforehand.

import * as THREE from 'three';
import { memberPicture } from '../club/roster';
import { FRAMES, lookKey } from '../cosmetics/avatar';
import { castNameFor } from '../cosmetics/cast';
import { castPortrait } from '../cosmetics/castArt';
import { SKIN_TONES, type AvatarSpec } from '../cosmetics/catalog';
import { seatFigure } from './everyone';
import { drawJewelFrame } from './frameArt';
import { TABLE_LIGHT, type PersonFigure } from './people';
import { clubEnvironment } from './room';
import { asset } from './scans';

/** How much of the figure shows: the face, down to the chest, or down to the lap. */
export type Shot = 'face' | 'bust' | 'half';

/** For each, how far under the eyes the picture ends (metres), and how far round and how high the camera stands (degrees). */
export const SHOTS: Record<Shot, { foot: number; round: number; up: number }> = { face: { foot: 0.152, round: 24, up: -1 }, bust: { foot: 0.30, round: 24, up: -1 }, half: { foot: 0.56, round: 20, up: 14 } };
/** How far over the eyes a head of hair or a hat reaches. */
const HIGH: Partial<Record<AvatarSpec['hair'] | NonNullable<AvatarSpec['headwear']>, number>> = { afro: 0.164, topknot: 0.174, ponytail: 0.158, curly: 0.152, fedora: 0.208, beret: 0.158, beanie: 0.158, cap: 0.152, visor: 0.150 };

const deg = Math.PI / 180;
/** The studio's lights: how strong, what colour, how far round and how high (degrees). */
export const STUDIO = { env: 0.9, key: [-16, 38, 1.25], bounce: 1, exposure: 1.3, lights: [[1.7, '#ffcf98', 150, 34], [2.2, '#ffd3a0', -128, 34], [0.45, '#fff0dc', 40, 8]] as [number, string, number, number][] };

class Studio {
  private scene = new THREE.Scene();
  private camera = new THREE.PerspectiveCamera(5, 1, 0.1, 100);
  private lights: THREE.DirectionalLight[] = [];
  /** Whoever was here last: as long as their materials live, the next one needs no new shaders. */
  private last: PersonFigure | null = null;

  constructor(readonly r: THREE.WebGLRenderer) {
    this.scene.background = green();
    for (const [k, colour] of STUDIO.lights) {
      const l = new THREE.DirectionalLight(colour, k);
      this.lights.push(l);
      this.scene.add(l, l.target);
    }
    // What the graphics card held is gone once it has lost everything.
    r.domElement.addEventListener('webglcontextrestored', () => (this.scene.environment = null));
  }

  /** A square picture, `n` dots wide. Null if the figure cannot be had. */
  async shoot(spec: AvatarSpec, shot: Shot, n: number): Promise<HTMLCanvasElement | null> {
    const f = seatFigure(spec), r = this.r;
    try {
      if (!(await f.ready)) return null;
      const s = SHOTS[shot], scene = this.scene, hat = spec.headwear ?? (spec.accessory === 'hat' ? 'fedora' : null);
      scene.environment ??= clubEnvironment(r);
      scene.add(f.group);
      const eye = f.pose([0.05, 0.03], 0.5), m = f.group.children[0].getWorldScale(new THREE.Vector3()).x, top = Math.max(0.137, HIGH[hat ?? spec.hair] ?? 0) + 0.012, tall = (top + s.foot) * m;
      const way = (round: number, up: number) => new THREE.Vector3(Math.sin(round * deg) * Math.cos(up * deg), Math.sin(up * deg), Math.cos(round * deg) * Math.cos(up * deg));
      // A long lens: near ones make noses large.
      const mid = eye.clone().add(new THREE.Vector3(0, ((top - s.foot) / 2) * m, -0.05 * m)), far = 3.2 * m, c = this.camera;
      c.fov = (2 * Math.atan(tall / 2 / far)) / deg;
      c.position.copy(mid).addScaledVector(way(s.round, s.up), far);
      c.lookAt(mid);
      c.updateProjectionMatrix();
      c.updateMatrixWorld();
      // A photographer opens the lens for deep skin; what is behind stays as it is.
      const open = 1 + 0.55 * Math.max(0, 0.62 - new THREE.Color(SKIN_TONES[spec.skin]).convertLinearToSRGB().g);
      scene.backgroundIntensity = 1 / open;
      // Warm light from behind on both sides, and a soft one from the camera's side.
      scene.environmentIntensity = STUDIO.env;
      for (const [i, [k, , round, up]] of STUDIO.lights.entries()) {
        this.lights[i].intensity = k;
        this.lights[i].position.copy(eye).addScaledVector(way(round, up), 10);
        this.lights[i].target.position.copy(eye);
      }
      const to = new THREE.WebGLRenderTarget(n, n, { samples: 4, colorSpace: THREE.SRGBColorSpace, internalFormat: 'RGBA8', generateMipmaps: false });
      // Three.js gives a target the screen's colours only if it takes it for a headset's.
      (to as THREE.WebGLRenderTarget & { isXRRenderTarget: boolean }).isXRRenderTarget = true;
      const dots = new Uint8Array(n * n * 4), lit = TABLE_LIGHT, was = { to: r.getRenderTarget(), exposure: r.toneMappingExposure, lamp: lit.uLamp.value.clone(), colour: lit.uLampColor.value.clone(), bounce: lit.uBounce.value.clone() };
      try {
        r.setRenderTarget(to);
        const made = r.compileAsync(scene, c);
        r.setRenderTarget(was.to);
        await made;
        lit.uLamp.value.copy(eye).addScaledVector(way(STUDIO.key[0], STUDIO.key[1]), 5);
        lit.uLampColor.value.set('#fff3e6').multiplyScalar(2.35 * STUDIO.key[2]);
        lit.uBounce.value.set('#d9cbb0').multiplyScalar(0.5 * STUDIO.bounce);
        r.toneMappingExposure = STUDIO.exposure * open;
        r.setRenderTarget(to);
        r.render(scene, c);
        r.setRenderTarget(was.to);
        r.toneMappingExposure = was.exposure;
        lit.uLamp.value.copy(was.lamp);
        lit.uLampColor.value.copy(was.colour);
        lit.uBounce.value.copy(was.bounce);
        await r.readRenderTargetPixelsAsync(to, 0, 0, n, n, dots);
      } finally {
        r.setRenderTarget(was.to);
        to.dispose();
      }
      // The picture comes upside down.
      const big = canvas(n), g = big.getContext('2d')!, img = g.createImageData(n, n);
      for (let y = 0; y < n; y++) img.data.set(dots.subarray(y * n * 4, (y + 1) * n * 4), (n - 1 - y) * n * 4);
      g.putImageData(img, 0, 0);
      return big;
    } finally {
      this.scene.remove(f.group);
      this.last?.dispose();
      this.last = f;
    }
  }
}

const canvas = (n: number) => {
  const c = document.createElement('canvas');
  c.width = c.height = n;
  return c;
};

/** The green behind everyone, with a ring of the club's fret. */
function green(): THREE.Texture {
  const k = canvas(512), x = k.getContext('2d')!, glow = x.createRadialGradient(280, 215, 20, 256, 256, 360);
  for (const [at, c] of [[0, '#1d4630'], [0.45, '#0f2b1c'], [1, '#07150e']] as const) glow.addColorStop(at, c);
  x.fillStyle = glow;
  x.fillRect(0, 0, 512, 512);
  x.scale(0.5, 0.5);
  x.translate(512, 470);
  x.strokeStyle = 'rgba(214,178,104,.085)';
  x.lineWidth = 5;
  for (const q of [452, 372]) {
    x.beginPath();
    x.arc(0, 0, q, 0, 7);
    x.stroke();
  }
  for (let i = 0; i < 40; i++) {
    x.save();
    x.rotate((i / 40) * 2 * Math.PI);
    x.translate(0, -412);
    x.beginPath();
    for (const [a, e] of [[-27, 26], [-27, -24], [22, -24], [22, 14], [-12, 14], [-12, -8], [8, -8]]) x.lineTo(a, e);
    x.stroke();
    x.restore();
  }
  const t = new THREE.CanvasTexture(k);
  t.colorSpace = THREE.SRGBColorSpace;
  return t;
}

// ------------------------------------------------------------ one at a time

let studio: Studio | null = null;
/** The table lends its renderer. */
export const portraitStudio = (r: THREE.WebGLRenderer) => void (studio = new Studio(r));

interface Job {
  big: Promise<HTMLCanvasElement | null>;
  /** Everyone who asked, and whether they still want it. */
  wanted: (() => boolean)[];
  done?: boolean;
}
/** A picture drawn now, whatever there is already (perf/members.cjs). */
export const fresh = (spec: AvatarSpec, shot: Shot, n: number) => studio!.shoot(spec, shot, n);

/** Pictures without a frame, as they were drawn: a shelf of frames shows the same face many times. */
const jobs = new Map<string, Job>();
/** Finished pictures. */
const urls = new Map<string, string>();
let queue: Promise<unknown> = Promise.resolve();

const dotsFor = (size: number) => Math.min(1080, Math.round(size * Math.max(2, Math.min(3, window.devicePixelRatio || 1))));
const named = (spec: AvatarSpec, size: number, shot: Shot) => `${shot}|${dotsFor(size)}|${spec.frame}|${lookKey(spec)}`;

/** The members' faces by id, as pictures in one file: a list of the club shows many of them at once. */
let members: Promise<unknown> | null = null, faces: Record<string, string> = {};
const memberFaces = () =>
  (members ??= fetch(asset('models/people', 'members.json'))
    .then((r) => r.json())
    .then((all) => (faces = all))
    .catch(() => (members = null)));

/** A face that was drawn beforehand, without its frame: one of the ten, or a member of the club once their file is here. */
function drawn(spec: AvatarSpec, shot: Shot): string | null {
  if (shot !== 'face') return null;
  const name = castNameFor(spec), id = name ? null : memberPicture(spec);
  return name ? castPortrait(name) : (id && faces[id]) || null;
}
const plain = (spec: AvatarSpec) => !FRAMES[spec.frame];

/** A picture that is there already, else null. */
export const portraitNow = (spec: AvatarSpec, size: number, shot: Shot = 'face'): string | null => (plain(spec) && drawn(spec, shot)) || urls.get(named(spec, size, shot)) || null;

const loaded = (url: string) =>
  new Promise<HTMLImageElement | null>((ok) => {
    const img = new Image();
    img.onload = () => ok(img);
    img.onerror = () => ok(null);
    img.src = url;
  });

/** A picture, `size` wide on the screen. Null where it cannot be drawn, or when nobody wants it any more once its turn comes. */
export async function portraitOf(spec: AvatarSpec, size: number, shot: Shot = 'face', wanted = () => true): Promise<string | null> {
  if (shot === 'face' && !castNameFor(spec) && memberPicture(spec)) await memberFaces();
  const there = portraitNow(spec, size, shot), file = there ? null : drawn(spec, shot), face = file && (await loaded(file));
  if (there) return there;
  if (face) return keep(spec, size, shot, face);
  if (!studio) return null;
  // Hair that is thinner than a dot needs many dots to come out even in a small picture.
  const n = dotsFor(size) > 300 ? 1024 : 512, key = `${shot}|${n}|${lookKey(spec)}`;
  let job = jobs.get(key);
  if (job) job.wanted.push(wanted);
  else {
    const mine: Job = { wanted: [wanted], big: queue.then(() => turn(mine, spec, shot, n)) };
    mine.big.then((big) => (big ? (mine.done = true) : jobs.delete(key)));
    jobs.set(key, (job = mine));
    queue = mine.big;
  }
  const big = await job.big;
  if (!big) return null;
  return keep(spec, size, shot, big);
}

/** Put the frame round a face, and remember the picture. */
function keep(spec: AvatarSpec, size: number, shot: Shot, face: HTMLCanvasElement | HTMLImageElement): string {
  const name = named(spec, size, shot), url = urls.get(name) ?? framed(face, spec.frame, dotsFor(size)).toDataURL('image/webp', 0.92);
  urls.set(name, url);
  for (const k of urls.keys()) if (urls.size > 120) urls.delete(k);
  return url;
}

async function turn(job: Job, spec: AvatarSpec, shot: Shot, n: number): Promise<HTMLCanvasElement | null> {
  // Let the table and the page have their frame first.
  await new Promise((ok) => setTimeout(ok, 16));
  if (!job.wanted.some((w) => w())) return null;
  // What was drawn before makes room.
  const done = [...jobs].filter(([, j]) => j.done);
  for (const [k] of done.slice(0, Math.max(0, done.length - 5))) jobs.delete(k);
  return studio!.shoot(spec, shot, n).catch((e) => (console.warn('portrait', e), null));
}

/** The round picture, and its frame as a piece of jewellery (frameArt.ts). */
function framed(big: HTMLCanvasElement | HTMLImageElement, id: string, px: number): HTMLCanvasElement {
  const out = canvas(px), g = out.getContext('2d')!, frame = FRAMES[id], C = px / 2;
  // Room outside the ring for the Master's crown, the laurel and the season stone.
  const R = (frame ? (/^frame-(master|champion|season-|rank-)/.test(id) ? 0.395 : 0.42) : 0.5) * px;
  g.imageSmoothingQuality = 'high';
  g.save();
  g.beginPath();
  g.arc(C, C, R, 0, Math.PI * 2);
  g.clip();
  g.drawImage(big, C - R, C - R, R * 2, R * 2);
  g.restore();
  if (frame) drawJewelFrame(g, id, frame, C, R, px);
  return out;
}
