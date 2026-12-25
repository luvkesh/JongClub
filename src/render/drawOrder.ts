// The order in which solid things are drawn: what stands nearest first, so that nothing is worked out where the table,
// the racks and the tiles hide it. In play they hide most of the floor, and drawing that first made a frame half as long
// again. Things of a glass-like material are drawn after all of these, in an order of their own.

/** Goes into `renderOrder`. Whatever is not named here (tiles, racks, people, side tables) comes before them, at 0. */
export const DRAWN = { frame: 1, cloth: 2, rug: 3, walls: 4, floor: 6, view: 7 } as const;
