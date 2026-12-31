// The picture that goes with a link to the site (share/og-1200x630.jpg): the crest and the name over the club's table.
//   cd website/tools/scenes && python render.py share /tmp/share.exr layer=all k=1 samples=48
//   python3 -m http.server 4216 -d website   and then   node website/tools/share.cjs /tmp/share.png
// where share.png is what `python publish.py /tmp share` writes beside the render (scenes/publish.py).
const { chromium } = require('playwright');
const fs = require('fs');
const path = require('path');
const [, , src, out = path.join(__dirname, '..', 'share', 'og-1200x630.jpg'), base = 'http://localhost:4216/'] = process.argv;
(async () => {
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1200, height: 630 }, deviceScaleFactor: 1 });
  await p.goto(base, { waitUntil: 'domcontentloaded' });              // for the site's own fonts and artwork
  await p.evaluate((pic) => {
    document.body.innerHTML = `<div id="og"><img class="bg" src="${pic}"><div class="veil"></div><div class="mid">
      <img class="crest" src="assets/crest-1024.webp"><img class="word" src="assets/wordmark.svg"><p>The Table Awaits</p></div></div>`;
    const s = document.createElement('style');
    s.textContent = `html, body { margin: 0; background: #000; overflow: hidden; }
      #og { position: fixed; inset: 0; width: 1200px; height: 630px; z-index: 9999; background: #000; }
      #og .bg { position: absolute; inset: 0; width: 100%; height: 100%; object-fit: cover; }
      #og .veil { position: absolute; inset: 0; background: radial-gradient(46% 52% at 50% 27%, rgba(6, 8, 6, 0.60), rgba(6, 8, 6, 0.26) 62%, rgba(6, 8, 6, 0) 100%), linear-gradient(180deg, rgba(5, 6, 5, 0.34), rgba(5, 6, 5, 0) 46%); }
      #og .mid { position: absolute; left: 0; right: 0; top: 16px; display: grid; justify-items: center; }
      #og .crest { width: 186px; height: 186px; filter: drop-shadow(0 10px 22px rgba(0, 0, 0, 0.7)); }
      #og .word { width: 600px; height: auto; margin-top: 4px; filter: drop-shadow(0 4px 12px rgba(0, 0, 0, 0.8)); }
      #og p { margin: 9px 0 0; padding-left: 0.32em; font: 500 25px/1.2 var(--display-title); letter-spacing: 0.32em; text-transform: uppercase; color: #f3dfab; text-shadow: 0 2px 10px rgba(0, 0, 0, 0.9); }`;
    document.head.append(s);
  }, 'data:image/png;base64,' + fs.readFileSync(src).toString('base64'));
  await p.evaluate(async () => { await document.fonts.ready; await Promise.all([...document.images].map((i) => i.decode().catch(() => {}))); });
  await p.waitForTimeout(600);
  await p.screenshot({ path: out, type: 'jpeg', quality: 90 });
  await b.close();
  console.log(out, Math.round(fs.statSync(out).size / 1024) + ' KB');
})().catch((e) => { console.error(e); process.exit(1); });
