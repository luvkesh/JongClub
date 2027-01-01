// How much graphics memory the page really asks for, counted at the WebGL calls: Home, then the table after some play.
//   npx vite --port 5311 &  then  node perf/gpu-memory.cjs [ipad|ipadp|phone|desk] [port]
// Limits (textures): 150 MB on an iPad or phone, 250 MB on a desktop. TOP=1 lists the biggest.
// WEAR='cinnabar,calcutta-club,rack-lacquer;jade,,' puts a tile set, table and rack on, one outfit after the other
// (a gap keeps what is worn); WEAR=all goes through every one of them and back to the first: nothing may stay behind.
// SEATS=rohan-kapoor,Mei,priya-raman is who sits with you. FACES=1 then goes through The Atelier's outfits and accessories,
// which are drawn on your own figure, and counts again.
const pw = require('/opt/node-tools/node_modules/playwright');
const { playOn } = require('./lib/devices.cjs');
const [dev = 'ipad', port = '5311'] = process.argv.slice(2);

/** Runs in the page before anything else: keeps a list of every texture, renderbuffer and buffer and its size. */
const count = () => {
  const P = WebGL2RenderingContext.prototype;
  // Bytes a texel, by internal format.
  const BYTES = {
    0x8058: 4, 0x8c43: 4, 0x8229: 1, 0x822b: 2, 0x8051: 3, 0x8c41: 3, 0x881a: 8, 0x822d: 2, 0x822f: 4, 0x8814: 16, 0x81a6: 4, 0x8cac: 4,
    0x88f0: 4, 0x8cad: 8, 0x8c3a: 4, 0x81a5: 2, 0x1908: 4, 0x1907: 3, 0x1903: 1, 0x822e: 4, 0x8230: 8, 0x8232: 1, 0x8d7c: 4,
  };
  const all = (window.__gpu = { tex: new Map(), rb: new Map(), buf: new Map(), odd: {} });
  const bytes = (f) => {
    if (!BYTES[f]) all.odd[f] = (all.odd[f] || 0) + 1;
    return BYTES[f] || 4;
  };
  const CUBE = 0x8513, VOLUME = 0x806f;
  const BINDING = { 0x0de1: 0x8069, [VOLUME]: 0x806a, 0x8c1a: 0x8c1d, [CUBE]: 0x8514 };
  const bound = (gl, target) => gl.getParameter(BINDING[target >= 0x8515 && target <= 0x851a ? CUBE : target]);
  const after = (name, f) => {
    const real = P[name];
    P[name] = function (...a) {
      const r = real.apply(this, a);
      try { f(this, a); } catch (e) { all.odd[name] = String(e); }
      return r;
    };
  };
  const levels = (n, size) => Array.from({ length: n }, (_, i) => size(i)).reduce((a, b) => a + b, 0);
  const half = (v, i) => Math.max(1, v >> i);
  after('texStorage2D', (gl, [t, n, f, w, h]) => all.tex.set(bound(gl, t), { bytes: levels(n, (i) => half(w, i) * half(h, i)) * bytes(f) * (t === CUBE ? 6 : 1), size: `${w}x${h}`, f }));
  after('texStorage3D', (gl, [t, n, f, w, h, d]) => all.tex.set(bound(gl, t), { bytes: levels(n, (i) => half(w, i) * half(h, i) * (t === VOLUME ? half(d, i) : d)) * bytes(f), size: `${w}x${h}x${d}`, f }));
  after('texImage3D', (gl, [t, , f, w, h, d]) => all.tex.set(bound(gl, t), { bytes: w * h * d * bytes(f), size: `${w}x${h}x${d}`, f }));
  after('texImage2D', (gl, a) => {
    const [t, level, f] = a, s = a[5];
    const w = a.length > 6 ? a[3] : s.width || s.videoWidth || s.naturalWidth || 0, h = a.length > 6 ? a[4] : s.height || s.videoHeight || s.naturalHeight || 0;
    const tex = bound(gl, t);
    if (!tex) return;
    const e = all.tex.get(tex) || { f };
    (e.parts ||= {})[`${t}:${level}`] = w * h * bytes(f);
    if (!level) Object.assign(e, { size: `${w}x${h}`, f });
    e.bytes = Object.values(e.parts).reduce((x, y) => x + y, 0);
    all.tex.set(tex, e);
  });
  after('generateMipmap', (gl, [t]) => {
    const e = all.tex.get(bound(gl, t));
    if (e?.parts && !e.mips) Object.assign(e, { mips: true, bytes: (e.bytes * 4) / 3 });
  });
  after('deleteTexture', (_, [t]) => all.tex.delete(t));
  after('renderbufferStorage', (gl, [, f, w, h]) => all.rb.set(gl.getParameter(0x8ca7), { bytes: w * h * bytes(f) }));
  after('renderbufferStorageMultisample', (gl, [, n, f, w, h]) => all.rb.set(gl.getParameter(0x8ca7), { bytes: w * h * n * bytes(f) }));
  after('deleteRenderbuffer', (_, [t]) => all.rb.delete(t));
  after('bufferData', (gl, [t, d]) => {
    const b = gl.getParameter({ 0x8893: 0x8895, 0x8a11: 0x8a28 }[t] || 0x8894);
    if (b) all.buf.set(b, { bytes: typeof d === 'number' ? d : d.byteLength });
  });
  after('deleteBuffer', (_, [t]) => all.buf.delete(t));
};

