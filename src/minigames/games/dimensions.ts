// 3D Mahjong Dimensions: a block of tile cubes on your table. Turn it (drag,
// or the turn buttons) to find free matching pairs; a cube is free when two
// of its sides that share an edge are open. Against the clock from Medium up,
// with seconds back for every pair.

import * as THREE from 'three';
import { tr } from '../../i18n';
import { registerMiniGame } from '../registry';
import { GameClock, freeLook } from '../helpers';
import type { MiniHost, MiniLevel, MiniSession } from '../types';
import { Dimensions, SIDES, boxShape, dealDimensions, stepShape, type Block } from './dimensions/logic';

const SHAPES: Record<string, (level: MiniLevel) => Block[]> = {
  cube: (l) => (l === 'easy' ? boxShape(4, 2, 4) : l === 'medium' ? boxShape(4, 4, 4) : boxShape(5, 4, 5, true)),
  tower: (l) => (l === 'easy' ? boxShape(2, 6, 2) : l === 'medium' ? boxShape(3, 6, 2) : boxShape(3, 8, 3, true).slice(0, 64)),
  steps: (l) => (l === 'easy' ? stepShape(4, 2) : l === 'medium' ? stepShape(6, 3) : stepShape(7, 4)),
};
const CLOCK: Record<MiniLevel, number> = { easy: 0, medium: 240, hard: 200 };
const PAY: Record<MiniLevel, number> = { easy: 1, medium: 1.6, hard: 2.3 };

class DimensionsSession implements MiniSession {
  private g: Dimensions;
  private sel: number | null = null;
  private clock: GameClock;
  private score = 0;
  private combo = 0;
  private bestCombo = 0;
  private lastPair = -99;
  private hints: number;
  private ended = false;
  /** Set by dispose (a restart or leaving): late timers must not touch the next game. */
  private disposed = false;
  private hintTok = 0;
  private hintPair: [number, number] | null = null;
  private center: THREE.Vector3;
  /** Points each pair on the undo history scored (with its combo bonus), so an undo takes back exactly those. */
  private gains: number[] = [];

  constructor(private host: MiniHost) {
    let blocks = (SHAPES[host.options.shape] ?? SHAPES.cube)(host.level);
    if (blocks.length % 2) blocks = blocks.slice(0, -1);
    this.g = new Dimensions(blocks, dealDimensions(blocks, host.rng));
    this.clock = new GameClock(CLOCK[host.level]);
    this.hints = host.level === 'easy' ? Infinity : host.level === 'medium' ? 4 : 2;
    const xs = blocks.map((b) => b.x),
      zs = blocks.map((b) => b.z);
    this.center = new THREE.Vector3((Math.min(...xs) + Math.max(...xs)) / 2, 0, (Math.min(...zs) + Math.max(...zs)) / 2);
    host.camera.home = { yaw: 35, pitch: 28 };
    host.camera.reset();
    host.board.build(blocks.map((b, i) => ({ id: i, kind: this.g.kinds[i], pos: this.world(b), quat: new THREE.Quaternion() })));
    host.fit(true);
    this.refresh();
  }

  private world(b: Block) {
    const c = this.host.board.w + 0.012;
    return new THREE.Vector3((b.x - this.center.x) * c, c / 2 + b.y * c + 0.002, (b.z - this.center.z) * c);
  }

  private refresh() {
    const free = new Set(this.g.free());
    this.host.board.looks((id) => (id === this.sel ? 'selected' : this.hintPair?.includes(id) ? 'hint' : freeLook(free.has(id))));
    this.host.setStat('left', String(this.g.left), tr('Blocks'));
    this.host.setStat('score', String(this.score), tr('Score'));
    this.host.setStat('moves', String(this.g.pairs().length), tr('Moves'));
    this.host.setStat('combo', this.combo > 1 ? `×${this.combo}` : null, tr('Combo'));
    this.host.refreshButtons();
  }

