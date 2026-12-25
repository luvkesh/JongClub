// How each set of racks is dressed: its wood, its metal, what lines its ledges and how its bands are worked. The
// drawings that go with them are in public/racks (scripts/table); rackShape.ts is what they are cut to. Each rack is
// what Mei says of it in the shop (cosmetics/pitch.ts). The free one is cut from the wood of the table it stands on.

import * as THREE from 'three';
import { frameMaterial, metalMaterial, type Cut, type FrameLook, type Inlay, type MetalLook, type RackWork } from './joinery';
import type { BandName, RackPlan } from './rackShape';
import { liningMaterial, type LiningLook } from './tableCloth';
import { BRASS, GOLD, SILVER, TABLE_DRESSES, metal, shell, wood } from './tableDress';
import { Wardrobe } from './wardrobe';

export interface RackDress {
  frame: FrameLook;
  metal: MetalLook;
  lining: LiningLook;
  work: RackWork;
  plan: RackPlan;
}

const jade = (c: string): Inlay => ({ c, as: 'jade' });

/** Ornament let in level with the surface. */
const FLUSH: Cut = { relief: 0, inks: [1, 1, 1, 1] };
/** Carved from the wood, with the rails and settings in metal or stone. */
const CARVED: Cut = { relief: 0.011, inks: [0, 1, 1, 1] };
const cuts = (front: Cut, ledge = FLUSH): Record<BandName, Cut> => ({ front, ledge, ring: FLUSH, cheek: FLUSH });
const plan = (p: Partial<RackPlan> = {}): RackPlan => ({ castCheeks: true, studs: false, gem: false, second: false, ...p });

export const RACK_DRESSES: Record<string, RackDress> = {
  // Hand-oiled walnut, coins carved along it, green baize and brass ends.
  'rack-walnut': {
    frame: { stuff: 'walnut', c: ['#6e4429', '#442716', '#22110a'], grain: [26, 0.3, 0.35, 0], polish: 0.4, rough: 0.42, inlay: [wood('#2a150b'), metal('#c99f58'), wood('#d9b98a'), wood('#1c100a')] },
    metal: BRASS,
    lining: { kind: 'baize', c: '#1d4a36', gold: '#c99f52' },
    work: { cuts: cuts(CARVED) },
    plan: plan(),
  },
  // French-polished rosewood, clouds of brass let into its ledges, oxblood leather.
  'rack-rosewood': {
    frame: { stuff: 'timber', c: ['#742a1a', '#3c120b', '#180504'], grain: [24, 0.34, 0.75, 0], polish: 1, rough: 0.28, inlay: [wood('#250a06'), metal('#d4ad62'), metal('#e8c988'), metal('#d4ad62')] },
    metal: { ...BRASS, c: '#d8b268' },
    lining: { kind: 'leather', c: '#4c1315', gold: '#d9b36a' },
    work: { cuts: cuts(CARVED) },
    plan: plan(),
  },
  // A travelling games trunk: walnut and pale beech, brass corners and rivets, green suede.
  'rack-trunk': {
    frame: { stuff: 'walnut', c: ['#65402a', '#3d2415', '#1d0f08'], grain: [26, 0.3, 0.35, 0], polish: 0.5, rough: 0.4, inlay: [wood('#1f110a'), metal('#c8a258'), wood('#dcb98c'), wood('#1c100a')] },
    metal: { c: '#c8a258', rough: 0.26, patina: '#43301a', age: 0.7 },
    lining: { kind: 'suede', c: '#14473a', gold: '#c8a258' },
    work: { cuts: cuts(CARVED), second: ['#dcb98c', '#c49a68', '#8f6a42'] },
    plan: plan({ studs: true, second: true }),
  },
  // Mirror-black lacquer, fans and waves raised on it in gold, cinnabar velvet.
  'rack-lacquer': {
    frame: { stuff: 'lacquer', c: ['#080708', '#191618', '#e3bd6a'], polish: 1, rough: 0.16, inlay: [metal('#a87c38'), metal('#e0b765'), metal('#e8c988'), metal('#e0b765')] },
    metal: GOLD,
    lining: { kind: 'velvet', c: '#6b1713', gold: '#e3bd6a' },
    work: { cuts: cuts({ relief: 0.005, inks: [1, 1, 1, 1] }) },
    plan: plan(),
  },
  // Ebony with panels of mother of pearl set in silver, midnight velvet.
  'rack-pearl': {
    frame: { stuff: 'timber', c: ['#241a16', '#140e0c', '#070504'], grain: [36, 0.25, 0.5, 0], polish: 1, rough: 0.22, inlay: [wood('#0a0605'), metal('#d8dade'), shell('#efe9f2'), shell('#e2eef0')] },
    metal: SILVER,
    lining: { kind: 'velvet', c: '#2a2440', gold: '#c9c6d6' },
    work: { cuts: cuts({ relief: 0.007, inks: [0, 1, 1, 1] }) },
    plan: plan(),
  },
  // Dark zitan, cartouches of carved jade in gold, a jade cabochon in every medallion.
  'rack-jade': {
    frame: { stuff: 'timber', c: ['#4e241c', '#2b100c', '#150706'], grain: [30, 0.26, 0.6, 0], polish: 0.9, rough: 0.3, inlay: [wood('#170806'), metal('#d9b25f'), jade('#4f9e78'), metal('#d9b25f')] },
    metal: GOLD,
    lining: { kind: 'velvet', c: '#0f4a3a', gold: '#d9b25f' },
    work: { cuts: cuts(CARVED), gem: '#2f8a5c' },
    plan: plan({ gem: true }),
  },
  // The emperor's own: gilt all over, clouds drifting round jade and rubies, crimson velvet.
  'rack-gilt': {
    frame: { stuff: 'leaf', c: ['#f3bd68', '#d6904a', '#8c4a1e'], polish: 0.45, rough: 0.2, inlay: [wood('#7a3f16'), metal('#ffe0a0'), jade('#3f9a6c'), jade('#b0122a')] },
    metal: { ...GOLD, c: '#f0cd7c' },
    lining: { kind: 'velvet', c: '#6a0e16', gold: '#f0cd7c' },
    work: { cuts: cuts(CARVED, { relief: 0.006, inks: [0, 1, 1, 1] }), gem: '#b0122a' },
    plan: plan({ gem: true }),
  },
};

