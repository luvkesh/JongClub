// QA Dec 22, round 2 (b01): scoring for Hong Kong, Taiwanese (tai and the Dubai club card) and Dubai Asian.
// Worked example hands checked line by line against the faan / tai tables, plus payments.
import { describe, expect, it } from 'vitest';
import { calculate, handNow } from '../src/ai/handScore';
import { MahjongGame } from '../src/engine/game';
import { winningDecompositions } from '../src/engine/hand';
import { getProfile, withHouseRules } from '../src/engine/rules';
import { HK_TABLE, HK_UNIT, hkFullGun, hkHalfGun } from '../src/engine/rules/hongkong';
import { TW_BASE, TW_PER_TAI } from '../src/engine/rules/taiwanese';
import type { HandScore, RuleProfile, ScoringContext } from '../src/engine/rules/types';
import type { Meld } from '../src/engine/state';
import { parseKinds, toCounts } from '../src/engine/tiles';
import { onClaim } from './audit-helpers';
import { COLUMNS, scoreLine, useLang } from '../src/i18n';
import { guideFor } from '../src/ui/scoringGuideData';

const k = (s: string) => parseKinds(s)[0];
const meld = (spec: string, type: Meld['type'] = 'pung', concealed = false): Meld => ({ type, tiles: parseKinds(spec).map((kind, i) => ({ id: 500 + i + kind * 4, kind })), concealed, from: concealed ? undefined : 1 });
function best(P: RuleProfile, hand: string, win: string, opts: Partial<ScoringContext> = {}, melds: Meld[] = []): HandScore {
  const counts = toCounts(parseKinds(hand));
  const ds = winningDecompositions(counts, melds.length, P.shapes);
  expect(ds.length).toBeGreaterThan(0);
  return ds
    .map((d) => P.score({ decomposition: d, melds, concealedCounts: counts, winKind: k(win), selfDrawn: false, seatWind: 'S', prevailingWind: 'E', isDealer: false, lastTileOfWall: false, afterKong: false, dealerRepeat: 0, house: P.houseChoices, ...opts }))
    .sort((a, b) => b.points - a.points)[0];
}
const lines = (s: HandScore) => Object.fromEntries(s.items.map((i) => [i.name, i.value]));

const HK = getProfile('hongkong')!;
const TW = getProfile('taiwanese')!;
const DUBAI = withHouseRules(TW, { scoring: 'dubai' });
const UAE = getProfile('uae')!;

describe('Hong Kong worked hands', () => {
  it('heavenly and earthly hands are limit hands (天糊, 地糊)', () => {
    const heaven = best(HK, '123m 456p 789s 234s 55m', '5m', { selfDrawn: true, isDealer: true, heavenly: true });
    expect(heaven.limit).toBe(true);
    expect(heaven.value).toBe(10);
    expect(heaven.items[0].name).toBe('Blessing of Heaven');
    const earth = best(HK, '123m 456p 789s 234s 55m', '5m', { earthly: true, discarderIsDealer: true });
    expect(earth.items[0].name).toBe('Blessing of Earth');
    expect(earth.points).toBe(HK_UNIT * HK_TABLE[10]);
    // An ordinary self-draw by the dealer is not.
    expect(best(HK, '123m 456p 789s 234s 55m', '5m', { selfDrawn: true, isDealer: true }).value).toBe(4);
    // The guide lists both.
    const limits = guideFor(HK).sections.find((s) => s.lines.some((l) => l.name === 'Nine Gates'))!;
    expect(limits.lines.map((l) => l.name)).toEqual(expect.arrayContaining(['Blessing of Heaven', 'Blessing of Earth']));
  });

  it('a concealed all-chow hand with the seat flower: 3 faan on the half-spicy table', () => {
    const s = best(HK, '123m 456p 789s 234s 55m', '5m', { flowers: [35] });
    expect(lines(s)).toEqual({ 'Concealed hand': 1, 'All Chows': 1, 'Seat flower': 1 });
    expect(s.points).toBe(HK_UNIT * 8);
  });

  it('half flush, all pungs, dragon and round wind: faan add up and the table caps at 10', () => {
    const s = best(HK, 'RdRdRd 111m 99m', '9m', { selfDrawn: true }, [meld('EEE'), meld('555m')]);
    // Red pung 1 + round wind 1 + all pungs 3 + half flush 3 + self-drawn 1 + no flowers 1 + mixed terminals? no (5m).
    expect(lines(s)).toMatchObject({ 'Self-drawn': 1, 'All Pungs': 3, 'Red Dragon pung': 1, 'Round wind pung': 1, 'Half Flush': 3, 'No flowers': 1 });
    expect(s.value).toBe(10);
    expect(s.limit).toBe(true);
  });

  it('half gun and full gun move the same money on a discard; a self-draw is paid by all', () => {
    const s = best(HK, '123m 456p 789s 234s 55m', '5m', { flowers: [35] });
    const half = hkHalfGun(0, 2, s, 1, 4);
    expect(half.map((p) => p.amount)).toEqual([s.points / 2, s.points, s.points / 2]);
    expect(hkFullGun(0, 2, s, 1, 4)).toEqual([{ from: 2, to: 0, amount: 2 * s.points }]);
    expect(hkHalfGun(0, null, s, 1, 4).map((p) => p.amount)).toEqual([s.points, s.points, s.points]);
  });
});

