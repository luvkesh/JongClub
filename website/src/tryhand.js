(() => {
  // Try a Hand: a scripted hand of four turns on the game's own tiles. Mei points at the play,
  // the visitor makes it, and the hand ends in a real win: three runs, a pung and a pair.
  // Tile kinds follow the game: 0-8 Characters, 9-17 Dots, 18-26 Bamboo, 27-30 winds, 31-33 dragons.
  const C = (n) => n - 1, D = (n) => 8 + n, B = (n) => 17 + n, WEST = 29, NORTH = 30, EAST = 27, SOUTH = 28, RED = 31, GREEN = 32;
  const START = [C(2), C(3), C(4), D(5), D(6), B(1), B(2), B(3), B(7), B(7), RED, RED, NORTH];
  const SEATS = [{ id: 'right', name: 'Rex', role: 'The Shark', img: 'cast/rex.webp' }, { id: 'top', name: 'Hiro', role: 'The Wall', img: 'cast/hiro.webp' }, { id: 'left', name: 'Amara', role: 'The Zen Player', img: 'cast/amara.webp' }];
  const ROUNDS = [[D(8), WEST, RED], [D(1), SOUTH, B(5)], [GREEN, C(6), EAST]];
  const root = document.getElementById('tryhand'); if (!root) return;
  const t = (en) => (window.__t ? window.__t(en) : en);
  const still = () => matchMedia('(prefers-reduced-motion: reduce)').matches;
  const $ = (s) => root.querySelector(s);
  const pond = $('.th-pond'), handEl = $('.th-hand'), meldsEl = $('.th-melds'), acts = $('.th-acts'), meiP = $('.th-mei p'), callEl = $('.th-call'), win = $('.th-win'), steps = [...root.querySelectorAll('.th-steps i')], stepLabel = $('.th-steps span');
  let run = 0, hand = [], opener = null, meiEn = null;
  const wait = (ms, id) => new Promise((res, rej) => setTimeout(() => (id === run ? res() : rej(new Error('closed'))), still() ? Math.min(ms, 250) : ms));
  const face = (k) => { const f = document.createElement('span'); f.className = 'th-face'; f.style.setProperty('--c', k % 9); f.style.setProperty('--r', Math.floor(k / 9)); return f; };
  const NAMES = ['Character', 'Dot', 'Bamboo'];
  const tileName = (k) => (k < 27 ? `${(k % 9) + 1} ${NAMES[Math.floor(k / 9)]}` : ['East Wind', 'South Wind', 'West Wind', 'North Wind', 'Red Dragon', 'Green Dragon', 'White Dragon'][k - 27]);
  const tile = (k, tag = 'span') => { const b = document.createElement(tag); b.className = 'th-tile'; b.dataset.k = k; if (tag === 'button') { b.type = 'button'; b.setAttribute('aria-label', t(tileName(k))); } else { b.setAttribute('role', 'img'); b.setAttribute('aria-label', t(tileName(k))); } b.append(face(k)); return b; };
  // Mei's line: plain words, with **gold** for the tile she means.
  const say = (en, vars) => { meiEn = [en, vars]; meiP.textContent = ''; let txt = t(en); if (vars) for (const k in vars) txt = txt.replace('{' + k + '}', vars[k]); txt.split(/\*\*(.+?)\*\*/).forEach((part, i) => { if (!part) return; if (i % 2) { const b = document.createElement('b'); b.textContent = part; meiP.append(b); } else meiP.append(part); }); };
  document.addEventListener('jc:lang', () => { if (meiEn && !root.hidden) say(meiEn[0], meiEn[2] ? meiEn[2]() : meiEn[1]); });
  // A soft click of tiles, from the game's own recordings; silent if the browser refuses.
  const clacks = ['demo/clack-1.mp3', 'demo/clack-2.mp3', 'demo/clack-3.mp3'].map((u) => { const a = new Audio(); a.preload = 'none'; a.src = u; a.volume = 0.5; return a; });
  let ck = 0; const clack = () => { try { const a = clacks[ck++ % clacks.length]; a.currentTime = 0; a.play().catch(() => {}); } catch {} };
  const fly = (from, to, k, ms = 420) => {
    if (still() || !from.width || !to.width) return Promise.resolve();
    const f = face(k); f.classList.add('th-fly'); f.style.width = from.width + 'px'; document.body.append(f);
    const a = f.animate([{ transform: `translate(${from.left}px, ${from.top}px) scale(1)` }, { transform: `translate(${to.left}px, ${to.top}px) scale(${to.width / from.width})` }], { duration: ms, easing: 'cubic-bezier(.3,.7,.2,1)', fill: 'forwards' });
    f.style.transformOrigin = '0 0';
    return a.finished.catch(() => {}).then(() => f.remove());
  };
  const sortHand = () => hand.sort((a, b) => a - b);
  const drawHand = (drawn = null, pick = null) => {
    handEl.textContent = '';
    hand.forEach((k, i) => { const b = tile(k, 'button'); if (drawn !== null && i === hand.length - 1 && k === drawn) b.classList.add('drawn'); if (k === pick && !handEl.querySelector('.pick')) b.classList.add('pick'); handEl.append(b); });
    if (pick !== null) { const p = handEl.querySelector('.pick'); if (p && root.contains(document.activeElement)) p.focus({ preventScroll: true }); }
  };
  const toPond = async (k, from, id) => {
    const slot = face(k); slot.style.visibility = 'hidden'; pond.querySelectorAll('.last').forEach((x) => x.classList.remove('last')); pond.append(slot);
    await fly(from, slot.getBoundingClientRect(), k); if (id !== run) throw new Error('closed');
    slot.style.visibility = ''; slot.classList.add('last'); clack(); return slot;
  };
  const seatEl = (s) => $('.th-seat.s-' + s);
  const turn = (s) => root.querySelectorAll('.th-seat').forEach((el) => el.classList.toggle('turn', el === (s ? seatEl(s) : null)));
  const call = async (word, id) => { callEl.textContent = t(word); callEl.classList.remove('show'); void callEl.offsetWidth; callEl.classList.add('show'); await wait(1300, id); };
  const step = (n) => { steps.forEach((el, i) => { el.classList.toggle('done', i < n - 1); el.classList.toggle('now', i === n - 1); }); stepLabel.textContent = t('Turn {n} of 4').replace('{n}', n); };
  // Wait for the visitor to play the tile Mei points at; any other tile shakes its head.
  const askDiscard = (k, id) => new Promise((res, rej) => {
    const on = (e) => {
      const b = e.target.closest('.th-tile'); if (!b || !handEl.contains(b)) return;
      if (id !== run) { handEl.removeEventListener('click', on); return rej(new Error('closed')); }
      if (+b.dataset.k !== k) { b.classList.remove('no'); void b.offsetWidth; b.classList.add('no'); return; }
      handEl.removeEventListener('click', on); res(b);
    };
    handEl.addEventListener('click', on);
  });
  const askButton = (label, id) => new Promise((res, rej) => {
    const b = document.createElement('button'); b.type = 'button'; b.className = 'btn gold'; b.textContent = t(label); acts.append(b); b.focus({ preventScroll: true });
    b.addEventListener('click', () => { acts.textContent = ''; id === run ? res() : rej(new Error('closed')); }, { once: true });
  });
  const discard = async (k, line, id) => {
    say(line); drawHand(hand[hand.length - 1], k);
    const b = await askDiscard(k, id);
    const from = b.getBoundingClientRect(); hand.splice(hand.indexOf(k), 1); sortHand(); b.style.visibility = 'hidden';
    await toPond(k, from, id); drawHand();
  };
  const draw = async (k, id) => {
    turn(null); hand.push(k); drawHand(k);
    const el = handEl.lastElementChild; if (el && !still()) el.animate([{ transform: 'translateY(-40px)', opacity: 0 }, { transform: 'none', opacity: 1 }], { duration: 380, easing: 'cubic-bezier(.2,.8,.2,1)' });
    clack(); await wait(450, id);
  };
  const others = async (kinds, id, stopAt = -1) => {
    for (let i = 0; i < 3; i++) {
      const s = SEATS[i]; turn(s.id); say('{name} is thinking.', { name: s.name }); await wait(850, id);
      const slot = await toPond(kinds[i], seatEl(s.id).getBoundingClientRect(), id);
      say('{name} throws the **{tile}**.', { name: s.name, tile: t(tileName(kinds[i])) });
      if (i === stopAt) return slot;
      await wait(900, id);
    }
    return null;
  };
  const play = async () => {
    const id = ++run;
    win.hidden = true; win.classList.remove('on'); win.querySelectorAll('.th-petal').forEach((p) => p.remove());
    pond.textContent = ''; meldsEl.textContent = ''; acts.textContent = ''; hand = START.slice(); sortHand(); drawHand(); turn(null); step(1);
    try {
      say('Welcome to the table. Four sets and a pair win the hand, and you are close already.');
      await wait(2600, id);
      // Turn 1
      await draw(C(9), id);
      await discard(NORTH, 'You drew the **9 Character**. A lone **North Wind** helps nothing, so let it go. Tap it.', id);
      const red = await others(ROUNDS[0], id, 2);
      turn(null); say('Amara threw a **Red Dragon** and you hold two. Call **Pung** to take it.');
      await askButton('Pung', id);
      // the pung: the thrown dragon joins your two, face up beside your hand
      const meld = document.createElement('div'); meld.className = 'th-meld'; meldsEl.append(meld);
      [RED, RED, RED].forEach((k) => meld.append(tile(k)));
      hand = hand.filter((k) => k !== RED); red.classList.add('taken'); red.classList.remove('last'); drawHand(); clack();
      await call('Pung', id);
      // Turn 2
      step(2);
      await discard(C(9), 'One set is made. Now discard the **9 Character**: it has no neighbours.', id);
      await others(ROUNDS[1], id);
      // Turn 3
      step(3);
      await draw(B(9), id);
      await discard(B(9), 'You are one tile from winning: a **4 Dot** or a **7 Dot** finishes your run. The **9 Bamboo** is no use.', id);
      await others(ROUNDS[2], id);
      // Turn 4
      step(4);
      await draw(D(7), id);
      handEl.lastElementChild.classList.add('pick');
      say('There it is, the **7 Dot**. Your hand is complete. Call **Mahjong**.');
      await askButton('Mahjong', id);
      await call('Mahjong', id);
      steps.forEach((el) => { el.classList.add('done'); el.classList.remove('now'); });
      // the winning hand, laid out set by set
      const sets = [['Pung', [RED, RED, RED]], ['Run', [C(2), C(3), C(4)]], ['Run', [D(5), D(6), D(7)]], ['Run', [B(1), B(2), B(3)]], ['Pair', [B(7), B(7)]]];
      const box = win.querySelector('.th-sets'); box.textContent = ''; let n = 0;
      sets.forEach(([label, ks]) => { const s = document.createElement('div'); s.className = 'th-set'; const row = document.createElement('div'); ks.forEach((k) => { const el = tile(k); el.style.setProperty('--i', n++); row.append(el); }); const sm = document.createElement('small'); sm.textContent = t(label); s.append(row, sm); box.append(s); });
      win.hidden = false; requestAnimationFrame(() => win.classList.add('on'));
      if (!still()) for (let i = 0; i < 22; i++) { const p = document.createElement('span'); p.className = 'th-petal'; p.style.left = Math.random() * 100 + '%'; p.style.setProperty('--dx', (Math.random() * 240 - 60) + 'px'); p.style.setProperty('--rot', (Math.random() * 900 - 450) + 'deg'); p.style.animationDuration = 4 + Math.random() * 5 + 's'; p.style.animationDelay = Math.random() * 2.5 + 's'; win.append(p); }
      win.querySelector('.th-ctas a').focus({ preventScroll: true });
    } catch (e) { if (e.message !== 'closed') throw e; }
  };
  const open = (from) => {
    opener = from || document.activeElement;
    root.hidden = false; document.body.classList.add('th-open');
    requestAnimationFrame(() => root.classList.add('on'));
    $('.th-x').focus({ preventScroll: true });
    play();
  };
  const close = () => {
    run++; root.classList.remove('on'); document.body.classList.remove('th-open'); document.querySelectorAll('.th-fly').forEach((f) => f.remove());
    setTimeout(() => { root.hidden = true; }, still() ? 0 : 420);
    if (opener && opener.focus) opener.focus({ preventScroll: true });
  };
  document.querySelectorAll('[data-tryhand]').forEach((b) => b.addEventListener('click', (e) => { e.preventDefault(); open(b); }));
  $('.th-x').addEventListener('click', close);
  root.querySelector('[data-th-again]').addEventListener('click', play);
  root.querySelector('[data-th-close]').addEventListener('click', close);
  root.addEventListener('keydown', (e) => {
    if (e.key === 'Escape') { e.stopPropagation(); close(); return; }
    if (e.key !== 'Tab') return;
    // focus stays inside the table while it is open
    const f = [...root.querySelectorAll('button, a[href]')].filter((el) => el.offsetParent !== null && !el.closest('[hidden]'));
    if (!f.length) return; const first = f[0], last = f[f.length - 1];
    if (e.shiftKey && document.activeElement === first) { e.preventDefault(); last.focus(); } else if (!e.shiftKey && document.activeElement === last) { e.preventDefault(); first.focus(); }
  });
  // the tile sheet is fetched when the button is first pointed at, so the table opens ready
  const warm = () => { new Image().src = 'demo/tiles.webp'; };
  document.querySelectorAll('[data-tryhand]').forEach((b) => { b.addEventListener('pointerenter', warm, { once: true }); b.addEventListener('focus', warm, { once: true }); });
  if (/[?&#]try(=|$|&)/.test(location.search + location.hash)) open(null);
})();
