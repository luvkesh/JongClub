// When the first-visit welcome (welcome.ts) may open: kept apart from the welcome's own screen so
// the rule can be checked on its own (test/themes.test.ts).

import type { App } from './app';

/** Set once the welcome is done or skipped (automated checks set it too, to start on Home). */
export const ONBOARDED_KEY = 'jongclub.onboarded';
/** The step to come back to after the page reloads for a new language (this tab only). */
export const RESUME_KEY = 'jongclub.welcome.resume';
/** Links that ask for something particular (src/ui/live.ts, minigames/deepLink.ts, club/privateClubs.ts). */
const LINK_PARAMS = ['table', 'mini', 'club'];

/** What the rule looks at in the app. */
export type WelcomeApp = Pick<App, 'profile' | 'screen' | 'match' | 'replay' | 'modal'>;

export function read(key: string, store: 'local' | 'session' = 'local'): string | null {
  try {
    return (store === 'local' ? localStorage : sessionStorage).getItem(key);
  } catch {
    return null;
  }
}
export function write(key: string, value: string | null, store: 'local' | 'session' = 'local') {
  try {
    const s = store === 'local' ? localStorage : sessionStorage;
    if (value === null) s.removeItem(key);
    else s.setItem(key, value);
  } catch {
    /* storage blocked: the welcome may show again next visit */
  }
}

/** Whether a visit that opened at `firstUrl` should start with the welcome. */
export function wantsWelcome(app: WelcomeApp, firstUrl: string): boolean {
  if (read(ONBOARDED_KEY)) return false;
  const p = app.profile;
  if (p.games > 0 || p.lessonsDone.length > 0) {
    // Someone who has already played, arriving on a version with the welcome: never interrupt them.
    write(ONBOARDED_KEY, '1');
    return false;
  }
  let url: URL;
  try {
    url = new URL(firstUrl);
  } catch {
    return false;
  }
  if (LINK_PARAMS.some((k) => url.searchParams.has(k))) return false;
  const hash = url.hash.replace(/^#/, '');
  if (hash && hash !== 'home') return false;
  return ready(app);
}

/** Home is showing and nothing else is open over it. */
export const ready = (app: WelcomeApp) => app.screen === 'home' && !app.match && !app.replay && app.modal.hidden && !document.querySelector('.auth, .welcome');
