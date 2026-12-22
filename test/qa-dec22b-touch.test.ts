// QA Dec 22, round 2 (touch): phones and tablets with a finger, turning and Split View.
// Browser repro scripts: perf/qa2-b12-*.cjs.
import { describe, expect, it } from 'vitest';
// @ts-expect-error node:fs has no type declarations in this project
import { readFileSync } from 'node:fs';

const read = (p: string) => readFileSync(new URL(`../${p}`, import.meta.url), 'utf8');
const match = read('src/ui/match.ts');
const body = (name: string, src = match) => {
  const i = src.indexOf(`private ${name}(`);
  return src.slice(i, src.indexOf('\n  }\n', i));
};

describe('touch: moved cards after a resize', () => {
  it('a JongBot or Mei card moved by its grip is placed again on every resize, not only when the layout changes', () => {
    // Moved at Split View 678 wide, the card kept its pixel place when the window narrowed to 507
    // (both upright "phone" layouts) and ran off the right edge (perf/qa2-b12-repro.cjs).
    const arrange = body('arrange');
    const changedBlock = arrange.slice(arrange.indexOf('if (changed) {'), arrange.indexOf('\n    }\n', arrange.indexOf('if (changed) {')));
    expect(changedBlock).not.toMatch(/restoreCard/);
    expect(arrange).toMatch(/restoreCard\(e\.bot, `bot\.\$\{mode\}`\)/);
  });
});

describe('touch: hand tray drag', () => {
  it('a finger resting on a tray tile keeps hold of that tile when the tray redraws before the drag starts', () => {
    // An opponent's discard redrew the tray under a resting finger: the drag then moved a detached
    // button, so nothing followed the finger (and a short drag could drop the tile on its own copy).
    const render = body('renderTray');
    expect(render).toMatch(/this\.drag\.el = el/);
    expect(render).toMatch(/if \(!this\.table\.tray \|\| this\.spectator\) return void \(this\.drag = null\)/);
  });
});

describe('touch: long-press name plaques', () => {
  const tip = read('src/ui/tooltip.ts');
  it('the pointerdown that follows a finger’s pointerover does not cancel the long-press timer', () => {
    // Touch sends pointerover just before pointerdown, and pointerdown hid every tip: holding a
    // button never showed its name on a phone (perf/qa2-b12-tips.cjs).
    expect(tip).not.toMatch(/addEventListener\('pointerdown', hideTip, true\)/);
    expect(tip).toMatch(/e\.pointerType === 'touch' && owner && !el\?\.classList\.contains\('on'\) && tipOf\(e\.target as Element\) === owner \? undefined : hideTip\(\)/);
  });
  it('a quick tap never shows a plaque later, and the lift after a long press does not also press the button', () => {
    expect(tip).toMatch(/if \(!el\?\.classList\.contains\('on'\)\) hideTip\(\);/);
    expect(tip).toMatch(/byPress && el\?\.classList\.contains\('on'\)/);
    expect(tip).toMatch(/swallow = performance\.now\(\) \+ 700/);
    expect(tip).toMatch(/addEventListener\('pointercancel', \(e\) => e\.pointerType === 'touch' && hideTip\(\)\)/);
  });
});

describe('on-screen keyboards: Enter that confirms an IME word', () => {
  it('does not send the Ask Mei question or end the name edit half-typed', () => {
    // Japanese and Chinese keyboards press Enter to pick the word: the question went to Mei
    // (and the table name was saved) with the last word still unconverted.
    expect(read('src/ui/askMei.ts')).toMatch(/e\.key === 'Enter' && !e\.shiftKey && !e\.isComposing && e\.keyCode !== 229/);
    expect(read('src/ui/screens/profile.ts')).toMatch(/e\.key === 'Enter' && !e\.isComposing && e\.keyCode !== 229\) endEdit\(\)/);
  });
});

describe('tablets: iPad Split View and Safari toolbars', () => {
  it('the hand status row never reaches the right player’s plate at about 780px wide', () => {
    // The 320px floor ran "Sort: by suit" over Mei's plate at 778x820 (iPad Air landscape, 2/3 Split View).
    const css = read('src/ui/match.css');
    expect(css).toMatch(/\.hud \.bottom > \.status-row \{ max-width: min\(max\(320px, calc\(100vw - 2 \* \(var\(--gutter\) \+ 290px\)\)\), calc\(100vw - 2 \* var\(--gutter\) - 500px\)\); \}/);
  });
  it('the World Tour destination card fits the visible height with Safari’s bars showing', () => {
    expect(read('src/style.css')).toMatch(/\.destination \{[^}]*max-height: calc\(100dvh - 40px\)/);
  });
});
