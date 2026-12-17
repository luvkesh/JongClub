// Atelier pictures of the tables: the real table in miniature (felt with its motif and gold
// thread, the rim in its finish with brass inlay and corner caps, and the apron) set
// for a game with your own tiles, in the jeweller's window the tile sets and racks use.

import * as THREE from 'three';
import { tableStyle } from '../cosmetics/catalog';
import { currentTileSet, mix } from './tileFaces';
import { feltMotif, feltWeave } from './feltPattern';
import { finishRim, paintFelt } from './tableLook';
import { buildTableModel } from './tableModel';
import { jewelStudio, jewelTiles } from './tilePicture';

const W = 480,
  H = 264;
const TW = 0.3,
  TH = 0.4,
  TD = 0.22;
const cache = new Map<string, string>();

/** A data URL picture of table `id` laid for a game. Cached per table and tile set. */
export function tablePreview(id: string, w = W, h = H): string {
  const key = `${id}:${currentTileSet().id}:${w}x${h}`;
  const hit = cache.get(key);
  if (hit) return hit;
  let url = '';
  try {
    url = render(id, w, h);
  } catch {
    url = '';
  }
  if (url) cache.set(key, url);
  return url;
}

function render(id: string, w: number, h: number) {
  const t = tableStyle(id);
  const studio = jewelStudio(w, h, mix(t.felt, '#0b0d0c', 0.3), { floor: 0.7, shine: 0.25, fog: [2.2, 3.4] });
  const disposables: { dispose(): void }[] = [];
  const own = <T extends { dispose(): void }>(x: T) => (disposables.push(x), x);
  const table = new THREE.Group();

  const rim = own(new THREE.MeshPhysicalMaterial({ color: '#3b2416' }));
  const trim = own(new THREE.MeshStandardMaterial({ color: '#c9a46a', metalness: 1, roughness: 0.2 }));
  finishRim(rim, trim, t);
  if (rim.map) own(rim.map);
  const brass = own(new THREE.MeshStandardMaterial({ color: '#d4b06a', metalness: 1, roughness: 0.18, envMapIntensity: 1.45 }));
  const add = (geo: THREE.BufferGeometry, mat: THREE.Material, x = 0, y = 0, z = 0, ry = 0) => {
    const m = new THREE.Mesh(own(geo), mat);
    m.position.set(x, y, z);
    m.rotation.y = ry;
    m.castShadow = m.receiveShadow = true;
    table.add(m);
    return m;
  };
  // The very table in play (tableModel.ts), in this style's finishes.
  for (const m of [rim, trim, brass]) m.vertexColors = true;
  const model = buildTableModel(rim, trim, brass);
  table.add(model);

  // The felt, painted exactly as at the table, with its velvet nap.
  const feltMap = own(new THREE.CanvasTexture(paintFelt(t.felt, feltMotif(t.id), 1024)));
  feltMap.colorSpace = THREE.SRGBColorSpace;
  feltMap.anisotropy = 8;
  const weave = feltWeave(8); // shared with the table: never disposed here
  const felt = own(new THREE.MeshPhysicalMaterial({ map: feltMap, roughness: 0.92, sheen: 0.6, sheenRoughness: 0.75, sheenColor: new THREE.Color(mix(t.felt, '#fff2dc', 0.35)), bumpMap: weave, bumpScale: 0.6, envMapIntensity: 0.4 }));
  add(new THREE.BoxGeometry(8.8, 0.04, 8.8), felt);

  // Laid for a game: four walls of face-down stacks and a few discards face up in the middle.
  const tiles = jewelTiles();
  const lie = (g: THREE.Group, up: boolean, x: number, y: number, z: number, ry: number) => {
    g.rotation.set(up ? -Math.PI / 2 : Math.PI / 2, 0, ry);
    g.position.set(x, y, z);
    table.add(g);
  };
  for (let side = 0; side < 4; side++) {
    const a = (side * Math.PI) / 2;
    for (let i = 0; i < 9; i++) {
      const along = (i - 4) * (TW + 0.006);
      for (let layer = 0; layer < 2; layer++) {
        const x = Math.cos(a) * along + Math.sin(a) * 2.35,
          z = -Math.sin(a) * along + Math.cos(a) * 2.35;
        const g = tiles.tile(null);
        lie(g, false, x, 0.02 + TD / 2 + layer * TD, z, a);
      }
    }
  }
  [0, 13, 31, 22, 8, 27].forEach((k, i) => lie(tiles.tile(k), true, (i % 3 - 1) * (TW + 0.03) - 0.1, 0.02 + TD / 2, (Math.floor(i / 3) - 0.5) * (TH + 0.04) + 0.15, 0.08 * (i % 2 ? 1 : -1)));

  // In miniature, standing on the plinth.
  const s = 0.104;
  table.scale.setScalar(s);
  // Standing on its four feet on the plinth.
  table.position.y = 1.6 * s;
  table.rotation.y = 0.62;
  table.traverse((o) => (o.castShadow = o.receiveShadow = true));
  studio.show(table);
  const cam = new THREE.PerspectiveCamera(28, w / h, 0.05, 30);
  cam.position.set(0, 0.6, 1.78);
  cam.lookAt(0, 0.04, 0);
  const url = studio.shoot(cam);
  tiles.dispose();
  for (const d of disposables) d.dispose();
  return url;
}
