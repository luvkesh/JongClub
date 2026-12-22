// Round 2 QA: Southeast Asian and Korean tables (Vietnamese, Thai,
// Indonesian, Filipino, Malaysian 4p/3p, Singapore, Korean 3p/4p).

import { describe, expect, it } from 'vitest';
import { AiPlayer, type Difficulty, type Personality } from '../src/ai/players';
import { buildProfile, playHandHeadless } from '../src/club/sim';
import { MahjongGame } from '../src/engine/game';
import { Rng } from '../src/engine/rng';
import type { HandResult } from '../src/engine/state';
import { getProfile, withHouseRules } from '../src/engine/rules';
import { FORMATS } from '../src/club/catalogue';
import type { Meld } from '../src/engine/state';
import { isTypedJoker, parseKinds } from '../src/engine/tiles';
import { guideFor } from '../src/ui/scoringGuideData';
import { tileSetLine } from '../src/ui/social';

const DIFFS: Difficulty[] = ['beginner', 'casual', 'strategic', 'expert'];
const PERS: Personality[] = ['teacher', 'shark', 'wall', 'gambler', 'zen'];

function conserved(g: MahjongGame) {
  const s = g.state;
  const ids: number[] = s.wall.slice(s.drawnFromFront, s.wall.length - s.drawnFromBack).map((t) => t.id);
  for (const t of s.outOfPlay ?? []) ids.push(t.id);
  for (const p of g.players) {
    ids.push(...p.hand.map((t) => t.id), ...p.discards.map((t) => t.id), ...p.flowers.map((t) => t.id));
    for (const m of p.melds) ids.push(...m.tiles.map((t) => t.id));
  }
  const dup = ids.length - new Set(ids).size;
  return { n: ids.length, unique: new Set(ids).size, dup, wall: s.wall.length };
}

function runMatches(variation: string, house: Record<string, string>, seeds: number, players: number) {
  const problems: string[] = [];
  const stats = { wins: 0, draws: 0, instant: 0, hands: 0 };
  for (let seed = 1; seed <= seeds; seed++) {
    const rng = new Rng(seed * 13 + variation.length);
    const rp = buildProfile(variation, 'eastRound', house);
    const g = new MahjongGame(rp, ['A', 'B', 'C', 'D'].slice(0, players), seed);
    const ais = Array.from({ length: players }, (_, s) => new AiPlayer(s, DIFFS[(seed + s) % 4], PERS[(seed * 3 + s) % 5], seed * 31 + s));
    const total = () => g.players.reduce((a, p) => a + p.score, 0) + (g.state.riichiPot ?? 0);
    const start = total();
    for (let h = 0; h < 30; h++) {
      g.startHand(Math.floor(rng.next() * 2 ** 31));
      stats.hands++;
      let steps = 0;
      while (g.state.phase.kind !== 'handOver') {
        const before = g.state.phase.kind;
        playHandHeadless(g, ais, 1);
        steps++;
        const c = conserved(g);
        if (c.dup || c.n !== c.wall) { problems.push(`${variation} seed ${seed} hand ${h} step ${steps} (${before}): tiles ${c.n}/${c.wall} dup ${c.dup}`); break; }
        if (steps > 3000) { problems.push(`${variation} seed ${seed}: stuck`); break; }
      }
      if (g.state.phase.kind !== 'handOver') break;
      const r = (g.state.phase as { kind: 'handOver'; result: HandResult }).result;
      if (r.instant?.length) stats.instant++;
      const sum = r.deltas.reduce((a, b) => a + b, 0);
      if (sum !== 0) problems.push(`${variation} seed ${seed} hand ${h}: deltas sum ${sum}`);
      if (total() !== start) problems.push(`${variation} seed ${seed} hand ${h}: total ${total()} != ${start}`);
      if (r.type === 'win') {
        stats.wins++;
        if (r.score!.qualifies === false) problems.push(`${variation} seed ${seed} hand ${h}: non-qualifying win`);
        if (r.score!.value < rp.minValue) problems.push(`${variation} seed ${seed} hand ${h}: below min ${r.score!.value}`);
      } else stats.draws++;
      for (const p of g.players) for (const m of p.melds) {
        if (m.type === 'chow' && !m.concealed && m.tiles.some((t) => isTypedJoker(t.kind))) problems.push(`${variation}: called chow with a joker`);
      }
      if (g.advance()) break;
    }
  }
  return { problems, stats };
}

