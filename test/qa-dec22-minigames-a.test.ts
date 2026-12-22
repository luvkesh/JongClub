// QA Dec 22 (minigames-a): random play through ten games (one finish at most, sane results,
// payouts within the daily cap), Rush's "1 life left" in the singular, a damaged mini-game save
// that no longer breaks every game, and late sparkles that stay off the next board. Games run
// through def.start() on the stub board and host of the round-3 tests (tweens finish at once).

import playSrc from '../src/minigames/play.ts?raw';
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import * as THREE from 'three';
import { Rng } from '../src/engine/rng';
import { miniGame } from '../src/minigames/registry';
import { MINI_DAILY_CAP, earnedToday, loadMini, payout, resetMiniCache } from '../src/minigames/progress';
import { useLang } from '../src/i18n';
import type { MiniGameDef, MiniHost, MiniLevel, MiniResult, MiniSession } from '../src/minigames/types';
import '../src/minigames/games';

const g = globalThis as unknown as { window?: unknown; innerWidth?: number; innerHeight?: number };

const store = new Map<string, string>();
(globalThis as unknown as { localStorage: Storage }).localStorage = {
  getItem: (k: string) => store.get(k) ?? null,
  setItem: (k: string, v: string) => void store.set(k, v),
  removeItem: (k: string) => void store.delete(k),
  clear: () => store.clear(),
  key: () => null,
  length: 0,
} as Storage;

// ------------------------------------------------------------ stub board and host

interface STile {
  kind: number;
  alive: boolean;
  pos: THREE.Vector3;
  quat: THREE.Quaternion;
  scale: number;
  look: string;
}

class StubBoard {
  readonly w = 0.75;
  readonly h = 1;
  readonly d = 0.55;
  readonly root = new THREE.Group();
  fitExtra: THREE.Box3 | null = null;
  tiles = new Map<number, STile>();
  pulsingIds: number[] = [];
  builds = 0;
  shakes = 0;
  build(specs: { id: number; kind: number; pos: THREE.Vector3; quat?: THREE.Quaternion }[]) {
    this.builds++;
    this.tiles.clear();
    for (const s of specs) {
      if (this.tiles.has(s.id)) throw new Error(`duplicate tile id ${s.id}`);
      if (!Number.isInteger(s.kind) || s.kind < 0 || s.kind > 41) throw new Error(`bad kind ${s.kind}`);
      this.tiles.set(s.id, { kind: s.kind, alive: true, pos: s.pos.clone(), quat: (s.quat ?? new THREE.Quaternion()).clone(), scale: 1, look: 'normal' });
    }
  }
  private t(id: number) {
    const t = this.tiles.get(id);
    if (!t) throw new Error(`no tile ${id}`);
    return t;
  }
  has(id: number) {
    return !!this.tiles.get(id)?.alive;
  }
  kindOf(id: number) {
    return this.tiles.get(id)?.kind ?? -1;
  }
  ids() {
    return [...this.tiles].filter(([, t]) => t.alive).map(([id]) => id);
  }
  pose(id: number) {
    const t = this.tiles.get(id);
    return t ? { pos: t.pos.clone(), quat: t.quat.clone(), scale: t.scale } : null;
  }
  busy() {
    return false;
  }
  get moving() {
    return false;
  }
  setLook(id: number, look: string) {
    this.t(id).look = look;
  }
  look(id: number) {
    return this.tiles.get(id)?.look ?? 'normal';
  }
  looks(fn: (id: number) => string) {
    for (const [id, t] of this.tiles) if (t.alive) t.look = fn(id);
  }
  pulse(ids: number[]) {
    this.pulsingIds = ids;
  }
  shake(id: number) {
    this.t(id);
    this.shakes++;
  }
  moveTo(id: number, to: { pos?: THREE.Vector3; quat?: THREE.Quaternion; scale?: number }, o: { done?: () => void } = {}) {
    const t = this.t(id);
    if (to.pos) {
      if (![to.pos.x, to.pos.y, to.pos.z].every(Number.isFinite)) throw new Error(`NaN move for ${id}`);
      t.pos.copy(to.pos);
    }
    if (to.quat) t.quat.copy(to.quat);
    if (to.scale !== undefined) t.scale = to.scale;
    o.done?.();
  }
  place(id: number, p: { pos?: THREE.Vector3; quat?: THREE.Quaternion; scale?: number }) {
    this.moveTo(id, p);
  }
  remove(id: number, o: { done?: () => void } = {}) {
    // Like TileBoard: a tile that is not there is left alone.
    const t = this.tiles.get(id);
    if (!t?.alive) return;
    t.alive = false;
    t.scale = 0.001;
    o.done?.();
  }
  hide(id: number) {
    const t = this.t(id);
    t.alive = false;
    t.scale = 0.001;
  }
  restore(id: number, p: { pos: THREE.Vector3; quat: THREE.Quaternion }) {
    const t = this.t(id);
    t.alive = true;
    t.scale = 1;
    t.pos.copy(p.pos);
    t.quat.copy(p.quat);
  }
  revive(id: number, p: { pos?: THREE.Vector3; quat?: THREE.Quaternion }) {
    const t = this.t(id);
    t.alive = true;
    t.scale = 1;
    this.moveTo(id, p);
  }
  setKind(id: number, kind: number) {
    if (!Number.isInteger(kind) || kind < 0 || kind > 41) throw new Error(`bad kind ${kind}`);
    this.t(id).kind = kind;
  }
  bounds() {
    return new THREE.Box3(new THREE.Vector3(-1, 0, -1), new THREE.Vector3(1, 1, 1));
  }
  /** Felt taps land where the test says. */
  felt: THREE.Vector3 | null = null;
  feltPoint() {
    return this.felt ? this.felt.clone() : null;
  }
  pick() {
    return null;
  }
  toScreen() {
    return { x: 0, y: 0 };
  }
}

