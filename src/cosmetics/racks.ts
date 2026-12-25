// Tile racks: the wooden holders every seat's hand stands on. A ladder of
// club and jewellery-box racks, from the table's own wood up to a gilded
// imperial rack. Purely visual, like every cosmetic: never read by the
// engine, the AI or the rating system.

import { tr } from '../i18n';
import type { Cosmetic } from './catalog';

/** The rack that is always there: cut from the table's own wood. */
export const TABLE_RACK = 'rack-table';

const R = (id: string, name: string, blurb: string, price: number, swatch: [string, string, string]): Cosmetic => ({ id, category: 'rack', name, blurb, price, swatch });

export const RACK_CATALOG: Cosmetic[] = [
  R(TABLE_RACK, tr('Matched to the Table'), tr('Racks cut from the table’s own wood, with a brass line along the lip.'), 0, ['#3b2416', '#c9a46a', '#17402f']),
  R('rack-walnut', tr('Club Walnut'), tr('Oiled walnut with chamfered edges, green baize ledges and brass end caps.'), 1800, ['#5a3a22', '#1d4a36', '#c9a46a']),
  R('rack-rosewood', tr('Rosewood & Brass'), tr('Polished rosewood strung with twin brass lines, its ledges lined in oxblood leather.'), 2800, ['#5e1f16', '#d4ad62', '#5a1a1c']),
  R('rack-trunk', tr('Trunk Maker'), tr('Walnut and pale beech, forest-green suede and a row of brass rivets, like a travelling games trunk.'), 3600, ['#4f321d', '#e2c49a', '#14473a']),
  R('rack-lacquer', tr('Black Lacquer & Gold'), tr('Mirror-black lacquer edged in engraved gold, with cinnabar velvet ledges.'), 4200, ['#0c0b0b', '#e3bd6a', '#8a1a16']),
  R('rack-pearl', tr('Ebony & Mother of Pearl'), tr('Gloss ebony inlaid with mother-of-pearl panels, set in silver on midnight velvet.'), 4800, ['#17110e', '#efe9f2', '#d8d2c6']),
  R('rack-jade', tr('Zitan & Jade'), tr('Dark zitan wood with carved jade cartouches framed in gold, and jade cabochons on the caps.'), 5600, ['#2a1410', '#5fae86', '#d9b25f']),
  R('rack-gilt', tr('Imperial Gilt'), tr('Solid gilt engraved with clouds, jade inlays, ruby cabochons and crimson velvet. The emperor’s own.'), 7500, ['#cfa448', '#7a0e14', '#3f9a6c']),
];

/** A rack that can be equipped: `id`, or the table's own for one that is not sold. */
export const rackId = (id: string) => (RACK_CATALOG.some((r) => r.id === id) ? id : TABLE_RACK);
