#!/usr/bin/env python3
"""Regenerates the OwnPass brand kit. Needs: pip install fonttools cairosvg pillow"""
import io
import json
import math
from pathlib import Path

import cairosvg
from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
GREEN, NAVY, WHITE, BLACK = '#15B588', '#00263E', '#FFFFFF', '#000000'
NAME = 'OwnPass'
TAGLINE = 'Your passwords, on your own server'

# name: (hex, use)
COLOURS = {
    'green': (GREEN, 'Brand colour: the icon tile, sidebars, large surfaces'),
    'navy': (NAVY, 'Text, top bars, dark surfaces'),
    'white': (WHITE, 'The mark on the tile, cards'),
    'porcelain': ('#EEF0F3', 'Page background'),
    'line': ('#D8DCE4', 'Borders and dividers'),
    'muted': ('#586179', 'Secondary text'),
    'green-dark': ('#11826D', 'Buttons, links, focus rings on light'),
    'green-tint': ('#E0F4EE', 'Selected rows'),
    'amber': ('#855F10', 'Warnings, symbols in passwords'),
    'red': ('#B3362B', 'Errors, destructive actions'),
}


def polar(radius, degrees):
    a = math.radians(degrees)
    return radius * math.cos(a), radius * math.sin(a)


def fmt(v):
    return f'{v:.2f}'.rstrip('0').rstrip('.')


def xy(p):
    return f'{fmt(p[0])} {fmt(p[1])}'


def capsule(degrees, inner, outer, half):
    """A spoke with round ends, from radius inner to radius outer (cap centres)."""
    def point(along, across):
        ax, ay = polar(1, degrees)
        return along * ax - across * ay, along * ay + across * ax
    r = f'{fmt(half)} {fmt(half)} 0 0 1'
    return (f'M{xy(point(inner, -half))}L{xy(point(outer, -half))}A{r} {xy(point(outer, half))}'
            f'L{xy(point(inner, half))}A{r} {xy(point(inner, -half))}Z')


def circle(r):
    return f'M{fmt(-r)} 0A{r} {r} 0 1 0 {r} 0A{r} {r} 0 1 0 {fmt(-r)} 0Z'


def polygon(points, degrees):
    out = []
    for u, v in points:
        ax, ay = polar(1, degrees)
        out.append(xy((u * ax - v * ay, u * ay + v * ax)))
    return 'M' + 'L'.join(out) + 'Z'


# The mark, around the centre of the key's bow. Five arms 72 degrees apart; the key is the fifth.
KEY_ANGLE = -18
SPOKES = [270, 198, 126, 54]
MASTER = {
    'spokes': (50, 80, 10), 'ring': 30, 'hole': 10,
    # (along the key, across it); positive across is the toothed side
    'blade': [(22, -10), (80, -10), (90, 0), (80, 10), (71.3, 10), (66, 5), (60.7, 10), (55.3, 5),
              (50, 10), (44.7, 5), (39.3, 10), (22, 10)],
}
# For 32 px and below: heavier strokes and two teeth.
SMALL = {
    'spokes': (54, 78, 13), 'ring': 35, 'hole': 13,
    'blade': [(25, -13), (80, -13), (93, 0), (80, 13), (70, 13), (62, 4), (54, 13), (46, 4), (38, 13), (25, 13)],
}


def parts(cut):
    """Path data of the mark: (ring with hole, everything else)."""
    ring = circle(cut['ring']) + circle(cut['hole'])
    rest = ''.join(capsule(a, *cut['spokes']) for a in SPOKES) + polygon(cut['blade'], KEY_ANGLE)
    return ring, rest


def bounds(cut):
    inner, outer, half = cut['spokes']
    pts = [polar(r, a) for a in SPOKES for r in (inner, outer)]
    xs = [x + s * half for x, _ in pts for s in (-1, 1)]
    ys = [y + s * half for _, y in pts for s in (-1, 1)]
    ax, ay = polar(1, KEY_ANGLE)
    xs += [u * ax - v * ay for u, v in cut['blade']] + [-cut['ring']]
    ys += [u * ay + v * ax for u, v in cut['blade']] + [cut['ring']]
    return min(xs), min(ys), max(xs), max(ys)


def mark(colour, cx, cy, width, cut=MASTER):
    """The mark with the centre of its bounding box at (cx, cy)."""
    x0, y0, x1, y1 = bounds(cut)
    s = width / (x1 - x0)
    ring, rest = parts(cut)
    return (f'<g transform="translate({fmt(cx - s * (x0 + x1) / 2)} {fmt(cy - s * (y0 + y1) / 2)}) scale({s:.5f})" '
            f'fill="{colour}"><path fill-rule="evenodd" d="{ring}"/><path d="{rest}"/></g>')