type FinishArg = Parameters<MiniHost['finish']>[0];

interface Run {
  id: string;
  def: MiniGameDef;
  s: MiniSession;
  host: MiniHost;
  board: StubBoard;
  finishes: MiniResult[];
  toasts: string[];
  stats: Record<string, string | null>;
  counts: { hints: number; undos: number; shuffles: number };
  /** Private state of the session (white-box checks). */
  p: Record<string, any>;
  level: MiniLevel;
  paused: boolean;
}

function start(id: string, level: MiniLevel, seed: number, options: Record<string, string> = {}): Run {
  const def = miniGame(id)!;
  const board = new StubBoard();
  const finishes: MiniResult[] = [];
  const toasts: string[] = [];
  const stats: Record<string, string | null> = {};
  const counts = { hints: 0, undos: 0, shuffles: 0 };
  let s!: MiniSession;
  const host: MiniHost = {
    board: board as unknown as MiniHost['board'],
    camera: { home: { yaw: 0, pitch: 60 }, reset() {}, limits: {} } as unknown as MiniHost['camera'],
    fit() {},
    burst() {},
    rng: new Rng(seed),
    seed,
    level,
    options,
    daily: false,
    setStat(k, text) {
      stats[k] = text;
    },
    toast(text) {
      toasts.push(text);
    },
    sound() {},
    finish(r: FinishArg) {
      finishes.push({ hints: counts.hints, undos: counts.undos, shuffles: counts.shuffles, ...r } as MiniResult);
    },
    used(what) {
      counts[what]++;
    },
    refreshButtons() {
      if (!s) return;
      s.badges?.();
      s.attention?.();
      s.canUndo?.();
      s.canUse?.('hint');
      s.canUse?.('shuffle');
    },
  };
  s = def.start(host);
  return { id, def, s, host, board, finishes, toasts, stats, counts, p: s as unknown as Record<string, any>, level, paused: false };
}

const useUndo = (r: Run) => (!r.finishes.length && r.s.undo?.() ? (r.counts.undos++, true) : false);
const useShuffle = (r: Run) => (!r.finishes.length && r.s.shuffle?.() ? (r.counts.shuffles++, true) : false);

async function wait(r: Run, sec: number) {
  for (let t = 0; t < sec - 1e-9; t += 0.1) {
    if (!r.finishes.length && !r.paused) r.s.tick?.(0.1);
    await vi.advanceTimersByTimeAsync(100);
  }
}

