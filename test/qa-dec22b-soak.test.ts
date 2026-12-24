// Round 2 soak and property tests (agent b08). stress.test.ts already plays every
// variation with either the rule set's own house rules OR a fixed table-option combo.
// This file mixes them: random rule-set house rules AND random table options together,
// every match format (sudden death included), three-seat tables, and checks a few
// properties the stress test does not:
//  - illegal actions are refused (out of turn, wrong seat, a tile you don't hold),
//    and a refused action leaves the table untouched;
//  - a hand resumed from its ResumePoint (as a live table's host publishes it) plays to
//    the same position as the uninterrupted match;
//  - the state survives a JSON round trip mid-hand and plays on to the same end;
//  - table options hold: no discard win at a self-draw-only table, no win off a partner;
//  - the same seed and choices give the same match.
// SOAK_N raises the matches per variation for ad-hoc sweeps.

import { describe, expect, it } from 'vitest';
import { AiPlayer, type Difficulty, type Personality } from '../src/ai/players';
import { MahjongGame } from '../src/engine/game';
import { Rng } from '../src/engine/rng';
import type { GameLength } from '../src/engine/rounds';
import { VARIATIONS } from '../src/engine/rules';
import { tableOptionRules } from '../src/engine/rules/tableOptions';
import type { RuleProfile } from '../src/engine/rules/types';
import type { ClaimResponse, GameState } from '../src/engine/state';
import { isJoker, kindOfTileId } from '../src/engine/tiles';
import { applyAction, decisionAction, handSeed, type Action } from '../src/net/actions';
import { profileFor, resumeAt, type ResumePoint } from '../src/net/replay';
import type { TableConfig } from '../src/ui/match';

declare const process: { env: Record<string, string | undefined> };
const N = Number(process.env.SOAK_N ?? 0) || 1;
const ONLY = process.env.SOAK_ONLY;
const MAX_HANDS = 160;

const LENGTHS: GameLength[] = ['oneHand', 'eastRound', 'eastSouth', 'fullNews', 'timed', 'suddenDeath'];
const DIFFS: Difficulty[] = ['beginner', 'casual', 'strategic', 'expert'];
const PERS: Personality[] = ['teacher', 'shark', 'wall', 'gambler', 'zen'];

function tableIds(s: GameState): number[] {
  const ids: number[] = [];
  for (const p of s.players) {
    for (const t of p.hand) ids.push(t.id);
    for (const t of p.discards) ids.push(t.id);
    for (const t of p.flowers) ids.push(t.id);
    for (const m of p.melds) for (const t of m.tiles) ids.push(t.id);
  }
  for (let i = s.drawnFromFront; i < s.wall.length - s.drawnFromBack; i++) ids.push(s.wall[i].id);
  if (s.phase.kind === 'claims' && s.phase.robKong) ids.push(s.phase.tile.id);
  for (const t of s.outOfPlay ?? []) ids.push(t.id);
  return ids.sort((a, b) => a - b);
}

function invariants(g: MahjongGame, startTotal: number): string | null {
  const s = g.state;
  const ids = tableIds(s);
  const expected = s.wallOrder.slice().sort((a, b) => a - b);
  if (ids.join() !== expected.join()) return `tile conservation: ${ids.length} on table vs ${expected.length}`;
  for (const t of s.wall) if (kindOfTileId(t.id) !== t.kind) return `tile ${t.id} has kind ${t.kind}`;
  if (g.liveRemaining < 0) return `live wall negative (${g.liveRemaining})`;
  const total = s.players.reduce((a, pl) => a + pl.score, 0) + s.riichiPot;
  if (Math.abs(total - startTotal) > 1e-6) return `not zero-sum: ${total} vs ${startTotal}`;
  for (const pl of s.players) if (!Number.isFinite(pl.score)) return `score not finite: ${pl.score}`;
  return null;
}

