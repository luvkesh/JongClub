import { describe, expect, it } from 'vitest';
import { ENVIRONMENTS } from '../src/cosmetics/catalog';
// The project has no Node typings; vitest runs on Node.
// @ts-expect-error node:child_process has no type declarations in this project
import { execFileSync } from 'node:child_process';
// @ts-expect-error node:fs has no type declarations in this project
import { existsSync, readdirSync, readFileSync } from 'node:fs';

// The marketing website (website/, built by website/src/build.py). Browser checks live in website/tools/qa-site.mjs.
const ROOT = new URL('../', import.meta.url);
const join = (base: URL, ...parts: string[]): URL => new URL(parts.join('/'), base); // base ends with '/'
const SITE = join(ROOT, 'website/');
const SRC = join(SITE, 'src/');
const read = (p: URL): string => readFileSync(p, 'utf8');

describe('website: every visible string is translated', () => {
  const en: string[] = JSON.parse(read(join(SRC, 'i18n', 'en.json')));
  for (const lang of ['zh-Hans', 'zh-Hant', 'ja', 'ar', 'hi']) {
    it(lang, () => {
      const d: Record<string, string> = JSON.parse(read(join(SRC, 'i18n', `${lang}.json`)));
      for (const f of readdirSync(join(SRC, 'i18n', 'parts/')).sort()) if (f.endsWith(`.${lang}.json`)) Object.assign(d, JSON.parse(read(join(SRC, 'i18n', 'parts', f))));
      // the footer's "Legal" label and the studio logo's alt text stayed English in every language
      expect(en.filter((s) => !d[s])).toEqual([]);
    });
  }
});

