// What is drawn on a table: the pattern pressed into its cloth, the borders sewn round it, the inlay of its frame
// and the engraving of its corner mounts. Every table has one sheet (scripts/table/ornament.py), 512 texels to a
// world unit, and every rack a smaller one with bands of its own. The sheet keeps no colours, only how far each spot is from the nearest edge and whose ink that is, so an
// edge is as sharp as the screen can show however near the camera comes, and the shader can give it depth.

import * as THREE from 'three';
import { asset, pixels } from './scans';

/** Texels a side of each square, and how many squares a sheet has (the numbers of scripts/table/sheet.py and ornament.py). */
export const SHEET = 512;
const SQUARES = { tables: 4, racks: 1 } as const;
export type SheetOf = keyof typeof SQUARES;
/** Which square has the bands. */
export const BAND_SQUARE: Record<SheetOf, number> = { tables: 1, racks: 0 };
/** Where each band starts on that square, in texels, and how deep it is. */
export const BANDS = { border: [0, 144], frame: [152, 64], ring: [224, 56], mount: [288, 160] } as const;

/**
 * Where things lie on a table, in world units: the middle panel, the border, the frame's inlay and its corner mounts.
 * scripts/table/bands.py draws to the same measures.
 */
export const PANEL = 2.5;
export const BORDER = [4.0625, 4.34375] as const;
/** The border is a running band up to here; past it comes the corner's own square. */
export const CORNER_FROM = 3.5;
export const RING = [0.65, 0.65 + BANDS.ring[1] / SHEET] as const;
export const INLAY = [4.46, 4.46 + BANDS.frame[1] / SHEET] as const;
export const MOUNT = { out: 4.8, in: 4.5, arm: 480 / SHEET } as const;

/** A sheet with nothing on it, for a table or rack whose own has not come. */
let blank: THREE.DataArrayTexture | undefined;
export function blankSheet() {
  if (!blank) {
    blank = new THREE.DataArrayTexture(new Uint8Array(SQUARES.tables * 2), 1, 1, SQUARES.tables);
    blank.format = THREE.RGFormat;
    blank.unpackAlignment = 1;
    blank.needsUpdate = true;
  }
  return blank;
}

const held = new Map<string, { sheet: Promise<THREE.DataArrayTexture>; users: number }>();

async function make(of: SheetOf, id: string, anisotropy: number) {
  const [edge, ink] = await Promise.all([pixels(asset(of, `${id}.webp`)), pixels(asset(of, `${id}-inks.webp`))]);
  const n = SHEET * SHEET * SQUARES[of];
  if (edge.data.length !== n * 4 || ink.data.length !== n * 4) throw new Error(`the sheet of ${of}/${id} has another size`);
  const data = new Uint8Array(n * 2);
  for (let i = 0; i < n; i++) {
    data[i * 2] = edge.data[i * 4];
    data[i * 2 + 1] = ink.data[i * 4];
  }
  const t = new THREE.DataArrayTexture(data, SHEET, SHEET, SQUARES[of]);
  t.format = THREE.RGFormat;
  t.wrapS = t.wrapT = THREE.RepeatWrapping;
  t.magFilter = THREE.LinearFilter;
  t.minFilter = THREE.LinearMipmapLinearFilter;
  t.generateMipmaps = true;
  t.anisotropy = anisotropy;
  t.unpackAlignment = 1;
  t.needsUpdate = true;
  return t;
}

/** Borrows the sheet of a table or a rack; give it back with `releaseSheet`. */
export function useSheet(of: SheetOf, id: string, anisotropy: number) {
  const key = `${of}/${id}`;
  let e = held.get(key);
  if (!e) {
    e = { sheet: make(of, id, anisotropy), users: 0 };
    held.set(key, e);
    e.sheet.catch(() => held.delete(key));
  }
  e.users++;
  return e.sheet;
}

export function releaseSheet(of: SheetOf, id: string) {
  const key = `${of}/${id}`;
  const e = held.get(key);
  if (!e || --e.users > 0) return;
  held.delete(key);
  void e.sheet.then(
    (t) => t.dispose(),
    () => {},
  );
}

const f = (v: number) => v.toFixed(5);

