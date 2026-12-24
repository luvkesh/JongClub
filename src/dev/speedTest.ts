// Labs: the speed test. Opened by a link ending in #speed (or from Labs), it seats you at a practice
// table for about half a minute and measures how much this device's graphics chip can draw. The cloud
// machines the game is built on have no graphics chip, so only a real iPad, phone or laptop can say.
//
// It draws the same table several times over in every frame and finds how many copies still hold 60
// frames a second: that number is the room there is for richer materials, light and rooms. The result
// is saved to the page's own store where there is one (the claude.ai preview) and can be copied.

import type { App } from '../ui/app';
import type { TableRenderer } from '../render/table3d';
import { h } from '../ui/dom';
import { runtime } from '../net/room';
import './dev.css';

/** One step of the ladder: `k` copies of the scene in every frame, and how long frames then took. */
interface Rung {
  k: number;
  ms: number;
  p95: number;
}

export interface SpeedResult {
  at: string;
  build: string;
  tier: string;
  gpu: string;
  ua: string;
  screen: string;
  canvas: string;
  /** What one frame of the table holds. */
  table: { calls: number; triangles: number; textures: number; programs: number };
  /** Copies of the table (and of the room, seen from Home) drawn per frame. */
  tableRungs: Rung[];
  roomRungs: Rung[];
  /** The most copies that still held 60 frames a second. */
  tableRoom: number;
  roomRoom: number;
  limits: Record<string, number | boolean>;
  /** Which kinds of file and code this host lets a page use. */
  host: Record<string, string>;
}

/** Up to this many ms a frame counts as holding 60 a second (a little timer jitter allowed). */
const HOLDS = 17.9;
const LADDER = [1, 2, 3, 4, 6, 8, 12, 16];

const wait = (ms: number) => new Promise<void>((r) => window.setTimeout(r, ms));
const median = (a: number[]) => [...a].sort((x, y) => x - y)[a.length >> 1] ?? 0;
const share = (a: number[], q: number) => [...a].sort((x, y) => x - y)[Math.min(a.length - 1, Math.floor(a.length * q))] ?? 0;

/** Draw the scene `k` times in every frame for a while and time the frames. */
async function rung(table: TableRenderer, k: number, ms = 1300): Promise<Rung> {
  const r = table.renderer;
  const draw = r.render.bind(r);
  const at: number[] = [];
  // The first draw of a frame carries its time; the copies follow it.
  let inside = false;
  r.render = (scene, camera) => {
    if (inside) return draw(scene, camera);
    at.push(performance.now());
    inside = true;
    for (let i = 0; i < k; i++) draw(scene, camera);
    inside = false;
  };
  const stop = performance.now() + ms + 350;
  const sway = () => {
    // The camera sways the whole time, so every frame is a full, moving one.
    table.wake(300);
    if (table.viewAdjustable) table.setYaw(Math.sin(performance.now() / 420) * 9);
    if (performance.now() < stop) requestAnimationFrame(sway);
  };
  sway();
  await wait(ms + 350);
  r.render = draw;
  const from = (at[0] ?? 0) + 350;
  const gaps = at.slice(1).map((t, i) => [t, t - at[i]] as const).filter(([t, d]) => t > from && d < 1000).map(([, d]) => d);
  // No frame came back within a second: as slow as the scale goes.
  if (!gaps.length) return { k, ms: 1000, p95: 1000 };
  return { k, ms: +median(gaps).toFixed(1), p95: +share(gaps, 0.95).toFixed(1) };
}

async function ladder(table: TableRenderer, step: (k: number) => void): Promise<{ rungs: Rung[]; room: number }> {
  const rungs: Rung[] = [];
  for (const k of LADDER) {
    step(k);
    const r = await rung(table, k);
    rungs.push(r);
    if (r.ms > HOLDS) break;
  }
  return { rungs, room: Math.max(0, ...rungs.filter((r) => r.ms <= HOLDS).map((r) => r.k)) };
}