class Chaos {
  rng: Rng;
  constructor(
    readonly seat: number,
    seed: number,
  ) {
    this.rng = new Rng(seed);
  }
  pick<T>(a: T[]): T {
    return a[this.rng.int(a.length)];
  }
  turn(g: MahjongGame): Action {
    const o = g.turnOptions(this.seat);
    const r = this.rng.next();
    if (o.canWin && r < 0.7) return { t: 'w', s: this.seat };
    if (o.nineTerminals && r < 0.5) return { t: 'a', s: this.seat };
    if (o.kita && r < 0.6) return { t: 'n', s: this.seat };
    if (o.kongs.length && r < 0.5) return { t: 'k', s: this.seat, k: this.pick(o.kongs) };
    if (o.jokerSwaps.length && r < 0.5) {
      const x = this.pick(o.jokerSwaps);
      return { t: 'j', s: this.seat, o: x.owner, m: x.meld, id: x.tileId };
    }
    if (o.riichiDiscards.length && r < 0.6) return { t: 'd', s: this.seat, id: this.pick(o.riichiDiscards), r: 1 };
    return { t: 'd', s: this.seat, id: this.pick(o.discards).id };
  }
  claim(g: MahjongGame): ClaimResponse {
    const ph = g.state.phase;
    if (ph.kind !== 'claims') throw new Error('no claim');
    const opts = ph.options[this.seat];
    if (opts.some((o) => o.type === 'win') && this.rng.next() < 0.8) return { type: 'win' };
    if (this.rng.next() < 0.5) return { type: 'pass' };
    return this.pick(opts);
  }
  three(g: MahjongGame): number[] {
    const ids = g.players[this.seat].hand.filter((t) => g.state.goulash || !isJoker(t.kind)).map((t) => t.id);
    for (let i = ids.length - 1; i > 0; i--) {
      const j = this.rng.int(i + 1);
      [ids[i], ids[j]] = [ids[j], ids[i]];
    }
    return ids.slice(0, 3);
  }
}

/** Random rule-set house rules and random table options together. */
function randomChoices(p: RuleProfile, rng: Rng): Record<string, string> {
  const out: Record<string, string> = {};
  for (const r of p.houseRules) if (rng.next() < 0.6) out[r.id] = r.options[rng.int(r.options.length)].value;
  for (const r of tableOptionRules(p.players)) if (rng.next() < 0.4) out[r.id] = 'on';
  return out;
}

interface Seat {
  ai?: AiPlayer;
  chaos?: Chaos;
}

/** The next action for whoever must act (one action at a time). */
function nextAction(g: MahjongGame, seats: Seat[]): Action {
  const ph = g.state.phase;
  const n = g.profile.players;
  switch (ph.kind) {
    case 'charleston': {
      const s = [...Array(n).keys()].find((s) => !(s in ph.picks))!;
      const x = seats[s];
      return { t: 'cp', s, ids: x.ai ? x.ai.charlestonPass(g).map((t) => t.id) : x.chaos!.three(g) };
    }
    case 'charlestonVote': {
      const s = [...Array(n).keys()].find((s) => !(s in ph.votes))!;
      const x = seats[s];
      return { t: 'cv', s, v: (x.ai ? x.ai.charlestonVote(g) : x.chaos!.rng.next() < 0.5) ? 1 : 0 };
    }
    case 'exchangeChoice': {
      const x = seats[ph.seat];
      const c = x.ai ? x.ai.exchangeChoice(g) : { passes: 3 as const, wall: 1 as const };
      return { t: 'gx', s: ph.seat, p: c.passes, w: c.wall };
    }
    case 'wallExchange': {
      const s = [...Array(n).keys()].find((s) => !(s in ph.picks))!;
      const x = seats[s];
      return { t: 'wx', s, ids: x.ai ? x.ai.wallExchangePick(g).map((t) => t.id) : x.chaos!.three(g) };
    }
    case 'ticTacToe': {
      const s = [...Array(n).keys()].find((s) => !(s in ph.picks))!;
      const x = seats[s];
      return { t: 'tt', s, ids: x.ai ? x.ai.ticTacToePick(g).map((t) => t.id) : x.chaos!.three(g) };
    }
    case 'cardPick': {
      const s = [...Array(n).keys()].find((s) => !(s in ph.picks))!;
      const x = seats[s];
      return { t: 'sc', s, c: x.ai ? x.ai.cardPick(g) : x.chaos!.pick(g.state.cardOffers![s]) };
    }
    case 'roundChoice': {
      const x = seats[ph.seat];
      return { t: 'rc', s: ph.seat, c: x.ai ? x.ai.roundChoice(g) : x.chaos!.pick(g.profile.roundChoices!).code };
    }
    case 'turn': {
      const x = seats[ph.seat];
      return x.chaos ? x.chaos.turn(g) : decisionAction(ph.seat, x.ai!.decideTurn(g));
    }
    case 'claims': {
      const s = g.pendingClaimSeats()[0];
      const x = seats[s];
      return { t: 'c', s, r: x.chaos ? x.chaos.claim(g) : x.ai!.decideClaim(g, ph.options[s], ph.tile.kind) };
    }
    default:
      throw new Error(`no action in phase ${ph.kind}`);
  }
}

