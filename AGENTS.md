# AGENTS.md: JongClub

JongClub is a premium 3D Mahjong club in the browser (Vite + TypeScript + Three.js), plus its
marketing website in `website/`. The full background, open work and the owner's rules are in
`HANDOFF.md`; read the section you need rather than all of it.

## Commands

- Install: `npm ci` (Node 22; the repo was last built on v22.23.5).
- Type check: `npm run typecheck`
- Tests: `npm test` (vitest, about 1,100 tests; a full run takes several minutes). While fixing, run only the failing files: `npx vitest run test/<file>.test.ts`.
- Dev server: `npm run dev`
- Layout check before any UI change ships: start vite on port 5311 (`npx vite --port 5311`), then `npm run check:layout`. It fails on card overflow, clipped button text or sideways scroll at desktop, iPad and phone sizes.
- Production build for the live site: `npm run build:artifact` (writes `dist-artifact/`; see HANDOFF.md "Deploy the game").
- Website build: `python3 website/src/build.py`; its checks, films and pictures: `website/README.md`.

## You may, without asking

- Edit code, add tests, run any command above, create branches, push them and open pull requests.
- Deploy to the beta site only (`jongclub-beta`, branch `beta`).

## Ask the owner first

- Merging any pull request into `main`.
- Deploying to production (`jongclub` Pages project, jongclub.chacklate.com: public, used by real players).
- Anything that touches chacklate.com: the website is deployed by a separate Chacklate project. Never upload only `/jongclub` to the `chacklate` Pages project; an upload replaces the whole site.
- Spending money or credits on any outside service.

## Never

- Commit, print or paste secret values (API keys, tokens). They live only in the environment's secrets. See HANDOFF.md "Secrets and accounts".
- Skip or delete tests to get green.
- Use Git LFS, or commit single files over 50 MB (Mei's narration is already split into `src/audio/narration.gen.<n>.ts` parts for this reason).

## Where things are

- Rules engine: `src/engine/` (rule profiles in `src/engine/rules/`, India Rules in `india*.ts`). Rule specs: `docs/variants/`.
- AI and JongBot advice: `src/ai/`.
- 3D table, tiles, rooms, figures: `src/render/` (`table3d.ts` is the table).
- Screens and UI: `src/ui/` (screens in `src/ui/screens/`, match table in `match.ts`/`match.css`).
- UI text: always through `tr()`/`trn()` from `src/i18n`; every new string needs all six dictionaries (en, zh-Hans, zh-Hant, ja, ar, hi) or `test/i18n.test.ts` fails. Lessons and Mei's lines stay English.
- Shared design tokens and icons for game and website: `design/` (read `design/README.md` before styling).
- Online play relay (Cloudflare Worker + Durable Object): `server/edge/`. Older Node club server (not deployed): `server/`.
- Website: `website/` (source in `website/src/`, render tools in `website/tools/`).
- Blender pipelines: `scripts/blender/` (tiles in main; table/rooms and realistic cast are on open branches, see HANDOFF.md section 7).
- Playwright QA and render harnesses: `perf/`, `scripts/qa/`.

## Done means

A change is done when type check and the affected tests pass, the layout check passes for UI changes, and
you have looked at the result in a browser at phone, iPad and desktop sizes (screenshots in the PR for
anything visual). Owner's design bar and game rules: HANDOFF.md "Standing rules".
