// The Atelier picture of every tile set (public/tilesets/<id>.webp): the stage each set stands on and the tiles it
// shows, and the two steps that make it: the game's own shader draws the tiles' surfaces (perf/tiles3d/capture.cjs
// dump-carved) and Blender lights them (tile_render.py).
//
//   npx vite --port 5311 &
//   node scripts/blender/atelier.mjs OUT [set ...]
//
//   PLAYWRIGHT   where playwright (or playwright-core) is     CHANNEL     chrome: use the Chrome of this computer
//   BLENDER      a Blender 5, or a python that has bpy        CYCLES_GPU  METAL, OPTIX, ...: render on the graphics card
//   SAMPLES 128  SIZE 1280x704  EXT webp
//
// A stage is one of SHOWCASE in tile_render.py. Tiles are kinds (src/engine/tiles.ts); b0, b1, ... is a tile that shows
// its back and that part of the picture on it, so two of them side by side show the picture running on.
import { spawnSync } from 'node:child_process';
import { existsSync, mkdirSync } from 'node:fs';
import { basename, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';

const SHOW = {
  'classic-ivory': 'lacquer:18,4,34',
  jade: 'dais:28,13,35',
  obsidian: 'glass:b2,b3,32,18',
  pearl: 'marble:38,31,11',
  crystal: 'marble:30,12,41',
  'black-marble': 'marble:29,3,36',
  'royal-gold': 'tray:31,8,16',
  champagne: 'cushion:27,2,34',
  sapphire: 'glass:33,17,39',
  emerald: 'dais:32,6,22',
  cinnabar: 'tray:27,1,26',
  walnut: 'bamboo:29,10,37',
  noyer: 'lacquer:31,15,40',
  amethyst: 'glass:30,9,18',
  'gilt-porcelain': 'cushion:33,0,35',
  'bone-bamboo': 'bamboo:28,5,24',
  'season-hongkong': 'neon:b1,b2,32,14',
  'season-tokyo': 'maple:b4,b5,27,36',
  'season-dubai': 'desert:b3,b4,28,9',
  'season-taipei': 'lantern:b3,b4,34,4',
  'season-singapore': 'garden:b3,b4,35,23',
  'season-hanoi': 'lotus:b4,b5,39,7',
};

const env = process.env;
const [out, ...only] = process.argv.slice(2);
if (!out) throw new Error('node scripts/blender/atelier.mjs OUT [set ...]');
const OUT = resolve(out);
const ROOT = resolve(fileURLToPath(import.meta.url), '../../..');
const BLENDER = env.BLENDER || 'python3';
const [W, H] = (env.SIZE || '1280x704').split('x');
mkdirSync(`${OUT}/dump`, { recursive: true });

const run = (cmd, args) => {
  const r = spawnSync(cmd, args, { cwd: ROOT, env, encoding: 'utf8', maxBuffer: 1 << 28 });
  if (r.status !== 0) throw new Error(`${cmd} ${args.join(' ')}\n${(r.stdout + r.stderr).slice(-3000)}`);
};
for (const id of only.length ? only : Object.keys(SHOW)) {
  const [stage, list] = SHOW[id].split(':');
  const tiles = list.includes('b') ? list : `${list},b0`;
  const file = `${OUT}/${id}.${env.EXT || 'webp'}`;
  let t = Date.now();
  const secs = () => ((Date.now() - t) / 1000).toFixed(0) + ' s';
  run('node', ['perf/tiles3d/capture.cjs', `${OUT}/dump`, 'dump-carved', id, tiles]);
  const drawn = secs();
  t = Date.now();
  const script = [`${ROOT}/scripts/blender/tile_render.py`];
  const args = [`${OUT}/dump`, id, file, `show:${stage}:${list}`, W, H, env.SAMPLES || '128'];
  run(BLENDER, /python/i.test(basename(BLENDER)) ? [...script, ...args] : ['-b', '--factory-startup', '-P', ...script, '--', ...args]);
  if (!existsSync(file)) throw new Error(`${id}: Blender wrote no picture`);
  console.log(`${id}: drawn in ${drawn}, lit in ${secs()}`);
}
