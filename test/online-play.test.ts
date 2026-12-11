// Play online with strangers: the relay address on the website, the name filter,
// blocking, and which Play online table a player is matched into.

import { afterEach, describe, expect, it } from 'vitest';
import { relayUrl, setServerUrl } from '../src/net/api';
import { block, blockedList, isBlocked, politeName, rudeName, unblock } from '../src/net/safety';
import { pickQuickTable, quickConfig } from '../src/ui/live';
import type { LobbyTable } from '../src/net/session';

const mem = new Map<string, string>();
(globalThis as { localStorage?: unknown }).localStorage ??= {
  getItem: (k: string) => mem.get(k) ?? null,
  setItem: (k: string, v: string) => void mem.set(k, v),
  removeItem: (k: string) => void mem.delete(k),
};

const at = (href: string) => ((globalThis as { location?: unknown }).location = new URL(href));
afterEach(() => {
  delete (globalThis as { location?: unknown }).location;
  mem.clear();
  setServerUrl(null, false);
});

describe('relay address', () => {
  it('uses the game’s own site, and the matching site from its pages.dev twin', () => {
    at('https://jongclub.chacklate.com/?table=abcde');
    expect(relayUrl()).toBe('https://jongclub.chacklate.com');
    at('https://beta-jongclub.chacklate.com/');
    expect(relayUrl()).toBe('https://beta-jongclub.chacklate.com');
    at('https://jongclub.pages.dev/');
    expect(relayUrl()).toBe('https://jongclub.chacklate.com');
    at('https://3f2a.jongclub-beta.pages.dev/');
    expect(relayUrl()).toBe('https://beta-jongclub.chacklate.com');
  });

  it('stays off elsewhere, and the club server or a test setting wins', () => {
    at('https://example.com/');
    expect(relayUrl()).toBeNull();
    at('http://jongclub.chacklate.com/');
    expect(relayUrl()).toBeNull();
    mem.set('jongclub.relay.v1', 'http://127.0.0.1:8790/');
    expect(relayUrl()).toBe('http://127.0.0.1:8790');
    setServerUrl('https://api.example.com', false);
    expect(relayUrl()).toBe('https://api.example.com');
  });
});

describe('names shown to strangers', () => {
  it('catches insults in English and Hinglish, look-alike letters and spacing', () => {
    for (const n of ['FuckFace', 'f u c k', 'b!tch', 'Sh1t head', 'Chutiya king', 'Madarch0d', 'MC Raju', 'bhen-chod', 'BHOSDIKE']) expect(rudeName(n), n).toBe(true);
    expect(politeName('Gandu')).toBe('Player');
  });

  it('leaves real names alone', () => {
    for (const n of ['Shital', 'Nazia', 'Brandi', 'Hancock', 'Mcgregor', 'Scunthorpe', 'Therapist Tom', 'Dickens', 'Luv', 'Mei', 'Amara', 'Priya', 'Lundgren', 'Kaminari']) expect(rudeName(n), n).toBe(false);
  });
});

describe('blocking', () => {
  it('keeps a list on the device and lets you unblock', () => {
    block('dev123456789', 'Rex');
    block('dev123456789', 'Rex');
    expect(blockedList()).toHaveLength(1);
    expect(isBlocked('dev123456789')).toBe(true);
    unblock('dev123456789');
    expect(isBlocked('dev123456789')).toBe(false);
  });
});

describe('Play online matching', () => {
  const t = (code: string, x: Partial<LobbyTable> = {}): LobbyTable => ({ code, title: 'T', variation: 'india', length: 'eastRound', seated: 1, seats: 4, started: false, timer: 20, host: 'H', ranked: false, quick: true, since: 1000, ...x });
  const club = (tables: LobbyTable[]) => ({ tables: () => tables });

  it('joins the fullest open table of the same rules, then the oldest', () => {
    const list = [t('aaaaa', { since: 50 }), t('bbbbb', { seated: 2, since: 900 }), t('ccccc', { seated: 3, started: true }), t('ddddd', { seated: 4 }), t('eeeee', { variation: 'riichi', seated: 3 }), t('fffff', { quick: false, seated: 3 })];
    expect(pickQuickTable(club(list), 'india')?.code).toBe('bbbbb');
    expect(pickQuickTable(club(list), 'india', 'bbbbb')?.code).toBe('aaaaa');
    expect(pickQuickTable(club([]), 'india')).toBeNull();
  });

  it('never matches you into a table hosted by someone you blocked', () => {
    block('blockeddev01', 'Rude');
    expect(pickQuickTable(club([t('aaaaa', { hostDev: 'blockeddev01', seated: 3 }), t('bbbbb')]), 'india')?.code).toBe('bbbbb');
  });

  it('opens India Rules, an East round, 20-second turns', () => {
    const c = quickConfig();
    expect([c.variation, c.length, c.timer]).toEqual(['india', 'eastRound', 20]);
  });
});
