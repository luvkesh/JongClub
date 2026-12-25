// The look: Match my device, Light or Dark, as three option cards with a small picture of each
// theme (drawn from the style guide itself: each picture is an island of its own theme). Used in
// Settings › General and in the first-visit welcome. A tap applies the choice at once.

import { h } from './dom';
import { icon } from './icons';
import { tr } from '../i18n';
import { onTheme, setThemePref, themePref, type ThemePref } from './theme';
import './look.css';

/** A little page in one theme: the bar, a heading with its gold rule, two cards and a gold button. */
function pane(theme: 'light' | 'dark'): HTMLElement {
  return h(
    'span',
    { class: 'look-pane', 'data-theme': theme },
    h('i', { class: 'la-bar' }),
    h('i', { class: 'la-title' }),
    h('i', { class: 'la-rule' }),
    h('i', { class: 'la-card' }),
    h('i', { class: 'la-card la-card-2' }, h('i', { class: 'la-btn' })),
  );
}

const OPTIONS: { id: ThemePref; ico: string; name: () => string; line: () => string }[] = [
  { id: 'auto', ico: 'monitor-smartphone', name: () => tr('Match my device'), line: () => tr('Follows your phone or computer.') },
  { id: 'light', ico: 'sun', name: () => tr('Light'), line: () => tr('Ivory paper and bronze, for daylight.') },
  { id: 'dark', ico: 'moon', name: () => tr('Dark'), line: () => tr('Black lacquer and gold, the club at night.') },
];

/** The three cards. `onPick` hears each choice after it is applied. */
export function lookChoices(onPick?: (pref: ThemePref) => void): HTMLElement {
  const grid = h('div', { class: 'choice-grid look-grid', role: 'group', 'aria-label': tr('Look') });
  const cards = OPTIONS.map((o) => {
    const art = h('span', { class: `choice-art look-art look-${o.id}`, 'aria-hidden': 'true' }, ...(o.id === 'auto' ? [pane('dark'), pane('light')] : [pane(o.id)]));
    const b = h(
      'button',
      { type: 'button', class: 'choice look-choice', 'data-pref': o.id, 'aria-pressed': 'false' },
      art,
      h('span', { class: 'look-name' }, h('span', { class: 'choice-ico', html: icon(o.ico) }), h('span', { class: 'choice-t' }, o.name())),
      h('span', { class: 'choice-d' }, o.line()),
    );
    b.addEventListener('click', () => {
      setThemePref(o.id);
      mark();
      onPick?.(o.id);
    });
    return b;
  });
  const mark = () => {
    const now = themePref();
    for (const c of cards) c.setAttribute('aria-pressed', String(c.dataset.pref === now));
  };
  mark();
  grid.append(...cards);
  // Another tab, or the welcome, may change it while this is open.
  const off = onTheme(() => (grid.isConnected ? mark() : off()));
  return grid;
}

/** Settings row: the label, then the cards. */
export function lookField(): HTMLElement {
  return h('div', { class: 'field look-field' }, h('span', { class: 'look-label' }, tr('Look')), lookChoices());
}
