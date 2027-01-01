// Live tables: the lobby list, hosting, joining by code, and the waiting
// room before a multiplayer game starts.

import { seatNames, type Personality } from '../ai/players';
import { cleanAvatar } from '../cosmetics/avatar';
import type { AvatarSpec } from '../cosmetics/catalog';
import { GAME_LENGTHS, liveSafeLength, type GameLength } from '../engine/rounds';
import { VARIATIONS } from '../engine/rules';
import { randomSeed } from '../engine/rng';
import type { Club, TableSession, Who } from '../net/session';
import { clear, copyWithNote, flashNote, h } from './dom';
import { showFace } from './face';
import { icon } from './icons';
import './live.css';
import './etiquette.css';
import type { MatchOptions, SeatSpec, TableConfig } from './match';
import { listSep, tr, trn } from '../i18n';
import { tableFor } from './screens/tables';
import { block, isBlocked, REPORT_REASONS, type ReportReason } from '../net/safety';
import { reportPeer } from '../net/cloud';
import type { Club as ClubT, LobbyTable } from '../net/session';
import { distinctNames } from '../net/session';

export interface LiveHost {
  club: Club | null;
  who(): Who;
  rating(): number;
  modal: HTMLElement;
  startMatch(cfg: TableConfig, opts: MatchOptions): void;
  /** Called when a live game ends or the table closes. */
  onSessionEnd(): void;
  /** A live game is starting at this table (leave it when the game ends). */
  liveStarted(s: TableSession): void;
  /** Close the running live game but stay at the table (to sit down again at the next hand). */
  suspendMatch(): void;
}

const varName = (id: string) => VARIATIONS.find((v) => v.id === id) ?? VARIATIONS[0];

export function avatarEl(spec: AvatarSpec | undefined, name: string, size = 40) {
  if (!spec) return h('div', { class: 'avatar', 'aria-hidden': 'true', style: { width: `${size}px`, height: `${size}px` } }, (name[0] ?? '?').toUpperCase());
  return showFace(h('div', { class: 'avatar svg', 'aria-hidden': 'true', style: { width: `${size}px`, height: `${size}px` } }), spec, size);
}

