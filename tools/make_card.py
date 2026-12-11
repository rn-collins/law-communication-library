"""Render og-card.png (1200x630), the site's link-preview card.

The strip is the real 1970 Controlled Substances Act, Schedule I (c), items (15) and (16),
84 Stat. 1249 (public domain), cut by tools/make_scans.py into tools/card-strip.png.
It runs flat and full width. No state is named or coloured, so nothing reads as "legal here".
No article count and no card date, because the card is static.
Run from the repo root: python3 tools/make_card.py
"""
import os, sys
from playwright.sync_api import sync_playwright
from PIL import Image

FONTS = ('https://fonts.googleapis.com/css2?family=Archivo:wdth,wght@62..125,100..900'
         '&family=Source+Serif+4:opsz,wght@8..60,400..700&display=swap')
PAGE = f'''<!doctype html><meta charset="utf-8"><link rel="stylesheet" href="{FONTS}"><style>
*{{box-sizing:border-box;margin:0}}
body{{width:1200px;height:630px;background:#1F3D2B;color:#F7F4EA;font-family:Archivo;position:relative;overflow:hidden}}
h1{{position:absolute;left:52px;top:20px;font-size:109px;line-height:1.04;font-weight:900;font-stretch:125%;letter-spacing:-.025em}}
h1 span{{display:block;white-space:nowrap}}
h1 mark{{display:inline-block;background:#F2D14B;color:#16140F;padding:0 .08em .07em;margin:.045em 0 0 -.04em}}
.scan{{position:absolute;left:0;top:274px;width:1200px;height:189px;background:url(tools/card-strip.png)}}
.lab{{position:absolute;right:48px;top:274px;height:189px;display:flex;flex-direction:column;justify-content:center;text-align:right;color:#1F3D2B;font:800 34px/1.15 Archivo}}
.what{{position:absolute;left:52px;top:463px;height:87px;line-height:85px;font-family:"Source Serif 4";font-weight:600;font-size:43px;white-space:nowrap}}
.foot{{position:absolute;left:0;right:0;bottom:0;height:80px;background:#F7F4EA;color:#16140F;display:flex;align-items:center;padding:0 48px 0 52px;gap:18px}}
.foot b{{font-size:41px;font-weight:900;font-stretch:112%;letter-spacing:-.015em;white-space:nowrap}}
.foot span{{margin-left:auto;font-size:33px;font-weight:600;white-space:nowrap}}
.foot img{{width:56px;height:56px;display:block}}
</style>
<h1><span>Wait, is this</span><span><mark>actually</mark> legal?</span></h1>
<div class="scan"></div>
<p class="lab"><span>Schedule I,</span><span>1970</span></p>
<p class="what">US psychedelic law, explained in plain English</p>
<div class="foot"><img src="icon-192.png"><b>The Psychedelic Law Library</b><span>by RN Collins</span></div>'''

if __name__ == '__main__':
    open('_card.html', 'w').write(PAGE)
    try:
        with sync_playwright() as p:
            b = p.chromium.launch(executable_path='/Applications/Google Chrome.app/Contents/MacOS/Google Chrome')
            pg = b.new_page(viewport={'width': 1200, 'height': 630})
            pg.goto('file://' + os.path.abspath('_card.html'), wait_until='networkidle')
            pg.evaluate('document.fonts.ready')
            ok = pg.evaluate('''() => [document.fonts.check('900 40px Archivo'), document.fonts.check('600 30px "Source Serif 4"')]''')
            if not all(ok):
                sys.exit(f'fonts not loaded: {ok}')
            boxes = pg.evaluate('''() => Object.fromEntries(['h1','mark','.scan','.lab','.what','.foot b','.foot span'].map(s => {const r=document.querySelector(s).getBoundingClientRect(); return [s,[r.left,r.top,r.right,r.bottom].map(Math.round)]}))''')
            print(boxes)
            pg.screenshot(path='og-card.png')
            b.close()
    finally:
        os.remove('_card.html')
    im = Image.open('og-card.png').convert('RGB')
    im.save('og-card.png', optimize=True)
    print(im.size, os.path.getsize('og-card.png'))
