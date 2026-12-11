// The Cloudflare relay (server/edge/worker.js) speaks the same room protocol as the
// Node server. Runs only against a relay given in JONGCLUB_EDGE_URL, e.g.
//   (cd server/edge && npx wrangler@4 dev --port 8790) &
//   JONGCLUB_EDGE_URL=http://127.0.0.1:8790 npx vitest run test/edge-relay.test.ts
// or against the deployed relay: JONGCLUB_EDGE_URL=https://jongclub.chacklate.com

import { afterAll, describe, expect, it } from 'vitest';
import { connectCloud, reportPeer, type CloudLobby } from '../src/net/cloud';
import { RoomLink } from '../src/net/lockstep';

const URL_ = (globalThis as { process?: { env: Record<string, string | undefined> } }).process?.env.JONGCLUB_EDGE_URL ?? '';
const until = async (cond: () => boolean, ms = 8000) => {
  const end = Date.now() + ms;
  while (!cond()) {
    if (Date.now() > end) throw new Error('timed out');
    await new Promise((r) => setTimeout(r, 20));
  }
};

(globalThis as { window?: unknown }).window ??= globalThis;

describe.skipIf(!URL_)('edge relay', () => {
  const lobbies: CloudLobby[] = [];
  afterAll(() => lobbies.forEach((l) => l.close()));
  const tag = Math.random().toString(36).slice(2, 7);

  it('answers health', async () => {
    const r = await fetch(`${URL_}/rt/health`);
    expect((await r.json()).ok).toBe(true);
  });

  it('two clients meet in the lobby and at a table, and lockstep flows both ways', async () => {
    const a = await connectCloud(URL_, () => null, 10000);
    const b = await connectCloud(URL_, () => null, 10000);
    lobbies.push(a, b);
    expect(a.connected() && b.connected()).toBe(true);
    await a.presence({ who: { name: `Aiko ${tag}` }, table: { code: tag, quick: true } });
    await until(() => b.peers().some((p) => (p.presence.who as { name?: string })?.name === `Aiko ${tag}`));

    const ra = await a.join(`jc-${tag}`);
    const rb = await b.join(`jc-${tag}`);
    await until(() => ra.peers().length === 2 && rb.peers().length === 2);
    await expect(ra.presence({ big: 'x'.repeat(5000) })).rejects.toThrow();

    const host = ra.peers().find((p) => p.isMe)!.peer;
    const guest = rb.peers().find((p) => p.isMe)!.peer;
    const hl = new RoomLink(ra, [host, guest, null, null], host, true);
    const gl = new RoomLink(rb, [host, guest, null, null], host, false);
    gl.publish(0, 3, { t: 'd', s: 1, id: 42 });
    expect(await hl.next(1, 0, 3)).toEqual({ t: 'd', s: 1, id: 42 });
    hl.publish(0, 4, { t: 'd', s: 0, id: 7 });
    expect(await gl.next(0, 0, 4)).toEqual({ t: 'd', s: 0, id: 7 });
    hl.close();
    gl.close();

    // The last socket opened reports for the page (b): a report on someone in the room is taken.
    expect(await reportPeer(`jc-${tag}`, host, 'name')).toBe(true);
    await rb.leave();
    await until(() => ra.peers().length === 1);
  });
});
