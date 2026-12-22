// QA Dec 22 round 2 (american): JongClub's own American card, line by line, and the play around it.
import { describe, expect, it } from 'vitest';
import { CARD, CARD_KEY, FLOWER, INSTANCES, americanProfile, evaluateCard, missingByHand, missingFor, progress, type CardInstance } from '../src/engine/rules/american';
import { MahjongGame } from '../src/engine/game';
import type { Meld } from '../src/engine/state';
import { FLOWER_BASE, JOKER_KIND, isJoker, parseKinds, type Tile } from '../src/engine/tiles';
import { callLeavesNoWin } from '../src/ai/strategy';
import { COLUMNS, dictionary } from '../src/i18n';

let nid = 20000;
const T = (kind: number): Tile => ({ id: nid++, kind });
const tiles = (s: string): Tile[] => parseKinds(s).map(T);

/** Tiles for each group of a reading: naturals (flowers spread over the eight kinds), jokers where the set runs out. */
function groupsTiles(inst: CardInstance): Tile[][] {
  const used = new Map<number, number>();
  return inst.groups.map((g) => {
    const out: Tile[] = [];
    for (let i = 0; i < g.size; i++) {
      const n = used.get(g.kind) ?? 0;
      if (n >= (g.kind === FLOWER ? 8 : 4)) out.push(T(JOKER_KIND));
      else {
        used.set(g.kind, n + 1);
        out.push(T(g.kind === FLOWER ? FLOWER_BASE + n : g.kind));
      }
    }
    return out;
  });
}
/** One reading of each card hand (its first instance). */
const firstOf = CARD.map((h) => INSTANCES.find((i) => i.hand === h)!);

describe('every line of the card', () => {
  it('a hand built for every reading is accepted at its value or more', () => {
    for (const inst of INSTANCES) {
      const h = groupsTiles(inst).flat();
      expect(missingFor(inst, h, []), inst.label).toBe(0);
      expect(evaluateCard(h, [], false)!.points, inst.label).toBeGreaterThanOrEqual(inst.hand.value);
    }
  });

  it('a joker in a pair or single is refused (near miss)', () => {
    for (const inst of firstOf) {
      const gs = groupsTiles(inst);
      const gi = inst.groups.findIndex((g) => g.size < 3);
      if (gi < 0) continue;
      gs[gi][0] = T(JOKER_KIND);
      expect(missingFor(inst, gs.flat(), []), inst.label).toBeGreaterThan(0);
      expect(evaluateCard(gs.flat(), [], false), inst.label).toBeNull();
    }
  });

  it('a joker in a set is accepted, and loses the jokerless double', () => {
    for (const inst of firstOf) {
      const gs = groupsTiles(inst);
      const gi = inst.groups.findIndex((g) => g.size >= 3);
      if (gi < 0) continue;
      const clean = evaluateCard(gs.flat(), [], false)!;
      gs[gi][0] = T(JOKER_KIND);
      const s = evaluateCard(gs.flat(), [], false);
      expect(s, inst.label).not.toBeNull();
      expect(s!.points).toBe(inst.hand.value);
      // Quints can't be made without jokers, so only a truly natural hand doubles.
      expect(clean.points).toBe(groupsTiles(inst).flat().some((t) => isJoker(t.kind)) ? inst.hand.value : inst.hand.value * 2);
    }
  });

  it('one wrong tile is refused (near miss)', () => {
    // A tile no line of the hand uses: swap the last tile of the first group for a far-off kind.
    for (const inst of firstOf) {
      const gs = groupsTiles(inst);
      const kinds = new Set(inst.groups.map((g) => g.kind));
      const stranger = [0, 8, 13, 22, 27, 30, 31].find((k) => !kinds.has(k))!;
      gs[0][gs[0].length - 1] = T(stranger);
      expect(missingFor(inst, gs.flat(), []), inst.label).toBeGreaterThan(0);
      expect(evaluateCard(gs.flat(), [], false), inst.label).toBeNull();
    }
  });

  it('exposed sets count toward open lines; concealed lines refuse any exposure', () => {
    for (const inst of firstOf) {
      const gs = groupsTiles(inst);
      const gi = inst.groups.findIndex((g) => g.size === 3 || g.size === 4);
      if (gi < 0) continue;
      const meld: Meld = { type: gs[gi].length === 4 ? 'kong' : 'pung', tiles: [...gs[gi].slice(0, -1), T(JOKER_KIND)], concealed: false };
      if (meld.tiles.every((t) => isJoker(t.kind))) continue;
      const rest = gs.filter((_, i) => i !== gi).flat();
      expect(missingFor(inst, rest, [meld]), inst.label).toBe(inst.hand.concealed ? Infinity : 0);
    }
  });
});

