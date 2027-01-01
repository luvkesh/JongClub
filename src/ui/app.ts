// App shell: navigation, the match lifecycle and replays. The screens live in
// their own modules (screens/ for home, play, learn, results and settings).

import { isOrdinaryAiTable, lastTable, rememberTable } from './lastTable';
import { refreshLocation } from '../club/location';
import { sound } from '../audio/sound';
import { narrator } from '../audio/voice';
import { callers } from '../audio/callers';
import { getProfile } from '../engine/rules';
import { forfeitRanked, loadProfile, saveProfile, watchProfile, type Profile } from '../progression/profile';
import { TableRenderer } from '../render/table3d';
import { LESSONS } from './academy';
import { TutorialCoach } from './coach';
import { atelierScreen, collectionScreen } from './screens/collection';
import { clearRankedOpen, noteRankedOpen, resetFourWinds, dailyOnHand, dailyScreen, rankedFieldFromTag, settleRankedLeft, tournamentOnFinish, tournamentsScreen } from './compete';
import type { AppCtx, Screen } from './ctx';
import { passportScreen } from './social';
import { profileScreen } from './screens/profile';
import { clubScreen } from './screens/club';
import { seasonsScreen } from './seasons';
import { ambience } from '../audio/ambience';
import { DEFAULT_AVATAR, HAIR_COLORS, SKIN_TONES, VARIATION_TABLE, tileSetStyle, type AvatarSpec } from '../cosmetics/catalog';
import { withBotAccessories } from '../cosmetics/avatar';
import { castLook } from '../cosmetics/cast';
import { clear, h, wireGroupArrows } from './dom';
import { MatchController, type MatchOptions, type TableConfig } from './match';
import { renameMe, type ReplayRecord } from '../net/replay';
import { Club, tableBeforeReload, type TableSession, type Who } from '../net/session';
import { joinTable, tableFromLink, type LiveHost } from './live';
import { takeClubInvite } from '../club/privateClubs';
import { ReplayViewer } from './replay';
import { versionsScreen } from './versions';
import { dropStaleViewControls } from './viewControls';
import { CoachMode, withCoachMode } from './coachMode';
import { brandSvg, brandWordmark } from '../brand';
import { phoneNav, tabOf, type PhoneNav } from './tabbar';
import { ACCOUNT_EVENT } from '../auth/prompt';
import { syncProfileDown } from '../progression/cloudSync';
import { lang, savedLang, setLang, tr } from '../i18n';
import { DEFAULT_TABLE, tableFor, type Lesson } from './screens/tables';
import { homeScreen } from './screens/home';
import { playScreen } from './screens/play';
import { autostartLesson, lastLesson, learnScreen } from './screens/learn';
import { lookAround } from './lookAround';
import { refreshResultsName, showResults } from './screens/results';
import { labsHost, loadSettings, persistSettings, showSettings, type StoredSettings } from './screens/settings';
import { devPanel, labsButton } from '../dev/panel';
import { icon } from './icons';
import { applyVolumes, musicButton } from './musicToggle';
import { fullscreenButton } from './fullscreen';
import { currentMini, minigamesScreen, playById } from './screens/minigames';
import { miniGame } from '../minigames/registry';
import { asksForMini, miniFromLink, miniHash } from '../minigames/deepLink';
import { storeScreen } from './screens/store';
import { levelToast, roadScreen } from './progress/road';
import { onLevelUp } from '../progression/clubRoad';
import { pointsPill } from './economySheets';
import type { MiniApp } from '../minigames/play';
import { scrollMotion } from '../render/tileAccess';


/** The top strip. The six main tabs match the phone tab bar (tabbar.ts); the `extra` four show only
 *  on wide desktop windows, and live as sub-tabs under their main tab everywhere else. */
