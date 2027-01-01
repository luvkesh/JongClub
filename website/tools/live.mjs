// The parts of the website that are live 3D, bundled from the game's own source: website/src/live/live.ts -> website/assets/live/live.js
//   node website/tools/live.mjs [OUTDIR]      (src/build.py runs it)
// The game's tiles are used as they are. What they would bring along and never use here (painted faces, the game's words in
// six languages, the quality settings) is left out: those modules are replaced by empty ones.
import { build } from 'esbuild';
import { mkdirSync, readFileSync } from 'node:fs';
import { dirname, join, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';

const here = dirname(fileURLToPath(import.meta.url)), src = join(here, '..', 'src', 'live'), out = resolve(process.argv[2] ?? join(here, '..', 'assets', 'live'));
const EMPTY = {
  './tileFaces': 'export const currentTileSet = () => ({}), drawFaceSurface = () => null, tileFinishCanvas = () => null;',
  './quality': 'export const leanGraphics = () => false;',
  './tileMesh.gen': 'export const TILE_MESH = {};',
};
// On the website everything the live parts fetch stands beside them, in assets/live/ (src/build.py copies it there from public/).
const MOVED = { carvedFaces: [/tilesets\/carved\/\$\{/g, 'assets/live/tilesets/carved/${'], scans: [/`\$\{folder\}\//g, '`assets/live/${folder}/'] };
mkdirSync(out, { recursive: true });
const r = await build({
  entryPoints: [join(src, 'live.ts')],
  outdir: out,
  bundle: true,
  minify: true,
  format: 'esm',
  target: 'es2020',
  legalComments: 'none',
  metafile: true,
  logLevel: 'error',
  plugins: [{
    name: 'leave out',
    setup(b) {
      b.onResolve({ filter: /^\.\/(tileFaces|quality|tileMesh\.gen)$/ }, (a) => (a.importer.includes('/src/render/') ? { path: a.path, namespace: 'empty' } : undefined));
      b.onLoad({ filter: /.*/, namespace: 'empty' }, (a) => ({ contents: EMPTY[a.path], loader: 'js' }));
      b.onLoad({ filter: /\/src\/render\/(carvedFaces|scans)\.ts$/ }, (a) => {
        const [from, to] = MOVED[a.path.match(/(\w+)\.ts$/)[1]], s = readFileSync(a.path, 'utf8'), moved = s.replace(from, to);
        if (moved === s) throw new Error(`${a.path} no longer names its folder as tools/live.mjs expects`);
        return { contents: moved, loader: 'ts' };
      });
    },
  }],
});
for (const [f, o] of Object.entries(r.metafile.outputs)) console.log(f, Math.round(o.bytes / 1024), 'KB', process.env.SHOW ? Object.entries(o.inputs).sort((a, b) => b[1].bytesInOutput - a[1].bytesInOutput).slice(0, 14).map(([n, i]) => `\n   ${i.bytesInOutput} ${n}`).join('') : '');
