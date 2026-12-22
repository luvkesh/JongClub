import { describe, expect, it } from 'vitest';
// @ts-expect-error node:fs has no type declarations in this project
import { readFileSync } from 'node:fs';
import { ACADEMY_ORDER, OPTIONAL_LESSONS } from '../src/ui/academy';
import { academyComplete } from '../src/ui/screens/learn';

describe('QA Dec 22 round 2: learn', () => {
  it('Student of the Game needs every lesson on the path, the newer rulesets included', () => {
    const all = ACADEMY_ORDER.filter((l) => !OPTIONAL_LESSONS.includes(l));
    expect(academyComplete(all)).toBe(true);
    // The fifteen newer rulesets (Guangdong, Zung Jung, Beijing...) used to be left out of the check.
    for (const l of ['guangdong', 'zung-jung', 'beijing', 'wright-patterson']) expect(academyComplete(all.filter((x) => x !== l)), l).toBe(false);
    expect(academyComplete(all.filter((x) => x !== 'basics'))).toBe(false);
  });

  it('a lesson answer given just before leaving Learn is not read out on the next screen', () => {
    const src = readFileSync(new URL('../src/ui/academy.ts', import.meta.url), 'utf8');
    const timer = src.slice(src.indexOf("feedback.textContent = tr('Correct!')"), src.indexOf('} else {', src.indexOf("feedback.textContent = tr('Correct!')")));
    expect(timer).toMatch(/if \(!root\.isConnected\)/);
  });
});
