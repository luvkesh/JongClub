// QA Dec 22 (regional-rules): regressions for the regional rule sets.

import { describe, expect, it } from 'vitest';
import { MahjongGame } from '../src/engine/game';
import { getProfile, withHouseRules } from '../src/engine/rules';
import { rig, total } from './helpers/qaRig';

describe('Sichuan wall game', () => {
  it('a hand still holding all three suits is not ready: it pays the ready hands, never collects', () => {
    const p = withHouseRules(getProfile('sichuan')!, {});
    const g = new MahjongGame(p, ['A', 'B', 'C', 'D'], 7);
    g.startHand(7);
    // Seat 0 discards its last tile into an empty wall.
    // Seat 1: ready by shape (waits on 8s / 9s), but holds characters, dots and bamboo: it can never win.
    // Seat 2: ready and missing characters (waits on 8s / 9s).
    const r = rig(
      g,
      [
        { hand: '1m 1m 3p 5p 7p 9p 2s 4s 6s 1p 1s 3s 5s 7s' },
        { hand: '2m 2m 2m 2p 3p 4p 5s 6s 7s 8s 8s 9s 9s' },
        { hand: '6p 6p 6p 4p 5p 6p 2s 3s 4s 8s 8s 9s 9s' },
        { hand: '4m 4m 6m 6m 8m 8m 1p 9p 7s 7s 5m 5m 9m' },
      ],
      { liveLeft: 0 },
    );
    expect(g.isTenpai(1)).toBe(true);
    const t0 = total(g);
    g.discard(0, r.tile(0, '7s').id);
    if (g.state.phase.kind === 'claims') for (const s of g.pendingClaimSeats()) g.respond(s, { type: 'pass' });
    const ph = g.state.phase;
    expect(ph.kind).toBe('handOver');
    if (ph.kind !== 'handOver') return;
    expect(ph.result.type).toBe('draw');
    expect(ph.result.tenpai).toEqual([false, false, true, false]);
    const got = ph.result.payments.filter((x) => x.to === 1);
    expect(got).toEqual([]);
    expect(ph.result.payments.some((x) => x.from === 1 && x.to === 2)).toBe(true);
    expect(total(g)).toBe(t0);
  });
});
