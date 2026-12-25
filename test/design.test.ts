// The shared style guide (design/): one copy of each token, icon and component, kept lean.
import { describe, expect, test } from 'vitest';
// The project has no Node typings; vitest runs on Node.
// @ts-expect-error node:fs has no type declarations in this project
import { readFileSync, readdirSync } from 'node:fs';
import { icon } from '../src/ui/icons';

const at = (p: string) => new URL(`../${p}`, import.meta.url);
const read = (u: URL): string => readFileSync(u, 'utf8');
const tokens = read(at('design/tokens.css'));
const ICONS: string[] = readdirSync(at('design/icons')).filter((f: string) => f.endsWith('.svg'));

/** The token file's four blocks (palette, dark roles, light roles, worked-out shades), by selector. */
function blocks(): Record<string, string> {
  const out: Record<string, string> = {};
  const css = tokens.replace(/\/\*[\s\S]*?\*\//g, '');
  for (const m of css.matchAll(/([^{}]+)\{([^{}]*)\}/g)) out[m[1].trim().replace(/\s+/g, ' ')] = m[2];
  return out;
}
const PALETTE = ':root';
const DARK = ":root, [data-theme='dark']";
const LIGHT = "[data-theme='light']";
const SHADES = ':root, [data-theme]';
const names = (block: string) => [...block.matchAll(/^\s*(--[a-z0-9-]+)\s*:/gm)].map((m) => m[1]);

describe('design tokens', () => {
  const b = blocks();

  test('the file has the palette, both themes and the worked-out shades, and nothing else', () => {
    expect(Object.keys(b).sort()).toEqual([PALETTE, SHADES, DARK, LIGHT].sort());
  });

  test('each token is defined once in its block', () => {
    for (const [sel, body] of Object.entries(b)) {
      const n = names(body);
      expect(n.filter((x, i) => n.indexOf(x) !== i), sel).toEqual([]);
    }
  });

  test('the dark and light themes give every role a value, and only roles', () => {
    const dark = names(b[DARK]).sort();
    const light = names(b[LIGHT]).sort();
    expect(dark.length).toBeGreaterThan(60);
    expect(light).toEqual(dark);
    // A fixed material (palette) is never also a role, or a theme could quietly repaint it.
    const palette = new Set(names(b[PALETTE]));
    expect(dark.filter((n) => palette.has(n))).toEqual([]);
    expect(names(b[SHADES]).filter((n) => palette.has(n) || dark.includes(n))).toEqual([]);
  });

  test('every channel token matches its colour, in each theme', () => {
    const hexes = (body: string) => Object.fromEntries([...body.matchAll(/^\s*--([a-z0-9-]+):\s*#([0-9a-f]{6})\s*;/gim)].map((m) => [m[1], m[2]]));
    const palette = hexes(b[PALETTE]);
    let count = 0;
    for (const sel of [PALETTE, DARK, LIGHT]) {
      const hex = { ...palette, ...hexes(b[sel]) };
      for (const [, name, r, g, bl] of b[sel].matchAll(/^\s*--([a-z0-9-]+)-rgb:\s*(\d+) (\d+) (\d+)\s*;/gm)) {
        const h = hex[name];
        if (!h) continue; // a channel with no hex twin (a shadow or glow tint)
        count++;
        expect([r, g, bl].map(Number), `${sel} --${name}-rgb`).toEqual([0, 2, 4].map((i) => parseInt(h.slice(i, i + 2), 16)));
      }
    }
    expect(count).toBeGreaterThan(30);
  });

  test('the browser bar colours in theme.ts and index.html are each theme’s page colour', () => {
    const bg = (sel: string) => /--bg:\s*(#[0-9a-f]{6})/i.exec(b[sel])?.[1];
    const themeTs = read(at('src/ui/theme.ts'));
    const page = read(at('index.html'));
    for (const [t, sel] of [['dark', DARK], ['light', LIGHT]] as const) {
      expect(themeTs, t).toContain(`${t}: '${bg(sel)}'`);
      expect(page.toLowerCase(), t).toContain(String(bg(sel)).toLowerCase());
    }
  });
});

describe('icons', () => {
  test('icon files are plain drawings: no embedded metadata, small enough to bundle', () => {
    for (const f of ICONS) {
      const s = read(at(`design/icons/${f}`));
      expect(s, f).not.toMatch(/<metadata|c2pa|<script/i);
      expect(s.length, f).toBeLessThan(1500);
      expect(s, f).toContain('viewBox="0 0 24 24"');
    }
  });

  test('every icon the game names in its code exists', () => {
    const files = new Set(ICONS.map((f) => f.slice(0, -4)));
    type Entry = { name: string; isDirectory(): boolean };
    const walk = (d: URL): URL[] =>
      (readdirSync(d, { withFileTypes: true }) as Entry[]).flatMap((e) =>
        e.isDirectory() ? walk(new URL(`${e.name}/`, d)) : e.name.endsWith('.ts') ? [new URL(e.name, d)] : [],
      );
    const missing = new Set<string>();
    for (const f of walk(at('src/'))) {
      const src = read(f);
      // only files that draw with the shared icon() (some screens have a local helper of the same name)
      if (!/import \{[^}]*\bicon\b[^}]*\} from '(\.\.\/)*(ui\/)?icons'|from '\.\/icons'/.test(src)) continue;
      for (const m of src.matchAll(/\bicon\('([a-zA-Z-]+)'/g)) {
        const kebab = m[1].replace(/[A-Z]/g, (c: string) => '-' + c.toLowerCase());
        if (!files.has(kebab)) missing.add(m[1]);
      }
    }
    expect([...missing]).toEqual([]);
  });

  test('a camelCase name finds its kebab-case file', () => {
    expect(icon('chevronDown')).toContain('<path');
    expect(icon('chevron-down')).toBe(icon('chevronDown'));
    expect(icon('chevronRight')).toContain('ico-fwd');
  });
});
