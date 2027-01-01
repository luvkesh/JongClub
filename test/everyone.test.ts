import { describe, expect, it, vi } from 'vitest';
// @ts-expect-error node:fs has no type declarations in this project
import { existsSync, readdirSync, readFileSync, statSync } from 'node:fs';
import { LOOKS } from '../src/club/looks';
import { memberPicture, ROSTER } from '../src/club/roster';
import { lookKey } from '../src/cosmetics/avatar';
import { castNameFor } from '../src/cosmetics/cast';
import { DEFAULT_AVATAR, EYE_COLORS, HAIR_COLORS, SKIN_ORDER, type AvatarSpec } from '../src/cosmetics/catalog';
import type { PersonFile } from '../src/render/people';

const PEOPLE = new URL('../public/models/people/', import.meta.url), PARTS = new URL('parts/', PEOPLE);
/** Every file that a figure asked for. */
const asked = new Set<string>();

// The parts come from disk, and pictures have no dots here: what matters is that they are there, and how large they are.
vi.mock('../src/render/people', async (original) => {
  const size = (file: string) => {
    const b = readFileSync(new URL(file, PEOPLE)) as Uint8Array, kind = String.fromCharCode(...b.slice(12, 16)), two = (i: number) => b[i] | (b[i + 1] << 8);
    if (kind === 'VP8 ') return { width: two(26) & 16383, height: two(28) & 16383 };
    if (kind === 'VP8X') return { width: (two(24) | (b[26] << 16)) + 1, height: (two(27) | (b[29] << 16)) + 1 };
    return { width: (two(21) & 16383) + 1, height: (((b[22] >> 6) | (b[23] << 2) | (b[24] << 10)) & 16383) + 1 };
  };
  return {
    ...(await original<typeof import('../src/render/people')>()),
    get: async (file: string) => (asked.add(file.replace('parts/', '')), { json: async () => JSON.parse(readFileSync(new URL(file, PEOPLE), 'utf8') as string) }),
    picture: async (file: string) => (asked.add(file.replace('parts/', '')), size(file)),
    dots: (img: { width: number; height: number }) => new Uint8ClampedArray(img.width * img.height * 4).fill(128),
    coils: async () => null,
  };
});
const { assemble, buildOf, known } = await import('../src/render/everyone');

const HAIR: AvatarSpec['hair'][] = ['short', 'sidepart', 'slicked', 'buzz', 'shaved', 'curly', 'afro', 'wavy', 'bob', 'long', 'ponytail', 'braids', 'bun', 'topknot'];
const OUTFIT: AvatarSpec['outfit'][] = ['blazer', 'suit', 'qipao', 'kimono', 'kandura', 'sweater'];
const THINGS: AvatarSpec['accessory'][] = ['none', 'glasses', 'aviators', 'pixel', 'earrings', 'hat', 'fan', 'pearls'];
const pick = <T>(list: readonly T[], i: number) => list[i % list.length];
/** Looks that have every choice of the avatar editor in them, for one body. */
const looks = (build: 'she' | 'he'): AvatarSpec[] =>
  Array.from({ length: 42 }, (_, i) => ({
    ...DEFAULT_AVATAR,
    build,
    skin: pick(SKIN_ORDER, i),
    hair: pick(HAIR, i),
    hairColor: pick(HAIR_COLORS, i),
    hairPart: pick(['left', 'centre', 'right'] as const, Math.floor(i / 14)),
    outfit: pick(OUTFIT, i + Math.floor(i / 14)),
    accessory: pick(THINGS, i),
    face: pick(['oval', 'round', 'long', 'square', 'heart'] as const, i),
    eyes: pick(['almond', 'round', 'narrow', 'hooded', 'upturned', 'closed'] as const, i),
    eyeColor: pick(EYE_COLORS, i),
    brows: pick(['soft', 'straight', 'arched', 'thick'] as const, i),
    nose: pick(['button', 'straight', 'broad', 'aquiline'] as const, i + 1),
    lips: pick(['thin', 'medium', 'full'] as const, i),
    facialHair: pick(['none', 'stubble', 'moustache', 'goatee', 'beard'] as const, i),
    eyewear: pick([undefined, 'glasses', 'sunglasses', 'round'] as const, i),
    headwear: pick([undefined, 'cap', 'beanie', undefined, 'beret', 'fedora', 'visor'] as const, i),
  }));

/** What holds for every figure. */
async function sound(a: AvatarSpec) {
  const p = await assemble(a, buildOf(a)), names = p.parts.map((x) => x.name);
  expect(names.slice(0, 5)).toEqual(['skin', 'eyes', 'hair', 'cloth', 'shade']);
  // Six draws at most. A beard, a hat and glasses on top of thick hair and a suit are more than one of the ten wears.
  expect(names.length).toBeLessThanOrEqual(6);
  const tris = p.parts.reduce((s, x) => s + x.geo.getIndex()!.count / 3, 0);
  expect(tris).toBeLessThan(70000);
  for (const { geo } of p.parts) {
    const at = geo.getAttribute('position'), list = geo.getIndex()!.array;
    let most = 0;
    for (let i = 0; i < list.length; i++) if (list[i] > most) most = list[i];
    expect(most).toBeLessThan(at.count);
    // A person sits about a metre high over the floor; nothing flies off.
    geo.computeBoundingBox();
    const box = geo.boundingBox!;
    expect(box.min.y).toBeGreaterThan(-0.75);
    expect(box.max.y).toBeLessThan(0.9);
    expect(Math.max(-box.min.x, box.max.x)).toBeLessThan(0.55);
  }
  return tris;
}

