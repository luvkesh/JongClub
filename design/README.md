# JongClub style guide

One source for the look of the game and the website. Both products load these files;
nothing here is copied into either of them by hand.

| File | What it holds | Who loads it |
| --- | --- | --- |
| `tokens.css` | Colour (both themes), type, spacing, shape, depth and motion tokens | game (`src/style.css`), website (`website/src/build.py` → `website/site.css`) |
| `fonts.css`, `fonts/` | The embedded faces (Cinzel, Cormorant Garamond) and the macron fix for Jost | game, website (fonts published beside the page) |
| `components.css` | Shared controls: `.btn`, `.btn.primary`, `.btn.ghost`, `.icon-btn` | game, website |
| `ui.css` | The game's menu parts: page heads, cards, option cards, fields, chips, steps | game only (the website has its own `.card`) |
| `icons/` | Every line icon, once, as a 24px SVG | game (`src/ui/icons.ts`), website (`{{ICON:name}}` in the template) |
| `index.html` | The style guide as a page, built from the files above | open it in a browser |

Rebuild the page after any change here: `python3 scripts/design/build-styleguide.py`.

## Light and dark

The game has two themes, made from the same tokens; the website shows the dark one only.

- **Dark** (the default): lacquer black-green, gold fittings, ivory type, jade felt.
- **Light**: ivory paper and porcelain panels, bronze fittings, jade-ink type.

The player picks in Settings > General > Look: **Match my device** (the default: it follows the
phone or computer, which often turns dark at night), Light or Dark. `src/ui/theme.ts` keeps the
choice (`jongclub.theme.v1`, absent means Match my device) and sets `<html data-theme>`;
`index.html` makes the same choice before the first paint, so nobody sees a flash of the other
theme. A new player meets the same choice in the first-visit welcome (`src/ui/welcome.ts`).

### How the tokens are built

`tokens.css` has four blocks, in this order:

1. **Palette** (`:root`): fixed materials that look the same in both themes. Gold metal and foil
   (`--metal-50` … `--metal-900`, `--metal-face`, `--metal-shine`), `--gold-ink` (words printed
   on gold), ivory and paper, lacquer and ink, tiles (`--tile-*`), felt (`--baize`), wood, the
   red seal, the alert dot, and the website's emerald rooms.
2. **Roles, dark** (`:root, [data-theme='dark']`): what a colour is for. Page and panels (`--bg`,
   `--panel`, `--surface`, `--raised`, `--sunken`, `--glass`), words (`--fg`, `--fg-strong`,
   `--muted`, `--faint`), the gold and jade inks (`--gold`, `--gold-hi`, `--gold-lo`, `--jade`),
   status (`--up`, `--down`, `--warn`), label hues (`--blue`, `--red`, `--green`, `--rose`,
   `--amber`, `--bronze`, `--silver`), lines, depth (`--shade-rgb`, `--hi`, `--shadow-1`), and
   control fills (`--btn-bg`, `--control-bg`, `--field-bg`, `--choice-bg`).
3. **Roles, light** (`[data-theme='light']`): every role again, with its light value.
4. **Shades** (`:root, [data-theme]`): `--shade-5` … `--shade-100`, a shadow at that strength,
   worked out per theme from `--shade-rgb` and `--shade-k` (warm and softer in light).

Each `-rgb` token is the same colour as its name without `-rgb`, as three channels, for tints:
`rgb(var(--gold-rgb) / 0.24)`.

### The rules for colour

- **Colour only from tokens.** Write `var(--gold)`, never `#c9a56b`. `test/themes.test.ts` fails
  on any colour written straight onto a CSS property in the game.
- **Roles for anything that should follow the theme**, which is nearly everything: words, panels,
  lines, shadows, hover tints. A new role goes in both theme blocks (`test/design.test.ts` checks
  that the two declare the same names).
- **Materials stay materials.** A colour that is a physical thing (a printed card ink, a dice pip,
  a brand's sign-in button) is written once as a custom property with a name, in the palette when
  shared or at the top of its own component when not:
  `.small-card { --cc-print: #2b1d10; }` then `color: var(--cc-print)`. That is the only place a
  colour value may appear outside `tokens.css`.
- **Islands.** Words that sit on a dark picture keep the dark theme in a light page: give the
  element `data-theme="dark"`. Every role is declared again on it, so everything inside reads
  as dark (`ui.css` also resets `color`). Islands today: the Home hero and its links over the
  3D room, the Profile hero painting, the season hero, Mei's felt trays in lessons, lesson demo
  frames and board diagrams, the rule book's felt, the daily puzzle's emerald card, the club
  tooltip. The rest of a screen, top bar and tab bar included, follows the theme.
- `python3 scripts/design/fold-colours.py --check` finds website colours that repeat a token.

## The rules for everything else

These are the user's design bar for JongClub, and they apply to both products.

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
  as separate pictures of a different design. Tiles stay crisp and white in both themes.
- **Leave out mock-up elements with nothing real behind them.**
- **Nothing overlaps on a phone.** Run `npm run check:layout` before publishing the game
  (`LAYOUT_THEME=dark` for the dark theme, `LAYOUT_LANG=ar` and so on for other languages).

## Components

In `components.css` (game and website):

- `.btn` lacquer with ivory capitals, the everyday action. `.btn.primary` the gold metal button,
  one per view. `.btn.ghost` a gold hairline, the quiet second choice. `.lg` and `.sm` sizes.
  Each product may set `--btn-h`, `--btn-pad`, `--btn-radius`, `--btn-track` and `--btn-weight`
  on its own pages (the website's buttons are pills); it never writes a second button.
- `.icon-btn` a 40px disc with a gold line icon, for tools in a bar.

In `ui.css` (game):

- **Pages:** `.page`, `.page-head` (eyebrow, heading, the gold rule), `.lede`, `.section`,
  `.section-head`, `.eyebrow`.
- **Cards:** `.card`, a panel with an engraved inner rule; `.card > .card-close`.
- **Option cards:** `.choice-grid` of `button.choice`, each with `.choice-ico`, `.choice-t`,
  `.choice-d` and an optional `.choice-art`; the chosen one has `aria-pressed="true"` (or
  `.on`) and shows a gold tick. Used by the Look setting and the welcome.
- **Fields:** `.field` (label above a control), `select`, `.code-input`, range sliders,
  `.seg` (a segmented choice), `.chip-btn` (a toggle chip).
- **Labels:** `.chip`, with hues `.jade`, `.green`, `.red`, `.blue`, `.amber`, `.rose`; `.stat`
  (a small key and a value).
- **Progress:** `.meter > i` (set `--p` to the fraction), `.steps > li.done / li.now` (the dots of
  a short sequence).

## Keeping one copy

- Website CSS lives in `website/src/css/site.css` and `website/src/parts/*.css`; the page itself
  carries none. The build writes `website/site.css` (tokens, fonts, components, site, parts).
- Pictures, sounds and films are kept once. Mei's Atelier lines on the website are written at
  build time from the game's recordings; the crest and marks are copied from `brand/`.
  Files the build writes are listed in `.gitignore`.
- To check a refactor changed nothing on screen, compare computed styles before and after:
  `node scripts/design/style-snapshot.mjs` (see the file for how; `THEME=light` for the light theme).

## Licences

Cinzel and Cormorant Garamond: SIL Open Font License 1.1 (`fonts/*-OFL.txt`). Icons: the JongClub
drawings are the project's own; the rest are Lucide, ISC licence (`icons/LICENSE-lucide`).
