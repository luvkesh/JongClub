// The shared style guide (design/): one copy of each token, icon and component, kept lean.
import { describe, expect, test } from 'vitest';
import { readFileSync, readdirSync } from 'node:fs';
import { join } from 'node:path';
import { icon } from '../src/ui/icons';

const ROOT = join(__dirname, '..');
const tokens = readFileSync(join(ROOT, 'design/tokens.css'), 'utf8');
const ICONS = readdirSync(join(ROOT, 'design/icons')).filter((f) => f.endsWith('.svg'));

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
      const s = readFileSync(join(ROOT, 'design/icons', f), 'utf8');
      expect(s, f).not.toMatch(/<metadata|c2pa|<script/i);
      expect(s.length, f).toBeLessThan(1500);
      expect(s, f).toContain('viewBox="0 0 24 24"');
    }
  });

  test('every icon the game names in its code exists', () => {
    const files = new Set(ICONS.map((f) => f.slice(0, -4)));
    const walk = (d: string): string[] => readdirSync(d, { withFileTypes: true }).flatMap((e) => (e.isDirectory() ? walk(join(d, e.name)) : e.name.endsWith('.ts') ? [join(d, e.name)] : []));
    const missing = new Set<string>();
    for (const f of walk(join(ROOT, 'src'))) {
      const src = readFileSync(f, 'utf8');
      // only files that draw with the shared icon() (some screens have a local helper of the same name)
      if (!/import \{[^}]*\bicon\b[^}]*\} from '(\.\.\/)*(ui\/)?icons'|from '\.\/icons'/.test(src)) continue;
      for (const m of src.matchAll(/\bicon\('([a-zA-Z-]+)'/g)) {
        const kebab = m[1].replace(/[A-Z]/g, (c) => '-' + c.toLowerCase());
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
