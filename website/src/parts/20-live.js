// ---- The live parts: a hand won in three taps, and a tile to turn with a finger (src/live/, bundled by tools/live.mjs).
// They are fetched when the first of them comes near, run only while they are on screen, and stand aside for their still
// where a browser cannot draw them.
(() => {
  const file = '{{LIVE}}';
  // the page's two wide layouts (site.css): words beside the picture; on a phone on its side in one low screen
  const wide = matchMedia('(min-width: 560px) and (min-aspect-ratio: 1/1)'), low = matchMedia('(min-width: 560px) and (min-aspect-ratio: 1/1) and (max-height: 520px)');
  const beside = () => (document.documentElement.dir === 'rtl' ? 0.38 : 0.62);
  // (below the screen both go on for as long as the section's foot is: site.css, --sill)
  const below = (c) => parseFloat(getComputedStyle(c.parentElement).paddingBottom) || 0;
  let mod = null;
  const load = () => (mod ??= import(new URL(file, document.baseURI).href));
  const live = (el, make) => {
    let it = null, asked = false, on = false;
    const run = () => it && it.play(on && !document.hidden);
    JC.watch(el, ([e]) => {
      if (!e.isIntersecting || asked) return;
      asked = true;
      load().then(make).then((x) => { it = x; el.classList.add('on'); run(); }).catch((err) => { console.warn(String(err)); el.closest('section').classList.add('no-live'); });
    }, { rootMargin: '120% 0px' });
    JC.watch(el, ([e]) => { on = e.isIntersecting; run(); }, { threshold: 0.05 });
    document.addEventListener('visibilitychange', run);
    // A phone may take the drawing memory back while the page is away. It is drawn again as soon as that is given back
    // (onRestored in src/live/studio.ts); where it is not, the still stands in.
    let gone = 0;
    el.addEventListener('webglcontextlost', () => { gone = setTimeout(() => el.closest('section').classList.add('no-live'), 3000); });
    el.addEventListener('webglcontextrestored', () => { clearTimeout(gone); el.closest('section').classList.remove('no-live'); });
    let w = 0, h = 0;
    new ResizeObserver(() => { if (it && (el.clientWidth !== w || el.clientHeight !== h)) { w = el.clientWidth; h = el.clientHeight; it.resize(); el.dispatchEvent(new Event('resized')); } }).observe(el);
  };

  // ---- the lesson
  (() => {
    const c = document.getElementById('lesson'), taps = document.getElementById('taps'), says = [...document.querySelectorAll('#mei-says b')], pips = [...document.getElementById('pips').children];
    const head = document.getElementById('learn-h'), won = document.getElementById('learn-won'), after = document.getElementById('after');
    // What each of the three tiles is, for those who hear the page (src/live/lesson.ts STEPS).
    const NAMES = [['5 of Dots', 'Red Dragon', '3 of Bamboo'], ['6 of Bamboo', 'Green Dragon', '6 of Characters'], ['1 of Dots', 'East Wind', '1 of Bamboo']];
    let game = null, step = 0;
    const say = (k) => says.forEach((b) => { b.hidden = b.dataset.say !== String(k); });
    const place = () => { if (!game || taps.hidden) return; game.spots().forEach((s, i) => { const b = taps.children[i]; b.style.cssText = `left:${s.x - 6}px;top:${s.y - 8}px;width:${s.w + 12}px;height:${s.h + 16}px`; }); };
    for (let i = 0; i < 3; i++) {
      const b = document.createElement('button'); b.type = 'button';
      b.addEventListener('click', () => { JC.sound.wake('ivory', 'win'); if (game.choose(i)) taps.hidden = true; });
      taps.append(b);
    }
    const reset = () => { say(0); pips.forEach((p) => p.classList.remove('done')); head.hidden = false; won.hidden = after.hidden = true; };
    live(c, async (m) => {
      game = await m.lesson(c, {
        calm: JC.still,
        mid: () => (!won.hidden || low.matches ? 0.5 : wide.matches ? 0.512 : 0.53),
        side: () => (low.matches ? beside() : 0.5),
        below: () => below(c),
        onStep(i) { step = i; say(i); taps.hidden = false; [...taps.children].forEach((b, k) => (window.__attr ? window.__attr(b, 'aria-label', NAMES[i][k]) : b.setAttribute('aria-label', NAMES[i][k]))); place(); },
        onPlace(i) { if (i >= 0) pips[i].classList.add('done'); JC.sound.play('ivory', i >= 0 ? 0.9 : i === -2 ? 0.7 : 0.35); },
        onWrong() { JC.sound.play('ivory', 0.3, 1.25); },
        onWin() { say(3); JC.sound.play('win', 1); head.hidden = true; won.hidden = false; after.hidden = false; document.dispatchEvent(new Event('jc:won')); },
      });
      return game;
    });
    c.addEventListener('resized', place);
    document.addEventListener('jc:lang', () => { game?.resize(); place(); }); // (right to left, the hand stands on the other side)
    document.getElementById('again').addEventListener('click', () => { reset(); game?.restart(); });
  })();

  // ---- the turntable
  (() => {
    const c = document.getElementById('turntable'), chips = [...document.querySelectorAll('#chips .chip')], name = document.getElementById('tiles-name'), hint = document.getElementById('turn-hint');
    const piece = (b) => ({ set: b.dataset.set, kind: +b.dataset.kind, wall: b.dataset.wall, glow: b.dataset.glow });
    let table = null, now = 0;
    const words = c.closest('section').querySelector('.words'), head = c.closest('section').querySelector('.head');
    live(c, async (m) => (table = await m.turntable(c, piece(chips[now]), {
      below: () => below(c),
      // the tile stands between the headline and the row of sets, as large as fits
      // (on a wide screen beside the headline)
      frame: () => {
        const H = c.clientHeight - below(c), W = c.clientWidth, x = wide.matches ? beside() : 0.5, row = chips[0].parentElement.offsetHeight;
        // (on a low and narrow screen the buttons at the top reach over the tile)
        const top = low.matches ? (W < 960 ? 54 : 14) : wide.matches ? 40 : W < 600 ? 128 : head.offsetHeight + 26, foot = low.matches ? row + 30 : wide.matches ? row + 46 : words.offsetHeight + 26, room = H - top - foot;
        // on a tablet the stand, a fifth of the tile's height below it, stays clear of the name as well
        if (!wide.matches && W >= 600) { const h = Math.min(0.6 * H, room * 0.8); return { x, y: (top + room / 2 - h * 0.1) / H, h: h / H }; }
        return { x, y: (top + room * 0.5) / H, h: Math.min(0.62, (room * 0.84) / H) };
      },
    })));
    // (the small picture stands in, larger, where the page cannot draw the tile)
    const stage = (i) => c.closest('section').style.setProperty('--chip', `url("${chips[i].firstChild.src}")`);
    stage(0);
    const pick = (i, focus) => {
      now = i;
      chips.forEach((b, k) => { b.setAttribute('aria-checked', String(k === i)); b.tabIndex = k === i ? 0 : -1; });
      name.textContent = window.__t ? window.__t(chips[i].dataset.name) : chips[i].dataset.name;
      stage(i);
      const b = chips[i], r = b.parentElement; r.scrollTo({ left: b.offsetLeft - (r.clientWidth - b.offsetWidth) / 2, behavior: JC.still ? 'auto' : 'smooth' });
      if (focus) b.focus({ preventScroll: true });
      table?.show(piece(b));
      JC.sound.play(b.dataset.sound, 0.7);
    };
    chips.forEach((b, i) => {
      b.addEventListener('click', () => { JC.sound.wake(); pick(i); });
      b.addEventListener('keydown', (e) => { const rtl = document.documentElement.dir === 'rtl', d = { ArrowRight: rtl ? -1 : 1, ArrowLeft: rtl ? 1 : -1, ArrowDown: 1, ArrowUp: -1 }[e.key]; if (d) { e.preventDefault(); pick((i + d + chips.length) % chips.length, true); } });
    });
    document.addEventListener('jc:lang', () => { table?.resize(); name.textContent = window.__t(chips[now].dataset.name); });
    c.addEventListener('turned', () => hint.classList.add('off'), { once: true });
  })();
})();