/** The free racks: the table's own frame and metal, its border carved along them, its cloth a shade deeper on their ledges. */
export function rackOfTable(tableId: string): RackDress {
  const t = TABLE_DRESSES[tableId];
  // Carving would be lost in polished black, so on lacquer and dark marble the border is raised in metal.
  const front: Cut = t.frame.stuff === 'lacquer' || t.frame.stuff === 'nero' ? { relief: 0.004, inks: [0, 1, 1, 1] } : { relief: 0.009, inks: [0, 0, 0, 0] };
  return {
    frame: t.frame,
    metal: t.metal,
    lining: { kind: t.cloth.kind, c: `#${new THREE.Color(t.cloth.c).multiplyScalar(0.72).getHexString()}`, gold: t.cloth.gold },
    work: { cuts: { ...cuts(front), cheek: { ...FLUSH, only: 1 } } },
    plan: plan({ castCheeks: false }),
  };
}

export interface RackMaterials {
  wood: THREE.MeshPhysicalMaterial;
  metal: THREE.MeshStandardMaterial;
  lining: THREE.MeshStandardMaterial;
}

/** The materials of a table's racks, dressed as the racks that are equipped. */
export class RackFinish {
  private wardrobe: Wardrobe;
  private asked = new Map<string, { dress: RackDress; sheetOf: 'tables' | 'racks' }>();

  /** `cut` hears which plan the racks must have before a dress that needs it goes on. */
  constructor(m: RackMaterials, cut: (plan: RackPlan) => void, half: boolean, anisotropy: number) {
    const frame = frameMaterial(m.wood, 'rack'), trim = metalMaterial(m.metal, 'rack'), lining = liningMaterial(m.lining);
    this.wardrobe = new Wardrobe(
      (key, { sheet, walnut }) => {
        const { dress, sheetOf } = this.asked.get(key)!;
        cut(dress.plan);
        frame.wear(dress.frame, sheet, walnut, { ...dress.work, sheetOf });
        trim.wear(dress.metal, sheet, sheetOf);
        lining.wear(dress.lining);
      },
      half,
      anisotropy,
    );
  }

  /** Puts on the racks `id`; the free ones follow the table `tableId`. */
  wear(id: string, tableId: string) {
    const own = RACK_DRESSES[id];
    const key = own ? id : `table/${tableId}`;
    if (!this.asked.has(key)) this.asked.set(key, own ? { dress: own, sheetOf: 'racks' } : { dress: rackOfTable(tableId), sheetOf: 'tables' });
    const { dress, sheetOf } = this.asked.get(key)!;
    return this.wardrobe.wear(key, { of: sheetOf, id: own ? id : tableId, scanned: dress.frame.stuff === 'walnut' });
  }
}
