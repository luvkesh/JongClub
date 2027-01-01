"""Builds website/index.html and website/site.css.

Usage: python3 website/src/build.py            (with node and `npm ci`, it bundles the live 3D parts anew)
What to put on a server: exactly the files that `python3 website/tools/files.py` lists. They are index.html, site.css,
privacy.html, terms.html and parts of the folders assets, cast, fonts, minigames, rooms, share, tour and video.

The page is eight pictures with a few words on each (the owner's choice, 31 December 2026: no story, just the game).
  src/index.template.html   the page; {{NAMES}} are filled in here
  src/css/site.css          its look, on top of the shared style guide (design/: tokens, fonts, components)
  src/parts/*.js            its scripts, in the order of their names
  src/live/                 the live 3D parts (tools/live.mjs bundles them into assets/live/live.js)
  src/tour.json             what Mei says about each picture (tools/voice.py records it)
  src/names.json            what the game calls its tile sets and rooms; src/stages.json how each tile set is shown
  src/i18n/                 the other five languages (the English text is the key)
Icons come from the style guide (design/icons: JongClub drawings and Lucide, ISC), inlined at build time.
"""
import base64, hashlib, html, json, os, re, shutil, subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
SITE = os.path.normpath(os.path.join(HERE, ".."))
ROOT = os.path.normpath(os.path.join(SITE, ".."))
BRAND = os.path.join(ROOT, "brand")
DESIGN = os.path.join(ROOT, "design")
GAME = "https://claude.ai/artifact/VN7r7NMHe5kzcG5jzaDr3g"
# The parent company's legal name (the user's word on 2026-12-04: "Chacklate LLP across all websites and games").
COMPANY = "Chacklate LLP"
esc = html.escape
read = lambda *p: open(os.path.join(*p), encoding="utf-8").read()


def icon(name):
    # one icon set for the game and the website: the style guide's design/icons (see design/README.md, Icons)
    s = re.sub(r"<!--.*?-->|<metadata>.*?</metadata>", "", read(DESIGN, "icons", name + ".svg"), flags=re.S)
    # files that went through the shared folder carry provenance metadata; the page does not need it
    s = re.sub(r'\s+xmlns:c2pa="[^"]*"|\s*class="[^"]*"|\s(?:width|height)="24"', "", s)
    return re.sub(r"\s+", " ", s).replace("> <", "><").strip().replace("<svg ", '<svg aria-hidden="true" ', 1)


def data_uri(path, mime):
    data = open(path, "rb").read()
    if data[:8] == b"\x89PNG\r\n\x1a\n":
        # keep only the chunks a browser draws from: files that went through the shared folder carry
        # several KB of provenance metadata (a caBX chunk) that the page does not need
        out, i = [data[:8]], 8
        while i + 8 <= len(data):
            n = int.from_bytes(data[i:i + 4], "big"); kind = data[i + 4:i + 8]
            if kind in (b"IHDR", b"PLTE", b"tRNS", b"IDAT", b"IEND", b"gAMA", b"sRGB", b"cHRM", b"iCCP"):
                out.append(data[i:i + 12 + n])
            i += 12 + n
        data = b"".join(out)
    return f"data:{mime};base64," + base64.b64encode(data).decode()


def v(rel):
    """A file's address with a few letters of its own contents in it: the live site lets browsers keep files for hours, and a
    page that was just put up must never be drawn with yesterday's style sheet or film."""
    p = os.path.join(SITE, rel)
    if not os.path.exists(p):
        MISSING.append(rel)
        return rel
    return rel + "?v=" + hashlib.sha256(open(p, "rb").read()).hexdigest()[:8]


MISSING = []

