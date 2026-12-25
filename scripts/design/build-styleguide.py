"""Builds design/index.html: the style guide as a page, drawn from the real files.

Usage: python3 scripts/design/build-styleguide.py

Every swatch, face, button, menu part and icon on the page comes from design/tokens.css,
design/fonts.css, design/components.css, design/ui.css and design/icons/, the same files the
game and the website use, so the page cannot drift from what ships. The roles and the parts are
shown in the dark and the light theme side by side (each panel is a data-theme island), and a
switch at the top turns the whole page. Open it straight from the repository (it links the CSS
beside it) or publish it with its files.
"""
import html, os, re

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
D = os.path.join(ROOT, "design")
tokens = open(os.path.join(D, "tokens.css")).read()


def group(title):
    """The tokens listed under a /* title */ comment in tokens.css, up to the next blank line."""
    m = re.search(r"/\* " + re.escape(title) + r"[^*]*\*/\n(.*?)\n\n", tokens, re.S)
    return re.findall(r"^\s*--([a-z0-9-]+):\s*([^;]+);", m.group(1), re.M) if m else []


def swatches(items):
    out = []
    for name, value in items:
        out.append(f'<li><span class="sw" style="background: var(--{name})"></span><code class="tn">--{name}</code><code>{html.escape(value.strip())}</code></li>')
    return '<ul class="swatches">' + "".join(out) + "</ul>"


def icon_svg(path):
    s = open(path).read()
    s = re.sub(r"<!--.*?-->", "", s, flags=re.S)
    s = re.sub(r"<metadata>.*?</metadata>", "", s, flags=re.S)
    s = re.sub(r'\s*class="[^"]*"', "", s)
    s = re.sub(r'\s(width|height)="24"', "", s)
    return re.sub(r"\s+", " ", s).strip()


icons = sorted(f[:-4] for f in os.listdir(os.path.join(D, "icons")) if f.endswith(".svg"))
icon_grid = "".join(f'<li><span class="ic">{icon_svg(os.path.join(D, "icons", n + ".svg"))}</span><code>{n}</code></li>' for n in icons)

FACES = [
    ("--display-title", "Cinzel", "Short display words in capitals: the wordmark, round names, table calls.", "East Round"),
    ("--display-clear", "Cormorant Garamond 600", "Headings and names in title case.", "Mei wins the hand"),
    ("--display-prose", "Bodoni Moda italic", "Italic and sentence-length display lines.", "One evening, all the way round the table."),
    ("--ui", "Jost", "Everything you read and press; tabular figures for scores.", "Draw a tile · 1,240 JP"),
    ("--figure", "Playfair Display", "Big display numerals on the website.", "31"),
    ("--script", "Pinyon Script", "The website's signature flourishes.", "Welcome to the club"),
]
faces = "".join(
    f'<li><p class="spec" style="font-family: var({t}){"; font-style: italic" if "prose" in t else ""}">{html.escape(sample)}</p>'
    f'<code class="tn">{t}</code> <span>{html.escape(face)}. {html.escape(job)}</span></li>' for t, face, job, sample in FACES)

def blocks():
    """tokens.css by block: the palette, the dark roles and the light roles."""
    css = re.sub(r"/\*.*?\*/", "", tokens, flags=re.S)
    return {re.sub(r"\s+", " ", m.group(1).strip()): m.group(2) for m in re.finditer(r"([^{}]+)\{([^{}]*)\}", css)}


B = blocks()
DARK, LIGHT = B[":root, [data-theme='dark']"], B["[data-theme='light']"]
COLOURISH = re.compile(r"^(#[0-9a-fA-F]{3,8}|rgba?\([^;]*\)|color-mix\([^;]*\)|var\(--[a-z0-9-]+\))$")


def decls(body):
    return [(n, v.strip()) for n, v in re.findall(r"^\s*--([a-z0-9-]+):\s*([^;]+);", body, re.M)]


