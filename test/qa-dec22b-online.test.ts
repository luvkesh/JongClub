// QA Dec 22, round 2 (online): lockstep, relay client and server hardening.

import { afterEach, beforeAll, describe, expect, it, vi } from 'vitest';
import { RoomLink } from '../src/net/lockstep';
import type { NamedRoom, PeersChange, RoomPeer } from '../src/net/room';

beforeAll(() => {
  (globalThis as { window?: unknown }).window ??= globalThis;
});

/** An in-memory room shared by several tabs, with the relay's 4 KiB presence cap. */
class FakeHub {
  presence = new Map<string, Record<string, unknown>>();
  rooms: FakeRoom[] = [];
  oversize = 0;
  join(peer: string) {
    const r = new FakeRoom(this, peer);
    this.rooms.push(r);
    this.presence.set(peer, {});
    this.notify();
    return r;
  }
  leave(peer: string) {
    this.presence.delete(peer);
    this.rooms = this.rooms.filter((r) => r.me !== peer);
    this.notify();
  }
  private queued = false;
  notify() {
    if (this.queued) return;
    this.queued = true;
    queueMicrotask(() => {
      this.queued = false;
      for (const r of [...this.rooms]) for (const fn of [...r.fns]) fn({ peers: r.peers(), joined: [], left: [], updated: [] });
    });
  }
}

class FakeRoom implements NamedRoom {
  readonly name = 'jc-test';
  fns = new Set<(c: PeersChange) => void>();
  constructor(
    private hub: FakeHub,
    readonly me: string,
  ) {}
  async presence(patch: Record<string, unknown>) {
    const cur = { ...(this.hub.presence.get(this.me) ?? {}) };
    for (const [k, v] of Object.entries(patch)) if (v === null) delete cur[k];
    else cur[k] = JSON.parse(JSON.stringify(v));
    if (new TextEncoder().encode(JSON.stringify(cur)).length > 4096) {
      this.hub.oversize++;
      throw new Error('invalid_argument');
    }
    this.hub.presence.set(this.me, cur);
    this.hub.notify();
  }
  peers(): RoomPeer[] {
    return [...this.hub.presence].map(([peer, presence]) => ({ peer, presence, by: null, isMe: peer === this.me, sameTab: peer === this.me, kind: 'viewer', guest: false, updatedAt: 0 }));
  }
  onPeers(fn: (c: PeersChange) => void) {
    this.fns.add(fn);
    return () => this.fns.delete(fn);
  }
  connected() {
    return true;
  }
  async leave() {
    this.hub.leave(this.me);
  }
}

const fakeGame = { state: { round: { wind: 0, dealer: 0, repeat: 0 }, riichiPot: 0 }, players: [0, 1, 2, 3].map(() => ({ score: 25000 })) } as never;

describe('seat hand-overs and returns over a long game', () => {
  const links: RoomLink[] = [];
  afterEach(() => {
    for (const l of links.splice(0)) l.close();
    vi.useRealTimers();
  });

  it('a return early in the game is not forgotten by the guests after many later returns (no desync)', async () => {
    vi.useFakeTimers();
    const hub = new FakeHub();
    const seats = ['h', 'g1', 'g2', 'w'];
    const pids = [null, 'pidg1', 'pidg2', 'pidw'];
    const host = new RoomLink(hub.join('h'), seats, 'h', true, pids);
    const w = new RoomLink(hub.join('w'), seats, 'h', false, pids);
    hub.join('g2');
    links.push(host, w);
    for (const l of [host, w]) l.handStarted(0, fakeGame);
    // g1 never shows up: seat 1 goes to an AI, then they come back under a new label.
    const onHost = host.next(1, 0, 3);
    await vi.advanceTimersByTimeAsync(7500);
    expect(await onHost).toBe('ai');
    const g1b = hub.join('g1b');
    await g1b.presence({ role: 'player', pid: 'pidg1', play: { rejoin: 1, seat: 1, at: 1 } });
    await vi.advanceTimersByTimeAsync(1100);
    expect(host.returning(1)).toEqual([1]);
    // Seat 2's player hops between tabs every hand for a long game.
    let prev = 'g2';
    for (let hand = 1; hand <= 12; hand++) {
      for (const l of [host, w]) l.handStarted(hand, fakeGame);
      await g1b.presence({ play: null });
      const label = `g2t${hand}`;
      hub.leave(prev);
      const r = hub.join(label);
      await r.presence({ role: 'player', pid: 'pidg2', play: { rejoin: 1, seat: 2, at: 100 + hand } });
      prev = label;
      await vi.advanceTimersByTimeAsync(1100);
    }
    // The host and its guests still agree that seat 1 is the returned human, not the AI.
    expect(host.aiAt(1, 12, 5)).toBe(false);
    expect(w.aiAt(1, 12, 5)).toBe(false);
    expect(hub.oversize).toBe(0);
  });
});