/** A handful of actions that must be refused in this position. */
function illegalActions(g: MahjongGame, rng: Rng): Action[] {
  const ph = g.state.phase;
  const n = g.profile.players;
  const out: Action[] = [];
  const someoneHolding = (seat: number) => g.players[seat].hand[0]?.id ?? 0;
  if (ph.kind === 'turn') {
    const other = (ph.seat + 1 + rng.int(n - 1)) % n;
    out.push({ t: 'd', s: other, id: someoneHolding(other) });
    out.push({ t: 'w', s: other });
    // A tile the player to move does not hold.
    const notMine = g.players[other].hand[0];
    if (notMine) out.push({ t: 'd', s: ph.seat, id: notMine.id });
    out.push({ t: 'c', s: other, r: { type: 'pass' } });
    const o = g.turnOptions(ph.seat);
    if (!o.canWin) out.push({ t: 'w', s: ph.seat });
    if (!o.nineTerminals) out.push({ t: 'a', s: ph.seat });
    if (!o.kita) out.push({ t: 'n', s: ph.seat });
    const mine = g.players[ph.seat].hand;
    // A kong of a kind not on offer, riichi on a tile that may not declare it.
    const noKong = [0, 9, 18, 27, 31].find((k) => !o.kongs.includes(k) && !mine.some((t) => t.kind === k));
    if (noKong !== undefined) out.push({ t: 'k', s: ph.seat, k: noKong });
    const noRiichi = mine.find((t) => !o.riichiDiscards.includes(t.id));
    if (noRiichi && o.discards.some((t) => t.id === noRiichi.id)) out.push({ t: 'd', s: ph.seat, id: noRiichi.id, r: 1 });
    out.push({ t: 'd', s: ph.seat, id: 9999 });
    out.push({ t: 'cp', s: ph.seat, ids: mine.slice(0, 3).map((t) => t.id) });
  } else if (ph.kind === 'charleston' || ph.kind === 'wallExchange' || ph.kind === 'ticTacToe') {
    const t = ph.kind === 'charleston' ? 'cp' : ph.kind === 'wallExchange' ? 'wx' : 'tt';
    const s = [...Array(n).keys()].find((s) => !(s in ph.picks));
    if (s !== undefined) {
      const hand = g.players[s].hand;
      const other = g.players[(s + 1) % n].hand;
      if (hand[0]) out.push({ t, s, ids: [hand[0].id, hand[0].id, hand[0].id] } as Action);
      if (hand[1]) out.push({ t, s, ids: [hand[0].id, hand[1].id] } as Action);
      if (other[2]) out.push({ t, s, ids: other.slice(0, 3).map((x) => x.id) } as Action);
      out.push({ t: 'd', s, id: hand[0]?.id ?? 0 });
    }
  } else if (ph.kind === 'cardPick') {
    const s = [...Array(n).keys()].find((s) => !(s in ph.picks));
    if (s !== undefined) out.push({ t: 'sc', s, c: 987 });
  } else if (ph.kind === 'roundChoice') {
    out.push({ t: 'rc', s: (ph.seat + 1) % n, c: g.profile.roundChoices![0].code }, { t: 'rc', s: ph.seat, c: -5 });
  } else if (ph.kind === 'exchangeChoice') {
    out.push({ t: 'gx', s: (ph.seat + 1) % n, p: 3, w: 1 }, { t: 'gx', s: ph.seat, p: 2 as 3, w: 2 as 3 });
  } else if (ph.kind === 'claims') {
    for (const s of Object.keys(ph.options).map(Number)) {
      const chow = ph.options[s].find((o) => o.type === 'chow');
      if (chow) out.push({ t: 'c', s, r: { type: 'chow', using: [9998, 9999] } as ClaimResponse });
      if (!ph.options[s].some((o) => o.type === 'kong')) out.push({ t: 'c', s, r: { type: 'kong' } });
    }
    const idle = [...Array(n).keys()].filter((s) => !ph.options[s]);
    for (const s of idle) out.push({ t: 'c', s, r: { type: 'pass' } }, { t: 'c', s, r: { type: 'win' } });
    out.push({ t: 'd', s: ph.discarder, id: someoneHolding(ph.discarder) });
    for (const s of Object.keys(ph.options).map(Number)) if (!ph.options[s].some((o) => o.type === 'win')) out.push({ t: 'c', s, r: { type: 'win' } });
  }
  return out;
}

