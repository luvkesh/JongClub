// The camera away from your seat: the slow turn around the room behind the menus and the results, which you can take
// hold of to look about, and the walk in from the door to your chair when you sit down to play.

import * as THREE from 'three';

const smooth = (t: number) => t * t * t * (t * (t * 6 - 15) + 10);
const V = (x: number, y: number, z: number) => new THREE.Vector3(x, y, z);

/** How fast the room turns by itself, in radians a second. */
const DRIFT = 0.045;

/** The slow turn around the room. */
export class RoomOrbit {
  /** Where the camera stands on its circle: 0 is behind your chair, by the door. */
  angle = 0;
  private lift = 0;
  private spin = 0;
  private held = false;
  private idle = 9;
  /** Lamps standing where the camera goes round: it passes in front of them. */
  private lamps: { at: number; r: number }[] = [];

  /** The room's lamps: x, y, z. */
  round(lamps: readonly (readonly number[])[]) {
    this.lamps = lamps.filter(([x, y, z]) => y > 1.9 && y < 5 && Math.hypot(x, z) < 16.6).map(([x, , z]) => ({ at: Math.atan2(x, z), r: Math.hypot(x, z) - 1.6 }));
  }

  /** Takes hold of the room (true), or lets it go: it runs on a little, then turns by itself again. */
  hold(on: boolean) {
    this.held = on;
    this.idle = 0;
    if (on) this.spin = 0;
  }

  /** The hand moved by this share of the view's width and height. */
  drag(dx: number, dy: number, dt = 1 / 60) {
    const turn = -dx * 1.9;
    this.angle += turn;
    this.spin = THREE.MathUtils.clamp(turn / Math.max(dt, 1 / 120), -2.2, 2.2);
    this.lift = THREE.MathUtils.clamp(this.lift + dy * 1.6, -0.5, 1);
  }

  /** Stand where the camera is now, seen from above. */
  from(p: THREE.Vector3) {
    this.angle = Math.atan2(p.x, p.z);
  }

  update(now: number, dt: number, aspect: number, pos: THREE.Vector3, look: THREE.Vector3) {
    if (!this.held) {
      this.idle += dt;
      this.angle += this.spin * dt;
      this.spin *= Math.exp(-dt * 3.2);
      // A few seconds to look, then the slow turn and the usual height come back.
      const back = THREE.MathUtils.smoothstep(this.idle, 2.5, 6);
      this.angle += DRIFT * back * dt;
      this.lift *= 1 - Math.min(1, dt * 0.5 * back);
    }
    // Upright screens see a narrower slice, so they stand as far back as the walls allow.
    let r = aspect < 0.85 ? 16.6 : 16;
    for (const l of this.lamps) {
      const off = Math.abs(THREE.MathUtils.euclideanModulo(this.angle - l.at + Math.PI, Math.PI * 2) - Math.PI);
      r += (l.r - r) * (1 - THREE.MathUtils.smoothstep(off, 0.14, 0.62));
    }
    r -= Math.max(0, this.lift) * 2.4;
    pos.set(Math.sin(this.angle) * r, 3.7 + Math.sin(now * 0.15) * 0.25 + this.lift * (this.lift > 0 ? 4.6 : 3.4), Math.cos(this.angle) * r);
    look.set(0, 1.5 - this.lift * 0.9, 0);
  }
}

/** The walk in from the door: along the rug at eye height, up over your chair and into your seat. */
export class WalkIn {
  private places: THREE.CatmullRomCurve3;
  private looks: THREE.CatmullRomCurve3;
  private t0 = -1;

  constructor(
    seat: THREE.Vector3,
    look: THREE.Vector3,
    private dur: number,
  ) {
    this.places = new THREE.CatmullRomCurve3([V(0.3, 2.1, 16.9), V(0.9, 2.5, 14.2), V(0.7, 3.9, 11.2), V(0.2, 6.2, 8.9), seat.clone()], false, 'centripetal');
    this.looks = new THREE.CatmullRomCurve3([V(0, 2.3, -4), V(0, 1.7, -2.5), V(0, 0.7, -0.6), V(0, 0.15, 0.8), look.clone()], false, 'centripetal');
  }

  /** Places the camera; returns how far you have settled at the table, 0 to 1, where 1 is seated. */
  update(now: number, pos: THREE.Vector3, look: THREE.Vector3): number {
    if (this.t0 < 0) this.t0 = now;
    const t = Math.min(1, (now - this.t0) / this.dur);
    // Off at a stroll, and gently down at the end.
    const e = 0.35 * t + 0.65 * smooth(t);
    const k = t < 1 ? e + (smooth(t) - e) * t * t : 1;
    this.places.getPoint(k, pos);
    this.looks.getPoint(k, look);
    return t < 1 ? THREE.MathUtils.smoothstep(k, 0.45, 1) * 0.999 : 1;
  }
}
