// Tile racks, as at a club table: every seat's hand stands on a rack, in the
// style equipped from The Atelier. All four racks match, as a set does at a club
// table. rackShape.ts is their geometry, rackDress.ts what they are made of.
// Your own rack holds the hand leaning back toward you. Each opponent's rack
// has a raised step for the standing hand and, in front of it, a shallow
// sloped shelf where their called sets (and flowers) are laid out, high enough
// to be seen over the wall and tilted toward the middle of the table so they
// read from your seat at every camera angle.

import * as THREE from 'three';
import { TABLE_RACK, rackId } from '../cosmetics/racks';
import { FLAT_IOR } from './polish';
import { RackFinish, type RackMaterials } from './rackDress';
import { handRack, oppRack, type Fine, type HandShape, type RackMeshes, type RackPlan } from './rackShape';
import type { QualityTier } from './quality';

/** Your hand leans back toward you at this angle (radians about the rack's long axis). */
export const HAND_LEAN = 0.62;
/** Your hand stands this much higher than the felt: the rack's base. */
export const HAND_RAISE = 0.07;

/**
 * Every rack carries a set ledge level with the top of the two-high wall
 * (two tiles lying flat), so revealed sets on it are never hidden behind a wall.
 */
export const LEDGE_Y = 0.47;

/** Opponent racks, in the seat's local frame (+z runs out from the centre toward the player). */
export const OPP_RACK = {
  /** Length along the table edge. */
  length: 6.0,
  /** Inner edge, by the wall. */
  z0: 3.1,
  /** Where the shelf's lip ends and called tiles start. */
  shelfZ: 3.15,
  /** Shelf surface height at shelfZ: the set ledge. */
  shelfY: LEDGE_Y,
  /** Shelf slope, rising toward the player (radians). */
  slope: 0.21,
  /** Where the shelf meets the hand step. */
  stepZ: 3.62,
  /** The hand step's surface (the shelf's height where it meets the step). */
  stepY: LEDGE_Y + 0.47 * Math.tan(0.21),
  /** Outer edge. */
  z1: 4.02,
  /** Standing hand tiles' centre line. */
  handZ: 3.8,
};

/**
 * Your rack's set ledge, in front of your hand (toward the centre): its front
 * edge is level with the wall's top, and it leans toward you like a lectern so
 * your revealed sets face you over the wall.
 */
export const MY_LEDGE = {
  /** Front edge, just behind your wall. */
  z0: 3.1,
  /** Where the ledge meets your rack's base. */
  z1: 3.86,
  /** Surface height at its front edge. */
  y0: LEDGE_Y + 0.02,
  /** Lean toward you (radians): the surface falls toward your hand. */
  tilt: 0.16,
};

/** Height of your set ledge's surface at local depth z. */
export function myLedgeHeight(z: number) {
  return MY_LEDGE.y0 - (z - MY_LEDGE.z0 - 0.03) * Math.tan(MY_LEDGE.tilt);
}

/** Your ledge's surface normal: up, leaning toward you. */
export const MY_LEDGE_NORMAL = new THREE.Vector3(0, Math.cos(MY_LEDGE.tilt), Math.sin(MY_LEDGE.tilt));

/** Height of the opponent shelf surface at local depth z. */
export function shelfHeight(z: number) {
  return OPP_RACK.shelfY + (z - OPP_RACK.shelfZ) * Math.tan(OPP_RACK.slope);
}

/** The shelf's surface normal in the seat's local frame: up, leaning toward the centre. */
export const SHELF_NORMAL = new THREE.Vector3(0, Math.cos(OPP_RACK.slope), -Math.sin(OPP_RACK.slope));

export interface HumanRackFit {
  /** Your hand tiles' scale. */
  scale: number;
  /** Their resting centre line (local z). */
  z: number;
  /** Tile size and depth before scaling. */
  tw: number;
  th: number;
  td: number;
}

