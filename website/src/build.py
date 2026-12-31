"""Builds website/index.html from the template.

Usage: python3 website/src/build.py
Publish website/index.html with site.css, privacy.html, terms.html, fonts/*, assets/*, share/*, shots/*, rooms/* and collection/* as its files.
The styles come from the shared style guide in design/ (tokens, fonts) plus src/css/site.css and src/parts/*.css,
written to website/site.css; the page itself carries no CSS.
Icons come from the style guide (design/icons: JongClub drawings and Lucide, ISC), inlined at build time.
"""
import base64, html, json, os, re, shutil

HERE = os.path.dirname(os.path.abspath(__file__))
SITE = os.path.normpath(os.path.join(HERE, ".."))
BRAND = os.path.normpath(os.path.join(HERE, "..", "..", "brand"))
GAME = "https://claude.ai/artifact/VN7r7NMHe5kzcG5jzaDr3g"
# The parent company's legal name (the user's word on 2026-12-04: "Chacklate LLP across all websites and games").
COMPANY = "Chacklate LLP"


def icon(name):
    # one icon set for the game and the website: the style guide's design/icons (see design/README.md, Icons)
    s = open(os.path.join(SITE, "..", "design", "icons", name + ".svg")).read()
    s = re.sub(r"<!--.*?-->", "", s, flags=re.S)
    # files that went through the shared folder carry provenance metadata; the page does not need it
    s = re.sub(r"<metadata>.*?</metadata>", "", s, flags=re.S)
    s = re.sub(r'\s+xmlns:c2pa="[^"]*"', "", s)
    s = re.sub(r'\s*class="[^"]*"', "", s)
    s = re.sub(r'\s(width|height)="24"', "", s)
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


# The World Tour: every room of the club, in the order the film visits them (ids and names from the game's catalogue).
ROOM_TOUR = [("jaipur", "Jaipur Haveli"), ("imperial", "Forbidden City"), ("kyoto", "Kyoto Garden"), ("tokyo-janso", "Tokyo Jansō"), ("hk-teahouse", "Hong Kong Tea House"),
             ("taipei", "Taipei Night Market"), ("shanghai", "Shanghai 1930s"), ("al-fahidi-majlis", "Al Fahidi Majlis"), ("dubai", "Dubai Majlis"),
             ("new-york", "Manhattan Loft"), ("modern-luxury", "Sky Penthouse"), ("tokyo", "Tokyo Neon"), ("private-club", "The Private Club")]


def rooms_tour(alt):
    """The World Tour: one short film per room, dissolved one into the next by parts/30-cine.js, each with its name and a tick to jump to it."""
    clips = [(k, n) for k, n in ROOM_TOUR if os.path.exists(os.path.join(SITE, "video", f"room-{k}.mp4"))]
    data = html.escape(json.dumps([f"video/room-{k}" for k, n in clips]))
    k0 = clips[0][0]
    names = "".join(f'<span class="ct-n" data-i="{i}">{html.escape(n)}</span>' for i, (k, n) in enumerate(clips))
    dots = "".join(f'<button type="button" class="ct-dot" data-i="{i}" aria-label="{html.escape(n)}"><i></i></button>' for i, (k, n) in enumerate(clips))
    return (f'<div class="cine-media ctour" data-clips="{data}" role="img" aria-label="{html.escape(alt)}">'
            f'<img class="cine-poster" src="video/room-{k0}-poster.jpg" width="1920" height="1080" alt="" loading="lazy">'
            f'<video class="ct-v" muted playsinline preload="none" tabindex="-1"></video>'
            f'<video class="ct-v" muted playsinline preload="none" tabindex="-1"></video></div>'
            f'<p class="ct-title" aria-hidden="true">{names}</p>'
            f'<div class="ct-nav" role="group" aria-label="Destinations">{dots}</div>')


