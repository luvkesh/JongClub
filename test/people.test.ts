import * as THREE from 'three';
import { describe, expect, it } from 'vitest';
// @ts-expect-error node:fs has no type declarations in this project
import { existsSync, readdirSync, readFileSync, statSync } from 'node:fs';
import { CAST } from '../src/cosmetics/cast';
import { castPortrait } from '../src/cosmetics/castArt';
import { bytes, shorts } from '../src/render/packed';
import { built, PersonFigure, raw, type Look, type PersonFile } from '../src/render/people';

const DIR = new URL('../public/models/people/', import.meta.url);
const NAMES = ['mei', 'rex', 'hiro', 'lucky', 'amara', 'lau', 'vanessa', 'greta', 'dominic', 'sora'];
/** Those whose picture beside the name is drawn from the figure (the first five have painted ones). */
const DRAWN = NAMES.slice(5);

describe('the ten at the table', () => {
  it('has a picture for the plate of each of them, in their own look only', () => {
    for (const [name, look] of Object.entries(CAST)) {
      const url = castPortrait(name, { ...look })!;
      expect(url).toMatch(/cast\/[a-z]+\.webp|^data:image\/webp|models\/people\/[a-z]+-portrait\.webp$/);
      const file = url.match(/models\/people\/(.*)$/)?.[1];
      if (file) expect(existsSync(new URL(file, DIR))).toBe(true);
      expect(castPortrait(name, { ...look, outfitColor: '#123456' })).toBeNull();
    }
    expect(castPortrait('Haruki Tanabe')).toBeNull();
  });

  it('lowers their upper lids with their eyes, so that nobody stares', () => {
    const f = new PersonFigure({ ...CAST.Mei }, new Promise(() => {}), { smile: 0.3, lid: 0.1 } as Look) as unknown as { who: { shut: boolean }; glances: object[]; blinkAt: number; u: { uBlink: { value: number } }; update: PersonFigure['update'] };
    const lidsAt = (y: number, shut = false) => {
      f.who = { shut };
      f.glances = [{ at: new THREE.Vector3(0, y, 4), until: 1e9 }];
      f.blinkAt = 1e9;
      for (let i = 0; i < 60; i++) f.update(1 + i * 0.05, 0.05, null);
      return f.u.uBlink.value;
    };
    const own = lidsAt(-3), ahead = lidsAt(0.2), up = lidsAt(4);
    expect(own).toBeGreaterThan(0.3);
    expect(own).toBeLessThanOrEqual(0.5);
    expect(ahead).toBeGreaterThan(0.05);
    expect(ahead).toBeLessThan(own - 0.1);
    expect(up).toBeLessThan(0.05);
    // Amara's eyes are closed as they are.
    expect(lidsAt(-3, true)).toBe(0);
  });

  it('has a figure and a skin for each of them, and the sheets they share', () => {
    expect((readdirSync(DIR) as string[]).sort()).toEqual([...NAMES.flatMap((n) => [`${n}-skin.webp`, `${n}.person.json`]), ...DRAWN.map((n) => `${n}-portrait.webp`), 'cloth.webp', 'hair.webp', 'curls.webp', 'members.json', 'parts'].sort());
    expect(Object.keys(CAST).map((n) => n.toLowerCase().split(' ').pop())).toEqual(NAMES);
    // What a table of three has to load.
    for (const n of NAMES) expect(statSync(new URL(`${n}.person.json`, DIR)).size).toBeLessThan(1.5e6);
  });

  for (const name of NAMES)
    it(name, () => {
      const text = readFileSync(new URL(`${name}.person.json`, DIR), 'utf8') as string, f = JSON.parse(text) as PersonFile, buf = bytes(f.data);
      // claude.ai lets a page fetch only its own files.
      expect(text).not.toMatch(/data:|https?:/);
      expect(f.name).toBe(name);
      expect(f.eyes).toHaveLength(2);
      const parts = f.parts.map((p) => p.name);
      expect(parts).toEqual(expect.arrayContaining(['skin', 'eyes', 'hair', 'cloth', 'shade']));
      // Six draws at most, and no more triangles than an iPad draws three times over.
      expect(parts.length).toBeLessThanOrEqual(6);
      expect(f.parts.reduce((s, p) => s + p.tris, 0)).toBeLessThan(50000);
      let end = 0;
      for (const p of f.parts) {
        // Each part starts where the one before it ends, and uses only corners that it has.
        expect(p.at).toBe(end);
        end = p.at + p.n * 17 + p.tris * 9;
        const g = built(p.name, raw(buf, p), f.step), index = g.getIndex()!.array;
        expect(index.length).toBe(p.tris * 3);
        expect(Math.max(...index.subarray(0, 60000))).toBeLessThan(p.n);
        for (const k of ['blink', 'joy'] as const) {
          const [from, count] = p[k] ?? [end, 0];
          expect(from).toBe(end);
          end += count * 8;
          if (count) expect(shorts(buf, from, count, 1).reduce((a, b) => a + b, 0)).toBeLessThan(p.n);
        }
        if (p.name === 'skin') {
          // The light follows a smile where the face moves, and nowhere else (the hands come after the head).
          const a = g.getAttribute('normal').array, b = g.getAttribute('aSmile').array, moved = g.getAttribute('aJoy').array;
          let turned = 0, low = 0;
          for (let i = 0; i < p.n; i++) {
            expect(Math.hypot(b[i * 4], b[i * 4 + 1], b[i * 4 + 2])).toBeCloseTo(127, -1);
            if (Math.hypot(a[i * 4] - b[i * 4], a[i * 4 + 1] - b[i * 4 + 1], a[i * 4 + 2] - b[i * 4 + 2]) > 12) turned++, (low += g.getAttribute('position').getY(i) < 0 ? 1 : 0);
          }
          expect(moved.length).toBe(p.n * 4);
          expect(turned).toBeGreaterThan(150);
          expect(low).toBe(0);
        }
        // A person sits about a metre high over the floor and the hands reach the table; nothing flies off.
        const box = (g.computeBoundingBox(), g.boundingBox!);
        expect(box.min.y).toBeGreaterThan(-0.75);
        expect(box.max.y).toBeLessThan(0.85);
        expect(Math.max(Math.abs(box.min.x), box.max.x)).toBeLessThan(0.5);
      }
      expect(end).toBe(buf.length);
      // Lids that close (or, for Amara, open) and a smile.
      const skin = f.parts.find((p) => p.name === 'skin')!;
      expect(skin.blink![1]).toBeGreaterThan(100);
      expect(skin.joy![1]).toBeGreaterThan(300);
      expect(f.shut).toBe(name === 'amara');
    });
});
