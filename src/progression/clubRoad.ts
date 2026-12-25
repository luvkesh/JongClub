// The Club Road: Club Level made worth chasing.
//
// - Levels 1-60 in seven ranks (Newcomer to Dragon), then Legend levels past 60.
//   Every level from 2 pays something you can see coming: Jong Points, an Atelier
//   piece as a gift, or at each new rank an earned-only frame and a title.
// - Club XP comes from playing: games (with a hot-streak bonus and double XP on the
//   day's first game), lessons, the Daily Hand, drills, mini-games and weekly challenges.
// - Feats: goals in four tiers (Bronze, Silver, Gold, Jade) with progress you can watch.
//
// Nothing here is random and nothing can be bought: XP never comes from spending,
// and nothing touches rating or how the game plays (the brief's rules).
// Pure logic on the profile; callers save. State lives in profile.prog.

import type { Profile } from './profile';
import type { CosmeticCategory } from '../cosmetics/catalog';
import { VARIATIONS } from '../engine/rules';
import { RANK_COLORS, RANK_FRAME_IDS } from '../cosmetics/rankFrames';
import { tr, trn } from '../i18n';

// ------------------------------------------------------------ the level curve

/** The top of the road. Past it, Legend levels keep paying a little. */
export const ROAD_MAX = 60;

/** XP to go from `level` to the next: 200 at level 1, 100 more each level, flat past the top. */
export const levelCost = (level: number) => 200 + 100 * (Math.min(Math.max(1, Math.floor(level)), ROAD_MAX) - 1);

/** Total XP to reach `level`. */
export function xpToLevel(level: number): number {
  let t = 0;
  for (let l = 1; l < level; l++) t += levelCost(l);
  return t;
}

/** The level reached with this much XP, and progress to the next. */
export function roadLevel(xp: number): { level: number; into: number; need: number } {
  let level = 1;
  let rest = Math.max(0, Number.isFinite(xp) ? xp : 0);
  while (rest >= levelCost(level)) {
    rest -= levelCost(level);
    level++;
  }
  return { level, into: rest, need: levelCost(level) };
}

// ------------------------------------------------------------ ranks

export interface Rank {
  id: string;
  /** First level of the rank. */
  from: number;
  /** Ring colours [outer, inner highlight, deep], shared with the rank's frame. */
  colors: [string, string, string];
}

export const RANKS: Rank[] = [
  { id: 'newcomer', from: 1, colors: RANK_COLORS.newcomer },
  { id: 'member', from: 5, colors: RANK_COLORS.member },
  { id: 'regular', from: 10, colors: RANK_COLORS.regular },
  { id: 'patron', from: 20, colors: RANK_COLORS.patron },
  { id: 'connoisseur', from: 30, colors: RANK_COLORS.connoisseur },
  { id: 'elder', from: 40, colors: RANK_COLORS.elder },
  { id: 'dragon', from: 50, colors: RANK_COLORS.dragon },
];

export function rankName(id: string): string {
  return (
    {
      newcomer: tr('Newcomer'),
      member: tr('Member'),
      regular: tr('Regular'),
      patron: tr('Patron'),
      connoisseur: tr('Connoisseur'),
      elder: tr('Elder'),
      dragon: tr('Dragon'),
      legend: tr('Legend of the Club'),
    }[id] ?? id
  );
}

export const rankOf = (level: number): Rank => [...RANKS].reverse().find((r) => level >= r.from) ?? RANKS[0];
export const nextRank = (level: number): Rank | null => RANKS.find((r) => r.from > level) ?? null;

// ------------------------------------------------------------ rewards on the road

export interface RoadReward {
  level: number;
  kind: 'points' | 'gift' | 'rank' | 'summit';
  jongPoints?: number;
  cosmetic?: { category: CosmeticCategory; id: string };
  /** Title earned with it (rank and summit levels). */
  title?: string;
}

/** Atelier pieces given as gifts along the road (all are sold in The Atelier too). */
export const ROAD_GIFTS: Record<number, `${CosmeticCategory}:${string}`> = {
  3: 'frame:frame-brass',
  7: 'accessory:glasses',
  8: 'avatar:outfit-sweater',
  12: 'tableEffect:fx-candle',
  15: 'sound:sound-bamboo',
  18: 'winAnimation:win-lanterns',
  22: 'tileSet:jade',
  25: 'table:ocean',
  28: 'tableEffect:fx-fireflies',
  33: 'environment:tokyo',
  36: 'winAnimation:win-gold-dust',
  38: 'accessory:pearls',
  45: 'tileSet:crystal',
  48: 'environment:kyoto',
  55: 'environment:imperial',
};