describe('the card sheet', () => {
  it('shows each hand at its closest reading, however many readings there are', () => {
    // FF 2222a 44b 66b 8888a in Craks/Bams is closer than any other reading of that line.
    const hand = tiles('F1 F2 2222m 44s 66s 888m 5p');
    const near = missingByHand(hand, []);
    for (const h of CARD) {
      const all = progress(hand, [], INSTANCES.length).filter((p) => p.instance.hand === h);
      if (!all.length) expect(near.has(h.id)).toBe(false);
      else expect(near.get(h.id)).toBe(Math.min(...all.map((p) => p.missing)));
    }
    const line = CARD.find((h) => h.pattern === 'FF 2222a 44b 66b 8888a')!;
    expect(near.get(line.id)).toBe(1);
    // The old sheet built a Map from the ranked readings, so the farthest reading won.
    const old = new Map(progress(hand, [], 40).map((p) => [p.instance.hand.id, p.missing] as const));
    expect(old.get(line.id)).not.toBe(1);
  });

  it('the key and section names are translated in every language', () => {
    const sections = [...new Set(CARD.map((h) => h.section))].filter((s) => /[A-Za-z]/.test(s));
    for (const l of COLUMNS) {
      const d = dictionary(l);
      for (const k of [...CARD_KEY, ...sections]) expect(d.has(k), `${l}: ${k}`).toBe(true);
    }
  });
});

describe('calls that fit no line', () => {
  const game = () => {
    const g = new MahjongGame(americanProfile, ['A', 'B', 'C', 'D'], 3);
    g.startHand(0);
    return g;
  };
  it('warns before a pung that leaves no card hand with the sets already shown', () => {
    const g = game();
    const pl = g.players[0];
    pl.hand = tiles('NN EE WW SS 5m 5m 1p 2p');
    pl.melds = [{ type: 'pung', tiles: tiles('NNN'), concealed: false, from: 1 }];
    expect(callLeavesNoWin(g, 0, { type: 'pung' }, parseKinds('5m')[0])).toBe(true);
    // East fits FF NNN EEE WWW SSS beside the North pung.
    expect(callLeavesNoWin(g, 0, { type: 'pung' }, parseKinds('E')[0])).toBe(false);
  });
  it('warns before a pung of flowers (no line has three flowers), not before a kong', () => {
    const g = game();
    const pl = g.players[0];
    pl.hand = tiles('F1 F2 F5 NN EE WW SS 5m 5m 1p 2p');
    pl.melds = [];
    expect(callLeavesNoWin(g, 0, { type: 'pung' }, FLOWER_BASE + 3)).toBe(true);
    expect(callLeavesNoWin(g, 0, { type: 'kong' }, FLOWER_BASE + 3)).toBe(false);
  });
});

describe('Charleston', () => {
  const pass = (g: MahjongGame) => {
    for (let s = 0; s < 4; s++) g.charlestonPass(s, g.players[s].hand.filter((t) => !isJoker(t.kind)).slice(0, 3).map((t) => t.id));
  };
  it('goes right, across, left; a second one left, across, right only when all agree', () => {
    const g = new MahjongGame(americanProfile, ['A', 'B', 'C', 'D'], 11);
    const offsets: number[] = [];
    g.on((e) => {
      if (e.type === 'charlestonPassed') offsets.push(e.offset);
    });
    g.startHand(0);
    pass(g), pass(g), pass(g);
    expect(g.state.phase.kind).toBe('charlestonVote');
    for (let s = 0; s < 4; s++) g.charlestonVote(s, true);
    pass(g), pass(g), pass(g);
    expect(offsets).toEqual([1, 2, 3, 3, 2, 1]);
    expect(g.state.phase.kind).toBe('turn');
    expect(g.players.map((p) => p.hand.length).sort()).toEqual([13, 13, 13, 14]);
  });
  it('any one player stops the second Charleston, and jokers never pass outside a goulash', () => {
    const g = new MahjongGame(americanProfile, ['A', 'B', 'C', 'D'], 12);
    g.startHand(0);
    const pl = g.players[0];
    pl.hand[0] = T(JOKER_KIND);
    expect(() => g.charlestonPass(0, pl.hand.slice(0, 3).map((t) => t.id))).toThrow();
    pass(g), pass(g), pass(g);
    for (let s = 0; s < 4; s++) g.charlestonVote(s, s !== 2);
    expect(g.state.phase.kind).toBe('turn');
  });
});


describe('card hand names in other languages', () => {
  it('the score line and JongBot target name translate the section, keeping the pattern', async () => {
    const { useLang, scoreLine } = await import('../src/i18n');
    const { describeTarget } = await import('../src/ai/american');
    const s = evaluateCard(tiles('NNNN EEE WWW SSSS'), [], false)!;
    useLang('ja');
    try {
      expect(scoreLine(s.items[0].name)).toBe('風牌と三元牌: NNNN EEE WWW SSSS');
      const p = progress(tiles('NNNN EEE WWW SSS'), [], 1)[0];
      expect(describeTarget(p).startsWith('風牌と三元牌 · ')).toBe(true);
      // Untouched: a line whose prefix isn't a card section.
      expect(scoreLine('Passport: Rd')).toContain(':');
    } finally {
      useLang('en');
    }
  });
});

