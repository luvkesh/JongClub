// QA round 2 (Dec 22): what the rule book and cards SAY against what the engine DOES.
// Each test pins a place where the text and the scoring/payment code disagreed.
import { describe, expect, it } from 'vitest';
import { buildProfile } from '../src/club/sim';
import { parseKinds } from '../src/engine/tiles';
import { guideFor, guideMarks, minToWin } from '../src/ui/scoringGuideData';
import type { RuleProfile } from '../src/engine/rules/types';
import { onTurn, type Setup } from './audit-helpers';

const k = (s: string) => parseKinds(s)[0];
const P = (v: string, house: Record<string, string> = {}) => buildProfile(v, 'fullNews', house);
const lineNames = (p: RuleProfile) => guideFor(p).sections.flatMap((s) => s.lines.map((l) => l.name));
function win(s: Setup, tile: string, self: boolean, prep?: (g: ReturnType<typeof onTurn>) => void) {
  const g = onTurn(s);
  g.state.turnCount = 4; // not the deal's first turn (no heavenly hand)
  prep?.(g);
  return g.evaluateWin(0, k(tile), self, false)?.score ?? null;
}
const names = (sc: { items: { name: string }[] } | null) => sc?.items.map((i) => i.name) ?? [];

describe('jokers: the bonus for a hand won without them', () => {
  it('the rule book promises a no-joker bonus only where the engine pays one', () => {
    const promises = (p: RuleProfile) => guideFor(p).win.some((w) => /without any scores a bonus/.test(w));
    // Kolkata and Vietnamese score "No jokers used" by default.
    expect(promises(P('indian'))).toBe(true);
    expect(names(win({ variation: 'indian', hand: '123m 456p 789s 234s 55p' }, '5p', true))).toContain('No jokers used');
    // Goulash jokers at a Classic, Hong Kong or Dubai table add no such line to the score.
    for (const v of ['classic', 'hongkong', 'uae']) {
      const p = P(v, { goulash: 'on', goulashJokers: 'on' });
      expect(p.wilds, v).toBeTruthy();
      expect(guideFor(p).win.some((w) => /^Jokers can stand in/.test(w)), v).toBe(true);
      expect(promises(p), v).toBe(false);
    }
    // The host turned the clean-hand bonus off.
    expect(promises(P('vietnamese', { cleanBonus: 'off' }))).toBe(false);
    expect(promises(P('indian', { cleanBonus: 'off' }))).toBe(false);
  });

  it('Vietnamese rule book drops the joker and flower lines the table does not play', () => {
    expect(lineNames(P('vietnamese'))).toEqual(expect.arrayContaining(['Flower Joker', 'No jokers used', 'No flowers (Không hoa)']));
    const noJokers = lineNames(P('vietnamese', { jokers: 'off' }));
    expect(noJokers).not.toContain('Flower Joker');
    expect(noJokers).not.toContain('No jokers used');
    expect(lineNames(P('vietnamese', { cleanBonus: 'off' }))).not.toContain('No jokers used');
    const noFlowers = lineNames(P('vietnamese', { flowers: 'off' }));
    expect(noFlowers).not.toContain('No flowers (Không hoa)');
    expect(noFlowers).not.toContain('Seat flower (Hoa vị trí)');
    // The engine agrees: no "No flowers" phán when the table plays without flowers.
    expect(names(win({ variation: 'vietnamese', house: { flowers: 'off' }, hand: '123m 456p 789s 234s 55p' }, '5p', true))).not.toContain('No flowers (Không hoa)');
  });
});

