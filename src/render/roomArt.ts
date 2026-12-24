// The picture of a room for menus: a photograph of the room taken in the game
// (rooms/<id>-view.webp, made by perf/room-view.cjs). Where it is missing (the single-file build)
// the room is painted live instead.

import { environmentPreview } from './backdrop';
import { BAKED_ROOMS } from './bakedRoom';
import { LIT_ROOMS } from './litRoom';

const failed = new Set<string>();

/** Calls `apply` with the picture's address: the photograph at once, and the painting if that cannot be had. */
export function roomArt(id: string, w: number, h: number, apply: (url: string) => void) {
  const painted = () => apply(environmentPreview(id, w, h));
  if (!(BAKED_ROOMS.has(id) || LIT_ROOMS.has(id)) || failed.has(id)) return painted();
  let url = `rooms/${id}-view.webp`;
  try {
    url = new URL(url, document.baseURI).href;
  } catch {
    /* a relative address will do */
  }
  apply(url);
  const probe = new Image();
  probe.onerror = () => {
    failed.add(id);
    painted();
  };
  probe.src = url;
}