describe('play on the card', () => {
  /** A game past the Charleston, East (seat 0) to discard. */
  const atPlay = (seed = 21) => {
    const g = new MahjongGame(americanProfile, ['A', 'B', 'C', 'D'], seed);
    g.startHand(0);
    for (let st = 0; st < 3; st++) for (let s = 0; s < 4; s++) g.charlestonPass(s, g.players[s].hand.filter((t) => !isJoker(t.kind)).slice(0, 3).map((t) => t.id));
    for (let s = 0; s < 4; s++) g.charlestonVote(s, false);
    expect(g.state.phase.kind).toBe('turn');
    return g;
  };

  it('a discard win: the discarder pays double, the others single', () => {
    const g = atPlay();
    // South waits on the last North of NNNN EEE WWW SSSS (jokerless: 50).
    g.players[1].hand = tiles('NNN EEE WWW SSSS');
    const d = g.players[0].hand;
    d[0] = T(parseKinds('N')[0]);
    const before = g.players.map((p) => p.score);
    g.discard(0, d[0].id);
    expect(g.state.phase.kind).toBe('claims');
    for (const s of g.pendingClaimSeats()) g.respond(s, s === 1 ? { type: 'win' } : { type: 'pass' });
    expect(g.state.phase.kind).toBe('handOver');
    const delta = g.players.map((p, i) => p.score - before[i]);
    expect(delta).toEqual([-100, 200, -50, -50]);
  });

  it('a joker swap puts the natural in the exposure and the joker in the hand', () => {
    const g = atPlay();
    const meldTiles = [T(parseKinds('5p')[0]), T(parseKinds('5p')[0]), T(JOKER_KIND)];
    g.players[2].melds = [{ type: 'pung', tiles: meldTiles, concealed: false, from: 1 }];
    const mine = T(parseKinds('5p')[0]);
    const pl = g.players[0];
    pl.hand[1] = mine;
    const swaps = g.turnOptions(0).jokerSwaps;
    expect(swaps).toEqual([{ owner: 2, meld: 0, tileId: mine.id }]);
    // A tile that doesn't match the exposure can't buy its joker.
    expect(() => g.exchangeJoker(0, { owner: 2, meld: 0, tileId: pl.hand[2].id })).toThrow();
    g.exchangeJoker(0, swaps[0]);
    expect(g.players[2].melds[0].tiles.every((t) => !isJoker(t.kind))).toBe(true);
    expect(pl.hand.filter((t) => isJoker(t.kind)).length).toBeGreaterThan(0);
    // Not on someone else's turn.
    expect(g.turnOptions(1).jokerSwaps).toEqual([]);
  });

  it('a discarded joker is dead: no call, no win on it', () => {
    const g = atPlay();
    g.players[1].hand = tiles('NNN EEE WWW SSS N');
    const d = g.players[0].hand;
    d[0] = T(JOKER_KIND);
    g.discard(0, d[0].id);
    expect(g.state.phase.kind).not.toBe('claims');
  });

  it('a concealed line can still take a discard for Mah Jongg', () => {
    const g = atPlay();
    // NN EE WW SS RR GG 00, one Soap short.
    g.players[1].hand = tiles('NN EE WW SS Rd Rd Gd Gd Wd');
    const d = g.players[0].hand;
    d[0] = T(parseKinds('Wd')[0]);
    g.discard(0, d[0].id);
    expect(g.state.phase.kind).toBe('claims');
    if (g.state.phase.kind === 'claims') expect(g.state.phase.options[1]?.map((o) => o.type)).toEqual(['win']);
  });
});

describe('wall game', () => {
  const toWallGame = (P = americanProfile) => {
    const g = new MahjongGame(P, ['A', 'B', 'C', 'D'], 31);
    g.startHand(0);
    for (let st = 0; st < 3; st++) for (let s = 0; s < 4; s++) g.charlestonPass(s, g.players[s].hand.filter((t) => !isJoker(t.kind)).slice(0, 3).map((t) => t.id));
    for (let s = 0; s < 4; s++) g.charlestonVote(s, false);
    g.state.drawnFromFront = g.state.wall.length - g.state.drawnFromBack;
    const before = g.players.map((p) => p.score);
    const d = g.players[0].hand.find((t) => !isJoker(t.kind))!;
    g.discard(0, d.id);
    for (const s of g.pendingClaimSeats()) g.respond(s, { type: 'pass' });
    return { g, before };
  };
  it('pays nothing, and the deal passes', () => {
    const { g, before } = toWallGame();
    expect(g.state.phase.kind).toBe('handOver');
    expect(g.players.map((p) => p.score)).toEqual(before);
    const dealer = g.dealer;
    g.advance();
    g.startHand(1);
    expect(g.dealer).not.toBe(dealer);
    expect(g.state.goulash).toBeUndefined();
  });
  it('with the Goulash house rule East stays and jokers may be passed', async () => {
    const { withHouseRules } = await import('../src/engine/rules');
    const { g } = toWallGame(withHouseRules(americanProfile, { goulash: 'on' }));
    const dealer = g.dealer;
    g.advance();
    g.startHand(1);
    expect(g.dealer).toBe(dealer);
    expect(g.state.goulash).toBe(true);
    const pl = g.players[0];
    pl.hand[0] = T(JOKER_KIND);
    expect(() => g.charlestonPass(0, pl.hand.slice(0, 3).map((t) => t.id))).not.toThrow();
  });
});