def rect(x, y, w, h, fill, r=0):
    rx = f' rx="{fmt(r)}"' if r else ''
    return f'<rect x="{fmt(x)}" y="{fmt(y)}" width="{fmt(w)}" height="{fmt(h)}"{rx} fill="{fill}"/>'


def tile(x, y, size, fill=GREEN, colour=WHITE, radius=1 / 6, scale=0.67, cut=MASTER):
    return rect(x, y, size, size, fill, size * radius) + mark(colour, x + size / 2, y + size / 2, size * scale, cut)


FONTS = {k: TTFont(ROOT / 'fonts' / f) for k, f in
         {'display': 'RedHatDisplay-Bold.otf', 'text': 'RedHatText-Medium.otf'}.items()}


def text(string, font, size, x, y, colour, anchor='start'):
    """Text as outlines, baseline at y. Returns (svg, width)."""
    f = FONTS[font]
    glyphs, cmap, hmtx = f.getGlyphSet(), f.getBestCmap(), f['hmtx']
    s = size / f['head'].unitsPerEm
    names = [cmap[ord(c)] for c in string]
    width = sum(hmtx[n][0] for n in names) * s
    x -= {'start': 0, 'middle': width / 2, 'end': width}[anchor]
    pen = SVGPathPen(glyphs, ntos=fmt)
    cursor = x
    for n in names:
        glyphs[n].draw(TransformPen(pen, (s, 0, 0, -s, cursor, y)))
        cursor += hmtx[n][0] * s
    return f'<path fill="{colour}" d="{pen.getCommands()}"/>', width


def ink(string, font, size):
    """Bounding box of the drawn text relative to the origin."""
    f = FONTS[font]
    glyphs, cmap = f.getGlyphSet(), f.getBestCmap()
    s = size / f['head'].unitsPerEm
    pen = BoundsPen(glyphs)
    cursor = 0
    for c in string:
        n = cmap[ord(c)]
        glyphs[n].draw(TransformPen(pen, (s, 0, 0, -s, cursor, 0)))
        cursor += f['hmtx'][n][0] * s
    return pen.bounds


CAP = FONTS['display']['OS/2'].sCapHeight / FONTS['display']['head'].unitsPerEm


def svg(w, h, body, title=NAME):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {fmt(w)} {fmt(h)}" width="{fmt(w)}" '
            f'height="{fmt(h)}" role="img" aria-label="{title}"><title>{title}</title>{body}</svg>\n')


def write(path, content):
    path = ROOT / path
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content)
    return path


def png(source, path, width=None, height=None):
    path = ROOT / path
    path.parent.mkdir(parents=True, exist_ok=True)
    cairosvg.svg2png(url=str(ROOT / source), write_to=str(path), output_width=width, output_height=height)


# Logos

def lockups():
    # Horizontal: tile height 100, cap height 48, gap 28.
    size = 48 / CAP
    x0, _, x1, _ = ink(NAME, 'display', size)
    word = x1 - x0
    # variant: (word colour, tile fill or None for a bare mark, mark colour)
    variants = {
        'colour': (NAVY, GREEN, WHITE),
        'reversed': (WHITE, GREEN, WHITE),
        'navy': (NAVY, None, NAVY),
        'black': (BLACK, None, BLACK),
        'white': (WHITE, None, WHITE),
    }
    for name, (ink_colour, fill, colour) in variants.items():
        def symbol(x, y, s):
            return tile(x, y, s, fill, colour) if fill else mark(colour, x + s / 2, y + s / 2, s)

        # Horizontal, with no padding around it: add clear space where it is placed.
        w = 128 + word
        body = symbol(0, 0, 100) + text(NAME, 'display', size, 128 - x0, 74, ink_colour)[0]
        write(f'logo/svg/horizontal-{name}.svg', svg(w, 100, body))

        sw = max(word, 140)
        body = symbol((sw - 140) / 2, 0, 140) + text(NAME, 'display', size, (sw - word) / 2 - x0, 216, ink_colour)[0]
        descender = ink(NAME, 'display', size)[3]
        write(f'logo/svg/stacked-{name}.svg', svg(sw, 216 + descender, body))

        _, y0, _, y1 = ink(NAME, 'display', size)
        body = text(NAME, 'display', size, -x0, -y0, ink_colour)[0]
        write(f'logo/svg/wordmark-{name}.svg', svg(word, y1 - y0, body))

        for kind in ('horizontal', 'stacked', 'wordmark'):
            png(f'logo/svg/{kind}-{name}.svg', f'logo/png/{kind}-{name}-1200w.png', width=1200)

    for name, colour in {'green': GREEN, 'navy': NAVY, 'white': WHITE, 'black': BLACK}.items():
        for suffix, cut in (('', MASTER), ('-small', SMALL)):
            x0, y0, x1, y1 = bounds(cut)
            side = max(x1 - x0, y1 - y0)
            write(f'logo/svg/mark{suffix}-{name}.svg', svg(side, side, mark(colour, side / 2, side / 2, x1 - x0, cut)))
        png(f'logo/svg/mark-{name}.svg', f'logo/png/mark-{name}-1024.png', 1024, 1024)


