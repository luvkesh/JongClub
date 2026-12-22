// QA Dec 22, round 2 (b10): persistence. Damaged, old-shape and blocked saves, and two tabs at once.
// @ts-expect-error node:fs has no type declarations in this project
import { readFileSync } from 'node:fs';
import { beforeEach, describe, expect, it } from 'vitest';

const store = new Map<string, string>();
(globalThis as { localStorage?: unknown }).localStorage = {
  getItem: (k: string) => store.get(k) ?? null,
  setItem: (k: string, v: string) => void store.set(k, String(v)),
  removeItem: (k: string) => void store.delete(k),
};

const { loadReplays, saveReplay, renameMe } = await import('../src/net/replay');
const { loadTournament } = await import('../src/ui/compete');
const { loadLadder, sortLadder, recordLadder, LADDER_KEY } = await import('../src/club/ladder');
const { clubsBackend } = await import('../src/club/privateClubs');
const { tabIdentity } = await import('../src/net/cloud');
const { loadProfile, saveProfile, watchProfile } = await import('../src/progression/profile');
const { loadSettings } = await import('../src/ui/screens/settings');
const { loadPrefs } = await import('../src/ui/screens/minigames');
const { loadDrills, recordAnswer, dueItems, accuracy } = await import('../src/learn/drillSchedule');

beforeEach(() => store.clear());

const replay = (id: string) => ({ id, date: '2026-12-01T00:00:00Z', config: { variation: 'india', name: 'T' }, names: ['Me', 'A', 'B', 'C'], me: 0, matchSeed: 1, hands: [[]], finalScores: [0, 0, 0, 0], placement: 1, mode: 'ai' });

describe('saved replays', () => {
  it('a damaged entry is dropped instead of breaking the Profile screen, new saves and sign-in', () => {
    store.set('jongclub.replays.v1', JSON.stringify([null, 5, { id: 'old' }, { id: 'x', config: null }, replay('ok')]));
    const all = loadReplays();
    expect(all.map((r) => r.id)).toEqual(['ok']);
    expect(() => renameMe('Me', 'Kim')).not.toThrow();
    expect(() => saveReplay(replay('new') as never)).not.toThrow();
    expect(loadReplays().map((r) => r.id)).toEqual(['new', 'ok']);
  });
});

describe('a saved tournament', () => {
  it('from an older build (unknown format) or damaged is not loaded', () => {
    for (const bad of [{ id: 't', formatId: 'gone', entrants: [] }, { id: 't', formatId: 'quick' }, 5, [], 'x'])
      store.set('jongclub.tournament.v1', JSON.stringify(bad)), expect(loadTournament()).toBeNull();
  });
});

describe('cumulative leaderboard', () => {
  it('damaged rows are dropped, so the Club screen and the next match still work', () => {
    store.set(LADDER_KEY, JSON.stringify([null, { name: 5 }, { points: 3 }, { name: 'Ann', points: 'x', matches: 1, wins: 0, byVariation: null, last: '' }, { name: 'Bo', points: 10, matches: 1, wins: 1, byVariation: {}, last: '' }]));
    const rows = loadLadder();
    expect(() => sortLadder(rows)).not.toThrow();
    expect(rows.map((r) => r.name)).toEqual(['Ann', 'Bo']);
    expect(rows[0].points).toBe(0);
    const out = recordLadder({ variation: 'india', seats: [{ name: 'Ann', score: 30 }, { name: 'Bo', score: 20 }], startingScore: 25 }, 'Ann');
    expect(out.points).toBe(5);
    expect(Number.isFinite(out.rows[1].points)).toBe(true);
  });
});

describe('drill schedule', () => {
  it('damaged skills and items are dropped instead of throwing on the next answer', () => {
    store.set('jongclub.drills.v1', JSON.stringify({ items: { a: null, b: { type: 'x', due: 5 }, c: { type: 'wait', seed: 1, variation: 'india', box: 1, due: '2026-12-01' } }, skills: { wait: { right: 1, total: 2 }, discard: 7 }, days: { d: null } }));
    const s = loadDrills();
    expect(() => recordAnswer(s, { type: 'wait' as never, seed: 1, variation: 'india' }, true, '2026-12-22')).not.toThrow();
    expect(() => recordAnswer(s, { type: 'discard' as never, seed: 2, variation: 'india' }, false, '2026-12-22')).not.toThrow();
    expect(() => dueItems(s, '2026-12-22')).not.toThrow();
    expect(accuracy(s, 'wait' as never)).not.toBeNaN();
  });
});

