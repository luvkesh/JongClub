// Carved tile faces. A carved set has no painted pictures: scripts/tiles/masters.py stores each face as a
// map of distances to the nearest cut edge (public/tilesets/carved), from which the edge, the groove and its
// light are worked out at any size and in any inks. This file loads the maps, lays a face out for the
// player's label options, and draws it flat for the interface; carvedTiles.ts shades the same maps in 3D,
// so a tile looks the same on the table, in the menus and in a mini-game.

import { ANIMAL_BASE, FLOWER_BASE, FLOWER_JOKER, TILE_KIND_COUNT, WINDS, flowerNumber, isAnimal, isFlower, isJoker, isTypedJoker, rankOf, suitOf } from '../engine/tiles';
import { CORNER_CELLS, FACE_BOXES } from './carvedCells.gen';
import { CARVED_LOOKS, backCells, type CarvedLook } from './carvedLooks';
import { canRead } from './readback';
import { DRAGON_INDEX, FACE_ACCESS, tileIndex, type SuitMark } from './tileAccess';

/** Texels of one face's cut map, and of its far map and ink map (half the size). */
export const CUT_W = 384,
  CUT_H = 512,
  FAR_W = 192,
  FAR_H = 256;
/** Distances the cut map can hold, in its own texels: outside the edge (negative) to inside. */
export const CUT_MIN = -6,
  CUT_SPAN = 18;
/** The part of a tile's front the face covers, in tile units (tileShape.ts TW x TH is the whole front). */
export const CARVE_W = 0.255,
  CARVE_H = 0.34;

/** Inks in the order the maps store them. */
export const INK_KEYS = ['ink', 'red', 'green', 'blue'] as const;
type InkId = 0 | 1 | 2 | 3;
const INK_ID: Record<(typeof INK_KEYS)[number], InkId> = { ink: 0, red: 1, green: 2, blue: 3 };

/** The tile sets that are carved. A set without a look keeps its painted faces (tileFaces.ts). */
const CARVED_SETS = new Set(Object.keys(CARVED_LOOKS));

interface Masters {
  /** Four sheets of 4 x 4 faces (1536 x 2048); the last holds the corner cells under its first row. */
  cut: Uint8Array[];
  /** The same sheets at half size, two by two (1536 x 2048): how much of each texel the heavier far cut covers. */
  far: Uint8Array;
  /** Which ink each half-size texel belongs to. */
  inks: Uint8Array;
}
const SHEET_W = 1536;
let masters: Masters | null = null;

/** Whether the maps are loaded. */
export const carvedReady = () => masters !== null;
/** Whether a set is drawn carved (and its maps are here). */
export const isCarved = (setId: string) => masters !== null && CARVED_SETS.has(setId);
/** Whether a set is meant to be carved, loaded or not. */
export const wantsCarved = (setId: string) => CARVED_SETS.has(setId);

const url = (file: string) => {
  try {
    return new URL(`tilesets/carved/${file}`, document.baseURI).href;
  } catch {
    return `tilesets/carved/${file}`;
  }
};

/** One grey picture as bytes, exactly as stored (no colour management, no alpha). */
const bytes = async (file: string) => (await picture(file)).data;

async function picture(file: string): Promise<{ data: Uint8Array; w: number }> {
  if (!canRead()) throw new Error('this browser does not let a page read pictures');
  const res = await fetch(url(file));
  if (!res.ok) throw new Error(`${file}: ${res.status}`);
  const blob = await res.blob();
  let src: ImageBitmap | HTMLImageElement;
  try {
    src = await createImageBitmap(blob, { colorSpaceConversion: 'none', premultiplyAlpha: 'none' });
  } catch {
    // Browsers that know no options, or no WebP here: an ordinary picture element decodes it too.
    const im = new Image();
    im.src = URL.createObjectURL(blob);
    await im.decode();
    URL.revokeObjectURL(im.src);
    src = im;
  }
  const c = document.createElement('canvas');
  c.width = src.width;
  c.height = src.height;
  const g = c.getContext('2d', { willReadFrequently: true })!;
  g.drawImage(src, 0, 0);
  if ('close' in src) src.close();
  const px = g.getImageData(0, 0, c.width, c.height).data;
  const out = new Uint8Array(c.width * c.height);
  for (let i = 0, j = 0; i < out.length; i++, j += 4) out[i] = px[j];
  const w = c.width;
  c.width = c.height = 0;
  return { data: out, w };
}

