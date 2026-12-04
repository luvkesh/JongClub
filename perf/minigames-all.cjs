// Opens every mini-game through its website link (?mini=<id>), taps a few tiles for real,
// plays it to the end, then checks the result sheet and the Jong Points paid.
// node perf/minigames-all.cjs URL OUTDIR PROFILE [ids,comma]   PROFILE = desktop | ipad | phone | sideways
const pw = require('/opt/node-tools/node_modules/playwright');
const fs = require('fs');
const [url, out, prof = 'desktop', only] = process.argv.slice(2);
fs.mkdirSync(out, { recursive: true });
const ALL = 'solitaire,connect,cascade,dimensions,triple,slide,tower,shuffle,memory,match3,timed,blitz,hex,colour,survival,treasure,boss,chain,rush,dungeon'.split(',');
const GAMES = only ? only.split(',') : ALL;
const VIEW = {
  desktop: { viewport: { width: 1440, height: 900 }, deviceScaleFactor: 1 },
  ipad: { viewport: { width: 1180, height: 820 }, deviceScaleFactor: 1, hasTouch: true },
  phone: { viewport: { width: 390, height: 844 }, deviceScaleFactor: 1, hasTouch: true, isMobile: true },
  sideways: { viewport: { width: 844, height: 390 }, deviceScaleFactor: 1, hasTouch: true, isMobile: true },
}[prof];
const log = (...a) => console.log(`[${prof}]`, ...a);
(async () => {
  const browser = await pw.chromium.launch({ args: ['--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  for (const id of GAMES) {
    const t0 = Date.now();
    const ctx = await browser.newContext(VIEW);
    const page = await ctx.newPage();
    const errs = [];
    await page.route(/fonts\.(googleapis|gstatic)\.com|ipapi|ipwho/, (r) => r.abort());
    page.on('pageerror', (e) => errs.push('PAGEERR ' + e.message + ' ' + (e.stack || '').split('\n').slice(1, 3).join(' | ')));
    page.on('console', (m) => m.type() === 'error' && !/ERR_TUNNEL|Failed to load resource|ERR_FAILED|net::/.test(m.text()) && errs.push('CONSOLE ' + m.text().slice(0, 300)));
    await page.addInitScript(() => {
      localStorage.setItem('jongclub.quality.v1', 'low');
      localStorage.setItem('jongclub.onboarded', '1');
    });
    try {
      await page.goto(`${url}?mini=${id}`, { timeout: 300000 });
      await page.waitForSelector('.mini-sheet .btn.primary', { timeout: 120000 });
      const sheet = await page.evaluate(() => ({ title: document.querySelector('.mini-sheet h3, .mini-sheet h2')?.textContent || document.querySelector('.mini-sheet')?.innerText.slice(0,40), hash: location.hash, search: location.search }));
      const s = await page.$('.mini-sheet');
      await page.screenshot({ path: `${out}/${prof}-${id}-setup.png` }).catch(() => {});
      const sheetBox = await s.boundingBox();
      const vw = VIEW.viewport;
      const sheetOff = sheetBox && (sheetBox.x < -1 || sheetBox.x + sheetBox.width > vw.width + 1);
      await page.click('.mini-sheet .btn.primary');
      await page.waitForFunction(() => window.jongMini?.debug?.session, null, { timeout: 120000 });
      await page.waitForTimeout(1500);
      // The first-time how-to sheet.
      await page.waitForFunction(() => !window.jongMini.app.modal.hidden, null, { timeout: 8000 }).catch(() => {});
      await page.evaluate(() => { const md = window.jongMini.app.modal; if (!md.hidden) md.querySelector('.btn.primary')?.click(); });
      await page.waitForTimeout(1200);
      const jp0 = await page.evaluate(() => window.jongMini.app.profile.jongPoints);
      // Tile size on screen: the projected width of a live tile, in CSS px.
      const size = await page.evaluate(() => {
        const m = window.jongMini;
        const b = m.debug.board;
        const t = m.app.table;
        const ids = b.ids().filter((i) => b.tiles.get(i)?.alive);
        if (!ids.length) return null;
        let min = 1e9;
        for (const i of ids.slice(0, 40)) {
          const p = b.pose(i).pos;
          const a = b.toScreen(p.clone().setX(p.x - b.w / 2), t.camera, t.renderer.domElement);
          const c = b.toScreen(p.clone().setX(p.x + b.w / 2), t.camera, t.renderer.domElement);
          min = Math.min(min, Math.hypot(c.x - a.x, c.y - a.y));
        }
        // Any tile off screen?
        const r = t.renderer.domElement.getBoundingClientRect();
        let off = 0;
        for (const i of ids) {
          const q = m.debug.screenOf(i);
          if (q.x < r.left - 2 || q.x > r.right + 2 || q.y < r.top - 2 || q.y > r.bottom + 2) off++;
        }
        return { minPx: Math.round(min), tiles: ids.length, off };
      });
      // A few real taps: pick a suggested move and tap its tiles where they are drawn.
      let tapped = 0;
      for (let k = 0; k < 2; k++) {
        const pts = await page.evaluate((id) => {
          const m = window.jongMini;
          const s = m.debug.session;
          let ids = s.suggest?.();
          if (id === 'memory') ids = [0, 1];
          if (id === 'rush' || id === 'dungeon' || id === 'treasure' || id === 'colour' || id === 'slide' || id === 'match3') return [];
          if (!ids || !ids.length) return [];
          if (id === 'chain') ids = [ids[0]];
          return ids.map((i) => m.debug.screenOf(i));
        }, id);
        if (!pts.length) break;
        for (const p of pts) {
          if (VIEW.hasTouch) await page.touchscreen.tap(p.x, p.y);
          else await page.mouse.click(p.x, p.y);
          await page.waitForTimeout(250);
        }
        tapped++;
        await page.waitForTimeout(900);
      }
      const tapStat = await page.evaluate(() => {
        const st = [...document.querySelectorAll('.mini-hud .stat, .mini-stat')].map((e) => e.textContent.trim()).join(' | ');
        return st;
      });
      await page.screenshot({ path: `${out}/${prof}-${id}-play.png` }).catch(() => {});
      // Play to the end through the session.
      const res = await page.evaluate(async (id) => {
        const wait = (ms) => new Promise((r) => setTimeout(r, ms));
        const m = window.jongMini;
        const t0 = Date.now();
        let steps = 0,
          stuck = 0;
        while (!m.finished && Date.now() - t0 < 170000) {
          const s = m.debug.session;
          if (s.busy) {
            await wait(120);
            continue;
          }
          let ids = null;
          try {
            if (id === 'rush') ids = [10 + s.p.choices.indexOf(s.p.answer)];
            else if (id === 'dungeon') {
              const p = s.plan?.();
              const nb = s.g.near(s.at).filter((c) => s.g.rooms[c].t !== 'door' || s.hasKey);
              const fresh = nb.filter((c) => !s.seen.has(c));
              const nxt = p?.[0] ?? (fresh.length ? fresh[0] : nb[Math.floor(Math.random() * nb.length)]);
              s.step(nxt);
              steps++;
              await wait(350);
              continue;
            } else if (id === 'treasure') {
              const p = s.g.proven();
              ids = [p >= 0 ? p : [...Array(s.kinds.length).keys()].find((c) => !s.g.open.has(c))];
            } else if (id === 'colour') {
              if (!window.__plan?.length) window.__plan = new s.g.constructor(s.g.lanes.map((l) => [...l])).solve(200000);
              const mv = window.__plan;
              if (!mv?.length) {
                stuck++;
                if (stuck > 5) break;
                await wait(300);
                continue;
              }
              const [a, b] = mv.shift();
              s.lane(a);
              s.lane(b);
              steps++;
              await wait(320);
              continue;
            } else if (id === 'memory') {
              const left = s.kinds.map((k, i) => i).filter((i) => !s.done.has(i) && !s.up.has(i));
              if (!left.length) {
                await wait(300);
                continue;
              }
              const a = left[0];
              const b = left.find((j) => j !== a && s.kinds[j] === s.kinds[a]);
              ids = [a, b];
            } else if (id === 'slide' && !s.g.pairs().length && s.g.slideMove()) {
              const [t, x, y] = s.g.slideMove();
              if (s.sel !== t) s.onPick(t);
              s.slideTo(x, y);
              steps++;
              await wait(700);
              continue;
            } else ids = s.suggest();
          } catch (e) {
            return { err: String(e), steps };
          }
          if (ids === null) {
            if (s.shuffle && m.session.canUse?.('shuffle') !== false) s.shuffle();
            else stuck++;
            if (stuck > (id === 'survival' ? 400 : 20)) break;
            await wait(350);
            continue;
          }
          if (!ids.length) {
            stuck++;
            if (stuck > 400) break;
            await wait(150);
            continue;
          }
          if (id === 'chain') ids = [ids[0]];
          for (const t of ids) s.onPick(t);
          steps++;
          await wait(id === 'chain' ? 500 : 260);
        }
        await wait(2500);
        const modal = m.app.modal.hidden ? null : m.app.modal;
        const shown = modal?.querySelector('.mini-pay-n')?.textContent ?? null;
        return {
          steps,
          stuck,
          finished: m.finished,
          title: modal?.querySelector('.results-title')?.textContent ?? null,
          shown,
          jp: m.app.profile.jongPoints,
          stored: JSON.parse(localStorage.getItem('jongclub.minigames.v1') || '{}').totalEarned,
        };
      }, id);
      await page.screenshot({ path: `${out}/${prof}-${id}-end.png` }).catch(() => {});
      // Result sheet fits the screen?
      const fit = await page.evaluate(() => {
        const md = window.jongMini.app.modal; const c = md.hidden ? null : md.querySelector('.card') || md.firstElementChild;
        if (!c) return null;
        const r = c.getBoundingClientRect();
        const btns = [...c.querySelectorAll('button')].filter((b) => {
          const q = b.getBoundingClientRect();
          return q.bottom > innerHeight + 1 || q.right > innerWidth + 1 || q.left < -1 || b.scrollWidth > b.clientWidth + 1;
        }).length;
        return { h: Math.round(r.height), over: r.bottom > innerHeight + 1 || r.top < -1, clippedBtns: btns };
      });
      const paidOk = res.shown == null ? 'NO SHEET' : +res.shown.replace(/[^\d]/g, '') === res.jp - jp0 ? 'ok' : `MISMATCH shown ${res.shown} jp ${jp0}->${res.jp}`;
      log(id, JSON.stringify({ title: sheet.title, hash: sheet.hash, search: sheet.search, sheetOff, size, tapped, tapStat: tapStat.slice(0, 80), ...res, paidOk, fit }), Math.round((Date.now() - t0) / 1000) + 's');
    } catch (e) {
      log(id, 'FAIL', String(e).split('\n')[0]);
      await page.screenshot({ path: `${out}/${prof}-${id}-fail.png` }).catch(() => {});
    }
    for (const e of errs) log(id, e);
    await ctx.close();
  }
  await browser.close();
})();
