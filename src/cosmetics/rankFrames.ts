// Club Road rank frames: one earned-only portrait frame for each rank from Member
// to Dragon (see progression/clubRoad.ts). Never sold, never random, never read by
// the engine, the AI or the rating system.
//
// Only type imports from catalog.ts, so catalog.ts can spread this list into its
// own without an import cycle at run time.

import type { Cosmetic } from './catalog';
import { tr } from '../i18n';

/** Ring colours per rank: [outer, inner highlight, deep]. */
export const RANK_COLORS: Record<string, [string, string, string]> = {
  newcomer: ['#8a7a62', '#e8dcc4', '#3b3226'],
  member: ['#b87333', '#f0c9a0', '#5a3218'],
  regular: ['#b9bec4', '#f4f6f8', '#5c636b'],
  patron: ['#2a4f8a', '#cfe0ff', '#132544'],
  connoisseur: ['#6b3f8f', '#e3cdf5', '#2e1840'],
  elder: ['#9b1b30', '#f5c2c9', '#3d0912'],
  dragon: ['#d9b45c', '#bfe3cf', '#5a4321'],
};

/** The ranks with a frame, in order (Newcomer has none). */
export const FRAMED_RANKS = ['member', 'regular', 'patron', 'connoisseur', 'elder', 'dragon'];

export const RANK_FRAME_IDS: Record<string, string> = Object.fromEntries(FRAMED_RANKS.map((r) => [r, `frame-rank-${r}`]));

/** Frame id -> ring colours, for cosmetics/avatar.ts FRAMES. */
export const RANK_FRAME_RINGS: Record<string, [string, string, string]> = Object.fromEntries(FRAMED_RANKS.map((r) => [RANK_FRAME_IDS[r], RANK_COLORS[r]]));

/** How many stones a rank frame carries (1 for Member up to 6 for Dragon). */
export const rankFrameStones = (fid: string) => FRAMED_RANKS.indexOf(fid.replace('frame-rank-', '')) + 1;

const NAMES: Record<string, [string, string]> = {
  member: [tr('Member’s Copper'), tr('Copper and one garnet: you belong here.')],
  regular: [tr('Regular’s Silver'), tr('Bright silver with two stones, for a familiar face at the club.')],
  patron: [tr('Patron’s Sapphire'), tr('Sapphire enamel and three stones. The club knows your name.')],
  connoisseur: [tr('Connoisseur’s Amethyst'), tr('Amethyst enamel and four stones, for those who know every tile.')],
  elder: [tr('Elder’s Ruby'), tr('Ruby enamel and five stones. You have seen a thousand hands.')],
  dragon: [tr('Dragon’s Jade Crown'), tr('Gold and jade with six stones: the highest rank on the Club Road.')],
};

export const RANK_CATALOG: Cosmetic[] = FRAMED_RANKS.map((r) => ({
  id: RANK_FRAME_IDS[r],
  category: 'frame',
  name: NAMES[r][0],
  blurb: NAMES[r][1],
  price: 0,
  earnedBy: tr('Reach this rank on the Club Road'),
  swatch: RANK_COLORS[r],
}));
