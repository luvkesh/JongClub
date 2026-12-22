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
