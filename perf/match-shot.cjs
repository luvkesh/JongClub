// A picture of a real match, interface and all, on an emulated device:
//   npx vite --port 5311 &  then  node perf/match-shot.cjs OUT.png [ipad|ipadp|phone|phonel|desk] [discards] [port]
// WEAR=jade,calcutta-club,rack-jade,jaipur puts a tile set, a table and a rack on, and moves to a room (any may be left
// empty). TIER=low draws it for a weak device. With 0 discards it is a picture of Home. WIN=1|2|3 is where the camera goes
// when the player on your right, across or on your left wins. SEATS=Vanessa,Sora,rohan-kapoor is who sits
// with you, from your right round: one of the ten, or a member of the club by id (src/club/roster.ts).
const pw = require('/opt/node-tools/node_modules/playwright');
const { playOn, DEVICES } = require('./lib/devices.cjs');
const [out, dev = 'ipad', discards = '12', port = '5311'] = process.argv.slice(2);
(async () => {
  const b = await pw.chromium.launch({ args: ['--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  if (process.env.TIER) DEVICES[dev].tier = process.env.TIER;
  const { page, play, step, wear } = await playOn(b, dev, port);
  const n = +discards ? await play(+discards, 1, (process.env.SEATS || '').split(',').filter(Boolean)) : 0;
  if (process.env.WEAR) await wear(...process.env.WEAR.split(','));
  if (process.env.WIN)
    await page.evaluate((side) => {
      const { me, table } = window.jongclub.match, seat = (me + side) % 4;
      table.winShot(seat);
      table.cheer?.([seat]);
    }, +process.env.WIN);
  const calls = await step(+(process.env.STEPS || 60));
  await page.screenshot({ path: out, scale: 'device' });
  console.log(`${dev}: ${n} discards, ${calls} draws, ${out}`);
  await b.close();
})().catch((e) => {
  console.error(e);
  process.exit(1);
});
