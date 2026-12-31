// The Play chapter's films (website/video/play*.mp4): a real India Rules hand, filmed in the game on a fake clock.
//   npx vite --port 5311 &  then  node website/tools/playfilm.cjs FRAMES_DIR [seconds=13] [warm discards=1] [seed=5] [wide|phone]
//   python3 website/tools/playfilm-encode.py FRAMES_DIR [play|play-phone]   (seeds differ run to run: retry another seed when a hand ends too soon)
// `phone` films the game as it stands on an upright phone, for the page on phones: a wide film cropped to fit there
// lost the players at both sides and the ends of the hand.
// Every timer, animation frame and clock in the page runs on Playwright's fake clock, stepped one film frame at a time,
// so the game keeps its own pace however slowly software drawing goes. You play as a newcomer: hints on, and your
// discard follows a short think.
const pw = require('/opt/node-tools/node_modules/playwright');
const fs = require('fs');
const [dir, secs = '13', warm = '1', seed = '5', shape = 'wide'] = process.argv.slice(2);
const FPS = 30;
// Under 501 px tall the game takes its classic layout (plates over the table): the table fills the wide picture.
const [W, H, DPR] = shape === 'phone' ? [390, 844, 2.5] : [960, 480, 2];
fs.mkdirSync(dir, { recursive: true });

(async () => {
  // The browser itself works at the film's pixel density. With only the page's own set, pictures taken straight from the
  // compositor come out at one pixel per point: half the size, and soft on the site.
  const b = await pw.chromium.launch({ args: ['--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', `--force-device-scale-factor=${DPR}`] });
  const ctx = await b.newContext({ viewport: { width: W, height: H }, deviceScaleFactor: DPR, hasTouch: true, isMobile: true });
  await ctx.addInitScript(() => {
    localStorage.setItem('jongclub.quality.v1', 'high');
    localStorage.setItem('jongclub.onboarded', '1');
    localStorage.setItem('jongclub.site.hints', '1');
    localStorage.setItem('jongclub.theme.v1', 'dark');
  });
  const page = await ctx.newPage();
  page.on('pageerror', (e) => console.log('page error:', e.message.slice(0, 300)));
  await page.clock.install({ time: new Date('2026-12-25T19:00:00Z') });
  await page.goto('http://localhost:5311/', { waitUntil: 'commit', timeout: 60000 });
  const tick = async (ms, real = 0) => {
    await page.clock.runFor(ms);
    if (real) await page.waitForTimeout(real);
  };
  const until = async (fn, what, limit = 600) => {
    for (let i = 0; i < limit; i++) {
      if (await page.evaluate(fn).catch(() => false)) return;
      await tick(100, 100);
    }
    throw new Error(`waited too long for ${what}`);
  };
  await until(() => !!window.jongclub, 'the game');
  await until(() => window.jongclub.table.backdrop.lit || window.jongclub.table.backdrop.baked, 'the room');
  await tick(1500, 1500);

  // Drawing off while the hand is played to the moment the film starts.
  await page.evaluate(() => {
    const R = window.jongclub.table.renderer;
    window.__draw = R.render;
    R.render = () => {};
  });
  await page.evaluate((seed) => {
    const app = window.jongclub;
    app.match?.abort();
    app.settings.autoDraw = true;
    app.startMatch({ ...app.lastConfig, variation: 'india', houseRules: {}, hints: true, timer: 0, pace: 'untimed', length: 'oneHand' }, { seed });
  }, +seed);

  // One look at the table: pass on calls, wave past the opening's prompts, and discard after a think.
  const act = (think) =>
    page.evaluate((think) => {
      const m = window.jongclub.match;
      if (!m) return { n: 0 };
      const t = m.table, p = m.game.state.phase, n = [...t.tiles.values()].filter((x) => x.loc === 'discard').length;
      const buttons = [...document.querySelectorAll('button')].filter((b) => b.getBoundingClientRect().width > 0 && !b.disabled);
      const named = (re) => buttons.find((b) => re.test(b.textContent.trim()));
      const pass = named(/^Pass$/i), next = named(/^(Skip ›|Skip|Start play|Continue|OK|Done|Got it)$/);
      const mine = p?.kind === 'turn' && p.seat === m.me && t.interactive.size > 0;
      window.__mineFor = mine ? (window.__mineFor || 0) + 1 : 0;
      if (pass) pass.click();
      else if (mine && window.__mineFor > think) {
        const hint = m.hintTile?.() ?? null;
        const id = hint != null && t.interactive.has(hint) ? hint : [...t.interactive].pop();
        t.onTileClick?.(id);
        t.onTileClick?.(id);
        window.__mineFor = 0;
      } else if (!mine) next?.click();
      return { n, over: p?.kind === 'handOver' };
    }, think);

  for (let i = 0; ; i++) {
    const s = await act(0);
    if (s.n >= +warm) break;
    // The page opens on a finished table; a hand that ends after it has begun is too short for the film.
    if (s.over && s.n > 0) { console.log('the hand ended before the film: try another seed'); process.exit(3); }
    if (i > 3000) throw new Error('the hand did not get going');
    await tick(100);
  }
  await page.evaluate(() => (window.jongclub.table.renderer.render = window.__draw));
  await tick(500, 300);

  const cdp = await ctx.newCDPSession(page);
  const frames = Math.round(+secs * FPS), step = 1000 / FPS;
  const t0 = Date.now();
  let endAt = -1;
  for (let f = 0; f < frames; f++) {
    // Your turn takes 1.4 s of thought (42 frames) so the hint has time to show.
    const s = await act(42);
    // A win ends the film a second and a half later, once the camera has gone to the winner; under ten seconds is too short.
    if (s.over && endAt < 0) {
      if (f < 9 * FPS - 45) { console.log(`the hand ended at frame ${f}: try another seed`); process.exit(3); }
      endAt = f + 45;
      console.log(`the hand ended at frame ${f}`);
    }
    if (f === endAt) break;
    // The game draws on every animation frame (60 a second); only the last before the picture is drawn.
    await page.evaluate(() => (window.jongclub.table.renderer.render = () => {}));
    await tick(step - 17);
    await page.evaluate(() => (window.jongclub.table.renderer.render = window.__draw));
    await tick(17);
    // Straight from the compositor: Playwright's own screenshot waits on an animation frame the fake clock never gives.
    const { data } = await cdp.send('Page.captureScreenshot', { format: 'jpeg', quality: 93 });
    const jpg = Buffer.from(data, 'base64');
    if (f === 0) {
      const at = jpg.indexOf(Buffer.from([0xff, 0xc0])) + 5, size = [jpg.readUInt16BE(at + 2), jpg.readUInt16BE(at)];
      if (size[0] !== W * DPR || size[1] !== H * DPR) throw new Error(`the pictures are ${size.join(' x ')}, not ${W * DPR} x ${H * DPR}`);
    }
    fs.writeFileSync(`${dir}/f${String(f).padStart(5, '0')}.jpg`, jpg);
    if (f % 30 === 0) console.log(`frame ${f}/${frames}, ${s.n} discards, ${((Date.now() - t0) / 1000).toFixed(0)} s`);
  }
  await b.close();
})().catch((e) => {
  console.error(e);
  process.exit(1);
});