describe('everyone else at the table', () => {
  for (const build of ['she', 'he'] as const)
    it(`puts a figure together for every choice in the editor (${build})`, async () => {
      let sum = 0;
      for (const a of looks(build)) sum += await sound(a);
      // Most are as light as the ten.
      expect(sum / 42).toBeLessThan(52000);
    }, 60000);

  it('asks for no part that is not there, and keeps none that nobody asks for', () => {
    // wardrobe.json says what there is; the hairs of a head that is bald are never asked for.
    const there = readdirSync(PARTS) as string[];
    expect([...asked].filter((f) => !there.includes(f))).toEqual([]);
    expect(there.filter((f) => !asked.has(f))).toEqual([]);
    for (const f of there) expect(statSync(new URL(f, PARTS)).size, f).toBeLessThan(1.2e6);
  });

  it('stays light enough in the heaviest clothes', async () => {
    const tris = (f: string) => (JSON.parse(readFileSync(new URL(f, PARTS), 'utf8') as string) as PersonFile).parts.reduce((s, p) => s + p.tris, 0);
    for (const build of ['she', 'he'] as const) {
      const most = (names: string[]) => names.reduce((a, b) => (tris(`${build}-${a}.json`) > tris(`${build}-${b}.json`) ? a : b));
      const hair = most((readdirSync(PARTS) as string[]).filter((f) => f.startsWith(`${build}-hair-`)).map((f) => f.slice(build.length + 1, -5))).slice(5), [style, side] = hair.split('-');
      const a = { ...DEFAULT_AVATAR, build, hair: style as AvatarSpec['hair'], hairPart: side as 'left', outfit: most(OUTFIT) as AvatarSpec['outfit'], accessory: 'fan' as const, facialHair: 'beard' as const, eyewear: most(['acetate', 'sunglasses', 'round']).replace('acetate', 'glasses') as 'glasses', headwear: most(['fedora', 'cap', 'beanie', 'beret', 'visor']) as 'cap' };
      expect(await sound(a)).toBeGreaterThan(50000);
    }
  }, 60000);

  it('seats somebody whose look names things that this device has never heard of', async () => {
    const odd = { ...DEFAULT_AVATAR, skin: 99, hair: 'mohawk', outfit: 'spacesuit', headwear: 'crown', eyewear: 'monocle', facialHair: 'handlebar', accessory: 'sceptre', face: 'cube', eyes: 'laser', hairColor: '#abc', outfitColor: 'red' } as unknown as AvatarSpec;
    const a = known(odd);
    expect(a).toMatchObject({ skin: 1, hair: 'short', outfit: 'blazer', hairColor: '#1b1715', outfitColor: '#1f3b33' });
    await sound(a);
  });

  it('chooses a body that suits a look from before there were two', () => {
    expect(buildOf(DEFAULT_AVATAR)).toBe('he');
    expect(buildOf({ ...DEFAULT_AVATAR, hair: 'bun' })).toBe('she');
    expect(buildOf({ ...DEFAULT_AVATAR, hair: 'bun', facialHair: 'beard' })).toBe('he');
    expect(buildOf({ ...DEFAULT_AVATAR, hair: 'bun', build: 'he' })).toBe('he');
  });
});

describe('the members of the club', () => {
  it('each have a look of their own, and a picture of it', () => {
    expect(Object.keys(LOOKS).sort()).toEqual(ROSTER.map((m) => m.name).sort());
    expect(new Set(ROSTER.map((m) => lookKey(m.avatar))).size).toBe(ROSTER.length);
    const faces = JSON.parse(readFileSync(new URL('members.json', PEOPLE), 'utf8')) as Record<string, string>;
    for (const m of ROSTER) {
      expect(castNameFor(m.avatar), m.name).toBeNull();
      expect(memberPicture(m.avatar)).toBe(m.id);
      expect(faces[m.id], m.name).toMatch(/^data:image\/webp;base64,/);
      // Dressed the same but for the frame: still the same person.
      expect(memberPicture({ ...m.avatar, frame: 'frame-jade' })).toBe(m.id);
      expect(memberPicture({ ...m.avatar, hairColor: '#123456' })).toBeNull();
    }
    expect(Object.keys(faces).length).toBe(ROSTER.length);
  });

  it('are no heavier than the ten, taken together', async () => {
    let sum = 0;
    for (const m of ROSTER) sum += await sound(m.avatar);
    expect(sum / ROSTER.length).toBeLessThan(50000);
  }, 60000);
});
