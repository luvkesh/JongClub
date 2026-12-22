// QA Dec 22 (american-rounds): regression tests for the American card and the special wind rounds.
import { describe, expect, it } from 'vitest';
import { MahjongGame } from '../src/engine/game';
import { evaluateCard } from '../src/engine/rules/american';
import { withHouseRules } from '../src/engine/rules';
import { uaeProfile } from '../src/engine/rules/uae';
import { parseKinds, type Tile } from '../src/engine/tiles';
import { AiPlayer } from '../src/ai/players';
import { playHandHeadless } from '../src/club/sim';

let id = 5000;
const tiles = (s: string): Tile[] => parseKinds(s).map((kind) => ({ id: id++, kind }));

describe('American card: jokerless bonus', () => {
  it('is not paid on a hand of pairs and singles that can never hold a joker', () => {
    // FF 2026a 2026b 2026c (concealed, 30): every group is a pair or a single.
    const s = evaluateCard(tiles('F1 F2 226m Wd 226p Wd 226s Wd'), [], false)!;
    expect(s.points).toBe(30);
    expect(s.items.map((i) => i.name)).not.toContain('Jokerless');
    // Singles & Pairs stays undoubled too.
    expect(evaluateCard(tiles('F1 F2 22m 44m 66m 88m 22p 22s'), [], false)!.points).toBe(50);
  });
  it('still doubles a hand with sets', () => {
    expect(evaluateCard(tiles('NNNN EEE WWW SSSS'), [], false)!.points).toBe(50);
  });
});

describe('Goulash after a wall game in the Small Card round', () => {
  it('plays the goulash exchange after the cards are picked, as the other wind rounds do', () => {
    const P = withHouseRules(uaeProfile, { specialRounds: 'on' });
    expect(P.goulash && P.goulashExchange).toBe(true);
    const g = new MahjongGame(P, ['A', 'B', 'C', 'D'], 3);
    g.state.round = { ...g.state.round, windIndex: 1 };
    g.state.goulash = true;
    g.startHand(5);
    expect(g.profile.specialRound).toBe('smallCard');
    expect(g.state.phase.kind).toBe('cardPick');
    const ais = [0, 1, 2, 3].map((s) => new AiPlayer(s, 'strategic', 'teacher', 3 + s));
    for (let s = 0; s < 4; s++) g.pickCard(s, ais[s].cardPick(g));
    expect(g.state.phase.kind).toBe('charleston');
    expect(playHandHeadless(g, ais)).toBe(true);
    expect(g.state.log.filter((e) => e.type === 'charlestonPassed')).toHaveLength(3);
  });
  it('goes straight to play when the last hand was not a wall game', () => {
    const P = withHouseRules(uaeProfile, { specialRounds: 'on' });
    const g = new MahjongGame(P, ['A', 'B', 'C', 'D'], 3);
    g.state.round = { ...g.state.round, windIndex: 1 };
    g.startHand(5);
    const ais = [0, 1, 2, 3].map((s) => new AiPlayer(s, 'strategic', 'teacher', 3 + s));
    for (let s = 0; s < 4; s++) g.pickCard(s, ais[s].cardPick(g));
    expect(g.state.phase.kind).toBe('turn');
  });
});