/** What the page's host allows: file kinds beside the page, workers, WebAssembly. */
async function hostChecks(): Promise<Record<string, string>> {
  const out: Record<string, string> = {};
  const file = async (name: string) => {
    try {
      const r = await fetch(`probe/${name}`);
      const b = r.ok ? (await r.arrayBuffer()).byteLength : 0;
      out[name] = `${r.status} ${b} ${r.headers.get('content-type') ?? ''}`;
    } catch (e) {
      out[name] = `blocked: ${(e as Error).message}`.slice(0, 80);
    }
  };
  await Promise.all(['t.ktx2', 't.wasm', 't.bin', 't.json', 't.webp', 't.js'].map(file));
  // The smallest valid module: a header and nothing else.
  const tiny = new Uint8Array([0, 97, 115, 109, 1, 0, 0, 0]);
  try {
    await WebAssembly.compile(tiny);
    out.wasm = 'ok';
  } catch (e) {
    out.wasm = `blocked: ${(e as Error).message}`.slice(0, 80);
  }
  try {
    const src = `onmessage=async()=>{try{await WebAssembly.compile(new Uint8Array([${tiny}]));postMessage('ok')}catch(e){postMessage('no wasm: '+e.message)}}`;
    const w = new Worker(URL.createObjectURL(new Blob([src], { type: 'text/javascript' })));
    out.worker = await Promise.race([
      new Promise<string>((r) => {
        w.onmessage = (e) => r(String(e.data));
        w.onerror = (e) => r(`error ${e.message ?? ''}`);
        w.postMessage(0);
      }),
      wait(3000).then(() => 'no answer'),
    ]);
    w.terminate();
  } catch (e) {
    out.worker = `blocked: ${(e as Error).message}`.slice(0, 80);
  }
  return out;
}

function limits(table: TableRenderer): Record<string, number | boolean> {
  const gl = table.renderer.getContext() as WebGL2RenderingContext;
  const has = (n: string) => !!gl.getExtension(n);
  return {
    maxTexture: gl.getParameter(gl.MAX_TEXTURE_SIZE),
    maxLayers: gl.getParameter(gl.MAX_ARRAY_TEXTURE_LAYERS),
    units: gl.getParameter(gl.MAX_TEXTURE_IMAGE_UNITS),
    samples: gl.getParameter(gl.MAX_SAMPLES),
    aniso: table.renderer.capabilities.getMaxAnisotropy(),
    astc: has('WEBGL_compressed_texture_astc'),
    etc: has('WEBGL_compressed_texture_etc'),
    s3tc: has('WEBGL_compressed_texture_s3tc'),
    bptc: has('EXT_texture_compression_bptc'),
    halfFloat: has('EXT_color_buffer_half_float') || has('EXT_color_buffer_float'),
    floatLinear: has('OES_texture_float_linear'),
    timer: has('EXT_disjoint_timer_query_webgl2'),
  };
}

function gpuName(table: TableRenderer) {
  const gl = table.renderer.getContext();
  const ext = gl.getExtension('WEBGL_debug_renderer_info');
  return String(ext ? gl.getParameter(ext.UNMASKED_RENDERER_WEBGL) : gl.getParameter(gl.RENDERER));
}

/** The whole test, reporting how far it has got (0 to 1). */
export async function measure(app: App, progress: (p: number, what: string) => void): Promise<SpeedResult> {
  const table = app.table;
  // The governor would shed work as the ladder climbs: hold it still while measuring.
  const tick = table.governor.tick;
  table.governor.tick = () => {};
  const speed = app.settings.speed;
  try {
    progress(0.04, 'Drawing the room');
    if (app.match) app.match.abort();
    await wait(1200);
    const room = await ladder(table, (k) => progress(0.05 + 0.35 * (LADDER.indexOf(k) / LADDER.length), 'Drawing the room'));
    progress(0.42, 'Dealing a practice hand');
    app.settings.speed = 'minimal';
    app.startMatch({ ...app.lastConfig, variation: 'india', houseRules: {}, hints: false, timer: 0, pace: 'untimed', length: 'oneHand' });
    // Past the ceremony and the deal, whichever way it goes: the table only has to be laid.
    for (let i = 0; i < 40; i++) {
      await wait(250);
      const skip = [...document.querySelectorAll('button')].find((b) => /^(Skip ›|Skip|Start play)$/.test(b.textContent?.trim() ?? '') && b.getBoundingClientRect().width > 0);
      skip?.click();
      if ([...document.querySelectorAll('.hud-hand, .tray')].length && i > 14) break;
      if (app.match && app.match.game.state.phase.kind === 'turn' && i > 12) break;
    }
    await wait(900);
    const before = table.tableView;
    const t = await ladder(table, (k) => progress(0.55 + 0.35 * (LADDER.indexOf(k) / LADDER.length), 'Drawing the table'));
    table.setTableView(before);
    progress(0.92, 'Checking what this page may load');
    const host = await hostChecks();
    const info = table.renderer.info;
    const c = table.renderer.domElement;
    return {
      at: new Date().toISOString(),
      build: typeof __BUILD_ID__ === 'string' ? __BUILD_ID__ : 'dev',
      tier: table.quality,
      gpu: gpuName(table),
      ua: navigator.userAgent,
      screen: `${screen.width}x${screen.height} @${devicePixelRatio}, window ${innerWidth}x${innerHeight}`,
      canvas: `${c.width}x${c.height}`,
      table: { calls: info.render.calls, triangles: info.render.triangles, textures: info.memory.textures, programs: info.programs?.length ?? 0 },
      tableRungs: t.rungs,
      roomRungs: room.rungs,
      tableRoom: t.room,
      roomRoom: room.room,
      limits: limits(table),
      host,
    };
  } finally {
    table.governor.tick = tick;
    app.settings.speed = speed;
    app.match?.abort();
  }
}