/** The lookups every surface with ornament shares. A `vec2` is a drawing at a spot: texels inside its edge, and whose ink (0 to 4). */
export const ORNAMENT_HEAD = /* glsl */ `
uniform highp sampler2DArray uOrn;
uniform float uDrawn;
const vec2 NOTHING = vec2(-8.0, 0.0);
// at.z is the square; gx, gy are how at.xy changes over a pixel. An ink has no in-between, so its number is read as it is kept.
vec2 orn(vec3 at, vec2 gx, vec2 gy) {
  return vec2(textureGrad(uOrn, at, gx, gy).r * 16.0 - 8.0, floor(texelFetch(uOrn, ivec3(fract(at.xy) * ${f(SHEET)}, at.z), 0).g * 4.25 + 0.5) * uDrawn);
}
vec2 over(vec2 a, vec2 b) { return a.x > b.x ? a : b; }
// A line, w units wide, whose middle is e units away.
vec2 rule(float e, float w, float ink) { return vec2((w * 0.5 - abs(e)) * ${f(SHEET)}, ink); }
// Which way a drawing's edge lies, of length 1 at the edge, from how it changes over a pixel.
vec2 edgeOf(float d, vec2 gx, vec2 gy) {
  vec2 dd = vec2(dFdx(d), dFdy(d));
  float det = gx.x * gy.y - gx.y * gy.x;
  vec2 g = vec2(dd.x * gy.y - dd.y * gx.y, dd.y * gx.x - dd.x * gy.x) / (det + (det < 0.0 ? -1e-12 : 1e-12)) / ${f(SHEET)};
  return g / max(1.0, length(g));
}
// How much of the pixel is inside: soft over one pixel, px units wide.
float covered(float d, float px) {
  float w = clamp(0.7 * length(vec2(dFdx(d), dFdy(d))), 0.35, max(0.35, px * ${f(SHEET * 0.75)}));
  return smoothstep(-w, w, d);
}`;

/** The rails of the middle panel along its straight sides: how far in, how wide, whose ink. Its field starts at the last number. */
const RAILS = [
  [0.02, 0.0115, 1],
  [0.049, 0.007, 0],
] as const;
const FIELD_FROM = 0.068;

/** The whole cloth: what is drawn at p, a place on the table. */
export const CLOTH_DRAWING = /* glsl */ `
vec2 drawn(vec2 p, vec2 gx, vec2 gy) {
  vec2 s = vec2(p.x < 0.0 ? -1.0 : 1.0, p.y < 0.0 ? -1.0 : 1.0), a = p * s, ax = gx * s, ay = gy * s;
  float far = max(a.x, a.y), near = min(a.x, a.y);
  if (far < ${f(PANEL)}) {
    vec2 c = ${f(PANEL)} - a;
    float e = min(c.x, c.y), r = length(p);
    vec2 d = NOTHING;
    // How far inside the field, and what is drawn round it.
    float open;
    if (r < 0.8) {
      open = -8.0;
      d = rule(r - 0.774, 0.009, 1.0);
      float v = r - ${f(RING[0])};
      if (v > 0.0 && r < ${f(RING[1])}) {
        vec2 t = vec2(-p.y, p.x) / (r * r) * 0.63662, o = p / r;
        d = orn(vec3(atan(p.y, p.x) * 0.63662, v + ${f(BANDS.ring[0] / SHEET)}, 1.0), vec2(dot(t, gx), dot(o, gx)), vec2(dot(t, gy), dot(o, gy)));
      }
    } else {
      open = min((e - ${f(FIELD_FROM)}), r - 0.8) * ${f(SHEET)};
      if (max(c.x, c.y) < 0.8125 && uDrawn > 0.5) {
        d = orn(vec3(c, 3.0), -ax, -ay);
        if (d.y > 3.5) open = d.x, d = NOTHING;
        else open = -8.0;
      } else d = over(${RAILS.map(([at, w, ink]) => `rule(e - ${f(at)}, ${f(w)}, ${ink.toFixed(1)})`).join(', ')});
    }
    if (open > -8.0) {
      vec2 k = orn(vec3(p + 0.5, 0.0), gx, gy);
      d = over(d, vec2(min(k.x, open), k.y));
    }
    return d;
  }
  if (far > ${f(BORDER[0])} && far < ${f(BORDER[1])}) {
    if (near >= ${f(CORNER_FROM)}) return uDrawn > 0.5 ? orn(vec3(${f(BORDER[1])} - a, 2.0), -ax, -ay) : NOTHING;
    bool turn = a.y > a.x;
    vec2 d = orn(vec3(near - ${f(CORNER_FROM)}, far - ${f(BORDER[0])}, 1.0), turn ? ax : ax.yx, turn ? ay : ay.yx);
    return uDrawn > 0.5 ? d : over(rule(far - ${f(BORDER[0] + 0.02)}, 0.0125, 1.0), rule(far - ${f(BORDER[1] - 0.02)}, 0.0125, 1.0));
  }
  return NOTHING;
}`;