/** The summit's gift. */
export const SUMMIT_GIFT = 'tileSet:royal-gold' as const;

/** Jong Points at a plain level: more the further you go (150 at level 2, 1,550 at 58). */
export const levelPoints = (level: number) => (level > ROAD_MAX ? 500 : Math.round((100 + 25 * level) / 50) * 50);

const split = (key: string) => {
  const i = key.indexOf(':');
  return { category: key.slice(0, i) as CosmeticCategory, id: key.slice(i + 1) };
};

/** What reaching `level` pays (null for level 1, where everyone starts). */
export function rewardAt(level: number): RoadReward | null {
  if (level < 2) return null;
  const rank = RANKS.find((r) => r.from === level);
  if (rank) return { level, kind: 'rank', cosmetic: { category: 'frame', id: RANK_FRAME_IDS[rank.id] }, title: `rank:${rank.id}`, jongPoints: levelPoints(level) };
  if (level === ROAD_MAX) return { level, kind: 'summit', cosmetic: split(SUMMIT_GIFT), title: 'rank:legend' };
  const gift = ROAD_GIFTS[level];
  if (gift) return { level, kind: 'gift', cosmetic: split(gift) };
  return { level, kind: 'points', jongPoints: levelPoints(level) };
}

/** The next level with a cosmetic or a rank on it, after `level`. */
export function nextBigReward(level: number): RoadReward | null {
  for (let l = level + 1; l <= ROAD_MAX; l++) {
    const r = rewardAt(l);
    if (r && r.kind !== 'points') return r;
  }
  return null;
}

// ------------------------------------------------------------ state

export interface Prog {
  /** Road levels whose reward has been collected. */
  claimed: number[];
  /** Feat tiers collected, by track (0 = none). */
  feats: Record<string, number>;
  /** Highest value seen per feat track, so a trimmed history never takes progress back. */
  peak: Record<string, number>;
  /** The title shown under your name ('' for none). */
  title: string;
  /** Games with a limit hand, mini-games finished. */
  limits: number;
  mini: number;
  /** Days in a row with club activity: the last such (UTC) day, the run and the best run. */
  run: { day: string; n: number; best: number };
  /** UTC day of the last double-XP first game. */
  firstGame: string;
  /** Club XP from mini-games today (capped). */
  miniXp: { day: string; n: number };
  /** Has the Club Road been opened once (its "new" mark on Home goes away). */
  seen: boolean;
}

const isObj = (x: unknown): x is Record<string, unknown> => !!x && typeof x === 'object' && !Array.isArray(x);
const nat = (x: unknown) => (typeof x === 'number' && Number.isFinite(x) && x >= 0 ? Math.floor(x) : 0);
const str = (x: unknown) => (typeof x === 'string' ? x : '');
const numRec = (x: unknown) => (isObj(x) ? Object.fromEntries(Object.entries(x).filter(([, v]) => typeof v === 'number' && Number.isFinite(v) && v >= 0)) as Record<string, number> : {});

/** The profile's progression state, created (and repaired) on first use. */
export function progOf(p: Profile): Prog {
  const raw = (p as Profile & { prog?: unknown }).prog;
  const s = isObj(raw) ? raw : {};
  const run = isObj(s.run) ? s.run : {};
  const mx = isObj(s.miniXp) ? s.miniXp : {};
  const g: Prog = {
    claimed: Array.isArray(s.claimed) ? [...new Set(s.claimed.filter((n): n is number => Number.isInteger(n) && n >= 2))].sort((a, b) => a - b) : [],
    feats: numRec(s.feats),
    peak: numRec(s.peak),
    title: str(s.title),
    limits: nat(s.limits),
    mini: nat(s.mini),
    run: { day: str(run.day), n: nat(run.n), best: nat(run.best) },
    firstGame: str(s.firstGame),
    miniXp: { day: str(mx.day), n: nat(mx.n) },
    seen: s.seen === true,
  };
  (p as Profile & { prog: Prog }).prog = g;
  return g;
}

const utcDay = (d = new Date()) => d.toISOString().slice(0, 10);
const prevUtcDay = (day: string) => {
  const d = new Date(`${day}T00:00:00Z`);
  d.setUTCDate(d.getUTCDate() - 1);
  return utcDay(d);
};