def clip_key(text):
    """The game's key for a recorded line (src/audio/clipKey.ts): FNV-1a over the UTF-16 units of the tidied text."""
    t = re.sub(r"\s+", " ", text).strip().encode("utf-16-le")
    h = 0x811C9DC5
    for i in range(0, len(t), 2):
        h = ((h ^ (t[i] | t[i + 1] << 8)) * 0x01000193) & 0xFFFFFFFF
    digits, out = "0123456789abcdefghijklmnopqrstuvwxyz", ""
    while True:
        h, r = divmod(h, 36)
        out = digits[r] + out
        if not h:
            return out


def game_clips():
    """Mei's recorded pitch lines from the game (src/audio/pitch.gen.ts), by clip key. The website plays the same
    recordings for every Atelier piece, so they are kept once, in the game, and written out here at build time."""
    src = open(os.path.join(SITE, "..", "src", "audio", "pitch.gen.ts")).read()
    return {k: base64.b64decode(b) for k, b in re.findall(r'"([0-9a-z]+)":\s*[\'"]data:audio/mpeg;base64,([^\'"]+)', src)}


def tour():
    lines = json.load(open(os.path.join(SITE, "tour", "lines.json")))
    cp = os.path.join(SITE, "tour", "captions.json")
    caps = json.load(open(cp)) if os.path.exists(cp) else {}
    out = {}
    for k, text in lines.items():
        if not isinstance(text, str):
            text = " ".join(x if isinstance(x, str) else x["zh"] for x in text)
        cues = caps.get(k) or [{"t": 0, "text": x} for x in re.split(r"(?<=[.!?])\s+", text.strip())]
        out[k] = {"src": f"tour/mei-{k}.mp3", "cues": cues}
    return out


def i18n():
    """Every language's dictionary (English text -> translation), from src/i18n/<lang>.json."""
    d = {}
    for lang in ["zh-Hans", "zh-Hant", "ja", "ar", "hi"]:
        f = os.path.join(HERE, "i18n", lang + ".json")
        if os.path.exists(f):
            d[lang] = json.load(open(f))
        # strings added by section parts live in src/i18n/parts/<part>.<lang>.json
        pd = os.path.join(HERE, "i18n", "parts")
        if os.path.isdir(pd):
            for pf in sorted(os.listdir(pd)):
                if pf.endswith("." + lang + ".json"):
                    d.setdefault(lang, {}).update(json.load(open(os.path.join(pd, pf))))
    return d


def strings(page):
    """The English text a visitor can see or hear, for the translators (src/i18n/en.json)."""
    from html.parser import HTMLParser
    found, skip = [], []
    class P(HTMLParser):
        def handle_starttag(self, tag, attrs):
            a = dict(attrs)
            if tag in ("script", "style"): skip.append(tag)
            for k in ("alt", "aria-label"):
                if a.get(k, "").strip(): found.append(a[k].strip())
        def handle_endtag(self, tag):
            if skip and tag == skip[-1]: skip.pop()
        def handle_data(self, data):
            if not skip and data.strip() and not re.fullmatch(r"[\d\s/·.,%+-]+", data.strip()): found.append(re.sub(r"\s+", " ", data.strip()))
    P().feed(page)
    for k, v in tour().items():
        found += [c["text"] for c in v["cues"]]
    found += ["Tap anywhere and I will carry on the tour."]
    seen, out = set(), []
    for x in found:
        if x not in seen and x not in ("JongClub", "English", "简体中文", "繁體中文", "日本語", "العربية", "हिन्दी", "M"):
            seen.add(x); out.append(x)
    return out


# Mei's Atelier lines (tour/mei-item-*.mp3) are the game's own recordings, written from the game's source
_clips = game_clips()
for _k, _text in json.load(open(os.path.join(SITE, "tour", "lines.json"))).items():
    if _k.startswith("item-"):
        _key = clip_key(_text if isinstance(_text, str) else " ".join(x if isinstance(x, str) else x["zh"] for x in _text))
        assert _key in _clips, f"tour line {_k} has no recording in the game's pitch clips"
        open(os.path.join(SITE, "tour", f"mei-{_k}.mp3"), "wb").write(_clips[_key])

