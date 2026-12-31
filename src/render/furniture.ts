// A lit room's own chair, side table and lamp (scripts/blender/lit_set.py). They stand under the table's lamp and come
// and go with the players, so the game lights them; what comes with them is their real materials and, at every corner,
// how open it is to the light. Every copy of a piece is drawn together, one draw for each material.

import * as THREE from 'three';
import { bytes, octets, shorts, triangles } from './packed';
import { LEAF, type Scan } from './scans';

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
  /** Lacquered or gilt all over: what has no grain of its own throws a shadow too. */
  solid?: boolean;
  /** Where its teapot pours from, in its side table's own frame: a room that brings its own tea service says so. */
  spout?: [x: number, y: number, z: number];
  /** How far over the place where lamps hang this one's light stands: a lantern hangs higher in a high hall. */
  high?: number;
}

/** How each scan is worn on furniture: finer than on a wall, and hide dyed more evenly than an old sofa. Cloth that calls itself metal is undyed linen, as in litRoom.ts. */
const WEAR: Record<string, { fine: number; keep: number; relief: number }> = {
  walnut: { fine: 1.3, keep: 1, relief: 0.5 },
  leather: { fine: 2.4, keep: 0.42, relief: 0.7 },
  cloth: { fine: 2.4, keep: 0.5, relief: 0.4 },
  gypsum: { fine: 1, keep: 1, relief: 1 },
};

const linear = (v: number) => (v <= 0.04045 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4);
const LINEAR = new Float32Array(256).map((_, i) => linear(i / 255));

