// The Club Road on screen: the road itself (levels, ranks and their rewards), Feats,
// the "Next on your road" card on Home, the results card's XP block, the level-up
// ceremony and the title chooser on Profile. Rules live in progression/clubRoad.ts.

import './progress.css';
import {
  FEAT_JP, RANKS, ROAD_MAX, claimAllLevels, claimFeat, claimLevel, featGoal, featName, featStates, featsToClaim, firstGameReady,
  nearestFeat, nextBigReward, nextRank, progOf, rankName, rankOf, rewardAt, roadLevel, roadToClaim, streakBonus, tierName,
  titleLabel, titlesEarned, type Collected, type FeatState, type RoadReward,
} from '../../progression/clubRoad';
import { saveProfile, type Profile, type Rewards } from '../../progression/profile';
import { byId, type CosmeticCategory } from '../../cosmetics/catalog';
import { RANK_COLORS } from '../../cosmetics/rankFrames';
import type { AppCtx } from '../ctx';
import { clear, fmt, h } from '../dom';
import { glyph } from '../glyphs';
import { toastPoints } from '../economySheets';
import { tr } from '../../i18n';

const priceOf = (c: CosmeticCategory, id: string) => byId(c, id)?.price ?? 0;

/** Category -> drawn glyph for a gift. */
const CAT_GLYPH: Partial<Record<CosmeticCategory, string>> = { tileSet: 'tiles', table: 'table', environment: 'room', frame: 'frame', avatar: 'shirt', accessory: 'glasses', winAnimation: 'sparkle', tableEffect: 'wand', sound: 'note', rack: 'rack' };

// ------------------------------------------------------------ pieces

/** A rank seal: a round medallion in the rank's metals with the level struck in the middle. */
export function rankSeal(level: number, cls = ''): HTMLElement {
  const r = rankOf(level);
  const [outer, hi, deep] = RANK_COLORS[r.id];
  const id = `cs${Math.random().toString(36).slice(2, 8)}`;
  const studs = Array.from({ length: 12 }, (_, i) => {
    const a = (i / 12) * Math.PI * 2;
    return `<circle cx="${(50 + Math.cos(a) * 43).toFixed(2)}" cy="${(50 + Math.sin(a) * 43).toFixed(2)}" r="1.6" fill="${hi}" opacity="0.85"/>`;
  }).join('');
  const svg = `<svg viewBox="0 0 100 100" aria-hidden="true"><defs><radialGradient id="${id}" cx="38%" cy="30%" r="80%"><stop offset="0" stop-color="${hi}"/><stop offset="0.45" stop-color="${outer}"/><stop offset="1" stop-color="${deep}"/></radialGradient><linearGradient id="${id}g" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#fff3d1"/><stop offset="0.5" stop-color="#d9b45c"/><stop offset="1" stop-color="#7a5a2c"/></linearGradient></defs><circle cx="50" cy="50" r="48" fill="url(#${id}g)"/><circle cx="50" cy="50" r="40" fill="url(#${id})" stroke="${deep}" stroke-width="1.2"/>${studs}<circle cx="50" cy="50" r="31" fill="none" stroke="${hi}" stroke-opacity="0.5" stroke-width="0.8"/></svg>`;
  return h('span', { class: `cr-seal ${cls}`.trim(), 'data-rank': r.id, title: rankName(r.id) }, h('span', { class: 'cr-seal-art', html: svg }), h('b', { class: 'cr-seal-n' }, String(level)));
}

/** A progress meter (role="progressbar"). */
function meter(now: number, max: number, cls = ''): HTMLElement {
  const pct = max > 0 ? Math.min(100, (now / max) * 100) : 100;
  return h('div', { class: `cr-meter ${cls}`.trim(), role: 'progressbar', 'aria-valuemin': '0', 'aria-valuemax': String(max), 'aria-valuenow': String(Math.min(now, max)) }, h('i', { style: { width: `${pct}%` } }));
}

