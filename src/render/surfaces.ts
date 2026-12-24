// The floor and the rug of a lit room, composed in the shader. Together they fill half of the view in play,
// more than any one picture could cover sharply, so neither is one: every plank of the floor is cut from the
// walnut scan with its own grain, tone and polish, and the rug is a plan of its knots, one colour each, that
// stays a crisp weave however close the camera comes. Both take the room's light (litRoom.ts) under the
// table's own lamp.

import * as THREE from 'three';
import type { LitRoom } from './litRoom';
import type { Scan } from './scans';

type Shader = Parameters<THREE.Material['onBeforeCompile']>[0];

/** World place of a pixel, and reflections that follow the room's real walls instead of lying at infinity. */
function shared(shader: Shader, room: LitRoom) {
  Object.assign(shader.uniforms, {
    uFloorLight: { value: room.floor.light },
    uFloorFire: { value: room.floor.fire },
    uFireColor: { value: room.floor.fireColor },
    uFire: room.fire,
    uFloor: { value: new THREE.Vector3(0.5 / room.floor.half, room.floor.top, room.floor.fireTop) },
    uShell: room.shell,
    uEye: room.eye,
  });
  shader.vertexShader = shader.vertexShader
    .replace('#include <common>', '#include <common>\nvarying vec3 vAt;')
    .replace('#include <project_vertex>', '#include <project_vertex>\nvAt = (modelMatrix * vec4(transformed, 1.0)).xyz;');
  shader.fragmentShader = shader.fragmentShader
    .replace(
      '#include <common>',
      /* glsl */ `#include <common>
varying vec3 vAt;
uniform sampler2D uFloorLight;
uniform sampler2D uFloorFire;
uniform vec3 uFireColor;
uniform float uFire;
uniform vec3 uFloor;
uniform vec3 uShell;
uniform vec3 uEye;
float hash1(vec2 p) { vec3 q = fract(vec3(p.xyx) * 0.1031); q += dot(q, q.yzx + 33.33); return fract((q.x + q.y) * q.z); }
vec2 hash2(vec2 p) { vec3 q = fract(vec3(p.xyx) * vec3(0.1031, 0.1030, 0.0973)); q += dot(q, q.yzx + 33.33); return fract((q.xx + q.yz) * q.zy); }`,
    )
    .replace('#include <envmap_physical_pars_fragment>', THREE.ShaderChunk.envmap_physical_pars_fragment.replace(
      'vec4 envMapColor = textureCubeUV( envMap, envMapRotation * reflectVec, roughness );',
      /* glsl */ `float a = max(dot(reflectVec.xz, reflectVec.xz), 1e-5), b = dot(vAt.xz, reflectVec.xz);
			float side = (-b + sqrt(max(b * b - a * (dot(vAt.xz, vAt.xz) - uShell.x * uShell.x), 0.0))) / a;
			float ends = (uShell.z - vAt.y) / max(reflectVec.y, 1e-3);
			reflectVec = normalize(vAt + reflectVec * max(min(side, ends), 0.0) - uEye);
			vec4 envMapColor = textureCubeUV( envMap, reflectVec, roughness );`,
    ))
    // The light of the room's lamps, which stands still, and of its fire, which does not.
    .replace(
      '#include <lights_fragment_maps>',
      /* glsl */ `vec2 spot = vec2(0.5) + vAt.xz * uFloor.x;
irradiance += (texture2D(uFloorLight, spot).rgb * uFloor.y + uFireColor * (texture2D(uFloorFire, spot).r * uFloor.z * uFire)) * PI;`,
    );
}

