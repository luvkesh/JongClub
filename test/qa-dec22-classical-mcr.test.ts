// QA Dec 22 (classical-mcr): Chinese Classical and Chinese Official (MCR)
// scoring checked against well-known hands, with regressions for the bugs found.
import { describe, expect, it } from 'vitest';
import { standardDecompositions } from '../src/engine/hand';
import { parseKinds, toCounts } from '../src/engine/tiles';
import { mcrPayments, mcrScore } from '../src/engine/rules/mcr';
import { classicPayments } from '../src/engine/rules/classic';
import type { Meld } from '../src/engine/state';
import { onTurn, type Setup } from './audit-helpers';

const k = (s: string) => parseKinds(s)[0];
function win(s: Setup, tile: string, self: boolean) {
  return onTurn(s).evaluateWin(0, k(tile), self, false)?.score ?? null;
}
const names = (sc: { items: { name: string }[] } | null) => sc?.items.map((i) => i.name) ?? [];
const MCR0 = { variation: 'mcr', house: { minFan: '0' } };

let id = 0;
const meld = (type: Meld['type'], kinds: string, concealed = false): Meld => ({ type, tiles: parseKinds(kinds).map((kind) => ({ id: id++, kind })), concealed, from: concealed ? undefined : 1 });
/** MCR's best standard reading of a hand with declared melds (seat South, round East). */
function mcrBest(hand: string, melds: Meld[], tile: string, self: boolean) {
  const counts = toCounts(parseKinds(hand));
  let best: ReturnType<typeof mcrScore> | null = null;
  for (const d of standardDecompositions(counts, 4 - melds.length)) {
    const s = mcrScore({ decomposition: d, melds, concealedCounts: counts, winKind: k(tile), selfDrawn: self, seatWind: 'S', prevailingWind: 'E', isDealer: false, lastTileOfWall: false, afterKong: false, dealerRepeat: 0, house: { minFan: '0' } });
    if (!best || s.value > best.value) best = s;
  }
  return best;
}

describe('MCR exclusions (no double counting)', () => {
  it('All Simples already implies No Honours', () => {
    const sc = win({ ...MCR0, hand: '234m 456p 678s 345s 22p' }, '2p', false);
    expect(names(sc)).toContain('All Simples');
    expect(names(sc)).not.toContain('No Honours');
    // All Simples 2, All Chows 2, Mixed Shifted Chows 6, Short Straight 1, Single Wait 1, Concealed Hand 2.
    expect(sc?.value).toBe(14);
  });

  it('All Chows already implies No Honours', () => {
    const sc = win({ ...MCR0, hand: '123m 456p 789s 345s 22p' }, '2p', false);
    expect(names(sc)).toContain('All Chows');
    expect(names(sc)).not.toContain('No Honours');
    expect(sc?.value).toBe(2 + 8 + 1 + 2); // All Chows, Mixed Straight, Single Wait, Concealed Hand
  });

  it('All Fives drops All Simples and what it implies (No Honours)', () => {
    const sc = win({ ...MCR0, hand: '345m 456p 555s 55p 345s' }, '5p', false);
    expect(names(sc)).toContain('All Fives');
    expect(names(sc)).not.toContain('All Simples');
    expect(names(sc)).not.toContain('No Honours');
  });

  it('Big Three Winds covers its wind pungs only: a pung of nines beside them still scores', () => {
    const sc = win({ ...MCR0, hand: 'EEE SSS WWW 999m 55p' }, '5p', false);
    expect(names(sc)).toContain('Big Three Winds');
    expect(sc?.items.filter((i) => i.name === 'Pung of Terminals or Honours')).toHaveLength(1);
    // Big Three Winds 12, Prevalent and Seat Wind 2+2 (East dealer, East round), Pung of nines 1,
    // Four Concealed Pungs 64, One Voided Suit 1, Single Wait 1.
    expect(sc?.value).toBe(83);
  });

  it('a melded hand of two terminal/wind pungs and two chows', () => {
    const sc = win({ ...MCR0, hand: '22p', melds: [{ type: 'pung', kinds: '111m' }, { type: 'chow', kinds: '234s' }, { type: 'pung', kinds: 'NNN' }, { type: 'chow', kinds: '789p' }] }, '2p', false);
    expect(names(sc).filter((n) => n === 'Pung of Terminals or Honours')).toHaveLength(2);
    expect(names(sc)).toContain('Melded Hand');
    expect(names(sc)).not.toContain('Single Wait');
    expect(sc?.value).toBe(8);
  });
});

