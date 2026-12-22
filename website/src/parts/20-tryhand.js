(() => {
  // Try a Hand: a full-screen table and four scripted turns. Each turn the visitor draws, Mei suggests a discard
  // (the glowing tile) and the visitor taps it; Rex, Mei and Amara discard in turn. The fourth draw completes a
  // standard winning hand (four sets and a pair), checked by the small validator below before it is shown.
  // Any element with data-try-hand opens it.
  const th = document.getElementById('th');
  if (!th) return;
  const $ = (s) => th.querySelector(s);
  const handEl = $('#th-hand'), say = $('#th-say'), win = $('#th-win'), setsEl = $('#th-sets'), soundBtn = $('#th-sound');
  const still = () => matchMedia('(prefers-reduced-motion: reduce)').matches;
  const store = { get(k) { try { return localStorage.getItem(k); } catch { return null; } }, set(k, v) { try { localStorage.setItem(k, v); } catch {} } };
  const face = (k) => `assets/tryhand/t${k}.webp`;
  // Every word shown comes from the hidden list in the page, so the site's language switch translates it.
  const line = (k) => { const el = th.querySelector(`.th-lines [data-k="${k}"]`); return el ? el.textContent.trim() : ''; };

  // ---- the hand. Kinds: 0-8 Characters 1-9, 9-17 Dots 1-9, 18-26 Bamboo 1-9, 27-30 winds E S W N, 31-33 dragons.
  const START = [1, 2, 3, 7, 14, 15, 17, 20, 21, 29, 30, 31, 31];
  const TURNS = [
    { draw: 31, discard: 30, say: 't1' },
    { draw: 16, discard: 29, say: 't2' },
    { draw: 17, discard: 7, say: 't3', after: 'ready' },
    { draw: 22, win: true, say: 't4' },
  ];
  // What Rex, Mei and Amara throw each round (never a tile the visitor still needs).
  const OPP = [[0, 27, 25], [33, 10, 28], [8, 24, 32]];

  // ---- a standard winning hand: fourteen tiles as four sets (runs or pungs) and a pair
  const melds = (c, out) => {
    const i = c.findIndex((n) => n > 0);
    if (i < 0) return true;
    if (c[i] >= 3) { c[i] -= 3; out.push(['pung', i]); if (melds(c, out)) return true; out.pop(); c[i] += 3; }
    if (i < 27 && i % 9 <= 6 && c[i + 1] && c[i + 2]) { c[i]--; c[i + 1]--; c[i + 2]--; out.push(['run', i]); if (melds(c, out)) return true; out.pop(); c[i]++; c[i + 1]++; c[i + 2]++; }
    return false;
  };
  const decompose = (kinds) => {
    if (kinds.length !== 14) return null;
    const base = Array(34).fill(0); kinds.forEach((k) => base[k]++);
    if (base.some((n) => n > 4)) return null;
    for (let p = 0; p < 34; p++) {
      if (base[p] < 2) continue;
      const c = base.slice(); c[p] -= 2; const sets = [];
      if (melds(c, sets) && sets.length === 4) return { pair: p, sets };
    }
    return null;
  };
  // The script is checked once: every discard is in the hand, and the last draw makes a valid win.
  const FINAL = (() => {
    const h = START.slice();
    for (const T of TURNS) { h.push(T.draw); if (T.win) break; const at = h.indexOf(T.discard); if (at < 0) return null; h.splice(at, 1); }
    return decompose(h) ? h.sort((a, b) => a - b) : null;
  })();
  if (!FINAL) { console.error('Try a Hand: the scripted hand does not win'); return; }

  // ---- sound: a soft tile click and a short chime, made in Web Audio (off when the visitor turns it off)
  let ac = null, sound = store.get('jongclub.site.tryhand-sound.v1') !== '0';
  const actx = () => {
    if (!ac) { const C = window.AudioContext || window.webkitAudioContext; if (!C) return null; window.__playback && window.__playback(); ac = new C(); }
    if (ac.state !== 'running') ac.resume().catch(() => {});
    return ac;
  };
  const clack = (v = 1) => {
    if (!sound) return; const a = actx(); if (!a) return; const t = a.currentTime;
    const n = a.createBuffer(1, Math.floor(a.sampleRate * 0.05), a.sampleRate), d = n.getChannelData(0);
    for (let i = 0; i < d.length; i++) d[i] = (Math.random() * 2 - 1) * Math.pow(1 - i / d.length, 5);
    const s = a.createBufferSource(); s.buffer = n; const f = a.createBiquadFilter(); f.type = 'bandpass'; f.frequency.value = 2600; f.Q.value = 1.4;
    const g = a.createGain(); g.gain.value = 0.45 * v; s.connect(f); f.connect(g); g.connect(a.destination); s.start(t);
    const o = a.createOscillator(); o.type = 'sine'; o.frequency.setValueAtTime(480, t); o.frequency.exponentialRampToValueAtTime(190, t + 0.05);
    const og = a.createGain(); og.gain.setValueAtTime(0.22 * v, t); og.gain.exponentialRampToValueAtTime(0.001, t + 0.09); o.connect(og); og.connect(a.destination); o.start(t); o.stop(t + 0.1);
  };
  const chime = () => {
    if (!sound) return; const a = actx(); if (!a) return; const t0 = a.currentTime + 0.05;
    [523.25, 659.25, 783.99, 1046.5, 1318.5].forEach((fq, i) => {
      const o = a.createOscillator(), g = a.createGain(); o.type = 'triangle'; o.frequency.value = fq; const t = t0 + i * 0.09;
      g.gain.setValueAtTime(0.0001, t); g.gain.exponentialRampToValueAtTime(0.11, t + 0.02); g.gain.exponentialRampToValueAtTime(0.0001, t + 1.4);
      o.connect(g); g.connect(a.destination); o.start(t); o.stop(t + 1.5);
    });
  };
  const setSound = (v) => { sound = v; store.set('jongclub.site.tryhand-sound.v1', v ? '1' : '0'); soundBtn.setAttribute('aria-pressed', String(v)); window.__attr ? (window.__attr(soundBtn, 'aria-label', v ? 'Sound on' : 'Sound off'), window.__attr(soundBtn, 'title', v ? 'Sound on' : 'Sound off')) : soundBtn.setAttribute('aria-label', v ? 'Sound on' : 'Sound off'); };
  setSound(sound);
  soundBtn.addEventListener('click', () => { setSound(!sound); if (sound) clack(0.7); });

  // ---- the table
  const backs = (sel) => { const el = $(sel); el.textContent = ''; for (let i = 0; i < 13; i++) el.appendChild(document.createElement('i')); };
  const rivers = [...th.querySelectorAll('.th-river')];
  const seats = [...th.querySelectorAll('.th-seat')];
  const winds = [...th.querySelectorAll('.th-compass span')];
  const turnTo = (s) => { seats.forEach((el) => el.classList.toggle('turn', +el.dataset.seat === s)); winds.forEach((w) => w.classList.toggle('on', +w.dataset.w === s)); };
  const setTurn = (n) => {
    th.querySelectorAll('[data-turn]').forEach((el) => (el.hidden = +el.dataset.turn !== n));
    th.querySelectorAll('.th-pips i').forEach((p, i) => p.classList.toggle('on', i < n));
  };
  let sayKey = null;
  const speak = (k) => { sayKey = k; say.textContent = line(k); };
  document.addEventListener('jc:lang', () => { if (!th.hidden) { if (sayKey) say.textContent = line(sayKey); render(); if (!win.hidden) showSets(); } });

  const tile = (k, tag = 'span') => { const el = document.createElement(tag); el.className = 'tt'; el.style.setProperty('--face', `url(${face(k)})`); el.dataset.k = k; return el; };
  let uid = 0, hand = [], drawn = null, hintId = null, waiting = true, tok = 0;
  const name = (k) => line('k' + k) || String(k);

  // The hand is as large as the screen allows: one row on wide screens, two rows of seven on narrow phones.
  const fit = () => {
    const W = Math.min(innerWidth - 32, 1180), H = innerHeight;
    let tw = Math.min(80, W / 15.5, H * 0.14), two = false;
    if (tw < 40) { tw = Math.min(64, W / 8.4, H * 0.085); two = true; }
    handEl.style.setProperty('--tw', Math.floor(tw) + 'px'); handEl.classList.toggle('two', two);
  };
  addEventListener('resize', () => { if (!th.hidden) fit(); }, { passive: true });

  // Re-renders the hand, sliding the tiles that stay from where they were (FLIP).
  const render = (opts = {}) => {
    const before = new Map([...handEl.children].map((el) => [el.dataset.id, el.getBoundingClientRect()]));
    handEl.textContent = '';
    const list = hand.slice().sort((a, b) => a.k - b.k);
    if (drawn) list.push(drawn);
    for (const t of list) {
      const b = tile(t.k, 'button'); b.type = 'button'; b.dataset.id = t.id;
      const drawnNow = drawn && t.id === drawn.id, hint = t.id === hintId;
      if (drawnNow) b.classList.add('drawn');
      if (hint) b.classList.add('hint');
      if (drawnNow && opts.fresh && !still()) b.classList.add('new');
      b.setAttribute('aria-label', [name(t.k), drawnNow ? line('drawn') : '', hint ? line('suggest') : ''].filter(Boolean).join(', '));
      handEl.appendChild(b);
    }
    handEl.classList.toggle('wait', waiting);
    if (still()) return;
    [...handEl.children].forEach((el) => {
      const r0 = before.get(el.dataset.id); if (!r0 || el.classList.contains('new')) return;
      const r1 = el.getBoundingClientRect(), dx = r0.left - r1.left, dy = r0.top - r1.top;
      if (Math.abs(dx) > 1 || Math.abs(dy) > 1) el.animate([{ transform: `translate(${dx}px, ${dy}px)` }, { transform: 'none' }], { duration: 320, easing: 'cubic-bezier(.2,.7,.2,1)' });
    });
  };

  const cancelled = () => { const e = new Error('cancelled'); e.cancel = true; return e; };
  const wait = (ms, t) => new Promise((res, rej) => setTimeout(() => (t === tok ? res() : rej(cancelled())), still() ? Math.min(ms, 350) : ms));

  // A tile flies from a point on screen into its place in a river, turned to face that river's player.
  const ANG = [0, -90, 180, 90];
  const toRiver = (r, k, from, fromW) => {
    const river = rivers[r];
    river.querySelectorAll('.last').forEach((x) => x.classList.remove('last'));
    const slot = tile(k); slot.classList.add('last'); river.appendChild(slot);
    clack(r === 0 ? 1 : 0.7);
    if (still() || !from || !slot.animate) return Promise.resolve();
    slot.style.visibility = 'hidden';
    const rw = slot.offsetWidth, rh = slot.offsetHeight, end = slot.getBoundingClientRect();
    const fly = tile(k); fly.classList.add('fly'); fly.style.width = rw + 'px'; fly.style.left = '0'; fly.style.top = '0';
    th.appendChild(fly);
    const sx = from.left + from.width / 2 - rw / 2, sy = from.top + from.height / 2 - rh / 2;
    const ex = end.left + end.width / 2 - rw / 2, ey = end.top + end.height / 2 - rh / 2, sc = fromW ? fromW / rw : 0.7;
    const a = fly.animate([
      { transform: `translate(${sx}px, ${sy}px) scale(${sc})`, opacity: fromW ? 1 : 0 },
      { transform: `translate(${(sx + ex) / 2}px, ${Math.min(sy, ey) - 30}px) scale(${(sc + 1) / 2}) rotate(${ANG[r] / 2}deg)`, opacity: 1, offset: 0.5 },
      { transform: `translate(${ex}px, ${ey}px) scale(1) rotate(${ANG[r]}deg)`, opacity: 1 },
    ], { duration: 430, easing: 'cubic-bezier(.3,.6,.2,1)' });
    return a.finished.catch(() => {}).then(() => { fly.remove(); slot.style.visibility = ''; });
  };

  // The visitor's discard: the glowing tile, or, after a gentle word, the glowing tile anyway.
  let pick = null;
  handEl.addEventListener('click', (e) => {
    const b = e.target.closest('.tt'); if (!b || waiting || !pick) return;
    if (b.dataset.id === hintId) { pick(b); return; }
    speak('nudge');
    if (!still()) b.animate([{ transform: 'translateX(0)' }, { transform: 'translateX(-4px)' }, { transform: 'translateX(4px)' }, { transform: 'translateX(0)' }], { duration: 260 });
  });
  // Arrow keys move along the hand.
  handEl.addEventListener('keydown', (e) => {
    if (e.key !== 'ArrowLeft' && e.key !== 'ArrowRight' && e.key !== 'Home' && e.key !== 'End') return;
    const bs = [...handEl.children], i = bs.indexOf(document.activeElement); if (i < 0) return;
    e.preventDefault();
    const j = e.key === 'Home' ? 0 : e.key === 'End' ? bs.length - 1 : i + (e.key === 'ArrowRight' ? 1 : -1);
    bs[Math.max(0, Math.min(bs.length - 1, j))].focus();
  });
  let keyboard = false;
  th.addEventListener('keydown', () => (keyboard = true), true);
  th.addEventListener('pointerdown', () => (keyboard = false), true);

  const reset = () => {
    hand = START.map((k) => ({ k, id: 't' + uid++ })); drawn = null; hintId = null; waiting = true;
    rivers.forEach((r) => (r.textContent = ''));
    ['.b-top', '.b-left', '.b-right'].forEach(backs);
    win.hidden = true; setsEl.textContent = ''; th.querySelectorAll('.th-burst').forEach((b) => b.remove());
    turnTo(0); setTurn(1);
  };

  const play = async () => {
    const t = ++tok;
    reset(); fit(); render(); speak('intro');
    try {
      await wait(1500, t);
      for (let i = 0; i < TURNS.length; i++) {
        const T = TURNS[i];
        setTurn(i + 1); turnTo(0);
        await wait(i ? 450 : 200, t);
        drawn = { k: T.draw, id: 't' + uid++ }; waiting = !T.win ? false : true; hintId = T.win ? null : (hand.find((x) => x.k === T.discard) || {}).id;
        render({ fresh: true }); clack(0.6); speak(T.say);
        if (T.win) { await wait(1300, t); return showWin(t); }
        if (keyboard) { const h = handEl.querySelector('.hint'); h && h.focus(); }
        const b = await new Promise((res) => (pick = res));
        if (t !== tok) return;
        pick = null; waiting = true;
        const from = b.getBoundingClientRect(), fromW = b.offsetWidth, refocus = th.contains(document.activeElement) && document.activeElement.closest('.th-hand');
        hand = hand.filter((x) => x.id !== hintId); hand.push(drawn); drawn = null; hintId = null;
        render();
        if (refocus) th.focus({ preventScroll: true });
        await toRiver(0, T.discard, from, fromW);
        // Skip, Play again or closing during the throw started a new run: this one must not speak over it
        if (t !== tok) return;
        speak(T.after || 'wait');
        for (let s = 1; s <= 3; s++) {
          await wait(420, t); turnTo(s);
          await wait(380, t);
          const seat = seats.find((el) => +el.dataset.seat === s).querySelector('img');
          await toRiver(s, OPP[i][s - 1], seat.getBoundingClientRect(), 0);
          if (t !== tok) return;
        }
        await wait(350, t);
      }
    } catch (e) { if (!e.cancel) throw e; }
  };

  // ---- the win: the hand laid out as its four sets and pair
  const showSets = () => {
    const d = decompose(FINAL);
    setsEl.textContent = '';
    const groups = d.sets.map(([kind, k]) => [kind, kind === 'run' ? [k, k + 1, k + 2] : [k, k, k]]).concat([['pair', [d.pair, d.pair]]]);
    let marked = false;
    groups.forEach(([kind, ks], i) => {
      const g = document.createElement('div'); g.className = 'th-set'; g.style.setProperty('--i', i);
      const row = document.createElement('div');
      ks.forEach((k) => { const el = tile(k); if (!marked && k === TURNS[TURNS.length - 1].draw) { el.classList.add('won'); g.classList.add('win-tile'); marked = true; } row.appendChild(el); });
      const lab = document.createElement('span'); lab.textContent = line(kind);
      g.setAttribute('role', 'img'); g.setAttribute('aria-label', line(kind) + ': ' + ks.map(name).join(', '));
      g.append(row, lab); setsEl.appendChild(g);
    });
  };
  const showWin = (t) => {
    if (t !== undefined && t !== tok) return;
    tok++; pick = null; waiting = true; turnTo(0); setTurn(4);
    drawn = drawn || { k: TURNS[TURNS.length - 1].draw, id: 't' + uid++ };
    showSets(); win.hidden = false; chime();
    if (!still()) {
      const burst = document.createElement('div'); burst.className = 'th-burst'; burst.setAttribute('aria-hidden', 'true');
      for (let i = 0; i < 26; i++) { const s = document.createElement('i'), a = (i / 26) * Math.PI * 2, r = 120 + Math.random() * 160; s.style.setProperty('--dx', Math.cos(a) * r + 'px'); s.style.setProperty('--dy', Math.sin(a) * r * 0.7 + 'px'); s.style.animationDelay = Math.random() * 0.15 + 's'; burst.appendChild(s); }
      win.querySelector('.th-win-in').appendChild(burst); setTimeout(() => burst.remove(), 1600);
    }
    win.querySelector('.th-cta a').focus({ preventScroll: true });
  };
  // Skip lays out every discard the script would have made, then shows the win.
  const skip = () => {
    tok++; pick = null;
    rivers.forEach((r) => (r.textContent = ''));
    TURNS.forEach((T, i) => { if (T.win) return; rivers[0].appendChild(tile(T.discard)); OPP[i].forEach((k, s) => rivers[s + 1].appendChild(tile(k))); });
    hand = FINAL.filter((k, i, a) => !(k === TURNS[TURNS.length - 1].draw && a.indexOf(k) === i)).map((k) => ({ k, id: 't' + uid++ }));
    drawn = { k: TURNS[TURNS.length - 1].draw, id: 't' + uid++ }; hintId = null; waiting = true; render();
    speak('t4'); showWin();
  };

  // ---- opening and closing
  let opener = null;
  const focusables = () => [...th.querySelectorAll('button, a[href]')].filter((el) => !el.closest('[hidden]') && el.offsetParent !== null);
  th.addEventListener('keydown', (e) => {
    if (e.key === 'Escape') { e.preventDefault(); e.stopPropagation(); close(); return; }
    if (e.key !== 'Tab') return;
    const f = focusables(); if (!f.length) return;
    const i = f.indexOf(document.activeElement);
    if (e.shiftKey && (i <= 0)) { e.preventDefault(); f[f.length - 1].focus(); }
    else if (!e.shiftKey && (i === f.length - 1 || i < 0)) { e.preventDefault(); f[0].focus(); }
  });
  const warm = () => { if (warm.done) return; warm.done = true; new Set([...START, ...TURNS.map((T) => T.draw), ...OPP.flat()]).forEach((k) => { const i = new Image(); i.src = face(k); }); };
  const open = (from) => {
    opener = from || document.activeElement; warm();
    window.JCMei && (window.JCMei.close(), window.JCMei.pause());
    window.__duck && window.__duck(true);
    th.hidden = false; document.documentElement.classList.add('th-lock');
    th.focus({ preventScroll: true });
    play();
  };
  const close = () => {
    if (th.hidden) return;
    tok++; pick = null;
    th.hidden = true; document.documentElement.classList.remove('th-lock');
    th.querySelectorAll('.tt.fly').forEach((x) => x.remove());
    window.__duck && window.__duck(false);
    if (opener && opener.isConnected) opener.focus({ preventScroll: true });
  };
  $('#th-close').addEventListener('click', close);
  $('#th-done').addEventListener('click', close);
  $('#th-skip').addEventListener('click', () => { if (win.hidden) skip(); });
  $('#th-again').addEventListener('click', () => { th.focus({ preventScroll: true }); play(); });
  document.addEventListener('click', (e) => {
    const b = e.target.closest && e.target.closest('[data-try-hand]');
    if (!b || th.contains(b)) return;
    e.preventDefault(); open(b);
  });
  document.addEventListener('pointerover', (e) => { if (e.target.closest && e.target.closest('[data-try-hand]')) warm(); }, { passive: true });
  document.addEventListener('focusin', (e) => { if (e.target.closest && e.target.closest('[data-try-hand]')) warm(); });
  window.JCTryHand = { open, close, decompose };
})();