const NAV: { id: Screen; label: string; extra?: boolean }[] = [
  { id: 'home', label: tr('Home') },
  { id: 'play', label: tr('Play') },
  { id: 'minigames', label: tr('Mini-games') },
  { id: 'versions', label: tr('Variations'), extra: true },
  { id: 'learn', label: tr('Learn') },
  { id: 'daily', label: tr('Daily'), extra: true },
  { id: 'passport', label: tr('World Tour'), extra: true },
  { id: 'club', label: tr('Club') },
  { id: 'collection', label: tr('Collection'), extra: true },
  { id: 'profile', label: tr('Profile') },
];

/** Screens reached from inside another tab. */
const NAV_PARENT: Partial<Record<Screen, Screen>> = { tournaments: 'play', atelier: 'collection', seasons: 'club', store: 'profile', road: 'profile' };

export class App {
  profile: Profile = loadProfile();
  settings: StoredSettings = loadSettings();
  readonly table: TableRenderer;
  private shell: HTMLElement;
  main: HTMLElement;
  readonly hud: HTMLElement;
  modal: HTMLElement;
  screen: Screen = 'home';
  match: MatchController | null = null;
  lastConfig: TableConfig = lastTable();
  /** The Play screen's set-up: your last AI table, then your edits to it. A daily, lesson, tournament or other
   *  special game leaves it alone, so Return to Lobby does not open the set-up on that game's table. */
  setupConfig: TableConfig = structuredClone(this.lastConfig);
  lastOpts: MatchOptions = {};
  curTag: string | undefined;
  private navEl: HTMLElement;
  /** Six tabs at the foot on phones and tablets (tabbar.ts). */
  private phone: PhoneNav;
  club: Club | null = null;
  live: TableSession | null = null;
  replay: ReplayViewer | null = null;

