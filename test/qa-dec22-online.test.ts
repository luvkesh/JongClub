// QA Dec 22 (online): live-table hardening found in a deep pass over src/net and the relay.

import { afterEach, beforeAll, describe, expect, it, vi } from 'vitest';
import { AiPlayer } from '../src/ai/players';
import { MahjongGame } from '../src/engine/game';
import { applyAction, decisionAction, handSeed, isLegalAction, type Action } from '../src/net/actions';
import { RoomLink } from '../src/net/lockstep';
import { profileFor } from '../src/net/replay';
import type { NamedRoom, PeersChange, RoomPeer } from '../src/net/room';
import type { TableConfig } from '../src/ui/match';

beforeAll(() => {
  (globalThis as { window?: unknown }).window ??= globalThis;
});

/** An in-memory room shared by several tabs (as in net-lockstep.test.ts). */
class FakeHub {
  presence = new Map<string, Record<string, unknown>>();
  rooms: FakeRoom[] = [];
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

const flush = () => new Promise((r) => setTimeout(r, 0));

describe('the host refuses decisions the engine would not accept', () => {
  const links: RoomLink[] = [];
  afterEach(() => {
    links.splice(0).forEach((l) => l.close());
    vi.useRealTimers();
  });

  it('an out-of-turn or made-up decision hands that seat to an AI on every client instead of breaking the table', async () => {
    const hub = new FakeHub();
    const host = new RoomLink(hub.join('h'), ['h', 'g', 'm', null], 'h', true);
    const guest = new RoomLink(hub.join('g'), ['h', 'g', 'm', null], 'h', false);
    const bad = new RoomLink(hub.join('m'), ['h', 'g', 'm', null], 'h', false);
    links.push(host, guest, bad);
    // Seat 2's page claims a discard of a tile it does not hold.
    bad.publish(0, 5, { t: 'd', s: 2, id: 9999 });
    const refuse = (a: Action) => !(a.t === 'd' && a.id === 9999);
    const atHost = host.next(2, 0, 5, refuse);
    const atGuest = guest.next(2, 0, 5);
    expect(await atHost).toBe('ai');
    await flush();
    // The guest never sees the bad decision: it follows the host's takeover.
    expect(await atGuest).toBe('ai');
    expect(guest.aiAt(2, 0, 5)).toBe(true);
  });

  it('a decision the check accepts is mirrored as before', async () => {
    const hub = new FakeHub();
    const host = new RoomLink(hub.join('h'), ['h', 'g', null, null], 'h', true);
    const guest = new RoomLink(hub.join('g'), ['h', 'g', null, null], 'h', false);
    links.push(host, guest);
    guest.publish(0, 2, { t: 'd', s: 1, id: 12 });
    expect(await host.next(1, 0, 2, () => true)).toEqual({ t: 'd', s: 1, id: 12 });
    // A check that throws counts as a refusal (never an exception in the table loop).
    guest.publish(0, 3, { t: 'd', s: 1, id: 13 });
    expect(
      await host.next(1, 0, 3, () => {
        throw new Error('boom');
      }),
    ).toBe('ai');
  });

  // Live tables gather Charleston passes, votes, exchanges and card picks from every seat before
  // committing any, and the host checks each one against the position before the first commit.
  // Every move an honest page makes must pass that check, or players would lose their seats.
  const variations: [string, Record<string, unknown>][] = [
    ['american', {}],
    ['india', {}],
    ['uae', {}],
    ['riichi', {}],
    ['classic', {}],
    ['sanma', {}],
  ];
  for (const [variation, houseRules] of variations) {
    it(`${variation}: every honest decision passes the host's check where the table waits for it`, () => {
      const config = { variation, length: 'eastSouth', houseRules } as unknown as TableConfig;
      const profile = profileFor(config);
      const n = profile.players;
      const names = ['A', 'B', 'C', 'D'].slice(0, n);
      let checked = 0;
      for (const seed of [11]) {
        const g = new MahjongGame(profile, names, seed);
        for (let hand = 0; hand < 4; hand++) {
          const ais = names.map((_, s) => new AiPlayer(s, 'strategic', 'shark', handSeed(seed + s * 7, hand)));
          g.startHand(handSeed(seed, hand));
          const expectOk = (a: Action) => {
            checked++;
            if (!isLegalAction(g, a)) throw new Error(`${variation} seed ${seed} hand ${hand}: honest ${JSON.stringify(a)} refused in ${g.state.phase.kind}`);
          };
          const gathered = (make: (s: number) => Action) => {
            const all = names.map((_, s) => make(s));
            all.forEach(expectOk);
            for (const a of all) applyAction(g, a);
          };
          for (let steps = 0; g.state.phase.kind !== 'handOver' && steps < 4000; steps++) {
            const ph = g.state.phase;
            if (ph.kind === 'charleston') gathered((s) => ({ t: 'cp', s, ids: ais[s].charlestonPass(g).map((t) => t.id) }));
            else if (ph.kind === 'charlestonVote') {
              const votes = names.map((_, s) => ({ t: 'cv', s, v: ais[s].charlestonVote(g) ? 1 : 0 }) as Action);
              votes.forEach(expectOk);
              for (const v of votes) if (g.state.phase.kind === 'charlestonVote') applyAction(g, v);
            } else if (ph.kind === 'wallExchange') gathered((s) => ({ t: 'wx', s, ids: ais[s].wallExchangePick(g).map((t) => t.id) }));
            else if (ph.kind === 'ticTacToe') gathered((s) => ({ t: 'tt', s, ids: ais[s].ticTacToePick(g).map((t) => t.id) }));
            else if (ph.kind === 'cardPick') gathered((s) => ({ t: 'sc', s, c: ais[s].cardPick(g) }));
            else if (ph.kind === 'roundChoice') {
              const a: Action = { t: 'rc', s: ph.seat, c: ais[ph.seat].roundChoice(g) };
              expectOk(a);
              applyAction(g, a);
            } else if (ph.kind === 'exchangeChoice') {
              const c = ais[ph.seat].exchangeChoice(g);
              let a: Action = { t: 'gx', s: ph.seat, p: c.passes, w: c.wall };
              if (g.state.exchange?.india) {
                // As the table commits it: one question at a time.
                const step = ph.step ?? 'ttt';
                const ttt = step === 'ttt' || step === 'tttMore';
                const raw = ttt ? c.passes : c.wall;
                const v = (step === 'ttt' || step === 'wall' ? (raw > 0 ? 1 : 0) : raw === 3 ? 3 : 1) as 0 | 1 | 3;
                a = { t: 'gx', s: ph.seat, p: ttt ? v : 0, w: ttt ? 0 : v };
              }
              expectOk(a);
              applyAction(g, a);
            } else if (ph.kind === 'turn') {
              const a = decisionAction(ph.seat, ais[ph.seat].decideTurn(g));
              expectOk(a);
              applyAction(g, a);
            } else if (ph.kind === 'claims') {
              for (const s of g.pendingClaimSeats()) {
                const cur = g.state.phase;
                if (cur.kind !== 'claims') break;
                const a: Action = { t: 'c', s, r: ais[s].decideClaim(g, cur.options[s], cur.tile.kind) };
                expectOk(a);
                applyAction(g, a);
              }
            } else throw new Error(`unhandled phase ${(ph as { kind: string }).kind}`);
          }
          if (g.advance()) break;
        }
      }
      expect(checked).toBeGreaterThan(50);
    });
  }

  it('decisions of the wrong kind for the moment are refused (a discard sent to a claim window)', () => {
    const g = new MahjongGame(profileFor({ variation: 'classic', length: 'oneHand', houseRules: {} } as unknown as TableConfig), ['A', 'B', 'C', 'D'], 5);
    g.startHand(5);
    const d = g.dealer;
    applyAction(g, { t: 'd', s: d, id: g.players[d].hand[0].id });
    if (g.state.phase.kind !== 'claims') return;
    const s = g.pendingClaimSeats()[0];
    expect(isLegalAction(g, { t: 'd', s, id: g.players[s].hand[0].id })).toBe(false);
    expect(isLegalAction(g, { t: 'c', s, r: { type: 'pass' } })).toBe(true);
  });
});

describe('a peer cannot speak for this tab in the merged peers list', () => {
  it('another page whose presence claims our tab label is ignored', async () => {
    const { MeshRoom } = await import('../src/net/mesh');
    const { TAB } = await import('../src/net/dbroom');
    const peers: RoomPeer[] = [
      { peer: 'me', by: null, isMe: true, sameTab: true, kind: 'viewer', guest: true, presence: { tab: TAB, role: 'player' }, updatedAt: 0 },
      { peer: 'mallory', by: null, isMe: false, sameTab: false, kind: 'viewer', guest: true, presence: { tab: TAB, role: 'host', play: { log: ['0:d0.1'] } }, updatedAt: 0 },
    ];
    const room = { name: 'jc-x', presence: async () => {}, peers: () => peers, onPeers: () => () => {}, connected: () => true, leave: async () => {} } as NamedRoom;
    const mesh = new MeshRoom('jc-x', room, null);
    const mine = mesh.peers().filter((p) => p.peer === TAB);
    expect(mine).toHaveLength(1);
    expect(mine[0].isMe && mine[0].sameTab).toBe(true);
    expect(mine[0].presence.role).toBe('player');
    // Whatever order the room lists them in.
    peers.reverse();
    const mesh2 = new MeshRoom('jc-x', room, null);
    expect(mesh2.peers().find((p) => p.peer === TAB)?.presence.role).toBe('player');
  });
});

describe('hosting moves only to a seated player', () => {
  const links: RoomLink[] = [];
  afterEach(() => links.splice(0).forEach((l) => l.close()));

  it('a watcher announcing itself as a newer host neither deposes the host nor redirects the guests', async () => {
    const hub = new FakeHub();
    const hostRoom = hub.join('h');
    const host = new RoomLink(hostRoom, ['h', 'g', null, null], 'h', true);
    const guest = new RoomLink(hub.join('g'), ['h', 'g', null, null], 'h', false);
    links.push(host, guest);
    host.handStarted(0, { state: { round: { wind: 0, dealer: 0, repeat: 0 }, riichiPot: 0 }, players: [0, 1, 2, 3].map(() => ({ score: 25000 })) } as never);
    let deposed = false;
    host.onDeposed = () => (deposed = true);
    const w = hub.join('w');
    await w.presence({ role: 'host', he: 9, play: { h: 0, log: ['4:d1.77'] } });
    await flush();
    await flush();
    expect(deposed).toBe(false);
    expect(host.isClosed).toBe(false);
    // The guest still takes seat 1's decision only from the real host.
    const got = guest.next(1, 0, 4);
    guest.publish(0, 4, { t: 'd', s: 1, id: 12 });
    const atHost = await Promise.race([host.next(1, 0, 4), new Promise((r) => setTimeout(() => r('timeout'), 1500))]);
    expect(atHost).toEqual({ t: 'd', s: 1, id: 12 });
    expect(await Promise.race([got, new Promise((r) => setTimeout(() => r('timeout'), 1500))])).toEqual({ t: 'd', s: 1, id: 12 });
  });
});

describe('relay socket', () => {
  it('two tabs sharing one saved identity (a duplicated tab) settle on two labels instead of knocking each other off', async () => {
    const hubPath = '../server/rooms.js';
    const { RoomHub } = (await import(/* @vite-ignore */ hubPath)) as unknown as { RoomHub: new () => { attach(ws: unknown, ask: unknown, user: unknown): unknown; conns: Map<string, unknown> } };
    const { CloudSocket } = await import('../src/net/cloud');
    const hub = new RoomHub();
    let hellos = 0;
    class FakeWs {
      onmessage: ((e: { data: string }) => void) | null = null;
      onclose: ((e: { code: number }) => void) | null = null;
      private server: { handlers: Record<string, (x?: unknown) => void>; closed: boolean; close(code?: number): void };
      constructor(url: string) {
        const q = new URL(url).searchParams;
        const self = this;
        const server = {
          handlers: {} as Record<string, (x?: unknown) => void>,
          closed: false,
          send(text: string) {
            if (server.closed) return;
            if (text.includes('"hello"')) hellos++;
            setTimeout(() => self.onmessage?.({ data: text }), 0);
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
    const id = { peer: 'abcdefghjkmnpq', key: 'k'.repeat(24) };
    const a = new CloudSocket('http://relay.test', () => null, { ...id });
    const b = new CloudSocket('http://relay.test', () => null, { ...id });
    try {
      await new Promise((r) => setTimeout(r, 3000));
      expect(a.connected && b.connected).toBe(true);
      expect(a.peer).not.toBe(b.peer);
      // One knock-off and one fresh connection, not a reconnect every half second.
      expect(hellos).toBeLessThanOrEqual(4);
    } finally {
      a.close();
      b.close();
      g.WebSocket = before;
    }
  }, 10000);

  it('on the relay (no club server) a player has no made-up user id, so a new tab can take the seat back by device', async () => {
    const { cloudUser } = await import('../src/net/cloud');
    const { samePlayer } = await import('../src/net/lockstep');
    expect(await cloudUser().id()).toBe('');
    // What a new tab of the same browser presents, against the seat it held.
    expect(samePlayer({ pid: 'tab1', dev: 'dev1' }, { pid: 'tab2', dev: 'dev1' })).toBe(1);
  });
});
