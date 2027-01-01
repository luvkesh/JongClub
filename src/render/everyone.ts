// Everyone at the club who has no figure of their own: you, the members and people online. A figure is put together from parts
// (scripts/blender/people/wardrobe.py, in public/models/people/parts): one of two bodies with the face that was chosen, its hair,
// clothes, hat, glasses and jewellery. Hair, skin and cloth are dyed here, so one file does for every colour.

import * as THREE from 'three';
import { lookKey } from '../cosmetics/avatar';
import { EYE_COLORS, type AvatarSpec } from '../cosmetics/catalog';
import { bytes, octets } from './packed';
import { built, coils, dots, get, jumper, moves, PersonFigure, picture, raw, regular, silk, smiling, suit, wool, type Cloth, type Look, type PartFile, type Person, type Raw, type Wear } from './people';

export type Build = 'she' | 'he';
type V3 = [number, number, number];

// ------------------------------------------------------------ which parts a look is made of

const LONGER = new Set<AvatarSpec['hair']>(['long', 'bun', 'bob', 'wavy', 'ponytail', 'braids']);
const HAIR = new Set<string>([...LONGER, 'short', 'shaved', 'sidepart', 'slicked', 'buzz', 'curly', 'afro', 'topknot']);
const OUTFIT = new Set<string>(['qipao', 'suit', 'kimono', 'blazer', 'kandura', 'sweater']);
const HAT = new Set<string>(['fedora', 'cap', 'beanie', 'beret', 'visor']);
const GLASSES = new Set<string>(['glasses', 'sunglasses', 'round']);
const BEARD = new Set<string>(['stubble', 'moustache', 'goatee', 'beard']);
const colour = (c: string | undefined) => (/^#[0-9a-f]{6}$/i.test(c ?? '') ? c : undefined);
/** A look of which there is every part: one that comes from another device can name things that this one has never heard of. */
export const known = (a: AvatarSpec): AvatarSpec => ({
  ...a,
  skin: Number.isInteger(a.skin) && a.skin >= 0 && a.skin < 12 ? a.skin : 1,
  hairColor: colour(a.hairColor) ?? '#1b1715',
  outfitColor: colour(a.outfitColor) ?? '#1f3b33',
  eyeColor: colour(a.eyeColor),
  wearColor: colour(a.wearColor),
  hair: HAIR.has(a.hair) ? a.hair : 'short',
  outfit: OUTFIT.has(a.outfit) ? a.outfit : 'blazer',
  headwear: HAT.has(a.headwear ?? '') ? a.headwear : undefined,
  eyewear: GLASSES.has(a.eyewear ?? '') ? a.eyewear : undefined,
  facialHair: BEARD.has(a.facialHair ?? '') ? a.facialHair : undefined,
});

/** Which of the two bodies a look is worn by. */
export function buildOf(a: AvatarSpec): Build {
  if (a.build === 'she' || a.build === 'he') return a.build;
  if (a.facialHair && a.facialHair !== 'none') return 'he';
  if (a.outfit === 'kandura') return 'he';
  if (a.outfit === 'qipao' || a.accessory === 'earrings' || a.accessory === 'pearls') return 'she';
  return LONGER.has(a.hair) ? 'she' : 'he';
}

/** Styles that fall from a parting; the others are the same whichever side it is on. */
const PARTED: Partial<Record<AvatarSpec['hair'], ('left' | 'centre')[]>> = { short: ['left'], sidepart: ['left', 'centre'], wavy: ['left', 'centre'], bob: ['left', 'centre'], long: ['left', 'centre'], ponytail: ['left', 'centre'] };

/** Where the hair parts when nobody has said so. */
export const partOf = (a: AvatarSpec): NonNullable<AvatarSpec['hairPart']> => a.hairPart ?? (a.hair === 'bob' || a.hair === 'long' ? 'centre' : 'left');

/** The file of a hair style, and whether it is worn the other way round. */
function locks(a: AvatarSpec): { file: string | null; mirror: boolean } {
  if (a.hair === 'shaved') return { file: null, mirror: false };
  const sides = PARTED[a.hair], part = partOf(a);
  if (!sides) return { file: a.hair, mirror: false };
  return { file: `${a.hair}-${part === 'centre' && sides.includes('centre') ? 'centre' : 'left'}`, mirror: part === 'right' };
}

/** Long hair is cut to lie on a jacket; these lie closer, or stand wider. */
const LIES: Partial<Record<AvatarSpec['outfit'], string>> = { qipao: 'lie-close', sweater: 'lie-close', kimono: 'lie-wide', kandura: 'lie-wide' };

const hatOf = (a: AvatarSpec) => a.headwear ?? (a.accessory === 'hat' ? 'fedora' : null);
const glassesOf = (a: AvatarSpec) =>
  a.accessory === 'glasses' || a.accessory === 'aviators' || a.accessory === 'pixel' ? a.accessory : a.eyewear === 'glasses' ? 'acetate' : a.eyewear ?? null;
const dark = (a: AvatarSpec) => glassesOf(a) === 'sunglasses' || glassesOf(a) === 'aviators';

// ------------------------------------------------------------ colours

const rgb = (c: string): V3 => [1, 3, 5].map((i) => parseInt(c.slice(i, i + 2), 16)) as V3;
const times = (c: string, k: number) => `#${rgb(c).map((v) => Math.round(Math.max(0, Math.min(255, v * k))).toString(16).padStart(2, '0')).join('')}`;
const light = (c: string) => (([r, g, b]) => (0.3 * r + 0.59 * g + 0.11 * b) / 255)(rgb(c));
const mix = (a: number, b: number, t: number) => a + (b - a) * t;

/** Cut so short that the roots show everywhere. */
const CROPPED = new Set<AvatarSpec['hair']>(['short', 'sidepart', 'buzz', 'shaved']);

/** A colour with some of its strength taken out. */
const calm = (c: string, k: number) => `#${rgb(c).map((v) => Math.round(mix(v, light(c) * 255, k)).toString(16).padStart(2, '0')).join('')}`;

/** A hair colour as the locks wear it: darker where they grow, with lighter ones among them. Fair hair shines less. Red is never as red as its name. */
function dyed(name: string, cropped: boolean): Pick<Look, 'hair' | 'roots' | 'streak' | 'shine'> {
  const [r, , b] = rgb(name), c = calm(name, 0.34 * Math.min(1, Math.max(0, (r - b - 50) / 60))), l = light(c);
  return { hair: times(c, mix(1.05, 0.86, l)), roots: times(c, cropped ? mix(0.62, 0.96, l) : mix(0.44, 0.82, l)), streak: times(c, mix(1.7, 1.02, Math.sqrt(l))), shine: mix(0.62, 0.42, l) };
}

/** An iris is never as bright as its name: blue and green are mixed with grey, and all of them lie in the lids' shade. */
const eye = (c: string) => {
  const g = light(c) * 255, k = mix(1, 0.72, Math.min(1, light(c) * 2.4));
  return `#${rgb(c).map((v) => Math.round(mix(v, g, 0.3) * k).toString(16).padStart(2, '0')).join('')}`;
};

const COTTON = (dye: string): Cloth => ({ dye, weave: 'twill', fine: 90, nap: 0.25, rough: 0.82 });
const SATIN = (dye: string): Cloth => ({ dye, weave: 'twill', fine: 120, nap: 0.5, rough: 0.34 });
const HATS: Record<NonNullable<AvatarSpec['headwear']>, Partial<Cloth>> = { fedora: { weave: 'felt', fine: 34, nap: 0.8 }, beret: { weave: 'felt', fine: 34, nap: 0.9 }, cap: { weave: 'twill', fine: 40, nap: 0.35 }, visor: { weave: 'twill', fine: 40, nap: 0.3 }, beanie: { weave: 'rib', fine: 15, nap: 0.9 } };

function clothes(a: AvatarSpec): Partial<Record<Wear, Cloth>> {
  const c = a.outfitColor || '#1f3b33', l = light(c), hat = hatOf(a), top: Partial<Record<Wear, Cloth>> = hat ? { hat: { dye: hat === 'fedora' ? '#332b25' : a.wearColor ?? '#3a332c', ...HATS[hat] } } : {};
  // Gold on deep colours; on gold itself and on pale silk, a deep red.
  const edge = l > 0.42 ? '#6d1f1b' : '#b08a45';
  switch (a.outfit) {
    case 'suit':
      return { ...suit(c, l > 0.5 ? '#16161a' : times(c, 0.75)), turn: SATIN(times(c, l > 0.5 ? 0.96 : 0.8)), tie: SATIN(l > 0.5 ? '#16161a' : times(c, 0.75)), button: { dye: times(c, 0.8), rough: 0.3 }, ...top };
    case 'kimono':
      return { ...silk(c, times(c, 0.78), edge), main: { dye: c, weave: 'twill', fine: 66, nap: 0.45, rough: 0.6 }, legs: { dye: c, weave: 'twill', fine: 66, rough: 0.6 }, ...top };
    case 'qipao':
      return { ...silk(c, c, edge), main: { dye: c, weave: 'brocade', fine: 7.4, nap: 0.6, rough: 0.46 }, turn: { dye: c, weave: 'twill', fine: 90, nap: 0.6, rough: 0.42 }, band: { dye: edge, weave: 'twill', fine: 120, rough: 0.34, nap: 0.4 }, legs: { dye: times(c, 0.8), weave: 'twill', fine: 66, rough: 0.5 }, ...top };
    case 'kandura': {
      // Pressed white cotton, or another light colour.
      const w = l > 0.7 ? c : '#f2efe8';
      return { main: COTTON(w), turn: COTTON(w), rib: COTTON(w), legs: COTTON(w), tie: { dye: times(w, 0.95), weave: 'rib', fine: 60, rough: 0.5, nap: 0.4 }, button: { dye: times(w, 0.92), rough: 0.3 }, ...top };
    }
    case 'sweater':
      return { ...jumper(c, 'knit', 12), tee: { dye: l > 0.7 ? '#dfe5ec' : '#eceae4', weave: 'twill', fine: 90, nap: 0.2, rough: 0.8 }, ...top };
    default:
      return { ...wool(c), ...top };
  }
}

function lookOf(a: AvatarSpec, lips: number): Look {
  return { ...dyed(a.hairColor || '#1b1715', CROPPED.has(a.hair)), iris: eye(a.eyeColor ?? EYE_COLORS[0]), lips, smile: 0.32, open: a.eyes === 'narrow' || a.eyes === 'hooded' ? 0.68 : a.eyes === 'round' ? 0.86 : 0.8, wear: clothes(a), tint: dark(a) ? 0.93 : undefined };
}

// ------------------------------------------------------------ files

interface File {
  name: string;
  step: number;
  parts: (PartFile & { shapes?: Record<string, [at: number, count: number]> } & { name: PartFile['name'] | 'pearls' })[];
  data: string;
  /** How light falls on the body's skin with this on: how open, how much of the lamp, and (clothes) which corners show. */
  skin?: [at: number, count: number];
  /** Where a hat sits. */
  rim?: { at: V3; up: V3 };
  /** Its places reach onto the sheet of curls. */
  curly?: boolean;
  /** A beard: the corner of the skin that each of its corners goes with, in two bytes. */
  root?: [at: number, count: number];
}
interface BodyFile extends File {
  eyes: Person['eyes'];
  pivot: V3;
  /** How far lids of another shape close. */
  close: Record<string, number>;
  /** The corner on the other side of each corner of the skin, in two bytes. */
  mirror: [at: number, count: number];
}
interface Loaded<F extends File = File> {
  file: F;
  buf: Uint8Array;
}
const PARTS = 'parts/';
const files = new Map<string, Promise<unknown>>();
/** What was read lately stays in memory: enough for four people who have nothing in common. The browser keeps the files themselves. */
function once<T>(key: string, make: () => Promise<T>): Promise<T> {
  let p = files.get(key) as Promise<T> | undefined;
  if (p) files.delete(key);
  else (p = make()).catch(() => files.get(key) === p && files.delete(key));
  files.set(key, p);
  for (const k of files.keys()) if (files.size > 32) files.delete(k);
  return p;
}
const part = <F extends File = File>(name: string) =>
  once(name, () =>
    get(`${PARTS}${name}.json`)
      .then((r) => r.json() as Promise<F>)
      .then((file): Loaded<F> => {
        const buf = bytes(file.data);
        file.data = '';
        return { file, buf };
      }),
  );

interface Index {
  /** Where each grey picture stands in the sheet, where it goes on the skin, and how high it is. */
  marks: Record<string, [from: number, to: number, high: number]>;
  lips: number[];
}
const index = () => once('index', () => get(`${PARTS}wardrobe.json`).then((r) => r.json() as Promise<Record<Build, Index>>));
/** One grey picture's dots. */
const grey = (name: string) =>
  once(name, () =>
    picture(`${PARTS}${name}.webp`).then((img) => {
      const a = dots(img), out = new Uint8Array(a.length / 4);
      for (let i = 0; i < out.length; i++) out[i] = a[i * 4];
      return out;
    }),
  );

// ------------------------------------------------------------ the skin

/** What a head is painted with where its hair grows. */
const groundOf = ({ hair, hairPart }: AvatarSpec) =>
  hair === 'buzz' || hair === 'shaved' ? 'scalp-short' : hair === 'slicked' || hair === 'bun' || hair === 'topknot' || (hair === 'ponytail' && hairPart === 'centre') ? 'scalp-back' : 'scalp-down';

/** A skin with its brows, the ground of its hair and a beard's shadow, in the colours of the look. */
async function painted(who: Build, a: AvatarSpec, look: Look): Promise<THREE.DataTexture> {
  const [base, relief, sheet, list] = await Promise.all([picture(`${PARTS}${who}-skin-${a.skin}.webp`), grey(`${who}-relief`), grey(`${who}-marks`), index()]);
  const w = base.width, px = dots(base), marks = list[who].marks, hair = a.hairColor || '#1b1715', l = light(hair), brow = rgb(times(hair, mix(1.0, 0.62, l))), root = rgb(look.roots);
  for (let i = 0; i < w * w; i++) px[i * 4 + 3] = relief[i];
  /** `k` is how strong the colour is, and `high` how much its hairs stand up. */
  const lay = (name: string, [r, g, b]: V3, k: number, high: number) => {
    const m = marks[name];
    if (!m) return;
    for (let i = m[0] * w, j = m[1] * w * 4, end = (m[0] + m[2]) * w; i < end; i++, j += 4) {
      const t = (sheet[i] / 255) * k;
      if (t < 0.01) continue;
      px[j] += (r - px[j]) * t;
      px[j + 1] += (g - px[j + 1]) * t;
      px[j + 2] += (b - px[j + 2]) * t;
      px[j + 3] = Math.min(255, px[j + 3] + high * t);
    }
  };
  const ground = groundOf(a);
  if (ground === 'scalp-short') lay(ground, rgb(times(hair, a.hair === 'buzz' ? mix(0.85, 0.80, l) : mix(0.85, 0.62, l))), a.hair === 'buzz' ? 0.94 : 0.40, 16);
  else lay(ground, root, 1, 0);
  lay(`brows-${a.brows ?? 'soft'}`, brow, 0.96, 36);
  const f = a.facialHair ?? 'none';
  if (f !== 'none') lay(`shadow-${f}`, rgb(times(hair, f === 'stubble' ? mix(0.9, 0.7, l) : mix(0.7, 0.66, l))), f === 'stubble' ? 0.56 : 0.96, f === 'stubble' ? 20 : 0);
  const t = new THREE.DataTexture(new Uint8Array(px), w, base.height, THREE.RGBAFormat);
  t.colorSpace = THREE.SRGBColorSpace;
  t.minFilter = THREE.LinearMipmapLinearFilter;
  t.magFilter = THREE.LinearFilter;
  t.generateMipmaps = true;
  t.anisotropy = 8;
  t.needsUpdate = true;
  return t;
}

// ------------------------------------------------------------ putting a figure together

const add = (to: Int16Array, by: Int16Array, k = 1, wide = 4) => {
  for (let i = 0, n = by.length / 4; i < n; i++) for (let c = 0; c < 3; c++) to[i * wide + c] += by[i * 4 + c] * k;
};

/** Several parts as one: one draw, one material. */
function joined(list: Raw[]): Raw {
  const n = list.reduce((s, r) => s + r.n, 0), m = list.reduce((s, r) => s + r.index.length, 0), face = list.some((r) => r.blink.length);
  const out: Raw = { n, places: new Int16Array(n * 3), normal: new Int8Array(n * 4), uv: new Float32Array(n * 2), mix: new Uint8Array(n * 4), index: n < 65536 ? new Uint16Array(m) : new Uint32Array(m), blink: new Int16Array(face ? n * 4 : 0), joy: new Int16Array(face ? n * 4 : 0) };
  let v = 0, t = 0;
  for (const r of list) {
    out.places.set(r.places, v * 3);
    out.normal.set(r.normal, v * 4);
    out.uv.set(r.uv, v * 2);
    out.mix.set(r.mix, v * 4);
    if (r.blink.length) out.blink.set(r.blink, v * 4);
    if (r.joy.length) out.joy.set(r.joy, v * 4);
    for (let i = 0; i < r.index.length; i++) out.index[t + i] = r.index[i] + v;
    v += r.n;
    t += r.index.length;
  }
  return out;
}

/** The other way round. */
function turned(r: Raw) {
  for (let i = 0; i < r.n; i++) {
    r.places[i * 3] *= -1;
    r.normal[i * 4] *= -1;
  }
  for (let i = 0; i < r.index.length; i += 3) [r.index[i], r.index[i + 1]] = [r.index[i + 1], r.index[i]];
}

/** The lamp as the figure sees it, in metres. */
const LAMP: V3 = [0, 1.95, 1.925];
/** How far a hat reaches: all round, and in front of the forehead. */
const BRIM: Record<string, [round: number, front: number]> = { fedora: [0.155, 0.155], beret: [0.125, 0.125], beanie: [0.098, 0.098], cap: [0.098, 0.168], visor: [0, 0.168] };

/** Hair under a hat lies in its shadow. */
function shaded(r: Raw, step: number, hat: string, { at, up }: { at: V3; up: V3 }) {
  const [round, front] = BRIM[hat] ?? [0.1, 0.1];
  for (let i = 0; i < r.n; i++) {
    const p = [0, 1, 2].map((c) => r.places[i * 3 + c] * step), h = [0, 1, 2].reduce((s, c) => s + (p[c] - at[c]) * up[c], 0);
    if (h > 0) continue;
    const d = LAMP.map((v, c) => v - p[c]), k = -h / [0, 1, 2].reduce((s, c) => s + d[c] * up[c], 0), x = p[0] + d[0] * k - at[0], z = p[2] + d[2] * k - at[2], far = Math.hypot(x, z), reach = z > 0 && Math.abs(x) < 0.078 ? front : round;
    const gone = Math.min(1, Math.max(0, (reach + 0.012 - far) / 0.024));
    r.mix[i * 4 + 1] *= 1 - 0.88 * gone;
    r.mix[i * 4] *= 1 - 0.35 * gone;
  }
}

export async function assemble(a: AvatarSpec, who: Build): Promise<Person> {
  const style = locks(a), hat = hatOf(a), eyewear = glassesOf(a), beard = a.facialHair && a.facialHair !== 'none' && a.facialHair !== 'stubble' ? a.facialHair : null;
  const or = <T>(name: string | null | undefined, f: (n: string) => Promise<T>) => (name ? f(name) : Promise.resolve(null));
  const named = (n: string) => part(`${who}-${n}`), list = await index(), dress = lookOf(a, list[who].lips[a.skin]);
  const [body, outfit, hair, cap, frames, whiskers, drops, fan, skin, sheet] = await Promise.all([
    part<BodyFile>(`${who}-body`), named(a.outfit), or(style.file && `hair-${style.file}`, named), or(hat, named), or(eyewear, named), or(beard, named),
    or(a.accessory === 'earrings' ? 'earrings' : null, named), or(a.accessory === 'fan' ? 'fan' : null, named), painted(who, a, dress), grey(`${who}-marks`),
  ]);
  const { file, buf } = body, step = file.step, find = (l: Loaded, name: string) => l.file.parts.find((p) => p.name === name)!, read = (l: Loaded, name: string) => raw(l.buf, find(l, name) as PartFile);
  const chosen = [`face-${a.face}`, `eyes-${a.eyes}`, `nose-${a.nose}`, `lips-${a.lips}`], close = file.close[`eyes-${a.eyes}`] ?? 1;
  /** Move a part as the face that was chosen moves it. */
  const shape = (r: Raw, l: Loaded, name: string) => {
    const s = (find(l, name) as File['parts'][number]).shapes ?? {}, by = new Int16Array(r.n * 4);
    for (const k of chosen) if (s[k]) add(by, moves(l.buf, r.n, s[k]));
    return by;
  };
  // The skin: its face, what of it shows, and the light that hair, hat and clothes leave it.
  const S = read(body, 'skin'), by = shape(S, body, 'skin');
  if (by.some((v) => v)) {
    S.normal = smiling(S.places, by, S.normal, S.index);
    add(S.places, by, 1, 3);
  }
  if (close !== 1) for (let i = 0; i < S.blink.length; i++) S.blink[i] *= close;
  const worn = octets(outfit.buf, outfit.file.skin![0], S.n, 3);
  for (let i = 0; i < S.n; i++) for (const c of [0, 1]) S.mix[i * 4 + c] = worn[i * 3 + c];
  const other = octets(buf, file.mirror[0], S.n, 2);
  // Light finds its way through fair hair, and through short hair most of all; under white hair it is nowhere dark. Least of all
  // where that hair grows: what shows of the head between white locks is nearly as light as they are.
  const fair = light(a.hairColor || '#1b1715'), through = fair * (CROPPED.has(a.hair) ? 0.75 : 0.3), [from, to, high] = list[who].marks[groundOf(a)], w = 1024, bare = 0.92 * Math.min(1, Math.max(0, (fair - 0.3) / 0.5));
  const grows = (i: number) => {
    const x = Math.min(w - 1, Math.floor(S.uv[i * 2] * w)), y = Math.floor(S.uv[i * 2 + 1] * w) - to;
    return y < 0 || y >= high ? 0 : sheet[(from + y) * w + x] / 255;
  };
  for (const [l, mirror, clear] of [[hair, style.mirror, through], [cap, false, 0]] as const) {
    if (!l?.file.skin) continue;
    const dim = octets(l.buf, l.file.skin[0], S.n, 2);
    for (let i = 0; i < S.n; i++) {
      const j = mirror ? other[i * 2] | (other[i * 2 + 1] << 8) : i, least = l === hair ? Math.max(0.65 * fair * fair, bare * grows(i)) : 0;
      for (const c of [0, 1]) S.mix[i * 4 + c] *= Math.max(mix(dim[j * 2 + c] / 255, 1, clear), least);
    }
  }
  const shows = [];
  for (let i = 0; i < S.index.length; i += 3) if (worn[S.index[i] * 3 + 2] && worn[S.index[i + 1] * 3 + 2] && worn[S.index[i + 2] * 3 + 2]) shows.push(S.index[i], S.index[i + 1], S.index[i + 2]);
  S.index = Uint16Array.from(shows);
  // Hair, the lashes and a beard.
  const H: Raw[] = [];
  if (hair) {
    const r = read(hair, 'hair'), sets = (find(hair, 'hair') as File['parts'][number]).shapes ?? {}, press = sets[hat === 'visor' ? 'hat-band' : 'hat-full'], lie = sets[LIES[a.outfit] ?? ''];
    if (lie) add(r.places, moves(hair.buf, r.n, lie), 1, 3);
    if (hat && press) add(r.places, moves(hair.buf, r.n, press), 1, 3);
    if (style.mirror) turned(r);
    if (hat && cap?.file.rim) shaded(r, step, hat, cap.file.rim);
    H.push(r);
  }
  const fringe = read(body, 'hair');
  add(fringe.places, shape(fringe, body, 'hair'), 1, 3);
  if (close !== 1) for (let i = 0; i < fringe.blink.length; i++) fringe.blink[i] *= close;
  H.push(fringe);
  if (whiskers) {
    const r = read(whiskers, 'hair'), root = octets(whiskers.buf, whiskers.file.root![0], r.n, 2);
    for (let i = 0; i < r.n; i++) {
      const j = root[i * 2] | (root[i * 2 + 1] << 8);
      for (let c = 0; c < 3; c++) {
        r.places[i * 3 + c] += by[j * 4 + c];
        r.joy[i * 4 + c] = S.joy[j * 4 + c];
      }
    }
    H.push(r);
  }
  // Everything that is worn.
  const C = [read(outfit, 'cloth')];
  if (a.accessory === 'pearls') C.push(read(outfit, 'pearls'));
  for (const l of [cap, frames, drops, fan]) if (l) C.push(read(l, 'cloth'));
  const shade = [read(outfit, 'shade')];
  if (fan) shade.push(read(fan, 'shade'));
  const parts: [PartFile['name'], Raw][] = [['skin', S], ['eyes', read(body, 'eyes')], ['hair', joined(H)], ['cloth', joined(C)], ['shade', joined(shade)]];
  if (frames && find(frames, 'lens')) parts.push(['lens', read(frames, 'lens')]);
  return { name: who, eyes: file.eyes, pivot: file.pivot, shut: false, step, skin, look: dress, coils: hair?.file.curly ? await coils() : undefined, parts: parts.map(([name, r]) => ({ name, geo: built(name, r, step) })) };
}

// ------------------------------------------------------------ figures

interface Kept {
  made: Promise<Person>;
  uses: number;
}
/** Figures made lately: a player who sits down again, or whose look comes up in a list again, is not made anew. */
const kept = new Map<string, Kept>();
const KEEP = 3;

function tidy() {
  const idle = [...kept].filter(([, k]) => !k.uses);
  for (const [key, k] of idle.slice(0, Math.max(0, idle.length - KEEP))) {
    kept.delete(key);
    k.made.then((person) => {
      person.skin.dispose();
      for (const p of person.parts) p.geo.dispose();
    }, () => undefined);
  }
}

/** The figure for a seat. */
export const seatFigure = (a: AvatarSpec): PersonFigure => regular(a) ?? dressed(a);

/** A figure for any look. */
export function dressed(look: AvatarSpec): PersonFigure {
  const a = known(look), who = buildOf(a), key = who + lookKey(a);
  let k = kept.get(key);
  if (k) kept.delete(key);
  else {
    k = { made: assemble(a, who), uses: 0 };
    k.made.catch(() => kept.delete(key));
  }
  kept.set(key, k);
  k.uses++;
  const mine = k;
  return new PersonFigure(a, k.made, lookOf(a, 2), () => {
    mine.uses--;
    tidy();
  });
}
