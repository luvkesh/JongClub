// QA Dec 22, round 2 (advice): shanten, tile acceptance, waits and safety reads checked against
// brute-force references, and the words JongBot puts on them.
import { describe, expect, it } from 'vitest';
import { onTurn } from './audit-helpers';
import { MahjongGame } from '../src/engine/game';
import { buildProfile } from '../src/club/sim';
import { evaluateDiscards, handWilds, shantenWith, unseenCounts } from '../src/ai/evaluate';
import { dangerMap, safetySentence } from '../src/ai/danger';
import { targetReads } from '../src/ai/targets';
import { pairsRoute } from '../src/ai/jongbot';
import { shanten, waits, wildDecompositions, wildShanten, type ShapeRules, type WildShape } from '../src/engine/hand';
import { fastShanten } from '../src/ai/fastShanten';
import { DRAGON_JOKER, JOKER_KIND, KIND_COUNT, NUMBER_JOKER, WIND_JOKER, parseKinds, wildCovers } from '../src/engine/tiles';
import { Rng } from '../src/engine/rng';
import { setLang } from '../src/i18n';
import { recordMatch } from './helpers/recordMatch';
import { keyMoments } from '../src/ai/keyMoments';
import { replayHand } from '../src/net/replay';

/** Brute-force tile acceptance after discarding one `kind`: every kind, every copy unseen, full shanten. */
function bruteUkeire(g: MahjongGame, seat: number, kind: number) {
  const pl = g.players[seat];
  const rules = g.shapesFor(seat);
  const wilds = handWilds(g, seat);
  const unseen = unseenCounts(g, seat);
  const c = g.naturalCounts(pl.hand);
  c[kind]--;
  const s = shantenWith(c, pl.melds.length, rules, wilds);
  let n = 0;
  const kinds: number[] = [];
  for (let j = 0; j < KIND_COUNT; j++) {
    if (!unseen[j] || c[j] >= 4) continue;
    c[j]++;
    if (shantenWith(c, pl.melds.length, rules, wilds) < s) (n += unseen[j]), kinds.push(j);
    c[j]--;
  }
  return { s, n, kinds };
}

