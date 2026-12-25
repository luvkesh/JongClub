// The Atelier's pictures of the tables and racks: the pieces themselves, photographed once in the game's own materials
// under studio light (scripts/shop) and served beside the page, as the tile sets' are.

import { asset } from './scans';

const seen = new Map<string, Promise<string>>();

/** The address of a picture that is known to be there; fails when it cannot be had (the single-file build). */
export function shopPicture(what: 'tables' | 'racks', id: string): Promise<string> {
  const url = asset(`${what}/shop`, `${id}.webp`);
  let p = seen.get(url);
  if (!p) {
    p = new Promise((ok, no) => {
      const img = new Image();
      img.onload = () => ok(url);
      img.onerror = () => (seen.delete(url), no(new Error(`no picture of ${id}`)));
      img.src = url;
    });
    seen.set(url, p);
  }
  return p;
}