describe('relay labels', () => {
  const sock = () => ({ send() {}, close() {}, on() {} });
  it('after the relay restarts (a deploy), nobody can take another tab’s label by asking for it first', async () => {
    const hubPath = '../server/rooms.js';
    const { RoomHub } = (await import(/* @vite-ignore */ hubPath)) as unknown as { RoomHub: new () => { attach(ws: unknown, ask: unknown, user: unknown): { peer: string } } };
    const key = 'victim-resume-key-0123456789';
    const victim = new RoomHub().attach(sock(), { peer: 'victimtab1234', key }, null);
    const label = victim.peer;
    // The relay restarts: it remembers nothing. A stranger who saw the label in the lobby asks for it first.
    const fresh = new RoomHub();
    const mallory = fresh.attach(sock(), { peer: label, key: 'mallory-key-0123456789abc' }, null);
    expect(mallory.peer).not.toBe(label);
    // The tab itself comes back and keeps its label (its seat at the table).
    expect(fresh.attach(sock(), { peer: label, key }, null).peer).toBe(label);
    // And on a relay that never restarted, the same tab keeps it too.
    expect(new RoomHub().attach(sock(), { peer: label, key }, null).peer).toBe(label);
  });
});

/** WebSocket stand-in that talks to a real RoomHub in memory (as in qa-dec22-online.test.ts). */
async function relayWs() {
  const hubPath = '../server/rooms.js';
  const { RoomHub } = (await import(/* @vite-ignore */ hubPath)) as unknown as { RoomHub: new () => { attach(ws: unknown, ask: unknown, user: unknown): unknown } };
  const hub = new RoomHub();
  class FakeWs {
    onmessage: ((e: { data: string }) => void) | null = null;
    onclose: ((e: { code: number }) => void) | null = null;
    server: { handlers: Record<string, (x?: unknown) => void>; closed: boolean; close(code?: number): void };
    constructor(url: string) {
      const q = new URL(url).searchParams;
      const self = this;
      const server = {
        handlers: {} as Record<string, (x?: unknown) => void>,
        closed: false,
        send(text: string) {
          if (!server.closed) setTimeout(() => self.onmessage?.({ data: text }), 0);
        },
        close(code = 1000) {
          if (server.closed) return;
          server.closed = true;
          server.handlers.close?.();
          setTimeout(() => self.onclose?.({ code }), 0);
        },
        on(ev: string, fn: (x?: unknown) => void) {
          server.handlers[ev] = fn;
        },
      };
      this.server = server;
      setTimeout(() => hub.attach(server, { peer: q.get('peer'), key: q.get('key') }, null), 0);
    }
    send(text: string) {
      if (!this.server.closed) this.server.handlers.message?.(text);
    }
    close() {
      this.server.close(1000);
    }
  }
  const g = globalThis as { WebSocket?: unknown };
  const before = g.WebSocket;
  g.WebSocket = FakeWs;
  return { hub, restore: () => (g.WebSocket = before) };
}

const wait = (ms: number) => new Promise((r) => setTimeout(r, ms));