/** An ink number from the shade it is stored as. */
const inkOf = (v: number) => Math.max(0, Math.min(3, Math.round((v - 24) / 64)));

let loading: Promise<boolean> | null = null;
/**
 * Loads the cut maps (once). Resolves false when they cannot be had in time (the single-file build, a broken
 * connection): the set is then drawn with its painted faces, and a later call tries again.
 */
export function loadCarved(timeoutMs = 6000): Promise<boolean> {
  if (masters) return Promise.resolve(true);
  loading ??= Promise.all([bytes('cut-0.webp'), bytes('cut-1.webp'), bytes('cut-2.webp'), bytes('cut-3.webp'), bytes('far.webp'), bytes('inks.webp')])
    .then(([a, b, c, d, far, inks]) => {
      for (let i = 0; i < inks.length; i++) inks[i] = inkOf(inks[i]);
      masters = { cut: [a, b, c, d], far, inks };
      return true;
    })
    .catch(() => {
      loading = null;
      return false;
    });
  return Promise.race([loading, new Promise<boolean>((r) => setTimeout(() => r(masters !== null), timeoutMs))]);
}

// ------------------------------------------------------------ a set's own back

/**
 * A set's back (scripts/tiles/backs.py), as many tiles wide as its picture is long: the distances, and under them the
 * heavier drawing's cover. Classic Ivory's lotus comes with the faces, and stands in while a set's own is not here.
 */
interface Back {
  /** The width of `sheet` (CUT_W a tile) and of `inks` (FAR_W a tile). */
  w: number;
  sheet: Uint8Array;
  inks: Uint8Array;
}
const backs = new Map<string, Back>();
const fetching = new Map<string, Promise<boolean>>();

/** Whether a set's back can be drawn now. */
export const backReady = (setId: string) => setId === 'classic-ivory' || backs.has(setId);

/** Loads a set's own back (once). Resolves false when it cannot be had in time. */
export function loadBack(setId: string, timeoutMs = 6000): Promise<boolean> {
  if (backReady(setId)) return Promise.resolve(true);
  if (!CARVED_SETS.has(setId)) return Promise.resolve(false);
  let p = fetching.get(setId);
  if (!p) {
    p = Promise.all([picture(`backs/${setId}.webp`), picture(`backs/${setId}-inks.webp`)])
      .then(([sheet, inks]) => {
        if (sheet.w !== backCells(setId) * CUT_W || inks.w * 2 !== sheet.w) throw new Error(`the back of ${setId} is not the size it should be`);
        for (let i = 0; i < inks.data.length; i++) inks.data[i] = inkOf(inks.data[i]);
        backs.set(setId, { w: sheet.w, sheet: sheet.data, inks: inks.data });
        return true;
      })
      .catch(() => {
        fetching.delete(setId);
        return false;
      });
    fetching.set(setId, p);
  }
  return Promise.race([p, new Promise<boolean>((r) => setTimeout(() => r(backs.has(setId)), timeoutMs))]);
}

/** A framed set's flat faces show this much more than the carved part, to take the frame in. */
export const FLAT_FRAMED = 1.07;
const grounds = new Map<string, HTMLCanvasElement>();
/** A face of plain ivory without a frame needs no picture of its ground. */
const plainGround = (look: CarvedLook | undefined) => !look || ((look.face?.stuff ?? 'ivory') === 'ivory' && !look.frame);

