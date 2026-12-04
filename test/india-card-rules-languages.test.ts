// Every Small Card and Big Card rule (what to collect, and the Big Cards' jokers) has a
// translation in each of the five other languages, so no printed card falls back to English.
import { afterAll, describe, expect, it } from 'vitest';
import { COLUMNS, tr, useLang, type Lang } from '../src/i18n';
import { SMALL_CARDS } from '../src/engine/rules/indiaCards';
import { BIG_CARDS } from '../src/engine/rules/indiaBig';

const texts = [...SMALL_CARDS.map((c) => c.how), ...BIG_CARDS.flatMap((c) => [c.how, c.jokersText])];

describe('India card rules in every language', () => {
  afterAll(() => useLang('en'));
  for (const lang of (COLUMNS as readonly Lang[]).filter((l) => l !== 'en')) {
    it(`${lang}: every card rule is translated`, () => {
      useLang(lang);
      const missing = texts.filter((t) => tr(t) === t);
      expect(missing).toEqual([]);
    });
  }
});
