import { describe, expect, it } from 'vitest';
import { keyMoments } from '../src/ai/keyMoments';
import { handNow } from '../src/ai/handScore';
import { onClaim } from './audit-helpers';
import { AiPlayer } from '../src/ai/players';
import { aimingReads, planPassports } from '../src/ai/passportAdvice';
import { MahjongGame } from '../src/engine/game';
import { applyAction, decisionAction, handSeed } from '../src/net/actions';
import { profileFor } from '../src/net/replay';
import type { TableConfig } from '../src/ui/match';
import { replayHand } from '../src/net/replay';
import { recordMatch } from './helpers/recordMatch';

describe('QA Dec 22: JongBot key moments', () => {
  it('a robbed kong points the deal-in card at the kong, not the discard before it', () => {
    // Korean, seed 2: in hand 1 you add a kong of the 7 Dot and Rex robs it.
    const rec = recordMatch('korean', 2, 'eastRound', 'beginner');
    const actions = rec.hands[1];
    const kong = actions.findIndex((a, i) => a.t === 'k' && a.s === 0 && actions[i + 1]?.t === 'c' && (actions[i + 1] as { r: { type: string } }).r.type === 'win');
    expect(kong).toBeGreaterThan(0);
    const deal = keyMoments(rec)?.find((m) => m.kind === 'dealIn');
    expect(deal).toBeTruthy();
    expect(deal!.hand).toBe(1);
    expect(deal!.step).toBe(kong + 1);
    expect(deal!.tile).toBe(15);
    expect(replayHand(rec, 1).steps[deal!.step].action).toEqual(actions[kong]);
  });
});

describe('QA Dec 22: passport reads on the practice table', () => {
  it('a player on their turn (a tile more) is as far from ready as their best discard leaves them', () => {
    const config = { variation: 'india', length: 'fullNews', houseRules: { indiaRounds: 'E', passport: 'required' } } as unknown as TableConfig;
    const g = new MahjongGame(profileFor(config), ['A', 'B', 'C', 'D'], 1);
    const ais = [0, 1, 2, 3].map((s) => new AiPlayer(s, 'expert', 'shark', 7 + s));
    g.startHand(handSeed(1, 0));
    let checked = 0;
    for (let step = 0; step < 2000 && g.state.phase.kind !== 'handOver'; step++) {
      const ph = g.state.phase;
      if (ph.kind === 'turn') {
        const o = ph.seat;
        if (o !== 0 && !g.turnOptions(o).canWin) {
          let best = 99;
          for (const k of new Set(g.players[o].hand.map((t) => t.kind))) {
            const p = planPassports(g, o, k, 1)[0];
            if (p) best = Math.min(best, p.missing - 1);
          }
          const line = aimingReads(g, 0).get(o)?.line ?? '';
          const shown = /(\d+) from ready/.exec(line)?.[1];
          expect(shown ? Number(shown) : line.includes(' is ready') ? 0 : 99, line).toBe(best);
          checked++;
        }
        applyAction(g, decisionAction(o, ais[o].decideTurn(g)));
      } else if (ph.kind === 'claims') {
        for (const s of g.pendingClaimSeats()) {
          const cur = g.state.phase;
          if (cur.kind !== 'claims') break;
          applyAction(g, { t: 'c', s, r: ais[s].decideClaim(g, cur.options[s], cur.tile.kind) });
        }
      } else if (ph.kind === 'charleston') ais.forEach((q, s) => applyAction(g, { t: 'cp', s, ids: q.charlestonPass(g).map((t) => t.id) }));
      else if (ph.kind === 'ticTacToe') ais.forEach((q, s) => applyAction(g, { t: 'tt', s, ids: q.ticTacToePick(g).map((t) => t.id) }));
      else break;
    }
    expect(checked).toBeGreaterThan(5);
  });
});

describe('QA Dec 22: hand score after a call', () => {
  it('a hand complete after a pung is not shown as a Mahjong you can declare (no tile was drawn)', () => {
    let seen = 0;
    for (const variation of ['classic', 'european', 'singapore']) {
      const { g, options } = onClaim({ variation, hand: '11m 22p 345s 678s 999s', tile: '1m' });
      const pung = options.find((o) => o.type === 'pung');
      if (!pung) continue;
      g.respond(0, pung);
      for (const s of g.pendingClaimSeats()) g.respond(s, { type: 'pass' });
      const ph = g.state.phase;
      if (ph.kind !== 'turn' || ph.seat !== 0) continue;
      seen++;
      expect(g.turnOptions(0).canWin).toBe(false);
      const now = handNow(g, 0);
      expect(now.state, variation).not.toBe('win');
      // Classic: any wait wins, so throwing a tile leaves it ready.
      if (variation === 'classic') expect(now.state).toBe('discard');
    }
    expect(seen).toBeGreaterThan(0);
  });
});
