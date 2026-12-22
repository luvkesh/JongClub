// A link straight to one mini-game (the website's featured games and its grid of twenty):
// ?mini=<id> or #minigames/<id> opens the Mini-games screen with that game's set-up sheet.
// The query is folded into the hash, so a refresh opens the same game again and the link
// never lingers once the player moves to another screen.

const HASH = /^#minigames\/([a-z0-9-]{2,24})$/i;

/** The mini-game a link asks for, if it names one that exists; tidies the address to #minigames/<id>. */
export function miniFromLink(exists: (id: string) => boolean): string | null {
  try {
    const u = new URL(location.href);
    const q = u.searchParams.get('mini')?.trim().toLowerCase() ?? '';
    const id = q || HASH.exec(u.hash)?.[1]?.toLowerCase() || '';
    if (q) u.searchParams.delete('mini');
    const ok = /^[a-z0-9-]{2,24}$/.test(id) && exists(id);
    if (ok) u.hash = miniHash(id);
    if (q || ok) history.replaceState(null, '', u.toString());
    return ok ? id : null;
  } catch {
    return null;
  }
}

/** The address of one mini-game's set-up sheet. */
export const miniHash = (id: string) => `#minigames/${id}`;

/** True when an address asks for a mini-game at all (?mini=… or #minigames/…), even one that no longer
 *  exists: such a link opens the Mini-games hub rather than Home. */
export function asksForMini(href: string): boolean {
  try {
    const u = new URL(href);
    return u.searchParams.has('mini') || /^#minigames\//i.test(u.hash);
  } catch {
    return false;
  }
}