describe('SEA and Korean simulations', () => {
  const cases: [string, Record<string, string>, number][] = [
    ['vietnamese', {}, 4],
    ['vietnamese', { payout: 'shared', sevenPairs: 'on', minValue: '3' }, 4],
    ['vietnamese', { jokers: 'off', flowers: 'off', payout: 'discarderOnly' }, 4],
    ['thai', {}, 4],
    ['indonesian', {}, 4],
    ['filipino', {}, 4],
    ['singapore', {}, 4],
    ['singapore', { payout: 'shared', sevenPairs: 'on', minValue: '3' }, 4],
    ['malaysian', {}, 4],
    ['malaysian', { cap: '10', payout: 'shooter', bites: 'off' }, 4],
    ['malaysian3', {}, 3],
    ['malaysian3', { characters: 'terminals', cap: '8' }, 3],
    ['korean3', {}, 3],
    ['korean', {}, 4],
    ['korean', { chow: 'left', payout: 'split', flowers: 'seat' }, 4],
  ];
  for (const [v, house, players] of cases) {
    it(`${v} ${JSON.stringify(house)}: tiles conserved, money zero-sum`, () => {
      const { problems, stats } = runMatches(v, house, 3, players);
      expect(problems.slice(0, 10)).toEqual([]);
      expect(stats.wins).toBeGreaterThan(0);
      if (v === 'singapore' || v.startsWith('malaysian')) expect(stats.instant).toBeGreaterThan(0);
    }, 300_000);
  }
});

let nextId = 9000;
const tiles = (spec: string) => parseKinds(spec).map((kind) => ({ id: nextId++, kind }));
const kindOf = (spec: string) => parseKinds(spec)[0];
/** A started hand with one seat's tiles, calls and bonus tiles replaced. */
function rig(v: string, players: number, seat: number, hand: string, opts: { melds?: Meld[]; flowers?: string; house?: Record<string, string> } = {}) {
  const g = new MahjongGame(buildProfile(v, 'eastRound', opts.house ?? {}), ['A', 'B', 'C', 'D'].slice(0, players), 1);
  g.startHand(3);
  const pl = g.players[seat];
  pl.hand = tiles(hand);
  pl.melds = opts.melds ?? [];
  pl.flowers = opts.flowers ? tiles(opts.flowers) : [];
  return g;
}
const called = (type: 'pung' | 'chow', spec: string): Meld => ({ type, tiles: tiles(spec), concealed: false, from: 0 });
const amounts = (g: MahjongGame, winner: number, discarder: number | null, score: Parameters<MahjongGame['profile']['payments']>[2]) =>
  g.profile.payments(winner, discarder, score, 0, g.profile.players, 0).map((p) => [p.from, p.amount]);

describe('lesson examples, played through the engine', () => {
  it('Thai: South, a called chow and Red Dragons, East’s flower: 16 points, the discarder pays 32; self-drawn, 32 from each', () => {
    const g = rig('thai', 4, 1, 'RdRdRd 456p 789p 9s', { melds: [called('chow', '123s')], flowers: 'F1' });
    const ron = g.evaluateWin(1, kindOf('9s'), false, true, false, { discarder: 2 })!.score;
    expect([ron.value, ron.points]).toEqual([1, 16]);
    expect(amounts(g, 1, 2, ron)).toEqual([[2, 32]]);
    const g2 = rig('thai', 4, 1, 'RdRdRd 456p 789p 99s', { melds: [called('chow', '123s')], flowers: 'F1' });
    const tsumo = g2.evaluateWin(1, kindOf('9s'), true, false)!.score;
    expect(tsumo.value).toBe(2);
    expect(amounts(g2, 1, null, tsumo)).toEqual([[0, 32], [2, 32], [3, 32]]);
  });

  it('Indonesian: a called pung, no faan, still wins: 8 from the discarder, 4 from the others', () => {
    const g = rig('indonesian', 4, 1, '234m 456s 678s 9s', { melds: [called('pung', '555p')], flowers: 'F1' });
    const s = g.evaluateWin(1, kindOf('9s'), false, true, false, { discarder: 2 })!.score;
    expect([s.value, s.points]).toEqual([0, 8]);
    expect(amounts(g, 1, 2, s)).toEqual([[0, 4], [2, 8], [3, 4]]);
  });

  it('Filipino: South with flower 2, Escalera, two pungs, self-drawn: five points, 50 from each', () => {
    const g = rig('filipino', 4, 1, '123p 456p 789p 555s 777m 22s', { flowers: 'F2' });
    const s = g.evaluateWin(1, kindOf('2s'), true, false)!.score;
    expect(s.items.map((i) => i.name)).toEqual(['Win', 'Self-drawn (bunot)', 'Own flowers', 'Escalera (1 to 9)']);
    expect(amounts(g, 1, null, s)).toEqual([[0, 50], [2, 50], [3, 50]]);
  });

  it('Korean four-player: concealed, riichi, Red Dragons on a discard: 300 a share, the discarder pays 900', () => {
    const g = rig('korean', 4, 1, 'RdRdRd 234p 678p 345s 9s');
    g.players[1].riichi = true;
    const s = g.evaluateWin(1, kindOf('9s'), false, true, false, { discarder: 2 })!.score;
    expect([s.value, s.points]).toEqual([3, 300]);
    expect(amounts(g, 1, 2, s)).toEqual([[2, 900]]);
  });

  it('Malaysian four and three players: Pong Pong and the cat on a discard: 128, the discarder 256', () => {
    const g = rig('malaysian', 4, 1, '222m 444m 555p 888s 6p', { flowers: 'Cat' });
    const s = g.evaluateWin(1, kindOf('6p'), false, true, false, { discarder: 2 })!.score;
    expect([s.value, s.points]).toEqual([3, 128]);
    expect(amounts(g, 1, 2, s)).toEqual([[0, 128], [2, 256], [3, 128]]);
    const g3 = rig('malaysian3', 3, 1, '222p 444p 555s 888s 6p', { flowers: 'Cat' });
    const s3 = g3.evaluateWin(1, kindOf('6p'), false, true, false, { discarder: 2 })!.score;
    expect(amounts(g3, 1, 2, s3)).toEqual([[0, 128], [2, 256]]);
  });

  it('Vietnamese: a three-phán hand is 80 a share; the discarder pays three shares', () => {
    const g = rig('vietnamese', 4, 1, 'RdRdRd 234m 567p 789s 9p', { flowers: 'F1' });
    const s = g.evaluateWin(1, kindOf('9p'), false, true, false, { discarder: 2 })!.score;
    expect([s.value, s.points]).toEqual([3, 80]);
    expect(amounts(g, 1, 2, s)).toEqual([[2, 240]]);
  });

  it('Vietnamese: seven pairs (house rule) is natural tiles only, a Wind Joker pair makes the hand half flush', () => {
    const jp = rig('vietnamese', 4, 1, '11m 33m 55p 77p 99s EE Rd JD', { house: { sevenPairs: 'on' } });
    expect(jp.evaluateWin(1, kindOf('JD'), true, false)).toBeNull();
    const jw = rig('vietnamese', 4, 1, '123p 456p 789p 111p JW', { flowers: 'F1' });
    const s = jw.evaluateWin(1, kindOf('JW'), true, true)!.score;
    expect(s.items.map((i) => i.name)).toContain('Half flush');
    expect(s.items.map((i) => i.name)).not.toContain('Full flush (Mủn cun)');
  });
});