  onPick(id: number) {
    if (this.ended || !this.g.alive[id]) return;
    if (!this.g.isFree(id)) {
      this.host.board.shake(id);
      this.host.toast(tr('That block is held in: it needs two open sides that meet.'), 'info');
      this.host.sound('click');
      return;
    }
    if (this.sel === null || this.sel === id) {
      this.sel = this.sel === id ? null : id;
      this.host.sound('click');
      return this.refresh();
    }
    if (this.g.canMatch(this.sel, id)) {
      const a = this.sel;
      this.g.remove(a, id);
      this.sel = null;
      this.hintPair = null;
      const b = this.host.board;
      const mid = b.pose(a)!.pos.add(b.pose(id)!.pos).multiplyScalar(0.5);
      b.remove(a, { to: mid });
      b.remove(id, { to: mid });
      this.later(() => this.host.burst(mid.clone().setY(mid.y + 0.3)), 380);
      const t = this.clock.elapsed;
      this.combo = t - this.lastPair <= 4 ? this.combo + 1 : 1;
      this.bestCombo = Math.max(this.bestCombo, this.combo);
      this.lastPair = t;
      const gain = 10 + 5 * (this.combo - 1);
      this.score += gain;
      this.gains.push(gain);
      if (this.clock.limit) this.clock.add(2);
      this.host.sound(this.combo > 2 ? 'kong' : 'pung');
      if (this.g.left === 0) {
        // Over at once (no undo or time-out in the gap); the result shows once the last pair has gone.
        this.win(600);
        return;
      }
      // Frame what is left as the block shrinks.
      this.later(() => !this.ended && this.host.fit(), 500);
      // Still stuck when the loss lands: an undo in the meantime gets the player out.
      if (!this.g.pairs().length) this.later(() => !this.g.pairs().length && this.lose(tr('No more moves')), 900);
      return this.refresh();
    }
    this.sel = id;
    this.host.sound('click');
    this.refresh();
  }

  /** Whether block i shows a face to the camera: an open side turned toward the view, with nothing further along it. */
  private inView(i: number) {
    const v = this.host.camera.viewDir as THREE.Vector3 | undefined;
    if (!v) return true;
    return SIDES.some(([x, y, z], s) => {
      if (x * v.x + y * v.y + z * v.z < 0.25) return false;
      for (let j = this.g.nb[i][s]; j >= 0; j = this.g.nb[j][s]) if (this.g.alive[j]) return false;
      return true;
    });
  }

  /**
   * A pair to show: one whose blocks both face the player if there is one, then one with a block in
   * view, so a glow is never only on the far side of the cube. Picked with Math.random: showing a
   * move must not use up the deal's seeded randomness.
   */
  private showPair(): [number, number] | null {
    const p = this.g.pairs();
    if (!p.length) return null;
    const seen = (q: [number, number]) => +this.inView(q[0]) + +this.inView(q[1]);
    const best = Math.max(...p.map(seen));
    const top = p.filter((q) => seen(q) === best);
    return top[Math.floor(Math.random() * top.length)];
  }

  suggest(): number[] | null {
    if (this.ended) return [];
    const p = this.showPair();
    return p ? [...p] : null;
  }

