"""Folds colour values that duplicate a style-guide token into the token itself.

Usage: python3 scripts/design/fold-colours.py [--check]

Every hex or rgb()/rgba() value in the game's and the website's stylesheets that is
the same colour as a token in design/tokens.css (within a colour difference of 2,
which nobody can see) becomes var(--token), or rgb(var(--token-rgb) / alpha) for a
see-through tint. Gradient stops that are meant to differ (metal sheens, lantern
light) are far from every token and stay as they are.

The website's own palette from before the one-palette decision (2026-12-04, "game
look for both") is folded too: its gold, gold highlight, gold shadow, ivory and
muted text map to the game's tokens.

The tokens come in blocks (see design/tokens.css): the palette of fixed materials, then the
roles once per theme. Literals were written against the dark theme (the website has no
other), so they fold into the palette and the dark roles. In the game's CSS a colour written
inside a custom property is a named material on purpose (test/themes.test.ts allows nothing
else) and is left alone; the website does not fold into the game's own materials (tiles,
felt, wood, gold metal).

--check only reports what would change, and exits 1 if anything would.
"""
import glob, math, os, re, sys

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
TOKENS = os.path.join(ROOT, "design", "tokens.css")
FILES = sorted(glob.glob(os.path.join(ROOT, "src", "**", "*.css"), recursive=True)
               + glob.glob(os.path.join(ROOT, "website", "src", "css", "*.css"))
               + glob.glob(os.path.join(ROOT, "website", "src", "parts", "*.css")))
# Colours the website used before it took the game's palette, and the token each one becomes.
RETIRED = {"#cfa95f": "gold", "#f0d9a0": "gold-hi", "#8f6a2c": "gold-lo", "#f3ecdc": "ivory", "#aab4a8": "muted"}
# Tokens that only name a surface of one product are not folded into from the other's literals:
# the game's materials (tiles, felt, wood, gold metal, paper, seals, the alert dot) stay the game's.
GAME_ONLY = re.compile(r"^(metal-|tile-|baize|wood|paper$|seal-red$|alert$)")
LIMIT = 2.0
DARK_SEL = ":root, [data-theme='dark']"


def rgb_of(h):
    h = h.lstrip("#").lower()
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def lab(rgb):
    def lin(c):
        c /= 255
        return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
    r, g, b = map(lin, rgb)
    x = (r * 0.4124 + g * 0.3576 + b * 0.1805) / 0.95047
    y = r * 0.2126 + g * 0.7152 + b * 0.0722
    z = (r * 0.0193 + g * 0.1192 + b * 0.9505) / 1.08883
    f = lambda t: t ** (1 / 3) if t > 0.008856 else 7.787 * t + 16 / 116
    return (116 * f(y) - 16, 500 * (f(x) - f(y)), 200 * (f(y) - f(z)))


def blocks():
    """The token file's blocks by selector: ':root' (palette), the dark roles, the light roles."""
    css = re.sub(r"/\*.*?\*/", "", open(TOKENS).read(), flags=re.S)
    return {re.sub(r"\s+", " ", m.group(1).strip()): m.group(2) for m in re.finditer(r"([^{}]+)\{([^{}]*)\}", css)}


def hexes(body):
    return {m.group(1): rgb_of(m.group(2)) for m in re.finditer(r"^\s*--([a-z0-9-]+):\s*(#[0-9a-fA-F]{3,6})\s*;", body, re.M)}


BLOCKS = blocks()
PALETTE = hexes(BLOCKS.get(":root", ""))
TOK = {**PALETTE, **hexes(BLOCKS.get(DARK_SEL, ""))}
TLAB = {k: lab(v) for k, v in TOK.items()}
RETIRED_RGB = {rgb_of(h): t for h, t in RETIRED.items()}


