// Models written by scripts/blender/lit_build.py and scripts/blender/pack.mjs, as base64. Every number is the step from the one before
// it, and each byte of a number stands in its own run, which is what the web server's own compression packs best (a
// room comes down to well under half of what the plain numbers take).

export function bytes(b64: string): Uint8Array {
  const s = atob(b64);
  const out = new Uint8Array(s.length);
  for (let i = 0; i < s.length; i++) out[i] = s.charCodeAt(i);
  return out;
}

/** The sixteen-bit numbers from byte `at`: `n` rows of `c`, in steps of `q`. */
export function shorts(buf: Uint8Array, at: number, n: number, c: number, q = 1): Int16Array<ArrayBuffer> {
  const out = new Int16Array(n * c);
  for (let k = 0; k < c; k++) {
    const lo = at + k * n, hi = at + (c + k) * n;
    let v = 0;
    for (let i = 0; i < n; i++) {
      const z = buf[lo + i] | (buf[hi + i] << 8);
      v += (z >>> 1) ^ -(z & 1);
      out[i * c + k] = v * q;
    }
  }
  return out;
}

/** The same for single bytes. */
export function octets(buf: Uint8Array, at: number, n: number, c: number): Uint8Array<ArrayBuffer> {
  const out = new Uint8Array(n * c);
  for (let k = 0; k < c; k++) {
    let v = 0;
    for (let i = 0; i < n; i++) {
      const z = buf[at + k * n + i];
      v += (z >>> 1) ^ -(z & 1);
      out[i * c + k] = v;
    }
  }
  return out;
}

/** The corners of `tris` triangles, each written as how far back it is from the newest corner so far. */
export function triangles(buf: Uint8Array, at: number, tris: number, n: number): Uint16Array<ArrayBuffer> | Uint32Array<ArrayBuffer> {
  const m = tris * 3;
  const out = n < 65536 ? new Uint16Array(m) : new Uint32Array(m);
  let next = 0;
  for (let i = 0; i < m; i++) {
    const v = next - (buf[at + i] | (buf[at + m + i] << 8) | (buf[at + 2 * m + i] << 16));
    out[i] = v;
    if (v === next) next++;
  }
  return out;
}