/** Whether a set's flat faces can be drawn on their own ground now. */
export const groundReady = (setId: string) => plainGround(CARVED_LOOKS[setId]) || grounds.has(setId);

/** Loads the picture of what a set's faces are made of (four tiles' worth, scripts/tiles/grounds.cjs). Resolves false when it cannot be had. */
export function loadGround(setId: string): Promise<boolean> {
  if (groundReady(setId)) return Promise.resolve(true);
  const key = `ground:${setId}`;
  let p = fetching.get(key);
  if (!p) {
    p = fetch(url(`grounds/${setId}.webp`))
      .then(async (res) => {
        if (!res.ok) throw new Error(`${setId}: ${res.status}`);
        const im = new Image();
        im.src = URL.createObjectURL(await res.blob());
        await im.decode();
        URL.revokeObjectURL(im.src);
        const c = document.createElement('canvas');
        c.width = im.naturalWidth;
        c.height = im.naturalHeight;
        c.getContext('2d')!.drawImage(im, 0, 0);
        grounds.set(setId, c);
        return true;
      })
      .catch(() => {
        fetching.delete(key);
        return false;
      });
    fetching.set(key, p);
  }
  return p;
}

/** Lays out one tile's part of a set's back, as layFace does a face. */
function layBack(b: Back, cell: number, cut: Uint8Array, ink: Uint8Array, far: Uint8Array | null, slot: number) {
  const c0 = slot * CUT_W * CUT_H,
    f0 = slot * FAR_W * FAR_H;
  for (let y = 0; y < CUT_H; y++) {
    const s = y * b.w + cell * CUT_W;
    cut.set(b.sheet.subarray(s, s + CUT_W), c0 + y * CUT_W);
  }
  far?.fill(0, f0 * 4, (f0 + FAR_W * FAR_H) * 4);
  for (let y = 0; y < FAR_H; y++)
    for (let x = 0; x < FAR_W; x++) {
      const i = f0 + y * FAR_W + x,
        id = b.inks[(y * b.w) / 2 + cell * FAR_W + x];
      ink[i] = id;
      if (far) far[i * 4 + id] = b.sheet[(CUT_H + y) * b.w + cell * FAR_W + x];
    }
}

// ------------------------------------------------------------ laying a face out

/** A piece of a face: a cell of the maps, moved by whole far texels. */
interface Piece {
  /** Main cell (a face or part of one), or a corner cell when `corner`. */
  cell: number;
  corner?: boolean;
  dx: number;
  dy: number;
  /** The ink of a corner piece (main cells carry their own). */
  ink?: InkId;
  /** A corner cell that is as wide as the face. */
  wide?: boolean;
}

/** How faces are laid out: what the player's options ask for. */
export interface FaceOptions {
  labels: boolean;
  red?: boolean;
  /** The set whose back is asked for (kinds below 0). */
  set?: string;
}

/** Animals share their number with their prey: 1 cat and mouse, 2 rooster and centipede. */
const ANIMAL_INK: InkId[] = [0, 3, 1, 2];

function cornerText(kind: number, labels: boolean): { text: string; ink: InkId; mark: SuitMark } | null {
  if (FACE_ACCESS.suitMarks) {
    const t = tileIndex(kind);
    return { text: t.text, ink: INK_ID[t.ink], mark: t.mark };
  }
  if (!labels || isJoker(kind)) return null;
  const mark = 'none' as const;
  if (isFlower(kind)) {
    const i = kind - FLOWER_BASE;
    return { text: String(flowerNumber(kind)), ink: i < 4 ? (i % 2 ? 2 : 1) : 3, mark };
  }
  if (isTypedJoker(kind)) return { text: 'J', ink: ([1, 3, 2, 0] as const)[kind - FLOWER_JOKER], mark };
  if (isAnimal(kind)) {
    const i = kind - ANIMAL_BASE;
    return { text: i < 2 ? '1' : '2', ink: ANIMAL_INK[i], mark };
  }
  const s = suitOf(kind);
  if (s === 'wind') return { text: WINDS[kind - 27], ink: 0, mark };
  if (s === 'dragon') return { text: DRAGON_INDEX[kind - 31], ink: ([1, 2, 3] as const)[kind - 31], mark };
  return { text: String(rankOf(kind)), ink: s === 'man' ? 0 : s === 'pin' ? 3 : 2, mark };
}