/** What a road reward is, in words. */
export function rewardLabel(r: RoadReward): string {
  const piece = r.cosmetic ? byId(r.cosmetic.category, r.cosmetic.id)?.name ?? r.cosmetic.id : '';
  if (r.kind === 'points') return tr('{n} Jong Points', { n: fmt(r.jongPoints ?? 0) });
  if (r.kind === 'rank') return tr('{frame} and a new title', { frame: piece });
  if (r.kind === 'summit') return tr('{piece} and the title {title}', { piece, title: rankName('legend') });
  return piece;
}

function rewardIcon(r: RoadReward): string {
  if (r.kind === 'points') return glyph('coin');
  if (r.kind === 'rank') return glyph('crown');
  if (r.kind === 'summit') return glyph('star');
  return glyph(CAT_GLYPH[r.cosmetic!.category] ?? 'sparkle');
}

/** Swatch dots for a cosmetic reward, so the gift shows its colours before you have it. */
function swatch(r: RoadReward): HTMLElement | null {
  if (!r.cosmetic) return null;
  const c = byId(r.cosmetic.category, r.cosmetic.id);
  if (!c) return null;
  return h('span', { class: 'cr-swatch', 'aria-hidden': 'true' }, ...c.swatch.map((col) => h('i', { style: { background: col } })));
}

/** "~3 games" from the XP still needed (a typical game gives about 300 XP). */
const gamesFor = (xp: number) => Math.max(1, Math.ceil(xp / 300));

function collectedToast(list: Collected[]) {
  const jp = list.reduce((a, c) => a + c.jongPoints, 0);
  const pieces = list.filter((c) => c.added).length;
  if (jp) toastPoints(jp, pieces ? tr('and {n} new pieces from your Club Road', { n: pieces }) : tr('from your Club Road'));
}

// ------------------------------------------------------------ Home: next on your road

/** The Home card: where you are, what the next level gives, the next big prize, and anything to collect. */
export function roadHomeCard(ctx: AppCtx): HTMLElement {
  const p = ctx.profile;
  const g = progOf(p);
  const lv = roadLevel(p.xp);
  const next = rewardAt(lv.level + 1);
  const big = nextBigReward(lv.level);
  const ready = roadToClaim(p).length + featsToClaim(p).length;
  const feat = nearestFeat(p);
  const rank = rankOf(lv.level);
  const lines: (Node | null)[] = [];
  if (next) lines.push(h('li', {}, h('span', { class: 'cr-li-ico', html: rewardIcon(next) }), h('span', {}, tr('Level {n}', { n: lv.level + 1 }), ': ', h('b', {}, rewardLabel(next)), h('small', { class: 'cr-soft' }, ` · ${tr('about {n} games', { n: gamesFor(lv.need - lv.into) })}`))));
  if (big && big.level !== lv.level + 1) lines.push(h('li', {}, h('span', { class: 'cr-li-ico', html: rewardIcon(big) }), h('span', {}, tr('Level {n}', { n: big.level }), ': ', h('b', {}, rewardLabel(big)))));
  if (feat && feat.next !== null) lines.push(h('li', {}, h('span', { class: 'cr-li-ico', html: glyph('medal') }), h('span', {}, h('b', {}, `${featName(feat.feat.id)} · ${tierName(feat.reached)}`), ` ${fmt(feat.value)} / ${fmt(feat.next)}`)));
  const boosts: HTMLElement[] = [];
  if (firstGameReady(p)) boosts.push(h('span', { class: 'cr-chip boost' }, h('span', { html: glyph('sparkle') }), tr('Double XP on your first game today')));
  if (p.streak >= 1) boosts.push(h('span', { class: 'cr-chip hot' }, h('span', { html: glyph('flame') }), tr('Hot streak: {n} wins. Win again for +{pct}% XP', { n: p.streak, pct: Math.round(streakBonus(p.streak + 1) * 100) })));
  return h(
    'section',
    { class: `cr-home${g.seen ? '' : ' new'}`, 'aria-label': tr('Club Road') },
    h(
      'button',
      { type: 'button', class: 'cr-home-hit', 'aria-label': tr('Open the Club Road'), onclick: () => ctx.go('road') },
    ),
    rankSeal(lv.level),
    h(
      'div',
      { class: 'cr-home-body' },
      h('p', { class: 'cr-eyebrow' }, g.seen ? tr('Next on your road') : tr('New: the Club Road')),
      h('h3', { class: 'cr-home-t' }, tr('Level {n}', { n: lv.level }), h('span', { class: 'cr-rank-name' }, ` · ${rankName(rank.id)}`)),
      meter(lv.into, lv.need),
      h('p', { class: 'cr-soft small' }, tr('{a} / {b} XP to level {n}', { a: fmt(lv.into), b: fmt(lv.need), n: lv.level + 1 })),
      h('ul', { class: 'cr-next' }, ...lines),
      boosts.length ? h('div', { class: 'cr-chips' }, ...boosts) : null,
    ),
    ready ? h('span', { class: 'cr-badge', 'aria-label': tr('{n} rewards to collect', { n: ready }) }, h('span', { html: glyph('star') }), tr('{n} to collect', { n: ready })) : null,
  );
}

