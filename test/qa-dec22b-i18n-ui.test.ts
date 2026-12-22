// QA Dec 22 round 2 (i18n as rendered): strings that leaked English, Hindi ordinals,
// signed figures inside Arabic text, and names saved in the language they were won in.
// @ts-expect-error node:fs has no type declarations in this project
import { readFileSync } from 'node:fs';
import { afterEach, describe, expect, it } from 'vitest';
import { COLUMNS, tr, trn, useLang } from '../src/i18n';
import { TROPHIES, trophyName } from '../src/club/tournament';
import { VARIATIONS } from '../src/engine/rules';
import { sampleHand } from '../src/ui/variationCard';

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
    expect(read('i18n/rtl.css')).toContain("[dir='rtl'] :is(.num, .cs-pts, .sg-val b,");
  });
});

describe('replay timeline', () => {
  it('marks name themselves in the player’s language (they said win, call, mistake)', () => {
    const src = read('ui/replay.ts');
    expect(src).not.toContain('title: kind }');
    useLang('ja');
    expect(tr('Claim')).not.toBe('Claim');
  });

  it('marks mirror with the slider in Arabic, which Chromium runs right to left', () => {
    const css = read('i18n/rtl.css');
    expect(css).toContain("[dir='rtl'] .rp-marks { transform: scaleX(-1); }");
    expect(css).not.toMatch(/\.rp-marks \{ direction: ltr/);
  });
});

describe('settings tips', () => {
  it('the corner-label tip names the dragons as the tiles show them (RED, GREEN, WHITE)', async () => {
    const { DRAGON_INDEX } = await import('../src/render/tileAccess');
    expect(read('ui/screens/settings.ts')).toContain(`${DRAGON_INDEX[0]}, ${DRAGON_INDEX[1]} and ${DRAGON_INDEX[2]} for the dragons.`);
    for (const l of COLUMNS) {
      useLang(l);
      const tip = tr('A small number or letter in each tile’s corner, in the suit’s colour: 1 to 9, E S W N for the winds, RED, GREEN and WHITE for the dragons.');
      expect(tip, l).toContain('GREEN');
      expect(tip, l).not.toContain('R G W');
    }
  });
});

describe('variation card', () => {
  it('names the sets of its winning hand in the player’s language (India showed Chow, Pung)', () => {
    const india = VARIATIONS.find((v) => v.id === 'india')!.profile!;
    useLang('ar');
    const labels = sampleHand('india', india).map((g) => g.label);
    expect(labels).not.toContain('Chow');
    expect(labels).not.toContain('Pung');
    expect(read('ui/variationCard.ts')).toContain('const n = callWords(p);');
  });

  it('the Big Card pill’s tip is translated like the Small Card’s', () => {
    expect(read('ui/match.ts')).toContain("card-pill', title: tr(big.how)");
  });
});

describe('results standings in Arabic', () => {
  it('the place column grows to fit “المركز الأول” and its laurel instead of running into the name', () => {
    const css = read('ui/resultsLook.css');
    expect(css).toContain("[dir='rtl'] .results .standings li, [dir='rtl'] .results .standings li.me { grid-template-columns: minmax(104px, max-content) minmax(0, 1fr) auto; column-gap: 8px; }");
    expect(css).not.toMatch(/grid-template-columns: 104px /);
  });

  it('reward figures (+50 Jong Points, +50 JP toasts, mini-game pay) keep the plus in front', () => {
    expect(read('i18n/rtl.css')).toContain('.reward .v, .ec-toast b, .mini-pay-n, .placement-pts) { unicode-bidi: plaintext; }');
  });
});

describe('counts of one and two', () => {
  const ONE: [string, string, Record<string, number>?][] = [
    ['{n} tile left', '{n} tiles left'],
    ['{n} pair cleared', '{n} pairs cleared'],
    ['{n} board cleared', '{n} boards cleared'],
    ['{n} dig to spare', '{n} digs to spare'],
    ['{n} move to spare: +{b}', '{n} moves to spare: +{b}', { b: 40 }],
    ['{n} tile left (goal {t} or fewer)', '{n} tiles left (goal {t} or fewer)', { t: 3 }],
    ['{n} row cleared', '{n} rows cleared'],
    ['{n} monster beaten, {g} gold', '{n} monsters beaten, {g} gold', { g: 5 }],
  ];

  it('Hindi says 1 टाइल बाकी, not 1 टाइलें बाकी (the wall counter, mini-game results)', () => {
    useLang('hi');
    expect(trn(1, '{n} tile left', '{n} tiles left')).toBe('1 टाइल बाकी');
    expect(trn(9, '{n} tile left', '{n} tiles left')).toBe('9 टाइलें बाकी');
    for (const [one, other, p] of ONE) expect(trn(1, one, other, p), other).not.toBe(trn(5, one, other, p).replace('5', '1'));
  });

  it('Arabic counts 1, 2, 3 to 10 and 11 up with their own forms', () => {
    useLang('ar');
    expect(trn(1, '{n} tile left', '{n} tiles left')).toBe('باقي بلاطة واحدة');
    expect(trn(2, '{n} tile left', '{n} tiles left')).toBe('باقي بلاطتان');
    expect(trn(5, '{n} tile left', '{n} tiles left')).toBe('باقي 5 بلاطات');
    expect(trn(88, '{n} tile left', '{n} tiles left')).toBe('باقي 88 بلاطة');
    for (const [one, other, p] of ONE) for (const n of [1, 2, 5, 11]) expect(trn(n, one, other, p), `${other} ${n}`).not.toContain('{');
  });

  it('the call sites ask for the count, not a fixed plural', () => {
    expect(read('ui/match.ts')).toContain("trn(g.liveRemaining, '{n} tile left', '{n} tiles left')");
    expect(read('minigames/games/solitaire/session.ts')).toContain("trn(this.boards, '{n} board cleared', '{n} boards cleared')");
  });
});

describe('club server errors', () => {
  it('reach the player in their language, the server’s own messages included', () => {
    const src = read('net/api.ts');
    expect(src).toContain("tr('The club server can’t be reached. Check your connection and try again.')");
    expect(src).toContain('data.message ? tr(data.message)');
    for (const l of COLUMNS) {
      useLang(l);
      for (const k of ['The club server can’t be reached. Check your connection and try again.', 'Sign in first.', 'This club is full.', 'Too many attempts. Wait a minute and try again.']) expect(tr(k), `${l}: ${k}`).not.toBe(k);
    }
  });
});
