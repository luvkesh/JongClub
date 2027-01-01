// One whole hand of mahjong for films of a game in play (shot.ts, `open`): thirteen turns, each in another room of the club.
// Your tiles begin as thirteen strangers; each turn you draw one and throw one, and in the last room the fourteenth makes four
// sets and a pair. Everybody else throws a tile a turn, so the table fills and the wall goes down as it does in play.
// Tiles are given by kind: characters 0-8, dots 9-17, bamboo 18-26, winds 27-30 (E S W N), dragons 31-33 (red, green, white), flowers 34-41.
import * as THREE from 'three';

const START = [4, 0, 27, 13, 9, 31, 16, 18, 32, 20, 24, 7, 33];
/** What you draw, where it goes in the row, and what you throw (the last draw wins). */
export const TURNS: { draw: number; at: number; toss?: number }[] = [
  { draw: 18, at: 8, toss: 16 }, // a second sparrow
  { draw: 31, at: 6, toss: 13 }, // a second red dragon
  { draw: 19, at: 9, toss: 9 },
  { draw: 18, at: 7, toss: 24 }, // three sparrows
  { draw: 32, at: 9, toss: 27 },
  { draw: 21, at: 11, toss: 33 }, // 2 3 4 of bamboo
  { draw: 31, at: 4, toss: 7 }, // three red dragons
  { draw: 5, at: 1, toss: 0 }, // 5 6 of characters: one tile short of the hand
  { draw: 17, at: 8, toss: 17 },
  { draw: 29, at: 8, toss: 29 },
  { draw: 10, at: 8, toss: 10 },
  { draw: 15, at: 8, toss: 15 },
  { draw: 3, at: 0, toss: 3 }, // the 4 of characters: mahjong, were it not for the film going round
];
const RIVERS = [
  [],
  [29, 8, 30, 0, 26, 10, 16, 4, 2, 14, 1, 6, 17, 12, 25],
  [30, 27, 9, 17, 7, 33, 11, 23, 12, 1, 15, 22, 8, 5, 20],
  [28, 26, 33, 9, 29, 6, 10, 25, 13, 2, 23, 16, 14, 0, 4],
];
const SETS = [[], [[28, 28, 28]], [[13, 14, 15]], [[22, 22, 22]]];
const FLOWERS = [[35], [34], [40], [37]];
/** Discards on the table at turn `i`, for each of the others. */
const thrown = (i: number) => 4 + Math.round(i * 0.55);

const kindOf = (id: number) => (id < 136 ? Math.floor(id / 4) : 34 + id - 136);
type T = { id: number; kind: number };

/** Every tile of the hand has its place from the start, so the same tile is the same tile in every room. */
const cast = (() => {
  const free = new Map<number, number[]>();
  for (let id = 0; id < 144; id++) free.set(kindOf(id), [...(free.get(kindOf(id)) ?? []), id]);
  const take = (kind: number): T => {
    const id = free.get(kind)?.shift();
    if (id === undefined) throw new Error(`five tiles of kind ${kind}`);
    return { id, kind };
  };
  const start = START.map(take),
    draws = TURNS.map((t) => take(t.draw)),
    rivers = RIVERS.map((r) => r.map(take)),
    sets = SETS.map((s) => s.map((m) => m.map(take))),
    flowers = FLOWERS.map((f) => f.map(take));
  const rest = [...free.values()].flat();
  let seed = 7;
  const rnd = () => (seed = (seed * 48271) % 2147483647) / 2147483647;
  for (let i = rest.length - 1; i > 0; i--) {
    const j = Math.floor(rnd() * (i + 1));
    [rest[i], rest[j]] = [rest[j], rest[i]];
  }
  const tile = (id: number): T => ({ id, kind: kindOf(id) });
  const others = [1, 2, 3].map((q) => rest.splice(0, 13 - 3 * sets[q].length).map(tile));
  return { start, draws, rivers, sets, flowers, others, rest: rest.map(tile) };
})();

/** Your row before turn `i`, after its draw (1) and after its throw (2), left to right. */
function row(i: number, stage: number): T[] {
  const hand = [...cast.start];
  for (let k = 0; k <= i; k++) {
    if (k === i && stage < 1) break;
    hand.splice(TURNS[k].at, 0, cast.draws[k]);
    if (k === i && stage < 2) break;
    const out = tossed(k);
    if (out) hand.splice(hand.findIndex((t) => t.id === out.id), 1);
  }
  return hand;
}
/** The tile thrown in turn `k`: the one just drawn if it is of that kind, else the first of it in the row. */
function tossed(k: number): T | null {
  const kind = TURNS[k].toss;
  if (kind === undefined) return null;
  if (cast.draws[k].kind === kind) return cast.draws[k];
  return row(k, 0).find((t) => t.kind === kind) ?? null;
}

