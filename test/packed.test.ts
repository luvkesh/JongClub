import { describe, expect, it } from 'vitest';
// @ts-expect-error the writer is a plain script without types
import { packMesh } from '../scripts/blender/pack.mjs';
import { bytes, octets, shorts, triangles } from '../src/render/packed';
import { tableGeometry } from '../src/render/tableModel';

describe('models packed for the page', () => {
  it('come out as they went in, corner by corner', () => {
    // The widest steps there are, and corners used in an order of their own.
    const p = [-32768, 0, 32767, 32767, -1, -32768, 5, 6, 7, -9, 300, -301], nm = [127, -127, 0, -127, 127, 1, 0, 0, 127, 3, 2, 1];
    const t = [32767, -32767, -32767, 32767, 0, 1, 40, 50], a = [0, 255, 0, 128], index = [2, 0, 3, 3, 0, 1];
    const { n, tris, d } = packMesh({ p, nm, t, a, index });
    expect([n, tris]).toEqual([4, 2]);
    const buf = bytes(d);
    const P = shorts(buf, 0, n, 3), N = new Int8Array(octets(buf, n * 6, n, 3).buffer), T = shorts(buf, n * 9, n, 2), A = octets(buf, n * 13, n, 1), I = triangles(buf, n * 14, tris, n);
    const row = (from: ArrayLike<number>, at: number, c: number) => Array.from({ length: c }, (_, k) => from[at * c + k]);
    index.forEach((was, i) => {
      expect(row(P, I[i], 3)).toEqual(row(p, was, 3));
      expect(row(N, I[i], 3)).toEqual(row(nm, was, 3));
      expect(row(T, I[i], 2)).toEqual(row(t, was, 2));
      expect(A[I[i]]).toBe(a[was]);
    });
  });

  it('give the table its three parts, whole', () => {
    const g = tableGeometry();
    for (const [part, corners, tris] of [['wood', 6791, 12064], ['trim', 976, 1312], ['brass', 2976, 4504]] as const) {
      const { position, normal, uv, color } = g[part].attributes;
      expect([position, normal, uv, color].map((x) => x.count)).toEqual([corners, corners, corners, corners]);
      expect(g[part].index!.count).toBe(tris * 3);
      expect(Math.max(...Array.from(g[part].index!.array))).toBe(corners - 1);
      for (let i = 0; i < corners; i++) expect(Math.abs(Math.hypot(normal.getX(i), normal.getY(i), normal.getZ(i)) - 1)).toBeLessThan(0.02);
    }
  });
});