# brand assets published beside the page
assets = os.path.join(SITE, "assets")
os.makedirs(assets, exist_ok=True)
for src, dst in [("png/jongclub-crest-1024.webp", "crest-1024.webp"), ("png/jongclub-crest-256.webp", "crest-256.webp"),
                 ("jongclub-wordmark-embossed.svg", "wordmark.svg")]:
    data = open(os.path.join(BRAND, src), "rb").read()
    if dst.endswith(".svg"):
        data = re.sub(rb"<metadata>.*?</metadata>", b"", data, flags=re.S)
    open(os.path.join(assets, dst), "wb").write(data)
# the studio's mark and logo (brand/chacklate, as chacklate.com shows them), gold foil lettering for the dark page
for src, dst in [("chacklate/chacklate-logo-dark-bg.svg", "chacklate-logo.svg"), ("chacklate/chacklate-mark.svg", "chacklate-mark.svg")]:
    data = re.sub(rb"<metadata>.*?</metadata>", b"", open(os.path.join(BRAND, src), "rb").read(), flags=re.S)
    open(os.path.join(assets, dst), "wb").write(data)


# ---- the Atelier, from the game's catalogue (src/collection.json, written by the capture tool)
cat = json.load(open(os.path.join(HERE, "collection.json")))
fmt = lambda n: f"{n:,}"
def price(c):
    if c.get("earnedBy"):
        return f'<span class="price"><span class="icon">{icon("route")}</span>{html.escape(c["earnedBy"].split(" reward track")[0])}</span>'
    if not c["price"]:
        return f'<span class="price"><span class="icon">{icon("gem")}</span>Yours from the start</span>'
    return f'<span class="price"><span class="icon">{icon("coins")}</span>{fmt(c["price"])} JP</span>'
tiles = [t for t in cat["tiles"] if not t["id"].startswith("season-")]
seasons = [t for t in cat["tiles"] if t["id"].startswith("season-")]
# the price pill already names each season's city, so the six blurbs share one short line
for t in seasons:
    t["blurb"] = "Earned on the season track, never sold."
# shorter showcase lines than the game's catalogue carries, so the page reads quickly
SHORT = {
    "classic-ivory": "True white, brush strokes carved deep, on a jade-green back.",
    "jade": "Mottled jade, brush-carved glyphs, a cloud engraved on each back.",
    "obsidian": "Volcanic glass, gold-leaf glyphs and kintsugi veins.",
    "pearl": "Iridescent shell faces that shift colour as they turn.",
    "crystal": "Clear faceted glass, gem-coloured glyphs glowing within.",
    "black-marble": "Carrara faces carved like a monument, backed in black stone.",
    "royal-gold": "Solid gilded tiles with an embossed dragon seal on every back.",
    "champagne": "Blush faces, rose-gold Art Deco backs, fine Song calligraphy.",
    "sapphire": "Ming porcelain, cobalt brushwork, waves painted on the backs.",
    "noyer": "The grand-maison set: ivory resin on solid walnut, stamped with a gilt sparrow seal.",
    "amethyst": "Polished amethyst in gold, set with gilt symbols and ruby cabochons.",
    "gilt-porcelain": "White porcelain in a beaded gilt frame, on blush backs.",
    "rack-table": "Cut from the table’s own wood, lined in brass.",
    "rack-walnut": "Oiled walnut, green baize ledges and brass end caps.",
    "rack-rosewood": "Polished rosewood, twin brass lines, oxblood leather ledges.",
    "rack-trunk": "Walnut, beech, green suede and brass rivets, like a travelling games trunk.",
    "rack-pearl": "Gloss ebony inlaid with mother-of-pearl on midnight velvet.",
    "rack-jade": "Dark zitan with carved jade cartouches framed in gold.",
    "rack-gilt": "Solid gilt engraved with clouds, set with jade and rubies. The emperor’s own.",
    "jaipur": "White marble arches, a ceiling of tiny mirrors and a hundred little flames.",
    "private-club": "Walnut panelling, porcelain shelves, low light, leather and brass.",
    "tokyo": "A tatami room behind shoji screens, neon rain beyond.",
    "taipei": "Red lacquer columns, a moon gate and strings of lanterns.",
    "dubai": "Mashrabiya arches and a brass lantern at desert sunset.",
    "shanghai": "A jazz-age lounge in black lacquer and gold, the Bund beyond.",
    "kyoto": "A tea pavilion over bamboo and maple, in soft afternoon light.",
    "hk-teahouse": "Teak booths, green-tiled walls, birdcages and a slow ceiling fan.",
    "tokyo-janso": "A Shōwa-era mahjong parlour, rule boards on the wall, rain on the window.",
    "al-fahidi-majlis": "Coral-stone walls, sadu cushions and cardamom coffee.",
}
for c in cat["tiles"] + cat["racks"] + cat["envs"]:
    c["blurb"] = SHORT.get(c["id"], c["blurb"])
