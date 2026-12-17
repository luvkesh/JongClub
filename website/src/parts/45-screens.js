// ---- device screens (parts/45-screens.css): the lesson and club films load when their device nears the screen
// and play only while it is on screen; people who asked for less motion or data keep the still.
(() => {
  if (matchMedia('(prefers-reduced-motion: reduce)').matches || (navigator.connection && navigator.connection.saveData)) return;
  const small = Math.min(innerWidth, innerHeight) <= 820;
  document.querySelectorAll('.scr > video').forEach((v) => {
    let loaded = false;
    v.addEventListener('playing', () => v.classList.add('on'), { once: true });
    new IntersectionObserver(([e]) => {
      if (e.isIntersecting) {
        if (!loaded) { loaded = true; v.src = (small && v.dataset.srcSm) || v.dataset.src; v.load(); }
        v.play().catch(() => {});
      } else if (loaded) v.pause();
    }, { rootMargin: '200px 0px' }).observe(v);
  });
})();