/** The table at turn `i`: before the draw (0), with the tile drawn (1), after the throw (2). */
export function tableAt(i: number, stage: 0 | 1 | 2) {
  const mine: T[] = [...cast.rivers[0]];
  for (let k = 0; k < i + (stage === 2 ? 1 : 0); k++) mine.push(tossed(k)!);
  const rivers = [mine, ...[1, 2, 3].map((q) => cast.rivers[q].slice(0, thrown(i)))];
  const hand = row(i, stage);
  // the wall: everything not on the table, the tile you are about to draw at its open end
  const next = cast.draws.slice(i + (stage ? 1 : 0)),
    later = [1, 2, 3].flatMap((q) => cast.rivers[q].slice(thrown(i)));
  const live = [...next.slice(0, 1), ...cast.rest, ...next.slice(1), ...later];
  const inWall = new Set(live.map((t) => t.id));
  const gone = Array.from({ length: 144 }, (_, id) => id).filter((id) => !inWall.has(id)).map((id) => ({ id, kind: kindOf(id) }));
  const back = 4,
    wall = [...gone.slice(back), ...live, ...gone.slice(0, back)];
  const last = mine[mine.length - 1] ?? rivers[3][rivers[3].length - 1];
  const player = (seat: number) => ({
    seat,
    name: '',
    hand: seat ? cast.others[seat - 1] : hand,
    melds: cast.sets[seat].map((tiles) => ({ kind: tiles[0].kind === tiles[1].kind ? 'pung' : 'chow', tiles, concealed: false })),
    discards: rivers[seat],
    flowers: cast.flowers[seat],
    claimedDiscards: [],
    called: [],
    discardKinds: [],
    score: 0,
    riichi: false,
    doubleRiichi: false,
    riichiDiscard: null,
    riichiPaid: false,
    ippatsu: false,
    furitenTemp: false,
    furitenLocked: false,
  });
  const state: any = {
    profileId: 'india',
    players: [0, 1, 2, 3].map(player),
    wall,
    wallOrder: wall.map((t) => t.id),
    drawnFromFront: gone.length - back,
    drawnFromBack: back,
    round: { windIndex: 0, dealerHand: 0, repeat: 0, dealerSeat: 0, handsPlayed: 0, finished: false },
    seatWinds: ['E', 'S', 'W', 'N'],
    prevailingWind: 'E',
    riichiPot: 0,
    doraRevealed: 0,
    callsMade: 0,
    phase: { kind: 'turn', seat: 0, drawn: stage === 1 ? cast.draws[i] : null, afterKong: false, mustDiscardOnly: true },
    turnCount: 20 + i * 4,
    log: [{ type: 'discard', seat: mine.length ? 0 : 3, tile: last }],
    handSeed: 1,
  };
  return { state, hand, toss: tossed(i), draw: cast.draws[i] };
}

/** The game's table made ready for the hand: your tiles stand on your rack whatever the picture's shape. */
export function sit(r: any) {
  Object.defineProperty(r, 'tray', { get: () => false, configurable: true });
  r.humanSeat = 0;
  r.watchOnly = false;
  r.speed = 'cinematic';
}
/** The chair before the table is where the camera sits: the other three stay. */
export function hideChair(r: any) {
  const set = r.room.chairSet;
  if (set.filmed) return;
  set.filmed = true;
  const show = set.show.bind(set);
  set.show = (mask: boolean[]) => show(mask.map((on, i) => i > 0 && on));
  set.show(set.shown ?? [true, true, true, true]);
}
/** Lays the table out as it stands at turn `i`. */
export function lay(r: any, i: number, stage: 0 | 1 | 2, opts: Record<string, any> = {}, quick = false) {
  const at = tableAt(i, stage);
  r.handLayout = { mode: 'suit', custom: at.hand.map((t) => t.id), groupSets: false };
  r.layout(at.state, opts, quick);
  return at;
}
/** The winning hand opens: its sets part, the gold light runs along them and what falls or rises begins. */
export function win(r: any, i: number, effect: string) {
  const at = tableAt(i, 1),
    ids = at.hand.map((t) => t.id);
  // 4 5 6 of characters, three red dragons, three sparrows, two green dragons, 2 3 4 of bamboo
  const cuts = [3, 6, 9, 11, 14];
  const winSets = cuts.map((c, k) => ids.slice(k ? cuts[k - 1] : 0, c));
  at.state.phase = { kind: 'handOver' };
  r.layout(at.state, { reveal: [0], winner: 0, winLift: true, winSets, winTileId: at.draw.id });
  r.celebrateWin(0, { selfDrawn: true });
  if (effect) r.playWinAnimation(effect, new THREE.Vector3(0, 0.5, 3.2));
}
