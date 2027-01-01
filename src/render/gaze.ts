// Where a figure's eyes point, and how its lids lie. Both eyes meet on what the person looks at. Others read a look from the
// white on both sides of an iris, so an eye that looks straight ahead has its iris in the middle of its opening, wherever the
// face was cut, as much white towards the nose as towards the ear; anything else is seen as a squint.

type V3 = [number, number, number];
export interface Eyeball {
  c: V3;
  r: number;
  /** Straight ahead, for the head as it was built. */
  d: V3;
}
/** An iris reaches this far from its middle, in radii of the eyeball. */
export const IRIS = 0.43;

/** An eye's opening: how far its middle lies towards the ear and up from straight ahead (radians), and how high it is there, in radii. */
export interface Opening {
  out: number;
  up: number;
  high: number;
}
/** The head as it was built: to its left, up, and straight ahead. The left eye comes first. */
export interface Head {
  x: V3;
  y: V3;
  z: V3;
}

const dot = (a: ArrayLike<number>, b: ArrayLike<number>) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
const unit = (a: V3): V3 => {
  const l = Math.hypot(...a) || 1;
  return [a[0] / l, a[1] / l, a[2] / l];
};
const clamp = (v: number, a: number, b: number) => Math.max(a, Math.min(b, v));

export function headOf([l, r]: Eyeball[]): Head {
  const x = unit([l.c[0] - r.c[0], l.c[1] - r.c[1], l.c[2] - r.c[2]]), s: V3 = [l.d[0] + r.d[0], l.d[1] + r.d[1], l.d[2] + r.d[2]], k = dot(s, x);
  const z = unit([s[0] - x[0] * k, s[1] - x[1] * k, s[2] - x[2] * k]);
  return { x, y: [z[1] * x[2] - z[2] * x[1], z[2] * x[0] - z[0] * x[2], z[0] * x[1] - z[1] * x[0]], z };
}

/** Looks at the face from in front, and finds what its skin leaves of each eye. `at` are the skin's corners in metres. */
export function openings(eyes: Eyeball[], at: ArrayLike<number>, index: ArrayLike<number>): Opening[] {
  const { x, y, z } = headOf(eyes), N = 50, W = 2 * N + 1, near = eyes.map(() => new Map<number, V3>());
  eyes.forEach((e, i) => {
    for (let v = 0; v < at.length; v += 3) {
      const q = [at[v] - e.c[0], at[v + 1] - e.c[1], at[v + 2] - e.c[2]];
      if (Math.abs(q[0]) < 3 * e.r && Math.abs(q[1]) < 3 * e.r && Math.abs(q[2]) < 3 * e.r) near[i].set(v / 3, [dot(q, x) / e.r, dot(q, y) / e.r, dot(q, z) / e.r]);
    }
  });
  return eyes.map((_, i) => {
    const hidden = new Uint8Array(W * W), ear = i ? -1 : 1;
    for (let t = 0; t < index.length; t += 3) {
      const a = near[i].get(index[t]), b = near[i].get(index[t + 1]), c = near[i].get(index[t + 2]);
      if (!a || !b || !c) continue;
      const area = (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0]);
      if (Math.abs(area) < 1e-9) continue;
      const box = (k: 0 | 1) => [Math.max(0, Math.ceil((Math.min(a[k], b[k], c[k]) + 1) * N)), Math.min(W - 1, Math.floor((Math.max(a[k], b[k], c[k]) + 1) * N))];
      const [u0, u1] = box(0), [v0, v1] = box(1);
      for (let v = v0; v <= v1; v++)
        for (let u = u0; u <= u1; u++) {
          const p = u / N - 1, q = v / N - 1, kb = ((p - a[0]) * (c[1] - a[1]) - (q - a[1]) * (c[0] - a[0])) / area, kc = ((b[0] - a[0]) * (q - a[1]) - (b[1] - a[1]) * (p - a[0])) / area;
          if (kb >= 0 && kc >= 0 && kb + kc <= 1 && a[2] + kb * (b[2] - a[2]) + kc * (c[2] - a[2]) > Math.sqrt(Math.max(0, 1 - p * p - q * q))) hidden[v * W + u] = 1;
        }
    }
    // What can be seen hangs together with the eye's middle, or with what is nearest to it.
    let first = -1, least = 0.35 * N;
    for (let v = 0; v < W; v++) for (let u = 0; u < W; u++) if (!hidden[v * W + u] && Math.hypot(u - N, v - N) < least) (first = v * W + u), (least = Math.hypot(u - N, v - N));
    if (first < 0) return { out: 0, up: 0, high: 0 };
    const seen = new Uint8Array(W * W), todo = [first], column = new Float32Array(W), top = new Int16Array(W).fill(-1), low = new Int16Array(W).fill(W);
    seen[first] = 1;
    while (todo.length) {
      const k = todo.pop()!, u = k % W, v = (k - u) / W;
      column[u]++;
      top[u] = Math.max(top[u], v);
      low[u] = Math.min(low[u], v);
      for (const [du, dv] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) {
        const a = u + du, b = v + dv, j = b * W + a;
        if (a >= 0 && b >= 0 && a < W && b < W && !seen[j] && !hidden[j] && Math.hypot(a - N, b - N) < 0.98 * N) (seen[j] = 1), todo.push(j);
      }
    }
    // As much white on the one side of the iris as on the other.
    const white = (from: number, to: number) => column.reduce((s, n, u) => s + (u >= from && u <= to ? n : 0), 0);
    let mid = N, off = Infinity;
    for (let u = N * 0.5; u <= N * 1.5; u++) {
      const d = Math.abs(white(0, u - IRIS * N) - white(u + IRIS * N, W));
      if (d < off) (mid = u), (off = d);
    }
    let n = 0, hi = 0, lo = 0;
    for (let u = Math.ceil(mid - 0.3 * N); u <= mid + 0.3 * N; u++) if (top[u] >= 0) n++, (hi += top[u]), (lo += low[u]);
    return n ? { out: Math.asin((mid / N - 1) * ear), up: Math.asin(clamp((hi + lo) / 2 / n / N - 1, -1, 1)), high: (hi - lo + n) / n / N } : { out: 0, up: 0, high: 0 };
  });
}

/**
 * Which way each eye points (`to`), in the space of the head as it was built, when both look at what lies `far` metres off, `yaw`
 * to the left and `pitch` up from between the eyes. Gives how far up each of them looks from the middle of its opening.
 */
export function aim(eyes: Eyeball[], head: Head, open: Opening[], yaw: number, pitch: number, far: number, to: { set(x: number, y: number, z: number): unknown }[]): number[] {
  const at = [Math.sin(yaw) * Math.cos(pitch) * far, Math.sin(pitch) * far, Math.cos(yaw) * Math.cos(pitch) * far], [l, r] = eyes;
  return eyes.map((e, i) => {
    const way = unit([0, 1, 2].map((k) => at[k] + (l.c[k] + r.c[k]) / 2 - e.c[k]) as V3);
    const a = Math.atan2(dot(way, head.x), dot(way, head.z)) + (i ? -1 : 1) * open[i].out, b = Math.asin(clamp(dot(way, head.y), -1, 1)), p = Math.sin(a) * Math.cos(b), q = Math.sin(b), s = Math.cos(a) * Math.cos(b);
    to[i].set(...([0, 1, 2].map((k) => p * head.x[k] + q * head.y[k] + s * head.z[k]) as V3));
    return b - open[i].up;
  });
}