def token_for(rgb, site=False):
    if rgb in RETIRED_RGB:
        return RETIRED_RGB[rgb]
    if rgb in ((0, 0, 0), (255, 255, 255)):
        return None
    L = lab(rgb)
    name, d = min(((k, math.dist(L, v)) for k, v in TLAB.items() if not (site and GAME_ONLY.match(k))), key=lambda t: t[1])
    return name if d < LIMIT else None


def fold_value(v, site=False):
    """Folds the colours in one declaration value."""
    def hexsub(m):
        t = token_for(rgb_of(m.group(0)), site)
        return f"var(--{t})" if t else m.group(0)

    def rgbsub(m):
        parts = [p.strip() for p in m.group(2).split(",")]
        if len(parts) not in (3, 4) or not all(re.fullmatch(r"\d+", p) for p in parts[:3]):
            return m.group(0)
        t = token_for(tuple(int(p) for p in parts[:3]), site)
        if not t:
            return m.group(0)
        if len(parts) == 3 or float(parts[3]) == 1:
            return f"var(--{t})"
        return f"rgb(var(--{t}-rgb) / {parts[3]})"

    # leave url(...) and quoted strings alone: a data: picture cannot read a token
    out, last = [], 0
    for m in re.finditer(r"url\((?:[^()]|\([^()]*\))*\)|\"[^\"]*\"|'[^']*'", v):
        seg = v[last:m.start()]
        seg = re.sub(r"(rgba?)\(([^()]*)\)", rgbsub, seg)
        seg = re.sub(r"#[0-9a-fA-F]{6}\b|#[0-9a-fA-F]{3}\b", hexsub, seg)
        out += [seg, m.group(0)]
        last = m.end()
    seg = v[last:]
    seg = re.sub(r"(rgba?)\(([^()]*)\)", rgbsub, seg)
    seg = re.sub(r"#[0-9a-fA-F]{6}\b|#[0-9a-fA-F]{3}\b", hexsub, seg)
    return "".join(out) + seg


def fold_css(css, site=True):
    # only declaration values (after a colon, before ; or }), never selectors (#id) or comments
    def decl(m):
        if not site and m.group(1).lstrip(";{ \t\n").startswith("--"):
            return m.group(0)  # a named material in the game: kept as written
        return m.group(1) + fold_value(m.group(2), site)
    parts = re.split(r"(/\*.*?\*/)", css, flags=re.S)
    return "".join(p if p.startswith("/*") else re.sub(r"((?:^|[;{])\s*(?:--|-)?[a-zA-Z][a-zA-Z0-9-]*\s*:)([^;{}]*)", decl, p) for p in parts)


def channels_in_step():
    """In each block, every --name-rgb channel token that has a --name colour must match it.
    (Channels with no colour of their own, such as --shade-rgb, are only ever used as tints.)"""
    bad = []
    for sel, body in BLOCKS.items():
        own = {**PALETTE, **hexes(body)}
        for m in re.finditer(r"^\s*--([a-z0-9-]+)-rgb:\s*(\d+) (\d+) (\d+)\s*;", body, re.M):
            if m.group(1) in own and own[m.group(1)] != tuple(int(m.group(i)) for i in (2, 3, 4)):
                bad.append((sel, m.group(1)))
    for sel, name in bad:
        print(f"design/tokens.css ({sel}): --{name}-rgb does not match --{name}")
    return not bad


def main():
    check = "--check" in sys.argv
    changed = 0 if channels_in_step() else 1
    for f in FILES:
        s = open(f).read()
        t = fold_css(s, site=os.path.relpath(f, ROOT).startswith("website"))
        if t != s:
            n = sum(1 for a, b in zip(s.splitlines(), t.splitlines()) if a != b)
            changed += n
            print(f"{os.path.relpath(f, ROOT)}: {n} line(s)")
            if not check:
                open(f, "w").write(t)
    print(("would change" if check else "changed"), changed, "line(s)")
    sys.exit(1 if check and changed else 0)


if __name__ == "__main__":
    main()
