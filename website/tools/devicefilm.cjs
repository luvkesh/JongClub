// The films on the laptop (Learn) and the tablet (The Club): the real game, filmed one frame at a time.
//   npx vite --port 5311 &  then  node website/tools/devicefilm.cjs learn|club FRAMES_DIR [from=0] [stills]
//   python3 website/tools/devicefilm-encode.py learn|club FRAMES_DIR
// Timers and animation frames run on Playwright's fake clock; CSS transitions, CSS animations and smooth scrolling
// do not, so they are held still and stepped by hand to the same clock. Every frame is exactly 1/60 s after the last,
// however long it takes to draw: no jitter, no dropped frames. A frame in which nothing moved is not drawn again.
// "stills" walks the film without the frames in between and keeps one picture each time it rests (a quick look).
const pw = require('/opt/node-tools/node_modules/playwright');
const fs = require('fs');
const path = require('path');
const [which, dir, ...rest] = process.argv.slice(2);
const stills = rest.includes('stills');
const FPS = 60, DT = 1000 / FPS;
fs.mkdirSync(dir, { recursive: true });

// The glass of the two devices in website/tools/scenes (things.py): 16:10 and an iPad's 1180 x 820.
const DEVICES = {
  learn: { width: 1520, height: 950, dpr: 2, touch: false },
  club: { width: 1180, height: 820, dpr: 2, touch: true },
};
const D = DEVICES[which];

// A sample member, a few weeks into the club.
const MEMBER = {
  name: 'Anaya', jongPoints: 4850, xp: 12400, rating: 1386, ratedGames: 34, games: 61, gamesWon: 22, handsPlayed: 412, handsWon: 118, selfDrawWins: 37,
  bestHand: { points: 8, value: 256, name: 'Half Flush' }, streak: 9, longestStreak: 12, daysPlayed: [], history: [],
  achievements: { 'first-table': '2026-12-02', 'first-hand': '2026-12-02', 'self-made': '2026-12-05', student: '2026-12-01' },
  variationGames: { india: 31, classic: 12, hongkong: 9, uae: 5, riichi: 4 }, variationWins: { india: 12, classic: 4, hongkong: 3, uae: 2, riichi: 1 },
  tileSet: 'classic-ivory', table: 'classic-green', lessonsDone: ['words', 'scoring', 'rounds', 'shapes', 'india', 'classic'],
  ratings: { india: 1412, classic: 1360, hongkong: 1330, uae: 1295, riichi: 1180 }, ratedByVariation: { india: 18, classic: 8, hongkong: 5, uae: 2, riichi: 1 },
  ratingHistory: [], varStats: {}, owned: [], region: 'India', city: 'Mumbai', country: 'IN', locSource: 'manual', following: [], friends: [], daily: {},
  trophies: [{ id: 'quick-cup', name: 'Quick Table Cup', date: '2026-12-18' }],
  // Today's reward already collected, so its window does not open over the film.
  econ: { kept: [], lessons: [], bundles: [], login: { last: '2027-01-19', day: 3 }, firstWin: '2027-01-19', ads: { day: '', n: 0 }, week: { id: '', base: { games: 0, wins: 0, hands: 0, lessons: 0, dailies: 0 }, claimed: [] }, achievements: [], purchases: [] },
};
const SEASON = { 3: { season: 3, xp: 1980, claimed: [1, 2, 3, 4], bySource: { game: 1980 } } };

