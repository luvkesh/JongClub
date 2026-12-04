// Menus, Learn and languages retest (2026-12-04).
import { afterEach, describe, expect, it, vi } from 'vitest';
import { COLUMNS, LANG_KEY, savedLang } from '../src/i18n';
import { TABLES } from '../src/i18n/strings';

const cells = (lang: (typeof COLUMNS)[number]) => {
  const col = COLUMNS.indexOf(lang) + 1;
  const out: string[] = [];
  for (const t of TABLES) for (const row of t) {
    const c = row[col];
    if (typeof c === 'string') out.push(c);
    else if (c && typeof c === 'object') out.push(...Object.values(c as Record<string, string>));
  }
  return out;
};

describe('Mei keeps one name in every language', () => {
  it('no 梅, メイ, मेई or مي for Mei in the UI strings (plum flower 梅 is a tile, not Mei)', () => {
    const zh = [...cells('zh-Hans'), ...cells('zh-Hant')].filter((c) => c.includes('梅') && !/^梅$|梅紫/.test(c));
    expect(zh).toEqual([]);
    expect(cells('ja').filter((c) => c.includes('メイ') && !c.includes('メイン'))).toEqual([]);
    expect(cells('hi').filter((c) => c.includes('मेई'))).toEqual([]);
    expect(cells('ar').filter((c) => /(^|[^؀-ۿ])مي($|[^؀-ۿ])/.test(c))).toEqual([]);
  });
});

describe('everyday Hindi', () => {
  it('drops formal words the user asked to avoid', () => {
    const hi = cells('hi').join('\n');
    for (const w of ['प्रतीक्षा', 'निपुण', 'अतिथि', 'प्रदर्शित', 'सुरुचिपूर्ण']) expect(hi, w).not.toContain(w);
  });
});

describe('a language chosen at a table', () => {
  afterEach(() => vi.unstubAllGlobals());
  it('is read back from storage so leaving the table can switch to it', () => {
    const store = new Map<string, string>();
    vi.stubGlobal('localStorage', { getItem: (k: string) => store.get(k) ?? null, setItem: (k: string, v: string) => store.set(k, v) });
    expect(savedLang()).toBe(null);
    store.set(LANG_KEY, 'ja');
    expect(savedLang()).toBe('ja');
    store.set(LANG_KEY, 'xx');
    expect(savedLang()).toBe(null);
  });
});