beforeEach(() => {
  vi.useFakeTimers();
  g.window = globalThis;
  g.innerWidth = 1024;
  g.innerHeight = 768;
  store.clear();
  resetMiniCache();
});
afterEach(() => {
  vi.useRealTimers();
});

const GAMES = ['boss', 'chain', 'colour', 'connect', 'cascade', 'dimensions', 'dungeon', 'hex', 'match3', 'memory', 'rush'];
describe('fuzz', () => {
  for (const id of GAMES)
    it(`${id} random play`, async () => {
      const def = miniGame(id)!;
      for (const level of def.levels)
        for (let seed = 1; seed <= 3; seed++) {
          const r = start(id, level, seed * 7919);
          const rng = new Rng(seed);
          for (let step = 0; step < 400 && !r.finishes.length; step++) {
            const ids = r.board.ids();
            const roll = rng.next();
            if (roll < 0.03) r.s.hint?.() && r.counts.hints++;
            else if (roll < 0.05) useUndo(r);
            else if (roll < 0.07) useShuffle(r);
            else if (roll < 0.1) r.s.suggest?.();
            else if (id === 'match3' && roll < 0.5) r.s.onSwipe?.(ids[rng.int(ids.length)], rng.next() - 0.5, rng.next() - 0.5);
            else if (ids.length) {
              // Prefer suggested moves half the time so games progress.
              const sug = rng.next() < 0.6 ? r.s.suggest?.() : null;
              if (sug && sug.length) for (const t of sug) r.s.onPick(t);
              else r.s.onPick(ids[rng.int(ids.length)]);
            }
            await wait(r, 0.5);
          }
          await wait(r, 5);
          const done = r.finishes.length;
          expect(done, `${id} ${level} ${seed}`).toBeLessThanOrEqual(1);
          if (done) {
            const f = r.finishes[0];
            for (const k of ['score', 'seconds', 'cleared', 'total'] as const) expect(Number.isFinite(f[k]), `${id} ${k}`).toBe(true);
            const pay = def.reward(f, level);
            expect(Number.isFinite(pay) && pay >= 0, `${id} pay ${pay}`).toBe(true);
            expect(pay).toBeLessThanOrEqual(600);
          }
          r.s.dispose();
        }
    }, 120000);
});

describe('Rush counts lives in the right number', () => {
  it('says "1 life left" after the second wrong pick', () => {
    useLang('en');
    const r = start('rush', 'easy', 11);
    const p = r.p.p as { choices: number[]; answer: number };
    const wrong = p.choices.map((k, i) => (k === p.answer ? -1 : 10 + i)).filter((i) => i >= 0);
    r.s.onPick(wrong[0]);
    expect(r.toasts[r.toasts.length - 1]).toBe('Not a set. 2 lives left.');
    r.s.onPick(wrong[1]);
    expect(r.toasts[r.toasts.length - 1]).toBe('Not a set. 1 life left.');
    r.s.dispose();
  });
});

describe('a damaged mini-game save', () => {
  it('starts the broken fields afresh instead of throwing', () => {
    store.set('jongclub.minigames.v1', JSON.stringify({ best: null, earned: 'x', daily: [], seen: 5, totalEarned: 'NaN' }));
    resetMiniCache();
    expect(() => loadMini()).not.toThrow();
    expect(earnedToday('connect')).toBe(0);
    const def = miniGame('connect')!;
    const pay = payout(def, { won: true, score: 100, seconds: 60, cleared: 60, total: 60, hints: 0, undos: 0, shuffles: 0 }, 'easy', false);
    expect(pay.paid).toBeGreaterThan(0);
    expect(pay.paid).toBeLessThanOrEqual(MINI_DAILY_CAP);
    expect(loadMini().seen).toEqual([]);
    expect(Number.isFinite(loadMini().totalEarned)).toBe(true);
  });
});

describe('late effects of a game already left', () => {
  it('the host drops a burst from a replaced or disposed game', () => {
    const at = playSrc.indexOf('burst: (at, big) => {');
    expect(at).toBeGreaterThan(0);
    expect(playSrc.slice(at, at + 200)).toMatch(/if \(host !== this\.host \|\| this\.disposed\) return;/);
  });
});
