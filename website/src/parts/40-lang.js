// ---- Languages: the page's words in the game's six languages. The English text is the key (src/i18n).
(() => {
  const store = { get(k) { try { return localStorage.getItem(k); } catch { return null; } }, set(k, v) { try { localStorage.setItem(k, v); } catch {} } };
  const I18N = {{I18N}};
  const FONTS = {
    'zh-Hans': 'Noto+Serif+SC:wght@500;700&family=Noto+Sans+SC:wght@400;500',
    'zh-Hant': 'Noto+Serif+TC:wght@500;700&family=Noto+Sans+TC:wght@400;500',
    ja: 'Noto+Serif+JP:wght@500;700&family=Noto+Sans+JP:wght@400;500',
    ar: 'Noto+Naskh+Arabic:wght@500;700&family=Noto+Sans+Arabic:wght@400;500',
    hi: 'Noto+Serif+Devanagari:wght@500;700&family=Noto+Sans+Devanagari:wght@400;500',
  };
  const LANG = 'jongclub.lang.v1';
  const texts = [], attrs = [];
  // A headline with a number in it is one sentence in every language; the number is gold wherever it stands.
  const nums = [...document.querySelectorAll('[data-num]')].map((el) => [el, el.textContent.trim()]);
  const walk = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT, { acceptNode: (n) => (n.parentElement.closest('script, style, .lang-menu, [data-num]') || !n.nodeValue.trim() ? NodeFilter.FILTER_REJECT : NodeFilter.FILTER_ACCEPT) });
  for (let n; (n = walk.nextNode()); ) texts.push([n, n.nodeValue]);
  document.body.querySelectorAll('[alt], [aria-label]').forEach((el) => ['alt', 'aria-label'].forEach((a) => el.getAttribute(a)?.trim() && attrs.push([el, a, el.getAttribute(a)])));
  const menu = document.getElementById('lang-menu'), btn = document.getElementById('lang-btn');
  let cur = 'en';
  window.__t = (en) => (I18N[cur] || {})[en.trim()] || en;
  // Labels the page changes later keep their English source here, so a language change translates the current label, not the first one.
  window.__attr = (el, a, en) => { const r = attrs.find(([e, x]) => e === el && x === a); if (r) r[2] = en; else attrs.push([el, a, en]); el.setAttribute(a, window.__t(en)); };
  const apply = (l) => {
    cur = l;
    const d = I18N[l] || {};
    const tr = (en) => { const k = en.trim(), t = d[k.replace(/\s+/g, ' ')]; return t ? en.replace(k, t) : en; };
    // A dot between two facts stays with the first, so no line begins with it; a slash stays with the words on both sides.
    const glue = (t) => t.replace(/ \/ /g, '\u00a0/\u00a0').replace(/ · /g, '\u00a0· ');
    texts.forEach(([n, en]) => { if (n.isConnected) n.nodeValue = glue(tr(en)); });
    attrs.forEach(([el, a, en]) => el.setAttribute(a, tr(en)));
    nums.forEach(([el, en]) => { el.replaceChildren(...tr(en).split(/(\d+)/).filter(Boolean).map((x) => { if (!/^\d+$/.test(x)) return x; const b = document.createElement('b'); b.textContent = x; return b; })); });
    document.documentElement.lang = l;
    document.documentElement.dir = l === 'ar' ? 'rtl' : 'ltr';
    if (FONTS[l] && !document.getElementById('font-' + l)) { const k = document.createElement('link'); k.id = 'font-' + l; k.rel = 'stylesheet'; k.href = 'https://fonts.googleapis.com/css2?family=' + FONTS[l] + '&display=swap'; document.head.appendChild(k); }
    menu.querySelectorAll('button').forEach((b) => (b.dataset.lang === l ? b.setAttribute('aria-current', 'true') : b.removeAttribute('aria-current')));
    document.dispatchEvent(new Event('jc:lang'));
    store.set(LANG, l);
  };
  const shut = (back) => { if (menu.hidden) return; menu.hidden = true; btn.setAttribute('aria-expanded', 'false'); if (back) btn.focus(); };
  btn.addEventListener('click', () => { menu.hidden = !menu.hidden; btn.setAttribute('aria-expanded', String(!menu.hidden)); });
  menu.addEventListener('click', (e) => { const b = e.target.closest('[data-lang]'); if (b) { apply(b.dataset.lang); shut(true); } });
  menu.closest('.lang').addEventListener('focusout', (e) => { if (e.relatedTarget && !e.currentTarget.contains(e.relatedTarget)) shut(false); });
  addEventListener('click', (e) => { if (!e.target.closest('.lang')) shut(false); });
  addEventListener('keydown', (e) => { if (e.key === 'Escape') shut(true); });
  const saved = store.get(LANG), guess = (navigator.language || 'en').toLowerCase();
  const first = saved || (guess.startsWith('zh') ? (/hant|-tw|-hk|-mo/.test(guess) ? 'zh-Hant' : 'zh-Hans') : ['ja', 'ar', 'hi'].find((x) => guess.startsWith(x)) || 'en');
  if (first !== 'en') apply(first); else menu.querySelector('[data-lang=en]').setAttribute('aria-current', 'true');
})();
