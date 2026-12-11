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

describe('design tokens', () => {
  test('every channel token matches its colour', () => {
    const hex = Object.fromEntries([...tokens.matchAll(/^\s*--([a-z0-9-]+):\s*#([0-9a-f]{6})\s*;/gim)].map((m) => [m[1], m[2]]));
    const channels = [...tokens.matchAll(/^\s*--([a-z0-9-]+)-rgb:\s*(\d+) (\d+) (\d+)\s*;/gm)];
    expect(channels.length).toBeGreaterThan(10);
    for (const [, name, r, g, b] of channels) {
      const h = hex[name];
      expect(h, `--${name}`).toBeTruthy();
      expect([r, g, b].map(Number), `--${name}-rgb`).toEqual([0, 2, 4].map((i) => parseInt(h.slice(i, i + 2), 16)));
    }
  });

  test('each token is defined once', () => {
    const names = [...tokens.matchAll(/^\s*(--[a-z0-9-]+):/gm)].map((m) => m[1]);
    expect(names.filter((n, i) => names.indexOf(n) !== i)).toEqual([]);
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