/** The "Live tables" section of the Play screen: one bar to host, open a private table or join by code, then the tables people are hosting. */
/** `actions: false` leaves out the host / join bar, for a screen that places those itself. */
export function liveSection(host: LiveHost, cfg: () => TableConfig, rerender: () => void, opts: { actions?: boolean } = {}): HTMLElement {
  const club = host.club;
  const sec = h('section', { class: 'section live' });
  sec.append(h('div', { class: 'section-head live-head' }, h('h3', {}, tr('Live tables'))));
  if (!club) {
    sec.append(h('div', { class: 'live-note-bar' }, h('span', { html: icon('info') }), h('p', {}, tr('Live tables open when JongClub is opened on claude.ai, where other members can sit with you. Here, play with AI players.'))));
    return sec;
  }

  const online = club.online().filter((p) => !p.isMe).length;
  const tables = club.tables();
  const list = h('div', { class: 'tables live-list', role: 'list' });
  for (const t of tables) {
    const v = varName(t.variation);
    list.append(
      h(
        'div',
        { class: 'table-row', role: 'listitem' },
        h('div', { class: 'tr-flag', 'aria-hidden': 'true' }, v.flag),
        h('div', { class: 'tr-main' }, h('div', { class: 'tr-name' }, t.title, t.ranked ? h('span', { class: 'chip sm' }, tr('Ranked')) : null), h('div', { class: 'tr-meta' }, `${tr(v.name)} · ${tr(GAME_LENGTHS[t.length as GameLength]?.label ?? '')} · ${tr('hosted by {name}', { name: t.host })}`)),
        h('div', { class: 'tr-seats' }, h('span', { class: 'pips' }, ...Array.from({ length: t.seats }, (_, i) => h('i', { class: i < t.seated ? 'on' : '' }))), `${t.seated} / ${t.seats}`),
        h('div', { class: 'tr-level' }, t.started ? tr('Playing') : tr('Waiting')),
        h('div', { class: 'tr-time' }, t.timer ? tr('{n}s turns', { n: t.timer }) : ''),
        t.started || t.seated >= t.seats
          ? h('button', { class: 'btn sm ghost', onclick: () => joinTable(host, t.code, true) }, tr('Watch'))
          : h('button', { class: 'btn sm', onclick: () => joinTable(host, t.code, false) }, tr('Sit down')),
      ),
    );
  }

  const codeIn = h('input', { class: 'code-input', placeholder: tr('Enter code…'), maxlength: '5', 'aria-label': tr('Table code'), autocapitalize: 'off', spellcheck: 'false', value: draftCode }) as HTMLInputElement;
  codeIn.oninput = () => (draftCode = codeIn.value);
  const err = h('span', { class: 'muted small live-err', role: 'status' });
  const code = () => {
    const c = codeIn.value.trim();
    if (/^[a-z0-9]{5}$/i.test(c)) return c.toLowerCase();
    err.textContent = tr('Codes are five letters or numbers.');
    codeIn.focus();
    return null;
  };
  const withIcon = (name: string, label: string) => [h('span', { html: icon(name) }), label];
  const bar = h(
    'div',
    { class: 'live-bar' },
    h('div', { class: 'live-intro' }, h('span', { class: 'live-ico', html: icon('people') }), h('div', {}, h('p', { class: 'live-t' }, tr('Play with others.')), h('p', { class: 'live-d' }, tr('Play online with anyone, host a table, or join a friend with a code.')))),
    h(
      'div',
      { class: 'live-actions' },
      h('button', { class: 'btn primary', title: tr('Sit down with other players online now. AI players fill any empty seats.'), onclick: () => void playOnline(host) }, ...withIcon('globe', tr('Play online'))),
      h('button', { class: 'btn', title: tr('Live tables use the settings from Create a table below.'), onclick: () => hostTable(host, cfg(), false, false) }, ...withIcon('plus', tr('Host public table'))),
      h('button', { class: 'btn', title: tr('Live tables use the settings from Create a table below.'), onclick: () => hostTable(host, cfg(), true, false) }, ...withIcon('lock', tr('Private table'))),
      h(
        'form',
        {
          class: 'join-code',
          onsubmit: (e: Event) => {
            e.preventDefault();
            const c = code();
            if (c) joinTable(host, c, false);
          },
        },
        codeIn,
        h('button', { class: 'btn primary', type: 'submit' }, tr('Join')),
      ),
      h(
        'button',
        {
          class: 'btn ghost live-watch',
          type: 'button',
          title: tr('Join as a watcher: see the table, never anyone’s concealed tiles'),
          onclick: () => {
            const c = code();
            if (c) joinTable(host, c, true);
          },
        },
        ...withIcon('eye', tr('Watch')),
      ),
    ),
  );
  if (opts.actions !== false) sec.append(bar, err);
  if (tables.length) sec.append(list);
  else sec.append(h('div', { class: 'live-note-bar' }, h('span', { html: icon('info') }), h('p', {}, online ? trn(online, '{n} member is in the club. Host a table and they will see it here.', '{n} members are in the club. Host a table and they will see it here.') : tr('No live tables yet. Host one, or share a private table code with a friend.'))));
  const off = club.onChange(() => {
    if (!sec.isConnected) return off();
    // The list redraws whenever someone comes or goes: keep a half-typed code and its focus.
    const typing = document.activeElement === codeIn;
    rerender();
    if (typing) document.querySelector<HTMLInputElement>('.code-input')?.focus({ preventScroll: true });
  });
  return sec;
}

/** A table code being typed, kept while the live list redraws. */
let draftCode = '';

// One table at a time: a double click must not host or join twice.
let busy = false;

export async function hostTable(host: LiveHost, cfg: TableConfig, isPrivate: boolean, ranked: boolean) {
  if (!host.club || busy) return;
  busy = true;
  try {
    const who = host.who();
    // Timed matches need one shared clock, which live tables don't have yet (rounds.ts).
    const s = await host.club.host({ ...cfg, length: liveSafeLength(cfg.length), hints: ranked ? false : cfg.hints, timer: cfg.timer || 30 }, who, { title: tr('{name}’s table', { name: who.name }), isPrivate, ranked }).catch(() => null);
    if (s) waitingRoom(host, s);
  } finally {
    busy = false;
  }
}

export async function joinTable(host: LiveHost, code: string, spectate: boolean) {
  if (!host.club || busy) return;
  busy = true;
  try {
    const s = await host.club.join(code, host.who(), spectate).catch(() => null);
    if (s) waitingRoom(host, s);
  } finally {
    busy = false;
  }
}

/** A Play online table waits this long for strangers, then starts with AI players in the empty seats. */
export const QUICK_WAIT_MS = 45_000;

