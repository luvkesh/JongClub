# JongClub live tables on Cloudflare

`worker.js` runs the live-table relay of `../rooms.js` (the same code the Node server
uses) in a Durable Object, so Host a table, Join a friend and Play online work on
jongclub.chacklate.com without the full club server. Accounts and profiles stay on the
player's device; everyone is a guest to the relay.

- **Where:** routes `jongclub.chacklate.com/rt*` and `beta-jongclub.chacklate.com/rt*`, so
  the game's WebSocket stays on its own address. The pages.dev twins connect to the
  matching chacklate.com site (`relayUrl()` in `src/net/api.ts`).
- **One Durable Object per site** (`prod`, `beta`), so the two lobbies never mix.
- **No hibernation:** presence stays in memory; after a deploy or restart every client
  reconnects, rejoins its rooms and sends its presence again (src/net/cloud.ts).
- **Limits:** 24 sockets per address, 16 KiB per message, presence 4 KiB, 20 messages a
  second per socket (rooms.js), Origin must be one of `ALLOWED_ORIGINS`.
- **Reports** players send are kept (last 2,000). Read them with
  `https://jongclub.chacklate.com/rt/reports?key=<ADMIN_KEY>` (a page; add `&format=json` for JSON) after setting the secret:
  `npx wrangler@4 secret put ADMIN_KEY --config server/edge/wrangler.toml`.
- **Cost:** fits the Workers Free plan for a start (one object held in memory uses about
  11,000 of the 13,000 GB-s a day included); on Workers Paid it is a few cents.

Deploy (a token with Workers Scripts: Edit and Workers Routes: Edit on chacklate.com):

```bash
CLOUDFLARE_API_TOKEN=... CLOUDFLARE_ACCOUNT_ID=... npx wrangler@4 deploy --config server/edge/wrangler.toml
curl https://jongclub.chacklate.com/rt/health
```

Test locally: `cd server/edge && npx wrangler@4 dev --port 8790`, then
`JONGCLUB_EDGE_URL=http://127.0.0.1:8790 npx vitest run test/edge-relay.test.ts`, and point
a dev build at it with `localStorage.setItem('jongclub.relay.v1', 'http://127.0.0.1:8790')`.
