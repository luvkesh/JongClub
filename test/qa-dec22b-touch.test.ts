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