STAR = "noyer"
order = [STAR, "amethyst", "gilt-porcelain", "royal-gold", "obsidian", "jade", "crystal", "pearl", "cinnabar", "sapphire", "black-marble", "emerald", "champagne", "walnut", "bone-bamboo", "classic-ivory"]
tiles = sorted(tiles, key=lambda t: order.index(t["id"]) if t["id"] in order else 99)
racks = sorted(cat["racks"], key=lambda r: r["price"] or 0)
# the tables: woven felt in a frame of wood, stone, lacquer or brass (public/tables/shop, the game's own pictures)
tables = [r for r in cat["rest"] if r["cat"] == "table"]
tables = sorted(tables, key=lambda r: (r["id"].startswith("season-"), -(r["price"] or 0)))


def thumb(src):
    """A small copy of a picture for the carousel's thumbnail strip."""
    from PIL import Image
    out = src.replace(".jpg", "-thumb.jpg").replace("rooms/room-", "rooms/thumb-").replace("-1800-thumb", "-thumb")
    full = os.path.join(SITE, out)
    if not os.path.exists(full) or os.path.getmtime(full) < os.path.getmtime(os.path.join(SITE, src)):
        im = Image.open(os.path.join(SITE, src)).convert("RGB")
        im.thumbnail((480, 480))
        im.save(full, quality=80, optimize=True, progressive=True)
    return out


def mid(src):
    """A 1280px copy of a big tile-set picture, so phones don't fetch the full 1920px one."""
    from PIL import Image
    full_src = os.path.join(SITE, src)
    if not src.startswith("collection/tiles-") or Image.open(full_src).size[0] <= 1400:
        return ""
    out = src.replace(".jpg", "-1280.jpg")
    full = os.path.join(SITE, out)
    if not os.path.exists(full) or os.path.getmtime(full) < os.path.getmtime(full_src):
        im = Image.open(full_src).convert("RGB")
        im.thumbnail((1280, 1280))
        im.save(full, quality=84, optimize=True, progressive=True)
    w = Image.open(full_src).size[0]
    return f' srcset="{out} 1280w, {src} {w}w" sizes="(max-width: 960px) 100vw, 62vw"'


def orbit(kind, cid):
    """A room's slow 3D orbit, played over its still while that room is on show."""
    if kind != "rooms" or not os.path.exists(os.path.join(SITE, "video", f"orbit-{cid}.mp4")):
        return ""
    return f'<video class="orbit" muted loop playsinline preload="none" aria-hidden="true" data-src="video/orbit-{cid}.mp4"></video>'


