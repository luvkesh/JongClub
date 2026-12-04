// ---- Rows that scroll sideways on phones (the Regulars) can be scrolled from the keyboard too:
// they take a Tab stop and a name only while they actually scroll.
(() => {
  const rows = [...document.querySelectorAll('.c-cast')];
  if (!rows.length) return;
  const check = () => rows.forEach((r) => {
    const scrolls = r.scrollWidth > r.clientWidth + 2;
    if (scrolls && !r.hasAttribute('tabindex')) { r.tabIndex = 0; window.__attr ? window.__attr(r, 'aria-label', 'The Regulars') : r.setAttribute('aria-label', 'The Regulars'); }
    else if (!scrolls && r.hasAttribute('tabindex')) { r.removeAttribute('tabindex'); r.removeAttribute('aria-label'); }
  });
  check();
  addEventListener('resize', check, { passive: true });
})();
