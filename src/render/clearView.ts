// Nothing of a room may hang between you and the table.
//
// The camera stands high: a phone held upright, an iPad, a small window, the board of a mini-game and a steep view of your own
// all look down from above the lamps and the beams of a low ceiling. From up there everything nearer than the table is left
// out: the camera's near plane stands just above whatever is on the table and whoever sits at it. Nothing is hidden or swapped
// for that, so it holds in every room there is and will be (test/clear-view.test.ts), and it costs nothing.

import * as THREE from 'three';

/** How near a thing may come to the camera while it looks across the room. */
export const NEAR = 0.1;

const box = (x: number, top: number, back: number, front: number) => new THREE.Box3(new THREE.Vector3(-x, -2, -back), new THREE.Vector3(x, top, front));
/** Who sits at your sides, the table with its racks and standing tiles, and the small tables at its corners with the tea. */
const SIDES = box(7, 2.6, 2.6, 2.6), FELT = box(6.6, 1.8, 6.6, 6.6), CORNERS = box(7.4, 0.9, 7.4, 7.4);
/** All that stands there, seen from your own place. */
export const TABLE: readonly THREE.Box3[] = [SIDES, box(2.6, 2.6, 7, 6.6), FELT, CORNERS];
/** The same from any side: the chair at your own place as well. */
export const ROUND: readonly THREE.Box3[] = [SIDES, box(2.6, 2.6, 7, 7), FELT, CORNERS];
/** Air left over it. */
const AIR = 0.25;

const ahead = new THREE.Vector3();

/** Where the near plane of `cam` belongs so that it sees all that `stands` on and round the table, and nothing that hangs over it. */
export function clearNear(cam: THREE.PerspectiveCamera, stands = TABLE): number {
  const f = ahead.set(0, 0, -1).applyQuaternion(cam.quaternion), c = cam.position;
  // Only a view from above: a level one looks along the room, and what is near then belongs to it.
  const steep = THREE.MathUtils.smoothstep(-f.y, 0.55, 0.75);
  if (!steep) return NEAR;
  let near = Infinity;
  for (const { min, max } of stands) near = Math.min(near, ((f.x > 0 ? min.x : max.x) - c.x) * f.x + ((f.y > 0 ? min.y : max.y) - c.y) * f.y + ((f.z > 0 ? min.z : max.z) - c.z) * f.z);
  return Math.max(NEAR, THREE.MathUtils.lerp(NEAR, near - AIR, steep));
}

/** Gives the camera that near plane; `null` lets it see everything again. */
export function clearView(cam: THREE.PerspectiveCamera, stands: readonly THREE.Box3[] | null = TABLE): void {
  const near = stands ? clearNear(cam, stands) : NEAR;
  if (Math.abs(near - cam.near) < 1e-4) return;
  cam.near = near;
  cam.updateProjectionMatrix();
}
