// Packs the embedded audio into sidecar files for the Artifact build:
// dist-artifact/audio/<name>.json ({ parts, index: key -> [part, offset, length] }) and <name>-<part>.mp3.
import { mkdirSync, readdirSync, readFileSync, writeFileSync } from 'node:fs';

// Each .mp3 part stays under 12 MB (the host serves files up to 15 MB).
const PART = 12 * 1024 * 1024;

function pack(name, entries) {
  const index = {};
  const parts = [[]];
  let at = 0;
  let total = 0;
  for (const [key, url] of entries) {
    const bytes = Buffer.from(url.slice(url.indexOf(',') + 1), 'base64');
    if (at + bytes.length > PART && at > 0) {
      parts.push([]);
      at = 0;
    }
    index[key] = [parts.length - 1, at, bytes.length];
    parts[parts.length - 1].push(bytes);
    at += bytes.length;
    total += bytes.length;
  }
  mkdirSync('dist-artifact/audio', { recursive: true });
  writeFileSync(`dist-artifact/audio/${name}.json`, JSON.stringify({ parts: parts.length, index }));
  parts.forEach((p, i) => writeFileSync(`dist-artifact/audio/${name}-${i}.mp3`, Buffer.concat(p)));
  console.log(`audio/${name}: ${entries.length} clips in ${parts.length} part(s), ${(total / 1024) | 0} KB`);
}

// Mei's narration lives in numbered parts, src/audio/narration.gen.<n>.ts (each under GitHub's size
// limit, written by scripts/record-narration.py); an old single narration.gen.ts still works.
const narrFiles = readdirSync('src/audio')
  .filter((f) => /^narration\.gen\.\d+\.ts$/.test(f))
  .sort((a, b) => Number(a.split('.')[2]) - Number(b.split('.')[2]));
const narr = (narrFiles.length ? narrFiles : ['narration.gen.ts']).map((f) => readFileSync(`src/audio/${f}`, 'utf8')).join('\n');
pack('narration', [...narr.matchAll(/"([0-9a-z]+)": '(data:audio\/mpeg;base64,[^']+)'/g)].map((m) => [m[1], m[2]]));

// Mei's Atelier pitches, fetched only when an item's View pop-over opens.
const pitch = readFileSync('src/audio/pitch.gen.ts', 'utf8');
pack('pitch', [...pitch.matchAll(/"([0-9a-z]+)": '(data:audio\/mpeg;base64,[^']+)'/g)].map((m) => [m[1], m[2]]));

const callers = readFileSync('src/audio/callers.gen.ts', 'utf8');
const voices = JSON.parse(callers.slice(callers.indexOf('= [') + 2, callers.lastIndexOf(';')));
pack('callers', voices.flatMap((v) => Object.entries(v.clips).map(([p, url]) => [`${v.id}|${p}`, url])));

// The table sound effects (about 400 KB): fetched whole when sound starts, so the page itself
// carries no inline audio.
const sfx = readFileSync('src/audio/sfx.gen.ts', 'utf8');
const sfxEntries = [];
for (const m of sfx.matchAll(/(\w+): \[([\s\S]*?)\]/g)) {
  [...m[2].matchAll(/'(data:audio\/mpeg;base64,[^']+)'/g)].forEach((u, i) => sfxEntries.push([`${m[1]}|${i}`, u[1]]));
}
pack('sfx', sfxEntries);

// claude.ai keeps no more than 512 files for a page (jongclub.html is not one of them).
const files = readdirSync('dist-artifact', { recursive: true, withFileTypes: true }).filter((f) => f.isFile() && f.name !== 'jongclub.html').length;
console.log(`${files} files of the 512 that claude.ai keeps for a page`);
if (files > 512) process.exit(1);
