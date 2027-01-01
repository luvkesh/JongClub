// ---- Sheets: the long lists. A tap on the dark, the cross, Escape or the back gesture closes them.
document.querySelectorAll('[data-sheet]').forEach((b) => b.addEventListener('click', () => {
  const d = document.getElementById(b.dataset.sheet);
  d.showModal(); d.scrollTop = 0;
}));
document.querySelectorAll('dialog.sheet').forEach((d) => d.addEventListener('click', (e) => { if (e.target === d || e.target.closest('[data-close]')) d.close(); }));

// ---- Invite a friend: the phone's own share sheet, or the link copied where there is none.
(() => {
  const b = document.getElementById('invite'), s = b.querySelector('span'), t = (x) => (window.__t ? window.__t(x) : x);
  b.addEventListener('click', async () => {
    const url = document.querySelector('.top-play').href; // the game's address, as this copy of the site knows it
    if (navigator.share) { try { await navigator.share({ title: 'JongClub', text: t('Play mahjong with me.'), url }); return; } catch (e) { if (e && e.name === 'AbortError') return; } }
    let ok = false;
    try { await navigator.clipboard.writeText(url); ok = true; } catch {}
    if (!ok) { open(url, '_blank', 'noopener'); return; }
    s.textContent = t('Link copied'); setTimeout(() => { s.textContent = t('Invite a friend'); }, 2200);
  });
})();
