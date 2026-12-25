// Tile 3D harness (perf/tiles3d): exports a set's faces, surface maps, body and back finishes for the
// Blender renders (blender/), and shoots the game's own three.js close-ups for before/after pictures.
import * as THREE from 'three';
import '../../src/render/tilePicture';
import { jewelStudio, jewelTiles } from '../../src/render/tilePicture';
import { UI_FACE_SCALE, carvedLook, drawBackOnce, drawBodyOnce, drawFace, drawFaceOnce, loadTileFonts, tileSetPreview, withTileSet, currentTileSet } from '../../src/render/tileFaces';
import { CARVE_H, CARVE_W, CUT_H, CUT_MIN, CUT_SPAN, CUT_W, FAR_H, FAR_W, FLAT_FRAMED, GROOVE, groundReady, layFace, loadBack, loadCarved, loadGround } from '../../src/render/carvedFaces';
import { CARVED_LOOKS, backCells } from '../../src/render/carvedLooks';
import { CARVED_R, CarvedMaps, SEAM, carvedGeometry, carvedMaterial } from '../../src/render/carvedTiles';
import { previewRenderer } from '../../src/render/previewRenderer';
import { FINISH } from '../../src/render/tileMaterials';
import { TD, TH, TW } from '../../src/render/tileShape';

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
async function dumpCarved(id: string, tiles: string[]) {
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
    for (const t of tiles) {
      layFace(t[0] === 'b' ? -1 - Number(t.slice(1)) : Number(t), { labels: true, set: id }, cut, ink, null);
      maps[t] = { cut: grey(cut, CUT_W, CUT_H), ink: grey(ink, FAR_W, FAR_H, 64) };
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

/**
 * What the shader says of a tile's face or side, as a picture and with no light on it. `out` is the GLSL value drawn;
 * `colour` when it is one. `seen` sets the tile in front of the camera, `w` x `h` tile units of it fill the picture.
 */
function bare(id: string, out: string, colour: boolean, w: number, h: number, pxH: number, grain: number, kind = 0, seen = new THREE.Matrix4(), near = TD / 2, labels = false) {
  const { renderer: r } = previewRenderer();
  const maps = new CarvedMaps(labels, 8, id, [{ kind }]);
  const m = carvedMaterial(maps, 'high', CARVED_LOOKS[id], { lift: 0, room: false });
  const own = m.onBeforeCompile;
  m.onBeforeCompile = (sh, x) => {
    own.call(m, sh, x);
    sh.fragmentShader = sh.fragmentShader
      .replace('#include <opaque_fragment>', `gl_FragColor = vec4(${out}, 1.0);`)
      .replace('#include <tonemapping_fragment>', '')
      .replace('relief *= 1.0 - smoothstep(4.0, 8.0, foot);', 'relief = 0.0;');
    if (!colour) sh.fragmentShader = sh.fragmentShader.replace('#include <colorspace_fragment>', '');
  };
  m.customProgramCacheKey = () => `bare:${out}`;
  const g = carvedGeometry(8);
  g.setAttribute('aFace', new THREE.InstancedBufferAttribute(new Float32Array([0, 0, 0, 0]), 4));
  g.setAttribute('aGlow', new THREE.InstancedBufferAttribute(new Float32Array([1, 1, 1, grain]), 4));
  const mesh = new THREE.InstancedMesh(g, m, 1);
  mesh.setMatrixAt(0, seen);
  mesh.frustumCulled = false;
  const scene = new THREE.Scene();
  scene.add(mesh);
  const D = 60;
  const cam = new THREE.PerspectiveCamera((2 * Math.atan(h / 2 / (D - near)) * 180) / Math.PI, w / h, 1, 200);
  cam.position.z = D;
  const prev = { size: r.getSize(new THREE.Vector2()), pr: r.getPixelRatio() };
  r.setPixelRatio(1);
  r.setSize(Math.round((pxH * w) / h), pxH, false);
  r.render(scene, cam);
  const c = document.createElement('canvas');
  c.width = r.domElement.width;
  c.height = r.domElement.height;
  c.getContext('2d')!.drawImage(r.domElement, 0, 0);
  r.setPixelRatio(prev.pr);
  r.setSize(prev.size.x, prev.size.y, false);
  maps.dispose();
  m.dispose();
  g.dispose();
  return c;
}

/** How each side of the block is turned to the camera, and its width, height and distance from the middle. */
const SIDES: Record<string, [turn: THREE.Euler, w: number, h: number, near: number]> = {
  front: [new THREE.Euler(), TW, TH, TD / 2],
  back: [new THREE.Euler(0, Math.PI, 0), TW, TH, TD / 2],
  right: [new THREE.Euler(0, -Math.PI / 2, 0), TD, TH, TW / 2],
  left: [new THREE.Euler(0, Math.PI / 2, 0), TD, TH, TW / 2],
  top: [new THREE.Euler(Math.PI / 2, 0, 0), TW, TD, TH / 2],
  bottom: [new THREE.Euler(-Math.PI / 2, 0, 0), TW, TD, TH / 2],
};

/**
 * One tile of a set for the Cycles pictures (scripts/blender/carved_tile.py): of every side its colour, its surface
 * (roughness, metal, coat) and how far it leans, as the shader has them. `tile` is a kind, or b and which part of the
 * picture on the backs it shows; `piece` (0 to 1) which piece of its stone or wood it is cut from.
 */
async function bareTile(id: string, tile: string, piece: number, px = 1600) {
  await Promise.all([loadCarved(30_000), loadBack(id, 30_000)]);
  const out: Record<string, string> = {};
  const behind = tile[0] === 'b',
    n = backCells(id);
  const kind = behind ? 0 : Number(tile);
  const grain = piece + (behind ? (n - Number(tile.slice(1))) % n : 0);
  for (const [side, [turn, w, h, near]] of Object.entries(SIDES)) {
    const fine = side === (behind ? 'back' : 'front');
    if (!fine && (side === 'back' || side === 'front')) continue;
    const m = new THREE.Matrix4().makeRotationFromEuler(turn);
    const pxH = Math.round((fine ? px : px * 0.6) * (h / TH));
    for (const [name, v] of [
      ['c', 'tileC'],
      ['s', 'vec3(tileRough, tileMetal, tileCoat)'],
      ['n', 'tileBend * 0.5 + 0.5'],
    ])
      out[`${side}-${name}`] = url(bare(id, v, name === 'c', w, h, pxH, grain, kind, m, near, true));
  }
  return out;
}

/** The bare ground of a set's face for the flat pictures (carvedFaces.ts FLAT_*): four tiles' worth, two by two. */
async function ground(id: string, h = 384) {
  await Promise.all([loadCarved(30_000), loadBack(id, 30_000)]);
  const framed = !!CARVED_LOOKS[id].frame;
  const [w1, h1] = framed ? [FLAT_FRAMED * CARVE_W, FLAT_FRAMED * CARVE_H] : [CARVE_W, CARVE_H];
  const c = document.createElement('canvas');
  c.width = (h * 3) / 2;
  c.height = h * 2;
  const g = c.getContext('2d')!;
  // A frame is metal: with no light on it, its own lean says where it is bright.
  const lit = framed ? 'bodyC * (1.0 + (tileMetal > 0.5 ? dot(tileBend.xy, vec2(-0.35, 0.45)) : 0.0))' : 'bodyC';
  for (let i = 0; i < 4; i++) g.drawImage(bare(id, lit, true, w1, h1, h, 0.13 + i * 0.219), ((i % 2) * h * 3) / 4, i > 1 ? h : 0);
  return c.toDataURL('image/webp', 0.86);
}

/** The flat faces the interface shows, `w` pixels wide each. */
async function flat(id: string, w = 92) {
  await Promise.all([loadTileFonts(), loadCarved(30_000), loadGround(id)]);
  return withTileSet(id, () => {
    const kinds = [4, 6, 9, 13, 18, 22, 25, 27, 31, 32, 34];
    const h = (w * 4) / 3,
      gap = 8;
    const c = document.createElement('canvas');
    c.width = kinds.length * (w + gap) + gap;
    c.height = h + gap * 2;
    const g = c.getContext('2d')!;
    g.fillStyle = '#10201a';
    g.fillRect(0, 0, c.width, c.height);
    g.imageSmoothingQuality = 'high';
    kinds.forEach((k, i) => {
      g.save();
      g.beginPath();
      g.roundRect(gap + i * (w + gap), gap, w, h, w / 8);
      g.clip();
      g.drawImage(drawFace(k, true, false, UI_FACE_SCALE), gap + i * (w + gap), gap, w, h);
      g.restore();
    });
    return url(c);
  });
}

async function portrait(id: string) {
  await Promise.all([loadTileFonts(), loadCarved(30_000), loadBack(id, 30_000)]);
  return tileSetPreview(id, 960, 528);
}
Object.assign(window, { dump, dumpCarved, bareTile, closeup, portrait, sheet: (id: string) => sheet(id), backs: (id: string) => backs(id), ground: (id: string) => ground(id), flat: (id: string) => flat(id), grounds: Object.keys(CARVED_LOOKS).filter((id) => !groundReady(id)), ready: true });
