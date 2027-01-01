// The people in the films: who sits where, and what each of them does (shot.ts). Everything follows from the film's own time and
// from nothing else, so several workers can shoot parts of one film, and a film that goes round ends as it began.
import * as THREE from 'three';
import { LOOKS } from '../../../src/club/looks';
import { CAST } from '../../../src/cosmetics/cast';
import { seatFigure } from '../../../src/render/everyone';
import { TableRenderer } from '../../../src/render/table3d';

/** From `t` seconds on somebody looks at this: the camera ('me'), their own row of tiles ('row'), or a place; and is as glad as `joy` says (0 to 1). */
export interface Cue {
  t: number;
  at: 'me' | 'row' | (() => THREE.Vector3 | null | undefined);
  joy?: number;
}

const clamp = THREE.MathUtils.clamp;
const ROW = new THREE.Vector3(0.05, -0.24, 0.44);
/** What is left to go `t` seconds after something has begun to move that comes to rest as a body does. */
const settle = (t: number, quick: number) => (t <= 0 ? 0 : 1 - (1 + quick * t) * Math.exp(-quick * t));
const jump = (t: number) => clamp((t + 0.05) / 0.08, 0, 1);
const dice = (n: number) => ((Math.sin(n * 127.1 + 11.7) * 43758.5453) % 1 + 1) % 1;
const angles = new THREE.Euler(), turn = new THREE.Matrix4(), look = new THREE.Vector2();

/** Somebody at the table. The figure is the game's own (src/render/people.ts); only what moves it is ours. */
export class Sitter {
  cues: Cue[] = [{ t: -9, at: 'row' }];
  blinks: number[] = [];
  nods: number[] = [];
  /** Seconds to a breath, and after how many seconds all of it begins again (0: it does not). */
  breath = 4.1;
  round = 0;
  constructor(readonly f: any, private seed: number) {}

  /** As they are `t` seconds into what they do, for a camera at `me`. */
  act(t: number, me: THREE.Vector3) {
    const f = this.f, u = f.u, s = this.seed;
    // Each thing in turn takes over from the one before: eyes at once, the head more slowly, a smile slower still.
    let yaw = 0, pitch = 0, joy = 0;
    const eyes = new THREE.Vector3();
    this.cues.forEach((c, i) => {
      const to = c.at === 'me' ? me : c.at === 'row' ? null : c.at();
      const p = to ? f.body.worldToLocal(to.clone()).sub(f.eye) : c.at === 'row' ? ROW.clone() : null;
      if (!p) return;
      const y = clamp(Math.atan2(p.x, p.z), -1.1, 1.1), q = clamp(Math.atan2(p.y, Math.hypot(p.x, p.z)), -0.7, 0.45), by = t - c.t, h = i ? settle(by, 6.4) : 1;
      yaw += (y - yaw) * h;
      pitch += (q - pitch) * h;
      joy += ((c.joy ?? 0) - joy) * (i ? settle(by, 5) : 1);
      eyes.lerp(p, i ? jump(by) : 1);
    });
    const smile = f.look.smile;
    u.uJoy.value = smile + (1 - smile) * joy;
    const x = (t / this.breath) * 2 * Math.PI + s * 5;
    u.uBreath.value = Math.sin(x + 0.35 * Math.sin(x)) * (1 + 0.5 * joy);
    let nod = 0;
    for (const at of this.nods) {
      const k = t - at;
      if (k > 0 && k < 0.85) nod += Math.sin((k / 0.85) * 2 * Math.PI) * 0.1 * (1 - k / 1.1);
    }
    // the head goes part of the way (people.ts, `turned`), a little tilted
    const sway = Math.sin(((t / (this.round || 11)) + s) * 2 * Math.PI);
    angles.set(-clamp((pitch + 0.14) * 0.58, -0.22, 0.18 + 0.2 * joy) + nod, yaw * 0.7, sway * 0.03 - yaw * 0.05 + 0.04 * joy, 'YXZ');
    u.uHead.value.setFromMatrix4(turn.makeRotationFromEuler(angles));
    f.near = f.left(eyes.add(f.eye), look);
    // eyes are never quite still
    const beat = Math.floor((this.round ? t % this.round : t) * 1.1 + s * 3) + s * 97;
    f.gaze.set(clamp(look.x, -0.5, 0.5) + (dice(beat) - 0.5) * 0.045, clamp(look.y, -0.5, 0.3) + (dice(beat + 0.5) - 0.5) * 0.026);
    f.gazing();
    let shut = 0;
    for (const at of this.blinks) {
      const b = t - at;
      if (b > 0 && b < 0.24) shut = Math.max(shut, b < 0.07 ? b / 0.07 : Math.min(1, 1 - (b - 0.09) / 0.14));
    }
    // whoever smiles, smiles with their eyes too
    f.lids(Math.max(shut, 0.2 * joy));
  }
}

const specOf = (name: string) => CAST[name] ?? (LOOKS[name] ? { ...LOOKS[name], frame: 'none' } : null);

/** One of the club's people (src/cosmetics/cast.ts, src/club/looks.ts) on the chair at `seat`: 1 right of the camera, 2 opposite, 3 left. */
export async function sitter(r: any, seat: number, name: string): Promise<Sitter> {
  const spec = specOf(name);
  if (!spec) throw new Error(`nobody in the club is called ${name}`);
  const f = seatFigure(spec) as any;
  // where the game puts them (table3d.ts, placeAvatars)
  f.group.position.copy(r.seatAnchor(seat, new THREE.Vector3(0, 0.04, 5.62)));
  f.group.quaternion.copy(r.seatQuat(seat)).multiply((TableRenderer as any).faceIn);
  f.group.scale.setScalar(0.68);
  r.scene.add(f.group);
  if (!(await f.ready)) throw new Error(`${name} did not come`);
  f.group.updateWorldMatrix(true, true);
  const m = f.group.matrixWorld.elements, l = Math.hypot(m[8], m[10]);
  f.u.uSeat.value.set(-m[8] / l, -m[10] / l);
  return new Sitter(f, dice(name.length * 3.1 + name.charCodeAt(0) + name.charCodeAt(name.length - 1) * 0.7));
}

/** Everybody at the table: right, opposite, left ('-': nobody sits there). Whoever sits has a chair, whatever the picture's shape. */
export async function company(r: any, names: string[]): Promise<Sitter[]> {
  const mask = [false, ...names.map((n) => n !== '-')];
  r.seatChairs = () => mask;
  return Promise.all(names.flatMap((n, i) => (n === '-' ? [] : [sitter(r, i + 1, n)])));
}