/** The Play online table to sit at: same rules, not started, a seat free, not hosted by someone you blocked; fullest, then oldest. */
export function pickQuickTable(club: Pick<ClubT, 'tables'>, variation: string, notCode?: string): LobbyTable | null {
  return (
    club
      .tables()
      .filter((t) => t.quick && !t.started && t.seated < t.seats && t.variation === variation && t.code !== notCode && !isBlocked(t.hostDev))
      .sort((a, b) => b.seated - a.seated || (a.since ?? 0) - (b.since ?? 0) || (a.code < b.code ? -1 : 1))[0] ?? null
  );
}

/** The table Play online opens when nobody is waiting: India Rules, an East round, 20-second turns. */
export function quickConfig(variation = 'india'): TableConfig {
  return { ...tableFor(variation), length: 'eastRound', timer: 20, hints: true, difficulty: 'casual' };
}

/**
 * Play online: sit with strangers. Joins the fullest Play online table of these rules that has a
 * seat free, else opens one that others are matched into; it starts by itself after QUICK_WAIT_MS
 * (or as soon as every seat is taken), with AI players in any empty seat.
 */
export async function playOnline(host: LiveHost, variation = 'india', notCode?: string) {
  const club = host.club;
  if (!club || busy) return;
  const open = pickQuickTable(club, variation, notCode);
  if (open) return joinTable(host, open.code, false);
  busy = true;
  try {
    const who = host.who();
    const s = await club.host(quickConfig(variation), who, { title: tr('Play online · {rules}', { rules: tr(varName(variation).name) }), isPrivate: false, ranked: false, quick: true }).catch(() => null);
    if (s) waitingRoom(host, s);
  } finally {
    busy = false;
  }
}

/** m:ss */
const clock = (ms: number) => {
  const sec = Math.max(0, Math.ceil(ms / 1000));
  return `${Math.floor(sec / 60)}:${String(sec % 60).padStart(2, '0')}`;
};

/** Report or block another player: a small sheet in place of the waiting room card. */
function reportSheet(card: HTMLElement, s: TableSession, p: { peer: string; who: Who; dev?: string }, back: () => void, blocked: () => void) {
  clear(card);
  let reason: ReportReason = 'name';
  const label: Record<ReportReason, string> = { name: tr('Offensive name or picture'), leaving: tr('Leaves or stalls games'), cheating: tr('Cheating'), other: tr('Something else') };
  const opts = h(
    'div',
    { class: 'rpt-reasons', role: 'radiogroup', 'aria-label': tr('Why are you reporting them?') },
    ...REPORT_REASONS.map((r) =>
      h(
        'label',
        { class: 'rpt-reason' },
        h('input', { type: 'radio', name: 'rpt-reason', value: r, checked: r === reason, onchange: () => (reason = r) }),
        h('span', {}, label[r]),
      ),
    ),
  );
  const alsoBlock = h('input', { type: 'checkbox', checked: true }) as HTMLInputElement;
  const status = h('p', { class: 'muted small', role: 'status' });
  const send = h(
    'button',
    {
      class: 'btn primary',
      onclick: async () => {
        send.setAttribute('disabled', '');
        const sent = await reportPeer(s.roomName, p.peer, reason);
        if (alsoBlock.checked && p.dev) block(p.dev, p.who.name);
        if (alsoBlock.checked && s.isHost) s.remove(p.peer);
        flashNote(sent ? tr('Thank you. Your report was sent to the club.') : alsoBlock.checked ? tr('Blocked. You won’t be seated with {name} again.', { name: p.who.name }) : tr('Your report couldn’t be sent here.'));
        // A guest who blocks someone at this table moves on (the host simply removed them).
        if (alsoBlock.checked && !s.isHost) blocked();
        else back();
      },
    },
    h('span', { html: icon('flag') }),
    tr('Send report'),
  );
  card.append(
    h('p', { class: 'eyebrow' }, tr('Report a player')),
    h('h3', {}, p.who.name),
    opts,
    h('label', { class: 'rpt-block' }, alsoBlock, h('span', {}, tr('Also block them: hide their tables and never seat you together'))),
    status,
    h('div', { class: 'btn-row' }, h('button', { class: 'btn ghost', onclick: back }, tr('Cancel')), send),
  );
}

/** The waiting room: seats, spectators, the code to share, and Start for the host. */
/** Which links reach this table (✓ connected, ✕ not), so a failed join says why. */
function linkLine(s: TableSession) {
  const ln = s.links();
  const mark = (v: string) => (v === 'on' ? '✓' : v === 'off' ? '✕' : '–');
  const text = `${tr('Instant link')} ${mark(ln.room)} · ${tr('Saved link')} ${mark(ln.store)}${ln.error ? ` · ${ln.error}` : ''}`;
  return h('p', { class: 'muted small wr-links' }, text);
}