def panel(key, label, ic, items, first):
    """One Atelier category: the piece on show in its lit case, its plaque, and the thumbnail tray."""
    views, infos, thumbs = [], [], []
    for i, (c, img, alt, eyebrow) in enumerate(items):
        on = " on" if i == 0 else ""
        lazy = "" if i == 0 else ' loading="lazy"'
        blurb = html.escape(c["blurb"].split(" Or open it free")[0])
        views.append(f'<figure class="at-view{on}" data-i="{i}"><img src="{img}"{mid(img)} alt="{html.escape(alt)}"{lazy}>{orbit(key, c["id"])}</figure>')
        infos.append(f'<div class="at-info{on}" data-i="{i}" data-voice="item-{key}-{c["id"]}"{"" if i == 0 else " hidden"}><span class="at-eyebrow">{eyebrow}</span>'
                     f'<h3>{html.escape(c["name"])}</h3><p>{blurb}</p>{price(c)}</div>')
        cur = ' aria-current="true"' if i == 0 else ""
        thumbs.append(f'<button type="button" data-i="{i}" aria-label="{html.escape(c["name"])}"{cur}><img src="{thumb(img)}" alt="" loading="lazy"><span class="tn">{html.escape(c["name"])}</span></button>')
    hidden = "" if first else " hidden"
    return (f'<div class="car-panel" id="car-{key}" role="tabpanel" aria-labelledby="cart-{key}"{hidden}>'
            f'<div class="at-show"><div class="at-stage">{"".join(views)}<span class="at-glow" aria-hidden="true"></span></div>'
            f'<div class="at-plaque"><div class="at-infos" aria-live="polite">{"".join(infos)}</div>'
            f'<div class="at-nav"><button type="button" class="prev" aria-label="Previous"><span class="icon">{icon("chevron-left")}</span></button>'
            f'<span class="count"><b>1</b> / {len(items)}</span>'
            f'<button type="button" class="next" aria-label="Next"><span class="icon">{icon("chevron-right")}</span></button></div></div></div>'
            f'<div class="at-tray"><button type="button" class="tarrow l" aria-label="Previous" tabindex="-1"><span class="icon">{icon("chevron-left")}</span></button>'
            f'<div class="thumbs" role="group" aria-label="{html.escape(label)}">{"".join(thumbs)}</div>'
            f'<button type="button" class="tarrow r" aria-label="Next" tabindex="-1"><span class="icon">{icon("chevron-right")}</span></button></div></div>')


cats = [
    ("tiles", "Tile sets", "gem", [(t, f"collection/tiles-{t['id']}.jpg", f"The {t['name']} tile set.", "The masterpiece" if t["id"] == STAR else "Tile set") for t in tiles]
     + [(t, f"collection/tiles-{t['id']}.jpg", f"The {t['name']} season tile set.", "Season exclusive") for t in seasons]),
    ("tables", "Tables", "grid", [(r, f"collection/tables-{r['id']}.jpg", f"The {r['name']}." if r["name"].endswith("Cloth") else f"The {r['name']} table.", "Season exclusive" if r["id"].startswith("season-") else "Table") for r in tables]),
    ("racks", "Racks", "armchair", [(r, f"collection/racks-{r['id']}.jpg", f"The {r['name']} tile rack.", "Tile rack") for r in racks]),
    ("rooms", "Rooms", "lamp-ceiling", [(e, f"rooms/room-{e['id']}-1800.jpg", e["name"] + (" room." if not e["name"].startswith("The ") else "."), "Room") for e in cat["envs"]]),
]
# the selected tab is the one Tab stop; arrow keys move between tabs (src/parts/50-lower.js)
tabs = "".join(f'<button type="button" role="tab" id="cart-{k}" aria-controls="car-{k}" aria-selected="{"true" if n == 0 else "false"}" tabindex="{0 if n == 0 else -1}"><span class="icon">{icon(ic)}</span><span>{label}</span><small>{len(items)}</small></button>' for n, (k, label, ic, items) in enumerate(cats))
carousel = f'<div class="car"><div class="car-tabs" role="tablist" aria-label="The collection">{tabs}</div>' + "".join(panel(k, label, ic, items, n == 0) for n, (k, label, ic, items) in enumerate(cats)) + "</div>"
groups = [("frame", "Portrait Frames"), ("avatar", "Outfits"), ("accessory", "Accessories"), ("winAnimation", "Win Animations"), ("tableEffect", "Table Effects"), ("sound", "Sounds")]
extras = []
for key, label in groups:
    items = [r for r in cat["rest"] if r["cat"] == key and r["id"] not in ("none", "fx-none")]
    names = ", ".join(r["name"] for r in items[:2])
    extras.append(f'<li class="dt-card"><img src="assets/details/{key}.webp" alt="" width="360" height="360" loading="lazy"><div><b>{len(items)} {label}</b><span>{html.escape(names)} and more</span></div></li>')

