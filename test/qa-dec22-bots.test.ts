// QA Dec 22 (bots): regression tests for the computer opponents.
import { describe, expect, it } from 'vitest';
import { onTurn } from './audit-helpers';
import { AiPlayer, shantenAfterKong, type Difficulty } from '../src/ai/players';
import { parseKinds } from '../src/engine/tiles';
import { handWilds, shantenWith } from '../src/ai/evaluate';
import { fastStandardShanten } from '../src/ai/fastShanten';
import { standardShanten } from '../src/engine/hand';
import { Rng } from '../src/engine/rng';

const DIFFS: Difficulty[] = ['beginner', 'casual', 'strategic', 'expert'];
const NATURAL_WILD = ['beijing', 'shanghai', 'wuhan'];
const melds4 = [
  { type: 'pung' as const, kinds: '111m' },
  { type: 'pung' as const, kinds: '999p' },
  { type: 'chow' as const, kinds: '123p' },
  { type: 'pung' as const, kinds: 'EwEwEw' },
];

describe('bots with natural wilds (QA Dec 22)', () => {
  for (const variation of NATURAL_WILD) {
    it(`${variation}: a turn holding only natural wilds (after a call) discards one instead of crashing`, () => {
      const w = parseKinds('5s')[0];
      const g = onTurn({ variation, hand: '55s', wild: [w], melds: melds4 });
      // The turn after a call: no drawn tile, so no self-draw win, and both tiles are the wild kind.
      (g.state.phase as { drawn: unknown }).drawn = null;
      const o = g.turnOptions(0);
      expect(o.canWin).toBe(false);
      for (const d of DIFFS) {
        const r = new AiPlayer(0, d, 'teacher', 3).decideTurn(g);
        expect(r.action).toBe('discard');
        expect(o.discards.some((t) => t.id === r.tileId)).toBe(true);
      }
    });

    it(`${variation}: shanten after a kong counts a natural wild once`, () => {
      const w = parseKinds('5s')[0];
      const k = parseKinds('1m')[0];
      // After the 1m kong: 234p 567p, 4s-wild-6s and a lone Red: ready, not complete.
      const g = onTurn({ variation, hand: '1111m 234p 567p 46s 5s Rd', wild: [w] });
      expect(g.turnOptions(0).kongs).toContain(k);
      const c = g.naturalCounts(g.players[0].hand);
      c[k] -= 4;
      const truth = g.withPendingMeld(0, { type: 'kong', kind: k }, () => shantenWith(c, 1, g.shapesFor(0), handWilds(g, 0)));
      expect(truth).toBe(0);
      expect(shantenAfterKong(g, 0, k)).toBe(truth);
    });
  }
});

/** Reference shanten: fewest tiles missing from any sets-and-a-pair hand (at most 4 of a kind), minus one. */
function bruteShanten(counts: number[], meldCount: number, need: number, chows: boolean): number {
  const sets: number[][] = [];
  for (let k = 0; k < 34; k++) sets.push([k, k, k]);
  if (chows) for (let s = 0; s < 3; s++) for (let r = 0; r < 7; r++) sets.push([s * 9 + r, s * 9 + r + 1, s * 9 + r + 2]);
  const target = new Array(34).fill(0);
  let best = 99;
  const missing = () => {
    let m = 0;
    for (let k = 0; k < 34; k++) if (target[k] > counts[k]) m += target[k] - counts[k];
    return m;
  };
  const rec = (from: number, left: number) => {
    if (missing() >= best) return;
    if (left === 0) {
      for (let p = 0; p < 34; p++) {
        if (target[p] + 2 > 4) continue;
        target[p] += 2;
        best = Math.min(best, missing());
        target[p] -= 2;
      }
      return;
    }
    for (let i = from; i < sets.length; i++) {
      const s = sets[i];
      if (s.some((x) => target[x] + s.filter((y) => y === x).length > 4)) continue;
      for (const x of s) target[x]++;
      rec(i, left - 1);
      for (const x of s) target[x]--;
    }
  };
  rec(0, need - meldCount);
  return best - 1;
}

describe('fast shanten vs a brute-force reference (QA Dec 22)', () => {
  it('agrees on random hands (13/14 and 16/17 tiles, with and without chows)', () => {
    const rng = new Rng(2212);
    let checked = 0;
    for (let i = 0; i < 60; i++) {
      const need = i % 4 === 0 ? 5 : 4;
      const melds = rng.int(need - 1);
      const chows = i % 5 !== 0;
      const size = 3 * need + 1 - 3 * melds + rng.int(2);
      const counts = new Array(34).fill(0);
      const span = i % 2 ? 9 : 34;
      const base = span === 9 ? rng.int(3) * 9 : 0;
      for (let t = 0; t < size; ) {
        const k = base + rng.int(span);
        if (counts[k] < 4) counts[k]++, t++;
      }
      const ref = bruteShanten(counts, melds, need, chows);
      // The quick formula can't see that a wait needs a fifth copy (e.g. 1111m with a lone 1m wait):
      // it only ever reads such hands as nearer, by one at most.
      const fast = fastStandardShanten(counts, melds, need, chows);
      expect(fast).toBe(standardShanten(counts, melds, need, chows));
      expect(ref - fast).toBeGreaterThanOrEqual(0);
      expect(ref - fast).toBeLessThanOrEqual(1);
      if (ref === fast) checked++;
    }
    expect(checked).toBeGreaterThan(50);
  });
});
