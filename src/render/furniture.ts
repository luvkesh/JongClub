// A lit room's own chair and side table (scripts/blender/lit_set.py). They stand under the table's lamp and come and
// go with the players, so the game lights them; what comes with them is their real materials and, at every corner,
// how open it is to the light. Every copy of a piece is drawn together, one draw for each material.

import * as THREE from 'three';
import type { Scan } from './scans';

export interface PieceGroup {
  slot: string;
  n: number;
  tris: number;
  uv: number;
  pos: number;
  nrm: number;
  tex: number;
  light?: number;
  ink: number;
  index: number;
}

export interface PieceFile {
  scale: number;
  groups: PieceGroup[];
  data: string;
}

/** How each scan is worn on furniture: finer than on a wall, and hide dyed more evenly than an old sofa. */
const WEAR: Record<string, { fine: number; keep: number; relief: number }> = {
  walnut: { fine: 1.3, keep: 1, relief: 0.5 },
  leather: { fine: 2.4, keep: 0.42, relief: 0.7 },
};

const linear = (v: number) => (v <= 0.04045 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4);
const LINEAR = new Float32Array(256).map((_, i) => linear(i / 255));

function geometry(g: PieceGroup, buf: ArrayBuffer, scale: number, fine: number) {
  const at = new Int16Array(buf, g.pos, g.n * 4);
  const oct = new Int16Array(buf, g.nrm, g.n * 2);
  const tex = new Int16Array(buf, g.tex, g.n * 2);
  const ink = new Uint8Array(buf, g.ink, g.n * 4);
  const open = new Uint8Array(buf, g.light!, g.n * 4);
  const pos = new Float32Array(g.n * 3), nrm = new Float32Array(g.n * 3), uv = new Float32Array(g.n * 2), col = new Float32Array(g.n * 3), fin = new Float32Array(g.n * 2);
  for (let i = 0; i < g.n; i++) {
    for (let k = 0; k < 3; k++) {
      pos[i * 3 + k] = at[i * 4 + k] / scale;
      col[i * 3 + k] = LINEAR[ink[i * 4 + k]] * LINEAR[open[i * 4]];
    }
    const metal = at[i * 4 + 3] >= 4000 ? 1 : 0;
    fin[i * 2] = (at[i * 4 + 3] - metal * 4000) / 1000;
    fin[i * 2 + 1] = metal;
    let x = oct[i * 2] / 32767, z = oct[i * 2 + 1] / 32767;
    const y = 1 - Math.abs(x) - Math.abs(z), under = Math.max(-y, 0);
    x += x >= 0 ? -under : under;
    z += z >= 0 ? -under : under;
    const l = Math.hypot(x, y, z) || 1;
    nrm.set([x / l, y / l, z / l], i * 3);
    // Pictures run downward, places in them upward.
    uv[i * 2] = (tex[i * 2] / g.uv) * fine;
    uv[i * 2 + 1] = 1 - (tex[i * 2 + 1] / g.uv) * fine;
  }
  const geo = new THREE.BufferGeometry();
  geo.setAttribute('position', new THREE.BufferAttribute(pos, 3));
  geo.setAttribute('normal', new THREE.BufferAttribute(nrm, 3));
  geo.setAttribute('uv', new THREE.BufferAttribute(uv, 2));
  geo.setAttribute('color', new THREE.BufferAttribute(col, 3));
  geo.setAttribute('fin', new THREE.BufferAttribute(fin, 2));
  geo.setIndex(new THREE.BufferAttribute(new Uint16Array(buf.slice(g.index, g.index + g.tris * 6)), 1));
  return geo;
}

function material(slot: string, scan: Scan | undefined) {
  const w = WEAR[slot] ?? { fine: 1, keep: 1, relief: 0.5 };
  const m = new THREE.MeshStandardMaterial({ vertexColors: true, map: scan?.color ?? null, normalMap: scan?.lean ?? null });
  // The scan's second number leans up the picture, and the picture runs down.
  m.normalScale.set(w.relief, -w.relief);
  m.onBeforeCompile = (shader) => {
    shader.vertexShader = shader.vertexShader.replace('#include <common>', '#include <common>\nattribute vec2 fin;\nvarying vec2 vFin;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvFin = fin;');
    const f = shader.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec2 vFin;').replace('#include <metalnessmap_fragment>', 'float metalnessFactor = vFin.y;');
    if (!scan) {
      shader.fragmentShader = f.replace('#include <roughnessmap_fragment>', 'float roughnessFactor = vFin.x;');
      return;
    }
    shader.uniforms.uMean = { value: new THREE.Color(scan.mean) };
    shader.fragmentShader = f
      .replace('void main() {', `uniform vec3 uMean;\nvoid main() {`)
      .replace('#include <map_fragment>', `vec4 scan = texture2D(map, vMapUv);\ndiffuseColor.rgb *= mix(uMean, scan.rgb, ${w.keep.toFixed(2)});`)
      .replace('#include <roughnessmap_fragment>', 'float roughnessFactor = clamp(vFin.x * scan.a, 0.05, 1.0);')
      .replace('#include <normal_fragment_maps>', THREE.ShaderChunk.normal_fragment_maps.replace('vec3 mapN = texture2D( normalMap, vNormalMapUv ).xyz * 2.0 - 1.0;', 'vec3 mapN = vec3( texture2D( normalMap, vNormalMapUv ).rg * 2.0 - 1.0, 1.0 );'));
  };
  m.customProgramCacheKey = () => `piece-${scan ? slot : 'plain'}`;
  return m;
}

/** One piece of furniture, standing in as many places as `place` gives it. */
export class Piece {
  readonly group = new THREE.Group();

  constructor(file: PieceFile, scans: Map<string, Scan>, bytes: (b64: string) => ArrayBuffer, max = 4) {
    const buf = bytes(file.data);
    for (const g of file.groups) {
      const mesh = new THREE.InstancedMesh(geometry(g, buf, file.scale, WEAR[g.slot]?.fine ?? 1), material(g.slot, scans.get(g.slot)), max);
      mesh.count = 0;
      mesh.frustumCulled = false;
      mesh.castShadow = g.slot !== 'plain';
      mesh.receiveShadow = true;
      this.group.add(mesh);
    }
  }

  place(at: THREE.Matrix4[]) {
    for (const o of this.group.children) {
      const m = o as THREE.InstancedMesh;
      m.count = at.length;
      at.forEach((p, i) => m.setMatrixAt(i, p));
      m.instanceMatrix.needsUpdate = true;
    }
  }

  dispose() {
    this.group.removeFromParent();
    for (const o of this.group.children) {
      const m = o as THREE.InstancedMesh;
      m.geometry.dispose();
      (m.material as THREE.Material).dispose();
      m.dispose();
    }
  }
}
