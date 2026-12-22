// QA Dec 22, round 2 (b02): Riichi and Sanma rules and scoring edge cases.

import { describe, expect, it } from 'vitest';
import { MahjongGame } from '../src/engine/game';
import { getProfile } from '../src/engine/rules';
import { parseKinds } from '../src/engine/tiles';
import { rig } from './helpers/qaRig';

const k = (s: string) => parseKinds(s)[0];

describe('sanma: a riichi hand that sets aside a winning North is furiten', () => {
  it('kita on the North that would have won locks riichi furiten', () => {
    const g = new MahjongGame(getProfile('sanma')!, ['A', 'B', 'C'], 5);
    g.startHand(5);
    rig(g, [{ hand: '1p 2p 3p 4p 5p 6p 7p 8p 9p 1s 2s 3s N N' }, null, null]);
    const pl = g.players[0];
    pl.riichi = true;
    pl.riichiPaid = true;
    const opts = g.turnOptions(0);
    expect(opts.canWin).toBe(true);
    expect(opts.kita).toBe(true);
    expect(g.isFuriten(0)).toBe(false);
    g.declareKita(0);
    expect(g.isFuriten(0)).toBe(true);
  });
  it('a North that does not win may still go aside without furiten', () => {
    const g = new MahjongGame(getProfile('sanma')!, ['A', 'B', 'C'], 5);
    g.startHand(5);
    rig(g, [{ hand: '1p 2p 3p 4p 5p 6p 7p 8p 9p 1s 2s 3s 9s N' }, null, null]);
    const pl = g.players[0];
    pl.riichi = true;
    pl.riichiPaid = true;
    expect(g.turnOptions(0).canWin).toBe(false);
    g.declareKita(0);
    expect(g.isFuriten(0)).toBe(false);
  });
});