export function waitingRoom(host: LiveHost, s: TableSession) {
  const o = host.modal;
  clear(o).hidden = false;
  const card = h('div', { class: 'card waiting-room' });
  o.append(card);
  let started = false;
  let closed = false;
  let since = Date.now();
  let starting = false;
  /** The report sheet is open: the timer must not redraw over it. */
  let sheet = false;
  /** This tab saw the table before its game began (else it arrived at a game under way). */
  let sawOpen = false;

  const close = async () => {
    if (closed) return;
    closed = true;
    off();
    window.clearInterval(tick);
    o.hidden = true;
    await s.leave();
    host.onSessionEnd();
  };

  /** Leave this table after blocking someone at it: Play online finds another, else back to the lobby. */
  const moveOn = () => {
    const quick = !!s.table()?.quick;
    const variation = s.table()?.cfg.variation;
    closed = true;
    off();
    window.clearInterval(tick);
    o.hidden = true;
    void s.leave().then(() => {
      host.onSessionEnd();
      if (quick) void playOnline(host, variation, s.code);
    });
  };

  const render = () => {
    if (started || closed) return;
    const t = s.table();
    const start = t?.start;
    if (start) {
      started = true;
      off();
      window.clearInterval(tick);
      o.hidden = true;
      beginLive(host, s, undefined, !sawOpen);
      return;
    }
    if (t) sawOpen = true;
    if (sheet) return;
    // The host took this player off the table, or blocked them: find another.
    if (t && s.closedToMe()) {
      const quick = !!t.quick;
      closed = true;
      off();
      window.clearInterval(tick);
      void s.leave().then(() => {
        host.onSessionEnd();
        if (quick) void playOnline(host, t.cfg.variation, s.code);
        else flashNote(tr('That table isn’t open to you. Try another one.'), true);
      });
      o.hidden = true;
      return;
    }
    // Play online: start by itself, and fold into an older waiting table instead of waiting alone.
    if (t?.quick && s.isHost && !starting) {
      const seated = s.seatedCount();
      const left = (t.since ?? since) + QUICK_WAIT_MS - Date.now();
      const older = seated === 1 && host.club ? pickQuickTable(host.club, t.cfg.variation, s.code) : null;
      if (older && ((older.since ?? 0) < (t.since ?? 0) || older.seated > 1)) {
        closed = true;
        off();
        window.clearInterval(tick);
        o.hidden = true;
        void s.leave().then(() => joinTable(host, older.code, false));
        return;
      }
      if (left <= 0 || seated >= t.seats.length) {
        starting = true;
        void s.start(seatNames(t.cfg.personalities as Personality[]), randomSeed());
      }
    }
    // Redrawn every couple of seconds: keep the sheet's scroll and a start already pressed.
    const keep = o.scrollTop;
    clear(card);
    if (!t) {
      // The saved link can take a few seconds longer than the instant one.
      const waited = Date.now() - since > 15000;
      const ln = s.links();
      const cut = waited && ln.room !== 'on' && ln.store !== 'on';
      card.append(
        h('p', { class: 'eyebrow' }, tr('Table {code}', { code: s.code.toUpperCase() })),
        h('h3', {}, waited ? tr('No table with that code') : tr('Finding the table…')),
        h(
          'p',
          { class: 'muted' },
          cut
            ? tr('This device can’t reach live tables right now. Reload the page and try again.')
            : waited
              ? tr('The host may have closed it, or opened an older copy of the game. Check the code, ask them to reload, and try again.')
              : tr('Connecting to the host.'),
        ),
        linkLine(s),
        h('div', { class: 'btn-row' }, h('button', { class: 'btn', onclick: close }, tr('Back'))),
      );
      o.scrollTop = keep;
      return;
    }
    const v = varName(t.cfg.variation);
    const seating = s.seating();
    // The names the game will show: two players with one name (two Guests) become "Guest" and "Guest 2" (session.ts start).
    const shown = distinctNames(seating.map((p) => p?.who.name));
    const seats = h('ol', { class: 'wr-seats' });
    seating.forEach((p, i) => {
      // Someone else at the table: report or block them; the host can also take them off before the start.
      const tools =
        p && !p.isMe && !s.spectating
          ? h(
              'span',
              { class: 'wr-tools' },
              s.isHost
                ? h('button', { class: 'icon-btn wr-tool', title: tr('Remove from this table'), 'aria-label': tr('Remove {name} from this table', { name: shown[i] }), onclick: () => s.remove(p.peer), html: icon('ban') })
                : null,
              h('button', { class: 'icon-btn wr-tool', title: tr('Report or block'), 'aria-label': tr('Report or block {name}', { name: shown[i] }), onclick: () => ((sheet = true), reportSheet(card, s, p, () => ((sheet = false), render()), moveOn)), html: icon('flag') }),
            )
          : null;
      seats.append(
        h(
          'li',
          { class: p ? 'taken' : 'open' },
          p ? avatarEl(p.who.avatar, p.who.name, 36) : h('div', { class: 'avatar ghost', 'aria-hidden': 'true' }, '·'),
          h('span', { class: 'wr-name' }, p ? `${p.isMe ? tr('{name} (you)', { name: shown[i] }) : shown[i]}${i === 0 ? ` · ${tr('host')}` : ''}` : tr('Open seat')),
          tools ?? h('span', { class: 'muted small' }, p ? '' : tr('An AI player sits here if nobody joins')),
        ),
      );
    });
    const quickLeft = t.quick ? (t.since ?? since) + QUICK_WAIT_MS - Date.now() : 0;
    const specs = s.spectators();
    card.append(
      h('p', { class: 'eyebrow' }, `${v.flag} ${tr(v.name)} · ${tr(GAME_LENGTHS[t.cfg.length]?.label ?? '')}${t.ranked ? ` · ${tr('Ranked')}` : ''}`),
      h('h3', {}, t.title),
      t.quick
        ? h('p', { class: 'wr-quick', role: 'status' }, h('span', { html: icon('timer') }), seating.filter(Boolean).length >= t.seats.length ? tr('Every seat is taken. Starting…') : tr('Finding players · the game starts in {time}. AI players fill any empty seats.', { time: clock(quickLeft) }))
        : '',
      h('div', { class: 'wr-code' }, h('span', { class: 'muted small' }, tr('Table code')), h('strong', {}, s.code.toUpperCase()), h('button', { class: 'btn sm copy-btn', onclick: (e: Event) => void copyWithNote(e.currentTarget as HTMLButtonElement, s.code.toUpperCase()) }, tr('Copy'))),
      s.spectating ? '' : h('div', { class: 'wr-invite' }, h('button', { class: 'btn sm', onclick: (e: Event) => void inviteFriend(e.currentTarget as HTMLButtonElement, s.code, t.title) }, tr('Invite a friend')), h('span', { class: 'muted small' }, tr('Sends a link that opens this table.'))),
      seats,
      specs.length ? h('p', { class: 'muted small' }, tr('{n} watching: {names}', { n: specs.length, names: specs.map((x) => x.name).join(listSep()) })) : '',
      s.spectating ? h('p', { class: 'muted small' }, tr('You are watching this table. You will see the game from the host’s seat.')) : '',
      !s.hostPresent() ? h('p', { class: 'muted small' }, tr('The host has left this table.')) : '',
      linkLine(s),
      h(
        'div',
        { class: 'btn-row' },
        h('button', { class: 'btn ghost', onclick: close }, tr('Leave')),
        s.isHost
          ? h(
              'button',
              {
                class: 'btn primary',
                disabled: starting,
                onclick: (e: Event) => {
                  (e.currentTarget as HTMLButtonElement).disabled = true;
                  starting = true;
                  const names = seatNames(t.cfg.personalities as Personality[]);
                  void s.start(names, randomSeed());
                },
              },
              seating.filter(Boolean).length > 1 ? tr('Start the game') : tr('Start with AI players'),
            )
          : h('span', { class: 'muted small' }, s.spectating ? '' : tr('Waiting for {name} to start', { name: s.hostName() })),
      ),
    );
    o.scrollTop = keep;
  };
  const off = s.onChange(render);
  const tick = window.setInterval(() => (started || closed ? window.clearInterval(tick) : render()), 1000);
  since = Date.now();
  render();
}

