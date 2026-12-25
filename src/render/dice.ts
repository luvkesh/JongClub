// The dice: cubes with soft corners, cut from the same stuff as the tiles in play. Their pips are drilled round and
// painted in the tiles' own inks, one and four in red as on Chinese dice.

import * as THREE from 'three';
import { RoundedBoxGeometry } from 'three/examples/jsm/geometries/RoundedBoxGeometry.js';
import { CARVED_LOOKS } from './carvedLooks';
import { BY_COLOUR, noLampInTops } from './polish';
import { TILE_WB } from './tileMaterials';
import { TD } from './tileShape';
import { STUFF_HEAD, stuffFunction, stuffNoise, type StuffName } from './tileStuff';

/** What lies on each side: +x, -x, +y, -y, +z, -z. Opposite sides make seven. */
export const SIDES = [2, 5, 1, 6, 3, 4] as const;

/** The turn that brings the side that counts `v` to the top. */
export function sideUp(v: number) {
  const s = SIDES.findIndex((n) => n === v);
  return new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3().setComponent(s >> 1, s & 1 ? -1 : 1), new THREE.Vector3(0, 1, 0));
}

/** How far the pips of a pair stand from the middle, and how wide a pip and the single one are, in halves of an edge. */
const OUT = 0.43,
  PIP = 0.165,
  ONE = 0.3;

const f = (v: number) => v.toFixed(5);

/** A die with edges `size` long. `which`: its number, so that no two are cut from one spot of the stone. */
export function dieGeometry(size: number, fine: number, which: number) {
  const g = new RoundedBoxGeometry(size, size, size, fine + 1, size * 0.19);
  g.deleteAttribute('uv');
  const n = g.attributes.position.count;
  const spot = [0.31 + which * 0.83, 1.7 - which * 0.47, 0.9 + which * 1.21];
  g.setAttribute('cutAt', new THREE.Float32BufferAttribute(Array.from({ length: n * 3 }, (_, i) => spot[i % 3]), 3));
  return g;
}

const FRAG = (stuff: StuffName) => /* glsl */ `{
  vec3 p = vIn, n = normalize(vInN), e = normalize(vViewPosition * normalMatrix), a = abs(p);
  float px = length(vec2(length(dFdx(p)), length(dFdy(p)))) * 0.7071;
  // Which side this is, and the spot on it: X and Y run along it, Z out of it.
  vec3 X, Y, Z;
  int v;
  if (a.x > max(a.y, a.z)) { Z = vec3(sign(p.x), 0.0, 0.0); X = vec3(0.0, 0.0, 1.0); Y = vec3(0.0, 1.0, 0.0); v = p.x > 0.0 ? ${SIDES[0]} : ${SIDES[1]}; }
  else if (a.y > a.z) { Z = vec3(0.0, sign(p.y), 0.0); X = vec3(1.0, 0.0, 0.0); Y = vec3(0.0, 0.0, 1.0); v = p.y > 0.0 ? ${SIDES[2]} : ${SIDES[3]}; }
  else { Z = vec3(0.0, 0.0, sign(p.z)); X = vec3(1.0, 0.0, 0.0); Y = vec3(0.0, 1.0, 0.0); v = p.z > 0.0 ? ${SIDES[4]} : ${SIDES[5]}; }
  vec2 q = vec2(dot(p, X), dot(p, Y)) / uHalf, eye = vec2(dot(e, X), dot(e, Y)) / max(dot(e, Z), 0.25);
  // The stuff, worked out in a block the size of a tile's.
  Skin skin = s_${stuff}(p * uToTile, vCutAt, e, n, uFace[0], uFace[1], uFace[2], px * uToTile, 0.6);
  float r = v == 1 ? ${f(ONE)} : ${f(PIP)};
  vec2 way = pip(q, v) / r;
  float far = length(way), soft = max(px / uHalf / r, 0.02), on = 1.0 - smoothstep(1.0 - soft, 1.0 + soft, far);
  // A round pit: the eye meets its floor a little further on.
  float deep = 0.42 * sqrt(max(0.0, 1.0 - far * far));
  vec2 seen = way - eye * deep;
  float at = min(length(seen), 1.0);
  vec2 dir = seen / max(length(seen), 1e-3);
  int who = v == 1 || v == 4 ? 1 : 0;
  vec3 paint = uPip[who];
  // Its wall falls away steeply at the edge, and the shade gathers there.
  vec2 lean = -dir * at * at * 1.15 * on;
  float shade = mix(1.0, 0.62, smoothstep(0.55, 1.0, at));
  // The edge itself is rubbed round, or set with a wire.
  float lip = smoothstep(1.0, 1.0 + soft, far) * (1.0 - smoothstep(1.06, 1.16 + soft, far));
  lean += way / max(far, 1e-3) * lip * 0.35 * (1.0 - smoothstep(0.05, 0.2, soft));
  vec3 c = mix(skin.c, paint * shade, on);
  dieMetal = mix(skin.metal, uPipMetal[who], on);
  dieRough = mix(skin.rough, mix(0.4, 0.28, uPipMetal[who]), on);
  dieCoat = mix(skin.coat, 0.25, on);
  float wire = uRing.w * lip;
  c = mix(c, uRing.rgb, wire);
  dieMetal = mix(dieMetal, 0.75, wire);
  dieRough = mix(dieRough, 0.3, wire);
  dieBend = skin.bend * (1.0 - on) + X * lean.x + Y * lean.y;
  dieGlow = c * uLift * mix(skin.glow, 0.7, on);
  diffuseColor.rgb *= c;
}`;

