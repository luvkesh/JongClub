// What a tile sounds like when it is set down, for the page's live parts: the game's own sounds (src/audio/sound.ts, from real
// recordings), one small file for each material a tile set is made of, and the win.
//   node website/tools/sounds.mjs        writes website/assets/live/sounds/*.mp3 (needs ffmpeg and the browser Playwright knows)
import { build } from 'esbuild';
import { execFileSync } from 'node:child_process';
import { mkdirSync, rmSync, statSync, writeFileSync } from 'node:fs';
import { createRequire } from 'node:module';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

const { chromium } = createRequire(import.meta.url)('playwright');
const here = dirname(fileURLToPath(import.meta.url)), root = join(here, '..', '..'), out = join(here, '..', 'assets', 'live', 'sounds');
// (the recordings straight from their file, and no music)
const SWAP = {
  './audioPack': `import { SFX } from ${JSON.stringify(join(root, 'src/audio/sfx.gen.ts'))};
    const bytes = (u) => Uint8Array.from(atob(u.split(',')[1]), (c) => c.charCodeAt(0)).buffer;
    export const sfxBytes = async () => Object.fromEntries(Object.entries(SFX).map(([k, v]) => [k, v.map(bytes)]));`,
  './zen': 'export class ZenMusic {}',
};
const { outputFiles: [js] } = await build({
  stdin: { contents: `export { sound } from './src/audio/sound'; export { TILE_SETS } from './src/cosmetics/catalog';`, resolveDir: root, loader: 'ts' },
  bundle: true, write: false, format: 'iife', globalName: 'game', target: 'es2020', logLevel: 'error', loader: { '.css': 'empty' },
  plugins: [{ name: 'swap', setup(b) {
    b.onResolve({ filter: /^\.\/(audioPack|zen)$/ }, (a) => ({ path: a.path, namespace: 'swap' }));
    b.onLoad({ filter: /.*/, namespace: 'swap' }, (a) => ({ contents: SWAP[a.path], resolveDir: root }));
  } }],
});
const b = await chromium.launch(), p = await b.newPage();
p.on('pageerror', (e) => { console.error(String(e)); process.exitCode = 1; });
await p.addScriptTag({ content: js.text });
const materials = await p.evaluate(() => [...new Set(game.TILE_SETS.map((t) => t.material))]);
mkdirSync(out, { recursive: true });
for (const [name, play, secs] of [...materials.map((m) => [m, 'discard', 0.5]), ['win', 'mahjong', 2.4]]) {
  const pcm = await p.evaluate(async ([m, play, secs]) => {
    const rate = 44100, x = new OfflineAudioContext(2, rate * secs, rate), s = new game.sound.constructor();
    window.AudioContext = function () { return x; };
    Object.assign(s.volumes, { music: 0, ambient: 0, effects: 1 });
    s.unlock(); await s.ready;
    for (const k of Object.keys(s.volumes)) { s.buses[k].gain.cancelScheduledValues(0); s.buses[k].gain.value = s.volumes[k]; }
    s.setMaterial(m === 'win' ? 'ivory' : m); s.play(play);
    const r = await x.startRendering(), a = new Int16Array(r.length * 2);
    for (let c = 0; c < 2; c++) { const d = r.getChannelData(c); for (let i = 0; i < r.length; i++) a[i * 2 + c] = Math.max(-1, Math.min(1, d[i])) * 32767; }
    let t = ''; const u = new Uint8Array(a.buffer); for (let i = 0; i < u.length; i += 8192) t += String.fromCharCode(...u.subarray(i, i + 8192));
    return btoa(t);
  }, [name, play, secs]);
  const raw = join(out, name + '.pcm'), mp3 = join(out, name + '.mp3');
  writeFileSync(raw, Buffer.from(pcm, 'base64'));
  // (as loud as in the game beside each other; a short fade at the end, so nothing stops with a tick)
  execFileSync('ffmpeg', ['-v', 'error', '-y', '-f', 's16le', '-ar', '44100', '-ac', '2', '-i', raw, '-af', `afade=t=out:st=${secs - 0.15}:d=0.15`, ...(name === 'win' ? ['-b:a', '96k'] : ['-ac', '1', '-b:a', '64k']), mp3]);
  rmSync(raw);
  console.log(name, Math.round(statSync(mp3).size / 1024), 'KB', execFileSync('bash', ['-c', `ffmpeg -hide_banner -i '${mp3}' -af volumedetect -f null - 2>&1 | grep -o 'm[ae][xa]n*_volume: [-0-9.]* dB' | tr '\\n' ' '`]).toString());
}
await b.close();