describe('Taiwanese worked hands', () => {
  it('heavenly hand 24 tai and earthly hand 16 tai (天胡, 地胡), in place of the concealed self-draw', () => {
    const heaven = best(TW, '123m 456m 789m 234p 567p 99s', '5p', { selfDrawn: true, isDealer: true, heavenly: true });
    expect(lines(heaven)).toEqual({ 'Blessing of Heaven': 24, Dealer: 1 });
    expect(heaven.points).toBe(TW_BASE + 25 * TW_PER_TAI);
    const earth = best(TW, '123m 456m 789m 234p 567p 99s', '5p', { selfDrawn: true, firstDraw: true });
    expect(lines(earth)).toEqual({ 'Blessing of Earth': 16 });
    // First draw only counts for a non-dealer's self-draw.
    expect(lines(best(TW, '123m 456m 789m 234p 567p 99s', '5p', { firstDraw: true }))).not.toHaveProperty('Blessing of Earth');
    expect(guideFor(TW).sections[0].lines.map((l) => l.name)).toEqual(expect.arrayContaining(['Blessing of Heaven', 'Blessing of Earth']));
  });

  it('all honours with small three dragons, five concealed pungs and the winds', () => {
    const s = best(TW, 'EEE SSS WWW RdRdRd GdGdGd WdWd', 'Wd', { selfDrawn: true });
    expect(lines(s)).toEqual({ 'Concealed self-draw': 3, 'Single wait': 1, 'All pungs': 4, 'Five concealed pungs': 8, 'All honours': 16, 'Small three dragons': 4, 'Seat wind pung': 1, 'Round wind pung': 1 });
    expect(s.points).toBe(TW_BASE + 38 * TW_PER_TAI);
  });

  it('all melded (全求人) on a discard, and the pung finished by a discard is not concealed', () => {
    const melded = best(TW, '9s 9s', '9s', {}, [meld('123m', 'chow'), meld('456m', 'chow'), meld('789m', 'chow'), meld('234p', 'chow'), meld('567p', 'chow')]);
    expect(lines(melded)).toEqual({ 'All melded': 2, 'Single wait': 1 });
    const s = best(TW, '111p 222p 333s 444m 678s 55m', '4m');
    expect(lines(s)).toEqual({ 'Concealed hand': 1, 'Three concealed pungs': 2 });
    expect(lines(best(TW, '111p 222p 333s 444m 678s 55m', '4m', { selfDrawn: true }))).toMatchObject({ 'Four concealed pungs': 5 });
  });

  it('dealer on a two-deal streak: 5 tai on the winner, and paid on top by the dealer to a non-dealer', () => {
    const d = best(TW, '123m 456m 789m 234p 567p 99s', '4p', { isDealer: true, dealerRepeat: 2 });
    expect(lines(d)).toEqual({ Dealer: 1, 'Dealer streak × 2': 4, 'Concealed hand': 1, 'Ping Hu': 2 });
    const n = best(TW, '123m 456m 789m 234p 567p 99s', '4p');
    expect(TW.payments(1, 0, n, 0, 4, 2)).toEqual([{ from: 0, to: 1, amount: n.points + 5 * TW_PER_TAI }]);
    expect(TW.payments(1, 2, n, 0, 4, 2)).toEqual([{ from: 2, to: 1, amount: n.points }]);
  });
});