(async () => {
  const b = await pw.chromium.launch({ args: ['--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const { page, play, step, wear } = await playOn(b, dev, port, count);
  const show = async (where) => {
    const r = await page.evaluate(() => {
      const g = window.__gpu, mb = (m) => +([...m.values()].reduce((a, x) => a + x.bytes, 0) / 1048576).toFixed(1);
      const kinds = {};
      for (const x of g.tex.values()) {
        const k = (kinds[`${x.size} format ${x.f.toString(16)}`] ||= [0, 0]);
        k[0] += x.bytes / 1048576;
        k[1]++;
      }
      const top = Object.entries(kinds).sort((a, b) => b[1][0] - a[1][0]).slice(0, 24).map(([k, [m, n]]) => `  ${m.toFixed(1)} MB  ${n} of ${k}`);
      return { tex: mb(g.tex), n: g.tex.size, rb: mb(g.rb), buf: mb(g.buf), top, odd: JSON.stringify(g.odd) };
    });
    console.log(`${dev}, ${where}: textures ${r.tex} MB (${r.n}), other render targets ${r.rb} MB, geometry ${r.buf} MB${r.odd === '{}' ? '' : ` (not counted exactly: ${r.odd})`}`);
    if (process.env.TOP) console.log(r.top.join('\n'));
  };
  await step(10);
  await show('Home');
  const n = await play(16, 1, (process.env.SEATS || '').split(',').filter(Boolean));
  const calls = await step(60);
  await show(`the table with ${n} discards, ${calls} draws`);
  let outfits = (process.env.WEAR || '').split(';').filter(Boolean).map((o) => o.split(','));
  if (process.env.WEAR === 'all') {
    const [sets, tables, racks] = await page.evaluate(async () => {
      const { CATALOG } = await import('/src/cosmetics/catalog.ts');
      return ['tileSet', 'table', 'rack'].map((slot) => CATALOG.filter((c) => c.category === slot && c.id !== 'auto').map((c) => c.id));
    });
    outfits = [...sets.map((id) => [id]), ...tables.map((id) => ['', id]), ...racks.map((id) => ['', '', id]), [sets[0], tables[0], racks[0]]];
  }
  for (const [set, table, rack] of outfits) {
    await wear(set, table, rack);
    const calls = await step(3);
    await show(`in ${[set, table, rack].filter(Boolean).join(', ')}, ${calls} draws`);
  }
  if (process.env.FACES) {
    for (const [i, kind] of ['Avatars', 'Avatar accessories', 'Frames', 'Avatars'].entries()) {
      await page.evaluate((kind) => {
        const app = window.jongclub;
        app.match?.abort();
        if (app.screen !== 'atelier') app.go('atelier');
        setTimeout(() => [...document.querySelectorAll('.cc-cats button')].find((b) => b.textContent.trim() === kind)?.click(), 300);
      }, kind);
      await page.waitForTimeout(1500);
      await page.waitForFunction(() => document.querySelector('.av-prev > img') && !document.querySelector('.av-prev > svg'), null, { timeout: 60000 }).catch(() => console.log(kind, 'still has flat drawings'));
      await step(3);
      await show(`${kind} in The Atelier${i === 3 ? ' again' : ''}`);
    }
  }
  await b.close();
})().catch((e) => {
  console.error(e);
  process.exit(1);
});
