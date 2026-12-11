"""Favicon set: a forest section sign (§) on a highlighter square.
Glyph: "§" from Archivo Black (wdth 100, wght 900), OFL, outline in tools/section-glyph-archivo-black.path.
Usage: python3 tools/make_icons.py   (needs Playwright + Chrome, Pillow)"""
import os
from PIL import Image
from playwright.sync_api import sync_playwright
P = open('tools/section-glyph-archivo-black.path').read()
FOREST, HL = '#1F3D2B', '#F2D14B'

def svg(rx, h=27):
    s = h / 884; tx = 16 - (54 + 559 / 2) * s; ty = 16.3 + (700 - 884 / 2) * s
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32"><rect width="32" height="32" rx="{rx}" fill="{HL}"/>'
            f'<path transform="translate({tx:.3f} {ty:.3f}) scale({s:.5f} {-s:.5f})" fill="{FOREST}" d="{P}"/></svg>')

HAND = open('tools/favicon-16-hand.svg').read()   # hand-drawn on the 16 px grid, open counters
open('favicon.svg', 'w').write(HAND)
open('tools/_glyph.svg', 'w').write(svg(6))
full = svg(0)
open('tools/_full.svg', 'w').write(full)
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome")
    def shot(src, size, out):
        pg = b.new_page(viewport={'width': size, 'height': size})
        open('tools/_w.html', 'w').write(f'<html><body style="margin:0;background:transparent"><img src="file://{os.path.abspath(src)}" width={size} height={size} style="display:block"></body></html>')
        pg.goto('file://' + os.path.abspath('tools/_w.html'))
        pg.wait_for_timeout(200); pg.screenshot(path=out, omit_background=True); pg.close()
    for size, out, src in [(16, 'tools/_16.png', 'favicon.svg'), (32, 'tools/_32.png', 'tools/_glyph.svg'),
                           (180, 'apple-touch-icon.png', 'tools/_full.svg'), (192, 'icon-192.png', 'tools/_full.svg'),
                           (512, 'icon-512.png', 'tools/_full.svg'), (32, 'icon-32.png', 'tools/_glyph.svg')]:
        shot(src, size, out)
    b.close()
Image.open('tools/_32.png').save('favicon.ico', sizes=[(16, 16), (32, 32)], append_images=[Image.open('tools/_16.png')])
for f in ('tools/_16.png', 'tools/_32.png', 'tools/_full.svg', 'tools/_w.html', 'tools/_glyph.svg'):
    os.remove(f)
print('icons ok')
