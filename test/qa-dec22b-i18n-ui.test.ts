// QA Dec 22 round 2 (i18n as rendered): strings that leaked English, Hindi ordinals,
// signed figures inside Arabic text, and names saved in the language they were won in.
// @ts-expect-error node:fs has no type declarations in this project
import { readFileSync } from 'node:fs';
import { afterEach, describe, expect, it } from 'vitest';
import { COLUMNS, tr, useLang } from '../src/i18n';
import { TROPHIES, trophyName } from '../src/club/tournament';

afterEach(() => useLang('en'));
const read = (p: string) => readFileSync(new URL(`../src/${p}`, import.meta.url), 'utf8') as string;

describe('no English left in translated screens', () => {
  it('the drawn tile’s “new” badge is translated', () => {
    expect(read('ui/match.ts')).toContain("'aria-hidden': 'true' }, tr('new'))");
    for (const l of COLUMNS) {
      useLang(l);
      expect(tr('new'), l).not.toBe('new');
    }
  });

  it('the notice box’s button is translated (it said OK in every language)', () => {
    const src = read('ui/compete.ts');
    const modal = src.slice(src.indexOf('export function alertModal'));
    expect(modal.slice(0, modal.indexOf('\n}'))).not.toMatch(/\}, 'OK'\)/);
  });

  it('a trophy reads in the language on screen, not the one it was won in', () => {
    useLang('zh-Hans');
    const won = { id: TROPHIES[0].id, name: 'Quick Table Cup' };
    expect(trophyName(won)).toBe(TROPHIES[0].name);
    expect(trophyName({ id: 'gone', name: 'Old Cup' })).toBe('Old Cup');
    expect(read('ui/screens/profile.ts')).toContain('trophyName(t)');
    expect(read('ui/compete.ts')).toContain('trophyName(t)');
  });
});

describe('Hindi numbers read naturally', () => {
  it('never writes 1वें or 1वीं (a number with the 5th-and-up suffix)', () => {
    useLang('hi');
    const lines = [
      tr('You came closest to {passport}{with}: {state} after discard {n}.', { passport: 'P', with: '', state: 'S', n: 1 }),
      tr('{name} complete. You finished {rank} of {n}.', { name: 'X', rank: 1, n: 8 }),
      tr('{name}: you are {rank} of {n} after round {round}.', { name: 'X', rank: 2, n: 8, round: 1 }),
      tr('Round {n} · you are {rank} of {total}', { n: 1, rank: 3, total: 8 }),
    ];
    for (const s of lines) expect(s).not.toMatch(/[1-4](वें|वीं|वाँ)/);
  });
});

describe('signed figures in Arabic', () => {
  it('keep their sign in front inside a sentence (LTR isolate)', () => {
    useLang('ar');
    const s = tr('hand {a} · bank {b}', { a: '+1,200', b: '−300' });
    expect(s).toContain('\u2066+1,200\u2069');
    expect(s).toContain('\u2066−300\u2069');
    // A plain number or a word is left alone.
    expect(tr('{n} faan', { n: 3 })).not.toContain('\u2066');
    useLang('hi');
    expect(tr('hand {a} · bank {b}', { a: '+1,200', b: '−300' })).not.toContain('\u2066');
  });

  it('and on their own (score columns, rule book values)', () => {
    expect(read('i18n/rtl.css')).toMatch(/\[dir='rtl'\] :is\(\.num, \.cs-pts, \.sg-val b\) \{ unicode-bidi: plaintext; \}/);
  });
});
