import { describe, expect, it } from 'vitest';
import { applyMatch, levelOf, loadProfile, repairProfile, type MatchSummary, type Profile } from '../src/progression/profile';
import {
  FEATS, FEAT_JP, MINI_XP_DAILY, RANKS, ROAD_GIFTS, ROAD_MAX, claimAllLevels, claimFeat, claimLevel, featState, featsToClaim, gameXp,
  grantXp, levelCost, nearestFeat, onLevelUp, progOf, rewardAt, roadLevel, roadToClaim, shownTitle, streakBonus, titlesEarned, xpToLevel,
} from '../src/progression/clubRoad';
import { CATALOG, byId, type CosmeticCategory } from '../src/cosmetics/catalog';
import { FRAMES } from '../src/cosmetics/avatar';
import { RANK_FRAME_IDS } from '../src/cosmetics/rankFrames';
import { claimChallenge, econOf } from '../src/economy/economy';

const fresh = (): Profile => loadProfile();
const priceOf = (c: CosmeticCategory, id: string) => byId(c, id)?.price ?? 0;
const game = (o: Partial<MatchSummary> = {}): MatchSummary => ({ placement: 2, finalScore: 0, handsWon: 2, handsPlayed: 8, selfDraws: 0, bestHand: null, limitHand: false, fullNews: false, variation: 'india', lengthLabel: 'East', ranked: false, ...o });

describe('Club Road curve', () => {
  it('starts quick and never lowers a level saved under the old curve', () => {
    expect(levelCost(1)).toBe(200);
    expect(roadLevel(0).level).toBe(1);
    expect(roadLevel(200).level).toBe(2);
    expect(roadLevel(xpToLevel(10)).level).toBe(10);
    // The old curve: 400L + 100L^2 per level.
    const old = (xp: number) => {
      let l = 1, r = xp;
      while (r >= 400 * l + 100 * l * l) (r -= 400 * l + 100 * l * l), l++;
      return l;
    };
    for (const xp of [0, 499, 500, 5000, 46_500, 200_000, 1_000_000]) expect(roadLevel(xp).level).toBeGreaterThanOrEqual(old(xp));
    expect(levelOf(12345)).toEqual(roadLevel(12345));
  });
  it('keeps going past the top at a flat cost', () => {
    expect(levelCost(ROAD_MAX + 5)).toBe(levelCost(ROAD_MAX));
    expect(roadLevel(xpToLevel(ROAD_MAX) + levelCost(ROAD_MAX) * 3).level).toBe(ROAD_MAX + 3);
  });
});

describe('Club Road rewards', () => {
  it('pays something at every level from 2, with a frame and a title at each new rank', () => {
    expect(rewardAt(1)).toBeNull();
    for (let l = 2; l <= ROAD_MAX + 3; l++) {
      const r = rewardAt(l)!;
      expect(r).toBeTruthy();
      expect((r.jongPoints ?? 0) > 0 || !!r.cosmetic).toBe(true);
    }
    for (const rank of RANKS.filter((r) => r.from > 1)) {
      const r = rewardAt(rank.from)!;
      expect(r.kind).toBe('rank');
      expect(r.cosmetic?.id).toBe(RANK_FRAME_IDS[rank.id]);
    }
  });
  it('gives only pieces that exist, and rank frames are earned, never sold, and drawable', () => {
    for (const key of Object.values(ROAD_GIFTS)) {
      const [c, id] = key.split(':');
      expect(byId(c as CosmeticCategory, id), key).toBeTruthy();
    }
    for (const id of Object.values(RANK_FRAME_IDS)) {
      const c = CATALOG.find((x) => x.id === id)!;
      expect(c.price).toBe(0);
      expect(c.earnedBy).toBeTruthy();
      expect(FRAMES[id]).toBeTruthy();
    }
  });
  it('collects once, pays half price for a gift already owned, and puts on a new rank title', () => {
    const p = fresh();
    p.xp = xpToLevel(10);
    expect(roadToClaim(p)).toEqual([2, 3, 4, 5, 6, 7, 8, 9, 10]);
    p.owned.push('frame:frame-brass');
    const jp0 = p.jongPoints;
    const three = claimLevel(p, 3, priceOf)!;
    expect(three.jongPoints).toBe(250);
    expect(three.added).toBeUndefined();
    expect(claimLevel(p, 3, priceOf)).toBeNull();
    expect(claimLevel(p, 11, priceOf)).toBeNull();
    const all = claimAllLevels(p, priceOf);
    expect(all.map((c) => c.level)).toEqual([2, 4, 5, 6, 7, 8, 9, 10]);
    expect(p.owned).toContain('accessory:glasses');
    expect(p.owned).toContain(`frame:${RANK_FRAME_IDS.regular}`);
    expect(p.jongPoints).toBe(jp0 + three.jongPoints + all.reduce((a, c) => a + c.jongPoints, 0));
    expect(progOf(p).title).toBe('rank:regular');
    expect(shownTitle(p)).toBe('Regular');
    expect(titlesEarned(p)).toEqual(['rank:member', 'rank:regular']);
    expect(roadToClaim(p)).toEqual([]);
  });
});