// ------------------------------------------------------------ the Club Road screen

let tab: 'road' | 'feats' = 'road';

export function roadScreen(ctx: AppCtx): HTMLElement {
  const p = ctx.profile;
  const g = progOf(p);
  if (!g.seen) {
    g.seen = true;
    saveProfile(p);
  }
  const root = h('div', { class: 'screen cr-screen' });
  const draw = () => {
    clear(root).append(header(ctx, draw), tabs(draw), tab === 'road' ? road(ctx, draw) : feats(ctx, draw));
  };
  draw();
  // Bring the current level into view on the road.
  requestAnimationFrame(() => root.querySelector('.cr-node.current')?.scrollIntoView({ block: 'center', behavior: 'instant' as ScrollBehavior }));
  return root;
}

function header(ctx: AppCtx, again: () => void): HTMLElement {
  const p = ctx.profile;
  const lv = roadLevel(p.xp);
  const rank = rankOf(lv.level);
  const nr = nextRank(lv.level);
  const ready = roadToClaim(p);
  const feats = featsToClaim(p);
  const total = ready.length + feats.length;
  const collectAll = () => {
    const got = claimAllLevels(p, priceOf);
    let jp = got.reduce((a, c) => a + c.jongPoints, 0);
    for (const id of new Set(feats.map(([f]) => f))) jp += claimFeat(p, id);
    saveProfile(p);
    ctx.applyLoadout();
    toastPoints(jp, tr('from your Club Road'));
    if (got.some((c) => c.reward.kind === 'rank' || c.reward.kind === 'summit')) levelUpCeremony(ctx, Math.max(...got.map((c) => c.level)), got);
    again();
  };
  return h(
    'header',
    { class: 'cr-head' },
    rankSeal(lv.level, 'lg'),
    h(
      'div',
      { class: 'cr-head-body' },
      h('p', { class: 'cr-eyebrow' }, tr('Club Road')),
      h('h1', { class: 'cr-title' }, tr('Level {n}', { n: lv.level }), h('span', { class: 'cr-rank-name' }, ` · ${rankName(rank.id)}`)),
      meter(lv.into, lv.need, 'lg'),
      h('p', { class: 'cr-soft small' }, lv.level >= ROAD_MAX ? tr('Legend levels: {a} / {b} XP to the next', { a: fmt(lv.into), b: fmt(lv.need) }) : tr('{a} / {b} XP to level {n}', { a: fmt(lv.into), b: fmt(lv.need), n: lv.level + 1 })),
      nr ? h('p', { class: 'cr-soft small' }, tr('{rank} at level {n}: a new frame and title', { rank: rankName(nr.id), n: nr.from })) : null,
      h('p', { class: 'cr-how small' }, tr('Earn XP by playing games, passing lessons, the Daily Hand, drills, mini-games and weekly challenges. Your first game each day is worth double, and every win in a row adds 10%.')),
    ),
    total ? h('button', { class: 'btn primary cr-collect', onclick: collectAll }, h('span', { html: glyph('star') }), tr('Collect all ({n})', { n: total })) : null,
  );
}

function tabs(again: () => void): HTMLElement {
  const b = (id: typeof tab, label: string) => h('button', { type: 'button', role: 'tab', class: `cr-tab${tab === id ? ' on' : ''}`, 'aria-selected': String(tab === id), onclick: () => ((tab = id), again()) }, label);
  return h('div', { class: 'cr-tabs seg', role: 'tablist' }, b('road', tr('The road')), b('feats', tr('Feats')));
}

