// QA Dec 22 (engine-core): regressions for the core engine fixes.

import { describe, expect, it } from 'vitest';
import { MahjongGame } from '../src/engine/game';
import { getProfile } from '../src/engine/rules';
import { parseKinds } from '../src/engine/tiles';
import { tableIds } from '../scripts/qa/fuzz-invariants';
import { rig, total } from './helpers/qaRig';

const k = (s: string) => parseKinds(s)[0];

describe('robbing the kong with three robbers (Riichi sanchahou)', () => {
  it('the hand is abandoned and the added tile goes back to the kong maker: no tile is lost', () => {
    const g = new MahjongGame(getProfile('riichi')!, ['A', 'B', 'C', 'D'], 5);
    g.startHand(5);
    rig(g, [
      { hand: '2p 3p 4p 6s 7s 8s N N Wd Wd 5m', melds: [{ spec: '5m 5m 5m', type: 'pung', from: 2 }] },
      { hand: '1m 2m 3m 4m 6m 7m 8m 9m 1p 1p 1p 2p 2p' },
      { hand: '4m 6m 4p 5p 6p 7p 8p 9p 1s 2s 3s E E' },
      { hand: '4m 6m 4s 5s 6s 7s 8s 9s 2s 3s 4s S S' },
    ]);
    const ids = tableIds(g.state).join();
    const t0 = total(g);
    g.declareKong(0, k('5m'));
    const ph = g.state.phase;
    expect(ph.kind === 'claims' && ph.robKong).toBe(true);
    expect(g.pendingClaimSeats()).toEqual([1, 2, 3]);
    for (const s of g.pendingClaimSeats()) g.respond(s, { type: 'win' });
    const end = g.state.phase;
    if (end.kind !== 'handOver') throw new Error('hand not over');
    expect(end.result.abortive).toBe('tripleRon');
    expect(tableIds(g.state).join()).toBe(ids);
    // The pung stays a pung and the fourth 5m is back in the hand.
    expect(g.players[0].melds[0].type).toBe('pung');
    expect(g.players[0].hand.filter((t) => t.kind === k('5m')).length).toBe(1);
    expect(total(g)).toBe(t0);
  });
});

describe('a wait on a fifth copy is not a ready hand', () => {
  it('Riichi wall game: a hand waiting only on a tile it holds all four of is not tenpai and is not paid', () => {
    const g = new MahjongGame(getProfile('riichi')!, ['A', 'B', 'C', 'D'], 5);
    g.startHand(5);
    // Seat 0 throws a non-terminal so no nagashi mangan muddies the payments.
    const r = rig(g, [{ hand: '2p 3p 4p 6s 7s 8s N N W Wd Wd Rd Gd 5s' }, { hand: '1m 1m 1m 1m 2p 3p 4p 5p 6p 7p 7s 8s 9s' }, { hand: '2m 3m 4m 5m 6m 7m 3s 4s 5s 6p 7p 8p 9p' }, null], { liveLeft: 0 });
    expect(g.waitsOf(1)).toEqual([]);
    expect(g.isTenpai(1)).toBe(false);
    expect(g.isTenpai(2)).toBe(true); // tanki on 9p (a real wait)
    g.discard(0, r.tile(0, '5s').id);
    const ph = g.state.phase;
    if (ph.kind !== 'handOver') throw new Error('hand not over');
    expect(ph.result.tenpai).toEqual([false, false, true, false]);
    expect(ph.result.deltas[1]).toBeLessThan(0);
    expect(ph.result.deltas[2]).toBeGreaterThan(0);
  });

  it('an ordinary ready hand is still ready', () => {
    const g = new MahjongGame(getProfile('riichi')!, ['A', 'B', 'C', 'D'], 5);
    g.startHand(5);
    rig(g, [null, { hand: '1m 1m 1m 2p 3p 4p 5p 6p 7p 7s 8s 9s 9s' }, null, null]);
    expect(g.isTenpai(1)).toBe(true);
  });
});

describe('illegal actions', () => {
  it('a Charleston vote from a seat that is not at the table is refused and counts for nothing', () => {
    const g = new MahjongGame(getProfile('american')!, ['A', 'B', 'C', 'D'], 3);
    g.startHand(3);
    g.state.phase = { kind: 'charlestonVote', votes: {} };
    for (const bad of [-1, 4, 1.5, Number.NaN]) expect(() => g.charlestonVote(bad, true)).toThrow();
    g.charlestonVote(0, true);
    g.charlestonVote(1, true);
    g.charlestonVote(2, true);
    const ph = g.state.phase;
    // Still waiting for seat 3: three real votes are not four.
    expect(ph.kind).toBe('charlestonVote');
    if (ph.kind === 'charlestonVote') expect(Object.keys(ph.votes)).toEqual(['0', '1', '2']);
  });
});