describe('website: links and files', () => {
  // Files the website build makes (git-ignored) are absent from a fresh clone: only a missing tracked file is a bug.
  const ignored = (rel: string) => { try { execFileSync('git', ['check-ignore', '-q', join(SITE, rel).pathname], { cwd: ROOT.pathname, stdio: 'ignore' }); return true; } catch { return false; } };
  const present = (rel: string) => existsSync(join(SITE, rel)) || ignored(rel);
  const local = (s: string) =>
    [...s.matchAll(/(?:src|href|poster|data-src)="([^"#][^"]*)"/g)].map((m) => m[1])
      .filter((u) => !/^(https?:|data:|mailto:|javascript:|\$\{)/.test(u))
      .map((u) => decodeURIComponent(u.split('?')[0]));
  for (const page of ['index.html', 'privacy.html', 'terms.html']) {
    it(`${page}: every local file it names exists`, () => {
      const s = read(join(SITE, page));
      expect(local(s).filter((u) => !present(u))).toEqual([]);
      const ids = new Set([...s.matchAll(/\sid="([^"]+)"/g)].map((m) => m[1]));
      expect([...s.matchAll(/href="#([^"]+)"/g)].map((m) => m[1]).filter((h) => h !== 'top' && !ids.has(h))).toEqual([]);
    });
    it(`${page}: has a canonical address`, () => {
      expect(read(join(SITE, page))).toMatch(/<link rel="canonical" href="https:\/\/chacklate\.com\/jongclub\/[a-z.]*">/);
    });
  }
  it('every mini-game deep link (?mini=) names a game the club registers', () => {
    const page = read(join(SITE, 'index.html'));
    const asked = new Set([...page.matchAll(/\?mini=([a-z0-9-]+)/g)].map((m) => m[1]));
    const dir = join(ROOT, 'src/minigames/games/');
    const reg = new Set<string>();
    for (const f of readdirSync(dir)) if (f.endsWith('.ts')) for (const m of read(join(dir, f)).matchAll(/registerMiniGame\(\{\s*id: '([a-z0-9-]+)'/g)) reg.add(m[1]);
    expect(asked.size).toBe(20);
    expect([...asked].filter((id) => !reg.has(id))).toEqual([]);
  });
  it('every voice-tour line has its recording and its section', () => {
    const lines: Record<string, unknown> = JSON.parse(read(join(SITE, 'tour', 'lines.json')));
    const page = read(join(SITE, 'index.html'));
    for (const k of Object.keys(lines)) {
      expect(present(`tour/mei-${k}.mp3`), k).toBe(true);
      expect(page.includes(k.startsWith('item-') ? `data-voice="${k}"` : `id="${k}"`), k).toBe(true);
    }
  });
});

describe('website: films and pictures for every screen', () => {
  const page = read(join(SITE, 'index.html'));
  const here = (rel: string) => existsSync(join(SITE, rel));
  it('the cuts for tablets and phones exist as well as the full ones', () => {
    const named = [
      ...[...page.matchAll(/data-src-(?:sm|phone)="([^"]+)"/g)].map((m) => m[1]),
      ...[...page.matchAll(/srcset="([^"]+)"/g)].flatMap((m) => m[1].split(',').map((u) => u.trim().split(' ')[0])),
    ];
    expect(named.length).toBeGreaterThan(20);
    expect(named.filter((u) => !here(u))).toEqual([]);
  });
  it('every room is one of the game\'s, and has its still, its orbit and its World Tour film in both sizes', () => {
    const rooms: string[] = JSON.parse(read(join(SRC, 'collection.json'))).envs.map((e: { id: string }) => e.id);
    const game = new Set(ENVIRONMENTS.map((e) => e.id));
    expect(rooms.filter((id) => !game.has(id))).toEqual([]);
    const tour: string[] = JSON.parse(page.match(/data-clips="([^"]+)"/)![1].replaceAll('&quot;', '"'));
    expect(tour.map((c) => c.replace('video/room-', '')).sort()).toEqual([...rooms].sort());
    const files = rooms.flatMap((id) => [`rooms/room-${id}-1800.jpg`, `video/orbit-${id}.mp4`, `video/room-${id}.mp4`, `video/room-${id}-720.mp4`, `video/room-${id}-poster.jpg`]);
    expect(files.filter((f) => !here(f))).toEqual([]);
  });
  it('phones get a hand filmed in the game\'s own phone layout, not a wide film with its sides cut off', () => {
    const fig = page.match(/<figure class="c-pl-shot">.*?<\/figure>/s)![0];
    expect(fig).toMatch(/<source media="\(max-width: 599px\)" srcset="shots\/play-phone\.jpg"/);
    expect(fig).toContain('data-src-phone="video/play-phone.mp4"');
  });
});

describe('website: Try a Hand script', () => {
  const js = read(join(SRC, 'parts', '20-tryhand.js'));
  const arr = (name: string) => JSON.parse(new RegExp(`const ${name} = (\\[[^;]*\\]);`).exec(js)![1]);
  const START: number[] = arr('START');
  const OPP: number[][] = arr('OPP');
  const TURNS = [...js.matchAll(/\{ draw: (\d+)(?:, discard: (\d+))?/g)].map((m) => ({ draw: +m[1], discard: m[2] === undefined ? null : +m[2] }));
  const lines = Object.fromEntries([...read(join(SRC, 'index.template.html')).matchAll(/<span data-k="([a-z0-9]+)">([^<]*)<\/span>/g)].map((m) => [m[1], m[2]]));

  it('plays out to a legal hand, and no opponent throws a tile the visitor could claim', () => {
    const h = START.slice();
    const count = Array(34).fill(0);
    for (const k of [...START, ...TURNS.map((t) => t.draw), ...OPP.flat()]) count[k]++;
    expect(count.every((n) => n <= 4)).toBe(true);
    TURNS.forEach((T, i) => {
      h.push(T.draw);
      if (T.discard === null) return;
      expect(h).toContain(T.discard);
      h.splice(h.indexOf(T.discard), 1);
      // after the visitor's discard, the three others throw: never a tile that would pung the visitor's pairs
      for (const k of OPP[i]) expect(h.filter((x) => x === k).length, `round ${i + 1} throws ${k}`).toBeLessThan(2);
    });
    expect(h.length).toBe(14);
    // the waits named by Mei's "ready" line: a 2 or a 5 of Bamboo (kinds 19 and 22); nobody throws them
    expect(lines.ready).toMatch(/2 or a 5 of Bamboo/);
    expect(OPP.flat()).not.toContain(19);
    expect(OPP.flat()).not.toContain(22);
    // every tile the hand shows has a spoken name
    for (const k of new Set(h)) expect(lines['k' + k], `name of ${k}`).toBeTruthy();
  });

  it('a run that was cancelled (Skip, Play again, Close) while a discard was flying does not speak over the new one', () => {
    // Before the fix, Mei said "The others take their turns." under the Mahjong! screen after Skip.
    expect(js).toMatch(/await toRiver\(0, T\.discard, from, fromW\);\s*(?:\/\/[^\n]*\n\s*)*if \(t !== tok\) return;\s*speak\(T\.after/);
  });
});

describe('website: header on 320px phones', () => {
  it('the phone padding for "Play now" is not overruled by a later rule', () => {
    const css = read(join(SITE, 'site.css'));
    const plain = css.lastIndexOf('.top .btn { min-height: 42px; padding: 0 22px; }');
    const phone = css.lastIndexOf('@media (max-width: 640px) { .top .btn { padding: 0 14px; } }');
    expect(plain).toBeGreaterThan(0);
    expect(phone).toBeGreaterThan(plain);
    expect(css).toMatch(/@media \(max-width: 359px\) \{ \.tools \{ gap: 4px; \}/);
  });
});