(async () => {
  // The browser itself works at the film's pixel density: with only the page's own set, pictures taken straight from the
  // compositor come out at one pixel per point, and slow movement goes in whole points.
  const b = await pw.chromium.launch({ args: ['--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--hide-scrollbars', `--force-device-scale-factor=${D.dpr}`] });
  const ctx = await b.newContext({ viewport: { width: D.width, height: D.height }, deviceScaleFactor: D.dpr, hasTouch: D.touch, isMobile: D.touch, timezoneId: 'Asia/Kolkata', locale: 'en-IN' });
  await ctx.addInitScript(({ member, season }) => {
    if (!sessionStorage.getItem('film')) {
      sessionStorage.setItem('film', '1');
      const set = (k, v) => localStorage.setItem(`jongclub.${k}`, typeof v === 'string' ? v : JSON.stringify(v));
      set('quality.v1', 'low'); set('onboarded', '1'); set('site.hints', '1'); set('theme.v1', 'dark');
      set('profile.v1', member); set('season.v1', season);
    }
  }, { member: MEMBER, season: SEASON });
  const page = await ctx.newPage();
  page.on('pageerror', (e) => console.log('page error:', e.message.slice(0, 300)));
  await page.clock.install({ time: new Date('2027-01-19T14:30:00Z') });
  await page.goto('http://localhost:5311/', { waitUntil: 'commit', timeout: 60000 });
  for (let i = 0; ; i++) {
    if (await page.evaluate(() => !!window.jongclub).catch(() => false)) break;
    if (i > 900) throw new Error('waited too long for the game');
    await page.clock.runFor(20);
    await page.waitForTimeout(100);
  }

  await page.evaluate((touch) => {
    // The room behind the menus is 3D: draw it once when a page opens, then let it stand.
    const R = window.jongclub.table.renderer, draw = R.render;
    let due = 2;
    R.render = function (...a) { if (due > 0) { due--; return draw.apply(this, a); } };
    const seen = new WeakMap(), tweens = new Set();
    let changed = true;
    new MutationObserver(() => (changed = true)).observe(document.documentElement, { subtree: true, childList: true, attributes: true, characterData: true });
    const inOut = (x) => (x < 0.5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2);
    // A page coming to rest: quick away, long and even to a stop.
    const glide = (x) => { const s = x * x * (3 - 2 * x); return s + (1 - Math.pow(1 - x, 3) - s) * 0.55; };
    const tween = (ms, set, ease = inOut) => {
      const t = { at: 0, ms, set, ease };
      tweens.add(t);
      return t;
    };
    const scroll = (el, top, ms, ease) => {
      for (const t of tweens) if (t.el === el) tweens.delete(t);
      const from = el.scrollTop, to = Math.max(0, Math.min(top, el.scrollHeight - el.clientHeight));
      if (Math.abs(to - from) < 1) return;
      tween(ms ?? Math.min(1100, 520 + Math.abs(to - from) * 0.45), (k) => (el.scrollTop = from + (to - from) * k), ease ?? glide).el = el;
    };
    const across = (el, left, ms) => {
      const from = el.scrollLeft;
      tween(ms, (k) => (el.scrollLeft = from + (left - from) * k), glide);
    };
    // The browser's own smooth scrolling runs on real time: run it on the film's.
    const native = Element.prototype.scrollTo;
    Element.prototype.scrollTo = function (o, y) {
      if (o && typeof o === 'object' && o.behavior === 'smooth') return void scroll(this, o.top ?? this.scrollTop);
      return y === undefined ? native.call(this, o) : native.call(this, o, y);
    };
    const into = Element.prototype.scrollIntoView;
    Element.prototype.scrollIntoView = function (o) {
      into.call(this, o && typeof o === 'object' ? { ...o, behavior: 'instant' } : o);
    };

    // Laptop: the arrow. Tablet: a soft ring where a finger lands.
    const p = document.createElement('div');
    p.id = 'film-pointer';
    p.style.cssText = 'position:fixed;left:0;top:0;z-index:2147483647;pointer-events:none;will-change:transform;';
    p.innerHTML = touch
      ? '<i style="position:absolute;left:-27px;top:-27px;width:54px;height:54px;border-radius:50%;background:radial-gradient(circle,rgba(255,244,214,.42),rgba(255,236,190,.2) 60%,rgba(255,236,190,.05));box-shadow:0 0 0 1.5px rgba(255,240,205,.55),0 3px 14px rgba(0,0,0,.35)"></i>'
      : '<svg width="25" height="35" viewBox="0 0 25 35" style="position:absolute;left:-3px;top:-2px;filter:drop-shadow(0 2px 3px rgba(0,0,0,.5))"><path d="M3 2v25.4l6.2-5.9 4 9.4 4.7-2-4-9.2h8.6z" fill="#111" stroke="#fff" stroke-width="1.9" stroke-linejoin="round"/></svg>';
    document.documentElement.append(p);
    const ptr = { x: innerWidth * 0.7, y: innerHeight * 0.62, press: 0, show: touch ? 0 : 1 };
    const place = () => {
      p.style.transform = `translate(${ptr.x}px,${ptr.y}px) scale(${touch ? 1.25 - 0.25 * ptr.show - 0.08 * ptr.press : 1 - 0.12 * ptr.press})`;
      p.style.opacity = String(ptr.show);
    };
    place();

    // A key for Mei's chat belongs to the live club. Gone from the first moment: the game measures the page before it scrolls.
    document.head.append(Object.assign(document.createElement('style'), { textContent: '.lx-ask { display: none !important; }' }));
    const tidy = () => {
      // The speaker is an emoji of whatever machine films it.
      for (const v of document.querySelectorAll('.voice-btn')) if (/^\W+ /.test(v.textContent)) v.textContent = v.textContent.replace(/^\W+ /, '');
    };

    window.__film = {
      scroll, across, ptr, place, tween, inOut,
      room: () => (due = 2),
      /** One frame on: 0 nothing moved, 1 only a slow pulse, 2 something moved. */
      step(ms) {
        let moving = 0;
        for (const t of [...tweens]) {
          t.at += ms;
          t.set(t.ease(Math.min(1, t.at / t.ms)));
          if (t.at >= t.ms) tweens.delete(t);
          moving = 2;
        }
        for (const a of document.getAnimations()) {
          if (a.playState === 'finished' || a.playState === 'idle') continue;
          const c = a.effect?.getComputedTiming();
          const t = seen.has(a) ? seen.get(a) + ms : 0;
          seen.set(a, t);
          if (c && t >= c.endTime) a.finish();
          else {
            a.pause();
            a.currentTime = t;
          }
          moving = Math.max(moving, /live|rec|pulse/.test(a.animationName ?? '') ? 1 : 2);
        }
        tidy();
        if (changed) moving = 2;
        changed = false;
        return moving;
      },
      find(what) {
        if (what.startsWith('css:')) return document.querySelector(what.slice(4));
        const t = what.toLowerCase();
        return [...document.querySelectorAll('button,a,[role=button],[role=tab]')]
          .filter((e) => { const r = e.getBoundingClientRect(); return r.width > 0 && r.top > -4 && r.bottom < innerHeight + 4 && e.textContent.trim().toLowerCase().includes(t); })
          .sort((a, b) => a.textContent.length - b.textContent.length)[0];
      },
    };
  }, D.touch);

  const cdp = await ctx.newCDPSession(page);
  const list = [];
  let n = 0, idle = 0, t0 = Date.now(), shots = 0;
  const grab = async () => {
    const { data } = await cdp.send('Page.captureScreenshot', { format: 'jpeg', quality: 96, optimizeForSpeed: true });
    const f = `f${String(n).padStart(5, '0')}.jpg`;
    const jpg = Buffer.from(data, 'base64');
    if (!shots) {
      const at = jpg.indexOf(Buffer.from([0xff, 0xc0])) + 5, size = [jpg.readUInt16BE(at + 2), jpg.readUInt16BE(at)];
      if (size[0] !== D.width * D.dpr || size[1] !== D.height * D.dpr) throw new Error(`the pictures are ${size.join(' x ')}, not ${D.width * D.dpr} x ${D.height * D.dpr}`);
    }
    fs.writeFileSync(path.join(dir, f), jpg);
    shots++;
    return f;
  };
  let last = null, filming = false;
  const F = {
    /** Let time pass: every frame of it. */
    async run(ms) {
      if (!filming || stills) {
        for (let left = ms; left > 0; left -= 50) {
          await page.clock.runFor(50);
          await page.evaluate(() => window.__film.step(50));
        }
        return;
      }
      for (let k = Math.round(ms / DT); k > 0; k--) {
        await page.clock.runFor(k % 3 ? 17 : 16);
        const m = await page.evaluate((dt) => window.__film.step(dt), DT);
        if (m === 2 || !last || (m === 1 && n % 2 === 0)) (last = await grab()), (idle = 0);
        // The frame after the last movement is drawn once more, at rest.
        else if (m === 0 && idle++ === 0) last = await grab();
        list.push(last);
        if (++n % 120 === 0) console.log(`${(n / FPS).toFixed(0)} s, ${shots} drawn, ${((Date.now() - t0) / 1000).toFixed(0)} s real`);
      }
    },
    async rest(ms) {
      await this.run(ms);
      if (stills && filming) (n += 1), await grab();
    },
    eval: (fn, a) => page.evaluate(fn, a),
    async scroll(top, ms) {
      await page.evaluate(([y, ms]) => window.__film.scroll(document.querySelector('main#screen'), y, ms), [top, ms]);
      await this.run(ms ?? 1150);
    },
    async go(s, settle = 1500) {
      await page.evaluate((s) => (window.__film.room(), window.jongclub.go(s)), s);
      await this.run(settle);
      await page.waitForTimeout(600);
      await this.run(300);
    },
    /** Move to a button (or touch it) and press it. */
    async press(what, { ms = 620, dx = 0, dy = 0, after = 0 } = {}) {
      const at = await page.evaluate((w) => { const e = window.__film.find(w); if (!e) return null; const r = e.getBoundingClientRect(); return [r.left + r.width / 2, r.top + r.height / 2]; }, what);
      if (!at) throw new Error(`no button "${what}"`);
      await page.evaluate(([x, y, ms, touch]) => {
        const f = window.__film, p = f.ptr, a = p.x, b = p.y;
        if (touch) { p.x = x; p.y = y; f.tween(130, (k) => ((p.show = k), f.place())); }
        else f.tween(ms, (k) => ((p.x = a + (x - a) * k), (p.y = b + (y - b) * k + Math.sin(Math.PI * k) * -14), f.place()));
      }, [at[0] + dx, at[1] + dy, ms, D.touch]);
      await this.run(D.touch ? 170 : ms + 120);
      await page.evaluate(() => { const f = window.__film; f.tween(90, (k) => ((f.ptr.press = k), f.place())); });
      await this.run(100);
      await page.evaluate((w) => window.__film.find(w)?.click(), what);
      await page.evaluate((touch) => { const f = window.__film; f.tween(touch ? 220 : 130, (k) => ((f.ptr.press = 1 - k), touch && (f.ptr.show = 1 - k), f.place())); }, D.touch);
      await this.run(after || 240);
    },
    /** Take the arrow out of the way of the words. */
    async aside(x, y, ms = 700) {
      await page.evaluate(([x, y, ms]) => { const f = window.__film, p = f.ptr, a = p.x, b = p.y; f.tween(ms, (k) => ((p.x = a + (x - a) * k), (p.y = b + (y - b) * k), f.place())); }, [x, y, ms]);
    },
    start() { filming = true; t0 = Date.now(); },
  };

  await F.run(1500);
  await require('./devicefilm-scripts.cjs')[which](F, page);
  fs.writeFileSync(path.join(dir, 'frames.json'), JSON.stringify(list));
  console.log(`${list.length} frames, ${(list.length / FPS).toFixed(1)} s, ${shots} drawn, ${((Date.now() - t0) / 1000).toFixed(0)} s real`);
  await b.close();
})().catch((e) => { console.error(e); process.exit(1); });