# ---- files the page needs from the rest of the repository
os.makedirs(os.path.join(SITE, "assets"), exist_ok=True)
strip = lambda b: re.sub(rb"<metadata>.*?</metadata>", b"", b, flags=re.S)
for src, dst in [("png/jongclub-crest-1024.webp", "crest-1024.webp"), ("png/jongclub-crest-256.webp", "crest-256.webp"), ("jongclub-wordmark-embossed.svg", "wordmark.svg"),
                 # the studio's logo (brand/chacklate, as chacklate.com shows it), gold foil lettering for the dark page
                 ("chacklate/chacklate-logo-dark-bg.svg", "chacklate-logo.svg")]:
    data = open(os.path.join(BRAND, src), "rb").read()
    open(os.path.join(SITE, "assets", dst), "wb").write(strip(data) if dst.endswith(".svg") else data)
# the live parts draw the game's own carved tiles on its own cloth: the same maps, copied from public/
TABLE = re.search(r"const TABLE = '([\w-]+)'", read(HERE, "live", "lesson.ts")).group(1)
for d, keep in [("tilesets/carved", None), ("tilesets/carved/backs", None), ("tables", (f"{TABLE}.webp", f"{TABLE}-inks.webp"))]:
    to = os.path.join(SITE, "assets", "live", d)
    os.makedirs(to, exist_ok=True)
    for f in os.listdir(os.path.join(ROOT, "public", d)):
        if os.path.isfile(os.path.join(ROOT, "public", d, f)) and (keep is None or f in keep):
            shutil.copyfile(os.path.join(ROOT, "public", d, f), os.path.join(to, f))
if shutil.which("node") and os.path.isdir(os.path.join(ROOT, "node_modules", "esbuild")):
    subprocess.run(["node", os.path.join(SITE, "tools", "live.mjs")], check=True, cwd=ROOT)
else:
    print("no esbuild here (npm ci): the live parts stay as they are in assets/live/live.js")

# ---- the stylesheet: the shared style guide first, then the page's own
sheet = "".join(f"/* {label} */\n{read(p).strip()}\n" for p, label in [
    (os.path.join(DESIGN, "tokens.css"), "design/tokens.css"), (os.path.join(DESIGN, "fonts.css"), "design/fonts.css"),
    (os.path.join(DESIGN, "components.css"), "design/components.css"), (os.path.join(HERE, "css", "site.css"), "website/src/css/site.css")])
sheet = re.sub(r"url\(\"(assets/[^\"?]+)\?v=\w+\"\)", lambda m: f'url("{v(m.group(1))}")', sheet)
open(os.path.join(SITE, "site.css"), "w").write(sheet)
os.makedirs(os.path.join(SITE, "fonts"), exist_ok=True)
for f in os.listdir(os.path.join(DESIGN, "fonts")):
    if f.endswith(".woff2"):
        shutil.copyfile(os.path.join(DESIGN, "fonts", f), os.path.join(SITE, "fonts", f))

# ---- the pictures
NAMES = json.load(open(os.path.join(HERE, "names.json"), encoding="utf-8"))
ROOMS, SETS = NAMES["rooms"], NAMES["tiles"]
# The rooms in the order the opening film goes through them (tools/cine/opening.txt), India first.
TOUR = [l.split()[0] for l in read(SITE, "tools", "cine", "opening.txt").splitlines() if l.strip() and not l.startswith("#")]
assert sorted(TOUR) == sorted(ROOMS), "the opening film goes through every room once"


