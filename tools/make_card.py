"""Render og-card.png (1200x630), the site's link-preview card.

Every tile is one colour on purpose: at feed size a coloured state beside the word
"legal" would read as "legal here", and a caveat would be too small to read.
No article count and no date, because the card is static.
Run from the repo root: python3 tools/make_card.py
"""
import os, sys
sys.path.insert(0, 'tools')
from restyle import GRID
from playwright.sync_api import sync_playwright
from PIL import Image

FONTS = ('https://fonts.googleapis.com/css2?family=Archivo:wdth,wght@62..125,100..900'
         '&family=Source+Serif+4:opsz,wght@8..60,400..700&display=swap')
T, G = 42, 4
tiles = ''.join(f'<i style="left:{c * (T + G)}px;top:{r * (T + G)}px">{k}</i>' for k, (r, c) in GRID.items())
PAGE = f'''<!doctype html><meta charset="utf-8"><link rel="stylesheet" href="{FONTS}"><style>
*{{box-sizing:border-box;margin:0}}
body{{width:1200px;height:630px;background:#1F3D2B;color:#F7F4EA;font-family:Archivo;position:relative;overflow:hidden}}
h1{{position:absolute;left:52px;top:42px;font-size:101px;line-height:1.04;font-weight:900;font-stretch:125%;letter-spacing:-.025em}}
h1 span{{display:block;white-space:nowrap}}
h1 mark{{display:inline-block;background:#F2D14B;color:#16140F;padding:0 .08em .07em;margin:.05em 0 .05em -.04em}}
.map{{position:absolute;left:{1200 - 48 - 12 * T - 11 * G}px;top:52px;width:{12 * T + 11 * G}px;height:{8 * T + 7 * G}px}}
.map i{{position:absolute;width:{T}px;height:{T}px;background:#E3EADF;color:#1F3D2B;border-radius:3px;font:700 17px/{T}px Archivo;text-align:center}}
.what{{position:absolute;left:{1200 - 48 - 12 * T - 11 * G}px;top:426px;font:600 37px/1.12 "Source Serif 4";color:#F7F4EA}}
.foot{{position:absolute;left:0;right:0;bottom:0;height:104px;background:#F7F4EA;color:#16140F;display:flex;align-items:center;padding:0 48px 0 52px;gap:20px}}
.foot b{{font-size:41px;font-weight:900;font-stretch:112%;letter-spacing:-.015em;white-space:nowrap}}
.foot span{{margin-left:auto;font-size:33px;font-weight:600;white-space:nowrap}}
.foot img{{width:60px;height:60px;display:block}}
</style>
<h1><span>Wait, is</span><span>this</span><span><mark>actually</mark></span><span>legal?</span></h1>
<div class="map">{tiles}</div>
<p class="what">US psychedelic law,<br>explained in plain English</p>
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
            boxes = pg.evaluate('''() => Object.fromEntries(['h1','mark','.map','.what','.foot b','.foot span'].map(s => {const r=document.querySelector(s).getBoundingClientRect(); return [s,[r.left,r.top,r.right,r.bottom].map(Math.round)]}))''')
            print(boxes)
            pg.screenshot(path='og-card.png')
            b.close()
    finally:
        os.remove('_card.html')
    im = Image.open('og-card.png').convert('RGB')
    im.save('og-card.png', optimize=True)
    print(im.size, os.path.getsize('og-card.png'))
