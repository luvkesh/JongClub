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

describe('Hand result: payments at the end of the hand are named (flowers, West penalty and counts)', () => {
  it('the West penalty and the losers’ counts each get a line, in the player’s language', async () => {
    const { rig } = await import('./helpers/qaRig');
    const { endLines } = await import('../src/ui/handScoreView');
    const { useLang } = await import('../src/i18n');
    const g = new MahjongGame(withHouseRules(indiaProfile, { indiaRounds: 'W' }), ['A', 'B', 'C', 'D'], 21);
    g.startHand(21);
    rig(
      g,
      [
        // A dirty hand (two suits and a pair of winds): not calling, so it pays the penalty.
        { hand: '1m 2m 4p 5p 7s 8s 9s 1p 3p 5m 6m E E 5s' },
        { hand: 'RdRdRd 5s', melds: [{ spec: '2s 2s 2s', type: 'pung', from: 0 }, { spec: 'S S S', type: 'pung', from: 2 }, { spec: 'W W W', type: 'pung', from: 3 }] },
      ],
      { turn: 0 },
    );
    g.discard(0, g.players[0].hand.find((t) => t.kind === parseKinds('5s')[0])!.id);
    for (const s of g.pendingClaimSeats()) g.respond(s, { type: s === 1 ? 'win' : 'pass' });
    const end = g.state.phase;
    if (end.kind !== 'handOver' || end.result.type !== 'win') throw new Error('no win');
    const lines = endLines(end.result);
    const pen = lines.find((l) => l.why === 'Penalty: pays for the table');
    expect(pen?.seat).toBe(1);
    expect(pen?.pays.map((p) => p.from)).toEqual([0]);
    expect(pen?.pays[0].amount).toBe(end.result.score!.points * 4);
    useLang('hi');
    try {
      expect(endLines(end.result).find((l) => l.seat === 1)?.why).toBe('जुर्माना: पूरी टेबल की ओर से देता है');
      expect(endLines({ payments: [{ from: 0, to: 2, amount: 64, reason: 'Count: Clean suit' }] })[0].why).toBe('गिनती: साफ़ एक सूट');
    } finally {
      useLang('en');
    }
  });

  it('one line per collector and reason: everyone pays a flower pair, East the same as the others', () => {
    // Seat 2's own flower and season, paid by the three others (East pays the same, not double).
    const pays = [0, 1, 3].map((from) => ({ from, to: 2, amount: 500, reason: 'Own flower and season' }));
    return import('../src/ui/handScoreView').then(({ endLines }) => {
      const lines = endLines({ payments: [{ from: 1, to: 0, amount: 1000 }, ...pays] });
      expect(lines).toHaveLength(1);
      expect(lines[0]).toMatchObject({ seat: 2, why: 'Own flower and season' });
      expect(lines[0].pays.map((p) => p.amount)).toEqual([500, 500, 500]);
    });
  });

  it('the West clean-hand kinds read in every language', async () => {
    const { dictionary } = await import('../src/i18n');
    for (const lang of ['zh-Hans', 'zh-Hant', 'ja', 'ar', 'hi'] as const)
      for (const name of ['Clean suit', 'Terminal hand', 'Major hand', 'Paid at the end of the hand', 'Count: {hand}', 'Penalty: pays for the table']) expect(dictionary(lang).has(name), `${lang} ${name}`).toBe(true);
  });
});

describe('Small Card win notes read in the player’s language', () => {
  it('"Limit: <the card’s hand>" translates both parts', async () => {
    const { scoreNote, useLang, tr } = await import('../src/i18n');
    const card = cardByName('Three Philosophers')!;
    useLang('hi');
    try {
      const note = scoreNote(`Limit: ${card.how}`);
      expect(note).toBe(`${tr('Limit')}: ${tr(card.how)}`);
      expect(note).not.toContain('Limit');
      expect(tr(card.how)).not.toBe(card.how);
      // India West's count line keeps its numbers.
      expect(scoreNote('44 points doubled 10 times')).toBe('44 अंक, 10 बार दोगुने');
      // Any other note is translated whole, as before.
      expect(scoreNote('Nothing exposed; the winning tile may be a discard')).toBe(tr('Nothing exposed; the winning tile may be a discard'));
    } finally {
      useLang('en');
    }
  });
});

describe('Small Cards with jokers: a card’s own condition still holds (North round)', () => {
  it('All Pair Hand needs a wind or dragon: a joker pairing a suit tile is not one', () => {
    const noHonour = [...parseKinds('22p 44p 66p 88p 99p 11p 3p'), J];
    expect(pay(northSmall('All Pair Hand', noHonour).g, 0, noHonour)).toBeUndefined();
    // A joker beside a natural honour, or pairing nothing but an honour, is fine.
    const withHonour = [...parseKinds('22p 44p 66p 88p 99p 11p E'), J];
    expect(pay(northSmall('All Pair Hand', withHonour).g, 0, withHonour)).toBe(500);
  });

  it('Ordinary Suit Hand needs a wind or dragon too', () => {
    const noHonour = [...parseKinds('222p 555p 777p 999p 3p'), J];
    expect(pay(northSmall('Ordinary Suit Hand', noHonour).g, 0, noHonour)).toBeUndefined();
    const jokerHonourPung = [...parseKinds('222p 555p 777p EE 33p'), J];
    expect(pay(northSmall('Ordinary Suit Hand', jokerHonourPung).g, 0, jokerHonourPung)).toBe(1000);
  });

  it('All Pair Ruby Jade Hand needs a red bamboo pair and a green bamboo pair', () => {
    const greenOnly = [...parseKinds('RdRd GdGd 22s 33s 44s 66s 8s'), J];
    expect(pay(northSmall('All Pair Ruby Jade Hand', greenOnly).g, 0, greenOnly)).toBeUndefined();
    const both = [...parseKinds('RdRd GdGd 22s 33s 44s 66s 5s'), J];
    expect(pay(northSmall('All Pair Ruby Jade Hand', both).g, 0, both)).toBe(1000);
  });
});

