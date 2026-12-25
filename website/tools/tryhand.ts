// The Try a Hand faces (website/assets/tryhand/t<kind>.webp), drawn by the game in its equipped tile set.
// Run through tryhand.mjs; kinds 0-33 as in src/parts/20-tryhand.js.
import { loadTileFonts, setTileSet, drawFace } from '../../src/render/tileFaces';
import { loadCarved } from '../../src/render/carvedFaces';

export async function faces(set = 'classic-ivory', scale = 2): Promise<string[]> {
  await loadTileFonts();
  if (!(await loadCarved(30000))) throw new Error('the carved maps did not load');
  setTileSet(set);
  const out: string[] = [];
  for (let k = 0; k < 34; k++) out.push(drawFace(k, true, false, scale).toDataURL('image/png'));
  return out;
}
