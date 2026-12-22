// QA Dec 22 round 2 (minigames): random play through the games round 1 did not fuzz, pause and
// hidden-tab clocks, finishing at exactly 0 s, late timers after leaving, and the payout cap.
// Games run through def.start() on the stub board and host of the round-1 tests (tweens finish at once).

import playSrc from '../src/minigames/play.ts?raw';
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import * as THREE from 'three';
import { Rng } from '../src/engine/rng';
import { miniGame } from '../src/minigames/registry';
import { MINI_DAILY_CAP, earnedToday, loadMini, payout, recordResult, resetMiniCache } from '../src/minigames/progress';
import { useLang } from '../src/i18n';
import type { MiniGameDef, MiniHost, MiniLevel, MiniResult, MiniSession } from '../src/minigames/types';
import '../src/minigames/games';
import { FLAT } from '../src/minigames/board';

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


const GAMES2 = ['solitaire', 'tower', 'timed', 'blitz', 'shuffle', 'triple', 'slide', 'survival', 'treasure'];
describe('fuzz (round 2)', () => {
  for (const id of GAMES2)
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
            else if (roll < 0.12) {
              r.s.pause?.(true);
              r.paused = true;
              await wait(r, 0.3);
              r.s.pause?.(false);
              r.paused = false;
            } else if (ids.length) {
              const sug = rng.next() < 0.6 ? r.s.suggest?.() : null;
              if (sug && sug.length) for (const t of sug) r.s.onPick(t);
              else r.s.onPick(ids[rng.int(ids.length)]);
              if (rng.next() < 0.1 && ids.length) r.s.onPick(ids[rng.int(ids.length)]);
            }
            await wait(r, 0.5);
          }
          await wait(r, 5);
          const done = r.finishes.length;
          expect(done, `${id} ${level} ${seed}`).toBeLessThanOrEqual(1);
          if (done) {
            const f = r.finishes[0];
            for (const k of ['score', 'seconds', 'cleared', 'total'] as const) expect(Number.isFinite(f[k]), `${id} ${k}`).toBe(true);
            expect(f.score, `${id} score`).toBeGreaterThanOrEqual(0);
            expect(f.cleared, `${id} cleared`).toBeLessThanOrEqual(f.total);
            const pay = def.reward(f, level);
            expect(Number.isFinite(pay) && pay >= 0, `${id} pay ${pay}`).toBe(true);
            expect(pay).toBeLessThanOrEqual(600);
          }
          r.s.dispose();
        }
    }, 120000);
});

describe('Memory: the opening peek waits while the game is paused', () => {
  it('a first-time how-to sheet (or hidden tab) over the peek does not use it up', async () => {
    const r = start('memory', 'easy', 99);
    const faceUp = () => r.board.ids().filter((id) => r.board.pose(id)!.quat.angleTo(FLAT) < 0.1).length;
    expect(faceUp()).toBe(r.board.ids().length);
    // The shell stops ticking while a sheet is open; real time passes.
    r.s.pause?.(true);
    await vi.advanceTimersByTimeAsync(5000);
    expect(faceUp()).toBe(r.board.ids().length);
    r.s.pause?.(false);
    await wait(r, 1);
    expect(faceUp()).toBe(r.board.ids().length);
    await wait(r, 1.2);
    expect(faceUp()).toBe(0);
    // Play goes on once the tiles are down.
    const ids = r.board.ids();
    r.s.onPick(ids[0]);
    expect(faceUp()).toBe(1);
    r.s.dispose();
  });
});

describe('best times are compared in the whole seconds they are kept in', () => {
  it('59.6 s after a 1:00 win is not announced as a new best time', () => {
    const base = { won: true, score: 10, cleared: 2, total: 2, hints: 0, undos: 0, shuffles: 0 };
    recordResult('memory:easy', { ...base, seconds: 60.2 });
    const o = recordResult('memory:easy', { ...base, seconds: 59.6 });
    expect(o.newBestTime).toBe(false);
    expect(o.best.seconds).toBe(60);
    const o2 = recordResult('memory:easy', { ...base, seconds: 58.4 });
    expect(o2.newBestTime).toBe(true);
    expect(o2.best.seconds).toBe(58);
  });
});

describe('a second hint keeps its full time', () => {
  for (const id of ['colour', 'chain'])
    it(`${id}: the first hint's timer does not put out the second`, async () => {
      const r = start(id, 'easy', 5);
      const lit = () => r.board.ids().filter((t) => r.board.look(t) === 'hint').length;
      expect(r.s.hint!()).toBe(true);
      await vi.advanceTimersByTimeAsync(1500);
      expect(r.s.hint!()).toBe(true);
      await vi.advanceTimersByTimeAsync(1000);
      expect(lit()).toBeGreaterThan(0);
      await vi.advanceTimersByTimeAsync(2000);
      expect(lit()).toBe(0);
      r.s.dispose();
    });
});
