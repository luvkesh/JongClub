// JongBot fuzzer (QA round 3): bots play whole hands on every rule set and, at every point where
// seat 0 would ask JongBot, the advice is checked against the engine:
//
//   - turn advice: a discard names a tile in hand, a kong one the engine offers, a win only when
//     the engine says the hand is complete (and it always says win then)
//   - claim advice: names one of the claims offered (or pass), and a win whenever one is offered
//   - the "waiting on" tiles: every kind that really wins (engine, by brute force) is listed,
//     and nothing listed fails to win
//   - every text is free of undefined / NaN / [object / unfilled {placeholders}
//   - the hand calculator, hand-now and on-show panels never throw
//
// Usage: npx vite-node scripts/qa/fuzz-jongbot.ts [handsPerRuleSet=6] [ruleSets|all] [firstSeed=1]

import './fuzzLibFlag';
import { AiPlayer, type Difficulty, type Personality } from '../../src/ai/players';
import { claimHint, handStatus, turnHint, type Hint } from '../../src/ai/jongbot';
import { handNow, onShow, waitScores } from '../../src/ai/handScore';
import { currentWaits } from '../../src/ai/evaluate';
import { reviewClaim, reviewDiscard } from '../../src/ai/review';
import { MahjongGame } from '../../src/engine/game';
import { Rng } from '../../src/engine/rng';
import { VARIATIONS } from '../../src/engine/rules';
import { KIND_COUNT } from '../../src/engine/tiles';
import { tileLabel } from '../../src/i18n/tiles';
import { applyAction, decisionAction, handSeed, type Action } from '../../src/net/actions';
import { profileFor } from '../../src/net/replay';
import type { TableConfig } from '../../src/ui/match';

const DIFFS: Difficulty[] = ['beginner', 'casual', 'strategic', 'expert'];
const PERS: Personality[] = ['teacher', 'shark', 'wall', 'gambler', 'zen'];

let turnChecks = 0;
let claimChecks = 0;
let waitChecks = 0;
const issues = new Map<string, { n: number; example: string }>();
function flag(kind: string, example: string) {
  const cur = issues.get(kind);
  if (cur) cur.n++;
  else issues.set(kind, { n: 1, example });
}

