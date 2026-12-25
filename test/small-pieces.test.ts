// The small pieces and the dice: the game must find their drawings where scripts/table/pieces.py puts them, and a die
// must show what was thrown.
import { describe, expect, it } from 'vitest';
import * as THREE from 'three';
// @ts-expect-error node:fs has no type declarations in this project
import { existsSync, readFileSync } from 'node:fs';
import { CATALOG } from '../src/cosmetics/catalog';
import { SIDES, sideUp } from '../src/render/dice';
import { COINS, SIGN, SIGNS, STRIPS, WINDS } from '../src/render/pieces';
import { SHEET } from '../src/render/tableOrnament';

const at = (path: string) => new URL(`../${path}`, import.meta.url);

describe('small pieces', () => {
  const py: string = readFileSync(at('scripts/table/pieces.py'), 'utf8');
  it('lie on the sheet where the drawing program puts them', () => {
    const strips = Object.fromEntries([.../^STRIPS = \{(.+)\}/m.exec(py)![1].matchAll(/'(\w+)': \((\d+), (\d+), (\d+)\)/g)].map((m) => [m[1], m.slice(2, 5).map(Number)]));
    expect(strips).toEqual(Object.fromEntries(Object.entries(STRIPS).map(([k, v]) => [k, v.map((n) => Math.round(n * SHEET))])));
    expect(/^CELLS = \((.+)\)/m.exec(py)![1].split(',').map(Number)).toEqual([WINDS, SIGNS, COINS].map((s) => s.cells));
    expect(/enumerate\('([^']+)'\):\s+yield 2,/.exec(py)![1]).toBe(SIGN);
  });
  it('have their sheet', () => {
    for (const f of ['pieces.webp', 'pieces-inks.webp']) expect(existsSync(at(`public/tables/${f}`)), f).toBe(true);
  });
});

describe('dice', () => {
  it('opposite sides make seven', () => {
    expect([...SIDES].sort()).toEqual([1, 2, 3, 4, 5, 6]);
    for (const s of [0, 2, 4]) expect(SIDES[s] + SIDES[s + 1]).toBe(7);
  });
  it('the side that was thrown lies on top', () => {
    SIDES.forEach((v, s) => {
      const side = new THREE.Vector3().setComponent(s >> 1, s & 1 ? -1 : 1).applyQuaternion(sideUp(v));
      expect(side.y, `${v}`).toBeCloseTo(1, 6);
    });
  });
});

describe('shop pictures', () => {
  it('every table and rack has one', () => {
    for (const [category, dir] of [['table', 'tables'], ['rack', 'racks']] as const)
      for (const c of CATALOG) if (c.category === category) expect(existsSync(at(`public/${dir}/shop/${c.id}.webp`)), c.id).toBe(true);
  });
});
