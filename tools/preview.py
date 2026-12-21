#!/usr/bin/env python3
"""Writes preview.html."""
from pathlib import Path

from generate import COLOURS, NAME, ROOT, TAGLINE, TYPE


def figure(path, bg='#fff', width=320):
    return (f'<figure><div style="background:{bg}"><img src="{path}" width="{width}" alt=""></div>'
            f'<figcaption>{path}</figcaption></figure>')


def section(title, items):
    return f'<h2>{title}</h2><section>{"".join(items)}</section>'


DARK = {'reversed': '#00263E', 'white': '#00263E'}
body = ''
for kind, width in (('horizontal', 320), ('stacked', 180), ('wordmark', 260)):
    body += section(kind.title(), [figure(f'logo/svg/{kind}-{v}.svg', DARK.get(v, '#fff'), width)
                                   for v in ('colour', 'reversed', 'navy', 'black', 'white')])
body += section('Mark', [figure(f'logo/svg/mark{s}-{c}.svg', '#00263E' if c == 'white' else '#fff', 160)
                         for s in ('', '-small') for c in ('green', 'navy', 'white', 'black')])
body += section('Icons', [figure('icons/app-icon.svg', width=160)]
                + [figure(f'icons/favicon-{s}.png', width=s) for s in (16, 32, 48)]
                + [figure('icons/apple-touch-icon.png', width=90), figure('icons/maskable-512.png', width=160)])
body += section('Social', [figure('social/og-image.png', width=480), figure('social/github-social-preview.png', width=480),
                           figure('social/avatar-512.png', width=160),
                           figure('social/linkedin-logo-400.png', width=160), figure('social/linkedin-cover.png', width=960)])
body += section('Colour', [f'<figure><div style="background:{h};width:150px;height:90px"></div>'
                           f'<figcaption><b>{n}</b> {h}<br>{d}</figcaption></figure>'
                           for n, (h, d) in COLOURS.items()])
SAMPLES = {'Red Hat Display': 'OwnPass keeps your keys', 'Red Hat Text': 'Your vault, on a server that you run.',
           'Source Code Pro': 'k7#Qm-2vZx!9pLd  O0 Il1'}
body += section('Typography', [
    f'<div style="width:100%;border-top:1px solid #D8DCE4;padding-top:12px">'
    f'<p style="font:{w} 30px \'{n}\';margin:0">{SAMPLES[n]}</p>'
    f'<figcaption style="max-width:none"><b>{n} {w}</b>: {use}. <a href="fonts/{f}">fonts/{f}</a></figcaption></div>'
    for n, w, f, use in TYPE])
body += '<p>All three fonts are free under the SIL Open Font License, see <a href="fonts/">fonts/</a>.</p>'

faces = ''.join(f"@font-face{{font-family:'{n}';font-weight:{w};src:url(fonts/{f})}}" for n, w, f, _ in TYPE)
(ROOT / 'preview.html').write_text(f'''<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{NAME} brand kit</title><link rel="icon" href="icons/favicon.svg">
<style>{faces}
body{{background:#EEF0F3;color:#00263E;font:15px/1.5 "Red Hat Text",system-ui,sans-serif;margin:0 auto;max-width:1100px;padding:32px}}
h1,h2{{font-family:"Red Hat Display",system-ui,sans-serif}}h2{{margin-top:40px}}
section{{display:flex;flex-wrap:wrap;gap:20px;align-items:flex-end}}figure{{margin:0;max-width:100%}}
figure div{{padding:20px;border-radius:14px;border:1px solid #D8DCE4}}img{{display:block;max-width:100%;height:auto}}
figcaption{{font-size:12px;color:#586179;margin-top:4px;max-width:220px;overflow-wrap:anywhere}}
</style></head><body><h1>{NAME} brand kit</h1><p>{TAGLINE}</p>{body}</body></html>
''')
