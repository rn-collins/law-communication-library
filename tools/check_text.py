"""Check that the redesign changes no article text: compare every page with main.

    git fetch origin && python3 tools/check_text.py [base-ref, default origin/main]

Allowed differences: the 16 opening quote marks in 018, and the freshness note, which
moves into the record box. Pull quotes and scans are taken out before comparing.
"""
import glob, html, re, subprocess, sys

BASE = sys.argv[1] if len(sys.argv) > 1 else 'origin/main'
show = lambda f: subprocess.run(['git', 'show', f'{BASE}:{f}'], capture_output=True, text=True, check=True).stdout
sha = subprocess.run(['git', 'rev-parse', BASE], capture_output=True, text=True, check=True).stdout.strip()
w = lambda t: re.sub(r'\s+', ' ', html.unescape(re.sub('<[^>]+>', '', t))).strip()
prose = lambda t: re.search(r'<div class="prose"[^>]*>(.*?)</div> <nav class="doc-nav"', t, re.S).group(1)
NOTE = re.compile(r'<p class="freshness-note"[^>]*>Last reviewed: (.*?) &middot;.*?</p>\s*', re.S)
bad, quotes, scans, marks, updated = [], 0, 0, 0, []
files = sorted(glob.glob('articles/*/index.html'))
for f in files:
    o, s = show(f), open(f, encoding='utf-8').read()
    a, b = NOTE.sub('', prose(o)), prose(s)
    quotes += b.count('class="pull"'); scans += b.count('class="in-scan"')
    for m in re.finditer(r'<aside class="pull"[^>]*><p>(.*?)</p></aside>', b):
        if html.unescape(m.group(1)) not in w(re.findall(r'<p>.*?</p>', b[:m.start()], re.S)[-1]):
            bad.append(('quote not beside its source', f))
    b = re.sub(r'\n<aside class="pull".*?</aside>|\n<figure class="in-scan">.*?</figure>', '', b, flags=re.S)
    if 'common-myths' in f:
        a, marks = re.subn('(<h2 id="[^"]*">)\u201d', '\\1\u201c', a)
    if a.strip() != b.strip():
        bad.append(('body', f))
    for what, pat in (('h1', r'<h1[^>]*>.*?</h1>'), ('title', r'<title>.*?</title>'), ('description', r'<meta name="description"[^>]*>'),
                      ('modified date', r'<meta property="article:modified_time"[^>]*>|"dateModified":\s*"[^"]*"')):
        if re.findall(pat, o, re.S) != re.findall(pat, s, re.S):
            bad.append((what, f))
    date = NOTE.search(o).group(1)
    box = w(re.search(r'<p class="rec">(.*?)</p>', s, re.S).group(1))
    if f'Reviewed {date} ·' not in box:
        bad.append(('review label', f, date, box))
    if date != 'August 2026':
        updated.append(f'{box.split(" ")[0]} {date}')
if show('sitemap.xml') != open('sitemap.xml', encoding='utf-8').read():
    bad.append(('sitemap differs from main',))
print(f'base {BASE} {sha[:7]}: {len(files)} articles, {quotes} quotes, {scans} scans, {marks} quote marks fixed in 018')
print('labels other than August 2026:', updated)
print('problems:', bad)
sys.exit(bool(bad))