# ---- Variations: the 31 rulesets as the game's catalogue lists them (src/club/catalogue.ts); India Rules leads.
# (flag, name, label, region, rule type, featured order)
VARIATIONS_SITE = [
    ("in", "India Rules", "The club’s main game · four rounds", "in", "house", 0),
    ("cn", "Chinese Classical", "Regional", "ea", "regional", None),
    ("hk", "Hong Kong", "Regional", "ea", "regional", 1),
    ("tw", "Taiwanese", "Regional · 16 tiles", "ea", "regional", 3),
    ("cn", "Chinese Official", "Formal · MCR", "ea", "formal", None),
    ("cn", "Sichuan", "Regional · Blood Battle", "ea", "regional", None),
    ("vn", "Vietnamese", "Regional", "sea", "regional", None),
    ("jp", "Riichi", "Formal", "ea", "formal", 2),
    ("jp", "Sanma", "Formal · 3 players", "ea", "formal", None),
    ("kr", "Korean", "Regional · 3 players", "ea", "regional", None),
    ("us", "American", "Formal · our own card", "west", "formal", 4),
    ("sg", "Singaporean", "Regional · animals", "sea", "regional", None),
    ("my", "Malaysian", "Regional", "sea", "regional", None),
    ("my", "Malaysian", "Regional · 3 players", "sea", "regional", None),
    ("in", "Kolkata Joker Club", "House rules", "in", "house", None),
    ("jp", "Riichi tournament", "Formal · league rules", "ea", "formal", None),
    ("eu", "EMA", "Formal · European MCR", "west", "formal", None),
    ("hk", "Zung Jung", "Formal · Alan Kwan", "ea", "formal", None),
    ("kr", "Korean", "Regional · 4 players", "ea", "regional", None),
    ("cn", "Guangdong", "Regional · push-down", "ea", "regional", None),
    ("cn", "Shanghai", "Regional · baida wilds", "ea", "regional", None),
    ("cn", "Beijing", "Regional · hun’er wild", "ea", "regional", None),
    ("cn", "Wuhan", "Regional · laizi wild", "ea", "regional", None),
    ("cn", "Fujian", "Regional · 16 tiles, golds", "ea", "regional", None),
    ("cn", "Dongbei", "Regional · Northeast China", "ea", "regional", None),
    ("th", "Thai", "House rules", "sea", "house", None),
    ("ph", "Filipino", "Regional · 16 tiles", "sea", "regional", None),
    ("id", "Indonesian", "House rules", "sea", "house", None),
    ("gb", "European Classical", "Regional · Britain", "west", "regional", None),
    ("us", "Wright-Patterson", "House rules · US club game", "west", "house", None),
    ("ae", "UAE / Dubai Rules", "House rules", "in", "house", 5),
]
assert len(VARIATIONS_SITE) == 31
assert [sum(v[4] == t for v in VARIATIONS_SITE) for t in ("formal", "regional", "house")] == [7, 18, 6]
VGROUPS = [("r-ea", "East Asia"), ("r-sea", "Southeast Asia"), ("r-in", "India and the Gulf"), ("r-west", "Europe and the Americas"),
           ("t-formal", "Formal rulesets"), ("t-regional", "Regional families"), ("t-house", "House-rule traditions")]
def flag(code, cls):
    return f'<img class="{cls}" src="assets/flags/{code}.svg" alt="" width="40" height="30" loading="lazy">'
def vcard(fl, n, lab, r, t, f):
    lead = " lead" if f == 0 else ""
    feat = "" if f is None else f' data-f="{f}"'
    return f'<div class="vr-card{lead}" data-r="{r}" data-t="{t}"{feat}>{flag(fl, "vr-flag")}<span><b>{html.escape(n)}</b><small>{html.escape(lab)}</small></span></div>'