/** Your rack's measures, cut to the hand: a base the tiles' feet rest on and a board along the lower half of their backs. */
function handShape(f: HumanRackFit, length: number, ledge: boolean): HandShape {
  const h = (f.th * f.scale) / 2,
    d = (f.td * f.scale) / 2;
  // The hand leans back: up along a tile, and out of its face.
  const up = [Math.cos(HAND_LEAN), -Math.sin(HAND_LEAN)],
    out = [Math.sin(HAND_LEAN), Math.cos(HAND_LEAN)];
  const foot = (s: number) => ({ y: h + 0.03 + HAND_RAISE - up[0] * h + out[0] * d * s, z: f.z - up[1] * h + out[1] * d * s });
  const back = foot(-1),
    front = foot(1);
  const rest = f.th * f.scale * 0.5,
    thick = 0.05;
  return {
    ledge: ledge ? { z0: MY_LEDGE.z0, y0: MY_LEDGE.y0, tilt: MY_LEDGE.tilt } : null,
    z0: back.z - 0.16,
    z1: front.z + 0.1,
    top: back.y + 0.005,
    back: back.z,
    rest: { h: rest, t: thick, at: [back.z + (up[1] * rest) / 2 - out[1] * (thick / 2 + 0.004), back.y + (up[0] * rest) / 2 - out[0] * (thick / 2 + 0.004)], lean: HAND_LEAN },
    length,
  };
}

/** The materials racks are made of, before they are dressed. */
export function rackMaterials(tier: QualityTier): RackMaterials {
  const m = {
    wood: new THREE.MeshPhysicalMaterial({ clearcoat: 0.65 }),
    metal: new THREE.MeshStandardMaterial({ metalness: 1, envMapIntensity: 1.35 }),
    lining: tier === 'high' ? new THREE.MeshPhysicalMaterial({ roughness: 0.92, sheen: 0.3, sheenRoughness: 0.7, envMapIntensity: 0.4 }) : new THREE.MeshStandardMaterial({ roughness: 0.92, envMapIntensity: 0.4 }),
  };
  // Seen from above, a full polish mirrors the ceiling and turns dark wood grey.
  m.wood.ior = FLAT_IOR;
  // The shade in the hollows of their mouldings is kept in the corners' colours.
  for (const k of Object.values(m)) k.vertexColors = true;
  return m;
}

/** Your rack or an opponent's as three meshes in the given materials. */
export function rackMesh(parts: RackMeshes, mats: RackMaterials) {
  const g = new THREE.Group();
  for (const slot of ['wood', 'metal', 'lining'] as const) {
    if (!parts[slot].attributes.position.count) continue;
    const m = new THREE.Mesh(parts[slot], mats[slot]);
    m.castShadow = slot === 'wood';
    m.receiveShadow = true;
    m.userData.rackSlot = slot;
    g.add(m);
  }
  return g;
}

const freed = (g: THREE.Group) => {
  for (const c of g.children) (c as THREE.Mesh).geometry.dispose();
  g.clear();
};
const asKey = (p: RackPlan) => `${p.castCheeks}${p.studs}${p.gem}${p.second}`;

export class Racks {
  readonly group = new THREE.Group();
  /** One rack per screen quadrant (0 yours, 1 right, 2 across, 3 left). */
  private quads: THREE.Group[] = [];
  private human = new THREE.Group();
  private humanKey = '';
  /** Your rack's current length (its set ledge runs the same length). */
  humanLength = 6;
  private fit: { f: HumanRackFit; width: number } | null = null;
  private mats: RackMaterials;
  private finish: RackFinish;
  private plan: RackPlan | null = null;
  private style = TABLE_RACK;
  private tableId = 'classic-green';

  /** `half`: hold big pictures at half size (phones and tablets). */
  constructor(
    private tier: QualityTier,
    half: boolean,
    anisotropy: number,
  ) {
    this.mats = rackMaterials(tier);
    for (let q = 0; q < 4; q++) {
      const g = new THREE.Group();
      g.rotation.y = (q * Math.PI) / 2;
      this.quads.push(g);
      this.group.add(g);
    }
    this.quads[0].add(this.human);
    this.finish = new RackFinish(this.mats, (plan) => this.cut(plan), half, anisotropy);
    this.dress();
  }

