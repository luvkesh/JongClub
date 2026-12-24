// QA Dec 22, round 2 (store, collection, economy).
import { beforeEach, describe, expect, it } from 'vitest';

const store = new Map<string, string>();
(globalThis as { localStorage?: unknown }).localStorage = {
  getItem: (k: string) => store.get(k) ?? null,
  setItem: (k: string, v: string) => void store.set(k, v),
  removeItem: (k: string) => void store.delete(k),
};

const { loadProfile, applyMatch } = await import('../src/progression/profile');
const { weekChallenges, CHALLENGES } = await import('../src/economy/economy');

const game = (o: Record<string, unknown> = {}) => ({ placement: 1, finalScore: 100, handsWon: 4, handsPlayed: 4, selfDraws: 0, bestHand: null, limitHand: false, fullNews: false, variation: 'indian', lengthLabel: 'East', ranked: false, ...o }) as Parameters<typeof applyMatch>[1];

beforeEach(() => store.clear());

describe('practice tables (open hands) pay no Jong Points', () => {
  it('do not move the weekly challenges either', () => {
    const p = loadProfile();
    weekChallenges(p);
    for (let i = 0; i < 6; i++) applyMatch(p, game({ practice: true }));
    const ch = weekChallenges(p);
    expect(ch.length).toBe(3);
    for (const c of ch) if (c.counter !== 'lessons' && c.counter !== 'dailies') expect(c.done).toBe(0);
    // A real game still counts.
    applyMatch(p, game());
    const after = weekChallenges(p).filter((c) => c.counter === 'games' || c.counter === 'wins' || c.counter === 'hands');
    for (const c of after) expect(c.done).toBeGreaterThan(0);
    expect(CHALLENGES.length).toBeGreaterThan(0);
  });
});

const { owns } = await import('../src/ui/atelier');
const { byId } = await import('../src/cosmetics/catalog');

describe('Master’s Crown', () => {
  it('stays owned once Master is reached, even after the rating drops back', () => {
    const p = loadProfile();
    const crown = byId('frame', 'frame-master')!;
    expect(owns(p, crown)).toBe(false);
    p.rating = 2090;
    p.ratingHistory = [{ date: '2026-12-01', rating: 2110, variation: 'riichi' }, { date: '2026-12-02', rating: 2090, variation: 'riichi' }];
    expect(owns(p, crown)).toBe(true);
  });
});

describe('Master’s Crown from a ranked game', () => {
  it('is put in the collection when a ranked game reaches 2,100', () => {
    const p = loadProfile();
    p.rating = 2095;
    p.ratedGames = 50;
    applyMatch(p, game({ ranked: true, field: [{ rating: 2400, place: 2 }, { rating: 2400, place: 3 }, { rating: 2400, place: 4 }] }));
    expect(p.rating).toBeGreaterThanOrEqual(2100);
    expect(p.owned).toContain('frame:frame-master');
  });
});

const { checkCollector } = await import('../src/ui/atelier');
const { CATALOG } = await import('../src/cosmetics/catalog');
const { claimStep, emptyProgress, SEASON_STEPS } = await import('../src/club/seasons');

describe('Collector achievement', () => {
  it('counts a tile set earned on the season track', () => {
    const p = loadProfile();
    const sold = CATALOG.filter((c) => c.category === 'tileSet' && c.price > 0).slice(0, 8);
    p.owned.push(...sold.map((c) => `tileSet:${c.id}`)); // 1 free + 8 bought = 9
    expect(checkCollector(p)).toBe(false);
    const prog = emptyProgress(0);
    prog.xp = 1e9;
    for (let k = 1; k <= SEASON_STEPS; k++) claimStep(prog, k, p);
    expect(p.owned.some((k) => k.startsWith('tileSet:') && !sold.some((c) => `tileSet:${c.id}` === k))).toBe(true);
    expect(checkCollector(p)).toBe(true);
    expect(p.achievements.collector).toBeTruthy();
  });
});
