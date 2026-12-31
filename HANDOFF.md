# JongClub handoff (December 2026)

This file hands JongClub over to a new coding agent (ChatGPT / Codex with GPT-6.3 Astra). It covers what
exists, how to build, test and ship it, the owner's standing rules, and what is still open. Short commands
and permissions are in `AGENTS.md`. Written 2026-12-18 from the project's notes; where a note could be out
of date, check the code.

Owner: Luvkesh Agarwal (GitHub `luvkesh`). Brand owner: Chacklate Experiences.

## 1. What JongClub is

- **The game**: a premium 3D online Mahjong club in the browser. Taglines "The Table Awaits." and
  "Learn. Play. Master." Feel: Chess.com + Duolingo + a luxury private club, never casino-like. Golden
  rule: a newcomer knows what to do within 60 seconds; experts find it deep and accurate.
  - 31 rule variations, each with scoring, bots, rule sheet, scoring guide and an Academy lesson.
    **India Rules** is the default and main game; Chinese Classical is second.
  - Learn / Academy with Mei, the club host (recorded voice, Kokoro TTS), placement test, drills, guided games, Ask Mei (Gemini chat).
  - JongBot advisor, target-hand help, live hand score, replay and review.
  - 20 mini-games that pay Jong Points (600 JP a day per game, never rating).
  - Club: ratings, seasons, tournaments, clubs, Passport / World Tour, Collection and Atelier cosmetics.
  - Jong Points economy and paid lessons (payments and ads are **demo stubs**).
  - Online play with friends and strangers through a Cloudflare relay (live since 2026-12-11).
  - UI in six languages: en, zh-Hans, zh-Hant, ja, ar (right to left), hi. Lessons and Mei stay English.
- **Live game**: https://jongclub.chacklate.com (public, worldwide players: treat as production) and
  https://beta-jongclub.chacklate.com (beta).
- **Website**: https://chacklate.com/jongclub (and beta.chacklate.com/jongclub). It lives **inside** the
  parent `chacklate` site, which a separate Chacklate project deploys. Source is `website/` in this repo.
- **Previews on claude.ai** (used until now; not needed in ChatGPT): game and website artifacts.

## 2. Code layout

| Area | Where |
| --- | --- |
| Rules engine, deal, rounds, scoring | `src/engine/` (`game.ts`, `hand.ts`, `rounds.ts`, `rules/*.ts`) |
| India Rules (East passports, South Small Cards, West Goulash, North choice, Big Cards, Classic) | `src/engine/rules/india*.ts`; spec `docs/variants/india-rules.md` |
| Bots, JongBot, targets, review | `src/ai/` |
| 3D table, tiles, rooms, chairs, figures, camera | `src/render/` (`table3d.ts`, `tileMesh.gen.ts`, `castModel.ts`, procedural figures `avatar3d.ts`), Blender table `tableMesh.gen.ts`, baked rooms `bakedRoom.ts` |
| Screens | `src/ui/screens/`; match table `src/ui/match.ts` + `match.css`; Learn in `src/ui/academy.ts`, lessons `src/ui/lessons/` |
| Text and languages | `src/i18n/` (`tr()`/`trn()`; strings in `src/i18n/strings/`) |
| Audio | `src/audio/` (Mei narration parts `narration.gen.<n>.ts`, callers, sfx, music `zen.ts`) |
| Club, economy, accounts | `src/club/`, `src/economy/`, `src/auth/`, `src/progression/` |
| Online play | client `src/net/` (`api.ts` relayUrl, `cloud.ts`, `safety.ts`), `src/ui/live.ts`; relay `server/edge/` |
| Mini-games | `src/minigames/` |
| Shared design system (game + website) | `design/` (`tokens.css`, `fonts.css`, `components.css`, `icons/`, `README.md`) |
| Website | `website/src/` (built by `build.py`), `website/tools/` (render tools), `website/scenes`, `website/video` |
| Blender pipelines | `scripts/blender/` (tiles, table, rooms and realistic cast) |
| New visual standard | `docs/visual-standard.md`; carved tiles `scripts/tiles/`, `src/render/carvedTiles.ts`; lit rooms `scripts/blender/lit_*.py`, `src/render/litRoom.ts` |
| QA and render harnesses (Playwright) | `perf/*.cjs`, `scripts/qa/` |
| Tests | `test/` (about 130 files, vitest) |

