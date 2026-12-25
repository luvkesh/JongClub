// How each table is dressed: its cloth and thread, what its frame is made of, what is let into the frame and which
// metal it wears. The drawings that go with them are in public/tables (scripts/table); the materials that put it all
// together are tableCloth.ts and joinery.ts. Each table is what Mei says of it in the shop (cosmetics/pitch.ts).

import * as THREE from 'three';
import { frameMaterial, metalMaterial, type FrameLook, type Inlay, type MetalLook } from './joinery';
import { releaseScan, useScan, type Scan } from './scans';
import { clothMaterial, type ClothLook } from './tableCloth';
import { releaseSheet, useSheet } from './tableOrnament';

export interface TableDress {
  cloth: ClothLook;
  frame: FrameLook;
  metal: MetalLook;
}

const BRASS: MetalLook = { c: '#d2a964', rough: 0.2, patina: '#4a3216', age: 0.35 };
const OLD_BRASS: MetalLook = { c: '#b98f4e', rough: 0.32, patina: '#3b3020', age: 1 };
const SILVER: MetalLook = { c: '#d6d8dc', rough: 0.17, patina: '#3b3d42', age: 0.3 };
const GOLD: MetalLook = { c: '#e9bd62', rough: 0.17, patina: '#6a3f12', age: 0.25 };
const ROSE_GOLD: MetalLook = { c: '#dfa283', rough: 0.19, patina: '#5c2c1c', age: 0.25 };

const metal = (c: string): Inlay => ({ c, as: 'metal' });
const shell = (c: string): Inlay => ({ c, as: 'shell' });
const wood = (c: string): Inlay => ({ c });
const GILT = metal('#d9ad5e'),
  WHITE_METAL = metal('#d3d6da');