/** Start the match for everyone at the table: your seat is local, other people are remote. */
function beginLive(host: LiveHost, s: TableSession, back?: { seat: number; hand: number }, late = false) {
  // Arriving at a game under way: back at your own seat (after a reload, from a new tab or another device), or watching.
  let note = '';
  if (!back && late) {
    const seat = s.returnSeat();
    if (seat >= 0) return rejoinSeat(host, s, seat);
    if (s.hostIsMe()) note = tr('You are already at this table in another tab, which hosts the game. This tab watches.');
  }
  const t = s.table()!;
  const start = t.start!;
  const me = s.myPeer;
  const link = s.link();
  if (!link) return host.onSessionEnd();
  const seats: SeatSpec[] = start.seats.map((x, i) =>
    x.kind === 'ai'
      ? { kind: 'ai', name: x.name, personality: (x.personality as Personality) ?? 'zen' }
      : back
        ? // Back in your own seat: the others as they sit at that hand (a player who left plays as an AI).
          { kind: i === back.seat ? 'local' : link.aiAt(i, back.hand, 0) ? 'ai' : 'remote', name: x.name, avatar: cleanAvatar(x.avatar) }
        : { kind: x.peer === me ? 'local' : 'remote', name: x.name, avatar: cleanAvatar(x.avatar) },
  );
  link.onHostLost = () => {
    host.onSessionEnd();
    hostLeftNotice(host);
  };
  // The host left mid-game and this page now runs the table.
  link.onPromoted = () => flashNote(tr('The host left. You host this table now, so keep this page open.'));
  const mine = seats.findIndex((x) => x.kind === 'local');
  // Hosting moved to another player while this page was cut off: sit down again as a player.
  link.onDeposed = () => {
    host.suspendMatch();
    s.stepDown();
    if (mine >= 0) rejoinSeat(host, s, mine);
    else beginLive(host, s, { seat: -1, hand: s.hostSnapshot()?.h ?? 0 });
  };
  // Cut off (or away) long enough that the host gave your seat to an AI: your table has gone its own way,
  // so step out and take the seat again at the next hand, in step with everyone. Taken from another tab
  // or device of yours: this tab watches.
  if (back) link.seatSince = back.hand;
  if (mine >= 0)
    link.onSeatLost = (why) => {
      host.suspendMatch();
      if (why === 'moved') watchInstead(host, s);
      // Cut off and back within the reconnect window: the player never chose to leave, so the seat
      // comes back at the next hand without asking. Away from a connected page: they say when.
      else rejoinSeat(host, s, mine, Date.now() - lastCutOff > RECONNECT_GIVE_UP_MS);
    };
  const seated = mine >= 0;
  const opts: MatchOptions = { seed: start.seed, seats, link, mode: t.ranked ? 'ranked' : 'multiplayer', ranked: t.ranked && seated };
  const snap = s.hostSnapshot();
  if (back && snap) opts.resume = { hand: snap.h, round: snap.round as never, scores: snap.scores, pot: snap.pot, goulash: !!snap.goulash, extra: !!snap.extra };
  else if (!seated) {
    // Spectators: watch from the host's seat, joining at the current hand.
    opts.viewSeat = 0;
    if (snap && snap.h > 0) opts.resume = { hand: snap.h, round: snap.round as never, scores: snap.scores, pot: snap.pot, goulash: !!snap.goulash, extra: !!snap.extra };
  }
  host.liveStarted(s);
  host.startMatch(t.cfg, opts);
  watcherBadge(s);
  connectionWatch(host, s);
  if (note) movedNotice(host, note);
}