describe('tile acceptance counts every kind that helps (QA Dec 22b)', () => {
  it('MCR: a knitted hand counts the knitted tiles of a suit it holds none of', () => {
    // 2m 4m 7m 8m 5p 9p9p 3s 6s6s 9s W G Wd: knitted 147m 258p 369s is near; the 2 Dot helps it.
    const g = onTurn({ variation: 'mcr', hand: '2m 4m 7m 8m 5p 9p 9p 3s 6s 6s 9s Ww Gd Wd' });
    const e = evaluateDiscards(g, 0).find((x) => x.kind === parseKinds('2m')[0])!;
    const b = bruteUkeire(g, 0, e.kind);
    expect(e.shanten).toBe(b.s);
    expect(e.improvers).toContain(parseKinds('2p')[0]);
    expect(e.ukeire).toBe(b.n);
  });

  it('Classic: a tile of another suit that completes a mixed set counts', () => {
    // 1m 2m 4m4m 5m 6m 7m 1p1p 2p 3p 4p4p + 5m: discarding a middle Character leaves a mixed-set reading the 3 Bamboo helps.
    const g = onTurn({ variation: 'classic', hand: '1m 2m 4m 4m 5m 6m 7m 1p 1p 2p 3p 4p 4p 5m' });
    for (const e of evaluateDiscards(g, 0)) {
      const b = bruteUkeire(g, 0, e.kind);
      if (b.s !== e.shanten || e.shanten <= 0) continue;
      expect(e.ukeire, `discard ${e.kind}`).toBe(b.n);
    }
  });

  for (const variation of ['classic', 'mcr', 'riichi', 'taiwanese', 'vietnamese', 'wright-patterson', 'sichuan']) {
    it(`${variation}: random hands match a brute-force count`, () => {
      const g = new MahjongGame(buildProfile(variation, 'fullNews', {}), ['A', 'B', 'C', 'D'], 3);
      g.startHand(3);
      // Through any Charleston to the first turn.
      for (let i = 0; i < 10 && g.state.phase.kind !== 'turn'; i++) {
        const ph = g.state.phase;
        if (ph.kind === 'charleston') for (let s = 0; s < 4; s++) g.charlestonPass(s, g.players[s].hand.slice(0, 3).map((t) => t.id));
        else if (ph.kind === 'charlestonVote') for (let s = 0; s < 4; s++) g.charlestonVote(s, false);
        else break;
      }
      const ph = g.state.phase;
      if (ph.kind !== 'turn') throw new Error('no turn: ' + ph.kind);
      const seat = ph.seat;
      const pl = g.players[seat];
      const rng = new Rng(17);
      const kinds = g.profile.tileKinds.filter((k) => k < KIND_COUNT);
      let checked = 0;
      for (let it = 0; it < 8; it++) {
        // Two suits plus honours, so shapes of every kind turn up.
        const pool = kinds.filter((k) => k >= 27 || Math.floor(k / 9) !== it % 3);
        const c = new Array(KIND_COUNT).fill(0);
        for (const t of pl.hand) {
          if (g.isWild(t.kind)) continue;
          let k: number;
          do k = pool[rng.int(pool.length)];
          while (c[k] >= 4);
          c[k]++;
          t.kind = k;
        }
        (g as unknown as { seatShapeCache: unknown[] }).seatShapeCache = [];
        for (const e of evaluateDiscards(g, seat)) {
          const b = bruteUkeire(g, seat, e.kind);
          if (b.s !== e.shanten || e.shanten <= 0) continue;
          expect(e.ukeire, `${variation} hand ${it} discard ${e.kind}`).toBe(b.n);
          checked++;
        }
      }
      expect(checked).toBeGreaterThan(20);
    });
  }
});

