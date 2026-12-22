// Deep retest of 2026-12-11 (after the style guide, online play, full screen and dice changes).

// @ts-expect-error node:fs has no type declarations in this project
import { readFileSync, readdirSync, statSync } from 'node:fs';
// @ts-expect-error node:path has no type declarations in this project
import { join } from 'node:path';
import { describe, expect, it } from 'vitest';
import { distinctNames } from '../src/net/session';

const read = (p: string) => readFileSync(new URL(`../${p}`, import.meta.url), 'utf8');
const files = (dir: string, ext: RegExp): string[] =>
  readdirSync(new URL(`../${dir}`, import.meta.url)).flatMap((n: string) => {
    const p = join(dir, n);
    return statSync(new URL(`../${p}`, import.meta.url)).isDirectory() ? files(p, ext) : ext.test(n) ? [p] : [];
  });

describe('live table names', () => {
  it('the waiting room numbers repeated names the way the game will ("Guest", "Guest 2")', () => {
    expect(distinctNames(['Guest', 'Guest', null, 'Asha', 'Guest'])).toEqual(['Guest', 'Guest 2', '', 'Asha', 'Guest 3']);
    expect(read('src/ui/live.ts')).toMatch(/distinctNames\(seating\.map/);
  });
});

describe('live table opening', () => {
  it('Roll and Continue press themselves at live tables, so nobody holds the table at the opening', () => {
    expect(read('src/ui/match.ts')).toMatch(/autoPressS: this\.opts\.link \? LIVE_OPENING_S : undefined/);
    const op = read('src/ui/opening.ts');
    expect(op).toMatch(/if \(ctx\.autoPressS\)/);
    expect(op).toMatch(/window\.clearInterval\(auto\)/);
  });

  it('a player cut off and back in time gets the seat back at the next hand without being asked', () => {
    expect(read('src/ui/live.ts')).toMatch(/rejoinSeat\(host, s, mine, Date\.now\(\) - lastCutOff > RECONNECT_GIVE_UP_MS\)/);
  });
});

describe('table overlaps', () => {
  it('the camera hint waits while a toast shows', () => {
    expect(read('src/ui/viewControls.ts')).toMatch(/\.opening, \.hud \.toast\.show/);
  });
  it('a plate showing a phrase or tea bubble rises above the bottom band', () => {
    expect(read('src/ui/etiquette.css')).toMatch(/\.hud \.seat:has\(> \.phrase-bubble\) \{ z-index: 21; \}/);
  });
});

describe('style guide tokens', () => {
  const css = files('src', /\.(css|ts)$/).map((p) => [p, read(p)] as const);
  it('no CSS uses the names the style guide retired (--inscr, --display, --brass, --serif)', () => {
    const old = css.filter(([, t]) => /var\(--(inscr|display|brass[a-z-]*|serif)\s*[,)]/.test(t)).map(([p]) => p);
    expect(old).toEqual([]);
  });
  it('no variable falls back to itself', () => {
    const self = css.filter(([, t]) => /var\((--[a-z0-9-]+), var\(\1\)\)/.test(t)).map(([p]) => p);
    expect(self).toEqual([]);
  });
});