/** Faces whose symbols reach under the space beside the number: their suit mark goes below it. */
const MARK_BELOW = (kind: number) => kind < 9 || kind === 15 || kind === 16 || kind === 18;

function pieces(kind: number, labels: boolean): Piece[] {
  const out: Piece[] = [];
  const corner = cornerText(kind, labels);
  const main = kind < 9 ? [kind + 1, 0] : [kind + 1];
  if (corner) for (const cell of main) out.push({ cell, dx: 0, dy: 0 });
  else {
    // No corner number: the symbols take the middle of the tile.
    const y0 = Math.min(...main.map((c) => FACE_BOXES[c][1])),
      y1 = Math.max(...main.map((c) => FACE_BOXES[c][3]));
    const dy = Math.round((FAR_H - y0 - y1) / 2);
    for (const cell of main) out.push({ cell, dx: Math.round((FAR_W - FACE_BOXES[cell][0] - FACE_BOXES[cell][2]) / 2), dy });
    return out;
  }
  const t = CORNER_CELLS[corner.text];
  if (t) out.push({ cell: t.cell, corner: true, wide: t.wide, dx: 0, dy: 0, ink: corner.ink });
  const m = corner.mark === 'none' ? undefined : CORNER_CELLS[corner.mark];
  if (t && m) {
    const below = MARK_BELOW(kind);
    out.push({ cell: m.cell, corner: true, dx: below ? 0 : t.box[2] + 5 - m.box[0], dy: below ? t.box[3] + 6 - m.box[1] : 0, ink: corner.ink });
  }
  return out;
}

/** The small dot that marks a red five, top right (far texels). */
const RED_DOT = { x: 173, y: 15, r: 6.6 };

/**
 * Lays one face out into three maps: `cut` (CUT_W x CUT_H distances), `ink` (FAR_W x FAR_H ink numbers) and, if
 * given, `far` (FAR_W x FAR_H x 4: how much of each ink covers the texel, seen small). Offsets are in faces.
 * Kind -1 is the tile's back; -2 and on are the tiles that follow it where a back's picture is several tiles long.
 */
