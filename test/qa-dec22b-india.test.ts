// QA Dec 22, round 2 (India Rules, agent b06): docs/variants/india-rules.md and the club rulebook.
import { describe, expect, it } from 'vitest';
import { MahjongGame } from '../src/engine/game';
import { withHouseRules } from '../src/engine/rules';
import { NORTH, indiaProfile } from '../src/engine/rules/india';
import { SMALL_CARDS, cardByName } from '../src/engine/rules/indiaCards';
import { FLOWER_BASE, parseKinds } from '../src/engine/tiles';
import { setHand, southAt, toTurn } from './helpers-india';

/** A North-round Small Cards game (flowers are jokers) with every card dealt, at East's first turn holding `card`. */
function northSmall(card: string, hand: number[], seed = 5) {
  const g = new MahjongGame(withHouseRules(indiaProfile, { indiaRounds: 'N', northCards: 'all' }), ['A', 'B', 'C', 'D'], seed);
  g.startHand(seed);
  g.chooseRound(g.dealer, NORTH.small);
  toTurn(g);
  const seat = g.dealer;
  g.state.cards![seat] = SMALL_CARDS.indexOf(cardByName(card)!);
  setHand(g, seat, hand);
  return { g, seat };
}
const J = FLOWER_BASE; // a flower: a joker in the North round's Small Cards
const pay = (g: MahjongGame, seat: number, hand: number[]) => g.evaluateWin(seat, hand[hand.length - 1], true, false)?.score.points;

describe('Small Cards "own wind" values with a joker (North round, flowers as jokers)', () => {
  it('Three Philosophers: your own wind and a joker make an own-wind pair: limit', () => {
    const own = parseKinds('Gd Rd Wd 123m 456p 789s E E');
    const joker = [...parseKinds('Gd Rd Wd 123m 456p 789s E'), J];
    const other = [...parseKinds('Gd Rd Wd 123m 456p 789s S'), J];
    expect(pay(northSmall('Three Philosophers', own).g, 0, own)).toBe(1000);
    const a = northSmall('Three Philosophers', joker);
    expect(a.g.state.seatWinds[a.seat]).toBe('E');
    expect(pay(a.g, a.seat, joker)).toBe(1000);
    // Another wind with a joker is that wind's pair: half limit.
    expect(pay(northSmall('Three Philosophers', other).g, 0, other)).toBe(500);
  });

  it('Windy Chows: a joker as the extra wind may be your own: limit; a natural extra wind not yours: half', () => {
    const joker = [...parseKinds('123m 456p 789s E S W N'), J];
    const other = parseKinds('123m 456p 789s E S W N S');
    const jokerOther = [...parseKinds('123m 456p 789s S S W N'), J];
    expect(pay(northSmall('Windy Chows', joker).g, 0, joker)).toBe(1000);
    expect(pay(northSmall('Windy Chows', other).g, 0, other)).toBe(500);
    // The joker is the missing East here, so the extra wind is the second South.
    expect(pay(northSmall('Windy Chows', jokerOther).g, 0, jokerOther)).toBe(500);
  });

  it('the South round (no jokers) pays as before', () => {
    for (const [card, hand, value] of [
      ['Three Philosophers', 'GdRdWd 123m 456p 789s EE', 1000],
      ['Three Philosophers', 'GdRdWd 123m 456p 789s NN', 500],
      ['Windy Chows', '123m 456p 789s ESWN E', 1000],
      ['Windy Chows', '123m 456p 789s ESWN W', 500],
    ] as const) {
      const { g, seat } = southAt(card, hand);
      // South round seat winds: the dealer sits East.
      expect(g.state.seatWinds[seat]).toBe('E');
      const kinds = parseKinds(hand);
      expect(g.evaluateWin(seat, kinds[13], true, false)?.score.points, `${card} ${hand}`).toBe(value);
    }
  });
});
