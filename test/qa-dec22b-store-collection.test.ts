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
