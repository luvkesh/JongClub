// QA Dec 22 (minigames-b): Slide, Solitaire family, Survival, Treasure Hunt, Triple Match.
// Driven through def.start() with a stub host and a stub board whose tweens finish at once.

import { afterEach, beforeAll, beforeEach, describe, expect, it, vi } from 'vitest';
import * as THREE from 'three';
import { Rng } from '../src/engine/rng';
import { miniGame } from '../src/minigames/registry';
import type { MiniGameDef, MiniHost, MiniLevel, MiniResult, MiniSession } from '../src/minigames/types';
import type { Pose, TileLook } from '../src/minigames/board';
import '../src/minigames/games';

beforeAll(() => {
  const g = globalThis as unknown as Record<string, unknown>;
  if (!g.window) g.window = globalThis;
  g.innerWidth = 1024;
  g.innerHeight = 768;
});
beforeEach(() => void vi.useFakeTimers());
afterEach(() => void vi.useRealTimers());

const LEVELS: MiniLevel[] = ['easy', 'medium', 'hard'];

/** A board that keeps state like TileBoard but finishes every tween at once. */
class StubBoard {
  readonly root = new THREE.Group();
  readonly w = 0.4;
  readonly h = 0.55;
  readonly d = 0.3;
  fitExtra: THREE.Box3 | null = null;
  tiles = new Map<number, { kind: number; alive: boolean; pose: Pose; look: TileLook }>();
  builds = 0;
  build(specs: { id: number; kind: number; pos: THREE.Vector3; quat?: THREE.Quaternion }[]) {
    this.builds++;
    this.tiles.clear();
    for (const s of specs) {
      if (this.tiles.has(s.id)) throw new Error(`duplicate id ${s.id}`);
      this.tiles.set(s.id, { kind: s.kind, alive: true, pose: { pos: s.pos.clone(), quat: (s.quat ?? new THREE.Quaternion()).clone(), scale: 1 }, look: 'normal' });
    }
  }
  has(id: number) {
    return !!this.tiles.get(id)?.alive;
  }
  kindOf(id: number) {
    return this.tiles.get(id)?.kind ?? -1;
  }
  ids() {
    return [...this.tiles.entries()].filter(([, t]) => t.alive).map(([id]) => id);
  }
  pose(id: number): Pose | null {
    const t = this.tiles.get(id);
    return t ? { pos: t.pose.pos.clone(), quat: t.pose.quat.clone(), scale: t.pose.scale } : null;
  }
  busy() {
    return false;
  }
  get moving() {
    return false;
  }
  setLook(id: number, look: TileLook) {
    const t = this.tiles.get(id);
    if (t) t.look = look;
  }
  look(id: number) {
    return this.tiles.get(id)?.look ?? 'normal';
  }
  looks(fn: (id: number) => TileLook) {
    for (const [id, t] of this.tiles) if (t.alive) t.look = fn(id);
  }
  pulse() {}
  shake() {}
  moveTo(id: number, to: Partial<Pose>, o: { done?: () => void } = {}) {
    const t = this.tiles.get(id);
    if (!t) return;
    if (to.pos) t.pose.pos.copy(to.pos);
    if (to.quat) t.pose.quat.copy(to.quat);
    if (to.scale !== undefined) t.pose.scale = to.scale;
    o.done?.();
  }
  place(id: number, pose: Partial<Pose>) {
    this.moveTo(id, pose);
  }
  remove(id: number, o: { done?: () => void } = {}) {
    const t = this.tiles.get(id);
    if (!t || !t.alive) return;
    t.alive = false;
    t.look = 'normal';
    t.pose.scale = 0.001;
    o.done?.();
  }
  hide(id: number) {
    const t = this.tiles.get(id);
    if (t) t.alive = false;
  }
  restore(id: number, pose: Pose) {
    const t = this.tiles.get(id);
    if (!t) return;
    t.alive = true;
    t.pose = { pos: pose.pos.clone(), quat: pose.quat.clone(), scale: 1 };
  }
  setKind(id: number, kind: number) {
    const t = this.tiles.get(id);
    if (t) t.kind = kind;
  }
  revive(id: number, pose: Partial<Pose>) {
    const t = this.tiles.get(id);
    if (!t) return;
    t.alive = true;
    this.moveTo(id, { scale: 1, ...pose });
  }
  bounds() {
    return new THREE.Box3();
  }
  feltPoint() {
    return null;
  }
}

interface Harness {
  host: MiniHost;
  board: StubBoard;
  results: MiniResult[];
  stats: Record<string, string | null>;
  used: Record<string, number>;
  toasts: string[];
}

