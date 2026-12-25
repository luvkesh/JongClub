// Light and dark from one style guide: every colour in the game's CSS comes from design/tokens.css,
// the Look choice (src/ui/theme.ts) picks a theme, and the first-visit welcome (src/ui/welcome.ts)
// only greets a new player who arrives at Home.
import { afterEach, beforeEach, describe, expect, test, vi } from 'vitest';
// The project has no Node typings; vitest runs on Node.
// @ts-expect-error node:fs has no type declarations in this project
import { readFileSync, readdirSync } from 'node:fs';

const at = (p: string) => new URL(`../${p}`, import.meta.url);
const read = (u: URL): string => readFileSync(u, 'utf8');

function cssFiles(dir: string): string[] {
  type Entry = { name: string; isDirectory(): boolean };
  return (readdirSync(at(dir), { withFileTypes: true }) as Entry[]).flatMap((e) =>
    e.isDirectory() ? cssFiles(`${dir}${e.name}/`) : e.name.endsWith('.css') ? [`${dir}${e.name}`] : [],
  );
}

const NAMED =
  'white|black|red|green|blue|yellow|orange|purple|pink|gray|grey|silver|gold|ivory|beige|navy|teal|maroon|olive|lime|aqua|fuchsia|brown|tan|khaki|crimson|salmon|coral|tomato|wheat|linen|snow';
const LITERAL = new RegExp(String.raw`#[0-9a-fA-F]{3,8}\b|\brgba?\(\s*[0-9.]|\bhsla?\(\s*[0-9.]|\b(${NAMED})\b`);
/** Properties whose words are names, not colours. */
const WORDY = new Set(['font', 'font-family', 'content', 'animation', 'animation-name', 'transition', 'grid-template-areas', 'will-change', 'counter-reset', 'counter-increment', 'list-style', 'text-transform', 'font-feature-settings']);

/** Colour literals written straight onto a CSS property (custom properties and masks may hold them). */
export function looseColours(css: string): string[] {
  const text = css.replace(/\/\*[\s\S]*?\*\//g, (c) => '\n'.repeat(c.split('\n').length - 1));
  const out: string[] = [];
  for (const m of text.matchAll(/[^;{}]+/g)) {
    const decl = m[0];
    const colon = decl.indexOf(':');
    if (colon < 0) continue;
    const prop = decl.slice(0, colon).trim();
    if (!/^-?[a-zA-Z-]+$/.test(prop) || prop.startsWith('--') || prop.includes('mask') || WORDY.has(prop)) continue;
    const value = decl
      .slice(colon + 1)
      .replace(/url\([^)]*\)/g, '')
      .replace(/--[a-zA-Z0-9-]+/g, '')
      .replace(/"[^"]*"|'[^']*'/g, '');
    if (LITERAL.test(value)) out.push(`${prop}: ${value.trim().slice(0, 80)}`);
  }
  return out;
}

describe('one style guide', () => {
  test('the linter catches a loose colour and lets tokens and named materials through', () => {
    expect(looseColours('.a { color: #fff; }')).toHaveLength(1);
    expect(looseColours('.a { background: rgba(0, 0, 0, 0.4); }')).toHaveLength(1);
    expect(looseColours('.a { border-color: white; }')).toHaveLength(1);
    expect(looseColours('.a { color: var(--gold-hi); background: rgb(var(--red-rgb) / 0.2); }')).toEqual([]);
    expect(looseColours('.a { --ink-on-card: #2b1d10; color: var(--ink-on-card); }')).toEqual([]);
    expect(looseColours('.a:hover { color: var(--fg); } /* #fff in a comment */')).toEqual([]);
  });

  test('no colour is written straight into the game’s CSS: every one comes from design/tokens.css', () => {
    const files = [...cssFiles('src/'), 'design/components.css', 'design/ui.css'];
    expect(files.length).toBeGreaterThan(60);
    const loose = files.flatMap((f) => looseColours(read(at(f))).map((d) => `${f}: ${d}`));
    expect(loose).toEqual([]);
  });

  test('an element of the other theme takes that theme’s text colour', () => {
    // An inherited `color` would otherwise keep the outer theme's value inside a data-theme island.
    expect(read(at('design/ui.css'))).toMatch(/\[data-theme\]\s*\{\s*color:\s*var\(--fg\);?\s*\}/);
  });

  test('index.html picks the theme before the first paint with the same stored choice as theme.ts', async () => {
    const { THEME_KEY } = await import('../src/ui/theme');
    expect(read(at('index.html'))).toContain(`localStorage.getItem("${THEME_KEY}")`);
  });
});