/** Count today as a club day: the run of days in a row goes on (or starts again). */
export function noteClubDay(p: Profile, now = new Date()) {
  const g = progOf(p);
  const today = utcDay(now);
  if (g.run.day === today) return;
  g.run.n = g.run.day === prevUtcDay(today) ? g.run.n + 1 : 1;
  g.run.day = today;
  g.run.best = Math.max(g.run.best, g.run.n);
}

// ------------------------------------------------------------ earning club XP

export type XpSource = 'game' | 'lesson' | 'daily' | 'drill' | 'mini' | 'challenge';

/** Club XP for activities away from the table. */
export const CLUB_XP: Record<Exclude<XpSource, 'game'>, number> = { lesson: 250, daily: 120, drill: 20, mini: 40, challenge: 150 };

/** Mini-games give at most this much club XP a day, so the table stays the heart of it. */
export const MINI_XP_DAILY = 240;

/** The most any one award can be worth. */
export const XP_MAX_AWARD = 5000;

export interface LevelChange {
  added: number;
  before: number;
  after: number;
}

type LevelListener = (p: Profile, change: LevelChange) => void;
const levelListeners = new Set<LevelListener>();
/** Hear about every level gained (the app shows a toast away from the results card). */
export function onLevelUp(fn: LevelListener) {
  levelListeners.add(fn);
  return () => void levelListeners.delete(fn);
}

/** Add club XP. Returns what was added and the levels before and after. Callers save. */
export function grantXp(p: Profile, source: XpSource, amount: number, now = new Date(), quiet = false): LevelChange {
  const g = progOf(p);
  let add = Math.max(0, Math.min(XP_MAX_AWARD, Math.round(Number.isFinite(amount) ? amount : 0)));
  if (source === 'mini') {
    const today = utcDay(now);
    if (g.miniXp.day !== today) g.miniXp = { day: today, n: 0 };
    add = Math.min(add, MINI_XP_DAILY - g.miniXp.n);
    g.miniXp.n += add;
    g.mini++;
  }
  const before = roadLevel(p.xp).level;
  p.xp += add;
  if (add > 0) noteClubDay(p, now);
  const after = roadLevel(p.xp).level;
  const change = { added: add, before, after };
  if (after > before && !quiet) for (const fn of levelListeners) fn(p, change);
  return change;
}

/** Hot streak: each win in a row before this one adds 10% to a game's XP, up to +50%. */
export const streakBonus = (winsInARow: number) => Math.min(5, Math.max(0, winsInARow - 1)) * 0.1;

/**
 * The XP for a finished game, line by line: the game's base, double for the day's
 * first game, and the hot streak. `won` and `winsInARow` are after this game.
 */
export function gameXp(p: Profile, base: number, winsInARow: number, now = new Date()): { total: number; lines: { label: string; xp: number }[] } {
  const g = progOf(p);
  const lines = [{ label: tr('Game XP'), xp: Math.round(base) }];
  const today = utcDay(now);
  if (g.firstGame !== today) {
    g.firstGame = today;
    lines.push({ label: tr('First game of the day: double XP'), xp: Math.round(base) });
  }
  const s = streakBonus(winsInARow);
  if (s > 0) lines.push({ label: tr('Hot streak: {n} wins in a row', { n: winsInARow }), xp: Math.round(base * s) });
  return { total: lines.reduce((a, b) => a + b.xp, 0), lines };
}

/** Is the day's double-XP first game still to come? */
export const firstGameReady = (p: Profile, now = new Date()) => progOf(p).firstGame !== utcDay(now);

// ------------------------------------------------------------ collecting road rewards

/** Road levels reached whose rewards have not been collected yet. */
export function roadToClaim(p: Profile): number[] {
  const g = progOf(p);
  const top = roadLevel(p.xp).level;
  const out: number[] = [];
  for (let l = 2; l <= top; l++) if (!g.claimed.includes(l)) out.push(l);
  return out;
}

export interface Collected {
  level: number;
  reward: RoadReward;
  /** Jong Points paid (including a gift you already owned, paid at half its price). */
  jongPoints: number;
  /** The cosmetic added ("category:id"), unless it was already yours. */
  added?: string;
}

/** Price lookup for gifts already owned (passed in to keep this file free of the catalogue). */
export type PriceOf = (category: CosmeticCategory, id: string) => number;

