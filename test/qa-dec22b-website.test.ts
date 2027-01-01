import { describe, expect, it } from 'vitest';
import { CATALOGUE } from '../src/club/catalogue';
import { CATALOG, TILE_SETS, type CosmeticCategory } from '../src/cosmetics/catalog';
import { MORE, STEPS } from '../website/src/live/lesson';
// The project has no Node typings; vitest runs on Node.
// @ts-expect-error node:child_process has no type declarations in this project
import { execFileSync } from 'node:child_process';
// @ts-expect-error node:crypto has no type declarations in this project
import { createHash } from 'node:crypto';
// @ts-expect-error node:fs has no type declarations in this project
import { existsSync, readdirSync, readFileSync } from 'node:fs';

// The website (website/, built by website/src/build.py). What needs a browser is checked by website/tools/qa-site.mjs.
const ROOT = new URL('../', import.meta.url);
const join = (base: URL, ...parts: string[]): URL => new URL(parts.join('/'), base); // base ends with '/'
const SITE = join(ROOT, 'website/');
const SRC = join(SITE, 'src/');
const read = (p: URL): string => readFileSync(p, 'utf8');
const json = (...at: string[]) => JSON.parse(read(join(SRC, ...at)));
const page = read(join(SITE, 'index.html'));
const all = (re: RegExp, s = page): string[] => [...s.matchAll(re)].map((m) => m[1]);
const html = (s: string) => s.replace(/&#x27;/g, "'").replace(/&amp;/g, '&');
// Files the build makes (git-ignored) are absent from a fresh clone: only a missing tracked file is a bug.
const ignored = (rel: string) => { try { execFileSync('git', ['check-ignore', '-q', join(SITE, rel).pathname], { cwd: ROOT.pathname, stdio: 'ignore' }); return true; } catch { return false; } };
const here = (rel: string) => existsSync(join(SITE, rel));

describe('website: every visible string is translated', () => {
  const en: string[] = json('i18n', 'en.json');
  const numbered = all(/ data-num>(.*?)<\/h2>/g).map((h) => h.replace(/<\/?b>/g, ''));
  for (const lang of ['zh-Hans', 'zh-Hant', 'ja', 'ar', 'hi']) {
    it(lang, () => {
      const d: Record<string, string> = json('i18n', `${lang}.json`);
      expect(en.filter((s) => !d[s])).toEqual([]);
      expect(Object.keys(d).filter((s) => !en.includes(s)), 'words the page no longer says').toEqual([]);
      // a number in a headline is the same number in every language
      expect(numbered.length).toBe(6);
      for (const s of numbered) expect(d[s].match(/\d+/g), s).toEqual(s.match(/\d+/g));
    });
  }
});

describe('website: links and files', () => {
  const local = (s: string) =>
    all(/(?:src|href|poster|srcset|data-(?:up|wide|rest)(?:-light|-big|-wide)?)="([^"#][^"]*)"/g, s)
      .filter((u) => !/^(https?:|data:|mailto:|\$\{)/.test(u))
      .map(decodeURIComponent);
  for (const f of ['index.html', 'privacy.html', 'terms.html']) {
    it(`${f}: every local file it names exists, and its address carries the version of the file as it is now`, () => {
      const s = read(join(SITE, f));
      const named = local(s).map((u) => u.split('?v='));
      expect(named.map(([u]) => u).filter((u) => !here(u) && !ignored(u))).toEqual([]);
      const old = named.filter(([u, v]) => v && here(u) && createHash('sha256').update(readFileSync(join(SITE, u))).digest('hex').slice(0, 8) !== v);
      expect(old, 'run python3 website/src/build.py').toEqual([]);
      const ids = new Set(all(/\sid="([^"]+)"/g, s));
      expect(all(/href="#([^"]+)"/g, s).filter((h) => !ids.has(h))).toEqual([]);
    });
    it(`${f}: has a canonical address`, () => {
      expect(read(join(SITE, f))).toMatch(/<link rel="canonical" href="https:\/\/chacklate\.com\/jongclub\/[a-z.]*">/);
    });
  }
  it('every mini-game deep link (?mini=) names a game the club registers', () => {
    const asked = new Set(all(/\?mini=([a-z0-9-]+)/g));
    const dir = join(ROOT, 'src/minigames/games/');
    const reg = new Set<string>();
    for (const f of readdirSync(dir)) if (f.endsWith('.ts')) for (const m of read(join(dir, f)).matchAll(/registerMiniGame\(\{\s*id: '([a-z0-9-]+)'/g)) reg.add(m[1]);
    expect(asked.size).toBe(20);
    expect([...asked].filter((id) => !reg.has(id))).toEqual([]);
  });
});

describe('website: what it says is what the game has', () => {
  const headline = (re: RegExp) => +re.exec(page.replace(/<\/?b>/g, ''))![1];
  const game = (category: CosmeticCategory) => Object.fromEntries(CATALOG.filter((c) => c.category === category).map((c) => [c.id, c.name]));
  it('the names of the rooms and the tile sets are the game\'s own', () => {
    expect(json('names.json')).toEqual({ tiles: game('tileSet'), rooms: game('environment') });
  });
  it('13 rooms: each in the opening and on a card of its own', () => {
    const rooms = game('environment');
    expect(headline(/>(\d+) rooms</)).toBe(Object.keys(rooms).length);
    expect(all(/<i data-room="([^"]+)"/g).map(html).sort()).toEqual(Object.values(rooms).sort());
    expect(all(/data-up="rooms\/up-([a-z-]+)\.mp4/g).sort()).toEqual(Object.keys(rooms).sort());
  });
  it('22 tile sets: each on the turntable with its picture', () => {
    const ids = Object.keys(game('tileSet')).sort();
    expect(Object.keys(json('stages.json')).sort()).toEqual(ids);
    expect(headline(/>(\d+) tile sets</)).toBe(ids.length);
    expect(all(/class="chip"[^>]* data-set="([^"]+)"/g).sort()).toEqual(ids);
    expect(ids.filter((id) => !here(`assets/sets/${id}.webp`))).toEqual([]);
  });
  it('31 ways to play: as many as the club\'s catalogue, India Rules first', () => {
    const list = all(/<li>(<img src="assets\/flags\/.*?)<\/li>/gs);
    expect(list.length).toBe(CATALOGUE.filter((c) => c.status === 'playable').length);
    expect(headline(/>(\d+) ways to play</)).toBe(list.length);
    expect(list[0]).toContain('India Rules');
    expect(page.match(/class="way">.*?<\/span><\/span>/)![0]).toContain('India Rules');
  });
});

describe('website: films', () => {
  const films = all(/(<div class="film".*?<\/div>)/gs);
  it('each has its still, a light copy for slow lines and a sharper one for large screens', () => {
    expect(films.length).toBe(4 + 13);
    for (const f of films) {
      const at = (k: string) => f.match(new RegExp(`data-${k}="([^"?]+)`))?.[1];
      const up = at('up')!, stills = [...all(/<img src="([^"?]+)/g, f), ...all(/srcset="([^"?]+)/g, f)];
      expect(stills).toContain(up.replace('.mp4', '.webp'));
      if (at('wide')) expect(stills).toContain(at('wide')!.replace('.mp4', '.webp'));
      if (!/data-deck/.test(f)) for (const k of ['up', 'wide']) for (const [more, size] of [['light', 720], ['big', 1440]]) expect(at(`${k}-${more}`), `${up}: ${k}`).toBe(at(k)?.replace('.mp4', `-${size}.mp4`));
    }
  });
  it('a screen held upright and a wide one each get a film of their own shape', () => {
    for (const f of films.filter((x) => !/data-deck/.test(x))) expect(f).toMatch(/data-up="video\/([a-z]+)-up\.mp4[^"]*".* data-wide="video\/\1-wide\.mp4/);
  });
});

describe('website: sound', () => {
  const lines: Record<string, string> = json('tour.json');
  it('Mei has a line for each picture, one breath long, and its recording', () => {
    const pictures = all(/<section[^>]* id="([^"]+)"/g);
    expect(Object.keys(lines).sort()).toEqual([...pictures, 'won'].sort());
    for (const [k, t] of Object.entries(lines)) {
      expect(t.split(' ').length, t).toBeLessThanOrEqual(15);
      expect(page).toContain(`"tour/mei-${k}.mp3?v=`);
    }
  });
  it('each tile set sounds like what it is made of in the game', () => {
    const made = Object.fromEntries(TILE_SETS.map((t) => [t.id, t.material]));
    expect(Object.fromEntries(Object.entries(json('stages.json') as Record<string, { sound: string }>).map(([k, s]) => [k, s.sound]))).toEqual(made);
    for (const m of new Set(Object.values(made))) expect(here(`assets/live/sounds/${m}.mp3`), m).toBe(true);
  });
});

describe('website: the hand that is won in three taps', () => {
  const suit = (k: number) => (k < 27 ? Math.floor(k / 9) : -1);
  const makes = (t: readonly number[]) => {
    const [a, b, c] = [...t].sort((x, y) => x - y);
    return t.length === 2 ? a === b : (a === b && b === c) || (suit(a) >= 0 && suit(a) === suit(c) && b === a + 1 && c === a + 2);
  };
  it('one of the three tiles belongs at each step, and only one', () => {
    for (const s of STEPS) {
      expect(s.offer.filter((k) => makes([...s.have, k]))).toEqual([s.want]);
      expect(new Set(s.offer).size).toBe(3);
    }
  });
  it('the hand is whole: four sets and a pair, and never five of a tile', () => {
    const sets = [...STEPS.map((s) => [...s.have, s.want]), ...MORE];
    expect(sets.every(makes)).toBe(true);
    expect(sets.map((s) => s.length).sort()).toEqual([2, 3, 3, 3, 3]);
    const used = [...STEPS.flatMap((s) => [...s.have, ...s.offer]), ...MORE.flat()];
    for (const k of new Set(used)) expect(used.filter((x) => x === k).length, `tile ${k}`).toBeLessThanOrEqual(4);
  });
  it('the three buttons say what lies under them', () => {
    const name = (k: number) => (k < 27 ? `${(k % 9) + 1} of ${['Characters', 'Dots', 'Bamboo'][suit(k)]}` : ['East Wind', 'South Wind', 'West Wind', 'North Wind', 'Red Dragon', 'Green Dragon', 'White Dragon'][k - 27]);
    const names = JSON.parse(read(join(SRC, 'parts', '20-live.js')).match(/const NAMES = (\[\[.*?\]\]);/)![1].replace(/'/g, '"'));
    expect(names).toEqual(STEPS.map((s) => s.offer.map(name)));
  });
});
