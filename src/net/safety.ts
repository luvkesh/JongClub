// Playing with strangers: what keeps a public table pleasant.
//
//  - Names: other players' names pass through cleanName (control and bidi
//    characters stripped in session.ts) and politeName here, which shows a
//    neutral "Player" in place of a name with an insult in it.
//  - Blocking: a blocked player's tables are hidden, Play online never seats you
//    with them, and a table you host does not seat them. Kept on this device by
//    their browser key (presence `dev`), with the name they had, so Settings can
//    list and unblock them.
//  - Reports: sent to the relay (server/rooms.js `report`), which keeps them for
//    review. Inside claude.ai there is no relay, so a report only blocks.
//
// There is no free chat to moderate: tables talk in preset phrases (etiquette.ts).

const BLOCK_KEY = 'jongclub.blocked.v1';
const MAX_BLOCKED = 200;

export interface Blocked {
  dev: string;
  name: string;
  at: number;
}

export function blockedList(): Blocked[] {
  try {
    const v = JSON.parse(globalThis.localStorage?.getItem(BLOCK_KEY) ?? '[]');
    return Array.isArray(v) ? v.filter((b) => b && typeof b.dev === 'string') : [];
  } catch {
    return [];
  }
}

function save(list: Blocked[]) {
  try {
    globalThis.localStorage?.setItem(BLOCK_KEY, JSON.stringify(list.slice(-MAX_BLOCKED)));
  } catch {
    /* storage unavailable */
  }
}

export const isBlocked = (dev: unknown) => typeof dev === 'string' && !!dev && blockedList().some((b) => b.dev === dev);

export function block(dev: string, name: string) {
  if (!dev || isBlocked(dev)) return;
  save([...blockedList(), { dev, name: name.slice(0, 24), at: Date.now() }]);
}

export function unblock(dev: string) {
  save(blockedList().filter((b) => b.dev !== dev));
}

// Words that turn a name into an insult, in English and in Hindi/Hinglish as typed
// in Latin letters. Matched on the name folded to plain lower-case letters with
// common look-alikes undone (0→o, 1→i, 3→e, 4→a, 5→s, 7→t, @→a, $→s), so
// "B!tch" and "f u c k" are caught. Kept short and blunt on purpose: a false alarm
// only shows "Player" instead of a name.
const BAD = [
  'fuck', 'fuk', 'fck', 'shit', 'bitch', 'cunt', 'dick', 'cock', 'pussy', 'whore', 'slut', 'bastard', 'asshole', 'nigger', 'nigga', 'faggot', 'retard', 'rape', 'rapist', 'nazi', 'hitler', 'porn', 'penis', 'vagina', 'boobs', 'wank',
  'madarchod', 'maderchod', 'mc', 'bhenchod', 'behenchod', 'bc', 'chutiya', 'chutia', 'chut', 'gandu', 'gaand', 'lund', 'loda', 'lauda', 'randi', 'harami', 'kutta', 'kutti', 'kamina', 'bhosdi', 'bhosdike', 'jhaant', 'chod',
];
/**
 * These only count as a whole word, because real names contain them: Mcgregor, Shital, Nazia,
 * Brandi, Scunthorpe, Lundgren, Hancock, therapist.
 */
const WHOLE = new Set(['mc', 'bc', 'chod', 'chut', 'cock', 'dick', 'rape', 'rapist', 'fuk', 'fck', 'loda', 'shit', 'nazi', 'randi', 'cunt', 'lund', 'gandu', 'kutta', 'kutti', 'kamina']);
const LOOK = { '0': 'o', '1': 'i', '!': 'i', '|': 'i', '3': 'e', '4': 'a', '@': 'a', '5': 's', $: 's', '7': 't', '8': 'b' } as Record<string, string>;

function fold(s: string) {
  return s
    .toLowerCase()
    .normalize('NFKD')
    .replace(/[̀-ͯ]/g, '')
    .replace(/[0134578@$!|]/g, (c) => LOOK[c] ?? c);
}

/** True when a name reads as an insult. */
export function rudeName(name: string): boolean {
  const f = fold(name);
  const words = f.split(/[^a-z]+/).filter(Boolean);
  const squashed = f.replace(/[^a-z]/g, '').replace(/(.)\1+/g, '$1');
  for (const w of BAD) {
    if (WHOLE.has(w)) {
      if (words.includes(w)) return true;
      continue;
    }
    if (squashed.includes(w.replace(/(.)\1+/g, '$1'))) return true;
  }
  return false;
}

/** The name to show for someone else: theirs, or "Player" when it reads as an insult. */
export const politeName = (name: string, fallback = 'Player') => (rudeName(name) ? fallback : name);

export type ReportReason = 'name' | 'cheating' | 'leaving' | 'other';
export const REPORT_REASONS: ReportReason[] = ['name', 'leaving', 'cheating', 'other'];
