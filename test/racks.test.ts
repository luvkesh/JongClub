import { describe, expect, it } from 'vitest';
// @ts-expect-error node:fs has no type declarations in this project
import { existsSync } from 'node:fs';
import { CATALOG, DEFAULT_LOADOUT } from '../src/cosmetics/catalog';
import { TABLE_RACK, rackId } from '../src/cosmetics/racks';
import { RACK_DRESSES, rackOfTable } from '../src/render/rackDress';
import { TABLE_DRESSES } from '../src/render/tableDress';

describe('tile racks', () => {
  const racks = CATALOG.filter((c) => c.category === 'rack');
  it('every rack that is sold has a dress of its own and its ornament, and the free one is cut from the table', () => {
    expect(racks.map((c) => c.id).filter((id) => id !== TABLE_RACK).sort()).toEqual(Object.keys(RACK_DRESSES).sort());
    for (const id of Object.keys(RACK_DRESSES)) for (const f of [`${id}.webp`, `${id}-inks.webp`]) expect(existsSync(new URL(`../public/racks/${f}`, import.meta.url)), f).toBe(true);
    for (const id of Object.keys(TABLE_DRESSES)) {
      expect(rackOfTable(id).frame).toBe(TABLE_DRESSES[id].frame);
      expect(rackOfTable(id).metal).toBe(TABLE_DRESSES[id].metal);
    }
  });
  it('starts on the free table-matched rack and climbs in price', () => {
    expect(DEFAULT_LOADOUT.rack).toBe(TABLE_RACK);
    expect(racks[0].price).toBe(0);
    for (let i = 1; i < racks.length; i++) expect(racks[i].price).toBeGreaterThan(racks[i - 1].price);
  });
  it('falls back to the table rack for an unknown id', () => {
    expect(rackId('nope')).toBe(TABLE_RACK);
    expect(rackId('rack-jade')).toBe('rack-jade');
  });
});