describe('mini-game choices', () => {
  it('a saved choice without its options (or a damaged save) loads as plain, valid choices', () => {
    store.set('jongclub.minigames.prefs.v1', JSON.stringify({ solitaire: { level: 'hard' }, pairs: null, x: { level: 3, options: { a: 'b', c: 4 } } }));
    const p = loadPrefs();
    expect(p.solitaire.options).toEqual({});
    expect(p.pairs).toBeUndefined();
    expect(p.x).toEqual({ level: '', options: { a: 'b' } });
    for (const raw of ['null', '5', '[1]', '{bad']) store.set('jongclub.minigames.prefs.v1', raw), expect(loadPrefs()).toEqual({});
  });
});

describe('private clubs kept on this device', () => {
  it('a damaged club or result is dropped instead of breaking the clubs list', async () => {
    store.set('jongclub.clubs.v1', JSON.stringify({ clubs: [null, { id: 'c1', name: 'Old', memberIds: [], created: '2026-01-01' }, { id: 'c2' }], results: { c1: [null, { id: 'guest', week: 'x' }], c2: 5 } }));
    const list = await clubsBackend().list(new Date('2026-12-22T12:00:00Z'));
    expect(list.map((c) => c.id)).toEqual(['c1']);
  });
});

describe("this tab's online identity", () => {
  it('a damaged saved identity is replaced, not used', () => {
    const ss = new Map<string, string>();
    (globalThis as { sessionStorage?: unknown }).sessionStorage = { getItem: (k: string) => ss.get(k) ?? null, setItem: (k: string, v: string) => void ss.set(k, v), removeItem: (k: string) => void ss.delete(k) };
    try {
      for (const bad of ['null', '5', '{"peer":3}', '[]']) {
        ss.set('jongclub.cloud.peer.v1', bad);
        const id = tabIdentity();
        expect(typeof id.peer).toBe('string');
        expect(id.key.length).toBeGreaterThan(8);
      }
      const keep = tabIdentity();
      expect(tabIdentity()).toEqual(keep);
    } finally {
      delete (globalThis as { sessionStorage?: unknown }).sessionStorage;
    }
  });
});

describe('two tabs open at once', () => {
  it("a save in one tab is taken by the other, so the other tab's next save no longer undoes it", () => {
    const tabB = new EventTarget();
    const a = loadProfile();
    const b = loadProfile();
    let changed = 0;
    const stop = watchProfile(b, () => changed++, tabB);
    a.jongPoints += 500;
    a.owned.push('table-jade');
    saveProfile(a);
    // The browser tells every other tab about the save.
    const ev = Object.assign(new Event('storage'), { key: 'jongclub.profile.v1', newValue: store.get('jongclub.profile.v1') });
    tabB.dispatchEvent(ev);
    expect(changed).toBe(1);
    b.xp += 10;
    saveProfile(b);
    const now = loadProfile();
    expect(now.jongPoints).toBe(a.jongPoints);
    expect(now.owned).toContain('table-jade');
    expect(now.xp).toBe(a.xp + 10);
    // Other keys, a cleared profile and damaged data are ignored.
    for (const [key, newValue] of [['jongclub.settings.v1', '{}'], ['jongclub.profile.v1', null], ['jongclub.profile.v1', '{bad'], ['jongclub.profile.v1', '[]']])
      tabB.dispatchEvent(Object.assign(new Event('storage'), { key, newValue }));
    expect(changed).toBe(1);
    expect(b.jongPoints).toBe(a.jongPoints);
    stop();
  });
});

