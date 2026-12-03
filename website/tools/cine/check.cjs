// node website/tools/cine/check.cjs OUTDIR [lang] [widths]   (python3 -m http.server 4438 -d website)
// Shoots the four cinematic sections at each width and reports sideways scroll, clipped text and overlaps.
const { chromium } = require('/opt/node-tools/node_modules/playwright');
const fs = require('fs');
const SIZES = { 1440: 900, 1280: 800, 1024: 768, 820: 1180, 390: 844, 360: 740 };
(async () => {
  const [out, lang = 'en', widths = '1440,1280,1024,820,390,360'] = process.argv.slice(2);
  fs.mkdirSync(out, { recursive: true });
  const b = await chromium.launch();
  for (const w of widths.split(',').map(Number)) {
    const p = await b.newPage({ viewport: { width: w, height: SIZES[w] || 900 }, deviceScaleFactor: 1, locale: lang });
    p.on('pageerror', (e) => console.log('pageerror:', String(e).slice(0, 200)));
    await p.addInitScript((l) => { try { localStorage.setItem('jongclub.lang.v1', l); } catch {} }, lang);
    await p.goto('http://localhost:4438/index.html', { waitUntil: 'load' });
    await p.waitForTimeout(1800);
    const rep = await p.evaluate(() => {
      const bad = [];
      if (document.documentElement.scrollWidth > innerWidth + 1) bad.push('sideways scroll ' + document.documentElement.scrollWidth);
      for (const s of document.querySelectorAll('.cine')) {
        const sr = s.getBoundingClientRect();
        for (const el of s.querySelectorAll('.wrap *, .ct-title *, .ct-nav *')) {
          const r = el.getBoundingClientRect();
          if (!r.width || getComputedStyle(el).opacity === '0') continue;
          if (r.left < -1 || r.right > innerWidth + 1) bad.push(`${s.id}: ${el.className || el.tagName} out of the screen ${Math.round(r.left)}..${Math.round(r.right)}`);
          if (r.top < sr.top - 1 || r.bottom > sr.bottom + 1) bad.push(`${s.id}: ${el.className || el.tagName} out of its section`);
          if (el.scrollWidth > el.clientWidth + 2 && getComputedStyle(el).overflow !== 'visible') bad.push(`${s.id}: ${el.className || el.tagName} clipped`);
        }
        // the tour's title must not sit on the quote, nor the ticks on the words
        const q = s.querySelector('.cine-quote'), t = s.querySelector('.ct-n.show'), n = s.querySelector('.ct-nav'), rule = s.querySelector('.cine-rule');
        if (q && t && t.getBoundingClientRect().bottom > q.getBoundingClientRect().top) bad.push(s.id + ': title overlaps the quote');
        if (rule && n && rule.getBoundingClientRect().bottom > n.getBoundingClientRect().top) bad.push(s.id + ': ticks overlap the words');
      }
      return { lang: document.documentElement.lang, bad, h: [...document.querySelectorAll('.cine')].map((s) => s.id + ' ' + Math.round(s.getBoundingClientRect().height)) };
    });
    console.log(w, JSON.stringify(rep));
    for (const id of ['welcome', 'prologue', 'interlude', 'final']) {
      const el = p.locator('#' + id);
      await el.scrollIntoViewIfNeeded();
      await p.waitForTimeout(1500);
      await el.screenshot({ path: `${out}/${id}-${w}${lang === 'en' ? '' : '-' + lang}.jpg`, type: 'jpeg', quality: 82 });
    }
    await p.close();
  }
  await b.close();
})();