  constructor(root: HTMLElement) {
    const stage = h('div', { id: 'stage' });
    this.hud = h('div', { id: 'hud', hidden: true });
    this.main = h('main', { id: 'screen' });
    this.navEl = h('nav', { class: 'nav', 'aria-label': tr('Main') });
    this.phone = phoneNav((s) => this.go(s), () => this.openSettings(), () => sound.play('button'));
    this.navEl.addEventListener('scroll', this.navEdges, { passive: true });
    window.addEventListener('resize', this.navEdges);
    this.shell = h(
      'div',
      { id: 'shell' },
      h(
        'header',
        { class: 'topbar' },
        h('button', { class: 'wordmark-sm', onclick: () => this.go('home'), 'aria-label': tr('JongClub home') }, h('span', { class: 'brand-mark', 'aria-hidden': 'true', html: brandSvg('mark') }), brandWordmark()),
        this.navEl,
        h('div', { class: 'topbar-tools' }, pointsPill(() => this.profile, () => this.go('store')), labsButton(() => this.openLabs()), musicButton(this.settings, () => persistSettings(this)), fullscreenButton(), h('button', { class: 'icon-btn', 'aria-label': tr('Settings'), onclick: () => this.openSettings(), html: icon('settings') })),
      ),
      this.phone.sub,
      this.main,
      this.phone.bar,
    );
    this.modal = h('div', { id: 'modal', hidden: true, role: 'dialog', 'aria-modal': 'true' });
    root.append(stage, this.shell, this.hud, this.modal);
    this.wireModal();
    wireGroupArrows();

    try {
      this.table = new TableRenderer(stage, this.settings.labels);
    } catch (e) {
      // No WebGL (switched off, or a blocked graphics driver): say so instead of a blank page.
      root.append(h('div', { class: 'card no-webgl', role: 'alert', style: { margin: '20vh auto', position: 'relative', zIndex: '99' } }, h('h3', {}, tr('The 3D table needs WebGL')), h('p', { class: 'muted' }, tr('Your browser has 3D graphics switched off or blocked. Turn on WebGL or hardware acceleration in its settings, or try another browser, then reload.'))));
      throw e;
    }
    this.table.speed = this.settings.speed;
    // The room behind Home and behind the results turns by hand.
    lookAround(this.main, this.table, () => this.screen === 'home' && !this.match);
    lookAround(this.modal, this.table, () => !!this.modal.querySelector(':scope > .over-room'));
    this.table.labels = this.settings.labels;
    this.table.discardSetting = this.settings.discardLayout ?? 'auto';
    this.table.onAmbient = (w) => this.screen === 'home' && !this.match && sound.play(w === 'shuffle' ? 'shuffle' : 'slide');
    applyVolumes(this.settings);

    // Audio needs a gesture; the first tap anywhere unlocks it. iOS Safari only lets audio start
    // on touchend or click (a touch's pointerdown is not a user activation there), so listen for
    // those too and stop once the context is running.
    const UNLOCK = ['pointerdown', 'touchend', 'click', 'keydown'] as const;
    const unlock = () => {
      sound.unlock();
      if (sound.context?.state === 'running') for (const t of UNLOCK) window.removeEventListener(t, unlock, true);
    };
    for (const t of UNLOCK) window.addEventListener(t, unlock, true);

    const hash = location.hash.slice(1) as Screen;
    // A table from an invite link (?table=CODE) or the older #join=CODE; else the table this tab sat at before a reload.
    const linkCode = /^join=([a-z2-9]{5})$/i.exec(location.hash.slice(1))?.[1]?.toLowerCase() ?? tableFromLink();
    const before = tableBeforeReload();
    const joinCode = linkCode ?? before?.code ?? null;
    const joinWatch = !linkCode && !!before?.spectate;
    const SCREENS: Screen[] = ['home', 'play', 'versions', 'learn', 'passport', 'club', 'collection', 'profile', 'daily', 'tournaments', 'atelier', 'minigames', 'seasons', 'store', 'road'];
    // A club invite link (?club=CODE) opens the Club screen, which opens the clubs page.
    // A link to one mini-game (?mini=<id> or #minigames/<id>, from the website) opens its set-up sheet.
    const miniAsked = !joinCode && asksForMini(location.href);
    const miniLink = joinCode ? null : miniFromLink((id) => !!miniGame(id));
    this.go(joinCode ? 'play' : miniLink || miniAsked ? 'minigames' : takeClubInvite() ? 'club' : SCREENS.includes(hash) ? hash : 'home');
    if (miniLink) {
      playById(this.miniApp(), miniLink);
      // Keep the game in the address, so a refresh opens it again.
      try {
        history.replaceState(null, '', miniHash(miniLink));
      } catch {
        /* sandboxed */
      }
    }
    window.addEventListener('hashchange', () => {
      // A game's link (#minigames/<id>) followed inside the open app: its set-up sheet, as on a fresh load.
      if (/^#minigames\/[a-z0-9-]+$/i.test(location.hash) && !this.match && !this.replay && !currentMini() && this.modal.hidden) {
        const id = miniFromLink((g) => !!miniGame(g));
        if (id) {
          const put = (hash: string) => {
            try {
              history.replaceState(null, '', hash);
            } catch {
              /* sandboxed */
            }
          };
          // The link's own history entry becomes the hub's (no extra entry for Back to land on).
          put('#minigames');
          if (this.screen !== 'minigames') this.go('minigames');
          put(miniHash(id));
          playById(this.miniApp(), id);
          return;
        }
      }
      const h = location.hash.slice(1) as Screen;
      if (!SCREENS.includes(h) || h === this.screen || this.match || this.replay) return;
      // Back or forward with a dialog open: close it (as Escape would) rather than leave it over the new screen.
      if (!this.modal.hidden) {
        if (this.modal.querySelector('.results, .waiting-room')) return;
        this.modal.hidden = true;
      }
      this.go(h);
    });
    this.applyLoadout();
    // City and country for the leaderboards: the time zone, the country the game's own host sees (or GPS once allowed), quietly, once per launch.
    void refreshLocation(this.profile).then((changed) => {
      if (!changed) return;
      saveProfile(this.profile);
      if ((this.screen === 'profile' || this.screen === 'club') && !this.match && this.modal.hidden) this.go(this.screen);
    });

    // A ranked game left by reloading or closing the page counts as leaving it.
    settleRankedLeft(this.profile);

    // Another tab saved the profile: take its copy, or this tab's next save would undo it.
    // (The screen is not redrawn under the player: the new numbers show on the next screen.)
    watchProfile(this.profile, () => this.applyLoadout());
    // A level gained away from the results card (a lesson, the Daily Hand, a mini-game) gets a toast.
    onLevelUp((_, c) => levelToast(this.ctx(), c.after));

    // Signing in from a "Save your progress?" offer: load that account's profile in place.
    window.addEventListener(ACCOUNT_EVENT, async () => {
      const before = this.profile.name;
      await syncProfileDown();
      const next = loadProfile();
      for (const k of Object.keys(this.profile)) delete (this.profile as unknown as Record<string, unknown>)[k];
      Object.assign(this.profile, next);
      this.applyLoadout();
      // The game just played (and any saved before it) now carries the account's name, not "Guest".
      if (before !== this.profile.name) {
        renameMe(before, this.profile.name);
        refreshResultsName();
      }
      if (!this.match && !this.replay && this.modal.hidden) this.go(this.screen);
    });

    // Live play lights up when the page runs where the club room exists.
    void Club.connect(this.who()).then((c) => {
      this.club = c;
      // Home, Play and Club enable their Host / Join controls once the club answers.
      if (c && !this.match && (this.screen === 'home' || this.screen === 'play' || this.screen === 'club')) this.go(this.screen);
      // An invite link opens its table straight away.
      if (c && joinCode && !this.match) void joinTable(this.liveHost(), joinCode, joinWatch);
    });
  }

