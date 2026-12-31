// The floor and the rug of a lit room, composed in the shader. They fill much of the view in play, more than any one
// picture could cover sharply, so neither is one. Every plank of a wooden floor is cut from the walnut scan with its
// own grain, tone and polish, every slab of a palace's from the marble; a mosaic and linoleum are laid to a plan of
// their tiles and the rug to a plan of its knots, one colour each, which stay crisp however close the camera comes. All
// take the room's light (litRoom.ts) under the table's own lamp.

import * as THREE from 'three';
import type { LitRoom } from './litRoom';
import { SCANS, type Scan } from './scans';

type Shader = Parameters<THREE.Material['onBeforeCompile']>[0];

/** World place of a pixel, and reflections that follow the room's real walls instead of lying at infinity. */
const MIRROR = /* glsl */ `
#if defined(USE_ENVMAP) && defined(RE_IndirectSpecular)
radiance += getIBLRadiance(geometryViewDir, geometryNormal, material.roughness);
#endif`;

function shared(shader: Shader, room: LitRoom, polish = true) {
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
irradiance += (texture2D(uFloorLight, spot).rgb * uFloor.y + uFireColor * (texture2D(uFloorFire, spot).r * uFloor.z * uFire)) * (PI * uLevel);${polish ? MIRROR : ''}`,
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
 * Reads a plan, `n` pieces wide over twice `half`: `c` is the colour of the piece this place lies in, flat inside it and
 * blended only over the width of a pixel at its edge; `id` says which it is, `f` where in it we are and `e` how far from
 * its edges, and `w` is the width of a pixel, all in pieces.
 */
const planned = (n: number, half: number) => /* glsl */ `  vec2 k = (vAt.xz * ${(0.5 / half).toFixed(6)} + 0.5) * ${n.toFixed(1)};
  vec2 kx = dFdx(k), ky = dFdy(k), w = max(abs(kx) + abs(ky), vec2(1e-4));
  vec2 seam = floor(k + 0.5);
  vec2 at = seam + clamp((k - seam) / w, -0.5, 0.5);
  vec3 c = textureGrad(uPlan, at / ${n.toFixed(1)}, kx / ${n.toFixed(1)}, ky / ${n.toFixed(1)}).rgb;
  vec2 id = floor(k), f = fract(k) - 0.5, e = 0.5 - abs(f);`;

/** Which patches of a floor feet have dulled, 0 to 1 and about `wide` pieces across. */
const worn = (wide: number) => /* glsl */ `  vec2 wg = k / ${wide.toFixed(1)}, wi = floor(wg), wf = fract(wg);
  wf = wf * wf * (3.0 - 2.0 * wf);
  float worn = mix(mix(hash1(wi), hash1(wi + vec2(1.0, 0.0)), wf.x), mix(hash1(wi + vec2(0.0, 1.0)), hash1(wi + vec2(1.0, 1.0)), wf.x), wf.y);`;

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
${planned(n, half)}
  float near = 1.0 - smoothstep(0.3, 0.9, max(w.x, w.y));
  // The joints, each its share of a pixel once it is thinner than one.
  const float HW = 0.052;
  vec2 j = clamp((HW - e) / w + 0.5, 0.0, 1.0) * min(vec2(1.0), 2.0 * HW / w + 0.04);
  float joint = 1.0 - (1.0 - j.x) * (1.0 - j.y);
  float h = hash1(id);
  // Where feet go the glaze is duller; one box of tiles came a shade warmer than the next.
${worn(17)}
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

/**
 * Linoleum, laid to a plan as the mosaic is: marbled through its thickness, each tile turned a quarter from the next,
 * its joints closed long ago, and waxed every spring since.
 */
export function lino(m: THREE.MeshStandardMaterial, map: THREE.Texture, half: number, room: LitRoom) {
  const n = (map.image as { width: number }).width;
  m.onBeforeCompile = (shader) => {
    shared(shader, room);
    Object.assign(shader.uniforms, { uPlan: { value: map } });
    shader.fragmentShader = shader.fragmentShader
      .replace(
        'void main() {',
        /* glsl */ `uniform sampler2D uPlan;
float tileRough;
vec3 tileN;
float smear(vec2 p) {
  vec2 i = floor(p), f = fract(p);
  f = f * f * (3.0 - 2.0 * f);
  return mix(mix(hash1(i), hash1(i + vec2(1.0, 0.0)), f.x), mix(hash1(i + vec2(0.0, 1.0)), hash1(i + vec2(1.0, 1.0)), f.x), f.y);
}
void main() {`,
      )
      .replace(
        '#include <map_fragment>',
        /* glsl */ `{
${planned(n, half)}
  float px = max(w.x, w.y), near = 1.0 - smoothstep(0.05, 0.22, px);
  // Long smears of a lighter and a darker tone, along the sheet each tile was cut from.
  vec2 q = (mod(id.x + id.y, 2.0) < 0.5 ? f.yx : f) + hash2(id + 3.0) * 23.0;
  q.y += 0.05 * smear(q * 3.0) + 0.02 * smear(q * vec2(9.0, 5.0));
  float light_ = smear(q * vec2(1.7, 15.0)) * 0.6 + smear(q * vec2(3.9, 38.0) + 31.0) * 0.4;
  float dark_ = smear(q * vec2(2.3, 21.0) + 57.0) * 0.6 + smear(q * vec2(4.7, 47.0) + 11.0) * 0.4;
  c = mix(c, c * 1.9 + 0.012, smoothstep(0.52, 0.80, light_) * 0.55 * near);
  c = mix(c, c * 0.42, smoothstep(0.54, 0.80, dark_) * 0.65 * near);
  c *= 0.93 + 0.14 * hash1(id);
${worn(5)}
  c *= 0.96 + 0.10 * worn;
  const float HW = 0.0055;
  vec2 j = clamp((HW - e) / w + 0.5, 0.0, 1.0) * min(vec2(1.0), 2.0 * HW / w + 0.02);
  float joint = 1.0 - (1.0 - j.x) * (1.0 - j.y);
  c = mix(c, vec3(0.012, 0.014, 0.012), joint * 0.85);
  diffuseColor.rgb *= c;
  tileRough = mix(0.17 + 0.20 * worn + 0.05 * light_ * near, 0.8, joint);
  // No tile lies quite level, and its edges have lifted by a hair.
  vec2 tip = (hash2(id + 29.0) - 0.5) * 0.010 + f * f * f * f * f * 0.55 * (1.0 - smoothstep(0.10, 0.35, px));
  tileN = normalize(vec3(tip.x, 1.0, tip.y));
}`,
      )
      .replace('#include <roughnessmap_fragment>', 'float roughnessFactor = tileRough * roughness;')
      .replace('#include <normal_fragment_maps>', 'normal = normalize((viewMatrix * vec4(tileN, 0.0)).xyz);');
  };
  m.customProgramCacheKey = () => `lino-${n}-${half}`;
  m.needsUpdate = true;
}

/**
 * Slabs of the reef's own stone, sawn and rubbed smooth: shells and branches of coral show in it as paler shapes. They
 * lie in courses, no two of one length, with sand in the joints, and shine where people walk.
 */
export function slabs(m: THREE.MeshStandardMaterial, stone: Scan, room: LitRoom) {
  m.onBeforeCompile = (shader) => {
    shared(shader, room);
    Object.assign(shader.uniforms, { uStone: { value: stone.color } });
    shader.fragmentShader = shader.fragmentShader
      .replace(
        'void main() {',
        /* glsl */ `uniform sampler2D uStone;
float slabRough;
vec3 slabN;
void main() {`,
      )
      .replace(
        '#include <map_fragment>',
        /* glsl */ `{
  const float DEEP = 1.62, LONG = 2.35;
  vec2 p = vAt.xz, px = dFdx(p), py = dFdy(p);
  float w = max(length(vec2(length(px), length(py))) * 0.8, 1e-4);
  // The course, and which slab of it: every cut stands a little off its even place.
  float row = floor(p.y / DEEP), x = p.x + hash1(vec2(row, 4.0)) * LONG;
  float i = floor(x / LONG), a = (i + 0.40 * (hash1(vec2(i, row)) - 0.5)) * LONG, b = (i + 1.0 + 0.40 * (hash1(vec2(i + 1.0, row)) - 0.5)) * LONG;
  if (x < a) { i -= 1.0; b = a; a = (i + 0.40 * (hash1(vec2(i, row)) - 0.5)) * LONG; }
  else if (x > b) { i += 1.0; a = b; b = (i + 1.0 + 0.40 * (hash1(vec2(i + 1.0, row)) - 0.5)) * LONG; }
  vec2 id = vec2(i, row), q = vec2(x - a, p.y - row * DEEP), e = min(q, vec2(b - a, DEEP) - q);
  float edge = min(e.x, e.y), h = hash1(id + 3.0), near = 1.0 - smoothstep(0.02, 0.10, w);
  // Its own cut of the reef, larger than in the walls and mostly polished away.
  float turn = hash1(id + 11.0) < 0.5 ? -1.0 : 1.0;
  vec2 uv = p * turn / 7.4 + hash2(id + 17.0) * 7.0;
  vec4 reef = textureGrad(uStone, uv, px * turn / 7.4, py * turn / 7.4);
  vec3 c = mix(vec3(0.505, 0.405, 0.262), vec3(0.580, 0.500, 0.372), h) * mix(vec3(1.05, 0.97, 0.90), vec3(0.97, 1.0, 1.03), hash1(id + 7.0));
  float seen = dot(reef.rgb, vec3(0.3, 0.5, 0.2)) / 0.43;
  c *= mix(1.0, seen, 0.42) * mix(vec3(1.0), reef.rgb / max(dot(reef.rgb, vec3(0.333)), 1e-3), 0.35);
  vec2 k = p;
${worn(3.6)}
  c *= 0.93 + 0.12 * worn;
  // The joints hold sand; the edges have worn round and gather a little dust.
  float joint = clamp((0.020 - edge) / w + 0.5, 0.0, 1.0) * min(1.0, 0.040 / w + 0.05);
  float dust = (1.0 - smoothstep(0.0, 0.16, edge)) * 0.16;
  c = mix(c, vec3(0.60, 0.46, 0.28), dust);
  c = mix(c, vec3(0.30, 0.215, 0.125), joint * 0.85);
  diffuseColor.rgb *= c;
  slabRough = mix(0.24 + 0.26 * (1.0 - worn) + 0.22 * clamp(1.15 - seen, 0.0, 1.0) * near + 0.10 * hash1(id + 13.0), 0.95, max(joint, dust * 1.5));
  vec2 away = e.x < e.y ? vec2(q.x < (b - a) * 0.5 ? -1.0 : 1.0, 0.0) : vec2(0.0, q.y < DEEP * 0.5 ? -1.0 : 1.0);
  vec2 tip = (hash2(id + 29.0) - 0.5) * 0.012 + away * (1.0 - smoothstep(0.0, 0.07, edge)) * 0.30 * near;
  slabN = normalize(vec3(tip.x, 1.0, tip.y));
}`,
      )
      .replace('#include <roughnessmap_fragment>', 'float roughnessFactor = slabRough * roughness;')
      .replace('#include <normal_fragment_maps>', 'normal = normalize((viewMatrix * vec4(slabN, 0.0)).xyz);');
  };
  m.customProgramCacheKey = () => 'slabs';
  m.needsUpdate = true;
}

/**
 * Tatami: mats two of these squares long and one wide, laid in rings round the table so that never more than three corners
 * meet. Rush runs across each mat, so two that lie at right angles never catch the light alike.
 */
export function tatami(m: THREE.MeshStandardMaterial, rush: Scan, room: LitRoom, half: number, across: number) {
  m.onBeforeCompile = (shader) => {
    shared(shader, room);
    Object.assign(shader.uniforms, { uRush: { value: rush.color }, uRushLean: { value: rush.lean } });
    shader.fragmentShader = shader.fragmentShader
      .replace(
        'void main() {',
        /* glsl */ `uniform sampler2D uRush;
uniform sampler2D uRushLean;
float rushRough;
vec3 rushN;
void main() {`,
      )
      .replace(
        '#include <map_fragment>',
        /* glsl */ `{
  const float N = ${across.toFixed(1)}, SIDE = ${((2 * half) / across).toFixed(5)};
  vec2 p = vAt.xz, g = clamp((p + ${half.toFixed(3)}) / SIDE, 0.0, N - 0.001), c = floor(g), f = g - c;
  float w = max(0.8 * length(vec2(length(dFdx(p)), length(dFdy(p)))), 1e-4);
  // Which ring round the room, and which way the mat lies there.
  float ring = min(min(c.x, c.y), min(N - 1.0 - c.x, N - 1.0 - c.y));
  bool flat_ = c.y == ring || c.y == N - 1.0 - ring;
  float along = flat_ ? c.x - ring : c.y - ring - 1.0, end = mod(along, 2.0);
  vec2 id = flat_ ? vec2(c.x - end, c.y) : vec2(c.x, c.y - end) + 31.0;
  // u runs the long way of the mat, v across it, both in units.
  vec2 q = (flat_ ? vec2(f.x + end, f.y) : vec2(f.y + end, f.x)) * SIDE;
  vec2 px = flat_ ? dFdx(p) : dFdx(p).yx, py = flat_ ? dFdy(p) : dFdy(p).yx;
  float h = hash1(id + 5.0), units = ${rush.units.toFixed(2)};
  vec2 uv = q / units + hash2(id + 17.0);
  vec4 straw = textureGrad(uRush, uv, px / units, py / units);
  vec2 k = p;
${worn(5.2)}
  vec3 col = straw.rgb * mix(vec3(0.90, 0.93, 0.84), vec3(1.03, 1.0, 1.0), h) * (0.92 + 0.12 * hash1(id + 9.0)) * (0.94 + 0.09 * worn);
  // Seen along the rushes a mat is pale and has a sheen, seen across them it is darker.
  vec2 eye = normalize(cameraPosition.xz - vAt.xz);
  float with_ = flat_ ? abs(eye.y) : abs(eye.x);
  col *= mix(0.86, 1.09, with_ * with_);
  // Each long side is bound with a band of indigo brocade; the ends only meet.
  float edge = min(q.y, SIDE - q.y), butt = min(q.x, 2.0 * SIDE - q.x);
  float band = clamp((0.066 - edge) / w + 0.5, 0.0, 1.0);
  vec2 t = vec2(fract(q.x / 0.132) - 0.5, (edge - 0.033) / 0.033);
  float near = 1.0 - smoothstep(0.012, 0.05, w);
  float figure = smoothstep(0.10, 0.0, abs(abs(t.x) * 2.0 + abs(t.y) * 0.62 - 0.52)) + smoothstep(0.16, 0.05, length(vec2(t.x * 2.0, t.y * 0.62)));
  vec3 cloth = mix(vec3(0.0135, 0.0175, 0.050), vec3(0.36, 0.25, 0.10), mix(0.10, clamp(figure, 0.0, 1.0) * 0.8, near));
  float shade = 1.0 - 0.30 * (1.0 - smoothstep(0.0, 0.05, edge - 0.066));
  col = mix(col * shade, cloth, band);
  float gap = clamp((0.010 - min(edge, butt)) / w + 0.5, 0.0, 1.0) * min(1.0, 0.020 / w + 0.04);
  col = mix(col, vec3(0.012, 0.010, 0.010), gap * 0.85);
  diffuseColor.rgb *= col;
  rushRough = mix(mix(straw.a, 0.60, 0.4) + 0.10 * (1.0 - worn), 0.85, band);
  vec2 lean = (textureGrad(uRushLean, uv, px / units, py / units).rg * 2.0 - 1.0) * (1.0 - band);
  vec2 tip = (hash2(id + 29.0) - 0.5) * 0.010;
  float roll = (q.y < SIDE * 0.5 ? -1.0 : 1.0) * (1.0 - smoothstep(0.0, 0.10, edge)) * 0.16 * near;
  vec2 bend = vec2(-lean.x, lean.y + roll);
  rushN = normalize(vec3((flat_ ? bend.x : bend.y) + tip.x, 1.0, (flat_ ? bend.y : bend.x) + tip.y));
}`,
      )
      .replace('#include <roughnessmap_fragment>', 'float roughnessFactor = rushRough * roughness;')
      .replace('#include <normal_fragment_maps>', 'normal = normalize((viewMatrix * vec4(rushN, 0.0)).xyz);');
  };
  m.customProgramCacheKey = () => 'tatami';
  m.needsUpdate = true;
}

/**
 * A court of six-sided clay tiles, worn smooth by a hundred years of feet. Round the table, inside a ring of pebbles laid in
 * waves between two kerbs, every seventh tile is a grey one, so the tiles make flowers; granite slabs run round the outside,
 * under the drip of the roofs. `half` is where that border ends.
 */
export function clay(m: THREE.MeshStandardMaterial, stone: Scan, room: LitRoom, half: number) {
  m.onBeforeCompile = (shader) => {
    shared(shader, room);
    Object.assign(shader.uniforms, { uStone: { value: stone.color } });
    shader.fragmentShader = shader.fragmentShader
      .replace('void main() {', 'uniform sampler2D uStone;\nfloat clayRough;\nvec3 clayN;\nvoid main() {')
      .replace(
        '#include <map_fragment>',
        /* glsl */ `{
  const float SIDE = 0.36, ACROSS = 1.7320508, RING = 9.0, WIDE = 0.52, KERB = 0.17, BORDER = ${half.toFixed(3)}, SLAB = 1.22;
  vec2 p = vAt.xz, px = dFdx(p), py = dFdy(p);
  float w = max(length(vec2(length(px), length(py))) * 0.8, 1e-4), near = 1.0 - smoothstep(0.02, 0.10, w);
  vec2 k = p;
${worn(4.2)}
  // The grain of clay and of stone comes from one scan of a rubbed wall.
  vec4 rub = textureGrad(uStone, p / 3.1, px / 3.1, py / 3.1);
  float grain = dot(rub.rgb, vec3(0.333)) / 0.70, r = length(p), out_ = max(abs(p.x), abs(p.y));
  vec3 c;
  vec2 tip = vec2(0.0);
  float joint = 0.0, rough;
  if (abs(r - RING) < WIDE) {
    // Pebbles on edge. Each takes the colour of the drawing where its own middle lies.
    vec2 g = p / 0.140, cell = floor(g), mid = vec2(0.0), to = vec2(0.0);
    float d1 = 9.0, d2 = 9.0;
    for (int j = -1; j <= 1; j++)
      for (int i = -1; i <= 1; i++) {
        vec2 o = vec2(float(i), float(j)), at = cell + o + 0.5 + 0.62 * (hash2(cell + o + 41.0) - 0.5), v = g - at;
        float d = dot(v, v);
        if (d < d1) { d2 = d1; d1 = d; mid = at; to = v; }
        else if (d < d2) d2 = d;
      }
    d1 = sqrt(d1); d2 = sqrt(d2);
    vec2 q = mix(p, mid * 0.140, near);
    float turn = atan(q.y, q.x) * 18.0, up = (length(q) - RING) / WIDE;
    // Waves that roll round the ring, a row of round flowers over and under them.
    float crest = up - 0.46 * sin(turn), foam = abs(crest);
    vec2 dot_ = vec2((fract(turn / 6.2831853 + (up > 0.0 ? 0.75 : 0.25)) - 0.5) * 6.2831853 * RING / 18.0, (abs(up) - 0.55) * WIDE);
    vec3 pale = vec3(0.50, 0.44, 0.34), grey = vec3(0.060, 0.070, 0.078), warm = vec3(0.30, 0.135, 0.060), base = vec3(0.215, 0.180, 0.130);
    float petal = 1.0 - smoothstep(0.170, 0.200, length(dot_));
    c = foam < 0.17 ? pale : foam < 0.38 ? grey : mix(base, warm, petal);
    c *= 0.80 + 0.40 * hash1(mid + 3.0);
    float gap = smoothstep(0.05, 0.26, d2 - d1);
    // each stone is round on top
    c *= mix(1.0, 1.16 - 0.52 * smoothstep(0.10, 0.62, d1), near);
    joint = (1.0 - gap) * near;
    c = mix(c * 0.80, c, mix(1.0, gap, near));
    tip = to * 0.62 * smoothstep(0.0, 0.7, d1) * near;
    rough = 0.34 + 0.26 * (1.0 - worn);
  } else if (abs(r - RING) < WIDE + KERB || out_ > BORDER - SLAB) {
    // Granite: kerbs of curved stones, and slabs along the eaves.
    float across, along, size;
    vec2 way;
    if (out_ > BORDER - SLAB) {
      bool side = abs(p.x) > abs(p.y);
      across = out_ - (BORDER - SLAB);
      along = side ? p.y : p.x;
      size = SLAB;
      way = side ? vec2(sign(p.x), 0.0) : vec2(0.0, sign(p.y));
    } else {
      across = abs(r - RING) - WIDE;
      along = atan(p.y, p.x) * RING;
      size = KERB;
      way = p / r * sign(r - RING);
    }
    float LONG = size > 1.0 ? 2.6 : 2.3561945, n = floor(along / LONG), h = hash1(vec2(n, size * 7.0 + (size > 1.0 ? way.x * 3.0 + way.y * 5.0 : sign(r - RING))));
    vec2 e = vec2(min(across, size - across), LONG * 0.5 - abs(along - (n + 0.5) * LONG));
    float edge = min(e.x, e.y);
    vec4 fleck = textureGrad(uStone, p.yx / 1.3 + h * 5.0, px.yx / 1.3, py.yx / 1.3);
    c = mix(vec3(0.250, 0.232, 0.200), vec3(0.330, 0.300, 0.255), h) * mix(1.0, dot(fleck.rgb, vec3(0.333)) / 0.70, 0.7);
    c *= 0.86 + 0.20 * worn;
    joint = clamp((0.016 - edge) / w + 0.5, 0.0, 1.0) * min(1.0, 0.032 / w + 0.05);
    tip = (e.x < e.y ? way * (across < size * 0.5 ? -1.0 : 1.0) : vec2(0.0)) * (1.0 - smoothstep(0.0, 0.05, edge)) * 0.30 * near;
    rough = 0.42 + 0.26 * (1.0 - worn);
  } else {
    // The six-sided tile under this point, and how far off its nearest side is.
    vec2 s = vec2(2.0, 2.0 * ACROSS) * SIDE, h1 = mod(p, s) - s * 0.5, h2 = mod(p - s * 0.5, s) - s * 0.5;
    vec2 q = dot(h1, h1) < dot(h2, h2) ? h1 : h2, b = abs(q), mid = p - q;
    float edge = SIDE - max(b.x, dot(b, vec2(0.5, 0.8660254)));
    float row = floor(mid.y / (ACROSS * SIDE) + 0.5), col = floor((mid.x / SIDE - row) * 0.5 + 0.5);
    vec2 id = vec2(col, row);
    float h = hash1(id + 3.0), t = hash1(id + 7.0);
    c = mix(vec3(0.150, 0.056, 0.033), vec3(0.225, 0.086, 0.047), h) * mix(vec3(1.06, 0.95, 0.90), vec3(0.93, 1.04, 1.12), t);
    // One in twenty was fired harder and came out darker.
    c *= t > 0.95 ? 0.66 : 1.0;
    if (r < RING && mod(col + 3.0 * row, 7.0) < 0.5) c = mix(vec3(0.050, 0.056, 0.058), vec3(0.078, 0.082, 0.080), h);
    c *= mix(1.0, grain, 0.75);
    // Feet have polished the middles; the edges have crumbled a little and hold the dust.
    c *= 0.88 + 0.20 * worn;
    float dust = (1.0 - smoothstep(0.0, 0.10, edge + 0.03 * (grain - 1.0))) * 0.30 * near;
    c = mix(c, vec3(0.300, 0.190, 0.120), dust * 0.6);
    joint = clamp((0.017 - edge) / w + 0.5, 0.0, 1.0) * min(1.0, 0.034 / w + 0.05);
    vec2 lean = b.x > dot(b, vec2(0.5, 0.8660254)) ? vec2(sign(q.x), 0.0) : sign(q) * vec2(0.5, 0.8660254);
    tip = (hash2(id + 29.0) - 0.5) * 0.022 + lean * (1.0 - smoothstep(0.0, 0.055, edge)) * 0.30 * near;
    rough = 0.22 + 0.26 * (1.0 - worn) + 0.16 * h + 0.35 * clamp(1.05 - grain, 0.0, 0.5) * near;
  }
  c = mix(c, vec3(0.055, 0.036, 0.026), joint * 0.82);
  diffuseColor.rgb *= c;
  clayRough = mix(rough, 0.95, joint);
  clayN = normalize(vec3(tip.x, 1.0, tip.y));
}`,
      )
      .replace('#include <roughnessmap_fragment>', 'float roughnessFactor = clayRough * roughness;')
      .replace('#include <normal_fragment_maps>', 'normal = normalize((viewMatrix * vec4(clayN, 0.0)).xyz);');
  };
  m.customProgramCacheKey = () => 'clay';
  m.needsUpdate = true;
}

/**
 * Zellige: small glazed pieces chipped by hand and set edge to edge, eight-pointed stars with crosses between them, as an
 * eight-sided carpet inside a border of linked stars; travertine from there to the walls. No two pieces took the glaze
 * alike or lie quite level, so the lanterns glint in them one by one.
 */
export function zellige(m: THREE.MeshStandardMaterial, stone: Scan, room: LitRoom) {
  m.onBeforeCompile = (shader) => {
    shared(shader, room);
    Object.assign(shader.uniforms, { uStone: { value: stone.color } });
    shader.fragmentShader = shader.fragmentShader
      .replace(
        'void main() {',
        /* glsl */ `uniform sampler2D uStone;
float tileRough;
vec3 tileN;
// How far outside a star of eight points (two squares, one turned by an eighth), and outside a square on its corner.
float star8(vec2 q, float a) { q = abs(q); return min(max(q.x, q.y), (q.x + q.y) * 0.70710678) - a; }
// How far off the nearest of the eight lines through a star's points, and of the eight through its valleys.
float rays(vec2 q) { q = abs(q); if (q.y > q.x) q = q.yx; return min(q.y, (q.x - q.y) * 0.70710678); }
float clefts(vec2 q) { q = abs(q); if (q.y > q.x) q = q.yx; return abs(0.92387953 * q.y - 0.38268343 * q.x); }
void main() {`,
      )
      .replace(
        '#include <map_fragment>',
        /* glsl */ `{
  // The stars stand S apart and touch at their points; the carpet ends midway between two of them.
  const float S = 1.2, A = 0.4242641, FIELD = 11.4, EDGE = 0.13, BAND = 1.02, SLAB = 1.42;
  const vec3 TEAL = vec3(0.017, 0.074, 0.074), PETROL = vec3(0.020, 0.047, 0.070), IVORY = vec3(0.330, 0.275, 0.198);
  const vec3 OCHRE = vec3(0.285, 0.145, 0.040), RUST = vec3(0.175, 0.056, 0.028), SAND = vec3(0.232, 0.165, 0.098);
  vec2 p = vAt.xz, px = dFdx(p), py = dFdy(p), b = abs(p), k = p;
  float w = max(length(vec2(length(px), length(py))) * 0.8, 1e-4), near = 1.0 - smoothstep(0.02, 0.10, w);
${worn(4.2)}
  // The room has eight walls, and all of this follows them.
  float straight = max(b.x, b.y), slant = (b.x + b.y) * 0.70710678, o = max(straight, slant);
  bool plain = straight > slant;
  vec2 way = plain ? (b.x > b.y ? vec2(sign(p.x), 0.0) : vec2(0.0, sign(p.y))) : sign(p) * 0.70710678;
  float along = dot(p, vec2(-way.y, way.x)), mitre = clefts(p), edge = 9.0, h, t, rough, gap = 0.007;
  vec3 c;
  vec2 id;
  if (o < FIELD) {
    vec2 cell = floor(p / S + 0.5), q = p - cell * S;
    float d = star8(q, A);
    if (d < 0.0) {
      float ring = star8(q, 0.279), core = star8(q, 0.124), turn = atan(q.y, q.x) / 0.78539816;
      vec3 glaze = mod(cell.x + cell.y, 2.0) < 0.5 ? TEAL : PETROL;
      c = mix(glaze, IVORY, clamp(0.5 - ring / w, 0.0, 1.0));
      c = mix(c, OCHRE, clamp(0.5 - core / w, 0.0, 1.0));
      edge = min(-d, min(abs(ring), abs(core)));
      if (core > 0.0) edge = min(edge, ring > 0.0 ? rays(q) : clefts(q));
      id = cell * 3.0 + vec2(core < 0.0 ? 40.0 : ring < 0.0 ? floor(turn + 0.5) + 10.0 : floor(turn) + 24.0, ring < 0.0 ? 1.0 : 2.0) * 1.37;
    } else {
      // The cross between four stars: a small star of its own, and four arms.
      vec2 mid = (floor(p / S) + 0.5) * S, v = p - mid;
      float core = star8(v, 0.124), a = abs(abs(v.x) - abs(v.y)) * 0.70710678;
      c = mix(SAND, RUST, clamp(0.5 - core / w, 0.0, 1.0));
      edge = min(d, abs(core));
      if (core > 0.0) edge = min(edge, a);
      id = mid * 5.0 + (core < 0.0 ? 0.0 : abs(v.x) > abs(v.y) ? sign(v.x) * 2.0 : sign(v.y) * 3.0);
    }
    // From afar the pieces run together into the colour of them all.
    c = mix(c, vec3(0.164, 0.145, 0.104), smoothstep(0.08, 0.34, w));
    edge = min(edge, FIELD - o);
  } else if (o < FIELD + BAND) {
    float up = o - FIELD, side = min(up, BAND - up);
    if (side < EDGE) {
      // A thin course of ivory along each edge.
      float n = floor(along / 0.52);
      c = mix(IVORY, TEAL, clamp((side - EDGE) / w + 0.5, 0.0, 1.0));
      edge = min(min(side, EDGE - side), min(along - n * 0.52, (n + 1.0) * 0.52 - along));
      id = vec2(n, up < EDGE ? 3.0 : 5.0) + way * 60.0;
    } else {
      // Ivory stars on petrol, a diamond of ochre between every two.
      const float STEP = 0.9864;
      float n = floor(along / STEP + 0.5);
      vec2 q = vec2(along - n * STEP, up - BAND * 0.5), r = vec2(abs(abs(q.x) - STEP * 0.5), abs(q.y));
      float d = star8(q, 0.218), core = star8(q, 0.092), lozenge = (r.x * 1.35 + r.y) * 0.5952 - 0.106;
      c = mix(mix(PETROL, OCHRE, clamp(0.5 - lozenge / w, 0.0, 1.0)), mix(IVORY, TEAL, clamp(0.5 - core / w, 0.0, 1.0)), clamp(0.5 - d / w, 0.0, 1.0));
      edge = min(min(abs(d), abs(core)), min(abs(lozenge), side - EDGE));
      if (d > 0.0 && lozenge > 0.0) edge = min(edge, min(abs(q.y), r.x));
      id = vec2(n * 2.0 + (d > 0.0 ? sign(q.x) * 0.5 : 0.0), 9.0 + (d < 0.0 ? 0.0 : lozenge < 0.0 ? 1.0 : 2.0 + sign(q.y))) + way * 60.0;
    }
    edge = min(edge, mitre);
    c = mix(c, vec3(0.100, 0.099, 0.081), smoothstep(0.08, 0.34, w));
  } else {
    // Long slabs, each course broken over the middle of the last.
    float up = o - FIELD - BAND, row = floor(up / SLAB), f = up - row * SLAB, LONG = 2.55;
    float n = floor(along / LONG + 0.5 * mod(row, 2.0)), s = along - (n - 0.5 * mod(row, 2.0)) * LONG;
    id = vec2(n, row + 20.0) + way * 60.0;
    vec2 uv = vec2(along, up) / ${(stone.units * 1.6).toFixed(2)} + hash2(id + 3.0);
    vec2 qx = vec2(dot(px, vec2(-way.y, way.x)), dot(px, way)) / ${(stone.units * 1.6).toFixed(2)}, qy = vec2(dot(py, vec2(-way.y, way.x)), dot(py, way)) / ${(stone.units * 1.6).toFixed(2)};
    vec3 vein = textureGrad(uStone, uv, qx, qy).rgb / vec3(0.638, 0.623, 0.584);
    c = mix(vec3(0.335, 0.240, 0.155), vec3(0.400, 0.300, 0.205), hash1(id)) * mix(vec3(1.0), vein * vein, 0.85);
    edge = min(min(f, SLAB - f), min(min(s, LONG - s), mitre));
    gap = 0.008;
  }
  h = hash1(id + 3.0);
  t = hash1(id + 7.0);
  bool glazed = o < FIELD + BAND;
  float fine = 1.0 - smoothstep(0.05, 0.22, w);
  if (glazed) {
    // Every piece from its own corner of the kiln, thin at the rim where the glaze ran off.
    c *= mix(1.0, (0.66 + 0.62 * h) * (1.0 - 0.16 * (1.0 - smoothstep(0.0, 0.05, edge))), fine) * mix(vec3(1.0), mix(vec3(1.10, 0.98, 0.88), vec3(0.90, 1.03, 1.12), t), fine);
  }
  c *= 0.92 + 0.12 * worn;
  float joint = clamp((gap - edge) / w + 0.5, 0.0, 1.0) * min(1.0, 2.0 * gap / w + 0.03);
  c = mix(c, glazed ? vec3(0.150, 0.118, 0.080) : vec3(0.110, 0.080, 0.052), joint * 0.85);
  diffuseColor.rgb *= c;
  tileRough = mix(glazed ? 0.17 + 0.20 * (1.0 - worn) + 0.12 * t : 0.26 + 0.24 * (1.0 - worn) + 0.08 * h, 0.95, joint);
  vec2 tip = (hash2(id + 29.0) - 0.5) * (glazed ? 0.055 * fine : 0.010);
  tileN = normalize(vec3(tip.x, 1.0, tip.y));
}`,
      )
      .replace('#include <roughnessmap_fragment>', 'float roughnessFactor = tileRough * roughness;')
      .replace('#include <normal_fragment_maps>', 'normal = normalize((viewMatrix * vec4(tileN, 0.0)).xyz);');
  };
  m.customProgramCacheKey = () => 'zellige';
  m.needsUpdate = true;
}

/**
 * The boards of an old workshop, dark with a hundred years of oil: broad ones and narrow ones side by side, their ends
 * where the timber ran out, nailed in pairs to every joist below, and paler where people have walked.
 */
export function planks(m: THREE.MeshStandardMaterial, timber: Scan, room: LitRoom) {
  const U = timber.units.toFixed(2);
  m.onBeforeCompile = (shader) => {
    shared(shader, room);
    Object.assign(shader.uniforms, { uWood: { value: timber.color }, uLean: { value: timber.lean } });
    shader.fragmentShader = shader.fragmentShader
      .replace('void main() {', 'uniform sampler2D uWood;\nuniform sampler2D uLean;\nfloat plankRough;\nvec3 plankN;\nvoid main() {')
      .replace(
        '#include <map_fragment>',
        /* glsl */ `{
  // Four widths that come round again every 2.5; no two boards share a length or a tone, so nobody will find out.
  const float ROUND = 2.5, LONG = 7.1, JOIST = 2.125;
  vec2 p = vAt.xz, px = dFdx(p), py = dFdy(p);
  float lap = floor(p.x / ROUND), x = p.x - lap * ROUND;
  vec2 lane = x < 0.72 ? vec2(0.0, 0.72) : x < 1.24 ? vec2(0.72, 0.52) : x < 1.92 ? vec2(1.24, 0.68) : vec2(1.92, 0.58);
  float row = lap * 5.0 + floor(lane.x * 2.1);
  float z = p.y + hash1(vec2(row, 5.0)) * LONG, n = floor(z / LONG);
  // Some were laid in one length and some in two.
  float cut = hash1(vec2(row, n + 41.0)) < 0.55 ? (0.30 + 0.4 * hash1(vec2(row, n + 71.0))) * LONG : LONG;
  float t = z - n * LONG;
  vec2 end = t < cut ? vec2(0.0, cut) : vec2(cut, LONG - cut);
  vec2 id = vec2(row, n * 2.0 + (t < cut ? 0.0 : 1.0));
  float h = hash1(id), fa = x - lane.x, fb = t - end.x;
  // The scan's grain runs across the picture.
  vec2 off = hash2(id + 17.0) * 9.0;
  float flip = hash1(id + 5.0) < 0.5 ? -1.0 : 1.0;
  vec2 uv = p.yx / ${U} * flip + off, gx = px.yx / ${U} * flip, gy = py.yx / ${U} * flip;
  vec4 wood = textureGrad(uWood, uv, gx, gy);
  vec2 lean = (textureGrad(uLean, uv, gx, gy).rg * 2.0 - 1.0) * flip;
  float w = length(vec2(length(px), length(py))) * 0.75;
  float e1 = min(fa, lane.y - fa), e2 = min(fb, end.y - fb), e = min(e1, e2);
  float seam = clamp((0.009 - e) / max(w, 0.004) + 0.5, 0.0, 1.0) * min(1.0, 0.018 / w + 0.10);
  float ease = (1.0 - smoothstep(0.0, 0.035, e)) * (1.0 - smoothstep(0.01, 0.05, w));
  vec3 out2 = e1 < e2 ? vec3(fa < lane.y * 0.5 ? -1.0 : 1.0, 0.0, 0.0) : vec3(0.0, 0.0, fb < end.y * 0.5 ? -1.0 : 1.0);
  // Cut nails, two to a joist, and two more where a board ends.
  float fine = 1.0 - smoothstep(0.02, 0.06, w);
  float over = abs(mod(p.y, JOIST) - JOIST * 0.5);
  vec2 nail = vec2(abs(fa - lane.y * 0.5) - lane.y * 0.29, e2 < 0.30 ? e2 - 0.075 : over);
  float iron = clamp((0.017 - max(abs(nail.x), abs(nail.y) * 0.62)) / max(w, 0.003) + 0.5, 0.0, 1.0) * fine;
  float rust = exp(-dot(nail, nail) * 260.0) * fine;
  vec2 k = p;
${worn(4.6)}
  vec3 grain = wood.rgb / vec3(0.716, 0.497, 0.283);
  grain = min(grain * (0.45 + 0.55 * grain), vec3(1.4));
  vec3 oil = mix(vec3(0.108, 0.058, 0.032), vec3(0.205, 0.116, 0.064), h) * mix(vec3(1.05, 0.98, 0.90), vec3(0.96, 1.0, 1.06), hash1(id + 9.0));
  vec3 c = oil * grain * mix(0.90, 1.22, worn * worn);
  c *= 1.0 - 0.42 * rust;
  c = mix(c, vec3(0.012, 0.008, 0.006), seam * 0.92);
  c = mix(c, vec3(0.030, 0.026, 0.024), iron * 0.9);
  diffuseColor.rgb *= c;
  plankRough = clamp(mix(0.30, 0.46, worn) + 0.42 * (wood.a - 0.5) + 0.10 * hash1(id + 13.0) + 0.4 * seam, 0.12, 1.0);
  vec2 tip = (hash2(id + 29.0) - 0.5) * 0.016;
  // Every board has cupped a little.
  tip.x += (fa / lane.y - 0.5) * 0.034;
  plankN = normalize(vec3(tip.x, 1.0, tip.y) + out2 * ease * 0.4 + vec3(lean.y, 0.0, lean.x) * 0.55);
}`,
      )
      .replace('#include <roughnessmap_fragment>', 'float roughnessFactor = plankRough * roughness;')
      .replace('#include <normal_fragment_maps>', 'normal = normalize((viewMatrix * vec4(plankN, 0.0)).xyz);');
  };
  m.customProgramCacheKey = () => 'planks';
  m.needsUpdate = true;
}

/**
 * A ballroom's floor: fans of polished marble between lines of brass, row upon row of them opening from the table toward
 * each of the four walls, `side` away, with a band of black along their foot.
 */
export function scallops(m: THREE.MeshStandardMaterial, stone: Scan, room: LitRoom, side: number) {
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
  const float R = 1.5, WEDGE = 0.2244;
  vec2 p = vAt.xz, px = dFdx(p), py = dFdy(p), a = abs(p);
  float w = max(length(vec2(length(px), length(py))) * 0.8, 1e-4);
  // Which wall this place looks toward, how far along it (u) and how near to it (v).
  bool eastWest = a.x > a.y;
  float u = eastWest ? p.y * sign(p.x) : -p.x * sign(p.y), v = max(a.x, a.y), in_ = ${side.toFixed(2)} - v;
  float row = floor(v / R), off = 0.5 * mod(row, 2.0), col = floor(u / (2.0 * R) - off + 0.5) + off;
  vec2 d = vec2(u - col * 2.0 * R, v - row * R);
  if (length(d) > R) {
    row += 1.0;
    off = 0.5 - off;
    col = floor(u / (2.0 * R) - off + 0.5) + off;
    d = vec2(u - col * 2.0 * R, v - row * R);
  }
  // d is where we are from the middle of the fan's arc; its ribs meet one radius below that.
  float rim = R - length(d), edge = min(rim, min(length(d + vec2(R)), length(d + vec2(-R, R))) - R);
  vec2 q = d + vec2(0.0, R);
  float s = length(q), k = atan(q.x, q.y) / WEDGE + 0.5, blade = floor(k), rib = (0.5 - abs(fract(k) - 0.5)) * WEDGE * s;
  vec2 id = vec2(col * 2.0 + (eastWest ? 40.0 : 90.0) + sign(eastWest ? p.x : p.y) * 13.0, row);
  // Every piece has its own cut of the stone.
  float part = rim < 0.24 ? 9.0 : s < 0.98 ? 11.0 : blade;
  if (in_ < 1.3) { id = vec2(floor(u / 2.4) + (eastWest ? 40.0 : 90.0), 77.0 + sign(eastWest ? p.x : p.y)); part = 3.0; }
  float h = hash1(id * 1.7 + part * 5.3), ang = h * 6.2831853;
  mat2 T = mat2(cos(ang), sin(ang), -sin(ang), cos(ang));
  vec4 slab = textureGrad(uStone, T * p / ${stone.units.toFixed(2)} + hash2(id + part * 3.1) * 7.0, T * px / ${stone.units.toFixed(2)}, T * py / ${stone.units.toFixed(2)});
  float tone = dot(slab.rgb, vec3(0.2126, 0.7152, 0.0722)) / 0.044;
  const vec3 BLACK = vec3(0.030, 0.027, 0.029), PLUM = vec3(0.044, 0.030, 0.066), SMOKE = vec3(0.080, 0.056, 0.040), GOLD = vec3(0.40, 0.25, 0.085);
  // Blades of black and plum by turns, one shade where they are finer than a pixel.
  float odd = mod(blade, 2.0), fine = smoothstep(0.3, 0.9, w / (WEDGE * max(s, 0.5)));
  vec3 c = mix(mix(BLACK, PLUM, odd), mix(BLACK, PLUM, 0.5), fine);
  c = mix(c, SMOKE, max(within(rim - 0.24, w), within(s - 0.98, w)));
  if (in_ < 1.3) c = BLACK;
  c = c * (0.62 + 0.38 * min(tone, 3.0)) * (0.88 + 0.24 * h) + vec3(0.17, 0.12, 0.07) * smoothstep(1.7, 4.2, tone) * 0.35;
  float line = max(ruled(edge, 0.017, w), max(ruled(rim - 0.24, 0.008, w), ruled(s - 0.98, 0.008, w)));
  line = max(line, ruled(rib, 0.005, w) * step(0.98, s) * step(0.24, rim));
  line = max(line, ruled((a.x - a.y) * 0.70710678, 0.022, w));
  if (in_ < 1.3) line = 0.0;
  line = max(line, max(ruled(in_ - 1.3, 0.030, w), ruled(in_ - 1.08, 0.012, w)));
  c = mix(c, GOLD, line);
  diffuseColor.rgb *= c;
  slabRough = mix(clamp(slab.a * (0.9 + 0.9 * hash1(id + part)) + 0.035, 0.08, 1.0), 0.30, line);
  vec2 tip = (hash2(id + part * 7.0) - 0.5) * 0.005;
  slabN = normalize(vec3(tip.x, 1.0, tip.y));
}`,
      )
      .replace('#include <roughnessmap_fragment>', 'float roughnessFactor = slabRough * roughness;')
      .replace('#include <normal_fragment_maps>', 'normal = normalize((viewMatrix * vec4(slabN, 0.0)).xyz);');
  };
  m.customProgramCacheKey = () => 'scallops';
  m.needsUpdate = true;
}

/** Each lit room's own floor, and its colour from afar, which is all that anything polished mirrors of it. */
/**
 * Travertine sawn along its bed, in long honed slabs that run toward the sea, half a slab on from lane to lane. The joints
 * are hairlines; what tells one slab from the next is where in the block it was cut.
 */
export function sawn(m: THREE.MeshStandardMaterial, stone: Scan, room: LitRoom) {
  const U = stone.units.toFixed(2);
  m.onBeforeCompile = (shader) => {
    shared(shader, room);
    Object.assign(shader.uniforms, { uStone: { value: stone.color } });
    shader.fragmentShader = shader.fragmentShader
      .replace('void main() {', 'uniform sampler2D uStone;\nfloat slabRough;\nvec3 slabN;\nvoid main() {')
      .replace(
        '#include <map_fragment>',
        /* glsl */ `{
  const float WIDE = 2.4, LONG = 4.8;
  vec2 p = vAt.xz, px = dFdx(p), py = dFdy(p);
  float w = max(length(vec2(length(px), length(py))) * 0.75, 1e-4);
  // One lane lies under the middle of the table.
  float lane = floor(p.x / WIDE + 0.5), fa = p.x - (lane - 0.5) * WIDE;
  float z = p.y + 0.5 * LONG * mod(lane, 2.0), n = floor(z / LONG), fb = z - n * LONG;
  vec2 id = vec2(lane, n);
  float flip = hash1(id + 5.0) < 0.5 ? -1.0 : 1.0;
  vec2 uv = p.yx / ${U} * flip + hash2(id + 17.0) * 9.0, gx = px.yx / ${U} * flip, gy = py.yx / ${U} * flip;
  vec4 s = textureGrad(uStone, uv, gx, gy);
  vec3 c = (vec3(0.250, 0.219, 0.184) + s.rgb * 0.46) * mix(0.93, 1.06, hash1(id + 3.0)) * mix(vec3(1.02, 1.0, 0.97), vec3(0.98, 1.0, 1.03), hash1(id + 9.0));
  float e1 = min(fa, WIDE - fa), e2 = min(fb, LONG - fb), e = min(e1, e2);
  float joint = clamp((0.008 - e) / max(w, 0.004) + 0.5, 0.0, 1.0) * min(1.0, 0.016 / w + 0.10);
  c = mix(c, vec3(0.115, 0.092, 0.070), joint * 0.85);
  diffuseColor.rgb *= c;
  vec2 k = p;
${worn(5.2)}
  slabRough = clamp(0.21 + 0.12 * worn + 0.20 * (s.a - 0.3) + 0.5 * joint, 0.10, 1.0);
  float ease = (1.0 - smoothstep(0.0, 0.03, e)) * (1.0 - smoothstep(0.01, 0.05, w));
  vec2 away = e1 < e2 ? vec2(fa < WIDE * 0.5 ? -1.0 : 1.0, 0.0) : vec2(0.0, fb < LONG * 0.5 ? -1.0 : 1.0);
  vec2 tip = (hash2(id + 29.0) - 0.5) * 0.004 + away * ease * 0.28;
  slabN = normalize(vec3(tip.x, 1.0, tip.y));
}`,
      )
      .replace('#include <roughnessmap_fragment>', 'float roughnessFactor = slabRough * roughness;')
      .replace('#include <normal_fragment_maps>', 'normal = normalize((viewMatrix * vec4(slabN, 0.0)).xyz);');
  };
  m.customProgramCacheKey = () => 'sawn';
  m.needsUpdate = true;
}

/** The three open sides of the pavilion in Kyoto as its floor mirrors them, where each ray leaves the house. */
const GARDEN = /* glsl */ `uniform sampler2D uView;
uniform vec4 uWay;
uniform vec4 uPart;
vec3 garden(vec3 at, vec3 r, float rough, vec3 inside) {
  const float SIDE = 18.0, HEAD = 6.6;
  if (r.y < 0.002) return inside;
  vec2 d = vec2(abs(r.x) < 1e-4 ? 1e-4 : r.x, abs(r.z) < 1e-4 ? 1e-4 : r.z);
  vec2 t = max((sign(d) * SIDE - at.xz) / d, 0.0);
  bool across = t.x < t.y;
  if (!across && d.y > 0.0) return inside;
  float q = min(t.x, t.y), s = 0.02 + 1.6 * rough * rough * q;
  vec3 h = at + r * q;
  float u = across ? h.z : h.x;
  float open = 1.0 - smoothstep(HEAD - s, HEAD + s, h.y);
  float post = q > 0.01 ? smoothstep(0.31 - s, 0.31 + s, min(abs(abs(u) - 6.0), abs(abs(u) - 18.0))) : 1.0;
  // Where that ray meets the picture of what lies outside.
  float a = dot(r.xz, r.xz), b = dot(at.xz, r.xz);
  vec3 f = at + r * ((-b + sqrt(max(b * b - a * (dot(at.xz, at.xz) - uWay.x * uWay.x), 0.0))) / a);
  vec2 p = vec2(0.5 + 0.5 * atan(f.x, -f.z) / uWay.y, (f.y - uWay.z) / uWay.w);
  p = mix(uPart.xy, uPart.zw, clamp(p, 0.006, 0.994));
  p.y = 1.0 - p.y;
  // Polish draws it out a little toward whoever looks.
  float o = 0.0012 + 0.05 * rough * rough, l = 14.0 * rough * rough;
  vec3 c = textureLod(uView, p, l).rgb * 0.4 + (textureLod(uView, p + vec2(0.0, o), l).rgb + textureLod(uView, p - vec2(0.0, o), l).rgb) * 0.3;
  if (across && d.x < 0.0 && u > 6.0) c = vec3(0.34, 0.27, 0.16) * smoothstep(-0.35, 0.0, h.y);
  if (!across) {
    // The rail along the edge of the stage.
    vec3 e = at + r * ((-21.26 - at.z) / d.y);
    float k = 0.012 + 1.6 * rough * rough * (q + 3.3), y = e.y + 1.6;
    float bar = max(max(1.0 - smoothstep(0.065 - k, 0.065 + k, abs(y - 0.345)), 1.0 - smoothstep(0.055 - k, 0.055 + k, abs(y - 0.855))), 1.0 - smoothstep(0.075 - k, 0.075 + k, abs(y - 1.30)));
    bar = max(bar, (1.0 - smoothstep(0.13 - k, 0.13 + k, abs(mod(e.x + 3.0, 6.0) - 3.0))) * step(y, 2.2));
    c = mix(c, vec3(0.045, 0.024, 0.014), bar * 0.9 * step(e.z, -21.2) * step(-21.3, e.z));
  }
  return mix(inside, mix(vec3(0.030, 0.016, 0.010), c * 1.9, post), open);
}
`;

/**
 * Cedar boards rubbed for so long that they have gone nearly black, and mirror the garden. They run toward the valley; a
 * border of them follows the three open sides.
 */
export function polished(m: THREE.MeshStandardMaterial, wood: Scan, room: LitRoom) {
  const U = wood.units.toFixed(2);
  const [r, wide, foot, top, ...place] = room.beyond!.at;
  m.onBeforeCompile = (shader) => {
    shared(shader, room);
    Object.assign(shader.uniforms, { uWood: { value: wood.color }, uLean: { value: wood.lean }, uView: { value: room.beyond!.map }, uWay: { value: new THREE.Vector4(r, wide, foot, top - foot) }, uPart: { value: new THREE.Vector4(...place) } });
    const swap = (from: string, to: string) => {
      if (!shader.fragmentShader.includes(from)) throw new Error(`the floor's shader has no ${from}`);
      shader.fragmentShader = shader.fragmentShader.replace(from, to);
    };
    swap('float hash1(vec2 p)', `${GARDEN}float hash1(vec2 p)`);
    swap('float a = max(dot(reflectVec.xz', 'vec3 straight = reflectVec;\n\t\t\tfloat a = max(dot(reflectVec.xz');
    swap('vec4 envMapColor = textureCubeUV( envMap, reflectVec, roughness );', 'vec4 envMapColor = textureCubeUV( envMap, reflectVec, roughness );\n\t\t\tenvMapColor.rgb = garden(vAt, straight, roughness, envMapColor.rgb);');
    shader.fragmentShader = shader.fragmentShader
      .replace('void main() {', 'uniform sampler2D uWood;\nuniform sampler2D uLean;\nfloat boardRough;\nvec3 boardN;\nvoid main() {')
      .replace(
        '#include <map_fragment>',
        /* glsl */ `{
  const float WIDE = 1.2, LONG = 9.0;
  vec2 p = vAt.xz, px = dFdx(p), py = dFdy(p);
  float w = max(length(vec2(length(px), length(py))) * 0.75, 1e-4);
  // Past the pillars the boards lie along the edge; before you they turn to do it.
  bool turned = p.y < -18.0 && abs(p.x) < -p.y;
  if (turned) { p = p.yx; px = px.yx; py = py.yx; }
  float lane = floor(p.x / WIDE), fa = p.x - lane * WIDE;
  float z = p.y + LONG * hash1(vec2(lane, 7.0)), n = floor(z / LONG), fb = z - n * LONG;
  vec2 id = vec2(lane + (turned ? 60.0 : 0.0), n);
  float flip = hash1(id + 5.0) < 0.5 ? -1.0 : 1.0;
  vec2 uv = p.yx / ${U} * flip + hash2(id + 17.0) * 9.0, gx = px.yx / ${U} * flip, gy = py.yx / ${U} * flip;
  vec4 s = textureGrad(uWood, uv, gx, gy);
  vec2 lean = (textureGrad(uLean, uv, gx, gy).rg * 2.0 - 1.0) * flip;
  float e1 = min(fa, WIDE - fa), e2 = min(fb, LONG - fb), e = min(e1, e2);
  float seam = clamp((0.007 - e) / max(w, 0.004) + 0.5, 0.0, 1.0) * min(1.0, 0.014 / w + 0.12);
  // The grain shows through the polish, its dark lines most.
  vec3 c = vec3(0.058, 0.029, 0.018) * (0.30 + 1.05 * s.g) * mix(0.78, 1.22, hash1(id + 3.0)) * mix(vec3(1.08, 0.98, 0.90), vec3(0.94, 1.0, 1.04), hash1(id + 9.0));
  diffuseColor.rgb *= c * (1.0 - 0.75 * seam);
  vec2 k = vAt.xz;
${worn(4.6)}
  boardRough = clamp(0.075 + 0.085 * worn * worn + 0.10 * (s.a - 0.42) + 0.5 * seam, 0.05, 1.0);
  float ease = (1.0 - smoothstep(0.0, 0.035, e)) * (1.0 - smoothstep(0.01, 0.05, w));
  vec2 away = e1 < e2 ? vec2(fa < WIDE * 0.5 ? -1.0 : 1.0, 0.0) : vec2(0.0, fb < LONG * 0.5 ? -1.0 : 1.0);
  // Each lies a hair out of level, and is hollowed a little across.
  vec2 tip = (hash2(id + 29.0) - 0.5) * 0.008 + away * ease * 0.22 + vec2((fa / WIDE - 0.5) * 0.010, 0.0) + vec2(lean.y, lean.x) * 0.018;
  if (turned) tip = tip.yx;
  boardN = normalize(vec3(tip.x, 1.0, tip.y));
}`,
      )
      .replace('#include <roughnessmap_fragment>', 'float roughnessFactor = boardRough * roughness;')
      .replace('#include <normal_fragment_maps>', 'normal = normalize((viewMatrix * vec4(boardN, 0.0)).xyz);');
  };
  m.customProgramCacheKey = () => 'polished';
  m.needsUpdate = true;
}

/** What the floor of the great hall mirrors beside its walls: the open doors with the court in them, the papered windows to either side, and the columns. */
const HALL = /* glsl */ `uniform sampler2D uView;
uniform vec4 uWay;
uniform vec4 uPart;
vec3 hall(vec3 at, vec3 r, float rough, vec3 inside) {
  if (r.y < 0.002) return inside;
  vec3 c = inside;
  float far = 60.0;
  if (r.z > 1e-4 && at.z < 18.0) {
    float q = (18.0 - at.z) / r.z, s = 0.02 + 1.7 * rough * rough * q;
    vec3 h = at + r * q;
    float x = abs(h.x);
    if (x < 24.5 && h.y < 12.6) {
      far = q;
      c = mix(vec3(0.085, 0.018, 0.012), inside, smoothstep(8.4 - s, 8.4 + s, h.y));
      float paper = smoothstep(6.95 - s, 6.95 + s, x) * (1.0 - smoothstep(17.2 - s, 17.2 + s, x)) * smoothstep(1.9 - s, 1.9 + s, h.y) * (1.0 - smoothstep(8.1 - s, 8.1 + s, h.y));
      c = mix(c, vec3(0.62, 0.50, 0.36), paper * 0.8);
      float open = (1.0 - smoothstep(5.45 - s, 5.45 + s, x)) * (1.0 - smoothstep(8.1 - s, 8.1 + s, h.y));
      if (open > 0.001) {
        // Where that ray meets the picture of the court.
        float a = dot(r.xz, r.xz), b = dot(at.xz, r.xz);
        vec3 f = at + r * ((-b + sqrt(max(b * b - a * (dot(at.xz, at.xz) - uWay.x * uWay.x), 0.0))) / a);
        vec2 p = vec2(0.5 + 0.5 * atan(-f.x, f.z) / uWay.y, (f.y - uWay.z) / uWay.w);
        p = mix(uPart.xy, uPart.zw, clamp(p, 0.01, 0.99));
        p.y = 1.0 - p.y;
        float o = 0.0012 + 0.05 * rough * rough, l = 14.0 * rough * rough;
        vec3 v = textureLod(uView, p, l).rgb * 0.4 + (textureLod(uView, p + vec2(0.0, o), l).rgb + textureLod(uView, p - vec2(0.0, o), l).rgb) * 0.3;
        c = mix(c, v * 1.7, open);
      }
    }
  }
  // The columns: the nearest that the ray passes, round and lacquered, gold beside the throne.
  vec2 d = normalize(r.xz);
  float k = length(r.xz);
  vec2 g = abs(at.xz);
  for (int i = 0; i < 7; i++) {
    vec2 m = i < 4 ? vec2(d.x > 0.0 ? 18.0 : -18.0, i == 0 ? -18.0 : i == 1 ? -6.5 : i == 2 ? 6.5 : 18.0) : i < 6 ? vec2(i == 4 ? -1.0 : 1.0, d.y > 0.0 ? 1.0 : -1.0) * vec2(d.y > 0.0 ? 6.2 : 9.6, 18.0) : vec2(d.x > 0.0 ? 9.6 : -9.6, -27.5);
    vec2 e = m - at.xz;
    float t = dot(e, d), side = d.x * e.y - d.y * e.x;
    bool gilt = m.y < -10.0 && abs(m.x) < 10.0;
    float rc = gilt ? 0.85 : 0.78, q = t / k, y = at.y + r.y * q, s = 0.015 + 1.2 * rough * rough * q;
    if (t < 0.0 || q > far + 0.5 || y > (gilt ? 10.3 : 8.6)) continue;
    // Its marble foot stands wider.
    rc = mix(1.12, rc, smoothstep(-1.35, -1.05, y));
    float hit = 1.0 - smoothstep(rc - s, rc + s, abs(side));
    float turn = clamp(side / rc, -1.0, 1.0);
    vec3 body = y < -1.15 ? vec3(0.55, 0.50, 0.44) : gilt ? vec3(0.46, 0.27, 0.075) : vec3(0.200, 0.022, 0.012);
    body *= 0.45 + 0.75 * sqrt(max(1.0 - turn * turn, 0.0)) + 0.35 * exp(-pow((turn + 0.45) * 5.0, 2.0));
    c = mix(c, body, hit);
  }
  return c;
}
`;

/** The bricks of the palace, called golden for what they cost: clay from Suzhou, ground for a year, fired for four months, soaked in tung oil, and dark as slate. */
export function goldBrick(m: THREE.MeshStandardMaterial, clay: Scan, room: LitRoom) {
  const U = clay.units.toFixed(2);
  const [r, wide, foot, top, ...place] = room.beyond!.at;
  m.onBeforeCompile = (shader) => {
    shared(shader, room);
    Object.assign(shader.uniforms, { uClay: { value: clay.color }, uView: { value: room.beyond!.map }, uWay: { value: new THREE.Vector4(r, wide, foot, top - foot) }, uPart: { value: new THREE.Vector4(...place) } });
    const swap = (from: string, to: string) => {
      if (!shader.fragmentShader.includes(from)) throw new Error(`the floor's shader has no ${from}`);
      shader.fragmentShader = shader.fragmentShader.replace(from, to);
    };
    swap('float hash1(vec2 p)', `${HALL}float hash1(vec2 p)`);
    swap('float a = max(dot(reflectVec.xz', 'vec3 straight = reflectVec;\n\t\t\tfloat a = max(dot(reflectVec.xz');
    swap('vec4 envMapColor = textureCubeUV( envMap, reflectVec, roughness );', 'vec4 envMapColor = textureCubeUV( envMap, reflectVec, roughness );\n\t\t\tenvMapColor.rgb = hall(vAt, straight, roughness, envMapColor.rgb) * 1.8;');
    shader.fragmentShader = shader.fragmentShader
      .replace('void main() {', 'uniform sampler2D uClay;\nfloat brickRough;\nvec3 brickN;\nvoid main() {')
      .replace(
        '#include <map_fragment>',
        /* glsl */ `{
  const float WIDE = 1.7;
  vec2 p = vAt.xz + 0.85, px = dFdx(p), py = dFdy(p);
  float w = max(length(vec2(length(px), length(py))) * 0.75, 1e-4);
  vec2 id = floor(p / WIDE), f = p - id * WIDE, e2 = min(f, WIDE - f);
  float e = min(e2.x, e2.y), turn = hash1(id + 5.0) < 0.5 ? -1.0 : 1.0;
  vec4 s = textureGrad(uClay, p * turn / ${U} + hash2(id + 17.0) * 7.0, px * turn / ${U}, py * turn / ${U});
  float cloud = textureLod(uClay, p / 13.0 + 0.3, 4.0).g;
  // No two came out of the kiln alike: some bluer, some browner, a few paler.
  vec3 c = mix(vec3(0.047, 0.051, 0.056), vec3(0.057, 0.054, 0.050), hash1(id + 3.0)) * mix(0.88, 1.14, hash1(id + 9.0)) * (0.62 + 0.62 * s.g) * (0.80 + 0.34 * cloud);
  float joint = clamp((0.008 - e) / max(w, 0.004) + 0.5, 0.0, 1.0) * min(1.0, 0.016 / w + 0.10);
  c = mix(c, vec3(0.016, 0.014, 0.012), joint * 0.9);
  diffuseColor.rgb *= c;
  vec2 k = vAt.xz;
${worn(4.2)}
  brickRough = clamp(0.105 + 0.085 * worn * worn + 0.16 * (s.a - 0.4) + 0.06 * hash1(id + 13.0) + 0.5 * joint, 0.07, 1.0);
  float ease = (1.0 - smoothstep(0.0, 0.035, e)) * (1.0 - smoothstep(0.01, 0.05, w));
  vec2 away = e2.x < e2.y ? vec2(f.x < WIDE * 0.5 ? -1.0 : 1.0, 0.0) : vec2(0.0, f.y < WIDE * 0.5 ? -1.0 : 1.0);
  // Laid by hand: each a hair out of level, and a little hollow from three hundred years of feet.
  vec2 tip = (hash2(id + 29.0) - 0.5) * 0.007 + away * ease * 0.24 + (f / WIDE - 0.5) * 0.007;
  brickN = normalize(vec3(tip.x, 1.0, tip.y));
}`,
      )
      .replace('#include <roughnessmap_fragment>', 'float roughnessFactor = brickRough * roughness;')
      .replace('#include <normal_fragment_maps>', 'normal = normalize((viewMatrix * vec4(brickN, 0.0)).xyz);');
  };
  m.customProgramCacheKey = () => 'goldbrick';
  m.needsUpdate = true;
}

const FLOORS: Record<string, { lay: (m: THREE.MeshStandardMaterial, room: LitRoom) => void; tone: string }> = {
  'private-club': { lay: (m, room) => parquet(m, room.scans.get('walnut')!, room), tone: SCANS.walnut.mean },
  jaipur: { lay: (m, room) => inlaid(m, room.scans.get('pale')!, room, [18, 21.567]), tone: '#cdb8a2' },
  'hk-teahouse': { lay: (m, room) => mosaic(m, room.floor.plan!.map, room.floor.plan!.half, room), tone: '#a49b7e' },
  'tokyo-janso': { lay: (m, room) => lino(m, room.floor.plan!.map, room.floor.plan!.half, room), tone: '#3e4c42' },
  'al-fahidi-majlis': { lay: (m, room) => slabs(m, room.scans.get('coral')!, room), tone: '#bfa888' },
  tokyo: { lay: (m, room) => tatami(m, room.scans.get('tatami')!, room, 18.4, 18), tone: '#9c8c58' },
  taipei: { lay: (m, room) => clay(m, room.scans.get('plaster')!, room, 17.96), tone: '#7c4632' },
  dubai: { lay: (m, room) => zellige(m, room.scans.get('pale')!, room), tone: '#8d8069' },
  'new-york': { lay: (m, room) => planks(m, room.scans.get('timber')!, room), tone: '#4c3221' },
  shanghai: { lay: (m, room) => scallops(m, room.scans.get('marble')!, room, 18), tone: '#33211f' },
  'modern-luxury': { lay: (m, room) => sawn(m, room.scans.get('travertine')!, room), tone: '#9a8f82' },
  kyoto: { lay: (m, room) => polished(m, room.scans.get('timber')!, room), tone: '#4d3223' },
  imperial: { lay: (m, room) => goldBrick(m, room.scans.get('plaster')!, room), tone: '#3b3c3e' },
};
const floorOf = (room: LitRoom) => FLOORS[room.id] ?? FLOORS['private-club'];
export const layFloor = (m: THREE.MeshStandardMaterial, room: LitRoom) => floorOf(room).lay(m, room);
export const floorTone = (room: LitRoom) => floorOf(room).tone;

/** Wool and silk: `plan` holds one colour for every knot of the rug, `half` its half width in the world. */
export function knotted(m: THREE.MeshStandardMaterial, plan: THREE.Texture, room: LitRoom, half: number) {
  const n = (plan.image as { width: number }).width;
  m.onBeforeCompile = (shader) => {
    shared(shader, room, false);
    Object.assign(shader.uniforms, { uPlan: { value: plan } });
    shader.fragmentShader = shader.fragmentShader
      .replace('void main() {', 'uniform sampler2D uPlan;\nvec3 pileN;\nvoid main() {')
      .replace(
        '#include <map_fragment>',
        /* glsl */ `{
${planned(n, half)}
  float near = 1.0 - smoothstep(0.35, 0.9, max(w.x, w.y));
  // The pile leans one way, so each tuft has a lit head and a shaded root.
  float tuft = 1.0 - smoothstep(0.1, 0.62, length(f * vec2(1.0, 0.86) - vec2(0.0, -0.1)));
  c *= mix(1.0, (0.62 + 0.62 * tuft) * (0.9 + 0.2 * hash1(id)), near);
  // Older and newer dye lots, and the way feet have brushed it.
  float band = hash1(vec2(floor(k.y / 23.0), 3.0)) * 0.6 + hash1(vec2(floor(k.y / 61.0), 8.0)) * 0.4;
  c *= 0.94 + 0.12 * band;
  diffuseColor.rgb *= c;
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
