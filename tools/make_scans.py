"""Make highlighted statute scans from official public-domain PDFs.

Usage: python3 tools/make_scans.py <dir-with-pdfs> <out-dir>
Needs pdftoppm/pdftotext (poppler) and Pillow.
Sources (downloaded by hand, URLs recorded in img/scans/CREDITS.md):
  stat84.pdf  https://www.govinfo.gov/content/pkg/STATUTE-84/pdf/STATUTE-84-Pg1236.pdf  (page 14 = 84 Stat. 1249)
  sb290.pdf   https://content.leg.colorado.gov/sites/default/files/2023a_290_signed.pdf (page 3)
"""
import re, subprocess, sys, os
from PIL import Image, ImageDraw

SRC, OUT = sys.argv[1], sys.argv[2]
DPI = 200
HL = (242, 209, 75)  # highlighter #F2D14B

def words(pdf, page):
    x = subprocess.run(['pdftotext', '-f', str(page), '-l', str(page), '-bbox', pdf, '-'],
                       capture_output=True, text=True).stdout
    return [(float(a), float(b), float(c), float(d), w) for a, b, c, d, w in
            re.findall(r'xMin="([\d.]+)" yMin="([\d.]+)" xMax="([\d.]+)" yMax="([\d.]+)">([^<]*)<', x)]

def render(pdf, page):
    base = os.path.join(OUT, '_tmp')
    subprocess.run(['pdftoppm', '-f', str(page), '-l', str(page), '-r', str(DPI), '-gray', '-png', '-singlefile', pdf, base], check=True)
    return Image.open(base + '.png').convert('RGB')

def highlight(img, boxes):
    k = DPI / 72
    over = Image.new('RGB', img.size, (255, 255, 255))
    d = ImageDraw.Draw(over)
    for x0, y0, x1, y1 in boxes:
        d.rectangle([x0 * k - 4, y0 * k - 1, x1 * k + 4, y1 * k + 3], fill=HL)
    # multiply: ink stays dark, paper turns yellow under the marker
    from PIL import ImageChops
    return ImageChops.multiply(img, over)

def line_boxes(ws, starts):
    """Boxes covering every word on the same line as a word matching any start pattern."""
    out = []
    for x0, y0, x1, y1, w in ws:
        if any(re.fullmatch(p, w) for p in starts):
            line = [b for b in ws if abs(b[1] - y0) < 2 and b[0] >= x0 - 30]
            out.append((min(b[0] for b in line), y0, max(b[2] for b in line), max(b[3] for b in line)))
    return out

def crop(img, box_pt):
    k = DPI / 72
    return img.crop(tuple(int(v * k) for v in box_pt))

# 1. Controlled Substances Act 1970, 84 Stat. 1249: Schedule I (c) hallucinogenic substances
pdf = os.path.join(SRC, 'stat84.pdf')
ws = words(pdf, 14)
boxes = [(b[0], b[1], b[2], b[3]) for b in ws if b[4] in ('Psilocybin.', 'Psilocyn.')]
img = highlight(render(pdf, 14), boxes)
# hero strip: items (14) to (17), psilocybin and psilocyn highlighted
crop(img, (95, 592.5, 430, 635)).save(os.path.join(OUT, 'csa-1970-strip.jpg'), quality=82, optimize=True, progressive=True)
crop(img, (60, 380, 430, 640)).save(os.path.join(OUT, 'csa-1970-schedule-i-psilocybin.jpg'), quality=80, optimize=True, progressive=True)
# link-preview card strip: items (15) and (16) only, enlarged from the scan's own 150 ppi pixels.
# 8.5 px per point; the curve firms up the soft edges of the enlargement, nothing is redrawn.
# Only the two lines' own rows are used, so no half-cut neighbour shows; blank paper continues above, below and right.
def card_strip(pdf, page, boxes, x0=102.3, y0=602.88, x1=190, y1=623.04, k=8.5, w=1200, pad=9):
    base = os.path.join(OUT, '_card')
    subprocess.run(['pdfimages', '-f', str(page), '-l', str(page), '-png', pdf, base], check=True)
    raw = Image.open(base + '-000.png').convert('L')
    os.remove(base + '-000.png')
    s = 150 / 72
    ih = round((y1 - y0) * k)
    # the tail of the "y" in Psilocyn hangs one row into line (17): keep that row for that letter only
    tail = raw.crop((333, round(y1 * s), 342, round(y1 * s) + 1))
    text = Image.new('L', (round(x1 * s) - round(x0 * s), round(y1 * s) - round(y0 * s) + 1), 255)
    text.paste(raw.crop((round(x0 * s), round(y0 * s), round(x1 * s), round(y1 * s))), (0, 0))
    text.paste(tail, (333 - round(x0 * s), text.height - 1))
    text = text.resize((round((x1 - x0) * k), round(text.height * k / s)), Image.LANCZOS)
    im = Image.new('L', (w, ih + 2 * pad), 255)
    im.paste(text, (0, pad))
    lo, hi = 70, 205
    im = im.point([max(22, min(250, round(22 + 228 * (lambda t: t * t * (3 - 2 * t))(max(0, min(1, (v - lo) / (hi - lo))))))) for v in range(256)])
    im = Image.merge('RGB', [im] * 3)
    over = Image.new('RGB', im.size, (247, 244, 234))
    d = ImageDraw.Draw(over)
    for a, b, c, e in boxes:
        d.rectangle([(a - x0) * k - 12, (b - y0) * k + pad - 8, (c - x0) * k + 10, (e - y0) * k + pad + 2], fill=HL)
    from PIL import ImageChops
    return ImageChops.multiply(im, over)
card_strip(pdf, 14, boxes).save(os.path.join('tools', 'card-strip.png'), optimize=True)

# 2. Colorado SB 23-290 (signed), page 3: "Healing center" means
pdf = os.path.join(SRC, 'sb290.pdf')
ws = words(pdf, 3)
y = [b for b in ws if b[4] == '&quot;HEALING'][0][1]
lines = sorted({round(b[1]) for b in ws if y - 1 <= b[1] <= y + 50})
boxes = []
for ly in lines:
    l = [b for b in ws if abs(b[1] - ly) < 2]
    boxes.append((min(b[0] for b in l), ly, max(b[2] for b in l), max(b[3] for b in l)))
img = highlight(render(pdf, 3), boxes)
crop(img, (70, y - 44, 560, min(y + 110, 780))).save(os.path.join(OUT, 'colorado-sb23-290-healing-center.jpg'), quality=80, optimize=True, progressive=True)
os.remove(os.path.join(OUT, '_tmp.png'))
print('ok')