describe('relay client', () => {
  it('a presence patch the relay refused for coming too fast still reaches the others', async () => {
    const { restore } = await relayWs();
    const { CloudSocket } = await import('../src/net/cloud');
    const a = new CloudSocket('http://relay.test', () => null, { peer: 'aaaaaaaaaaaa', key: 'a'.repeat(24) });
    const b = new CloudSocket('http://relay.test', () => null, { peer: 'bbbbbbbbbbbb', key: 'b'.repeat(24) });
    try {
      await a.join('jc-abcde');
      await b.join('jc-abcde');
      // A burst past the relay's limit (a host catching up, a Charleston): the last word must still land.
      const sent: Promise<unknown>[] = [];
      for (let n = 1; n <= 60; n++) sent.push(a.presence('jc-abcde', { play: { n } }).catch(() => null));
      await Promise.all(sent);
      await wait(2500);
      const seen = b.peersOf('jc-abcde').find((p) => p.peer === a.peer)?.presence?.play as { n?: number } | undefined;
      expect(seen?.n).toBe(60);
    } finally {
      a.close();
      b.close();
      restore();
    }
  }, 10000);
});

describe('club server input', () => {
  it('odd request values are refused or ignored, never a crash or an "[object Object]" name', async () => {
    const { startServer } = await import('../server/app.js');
    const s = await startServer({ port: 0, env: { JONGCLUB_STORE: 'memory', SESSION_SECRET: 'qa' } });
    const call = async (path: string, o: { method?: string; body?: unknown; token?: string } = {}) => {
      const r = await fetch(s.url + path, {
        method: o.method ?? (o.body ? 'POST' : 'GET'),
        headers: { 'content-type': 'application/json', ...(o.token ? { authorization: `Bearer ${o.token}` } : {}) },
        body: o.body ? JSON.stringify(o.body) : undefined,
      });
      return { status: r.status, data: (await r.json()) as Record<string, any> };
    };
    try {
      // A name that is an object made the server throw (500).
      expect((await call('/auth/register', { body: { name: { toString: 1 }, email: 'odd@x.io', password: 'long enough' } })).status).toBe(400);
      const toks: string[] = [];
      for (let i = 0; i < 4; i++) {
        const r = await call('/auth/register', { body: { name: `P${i}`, email: `p${i}@x.io`, password: 'long enough' } });
        toks.push(r.data.token);
        await call('/profile', { method: 'PUT', token: r.data.token, body: { fields: { ratedGames: { v: 2, t: 1 }, rating: { v: 1000 + i, t: 1 } } } });
      }
      // A profile name that is not text does not rename the account.
      await call('/profile', { method: 'PUT', token: toks[0], body: { fields: { name: { v: { a: 1 }, t: 5 } } } });
      expect((await call('/me', { token: toks[0] })).data.user.name).toBe('P0');
      const lb = (await call('/leaderboard')).data.rows as { name: string }[];
      expect(lb.map((r) => r.name)).not.toContain('[object Object]');
      // A negative limit no longer cuts players off the end of the board.
      expect((await call('/leaderboard?limit=-2')).data.rows).toHaveLength(4);
      expect((await call('/leaderboard?limit=2')).data.rows).toHaveLength(2);
      // House rules that are not an object are dropped (not spelled out letter by letter).
      const club = (await call('/clubs', { token: toks[1], body: { name: 'Jade', houseRules: 'abc' } })).data.club;
      expect(club.houseRules).toEqual({});
      expect((await call('/clubs', { token: toks[1], body: { name: { x: 1 } } })).status).toBe(400);
      // A body over the limit is answered with 413 (the page can say why), not a dropped connection.
      const big = await fetch(s.url + '/auth/login', { method: 'POST', body: JSON.stringify({ email: 'x'.repeat(400 * 1024) }) });
      expect(big.status).toBe(413);
      expect((await call('/health')).status).toBe(200);
    } finally {
      await s.close();
    }
  }, 20000);
});

// JSON can carry {"toString": 1}: String() and Number() of that throw, and so do < and >.
const POISON = JSON.parse('{"toString":1}');

