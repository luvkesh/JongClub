// JongClub live tables on Cloudflare Workers + Durable Objects.
//
// The game's client (src/net/cloud.ts) speaks the room protocol of ../rooms.js
// over one WebSocket at /rt. This Worker hands each socket to a Durable Object
// (one per site: prod or beta) that runs that very RoomHub, so the Node server
// and the edge relay behave the same. The relay never reads game moves:
// lockstep rides inside presence and the host's browser referees.
//
// Routes
//   GET /rt?peer=&key=          WebSocket (Origin must be one of ALLOWED_ORIGINS)
//   GET /rt/health              { ok, site, peers, rooms }
//   GET /rt/reports?key=ADMIN   recent player reports as a page (&format=json for JSON; needs the ADMIN_KEY secret)
//
// Sockets are kept with the standard WebSocket API (no hibernation): presence
// lives in memory, and if the object restarts (a deploy), every client
// reconnects on its own, rejoins its rooms and sends its presence again.

import { RoomHub } from '../rooms.js';

/** Most sockets one address may hold at once (a family on one Wi-Fi, several tabs). */
const PER_IP = 24;
/** Largest message accepted (presence is capped at 4 KiB, a patch is smaller). */
const MAX_MESSAGE = 16 * 1024;
/** Reports kept (oldest dropped first). */
const MAX_REPORTS = 2000;

const json = (body, status = 200) => new Response(JSON.stringify(body), { status, headers: { 'content-type': 'application/json', 'cache-control': 'no-store' } });

function originAllowed(origin, env) {
  // Browsers always send Origin, so this keeps other websites out. A script can send any
  // Origin it likes, so a missing one (a test client, a native app) is let through.
  if (!origin) return true;
  const list = String(env.ALLOWED_ORIGINS ?? '').split(',').map((s) => s.trim()).filter(Boolean);
  if (!list.length || list.includes(origin)) return true;
  let host = '';
  try {
    const u = new URL(origin);
    if (u.protocol !== 'https:') return false;
    host = u.hostname;
  } catch {
    return false;
  }
  return String(env.ALLOWED_ORIGIN_SUFFIXES ?? '').split(',').map((s) => s.trim()).filter(Boolean).some((sfx) => host.endsWith(sfx));
}

/** prod or beta, from the page's address, so the two sites never share a lobby. */
function siteOf(request) {
  const o = request.headers.get('origin') ?? '';
  const host = new URL(request.url).hostname;
  return /beta/.test(o) || /beta/.test(host) ? 'beta' : 'prod';
}