colour = [(n, v) for n, v in decls(B[":root"]) if re.fullmatch(r"#[0-9a-fA-F]{6}", v)]
light_of = dict(decls(LIGHT))
roles = [(n, v, light_of.get(n, "")) for n, v in decls(DARK) if not n.endswith("-rgb") and COLOURISH.match(v)]


def role_rows():
    out = []
    for name, dark, light in roles:
        out.append(
            f'<tr><td><code class="tn">--{name}</code></td>'
            f'<td data-theme="dark"><span class="sw" style="background: var(--{name})"></span><code>{html.escape(dark)}</code></td>'
            f'<td data-theme="light"><span class="sw" style="background: var(--{name})"></span><code>{html.escape(light)}</code></td></tr>')
    return "".join(out)


def ico(name):
    return icon_svg(os.path.join(D, "icons", name + ".svg"))


def parts(theme):
    """The menu parts of ui.css, as the game puts them together, in one theme."""
    return f'''<section class="theme-panel" data-theme="{theme}">
    <p class="panel-name">{theme.title()}</p>
    <div class="page-head"><p class="eyebrow">Mahjong academy</p><h2>Learning path</h2></div>
    <p class="lede">Build your skills, one level at a time.</p>
    <div class="card">
      <p class="eyebrow">Placement</p><h3>Already play?</h3>
      <p class="muted">Ten quick questions, about two minutes.</p>
      <div class="btn-row"><button class="btn ghost">Not now</button><button class="btn primary">Begin</button></div>
    </div>
    <h4>Option cards: <code>.choice</code></h4>
    <div class="choice-grid">
      <button class="choice" aria-pressed="true"><span class="choice-ico">{ico("hand-helping")}</span><span class="choice-t">First time</span><span class="choice-d">Mei plays your first hand with you.</span></button>
      <button class="choice" aria-pressed="false"><span class="choice-ico">{ico("target")}</span><span class="choice-t">I know the basics</span><span class="choice-d">A 2-minute placement.</span></button>
    </div>
    <h4>Fields: <code>.field</code>, <code>.seg</code>, <code>.chip-btn</code></h4>
    <label class="field"><span>Language</span><select><option>English</option><option>हिन्दी</option></select></label>
    <div class="seg" role="group"><button class="on">Classic</button><button>Minimal</button><button>Cinematic</button></div>
    <div class="row"><button class="chip-btn on">All games</button><button class="chip-btn">Solo</button><button class="chip-btn">Match</button></div>
    <h4>Labels: <code>.chip</code></h4>
    <div class="row"><span class="chip">Gold</span><span class="chip jade">Free</span><span class="chip green">Playable</span><span class="chip red">Dealer</span><span class="chip blue">Rival</span><span class="chip amber">New</span><span class="chip rose">Flowers</span></div>
    <h4>Progress: <code>.meter</code>, <code>.steps</code></h4>
    <div class="meter" style="--p: 62%"><i></i></div>
    <ol class="steps"><li class="done"></li><li class="now"></li><li></li></ol>
    <h4>Buttons</h4>
    <div class="row"><button class="btn primary">Play now</button><button class="btn">Settings</button><button class="btn ghost">Not now</button><button class="icon-btn" aria-label="Settings">{ico("settings")}</button></div>
  </section>'''


page = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>JongClub Style Guide</title>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Bodoni+Moda:ital,opsz,wght@0,6..96,400..600;1,6..96,400..600&family=Jost:wght@400;500;600&family=Playfair+Display:wght@500;600&family=Pinyon+Script&display=swap">
<link rel="stylesheet" href="tokens.css">
<link rel="stylesheet" href="fonts.css">
<link rel="stylesheet" href="components.css">
<link rel="stylesheet" href="ui.css">
<style>
  /* the page's own layout only; everything it shows comes from the files above */
  html, body {{ height: auto; overflow: auto; }}
  body {{ margin: 0; background: var(--bg); color: var(--fg); font: 400 16px/1.55 var(--ui); }}
  main {{ max-width: 1120px; margin: 0 auto; padding: 48px 16px 96px; }}
  h1 {{ font: 600 clamp(34px, 5vw, 52px)/1.1 var(--display-title); letter-spacing: 0.06em; color: var(--gold-hi); margin: 0; }}
  h2 {{ font: 600 30px/1.2 var(--display-clear); margin: 56px 0 6px; }}
  h2 + p, .lede {{ color: var(--muted); max-width: 64ch; margin: 0 0 20px; }}
  .rule {{ height: 1px; width: 220px; background: linear-gradient(90deg, var(--gold), transparent); margin: 14px 0 22px; }}
  code {{ font: 12px/1.3 ui-monospace, Menlo, monospace; color: var(--faint); }}
  ul {{ list-style: none; margin: 0; padding: 0; }}
  .swatches {{ display: grid; grid-template-columns: repeat(auto-fill, minmax(200px, 1fr)); gap: 12px; }}
  .swatches li {{ display: grid; grid-template-columns: 44px 1fr; gap: 2px 12px; align-items: center; padding: 10px; border: 1px solid var(--line-soft); border-radius: var(--r); background: var(--panel-solid); }}
  .sw {{ grid-row: span 2; width: 44px; height: 44px; border-radius: 50%; border: 1px solid var(--line); }}
  .tn {{ color: var(--gold-hi); font-size: 13px; }}
  .faces li {{ padding: 18px 0; border-bottom: 1px solid var(--line-soft); }}
  .faces span {{ color: var(--muted); }}
  .spec {{ margin: 0 0 6px; font-size: 34px; line-height: 1.2; }}
  .row {{ display: flex; flex-wrap: wrap; gap: 14px; align-items: center; margin: 12px 0; }}
  .site {{ --btn-radius: 999px; --btn-h: 54px; --btn-pad: 34px; --btn-track: 0.18em; --btn-weight: 600; }}
  .icons {{ display: grid; grid-template-columns: repeat(auto-fill, minmax(112px, 1fr)); gap: 10px; }}
  .icons li {{ display: grid; justify-items: center; gap: 6px; padding: 14px 6px; border: 1px solid var(--line-soft); border-radius: var(--r); color: var(--gold-hi); }}
  .ic svg {{ width: 28px; height: 28px; stroke-width: var(--icon-stroke); display: block; }}
  .icons code {{ font-size: 11px; text-align: center; word-break: break-all; }}
  .icon-btn svg {{ width: 20px; height: 20px; stroke-width: var(--icon-stroke); }}
  .look {{ position: sticky; top: 0; z-index: 5; display: flex; justify-content: flex-end; padding: 10px 16px; background: var(--panel); backdrop-filter: blur(8px); border-bottom: 1px solid var(--line-soft); }}
  .look .seg {{ width: 220px; }}
  table.roles {{ width: 100%; border-collapse: separate; border-spacing: 0 6px; }}
  table.roles th {{ text-align: left; font: 500 12px var(--ui); letter-spacing: 0.14em; text-transform: uppercase; color: var(--muted); padding: 0 12px; }}
  table.roles td {{ padding: 8px 12px; background: var(--panel-solid); vertical-align: middle; }}
  table.roles td:first-child {{ border-radius: var(--r) 0 0 var(--r); }}
  table.roles td:last-child {{ border-radius: 0 var(--r) var(--r) 0; }}
  table.roles td[data-theme] {{ background: var(--bg); }}
  table.roles td[data-theme] .sw {{ display: inline-block; width: 28px; height: 28px; vertical-align: middle; margin-inline-end: 10px; }}
  table.roles td[data-theme] code {{ color: var(--muted); }}
  .pair {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(min(460px, 100%), 1fr)); gap: 16px; }}
  .theme-panel {{ display: grid; gap: 14px; align-content: start; padding: 22px; border-radius: var(--r-lg); background: var(--bg); border: 1px solid var(--line); }}
  .theme-panel h4 {{ margin: 10px 0 0; font: 500 13px var(--ui); color: var(--muted); }}
  .theme-panel .panel-name {{ margin: 0; font: 500 12px var(--ui); letter-spacing: 0.2em; text-transform: uppercase; color: var(--gold); }}
  .theme-panel .card {{ padding: 18px; }}
  .theme-panel .field {{ display: grid; gap: 6px; }}
