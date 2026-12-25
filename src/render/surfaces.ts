// The floor and the rug of a lit room, composed in the shader. They fill much of the view in play, more than any one
// picture could cover sharply, so neither is one. Every plank of a wooden floor is cut from the walnut scan with its
// own grain, tone and polish, every slab of a palace's from the marble; a mosaic is laid to a plan of its tiles and the
// rug to a plan of its knots, one colour each, which stay crisp however close the camera comes. All take the room's
// light (litRoom.ts) under the table's own lamp.

import * as THREE from 'three';
import type { LitRoom } from './litRoom';
import { SCANS, type Scan } from './scans';

type Shader = Parameters<THREE.Material['onBeforeCompile']>[0];

/** World place of a pixel, and reflections that follow the room's real walls instead of lying at infinity. */
function shared(shader: Shader, room: LitRoom) {
  Object.assign(shader.uniforms, {
    uFloorLight: { value: room.floor.light },
    uFloorFire: { value: room.floor.fire },
    uFireColor: { value: room.floor.fireColor },
    uFire: room.fire,
    uLevel: room.level,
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
uniform float uLevel;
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
irradiance += (texture2D(uFloorLight, spot).rgb * uFloor.y + uFireColor * (texture2D(uFloorFire, spot).r * uFloor.z * uFire)) * (PI * uLevel);`,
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

/**
 * A palace floor of inlaid marble: white eight-pointed stars, crosses of a rosier stone between them, all in a thin
 * dark line, a flower of coloured stones in every second star, and a border that follows the room's eight walls.
 * `walls` is how far the long sides and the cut corners stand from the middle.
 */
export function inlaid(m: THREE.MeshStandardMaterial, stone: Scan, room: LitRoom, walls: [side: number, corner: number]) {
  m.onBeforeCompile = (shader) => {
    shared(shader, room);
    Object.assign(shader.uniforms, { uStone: { value: stone.color } });
    shader.fragmentShader = shader.fragmentShader
      .replace(
        'void main() {',
        /* glsl */ `uniform sampler2D uStone;
float slabRough;
vec3 slabN;
/** How much of a pixel lies within hw of a line, d away from it, for a pixel w wide. */
float ruled(float d, float hw, float w) { return clamp((hw - abs(d)) / w + 0.5, 0.0, 1.0) * min(1.0, 2.0 * hw / w + 0.02); }
float within(float d, float w) { return clamp(0.5 - d / w, 0.0, 1.0); }
void main() {`,
      )
      .replace(
        '#include <map_fragment>',
        /* glsl */ `{
  const float CELL = 3.0, A = CELL * 0.35355339;
  const float SIDE = ${walls[0].toFixed(3)}, CUT = ${walls[1].toFixed(3)};
  vec2 p = vAt.xz, px = dFdx(p), py = dFdy(p);
  float w = max(length(vec2(length(px), length(py))) * 0.8, 1e-4);
  // The star this place is in, or the cross between four of them.
  vec2 cell = floor(p / CELL + 0.5), q = abs(p - cell * CELL);
  float star = min(max(q.x, q.y), (q.x + q.y) * 0.70710678) - A;
  vec2 cross_ = floor(p / CELL);
  bool white = star < 0.0;
  vec2 id = white ? cell * 2.0 : cross_ * 2.0 + 1.0;
  // Its border along the walls: how far in from the nearest, and how far along.
  vec2 a = abs(p);
  float in1 = SIDE - max(a.x, a.y), in2 = CUT - (a.x + a.y) * 0.70710678, in_ = min(in1, in2);
  float along = in1 < in2 ? min(a.x, a.y) : (a.x - a.y) * 0.70710678;
  float rim = within(in_ - 2.5, w);
  if (in_ < 2.5) { white = in_ > 2.06 || in_ < 0.62; id = vec2(floor(along / 3.2), 91.0 + floor(in_ / 0.7) + (in1 < in2 ? (a.x > a.y ? sign(p.x) : 3.0 * sign(p.y)) : 5.0 * sign(p.x) + 7.0 * sign(p.y))); }
  // Each slab has its own cut of the stone, turned its own way.
  float h = hash1(id + 3.0), ang = floor(hash1(id + 11.0) * 4.0) * 1.5707963 + (hash1(id + 7.0) - 0.5) * 0.5;
  mat2 R = mat2(cos(ang), sin(ang), -sin(ang), cos(ang));
  vec2 uv = R * p / ${stone.units.toFixed(2)} + hash2(id + 17.0) * 7.0;
  vec4 slab = textureGrad(uStone, uv, R * px / ${stone.units.toFixed(2)}, R * py / ${stone.units.toFixed(2)});
  vec3 stoneC = slab.rgb * (0.93 + 0.14 * h);
  vec3 rose = vec3(0.70, 0.45, 0.35), ivory = vec3(1.04, 1.0, 0.94), dark = vec3(0.022, 0.032, 0.03), gold = vec3(0.55, 0.36, 0.12);
  vec3 tint = white ? ivory : rose;
  // The flower: eight petals of carnelian round a gold heart, in every second star; a small star of dark stone in the rest.
  float flower = 0.0, petal = 0.0;
  vec3 gem = vec3(0.0);
  if (in_ >= 2.5) {
    vec2 c = p - cell * CELL;
    float r = length(c), t = atan(c.y, c.x);
    if (mod(cell.x + cell.y, 2.0) < 0.5) {
      float f = abs(cos(4.0 * t));
      petal = within(r - 0.40 * (0.30 + 0.70 * pow(f, 0.7)), w) * (1.0 - within(r - 0.095, w));
      float leaf_ = within(abs(r - 0.46) - 0.075 * pow(abs(sin(4.0 * t)), 2.0), w) * step(0.3, abs(sin(4.0 * t)));
      gem = mix(vec3(0.42, 0.06, 0.045), vec3(0.05, 0.17, 0.10), leaf_ * (1.0 - petal));
      flower = max(max(petal, leaf_), within(r - 0.075, w));
      gem = mix(gem, gold, within(r - 0.075, w));
    } else {
      float d = min(max(abs(c.x), abs(c.y)), (abs(c.x) + abs(c.y)) * 0.70710678);
      flower = max(ruled(d - 0.30, 0.018, w), within(d - 0.12, w));
      gem = mix(dark * 1.5, vec3(0.05, 0.17, 0.10), within(d - 0.12, w));
    }
  } else if (in_ > 0.62 && in_ < 2.06) {
    // Lozenges of white in the rosy band, a green one in each.
    float u = (fract(along / 1.44) - 0.5) * 1.44, v = in_ - 1.34, d = abs(u) * 0.86 + abs(v);
    tint = mix(tint, ivory, within(d - 0.56, w));
    flower = max(within(d - 0.2, w), ruled(d - 0.56, 0.016, w));
    gem = mix(dark, vec3(0.05, 0.17, 0.10), within(d - 0.24, w));
    float s = abs(abs(u) - 0.72) + abs(v);
    flower = max(flower, within(s - 0.1, w));
    gem = mix(gem, vec3(0.42, 0.06, 0.045), within(s - 0.12, w));
  }
  float line = in_ < 2.5 ? max(max(ruled(in_ - 0.62, 0.028, w), ruled(in_ - 2.06, 0.028, w)), ruled(in_ - 2.5, 0.05, w)) : ruled(star, 0.026, w);
  line = max(line, ruled(in_ - 0.44, 0.012, w));
  vec3 c = stoneC * tint;
  c = mix(c, gem * (0.8 + 0.4 * slab.g), flower);
  c = mix(c, dark, line * 0.94);
  diffuseColor.rgb *= c;
  slabRough = clamp(slab.a * (0.85 + 0.35 * hash1(id + 13.0)), 0.06, 1.0);
  vec2 tip = (hash2(id + 29.0) - 0.5) * 0.007;
  slabN = normalize(vec3(tip.x, 1.0, tip.y));
}`,
      )
      .replace('#include <roughnessmap_fragment>', 'float roughnessFactor = slabRough * roughness;')
      .replace('#include <normal_fragment_maps>', 'normal = normalize((viewMatrix * vec4(slabN, 0.0)).xyz);');
  };
  m.customProgramCacheKey = () => 'inlaid';
  m.needsUpdate = true;
}

/**
 * Small porcelain tiles laid to a plan: `map` holds one colour for every tile, `half` is its half width in the world.
 * No two tiles are quite the same white, sit quite level or are worn alike; the joints between them are cement.
 */
export function mosaic(m: THREE.MeshStandardMaterial, map: THREE.Texture, half: number, room: LitRoom) {
  const n = (map.image as { width: number }).width;
  m.onBeforeCompile = (shader) => {
    shared(shader, room);
    Object.assign(shader.uniforms, { uPlan: { value: map } });
    shader.fragmentShader = shader.fragmentShader
      .replace('void main() {', 'uniform sampler2D uPlan;\nfloat tileRough;\nvec3 tileN;\nvoid main() {')
      .replace(
        '#include <map_fragment>',
        /* glsl */ `{
  vec2 k = (vAt.xz * ${(0.5 / half).toFixed(6)} + 0.5) * ${n.toFixed(1)};
  vec2 kx = dFdx(k), ky = dFdy(k), w = max(abs(kx) + abs(ky), vec2(1e-4));
  // Flat colour inside a tile, blended only over the width of a pixel at its edge.
  vec2 seam = floor(k + 0.5);
  vec2 at = seam + clamp((k - seam) / w, -0.5, 0.5);
  vec3 c = textureGrad(uPlan, at / ${n.toFixed(1)}, kx / ${n.toFixed(1)}, ky / ${n.toFixed(1)}).rgb;
  vec2 id = floor(k), f = fract(k) - 0.5, e = 0.5 - abs(f);
  float near = 1.0 - smoothstep(0.3, 0.9, max(w.x, w.y));
  // The joints, each its share of a pixel once it is thinner than one.
  const float HW = 0.052;
  vec2 j = clamp((HW - e) / w + 0.5, 0.0, 1.0) * min(vec2(1.0), 2.0 * HW / w + 0.04);
  float joint = 1.0 - (1.0 - j.x) * (1.0 - j.y);
  float h = hash1(id);
  // Where feet go the glaze is duller; one box of tiles came a shade warmer than the next.
  vec2 g = k / 17.0, gi = floor(g), gf = fract(g);
  gf = gf * gf * (3.0 - 2.0 * gf);
  float worn = mix(mix(hash1(gi), hash1(gi + vec2(1.0, 0.0)), gf.x), mix(hash1(gi + vec2(0.0, 1.0)), hash1(gi + vec2(1.0, 1.0)), gf.x), gf.y);
  c *= 1.0 + (h - 0.5) * 0.17 * near;
  c *= mix(vec3(1.03, 1.0, 0.95), vec3(0.96, 1.0, 1.02), worn) * (0.95 + 0.07 * worn);
  c = mix(c, vec3(0.20, 0.185, 0.16), joint * 0.82);
  diffuseColor.rgb *= c;
  tileRough = mix(0.30 + 0.16 * worn + 0.12 * hash1(id + 13.0) * near, 0.9, joint);
  vec2 tip = (hash2(id + 29.0) - 0.5) * 0.026 * near + f * f * f * 0.5 * near;
  tileN = normalize(vec3(tip.x, 1.0, tip.y));
}`,
      )
      .replace('#include <roughnessmap_fragment>', 'float roughnessFactor = tileRough * roughness;')
      .replace('#include <normal_fragment_maps>', 'normal = normalize((viewMatrix * vec4(tileN, 0.0)).xyz);');
  };
  m.customProgramCacheKey = () => `mosaic-${n}-${half}`;
  m.needsUpdate = true;
}

/** Each lit room's own floor, and its colour from afar, which is all that anything polished mirrors of it. */
const FLOORS: Record<string, { lay: (m: THREE.MeshStandardMaterial, room: LitRoom) => void; tone: string }> = {
  'private-club': { lay: (m, room) => parquet(m, room.scans.get('walnut')!, room), tone: SCANS.walnut.mean },
  jaipur: { lay: (m, room) => inlaid(m, room.scans.get('pale')!, room, [18, 21.567]), tone: '#cdb8a2' },
  'hk-teahouse': { lay: (m, room) => mosaic(m, room.floor.plan!.map, room.floor.plan!.half, room), tone: '#a89f88' },
};
const floorOf = (room: LitRoom) => FLOORS[room.id] ?? FLOORS['private-club'];
export const layFloor = (m: THREE.MeshStandardMaterial, room: LitRoom) => floorOf(room).lay(m, room);
export const floorTone = (room: LitRoom) => floorOf(room).tone;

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

/**
 * Back to a plain material. What three.js compiled for it goes too: it would take the old program up again when the
 * surface comes back, without the pictures that go with it.
 */
export function plain(m: THREE.MeshStandardMaterial) {
  m.onBeforeCompile = () => {};
  m.customProgramCacheKey = () => '';
  m.dispose();
  m.needsUpdate = true;
}