describe('Dubai Asian (classic faan with flowers)', () => {
  it('seat flower and a full set of seasons, with the classic limit of 8', () => {
    const s = best(UAE, '123m 456p 789s 234s 55m', '5m', { flowers: [35, 38, 39, 40, 41] });
    expect(lines(s)).toMatchObject({ 'Concealed hand': 1, 'All Chows': 1, 'Seat flower': 1, 'All four seasons': 2 });
    expect(s.points).toBe(16 * 2 ** 5);
  });
});

describe('score line names are translated', () => {
  it('the flower set and seat season lines read in every language', () => {
    try {
      for (const lang of COLUMNS) {
        useLang(lang);
        for (const name of ['All four seasons', 'All four flowers', 'Seat season', 'Blessing of Heaven', 'Blessing of Earth']) expect(scoreLine(name), `${lang}: ${name}`).not.toBe(name);
      }
    } finally {
      useLang('en');
    }
  });
});

describe('hand-score card: the waits after a discard are later tiles, never a heavenly hand', () => {
  for (const P of [DUBAI, getProfile('riichi')!, HK, TW]) {
    it(`${P.id}${P.houseChoices?.scoring === 'dubai' ? ' (Dubai card)' : ''}: the dealer's discard options show no heavenly hand`, () => {
      const g = new MahjongGame(P, ['A', 'B', 'C', 'D'], 3);
      g.startHand(11);
      const d = g.dealer;
      expect(g.state.phase).toMatchObject({ kind: 'turn', seat: d });
      const sixteen = P.handSize === 16;
      g.players[d].hand = parseKinds(sixteen ? '123m 456m 789m 234p 567p 9s Wd' : '234p 456p 789s 234s 5s Wd').map((kind, i) => ({ id: 900 + i, kind }));
      const heavenly = ['East is dealt Mahjong', 'Tenhou', 'Blessing of Heaven'];
      const now = handNow(g, d);
      expect(now.state).toBe('discard');
      if (now.state === 'discard') for (const o of now.options) for (const w of o.waits) for (const v of [w.ron, w.tsumo]) expect(v?.score.items.map((i) => i.name) ?? []).not.toEqual(expect.arrayContaining([expect.stringMatching(new RegExp(heavenly.join('|')))]));
      // The calculator scores the hand as if won now, on the deal: then it is the heavenly hand (as the table would pay it).
      const c = calculate(g, d, { hand: parseKinds(sixteen ? '123m 456m 789m 234p 567p 99s' : '234p 456p 789s 234s 55s'), melds: [], selfDrawn: true });
      expect(c.ok).toBe(true);
      if (c.ok) expect(c.win.score.items.map((i) => i.name).filter((n) => heavenly.includes(n))).toHaveLength(1);
    });
  }
});

describe('hand-score card: the discard on the table is scored as the real discard', () => {
  const settle = (g: MahjongGame) => {
    g.respond(0, { type: 'win' });
    for (const s of g.pendingClaimSeats()) if (g.state.phase.kind === 'claims') g.respond(s, { type: 'pass' });
    const ph = g.state.phase;
    if (ph.kind !== 'handOver' || ph.result.type !== 'win') throw new Error('no win');
    return { score: ph.result.score!, delta: ph.result.deltas[0] - (ph.result.potWon ?? 0) };
  };
  it('Hong Kong: East’s first discard is the earthly hand, and the card says what it pays', () => {
    // Seat 3 deals and throws its first tile.
    const { g, kind } = onClaim({ variation: 'hongkong', hand: '123m 456m 789p RdRdRd 5s', tile: '5s' });
    const now = handNow(g, 0);
    if (now.state !== 'ready') throw new Error(now.state);
    const ron = now.waits.find((w) => w.kind === kind)!.ron!;
    expect(ron.score.items[0].name).toBe('Blessing of Earth');
    const real = settle(g);
    expect(ron.score.points).toBe(real.score.points);
    expect(ron.collect).toBe(real.delta);
  });

  it('Dubai card: the card shows "East gives winning tile" and the table pays the same', () => {
    const { g, kind } = onClaim({ variation: 'taiwanese', house: { scoring: 'dubai' }, hand: '123m 456m 789p 234p 567s 9s', tile: '9s' });
    const now = handNow(g, 0);
    if (now.state !== 'ready') throw new Error(now.state);
    const ron = now.waits.find((w) => w.kind === kind)!.ron!;
    expect(ron.score.items.map((i) => i.name)).toEqual(expect.arrayContaining(['East gives winning tile', 'Earthly Hand']));
    const real = settle(g);
    expect(ron.score.points).toBe(real.score.points);
    expect(ron.collect).toBe(real.delta);
  });
});