variation_cards = "".join(f'<p class="vr-group" data-g="{g}" hidden>{n}</p>' for g, n in VGROUPS) + "".join(vcard(*v) for v in VARIATIONS_SITE)
# World Tour: a few of the 34 destinations as passport stamps
STAMPS = [("in", "India"), ("hk", "Hong Kong"), ("jp", "Japan"), ("tw", "Taiwan"), ("ae", "UAE"), ("sg", "Singapore"), ("kr", "Korea"), ("my", "Malaysia"), ("us", "USA")]
tour_stamps = "".join(f'<li class="vr-stamp">{flag(c, "")}<b>{n}</b></li>' for c, n in STAMPS) + f'<li class="vr-stamp more"><b>+{34 - len(STAMPS)}</b><span>more</span></li>'

# ---- Mini-games: all twenty, each linking straight to its set-up sheet in the game (?mini=<id>, src/minigames/deepLink.ts)
MINIS = [
    ("solitaire", "logic", "Mahjong Solitaire", "Match free pairs. Six layouts, from Turtle to Garden."),
    ("connect", "logic", "Mahjong Connect", "Join pairs with a path of two turns or fewer."),
    ("cascade", "spatial", "Mahjong Cascade", "Connect with gravity. Tiles fall and set up chains."),
    ("dimensions", "spatial", "3D Mahjong Dimensions", "Turn a block of tile cubes to find free pairs."),
    ("triple", "logic", "Mahjong Triple Match", "Collect three of a kind in a seven-place lacquered tray."),
    ("slide", "logic", "Mahjong Slide", "Slide rows and columns to bring pairs face to face."),
    ("tower", "spatial", "Mahjong Tower", "Take a tall tower apart from the top."),
    ("shuffle", "logic", "Mahjong Shuffle", "Solitaire where the tiles change places every few pairs."),
    ("memory", "logic", "Mahjong Memory", "Find every pair in as few turns as you can."),
    ("match3", "speed", "Mahjong Match-3", "Swap tiles to line up three of a kind. Four makes a Dragon."),
    ("timed", "speed", "Timed Mahjong", "Beat the clock. Every pair wins back a few seconds."),
    ("blitz", "speed", "Mahjong Blitz", "Ninety seconds. Clear as many pairs as you can."),
    ("hex", "logic", "Mahjong Hex", "A honeycomb of tiles. A tile is free with three open sides in a row."),
    ("colour", "logic", "Mahjong Colour Match", "Sort mixed rows until each one holds a single suit."),
    ("survival", "speed", "Mahjong Survival", "Rows creep toward you. Match the free ends and hold the line."),
    ("treasure", "logic", "Mahjong Treasure Hunt", "Read the Dots clues to dig up hidden flowers and seasons."),
    ("boss", "speed", "Mahjong Boss Challenge", "Match pairs to strike a giant tile before it strikes back."),
    ("chain", "speed", "Mahjong Chain Reaction", "Clear touching groups of one suit. Bigger groups score more."),
    ("rush", "speed", "Mahjong Puzzle Rush", "Pick the tile that makes a pung or a run, against the clock."),
    ("dungeon", "spatial", "Mahjong Dungeon", "Lead the Red Dragon past monsters to the key and the door."),
]
assert len(MINIS) == 20
def mcard(k, c, n, d):
    return (f'<li data-c="{c}"><a href="{GAME}?mini={k}" target="_blank" rel="noopener"><img class="gicon" src="minigames/{k}.webp" width="320" height="320" loading="lazy" alt="">'
            f'<span class="mg-txt"><b>{html.escape(n)}</b><span>{html.escape(d)}</span></span><span class="mg-arrow" aria-hidden="true"><span class="icon">{icon("play")}</span></span></a></li>')
mini_cards = "".join(mcard(*m) for m in MINIS)

