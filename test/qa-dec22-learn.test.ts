import { describe, expect, it } from 'vitest';
import { LESSONS } from '../src/ui/academy';
import { parseKinds } from '../src/engine/tiles';
import { VARIATION_SHEETS } from '../src/club/variationSheets';
import { sheetPractice } from '../src/ui/screens/learn';

const sceneTiles = (lesson: string, title: string) => {
  const v = LESSONS[lesson].scenes.find((s) => s.title === title)?.visual;
  return v && 'tiles' in v ? v.tiles.flatMap((t) => parseKinds(t)) : [];
};

describe('QA Dec 22: learn', () => {
  it('a newer ruleset lesson practises at its own table, not a Classic "guided game"', () => {
    for (const sh of VARIATION_SHEETS) {
      const p = sheetPractice(sh.lesson);
      expect(p?.variation, sh.lesson).toBe(sh.id);
      expect(p?.cta, sh.lesson).not.toMatch(/guided/i);
    }
    expect(sheetPractice('basics')).toBeNull();
  });

  it('the Korean riichi pictures show a full 13-tile ready hand', () => {
    for (const id of ['korean3', 'korean']) expect(sceneTiles(id, 'Riichi'), id).toHaveLength(13);
  });

  it('example pictures show the bonus tiles Mei names', () => {
    // "All pungs, with a cat set aside"
    expect(sceneTiles('malaysian3', 'An example')).toContain(parseKinds('Cat')[0]);
    // "with two flowers set aside"
    expect(sceneTiles('korean3', 'An example').filter((k) => k >= parseKinds('F1')[0] && k <= parseKinds('F8')[0])).toHaveLength(2);
  });

  it('every tile spec in every lesson uses only known tile tokens', () => {
    const TOK = /^(J|JF|JW|JD|JN|Cat|Mse|Rst|Cpd|F[1-8]|[1-9]+[mps]!?|(Rd|Gd|Wd|[ESWN])+)$/;
    const bad: string[] = [];
    const chk = (ctx: string, spec?: string) => spec?.trim().split(/\s+/).forEach((t) => TOK.test(t) || bad.push(`${ctx}: ${t}`));
    for (const l of Object.values(LESSONS)) {
      for (const s of l.scenes) {
        const v = s.visual as Record<string, any> | undefined;
        if (!v) continue;
        const c = `${l.id}/${s.title}`;
        v.tiles?.forEach((x: string) => chk(c, x));
        v.hand?.groups.forEach((g: { tiles: string }) => chk(c, g.tiles));
        for (const t of [v.table, ...(v.tables ?? [])].filter(Boolean)) t.rows.forEach((r: any[]) => r.forEach((cell) => typeof cell === 'object' && chk(c, cell.tiles)));
        v.list?.forEach((i: { tiles?: string }) => chk(c, i.tiles));
        v.cards?.forEach((i: { tiles?: string }) => chk(c, i.tiles));
      }
      l.quiz.forEach((q, k) => q.options.forEach((o) => chk(`${l.id}/quiz${k}`, o.tiles)));
    }
    expect(bad).toEqual([]);
  });
});
