// QA Dec 22 (club): regressions for the club and competitive systems.
import { afterEach, describe, expect, it, vi } from 'vitest';

const store = new Map<string, string>();
(globalThis as { localStorage?: unknown }).localStorage = {
  getItem: (k: string) => store.get(k) ?? null,
  setItem: (k: string, v: string) => void store.set(k, v),
  removeItem: (k: string) => void store.delete(k),
};

const { settleShield, streakDays } = await import('../src/club/streakShield');
const { currentStreak, perfectDiscard, todaysHand, scoreTodaysHand } = await import('../src/club/daily');
const { nearestPlace } = await import('../src/club/location');
const { loadProfile } = await import('../src/progression/profile');
const { dailyOnHand, startDaily } = await import('../src/ui/compete');

afterEach(() => vi.useRealTimers());

describe('streak shield', () => {
  it('never covers two missed days in a row, even across the start of a new week', () => {
    const played = ['2026-12-19']; // a Saturday
    // Sunday missed: Monday's look uses that week's shield.
    const sunday = settleShield(played, { used: [] }, '2026-12-21');
    expect(sunday).toEqual({ used: ['2026-12-20'] });
    // Monday missed too: a new week's shield must not cover a second missed day in a row.
    expect(settleShield(played, sunday!, '2026-12-22')).toBeNull();
    expect(currentStreak(streakDays(played, sunday!), '2026-12-22')).toBe(0);
  });

  it('still covers a single missed day after a played day', () => {
    const played = ['2026-12-19', '2026-12-20']; // Saturday, Sunday
    expect(settleShield(played, { used: [] }, '2026-12-22')).toEqual({ used: ['2026-12-21'] });
  });
});

describe('location', () => {
  it('measures distances the short way across the date line', () => {
    // Nuku‘alofa, Tonga (175°W) is about 2,000 km from Auckland, not nearest Honolulu.
    const near = nearestPlace(-21.2, -175.2);
    expect(near.city).toBe('Auckland');
    expect(near.km).toBeLessThan(2500);
  });
});

describe('daily challenges', () => {
  it('builds the discard puzzle once per day (it plays out AI turns)', () => {
    const a = perfectDiscard('2026-12-22');
    const t = performance.now();
    const b = perfectDiscard(new Date('2026-12-22T18:00:00Z'));
    expect(b).toBe(a);
    expect(performance.now() - t).toBeLessThan(50);
  });

  it('counts a daily hand that ends after midnight UTC for the day it began', () => {
    const p = loadProfile();
    const ctx = { profile: p } as never;
    vi.useFakeTimers();
    vi.setSystemTime(new Date('2026-12-22T23:58:00Z'));
    startDaily('2026-12-22', () => {})();
    vi.setSystemTime(new Date('2026-12-23T00:03:00Z'));
    const result = { type: 'win', winner: 0, discarder: 1, deltas: [8000, -8000, 0, 0] } as never;
    dailyOnHand(ctx, 'daily:todaysHand', result, {} as never, 0);
    const yesterday = todaysHand('2026-12-22').variation;
    expect(p.daily['2026-12-22']?.hand).toBe(scoreTodaysHand(yesterday, 8000, true));
    // The next day's challenge, not yet played, is untouched.
    expect(p.daily['2026-12-23']).toBeUndefined();
  });
});