function makeHost(level: MiniLevel, seed: number, board = new StubBoard(), options: Record<string, string> = {}): Harness {
  const results: MiniResult[] = [];
  const toasts: string[] = [];
  const stats: Record<string, string | null> = {};
  const used = { hints: 0, undos: 0, shuffles: 0 };
  const host: MiniHost = {
    board: board as unknown as MiniHost['board'],
    camera: { home: { yaw: 0, pitch: 60 }, reset() {} } as unknown as MiniHost['camera'],
    fit() {},
    burst() {},
    rng: new Rng(seed),
    seed,
    level,
    options,
    daily: false,
    setStat: (id, text) => void (stats[id] = text),
    toast: (t) => void toasts.push(t),
    sound() {},
    finish: (r) => void results.push({ hints: 0, undos: 0, shuffles: 0, ...r }),
    used: (w) => void used[w]++,
    refreshButtons() {},
  };
  return { host, board, results, stats, used, toasts };
}

const def = (id: string) => miniGame(id) as MiniGameDef;



// ------------------------------------------------------------ probes

/** Survival's rules object, rows and queue. */
// eslint-disable-next-line @typescript-eslint/no-explicit-any
const sv = (s: MiniSession) => s as unknown as { g: any; queue: number[][]; nextIn: number; clock: { elapsed: number; limit: number }; st: { max: number; every: number; secs: number } };

describe('survival: the rows run out before the clock', () => {
  it('fast play takes every row in, then wins at once instead of waiting with "Next row: Now" and nothing coming', () => {
    for (const level of LEVELS)
      for (let seed = 1; seed <= 6; seed++) {
        const h = makeHost(level, seed);
        const s = def('survival').start(h.host);
        let sawEmptyQueue = false;
        for (let t = 0; t < 2500 && !h.results.length; t++) {
          if (t % 5 === 0) {
            const sug = s.suggest!();
            if (sug && sug.length) {
              s.onPick(sug[0]);
              s.onPick(sug[1]);
            } else if (sug === null && s.canUse!('shuffle')) s.shuffle!();
          }
          const emptyBefore = !sv(s).queue.length;
          s.tick!(0.1);
          vi.advanceTimersByTime(100);
          if (emptyBefore && !h.results.length) {
            sawEmptyQueue = true;
            // No row is coming: the HUD does not count down to one.
            expect(h.stats.moves).toBeNull();
            // While a pair is still there to take, the game goes on.
            expect(s.suggest!()?.length ?? 0).toBeGreaterThan(0);
          }
        }
        expect(h.results.length).toBe(1);
        const r = h.results[0];
        if (sawEmptyQueue) {
          expect(r.won).toBe(true);
          expect(r.seconds).toBeLessThan(sv(s).st.secs);
        }
      }
  });

  it('with the rows at the line and no move, the last seconds still run out for a win (no early row)', () => {
    const h = makeHost('easy', 4);
    const s = def('survival').start(h.host);
    const p = sv(s);
    // Fill to the line with rows whose tiles all differ: no pair, and no shuffle could make one.
    while (p.g.rows.length < p.st.max) {
      p.nextIn = 0;
      s.tick!(0.01);
    }
    // One tile left in each row, each of its own kind.
    p.g.rows.forEach((row: { slots: number[] }, r: number) => {
      row.slots = row.slots.map((id, i) => (i === 0 ? id : -1));
      p.g.kinds[row.slots[0]] = r * 3;
    });
    // Still no two alike anywhere.
    expect(p.g.canPair()).toBe(false);
    // Five seconds left, the next row due in eight.
    p.clock.elapsed = p.clock.limit - 5;
    p.nextIn = 8;
    for (let t = 0; t < 60 && !h.results.length; t++) {
      s.tick!(0.1);
      vi.advanceTimersByTime(100);
    }
    expect(h.results.length).toBe(1);
    expect(h.results[0].won).toBe(true);
  });
});

describe('late bursts after leaving', () => {
  it('survival and treasure hunt send no burst to the next game once disposed', () => {
    for (const id of ['survival', 'treasure']) {
      const h = makeHost('easy', 3);
      let bursts = 0;
      h.host.burst = () => void bursts++;
      const s = def(id).start(h.host);
      vi.advanceTimersByTime(600);
      if (id === 'survival') {
        const p = s.suggest!()!;
        s.onPick(p[0]);
        s.onPick(p[1]);
      } else {
        // eslint-disable-next-line @typescript-eslint/no-explicit-any
        const g = (s as any).g;
        s.onPick([...g.treasure][0] as number);
      }
      s.dispose();
      vi.advanceTimersByTime(1000);
      expect(bursts, id).toBe(0);
    }
  });
});
