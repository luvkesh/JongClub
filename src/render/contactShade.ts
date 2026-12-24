// The soft dark where a tile meets the cloth. The lamp's own shadow is too coarse and too sharp-edged to show it,
// and without it tiles seem to float. One small card under every tile that rests on the felt, or is about to, all in
// one draw: it only ever darkens what is under it.

import * as THREE from 'three';
import { TD, TH, TW } from './tileShape';

const REACH = 0.17;

const VERT = /* glsl */ `
attribute vec4 at;
attribute vec4 box;
varying vec2 vP;
varying vec3 vBox;
void main() {
  // at: place on the cloth and how it is turned; box: half its size, how close it lies, corner radius.
  vec2 p = position.xy * (box.xy + ${REACH.toFixed(2)});
  vP = p;
  vBox = vec3(box.xy, box.z);
  vec2 q = vec2(p.x * at.z - p.y * at.w, p.x * at.w + p.y * at.z);
  gl_Position = projectionMatrix * modelViewMatrix * vec4(at.x + q.x, 0.0, at.y + q.y, 1.0);
}`;

const FRAG = /* glsl */ `
varying vec2 vP;
varying vec3 vBox;
void main() {
  const float R = 0.045;
  vec2 q = abs(vP) - vBox.xy + R;
  float d = length(max(q, 0.0)) + min(max(q.x, q.y), 0.0) - R;
  float edge = 1.0 - smoothstep(0.6, 1.0, max(d, 0.0) / ${REACH.toFixed(2)});
  float s = (0.42 * exp(-max(d, 0.0) / 0.024) + 0.26 * exp(-max(d, 0.0) / 0.075)) * edge * vBox.z;
  gl_FragColor = vec4(vec3(1.0 - s) + vec3(0.0, 0.02, 0.012) * s, 1.0);
}`;

export class ContactShade {
  readonly mesh: THREE.Mesh<THREE.InstancedBufferGeometry, THREE.ShaderMaterial>;
  private at: THREE.InstancedBufferAttribute;
  private box: THREE.InstancedBufferAttribute;
  private n = 0;

  /** `y` is the cloth's height, `half` half its width. */
  constructor(
    private y: number,
    private half: number,
    private max = 200,
  ) {
    const g = new THREE.InstancedBufferGeometry();
    g.setAttribute('position', new THREE.Float32BufferAttribute([-1, -1, 0, 1, -1, 0, 1, 1, 0, -1, 1, 0], 3));
    g.setIndex([0, 2, 1, 0, 3, 2]);
    this.at = new THREE.InstancedBufferAttribute(new Float32Array(max * 4), 4);
    this.box = new THREE.InstancedBufferAttribute(new Float32Array(max * 4), 4);
    for (const a of [this.at, this.box]) a.setUsage(THREE.DynamicDrawUsage);
    g.setAttribute('at', this.at);
    g.setAttribute('box', this.box);
    g.instanceCount = 0;
    const m = new THREE.ShaderMaterial({ vertexShader: VERT, fragmentShader: FRAG, transparent: true, depthWrite: false, blending: THREE.MultiplyBlending, side: THREE.DoubleSide });
    this.mesh = new THREE.Mesh(g, m);
    this.mesh.frustumCulled = false;
    this.mesh.position.y = y + 0.0025;
    this.mesh.renderOrder = 1;
  }

  begin() {
    this.n = 0;
  }

  /** A block `w` wide and `d` deep lying at (x, z), turned by `cos` and `sin`. */
  put(x: number, z: number, cos: number, sin: number, w: number, d: number, k = 1) {
    if (this.n >= this.max) return;
    this.at.setXYZW(this.n, x, z, cos, sin);
    this.box.setXYZW(this.n, w / 2, d / 2, k, 0);
    this.n++;
  }

  /** A tile by its matrix: lying, standing on edge, or in the air, where its shade fades. */
  tile(m: THREE.Matrix4) {
    const e = m.elements;
    if (Math.abs(e[12]) > this.half || Math.abs(e[14]) > this.half) return;
    const s = Math.hypot(e[0], e[1], e[2]);
    // How far down the block reaches from its middle, and which way up it is.
    const down = 0.5 * (Math.abs(e[1]) * TW + Math.abs(e[5]) * TH + Math.abs(e[9]) * TD);
    const gap = e[13] - down - this.y;
    if (gap > 0.3 || gap < -0.12) return;
    const up = [Math.abs(e[1]), Math.abs(e[5]), Math.abs(e[9])];
    const k = up.indexOf(Math.max(...up));
    if (up[k] < 0.8 * s) return;
    // The two sides that lie along the cloth.
    const [u, w, d] = k === 0 ? [8, TD, TH] : k === 1 ? [0, TW, TD] : [0, TW, TH];
    const l = Math.hypot(e[u], e[u + 2]) || 1;
    this.put(e[12], e[14], e[u] / l, e[u + 2] / l, w * s, d * s, 1 - Math.max(0, gap) / 0.3);
  }

  end() {
    const g = this.mesh.geometry;
    g.instanceCount = this.n;
    this.at.needsUpdate = this.box.needsUpdate = true;
    this.mesh.visible = this.n > 0;
  }
}
