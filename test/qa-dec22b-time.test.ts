// QA Dec 22, round 2 (time): days, timezones, travel, clocks that jump, timers.
import { afterEach, describe, expect, it, vi } from 'vitest';

const store = new Map<string, string>();
(globalThis as { localStorage?: unknown }).localStorage = {
  getItem: (k: string) => store.get(k) ?? null,
  setItem: (k: string, v: string) => void store.set(k, v),
  removeItem: (k: string) => void store.delete(k),
};

const { loadProfile } = await import('../src/progression/profile');
const econ = await import('../src/economy/economy');
const { dueReminders, NO_REMINDERS } = await import('../src/club/reminders');
const { Countdown } = await import('../src/ui/pace');

afterEach(() => {
  vi.useRealTimers();
  vi.unstubAllEnvs();
  store.clear();
});

describe('daily login ladder when the local date goes backwards (flying west)', () => {
  it('keeps the run instead of starting again at Day 1, and pays nothing twice', () => {
    const p = loadProfile();
    vi.stubEnv('TZ', 'Asia/Tokyo');
    // Five days in a row in Tokyo, the last on Wednesday 23 Dec (local).
    for (let d = 19; d <= 23; d++) econ.claimLogin(p, new Date(`2026-12-${d}T03:00:00Z`));
    expect(econ.loginStatus(p, new Date('2026-12-23T03:00:00Z'))).toMatchObject({ day: 5, claimed: true });
    // Land in Los Angeles: it is Tuesday 22 Dec there.
    vi.stubEnv('TZ', 'America/Los_Angeles');
    const landed = new Date('2026-12-23T05:00:00Z');
    expect(econ.loginStatus(p, landed)).toMatchObject({ day: 5, claimed: true });
    const before = p.jongPoints;
    expect(econ.claimLogin(p, landed)).toBe(0);
    expect(p.jongPoints).toBe(before);
    // Local Wednesday was already collected in Tokyo; Thursday carries on at Day 6.
    expect(econ.loginStatus(p, new Date('2026-12-23T20:00:00Z')).claimed).toBe(true);
    expect(econ.loginStatus(p, new Date('2026-12-24T20:00:00Z'))).toMatchObject({ day: 6, claimed: false });
  });

  it('a clock that was days in the future does not lock the reward for good', () => {
    const p = loadProfile();
    econ.claimLogin(p, new Date('2027-03-01T12:00:00Z'));
    expect(econ.loginStatus(p, new Date('2026-12-22T12:00:00Z'))).toMatchObject({ day: 1, claimed: false });
  });

  it('the first-win bonus and the advert limit do not come back by crossing the date line west', () => {
    const p = loadProfile();
    vi.stubEnv('TZ', 'Asia/Tokyo');
    const tokyo = new Date('2026-12-23T03:00:00Z');
    expect(econ.takeFirstWin(p, tokyo)).toBe(econ.FIRST_WIN_BONUS);
    for (let i = 0; i < econ.ADS_PER_DAY; i++) econ.payAd(p, tokyo);
    vi.stubEnv('TZ', 'America/Los_Angeles');
    const la = new Date('2026-12-23T05:00:00Z');
    expect(econ.takeFirstWin(p, la)).toBe(0);
    expect(econ.adsLeft(p, la)).toBe(0);
  });

  it('this week’s challenges are not wiped by flying back into last week', () => {
    const p = loadProfile();
    vi.stubEnv('TZ', 'Asia/Tokyo');
    // Monday 21 Dec in Tokyo.
    const mon = new Date('2026-12-21T01:00:00Z');
    const e = econ.econOf(p, mon);
    expect(e.week.id).toBe('2026-12-21');
    e.week.claimed.push('play5');
    // Sunday 20 Dec in Los Angeles.
    vi.stubEnv('TZ', 'America/Los_Angeles');
    expect(econ.econOf(p, new Date('2026-12-21T05:00:00Z')).week).toMatchObject({ id: '2026-12-21', claimed: ['play5'] });
  });
});

describe('streak reminder', () => {
  const base = { prefs: { ...NO_REMINDERS, streak: true }, streakDays: ['2026-12-20', '2026-12-21'], dailyStarted: false, friendsAtTables: [], log: {} };
  const streakAt = (iso: string) => dueReminders({ ...base, now: new Date(iso) }).due.some((r) => r.kind === 'streak');

  it('is never sent in the small hours (Japan: days end at 9:00)', () => {
    vi.stubEnv('TZ', 'Asia/Tokyo');
    // 18:00-23:59 UTC is 3:00-8:59 in Tokyo.
    for (const h of [18, 19, 20, 21, 22, 23]) expect(streakAt(`2026-12-22T${h}:00:00Z`)).toBe(false);
    // The evening before instead: 21:00 in Tokyo, 12 hours before the day ends.
    expect(streakAt('2026-12-22T12:00:00Z')).toBe(true);
  });

  it('reaches India in the evening, not after 23:30', () => {
    vi.stubEnv('TZ', 'Asia/Kolkata');
    expect(streakAt('2026-12-22T18:30:00Z')).toBe(false); // midnight IST
    expect(streakAt('2026-12-22T14:00:00Z')).toBe(true); // 19:30 IST
  });

  it('still comes in the UAE and in the west, and not too early', () => {
    vi.stubEnv('TZ', 'Asia/Dubai');
    expect(streakAt('2026-12-22T18:00:00Z')).toBe(true); // 22:00
    vi.stubEnv('TZ', 'America/New_York');
    expect(streakAt('2026-12-22T12:00:00Z')).toBe(false);
    expect(streakAt('2026-12-22T19:00:00Z')).toBe(true); // 14:00
    vi.stubEnv('TZ', 'Pacific/Kiritimati');
    expect(streakAt('2026-12-22T19:00:00Z')).toBe(true); // 9:00 on the 23rd local
  });
});

describe('turn clock when the device sleeps', () => {
  it('a solo table does not lose the whole turn to one frozen gap', () => {
    const cd = new Countdown(25_000, 0, 1000);
    cd.step(16);
    // The laptop slept for ten minutes; the page never went hidden.
    const st = cd.step(600_000);
    expect(st.done).toBe(false);
    expect(st.left).toBeGreaterThanOrEqual(23);
  });

  it('a live table still counts the wall clock (no cap)', () => {
    const cd = new Countdown(25_000, 0);
    expect(cd.step(600_000).done).toBe(true);
  });
});

describe('mini-game daily cap when the clock was set back', () => {
  it('keeps a later day’s earnings, so the cap is not handed out again', async () => {
    store.set('jongclub.minigames.v1', JSON.stringify({ earned: { '2026-12-22': { solitaire: 600 }, '2026-12-01': { solitaire: 50 } } }));
    vi.useFakeTimers();
    // Opened once with the clock two days behind.
    vi.setSystemTime(new Date('2026-12-20T10:00:00Z'));
    vi.resetModules();
    const behind = await import('../src/minigames/progress');
    expect(behind.loadMini().earned['2026-12-22']).toBeDefined();
    expect(behind.loadMini().earned['2026-12-01']).toBeUndefined();
    behind.saveMini();
    // The clock is right again.
    vi.setSystemTime(new Date('2026-12-22T11:00:00Z'));
    vi.resetModules();
    const right = await import('../src/minigames/progress');
    expect(right.leftToday('solitaire')).toBe(0);
  });
});
