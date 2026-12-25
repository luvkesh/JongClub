// The first visit: a short welcome over the room in three steps (language, look, how well you
// play), built from the style guide's option cards, that ends in Mei's first guided India hand,
// the placement test or the club. Shown once on a device, to a new player who arrives at Home with
// nothing else asked of the page: an invite, a mini-game link or a club link goes straight where it
// points. Skip (or Escape) keeps the defaults and never shows it again.

import { h } from './dom';
import { icon } from './icons';
import { LANGUAGES, lang, setLang, tr, type Lang } from '../i18n';
import { brandSvg } from '../brand';
import { lookChoices } from './lookField';
import { openPlacement } from './placement';
import type { App } from './app';
import { ONBOARDED_KEY, RESUME_KEY, read, ready, wantsWelcome, write } from './welcomeGate';
import './welcome.css';

export { ONBOARDED_KEY, wantsWelcome };

type Level = 'new' | 'basics' | 'often';

/** Opens the welcome when this visit wants it (or resumes it after the language reload). */
export function maybeWelcome(app: App, firstUrl: string) {
  const resume = Number(read(RESUME_KEY, 'session'));
  if (resume) {
    write(RESUME_KEY, null, 'session');
    if (!read(ONBOARDED_KEY) && ready(app)) showWelcome(app, resume);
    return;
  }
  if (!wantsWelcome(app, firstUrl)) return;
  // Let the room come up behind it first.
  window.setTimeout(() => ready(app) && !read(ONBOARDED_KEY) && showWelcome(app), 600);
}

export function showWelcome(app: App, start = 0) {
  const STEPS = 3;
  let step = Math.min(Math.max(0, start), STEPS - 1);
  let chosenLang: Lang = lang();
  let level: Level = 'new';
  const behind = [document.getElementById('shell'), document.getElementById('hud')].filter((x): x is HTMLElement => !!x);
  const back = document.activeElement instanceof HTMLElement ? document.activeElement : null;

  const steps = h('ol', { class: 'steps wl-steps' });
  const skip = h('button', { type: 'button', class: 'link wl-skip' }, tr('Skip'));
  const title = h('h2', { class: 'wl-title', id: 'wl-title' });
  const line = h('p', { class: 'lede wl-line' });
  const body = h('div', { class: 'wl-body' });
  const prev = h('button', { type: 'button', class: 'btn ghost wl-back' }, tr('Back'));
  const next = h('button', { type: 'button', class: 'btn primary wl-next' });
  const card = h(
    'div',
    { class: 'card welcome-card', tabindex: '-1' },
    h('div', { class: 'wl-top' }, steps, skip),
    h('div', { class: 'wl-crest', 'aria-hidden': 'true', html: brandSvg('mark') }),
    h('p', { class: 'eyebrow wl-eyebrow' }, tr('Welcome to JongClub')),
    title,
    line,
    body,
    h('div', { class: 'wl-foot' }, prev, next),
  );
  const root = h('div', { class: 'welcome', role: 'dialog', 'aria-modal': 'true', 'aria-labelledby': 'wl-title' }, card);

  const close = () => {
    document.removeEventListener('keydown', onKey, true);
    root.classList.add('leaving');
    for (const el of behind) el.inert = false;
    window.setTimeout(() => root.remove(), 260);
    if (back?.isConnected) back.focus({ preventScroll: true });
  };
  const finish = (go: Level | null) => {
    write(ONBOARDED_KEY, '1');
    close();
    const ctx = app.ctx();
    if (go === 'new') ctx.startGuided('india');
    else if (go === 'basics') openPlacement(ctx);
    // 'often' and Skip: the club's Home, as it is.
  };
  const onKey = (e: KeyboardEvent) => {
    if (e.key === 'Escape') {
      e.preventDefault();
      e.stopPropagation();
      finish(null);
    }
  };

  /** An option card; `on` says whether it is the chosen one. */
  const option = (t: string | Node, d: string | Node | null, on: boolean, pick: () => void, ico?: string, attrs: Record<string, string> = {}) => {
    const b = h('button', { type: 'button', class: 'choice', 'aria-pressed': String(on), ...attrs }, ico ? h('span', { class: 'choice-ico', html: icon(ico) }) : null, h('span', { class: 'choice-t' }, t), d ? h('span', { class: 'choice-d' }, d) : null);
    b.addEventListener('click', () => {
      for (const c of body.querySelectorAll('.choice')) c.setAttribute('aria-pressed', String(c === b));
      pick();
    });
    return b;
  };

  const paint = (first = false) => {
    steps.replaceChildren(...Array.from({ length: STEPS }, (_, i) => h('li', { class: i < step ? 'done' : i === step ? 'now' : '' })));
    steps.setAttribute('aria-label', tr('Step {n} of {total}', { n: step + 1, total: STEPS }));
    prev.hidden = step === 0;
    card.dataset.step = String(step);
    if (step === 0) {
      title.textContent = tr('Choose your language');
      line.textContent = tr('Menus and buttons change. Lessons and Mei’s voice stay in English.');
      body.replaceChildren(
        h(
          'div',
          { class: 'choice-grid wl-langs', role: 'group', 'aria-label': tr('Language') },
          // Each language in its own script, with its English name under it (English needs no second line).
          ...LANGUAGES.map((l) => option(h('span', { lang: l.id }, l.name), l.english === l.name ? null : h('span', { lang: 'en' }, l.english), l.id === chosenLang, () => (chosenLang = l.id), undefined, { 'data-lang': l.id })),
        ),
      );
      next.innerHTML = `<span>${tr('Next')}</span>${icon('arrowRight')}`;
    } else if (step === 1) {
      title.textContent = tr('Choose your look');
      line.textContent = tr('You can change it any time in Settings.');
      body.replaceChildren(lookChoices());
      next.innerHTML = `<span>${tr('Next')}</span>${icon('arrowRight')}`;
    } else {
      title.textContent = tr('How well do you play?');
      line.textContent = tr('We’ll start you in the right place.');
      body.replaceChildren(
        h(
          'div',
          { class: 'choice-grid wl-levels' },
          option(tr('Mahjong for the first time'), tr('Mei plays your first hand with you, one move at a time.'), level === 'new', () => (level = 'new'), 'hand-helping'),
          option(tr('I know the basics'), tr('A 2-minute placement skips what you already know.'), level === 'basics', () => (level = 'basics'), 'target'),
          option(tr('I play often'), tr('Straight to the club. Pick any table.'), level === 'often', () => (level = 'often'), 'tile'),
        ),
      );
      next.innerHTML = `<span>${tr('Let’s play')}</span>${icon('arrowRight')}`;
    }
    // On opening the card itself takes focus (no ring before anyone has touched anything); after
    // that, keyboard users land on the chosen option of each step.
    queueMicrotask(() => (first ? card : body.querySelector<HTMLElement>('.choice[aria-pressed="true"]') ?? next).focus({ preventScroll: true }));
  };

  skip.addEventListener('click', () => finish(null));
  prev.addEventListener('click', () => {
    step = Math.max(0, step - 1);
    paint();
  });
  next.addEventListener('click', () => {
    if (step === 0 && chosenLang !== lang()) {
      // The club reloads to change language; carry on at the next step afterwards.
      write(RESUME_KEY, '1', 'session');
      setLang(chosenLang);
      return;
    }
    if (step < STEPS - 1) {
      step++;
      paint();
      return;
    }
    finish(level);
  });

  for (const el of behind) el.inert = true;
  document.addEventListener('keydown', onKey, true);
  (document.getElementById('app') ?? document.body).append(root);
  paint(true);
}