def film(name, alt="", lazy=True, deck=False):
    """A film over its still. Upright and wide versions are different films, each with its own first frame as its still."""
    up, wide = f"video/{name}-up", f"video/{name}-wide"
    if deck:
        have = os.path.exists(os.path.join(SITE, f"{name}.mp4"))
        return (f'<div class="film" data-deck{f""" data-up="{v(name + ".mp4")}" """ if have else ""}><img src="{v(name + ".webp")}" alt="{esc(alt)}" width="1080" height="1740" loading="lazy">'
                f'<video muted loop playsinline preload="none" tabindex="-1" aria-hidden="true"></video></div>')
    has_wide = os.path.exists(os.path.join(SITE, wide + ".mp4"))
    # the film for every screen, a light one for slow lines, and a sharper one for large screens
    d = " ".join(f'data-{k}{kind}="{v(f"{at}{end}.mp4")}"' for k, at in (("up", up), ("wide", wide)) for kind, end in (("", ""), ("-light", "-720"), ("-big", "-1440"))
                 if os.path.exists(os.path.join(SITE, f"{at}{end}.mp4")))
    for k, f in (("rest", f"{up}-rest.webp"), ("rest-wide", f"{wide}-rest.webp")):
        if os.path.exists(os.path.join(SITE, f)):
            d += f' data-{k}="{v(f)}"'
    load = ' loading="lazy"' if lazy else ' fetchpriority="high"'
    pic = f'<img src="{v(up + ".webp")}" alt="{esc(alt)}" width="1080" height="1920"{load}>'
    if has_wide:
        pic = f'<picture><source media="(min-aspect-ratio: 1/1)" srcset="{v(wide + ".webp")}" width="1920" height="1080">{pic}</picture>'
    return f'<div class="film" {d}>{pic}<video muted loop playsinline preload="none" tabindex="-1" aria-hidden="true"></video></div>'


# the first picture is asked for before anything else: the upright one or the wide one, whichever this screen shows
wide_opening = os.path.exists(os.path.join(SITE, "video", "opening-wide.mp4"))
preload = f'<link rel="preload" as="image" href="{v("video/opening-up.webp")}"' + (
    f' media="(max-aspect-ratio: 1/1)">\n<link rel="preload" as="image" href="{v("video/opening-wide.webp")}" media="(min-aspect-ratio: 1/1)">' if wide_opening else ">")

FILMS = {
    "opening": film("opening", "A hand of mahjong in play: your own carved tiles stand before you, and friends sit round the table. The picture goes through all thirteen rooms.", lazy=False),
    "win": film("win", "A winning hand laid open in the Jaipur Haveli, in gold light, and the friend across the table smiles."),
    "last": film("last", "At sunset Mei sits across the table from you. The tiles are ready."),
    "club": film("club", "By the fire, one friend after another sits down across the table from you, each with a tile of their own set."),
}
ticks = "".join(f'<i data-room="{esc(ROOMS[r])}"></i>' for r in TOUR)
# (three rooms stand before the first, so the row shows something on both sides when it is opened there)
deck = "".join(f'<figure class="room"{" data-first" if r == TOUR[0] else ""}>{film(f"rooms/up-{r}", deck=True)}<figcaption>{esc(ROOMS[r])}</figcaption></figure>' for r in TOUR[-3:] + TOUR[:-3])

# ---- the tile sets: which face each shows on the turntable, and the colour of the light behind it (src/stages.json, in the order of the row)
STAGES = json.load(open(os.path.join(HERE, "stages.json")))
assert sorted(STAGES) == sorted(SETS), "every tile set has its stage"
chips = "".join(
    f'<button type="button" class="chip" role="radio" aria-checked="{"true" if i == 0 else "false"}" tabindex="{0 if i == 0 else -1}" aria-label="{esc(SETS[k])}" '
    f'data-name="{esc(SETS[k])}" data-set="{k}" data-sound="{s["sound"]}" data-kind="{s["kind"]}" data-wall="{s["wall"]}" data-glow="{s["glow"]}"><img src="{v(f"assets/sets/{k}.webp")}" alt="" width="168" height="210" loading="lazy"></button>'
    for i, (k, s) in enumerate(STAGES.items()))

