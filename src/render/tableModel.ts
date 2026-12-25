// The mahjong table itself, modelled in Blender (scripts/blender/table_model.py): a waisted table
// with a coved, brass-strung top frame, corner mounts, cusped aprons with a chip drawer on every
// side, and four legs on brass-shod hoof feet. tableMesh.gen.ts carries the mesh with ambient
// occlusion baked per vertex, so the mouldings keep their depth under any room's light.
//
// Shared by the table in play (table3d.ts) and its Atelier picture (tablePreview.ts).

import * as THREE from 'three';
import { TABLE_MESH, TABLE_MESH_SCALE, type PackedPart } from './tableMesh.gen';

export type TablePartName = 'wood' | 'trim' | 'brass';

/** How dark the deepest crevice gets (1 would leave it black under every light). */
const AO_FLOOR = 0.3;

function bytes(b64: string) {
  const s = atob(b64);
  const out = new Uint8Array(s.length);
  for (let i = 0; i < s.length; i++) out[i] = s.charCodeAt(i);
  return out.buffer;
}

function unpack(part: PackedPart) {
  const p = new Int16Array(bytes(part.p));
  const nm = new Int8Array(bytes(part.nm));
  const t = new Int16Array(bytes(part.t));
  const a = new Uint8Array(bytes(part.a));
  const pos = new Float32Array(p.length);
  for (let i = 0; i < p.length; i++) pos[i] = p[i] / TABLE_MESH_SCALE.pos;
  const uv = new Float32Array(t.length);
  for (let i = 0; i < t.length; i++) uv[i] = t[i] / TABLE_MESH_SCALE.uv;
  const col = new Float32Array(part.n * 3);
  for (let i = 0; i < part.n; i++) col[i * 3] = col[i * 3 + 1] = col[i * 3 + 2] = AO_FLOOR + (1 - AO_FLOOR) * (a[i] / 255);
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.BufferAttribute(pos, 3));
  g.setAttribute('normal', new THREE.BufferAttribute(nm, 3, true));
  g.setAttribute('uv', new THREE.BufferAttribute(uv, 2));
  g.setAttribute('color', new THREE.BufferAttribute(col, 3));
  g.setIndex(new THREE.BufferAttribute(new Uint16Array(bytes(part.i)), 1));
  g.computeBoundingSphere();
  return g;
}

let cache: Record<TablePartName, THREE.BufferGeometry> | undefined;

/** The table's three geometries (shared: never dispose them). */
export function tableGeometry() {
  return (cache ??= { wood: unpack(TABLE_MESH.wood), trim: unpack(TABLE_MESH.trim), brass: unpack(TABLE_MESH.brass) });
}

/**
 * The table's own copy of a shared material (the racks and lamps use the originals without baked
 * shade). Call `sync` after the original's finish changes.
 */
export function shadedCopy<M extends THREE.Material>(source: M) {
  const m = source.clone() as M;
  m.vertexColors = true;
  const sync = () => {
    // A copy brings the finish but not the shader that goes with it (a timber scan, surfaces.ts): take that off too.
    if (m.customProgramCacheKey() !== source.customProgramCacheKey()) m.dispose();
    m.onBeforeCompile = source.onBeforeCompile;
    m.customProgramCacheKey = source.customProgramCacheKey;
    m.copy(source);
    m.vertexColors = true;
    m.needsUpdate = true;
  };
  return { material: m, sync };
}

/** The table as a group of three meshes in the given finishes (materials must have vertexColors on). */
export function buildTableModel(wood: THREE.Material, trim: THREE.Material, brass: THREE.Material) {
  const g = tableGeometry();
  const group = new THREE.Group();
  const w = new THREE.Mesh(g.wood, wood);
  w.castShadow = w.receiveShadow = true;
  const t = new THREE.Mesh(g.trim, trim);
  const b = new THREE.Mesh(g.brass, brass);
  b.castShadow = true;
  group.add(w, t, b);
  return group;
}