describe('service worker after a deploy', () => {
  // Runs scripts/pwa/sw.js against small stand-ins for the worker's globals.
  async function worker(shell: string[], opts: { online: boolean }) {
    const src = readFileSync(new URL('../scripts/pwa/sw.js', import.meta.url), 'utf8').replace('__VERSION__', '"v2"').replace('__SHELL__', JSON.stringify(shell)).replace('__AUDIO__', '[]');
    const handlers: Record<string, (e: unknown) => void> = {};
    const caches = new Map<string, Map<string, Response>>();
    const added: Request[] = [];
    const open = async (name: string) => {
      const c = caches.get(name) ?? new Map<string, Response>();
      caches.set(name, c);
      return {
        match: async (r: Request | string) => c.get(typeof r === 'string' ? r : r.url)?.clone(),
        put: async (r: Request | string, res: Response) => void c.set(typeof r === 'string' ? r : r.url, res),
        addAll: async (rs: (Request | string)[]) => {
          for (const r of rs) {
            const req = typeof r === 'string' ? new Request(r) : r;
            added.push(req);
            c.set(req.url, new Response('fresh ' + req.url));
          }
        },
        keys: async () => [...c.keys()].map((k) => new Request(k)),
        delete: async (r: Request) => c.delete(r.url),
      };
    };
    const g = {
      self: { registration: { scope: 'https://club.test/' }, addEventListener: (t: string, f: (e: unknown) => void) => (handlers[t] = f), clients: { claim: async () => {} } },
      caches: {
        open,
        keys: async () => [...caches.keys()],
        delete: async (k: string) => caches.delete(k),
        match: async (r: Request | string) => {
          for (const c of caches.values()) {
            const hit = c.get(typeof r === 'string' ? r : r.url);
            if (hit) return hit.clone();
          }
          return undefined;
        },
      },
      fetch: async (r: Request) => (opts.online ? new Response('net ' + r.url) : Promise.reject(new TypeError('offline'))),
      Request,
      Response,
      URL,
    };
    new Function(...Object.keys(g), src)(...Object.values(g));
    return { handlers, caches, added, open };
  }
  const run = async (h: (e: unknown) => void, e: Record<string, unknown>) => {
    let p: Promise<unknown> | undefined;
    h({ ...e, waitUntil: (x: Promise<unknown>) => (p = x), respondWith: (x: Promise<unknown>) => (p = x) });
    return p;
  };

  it('installs the new shell past the HTTP cache, so it never keeps an old copy of the page', async () => {
    const w = await worker(['./', 'assets/index-new.js'], { online: true });
    await run(w.handlers.install, {});
    expect(w.added.map((r) => r.cache)).toEqual(['reload', 'reload']);
  });

  it("offline, the page still finds the next build's files while the old worker is in charge", async () => {
    // The new worker installed its shell; the old one (another shell list) still answers requests.
    const next = await worker(['./', 'assets/index-new.js'], { online: true });
    await run(next.handlers.install, {});
    const old = await worker(['./', 'assets/index-old.js'], { online: false });
    for (const [k, v] of next.caches) old.caches.set(k, v);
    const req = new Request('https://club.test/assets/index-new.js');
    const res = (await run(old.handlers.fetch, { request: Object.assign(req, {}) })) as Response;
    expect(res).toBeTruthy();
    expect(await res.text()).toBe('fresh https://club.test/assets/index-new.js');
  });
});

describe('saved settings', () => {
  it('a choice the game no longer has falls back to the default (no NaN pauses or animations)', () => {
    store.set('jongclub.settings.v1', JSON.stringify({ speed: 'turbo', hintDepth: 'expert', sort: 'colour', discardLayout: 'spiral', labels: false }));
    const s = loadSettings();
    expect([s.speed, s.hintDepth, s.sort, s.discardLayout, s.labels]).toEqual(['classic', 'beginner', 'suit', undefined, false]);
    store.set('jongclub.settings.v1', JSON.stringify({ speed: 'cinematic', discardLayout: 'pond' }));
    expect([loadSettings().speed, loadSettings().discardLayout]).toEqual(['cinematic', 'pond']);
  });
});

describe('two tabs: season XP and mini-game progress', () => {
  it("season XP earned in another tab is kept when this tab earns some too", async () => {
    const { addSeasonXp, seasonProgress, onSeasonStorage } = await import('../src/progression/season');
    const { seasonAt } = await import('../src/club/seasons');
    const n = seasonAt().number;
    const before = seasonProgress().xp;
    // The other tab saves 300 more.
    const other = JSON.parse(store.get('jongclub.season.v1') ?? '{}');
    other[n] = { season: n, xp: before + 300, claimed: [], bySource: {} };
    store.set('jongclub.season.v1', JSON.stringify(other));
    onSeasonStorage('jongclub.season.v1');
    const { added } = addSeasonXp('lesson', 50);
    expect(added).toBeGreaterThan(0);
    expect(JSON.parse(store.get('jongclub.season.v1')!)[n].xp).toBe(before + 300 + added);
  });

  it("mini-game progress saved in another tab is read again, not overwritten", async () => {
    const { loadMini, saveMini, onMiniStorage, resetMiniCache } = await import('../src/minigames/progress');
    resetMiniCache();
    loadMini();
    const other = { ...JSON.parse(store.get('jongclub.minigames.v1') ?? '{}'), totalEarned: 777 };
    store.set('jongclub.minigames.v1', JSON.stringify(other));
    onMiniStorage('jongclub.minigames.v1');
    loadMini().seen.push('x');
    saveMini();
    expect(JSON.parse(store.get('jongclub.minigames.v1')!).totalEarned).toBe(777);
  });
});

