// QA Dec 22 (security): untrusted avatar looks from other players, and the relay's resume-key map.

import { describe, expect, it } from 'vitest';
import { avatarSvg, cleanAvatar } from '../src/cosmetics/avatar';
import { DEFAULT_AVATAR, type AvatarSpec } from '../src/cosmetics/catalog';
import { castLook } from '../src/cosmetics/cast';
import { whoOf } from '../src/net/session';
import type { RoomPeer } from '../src/net/room';
import { MAX_KEYS, RoomHub } from '../server/rooms.js';

const BREAKOUT = '"/><img src=x onerror=alert(1)>';

describe('avatar looks from other players cannot inject markup', () => {
  it('drops colours that are not hex before they reach the SVG', () => {
    const evil = { ...DEFAULT_AVATAR, hairColor: BREAKOUT, outfitColor: BREAKOUT, eyeColor: BREAKOUT, wearColor: BREAKOUT, eyewear: 'glasses', headwear: 'cap' } as AvatarSpec;
    const svg = avatarSvg(evil, 40);
    expect(svg).not.toContain('onerror');
    expect(svg).not.toContain('<img');
    expect(svg.startsWith('<svg')).toBe(true);
  });

  it('draws looks whose style names are Object.prototype keys instead of throwing', () => {
    for (const bad of ['constructor', 'toString', '__proto__', 'hasOwnProperty']) {
      const spec = { ...DEFAULT_AVATAR, brows: bad, eyes: bad, face: bad, hair: bad, outfit: bad, frame: bad, accessory: bad } as unknown as AvatarSpec;
      expect(() => avatarSvg(spec, 40)).not.toThrow();
    }
  });

  it('keeps a real look exactly as it was, key order included (cast portraits compare by JSON)', () => {
    const mei = castLook('Mei')!;
    expect(JSON.stringify(cleanAvatar(mei))).toBe(JSON.stringify(mei));
    const mine: AvatarSpec = { ...DEFAULT_AVATAR, hairColor: '#a37b4c', eyeColor: '#3a5a8a', brows: 'arched', turtleneck: true };
    expect(cleanAvatar(mine)).toEqual(mine);
  });

  it('fills missing or wrongly typed fields from the default look and drops unknown keys', () => {
    const out = cleanAvatar({ skin: '3', hair: 42, hairColor: null, junk: 'x', skinny: 1 }) as unknown as Record<string, unknown>;
    expect(out.skin).toBe(DEFAULT_AVATAR.skin);
    expect(out.hair).toBe(DEFAULT_AVATAR.hair);
    expect(out.hairColor).toBe(DEFAULT_AVATAR.hairColor);
    expect(out.junk).toBeUndefined();
    expect(cleanAvatar(cleanAvatar({ skin: 99 }))?.skin).toBeLessThan(99);
    expect(cleanAvatar('look')).toBeUndefined();
    expect(cleanAvatar([1, 2])).toBeUndefined();
    expect(cleanAvatar(null)).toBeUndefined();
  });

  it('cleans the look in another player’s presence', () => {
    const peer = { peer: 'p1', presence: { who: { name: 'Eve', avatar: { ...DEFAULT_AVATAR, hairColor: BREAKOUT, brows: 'constructor' } } } } as unknown as RoomPeer;
    const who = whoOf(peer);
    expect(who.avatar?.hairColor).toBe(DEFAULT_AVATAR.hairColor);
    expect(who.avatar?.brows).toBeUndefined();
    expect(whoOf({ peer: 'p2', presence: { who: { name: 'Al', avatar: 'nope' } } } as unknown as RoomPeer).avatar).toBeUndefined();
  });
});

describe('relay resume keys', () => {
  const sock = () => ({ send() {}, close() {}, on() {} });
  it('forgets the oldest offline tabs instead of growing without end', () => {
    const hub = new RoomHub();
    const n = MAX_KEYS + 50;
    let last = '';
    for (let i = 0; i < n; i++) {
      const ws = { ...sock(), handlers: {} as Record<string, () => void>, on(e: string, f: () => void) { this.handlers[e] = f; } };
      last = hub.attach(ws, { peer: `peer${String(i).padStart(8, '0')}`, key: `key-${i}-0123456789abcdef` }, null).peer;
      ws.handlers.close?.();
    }
    expect(hub.keys.size).toBeLessThanOrEqual(MAX_KEYS);
    // The newest tab can still resume its label (the one the relay gave it).
    const conn = hub.attach(sock(), { peer: last, key: `key-${n - 1}-0123456789abcdef` }, null);
    expect(conn.peer).toBe(last);
    // A stranger with the wrong key still cannot take it.
    expect(hub.attach(sock(), { peer: last, key: 'wrong-key-0123456789' }, null).peer).not.toBe(last);
  });
});
