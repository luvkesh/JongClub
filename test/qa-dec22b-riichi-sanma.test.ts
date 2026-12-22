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

describe('Riichi: no swap-calling (kuikae) straight after a chi or pon', () => {
  function chiGame(hand: string) {
    const g = new MahjongGame(getProfile('riichi')!, ['A', 'B', 'C', 'D'], 7);
    g.startHand(7);
    // Seat 3 throws a 2m; seat 0 (next in turn) holds 3m 4m.
    rig(g, [{ hand }, null, null, { hand: '2m 1p 1p 1p 9p 9p 9p 1s 1s 1s 9s 9s 9s E' }], { turn: 3 });
    g.discard(3, g.players[3].hand.find((t) => t.kind === k('2m'))!.id);
    return g;
  }
  it('chi 2m with 3m-4m: neither 2m nor 5m may be thrown next', () => {
    const g = chiGame('3m 4m 2m 5m 7p 8p 9p 2s 3s 4s 6s 7s 8s');
    const ph = g.state.phase;
    expect(ph.kind).toBe('claims');
    const chi = g.state.phase.kind === 'claims' ? g.state.phase.options[0].find((o) => o.type === 'chow' && o.using!.join() === [k('3m'), k('4m')].join()) : undefined;
    expect(chi).toBeTruthy();
    for (const s of g.pendingClaimSeats()) g.respond(s, s === 0 ? chi! : { type: 'pass' });
    const kinds = g.turnOptions(0).discards.map((t) => t.kind);
    expect(kinds).not.toContain(k('2m'));
    expect(kinds).not.toContain(k('5m'));
    expect(kinds).toContain(k('7p'));
    expect(() => g.discard(0, g.players[0].hand.find((t) => t.kind === k('5m'))!.id)).toThrow();
    g.discard(0, g.players[0].hand.find((t) => t.kind === k('7p'))!.id);
  });
  it('a chi that would leave only banned tiles is not offered', () => {
    const g = new MahjongGame(getProfile('riichi')!, ['A', 'B', 'C', 'D'], 7);
    g.startHand(7);
    rig(g, [{ hand: '3m 4m 5m 5m', melds: [{ spec: '7p 7p 7p', type: 'pung' }, { spec: '2s 2s 2s', type: 'pung' }, { spec: 'Wd Wd Wd', type: 'pung' }] }, null, null, { hand: '2m 1p 1p 1p 9p 9p 9p 1s 1s 1s 9s 9s 9s E' }], { turn: 3 });
    g.discard(3, g.players[3].hand.find((t) => t.kind === k('2m'))!.id);
    const ph = g.state.phase;
    const opts = ph.kind === 'claims' ? (ph.options[0] ?? []) : [];
    expect(opts.some((o) => o.type === 'chow')).toBe(false);
  });
  it('the AI respects the ban too, and sanma (pon only) bans the ponned kind', () => {
    const g = new MahjongGame(getProfile('sanma')!, ['A', 'B', 'C'], 9);
    g.startHand(9);
    rig(g, [{ hand: '5p 5p 5p 7p 8p 9p 2s 3s 4s 6s 7s 8s 9s' }, null, { hand: '5p 1p 1p 1p 9p 9p 9p 1s 1s 1s 9s 9s 9s E' }], { turn: 2 });
    g.discard(2, g.players[2].hand.find((t) => t.kind === k('5p'))!.id);
    const ph = g.state.phase;
    const pon = ph.kind === 'claims' ? ph.options[0]?.find((o) => o.type === 'pung') : undefined;
    expect(pon).toBeTruthy();
    for (const s of g.pendingClaimSeats()) g.respond(s, s === 0 ? pon! : { type: 'pass' });
    expect(g.turnOptions(0).discards.map((t) => t.kind)).not.toContain(k('5p'));
  });
});

describe('sanma point split rounds from the four-player payments', () => {
  it('30 fu 1 han non-dealer self-draw: 300/500 plus half the absent 300 each = 500 and 700', async () => {
    const { sanmaPayments } = await import('../src/engine/rules/sanma');
    const pay = sanmaPayments(true);
    const s = { value: 1, unit: 'han', items: [], points: 1000, base: 240 } as never;
    expect(pay(1, null, s, 0, 3, 0).map((p) => [p.from, p.amount])).toEqual([[0, 700], [2, 500]]);
    // Mangan: 4,000/2,000 plus 1,000 each.
    const m = { value: 5, unit: 'han', items: [], points: 8000, base: 2000 } as never;
    expect(pay(1, null, m, 0, 3, 0).map((p) => p.amount)).toEqual([5000, 3000]);
    expect(pay(0, null, m, 0, 3, 1).map((p) => p.amount)).toEqual([6100, 6100]);
    // Tsumo loss is unchanged: 300/500.
    expect(sanmaPayments(false)(1, null, s, 0, 3, 0).map((p) => p.amount)).toEqual([500, 300]);
  });
});