/** This tab's seat went to the same player's newer tab or device: watch the game here instead. */
function watchInstead(host: LiveHost, s: TableSession) {
  s.watchHere();
  const snap = s.hostSnapshot();
  beginLive(host, s, { seat: -1, hand: snap?.h ?? 0 });
  movedNotice(host, tr('You opened this table in another tab or on another device, so your seat is played there now. This tab watches.'));
}

/** Why this tab watches instead of playing. */
function movedNotice(host: LiveHost, text: string) {
  const o = host.modal;
  clear(o).hidden = false;
  const ok = h('button', { class: 'btn primary', onclick: () => (o.hidden = true) }, tr('Watch here'));
  o.append(
    h(
      'div',
      { class: 'card waiting-room', role: 'alertdialog', 'aria-labelledby': 'moved-title' },
      h('h3', { id: 'moved-title' }, tr('Playing in another tab')),
      h('p', { class: 'muted' }, text),
      h('div', { class: 'btn-row' }, h('button', { class: 'btn ghost', onclick: () => ((o.hidden = true), host.onSessionEnd()) }, tr('Leave')), ok),
    ),
  );
  ok.focus({ preventScroll: true });
}

/**
 * Back at a table whose game went on without you (the page reloaded, or you opened the table again
 * in a new tab or on another device): an AI keeps your seat warm, and the host gives it back at the
 * next hand. `ask`: the seat went to an AI while this page was open (cut off, or away too long), so
 * the player says when they want it back.
 */
