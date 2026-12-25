// The writer for src/render/packed.ts: every number as the step from the one before it, each byte of a number in its own
// run, all of it as base64. Repeating shapes then come down to a small part of what the plain numbers take once the web
// server has compressed the page. scripts/blender/lit_build.py writes the rooms the same way.

const zigzag = (v) => (v << 1) ^ (v >> 31);

/** `n` rows of `c` whole numbers, sixteen bits each. */
function shorts(rows, n, c) {
  const out = new Uint8Array(n * c * 2);
  for (let k = 0; k < c; k++)
    for (let i = 0, was = 0; i < n; i++) {
      const z = zigzag(((rows[i * c + k] - was) << 16) >> 16);
      was = rows[i * c + k];
      out[k * n + i] = z;
      out[(c + k) * n + i] = z >> 8;
    }
  return out;
}

/** The same for numbers of eight bits. */
function octets(rows, n, c) {
  const out = new Uint8Array(n * c);
  for (let k = 0; k < c; k++)
    for (let i = 0, was = 0; i < n; i++) {
      out[k * n + i] = zigzag(((rows[i * c + k] - was) << 24) >> 24);
      was = rows[i * c + k];
    }
  return out;
}

/** The corners of the triangles, each as how far back it is from the newest corner so far. */
function triangles(index) {
  const m = index.length;
  const out = new Uint8Array(m * 3);
  for (let i = 0, next = 0; i < m; i++) {
    const back = next - index[i];
    if (back < 0) throw new Error('corners must be numbered in the order in which they are first used');
    out[i] = back;
    out[m + i] = back >> 8;
    out[2 * m + i] = back >> 16;
    if (!back) next++;
  }
  return out;
}

/**
 * One mesh: `p` positions (3), `nm` normals (3), `t` picture places (2) and `a` shade (1) of `n` corners, whole numbers all,
 * and the `index` of its triangles. Corners are numbered anew, in the order in which the triangles use them.
 */
export function packMesh({ p, nm, t, a, index }) {
  const place = new Map(), order = [];
  const corners = Array.from(index, (v) => {
    if (!place.has(v)) { place.set(v, order.length); order.push(v); }
    return place.get(v);
  });
  const n = order.length;
  const pick = (rows, c) => order.flatMap((v) => Array.from(rows.slice(v * c, v * c + c)));
  const runs = [shorts(pick(p, 3), n, 3), octets(pick(nm, 3), n, 3), shorts(pick(t, 2), n, 2), octets(pick(a, 1), n, 1), triangles(corners)];
  return { n, tris: corners.length / 3, d: Buffer.concat(runs.map((r) => Buffer.from(r))).toString('base64') };
}
