// Real materials for rooms and furniture: small tiling pictures made from photographs of the real thing
// (scripts/blender/scans.py). Each has a colour picture and `NAME-d.webp`, three grey ones stacked: how the
// surface leans sideways, how it leans upward, and how rough it is. On the graphics card that becomes two
// textures: colour with the roughness in its alpha, and the lean.

import * as THREE from 'three';
import { canRead } from './readback';

/** The colour in a room's drawings that stands for gold leaf (GOLD in scripts/blender/haveli_art.py). */
export const LEAF = '#d9b05c';

/** World units one repeat covers, the average colour, and the average roughness (scans.json from scans.py). */
export const SCANS = {
  walnut: { units: 5.2, mean: '#623d20', rough: 0.323 },
  marble: { units: 3.6, mean: '#254134', rough: 0.114 },
  leather: { units: 3.4, mean: '#845441', rough: 0.411 },
  cloth: { units: 2.6, mean: '#a1a1a1', rough: 0.929 },
  silk: { units: 3.4, mean: '#194532', rough: 0.778 },
  pale: { units: 4.4, mean: '#d1cfca', rough: 0.154 },
  plaster: { units: 4.0, mean: '#dbdbdb', rough: 0.62 },
  sheesh: { units: 3.4, mean: '#d5c3a5', rough: 0.539 },
  timber: { units: 5.6, mean: '#dcbb91', rough: 0.42 },
  glaze: { units: 2.6, mean: '#d0d0cf', rough: 0.207 },
  coral: { units: 5.0, mean: '#c3b59c', rough: 0.828 },
  mat: { units: 5.0, mean: '#bea472', rough: 0.588 },
  gypsum: { units: 2.4, mean: '#ceccc6', rough: 0.801 },
  tatami: { units: 2.56, mean: '#baa76d', rough: 0.52 },
  brick: { units: 3.84, mean: '#a5735c', rough: 0.8 },
  wave: { units: 7.0, mean: '#d8d3cc', rough: 0.104 },
  travertine: { units: 6.0, mean: '#9a8f82', rough: 0.3 },
  moss: { units: 4.2, mean: '#657030', rough: 0.95 },
  gravel: { units: 2.6, mean: '#c4bdb0', rough: 0.9 },
} as const;

export type ScanId = keyof typeof SCANS;

export interface Scan {
  color: THREE.DataTexture;
  lean: THREE.DataTexture;
  units: number;
  mean: string;
  rough: number;
}

export function asset(folder: string, file: string) {
  try {
    return new URL(`${folder}/${file}`, document.baseURI).href;
  } catch {
    return `${folder}/${file}`;
  }
}

/** A picture's pixels, drawn `w` wide. */
export async function pixels(url: string, w?: number): Promise<ImageData> {
  if (!canRead()) throw new Error('this browser does not let a page read pictures');
  const img = new Image();
  img.crossOrigin = 'anonymous';
  img.src = url;
  try {
    await img.decode();
  } catch (e) {
    // Safari can refuse to decode ahead of time a picture that it has and can draw.
    if (!img.naturalWidth) throw e;
  }
  const k = w ? w / img.naturalWidth : 1;
  const c = document.createElement('canvas');
  c.width = Math.round(img.naturalWidth * k);
  c.height = Math.round(img.naturalHeight * k);
  const g = c.getContext('2d', { willReadFrequently: true })!;
  g.imageSmoothingQuality = 'high';
  g.drawImage(img, 0, 0, c.width, c.height);
  const out = g.getImageData(0, 0, c.width, c.height);
  c.width = c.height = 0;
  return out;
}

/** Pixels as a texture with mips. Rows run downward, as in the picture. */
export function dataTexture(data: Uint8Array, w: number, h: number, format: THREE.PixelFormat, o: { srgb?: boolean; repeat?: boolean; anisotropy?: number }) {
  const t = new THREE.DataTexture(data as Uint8Array<ArrayBuffer>, w, h, format, THREE.UnsignedByteType);
  t.colorSpace = o.srgb ? THREE.SRGBColorSpace : THREE.NoColorSpace;
  t.wrapS = t.wrapT = o.repeat ? THREE.RepeatWrapping : THREE.ClampToEdgeWrapping;
  t.magFilter = THREE.LinearFilter;
  t.minFilter = THREE.LinearMipmapLinearFilter;
  t.generateMipmaps = true;
  t.anisotropy = o.anisotropy ?? 1;
  t.unpackAlignment = 1;
  t.needsUpdate = true;
  return t;
}

const held = new Map<string, { scan: Promise<Scan>; users: number }>();

async function make(id: ScanId, half: boolean, anisotropy: number): Promise<Scan> {
  const n = half ? 512 : 1024;
  const [c, d] = await Promise.all([pixels(asset('scans', `${id}.webp`), n), pixels(asset('scans', `${id}-d.webp`))]);
  // The stacked pictures may be drawn smaller than the colour: the lean keeps its own size, the roughness is read at the colour's.
  const m = d.width;
  const lean = new Uint8Array(m * m * 2);
  for (let i = 0; i < m * m; i++) {
    lean[i * 2] = d.data[i * 4];
    lean[i * 2 + 1] = d.data[(m * m + i) * 4];
  }
  const rough = 2 * m * m;
  for (let y = 0; y < n; y++)
    for (let x = 0; x < n; x++) {
      const at = rough + Math.floor((y * m) / n) * m + Math.floor((x * m) / n);
      c.data[(y * n + x) * 4 + 3] = d.data[at * 4];
    }
  return {
    color: dataTexture(new Uint8Array(c.data.buffer), n, n, THREE.RGBAFormat, { srgb: true, repeat: true, anisotropy }),
    lean: dataTexture(lean, m, m, THREE.RGFormat, { repeat: true, anisotropy: Math.min(4, anisotropy) }),
    ...SCANS[id],
  };
}

/** What floors and the table are made of fills most of the view in play: phones and tablets keep those whole. */
const WHOLE = new Set<ScanId>(['walnut', 'pale']);
const halved = (id: ScanId, half: boolean) => half && !WHOLE.has(id);

/** Borrows a material, `half` size on phones and tablets. Give it back with `releaseScan`. */
export function useScan(id: ScanId, half: boolean, anisotropy: number): Promise<Scan> {
  half = halved(id, half);
  const key = `${id}:${half}`;
  let e = held.get(key);
  if (!e) {
    e = { scan: make(id, half, anisotropy), users: 0 };
    held.set(key, e);
    e.scan.catch(() => held.delete(key));
  }
  e.users++;
  return e.scan;
}

export function releaseScan(id: ScanId, half: boolean) {
  const key = `${id}:${halved(id, half)}`;
  const e = held.get(key);
  if (!e || --e.users > 0) return;
  held.delete(key);
  void e.scan.then((s) => {
    s.color.dispose();
    s.lean.dispose();
  });
}