describe('payment lines follow the house rules', () => {
  it('Singapore/Malaysian: on-the-spot payments are promised only when the host keeps them', () => {
    expect(guideFor(P('singapore')).pay).toMatch(/Animal pairs and kongs also pay on the spot/);
    const none = guideFor(P('singapore', { bites: 'off', kongMoney: 'off' })).pay;
    expect(none).not.toMatch(/on the spot/);
    expect(P('singapore', { bites: 'off', kongMoney: 'off' }).instantPayments!({ type: 'kong', seat: 0, concealed: true } as never, 4)).toEqual([]);
    expect(guideFor(P('malaysian', { bites: 'off' })).pay).toMatch(/^Each tai doubles.*Kongs also pay on the spot\.$/);
    expect(guideFor(P('malaysian', { kongMoney: 'off' })).pay).toMatch(/Animal pairs also pay on the spot\.$/);
  });

  it('MCR at a practice table (no minimum) does not say you need 8 fan', () => {
    expect(guideFor(P('mcr')).pay).toMatch(/you need 8 to win/);
    const practice = P('mcr', { minFan: '0' });
    expect(guideFor(practice).pay).not.toMatch(/need 8/);
    // The engine lets that chicken-free hand win.
    const sc = win({ variation: 'mcr', house: { minFan: '0' }, hand: '123m 456p 789s 234s 55p' }, '5p', false);
    expect(sc?.qualifies).toBe(true);
  });

  it('the variation card shows MCR and EMA need 8 fan, not "any hand"', () => {
    expect(minToWin(P('mcr'))).toBe(8);
    expect(minToWin(P('ema'))).toBe(8);
    expect(minToWin(P('mcr', { minFan: '0' }))).toBe(0);
    expect(minToWin(P('hongkong'))).toBe(3);
    expect(minToWin(P('classic'))).toBe(0);
  });

  it('an equal-share table does not say the discarder pays the most', () => {
    for (const v of ['uae', 'indian']) {
      const p = P(v, { payout: 'equal' });
      expect(guideFor(p).pay, v).not.toMatch(/discarder pays the most/);
      const pay = p.payments(0, 2, { value: 1, unit: 'faan', items: [], points: 32, limit: false }, 0, 4, 0);
      expect(new Set(pay.map((x) => x.amount)).size, v).toBe(1);
    }
    expect(guideFor(P('uae')).pay).toMatch(/discarder pays the most/);
  });

  it('Korean: riichi and flowers are only described when the table plays them', () => {
    expect(lineNames(P('korean3'))).toContain('Riichi');
    expect(lineNames(P('korean3', { riichi: 'off' }))).not.toContain('Riichi');
    expect(guideFor(P('korean3')).pay).toMatch(/Flowers pay/);
    expect(guideFor(P('korean3', { flowers: 'off' })).pay).not.toMatch(/Flowers/);
  });
});

describe('the rule book marks the lines your last win scored', () => {
  const marked = (v: string, house: Record<string, string>, s: Setup, tile: string, self: boolean, prep?: (g: ReturnType<typeof onTurn>) => void) => {
    const sc = win({ ...s, variation: v, house }, tile, self, prep);
    const marks = guideMarks(names(sc));
    return lineNames(P(v, house)).filter((n) => marks.has(n));
  };

  it('a dragon pung marks "Dragon pung" (the score says "Red Dragon pung")', () => {
    for (const v of ['classic', 'hongkong', 'singapore', 'vietnamese', 'korean3']) expect(marked(v, {}, { variation: v, hand: 'RdRdRd 123m 456p 789p 55p' }, '5p', true), v).toContain('Dragon pung');
  });

  it('Hong Kong: kong replacement, robbing and last-tile wins mark their lines', () => {
    // The names Hong Kong's score uses for these lines (hongkong.ts), against the guide's.
    for (const n of ['Win after Kong', 'Robbing the Kong', 'Last tile']) expect(lineNames(P('hongkong')), n).toContain(n);
    const m = guideMarks(['Win on a kong replacement', 'Robbing the kong', 'Last tile of the wall']);
    expect(m.has('Win after Kong') && m.has('Robbing the Kong') && m.has('Last tile')).toBe(true);
  });

  it('flower sets, seat seasons, animals and dealer streaks mark their lines', () => {
    const m = guideMarks(['All four flowers', 'Seat season', 'Full set of seasons', 'Rooster', 'Dealer streak × 2', 'Yakuhai: Chun', 'Houtei', 'Four concealed pungs']);
    for (const n of ['All four plants', 'Seat flower', 'Cat', 'Dealer', 'Yakuhai', 'Haitei / Houtei', 'Three concealed pungs']) expect(m.has(n), n).toBe(true);
    // Classic with a full set of flowers: the score line and the guide line meet.
    const flowers = [0, 1, 2, 3];
    expect(marked('classic', {}, { variation: 'classic', hand: '123m 456p 789s 234s 55p', flowers }, '5p', true)).toContain('All four plants');
  });
});
