# Chacklate LLP mark and logo

The studio behind JongClub, drawn as chacklate.com shows it (December 2026): a gold badge with three bites out of its top-right corner, a chocolate panel and a gold play button, beside CHACKLATE in gold foil over DIGITAL EXPERIENCES between two short gold rules. The badge geometry is the one in the chacklate.com header. The website reads `chacklate-logo-dark-bg.svg` and `chacklate-mark.svg`.

CHACKLATE is set in Cinzel Bold and DIGITAL EXPERIENCES in Jost SemiBold (spaced 0.3em), both converted to paths, so the files need no web fonts.

| File | Use |
| --- | --- |
| `chacklate-logo-dark-bg.svg` | Full logo for dark backgrounds (gold foil lettering). Transparent. |
| `chacklate-logo-light-bg.svg` | Full logo for light backgrounds (cocoa lettering). Transparent. |
| `chacklate-logo-mono.svg` | One colour, `currentColor` (gold by default). |
| `chacklate-mark.svg`, `chacklate-mark-mono.svg` | The badge alone. |
| `png/` | Transparent PNGs: logos at 2048 wide, marks at 1024. |

Regenerate: `python3 brand/chacklate/src/build.py <Cinzel-Bold.ttf> <Jost-SemiBold.ttf>` (both OFL, Google Fonts; needs fontTools), then re-export `png/` from the SVGs.