export interface SoakResult {
  config: TableConfig;
  seed: number;
  hands: Action[][];
  starts: ResumePoint[];
  finals: GameState[];
  over: boolean;
}

/** Play a match with random seats, checking invariants after every action. */
export function soakMatch(variation: string, seed: number, opt: { length?: GameLength; houseRules?: Record<string, string>; illegal?: boolean; json?: boolean } = {}): SoakResult {
  const rng = new Rng(seed * 7 + 3);
  const base = VARIATIONS.find((v) => v.id === variation)!.profile!;
  const length = opt.length ?? LENGTHS[rng.int(LENGTHS.length)];
  const houseRules = opt.houseRules ?? randomChoices(base, rng);
  const config = { variation, length, houseRules } as unknown as TableConfig;
  const profile = profileFor(config);
  const n = profile.players;
  const g = new MahjongGame(profile, ['A', 'B', 'C', 'D'].slice(0, n), seed);
  const startTotal = g.players.reduce((a, p) => a + p.score, 0);
  const hands: Action[][] = [];
  const starts: ResumePoint[] = [];
  const finals: GameState[] = [];
  const where = (h: number) => `${variation} seed ${seed} ${length} ${JSON.stringify(houseRules)} hand ${h}`;
  let over = false;
  for (let h = 0; h < MAX_HANDS && !over; h++) {
    const seats: Seat[] = [...Array(n).keys()].map((s) =>
      rng.next() < 0.3 ? { chaos: new Chaos(s, handSeed(seed + s, h)) } : { ai: new AiPlayer(s, DIFFS[rng.int(4)], PERS[rng.int(5)], handSeed(seed + s * 101, h)) },
    );
    // What a live host publishes at the start of a hand (lockstep.ts handStarted).
    const start: ResumePoint = { round: structuredClone(g.state.round), scores: g.players.map((p) => p.score), pot: g.state.riichiPot };
    if (g.state.goulash) start.goulash = 1;
    if (g.state.extraGame) start.extra = 1;
    starts.push(start);
    g.startHand(handSeed(seed, h));
    const log: Action[] = [];
    const jsonAt = opt.json ? 5 + rng.int(60) : -1;
    for (let steps = 0; g.state.phase.kind !== 'handOver'; steps++) {
      if (steps > 4000) throw new Error(`${where(h)}: stuck in ${g.state.phase.kind}`);
      if (steps === jsonAt) {
        // Serialisation round trip: the table as JSON and back plays on identically.
        const copy = JSON.parse(JSON.stringify(g.state)) as GameState;
        expect(copy, `${where(h)}: JSON round trip`).toEqual(g.state);
        g.state = copy;
      }
      if (opt.illegal && rng.next() < (g.state.phase.kind === 'turn' || g.state.phase.kind === 'claims' ? 0.15 : 0.6)) {
        for (const bad of illegalActions(g, rng)) {
          const before = structuredClone(g.state);
          let accepted = false;
          try {
            applyAction(g, bad);
            accepted = true;
          } catch {
            /* refused, as it should be */
          }
          if (accepted) throw new Error(`${where(h)}: illegal ${JSON.stringify(bad)} accepted in ${before.phase.kind}`);
          expect(g.state, `${where(h)}: refused ${JSON.stringify(bad)} changed the table`).toEqual(before);
        }
      }
      let a: Action;
      try {
        a = nextAction(g, seats);
      } catch (e) {
        throw new Error(`${where(h)}: choosing an action threw: ${(e as Error).stack}`);
      }
      log.push(a);
      try {
        applyAction(g, a);
      } catch (e) {
        throw new Error(`${where(h)}: legal action ${JSON.stringify(a)} threw: ${(e as Error).message}`);
      }
      const bad = invariants(g, startTotal);
      if (bad) throw new Error(`${where(h)} after ${JSON.stringify(a)}: ${bad}`);
    }
    const ph = g.state.phase;
    if (ph.kind !== 'handOver') throw new Error('unreachable');
    const res = ph.result;
    const t = g.table;
    if (res.type === 'win') {
      const from = res.discarder;
      if (t?.selfDrawOnly && from !== null && from !== undefined) throw new Error(`${where(h)}: discard win at a self-draw-only table`);
      if (t?.teams && from !== null && from !== undefined) for (const w of res.winners ?? [res.winner!]) if (w % 2 === from % 2) throw new Error(`${where(h)}: won off a partner`);
    }
    const deltas = new Array(n).fill(0);
    for (const pay of res.payments) {
      if (!(pay.amount >= 0) || !Number.isFinite(pay.amount)) throw new Error(`${where(h)}: bad payment ${JSON.stringify(pay)}`);
      deltas[pay.from] -= pay.amount;
      deltas[pay.to] += pay.amount;
    }
    if (res.type === 'win') deltas[res.winner!] += res.potWon ?? 0;
    if (deltas.join() !== res.deltas.join()) throw new Error(`${where(h)}: deltas ${res.deltas} vs payments ${deltas}`);
    // The log is history: a call's meld stays as it was called (a later added kong or joker swap must not rewrite it).
    for (const e of g.state.log)
      if (e.type === 'call' && (e.claim === 'pung' || e.claim === 'chow') && (e.meld.type !== e.claim || e.meld.tiles.length !== 3)) throw new Error(`${where(h)}: logged ${e.claim} now reads ${e.meld.type} of ${e.meld.tiles.length}`);
    hands.push(log);
    finals.push(structuredClone(g.state));
    over = g.advance();
    if (length === 'oneHand' && !over) throw new Error(`${where(h)}: single hand did not end the match`);
    if (length === 'suddenDeath' && res.type === 'win' && !over) throw new Error(`${where(h)}: sudden death went on after a win`);
  }
  if (!over && length !== 'suddenDeath') throw new Error(`${where(MAX_HANDS)}: match did not end`);
  return { config, seed, hands, starts, finals, over };
}

