// The tables' looks are kept in four places that must agree: the catalogue (its cloth and frame colours), the dresses
// (tableDress.ts), the drawings (public/tables) and the programs that make them (scripts/table).
import { describe, expect, it } from 'vitest';
// @ts-expect-error node:fs has no type declarations in this project
import { existsSync, readFileSync } from 'node:fs';
import { CATALOG, TABLES } from '../src/cosmetics/catalog';
import { TABLE_DRESSES } from '../src/render/tableDress';
import { BANDS, SHEET } from '../src/render/tableOrnament';

const at = (path: string) => new URL(`../${path}`, import.meta.url);

describe('table looks', () => {
  const sold = CATALOG.filter((c) => c.category === 'table').map((c) => c.id);
  it('every table has a dress and its two sheets of ornament', () => {
    expect(Object.keys(TABLE_DRESSES).sort()).toEqual([...sold].sort());
    for (const id of sold) for (const f of [`${id}.webp`, `${id}-inks.webp`]) expect(existsSync(at(`public/tables/${f}`)), f).toBe(true);
  });
  it('the catalogue knows the cloth the table really wears', () => {
    for (const t of TABLES) expect(t.felt, t.id).toBe(TABLE_DRESSES[t.id].cloth.c);
  });
  it('the shader finds the bands where the drawing program puts them', () => {
    const py: string = readFileSync(at('scripts/table/ornament.py'), 'utf8');
    expect(Number(/^N = (\d+)/m.exec(py)![1])).toBe(SHEET);
    const bands = Object.fromEntries([.../^BANDS = \{(.+)\}/m.exec(py)![1].matchAll(/'(\w+)': (\d+)/g)].map((m) => [m[1], Number(m[2])]));
    expect(bands).toEqual(Object.fromEntries(Object.entries(BANDS).map(([k, [from]]) => [k, from])));
  });
});