describe('ready reads against a brute-force wait search (QA Dec 22b)', () => {
  const rng = new Rng(2222);
  const complete = (c: number[], w: number[], m: number, rules: ShapeRules, spec: WildShape) => wildDecompositions(c, w, m, rules, spec).length > 0;
  const readyBrute = (c: number[], w: number[], m: number, rules: ShapeRules, spec: WildShape) => {
    for (let k = 0; k < KIND_COUNT; k++) {
      if (c[k] >= 4) continue;
      c[k]++;
      const ok = complete(c, w, m, rules, spec);
      c[k]--;
      if (ok) return true;
    }
    return false;
  };
  /** A complete hand of sets and a pair, as a list of kinds. */
  const completeHand = (sets: number, chows: boolean) => {
    for (;;) {
      const tiles: number[] = [];
      for (let s = 0; s < sets; s++) {
        if (chows && rng.int(2)) {
          const k = rng.int(3) * 9 + rng.int(7);
          tiles.push(k, k + 1, k + 2);
        } else {
          const k = rng.int(34);
          tiles.push(k, k, k);
        }
      }
      const p = rng.int(34);
      tiles.push(p, p);
      const c = new Array(34).fill(0);
      for (const t of tiles) c[t]++;
      if (c.every((n) => n <= 4)) return tiles;
    }
  };

  it('a hand one tile short of a win (jokers of every kind standing in) never reads as further away', () => {
    const spec: WildShape = { inPair: true, inChow: true };
    const rules: ShapeRules = { sevenPairs: false, thirteenOrphans: false };
    const jokers = [JOKER_KIND, NUMBER_JOKER, WIND_JOKER, DRAGON_JOKER];
    for (let i = 0; i < 400; i++) {
      const melds = rng.int(3);
      const tiles = completeHand(4 - melds, true);
      const w: number[] = [];
      for (let j = 1 + rng.int(3); j > 0; j--) {
        const at = rng.int(tiles.length);
        const can = jokers.filter((x) => wildCovers(x, tiles[at]));
        w.push(can[rng.int(can.length)]);
        tiles.splice(at, 1);
      }
      tiles.splice(rng.int(tiles.length), 1);
      const c = new Array(34).fill(0);
      for (const t of tiles) c[t]++;
      expect(readyBrute(c, w, melds, rules, spec)).toBe(true);
      expect(wildShanten(c, w, melds, rules, fastShanten), JSON.stringify({ tiles, w, melds })).toBe(0);
    }
  });

  it('plain shapes (seven pairs, thirteen orphans, 16-tile, no chows): ready exactly when a wait exists', () => {
    const sets: [string, ShapeRules][] = [
      ['standard', { sevenPairs: true, thirteenOrphans: true }],
      ['quads', { sevenPairs: true, sevenPairsQuads: true, thirteenOrphans: true }],
      ['taiwanese', { sevenPairs: false, thirteenOrphans: false, sets: 5 }],
      ['goulash', { sevenPairs: true, thirteenOrphans: false, chows: false }],
    ];
    const ORPHANS = [0, 8, 9, 17, 18, 26, 27, 28, 29, 30, 31, 32, 33];
    for (const [name, rules] of sets) {
      for (let i = 0; i < 300; i++) {
        const m = rng.int(2);
        let tiles: number[];
        const mode = rng.int(3);
        if (mode === 0 && rules.sevenPairs && !m) {
          const ks = new Set<number>();
          while (ks.size < 7) ks.add(rng.int(34));
          tiles = [...ks].flatMap((k) => [k, k]);
        } else if (mode === 1 && rules.thirteenOrphans && !m) tiles = [...ORPHANS, ORPHANS[rng.int(13)]];
        else tiles = completeHand((rules.sets ?? 4) - m, rules.chows !== false);
        tiles.splice(rng.int(tiles.length), 1);
        if (rng.int(2)) tiles.splice(rng.int(tiles.length), 1, rng.int(34));
        const c = new Array(34).fill(0);
        for (const t of tiles) c[t]++;
        if (c.some((n) => n > 4)) continue;
        const s = shanten(c, m, rules);
        expect(fastShanten(c, m, rules), name).toBe(s);
        const ws = waits(c, m, rules);
        // Ready means a wait exists, except a wait on a fifth copy, which the quick count can't see.
        if (ws.length) expect(s, `${name} ${c.join('')}`).toBe(0);
        else if (s === 0) expect(c.some((n) => n === 4), `${name} ${c.join('')}`).toBe(true);
        expect(s).toBeGreaterThanOrEqual(0);
      }
    }
  });
});

