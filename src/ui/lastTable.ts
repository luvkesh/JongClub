// The table you last sat at with AI players: Quick Start on Home and Quick Play
// replay it, and the Play screen's set-up opens on it. Kept on this device.

import { DIFFICULTIES, PERSONALITIES } from '../ai/players';
import { getProfile, VARIATIONS } from '../engine/rules';
import { GAME_LENGTHS } from '../engine/rounds';
import type { TableConfig } from './match';
import { DEFAULT_TABLE, tableFor } from './screens/tables';
import { tr } from '../i18n';

const KEY = 'jongclub.lastTable.v1';

/** An ordinary AI table, the kind Quick Start replays and the Play set-up opens on: not a daily, lesson,
 *  guided, tournament, ranked or live game. */
export const isOrdinaryAiTable = (opts: { tag?: string; link?: unknown; mode?: string }) => !opts.tag && !opts.link && (!opts.mode || opts.mode === 'ai' || opts.mode === 'casual');

export function rememberTable(cfg: TableConfig) {
  try {
    localStorage.setItem(KEY, JSON.stringify(cfg));
  } catch {
    /* storage unavailable */
  }
}

/** Your last AI table, or the club's default one (India Rules, the user's choice); a rule set that has gone falls back to it too. */
export function lastTable(): TableConfig {
  try {
    const raw = localStorage.getItem(KEY);
    if (raw) {
      const saved: unknown = JSON.parse(raw);
      const cfg = { ...DEFAULT_TABLE, ...(saved && typeof saved === 'object' && !Array.isArray(saved) ? (saved as Partial<TableConfig>) : {}) };
      // A damaged field takes the default (an unknown opponent or level broke Quick Play for good).
      const d = DEFAULT_TABLE as unknown as Record<string, unknown>;
      const c = cfg as unknown as Record<string, unknown>;
      for (const k of Object.keys(d)) if (typeof c[k] !== typeof d[k] || (typeof d[k] === 'object' && (!c[k] || Array.isArray(c[k]) !== Array.isArray(d[k])))) c[k] = structuredClone(d[k]);
      if (!Object.prototype.hasOwnProperty.call(DIFFICULTIES, cfg.difficulty)) cfg.difficulty = DEFAULT_TABLE.difficulty;
      if (!cfg.personalities.every((x) => Object.prototype.hasOwnProperty.call(PERSONALITIES, x))) cfg.personalities = [...DEFAULT_TABLE.personalities];
      if (Object.values(cfg.houseRules).some((v) => typeof v !== 'string')) cfg.houseRules = Object.fromEntries(Object.entries(cfg.houseRules).filter(([, v]) => typeof v === 'string'));
      if (getProfile(cfg.variation) && Object.prototype.hasOwnProperty.call(GAME_LENGTHS, cfg.length)) return cfg;
    }
  } catch {
    /* storage unavailable or old data */
  }
  return structuredClone(tableFor('india'));
}

const FORMAT: Record<string, string> = { eastRound: tr('East only'), eastSouth: tr('East–South'), fullNews: tr('E–S–W–N') };

/** "Classic · East only": the rule set and format, for a card's second line. */
export function tableSummary(cfg: TableConfig): { rules: string; format: string; flag: string } {
  const v = VARIATIONS.find((x) => x.id === cfg.variation);
  return { rules: v ? tr(v.parent ? v.ruleset ?? v.short : v.short) : tr('Classic'), format: FORMAT[cfg.length] ?? tr(GAME_LENGTHS[cfg.length]?.label ?? ''), flag: v?.flag ?? '' };
}