# ---- the 31 rulesets as the game's catalogue lists them (src/club/catalogue.ts); India Rules leads.
# (flag, name, label, place among the six on the picture)
WAYS = [
    ("in", "India Rules", "The club’s main game · four rounds", 0),
    ("cn", "Chinese Classical", "Regional", None),
    ("hk", "Hong Kong", "Regional", 1),
    ("tw", "Taiwanese", "Regional · 16 tiles", 3),
    ("cn", "Chinese Official", "Formal · MCR", None),
    ("cn", "Sichuan", "Regional · Blood Battle", None),
    ("vn", "Vietnamese", "Regional", None),
    ("jp", "Riichi", "Formal", 2),
    ("jp", "Sanma", "Formal · 3 players", None),
    ("kr", "Korean", "Regional · 3 players", None),
    ("us", "American", "Formal · our own card", 4),
    ("sg", "Singaporean", "Regional · animals", None),
    ("my", "Malaysian", "Regional", None),
    ("my", "Malaysian", "Regional · 3 players", None),
    ("in", "Kolkata Joker Club", "House rules", None),
    ("jp", "Riichi tournament", "Formal · league rules", None),
    ("eu", "EMA", "Formal · European MCR", None),
    ("hk", "Zung Jung", "Formal · Alan Kwan", None),
    ("kr", "Korean", "Regional · 4 players", None),
    ("cn", "Guangdong", "Regional · push-down", None),
    ("cn", "Shanghai", "Regional · baida wilds", None),
    ("cn", "Beijing", "Regional · hun’er wild", None),
    ("cn", "Wuhan", "Regional · laizi wild", None),
    ("cn", "Fujian", "Regional · 16 tiles, golds", None),
    ("cn", "Dongbei", "Regional · Northeast China", None),
    ("th", "Thai", "House rules", None),
    ("ph", "Filipino", "Regional · 16 tiles", None),
    ("id", "Indonesian", "House rules", None),
    ("gb", "European Classical", "Regional · Britain", None),
    ("us", "Wright-Patterson", "House rules · US club game", None),
    ("ae", "UAE / Dubai Rules", "House rules", 5),
]
assert len(WAYS) == 31
flag = lambda c: f'<img src="assets/flags/{c}.svg" alt="" width="40" height="30" loading="lazy">'
ways = "".join(f'<span class="way">{flag(f)}<span>{esc(n)}</span></span>' for f, n, _, k in sorted((w for w in WAYS if w[3] is not None), key=lambda w: w[3]))
ways_all = "".join(f"<li>{flag(f)}<span><b>{esc(n)}</b><small>{esc(l)}</small></span></li>" for f, n, l, _ in WAYS)

# ---- the twenty mini-games, each icon linking straight to its game (?mini=<id>, src/minigames/deepLink.ts)
MINIS = [("solitaire", "Solitaire"), ("connect", "Connect"), ("dimensions", "Dimensions"), ("triple", "Triple Match"), ("cascade", "Cascade"),
         ("tower", "Tower"), ("memory", "Memory"), ("match3", "Match-3"), ("blitz", "Blitz"), ("dungeon", "Dungeon"),
         ("slide", "Slide"), ("shuffle", "Shuffle"), ("timed", "Timed"), ("hex", "Hex"), ("colour", "Colour Match"),
         ("survival", "Survival"), ("treasure", "Treasure Hunt"), ("boss", "Boss Challenge"), ("chain", "Chain Reaction"), ("rush", "Puzzle Rush")]
assert len(MINIS) == 20
minis = "".join(f'<li><a href="{GAME}?mini={k}" target="_blank" rel="noopener"><img src="minigames/{k}.webp" alt="" width="320" height="320" loading="lazy"><span>{esc(n)}</span></a></li>' for k, n in MINIS)


# ---- what Mei says on each picture (recorded by tools/voice.py), and the sound of each kind of tile (tools/sounds.mjs)
LINES = json.load(open(os.path.join(HERE, "tour.json"), encoding="utf-8"))
tour = {k: [v(f"tour/mei-{k}.mp3"), t] for k, t in LINES.items()}
sounds = {k: v(f"assets/live/sounds/{k}.mp3") for k in sorted({s["sound"] for s in STAGES.values()} | {"ivory", "win"})}