describe('hostile presence cannot break other players’ pages', () => {
  const links: RoomLink[] = [];
  afterEach(() => {
    for (const l of links.splice(0)) l.close();
    vi.useRealTimers();
  });

  it('the lobby lists people and tables even when one advert is made of poison values', async () => {
    const { Club, whoOf } = await import('../src/net/session');
    const peer = (label: string, presence: Record<string, unknown>) => ({ peer: label, presence, by: null, isMe: false, sameTab: false, kind: 'viewer', guest: true, updatedAt: 0 }) as RoomPeer;
    const peers = [
      peer('evil', { who: { name: POISON }, table: { code: 'abcde', title: POISON, variation: POISON, length: POISON, seated: POISON, timer: POISON, since: POISON } }),
      peer('good', { who: { name: 'Mei' }, table: { code: 'fghij', title: 'Tea', variation: 'classic', length: 'eastRound', seated: 2 } }),
    ];
    const lobby = { peers: () => peers, onPeers: () => () => {}, presence: async () => {}, connected: () => true, leave: async () => {}, join: async () => null, name: 'lobby' };
    type ClubApi = { online(): { who: { name: string } }[]; tables(): { code: string; seated: number }[] };
    const club = new (Club as unknown as new (l: unknown, db: unknown, uid: unknown) => ClubApi)(lobby, null, null);
    expect(() => whoOf(peers[0])).not.toThrow();
    expect(whoOf(peers[0]).name).toBe('Guest');
    expect(club.online().map((p) => p.who.name)).toEqual(['Guest', 'Mei']);
    const tables = club.tables();
    expect(tables.map((t) => t.code).sort()).toEqual(['abcde', 'fghij']);
    expect(tables.find((t) => t.code === 'abcde')!.seated).toBe(1);
  }, 30000);

  it('a seated player publishing poison reactions or a poison host epoch does not stop the table', async () => {
    const hub = new FakeHub();
    const seats = ['h', 'g', 'm', null];
    const host = new RoomLink(hub.join('h'), seats, 'h', true);
    const guest = new RoomLink(hub.join('g'), seats, 'h', false);
    const evil = hub.join('m');
    links.push(host, guest);
    for (const l of [host, guest]) l.handStarted(0, fakeGame);
    await evil.presence({ role: 'host', he: POISON, play: { re: { e: 'thumbsUp', n: POISON } } });
    await new Promise((r) => setTimeout(r, 0));
    // The table still moves: a guest's discard reaches the host and comes back to the other guest.
    const g2 = new RoomLink(hub.join('g2'), ['h', 'g', 'g2', null], 'h', false);
    links.push(g2);
    guest.publish(0, 1, { t: 'd', s: 1, id: 5 });
    expect(await host.next(1, 0, 1)).toEqual({ t: 'd', s: 1, id: 5 });
    expect(await g2.next(1, 0, 1)).toEqual({ t: 'd', s: 1, id: 5 });
  });
});

describe('relay reports', () => {
  it('a player whose name is a poison object can still be reported', async () => {
    const hubPath = '../server/rooms.js';
    const { RoomHub } = (await import(/* @vite-ignore */ hubPath)) as unknown as {
      RoomHub: new () => { attach(ws: unknown, ask: unknown, user: unknown): { peer: string }; onMessage(c: unknown, t: string): void; onReport: ((r: { who: string; reason: string }) => void) | null };
    };
    const hub = new RoomHub();
    const reports: { who: string; reason: string }[] = [];
    hub.onReport = (r) => reports.push(r);
    const sock = () => ({ sent: [] as string[], send(t: string) { this.sent.push(t); }, close() {}, on() {} });
    const a = hub.attach(sock(), { peer: '', key: 'a'.repeat(20) }, null);
    const b = hub.attach(sock(), { peer: '', key: 'b'.repeat(20) }, null);
    hub.onMessage(a, JSON.stringify({ t: 'join', room: 'jc-abcde', id: 1 }));
    hub.onMessage(b, JSON.stringify({ t: 'join', room: 'jc-abcde', id: 1 }));
    hub.onMessage(b, JSON.stringify({ t: 'presence', room: 'jc-abcde', patch: { who: { name: { toString: 1 } } }, id: 2 }));
    hub.onMessage(a, JSON.stringify({ t: 'report', room: 'jc-abcde', peer: b.peer, reason: 'cheating', id: 3 }));
    expect(reports).toHaveLength(1);
    expect(reports[0].reason).toBe('cheating');
    expect(reports[0].who).toBe('');
  });
});

