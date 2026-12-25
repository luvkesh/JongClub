// The Play section's picture (website/shots/play*.jpg): a real India Rules hand in the game, interface and all.
//   npx vite --port 5311 &  then  node website/tools/playshot.cjs OUT.png [discards=10] [seed=3]
// Hints on, so Mei's tip floats over the table as it does for a new player.
const pw = require('/opt/node-tools/node_modules/playwright');
const devices = require('../../perf/lib/devices.cjs');
const [out, discards = '10', seed = '3'] = process.argv.slice(2);
// Under 501 px tall the game uses its classic layout (plates over the table), as a landscape phone does, rather than the
// side console of a desktop window: the table fills the picture. 960 x 480 at 3.75 = 3600 x 1800.
devices.DEVICES.site = { w: 960, h: 480, dpr: 3.75, tier: 'high' };
(async () => {
  const b = await pw.chromium.launch({ args: ['--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const { page, play, step } = await devices.playOn(b, 'site', '5311', () => {
    localStorage.setItem('jongclub.site.hints', '1');
    // The website is dark: the game's dark theme, whatever the machine prefers.
    localStorage.setItem('jongclub.theme.v1', 'dark');
  });
  // The deal: another seed than the speed tests' one, for a hand still going when the picture is taken.
  await page.evaluate((seed) => { const app = window.jongclub, go = app.startMatch.bind(app); app.startMatch = (c, o) => go(c, { ...o, seed }); }, +seed);
  const n = await play(+discards);
  // The tip of a first game: turn hints on for the hand in play and let it show.
  await page.evaluate(() => { const m = window.jongclub.match; if (m) { m.config.hints = true; m.refreshHint?.(); } });
  await step(40);
  await page.waitForTimeout(800);
  await step(20);
  // Let passing remarks (Mei's tea) fade before the picture.
  for (let i = 0; i < 4; i++) { await step(40); await page.waitForTimeout(400); }
  await page.screenshot({ path: out, scale: 'device' });
  console.log(`${n} discards, ${out}`);
  await b.close();
})().catch((e) => { console.error(e); process.exit(1); });
