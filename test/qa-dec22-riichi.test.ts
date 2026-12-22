// QA Dec 22 (riichi): Japanese Riichi and relatives.

import { describe, expect, it } from 'vitest';
import { MahjongGame } from '../src/engine/game';
import { winningDecompositions } from '../src/engine/hand';
import { getProfile } from '../src/engine/rules';
import { riichiProfile } from '../src/engine/rules/riichi';
import type { ScoringContext } from '../src/engine/rules/types';
import type { Meld } from '../src/engine/state';
import { parseKinds, toCounts } from '../src/engine/tiles';
import { rig } from './helpers/qaRig';

const P = riichiProfile;
const k = (s: string) => parseKinds(s)[0];
function best(hand: string, win: string, opts: Partial<ScoringContext> = {}, melds: Meld[] = []) {
  const counts = toCounts(parseKinds(hand));
  const decomps = winningDecompositions(counts, melds.length, P.shapes);
  expect(decomps.length).toBeGreaterThan(0);
  const scores = decomps.map((d) =>
    P.score({ decomposition: d, melds, concealedCounts: counts, winKind: k(win), selfDrawn: false, seatWind: 'S', prevailingWind: 'E', isDealer: false, lastTileOfWall: false, afterKong: false, dealerRepeat: 0, ...opts }),
  );
  return scores.sort((a, b) => b.points - a.points)[0];
}
const kong = (spec: string): Meld => ({ type: 'kong', tiles: parseKinds(spec).map((kind, i) => ({ id: 500 + i + kind * 4, kind })), concealed: true });

describe('a wait only on the fifth copy of a kind is not ready', () => {
  it('no riichi on it, and it is noten at a wall game', () => {
    const g = new MahjongGame(getProfile('riichi')!, ['A', 'B', 'C', 'D'], 3);
    g.startHand(3);
    // Throwing the 9p would leave 1111m 234p 567p 789s: its only "wait" is a fifth 1m.
    rig(g, [{ hand: '1m 1m 1m 1m 2p 3p 4p 5p 6p 7p 7s 8s 9s 9p' }, null, null, null]);
    const hand = g.players[0].hand;
    const riichiKinds = g.turnOptions(0).riichiDiscards.map((id) => hand.find((t) => t.id === id)!.kind);
    expect(riichiKinds).not.toContain(k('9p'));
    expect(riichiKinds).toContain(k('1m')); // throwing a 1m waits on the 9p
    g.discard(0, hand.find((t) => t.kind === k('9p'))!.id);
    expect(g.waitsOf(0)).toEqual([]);
    expect(g.isTenpai(0)).toBe(false);
  });
  it('an ordinary ready hand is still tenpai', () => {
    const g = new MahjongGame(getProfile('riichi')!, ['A', 'B', 'C', 'D'], 3);
    g.startHand(3);
    rig(g, [{ hand: '1m 1m 1m 2p 3p 4p 5p 6p 7p 7s 8s 9s 9p E' }, null, null, null]);
    g.discard(0, g.players[0].hand.find((t) => t.kind === k('E'))!.id);
    expect(g.isTenpai(0)).toBe(true);
  });
});

describe('Riichi tournament uma when the match ends early', () => {
  it('settleMatchEnd pays the leftover sticks to first place, then the uma', () => {
    const g = new MahjongGame(getProfile('riichi-tournament')!, ['A', 'B', 'C', 'D'], 1);
    g.players.forEach((p, i) => (p.score = [40000, 30000, 29000, 20000][i]));
    g.state.riichiPot = 1000;
    g.settleMatchEnd();
    expect(g.players.map((p) => p.score)).toEqual([56000, 35000, 24000, 5000]);
    expect(g.state.riichiPot).toBe(0);
  });
});

describe('han and fu spot checks', () => {
  it('shanpon ron makes that pung open: 60 fu, sanankou not suuankou', () => {
    const s = best('111m 999p EEE 55s 222s', '2s');
    expect(s.fu).toBe(60);
    expect(s.items.map((i) => i.name)).toEqual(['Yakuhai: round wind', 'Toitoi', 'Sanankou']);
    expect(s.points).toBe(8000);
  });
  it('closed honour kong is 32 fu: riichi + round wind, penchan ron = 70 fu 2 han', () => {
    const s = best('123m 456p 789s 55p', '3m', { riichi: true }, [kong('EEEE')]);
    expect(s.fu).toBe(70);
    expect(s.points).toBe(4500);
  });
  it('kita are dora and count again when North is dora', () => {
    const s = best('234m 567m 345p 678s 99p', '4m', { riichi: true, flowers: [30, 30], doraKinds: [30] });
    expect(s.value).toBe(6);
    expect(s.tier).toBe('Haneman');
  });
  it('no ura dora without riichi; a rinshan on the last tile is not haitei', () => {
    expect(best('234m 567m 345p 678s 99p', '4m', { selfDrawn: true, uraDoraKinds: [k('9p')] }).value).toBe(2);
    const r = best('234m 567m 99p', '4m', { selfDrawn: true, lastTileOfWall: true, afterKong: true }, [kong('1111s'), kong('2222p')]);
    expect(r.items.map((i) => i.name)).toEqual(['Menzen Tsumo', 'Rinshan Kaihou']);
  });
});
