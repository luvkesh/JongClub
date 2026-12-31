// What happens in the two device films (see devicefilm.cjs). Every rest shows whole cards and whole rows.
const seg = (F, k) => F.press(`css:.lesson-progress .lp-seg:nth-child(${k})`, { ms: 560 });

// Learn: the academy, then the first lesson with Mei, one short scene after another.
exports.learn = async (F) => {
  await F.go('learn');
  // Down by a hair, so the lower three cards stand whole on the screen and the words over the heading stay clear of the bar.
  const rest = await F.eval(() => {
    const m = document.querySelector('main#screen'), f = window.__film;
    m.scrollTop = Math.max(0, Math.round(m.querySelector('.lx-choices').getBoundingClientRect().bottom - innerHeight + 9));
    f.ptr.x = 1060; f.ptr.y = 700; f.place();
    return m.scrollTop;
  });
  console.log(`the academy rests ${rest} px down`);
  await F.run(200);
  F.start();
  await F.rest(1500);
  await F.press('css:.learn .lux-card .lux-hit', { after: 1500 });
  await F.aside(1330, 700);
  await F.rest(1900);
  await F.press('next', { after: 900 });
  await F.aside(1330, 640);
  await F.rest(1900);
  await seg(F, 4);
  await F.aside(1330, 640);
  await F.rest(4200);
  await F.press('next', { after: 900 });
  await F.aside(1330, 640);
  await F.rest(1900);
  await seg(F, 7);
  await F.aside(1330, 640);
  await F.rest(1800);
  await seg(F, 10);
  await F.aside(1330, 640);
  await F.rest(2600);
  await seg(F, 14);
  await F.aside(1330, 640);
  await F.rest(4600);
  // Back to the academy, the arrow where it began: the film goes round without a cut.
  await F.press('css:[data-screen=learn]', { after: 500 });
  await F.scroll(rest, 500);
  await F.aside(1060, 700);
  await F.rest(1200);
};

// The Club: the season and its reward track, the rankings, the leagues and the tournaments.
const card = (k) => `css:.lux-card:nth-child(${k}) .lux-hit`;
exports.club = async (F) => {
  await F.go('club');
  await F.run(2500);
  F.start();
  await F.rest(2000);
  await F.press(card(1), { after: 900 });
  await F.rest(1500);
  await F.scroll(322);
  await F.rest(900);
  await F.press('css:.season-track .sr:nth-child(5) button', { after: 700 });
  await F.rest(1500);
  await F.press('lovely', { after: 600 });
  await F.scroll(322);
  await F.eval(() => { const t = document.querySelector('.season-track'); window.__film.across(t, t.children[8].offsetLeft - t.children[0].offsetLeft, 1300); });
  await F.run(1300);
  await F.rest(1500);
  await F.press('css:[data-screen=club]', { after: 900 });
  await F.rest(500);
  await F.scroll(694, 1250);
  await F.rest(1900);
  await F.press('css:.cl-filters button:nth-child(2)', { after: 700 });
  await F.rest(1200);
  await F.scroll(9999, 1100);
  await F.rest(1900);
  await F.scroll(0, 1100);
  await F.press(card(3), { after: 900 });
  await F.rest(900);
  await F.scroll(262);
  await F.rest(2600);
  // Back to the club's first page, where the film begins: it goes round without a cut.
  await F.press('css:[data-screen=club]', { after: 900 });
  await F.scroll(0, 400);
  await F.rest(900);
};
