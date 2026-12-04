// Round 4: the daily puzzle belongs to the UTC day it was dealt on, even when it ends after midnight.
import { beforeEach, describe, expect, it } from 'vitest';
import { DAILY_PUZZLE_BONUS, dailyResult, loadMini, miniDailySeed, payout, resetMiniCache } from '../src/minigames/progress';
import type { MiniGameDef, MiniResult } from '../src/minigames/types';

const store = new Map<string, string>();
(globalThis as unknown as { localStorage: Storage }).localStorage = {
  getItem: (k: string) => store.get(k) ?? null,
  setItem: (k: string, v: string) => void store.set(k, v),
  removeItem: (k: string) => void store.delete(k),
  clear: () => store.clear(),
  key: () => null,
  length: 0,
} as Storage;

const def: MiniGameDef = { id: 'g', title: 'g', blurb: '', minutes: '1', order: 0, icon: { kinds: [], shape: 'stack' }, levels: ['medium'], howTo: [], reward: () => 100, start: () => ({ onPick() {}, dispose() {} }) };
const won: MiniResult = { won: true, score: 100, seconds: 60, cleared: 10, total: 10, hints: 0, undos: 0, shuffles: 0 };

beforeEach(() => {
  store.clear();
  resetMiniCache();
});

describe('daily puzzle day', () => {
  it('a puzzle dealt on one day and solved after midnight pays that day, and leaves the next day open', () => {
    const p = payout(def, won, 'medium', true, '2026-12-03');
    expect(p.bonus).toBe(DAILY_PUZZLE_BONUS);
    expect(loadMini().daily['2026-12-03']?.won).toBe(true);
    expect(dailyResult('2026-12-04')).toBeNull();
    // The new day's own puzzle still pays its bonus.
    expect(payout(def, won, 'medium', true, '2026-12-04').bonus).toBe(DAILY_PUZZLE_BONUS);
  });

  it('the seed is the dealt day’s', () => {
    expect(miniDailySeed('hex', '2026-12-03')).not.toBe(miniDailySeed('hex', '2026-12-04'));
  });
});