describe('scoring guide follows the table’s house rules', () => {
  const lines = (v: string, house: Record<string, string>) => guideFor(withHouseRules(getProfile(v)!, house)).sections.flatMap((s) => s.lines.map((l) => l.name));
  it('Vietnamese without jokers or flowers lists no joker or flower lines', () => {
    const none = lines('vietnamese', { jokers: 'off', flowers: 'off' });
    for (const n of ['Flower Joker', 'No jokers used', 'Seat flower (Hoa vị trí)', 'All four plants', 'No flowers (Không hoa)']) expect(none).not.toContain(n);
    const noJokers = lines('vietnamese', { jokers: 'off' });
    expect(noJokers).toContain('Seat flower (Hoa vị trí)');
    expect(noJokers).not.toContain('Flower Joker');
    expect(lines('vietnamese', { cleanBonus: 'off' })).not.toContain('No jokers used');
    expect(lines('vietnamese', {})).toEqual(expect.arrayContaining(['Flower Joker', 'No jokers used', 'Seat flower (Hoa vị trí)', 'No flowers (Không hoa)']));
    const win = guideFor(withHouseRules(getProfile('vietnamese')!, { cleanBonus: 'off' })).win.join(' ');
    expect(win).toMatch(/Jokers can stand in/);
    expect(win).not.toMatch(/bonus/);
  });
  it('Korean without riichi lists no riichi line', () => {
    expect(lines('korean', { riichi: 'off' })).not.toContain('Riichi');
    expect(lines('korean3', { riichi: 'off' })).not.toContain('Riichi');
    expect(lines('korean3', {})).toContain('Riichi');
    // With no flowers in the set, the payment line does not talk about them.
    expect(guideFor(withHouseRules(getProfile('korean')!, { flowers: 'off' })).pay).not.toMatch(/Flowers/);
    expect(guideFor(withHouseRules(getProfile('korean3')!, {})).pay).toMatch(/Flowers pay/);
  });
});

describe('table descriptions', () => {
  it('three-player sets keep their winds and dragons in the tile line', () => {
    expect(tileSetLine(getProfile('korean3')!)).toMatch(/^116 tiles: 108 suit and honour tiles/);
    expect(tileSetLine(getProfile('malaysian3')!)).toMatch(/^112 tiles: 100 suit and honour tiles/);
    expect(tileSetLine(getProfile('korean3')!)).not.toMatch(/no winds or dragons/);
    expect(tileSetLine(getProfile('singapore')!)).toMatch(/^148 tiles: the 136/);
  });
  it('the four-player feature no longer says Korean is three-player only', () => {
    const f = FORMATS.find((x) => x.id === 'fourPlayer')!;
    expect(f.detail).not.toMatch(/Korean/);
  });
});