function road(ctx: AppCtx, again: () => void): HTMLElement {
  const p = ctx.profile;
  const g = progOf(p);
  const lv = roadLevel(p.xp).level;
  const chapters = RANKS.map((r, i) => {
    const end = i + 1 < RANKS.length ? RANKS[i + 1].from - 1 : ROAD_MAX;
    const nodes: HTMLElement[] = [];
    for (let l = Math.max(2, r.from); l <= end; l++) nodes.push(node(ctx, l, lv, g.claimed.includes(l), again));
    const open = lv >= r.from;
    return h(
      'section',
      { class: `cr-chapter${open ? ' open' : ''}`, 'data-rank': r.id },
      h('h2', { class: 'cr-chapter-t' }, rankSeal(r.from, 'sm'), h('span', {}, rankName(r.id)), h('small', { class: 'cr-soft' }, r.from === 1 ? tr('Levels 1 to {b}', { b: end }) : tr('Levels {a} to {b}', { a: r.from, b: end }))),
      h('ol', { class: 'cr-nodes' }, ...nodes),
    );
  });
  const legend = lv >= ROAD_MAX ? h('p', { class: 'cr-soft cr-legend' }, h('span', { html: glyph('star') }), tr('Past level 60, every Legend level pays 500 Jong Points.')) : null;
  return h('div', { class: 'cr-road' }, ...chapters, legend);
}

function node(ctx: AppCtx, level: number, current: number, claimed: boolean, again: () => void): HTMLElement {
  const r = rewardAt(level)!;
  const reached = current >= level;
  const state = claimed ? 'claimed' : reached ? 'ready' : level === current + 1 ? 'next' : 'locked';
  const claim = () => {
    const c = claimLevel(ctx.profile, level, priceOf);
    if (!c) return;
    saveProfile(ctx.profile);
    collectedToast([c]);
    if (c.reward.kind === 'rank' || c.reward.kind === 'summit') levelUpCeremony(ctx, level, [c]);
    again();
  };
  return h(
    'li',
    { class: `cr-node ${state} k-${r.kind}${level === current ? ' current' : ''}` },
    h('span', { class: 'cr-node-n' }, String(level)),
    h('span', { class: 'cr-node-ico', html: rewardIcon(r) }),
    h('span', { class: 'cr-node-body' }, h('span', { class: 'cr-node-t' }, rewardLabel(r)), swatch(r)),
    state === 'ready'
      ? h('button', { class: 'btn sm primary', onclick: claim }, tr('Collect'))
      : state === 'claimed'
        ? h('span', { class: 'cr-node-done', 'aria-label': tr('Collected'), html: glyph('check') })
        : h('span', { class: 'cr-node-lock', 'aria-label': tr('Locked'), html: glyph('lock') }),
  );
}

function feats(ctx: AppCtx, again: () => void): HTMLElement {
  const p = ctx.profile;
  const card = (s: FeatState) => {
    const ready = s.reached > s.collected;
    const pay = FEAT_JP.slice(s.collected, s.reached).reduce((a, b) => a + b, 0);
    const prevGoal = s.reached ? s.feat.goals[s.reached - 1] : 0;
    return h(
      'article',
      { class: `cr-feat t${s.reached}${ready ? ' ready' : ''}` },
      h('span', { class: 'cr-feat-ico', html: glyph(s.reached >= 4 ? 'crown' : 'medal') }),
      h(
        'div',
        { class: 'cr-feat-body' },
        h('h3', { class: 'cr-feat-t' }, featName(s.feat.id), s.reached ? h('span', { class: `cr-tier t${s.reached}` }, tierName(s.reached - 1)) : null),
        h('p', { class: 'cr-soft small' }, s.next !== null ? featGoal(s.feat.id, s.next) : tr('Jade reached: the title {title} is yours.', { title: featName(s.feat.id) })),
        s.next !== null ? meter(s.value - prevGoal, s.next - prevGoal) : meter(1, 1),
        h('p', { class: 'cr-feat-foot small' }, h('span', { class: 'cr-pips', 'aria-hidden': 'true' }, ...[0, 1, 2, 3].map((t) => h('i', { class: `t${t + 1}${t < s.reached ? ' on' : ''}` }))), s.next !== null ? h('span', { class: 'cr-soft' }, `${fmt(s.value)} / ${fmt(s.next)} · ${tierName(s.reached)} ${tr('pays {n} JP', { n: fmt(FEAT_JP[s.reached]) })}`) : null),
      ),
      ready ? h('button', { class: 'btn sm primary', onclick: () => (toastPoints(claimFeat(p, s.feat.id), featName(s.feat.id)), saveProfile(p), again()) }, tr('Collect {n} JP', { n: fmt(pay) })) : null,
    );
  };
  const states = featStates(p).sort((a, b) => Number(b.reached > b.collected) - Number(a.reached > a.collected));
  return h('div', { class: 'cr-feats' }, h('p', { class: 'cr-soft small cr-feats-lede' }, tr('Four tiers for each feat: Bronze, Silver, Gold and Jade. Jade gives the feat’s title.')), ...states.map(card));
}