export const TABLE_DRESSES: Record<string, TableDress> = {
  // Green baize on a walnut frame, a line of boxwood and ebony diamonds let into it.
  'classic-green': {
    cloth: { kind: 'baize', c: '#17402f', tone: '#1f5240', gold: '#c99f52' },
    frame: { stuff: 'walnut', c: ['#5e3a24', '#3a2114', '#1d0f08'], grain: [26, 0.3, 0.35, 0], polish: 0.65, rough: 0.34, inlay: [wood('#120a06'), GILT, wood('#b98f5a'), wood('#1c100a')] },
    metal: BRASS,
  },
  // Charcoal suede in black marble whose veins run like lightning, with a key let in in silver.
  'black-marble': {
    cloth: { kind: 'suede', c: '#1f2124', tone: '#2c2f33', gold: '#b9bcc2' },
    frame: { stuff: 'nero', c: ['#0f0f12', '#212228', '#dcd8d0'], polish: 1, rough: 1, inlay: [wood('#0a0a0c'), WHITE_METAL, WHITE_METAL, WHITE_METAL] },
    metal: SILVER,
  },
  // Teal felt in red lacquer, clouds of gold running round it.
  'jade-palace': {
    cloth: { kind: 'baize', c: '#0f4a46', tone: '#175c56', gold: '#cfa556' },
    frame: { stuff: 'lacquer', c: ['#560c0a', '#85180f', '#e0b35a'], polish: 1, rough: 0.22, inlay: [wood('#2a0705'), GILT, metal('#efd08c'), GILT] },
    metal: GOLD,
  },
  // Indigo felt in mirror-black lacquer, dusted with gold like the city's lights.
  'tokyo-night': {
    cloth: { kind: 'baize', c: '#1a2440', tone: '#253155', gold: '#b7a06a' },
    frame: { stuff: 'lacquer', c: ['#08080a', '#1b1b20', '#c9a765'], grain: [0.32, 0, 0, 0], polish: 1, rough: 0.16, inlay: [wood('#050506'), metal('#c6ab70'), WHITE_METAL, metal('#c6ab70')] },
    metal: SILVER,
  },
  // Sand-gold felt in a frame laid in gold leaf, eight-pointed stars let into it.
  'dubai-gold': {
    cloth: { kind: 'baize', c: '#5a4321', tone: '#6d532b', gold: '#e2b95f' },
    frame: { stuff: 'leaf', c: ['#eabb5a', '#c8913c', '#7a2f18'], polish: 0.35, rough: 0.27, inlay: [wood('#2a1608'), wood('#2a1408'), wood('#174f5c'), wood('#2a1408')] },
    metal: GOLD,
  },
  // Brown felt behind a rail of stitched leather, closed with brass nails.
  manhattan: {
    cloth: { kind: 'baize', c: '#3a2a1c', tone: '#4a3626', gold: '#c49a50' },
    frame: { stuff: 'leather', c: ['#3d2114', '#5d3622', '#1b0d07'], polish: 0.32, rough: 0.46, inlay: [wood('#120906'), metal('#c99c54'), metal('#c99c54'), metal('#c99c54')], nails: true, stitch: '#c9a878' },
    metal: BRASS,
  },
  // Sea-blue felt, driftwood the sun has bleached, a rope running round it.
  ocean: {
    cloth: { kind: 'baize', c: '#0f3d55', tone: '#174f6a', gold: '#d3c08d' },
    frame: { stuff: 'timber', c: ['#beb299', '#93866f', '#4f4839'], grain: [22, 0.34, 0.25, 0.8], polish: 0.08, rough: 0.72, inlay: [wood('#4b4334'), wood('#efe6d0'), wood('#efe6d0'), wood('#2d5d74')] },
    metal: { c: '#c3ad7c', rough: 0.36, patina: '#3f5a50', age: 0.8 },
  },
  // Dark green felt; fine brass lines let by hand into Macassar ebony.
  'art-deco': {
    cloth: { kind: 'baize', c: '#1c2c26', tone: '#273b33', gold: '#cfa655' },
    frame: { stuff: 'timber', c: ['#54331d', '#1f130c', '#0b0604'], grain: [30, 0.42, 1, 0], polish: 1, rough: 0.28, inlay: [wood('#0a0604'), GILT, GILT, GILT] },
    metal: BRASS,
  },
  // Plum velvet framed in deep black, silver leaves round it.
  'midnight-club': {
    cloth: { kind: 'velvet', c: '#331a3a', tone: '#412449', gold: '#b9b3c9' },
    frame: { stuff: 'lacquer', c: ['#0a090c', '#1e1b24', '#cfc9dc'], polish: 1, rough: 0.2, inlay: [wood('#060508'), WHITE_METAL, shell('#e6dff0'), WHITE_METAL] },
    metal: SILVER,
  },
  // Cinnabar felt in black lacquer, eggshell and gold pressed into it.
  'saigon-lacquer': {
    cloth: { kind: 'baize', c: '#5a1a12', tone: '#6c251a', gold: '#dba94f' },
    frame: { stuff: 'lacquer', c: ['#0d0807', '#2a1712', '#d9a347'], grain: [0.16, 0, 0, 0], polish: 1, rough: 0.2, inlay: [wood('#070403'), { c: '#ece3cf', as: 'eggshell' }, GILT, GILT] },
    metal: GOLD,
  },
  // Maroon baize in teak, brass vines and fittings that a century of hands have mellowed.
  'calcutta-club': {
    cloth: { kind: 'baize', c: '#4f1d2c', tone: '#612839', gold: '#c39a52' },
    frame: { stuff: 'timber', c: ['#8d5a30', '#54301a', '#2a160c'], grain: [24, 0.32, 0.5, 0], polish: 0.6, rough: 0.36, inlay: [wood('#1f0f08'), metal('#b98e4c'), metal('#b98e4c'), metal('#b98e4c')] },
    metal: OLD_BRASS,
  },
  // Teal felt framed in smooth white stone, little tiles of the harbour let into it.
  'marina-teal': {
    cloth: { kind: 'baize', c: '#0d3b4f', tone: '#154b62', gold: '#d6c48f' },
    frame: { stuff: 'marble', c: ['#d9d5cb', '#aeb0ae', '#7c8285'], polish: 0.8, rough: 1.1, inlay: [wood('#5f7f86'), wood('#1d6b7c'), wood('#c9714f'), wood('#d9a441')] },
    metal: { c: '#d7bd86', rough: 0.22, patina: '#5a4322', age: 0.25 },
  },

  // The seasons' own cloths.
  'season-hongkong': {
    cloth: { kind: 'baize', c: '#123a3a', tone: '#1b4b4b', gold: '#d0a85a', silks: ['#86425f', '#ad8494'] },
    frame: { stuff: 'timber', c: ['#7b4a28', '#472613', '#210f07'], grain: [28, 0.34, 0.45, 0], polish: 0.85, rough: 0.3, inlay: [wood('#1a0c06'), GILT, shell('#e9e2dc'), GILT] },
    metal: BRASS,
  },
  'season-tokyo': {
    cloth: { kind: 'baize', c: '#1f2747', tone: '#2a345b', gold: '#cfa656', silks: ['#8c3826', '#96632b'] },
    frame: { stuff: 'lacquer', c: ['#4a0b09', '#74160e', '#d9ad5e'], grain: [0.1, 0, 0, 0], polish: 1, rough: 0.2, inlay: [wood('#120504'), GILT, GILT, GILT] },
    metal: GOLD,
  },
  'season-dubai': {
    cloth: { kind: 'baize', c: '#6a3a2a', tone: '#7d4836', gold: '#e4b978', silks: ['#a9634f', '#bd8b73'] },
    frame: { stuff: 'leaf', c: ['#e0a688', '#bb7a5c', '#5e2418'], polish: 0.35, rough: 0.27, inlay: [wood('#38160e'), wood('#4a1c14'), shell('#f6e6dc'), wood('#4a1c14')] },
    metal: ROSE_GOLD,
  },
  'season-taipei': {
    cloth: { kind: 'baize', c: '#5a1610', tone: '#6d2119', gold: '#e2b155', silks: ['#b0745e', '#bf9c80'] },
    frame: { stuff: 'lacquer', c: ['#0e0706', '#2c1510', '#e2b155'], grain: [0.12, 0, 0, 0], polish: 1, rough: 0.2, inlay: [wood('#060303'), GILT, metal('#c8402c'), GILT] },
    metal: GOLD,
  },
  'season-singapore': {
    cloth: { kind: 'baize', c: '#14432c', tone: '#1d573b', gold: '#cfae62', silks: ['#774477', '#9f7a9b'] },
    frame: { stuff: 'terrazzo', c: ['#bfb9ab', '#5f8776', '#ab7a66'], polish: 0.85, rough: 0.24, inlay: [wood('#7d8a80'), wood('#1f6349'), wood('#a4508e'), wood('#1f6349')] },
    metal: BRASS,
  },
  'season-hanoi': {
    cloth: { kind: 'baize', c: '#2a2f24', tone: '#383e30', gold: '#d9a94e', silks: ['#9c5367', '#ba8a92'] },
    frame: { stuff: 'lacquer', c: ['#5e0d0a', '#8d1a10', '#e0ae52'], polish: 1, rough: 0.2, inlay: [wood('#24060a'), GILT, shell('#f3c9cf'), GILT] },
    metal: GOLD,
  },
};

