// QA Dec 22, round 2 (a11y): keyboard-only play and screen-reader support at the table and in menus.
import { afterEach, describe, expect, it } from 'vitest';
// @ts-expect-error node:fs has no type declarations in this project
import { readFileSync } from 'node:fs';
import { calmMotion, scrollMotion, setReduceMotionSetting } from '../src/render/tileAccess';
import { nextInCycle } from '../src/ui/sheetFocus';

const read = (p: string) => readFileSync(new URL(`../${p}`, import.meta.url), 'utf8') as string;

// dom.ts pulls in the tile-face canvas code, so its pure helper is checked by its source and a copy of its rule.
const dom = read('src/ui/dom.ts');

describe('arrow keys in radio groups and tab lists', () => {
  // The exported rule, evaluated from the source so the test runs without a DOM.
  const body = dom.slice(dom.indexOf('export function groupStep'), dom.indexOf('/**', dom.indexOf('export function groupStep')));
  const js = body.replace(/export function groupStep\(count: number, index: number, key: string, rtl = false\): number/, 'return function (count, index, key, rtl = false)');
  const groupStep = new Function(js)() as (n: number, i: number, k: string, rtl?: boolean) => number;

  it('moves to the next and previous choice, wrapping, and Home/End go to the ends', () => {
    expect(groupStep(3, 0, 'ArrowRight')).toBe(1);
    expect(groupStep(3, 2, 'ArrowRight')).toBe(0);
    expect(groupStep(3, 0, 'ArrowLeft')).toBe(2);
    expect(groupStep(3, 1, 'ArrowDown')).toBe(2);
    expect(groupStep(3, 1, 'ArrowUp')).toBe(0);
    expect(groupStep(4, 2, 'Home')).toBe(0);
    expect(groupStep(4, 1, 'End')).toBe(3);
    expect(groupStep(3, 1, 'a')).toBe(-1);
    expect(groupStep(0, 0, 'ArrowRight')).toBe(-1);
  });

  it('swaps the side arrows on right-to-left pages (Arabic)', () => {
    expect(groupStep(3, 0, 'ArrowLeft', true)).toBe(1);
    expect(groupStep(3, 0, 'ArrowRight', true)).toBe(2);
  });

  it('is wired once for the whole app, and leaves groups with their own handling alone', () => {
    // Settings' choices, Club filters, Learn's lesson types, the collection tabs... are role=radio/tab
    // buttons: before, arrow keys did nothing in any of them.
    expect(read('src/ui/app.ts')).toMatch(/wireGroupArrows\(\);/);
    expect(dom).toMatch(/if \(e\.defaultPrevented[^)]*\) return;/);
    // Moving focus only: Space or Enter picks, so an arrow never rebuilds a screen under the focus.
    const wire = dom.slice(dom.indexOf('export function wireGroupArrows'));
    expect(wire).not.toMatch(/\.click\(\)/);
  });
});

