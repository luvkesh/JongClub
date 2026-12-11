# JongClub style guide

One source for the look of the game and the website. Both products load these files;
nothing here is copied into either of them by hand.

| File | What it holds | Who loads it |
| --- | --- | --- |
| `tokens.css` | Colour, type, spacing, shape, depth and motion tokens | game (`src/style.css`), website (`website/src/build.py` → `website/site.css`) |
| `fonts.css`, `fonts/` | The embedded faces (Cinzel, Cormorant Garamond) and the macron fix for Jost | game, website (fonts published beside the page) |
| `components.css` | Shared controls: `.btn`, `.btn.primary`, `.btn.ghost`, `.icon-btn` | game, website |
| `icons/` | Every line icon, once, as a 24px SVG | game (`src/ui/icons.ts`), website (`{{ICON:name}}` in the template) |
| `index.html` | The style guide as a page, built from the files above | open it in a browser |

Rebuild the page after any change here: `python3 scripts/design/build-styleguide.py`.

## The rules

These are the user's design bar for JongClub, and they apply to both products.

- **One dark look.** Lacquer black-green, gold fittings, ivory type, jade felt; the website's
  sections are emerald rooms lit by lanterns. No light mode.
- **Colour only from tokens.** Write `var(--gold)`, never `#c9a56b`. For a see-through tint use
  the channel token: `rgb(var(--gold-rgb) / 0.24)`. A new colour is a new token here, with a
  reason. `python3 scripts/design/fold-colours.py --check` finds values that repeat a token.
  Gradient stops that are meant to differ (metal sheens, lantern light) may stay as values.
- **The game's palette is the palette** (the user's choice, 2026-12-04): the website's gold,
  ivory, muted text and italic face follow the game's.
- **Type, one job per face:**
  - `--display-title` Cinzel: short display words in capitals (wordmark, round names, table calls).
  - `--display-clear` Cormorant Garamond at 600: headings and names in title case.
  - `--display-prose` Bodoni Moda italic: italic and sentence-length display lines.
  - `--ui` Jost: everything you read and press; tabular figures for scores.
  - `--figure` Playfair Display: big display numerals on the website.
  - `--script` Pinyon Script: the website's signature flourishes.
  Not all capitals everywhere. Chinese, Japanese, Arabic and Hindi fall through to each
  system's serif (`--script-serif`); the website sets its Noto faces per language.
- **A single gold rule under headings.**
- **Icons:** an icon on every option; round icon buttons use drawn icons from `icons/`, never
  text glyphs. One stroke weight, `--icon-stroke`. Name files in kebab-case; the game may call
  them in camelCase (`chevronDown` finds `chevron-down.svg`). Before adding an icon, look for one
  that already means the same thing.
- **Premium materials:** engraving, layered depth, studio lighting and shadows wherever tiles or
  racks appear. Tiles are drawn by the game's renderer for both products (`src/render/`), never
  as separate pictures of a different design.
- **Leave out mock-up elements with nothing real behind them.**
- **Nothing overlaps on a phone.** Run `npm run check:layout` before publishing the game.

## Components

- `.btn` lacquer with ivory capitals, the everyday action. `.btn.primary` the gold metal button,
  one per view. `.btn.ghost` a gold hairline, the quiet second choice. `.lg` and `.sm` sizes.
  Each product may set `--btn-h`, `--btn-pad`, `--btn-radius`, `--btn-track` and `--btn-weight`
  on its own pages (the website's buttons are pills); it never writes a second button.
- `.icon-btn` a 40px lacquer disc with a gold line icon, for tools in a bar.

## Keeping one copy

- Website CSS lives in `website/src/css/site.css` and `website/src/parts/*.css`; the page itself
  carries none. The build writes `website/site.css` (tokens, fonts, components, site, parts).
- Pictures, sounds and films are kept once. Mei's Atelier lines on the website are written at
  build time from the game's recordings; the crest and marks are copied from `brand/`.
  Files the build writes are listed in `.gitignore`.
- To check a refactor changed nothing on screen, compare computed styles before and after:
  `node scripts/design/style-snapshot.mjs` (see the file for how).

## Licences

Cinzel and Cormorant Garamond: SIL Open Font License 1.1 (`fonts/*-OFL.txt`). Icons: the JongClub
drawings are the project's own; the rest are Lucide, ISC licence (`icons/LICENSE-lucide`).