const esc = (v) => String(v ?? '').replace(/[&<>"']/g, (c) => `&#${c.charCodeAt(0)};`);
const REASON = { name: 'Offensive name or picture', leaving: 'Leaves or stalls games', cheating: 'Cheating', other: 'Something else' };

/** The reports as a plain page: newest first, and how often each player was reported. */
function reportsPage(reports) {
  const count = new Map();
  for (const r of reports) count.set(r.peer, (count.get(r.peer) ?? 0) + 1);
  const rows = reports
    .map((r) => `<tr><td>${esc(new Date(r.at).toISOString().replace('T', ' ').slice(0, 16))} UTC</td><td>${esc(r.who) || '<i>no name</i>'} <small>${esc(r.peer)}</small>${count.get(r.peer) > 1 ? ` <b>×${count.get(r.peer)}</b>` : ''}</td><td>${esc(REASON[r.reason] ?? r.reason)}</td><td>${esc(r.fromWho)} <small>${esc(r.from)}</small></td><td>${esc(r.room)}</td></tr>`)
    .join('');
  return `<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex"><title>JongClub player reports</title>
<style>body{font:15px/1.45 system-ui,sans-serif;background:#0b1411;color:#f4eee2;margin:24px}h1{font-weight:600;color:#e9c77d}table{border-collapse:collapse;width:100%}th,td{text-align:left;padding:8px 10px;border-bottom:1px solid #2a3a33;vertical-align:top}th{color:#c9a056;font-weight:600}small{color:#8fa198}b{color:#ff9a7a}</style></head>
<body><h1>Player reports</h1><p>${reports.length} report(s), newest first (the last 500 are shown, 2,000 are kept). ×N marks a player reported more than once.</p>
<table><tr><th>When</th><th>Reported player</th><th>Reason</th><th>Reported by</th><th>Table</th></tr>${rows || '<tr><td colspan="5">No reports yet.</td></tr>'}</table></body></html>`;
}

export default {
  async fetch(request, env) {
    const url = new URL(request.url);
    const path = url.pathname.replace(/\/+$/, '');
    if (!path.startsWith('/rt')) return new Response('Not found', { status: 404 });
    const site = url.searchParams.get('site') === 'beta' ? 'beta' : siteOf(request);
    const stub = env.HUB.get(env.HUB.idFromName(site));
    if (path === '/rt') {
      if (request.headers.get('upgrade')?.toLowerCase() !== 'websocket') return new Response('Expected a WebSocket', { status: 426 });
      if (!originAllowed(request.headers.get('origin'), env)) return new Response('Forbidden', { status: 403 });
    } else if (path !== '/rt/health' && path !== '/rt/reports') return new Response('Not found', { status: 404 });
    return stub.fetch(request);
  },
};

export class LiveHub {
  constructor(state, env) {
    this.state = state;
    this.env = env;
    this.hub = new RoomHub();
    /** client address -> open sockets */
    this.ips = new Map();
    this.hub.onReport = (r) => void this.keepReport(r);
  }

  async keepReport(r) {
    const s = this.state.storage;
    await s.put(`report:${String(r.at).padStart(15, '0')}:${r.from}`, r);
    const n = ((await s.get('reports:n')) ?? 0) + 1;
    await s.put('reports:n', n);
    if (n > MAX_REPORTS) {
      const old = await s.list({ prefix: 'report:', limit: n - MAX_REPORTS });
      await s.delete([...old.keys()]);
      await s.put('reports:n', MAX_REPORTS);
    }
  }

  async fetch(request) {
    const url = new URL(request.url);
    const path = url.pathname.replace(/\/+$/, '');
    if (path === '/rt/health') return json({ ok: true, peers: this.hub.conns.size, rooms: this.hub.rooms.size, lobby: this.hub.rooms.get('lobby')?.size ?? 0 });
    if (path === '/rt/reports') {
      const key = this.env.ADMIN_KEY;
      if (!key || url.searchParams.get('key') !== key) return json({ error: 'forbidden' }, 403);
      const list = await this.state.storage.list({ prefix: 'report:', reverse: true, limit: 500 });
      const reports = [...list.values()];
      if (url.searchParams.get('format') === 'json') return json({ reports });
      return new Response(reportsPage(reports), { headers: { 'content-type': 'text/html; charset=utf-8', 'cache-control': 'no-store', 'x-robots-tag': 'noindex' } });
    }

    const ip = request.headers.get('cf-connecting-ip') ?? 'local';
    const open = this.ips.get(ip) ?? 0;
    if (open >= PER_IP) return new Response('Too many connections', { status: 429 });
    this.ips.set(ip, open + 1);

    const pair = new WebSocketPair();
    const [client, server] = Object.values(pair);
    server.accept();
    const handlers = {};
    let closed = false;
    const done = () => {
      if (closed) return;
      closed = true;
      const n = (this.ips.get(ip) ?? 1) - 1;
      if (n > 0) this.ips.set(ip, n);
      else this.ips.delete(ip);
      handlers.close?.();
    };
    // The shape RoomHub expects of a socket (as server/ws.js gives it on Node).
    const ws = {
      send(text) {
        if (closed) return;
        try {
          server.send(text);
        } catch {
          done();
        }
      },
      close(code = 1000, reason = '') {
        try {
          server.close(code, reason);
        } catch {
          /* already closed */
        }
        // A socket closed from this side reports no close event here: leave its rooms now.
        done();
      },
      on(event, fn) {
        handlers[event] = fn;
      },
    };
    server.addEventListener('message', (e) => {
      if (typeof e.data !== 'string' || e.data.length > MAX_MESSAGE) return ws.close(1009, 'message too big');
      handlers.message?.(e.data);
    });
    server.addEventListener('close', done);
    server.addEventListener('error', done);
    // Live tables need no account: everyone is a guest here (accounts stay on the device).
    this.hub.attach(ws, { peer: url.searchParams.get('peer'), key: url.searchParams.get('key') }, null);
    return new Response(null, { status: 101, webSocket: client });
  }
}