function rejoinSeat(host: LiveHost, s: TableSession, seat: number, ask = false) {
  const o = host.modal;
  clear(o).hidden = false;
  let done = false;
  let hostGoneSince = 0;
  let asked = !ask;
  const stop = () => {
    done = true;
    off();
    window.clearInterval(tick);
  };
  const leave = () => {
    if (done) return;
    stop();
    o.hidden = true;
    void s.leave();
    host.onSessionEnd();
  };
  const text = h('p', { class: 'muted' }, ask ? tr('An AI player took over your seat while you were away or cut off. Take it back when the next hand starts?') : tr('An AI player kept your seat while you were away. You take it again when the next hand starts.'));
  const takeBack = h('button', { class: 'btn primary', onclick: () => claim() }, tr('Take my seat back'));
  const claim = () => {
    asked = true;
    takeBack.remove();
    text.textContent = tr('An AI player kept your seat while you were away. You take it again when the next hand starts.');
    s.markRejoining(seat);
    check();
  };
  o.append(
    h(
      'div',
      { class: 'card waiting-room', role: 'dialog', 'aria-labelledby': 'rejoin-title' },
      h('p', { class: 'eyebrow' }, tr('Table {code}', { code: s.code.toUpperCase() })),
      h('h3', { id: 'rejoin-title' }, tr('Welcome back')),
      text,
      h('div', { class: 'btn-row' }, h('button', { class: 'btn ghost', onclick: leave }, tr('Leave')), ask ? takeBack : ''),
    ),
  );
  if (!ask) s.markRejoining(seat);
  const check = () => {
    if (done) return;
    const snap = s.hostSnapshot();
    if (!s.hostPresent() || s.hostOver()) {
      hostGoneSince ||= Date.now();
      // Hosting may be moving to another player (lockstep.ts promote): give it time.
      if (Date.now() - hostGoneSince > (s.hostPresent() ? 5000 : 25000)) {
        // A host still at the table whose game is over finished it; one who is gone left it.
        const finished = s.hostPresent();
        stop();
        void s.leave();
        host.onSessionEnd();
        hostLeftNotice(host, finished);
      }
      return;
    }
    hostGoneSince = 0;
    if (!asked) return;
    // Taken by a newer tab or device of the same player: watch here.
    if (s.seatMovedOn(seat)) {
      stop();
      o.hidden = true;
      watchInstead(host, s);
      return;
    }
    const hand = s.rejoinHand(seat);
    if (hand === null || !snap || snap.h < hand) return;
    stop();
    o.hidden = true;
    // The host moved past that hand without you (you dropped again): watch instead.
    beginLive(host, s, snap.h === hand ? { seat, hand } : { seat: -1, hand: snap.h });
  };
  const off = s.onChange(check);
  const tick = window.setInterval(check, 1000);
  check();
}

/** How long a live game waits for this device to reconnect before it gives up. */
export const RECONNECT_GIVE_UP_MS = 120_000;
/** A drop shorter than this shows nothing (a blip while the socket re-opens). */
const DROP_GRACE_MS = 2500;

let stopWatch: (() => void) | null = null;
/** When this device last lost a live table's connection (0: not this session). */
let lastCutOff = 0;

/**
 * While a live game runs: when this device loses the table, a banner says so and counts down while
 * the link reconnects by itself. Back in time, play goes on (if an AI took the seat meanwhile, the
 * Welcome back card offers it back at the next hand). After RECONNECT_GIVE_UP_MS the game here
 * stops, an AI keeps the seat, and the player can try the table again or go back.
 */
function connectionWatch(host: LiveHost, s: TableSession) {
  stopWatch?.();
  const hud = document.getElementById('hud');
  if (!hud) return;
  const banner = h('div', { class: 'conn-banner', role: 'status', 'aria-live': 'polite', hidden: true });
  hud.append(banner);
  let downSince = 0;
  let wasDown = false;
  const stop = () => {
    window.clearInterval(tick);
    banner.remove();
    if (stopWatch === stop) stopWatch = null;
  };
  const check = () => {
    if (!banner.isConnected) return stop();
    if (s.room.connected()) {
      downSince = 0;
      banner.hidden = true;
      if (wasDown) flashNote(tr('Reconnected. You’re back at the table.'));
      wasDown = false;
      return;
    }
    const now = Date.now();
    downSince ||= now;
    const down = now - downSince;
    if (down < DROP_GRACE_MS) return;
    wasDown = true;
    lastCutOff = now;
    if (down >= RECONNECT_GIVE_UP_MS) {
      stop();
      const code = s.code;
      host.onSessionEnd();
      connectionLostNotice(host, code);
      return;
    }
    banner.hidden = false;
    banner.replaceChildren(h('span', { class: 'conn-dot', 'aria-hidden': 'true' }), tr('Connection lost. Reconnecting… {time}', { time: clock(RECONNECT_GIVE_UP_MS - down) }));
  };
  const tick = window.setInterval(check, 1000);
  stopWatch = stop;
}