## 3. Build, test, check

```bash
npm ci                     # Node 22
npm run typecheck
npm test                   # full vitest suite, several minutes
npx vitest run test/x.test.ts   # one file
npm run dev                # local dev server
npx vite --port 5311 & npm run check:layout   # layout check at desktop, iPad, phone sizes
npm run build:artifact     # live-site build into dist-artifact/
```

- A fresh clone builds on its own (about 120 MB of narration audio is in git, split under 50 MB a file).
- `test/i18n.test.ts` fails if any new `tr()` string is missing from one of the six dictionaries.
- Playwright: long play-through tests run on a static vite build (the dev server full-reloads on edits). Headless
  software rendering is slow; use small viewports for full games.
- Vitest must not pick up `.claude/worktrees` or other stray worktrees.

## 4. Deploy the game (Cloudflare Pages)

Owner's rule since 2026-12-11: after each finished change, deploy to **both beta and prod**, not only a preview.
In ChatGPT, deploy to beta yourself and ask the owner before prod (see `AGENTS.md`).

1. `npm run build:artifact`.
2. Make a deploy folder: `index.html` = `dist-artifact/jongclub.html`, with the live site's
   `<script data-chk="hostmap">…</script>` block copied from https://jongclub.chacklate.com and inserted right
   after `<meta charset>`. Cloudflare adds the `agent:*` metas and the `.webmcp` bridge itself at serve time;
   do not copy those.