function geometry(g: PieceGroup, buf: Uint8Array, scale: number, fine: number) {
  const at = shorts(buf, g.pos, g.n, 4);
  const oct = shorts(buf, g.nrm, g.n, 2, 16);
  const tex = shorts(buf, g.tex, g.n, 2);
  const ink = octets(buf, g.ink, g.n, 4);
  // What glows has no light on it, and shines as many times over as its ink says.
  const open = g.light === undefined ? null : octets(buf, g.light, g.n, 4);
  const pos = new Float32Array(g.n * 3), nrm = new Float32Array(g.n * 3), uv = new Float32Array(g.n * 2), col = new Float32Array(g.n * 3), fin = new Float32Array(g.n * 2);
  for (let i = 0; i < g.n; i++) {
    for (let k = 0; k < 3; k++) {
      pos[i * 3 + k] = at[i * 4 + k] / scale;
      col[i * 3 + k] = LINEAR[ink[i * 4 + k]] * (open ? LINEAR[open[i * 4]] : (ink[i * 4 + 3] / 255) * 8);
    }
    const metal = at[i * 4 + 3] >= 4000 ? 1 : 0;
    fin[i * 2] = (at[i * 4 + 3] - metal * 4000) / 1000;
    // Clear glass says there how much colour of its own it has.
    fin[i * 2 + 1] = g.slot === 'glass' ? (ink[i * 4 + 3] / 255) * 8 : metal;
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
  geo.setIndex(new THREE.BufferAttribute(triangles(buf, g.index, g.tris, g.n), 1));
  return geo;
}

/** Painted or inlaid work: the room's drawings over whatever they lie on, gold leaf shining as it does on its walls. */
function drawn(slot: string, picture: THREE.Texture | null) {
  const laid = slot === 'paint';
  const m = new THREE.MeshStandardMaterial({ vertexColors: true, map: picture });
  if (laid) Object.assign(m, { transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -1, polygonOffsetUnits: -2 });
  m.onBeforeCompile = (shader) => {
    shader.vertexShader = shader.vertexShader.replace('#include <common>', '#include <common>\nattribute vec2 fin;\nvarying vec2 vFin;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvFin = fin;');
    shader.uniforms.uGold = { value: new THREE.Color(LEAF) };
    shader.fragmentShader = shader.fragmentShader
      .replace('#include <common>', '#include <common>\nvarying vec2 vFin;\nuniform vec3 uGold;')
      .replace(
        '#include <map_fragment>',
        laid
          ? 'vec4 s = texture2D(map, vMapUv);\nif (s.a < 0.01) discard;\ndiffuseColor *= s;\nfloat gold = 1.0 - smoothstep(0.05, 0.17, distance(sqrt(s.rgb), sqrt(uGold)));'
          : 'diffuseColor.rgb *= texture2D(map, vMapUv).rgb;\nfloat gold = 0.0;',
      )
      .replace('#include <roughnessmap_fragment>', 'float roughnessFactor = mix(vFin.x, 0.34, gold);')
      .replace('#include <metalnessmap_fragment>', 'float metalnessFactor = max(vFin.y, gold);');
  };
  m.customProgramCacheKey = () => `piece-${slot}`;
  return m;
}

/** Clear glass, as in litRoom.ts: its own faint colour, deeper toward its edges, and what it mirrors. */
function clear() {
  const m = new THREE.MeshStandardMaterial({ vertexColors: true, transparent: true, depthWrite: false });
  m.onBeforeCompile = (shader) => {
    shader.vertexShader = shader.vertexShader.replace('#include <common>', '#include <common>\nattribute vec2 fin;\nvarying vec2 vFin;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvFin = fin;');
    shader.fragmentShader = shader.fragmentShader
      .replace('#include <common>', '#include <common>\nvarying vec2 vFin;')
      .replace('#include <roughnessmap_fragment>', 'float roughnessFactor = vFin.x;')
      .replace('#include <metalnessmap_fragment>', 'float metalnessFactor = 0.0;')
      .replace(
        '#include <opaque_fragment>',
        /* glsl */ `float rim = 1.0 - clamp(dot(normal, normalize(vViewPosition)), 0.0, 1.0);
float body = min(vFin.y * (0.4 + 2.4 * rim * rim), 0.9);
float whole = clamp(body + max(totalSpecular.r, max(totalSpecular.g, totalSpecular.b)), 0.0, 1.0);
gl_FragColor = vec4((totalDiffuse * body + totalSpecular) / max(whole, 1e-3), whole);`,
      );
  };
  m.customProgramCacheKey = () => 'piece-glass';
  return m;
}

function material(slot: string, scan: Scan | undefined, picture: THREE.Texture | null) {
  if (slot === 'glow') return new THREE.MeshBasicMaterial({ vertexColors: true, fog: false });
  if (slot === 'glass') return clear();
  if (slot === 'art' || slot === 'paint') return drawn(slot, picture);
  const w = WEAR[slot] ?? { fine: 1, keep: 1, relief: 0.5 };
  const m = new THREE.MeshStandardMaterial({ vertexColors: true, map: scan?.color ?? null, normalMap: scan?.lean ?? null });
  // The scan's second number leans up the picture, and the picture runs down.
  m.normalScale.set(w.relief, -w.relief);
  m.onBeforeCompile = (shader) => {
    shader.vertexShader = shader.vertexShader.replace('#include <common>', '#include <common>\nattribute vec2 fin;\nvarying vec2 vFin;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvFin = fin;');
    const f = shader.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec2 vFin;').replace('#include <metalnessmap_fragment>', slot === 'cloth' ? 'float metalnessFactor = 0.0;' : 'float metalnessFactor = vFin.y;');
    if (!scan) {
      shader.fragmentShader = f.replace('#include <roughnessmap_fragment>', 'float roughnessFactor = vFin.x;');
      return;
    }
    shader.uniforms.uMean = { value: new THREE.Color(scan.mean) };
    shader.fragmentShader = f
      .replace('void main() {', `uniform vec3 uMean;\nvoid main() {`)
      .replace('#include <map_fragment>', `vec4 scan = texture2D(map, vMapUv);\ndiffuseColor.rgb *= ${slot === 'cloth' ? `mix(mix(uMean, scan.rgb, ${w.keep.toFixed(2)}), vec3(0.78 + 0.62 * scan.g), vFin.y)` : `mix(uMean, scan.rgb, ${w.keep.toFixed(2)})`};`)
      .replace('#include <roughnessmap_fragment>', 'float roughnessFactor = clamp(vFin.x * scan.a, 0.05, 1.0);')
      .replace('#include <normal_fragment_maps>', THREE.ShaderChunk.normal_fragment_maps.replace('vec3 mapN = texture2D( normalMap, vNormalMapUv ).xyz * 2.0 - 1.0;', 'vec3 mapN = vec3( texture2D( normalMap, vNormalMapUv ).rg * 2.0 - 1.0, 1.0 );'));
  };
  m.customProgramCacheKey = () => `piece-${scan ? slot : 'plain'}`;
  return m;
}

/** One piece of furniture, standing in as many places (at most `max`) as `place` gives it. `art` is the room's own drawings. */
export class Piece {
  readonly group = new THREE.Group();
  readonly spout: PieceFile['spout'];
  readonly high: PieceFile['high'];

  constructor(file: PieceFile, scans: Map<string, Scan>, art: THREE.Texture | null = null, max = 4) {
    const buf = bytes(file.data);
    this.spout = file.spout;
    this.high = file.high;
    for (const g of file.groups) {
      const mesh = new THREE.InstancedMesh(geometry(g, buf, file.scale, WEAR[g.slot]?.fine ?? 1), material(g.slot, scans.get(g.slot), art), max);
      mesh.count = 0;
      mesh.frustumCulled = false;
      mesh.castShadow = g.slot !== 'glow' && g.slot !== 'paint' && g.slot !== 'glass' && (g.slot !== 'plain' || !!file.solid);
      mesh.receiveShadow = g.slot !== 'glow' && g.slot !== 'glass';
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