  /**
   * Dialogs: while one is open the page behind it is inert (Tab stays in the dialog),
   * focus moves into it, Escape closes the ones that can simply be dismissed, and
   * focus goes back where it was when it closes.
   */
  private wireModal() {
    const o = this.modal;
    let back: HTMLElement | null = null;
    new MutationObserver(() => {
      const open = !o.hidden;
      this.shell.inert = open;
      this.hud.inert = open;
      if (open) {
        if (o.contains(document.activeElement)) return;
        back ??= document.activeElement instanceof HTMLElement && document.activeElement !== document.body ? document.activeElement : null;
        queueMicrotask(() => !o.hidden && !o.contains(document.activeElement) && (o.querySelector<HTMLElement>('.btn.primary:not(:disabled)') ?? o.querySelector<HTMLElement>('button:not(:disabled), select, input, [tabindex]'))?.focus({ preventScroll: true }));
      } else {
        const b = back;
        back = null;
        if (b?.isConnected && !b.closest('[inert], [hidden]')) b.focus({ preventScroll: true });
      }
    }).observe(o, { attributes: true, attributeFilter: ['hidden'], childList: true });
    // Listen on the document: a click on a dialog's text moves focus to the page body, and Escape must still close it.
    document.addEventListener('keydown', (e) => {
      // Results and the waiting room have their own way out; the sign-in screen sits above and handles its own keys.
      if (e.key === 'Escape' && !o.hidden && !o.querySelector('.results, .waiting-room') && !document.querySelector('.auth')) o.hidden = true;
    });
    // A tap on the dimmed backdrop closes the same dialogs Escape does.
    o.addEventListener('click', (e) => {
      if (e.target === o && !o.querySelector('.results, .waiting-room')) o.hidden = true;
    });
  }

  who(): Who {
    return { name: this.profile.name, avatar: this.profile.avatar };
  }