page = open(os.path.join(HERE, "index.template.html")).read()
# Section parts: each redesign branch keeps its CSS and JS in src/parts/<part>.css/.js so branches merge cleanly.
PARTS = os.path.join(HERE, "parts")
def _parts(ext):
    if not os.path.isdir(PARTS):
        return ""
    return "\n".join(f"/* part: {f} */\n" + open(os.path.join(PARTS, f)).read() for f in sorted(os.listdir(PARTS)) if f.endswith(ext))

# ---- the stylesheet: none of it lives in the page. site.css is the shared style guide (design/: tokens, fonts, components),
# then the website's own sheet (src/css/site.css), then the section parts, in that order.
DESIGN = os.path.normpath(os.path.join(SITE, "..", "design"))
def _css(path, label):
    return f"/* {label} */\n" + open(path).read().strip() + "\n"
sheet = (_css(os.path.join(DESIGN, "tokens.css"), "design/tokens.css")
         + _css(os.path.join(DESIGN, "fonts.css"), "design/fonts.css")
         + _css(os.path.join(DESIGN, "components.css"), "design/components.css")
         + _css(os.path.join(HERE, "css", "site.css"), "website/src/css/site.css")
         + _parts(".css"))
open(os.path.join(SITE, "site.css"), "w").write(sheet)
# the embedded faces design/fonts.css names, published beside it
os.makedirs(os.path.join(SITE, "fonts"), exist_ok=True)
for f in os.listdir(os.path.join(DESIGN, "fonts")):
    if f.endswith(".woff2"):
        shutil.copyfile(os.path.join(DESIGN, "fonts", f), os.path.join(SITE, "fonts", f))
_js = _parts(".js")
if _js:
    page = page.replace("</body>", f"<script>\n{_js}\n</script>\n</body>", 1) if "</body>" in page else page + f"\n<script>\n{_js}\n</script>\n"
page = re.sub(r"\{\{ICON:([a-z0-9-]+)\}\}", lambda m: icon(m.group(1)), page)
page = (page
        .replace("{{FAVICON}}", data_uri(os.path.join(BRAND, "png", "jongclub-crest-64.png"), "image/png"))
        .replace("{{CREST_LG}}", "assets/crest-1024.webp")
        .replace("{{CREST_SM}}", "assets/crest-256.webp")
        .replace("{{WORDMARK}}", "assets/wordmark.svg")
        .replace("{{COMPANY}}", COMPANY)
        .replace("{{GAME}}", GAME)
        .replace("{{CAROUSEL}}", carousel)
        .replace("{{BAND_ROOMS}}", rooms_tour("A slow walk through the club's thirteen rooms, from a Jaipur haveli to Kyoto, Hong Kong, Dubai and Manhattan."))
        .replace("{{EXTRAS}}", "\n".join(extras))
        .replace("{{VARIATION_CARDS}}", variation_cards).replace("{{TOUR_STAMPS}}", tour_stamps).replace("{{MINI_CARDS}}", mini_cards)
        .replace("{{N_TILESETS}}", str(len(cat["tiles"]))).replace("{{N_ROOMS}}", str(len(cat["envs"]))))
# one-line chapter titles: the CSS sizes each by its character count
page = re.sub(r'<h2 class="title"([^>]*)>(.*?)</h2>', lambda m: f'<h2 class="title"{m.group(1)} style="--len:{len(html.unescape(re.sub(r"<[^>]+>", "", m.group(2))).strip())}">{m.group(2)}</h2>', page, flags=re.S)
page = page.replace("{{TOUR}}", json.dumps(tour(), ensure_ascii=False)).replace("{{ZEN}}", open(os.path.join(HERE, "zen.js")).read().strip())
en = strings(page.replace("{{I18N}}", "{}"))
json.dump(en, open(os.path.join(HERE, "i18n", "en.json"), "w"), ensure_ascii=False, indent=0)
page = page.replace("{{I18N}}", json.dumps(i18n(), ensure_ascii=False))
assert "{{" not in page, re.findall(r"\{\{[^}]*\}\}", page)
open(os.path.join(SITE, "index.html"), "w").write(page)
print("wrote website/index.html", len(page) // 1024, "KB")
