// Light and dark: the player's choice (Settings > General > Look) or the device's own.
// Both themes live in the style guide (design/tokens.css); this module only picks one by
// setting <html data-theme="light|dark">. index.html makes the same choice before the first
// paint, so a light-mode visitor never sees a dark flash while the club loads.

export type ThemePref = 'auto' | 'light' | 'dark';
export type Theme = 'light' | 'dark';

/** Stored on its own (not in the settings blob) so the inline script in index.html can read it. */
export const THEME_KEY = 'jongclub.theme.v1';
/** The colour the browser paints around the page (Android's bar, Safari's tab tint). */
const BAR: Record<Theme, string> = { dark: '#090d0b', light: '#f3eee4' };
const EVENT = 'jongclub:theme';

const media = (): MediaQueryList | null => {
  try {
    return typeof matchMedia === 'function' ? matchMedia('(prefers-color-scheme: light)') : null;
  } catch {
    return null;
  }
};

export function themePref(): ThemePref {
  try {
    const v = localStorage.getItem(THEME_KEY);
    if (v === 'light' || v === 'dark' || v === 'auto') return v;
  } catch {
    /* storage blocked: follow the device */
  }
  return 'auto';
}

/** The theme a choice comes to on this device right now. */
export function resolveTheme(pref: ThemePref = themePref()): Theme {
  if (pref !== 'auto') return pref;
  return media()?.matches ? 'light' : 'dark';
}

/** The theme on screen. */
export function currentTheme(): Theme {
  return document.documentElement.dataset.theme === 'light' ? 'light' : 'dark';
}

/** Puts a theme on the page: the tokens follow <html data-theme>, the browser's bar follows the page. */
export function applyTheme(pref: ThemePref = themePref()): Theme {
  const t = resolveTheme(pref);
  const root = document.documentElement;
  const was = root.dataset.theme;
  root.dataset.theme = t;
  let bar = document.querySelector<HTMLMetaElement>('meta[name="theme-color"]');
  if (!bar) {
    bar = document.createElement('meta');
    bar.name = 'theme-color';
    document.head.append(bar);
  }
  bar.content = BAR[t];
  if (was !== t) window.dispatchEvent(new CustomEvent<Theme>(EVENT, { detail: t }));
  return t;
}

export function setThemePref(pref: ThemePref): Theme {
  try {
    if (pref === 'auto') localStorage.removeItem(THEME_KEY);
    else localStorage.setItem(THEME_KEY, pref);
  } catch {
    /* not remembered: still applied for this visit */
  }
  // A quick cross-fade, unless the player asked for less motion.
  const root = document.documentElement;
  if (!matchMediaSafe('(prefers-reduced-motion: reduce)') && !root.classList.contains('a11y-reduce-motion')) {
    root.classList.add('theme-fade');
    window.setTimeout(() => root.classList.remove('theme-fade'), 420);
  }
  return applyTheme(pref);
}

/** Call fn with the new theme whenever it changes (a choice in Settings, or the device turning dark at dusk). */
export function onTheme(fn: (t: Theme) => void): () => void {
  const h = (e: Event) => fn((e as CustomEvent<Theme>).detail);
  window.addEventListener(EVENT, h);
  return () => window.removeEventListener(EVENT, h);
}

const matchMediaSafe = (q: string) => {
  try {
    return typeof matchMedia === 'function' && matchMedia(q).matches;
  } catch {
    return false;
  }
};

let watching = false;
/** Follow the device when the choice is 'auto' (most phones switch at sunset). */
export function watchSystemTheme() {
  if (watching) return;
  watching = true;
  const m = media();
  const follow = () => {
    if (themePref() === 'auto') applyTheme('auto');
  };
  if (m?.addEventListener) m.addEventListener('change', follow);
  else m?.addListener?.(follow);
}
