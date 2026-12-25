// A picture of a real match, interface and all, on an emulated device:
//   npx vite --port 5311 &  then  node perf/match-shot.cjs OUT.png [ipad|ipadp|phone|phonel|desk] [discards] [port]
const pw = require('/opt/node-tools/node_modules/playwright');
const { playOn } = require('./lib/devices.cjs');
const [out, dev = 'ipad', discards = '12', port = '5311'] = process.argv.slice(2);
(async () => {
  const b = await pw.chromium.launch({ args: ['--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const { page, play, step } = await playOn(b, dev, port);
  const n = await play(+discards);
  const calls = await step(60);
  await page.screenshot({ path: out, scale: 'device' });
  console.log(`${dev}: ${n} discards, ${calls} draws, ${out}`);
  await b.close();
})().catch((e) => {
  console.error(e);
  process.exit(1);
});