/** A chevron floor in polished walnut. */
export function parquet(m: THREE.MeshStandardMaterial, walnut: Scan, room: LitRoom) {
  m.onBeforeCompile = (shader) => {
    shared(shader, room);
    Object.assign(shader.uniforms, { uWood: { value: walnut.color }, uLean: { value: walnut.lean } });
    shader.fragmentShader = shader.fragmentShader
      .replace('void main() {', 'uniform sampler2D uWood;\nuniform sampler2D uLean;\nfloat plankRough;\nvec3 plankN;\nvoid main() {')
      .replace(
        '#include <map_fragment>',
        /* glsl */ `{
  const float WIDE = 2.0, DEEP = 0.42;
  vec2 p = vAt.xz, px = dFdx(p), py = dFdy(p);
  float lane = floor(p.x / WIDE);
  float s = mod(lane, 2.0) < 0.5 ? 1.0 : -1.0;
  vec2 A = vec2(1.0, -s) * 0.70710678, C = vec2(s, 1.0) * 0.70710678;
  float along = dot(p, A), across = dot(p, C);
  float board = floor(across / DEEP);
  vec2 id = vec2(lane * 7.0 + 3.0, board);
  float h = hash1(id);
  vec2 off = hash2(id + 17.0) * 9.0;
  // The scan's grain runs across the picture.
  vec2 uv = vec2(along, across) / ${walnut.units.toFixed(2)};
  vec2 gx = vec2(dot(px, A), dot(px, C)) / ${walnut.units.toFixed(2)}, gy = vec2(dot(py, A), dot(py, C)) / ${walnut.units.toFixed(2)};
  float flip = hash1(id + 5.0) < 0.5 ? -1.0 : 1.0;
  uv *= flip; gx *= flip; gy *= flip;
  vec4 wood = textureGrad(uWood, uv + off, gx, gy);
  vec2 lean = (textureGrad(uLean, uv + off, gx, gy).rg * 2.0 - 1.0) * flip;
  // Distance to the board's edges: its long sides, and the lane's seam at its ends.
  float fa = across - board * DEEP;
  float e1 = min(fa, DEEP - fa), e2 = min(p.x - lane * WIDE, (lane + 1.0) * WIDE - p.x);
  float w = length(vec2(length(px), length(py))) * 0.75;
  float e = min(e1, e2);
  float seam = (1.0 - smoothstep(0.004, 0.004 + max(w, 0.006), e)) * min(1.0, 0.012 / max(w, 0.012) + 0.25);
  float ease = (1.0 - smoothstep(0.0, 0.03, e)) * (1.0 - smoothstep(0.01, 0.05, w));
  vec3 out2 = e1 < e2 ? vec3(C.x, 0.0, C.y) * (fa < DEEP * 0.5 ? -1.0 : 1.0) : vec3(p.x - lane * WIDE < WIDE * 0.5 ? -1.0 : 1.0, 0.0, 0.0);
  float tone = 0.72 + 0.56 * h;
  vec3 tint = mix(vec3(1.06, 0.98, 0.9), vec3(0.94, 1.0, 1.05), hash1(id + 9.0));
  diffuseColor.rgb *= wood.rgb * tone * tint * (1.0 - 0.8 * seam);
  plankRough = clamp(wood.a * (0.85 + 0.35 * hash1(id + 13.0)) + 0.35 * seam, 0.05, 1.0);
  vec2 tip = (hash2(id + 29.0) - 0.5) * 0.012;
  plankN = normalize(vec3(tip.x, 1.0, tip.y) + out2 * ease * 0.35 + (vec3(A.x, 0.0, A.y) * lean.x + vec3(C.x, 0.0, C.y) * lean.y) * 0.5);
}`,
      )
      .replace('#include <roughnessmap_fragment>', 'float roughnessFactor = plankRough * roughness;')
      .replace('#include <normal_fragment_maps>', 'normal = normalize((viewMatrix * vec4(plankN, 0.0)).xyz);');
  };
  m.customProgramCacheKey = () => 'parquet';
  m.needsUpdate = true;
}

