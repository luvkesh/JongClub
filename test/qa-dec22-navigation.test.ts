import { describe, expect, it } from 'vitest';
import { asksForMini, miniFromLink } from '../src/minigames/deepLink';
import { isOrdinaryAiTable } from '../src/ui/lastTable';

describe('QA Dec 22 navigation: which games become your Play set-up and Quick Start table', () => {
  it('an ordinary AI or casual table counts', () => {
    expect(isOrdinaryAiTable({})).toBe(true);
    expect(isOrdinaryAiTable({ mode: 'ai' })).toBe(true);
    expect(isOrdinaryAiTable({ mode: 'casual' })).toBe(true);
  });

  it('a guided hand, lesson, daily, ranked, tournament or live game does not', () => {
    for (const opts of [{ tag: 'tutorial' }, { tag: 'lesson:basics' }, { tag: 'practice:passport' }, { mode: 'daily', tag: 'daily:fourWinds' }, { mode: 'ranked', tag: 'ranked:1500' }, { mode: 'tournament', tag: 'tournament' }, { link: {} }])
      expect(isOrdinaryAiTable(opts)).toBe(false);
  });
});

describe('QA Dec 22 navigation: a mini-game link to a game that does not exist', () => {
  it('still asks for the Mini-games hub', () => {
    expect(asksForMini('https://x.test/?mini=gone')).toBe(true);
    expect(asksForMini('https://x.test/#minigames/gone')).toBe(true);
    expect(asksForMini('https://x.test/#minigames')).toBe(false);
    expect(asksForMini('https://x.test/#play')).toBe(false);
    expect(asksForMini('https://x.test/?table=abcde')).toBe(false);
    expect(asksForMini('not a url')).toBe(false);
  });

  it('while miniFromLink finds no game for it (so the app needs asksForMini to land on the hub)', () => {
    const loc = { href: 'https://x.test/?mini=gone' };
    const g = globalThis as unknown as { location: unknown; history: unknown };
    const saved = [g.location, g.history];
    g.location = loc;
    g.history = { replaceState: (_s: unknown, _t: string, url: string) => (loc.href = new URL(url, loc.href).toString()) };
    try {
      expect(miniFromLink(() => false)).toBeNull();
    } finally {
      [g.location, g.history] = saved;
    }
  });
});