/** Collect one level's reward into the profile. Null if not reached or already collected. */
export function claimLevel(p: Profile, level: number, priceOf: PriceOf): Collected | null {
  const g = progOf(p);
  const r = rewardAt(level);
  if (!r || g.claimed.includes(level) || roadLevel(p.xp).level < level) return null;
  let jp = r.jongPoints ?? 0;
  let added: string | undefined;
  if (r.cosmetic) {
    const key = `${r.cosmetic.category}:${r.cosmetic.id}`;
    if (p.owned.includes(key)) jp += Math.round(priceOf(r.cosmetic.category, r.cosmetic.id) / 2);
    else {
      p.owned.push(key);
      added = key;
    }
  }
  p.jongPoints += jp;
  g.claimed = [...g.claimed, level].sort((a, b) => a - b);
  // A new rank's title is put on at once (you can change it on your profile).
  if (r.title && r.kind !== 'points') g.title = r.title;
  return { level, reward: r, jongPoints: jp, added };
}

export function claimAllLevels(p: Profile, priceOf: PriceOf): Collected[] {
  return roadToClaim(p)
    .map((l) => claimLevel(p, l, priceOf))
    .filter((c): c is Collected => !!c);
}

// ------------------------------------------------------------ feats

export const FEAT_TIERS = ['bronze', 'silver', 'gold', 'jade'] as const;
export type FeatTier = (typeof FEAT_TIERS)[number];
/** Jong Points for each tier. */
export const FEAT_JP = [150, 400, 1000, 2500];

export interface Feat {
  id: string;
  goals: [number, number, number, number];
  value: (p: Profile) => number;
}

const touring = () => VARIATIONS.filter((v) => v.profile).map((v) => v.id);
const distinct = (rec: Record<string, number>) => touring().filter((id) => (rec[id] ?? 0) > 0).length;

export const FEATS: Feat[] = [
  { id: 'games', goals: [10, 50, 200, 1000], value: (p) => p.games },
  { id: 'wins', goals: [1, 25, 100, 500], value: (p) => p.gamesWon },
  { id: 'india', goals: [1, 10, 50, 200], value: (p) => p.variationWins.india ?? 0 },
  { id: 'hands', goals: [10, 100, 500, 2500], value: (p) => p.handsWon },
  { id: 'selfdraw', goals: [1, 20, 100, 500], value: (p) => p.selfDrawWins },
  { id: 'streak', goals: [2, 4, 6, 10], value: (p) => p.longestStreak },
  { id: 'limit', goals: [1, 5, 20, 50], value: (p) => progOf(p).limits },
  { id: 'days', goals: [3, 7, 30, 100], value: (p) => progOf(p).run.best },
  { id: 'tour', goals: [2, 5, 12, 25], value: (p) => distinct(p.variationGames) },
  { id: 'tourwins', goals: [1, 3, 8, 20], value: (p) => distinct(p.variationWins) },
  { id: 'lessons', goals: [3, 8, 15, 30], value: (p) => p.lessonsDone.length },
  { id: 'dailyhand', goals: [3, 15, 50, 150], value: (p) => Object.values(p.daily).filter((d) => d && d.hand !== undefined).length },
  { id: 'ranked', goals: [5, 25, 100, 500], value: (p) => p.ratedGames },
  { id: 'mini', goals: [5, 25, 100, 500], value: (p) => progOf(p).mini },
];

export function featName(id: string): string {
  return (
    {
      games: tr('Seat at the Table'),
      wins: tr('Winner'),
      india: tr('India Rules Champion'),
      hands: tr('Mahjong Caller'),
      selfdraw: tr('Self Made'),
      streak: tr('Hot Hand'),
      limit: tr('To the Limit'),
      days: tr('Club Regular'),
      tour: tr('World Traveller'),
      tourwins: tr('Globetrotter'),
      lessons: tr('Scholar'),
      dailyhand: tr('Daily Devotion'),
      ranked: tr('Ranked Contender'),
      mini: tr('Tile Puzzler'),
    }[id] ?? id
  );
}

