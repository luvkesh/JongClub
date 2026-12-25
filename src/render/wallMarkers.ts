// Tokens set on the wall once East's throw has broken it: a lotus with a stone at its heart on the first live stack
// (the front), an old coin with a square hole on the last stack of the main wall (the back), and a plum blossom let
// into bone on the marked section (the flower wall in India Rules, the dead wall in Riichi).

import * as THREE from 'three';
import { tokenGeometry, type Pieces } from './pieces';

type Key = 'front' | 'back' | 'seg';

interface Token {
  group: THREE.Group;
  at: THREE.Vector3 | null;
  /** When it was set down (drops in from just above). */
  t0: number;
}

const R = 0.092;
const H = 0.026;
const DROP_S = 0.35;

export class WallMarkers {
  readonly group = new THREE.Group();
  private tokens: Record<Key, Token>;

  constructor(scene: THREE.Scene, pieces: Pieces) {
    this.group.name = 'wall-markers';
    const make = (which: Key): Token => {
      const group = new THREE.Group();
      const m = new THREE.Mesh(tokenGeometry(which, R, H, pieces.fine), pieces.material);
      m.castShadow = true;
      group.add(m);
      group.visible = false;
      this.group.add(group);
      return { group, at: null, t0: 0 };
    };
    this.tokens = { front: make('front'), back: make('back'), seg: make('seg') };
    scene.add(this.group);
  }

  /** Where each token sits (null hides it); a token moving to a new place drops in again. */
  set(key: Key, at: THREE.Vector3 | null, now: number) {
    const t = this.tokens[key];
    if (!at) {
      t.at = null;
      t.group.visible = false;
      return;
    }
    if (!t.at || t.at.distanceToSquared(at) > 1e-4) t.t0 = now;
    t.at = at.clone();
    t.group.visible = true;
  }

  /** Per frame; true while a token is still dropping into place. */
  update(now: number): boolean {
    let busy = false;
    for (const t of Object.values(this.tokens)) {
      if (!t.at) continue;
      const k = Math.min(1, Math.max(0, (now - t.t0) / DROP_S));
      const e = 1 - (1 - k) * (1 - k);
      t.group.position.copy(t.at);
      t.group.position.y += (1 - e) * 0.32;
      t.group.rotation.y = (1 - e) * 1.4;
      if (k < 1) busy = true;
    }
    return busy;
  }
}