export function layFace(kind: number, o: FaceOptions, cut: Uint8Array, ink: Uint8Array, far: Uint8Array | null, slot = 0) {
  const own = kind < 0 && o.set ? backs.get(o.set) : undefined;
  if (own) return layBack(own, -1 - kind, cut, ink, far, slot);
  const m = masters!;
  const red = !!o.red && kind >= 0 && kind < 27;
  const c0 = slot * CUT_W * CUT_H,
    f0 = slot * FAR_W * FAR_H;
  cut.fill(0, c0, c0 + CUT_W * CUT_H);
  ink.fill(0, f0, f0 + FAR_W * FAR_H);
  far?.fill(0, f0 * 4, (f0 + FAR_W * FAR_H) * 4);
  // How near the closest cut is to each ink texel so far, to decide whose ink it takes.
  const near = new Uint8Array(FAR_W * FAR_H);
  for (const p of kind < 0 ? [{ cell: BACK_CELL, dx: 0, dy: 0 } as Piece] : pieces(kind, o.labels)) {
    const w = p.corner && !p.wide ? 128 : FAR_W,
      h = p.corner ? 64 : FAR_H;
    const sheet = p.corner ? 3 : p.cell >> 4;
    const sx = p.corner ? (p.cell % 6) * 128 : (p.cell & 3) * FAR_W,
      sy = p.corner ? 256 + Math.floor(p.cell / 6) * 64 : ((p.cell & 15) >> 2) * FAR_H;
    const src = m.cut[sheet];
    const hx = (sheet & 1) * 768,
      hy = (sheet >> 1) * 1024;
    for (let y = Math.max(0, -p.dy); y < h && y + p.dy < FAR_H; y++) {
      const ty = y + p.dy;
      for (let x = Math.max(0, -p.dx); x < w && x + p.dx < FAR_W; x++) {
        const tx = x + p.dx;
        const s = (sy + y) * 2 * SHEET_W + (sx + x) * 2,
          d = c0 + ty * 2 * CUT_W + tx * 2;
        const a = src[s],
          b = src[s + 1],
          c = src[s + SHEET_W],
          e = src[s + SHEET_W + 1];
        if (a > cut[d]) cut[d] = a;
        if (b > cut[d + 1]) cut[d + 1] = b;
        if (c > cut[d + CUT_W]) cut[d + CUT_W] = c;
        if (e > cut[d + CUT_W + 1]) cut[d + CUT_W + 1] = e;
        const i = ty * FAR_W + tx,
          j = (hy + sy + y) * SHEET_W + hx + sx + x;
        const mine = red ? 1 : p.ink ?? m.inks[j];
        const v = Math.max(a, b, c, e);
        if (v > near[i] || near[i] === 0) {
          near[i] = v;
          ink[f0 + i] = mine;
        }
        if (far) {
          const k = (f0 + i) * 4 + mine;
          const cover = m.far[j];
          if (cover > far[k]) far[k] = cover;
        }
      }
    }
  }
  if (!red) return;
  const { x: rx, y: ry, r } = RED_DOT;
  for (let y = Math.floor((ry - r - 4) * 2); y < (ry + r + 4) * 2; y++)
    for (let x = Math.floor((rx - r - 4) * 2); x < (rx + r + 4) * 2; x++) {
      if (x < 0 || y < 0 || x >= CUT_W || y >= CUT_H) continue;
      const d = (r - Math.hypot((x + 0.5) / 2 - rx, (y + 0.5) / 2 - ry)) * 2;
      const v = Math.max(0, Math.min(255, Math.round(((d - CUT_MIN) / CUT_SPAN) * 255)));
      const i = c0 + y * CUT_W + x;
      if (v > cut[i]) cut[i] = v;
      if (d > -3) ink[f0 + (y >> 1) * FAR_W + (x >> 1)] = 1;
      if (far && !(x & 1) && !(y & 1)) {
        const k = (f0 + (y >> 1) * FAR_W + (x >> 1)) * 4 + 1;
        far[k] = Math.max(far[k], Math.max(0, Math.min(255, Math.round((d / 2 + 0.5) * 255))));
      }
    }
}

/** The red fives that have a face of their own, after every kind: 5 of Characters, Dots and Bamboo. */
const RED_KINDS = [4, 13, 22];
/** The lotus back's own cell in the sheets (masters.py BACK_CELL): its 'ink' is a tone-on-tone cut, its 'red' is laid gold. */
const BACK_CELL = 60;
/** The face a tile shows: its kind, or one of the red fives. */
export const carvedLayer = (kind: number, red = false) => {
  const r = red ? RED_KINDS.indexOf(kind) : -1;
  return r < 0 ? kind : TILE_KIND_COUNT + r;
};

/** The table's faces, in order: each is a layer of its maps. */
export const TABLE_FACES: readonly { kind: number; red?: boolean }[] = [...Array.from({ length: TILE_KIND_COUNT }, (_, kind) => ({ kind })), ...RED_KINDS.map((kind) => ({ kind, red: true }))];

