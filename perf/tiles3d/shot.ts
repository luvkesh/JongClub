// Tile 3D harness (perf/tiles3d): exports a set's faces, surface maps, body and back finishes for the
// Blender renders (blender/), and shoots the game's own three.js close-ups for before/after pictures.
import * as THREE from 'three';
import '../../src/render/tilePicture';
import { jewelStudio, jewelTiles } from '../../src/render/tilePicture';
import { carvedLook, drawBackOnce, drawBodyOnce, drawFaceOnce, loadTileFonts, tileSetPreview, withTileSet, currentTileSet } from '../../src/render/tileFaces';
import { CARVE_H, CARVE_W, CUT_H, CUT_MIN, CUT_SPAN, CUT_W, FAR_H, FAR_W, GROOVE, layFace, loadBack, loadCarved } from '../../src/render/carvedFaces';
import { CARVED_R, SEAM } from '../../src/render/carvedTiles';
import { FINISH } from '../../src/render/tileMaterials';
import { TD, TH } from '../../src/render/tileShape';

const url = (c: HTMLCanvasElement) => c.toDataURL('image/png');

/** Faces (colour + surface: R relief, G roughness, B metalness), body and back, and the set's style. */
async function dump(id: string, kinds: number[], scale = Number(new URLSearchParams(location.search).get("scale") ?? 4)) {
  await loadTileFonts();
  return withTileSet(id, () => {
    const st = currentTileSet();
    const faces: Record<number, { face: string; surface: string }> = {};
    const gf = FINISH[st.ground];
    const rough = Math.max(0.08, Math.min(0.5, gf.roughness + 0.04));
    for (const k of kinds) {
      const { face, surface } = drawFaceOnce(k, scale, rough);
      faces[k] = { face: url(face), surface: url(surface) };
    }
    return { style: st, finish: { body: FINISH[st.bodyFinish], back: FINISH[st.backFinish], ground: gf }, faces, body: url(drawBodyOnce()), back: url(drawBackOnce()) };
  });
}

/** One tile, large, in the Atelier studio (plus one face down behind it). */
async function closeup(id: string, kind = 31, w = 900, h = 900) {
  await Promise.all([loadTileFonts(), loadCarved(30_000), loadBack(id, 30_000)]);
  return withTileSet(id, () => {
    const st = currentTileSet();
    const studio = jewelStudio(w, h, st.stage === 'suede' ? '#1d5240' : '#2a2622');
    const tiles = jewelTiles({ seg: 6, faceScale: 4 });
    const g = tiles.tile(kind);
    g.position.set(-0.05, TH / 2, 0);
    g.rotation.y = 0.42;
    studio.show(g);
    const down = tiles.tile(null);
    down.rotation.set(Math.PI / 2, 0, -0.5);
    down.position.set(0.24, TD / 2, -0.28);
    studio.show(down);
    const cam = new THREE.PerspectiveCamera(24, w / h, 0.05, 30);
    cam.position.set(0.25, 0.52, 1.25);
    cam.lookAt(0.03, 0.17, -0.05);
    const u = studio.shoot(cam);
    tiles.dispose();
    return u;
  });
}

/** A carved set's cut and ink maps, as grey pictures, with what it takes to read them (scripts/blender/carved_tile.py). */
async function dumpCarved(id: string, kinds: number[]) {
  if (!(await loadCarved(30_000)) || !(await loadBack(id, 30_000))) throw new Error('no cut maps');
  const grey = (a: Uint8Array, w: number, h: number, k = 1) => {
    const c = document.createElement('canvas');
    c.width = w;
    c.height = h;
    const g = c.getContext('2d')!;
    const im = g.createImageData(w, h);
    for (let i = 0; i < a.length; i++) im.data.set([a[i] * k, a[i] * k, a[i] * k, 255], i * 4);
    g.putImageData(im, 0, 0);
    return url(c);
  };
  return withTileSet(id, () => {
    const cut = new Uint8Array(CUT_W * CUT_H),
      ink = new Uint8Array(FAR_W * FAR_H);
    const maps: Record<string, { cut: string; ink: string }> = {};
    for (const k of [...kinds, -1]) {
      layFace(k, { labels: true, set: id }, cut, ink, null);
      maps[k < 0 ? 'back' : k] = { cut: grey(cut, CUT_W, CUT_H), ink: grey(ink, FAR_W, FAR_H, 64) };
    }
    return { maps, style: currentTileSet(), look: { look: carvedLook(), min: CUT_MIN, span: CUT_SPAN, w: CARVE_W, h: CARVE_H, groove: GROOVE, r: CARVED_R, seam: SEAM } };
  });
}

/** A set at a glance: five faces standing, as large as a phone shows them in the hand, and three backs behind. */
async function sheet(id: string, kinds = [4, 13, 22, 32, 31], w = 860, h = 620) {
  await Promise.all([loadTileFonts(), loadCarved(30_000), loadBack(id, 30_000)]);
  return withTileSet(id, () => {
    const st = currentTileSet();
    const studio = jewelStudio(w, h, st.stage === 'suede' ? '#1d5240' : '#2a2622');
    const tiles = jewelTiles({ seg: 5 });
    kinds.forEach((k, i) => {
      const g = tiles.tile(k);
      g.position.set((i - (kinds.length - 1) / 2) * 0.325, TH / 2, 0);
      studio.show(g);
    });
    // Backs up in front, in a row as in a wall, the last one turned to show its side.
    for (let i = 0; i < 5; i++) {
      const g = tiles.tile(null);
      g.rotation.set(Math.PI / 2, 0, i === 4 ? -0.5 : 0);
      g.position.set((i - 2) * 0.306 + (i === 4 ? 0.09 : -0.04), TD / 2, 0.66);
      studio.show(g);
    }
    const cam = new THREE.PerspectiveCamera(26, w / h, 0.05, 30);
    cam.position.set(0, 1.62, 2.75);
    cam.lookAt(0, 0.1, 0.33);
    const u = studio.shoot(cam);
    tiles.dispose();
    return u;
  });
}

/** The backs, six side by side as in a wall, seen from above. */
async function backs(id: string, w = 1500, h = 720) {
  await Promise.all([loadTileFonts(), loadCarved(30_000), loadBack(id, 30_000)]);
  return withTileSet(id, () => {
    const st = currentTileSet();
    const studio = jewelStudio(w, h, st.stage === 'suede' ? '#1d5240' : '#2a2622');
    const tiles = jewelTiles({ seg: 5 });
    for (let i = 0; i < 6; i++) {
      const g = tiles.tile(null, 5 - i);
      g.rotation.set(Math.PI / 2, 0, Math.PI);
      g.position.set((i - 2.5) * 0.302, TD / 2, 0.2);
      studio.show(g);
    }
    const cam = new THREE.PerspectiveCamera(24, w / h, 0.05, 30);
    cam.position.set(0, 1.95, 1.1);
    cam.lookAt(0, 0.05, 0.16);
    const u = studio.shoot(cam);
    tiles.dispose();
    return u;
  });
}

async function portrait(id: string) {
  await Promise.all([loadTileFonts(), loadCarved(30_000), loadBack(id, 30_000)]);
  return tileSetPreview(id, 960, 528);
}
Object.assign(window, { dump, dumpCarved, closeup, portrait, sheet: (id: string) => sheet(id), backs: (id: string) => backs(id), ready: true });