3. Add folders: `audio/` (from `dist-artifact/audio`), and from `public/`: `tilesets/` (with `carved/` and its `backs/`
   and `grounds/`), `tables/` and `racks/` (each with its `shop/`), `rooms/`, `scans/` (the rooms' materials), `models/`
   and `video/`. The page and these folders go up together.
4. Deploy:
   ```bash
   npx wrangler@4 pages deploy DEPLOY_DIR --project-name jongclub-beta --branch beta   # beta
   npx wrangler@4 pages deploy DEPLOY_DIR --project-name jongclub --branch prod        # prod (owner OK first)
   ```
   Environment: `CLOUDFLARE_API_KEY` + `CLOUDFLARE_EMAIL` (the owner's keys so far work only as a Global API
   Key, not a Bearer token) and `CLOUDFLARE_ACCOUNT_ID`. A scoped `CLOUDFLARE_API_TOKEN` (Workers + Pages Edit)
   is the better choice if the owner makes one.
5. Open both sites and check the home screen, a table and Play online.

Relay Worker (only when `server/edge/` changes): `npx wrangler@4 deploy --config server/edge/wrangler.toml`.
Routes `jongclub.chacklate.com/rt*` and `beta-jongclub.chacklate.com/rt*`. Secret `ADMIN_KEY` guards the
reports page `/rt/reports`. Local test: `cd server/edge && npx wrangler@4 dev --port 8790`, then
`JONGCLUB_EDGE_URL=http://127.0.0.1:8790 npx vitest run test/edge-relay.test.ts`.

Other Pages projects in the same account (`chacklate`, `chackmate`, `nibbland` and their `-beta` twins) belong to
the owner's other products. Do not touch them.

## 5. Deploy the website

- Build: `python3 website/src/build.py` (writes `website/site.css` and `website/fonts/`), then
  `git checkout -- website/collection`.
- The website is deployed **by the owner's separate Chacklate project**, into the `chacklate` Pages project at
  `/jongclub`. A Pages upload replaces the whole site, so **never upload only `/jongclub` from here**. Your job
  ends at a ready, checked website folder (and merged `main`); tell the owner to have the Chacklate side redeploy.
- Browser check: `python3 -m http.server 4216 -d website`, then `node website/tools/qa-site.mjs http://localhost:4216/`.
- Check every change at phone, iPad and desktop sizes. A headless full-page screenshot can show a black box
  under the Club tablet; a clipped capture of the same spot is correct.

## 6. Standing rules from the owner

**India first.** The game is for India. India Rules is the main version; classic Chinese second. Foundations
lessons 1-13 teach India Rules only; non-Indian notes live in Variation lessons. Never mix India Rules and Chinese
Classical in one flow (placement test, first Quick Start and count-the-hand drills are India Rules). Prices in
rupees first. Key India rulings: classic play style; pairs, mixed chows, knits and crochets are never called from
a discard; no robbing the kong; a knit used as the pair needs a crochet in the hand; the deal always passes, win
or draw; East passport is compulsory; dragon tiles show full names RED / GREEN / WHITE; flowers sit on each
player's right, sets on the left; one winner per discard (multiple winners was removed). Rule questions go to
`docs/variants/india-rules.md` (the owner's Mahjong Calling rulebook is the spec; marked `[reading]`s are guesses).

**Lessons**: Levels 1-3 are approved. Later levels never repeat earlier scenes (a short recap at most).
Free: Levels 1-5, every India Rules lesson and Kolkata Joker Club (`FREE_LESSONS` in `src/economy/economy.ts`).

**Hindi**: simple everyday Hindi, not formal words nobody uses. हाथ, अभ्यास, पूर्व are fine, but keep familiar
loanwords like वीकेंड, प्लेसमेंट, होम, मिनी-गेम. Chinese claims are 吃碰杠, never 鸣牌. Each language keeps its own
form of "Jong Points".

**Names**: top menu "World Tour" and "Variations". NEWS means the North/East/West/South rounds, never a news
feed. Home cards: Quick Start, Host a New Game, Join a Friend, Learn Mahjong, Mini-games, Play Online.

**Fairness**: purchases never raise rating; cosmetics never affect play. American rules are JongClub's own card,
not NMJL. UAE / Dubai is a configurable profile, never "the official UAE rules".

**Design bar** (the owner checks this closely):
- Premium materials, engraving, layered depth, studio lighting and shadows wherever tiles or racks appear.
  Showcases use varied tiles, never repeats.
- Icons on every option; nothing overlapping on phone; round icon buttons use drawn icons, never text glyphs.
- One gold rule under headings. Fonts: Cinzel for short display words and numbers, Cormorant Garamond 600 for
  longer headings, Bodoni Moda italics for prose; not all caps everywhere.
- One style guide for game and website: the game palette (gold `#c9a56b` family, ivory, muted text) wins; CSS in
  shared files under `design/`, not in the page; similar elements exist once.
- Shared lux card style (`src/ui/luxCard.ts`) across menus; no filigree corners. Learn icons: no rings, drawn large.
- Leave out mockup elements with nothing real behind them, and say so.
- **Tile clarity** is the owner's strongest feeling: tiles crisp, large, legible and truly white (Classic Ivory is
  pure white) at any zoom, on iPad and phone; at least 1.5 texels per screen pixel on iPad; 2D tile floor
  `--tile-min` 36px (30px on phones). Never duplicate full-detail face textures per view (it froze iPads); faces
  are drawn once and cached (`faceStore.ts`). Website and game use the exact same tile designs, realistic
  proportions, never squished.
- Characters: slim proportions, never round and puffy. The owner rejected AI image-to-3D models ("looks bad").
- Show before/after screenshots for any visual change, and be honest about limits.

**Working style**: the owner drops a request and returns later. Lead replies with the result, keep them short,
and ask only when a choice changes the goal or can't be undone. Merging needs the owner's direct OK.

## 7. Open work and open decisions (as of 2026-12-22)

1. **Realistic cast** (PR #74 merged and live 2026-12-18; hair and glasses pass 2026-12-22): the five regulars
   (Mei, Rex, Hiro, Lucky, Amara) as Blender-built realistic busts (`scripts/blender/characters/`, models in
   `public/models/cast/*.gltf.json` + `manifest.json`, loader `src/render/castModel.ts`). The owner's "hair and eye
   glasses still look weird" (2026-12-18) was answered on 2026-12-22: glasses a fifth smaller with clear lenses,
   new hair pieces using the assets' own strand textures, knit collar gaps closed. Left for later: brows and
   lashes read as hard dark lines in the game (alpha test), fringe tips are a little jagged up close, Rex's
   parting shows a pale scalp line, faces are similar, no skeleton animation, seat-plate portraits and website
   still use the painted stylised cast. Rebuild needs MakeHuman CC0 data (about 1.6 GB, not in git; sources in
   `scripts/blender/characters/README.md`; use CC0 packs only) and Blender `bpy` 5.3 from pip.
2. **Blender table and rooms** (PR #79, merged 2026-12-22): the owner approved the look on 2026-12-18 ("The lights
   and all are a lot better with Blender"). Table mesh `scripts/blender/table_model.py` (packed into
   `src/render/tableMesh.gen.ts`); all twelve rooms in `scripts/blender/rooms.py` on the kit in `room_kit.py`, baked by
   `room_build.py bake ROOM OUT 4096 40` (11 to 17 minutes a room on 4 CPUs) into `public/rooms/<id>.*`; game loader
   `src/render/bakedRoom.ts` (ids in `BAKED_ROOMS`), painted room as fallback. Deploy folder needs `rooms/`.
   Polish round (2026-12-22): Modern Luxury, Tokyo, Kyoto, Al Fahidi Majlis, HK Teahouse and Tokyo Janso relit and
   dressed (glowing paper screens and paper lamps, Sadu hangings, carved gypsum lattice, lettered menu slips and a
   results board), real panelled doors behind the player in Private Club, Imperial, Taipei and Shanghai, day-room floors toned down (`DAY_FLOOR` in `room.ts`), room meshes shipped as
   `<id>.mesh.json` instead of `.bin` so visitors on the public claude.ai link get them too, and the Atelier and
   profile show photographs of the real rooms (`rooms/<id>-view.webp`, taken by `perf/room-view.cjs`, shown by
   `src/render/roomArt.ts`). Sign and textile pictures are drawn by `scripts/blender/art/make_signs.py` and
   `make_sadu.py`. **`index.html` and `rooms/` must be deployed together**: an older page looks for `.bin` files.
   Left: (a) frame rate and atlas memory were only checked in software rendering (draw calls match the painted
   rooms; phones and tablets load the 2k atlas): confirm on a real iPad and phone.
   After any bake run `scripts/blender/fill_overlaps.py ROOM`: it mends the small black squares Cycles leaves where
   two faces share a plane (a rail crossing a post), without a re-bake.
   Live sites: beta and prod have the rooms of PR #79 since 2026-12-22 17:07 UTC; the polish round goes out with the
   next deploy from main.
3. **Visual upscale** (owner's go-ahead 2026-12-24; plan: https://claude.ai/artifact/AzYHgZkj3Ghqzki9uoq65m): every
   tile set, room and area to a new standard, one stage at a time. `docs/visual-standard.md` says how it is built, its
   limits and how to measure them. **Stage 1**, the pilot (Classic Ivory and the Private Club), was approved on
   2026-12-25 and is live. **Stage 2**, the table (the other 21 tile sets, 18 tables, 8 racks, dice and small pieces,
   the cubes of Mahjong Dimensions), waits for the owner's look. **Stage 3**, rooms and people: an Indian room first
   (the owner has yet to choose which), then the other eleven with their floors, rugs and side tables, whose light is
   baked onto them. **Stage 4**: menus, World Tour, lessons, mini-games, effects, shop and website. The frame rate on a
   real iPad and phone is still unmeasured: open the page with `#speed` at the end of its address.
4. **Website**: PR #91 (31 December 2026) puts real 3D scenes from the game in place of the paintings, films all
   thirteen rooms, the lesson, the Club and a hand again, and adds the Jaipur Haveli. Once the owner has merged it, the
   Chacklate project has to redeploy chacklate.com/jongclub. How each picture and film is made stands at the head of its
   file in `website/tools/`. When a room changes in the game, film it again: `website/tools/cine/rooms.sh WORKDIR ROOM`.
5. **Branch `claude/preview-sfx-sidecar`**: already in main since 2026-12-17; can be deleted with the owner's OK.
6. **Go-live items the owner still owes**: payment provider (Razorpay / Play / App Store), ad network, email
   provider, Google OAuth web client ID, Apple Services ID, and hosting for the Node club server (`server/`, not
   deployed: accounts, leaderboards and email sign-in are per device until then; Google/Apple sign-in are demo).
7. **Smaller follow-ups**: game CSS defines about 787 selectors twice; `website/refs` (about 30 MB of owner
   references) left in place; open rule `[reading]`s listed in `docs/variants/`; Big Cards have no JongBot target kit.

## 8. Secrets and accounts the owner must supply in ChatGPT

Names only. Put values in the Codex environment's **Secrets** (setup-script only) or **Environment variables**
(available to the agent). Never commit them. Keys pasted in earlier chats are exposed and must be rotated.

| Name | What for |
| --- | --- |
| `CLOUDFLARE_API_TOKEN` (preferred, scoped Workers + Pages Edit) or `CLOUDFLARE_API_KEY` + `CLOUDFLARE_EMAIL` | Pages and Worker deploys |
| `CLOUDFLARE_ACCOUNT_ID` | Pages and Worker deploys (from the Cloudflare dashboard) |
| `ADMIN_KEY` | Already set as a Worker secret; only needed to read `/rt/reports` |
| `GEMINI_API_KEY` | Ask Mei server side and `npm run i18n:review` |
| `TRIPO_API_KEY` (optional) | Tripo 3D API; its wallet had 0 credits in December |
| GitHub access | ChatGPT GitHub app on `luvkesh/JongClub` |

Accounts: Cloudflare (owner's account holding the `jongclub`, `jongclub-beta` Pages projects, `jongclub-live`
Worker and the chacklate.com zone), GitHub `luvkesh/JongClub` (private), and later the payment, ad, email and OAuth
providers listed above.

Network the agent needs: npm registry, GitHub, Cloudflare API (`api.cloudflare.com`), the live sites, and for the
cast rebuild `files.makehumancommunity.org` / `static.makehumancommunity.org` and PyPI (for `bpy`).

## 9. Connect this repo to ChatGPT (Codex with GPT-6.3 Astra)

GPT-6.3 Astra (released 2026-12-11) is available in ChatGPT, Codex and the API. Coding work on a repo runs in
**Codex**; the plain ChatGPT GitHub app is read-only.

1. **Connect GitHub**: in ChatGPT go to Settings > Plugins > GitHub, sign in to GitHub and install the ChatGPT
   app. Select `luvkesh/JongClub` (private repos only show once selected; check
   https://github.com/apps/chatgpt-codex-connector/installations/select_target). Repos can take about 5 minutes to appear.
2. **Create an environment**: open https://chatgpt.com/codex/settings/environments, create one for
   `luvkesh/JongClub`. Under "Set package versions" pick Node 22 (and Python 3.11+ for the website build).
   Setup script:
   ```bash
   npm ci
   pip install pillow numpy   # website build and image tools
   # optional, Blender work only: pip install bpy==5.3.*
   ```
   Add the secrets from section 8. Turn on agent internet access (limited, with the hosts in section 8) if the agent
   should deploy or rebuild models.
3. **Pick the model**: in the Codex app use the model picker (CLI: `/model`) and choose GPT-6.3 Astra. If it says
   "not supported with a ChatGPT account", update the app or CLI (0.177.1 or later) and check the workspace's model
   permissions; this was a known issue in December 2026.
4. **Start**: in ChatGPT choose Work in > Cloud, pick the JongClub environment, and give a task, for example
   "Read AGENTS.md and HANDOFF.md section 7, then fix the realistic cast's hair and glasses on branch
   claude/project-thread-j5t18f". Codex reads `AGENTS.md` automatically and can open a pull request when done.

Shared-folder material that is **not** in git (previews, deploy folders, the owner's uploaded rulebook PDF and
reference images) lives in the claude.ai project files; download what you need from there.