  liveHost(): LiveHost {
    return {
      club: this.club,
      who: () => this.who(),
      rating: () => this.profile.rating,
      modal: this.modal,
      startMatch: (cfg, opts) => this.startMatch(cfg, opts),
      onSessionEnd: () => {
        void this.live?.leave();
        this.live = null;
        if (this.match) {
          this.match.abort();
        } else if (this.screen === 'play') this.go('play');
      },
      liveStarted: (s) => (this.live = s),
      suspendMatch: () => {
        // Close the game without leaving the table (endMatch leaves this.live when set).
        const live = this.live;
        this.live = null;
        this.match?.abort();
        this.live = live;
      },
    };
  }

  // ------------------------------------------------------------ navigation

  go(screen: Screen) {
    narrator.stop();
    this.screen = screen;
    try {
      // Each new screen is its own history entry, so Back returns to the previous
      // tab (user 2026-11-13); the first screen replaces the entry it opened on.
      const target = `#${screen}`;
      if (location.hash !== target) {
        if (this.navigated) history.pushState(null, '', target);
        else history.replaceState(null, '', target);
      }
      this.navigated = true;
    } catch {
      /* sandboxed */
    }
    // A language chosen at a table waits until the table is left (languageField.ts): switch now.
    const chosen = !this.match && !this.replay ? savedLang() : null;
    if (chosen && chosen !== lang()) return setLang(chosen);
    const same = this.rendered === screen;
    this.rendered = screen;
    // Keep the tab strip where it is (rebuilding it would jump back to the start),
    // and only bring the chosen tab into view inside the strip itself.
    if (!this.navEl.childElementCount)
      for (const n of NAV) this.navEl.append(h('button', { class: `nav-item${n.extra ? ' nav-extra' : ''}`, 'data-screen': n.id, onclick: () => (sound.play('button'), this.go(n.id)) }, n.label));
    // Screens without a tab of their own light up the tab they live under.
    const tab = NAV_PARENT[screen] ?? screen;
    // With the strip trimmed to six (tabbar.css), the main tab a screen sits under lights instead.
    const group = tabOf(screen)?.screens[0];
    for (const b of this.navEl.querySelectorAll<HTMLElement>('.nav-item')) {
      const on = b.dataset.screen === tab;
      b.classList.toggle('on', on);
      b.classList.toggle('on-group', !on && b.dataset.screen === group);
      if (on && tab === screen) b.setAttribute('aria-current', 'page');
      else b.removeAttribute('aria-current');
      if (on) {
        const nav = this.navEl;
        // Both edges of a scrolling strip fade out, so a tab under a fade counts as hidden.
        const nr = nav.getBoundingClientRect();
        const br = b.getBoundingClientRect();
        if (nav.scrollWidth > nav.clientWidth && (br.left < nr.left + 48 || br.right > nr.right - 48)) nav.scrollTo({ left: nav.scrollLeft + br.left - nr.left - (nr.width - br.width) / 2, behavior: scrollMotion() });
      }
    }
    this.phone.update(screen);
    this.navEdges();
    this.shell.classList.toggle('is-home', screen === 'home');
    // Re-rendering the same screen (a tab or filter inside it) keeps your place.
    const keep = same ? this.main.scrollTop : 0;
    const m = clear(this.main);
    const c = this.ctx();
    const view = { home: () => homeScreen(this), play: () => playScreen(this), versions: () => versionsScreen(c), learn: () => learnScreen(this), passport: () => passportScreen(c), club: () => clubScreen(c), collection: () => collectionScreen(c), profile: () => profileScreen(c), daily: () => dailyScreen(c), tournaments: () => tournamentsScreen(c), atelier: () => atelierScreen(c), seasons: () => seasonsScreen(c), minigames: () => minigamesScreen(this.miniApp()), store: () => storeScreen(c), road: () => roadScreen(c) }[screen]();
    m.append(view);
    m.scrollTop = keep;
  }

