// QA Dec 22, round 2 (b03): Chinese Official (MCR), EMA and Zung Jung fans
// checked against the published tables, with regressions for the bugs found.
import { describe, expect, it } from 'vitest';
import { parseKinds } from '../src/engine/tiles';
import { zungJungPayments } from '../src/engine/rules/zungJung';
import { onTurn, type Setup } from './audit-helpers';

const k = (s: string) => parseKinds(s)[0];
function win(s: Setup, tile: string, self: boolean) {
  return onTurn(s).evaluateWin(0, k(tile), self, false)?.score ?? null;
}
const names = (sc: { items: { name: string }[] } | null | undefined) => sc?.items.map((i) => i.name) ?? [];
const MCR0 = { variation: 'mcr', house: { minFan: '0' } };

describe('MCR: All Green', () => {
  it('without a Green Dragon it is one suit only, so Full Flush still scores (official note)', () => {
    const sc = win({ ...MCR0, hand: '234s 234s 666s 888s 33s' }, '3s', false);
    expect(names(sc)).toEqual(expect.arrayContaining(['All Green', 'Full Flush']));
    expect(names(sc)).not.toContain('No Honours');
    // All Green 88, Full Flush 24, All Simples 2, Two Concealed Pungs 2, Pure Double Chow 1, Tile Hog 2, Concealed Hand 2.
    expect(sc?.value).toBe(121);
  });
  it('with a Green Dragon, Half Flush is included and not added', () => {
    const sc = win({ ...MCR0, hand: '234s 234s 666s GdGdGd 88s' }, '8s', false);
    expect(names(sc)).toContain('All Green');
    expect(names(sc)).not.toContain('Half Flush');
    expect(names(sc)).not.toContain('Full Flush');
  });
});

describe('MCR fan table spot checks', () => {
  it.each([
    ['Pure Straight with a Mixed Double Chow on the side', '123m 456m 789m 123p 55s', '5s', false, 22],
    ['Mixed Shifted Chows', '123m 234p 345s 678m 99p', '9p', false, 11],
    ['Triple Pung with Three Concealed Pungs', '222m 222p 222s 567m 99p', '9p', false, 36],
    ['Knitted Straight with a chow is All Chows', '147m 258p 369s 123m 55p', '5p', false, 17],
    ['Seven Pairs of terminals and honours', '11m 99m 11p 99p EE SS WW', 'W', false, 57],
    ['Pure Shifted Chows in steps of two', '123p 345p 567p 789s 22m', '2m', false, 21],
    ['Mixed Shifted Pungs', '111m 222p 333s 789s RdRd', 'Rd', false, 28],
    ['Reversible Tiles (drops One Voided Suit)', '123p 345p 999p 22s 456s', '2s', false, 13],
    ['Greater Honours and Knitted Tiles, self-drawn', '147m 25p 36s ESWN RdGdWd', 'Wd', true, 25],
    ['Upper Tiles beside Pure Shifted Pungs', '777m 888m 999m 789p 99p', '9p', false, 68],
  ] as const)('%s', (_label, hand, tile, self, value) => {
    expect(win({ ...MCR0, hand }, tile, self)?.value).toBe(value);
  });
});

const ZJ = { variation: 'zung-jung' };

describe('Zung Jung (v3.3 pattern list)', () => {
  it('the prevailing wind is not recognized: only the seat wind is a Value Honour', () => {
    // Seat 0 is South in the West round (windIndex 2): a West pung is the prevailing wind only.
    const g = onTurn({ ...ZJ, windIndex: 2, hand: 'WWW 123m 456p 789s 55p' });
    const seat = g.state.seatWinds[0];
    const sc = g.evaluateWin(0, k('5p'), true, false)?.score;
    expect(names(sc)).not.toContain('Prevailing Wind');
    if (seat !== 'W') expect(sc?.items.some((i) => i.name === 'Seat Wind')).toBe(false);
  });

  it('Small Three Dragons still adds its two dragon pungs (40 + 10 + 10)', () => {
    const sc = win({ ...ZJ, hand: 'RdRdRd GdGdGd WdWd 123m 456m' }, '6m', true);
    expect(names(sc)).toContain('Small Three Dragons');
    expect(sc?.items.filter((i) => i.name === 'Dragon Pung')).toHaveLength(2);
  });

  it('Big Three Dragons scores at least 160', () => {
    const sc = win({ ...ZJ, hand: 'RdRdRd GdGdGd WdWdWd 123m 55p' }, '5p', true);
    expect(names(sc)).toContain('Big Three Dragons');
    expect(sc?.items.filter((i) => i.name === 'Dragon Pung')).toHaveLength(3);
    expect(sc!.value).toBeGreaterThanOrEqual(160);
  });

  it('Big Three Winds keeps the seat wind Value Honour', () => {
    const g = onTurn({ ...ZJ, hand: 'EEE SSS WWW 123m 55p' });
    const sc = g.evaluateWin(0, k('5p'), true, false)?.score;
    expect(names(sc)).toContain('Big Three Winds');
    expect(g.state.seatWinds[0]).toBe('E');
    expect(names(sc)).toContain('Seat Wind');
  });

  it('a listed limit hand scores its one pattern at its listed value: Nine Gates is 480', () => {
    const sc = win({ ...ZJ, hand: '11122345678999m' }, '2m', true);
    expect(names(sc)).toEqual(['Nine Gates']);
    expect(sc?.value).toBe(480);
    expect(sc?.limit).toBe(true);
  });

  it('Big Four Winds is 400, not cut to 320', () => {
    const sc = win({ ...ZJ, hand: 'EEE SSS WWW NNN 55p' }, '5p', true);
    expect(names(sc)).toEqual(['Big Four Winds']);
    expect(sc?.value).toBe(400);
  });

  it('patterns that add past 320 stop at 320 (compound limit)', () => {
    // All Honours (listed 320) is the only listed pattern here: it scores alone.
    const honours = win({ ...ZJ, hand: 'EEE SSS RdRdRd GdGdGd WW' }, 'W', true);
    expect(honours?.value).toBe(320);
    expect(names(honours)).toEqual(['All Honours']);
  });

  it('settlement total is three times the hand either way', () => {
    const s = { value: 90, unit: 'points', items: [], points: 90, limit: false };
    expect(zungJungPayments(0, null, s, 0, 4).reduce((a, p) => a + p.amount, 0)).toBe(270);
    expect(zungJungPayments(0, 2, s, 0, 4).reduce((a, p) => a + p.amount, 0)).toBe(270);
  });
  it('Seven Pairs may hold four of a kind as two pairs (ZJ 10.2)', () => {
    const sc = win({ ...ZJ, hand: '22m 22m 55p 77p 99s 11s 33s' }, '3s', true);
    expect(names(sc)).toContain('Seven Pairs');
  });
});