describe('table sheets keep keyboard focus', () => {
  it('Tab cycles inside a sheet and wraps both ways', () => {
    expect(nextInCycle(3, 2, false)).toBe(0);
    expect(nextInCycle(3, 0, true)).toBe(2);
    expect(nextInCycle(3, 1, false)).toBe(2);
    // Focus outside the sheet: Tab enters at the first control, Shift+Tab at the last.
    expect(nextInCycle(3, -1, false)).toBe(0);
    expect(nextInCycle(3, -1, true)).toBe(2);
    expect(nextInCycle(0, 0, false)).toBe(-1);
  });

  it('the match wires its sheet layer (Possibilities never moved focus in, so Escape could not close it)', () => {
    const m = read('src/ui/match.ts');
    expect(m).toMatch(/wireSheetFocus\(els\.sheet,/);
    const s = read('src/ui/sheetFocus.ts');
    expect(s).toMatch(/'aria-modal', 'true'/);
    // Focus goes back to the control that opened the sheet when it closes.
    expect(s).toMatch(/target\?\.focus\(/);
  });

  it('closing More options, the rule book or the calculator from the keyboard returns focus to its button', () => {
    const m = read('src/ui/match.ts');
    const more = m.slice(m.indexOf('private toggleMore('), m.indexOf('const touch = matchMedia', m.indexOf('private toggleMore(')));
    expect(more).toMatch(/const had = wrap\.contains\(document\.activeElement\)/);
    expect(more).toMatch(/if \(had && btn\.isConnected\) btn\.focus/);
    for (const f of ['src/ui/scoringGuide.ts', 'src/ui/scoreCalc.ts']) {
      const s = read(f);
      expect(s, f).toMatch(/const had = !show && this\.panel\.contains\(document\.activeElement\);/);
      expect(s, f).toMatch(/if \(had\) this\.button\.focus/);
    }
  });

  it('a sheet that focuses its own button as it opens still returns focus to the opener', () => {
    // showShortcuts/showCard/confirmLeave focus their button synchronously, before the observer runs.
    expect(read('src/ui/sheetFocus.ts')).toMatch(/addEventListener\('focusin', \(e\) => \{\s*const from = e\.relatedTarget;/);
  });

  it('Enter on the hand status (or a seat plate) opens it without also discarding the picked tile', () => {
    // The status line's own handler opens the calculator; the table's Enter then discarded the picked tile too.
    const m = read('src/ui/match.ts');
    const onKey = m.slice(m.indexOf('private onKey = (e: KeyboardEvent)'), m.indexOf('private showShortcuts()'));
    expect(onKey).toMatch(/if \(e\.defaultPrevented\) return;/);
    expect(onKey).toMatch(/tgt\.closest\('button, \[role="button"\]'\)/);
  });

  it('seat plates can be reached with Tab: focus shows the discards, Enter adds the score', () => {
    const m = read('src/ui/match.ts');
    const seats = m.slice(m.indexOf("Hover (or tap) a player's plate"), m.indexOf('this.table.tipNote ='));
    expect(seats).toMatch(/el\.tabIndex = 0;/);
    expect(seats).toMatch(/el\.setAttribute\('role', 'button'\)/);
    expect(seats).toMatch(/addEventListener\('focus', /);
    expect(seats).toMatch(/addEventListener\('blur', /);
  });

  it('a phone-tray tile picked from the keyboard keeps focus when the tray redraws', () => {
    const m = read('src/ui/match.ts');
    const tray = m.slice(m.indexOf('private renderTray()'), m.indexOf('private wireTrayDrag('));
    expect(tray).toMatch(/const had = this\.els\.tray\.contains\(document\.activeElement\)/);
    expect(tray).toMatch(/\.tray-tile\[data-id="\$\{had\}"\]`\)\?\.focus/);
  });
});

describe('screen readers hear turns and picks', () => {
  const m = read('src/ui/match.ts');
  it('a polite status region carries the table prompts', () => {
    expect(m).toMatch(/say: h\('div', \{ class: 'sr-say', role: 'status', 'aria-live': 'polite' \}\)/);
    expect(read('src/ui/match.css')).toMatch(/\.hud \.sr-say \{[^}]*clip: rect\(0 0 0 0\)/);
    // Every prompt goes there, even with Mei's voice off (it used to go only to the voice).
    const speak = m.slice(m.indexOf('  private speak(line: Spoken)'), m.indexOf('  private speak(line: Spoken)') + 300);
    expect(speak.indexOf('this.announce(text)')).toBeLessThan(speak.indexOf('narrator.speakAll'));
  });

  it('says it is your turn to draw, and names the tile you picked to discard', () => {
    const draw = m.slice(m.indexOf('private async manualDraw()'), m.indexOf('private async humanTurn()'));
    expect(draw).toMatch(/this\.announce\(`\$\{tr\('Your turn'\)\} · \$\{tr\('Draw a tile'\)\}/);
    expect(m).toMatch(/tr\('Discard \{tile\}', \{ tile: tileLabel\(tile\.kind\) \}\)\);\n\s*this\.announce\(discardBtn\.textContent/);
  });
});

describe('Reduce motion reaches scripted scrolls', () => {
  afterEach(() => setReduceMotionSetting(false));
  it('scrolls glide only when less motion is not asked for', () => {
    setReduceMotionSetting(false);
    expect(calmMotion()).toBe(false);
    expect(scrollMotion()).toBe('smooth');
    setReduceMotionSetting(true);
    expect(calmMotion()).toBe(true);
    expect(scrollMotion()).toBe('auto');
  });

  it('no screen hard-codes a smooth scroll (CSS scroll-behavior cannot stop scrollTo/scrollIntoView)', () => {
    for (const f of ['src/ui/askMei.ts', 'src/ui/screens/learn.ts', 'src/ui/app.ts', 'src/ui/screens/collection.ts', 'src/ui/screens/club.ts', 'src/ui/academy.ts']) {
      expect(read(f), f).not.toMatch(/behavior: 'smooth'/);
    }
    // The academy card's height glide followed only the device setting, not the one in Settings.
    expect(read('src/ui/academy.ts')).not.toMatch(/!matchMedia\('\(prefers-reduced-motion: reduce\)'\)\.matches\) \{/);
  });
});

describe('lesson pictures that move', () => {
  const v = read('src/ui/lessonVisuals.ts');
  it('the filmed clip does not autoplay with Reduce motion (it looped forever regardless)', () => {
    expect(v).toMatch(/autoplay: !reduced\(\)/);
    expect(v).toMatch(/if \(!reduced\(\)\) window\.setTimeout\(\(\) => v\.isConnected && v\.paused/);
  });
  it('demos and clips can be paused from the keyboard, not only by a tap', () => {
    expect(v).toMatch(/function playToggleKeys\(el: HTMLElement\) \{\s*el\.tabIndex = 0;/);
    expect(v).toMatch(/playToggleKeys\(wrap\);/);
    expect(v).toMatch(/playToggleKeys\(v\);/);
  });
});

describe("Mei's guide at the table", () => {
  it('a long line clipped in the dock can be opened from the keyboard', () => {
    const c = read('src/ui/coach.ts');
    expect(c).toMatch(/this\.text\.tabIndex = 0;/);
    expect(c).toMatch(/this\.text\.addEventListener\('keydown'/);
  });
});