  private rendered: Screen | null = null;
  /** Set after the first screen, so later screens push a history entry (Back goes to the previous tab). */
  private navigated = false;

  /** Fade whichever edge of the tab strip has more tabs past it, so a cut-off tab reads as "scroll for more". */
  private navEdges = () => {
    const n = this.navEl;
    n.classList.toggle('more-l', n.scrollLeft > 4);
    n.classList.toggle('more-r', n.scrollLeft + n.clientWidth < n.scrollWidth - 4);
  };

  /** Scroll the screen to a section without moving the page that hosts the app. */
  /** Scroll Learn so the open lesson's card is in view. */
  scrollToLesson(smooth = true) {
    const el = this.main.querySelector<HTMLElement>('.lx-current');
    if (!el) return;
    const m = this.main;
    m.scrollTo({ top: Math.max(0, el.getBoundingClientRect().top - m.getBoundingClientRect().top + m.scrollTop - 8), behavior: smooth ? 'smooth' : 'auto' });
  }

  scrollToId(id: string) {
    const el = document.getElementById(id);
    if (!el) return;
    const m = this.main;
    m.scrollTo({ top: el.getBoundingClientRect().top - m.getBoundingClientRect().top + m.scrollTop - 8, behavior: scrollMotion() });
  }

  // ------------------------------------------------------------ learn

  learnLesson: Lesson = lastLesson() ?? 'basics';

  guidedVariation = 'classic';
  /** The lesson a themed guided game follows ('words', 'tradition'), if any. */
  guidedTheme: string | undefined;

  /** The guided game: one hand of a variation at a gentle table, with Mei commentating. A theme gives Mei that lesson's script. */
  startGuided(variation = 'classic', theme?: string) {
    if (!getProfile(variation)) variation = 'classic';
    this.guidedVariation = variation;
    this.guidedTheme = theme;
    this.settings.hintDepth = 'learning';
    const base = variation === 'classic' ? DEFAULT_TABLE : tableFor(variation);
    // India Rules is played in its Classic style for a first hand with Mei: the East round's game, no passports.
    if (variation === 'india') base.houseRules = { ...base.houseRules, indiaRounds: 'C' };
    this.startMatch({ ...base, name: tr('Guided Game'), length: 'oneHand', difficulty: 'beginner', personalities: ['teacher', 'zen', 'teacher'], hints: true, timer: 0, pace: 'untimed' }, { tag: 'tutorial', coach: new TutorialCoach(variation, theme) });
  }

  // ------------------------------------------------------------ screens in their own modules

  ctx(): AppCtx {
    return {
      profile: this.profile,
      labels: this.settings.labels,
      modal: this.modal,
      club: this.club,
      save: () => saveProfile(this.profile),
      go: (s) => this.go(s),
      startMatch: (cfg, opts) => this.startMatch(cfg, opts),
      openReplay: (r) => this.openReplay(r),
      who: () => this.who(),
      applyLoadout: () => this.applyLoadout(),
      tableFor,
      startGuided: (v, t) => this.startGuided(v, t),
      liveHost: () => this.liveHost(),
      openLesson: (l) => {
        // A variation without its own lesson yet opens the basics.
        this.learnLesson = (l in LESSONS ? l : 'basics') as Lesson;
        autostartLesson();
        this.go('learn');
        // The lesson starts at once, so bring its card into view (it sits below the placement and drills cards).
        this.main.scrollTop = 0;
        requestAnimationFrame(() => this.scrollToLesson(false));
      },
    };
  }

  /** Put the equipped cosmetics on the table. `variation` picks the table when set to each variation's own. */
  applyLoadout(variation?: string) {
    const l = this.profile.loadout;
    const t = this.table;
    t.setTileSet(l.tileSet);
    t.setRackStyle(l.rack);
    t.setTableStyle(l.table === 'auto' ? (variation ? VARIATION_TABLE[variation] ?? 'classic-green' : 'classic-green') : l.table);
    t.setEnvironment(l.environment);
    ambience.set(l.environment);
    t.setTableEffect(l.tableEffect);
    const st = tileSetStyle(l.tileSet);
    sound.setMaterial(l.sound === 'sound-bamboo' ? 'bamboo' : l.sound === 'sound-glass' ? 'glass' : st.material);
  }