/** Faces laid out one under the other, a layer each, and then the back of `set` (as many layers as its picture is tiles long): see layFace. */
export function layFaces(fronts: readonly { kind: number; red?: boolean }[], labels: boolean, set: string) {
  const faces = [...fronts, ...Array.from({ length: backCells(set) }, (_, i) => ({ kind: -1 - i, red: false }))];
  const n = faces.length;
  const cut = new Uint8Array(CUT_W * CUT_H * n),
    ink = new Uint8Array(FAR_W * FAR_H * n),
    far = new Uint8Array(FAR_W * FAR_H * 4 * n);
  faces.forEach((f, i) => layFace(f.kind, { labels, red: f.red, set }, cut, ink, far, i));
  return { cut, ink, far };
}

// ------------------------------------------------------------ flat pictures

/** Groove depth at distance `d` inside the edge (both in cut texels): steep walls, a rounded floor. */
export const GROOVE = 5.2;
const groove = (d: number) => GROOVE * (1 - Math.exp(-d / (GROOVE * 0.62)));

let flatCut: Uint8Array | null = null;
let flatInk: Uint8Array | null = null;

/** How a flat face looks: the set's look, on the plainest of grounds where the player asked for contrast. */
export interface FlatOptions extends FaceOptions {
  look: CarvedLook;
  plain?: boolean;
}

const rgbOf = (s: string) => {
  const n = parseInt(s.slice(1), 16);
  return [(n >> 16) & 255, (n >> 8) & 255, n & 255];
};

/**
 * The face as a picture as large as `c`: the same cuts under a fixed light from the upper left, a touch heavier than on
 * the table because the interface shows them small, on the set's own ground (loadGround; its plain colour until then).
 */