  private get fine(): Fine {
    return this.tier === 'low' ? 2 : this.tier === 'medium' ? 3 : 4;
  }

  /** Cuts all four racks to a plan. The three across from you share their geometry. */
  private cut(plan: RackPlan) {
    if (this.plan && asKey(plan) === asKey(this.plan)) return;
    this.plan = plan;
    freed(this.quads[1]);
    const parts = oppRack(OPP_RACK, plan, this.fine);
    for (let q = 1; q < 4; q++) {
      this.quads[q].clear();
      this.quads[q].add(...rackMesh(parts, this.mats).children);
    }
    this.humanKey = '';
    if (this.fit) this.fitHuman(this.fit.f, this.fit.width);
  }

  private dress() {
    void this.finish.wear(this.style, this.tableId);
  }

  /** Equip racks (cosmetics/racks.ts id). They change when their pictures are here. */
  setStyle(id: string) {
    this.style = rackId(id);
    this.dress();
  }

  get styleId() {
    return this.style;
  }

  /** The table changed: the free racks are cut from its wood and lined with its cloth. */
  setTable(id: string) {
    this.tableId = id;
    this.dress();
  }

  /** Rebuild your rack for the hand's scale and length (cheap; only when they change). */
  fitHuman(f: HumanRackFit, handWidth: number) {
    this.fit = { f, width: handWidth };
    const length = Math.round(Math.max(4.6, Math.min(8.2, handWidth + 0.6)) * 10) / 10;
    const key = `${f.scale.toFixed(3)}:${f.z}:${length}`;
    if (key === this.humanKey || !this.plan) return;
    this.humanKey = key;
    this.humanLength = length;
    freed(this.human);
    this.human.add(...rackMesh(handRack(handShape(f, length, true), this.plan, this.fine), this.mats).children);
  }

  /** Which quadrants have a rack (a three-seat table leaves one empty), and whether yours shows. `still`: it is simply there. */
  setVisible(quadrants: boolean[], humanShown: boolean, still = false) {
    this.quads.forEach((g, q) => (g.visible = quadrants[q]));
    if (humanShown && !this.human.visible && !still) this.away = 1;
    this.human.visible = humanShown;
  }

  /** How far your rack still is from its place when it is set down on the table: 1 to 0. */
  private away = 0;

  /** Per frame, `dt` in seconds. True while your rack is on its way. */
  update(dt: number) {
    if (!this.away) return false;
    this.away = Math.max(0, this.away - dt / 0.45);
    const e = this.away * this.away;
    this.human.position.set(0, e * 0.9, e * 1.1);
    return true;
  }

  /**
   * Orientation of a called tile on an opponent's shelf: face along the shelf
   * normal, its top pointing to the seat that owns it so it faces the table
   * (on your own ledge, away from you). Face down tiles (a concealed kong's ends) turn over.
   * `tilt` leans the face toward the centre (the shelf's slope by default).
   */
  static shelfQuat(quadrant: number, faceDown: boolean, tilt = OPP_RACK.slope) {
    const qq = new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(0, 1, 0), (quadrant * Math.PI) / 2);
    const n = new THREE.Vector3(0, Math.cos(tilt), -Math.sin(tilt)).applyQuaternion(qq);
    // Your own ledge reads upright from your seat; every opponent's tiles turn to face the table,
    // their foot toward the centre and their top toward the player who owns them.
    const g = quadrant === 0 ? new THREE.Vector3(0, 0, -1) : new THREE.Vector3(0, 0, 1).applyQuaternion(qq);
    const up = g.addScaledVector(n, -g.dot(n)).normalize();
    const z = faceDown ? n.clone().negate() : n;
    const x = new THREE.Vector3().crossVectors(up, z).normalize();
    return new THREE.Quaternion().setFromRotationMatrix(new THREE.Matrix4().makeBasis(x, up, z));
  }

}