describe('Club XP', () => {
  it('doubles the first game of the day and rewards a hot streak', () => {
    const p = fresh();
    const now = new Date('2026-12-25T10:00:00Z');
    expect(gameXp(p, 300, 0, now).total).toBe(600);
    expect(gameXp(p, 300, 0, now).total).toBe(300);
    expect(streakBonus(1)).toBe(0);
    expect(streakBonus(3)).toBeCloseTo(0.2);
    expect(streakBonus(20)).toBeCloseTo(0.5);
    expect(gameXp(p, 300, 3, now).total).toBe(360);
  });
  it('a finished game adds XP and lists it; a practice table adds none', () => {
    const p = fresh();
    const r = applyMatch(p, game({ placement: 1 }));
    expect(r.xp).toBeGreaterThan(0);
    expect(p.xp).toBe(r.xp);
    expect(r.xpLines[0].xp * 2).toBe(r.xp); // first game of the day
    const before = p.xp;
    const q = applyMatch(p, game({ practice: true }));
    expect(q.xp).toBe(0);
    expect(p.xp).toBe(before);
  });
  it('caps mini-game XP each day and tells listeners about level-ups', () => {
    const p = fresh();
    const seen: number[] = [];
    const off = onLevelUp((_, c) => seen.push(c.after));
    const day = new Date('2026-12-25T10:00:00Z');
    let total = 0;
    for (let i = 0; i < 20; i++) total += grantXp(p, 'mini', 40, day).added;
    expect(total).toBe(MINI_XP_DAILY);
    expect(progOf(p).mini).toBe(20);
    expect(grantXp(p, 'mini', 40, new Date('2026-12-26T10:00:00Z')).added).toBe(40);
    expect(seen).toEqual([2]);
    off();
  });
  it('weekly challenges pay club XP too', () => {
    const p = fresh();
    econOf(p);
    p.games += 10;
    p.gamesWon += 5;
    p.handsWon += 20;
    const xp0 = p.xp;
    for (const id of ['play5', 'win3', 'hands10']) claimChallenge(p, id);
    expect(p.xp).toBeGreaterThan(xp0);
  });
});

describe('Feats', () => {
  it('tiers climb, pay once, and the highest value is kept', () => {
    const p = fresh();
    p.games = 60;
    const games = FEATS.find((f) => f.id === 'games')!;
    expect(featState(p, games).reached).toBe(2);
    expect(featsToClaim(p).filter(([id]) => id === 'games')).toEqual([['games', 0], ['games', 1]]);
    const jp0 = p.jongPoints;
    expect(claimFeat(p, 'games')).toBe(FEAT_JP[0] + FEAT_JP[1]);
    expect(claimFeat(p, 'games')).toBe(0);
    expect(p.jongPoints).toBe(jp0 + FEAT_JP[0] + FEAT_JP[1]);
    p.games = 3; // a trimmed or odd save never takes progress back
    expect(featState(p, games).reached).toBe(2);
  });
  it('a game reports the feats it raised, and Jade gives a title', () => {
    const p = fresh();
    const r = applyMatch(p, game({ placement: 1, selfDraws: 1, limitHand: true }));
    expect(r.feats.map((f) => f.id)).toEqual(expect.arrayContaining(['wins', 'india', 'selfdraw', 'limit']));
    p.selfDrawWins = 500;
    expect(titlesEarned(p)).toContain('feat:selfdraw');
    expect(nearestFeat(p)).toBeTruthy();
  });
});

describe('saved state', () => {
  it('a broken prog object is repaired and survives a save round trip', () => {
    const p = repairProfile({ name: 'X', xp: 900, prog: { claimed: [2, 'x', 2, 1], feats: { games: 'a', wins: 1 }, run: 5, title: 7 } })!;
    const g = progOf(p);
    expect(g.claimed).toEqual([2]);
    expect(g.feats).toEqual({ wins: 1 });
    expect(g.title).toBe('');
    expect(g.run).toEqual({ day: '', n: 0, best: 0 });
    const back = repairProfile(JSON.parse(JSON.stringify(p)))!;
    expect(progOf(back).claimed).toEqual([2]);
  });
});