// ------------------------------------------------------------ results

/** The results card's Club Road block: XP line by line, the meter filling, new feat tiers. */
export function resultsRoad(ctx: AppCtx, rw: Rewards): HTMLElement | null {
  if (!rw.xp && !rw.feats.length) return null;
  const p = ctx.profile;
  const lv = roadLevel(p.xp);
  const fill = meter(0, lv.need, 'lg');
  // Fill from where you were (or from empty after a level-up) to where you are now.
  const startPct = rw.levelAfter > rw.levelBefore ? 0 : Math.max(0, ((lv.into - rw.xp) / lv.need) * 100);
  const bar = fill.querySelector('i') as HTMLElement;
  bar.style.width = `${startPct}%`;
  requestAnimationFrame(() => requestAnimationFrame(() => (bar.style.width = `${Math.min(100, (lv.into / lv.need) * 100)}%`)));
  const block = h(
    'div',
    { class: 'cr-results' },
    h('div', { class: 'cr-results-head' }, rankSeal(lv.level, 'sm'), h('span', {}, h('b', {}, tr('Club XP +{n}', { n: fmt(rw.xp) })), h('small', { class: 'cr-soft' }, ` · ${tr('{a} / {b} XP to level {n}', { a: fmt(lv.into), b: fmt(lv.need), n: lv.level + 1 })}`))),
    fill,
    rw.xpLines.length > 1 ? h('ul', { class: 'cr-xp-lines' }, ...rw.xpLines.map((l) => h('li', {}, h('span', {}, l.label), h('span', { class: 'num' }, `+${fmt(l.xp)}`)))) : null,
    rw.feats.length ? h('div', { class: 'cr-chips' }, ...rw.feats.map((f) => h('span', { class: `cr-chip feat t${f.tier + 1}` }, h('span', { html: glyph('medal') }), tr('{feat}: {tier} reached', { feat: featName(f.id), tier: tierName(f.tier) })))) : null,
  );
  if (rw.levelAfter > rw.levelBefore) window.setTimeout(() => levelUpCeremony(ctx, rw.levelAfter, null, rw.levelBefore), 1200);
  return block;
}

// ------------------------------------------------------------ the level-up ceremony

/**
 * A short ceremony over everything: the rank seal strikes in, the new level, and the
 * rewards now waiting on the road (or just collected). Tap or press a key to close.
 */