export interface DressedParts {
  cloth: THREE.MeshStandardMaterial;
  wood: THREE.MeshPhysicalMaterial;
  trim: THREE.MeshStandardMaterial;
  brass: THREE.MeshStandardMaterial;
  /** The same frame and metal for racks cut from the table's own wood. */
  rackWood?: THREE.MeshPhysicalMaterial;
  rackTrim?: THREE.MeshStandardMaterial;
}

/** The pictures a dress needs, on loan. */
interface Pictures {
  id: string;
  sheet?: THREE.DataArrayTexture;
  walnut?: Scan;
}

/** How long a table waits for its pictures before it stands there without them. */
const PATIENCE = 1500;

/** The materials of one table, dressed as the table that is worn. */
export class TableFinish {
  private cloth;
  private wood;
  private trim;
  private brass;
  private rackWood;
  private rackTrim;
  private id = '';
  private pictures: Pictures = { id: '' };

  /** `half`: hold big pictures at half size (phones and tablets). */
  constructor(
    m: DressedParts,
    feltHalf: number,
    private half: boolean,
    private anisotropy: number,
  ) {
    this.cloth = clothMaterial(m.cloth, feltHalf);
    this.wood = frameMaterial(m.wood, 'table');
    this.trim = metalMaterial(m.trim, false);
    this.brass = metalMaterial(m.brass, true);
    this.rackWood = m.rackWood && frameMaterial(m.rackWood, 'rack');
    this.rackTrim = m.rackTrim && metalMaterial(m.rackTrim, false);
  }

  /**
   * Puts a table's dress on. The table before keeps its own until the new one's pictures are here; the first table,
   * and one whose pictures are late or never come, stands there without a drawing.
   */
  async wear(id: string) {
    if (!(id in TABLE_DRESSES)) id = 'classic-green';
    if (id === this.id) return;
    const first = !this.id;
    this.id = id;
    if (first) this.dress({ id });
    const late = first ? 0 : window.setTimeout(() => this.id === id && this.dress({ id }), PATIENCE);
    const [sheet, walnut] = await Promise.all([
      useSheet(id, this.anisotropy).catch(() => undefined),
      TABLE_DRESSES[id].frame.stuff === 'walnut' ? useScan('walnut', this.half, this.anisotropy).catch(() => undefined) : undefined,
    ]);
    window.clearTimeout(late);
    const got: Pictures = { id, sheet, walnut };
    if (this.id !== id) return this.giveBack(got);
    this.dress(got);
    this.giveBack(this.pictures);
    this.pictures = got;
  }

  private giveBack(p: Pictures) {
    if (p.sheet) releaseSheet(p.id);
    if (p.walnut) releaseScan('walnut', this.half);
  }

  private dress(p: Pictures) {
    const look = TABLE_DRESSES[p.id];
    this.cloth.wear(look.cloth, p.sheet);
    this.wood.wear(look.frame, p.sheet, p.walnut);
    this.trim.wear(look.metal);
    this.brass.wear(look.metal, p.sheet);
    this.rackWood?.wear(look.frame, undefined, p.walnut);
    this.rackTrim?.wear(look.metal);
  }
}
