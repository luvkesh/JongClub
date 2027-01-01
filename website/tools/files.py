"""Every file the built website needs, one to a line (python3 website/tools/files.py [-v: sizes]).
What is published or deployed is exactly this list; anything else under website/ is a source or a tool.
The pages are read for the files they name; the live parts fetch the carved tiles' maps and the cloth by themselves."""
import os, re, sys

SITE = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))


def files():
    found, todo = [], ["index.html", "privacy.html", "terms.html"]
    for d in ("assets/live/tilesets/carved", "assets/live/tilesets/carved/backs", "assets/live/tables"):
        todo += [f"{d}/{f}" for f in sorted(os.listdir(os.path.join(SITE, d))) if os.path.isfile(os.path.join(SITE, d, f))]
    while todo:
        f = todo.pop(0)
        if f in found:
            continue
        found.append(f)
        if not f.endswith((".html", ".css")):
            continue
        s = open(os.path.join(SITE, f), encoding="utf-8").read()
        if f.endswith(".html"):
            names = re.findall(r'(?:src|href|poster|srcset|data-[a-z-]+)="([^"#]+)"', s) + re.findall(r"const file = '([^']+)'", s) + re.findall(r'"([\w./-]+\.mp3)\?v=', s)
            # the address of the share picture is written in full, for the sites that fetch it
            names += re.findall(r'content="https://chacklate\.com/jongclub/([^"]+)"', s)
        else:
            names = re.findall(r'''url\(["']?([^"')]+)["']?\)''', s)
        for n in names:
            n = n.split("?")[0].split(" ")[0]
            if re.match(r"[a-z]+:|//", n) or not re.search(r"\.[a-z0-9]{2,5}$", n):
                continue
            todo.append(os.path.normpath(os.path.join(os.path.dirname(f), n)))
    return found


if __name__ == "__main__":
    out = files()
    lost = [f for f in out if not os.path.exists(os.path.join(SITE, f))]
    for f in out:
        print(f, os.path.getsize(os.path.join(SITE, f)) if "-v" in sys.argv and f not in lost else "")
    if lost:
        sys.exit("missing: " + ", ".join(lost))
