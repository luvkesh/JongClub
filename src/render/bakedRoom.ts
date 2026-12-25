// Rooms built in Blender and lit by Cycles (scripts/blender/room_build.py). Each is a real room
// shell (panelled walls, cabinets, porcelain, lamps, ceiling) whose lighting is baked into one
// texture, so it draws as a single unlit mesh: one draw call, no lights, and it looks path-traced
// on a phone. The files sit beside the page:
//
//   rooms/<id>.mesh.json   the shell (positions, atlas UVs, triangles), packed and base64 in JSON:
//                          some hosts serve a bare .bin only as a download, or not at all
//   rooms/<id>.webp        the baked atlas (and <id>-2k.webp for phones and tablets)
//   rooms/<id>-floor.webp  the light the room's lamps throw on the floor (a light map)
//   rooms/<id>.json        sizes, and the halos drawn over the lamps
//
// Where a room has no files, or they cannot be read (the single-file build), the painted room of
// interior.ts is used instead.

import * as THREE from 'three';
import { DRAWN } from './drawOrder';
import type { QualitySpec } from './quality';

/** Environments that have a baked room. The Private Club is built to the newer standard of litRoom.ts. */
export const BAKED_ROOMS = new Set<string>([
  'tokyo', 'kyoto', 'taipei', 'imperial', 'dubai', 'al-fahidi-majlis', 'new-york', 'shanghai', 'modern-luxury',
  'hk-teahouse', 'tokyo-janso',
]);

export interface BakedRoomMeta {
  id: string;
  vertices: number;
  triangles: number;
  atlas: number;
  /** Multiplies the floor light map back to scene light. */
  floorScale: number;
  /** Half the side of the square the floor light map covers. */
  floorHalf: number;
  glows: [x: number, y: number, z: number, size: number, color: string][];
}

export interface BakedRoom {
  meta: BakedRoomMeta;
  group: THREE.Group;
  floorLight: THREE.Texture;
  dispose(): void;
}

function url(file: string) {
  try {
    return new URL(`rooms/${file}`, document.baseURI).href;
  } catch {
    return `rooms/${file}`;
  }
}

function loadTexture(file: string): Promise<THREE.Texture> {
  return new Promise((resolve, reject) => new THREE.TextureLoader().load(url(file), resolve, undefined, () => reject(new Error(file))));
}

function bytes(b64: string): ArrayBuffer {
  const s = atob(b64);
  const out = new Uint8Array(s.length);
  for (let i = 0; i < s.length; i++) out[i] = s.charCodeAt(i);
  return out.buffer;
}

function unpack(buf: ArrayBuffer) {
  const head = new DataView(buf);
  if (head.getUint32(0, true) !== 0x4d52434a) throw new Error('not a room file'); // 'JCRM'
  const nv = head.getUint32(4, true);
  const ni = head.getUint32(8, true);
  let o = 12;
  const p = new Int16Array(buf, o, nv * 3);
  o += nv * 6;
  o += (4 - (o % 4)) % 4;
  const t = new Uint16Array(buf, o, nv * 2);
  o += nv * 4;
  const idx = new Uint32Array(buf, o, ni);
  const pos = new Float32Array(nv * 3);
  for (let i = 0; i < pos.length; i++) pos[i] = p[i] / 1000;
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.BufferAttribute(pos, 3));
  g.setAttribute('uv', new THREE.BufferAttribute(t, 2, true));
  g.setIndex(new THREE.BufferAttribute(idx, 1));
  g.computeBoundingSphere();
  return g;
}

/** Loads room `id`; rejects if any of its files is missing. */
export async function loadBakedRoom(id: string, q: QualitySpec, glowMap: THREE.Texture, anisotropy: number): Promise<BakedRoom> {
  // The full atlas is 4096 square (85 MB on the GPU with its mips): desktops only.
  const touch = typeof navigator !== 'undefined' && navigator.maxTouchPoints > 0;
  const big = q.tier === 'high' && !touch;
  const [metaRes, meshRes] = await Promise.all([fetch(url(`${id}.json`)), fetch(url(`${id}.mesh.json`))]);
  if (!metaRes.ok || !meshRes.ok) throw new Error(`room ${id} missing`);
  const [meta, mesh, atlas, floorLight] = await Promise.all([
    metaRes.json() as Promise<BakedRoomMeta>,
    meshRes.json() as Promise<{ data: string }>,
    loadTexture(big ? `${id}.webp` : `${id}-2k.webp`),
    loadTexture(`${id}-floor.webp`),
  ]);
  atlas.colorSpace = THREE.SRGBColorSpace;
  atlas.anisotropy = Math.min(8, anisotropy);
  floorLight.colorSpace = THREE.SRGBColorSpace;
  const geo = unpack(bytes(mesh.data));
  // Baked for the screen already, so it bypasses the tone mapper and the fog.
  const mat = new THREE.MeshBasicMaterial({ map: atlas, fog: false, toneMapped: false });
  const group = new THREE.Group();
  const shell = new THREE.Mesh(geo, mat);
  shell.renderOrder = DRAWN.walls;
  group.add(shell);
  // A soft halo over each lamp, the bloom a lens would give it.
  const glowMats: THREE.SpriteMaterial[] = [];
  for (const [x, y, z, size, color] of meta.glows) {
    const m = new THREE.SpriteMaterial({ map: glowMap, color, transparent: true, opacity: 0.42, depthWrite: false, blending: THREE.AdditiveBlending, fog: false, toneMapped: false });
    glowMats.push(m);
    const s = new THREE.Sprite(m);
    s.scale.set(size, size, 1);
    s.position.set(x, y, z);
    group.add(s);
  }
  return {
    meta,
    group,
    floorLight,
    dispose() {
      geo.dispose();
      mat.dispose();
      atlas.dispose();
      floorLight.dispose();
      for (const m of glowMats) m.dispose();
    },
  };
}