export function featGoal(id: string, n: number): string {
  const p = { n: n.toLocaleString() };
  const g = (one: string, other: string) => trn(n, one, other, p);
  switch (id) {
    case 'games': return g('Finish {n} game', 'Finish {n} games');
    case 'wins': return g('Win {n} game', 'Win {n} games');
    case 'india': return g('Win {n} India Rules game', 'Win {n} India Rules games');
    case 'hands': return g('Win {n} hand', 'Win {n} hands');
    case 'selfdraw': return g('Win {n} hand on your own draw', 'Win {n} hands on your own draw');
    case 'streak': return g('Win {n} game in a row', 'Win {n} games in a row');
    case 'limit': return g('Win a limit hand in {n} game', 'Win a limit hand in {n} games');
    case 'days': return g('Play on {n} day in a row', 'Play on {n} days in a row');
    case 'tour': return g('Play {n} different variation', 'Play {n} different variations');
    case 'tourwins': return g('Win in {n} different variation', 'Win in {n} different variations');
    case 'lessons': return g('Pass {n} lesson', 'Pass {n} lessons');
    case 'dailyhand': return g('Play the Daily Hand on {n} day', 'Play the Daily Hand on {n} days');
    case 'ranked': return g('Play {n} ranked game', 'Play {n} ranked games');
    case 'mini': return g('Finish {n} mini-game', 'Finish {n} mini-games');
  }
  return `${id} ${n}`;
}

export const tierName = (t: number) => [tr('Bronze'), tr('Silver'), tr('Gold'), tr('Jade')][t] ?? '';

export interface FeatState {
  feat: Feat;
  value: number;
  /** Tiers reached (0-4) and collected. */
  reached: number;
  collected: number;
  /** The next goal, or null when Jade is reached. */
  next: number | null;
}

/** Where you stand on a feat (keeps the highest value ever seen). */
export function featState(p: Profile, f: Feat): FeatState {
  const g = progOf(p);
  const value = Math.max(g.peak[f.id] ?? 0, Math.max(0, Math.floor(f.value(p) || 0)));
  g.peak[f.id] = value;
  const reached = f.goals.filter((n) => value >= n).length;
  const collected = Math.min(reached, g.feats[f.id] ?? 0);
  return { feat: f, value, reached, collected, next: reached < 4 ? f.goals[reached] : null };
}

export const featStates = (p: Profile) => FEATS.map((f) => featState(p, f));

/** Feat tiers reached but not collected: [feat id, tier index]. */
export const featsToClaim = (p: Profile): [string, number][] => featStates(p).flatMap((s) => Array.from({ length: s.reached - s.collected }, (_, i): [string, number] => [s.feat.id, s.collected + i]));

/** Collect every reached tier of one feat. Returns the Jong Points paid. A Jade tier gives the feat's title. */
export function claimFeat(p: Profile, id: string): number {
  const f = FEATS.find((x) => x.id === id);
  if (!f) return 0;
  const s = featState(p, f);
  let jp = 0;
  for (let t = s.collected; t < s.reached; t++) jp += FEAT_JP[t];
  progOf(p).feats[id] = s.reached;
  p.jongPoints += jp;
  return jp;
}

/** Snapshot of tiers reached, to tell which feats moved up during a game. */
export const featSnapshot = (p: Profile): Record<string, number> => Object.fromEntries(featStates(p).map((s) => [s.feat.id, s.reached]));

export function featsRaised(before: Record<string, number>, p: Profile): { id: string; tier: number }[] {
  return featStates(p)
    .filter((s) => s.reached > (before[s.feat.id] ?? 0))
    .map((s) => ({ id: s.feat.id, tier: s.reached - 1 }));
}

/** The nearest feat goal (by share still to go), for "next up" teasers. */
export function nearestFeat(p: Profile): FeatState | null {
  const open = featStates(p).filter((s) => s.next !== null && s.reached === s.collected);
  open.sort((a, b) => (a.next! - a.value) / a.next! - (b.next! - b.value) / b.next!);
  return open[0] ?? null;
}

// ------------------------------------------------------------ titles

/** Titles you have earned: every rank reached, the summit, and each feat at Jade. */
export function titlesEarned(p: Profile): string[] {
  const lv = roadLevel(p.xp).level;
  const out = RANKS.filter((r) => r.from > 1 && lv >= r.from).map((r) => `rank:${r.id}`);
  if (lv >= ROAD_MAX) out.push('rank:legend');
  for (const s of featStates(p)) if (s.reached >= 4) out.push(`feat:${s.feat.id}`);
  return out;
}

export function titleLabel(key: string): string {
  if (key.startsWith('rank:')) return rankName(key.slice(5));
  if (key.startsWith('feat:')) return featName(key.slice(5));
  return '';
}

/** The title to show (only one you have earned). */
export function shownTitle(p: Profile): string {
  const t = progOf(p).title;
  return t && titlesEarned(p).includes(t) ? titleLabel(t) : '';
}