/** The material of the dice, cut from whatever the tiles are. */
export class DiceFinish {
  readonly material: THREE.MeshPhysicalMaterial;
  private stuff: StuffName = 'ivory';
  private u;

  constructor(lowTier: boolean, size: number) {
    const m = (this.material = new THREE.MeshPhysicalMaterial({ metalness: 0, clearcoat: lowTier ? 0 : 0.8, clearcoatRoughness: 0.08, envMapIntensity: 0.85 }));
    m.color = TILE_WB;
    const three = () => [new THREE.Color(), new THREE.Color(), new THREE.Color()];
    const u = (this.u = {
      uNoise: { value: stuffNoise() },
      uFace: { value: three() },
      uPip: { value: [new THREE.Color(), new THREE.Color()] },
      uPipMetal: { value: [0, 0] },
      /** The wire round each pip: its colour, and whether there is one. */
      uRing: { value: new THREE.Vector4() },
      uLift: { value: 0.4 },
      uHalf: { value: size / 2 },
      uToTile: { value: TD / size },
    });
    m.onBeforeCompile = (sh) => {
      Object.assign(sh.uniforms, u);
      sh.vertexShader = sh.vertexShader
        .replace('#include <common>', '#include <common>\nattribute vec3 cutAt;\nvarying vec3 vIn;\nvarying vec3 vInN;\nvarying vec3 vCutAt;')
        .replace('#include <begin_vertex>', '#include <begin_vertex>\nvIn = position;\nvInN = normal;\nvCutAt = cutAt;');
      sh.fragmentShader = sh.fragmentShader
        .replace(
          '#include <common>',
          /* glsl */ `#include <common>
varying vec3 vIn;
varying vec3 vInN;
varying vec3 vCutAt;
uniform mat3 normalMatrix;
uniform vec3 uFace[3];
uniform vec3 uPip[2];
uniform float uPipMetal[2];
uniform vec4 uRing;
uniform float uLift;
uniform float uHalf;
uniform float uToTile;
float dieRough, dieMetal, dieCoat;
vec3 dieBend, dieGlow;
${STUFF_HEAD}${stuffFunction(this.stuff)}
// The way from the middle of the nearest pip to q, on a side that counts v.
vec2 pip(vec2 q, int v) {
  vec2 s = v >= 4 ? vec2(q.x < 0.0 ? -1.0 : 1.0, q.y < 0.0 ? -1.0 : 1.0) : vec2(v >= 2 && q.x + q.y < 0.0 ? -1.0 : 1.0);
  vec2 k = q * s, d = v == 1 ? k : k - ${f(OUT)};
  if ((v == 3 || v == 5) && dot(k, k) < dot(d, d)) d = k;
  if (v == 6 && k.y < ${f(OUT / 2)}) d = k - vec2(${f(OUT)}, 0.0);
  return d * s;
}`,
        )
        .replace('#include <map_fragment>', FRAG(this.stuff))
        .replace('#include <roughnessmap_fragment>', 'float roughnessFactor = clamp(dieRough, 0.05, 1.0);')
        .replace('#include <metalnessmap_fragment>', 'float metalnessFactor = dieMetal;')
        .replace('#include <normal_fragment_maps>', 'normal = normalize(normal + normalMatrix * dieBend);')
        .replace('#include <emissivemap_fragment>', '#include <emissivemap_fragment>\ntotalEmissiveRadiance += dieGlow;')
        .replace('#include <lights_fragment_maps>', noLampInTops('dieMetal', BY_COLOUR))
        .replace('#include <lights_physical_fragment>', '#include <lights_physical_fragment>\n#ifdef USE_CLEARCOAT\nmaterial.clearcoat *= dieCoat;\n#endif');
    };
    m.customProgramCacheKey = () => `die-${this.stuff}`;
    this.wear('classic-ivory');
  }

  /** Cuts them from the stuff of a tile set's faces. */
  wear(setId: string) {
    const look = CARVED_LOOKS[setId] ?? CARVED_LOOKS['classic-ivory'];
    const face = look.face ?? { stuff: 'ivory' as const, c: [look.body, look.body, look.body] as const };
    face.c.forEach((c, i) => this.u.uFace.value[i].set(c));
    this.u.uPip.value[0].set(look.inks[0]);
    this.u.uPip.value[1].set(look.inks[1]);
    this.u.uPipMetal.value = [0, 1].map((i) => (look.metal?.[i] ?? 0) * 0.8);
    const ring = new THREE.Color(look.wire ?? '#000000');
    this.u.uRing.value.set(ring.r, ring.g, ring.b, look.wire ? 1 : 0);
    this.u.uLift.value = 0.45 * (look.lift ?? 1);
    if (this.stuff !== face.stuff) {
      this.stuff = face.stuff;
      this.material.needsUpdate = true;
    }
  }
}
