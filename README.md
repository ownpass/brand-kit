# OwnPass brand kit

Open `preview.html` in a browser to see the kit.

## The mark

A key that is the fifth arm of a five-armed star. It is the existing OwnPass mark, redrawn as vector from the icon of
the web mockup and Chrome extension (arms 72 degrees apart, the key at 18 degrees above horizontal).

The Android app has a variant with tapered arms. This kit replaces it with the rounded one.

## Files

| Folder | Contents |
|---|---|
| `logo/svg/` | `horizontal`, `stacked`, `wordmark` in colour, reversed, navy, black and white; `mark` and `mark-small` in green, navy, white and black |
| `logo/png/` | Transparent PNGs of the above (`mark-small` is SVG only) |
| `icons/` | App icon, favicons, Apple touch icon, maskable icon, web manifest, `head-snippet.html` |
| `platforms/android/` | Adaptive icon foreground as a vector drawable, and `colors.xml` |
| `platforms/chrome-extension/` | `icon-16.png`, `icon-48.png`, `icon-128.png` |
| `social/` | Avatar, link preview (1200x630), GitHub social preview (1280x640), LinkedIn company page logo (400x400) and cover (4200x700) |
| `tokens/` | `colors.css` and `tokens.json` (colours, fonts, corners), `fonts.css` (`@font-face`) |
| `fonts/` | Red Hat Display and Text, Source Code Pro (SIL Open Font License) |
| `tools/generate.py` | Regenerates the logos, icons, images and tokens |

To regenerate (in a virtual environment): `pip install fonttools cairosvg pillow && python tools/generate.py`

## Using the logo

- **Preferred:** the horizontal logo, white mark on a green tile with a navy name. On navy, use `reversed`.
- **One colour:** `navy`, `black` or `white`. These have no tile.
- **On green:** use `navy`.
- **32 px and smaller:** use the small cut (`mark-small`, or the favicons). It has heavier strokes and two teeth.
- **Clear space:** at least a quarter of the tile height on all sides. The SVG files have no padding.
- **Minimum size:** horizontal 96 px wide, mark 16 px.
- **Do not** stretch, rotate, recolour, outline or add effects. Do not retype the name: use the files.

## Colour

| Name | Hex | Use |
|---|---|---|
| Green | `#15B588` | Icon tile, sidebars, large surfaces |
| Navy | `#00263E` | Text, top bars, dark surfaces |
| White | `#FFFFFF` | Mark on the tile, cards |
| Porcelain | `#EEF0F3` | Page background |
| Line | `#D8DCE4` | Borders |
| Muted | `#586179` | Secondary text |
| Green dark | `#11826D` | Buttons, links, focus on light |
| Green tint | `#E0F4EE` | Selected rows |
| Amber | `#855F10` | Warnings |
| Red | `#B3362B` | Errors |

### Contrast (WCAG)

| Pair | Ratio | For text |
|---|---|---|
| Navy on white | 15.6 | Yes |
| Navy on green | 5.9 | Yes |
| Green on navy | 5.9 | Yes |
| Muted on porcelain | 5.4 | Yes |
| White on green dark | 4.7 | Yes |
| Green dark on white | 4.7 | Yes |
| Green dark on porcelain | 4.1 | Large text only |
| White on green | 2.6 | No: the mark only |

## Typography

| Family | Weight | File | Use |
|---|---|---|---|
| Red Hat Display | 700 | `fonts/RedHatDisplay-Bold.otf` | The name in the logo, headings |
| Red Hat Text | 400 | `fonts/RedHatText-Regular.otf` | Body text, inputs |
| Red Hat Text | 500 | `fonts/RedHatText-Medium.otf` | Buttons, labels, navigation |
| Red Hat Text | 700 | `fonts/RedHatText-Bold.otf` | Emphasis, item names |
| Source Code Pro | 400 | `fonts/SourceCodePro-Regular.otf` | Passwords, keys, shortcuts |
| Source Code Pro | 500 | `fonts/SourceCodePro-Medium.otf` | Digits and symbols picked out in a password |

- Include `tokens/fonts.css` to load them (it expects `fonts/` next to `tokens/`).
- Fallbacks: `system-ui, sans-serif`, and `ui-monospace, monospace` for passwords.
- The logo files contain outlines, so they need no font.
- All three are free under the SIL Open Font License: `fonts/LICENSE-RedHat.txt` and
  `fonts/LICENSE-SourceCodePro.md`. Keep those files with the fonts when you ship them.

## Name and voice

- Write **OwnPass**: one word, capital O and P.
- Tagline (proposed): "Your passwords, on your own server".
- One line: OwnPass is a password manager that you run on your own server.
- Plain and direct. Say what happens ("Passwords are encrypted on the phone"), and claim only what the software does.
- Corners: 8 px on controls, 14 px on panels, one sixth of the size on the icon tile.

## Open items

- No trademark or reverse-image search has been done.
- The tagline needs your approval.
- The icons and colours are not yet applied to the OwnPass projects.
- The older pattern library and first web mockup use Rokkitt. This kit follows the second mockup.
