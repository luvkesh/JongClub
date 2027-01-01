// The light both live pictures share, and how sharp they are drawn.
import * as THREE from 'three';
import type { CarvedPieces } from '../../../src/render/carvedTiles';

/**
 * How many points a picture is drawn with. It begins as sharp as the screen. A device that falls behind is given one step
 * less, and keeps it only if that made it faster: a phone that saves its battery draws 30 pictures a second however few
 * points they have, and there the tiles stay as sharp as they were.
 */
export class Pace {
  sharp = Math.min(window.devicePixelRatio || 1, 2.5);
  private gaps: number[] = [];
  private before: { sharp: number; gap: number } | null = null;
  private settled = false;
  constructor(private apply: () => void) {}
  /** After every picture: the milliseconds since the last one. */
  tick(ms: number) {
    if (this.settled || ms > 250) return;
    this.gaps.push(ms);
    if (this.gaps.length < 45) return;
    const g = this.gaps.sort((a, b) => a - b)[22];
    this.gaps = [];
    if (this.before) {
      if (g > this.before.gap * 0.88) {
        // it did not help: back to where it was, for good
        this.sharp = this.before.sharp;
        this.settled = true;
        this.apply();
        return;
      }
      this.before = null;
    }
    const floor = Math.min(1.5, window.devicePixelRatio || 1);
    if (g < 24 || this.sharp <= floor) {
      if (g < 24) this.settled = true;
      return;
    }
    this.before = { sharp: this.sharp, gap: g };
    this.sharp = Math.max(floor, this.sharp * 0.8);
    this.apply();
  }
  /** The picture was away from the screen: what was measured before says nothing about the next one. */
  rest() {
    this.gaps = [];
  }
}

/** The studio: dark, with a few tall soft lights, so a highlight travels over every edge and stroke as the tile turns. */
export function studio(renderer: THREE.WebGLRenderer) {
  const s = new THREE.Scene();
  const lamp = (w: number, h: number, x: number, y: number, z: number, c: string, power: number) => {
    const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ color: new THREE.Color(c).multiplyScalar(power), side: THREE.DoubleSide }));
    m.position.set(x, y, z);
    m.lookAt(0, 0, 0);
    s.add(m);
  };
  s.background = new THREE.Color('#1b1a1a');
  lamp(3.6, 6.4, -6, 2.4, 3.6, '#fffaf2', 8);
  lamp(1, 6.8, 6.2, 1.8, 2.8, '#f2f6ff', 10);
  lamp(8, 3, 0, 7, 1.8, '#ffffff', 7);
  lamp(3.4, 1.5, -1.6, 2.6, 8, '#ffffff', 5);
  lamp(1.1, 4.6, 3.4, 0.6, 7.4, '#fff6ea', 4);
  lamp(1.8, 5.4, -4, 1.4, -6.4, '#ffe2b4', 6);
  lamp(1.8, 5.4, 4.6, 1.4, -6, '#dbe8ff', 5);
  lamp(16, 16, 0, -6, 0, '#3a332c', 0.9);
  const pm = new THREE.PMREMGenerator(renderer);
  const t = pm.fromScene(s, 0.012).texture;
  pm.dispose();
  s.traverse((o) => {
    if (o instanceof THREE.Mesh) {
      o.geometry.dispose();
      (o.material as THREE.Material).dispose();
    }
  });
  return t;
}

/**
 * A phone may take the drawing memory back while the page is away. three.js brings back what it still holds; the studio's
 * light and the tiles' maps were only there, and are made again.
 */
export function onRestored(renderer: THREE.WebGLRenderer, scene: THREE.Scene, tiles: CarvedPieces[], then: () => void) {
  renderer.domElement.addEventListener('webglcontextrestored', () => {
    scene.environment = studio(renderer);
    tiles.forEach((t) => t.restore());
    then();
  });
}