  // ------------------------------------------------------------ match lifecycle

  startMatch(cfg: TableConfig, opts: MatchOptions = {}) {
    narrator.stop();
    sound.unlock();
    sound.play('button');
    this.lastConfig = structuredClone(cfg);
    // An ordinary AI table (not a daily, tournament or live game) is the one Quick Start replays.
    if (isOrdinaryAiTable(opts)) {
      rememberTable(cfg);
      this.setupConfig = structuredClone(cfg);
    }
    this.lastOpts = opts.link ? {} : { ...opts, seed: undefined };
    opts = withCoachMode(cfg, opts);
    this.curTag = opts.tag;
    if (opts.tag?.startsWith('ranked:')) noteRankedOpen(opts.tag, cfg.variation);
    if (opts.tag === 'daily:fourWinds') resetFourWinds();
    this.shell.hidden = true;
    this.hud.hidden = false;
    this.match = new MatchController(this.table, this.hud, structuredClone(cfg), this.settings, this.profile.name, {
      onExit: () => this.endMatch(),
      onFinished: (summary, standings, insight, replay) => showResults(this, summary, standings, insight, replay),
      openSettings: () => this.openSettings(),
      openLabs: () => this.openLabs(),
      musicButton: () => musicButton(this.settings, () => persistSettings(this), 'icon-btn music-btn'),
      saveSettings: () => persistSettings(this),
      onHand: (r, g, me) => {
        if (r.type === 'win' && r.winner === me && me >= 0) this.table.playWinAnimation(this.profile.loadout.winAnimation, this.table.seatAnchor(me));
        if (opts.tag?.startsWith('daily:')) dailyOnHand(this.ctx(), opts.tag, r, g, me);
      },
    }, opts);
    if (opts.coach instanceof CoachMode) opts.coach.attach(this.match.game, this.match.me, cfg.hints);
    this.applyLoadout(cfg.variation);
    this.match.avatars = this.match.seats.map((x, i) => (i === this.match!.me ? this.profile.avatar : x.avatar ?? (x.kind === 'ai' ? (castLook(x.name) ?? withBotAccessories(avatarForName(x.name), x.name)) : avatarForName(x.name))));
    this.table.setSeatAvatars(this.match.avatars.map((a, i) => (i === this.match!.me ? null : a)));
    this.match.run();
  }

  private endMatch() {
    this.lastOpts.coach?.stop();
    this.match?.opts.coach?.stop();
    // Leaving a ranked or tournament game early counts as finishing last there.
    const m = this.match;
    if (m && !m.spectator) {
      if (this.curTag?.startsWith('ranked:')) {
        forfeitRanked(this.profile, this.lastConfig.variation, rankedFieldFromTag(this.curTag) ?? undefined);
        clearRankedOpen();
      } else if (this.curTag === 'tournament') {
        const scores = m.game.players.map((p) => p.score);
        const low = Math.min(...scores.filter((_, i) => i !== m.me));
        tournamentOnFinish(this.ctx(), scores.map((score, seat) => ({ seat, score: seat === m.me ? Math.min(score, low - 1) : score })), () => this.screen === 'tournaments' && !this.match && this.go('tournaments'));
      }
    }
    if (this.live) {
      void this.live.leave();
      this.live = null;
    }
    // A table left while muted gives the club its sound back.
    callers.setMuted(false);
    applyVolumes(this.settings);
    this.match = null;
    this.hud.hidden = true;
    clear(this.hud);
    // The left table's view controls let go of the table (they hold its whole HUD).
    dropStaleViewControls();
    this.shell.hidden = false;
    this.table.idle();
    // A table opened from Learn (a lesson's practice, a guided game, the passport practice table) leads back to Learn.
    this.go(this.screen === 'home' || this.screen === 'learn' ? this.screen : 'play');
  }