# Icons

def icons():
    write('icons/app-icon.svg', svg(512, 512, tile(0, 0, 512)))
    write('icons/favicon.svg', svg(64, 64, tile(0, 0, 64, scale=0.8, cut=SMALL)))
    write('icons/src/apple-touch.svg', svg(180, 180, tile(0, 0, 180, radius=0)))
    # Maskable: the whole mark stays inside the centre circle of 80 percent.
    write('icons/src/maskable.svg', svg(512, 512, tile(0, 0, 512, radius=0, scale=0.6)))

    for s in (16, 32, 48):
        png('icons/favicon.svg', f'icons/favicon-{s}.png', s, s)
    for s in (128, 192, 512, 1024):
        png('icons/app-icon.svg', f'icons/icon-{s}.png', s, s)
    png('icons/src/apple-touch.svg', 'icons/apple-touch-icon.png', 180, 180)
    png('icons/src/maskable.svg', 'icons/maskable-512.png', 512, 512)
    frames = [Image.open(ROOT / f'icons/favicon-{s}.png') for s in (16, 32, 48)]
    frames[-1].save(ROOT / 'icons/favicon.ico', sizes=[(16, 16), (32, 32), (48, 48)], append_images=frames[:-1])

    write('icons/site.webmanifest', json.dumps({
        'name': NAME, 'short_name': NAME, 'theme_color': NAVY, 'background_color': '#EEF0F3', 'display': 'standalone',
        'icons': [
            {'src': '/icon-192.png', 'sizes': '192x192', 'type': 'image/png'},
            {'src': '/icon-512.png', 'sizes': '512x512', 'type': 'image/png'},
            {'src': '/maskable-512.png', 'sizes': '512x512', 'type': 'image/png', 'purpose': 'maskable'},
        ]}, indent=2) + '\n')
    write('icons/head-snippet.html', '\n'.join([
        '<link rel="icon" href="/favicon.ico" sizes="48x48">',
        '<link rel="icon" href="/favicon.svg" type="image/svg+xml">',
        '<link rel="apple-touch-icon" href="/apple-touch-icon.png">',
        '<link rel="manifest" href="/site.webmanifest">',
        f'<meta name="theme-color" content="{NAVY}">']) + '\n')

    # Chrome extension, with the names it uses now.
    png('icons/favicon.svg', 'platforms/chrome-extension/icon-16.png', 16, 16)
    png('icons/app-icon.svg', 'platforms/chrome-extension/icon-48.png', 48, 48)
    png('icons/app-icon.svg', 'platforms/chrome-extension/icon-128.png', 128, 128)


def android():
    """Adaptive icon as vectors: 108 dp canvas, the mark within the 66 dp safe circle."""
    x0, y0, x1, y1 = bounds(MASTER)
    scale = 0.31  # the farthest point is about 97 units from the centre
    ring, rest = parts(MASTER)
    write('platforms/android/drawable/ic_mark.xml', f'''<?xml version="1.0" encoding="utf-8"?>
<vector xmlns:android="http://schemas.android.com/apk/res/android"
    android:width="108dp" android:height="108dp"
    android:viewportWidth="108" android:viewportHeight="108">
    <group android:scaleX="{scale}" android:scaleY="{scale}"
        android:translateX="{54 - scale * (x0 + x1) / 2:.3f}" android:translateY="{54 - scale * (y0 + y1) / 2:.3f}">
        <path android:fillColor="#FFFFFF" android:fillType="evenOdd" android:pathData="{ring}"/>
        <path android:fillColor="#FFFFFF" android:pathData="{rest}"/>
    </group>
</vector>
''')


# Social images