/** Every hand, played again from only its ResumePoint, ends where the match did. */
function checkResume(m: SoakResult) {
  const p = profileFor(m.config);
  m.hands.forEach((log, h) => {
    const g = new MahjongGame(p, ['A', 'B', 'C', 'D'].slice(0, p.players), m.seed);
    resumeAt(g, m.starts[h]);
    g.startHand(handSeed(m.seed, h));
    for (const a of log) applyAction(g, a);
    expect(g.state, `${m.config.variation} ${JSON.stringify(m.config.houseRules)} seed ${m.seed}: hand ${h} from its resume point`).toEqual(m.finals[h]);
  });
}

const VARS = VARIATIONS.filter((v) => !ONLY || v.id === ONLY);

describe('soak: random house rules and table options together, every format', () => {
  for (const v of VARS) {
    it(`${v.id}`, () => {
      for (let i = 0; i < N; i++) {
        const seed = Number(process.env.SOAK_SEED ?? 9001) + i * 6151;
        // Quick by default (single hands); SOAK_N plays any format.
        const length: GameLength | undefined = N === 1 ? 'oneHand' : undefined;
        const m = soakMatch(v.id, seed, { length, illegal: true, json: true });
        checkResume(m);
      }
    }, 600_000);
  }
});

describe('soak: the same seed and choices replay the same match', () => {
  it('two runs of a match agree hand for hand', () => {
    for (const [id, length] of [['sanma', 'oneHand'], ['hongkong', 'oneHand']] as const) {
      const a = soakMatch(id, 4711, { length });
      const b = soakMatch(id, 4711, { length });
      expect(b.hands).toEqual(a.hands);
      expect(b.finals).toEqual(a.finals);
    }
  }, 120_000);
});

describe('the hand log is history', () => {
  it('a pung later grown into a kong still reads as the pung it was called as', () => {
    // Hong Kong, seed 4: a seat calls a pung and adds the fourth tile later in the hand.
    const m = soakMatch('hongkong', 4, { length: 'oneHand', houseRules: {} });
    const log = m.finals[0].log;
    const added = log.find((e) => e.type === 'call' && e.claim === 'kong' && !e.meld.concealed);
    expect(added?.type).toBe('call');
    if (added?.type !== 'call') return;
    const pung = log.find((e) => e.type === 'call' && e.claim === 'pung' && e.seat === added.seat && e.meld.tiles[0].kind === added.meld.tiles[0].kind);
    expect(pung?.type === 'call' && pung.meld.type).toBe('pung');
    expect(pung?.type === 'call' && pung.meld.tiles.length).toBe(3);
    // The live meld on the table is the kong.
    expect(m.finals[0].players[added.seat].melds.some((x) => x.type === 'kong' && x.tiles[0].kind === added.meld.tiles[0].kind)).toBe(true);
  });
});
