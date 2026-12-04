import { afterEach, describe, expect, it, vi } from 'vitest';
import { miniFromLink, miniHash } from '../src/minigames/deepLink';
import { miniGame, miniGames } from '../src/minigames/registry';
import '../src/minigames/games';

/** A page address the helper can read and rewrite, like the browser's. */
function at(href: string) {
  const loc = { href };
  vi.stubGlobal('location', loc);
  vi.stubGlobal('history', { replaceState: (_s: unknown, _t: string, url: string) => (loc.href = new URL(url, loc.href).toString()) });
  return loc;
}
const exists = (id: string) => !!miniGame(id);

describe('mini-game deep links (?mini=<id>, #minigames/<id>)', () => {
  afterEach(() => vi.unstubAllGlobals());

  it('opens the game a ?mini= link names and folds it into the hash', () => {
    const loc = at('https://example.test/app/?mini=dimensions');
    expect(miniFromLink(exists)).toBe('dimensions');
    expect(loc.href).toBe('https://example.test/app/#minigames/dimensions');
  });

  it('survives a refresh: the hash form opens the same game', () => {
    const loc = at('https://example.test/app/#minigames/triple');
    expect(miniFromLink(exists)).toBe('triple');
    expect(loc.href).toBe('https://example.test/app/#minigames/triple');
  });

  it('keeps other query parameters and ignores case and spaces', () => {
    const loc = at('https://example.test/?lang=ja&mini=%20Solitaire%20');
    expect(miniFromLink(exists)).toBe('solitaire');
    expect(loc.href).toBe('https://example.test/?lang=ja#minigames/solitaire');
  });

  it('drops an unknown or malformed game and leaves ordinary addresses alone', () => {
    let loc = at('https://example.test/?mini=nope');
    expect(miniFromLink(exists)).toBeNull();
    expect(loc.href).toBe('https://example.test/');
    loc = at('https://example.test/?mini=%3Cscript%3E');
    expect(miniFromLink(exists)).toBeNull();
    loc = at('https://example.test/#home');
    expect(miniFromLink(exists)).toBeNull();
    expect(loc.href).toBe('https://example.test/#home');
  });

  it('every one of the twenty games has a working link', () => {
    expect(miniGames()).toHaveLength(20);
    for (const d of miniGames()) {
      at(`https://example.test/?mini=${d.id}`);
      expect(miniFromLink(exists)).toBe(d.id);
      expect(location.href.endsWith(miniHash(d.id))).toBe(true);
    }
  });
});