describe('MCR well-known hands', () => {
  it.each([
    ['Thirteen Orphans', '19m 19p 19s ESWN RdGdWd Rd', 'Rd', false, 88],
    ['Seven Shifted Pairs', '22m 33m 44m 55m 66m 77m 88m', '8m', false, 90], // + All Simples
    ['Pure Terminal Chows', '123m 123m 789m 789m 55m', '5m', true, 69], // + Single Wait, Fully Concealed
    ['All Even Pungs', '222m 444p 666s 888s 22s', '2s', false, 89], // + Four Concealed Pungs, Single Wait
    ['Little Three Dragons', 'RdRdRd GdGdGd WdWd 123m 456m', '6m', false, 75],
    ['All Terminals', '111m 111p 111s 999m 99p', '9p', false, 145], // + Four Concealed, Triple Pung, Single Wait
    ['Lesser Honours and Knitted Tiles', '147m 258p 369s ESW Rd Gd', 'Gd', false, 24], // + Knitted Straight
  ] as const)('%s', (fanName, hand, tile, self, value) => {
    const sc = win({ ...MCR0, hand }, tile, self);
    expect(names(sc)).toContain(fanName);
    expect(sc?.value).toBe(value);
  });

  it('two waits (5s or 2s) is no Single Wait; flowers add points but not fan toward the minimum', () => {
    const sc = win({ variation: 'mcr', hand: '123m 456p 789s 234s 55s', flowers: [0, 1, 4] }, '5s', false);
    expect(names(sc)).not.toContain('Single Wait');
    expect(sc?.value).toBe(12); // All Chows 2, Mixed Straight 8, Concealed Hand 2
    expect(sc?.points).toBe(15);
    expect(win({ variation: 'mcr', hand: '22p 345m 567s', melds: [{ type: 'pung', kinds: 'RdRdRd' }, { type: 'chow', kinds: '234s' }] }, '2p', false)).toBeNull();
  });

  it('kongs: two concealed kongs, a melded plus a concealed kong, four kongs', () => {
    const two = mcrBest('123m 456p 99s', [meld('kong', '5555s', true), meld('kong', '7777p', true)], '9s', false);
    expect(names(two)).toEqual(expect.arrayContaining(['Two Concealed Kongs', 'Concealed Hand']));
    const mixed = mcrBest('123m 456p 99s', [meld('kong', '5555s'), meld('kong', '7777p', true)], '9s', false);
    expect(names(mixed)).toEqual(expect.arrayContaining(['Melded Kong', 'Concealed Kong']));
    const four = mcrBest('99s', [meld('kong', '1111s'), meld('kong', '7777p'), meld('kong', 'EEEE'), meld('kong', 'SSSS', true)], '9s', true);
    expect(names(four)).toContain('Four Kongs');
    expect(names(four)).not.toContain('All Pungs');
    expect(names(four)).not.toContain('Single Wait');
  });

  it('payments: an eight base from everyone, the discarder (or all, on a self-draw) adds the points', () => {
    const s = { value: 10, unit: 'fan', items: [], points: 12, limit: false };
    expect(mcrPayments(0, 2, s, 0, 4).map((p) => p.amount)).toEqual([8, 20, 8]);
    expect(mcrPayments(1, null, s, 0, 4).map((p) => p.amount)).toEqual([20, 20, 20]);
  });
});

describe('Classic', () => {
  it.each([
    ['Thirteen Orphans', '19m 19p 19s ESWN RdGdWd Rd', 'Rd', false, 8],
    ['Seven Pairs', '11m 22m 33p 44p 55s 66s EE', 'E', true, 6],
    ['Four Concealed Pungs', '111m 222p 333s 444s 55m', '5m', false, 8],
    ['All Pungs', '111m 222p 333s 444s 55m', '4s', false, 5], // a pung finished on a discard is not concealed
    ['Pure One Suit', '123m 456m 789m 222m 55m', '5m', true, 8],
    ['Big Four Winds', 'EEE SSS WWW NNN 99p', '9p', false, 8],
    ['Crochet', '2m 2p 2s 4m 4p 4s 6m 6p 6s 8m 8p 8s 9m 9s', '9s', false, 7],
    ['Knitting', '1m 1p 3m 3p 4m 4p 5m 5p 6m 6p 8m 8p 9m 9p', '9p', true, 6],
  ] as const)('%s', (line, hand, tile, self, value) => {
    const sc = win({ variation: 'classic', house: { flowers: 'off' }, hand }, tile, self);
    expect(names(sc)).toContain(line);
    expect(sc?.value).toBe(value);
  });

  it('a limit hand beside a mixed pung lists only the limit, so the lines add up to the score', () => {
    const sc = win({ variation: 'classic', hand: '5m 5p 5s RdRdRd GdGdGd WdWdWd 7m 7s' }, '7s', false);
    expect(sc?.value).toBe(8);
    expect(sc?.limit).toBe(true);
    expect(sc?.items.reduce((a, b) => a + b.value, 0)).toBe(8);
  });

  it('flowers: own flower and season 1 each, a full set 2', () => {
    const hand = '123m 456p 789s 234s 55s';
    expect(win({ variation: 'classic', hand, flowers: [0, 4] }, '5s', false)?.value).toBe(4);
    expect(win({ variation: 'classic', hand, flowers: [1, 5] }, '5s', false)?.value).toBe(2);
    expect(win({ variation: 'classic', hand, flowers: [0, 1, 2, 3, 4] }, '5s', false)?.value).toBe(5);
  });

  it('payments: self-draw everyone pays; on a discard the discarder pays double, the others half', () => {
    const s = { value: 2, unit: 'faan', items: [], points: 64, limit: false };
    expect(classicPayments(0, null, s, 0, 4, 0).map((p) => p.amount)).toEqual([64, 64, 64]);
    expect(classicPayments(0, 2, s, 0, 4, 0).map((p) => p.amount)).toEqual([32, 128, 32]);
  });
});
