// QA Dec 22 (layout): header and sub-tab regressions found at phone landscape, RTL and touch sizes.
import { describe, expect, it } from 'vitest';
// @ts-expect-error node:fs has no type declarations in this project
import { readFileSync } from 'node:fs';

const read = (p: string) => readFileSync(new URL(`../${p}`, import.meta.url), 'utf8');

describe('layout: phone header', () => {
  const tabbar = read('src/ui/tabbar.css');
  const landscape = tabbar.slice(tabbar.indexOf('ride in the header row'));

  it('landscape sub-tabs sit between the wordmark and the buttons instead of centring under the points pill', () => {
    // Centred at 50% with a 380px allowance, the 420px pill ran 53px under the Jong Points pill at 844x390
    // (and over the whole tool row in Arabic).
    expect(landscape).not.toMatch(/left:\s*50%/);
    expect(landscape).toMatch(/inset-inline-start:\s*calc\(var\(--gutter\) \+ 156px\)/);
    expect(landscape).toMatch(/inset-inline-end:\s*calc\(var\(--gutter\) \+ 300px\)/);
    // Below 840px there is no room for four sub-tabs between them, so they keep their own row.
    expect(landscape).toMatch(/\(min-width: 840px\)/);
  });

  it('right to left, the round buttons go to the far end of the header, away from the wordmark', () => {
    expect(read('src/i18n/rtl.css')).toMatch(/\[dir='rtl'\] \.topbar-tools \{ margin-left: 0; margin-right: auto; \}/);
  });

  it('34px header discs and sub-tab pills get 40px of touch', () => {
    const fs = read('src/ui/fullscreen.css');
    const phone = fs.slice(fs.indexOf('@media (max-width: 420px)'));
    expect(phone).toMatch(/\.topbar-tools > :is\(\.icon-btn, \.ec-pill-top\)::after \{ content: ''; position: absolute; inset: -4px -3px;/);
    expect(tabbar).toMatch(/\.subtabs-seg button::after \{ content: ''; position: absolute; inset: -4px -1px; \}/);
  });
});