def social():
    write('social/avatar.svg', svg(512, 512, tile(0, 0, 512, radius=0, scale=0.62)))
    png('social/avatar.svg', 'social/avatar-512.png', 512, 512)
    for name, w, h in (('og-image', 1200, 630), ('github-social-preview', 1280, 640)):
        size = 140
        x0, _, x1, _ = ink(NAME, 'display', size)
        total = 200 + 56 + (x1 - x0)
        left = (w - total) / 2
        top = h / 2 - 150
        body = (rect(0, 0, w, h, NAVY) + tile(left, top, 200)
                + text(NAME, 'display', size, left + 256 - x0, top + 100 + size * CAP / 2, WHITE)[0]
                + text(TAGLINE, 'text', 44, w / 2, top + 310, '#E0F4EE', 'middle')[0])
        write(f'social/{name}.svg', svg(w, h, body, f'{NAME}: {TAGLINE}'))
        png(f'social/{name}.svg', f'social/{name}.png', w, h)
    linkedin()


def linkedin():
    """Company page logo and cover. The page logo covers the lower left of the cover, so the text sits right."""
    write('social/linkedin-logo.svg', svg(400, 400, tile(0, 0, 400, radius=0, scale=0.67)))
    png('social/linkedin-logo.svg', 'social/linkedin-logo-400.png', 400, 400)

    # The tagline and a masked password field.
    w, h = 4200, 700
    body = rect(0, 0, w, h, NAVY)
    for line, y in (('Your passwords,', 315), ('on your own server', 520)):
        body += text(line, 'display', 170, 1250, y, WHITE)[0]
    body += rect(2980, 270, 960, 160, WHITE, 32)
    body += ''.join(f'<circle cx="{3080 + i * 68}" cy="350" r="22" fill="{NAVY}"/>' for i in range(10))
    body += rect(3750, 300, 8, 100, GREEN)
    write('social/linkedin-cover.svg', svg(w, h, body, f'{NAME}: {TAGLINE}'))
    png('social/linkedin-cover.svg', 'social/linkedin-cover.png', w, h)


# Tokens

# (family, weight, file, use)
TYPE = [
    ('Red Hat Display', 700, 'RedHatDisplay-Bold.otf', 'The name in the logo, headings'),
    ('Red Hat Text', 400, 'RedHatText-Regular.otf', 'Body text, inputs'),
    ('Red Hat Text', 500, 'RedHatText-Medium.otf', 'Buttons, labels, navigation'),
    ('Red Hat Text', 700, 'RedHatText-Bold.otf', 'Emphasis, item names'),
    ('Source Code Pro', 400, 'SourceCodePro-Regular.otf', 'Passwords, keys, shortcuts'),
    ('Source Code Pro', 500, 'SourceCodePro-Medium.otf', 'Digits and symbols picked out in a password'),
]


def tokens():
    write('tokens/fonts.css', ''.join(
        f"@font-face {{ font-family: '{n}'; font-weight: {w}; font-display: swap; src: url(../fonts/{f}) format('opentype'); }}\n"
        for n, w, f, _ in TYPE))
    write('tokens/colors.css', ':root {\n' + ''.join(
        f'    --op-{n}: {h.lower()};\n' for n, (h, _) in COLOURS.items()) + '''
    --op-font-display: 'Red Hat Display', system-ui, sans-serif;
    --op-font-text: 'Red Hat Text', system-ui, sans-serif;
    --op-font-mono: 'Source Code Pro', ui-monospace, monospace;

    --op-radius-control: 8px;
    --op-radius-panel: 14px;
}
''')
    write('tokens/tokens.json', json.dumps({
        'color': {n: {'$type': 'color', '$value': h, '$description': d} for n, (h, d) in COLOURS.items()},
        'font': {n: {'$type': 'fontFamily', '$value': v} for n, v in (
            ('display', ['Red Hat Display', 'system-ui', 'sans-serif']),
            ('text', ['Red Hat Text', 'system-ui', 'sans-serif']),
            ('mono', ['Source Code Pro', 'ui-monospace', 'monospace']))},
        'radius': {n: {'$type': 'dimension', '$value': {'value': v, 'unit': 'px'}} for n, v in (('control', 8), ('panel', 14))},
    }, indent=2) + '\n')
    write('platforms/android/values/colors.xml', '<?xml version="1.0" encoding="utf-8"?>\n<resources>\n' + ''.join(
        f'    <color name="op_{n.replace("-", "_")}">{h}</color>\n' for n, (h, _) in COLOURS.items())
        + '    <!-- Names the app uses now -->\n'
        + f'    <color name="op_green_light">{GREEN}</color>\n    <color name="op_blue_dark">{NAVY}</color>\n</resources>\n')


if __name__ == '__main__':
    lockups()
    icons()
    android()
    social()
    tokens()