export function levelUpCeremony(ctx: AppCtx, level: number, collected: Collected[] | null, from?: number) {
  document.querySelector('.cr-ceremony')?.remove();
  const lastRank = collected?.filter((c) => c.reward.kind === 'rank').pop();
  const rankUp = collected ? (lastRank ? rankOf(lastRank.level) : null) : RANKS.find((r) => r.from > (from ?? level - 1) && r.from <= level);
  const rewards: RoadReward[] = collected ? collected.map((c) => c.reward) : Array.from({ length: level - (from ?? level - 1) }, (_, i) => rewardAt((from ?? level - 1) + 1 + i)).filter((r): r is RoadReward => !!r);
  const shown = rewards.slice(-4);
  const close = () => {
    el.classList.add('out');
    window.setTimeout(() => el.remove(), 320);
    window.removeEventListener('keydown', onKey);
  };
  const onKey = (e: KeyboardEvent) => (e.key === 'Escape' || e.key === 'Enter' || e.key === ' ') && (e.preventDefault(), close());
  const el = h(
    'div',
    { class: `cr-ceremony${rankUp ? ' rank-up' : ''}`, role: 'dialog', 'aria-modal': 'true', 'aria-label': tr('Level {n}', { n: level }) },
    h('div', { class: 'cr-rays', 'aria-hidden': 'true' }),
    h(
      'div',
      { class: 'cr-cer-card' },
      h('p', { class: 'cr-eyebrow' }, rankUp ? tr('New rank') : tr('Level up')),
      rankSeal(lastRank?.level ?? level, 'xl'),
      h('h2', { class: 'cr-cer-t' }, rankUp ? rankName(rankUp.id) : tr('Level {n}', { n: level })),
      rankUp ? h('p', { class: 'cr-soft' }, tr('Level {n}', { n: level })) : null,
      h('ul', { class: 'cr-cer-rewards' }, ...shown.map((r, i) => h('li', { style: { animationDelay: `${0.35 + i * 0.12}s` } }, h('span', { class: 'cr-li-ico', html: rewardIcon(r) }), h('span', {}, rewardLabel(r)), swatch(r)))),
      h('p', { class: 'cr-soft small' }, collected ? tr('Collected. Your new pieces are in your Collection.') : tr('Waiting for you on the Club Road.')),
      h(
        'div',
        { class: 'btn-row' },
        h('button', { class: 'btn ghost', onclick: close }, tr('Later')),
        collected ? null : h('button', { class: 'btn primary', onclick: () => (close(), (ctx.modal.hidden = true), ctx.go('road')) }, tr('Open the Club Road')),
      ),
    ),
  );
  el.addEventListener('click', (e) => e.target === el && close());
  window.addEventListener('keydown', onKey);
  document.body.append(el);
  (el.querySelector('.btn.primary, .btn') as HTMLElement | null)?.focus();
}

/** A small toast when a level is gained away from the results card (a lesson, a mini-game). */
export function levelToast(ctx: AppCtx, level: number) {
  const t = h('button', { type: 'button', class: 'cr-toast', role: 'status', onclick: () => ctx.go('road') }, rankSeal(level, 'sm'), h('span', {}, h('b', {}, tr('Level {n}', { n: level })), ' ', tr('Your reward is waiting on the Club Road.')));
  document.body.append(t);
  window.setTimeout(() => t.classList.add('out'), 3600);
  window.setTimeout(() => t.remove(), 4100);
}

// ------------------------------------------------------------ profile: title

/** The title chooser for Profile: every title earned, or a hint at the first one. */
export function titleChooser(ctx: AppCtx, onChange?: () => void): HTMLElement {
  const p: Profile = ctx.profile;
  const g = progOf(p);
  const earned = titlesEarned(p);
  const lv = roadLevel(p.xp).level;
  if (!earned.length) return h('p', { class: 'cr-soft small cr-title-hint' }, h('span', { html: glyph('crown') }), tr('Reach level 5 on the Club Road for your first title.'), ' ', h('button', { class: 'link', onclick: () => ctx.go('road') }, tr('Open the Club Road')));
  const sel = h('select', { class: 'cr-title-sel', 'aria-label': tr('Title') }, h('option', { value: '' }, tr('No title')), ...earned.map((k) => h('option', { value: k, selected: g.title === k }, titleLabel(k)))) as HTMLSelectElement;
  sel.onchange = () => {
    progOf(p).title = sel.value;
    saveProfile(p);
    onChange?.();
  };
  return h(
    'div',
    { class: 'cr-title-row' },
    rankSeal(lv, 'sm'),
    h('label', { class: 'cr-title-lab' }, h('span', { class: 'cr-eyebrow' }, tr('Title')), sel),
    h('button', { class: 'btn sm ghost', onclick: () => ctx.go('road') }, tr('Club Road')),
  );
}

