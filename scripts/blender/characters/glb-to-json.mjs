// node glb-to-json.mjs IN.glb OUT.gltf.json : the same model as glTF JSON with its buffer embedded,
// because the preview host serves .json but not .glb. GLTFLoader reads either.
import { readFileSync, writeFileSync } from 'node:fs';
const [src, out] = process.argv.slice(2);
const d = readFileSync(src);
if (d.readUInt32LE(0) !== 0x46546c67) throw new Error('not a GLB: ' + src);
const n = d.readUInt32LE(12);
const json = JSON.parse(d.subarray(20, 20 + n).toString('utf8'));
const m = d.readUInt32LE(20 + n);
const bin = d.subarray(28 + n, 28 + n + m);
json.buffers[0].uri = 'data:application/octet-stream;base64,' + bin.subarray(0, json.buffers[0].byteLength).toString('base64');
writeFileSync(out, JSON.stringify(json));