export function drawCarvedFace(c: HTMLCanvasElement, kind: number, o: FlatOptions) {
  flatCut ??= new Uint8Array(CUT_W * CUT_H);
  flatInk ??= new Uint8Array(FAR_W * FAR_H);
  layFace(kind, o, flatCut, flatInk, null);
  const cut = flatCut,
    ids = flatInk;
  const { look, plain = false } = o;
  const w = c.width,
    h = c.height;
  const g = c.getContext('2d', { willReadFrequently: true })!;
  const stone = plain ? undefined : grounds.get(look.id ?? '');
  const framed = !plain && !!stone && !!look.frame;
  if (stone) {
    // Four tiles' worth of it: which of them a face is cut from goes by its kind.
    const q = (kind * 7 + (kind >> 2)) & 3,
      sw = stone.width / 2,
      sh = stone.height / 2;
    g.imageSmoothingQuality = 'high';
    g.drawImage(stone, (q & 1) * sw, (q >> 1) * sh, sw, sh, 0, 0, w, h);
  } else {
    // Clean, a breath deeper toward the lower right.
    const [a, b] = plain || plainGround(look) ? ['#ffffff', '#f7f6f3'] : [look.face!.c[0], look.face!.c[1]];
    const wash = g.createLinearGradient(0, 0, w * 0.5, h);
    wash.addColorStop(0, a);
    wash.addColorStop(1, b);
    g.fillStyle = wash;
    g.fillRect(0, 0, w, h);
  }
  const img = g.getImageData(0, 0, w, h);
  const px = img.data;
  const rgb = look.inks.map(rgbOf);
  const metal = plain ? [0, 0, 0, 0] : look.metal ?? [0, 0, 0, 0];
  // Set level with the face, or painted under the glaze: there is no groove to shade. Clear stone is lit from within.
  const level = plain || look.lay === 'inlay' || look.lay === 'glaze',
    gem = !plain && look.lay === 'gem';
  // A framed face is drawn with its frame round it.
  const wide = framed ? FLAT_FRAMED : 1;
  const kx = (CUT_W / w) * wide,
    ky = (CUT_H / h) * wide;
  const x00 = (CUT_W * (1 - wide)) / 2,
    y00 = (CUT_H * (1 - wide)) / 2;
  const scale = CUT_SPAN / 255;
  // Cuts are widened by about a pixel at this size, and their edge is one pixel soft.
  const bold = plain ? 0.9 : 0.75;
  const soft = Math.max(kx, 1) * 0.9;
  const at = (x: number, y: number) => {
    const x0 = Math.max(0, Math.min(CUT_W - 2, Math.floor(x))),
      y0 = Math.max(0, Math.min(CUT_H - 2, Math.floor(y)));
    const fx = Math.max(0, Math.min(1, x - x0)),
      fy = Math.max(0, Math.min(1, y - y0));
    const i = y0 * CUT_W + x0;
    return ((cut[i] * (1 - fx) + cut[i + 1] * fx) * (1 - fy) + (cut[i + CUT_W] * (1 - fx) + cut[i + CUT_W + 1] * fx) * fy) * scale + CUT_MIN;
  };
  for (let y = 0; y < h; y++) {
    const v = (y + 0.5) * ky - 0.5 + y00;
    for (let x = 0; x < w; x++) {
      const u = (x + 0.5) * kx - 0.5 + x00;
      const d = at(u, v) + bold;
      if (d <= -3.2) continue;
      const i = (y * w + x) * 4;
      let r = px[i],
        gr = px[i + 1],
        b = px[i + 2];
      const id = ids[Math.max(0, Math.min(FAR_H - 1, (v + 0.5) >> 1)) * FAR_W + Math.max(0, Math.min(FAR_W - 1, (u + 0.5) >> 1))];
      const ink = rgb[id];
      const cover = Math.max(0, Math.min(1, d / soft + 0.5));
      if (!level && d < 1) {
        // A hair of shade along the cut, on the lit side only faintly.
        const e = Math.max(0, 1 + d / 3) * 0.1 * (1 - cover);
        r *= 1 - e;
        gr *= 1 - e;
        b *= 1 - e;
      }
      if (cover > 0) {
        let lit = 1,
          shine = 0;
        if (!level) {
          const gx = at(u + 1, v) - at(u - 1, v),
            gy = at(u, v + 1) - at(u, v - 1);
          const slope = d > 0 ? Math.exp(-d / (GROOVE * 0.62)) / 0.62 : 1.6;
          // The wall facing the light (lower right of a groove) brightens, the other falls into shade,
          // and the rim above it shades the floor.
          const wall = (gx + gy) * 0.5 * slope;
          const deep = groove(Math.max(0, d));
          if (gem) {
            // Light goes in at the upper left and gathers across from there.
            lit = 1.02 + 0.16 * (deep / GROOVE) - 0.2 * Math.max(-1, Math.min(1, wall));
            shine = Math.max(0, -wall - 0.35) * 0.4;
          } else {
            const over = d > 0 ? at(u - deep * 0.7, v - deep * 0.7) + bold : 1;
            lit = (1.14 - 0.1 * (deep / GROOVE) - 0.28 * Math.max(-1, Math.min(1, wall))) * (1 - 0.26 * Math.max(0, Math.min(1, (1.2 - over) / 2.4)));
            shine = Math.max(0, -wall - 0.5) * 0.28;
          }
          // Leaf mirrors the room: bright and dark in turn across the tile.
          if (metal[id]) lit *= 1 + metal[id] * (0.16 * Math.cos((x / w + (y / h) * 1.35) * 7.5 - 1.2) - 0.05);
        } else if (look.lay === 'glaze' && !plain) {
          // Cobalt pools where the brush stopped and thins in the middle of a stroke.
          lit = 0.86 + 0.3 * Math.max(0, Math.min(1, d / 9));
        }
        const k = cover;
        r = r * (1 - k) + Math.min(255, ink[0] * lit + 255 * shine) * k;
        gr = gr * (1 - k) + Math.min(255, ink[1] * lit + 255 * shine) * k;
        b = b * (1 - k) + Math.min(255, ink[2] * lit + 255 * shine) * k;
      }
      px[i] = r;
      px[i + 1] = gr;
      px[i + 2] = b;
    }
  }
  g.putImageData(img, 0, 0);
  return c;
}
