// QA Dec 22 (india-rules): India Rules checked against docs/variants/india-rules.md.
import { describe, expect, it } from 'vitest';
import { MahjongGame } from '../src/engine/game';
import { withHouseRules } from '../src/engine/rules';
import { indiaProfile } from '../src/engine/rules/india';
import { parseKinds } from '../src/engine/tiles';
import { rig } from './helpers/qaRig';

const k = (s: string) => parseKinds(s)[0];

describe('India West penalty: a thrower who is calling pays no penalty (book p. 26)', () => {
  it('a clean, ready thrower is calling: everyone pays the winner as usual', () => {
    const g = new MahjongGame(withHouseRules(indiaProfile, { indiaRounds: 'W' }), ['A', 'B', 'C', 'D'], 21);
    g.startHand(21);
    rig(
      g,
      [
        // Clean suit (3 doubles) + concealed: ready on 9m or 3m, throws 5p.
        { hand: '1m 1m 1m 5m 5m 5m 7m 7m 7m 9m 9m 3m 3m 5s' },
        { hand: 'RdRdRd 5s', melds: [{ spec: '2s 2s 2s', type: 'pung', from: 0 }, { spec: 'S S S', type: 'pung', from: 2 }, { spec: 'W W W', type: 'pung', from: 3 }] },
      ],
      { turn: 0 },
    );
    g.discard(0, g.players[0].hand.find((t) => t.kind === k('5s'))!.id);
    expect(g.isTenpai(0)).toBe(true);
    expect(g.callingForMahjong(0)).toBe(true);
    for (const s of g.pendingClaimSeats()) g.respond(s, { type: s === 1 ? 'win' : 'pass' });
    const end = g.state.phase;
    if (end.kind !== 'handOver' || end.result.type !== 'win') throw new Error('no win');
    expect(end.result.payments.some((p) => p.reason === 'Penalty: pays for the table')).toBe(false);
    // Everyone pays the winner (seat 0 is East and pays double).
    const pts = end.result.score!.points;
    const toWinner = (from: number) => end.result.payments.filter((p) => p.from === from && p.to === 1 && !p.reason).reduce((a, p) => a + p.amount, 0);
    expect([toWinner(0), toWinner(2), toWinner(3)]).toEqual([2 * pts, pts, pts]);
  });

  it('a clean ready hand short of 3 doubles is not calling', () => {
    const g = new MahjongGame(withHouseRules(indiaProfile, { indiaRounds: 'W' }), ['A', 'B', 'C', 'D'], 21);
    g.startHand(21);
    rig(
      g,
      [
        // One suit with an honour pung (no double for that), one exposed pung: not concealed, no doubles.
        { hand: '1m 1m 1m 5m 5m 5m 9m 9m 3m 3m 5s', melds: [{ spec: 'N N N', type: 'pung', from: 3 }] },
        { hand: 'RdRdRd 5s', melds: [{ spec: '2s 2s 2s', type: 'pung', from: 0 }, { spec: 'S S S', type: 'pung', from: 2 }, { spec: 'W W W', type: 'pung', from: 3 }] },
      ],
      { turn: 0 },
    );
    g.discard(0, g.players[0].hand.find((t) => t.kind === k('5s'))!.id);
    expect(g.isTenpai(0)).toBe(true);
    expect(g.callingForMahjong(0)).toBe(false);
  });
});