/** Wool and silk: `plan` holds one colour for every knot of the rug, `half` its half width in the world. */
export function knotted(m: THREE.MeshStandardMaterial, plan: THREE.Texture, room: LitRoom, half: number) {
  const n = (plan.image as { width: number }).width;
  m.onBeforeCompile = (shader) => {
    shared(shader, room);
    Object.assign(shader.uniforms, { uPlan: { value: plan } });
    shader.fragmentShader = shader.fragmentShader
      .replace('void main() {', 'uniform sampler2D uPlan;\nvec3 pileN;\nvoid main() {')
      .replace(
        '#include <map_fragment>',
        /* glsl */ `{
  vec2 k = (vAt.xz * ${(0.5 / half).toFixed(6)} + 0.5) * ${n.toFixed(1)};
  vec2 kx = dFdx(k), ky = dFdy(k), w = max(abs(kx) + abs(ky), vec2(1e-4));
  // Flat colour inside a knot, blended only over the width of a pixel at its edge.
  vec2 seam = floor(k + 0.5);
  vec2 at = seam + clamp((k - seam) / w, -0.5, 0.5);
  vec3 wool = textureGrad(uPlan, at / ${n.toFixed(1)}, kx / ${n.toFixed(1)}, ky / ${n.toFixed(1)}).rgb;
  float near = 1.0 - smoothstep(0.35, 0.9, max(w.x, w.y));
  vec2 f = fract(k) - 0.5, id = floor(k);
  // The pile leans one way, so each tuft has a lit head and a shaded root.
  float tuft = 1.0 - smoothstep(0.1, 0.62, length(f * vec2(1.0, 0.86) - vec2(0.0, -0.1)));
  wool *= mix(1.0, (0.62 + 0.62 * tuft) * (0.9 + 0.2 * hash1(id)), near);
  // Older and newer dye lots, and the way feet have brushed it.
  float band = hash1(vec2(floor(k.y / 23.0), 3.0)) * 0.6 + hash1(vec2(floor(k.y / 61.0), 8.0)) * 0.4;
  wool *= 0.94 + 0.12 * band;
  diffuseColor.rgb *= wool;
  pileN = normalize(vec3(f.x * 0.9, 1.0, (f.y + 0.1) * 0.9 + 0.12) * vec3(near, 1.0, near));
}`,
      )
      .replace('#include <normal_fragment_maps>', 'normal = normalize((viewMatrix * vec4(pileN, 0.0)).xyz);');
  };
  m.customProgramCacheKey = () => `knotted-${n}-${half}`;
  m.needsUpdate = true;
}

/** Back to a plain material. */
export function plain(m: THREE.MeshStandardMaterial) {
  m.onBeforeCompile = () => {};
  m.customProgramCacheKey = () => '';
  m.needsUpdate = true;
}

/**
 * Dresses a piece of furniture in a scan: its colour stained so that the average comes out as `color`, its own
 * roughness (averaging `rough`) and its relief. `grain` is how many world units the picture covers, along the grain
 * and across it, for pieces whose u runs along the grain at `perU` units and v across it at `perV`.
 */
export function wearScan(m: THREE.MeshStandardMaterial, s: Scan, o: { color: string; rough: number; units: number; perU: number; perV: number; relief?: number }) {
  const laid = (t: THREE.Texture) => {
    // A clone shares the picture on the graphics card and has its own placement. The scan's grain runs across it.
    const c = t.clone();
    c.repeat.set(o.perU / o.units, o.perV / o.units);
    return c;
  };
  m.map = laid(s.color);
  m.normalMap = laid(s.lean);
  m.normalScale.setScalar(o.relief ?? 0.5);
  const mean = new THREE.Color(s.mean);
  m.color.set(o.color);
  m.color.setRGB(m.color.r / mean.r, m.color.g / mean.g, m.color.b / mean.b, THREE.LinearSRGBColorSpace);
  m.roughness = o.rough / s.rough;
  m.onBeforeCompile = (shader) => {
    shader.fragmentShader = shader.fragmentShader
      .replace('#include <roughnessmap_fragment>', 'float roughnessFactor = min(1.0, roughness * sampledDiffuseColor.a);')
      .replace(
        '#include <normal_fragment_maps>',
        // Only the lean is kept, so the third number is made here.
        THREE.ShaderChunk.normal_fragment_maps.replace('vec3 mapN = texture2D( normalMap, vNormalMapUv ).xyz * 2.0 - 1.0;', 'vec3 mapN = vec3( texture2D( normalMap, vNormalMapUv ).rg * 2.0 - 1.0, 1.0 );'),
      );
  };
  m.customProgramCacheKey = () => 'scan';
  m.needsUpdate = true;
}

/** Whether a material wears a scan now. */
export const wearsScan = (m: THREE.Material) => m.customProgramCacheKey() === 'scan';
