// @ts-expect-error node:fs has no type declarations in this project
import { existsSync, readFileSync } from 'node:fs';
import { describe, expect, it } from 'vitest';
import { CATALOG, ENVIRONMENTS, environmentStyle } from '../src/cosmetics/catalog';
import { VENUE_CATALOG, VENUE_ENVIRONMENTS, VENUE_STAMPS, venueStampEarned } from '../src/cosmetics/venues';
import { SCAPES } from '../src/audio/ambience';
import { LIT_ROOMS } from '../src/render/litRoom';
import { SCANS } from '../src/render/scans';
import { isSignatureWin, signatureDuration, signatureName } from '../src/render/cinematic';
import { VARIATIONS } from '../src/engine/rules';

describe('signature venues', () => {
  it('registers four venues as environments sold for Jong Points, India first', () => {
    expect(VENUE_ENVIRONMENTS.map((e) => e.id)).toEqual(['jaipur', 'hk-teahouse', 'tokyo-janso', 'al-fahidi-majlis']);
    for (const e of VENUE_ENVIRONMENTS) {
      expect(ENVIRONMENTS).toContain(e);
      expect(environmentStyle(e.id)).toBe(e);
      const item = CATALOG.find((c) => c.category === 'environment' && c.id === e.id)!;
      expect(item).toBeTruthy();
      expect(item.price).toBeGreaterThan(0);
      // Buyable in The Atelier (an earnedBy would hide the price).
      expect(item.earnedBy).toBeUndefined();
    }
    expect(VENUE_CATALOG).toHaveLength(4);
  });

  it('each has its own room, floor and pendant', () => {
    // A room lit in Blender brings its own from its files; what its entry names is only a stand-in.
    const painted = VENUE_ENVIRONMENTS.filter((e) => !LIT_ROOMS.has(e.id));
    expect(new Set(painted.map((e) => e.room)).size).toBe(painted.length);
    expect(new Set(painted.map((e) => e.lamp)).size).toBe(painted.length);
    const others = ENVIRONMENTS.filter((e) => !VENUE_ENVIRONMENTS.includes(e));
    for (const e of painted) {
      expect(others.some((o) => o.room === e.room)).toBe(false);
      expect(others.some((o) => o.lamp === e.lamp)).toBe(false);
    }
  });

  it('has every file a lit room is made of', () => {
    for (const id of LIT_ROOMS) {
      expect(ENVIRONMENTS.some((e) => e.id === id)).toBe(true);
      const at = (name: string) => new URL(`../public/rooms/${id}${name}`, import.meta.url);
      const room = JSON.parse(readFileSync(at('.room.json'), 'utf8')) as { groups: { slot: string }[]; bare?: boolean; cold?: boolean; plan?: number };
      const slots = new Set(room.groups.map((g) => g.slot));
      const needs = ['.set.json', '-light.webp', '-floor.webp', '-view.webp'];
      if (!room.cold) needs.push('-fire.webp', '-floor-fire.webp');
      if (!room.bare) needs.push('-rug.webp');
      if (room.plan) needs.push('-plan.webp');
      if (slots.has('art') || slots.has('paint')) needs.push('-art.webp');
      if (slots.has('paint')) needs.push('-art-a.webp');
      if (slots.has('view')) needs.push('-outside.webp');
      for (const n of needs) expect(existsSync(at(n)), `${id}${n}`).toBe(true);
      // One sheet of book spines serves every room.
      if (slots.has('books')) expect(existsSync(new URL('../public/rooms/private-club-books.webp', import.meta.url))).toBe(true);
      // Its furniture wears only the materials the room brings: any other would come out plain white.
      const set = JSON.parse(readFileSync(at('.set.json'), 'utf8')) as Record<string, { groups?: { slot: string }[] }>;
      for (const [piece, { groups = [] }] of Object.entries(set)) for (const { slot } of groups) if (slot in SCANS) expect(slots.has(slot as string), `${id} ${piece}: ${slot}`).toBe(true);
      for (const s of slots) if (s in SCANS) for (const d of ['', '-d']) expect(existsSync(new URL(`../public/scans/${s}${d}.webp`, import.meta.url)), `${s}${d}`).toBe(true);
    }
  });

  it('opens free with the matching World Tour stamp: a win at that destination', () => {
    const ids = VARIATIONS.map((v) => v.id);
    for (const s of Object.values(VENUE_STAMPS)) for (const d of s.destinations) expect(ids).toContain(d);
    expect(venueStampEarned({ variationWins: { india: 1 } }, 'jaipur')).toBe(true);
    expect(venueStampEarned({ variationWins: { hongkong: 1 } }, 'jaipur')).toBe(false);
    expect(venueStampEarned({ variationWins: {} }, 'hk-teahouse')).toBe(false);
    expect(venueStampEarned({ variationWins: { hongkong: 1 } }, 'hk-teahouse')).toBe(true);
    expect(venueStampEarned({ variationWins: { hongkong: 1 } }, 'tokyo-janso')).toBe(false);
    expect(venueStampEarned({ variationWins: { riichi: 2 } }, 'tokyo-janso')).toBe(true);
    expect(venueStampEarned({ variationWins: { 'uae-taiwanese': 1 } }, 'al-fahidi-majlis')).toBe(true);
    expect(venueStampEarned({ variationWins: { riichi: 9 } }, 'private-club')).toBe(false);
  });

  it('gives every venue an ambient soundscape', () => {
    for (const e of VENUE_ENVIRONMENTS) expect(SCAPES[e.id]).toBeTruthy();
    expect(new Set(Object.values(SCAPES)).size).toBe(4);
    expect(SCAPES['private-club']).toBeUndefined();
  });
});

describe('signature moment', () => {
  it('plays for limit hands, yakuman and maximum tai, not for mangan-tier hands', () => {
    expect(isSignatureWin({ limit: true })).toBe(true);
    expect(isSignatureWin({ limit: false })).toBe(false);
    expect(isSignatureWin({ limit: true, tier: 'Yakuman' })).toBe(true);
    expect(isSignatureWin({ limit: true, tier: '2× Yakuman' })).toBe(true);
    expect(isSignatureWin({ limit: true, tier: 'Counted Yakuman' })).toBe(true);
    expect(isSignatureWin({ limit: true, tier: 'Mangan' })).toBe(false);
    expect(isSignatureWin({ limit: true, tier: 'Sanbaiman' })).toBe(false);
    expect(isSignatureWin(null)).toBe(false);
  });

  it('names the moment and keeps it short, shorter still when calm', () => {
    expect(signatureName({ tier: 'Yakuman', unit: 'han' })).toBe('Yakuman');
    expect(signatureName({ unit: 'tai' })).toBe('Maximum tai');
    expect(signatureName({ unit: 'faan' })).toBe('Limit hand');
    expect(signatureDuration(true, 'cinematic')).toBeLessThan(signatureDuration(false, 'classic'));
    expect(signatureDuration(false, 'cinematic')).toBeLessThanOrEqual(6);
  });
});
