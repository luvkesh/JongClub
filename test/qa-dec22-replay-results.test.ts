// QA Dec 22 (replay-results): a recorded match replays to exactly the same positions,
// for every rule family (Charleston, flowers, kongs, riichi, India Rules phases, three seats).

import { describe, expect, it } from 'vitest';
import { AiPlayer } from '../src/ai/players';
import { MahjongGame } from '../src/engine/game';
import { eastRoll, openingRules } from '../src/engine/opening';
import { seatWind } from '../src/engine/rounds';
import type { GameState } from '../src/engine/state';
import { applyAction, decisionAction, handSeed, type Action } from '../src/net/actions';
import { profileFor, replayHand, type ReplayRecord } from '../src/net/replay';
import type { TableConfig } from '../src/ui/match';
import { calledTile } from '../src/ui/replay';

function playRecorded(config: TableConfig, seed: number, maxHands: number) {
  const rp = profileFor(config);
  const names = Array.from({ length: rp.players }, (_, i) => `P${i}`);
  const g = new MahjongGame(rp, names, seed);
  // As the live table does: everyone throws for East, kept with the replay as its start.
  let start: ReplayRecord['start'];
  const er = eastRoll(seed, rp.players, openingRules(rp.id, rp.deadWall).dice);
  if (er.east !== g.state.round.dealerSeat) {
    g.state.round.dealerSeat = er.east;
    g.state.seatWinds = g.state.players.map((_, s) => seatWind(rp.rounds, g.state.round, s, rp.players));
    start = { hand: 0, round: structuredClone(g.state.round), scores: g.players.map((p) => p.score), pot: 0 };
  }
  const hands: Action[][] = [];
  const finals: GameState[] = [];
  for (let h = 0; h < maxHands; h++) {
    const ais = names.map((_, s) => new AiPlayer(s, 'strategic', 'shark', handSeed(seed + s * 101, h)));
    g.startHand(handSeed(seed, h));
    const log: Action[] = [];
    const act = (a: Action) => (log.push(a), applyAction(g, a));
    for (let steps = 0; g.state.phase.kind !== 'handOver'; steps++) {
      if (steps > 4000) throw new Error(`stuck in ${g.state.phase.kind}`);
      const ph = g.state.phase;
      if (ph.kind === 'charleston') ais.map((x) => x.charlestonPass(g).map((t) => t.id)).forEach((ids, s) => act({ t: 'cp', s, ids }));
      else if (ph.kind === 'charlestonVote') {
        for (let s = 0; s < ais.length; s++) if (g.state.phase.kind === 'charlestonVote') act({ t: 'cv', s, v: ais[s].charlestonVote(g) ? 1 : 0 });
      } else if (ph.kind === 'exchangeChoice') {
        const c = ais[ph.seat].exchangeChoice(g);
        act({ t: 'gx', s: ph.seat, p: c.passes, w: c.wall });
      } else if (ph.kind === 'wallExchange') ais.map((x) => x.wallExchangePick(g).map((t) => t.id)).forEach((ids, s) => act({ t: 'wx', s, ids }));
      else if (ph.kind === 'cardPick') ais.forEach((x, s) => act({ t: 'sc', s, c: x.cardPick(g) }));
      else if (ph.kind === 'roundChoice') act({ t: 'rc', s: ph.seat, c: ais[ph.seat].roundChoice(g) });
      else if (ph.kind === 'ticTacToe') ais.map((x) => x.ticTacToePick(g).map((t) => t.id)).forEach((ids, s) => act({ t: 'tt', s, ids }));
      else if (ph.kind === 'turn') act(decisionAction(ph.seat, ais[ph.seat].decideTurn(g)));
      else if (ph.kind === 'claims') {
        for (const s of g.pendingClaimSeats()) {
          const cur = g.state.phase;
          if (cur.kind !== 'claims') break;
          act({ t: 'c', s, r: ais[s].decideClaim(g, cur.options[s], cur.tile.kind) });
        }
      }
    }
    hands.push(log);
    finals.push(structuredClone(g.state));
    if (g.advance()) break;
  }
  const rec: ReplayRecord = { id: 'x', date: '', config, names, me: 0, matchSeed: seed, hands, start, finalScores: g.players.map((p) => p.score), placement: 1, mode: 'ai' };
  return { rec, finals, game: g };
}

