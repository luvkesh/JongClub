// Third QA pass on rules, scoring and JongBot (2026-12-04).
import { describe, expect, it } from 'vitest';
import { SMALL_CARDS, cardShanten, missing } from '../src/engine/rules/indiaCards';
import { Rng } from '../src/engine/rng';

const PERMS = [
  [0, 1, 2],
  [0, 2, 1],
  [1, 0, 2],
  [1, 2, 0],
  [2, 0, 1],
  [2, 1, 0],
];
const card = (n: number) => SMALL_CARDS.find((c) => c.n === n)!;
/** The full search over every reading of the card: what the quick counts must agree with. */
function exact(n: number, counts: number[], melds: { type: 'pung' | 'kong' | 'chow'; kind: number }[]): number {
  const c = card(n);
  let best = 99;
  for (const p of PERMS) for (const comps of c.alts({ A: p[0], B: p[1], C: p[2], seat: 27, round: 27 })) best = Math.min(best, missing(comps, counts, melds, c, best, undefined, Infinity));
  return best >= 99 ? 99 : best - 1;
}

describe('Small Card hand counts are quick (JongBot froze the table up to 2.3 s a turn)', () => {
  // Near-complete hands for each card: a filling of one of its readings, then a few tiles swapped.
  for (const n of [25, 47, 35, 13]) {
    it(`card ${n} (${card(n).name}): the quick count matches the full search`, () => {
      const rng = new Rng(n);
      let checked = 0;
      while (checked < 150) {
        const p = PERMS[rng.int(6)];
        const alts = card(n).alts({ A: p[0], B: p[1], C: p[2], seat: 27, round: 27 });
        const comps = alts[rng.int(alts.length)];
        const c = new Array(34).fill(0);
        for (const comp of comps) for (const k of comp.opts[rng.int(comp.opts.length)].tiles) c[k]++;
        if (c.some((x) => x > 4)) continue;
        for (let s = rng.int(4); s > 0; s--) {
          const held = c.flatMap((x, k) => Array(x).fill(k));
          c[held[rng.int(held.length)]]--;
          let k: number;
          do k = rng.int(34);
          while (c[k] >= 4);
          c[k]++;
        }
        if (rng.next() < 0.5) {
          const held = c.flatMap((x, k) => Array(x).fill(k));
          c[held[rng.int(held.length)]]--;
        }
        expect(cardShanten(card(n), c, [], 27, 27), JSON.stringify(c)).toBe(exact(n, c, []));
        checked++;
      }
    });
  }

  it('declared sets: Buried Treasure and Ordinary Suit Hand match the full search', () => {
    const hands: [number, string, { type: 'pung' | 'kong' | 'chow'; kind: number }[]][] = [
      [25, '0 1 2 4 4 4 27 27 31 31 6', [{ type: 'chow', kind: 2 }]],
      [25, '0 1 2 4 4 4 27 27 31 31 6', [{ type: 'kong', kind: 8 }]],
      [47, '0 1 2 4 4 4 27 27 31 31 6', [{ type: 'pung', kind: 8 }]],
      [47, '4 4 4 27 27 31 31 6 6 5 7', [{ type: 'chow', kind: 0 }]],
      [47, '4 4 4 27 27 31 31 6 6 5 7', [{ type: 'chow', kind: 9 }]],
    ];
    for (const [n, spec, melds] of hands) {
      const c = new Array(34).fill(0);
      for (const k of spec.split(' ').map(Number)) c[k]++;
      expect(cardShanten(card(n), c, melds, 27, 27), `${n} ${spec}`).toBe(exact(n, c, melds));
    }
  });

  it('a JongBot hint on Buried Treasure counts hundreds of hands in well under a second', () => {
    const hand = [24, 12, 33, 12, 33, 32, 18, 14, 20, 10, 22, 23, 25, 33];
    const t = performance.now();
    for (let drop = 0; drop < hand.length; drop++)
      for (let draw = 0; draw < 34; draw++) {
        const c = new Array(34).fill(0);
        hand.forEach((k, i) => i !== drop && c[k]++);
        if (c[draw] < 4) c[draw]++;
        cardShanten(card(25), c, [], 27, 28);
      }
    expect(performance.now() - t).toBeLessThan(400);
  });
});