describe('who a guest follows as host', () => {
  it('a visitor announcing itself as a newer host does not replace the real table for the guests', async () => {
    const { TableSession } = await import('../src/net/session');
    const peer = (label: string, presence: Record<string, unknown>, me = false) => ({ peer: label, presence, by: null, isMe: me, sameTab: me, kind: 'viewer', guest: true, updatedAt: 0 }) as RoomPeer;
    const cfg = { variation: 'classic', length: 'eastRound', houseRules: {} };
    const real = { title: 'Real', cfg, seats: ['h', 'g', null, null], ranked: false, start: { seed: 1, seats: [{ kind: 'human', name: 'H', peer: 'h' }, { kind: 'human', name: 'G', peer: 'g' }, { kind: 'ai', name: 'A' }, { kind: 'ai', name: 'B' }] } };
    const fake = { title: 'Fake', cfg, seats: ['m', 'g', null, null], ranked: false, start: { seed: 666, seats: [{ kind: 'human', name: 'M', peer: 'm' }, { kind: 'human', name: 'G', peer: 'g' }, { kind: 'ai', name: 'A' }, { kind: 'ai', name: 'B' }] } };
    const peers = [peer('h', { role: 'host', who: { name: 'Hana' }, table: real }), peer('g', { role: 'player' }, true), peer('m', { role: 'host', he: 5, who: { name: 'Mallory' }, table: fake })];
    const room = { name: 'jc-abcde', peers: () => peers, onPeers: () => () => {}, presence: async () => {}, connected: () => true, leave: async () => {}, status: () => ({ room: 'on', store: 'none', error: null }) };
    const s = new (TableSession as unknown as new (...a: unknown[]) => InstanceType<typeof TableSession>)({ uid: null, advertise() {} }, room, 'abcde', false, { name: 'G' }, true);
    expect(s.table()?.start?.seed).toBe(1);
    expect(s.hostName()).toBe('Hana');
    // A real move of hosting (to the seated guest, after the host left) is still followed.
    peers.splice(0, 1, peer('g2', { role: 'host', he: 1, who: { name: 'Gina' }, table: real }));
    real.seats[1] = 'g2';
    expect(s.hostName()).toBe('Gina');
    s.link()?.close();
  }, 30000);
});

describe('who a guest follows as host (before the start)', () => {
  it('the host is followed while its first advert has no one seated yet', async () => {
    const { TableSession } = await import('../src/net/session');
    const peer = (label: string, presence: Record<string, unknown>, me = false) => ({ peer: label, presence, by: null, isMe: me, sameTab: me, kind: 'viewer', guest: true, updatedAt: 0 }) as RoomPeer;
    const cfg = { variation: 'classic', length: 'eastRound', houseRules: {} };
    const table = { title: 'Real', cfg, seats: [null, null, null, null] as (string | null)[], ranked: false };
    const peers = [peer('h', { role: 'host', who: { name: 'Hana' }, table }), peer('g', { role: 'player' }, true)];
    const room = { name: 'jc-abcde', peers: () => peers, onPeers: () => () => {}, presence: async () => {}, connected: () => true, leave: async () => {}, status: () => ({ room: 'on', store: 'none', error: null }) };
    const s = new (TableSession as unknown as new (...a: unknown[]) => InstanceType<typeof TableSession>)({ uid: null, advertise() {} }, room, 'abcde', false, { name: 'G' }, true);
    expect(s.table()?.title).toBe('Real');
    peers[0] = peer('h', { role: 'host', who: { name: 'Hana' }, table: { ...table, title: 'Real 2', seats: ['h', 'g', null, null] } });
    expect(s.table()?.title).toBe('Real 2');
    expect(s.hostName()).toBe('Hana');
  }, 30000);
});