</style>
</head>
<body>
<div class="look"><div class="seg" role="group" aria-label="Theme"><button class="on" data-set="dark">Dark</button><button data-set="light">Light</button></div></div>
<main>
  <h1>JongClub Style Guide</h1>
  <div class="rule"></div>
  <p class="lede">One source for the game and the website. Every colour, face, control and icon below is read from <code>design/</code>, the same files both products load. Change a token there and both change. Rules for use are in <code>design/README.md</code>.</p>

  <h2>Two themes</h2>
  <p>Dark: lacquer black-green, gold fittings, ivory type, jade felt. Light: ivory paper and porcelain, bronze fittings, jade-ink type. The game follows the player's choice in Settings (Match my device by default); the website is always dark. The switch above turns this page.</p>

  <h2>Palette</h2>
  <p>Fixed materials, the same in both themes: gold metal and foil, ivory, lacquer, tiles, felt, wood, seals, and the website's emerald rooms. For a see-through tint use the channel token: <code>rgb(var(--gold-rgb) / 0.24)</code>.</p>
  {swatches(colour)}

  <h2>Roles</h2>
  <p>What a colour is for, with its value in each theme. Words, panels, lines and shadows always use these, so they follow the theme; an element with <code>data-theme</code> keeps one theme inside the other.</p>
  <table class="roles"><thead><tr><th>Role</th><th>Dark</th><th>Light</th></tr></thead><tbody>{role_rows()}</tbody></table>

  <h2>Menu parts</h2>
  <p>The parts in <code>design/ui.css</code> that every game menu is built from, in both themes.</p>
  <div class="pair">{parts("dark")}{parts("light")}</div>

  <h2>Type</h2>
  <p>Six faces, each with one job. Chinese, Japanese, Arabic and Hindi fall through to each system's serif.</p>
  <ul class="faces">{faces}</ul>

  <h2>Buttons</h2>
  <p><code>.btn</code>, <code>.btn.primary</code> (one per view) and <code>.btn.ghost</code>, in the game's size. The website sets the same component as pills through its parameters.</p>
  <div class="row"><button class="btn primary">Play now</button><button class="btn">Settings</button><button class="btn ghost">Not now</button><button class="btn sm">Small</button><button class="btn lg primary">Large</button><button class="btn" disabled>Disabled</button></div>
  <div class="row site"><a class="btn primary" href="#">Sit at the table</a><a class="btn ghost" href="#">Try a hand</a></div>

  <h2>Round icon buttons</h2>
  <p><code>.icon-btn</code>: a 40px lacquer disc with a gold line icon, for tools in a bar.</p>
  <div class="row"><button class="icon-btn" aria-label="Music">{icon_svg(os.path.join(D, "icons", "music.svg"))}</button><button class="icon-btn" aria-label="Settings">{icon_svg(os.path.join(D, "icons", "settings.svg"))}</button><button class="icon-btn" aria-label="Close">{icon_svg(os.path.join(D, "icons", "close.svg"))}</button></div>

  <h2>Icons</h2>
  <p>{len(icons)} line icons on a 24px grid, one stroke weight (<code>--icon-stroke</code>), drawn in the current colour. The game calls them by name through <code>src/ui/icons.ts</code>; the website inlines them at build time.</p>
  <ul class="icons">{icon_grid}</ul>
</main>
<script>
  for (const b of document.querySelectorAll('.look [data-set]')) b.addEventListener('click', () => {{
    document.documentElement.dataset.theme = b.dataset.set;
    for (const o of document.querySelectorAll('.look [data-set]')) o.classList.toggle('on', o === b);
  }});
</script>
</body>
</html>
"""
open(os.path.join(D, "index.html"), "w").write(page)
print("wrote design/index.html", len(page) // 1024, "KB,", len(icons), "icons,", len(colour), "palette colours,", len(roles), "roles")