const cfg = (variation: string, houseRules: Record<string, unknown> = {}) => ({ variation, length: 'eastRound', houseRules, name: variation }) as unknown as TableConfig;

// Every family, kept small: Charleston (American), flowers and kongs (Hong Kong, Taiwanese), riichi, three seats,
// India Rules' opening phases. (All 34 variations pass too; that run takes over a minute.)
const FAMILIES = ['american', 'hongkong', 'taiwanese', 'riichi', 'sanma', 'mcr', 'india'];

describe('replays reproduce the real game in every rule family', () => {
  const seen = new Set<string>();
  for (const id of FAMILIES) {
    it(`${id}: every hand replays to the same final position, and scrubbing back and forth agrees`, () => {
      const { rec, finals, game } = playRecorded(cfg(id), 9001, id === 'india' ? 2 : 3);
      rec.hands.forEach((_, i) => {
        const { steps } = replayHand(rec, i);
        const end = steps.slice(-1)[0].state;
        expect(end.phase.kind).toBe('handOver');
        expect(end).toEqual(finals[i]);
        expect(steps.length).toBe(rec.hands[i].length + 1);
        // Each step's "before" is the step before it, so scrubbing in either direction shows the same table.
        for (let k = 1; k < steps.length; k++) expect(steps[k].before).toEqual(steps[k - 1].state);
        for (const st of steps)
          for (const e of st.events) {
            if (e.type === 'flower') seen.add('flower');
            if (e.type === 'call' && e.claim === 'kong') seen.add('kong');
            if (e.type === 'charlestonPassed') seen.add('charleston');
            if (e.type === 'discard' && e.riichi) seen.add('riichi');
          }
      });
      // Rebuilding a hand twice gives the same steps (the viewer rebuilds when you switch hands).
      expect(replayHand(rec, rec.hands.length - 1).steps.slice(-1)[0].state).toEqual(finals[rec.hands.length - 1]);
      // The summary's final scores are the scores at the end of the last replayed hand.
      expect(game.players.map((p) => p.score)).toEqual(rec.finalScores);
    });
  }
  it('the sample covered flowers, kongs, the Charleston and riichi', () => {
    expect([...seen].sort()).toEqual(['charleston', 'flower', 'kong', 'riichi']);
  });
});

describe('replay viewer details', () => {
  it('a call names the tile that was claimed, not the lowest tile of the set', () => {
    let checked = 0;
    for (const seed of [1, 2, 3, 4, 5]) {
      const { rec } = playRecorded(cfg('classic'), seed, 2);
      rec.hands.forEach((_, i) => {
        for (const st of replayHand(rec, i).steps)
          for (const e of st.events) {
            if (e.type !== 'call' || e.meld.claimedId === undefined) continue;
            const before = st.before!;
            // (An added kong grows a called pung on your own turn; the pung's claimed tile still stands.)
            if (before.phase.kind !== 'claims') continue;
            expect(calledTile(e.meld).id).toBe(before.phase.tile.id);
            if (e.meld.tiles[0].id !== e.meld.claimedId) checked++;
          }
      });
    }
    // At least one chow whose claimed tile was not its lowest (the case that used to be named wrongly).
    expect(checked).toBeGreaterThan(0);
  });

  it('a saved game that no longer replays cleanly stops at the bad action instead of throwing', () => {
    const { rec, finals } = playRecorded(cfg('classic'), 77, 1);
    const good = rec.hands[0];
    const bad: ReplayRecord = { ...rec, hands: [[...good.slice(0, 10), { t: 'd', s: 0, id: 99999 }, ...good.slice(10)]] };
    const { steps } = replayHand(bad, 0);
    expect(steps.length).toBe(11);
    expect(steps[10].state).toEqual(replayHand(rec, 0).steps[10].state);
    expect(replayHand(rec, 0).steps.slice(-1)[0].state).toEqual(finals[0]);
  });
});
