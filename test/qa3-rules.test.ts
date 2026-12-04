// Third QA pass on rules, scoring and JongBot (2026-12-04).
import { describe, expect, it } from 'vitest';
import { SMALL_CARDS, cardComplete, cardShanten, missing } from '../src/engine/rules/indiaCards';
import { Rng } from '../src/engine/rng';
import { AiPlayer } from '../src/ai/players';
import { turnHint } from '../src/ai/jongbot';
import { reviewDiscard } from '../src/ai/review';
import { MahjongGame } from '../src/engine/game';
import { getProfile, withHouseRules } from '../src/engine/rules';
import { northGoulash } from '../src/engine/rules/india';
import { parseKinds } from '../src/engine/tiles';
import { applyAction, decisionAction } from '../src/net/actions';
import { rig } from './helpers/qaRig';
import { toTurn } from './helpers-india';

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

  it('with jokers (North round): a hand is complete exactly when the full search says so, on every card', () => {
    const rng = new Rng(11);
    let complete = 0;
    for (const c0 of SMALL_CARDS)
      for (let i = 0; i < 12; i++) {
        const p = PERMS[rng.int(6)];
        const alts = c0.alts({ A: p[0], B: p[1], C: p[2], seat: 27, round: 28 });
        const c = new Array(34).fill(0);
        for (const comp of alts[rng.int(alts.length)]) for (const k of comp.opts[rng.int(comp.opts.length)].tiles) c[k]++;
        if (c.some((x) => x > 4)) continue;
        const jokers = 1 + rng.int(3);
        for (let j = 0; j < jokers; j++) {
          const held = c.flatMap((x, k) => Array(x).fill(k));
          c[held[rng.int(held.length)]]--;
        }
        if (rng.next() < 0.4) {
          const held = c.flatMap((x, k) => Array(x).fill(k));
          c[held[rng.int(held.length)]]--;
          c[rng.int(34)]++;
        }
        let ref = false;
        for (const q of PERMS) for (const comps of c0.alts({ A: q[0], B: q[1], C: q[2], seat: 27, round: 28 })) if (missing(comps, c, [], c0, jokers + 1, undefined, Infinity) <= jokers) ref = true;
        if (ref) complete++;
        expect(cardComplete(c0, c, [], 27, 28, jokers), `${c0.n} ${JSON.stringify(c)} +${jokers}`).toBe(ref);
      }
    expect(complete).toBeGreaterThan(100);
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

describe('the hand review agrees with JongBot', () => {
  it('India East round: the discard JongBot names to hold back a passport tile is never reviewed as a slip', () => {
    // Seed 10: on seat 0's second turn the planner's top tile (East) feeds a passport another player
    // shows, so JongBot names a tile nearly as quick (it was reviewed as an inaccuracy).
    const g = new MahjongGame(withHouseRules(getProfile('india')!, { indiaRounds: 'E' }), ['A', 'B', 'C', 'D'], 10);
    const ais = [0, 1, 2, 3].map((s) => new AiPlayer(s, 'casual', 'gambler', s + 10));
    g.startHand(10);
    let checked = 0;
    for (let st = 0; st < 2000 && g.state.phase.kind !== 'handOver'; st++) {
      const ph = g.state.phase;
      if (ph.kind === 'turn') {
        if (ph.seat === 0) {
          const h = turnHint(g, 0, 'advanced');
          const tile = g.players[0].hand.find((t) => t.kind === h.focusKind);
          if ((h.action === 'discard' || h.action === 'riichi') && tile) {
            expect(['best', 'good'], `turn ${checked}: ${h.headline}`).toContain(reviewDiscard(g, 0, tile.id).verdict);
            checked++;
          }
        }
        applyAction(g, decisionAction(ph.seat, ais[ph.seat].decideTurn(g)));
      } else if (ph.kind === 'claims') {
        for (const s of g.pendingClaimSeats()) {
          const c = g.state.phase;
          if (c.kind !== 'claims') break;
          applyAction(g, { t: 'c', s, r: ais[s].decideClaim(g, c.options[s], c.tile.kind) });
        }
      } else throw new Error(ph.kind);
    }
    expect(checked).toBeGreaterThan(2);
  });

  it('North Goulash with jokers: throwing a second copy of the joker number is not throwing a joker', () => {
    const g = new MahjongGame(withHouseRules(getProfile('india')!, { indiaRounds: 'N' }), ['A', 'B', 'C', 'D'], 6);
    g.startHand(6);
    g.chooseRound(g.dealer, northGoulash(3));
    toTurn(g);
    // 3m twice: the first is the joker, the second a natural 3 Character, which helps nothing here.
    rig(g, [{ hand: '111p 999p EEE 22p 4p 3m 3m' }, null, null, null], { turn: 0 });
    const hand = g.players[0].hand;
    const second = hand.filter((t) => t.kind === parseKinds('3m')[0])[1];
    const r = reviewDiscard(g, 0, second.id);
    expect(r.explanation).not.toMatch(/joker/i);
    expect(r.verdict).not.toBe('blunder');
  });
});

describe('India Rules extra game: a table picked up between hands knows it is the extra game', () => {
  it('resumed at the extra game (live rejoin, late spectator, replay), a drawn extra game ends the match', async () => {
    const { buildProfile } = await import('../src/club/sim');
    const { resumeAt } = await import('../src/net/replay');
    const make = () => new MahjongGame(buildProfile('india', 'fullNews', { indiaRounds: 'ESWN' }), ['A', 'B', 'C', 'D'], 3);
    const drawn = (g: MahjongGame, pot: number) => {
      g.state.riichiPot = pot;
      g.state.phase = { kind: 'handOver', result: { type: 'draw', payments: [], deltas: [0, 0, 0, 0] } } as never;
    };
    const host = make();
    host.state.round = { ...host.state.round, windIndex: 3, dealerHand: 3, dealerSeat: 3, handsPlayed: 15 };
    drawn(host, 200);
    expect(host.advance()).toBe(false);
    expect(host.state.extraGame).toBe(true);
    // A second table picks the match up at the start of the extra game, as a rejoin does.
    const joiner = make();
    resumeAt(joiner, { round: structuredClone(host.state.round), scores: host.players.map((p) => p.score), pot: host.state.riichiPot, goulash: host.state.goulash, extra: host.state.extraGame });
    expect(joiner.state.extraGame).toBe(true);
    drawn(host, 300);
    drawn(joiner, 300);
    expect(joiner.advance()).toBe(host.advance());
    expect(joiner.matchOver).toBe(true);
  });
});
