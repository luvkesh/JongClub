// QA Dec 22 round 2 (b05): the Chinese regional tables (Beijing, Shanghai, Wuhan,
// Fujian, Guangdong, Northeast, Sichuan), Wright-Patterson, European Classical
// and the Kolkata Joker Club.

import { describe, expect, it } from 'vitest';
import { MahjongGame } from '../src/engine/game';
import { getProfile, withHouseRules } from '../src/engine/rules';
import { parseKinds } from '../src/engine/tiles';
import { rig, total } from './helpers/qaRig';
import { calculate } from '../src/ai/handScore';

const game = (id: string, house: Record<string, string> = {}, seed = 7) => {
  const g = new MahjongGame(withHouseRules(getProfile(id)!, house), ['A', 'B', 'C', 'D'], seed);
  g.startHand(seed);
  return g;
};
const k = (s: string) => parseKinds(s)[0];

describe('Guangdong push-down', () => {
  it('a limit hand that robs a kong is still paid for the whole table by the kong’s owner (qiang gang bao)', () => {
    const g = game('guangdong');
    // Seat 0 adds the fourth 9s to its pung; seat 1 is waiting on 9s for Thirteen Orphans.
    rig(g, [
      { hand: '2m 3m 4m 5m 6m 7m 8m 2p 3p 4p 9s', melds: [{ spec: '9s 9s 9s', type: 'pung', from: 3 }] },
      { hand: '1m 9m 1p 9p 1s E S W N Rd Gd Wd Wd' },
    ]);
    const t0 = total(g);
    g.declareKong(0, k('9s'));
    expect(g.state.phase.kind).toBe('claims');
    g.respond(1, { type: 'win' });
    for (const s of g.pendingClaimSeats()) g.respond(s, { type: 'pass' });
    const end = g.state.phase;
    if (end.kind !== 'handOver') throw new Error(end.kind);
    expect(end.result.score!.value).toBe(5);
    // 2 × 2^5 = 64, paid as a self-draw by all three (double each): 64 × 2 × 3.
    expect(end.result.payments).toEqual([{ from: 0, to: 1, amount: 384 }]);
    expect(total(g)).toBe(t0);
  });
});

describe('Wuhan Red Dragons', () => {
  it('the score calculator never scores a Red Dragon as a hand tile: they are set aside when drawn', () => {
    const g = game('wuhan');
    const hand = parseKinds('1m 2m 3m 4m 5m 6m 7p 8p 9p Rd Rd Rd 5s 5s');
    const r = calculate(g, 0, { hand, melds: [], selfDrawn: true });
    expect(r.ok).toBe(false);
    // The same shape with a real set wins.
    expect(calculate(g, 0, { hand: parseKinds('1m 2m 3m 4m 5m 6m 7p 8p 9p 2s 3s 4s 5s 5s'), melds: [], selfDrawn: true }).ok).toBe(true);
  });
});
