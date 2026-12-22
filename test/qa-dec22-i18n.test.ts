// QA Dec 22 (i18n): places, rank lines, Hindi plurals and the rule book's line names.
// @ts-expect-error node:fs has no type declarations in this project
import { readFileSync } from 'node:fs';
import { afterEach, describe, expect, it } from 'vitest';
import { COLUMNS, scoreLine, tr, trn, useLang } from '../src/i18n';
import { ordinal } from '../src/progression/profile';
import { ladderLine } from '../src/club/ladder';
import { VARIATIONS } from '../src/engine/rules';
import { guideFor } from '../src/ui/scoringGuideData';

afterEach(() => useLang('en'));

describe('ordinal places', () => {
  it('English says 21st, 22nd, 23rd and 11th to 13th', () => {
    useLang('en');
    expect([1, 2, 3, 4, 11, 12, 13, 21, 22, 23, 101, 111, 112].map(ordinal)).toEqual(['1st', '2nd', '3rd', '4th', '11th', '12th', '13th', '21st', '22nd', '23rd', '101st', '111th', '112th']);
  });

  it('Hindi names the first four places in words', () => {
    useLang('hi');
    expect([1, 2, 3, 4, 5].map(ordinal)).toEqual(['पहला', 'दूसरा', 'तीसरा', 'चौथा', '5वाँ']);
    useLang('ja');
    expect([1, 5].map(ordinal)).toEqual(['1位', '5位']);
  });

  it('a rank line never says its place word twice', () => {
    const doubled = /第\s*第|位位|名\s*位|المركز المركز|المرتبة المركز|في المركز المركز/;
    for (const l of COLUMNS) {
      useLang(l);
      for (const n of [1, 3, 7]) {
        const lines = [
          tr('You are {rank} of {n}. Points are each match’s result over the starting score, added up; a first place counts as a win.', { rank: ordinal(n), n: 9 }),
          tr('You are {rank} of {n}. Ratings only move in ranked games.', { rank: ordinal(n), n: 9 }),
          tr('I finished {place} of {total}.', { place: ordinal(n), total: 9 }),
          tr('I finished {place} of {total}, best hand {n} pts.', { place: ordinal(n), total: 9, n: 40 }),
          tr('{place} place', { place: ordinal(n) }),
          ladderLine(n, 9, 1200, String, ordinal),
        ];
        for (const s of lines) expect(s, `${l}: ${s}`).not.toMatch(doubled);
      }
    }
  });
});

describe('Hindi counts of one', () => {
  it('uses the singular for one tile, one person, one set', () => {
    useLang('hi');
    expect(trn(1, '{n} winning tile', '{n} winning tiles')).toBe('1 जीतने वाली टाइल');
    expect(trn(2, '{n} winning tile', '{n} winning tiles')).toBe('2 जीतने वाली टाइलें');
    expect(trn(1, '{n} useful tile', '{n} useful tiles')).toBe('1 काम की टाइल');
    expect(trn(1, '{n} person', '{n} people')).not.toContain('लोग');
    expect(trn(1, '{who} has {n} set showing.', '{who} has {n} sets showing.', { who: 'Ana' })).toBe('Ana का 1 सेट खुला है।');
    expect(trn(3, '{who} has {n} set showing.', '{who} has {n} sets showing.', { who: 'Ana' })).toBe('Ana के 3 सेट खुले हैं।');
    expect(trn(1, '{n} member is in the club. Host a table and they will see it here.', '{n} members are in the club. Host a table and they will see it here.')).toContain('सदस्य है।');
  });
});

describe('rule book line names', () => {
  it('draws each line through scoreLine(), so the names follow the language', () => {
    const src = readFileSync(new URL('../src/ui/scoringGuide.ts', import.meta.url), 'utf8') as string;
    expect(src).toContain("h('strong', {}, scoreLine(l.name))");
  });

  it('India Rules lines all have a name in every language', () => {
    const india = VARIATIONS.find((v) => v.id === 'india')!.profile!;
    for (const l of COLUMNS) {
      useLang(l);
      const names = guideFor(india).sections.flatMap((s) => s.lines.map((x) => x.name));
      expect(names.length).toBeGreaterThan(5);
      for (const n of names) expect(scoreLine(n), `${l}: ${n}`).not.toBe(n);
    }
  });
});