describe('safety reads say who let the tile go (QA Dec 22b)', () => {
  it('Riichi: a tile beside one that others let go after the riichi is not called suji on "their" discard', () => {
    setLang('en');
    const g = onTurn({ variation: 'riichi', hand: '1m 2m 3m 1p 5p 6p 7s 8s 9s Ew Ew Rd Rd Gd' });
    // Seat 1 declares riichi on a North; then seat 2 lets the 4 Dot go and seat 1 doesn't win on it.
    const t = (kind: number, id: number) => ({ id, kind });
    const north = parseKinds('Nw')[0];
    const fourDot = parseKinds('4p')[0];
    const oneDot = parseKinds('1p')[0];
    const p1 = g.players[1];
    p1.riichi = true;
    p1.discardKinds = [north];
    g.state.log.push({ type: 'discard', seat: 1, tile: t(north, 900), riichi: true }, { type: 'discard', seat: 2, tile: t(fourDot, 901) });
    const d = dangerMap(g, 0, 'full');
    const i = d.reads.findIndex((r) => r.seat === 1);
    const one = d.detail[oneDot][i];
    // Still read as safer than a live middle tile (the 4-1 wait is ruled out)...
    expect(one.hit).toBeLessThan(d.detail[parseKinds('5p')[0]][i].hit);
    // ...but never explained as "they discarded the 4 Dot": they didn't.
    expect(safetySentence(oneDot, one)).not.toMatch(/they discarded/);
    // Their own discard as the partner is real suji.
    p1.discardKinds = [north, fourDot];
    g.state.log.splice(-1, 1, { type: 'discard', seat: 1, tile: t(fourDot, 902) });
    const d2 = dangerMap(g, 0, 'full');
    const own = d2.detail[oneDot][d2.reads.findIndex((r) => r.seat === 1)];
    expect(own.reason).toBe('suji');
    expect(safetySentence(oneDot, own)).toMatch(/they discarded the 4 Dot/);
  });

  it('Korean (no furiten): a riichi read does not promise their discards are safe', () => {
    setLang('en');
    const g = onTurn({ variation: 'korean', hand: '1m 2m 3m 4p 5p 6p 7s 8s 9s Ew Ew Rd Rd Gd' });
    expect(g.profile.furiten).toBeFalsy();
    g.players[1].riichi = true;
    const read = targetReads(g, 0).find((r) => r.seat === 1);
    expect(read?.line).toMatch(/declared/);
    expect(read?.line).not.toMatch(/safe/);
    // Riichi itself (furiten) keeps the line.
    const r = onTurn({ variation: 'riichi', hand: '1m 2m 3m 4p 5p 6p 7s 8s 9s Ew Ew Rd Rd Gd' });
    r.players[1].riichi = true;
    expect(targetReads(r, 0).find((x) => x.seat === 1)?.line).toMatch(/Tiles they discarded are safe/);
  });
});

describe('key moments: a deal-in card only points at safe tiles you held (QA Dec 22b)', () => {
  /** Did seat 0 hold (besides the tile thrown) a kind the winner had discarded, as the tile went out? */
  const heldGenbutsu = (rec: ReturnType<typeof recordMatch>, hand: number, step: number, winner: number) => {
    const st = replayHand(rec, hand).steps[step];
    const a = st.action as { t: string; id?: number };
    const before = st.before!;
    const mine = before.players[0].hand.filter((t) => t.id !== a.id).map((t) => t.kind);
    return mine.some((k) => before.players[winner].discardKinds.includes(k));
  };
  it('Riichi: no "a tile they had thrown would have been safer" when you held none', () => {
    setLang('en');
    for (const seed of [1, 10]) {
      const rec = recordMatch('riichi', seed, 'eastRound', 'beginner');
      const m = keyMoments(rec)!.find((x) => x.kind === 'dealIn')!;
      expect(m).toBeTruthy();
      const winner = rec.names.findIndex((n) => m.line.startsWith(n + ' won'));
      const held = heldGenbutsu(rec, m.hand, m.step, winner);
      expect(m.line.includes('A tile they had already thrown would have been safer.'), `seed ${seed}: ${m.line}`).toBe(held);
      expect(m.verdict).toBe(held ? 'mistake' : 'inaccuracy');
      if (seed === 10) expect(held).toBe(false);
    }
  });
});

describe('JongBot names seven pairs as the table plays it (QA Dec 22b)', () => {
  it('a no-chow (goulash) round: six pairs are a short road to seven pairs, not to sets', () => {
    const g = onTurn({ variation: 'classic', hand: '1m 1m 2m 2m 3m 3m 5p 5p 6p 6p 7p 7p 9s Ew' });
    const ew = parseKinds('Ew')[0];
    // With chows the pairs make four runs: no need to name seven pairs.
    expect(pairsRoute(g, 0, ew)).toBeNull();
    // A goulash round reads no chows at all: only seven pairs is close.
    const goulash: ShapeRules = { sevenPairs: true, thirteenOrphans: false, chows: false };
    g.shapesFor = () => goulash;
    expect(g.shapesFor(0).chows).toBe(false);
    expect(pairsRoute(g, 0, ew)).toBe('seven pairs');
  });
});
