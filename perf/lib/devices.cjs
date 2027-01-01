// A real match on an emulated device, stepped by hand: headless drawing is slow, so frames are only drawn when asked for.
exports.DEVICES = {
  ipad: { w: 1194, h: 834, dpr: 2, tier: 'medium' },
  ipadp: { w: 834, h: 1194, dpr: 2, tier: 'medium' },
  phone: { w: 390, h: 844, dpr: 3, tier: 'medium' },
  phonel: { w: 844, h: 390, dpr: 3, tier: 'medium' },
  desk: { w: 1440, h: 900, dpr: 1, tier: 'high' },
};

/** Opens the game on `dev`. `first` runs in the page before the game does. */
exports.playOn = async (browser, dev, port, first) => {
  const d = exports.DEVICES[dev], touch = dev !== 'desk';
  const ctx = await browser.newContext({ viewport: { width: d.w, height: d.h }, deviceScaleFactor: d.dpr, hasTouch: touch, isMobile: touch });
  if (first) await ctx.addInitScript(first);
  await ctx.addInitScript((tier) => {
    localStorage.setItem('jongclub.quality.v1', tier);
    localStorage.setItem('jongclub.onboarded', '1');
  }, d.tier);
  const page = await ctx.newPage();
  page.on('pageerror', (e) => console.log('page error:', e.message.slice(0, 300)));
  await page.goto(`http://localhost:${port}/`, { waitUntil: 'commit', timeout: 60000 });
  await page.waitForFunction(() => window.jongclub, null, { timeout: 60000 });
  await page.evaluate(() => {
    const t = window.jongclub.table, R = t.renderer, draw = R.render;
    let now = t.clock.getElapsedTime();
    R.setAnimationLoop(null);
    t.clock.getElapsedTime = () => now;
    // `n` frames of 50 ms, of which only the last is drawn (none when `quiet`).
    window.__step = (n, quiet) => {
      for (let i = 1; i <= n; i++) {
        const last = i === n && !quiet;
        R.render = last ? draw : () => {};
        if (last) R.shadowMap.needsUpdate = true;
        now += 0.05;
        t.lastRender = 0;
        t.frame();
      }
      R.render = draw;
      return R.info.render.calls;
    };
  });
  await page
    .waitForFunction(() => window.jongclub.table.backdrop.lit || window.jongclub.table.backdrop.baked, null, { timeout: 40000 })
    .catch(() => console.log('the room did not load: this is the painted one'));
  await page.waitForTimeout(1500);

  const step = (n) => page.evaluate((n) => window.__step(n), n);
  /**
   * Deals an India Rules hand and plays it, passing on every call, until `want` tiles are thrown and it is your turn.
   * When somebody wins sooner, the next deal is tried. `names` are who sits with you, from your right round.
   */
  const play = async (want, seed = 1, names = []) => {
    await page.evaluate(async ([seed, names]) => {
      const app = window.jongclub, { ROSTER } = await import('/src/club/roster.ts');
      app.match?.abort();
      app.settings.autoDraw = true;
      app.settings.speed = 'minimal';
      app.startMatch({ ...app.lastConfig, variation: 'india', houseRules: {}, hints: false, timer: 0, pace: 'untimed', length: 'oneHand' }, { seed, ...(names.length && { seats: [{ kind: 'local', name: 'You' }, ...names.map((who) => { const m = ROSTER.find((x) => x.id === who); return { kind: 'ai', name: m?.name ?? who, avatar: m?.avatar, personality: 'teacher' }; })] }) });
    }, [seed, names]);
    for (const t0 = Date.now(); Date.now() - t0 < 60000; ) {
      const s = await page.evaluate((want) => {
        const m = window.jongclub.match;
        if (!m) return { n: 0 };
        const t = m.table, p = m.game.state.phase, n = [...t.tiles.values()].filter((x) => x.loc === 'discard').length;
        const mine = p?.kind === 'turn' && p.seat === m.me && t.interactive.size > 0;
        if (n >= want && mine) return { n, done: true };
        const buttons = [...document.querySelectorAll('button')].filter((b) => b.getBoundingClientRect().width > 0 && !b.disabled);
        const named = (re) => buttons.find((b) => re.test(b.textContent.trim()));
        const pass = named(/^Pass$/i), next = named(/^(Skip ›|Skip|Start play|Continue|OK|Done|Got it)$/);
        if (pass) pass.click();
        else if (mine) {
          const id = [...t.interactive].pop();
          t.onTileClick?.(id);
          t.onTileClick?.(id);
        } else next?.click();
        window.__step(6, true);
        return { n, done: n > 0 && p?.kind === 'handOver' };
      }, want);
      if (s.done) return s.n < want && seed < 6 ? play(want, seed + 1, names) : s.n;
      await page.waitForTimeout(60);
    }
    throw new Error('the hand did not get that far in a minute');
  };
  /** Puts a tile set, a table and a rack on, and moves to a room; an empty one keeps what is there. */
  const wear = async (set, table, rack, room) => {
    await page.evaluate(async ([set, table, rack, room]) => {
      const t = window.jongclub.table;
      if (set) t.setTileSet(set);
      if (table) t.setTableStyle(table);
      if (rack) t.setRackStyle(rack);
      if (room) t.setEnvironment(room);
      while (room && (t.backdrop.lit ?? t.backdrop.baked)?.id !== room) await new Promise((r) => setTimeout(r, 100));
    }, [set, table, rack, room]);
    await page.waitForTimeout(900);
  };
  return { page, play, step, wear };
};
