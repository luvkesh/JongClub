import { describe, expect, it } from 'vitest';
// @ts-expect-error node:fs has no type declarations in this project
import { readdirSync, readFileSync } from 'node:fs';
import { binaryGltf } from '../src/render/castModel';
import { bytes } from '../src/render/packed';

const DIR = new URL('../public/models/cast/', import.meta.url);

// claude.ai lets a page fetch only its own files, so a model may not reach the loader with a `data:` address in it.
describe('the regulars as binary glTF', () => {
  for (const file of (readdirSync(DIR) as string[]).filter((f) => f.endsWith('.gltf.json')))
    it(file, () => {
      const json = JSON.parse(readFileSync(new URL(file, DIR), 'utf8'));
      const buffer = bytes(json.buffers[0].uri.split(',')[1]);
      const glb = binaryGltf(json);
      const u32 = (at: number) => new DataView(glb).getUint32(at, true);
      const text = (at: number, n: number) => new TextDecoder().decode(new Uint8Array(glb, at, n));
      expect([text(0, 4), u32(4), u32(8)]).toEqual(['glTF', 2, glb.byteLength]);
      const n = u32(12);
      expect([n % 4, text(16, 4)]).toEqual([0, 'JSON']);
      expect(text(20, n)).not.toContain('data:');
      expect(JSON.parse(text(20, n))).toEqual({ ...json, buffers: [{ byteLength: buffer.length }] });
      expect([u32(20 + n), text(24 + n, 4)]).toEqual([glb.byteLength - 28 - n, 'BIN\0']);
      expect(new Uint8Array(glb, 28 + n, buffer.length).every((v, i) => v === buffer[i])).toBe(true);
    });
});