# ---- languages
def strings(page):
    """The English text a visitor can see or hear, for the translators (src/i18n/en.json)."""
    from html.parser import HTMLParser
    found, skip = [], []
    class P(HTMLParser):
        def handle_starttag(self, tag, attrs):
            a = dict(attrs)
            if tag in ("script", "style", "title"): skip.append(tag)
            for k in ("alt", "aria-label", "data-room", "data-name"):
                if (a.get(k) or "").strip(): found.append(a[k].strip())
        def handle_endtag(self, tag):
            if skip and tag == skip[-1]: skip.pop()
        def handle_data(self, data):
            if not skip and data.strip() and not re.fullmatch(r"[\d\s/·.,%+@-]+", data.strip()): found.append(re.sub(r"\s+", " ", data.strip()))
    P().feed(page)
    # what the scripts say
    for f in sorted(os.listdir(os.path.join(HERE, "parts"))):
        found += [m for m in re.findall(r"\bt\('([^']+)'\)", read(HERE, "parts", f))]
    found += LINES.values()
    found += [n for row in re.findall(r"const NAMES = (\[\[.*?\]\]);", read(HERE, "parts", "20-live.js")) for r in json.loads(row.replace("'", '"')) for n in r]
    out = []
    for x in found:
        if x not in out and x not in ("JongClub", "English", "简体中文", "繁體中文", "日本語", "العربية", "हिन्दी", "bite@chacklate.com", "@JongClub", "@chacklate", COMPANY):
            out.append(x)
    return out


def i18n(en):
    """Each language's dictionary (English text to translation), only what the page says."""
    d = {}
    for lang in ["zh-Hans", "zh-Hant", "ja", "ar", "hi"]:
        words = json.load(open(os.path.join(HERE, "i18n", lang + ".json"), encoding="utf-8"))
        d[lang] = {k: words[k] for k in en if k in words}
        lost = [k for k in en if k not in words]
        if lost:
            print(f"  {lang}: {len(lost)} strings without a translation")
    return d


# ---- the page
page = read(HERE, "index.template.html")
js = "\n".join(f"/* {f} */\n" + read(HERE, "parts", f) for f in sorted(os.listdir(os.path.join(HERE, "parts"))) if f.endswith(".js")).replace("{{LIVE}}", v("assets/live/live.js")).replace("{{TOUR}}", json.dumps(tour, ensure_ascii=False)).replace("{{SOUNDS}}", json.dumps(sounds))
page = page.replace("</body>", f"<script>\n{js}\n</script>\n</body>", 1)
page = re.sub(r"\{\{ICON:([a-z0-9-]+)\}\}", lambda m: icon(m.group(1)), page)
page = re.sub(r"\{\{FILM:([a-z0-9-]+)\}\}", lambda m: FILMS[m.group(1)], page)
page = re.sub(r"\{\{V:([^}]+)\}\}", lambda m: v(m.group(1)).split("?v=")[-1], page)
for k, t in {
    "FAVICON": data_uri(os.path.join(BRAND, "png", "jongclub-crest-64.png"), "image/png"), "CREST_SM": "assets/crest-256.webp", "WORDMARK": "assets/wordmark.svg",
    "COMPANY": COMPANY, "GAME": GAME, "ROOM0": esc(ROOMS[TOUR[0]]), "TICKS": ticks, "DECK": deck, "CHIPS": chips, "TILE0": esc(SETS[next(iter(STAGES))]),
    "WAYS_ALL": ways_all, "WAYS": ways, "MINIS": minis, "N_TILESETS": str(len(SETS)), "N_ROOMS": str(len(ROOMS)), "PRELOAD": preload,
}.items():
    page = page.replace("{{" + k + "}}", t)
en = strings(page.replace("{{I18N}}", "{}"))  # (before the numbers in the headlines turn gold)
page = re.sub(r"(<h2[^>]* data-num>)([^<]*)(</h2>)", lambda m: m.group(1) + re.sub(r"\d+", r"<b>\g<0></b>", m.group(2)) + m.group(3), page)
json.dump(en, open(os.path.join(HERE, "i18n", "en.json"), "w"), ensure_ascii=False, indent=0)
page = page.replace("{{I18N}}", json.dumps(i18n(en), ensure_ascii=False))
assert "{{" not in page, re.findall(r"\{\{[^}]*\}\}", page)
open(os.path.join(SITE, "index.html"), "w").write(page)
print("wrote website/index.html", len(page) // 1024, "KB")
if MISSING:
    print("MISSING:", ", ".join(sorted(set(MISSING))))