  hint(): boolean {
    if (this.ended || this.hints <= 0) return false;
    const p = this.showPair();
    if (!p) return false;
    this.hintPair = p;
    this.hints--;
    this.score = Math.max(0, this.score - 5);
    this.refresh();
    const tok = ++this.hintTok;
    this.later(() => {
      if (tok !== this.hintTok) return;
      this.hintPair = null;
      if (!this.ended) this.refresh();
    }, 2800);
    return true;
  }
  canUse(tool: 'hint' | 'shuffle') {
    return !this.ended && tool === 'hint' && this.hints > 0 && this.g.pairs().length > 0;
  }
  badges() {
    return { hint: Number.isFinite(this.hints) ? String(this.hints) : undefined };
  }
  canUndo() {
    return !this.ended && this.g.history.length > 0;
  }
  undo() {
    if (!this.canUndo()) return false;
    const m = this.g.undo();
    if (!m) return false;
    // The pair's two bonus seconds go back too, so undo and redo cannot farm time.
    if (this.clock.limit) this.clock.add(-2);
    this.hintPair = null;
    for (const id of m) this.host.board.restore(id, { pos: this.world(this.g.blocks[id]), quat: new THREE.Quaternion(), scale: 1 });
    this.score = Math.max(0, this.score - (this.gains.pop() ?? 10));
    this.combo = 0;
    this.sel = null;
    this.host.sound('slide');
    this.refresh();
    return true;
  }
  tick(dt: number) {
    if (this.ended) return;
    this.clock.tick(dt);
    if (this.combo && this.clock.elapsed - this.lastPair > 4) {
      this.combo = 0;
      this.host.setStat('combo', null);
    }
    this.host.setStat('time', this.clock.text(), this.clock.limit ? tr('Left') : tr('Time'));
    if (this.clock.over) this.lose(tr("Time's up"));
  }
  pause(p: boolean) {
    this.clock.paused = p;
  }
  variant() {
    return this.host.options.shape ?? 'cube';
  }
  /** A timer that does nothing once the session is disposed. */
  private later(fn: () => void, ms: number) {
    window.setTimeout(() => !this.disposed && fn(), ms);
  }

  private win(delay = 0) {
    if (this.ended) return;
    this.ended = true;
    this.sel = null;
    this.refresh();
    const bonus = this.clock.limit ? Math.round(this.clock.left * 2) : Math.max(0, Math.round(this.g.n * 3 - this.clock.elapsed));
    this.score += bonus;
    const result = { won: true, score: this.score, seconds: this.clock.elapsed, cleared: this.g.n, total: this.g.n, notes: [...(bonus ? [tr('Time bonus +{n}', { n: bonus })] : []), ...(this.bestCombo > 1 ? [tr('Longest combo ×{n}', { n: this.bestCombo })] : [])] };
    this.later(() => this.host.finish(result), delay);
  }
  private lose(why: string) {
    if (this.ended) return;
    this.ended = true;
    this.host.finish({ won: false, score: this.score, seconds: this.clock.elapsed, cleared: this.g.n - this.g.left, total: this.g.n, notes: [why] });
  }
  dispose() {
    this.ended = true;
    this.disposed = true;
  }
}

registerMiniGame({
  id: 'dimensions',
  layered: true,
  title: tr('3D Mahjong Dimensions'),
  blurb: tr('Turn a block of tile cubes to find free matching pairs on its sides.'),
  minutes: tr('1–5 min'),
  order: 30,
  icon: { kinds: [31, 13, 27, 31, 4, 22, 33, 13], shape: 'cube' },
  levels: ['easy', 'medium', 'hard'],
  shape: 'cube',
  options: [{ id: 'shape', label: tr('Shape'), initial: 'cube', choices: [{ id: 'cube', label: tr('Cube') }, { id: 'tower', label: tr('Tower') }, { id: 'steps', label: tr('Steps') }] }],
  howTo: [
    tr('Every cube shows its tile on all six sides. Match two free cubes to clear them.'),
    tr('A cube is free when two of its sides that meet at an edge are open.'),
    tr('Drag or use the turn buttons to look round the block. Medium and Hard run against the clock.'),
  ],
  tools: { hint: true, undo: true },
  daily: true,
  // A win never pays less than the best a loss could (25 × level).
  reward: (r, level) => (r.won ? Math.max(Math.round(25 * PAY[level]), Math.round((40 + r.total) * PAY[level] - r.hints * 4 - r.undos)) : Math.round((r.cleared / Math.max(1, r.total)) * 25 * PAY[level])),
  start: (host) => new DimensionsSession(host),
});