/** The connection never came back: an AI played on; offer the table again. */
function connectionLostNotice(host: LiveHost, code: string) {
  const o = host.modal;
  clear(o).hidden = false;
  const again = h('button', { class: 'btn primary', onclick: () => ((o.hidden = true), void joinTable(host, code, false)) }, tr('Try again'));
  o.append(
    h(
      'div',
      { class: 'card waiting-room', role: 'alertdialog', 'aria-labelledby': 'conn-lost-title' },
      h('h3', { id: 'conn-lost-title' }, tr('Couldn’t reconnect')),
      h('p', { class: 'muted' }, tr('This device was cut off from the table for two minutes, so an AI player has taken over your seat. If the table is still playing, Try again sits you back down at the next hand.')),
      h('div', { class: 'btn-row' }, h('button', { class: 'btn ghost', onclick: () => (o.hidden = true) }, tr('Back to the lobby')), again),
    ),
  );
  again.focus({ preventScroll: true });
}

/** How many people are watching, shown on the table while a live game runs. */
function watcherBadge(s: TableSession) {
  const hud = document.getElementById('hud');
  if (!hud) return;
  const badge = h('div', { class: 'watchers-badge', 'aria-live': 'polite' });
  hud.append(badge);
  const draw = () => {
    if (!badge.isConnected) return off();
    const n = s.spectators().length;
    badge.hidden = n === 0;
    badge.textContent = tr('{n} watching', { n });
  };
  const off = s.onChange(draw);
  draw();
}

/** On claude.ai the game runs inside a frame whose own address opens nothing for a friend, so invites point at the club page. */
const CLUB_PAGE = 'https://claude.ai/artifact/VN7r7NMHe5kzcG5jzaDr3g';
const framed = () => {
  try {
    return window.top !== window.self;
  } catch {
    return true;
  }
};

/** The link that opens a live table: ?table=CODE on this page. */
export function tableLink(code: string): string {
  const u = new URL(framed() ? CLUB_PAGE : location.href);
  u.hash = '';
  u.search = '';
  u.searchParams.set('table', code);
  return u.toString();
}

/** A table code from the page's link (?table=CODE), taken off the address so a reload doesn't join again. */
export function tableFromLink(): string | null {
  try {
    const u = new URL(location.href);
    const code = u.searchParams.get('table')?.trim().toLowerCase() ?? '';
    if (!code) return null;
    u.searchParams.delete('table');
    history.replaceState(null, '', u.toString());
    return /^[a-z0-9]{5}$/.test(code) ? code : null;
  } catch {
    return null;
  }
}

/** One tap: the phone's share sheet where there is one, else copy the link. */
async function inviteFriend(btn: HTMLButtonElement, code: string, title: string) {
  const url = tableLink(code);
  const text = tr('Join me at {title} in JongClub. Table {code}.', { title, code: code.toUpperCase() });
  const nav = navigator as Navigator & { share?: (d: { title?: string; text?: string; url?: string }) => Promise<void> };
  if (nav.share) {
    try {
      await nav.share({ title: tr('JongClub · The Table Awaits.'), text, url });
      return;
    } catch (e) {
      if ((e as Error).name === 'AbortError') return;
    }
  }
  const ok = await copyWithNote(btn, url, tr('Invite a friend'));
  if (ok) flashNote(tr('Invite link copied. Send it to a friend.'));
}

/** Tell guests why their game stopped. */
function hostLeftNotice(host: LiveHost, finished = false) {
  const o = host.modal;
  clear(o).hidden = false;
  const ok = h('button', { class: 'btn primary', onclick: () => (o.hidden = true) }, tr('Back to the lobby'));
  o.append(
    h(
      'div',
      { class: 'card waiting-room', role: 'alertdialog', 'aria-labelledby': 'host-left-title' },
      h('h3', { id: 'host-left-title' }, tr('The game has ended')),
      h('p', { class: 'muted' }, finished ? tr('The game finished while you were away.') : tr('The host left the table, so this game can’t continue. Nothing was recorded for this game.')),
      h('div', { class: 'btn-row' }, ok),
    ),
  );
  ok.focus({ preventScroll: true });
}
