// Asset capture harness (perf/assets): the Atelier pictures of racks, tables and rooms, for
// before/after pictures. Open /perf/assets/ on the dev server; window.shot(kind, id) returns a data URL.
import '../../src/render/tilePicture';
import { loadTileFonts, setTileSet } from '../../src/render/tileFaces';
import { environmentPreview } from '../../src/render/backdrop';
import { shopPicture } from '../../src/render/shopArt';
import { portraitOf, portraitStudio } from '../../src/render/portraits';
import { effectPreview } from '../../src/render/effectArt';
import { loadProfile } from '../../src/progression/profile';
import { WebGLRenderer } from 'three';

portraitStudio(new WebGLRenderer({ antialias: true }));
const pictures: Record<string, (id: string) => string | Promise<string>> = {
  frame: async (id) => (await portraitOf({ ...loadProfile().avatar, frame: id }, 360)) ?? '',
  effect: (id) => effectPreview(id),
  rack: (id) => shopPicture('racks', id),
  room: (id) => environmentPreview(id, 960, 528),
  table: (id) => shopPicture('tables', id),
};
async function shot(kind: string, id: string) {
  await loadTileFonts();
  setTileSet('classic-ivory');
  return pictures[kind]?.(id) ?? '';
}
(window as unknown as { shot: typeof shot; pictures: typeof pictures }).shot = shot;
(window as unknown as { pictures: typeof pictures }).pictures = pictures;
(window as unknown as { ready: boolean }).ready = true;
