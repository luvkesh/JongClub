// QA Dec 22 (hk-taiwan-gulf): Hong Kong, Taiwanese, Dubai card, UAE, Singapore, Malaysian.
import { describe, expect, it } from 'vitest';
import { winningDecompositions } from '../src/engine/hand';
import { getProfile, withHouseRules } from '../src/engine/rules';
import { HK_TABLE, HK_UNIT } from '../src/engine/rules/hongkong';
import type { RuleProfile, ScoringContext } from '../src/engine/rules/types';
import { parseKinds, toCounts } from '../src/engine/tiles';
import { usesDubaiCard } from '../src/ui/cheatSheet';
import { guideFor } from '../src/ui/scoringGuideData';

const k = (s: string) => parseKinds(s)[0];
function best(P: RuleProfile, hand: string, win: string, opts: Partial<ScoringContext> = {}) {
  const counts = toCounts(parseKinds(hand));
  const ds = winningDecompositions(counts, 0, P.shapes);
  expect(ds.length).toBeGreaterThan(0);
  return ds
    .map((d) => P.score({ decomposition: d, melds: [], concealedCounts: counts, winKind: k(win), selfDrawn: false, seatWind: 'S', prevailingWind: 'E', isDealer: false, lastTileOfWall: false, afterKong: false, dealerRepeat: 0, house: P.houseChoices, ...opts }))
    .sort((a, b) => b.points - a.points)[0];
}

describe('Dubai Taiwanese ruleset with the Dubai club card', () => {
  it('shows the Card button for the UAE Dubai Taiwanese ruleset too, not only plain Taiwanese', () => {
    const uaeTw = withHouseRules(getProfile('uae-taiwanese')!, { scoring: 'dubai' });
    expect(usesDubaiCard(uaeTw)).toBe(true);
    expect(usesDubaiCard(withHouseRules(getProfile('taiwanese')!, { scoring: 'dubai' }))).toBe(true);
    expect(usesDubaiCard(withHouseRules(getProfile('uae-taiwanese')!, {}))).toBe(false);
    expect(usesDubaiCard(withHouseRules(getProfile('taiwanese')!, { scoring: 'tai' }))).toBe(false);
    // The scoring guide already treats it as a card table, so the two agree.
    expect(guideFor(uaeTw).card).toBe('dubai');
  });
});

describe('Hong Kong scoring guide', () => {
  it('describes the half-spicy table, not plain doubling', () => {
    const hk = getProfile('hongkong')!;
    expect(guideFor(hk).pay).toMatch(/half steps/);
    // Engine: doubling up to four faan, then half steps (5 faan = 192, not 256).
    expect(HK_UNIT * HK_TABLE[5]).toBe(192);
    expect(best(hk, 'Rd Rd Rd 123s 456s 789s EE', 'E').value).toBeGreaterThan(0);
    // Classic-family tables keep the doubling text.
    expect(guideFor(getProfile('uae')!).pay).toMatch(/Each faan doubles/);
  });
});

describe('area spot checks', () => {
  it('Taiwanese dealer tai: 1 plus 2 per kept deal, and the dealer pays them to a non-dealer winner', () => {
    const tw = getProfile('taiwanese')!;
    const s = best(tw, '123m 456m 789m 234p 567p 99s', '5p', { isDealer: true, dealerRepeat: 2 });
    expect(s.items.find((i) => i.name.startsWith('Dealer streak'))!.value).toBe(4);
    const ns = best(tw, '123m 456m 789m 234p 567p 99s', '5p', { selfDrawn: true });
    const pay = tw.payments(0, null, ns, 1, 4, 2);
    expect(pay.find((p) => p.from === 1)!.amount - pay.find((p) => p.from === 2)!.amount).toBe(500);
  });

  it('Malaysian cap house rule raises limit hands to the cap', () => {
    const my = withHouseRules(getProfile('malaysian')!, { cap: '10' });
    const s = best(my, 'Rd Rd Rd Gd Gd Gd Wd Wd Wd 123m 99m', '9m');
    expect(s.value).toBe(10);
    expect(s.limit).toBe(true);
  });
});