declare const __BUILD_ID__: string | undefined;

/** Saves a result where Claude can read it (the preview's own store); false where there is none. */
async function save(r: SpeedResult): Promise<boolean> {
  try {
    const db = (await runtime()?.use('db')) as { doc(p: string): { set(v: unknown): Promise<unknown> } } | null | undefined;
    if (!db) return false;
    await db.doc(`speed/${r.at.replace(/[^0-9]/g, '').slice(0, 14)}`).set(JSON.parse(JSON.stringify(r)));
    return true;
  } catch {
    return false;
  }
}

/** The card that runs the test and shows its result. */
export function openSpeedTest(app: App) {
  document.querySelector('.speed-test')?.remove();
  const title = h('h3', {}, 'Speed test');
  const text = h('p', { class: 'muted' }, 'This plays with the table for about 30 seconds to see how much this device can draw. Please keep the screen on and leave it alone while it runs.');
  const bar = h('i', {});
  const track = h('div', { class: 'speed-bar', hidden: true }, bar);
  const row = h('div', { class: 'row speed-row' });
  const box = h('div', { class: 'card speed-test', role: 'dialog', 'aria-label': 'Speed test' }, title, text, track, row);
  const close = h('button', { class: 'btn ghost', onclick: () => box.remove() }, 'Close');
  const run = async () => {
    row.replaceChildren();
    track.hidden = false;
    box.classList.add('running');
    try {
      const r = await measure(app, (p, what) => {
        bar.style.width = `${Math.round(p * 100)}%`;
        text.textContent = `${what}…`;
      });
      const saved = await save(r);
      const first = r.tableRungs[0];
      title.textContent = r.tableRoom >= 1 ? 'This device keeps up' : 'This device falls behind';
      text.textContent =
        r.tableRoom >= 1
          ? `The table holds 60 frames a second, and still does with ${r.tableRoom} ${r.tableRoom === 1 ? 'copy' : 'copies'} of it in every frame. The full room holds with ${r.roomRoom}.`
          : `One frame of the table takes ${first?.ms ?? 0} ms here; 60 frames a second needs under 17.`;
      const note = h('p', { class: 'muted' }, saved ? 'The result is saved. There is nothing else to do.' : 'Copy the result and paste it into the chat.');
      text.after(note);
      const copy = h('button', { class: 'btn primary', onclick: () => void navigator.clipboard?.writeText(JSON.stringify(r)).then(() => (copy.textContent = 'Copied'), () => {}) }, 'Copy result');
      row.replaceChildren(copy, close);
      (window as unknown as { jongclubSpeed: SpeedResult }).jongclubSpeed = r;
    } catch (e) {
      title.textContent = 'The test stopped';
      text.textContent = String((e as Error).message ?? e);
      row.replaceChildren(close);
    }
    track.hidden = true;
    box.classList.remove('running');
  };
  row.append(h('button', { class: 'btn primary', onclick: () => void run() }, 'Start'), close);
  document.body.append(box);
}

/** Opens the test for a link ending in #speed, on load or later. */
export function watchSpeedLink(app: App, asked: boolean) {
  if (asked) openSpeedTest(app);
  window.addEventListener('hashchange', () => location.hash === '#speed' && openSpeedTest(app));
}
