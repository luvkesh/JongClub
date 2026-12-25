// Changes what a table or a set of racks wears. A dress needs pictures (its ornament, sometimes the walnut scan) that
// come from the network, so the old dress stays on until the new one's are here; a dress whose pictures are late or
// never come is worn without them.

import type * as THREE from 'three';
import { releaseScan, useScan, type Scan } from './scans';
import { releaseSheet, useSheet, type SheetOf } from './tableOrnament';

export interface Pictures {
  sheet?: THREE.DataArrayTexture;
  walnut?: Scan;
}

/** Which pictures a dress needs: whose sheet, and whether it is cut from the scanned walnut. */
export interface Needs {
  of: SheetOf;
  id: string;
  scanned: boolean;
}

/** How long a dress waits for its pictures before it is worn without them, in milliseconds. */
const PATIENCE = 1500;

export class Wardrobe {
  private worn = '';
  private lent: (Pictures & Needs) | null = null;

  /** `dress` puts it on. `half`: hold big pictures at half size (phones and tablets). */
  constructor(
    private dress: (key: string, p: Pictures) => void,
    private half: boolean,
    private anisotropy: number,
  ) {}

  async wear(key: string, needs: Needs) {
    if (key === this.worn) return;
    const first = !this.worn;
    this.worn = key;
    if (first) this.dress(key, {});
    const late = first ? 0 : window.setTimeout(() => this.worn === key && this.dress(key, {}), PATIENCE);
    const [sheet, walnut] = await Promise.all([
      useSheet(needs.of, needs.id, this.anisotropy).catch(() => undefined),
      needs.scanned ? useScan('walnut', this.half, this.anisotropy).catch(() => undefined) : undefined,
    ]);
    window.clearTimeout(late);
    const got = { ...needs, sheet, walnut };
    // Something else was put on meanwhile.
    if (this.worn !== key) return this.giveBack(got);
    this.dress(key, got);
    if (this.lent) this.giveBack(this.lent);
    this.lent = got;
  }

  private giveBack(p: Pictures & Needs) {
    if (p.sheet) releaseSheet(p.of, p.id);
    if (p.walnut) releaseScan('walnut', this.half);
  }
}