describe('North round guides say how the chosen game differs', () => {
  const north = (code: number) => {
    const g = new MahjongGame(withHouseRules(indiaProfile, { indiaRounds: 'N' }), ['A', 'B', 'C', 'D'], 3);
    g.startHand(3);
    g.chooseRound(g.dealer, code);
    return g.profile.guide!;
  };
  it('Small Cards with jokers: flowers are jokers and not paid (the South guide said they are paid)', async () => {
    const guide = north(NORTH.small);
    expect(guide.win.join(' ')).toContain('Flowers and seasons are jokers this game');
    expect(guide.pay).not.toMatch(/Flowers and seasons are paid/);
    const { dictionary } = await import('../src/i18n');
    for (const line of [...guide.win, guide.pay!]) expect(dictionary('hi').has(line), line).toBe(true);
  });
  it('Goulash with jokers: the joker number is explained', async () => {
    const guide = north(13);
    expect(guide.win.join(' ')).toContain('Jokers this game');
    const { dictionary } = await import('../src/i18n');
    for (const line of guide.win) expect(dictionary('ja').has(line), line).toBe(true);
  });
});

describe('India Rules guides read in every language', () => {
  it('the South, West and Big Card guides have no English left (lines, names and values)', async () => {
    const { useLang, hasTr, tr } = await import('../src/i18n');
    const { guideText } = await import('../src/ui/scoringGuideData');
    const { NORTH_CHOICES } = await import('../src/engine/rules/india');
    const guides = ['S', 'W'].map((r) => {
      const g = new MahjongGame(withHouseRules(indiaProfile, { indiaRounds: r }), ['A', 'B', 'C', 'D'], 3);
      g.startHand(3);
      return g.profile.guide!;
    });
    for (const c of NORTH_CHOICES.filter((x) => x.code > 100)) {
      const g = new MahjongGame(withHouseRules(indiaProfile, { indiaRounds: 'N' }), ['A', 'B', 'C', 'D'], 3);
      g.startHand(3);
      g.chooseRound(g.dealer, c.code);
      guides.push(g.profile.guide!);
    }
    for (const lang of ['hi', 'ar'] as const) {
      useLang(lang);
      try {
        for (const gd of guides) {
          for (const t of [...gd.win, gd.pay ?? '', ...gd.sections.flatMap((x) => [...x.lines.map((l) => l[2])])].filter(Boolean)) expect(guideText(t), `${lang}: ${t}`).not.toBe(t);
          for (const x of gd.sections) {
            expect(hasTr(x.title), x.title).toBe(true);
            for (const [name, value] of x.lines) {
              expect(hasTr(name.replace(/^\d+\. /, '')), name).toBe(true);
              if (typeof value === 'string' && /[a-z]/i.test(value)) expect(hasTr(value), value).toBe(true);
            }
          }
        }
        // A card whose name holds dots of its own.
        const toe = guideText('Everyone plays East’s Big Card: T.O.E. 2. A terminal kong, an odd kong (3, 5 or 7) and an even kong in three different suits, GRW, and a clean minor pair.');
        expect(toe).toContain(tr('T.O.E. 2'));
      } finally {
        useLang('en');
      }
    }
  });
});

describe('The extra game after a drawn last game is announced (book p. 16)', () => {
  it('willPlayExtraGame: only for a drawn last game with money in the bank, and only once', () => {
    const g = new MahjongGame(withHouseRules(indiaProfile, { indiaRounds: 'S' }), ['A', 'B', 'C', 'D'], 3);
    g.state.round = { ...g.state.round, dealerHand: 3, dealerSeat: 3, handsPlayed: 3 };
    const end = (pot: number, type: 'draw' | 'win' = 'draw') => {
      g.state.riichiPot = pot;
      g.state.phase = { kind: 'handOver', result: type === 'draw' ? { type: 'draw', payments: [], deltas: [0, 0, 0, 0] } : ({ type: 'win', winner: 1, discarder: null, payments: [], deltas: [0, 0, 0, 0] } as never) };
    };
    end(0);
    expect(g.willEnd()).toBe(true);
    expect(g.willPlayExtraGame()).toBe(false);
    end(100, 'win');
    expect(g.willPlayExtraGame()).toBe(false);
    end(100);
    expect(g.willEnd()).toBe(false);
    expect(g.willPlayExtraGame()).toBe(true);
    g.advance();
    // The extra game drawn too: the match ends, no second extra game.
    end(100);
    expect(g.willPlayExtraGame()).toBe(false);
    expect(g.willEnd()).toBe(true);
  });
});