  /** Step through a saved game on the table. */
  openReplay(rec: ReplayRecord, start?: { hand: number; step: number }) {
    if (this.replay) return;
    const back: Screen = this.screen === 'profile' ? 'profile' : 'play';
    narrator.stop();
    this.shell.hidden = true;
    this.hud.hidden = false;
    // On the table that game is played on.
    this.applyLoadout(rec.config.variation);
    this.replay = new ReplayViewer(this.table, this.hud, rec, this.settings.labels, () => {
      this.replay = null;
      this.hud.hidden = true;
      this.shell.hidden = false;
      this.table.humanSeat = 0;
      this.table.seatCount = 4;
      this.table.idle();
      this.go(back);
    }, start);
  }

  closeMatchUi() {
    if (this.match?.opts.coach instanceof CoachMode) this.match.opts.coach.stop();
    callers.setMuted(false);
    applyVolumes(this.settings);
    this.match = null;
    this.hud.hidden = true;
    this.hud.classList.remove('at-rest');
    clear(this.hud);
    // The left table's view controls let go of the table (they hold its whole HUD).
    dropStaleViewControls();
    this.shell.hidden = false;
    this.table.idle();
  }

  // ------------------------------------------------------------ mini-games (src/minigames, screens/minigames.ts)

  private mini: MiniApp | null = null;

  /** What a mini-game needs from the shell: the table, the HUD layer and your profile. */
  miniApp(): MiniApp & { go(s: 'minigames'): void } {
    const app = this;
    this.mini ??= {
      table: this.table,
      hud: this.hud,
      modal: this.modal,
      get profile() {
        return app.profile;
      },
      get labels() {
        return app.settings.labels;
      },
      saveProfile: () => saveProfile(this.profile),
      setPlaying: (on) => {
        narrator.stop();
        this.shell.hidden = on;
        this.hud.hidden = !on;
        this.hud.classList.toggle('mini-playing', on);
        if (on) sound.unlock();
      },
      backToHub: () => this.go('minigames'),
      winEffect: () => this.profile.loadout.winAnimation,
    };
    return this.mini as MiniApp & { go(s: 'minigames'): void };
  }

  // ------------------------------------------------------------ settings (screens/settings.ts)

  openSettings() {
    showSettings(this);
  }

  /** Labs: testing tools (src/dev/panel.ts). */
  openLabs() {
    devPanel(labsHost(this));
  }
}

/** A stable, varied look for players who have not chosen an avatar. */
function avatarForName(name: string): AvatarSpec {
  let n = 0;
  for (const c of name) n = (n * 31 + c.charCodeAt(0)) >>> 0;
  const pick = <T,>(a: readonly T[], k: number) => a[Math.floor(n / k) % a.length], she = Math.floor(n / 5) % 2 === 0;
  const hair: AvatarSpec['hair'][] = she ? ['long', 'bun', 'bob', 'wavy', 'ponytail', 'curly'] : ['short', 'sidepart', 'slicked', 'buzz', 'curly', 'shaved'];
  const outfit: AvatarSpec['outfit'][] = she ? ['blazer', 'suit', 'qipao', 'kimono', 'sweater'] : ['blazer', 'suit', 'kandura', 'kimono', 'sweater'];
  return { ...DEFAULT_AVATAR, build: she ? 'she' : 'he', skin: n % SKIN_TONES.length, hair: pick(hair, 7), hairColor: pick(HAIR_COLORS.slice(0, 4), 11), outfit: pick(outfit, 13), outfitColor: pick(['#1f3b33', '#141414', '#7a1f1b', '#1a2440', '#5a4321'], 17) };
}
