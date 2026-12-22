// QA Dec 22 (economy-profile): damaged saves and profile sync.
import { beforeEach, describe, expect, it, vi } from 'vitest';

const store = new Map<string, string>();
let failWrites = false;
(globalThis as { localStorage?: unknown }).localStorage = {
  getItem: (k: string) => store.get(k) ?? null,
  setItem: (k: string, v: string) => {
    if (failWrites) throw new Error('QuotaExceededError');
    store.set(k, v);
  },
  removeItem: (k: string) => void store.delete(k),
};

const calls: string[] = [];
let remote: Record<string, { v: unknown; t: number }> = {};
vi.mock('../src/net/api', () => ({
  serverUrl: () => 'https://club.test',
  cloudSession: () => ({ user: { id: 'u1' } }),
  cloudUid: (a?: string) => (a?.startsWith('cloud-') ? a.slice(6) : null),
  api: async (path: string, o?: { method?: string }) => {
    calls.push(`${o?.method ?? 'GET'} ${path}`);
    await new Promise((r) => setTimeout(r, 5));
    return { fields: remote };
  },
}));
vi.mock('../src/auth/account', () => ({ currentAccount: () => ({ id: 'cloud-u1', provider: 'email' }) }));

const { syncProfile } = await import('../src/progression/cloudSync');
const { loadProfile, repairProfile } = await import('../src/progression/profile');

beforeEach(() => {
  store.clear();
  calls.length = 0;
  remote = {};
  failWrites = false;
});

describe('profile history from damaged saves', () => {
  it('game history keeps only games with a date, and fills missing numbers with 0 (no NaN average)', () => {
    store.set('jongclub.profile.v1', JSON.stringify({ history: [{ date: '2026-01-01', placement: 2 }, { placement: 3 }, { date: '2026-01-02', placement: 1, score: 'a', points: null, handsWon: 3, variation: 'riichi', length: 'East' }] }));
    const p = loadProfile();
    expect(p.history).toHaveLength(2);
    const avg = p.history.reduce((a, g) => a + g.score, 0) / p.history.length;
    expect(Number.isFinite(avg)).toBe(true);
    expect(p.history[0]).toMatchObject({ placement: 2, score: 0, points: 0, handsWon: 0, variation: '', length: '' });
    expect(p.history[1]).toMatchObject({ placement: 1, handsWon: 3, variation: 'riichi', length: 'East' });
  });

  it('rating history drops points without a rating, so the chart never draws NaN', () => {
    store.set('jongclub.profile.v1', JSON.stringify({ ratingHistory: [{ rating: 'a' }, { date: 'd', rating: 1010, variation: 'riichi' }] }));
    expect(loadProfile().ratingHistory).toEqual([{ date: 'd', rating: 1010, variation: 'riichi' }]);
  });

  it('repairProfile refuses things that are not a profile', () => {
    expect(repairProfile(null)).toBeNull();
    expect(repairProfile([1])).toBeNull();
    expect(repairProfile('x')).toBeNull();
    expect(repairProfile({ jongPoints: -5 })?.jongPoints).toBe(0);
  });
});

describe('cloud profile sync', () => {
  it('a damaged sync record no longer stops the account syncing for good', async () => {
    store.set('jongclub.cloud.sync.v1:u1', JSON.stringify({ last: null, times: [] }));
    const p = loadProfile();
    await syncProfile(p);
    expect(calls).toEqual(['PUT /profile']);
  });

  it('when the save after a sync fails, the profile keeps the server changes instead of reverting', async () => {
    store.set('jongclub.profile.v1', JSON.stringify({ name: 'Asha', jongPoints: 100 }));
    const p = loadProfile();
    await syncProfile(p); // first sync: shadow written
    failWrites = true;
    remote = { jongPoints: { v: 900, t: Date.now() + 60_000 }, games: { v: 'junk', t: Date.now() + 60_000 } };
    await syncProfile(p);
    expect(p.name).toBe('Asha');
    expect(p.jongPoints).toBe(900);
    expect(p.games).toBe(0); // repaired in memory
  });

  it('fields the server sent that do not survive repair are removed, not kept', async () => {
    const p = loadProfile();
    await syncProfile(p);
    remote = { city: { v: 5, t: Date.now() + 60_000 } };
    await syncProfile(p);
    expect(p.city).toBeUndefined();
  });

  it('three syncs at once run one after another, never side by side', async () => {
    const p = loadProfile();
    await syncProfile(p);
    calls.length = 0;
    let running = 0;
    let most = 0;
    const orig = calls.push.bind(calls);
    calls.push = (...xs: string[]) => {
      running++;
      most = Math.max(most, running);
      setTimeout(() => running--, 5);
      return orig(...xs);
    };
    p.jongPoints = 1;
    await Promise.all([syncProfile(p), syncProfile(p), syncProfile(p)]);
    calls.push = orig;
    expect(most).toBe(1);
  });
});