describe('the last AI table (Quick Play)', () => {
  it('damaged fields of a saved table take the defaults instead of breaking Quick Play', async () => {
    const { lastTable } = await import('../src/ui/lastTable');
    store.set('jongclub.lastTable.v1', JSON.stringify({ variation: 'india', length: 'eastRound', difficulty: 'godlike', personalities: ['ghost', 3], houseRules: null, timer: 'x', name: 5 }));
    const t = lastTable();
    expect(t.variation).toBe('india');
    expect(t.difficulty).toBe('casual');
    expect(t.personalities).toEqual(['teacher', 'zen', 'shark']);
    expect(t.houseRules).toBeTypeOf('object');
    expect(t.houseRules).not.toBeNull();
    expect(t.timer).toBe(25);
    expect(typeof t.name).toBe('string');
    for (const raw of ['null', '[]', '7', '{"length":"toString"}']) store.set('jongclub.lastTable.v1', raw), expect(lastTable().variation).toBeTypeOf('string');
    store.set('jongclub.lastTable.v1', JSON.stringify({ variation: 'india', length: 'toString' }));
    expect(lastTable().length).not.toBe('toString');
  });
});

describe('moved cards at the table', () => {
  it('a damaged saved place is ignored instead of throwing when the table opens', async () => {
    const { readSpots } = await import('../src/ui/matchControls');
    const key = 'jongclub.cards.v1';
    for (const raw of ['null', '[]', '5']) store.set(key, raw), expect(readSpots()).toEqual({});
    store.set(key, JSON.stringify({ a: { x: 0.1, y: 0.2 }, b: null, c: { x: 'left', y: 1 } }));
    expect(readSpots()).toEqual({ a: { x: 0.1, y: 0.2 } });
  });
});

describe('small saved switches and counters', () => {
  it('a damaged sign-in nudge counter no longer makes the club ask on every visit', async () => {
    const { loadNudge } = await import('../src/auth/nudge');
    store.set('jongclub.auth.nudge.v1', JSON.stringify({ sessions: 9, askedSession: 8, asks: 3, declines: '3' }));
    const s = loadNudge();
    expect(Object.values(s).every((v) => Number.isFinite(v))).toBe(true);
  });

  it('a damaged reminders save does not switch reminders on', async () => {
    const { reminderPrefs } = await import('../src/ui/reminders');
    store.set('jongclub.reminders.v1', JSON.stringify({ daily: 'no', friend: 1, streak: true }));
    expect(reminderPrefs()).toEqual({ daily: false, friend: false, streak: true, email: false });
  });
});

describe('a ranked game left by reloading the page', () => {
  it('counts as leaving it (fourth place) when the club opens again, once', async () => {
    const { noteRankedOpen, settleRankedLeft, clearRankedOpen } = await import('../src/ui/compete');
    const p = loadProfile();
    const before = { rating: p.rating, games: p.ratedGames };
    noteRankedOpen('ranked:1500,1500,1500', 'india');
    // The page reloads: the same tab opens the club again.
    expect(settleRankedLeft(p)).toBe(true);
    expect(p.ratedGames).toBe(before.games + 1);
    expect(p.rating).toBeLessThan(before.rating);
    expect(loadProfile().ratedGames).toBe(before.games + 1);
    expect(settleRankedLeft(p)).toBe(false);
    // A finished (or properly left) game clears its note.
    noteRankedOpen('ranked:1500,1500,1500', 'india');
    clearRankedOpen();
    expect(settleRankedLeft(p)).toBe(false);
  });

  it('leaves a game still running in another tab alone, but settles one from a tab long gone', async () => {
    const { settleRankedLeft } = await import('../src/ui/compete');
    const p = loadProfile();
    const games = p.ratedGames;
    store.set('jongclub.ranked.open.v1', JSON.stringify({ tag: 'ranked:1400,1500,1600', variation: 'india', tab: 'othertab0000', at: Date.now() - 60_000 }));
    expect(settleRankedLeft(p)).toBe(false);
    expect(p.ratedGames).toBe(games);
    expect(settleRankedLeft(p, Date.now() + 4 * 3600_000)).toBe(true);
    expect(p.ratedGames).toBe(games + 1);
    // A damaged note is dropped without touching the rating.
    for (const bad of ['null', '{"tag":5}', '{bad']) {
      store.set('jongclub.ranked.open.v1', bad);
      expect(settleRankedLeft(p)).toBe(false);
    }
    expect(p.ratedGames).toBe(games + 1);
  });
});