const BAD_TEXT = /undefined|NaN|\[object|\{[a-zA-Z]+\}|null\b/;
function textOf(h: Hint): string[] {
  const out = [h.headline, h.why, h.warning, h.callCheck, ...(h.keepBack ?? [])];
  for (const r of h.table ?? []) out.push(r.tile, r.away, r.risk);
  for (const p of h.targets?.plans ?? []) out.push(...p.names, p.note, p.how);
  return out.filter((x): x is string => typeof x === 'string');
}

/** Every kind that really finishes the seat's 13-tile hand (engine win test, by brute force). */
function bruteWaits(g: MahjongGame, seat: number): number[] {
  const held = new Array(KIND_COUNT).fill(0);
  const pl = g.players[seat];
  for (const t of pl.hand) if (t.kind < KIND_COUNT) held[t.kind]++;
  for (const m of pl.melds) for (const t of m.tiles) if (t.kind < KIND_COUNT) held[t.kind]++;
  const kinds = new Set(g.profile.tileKinds.filter((k) => k < KIND_COUNT));
  const out: number[] = [];
  for (const k of kinds) {
    if (held[k] >= 4) continue;
    if (g.evaluateWin(seat, k, true, true) || g.evaluateWin(seat, k, false, true)) out.push(k);
  }
  return out.sort((a, b) => a - b);
}

function checkHint(tag: string, h: Hint) {
  for (const t of textOf(h)) if (BAD_TEXT.test(t)) flag('bad text', `${tag}: ${t}`);
}

function run(spec: string, seed: number, hands: number) {
  // "india:indiaRounds=S;passport=optional" forces house rules.
  const [variation, forcedSpec] = spec.split(':');
  const rng = new Rng(seed * 31 + 7);
  const base = VARIATIONS.find((v) => v.id === variation)!.profile!;
  const houseRules: Record<string, string> = {};
  if (rng.next() < 0.6) for (const r of base.houseRules) houseRules[r.id] = r.options[rng.int(r.options.length)].value;
  for (const kv of forcedSpec ? forcedSpec.split(';') : []) {
    const [k, v] = kv.split('=');
    houseRules[k] = v;
  }
  const config = { variation, length: 'fullNews', houseRules } as unknown as TableConfig;
  const profile = profileFor(config);
  const g = new MahjongGame(profile, ['A', 'B', 'C', 'D'], seed);
  const n = profile.players;
  for (let h = 0; h < hands; h++) {
    const ais = Array.from({ length: n }, (_, s) => new AiPlayer(s, DIFFS[rng.int(4)], PERS[rng.int(5)], handSeed(seed + 101 * s, h)));
    g.startHand(handSeed(seed, h));
    const tag = () => `${variation} seed ${seed} hand ${h} ${JSON.stringify(houseRules)} profile ${g.profile.id}/${g.profile.specialRound ?? ''}`;
    const act = (a: Action) => applyAction(g, a);
    let steps = 0;
    while (g.state.phase.kind !== 'handOver' && steps++ < 3000) {
      const ph = g.state.phase;
      try {
        if (ph.kind === 'charleston') ais.forEach((q, s) => act({ t: 'cp', s, ids: q.charlestonPass(g).map((t) => t.id) }));
        else if (ph.kind === 'charlestonVote') {
          for (let s = 0; s < n; s++) if (g.state.phase.kind === 'charlestonVote') act({ t: 'cv', s, v: ais[s].charlestonVote(g) ? 1 : 0 });
        } else if (ph.kind === 'exchangeChoice') {
          const c = ais[ph.seat].exchangeChoice(g);
          act({ t: 'gx', s: ph.seat, p: c.passes, w: c.wall });
        } else if (ph.kind === 'wallExchange') ais.forEach((q, s) => act({ t: 'wx', s, ids: q.wallExchangePick(g).map((t) => t.id) }));
        else if (ph.kind === 'cardPick') ais.forEach((q, s) => act({ t: 'sc', s, c: q.cardPick(g) }));
        else if (ph.kind === 'roundChoice') act({ t: 'rc', s: ph.seat, c: ais[ph.seat].roundChoice(g) });
        else if (ph.kind === 'ticTacToe') ais.forEach((q, s) => act({ t: 'tt', s, ids: q.ticTacToePick(g).map((t) => t.id) }));
        else if (ph.kind === 'turn') {
          if (ph.seat === 0) {
            const t = performance.now();
            checkTurn(g, tag());
            const d = performance.now() - t;
            if (d > 900) flag('slow advice', `${tag()}: ${d.toFixed(0)} ms for the turn checks`);
          }
          const t = performance.now();
          const dec = ais[ph.seat].decideTurn(g);
          const d = performance.now() - t;
          if (d > 400) flag('slow bot', `${tag()}: ${ais[ph.seat].difficulty} ${d.toFixed(0)} ms card ${g.state.cards?.[ph.seat]} hand ${JSON.stringify(g.players[ph.seat].hand.map((t) => t.kind))} melds ${JSON.stringify(g.meldShapes(ph.seat))} wild ${JSON.stringify(g.state.wildKinds ?? [])}`);
          act(decisionAction(ph.seat, dec));
        } else if (ph.kind === 'claims') {
          if (ph.discarder !== 0 && !g.pendingClaimSeats().includes(0)) checkClaim(g, undefined, ph.tile.kind, tag());
          for (const s of g.pendingClaimSeats()) {
            const cur = g.state.phase;
            if (cur.kind !== 'claims') break;
            if (s === 0) checkClaim(g, cur.options[0], cur.tile.kind, tag());
            act({ t: 'c', s, r: ais[s].decideClaim(g, cur.options[s], cur.tile.kind) });
          }
        }
      } catch (e) {
        flag('threw', `${tag()} in ${ph.kind}: ${(e as Error).stack?.split('\n').slice(0, 4).join(' | ')}`);
        return;
      }
    }
    if (g.state.phase.kind !== 'handOver') return;
    if (g.advance()) return;
  }
}

function checkTurn(g: MahjongGame, tag: string) {
  turnChecks++;
  const opts = g.turnOptions(0);
  const pl = g.players[0];
  for (const depth of ['beginner', 'advanced'] as const) {
    const h = turnHint(g, 0, depth);
    checkHint(`${tag} turn`, h);
    if (opts.canWin && h.action !== 'win') flag('win offered, advice not win', `${tag}: ${h.headline}`);
    if (h.action === 'win' && !opts.canWin) flag('advises win, engine says no', `${tag}: ${h.headline}`);
    if (h.action === 'discard' && h.focusKind !== undefined && !pl.hand.some((t) => t.kind === h.focusKind)) flag('discard not in hand', `${tag}: ${h.headline} kind ${h.focusKind}`);
    if (h.action === 'discard' && h.focusKind !== undefined && !opts.discards.some((t) => t.kind === h.focusKind)) flag('discard not allowed', `${tag}: ${h.headline} kind ${h.focusKind}`);
    if (h.action === 'kong' && !opts.kongs.includes(h.focusKind ?? -1)) flag('kong not offered', `${tag}: ${h.headline}`);
    // Following JongBot's own advice must never be reviewed as a mistake.
    if (depth === 'advanced' && !h.swap && (h.action === 'discard' || h.action === 'riichi') && h.focusKind !== undefined) {
      const tile = opts.discards.find((t) => t.kind === h.focusKind);
      if (tile) {
        const r = reviewDiscard(g, 0, tile.id);
        if (r.verdict !== 'best' && r.verdict !== 'good') flag(`review calls advised discard ${r.verdict}`, `${tag}: advice ${h.headline} | review ${r.explanation}`);
        for (const t of [r.explanation]) if (BAD_TEXT.test(t)) flag('bad text', `${tag} review: ${t}`);
      }
    }
  }
  const st = handStatus(g, 0);
  if (BAD_TEXT.test(st)) flag('bad text', `${tag} status: ${st}`);
  handNow(g, 0, false);
  onShow(g, 0);
}

function checkClaim(g: MahjongGame, options: { type: string }[] | undefined, kind: number, tag: string) {
  if (options?.length) {
    claimChecks++;
    const h = claimHint(g, 0, options as never, kind, 'advanced');
    checkHint(`${tag} claim`, h);
    const types = options.map((o) => o.type);
    if (types.includes('win') && h.action !== 'win') flag('win claim offered, advice not win', `${tag}: ${h.headline}`);
    if (h.action && h.action !== 'pass' && !types.includes(h.action)) flag('claim advice not offered', `${tag}: ${h.action} of ${types}`);
    const named = options.filter((o) => o.type === h.action);
    // Several chows: the one whose tiles the headline names.
    const chosen = h.action === 'pass' || !h.action ? { type: 'pass' } : named.find((o) => !(o as { using?: number[] }).using || (o as { using?: number[] }).using!.every((k) => h.headline.includes(tileLabel(k)))) ?? named[0];
    if (chosen) {
      const r = reviewClaim(g, 0, chosen as never, options as never, kind);
      if (r.verdict !== 'best' && r.verdict !== 'good') flag(`review calls advised claim ${r.verdict}`, `${tag}: advice ${h.headline} | review ${r.explanation}`);
      if (BAD_TEXT.test(r.explanation)) flag('bad text', `${tag} claim review: ${r.explanation}`);
    }
  }
  // Seat 0 holds 13 (or 13 - 3m) tiles here: the waiting strip must match the engine.
  if (g.profile.card) return;
  if (g.players[0].hand.length % 3 !== 1) return;
  waitChecks++;
  const brute = bruteWaits(g, 0);
  const shown = [...currentWaits(g, 0)].sort((a, b) => a - b);
  const missing = brute.filter((k) => !shown.includes(k));
  const extra = shown.filter((k) => !brute.includes(k) && k < KIND_COUNT);
  if (missing.length) flag('waits missing', `${tag}: shown ${shown} real ${brute}`);
  if (extra.length) flag('waits extra', `${tag}: shown ${shown} real ${brute}`);
  const ws = waitScores(g, 0).map((w) => w.kind);
  const wsMissing = brute.filter((k) => !ws.includes(k));
  if (wsMissing.length) flag('waitScores missing', `${tag}: scored ${ws} real ${brute}`);
}

const [handsArg, setsArg, seedArg] = process.argv.slice(2);
const hands = Number(handsArg ?? 6);
const sets = !setsArg || setsArg === 'all' ? VARIATIONS.filter((v) => v.profile).map((v) => v.id) : setsArg.split(',');
const first = Number(seedArg ?? 1);
for (const v of sets) {
  const t = Date.now();
  for (let s = first; s < first + 2; s++) run(v, s, hands);
  console.log(`${v.padEnd(20)} ${Date.now() - t}ms turn ${turnChecks} claim ${claimChecks} waits ${waitChecks} issues so far ${[...issues.values()].reduce((a, b) => a + b.n, 0)}`);
}
for (const [k, v] of issues) console.log(`\n## ${k} x${v.n}\n${v.example}`);