/** A small page for theme.ts: <html>, a theme-color meta, storage, and the device's light/dark wish. */
function fakePage(deviceLight: boolean) {
  const store = new Map<string, string>();
  const meta = { name: 'theme-color', content: '#090d0b' };
  const root = { dataset: {} as Record<string, string>, classList: new Set<string>() };
  const events = new EventTarget();
  vi.stubGlobal('localStorage', {
    getItem: (k: string) => store.get(k) ?? null,
    setItem: (k: string, v: string) => void store.set(k, v),
    removeItem: (k: string) => void store.delete(k),
  });
  vi.stubGlobal('matchMedia', (q: string) => ({ matches: q.includes('light') ? deviceLight : false, addEventListener() {} }));
  vi.stubGlobal('document', {
    documentElement: { dataset: root.dataset, classList: { add: (c: string) => root.classList.add(c), remove: (c: string) => root.classList.delete(c), contains: (c: string) => root.classList.has(c) } },
    querySelector: (s: string) => (s.includes('theme-color') ? meta : null),
    head: { append() {} },
  });
  vi.stubGlobal('window', { dispatchEvent: (e: Event) => events.dispatchEvent(e), addEventListener: events.addEventListener.bind(events), removeEventListener: events.removeEventListener.bind(events), setTimeout: () => 0 });
  return { store, meta, root };
}

describe('the Look choice', () => {
  afterEach(() => vi.unstubAllGlobals());

  test('Match my device is the default and follows the device', async () => {
    const theme = await import('../src/ui/theme');
    let page = fakePage(true);
    expect(theme.themePref()).toBe('auto');
    expect(theme.applyTheme()).toBe('light');
    expect(page.root.dataset.theme).toBe('light');
    expect(page.meta.content).toBe('#f3eee4');
    vi.unstubAllGlobals();
    page = fakePage(false);
    expect(theme.applyTheme()).toBe('dark');
    expect(page.root.dataset.theme).toBe('dark');
    expect(page.meta.content).toBe('#090d0b');
  });

  test('a chosen look is kept, wins over the device, and Match my device forgets it', async () => {
    const theme = await import('../src/ui/theme');
    const page = fakePage(true);
    const seen: string[] = [];
    const stop = theme.onTheme((t) => seen.push(t));
    expect(theme.setThemePref('dark')).toBe('dark');
    expect(page.store.get(theme.THEME_KEY)).toBe('dark');
    expect(theme.themePref()).toBe('dark');
    expect(page.root.dataset.theme).toBe('dark');
    expect(theme.setThemePref('auto')).toBe('light');
    expect(page.store.has(theme.THEME_KEY)).toBe(false);
    expect(seen).toEqual(['dark', 'light']);
    stop();
  });

  test('a stored value it does not know falls back to the device', async () => {
    const theme = await import('../src/ui/theme');
    const page = fakePage(false);
    page.store.set(theme.THEME_KEY, 'sepia');
    expect(theme.themePref()).toBe('auto');
    expect(theme.resolveTheme()).toBe('dark');
  });
});

describe('the first-visit welcome', () => {
  const store = new Map<string, string>();
  beforeEach(() => {
    store.clear();
    vi.stubGlobal('localStorage', { getItem: (k: string) => store.get(k) ?? null, setItem: (k: string, v: string) => void store.set(k, v), removeItem: (k: string) => void store.delete(k) });
    vi.stubGlobal('document', { querySelector: () => null, documentElement: {} });
  });
  afterEach(() => vi.unstubAllGlobals());

  const app = (over: Record<string, unknown> = {}) =>
    ({ profile: { games: 0, lessonsDone: [] }, screen: 'home', match: null, replay: null, modal: { hidden: true }, ...over }) as never;
  const HOME = 'https://jongclub.chacklate.com/';

  test('greets a new player who arrives at Home', async () => {
    const { wantsWelcome } = await import('../src/ui/welcomeGate');
    expect(wantsWelcome(app(), HOME)).toBe(true);
    expect(wantsWelcome(app(), `${HOME}#home`)).toBe(true);
  });

  test('stays out of the way of links that ask for something', async () => {
    const { wantsWelcome } = await import('../src/ui/welcomeGate');
    for (const url of [`${HOME}?table=AB12`, `${HOME}?mini=tea`, `${HOME}?club=XYZ`, `${HOME}#learn`]) expect(wantsWelcome(app(), url), url).toBe(false);
    expect(wantsWelcome(app({ screen: 'learn' }), HOME)).toBe(false);
    expect(wantsWelcome(app({ modal: { hidden: false } }), HOME)).toBe(false);
  });

  test('shows once, and never to someone who has already played', async () => {
    const { wantsWelcome, ONBOARDED_KEY } = await import('../src/ui/welcomeGate');
    store.set(ONBOARDED_KEY, '1');
    expect(wantsWelcome(app(), HOME)).toBe(false);
    store.clear();
    expect(wantsWelcome(app({ profile: { games: 3, lessonsDone: [] } }), HOME)).toBe(false);
    expect(store.get(ONBOARDED_KEY)).toBe('1');
  });
});
