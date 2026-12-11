"""Restyle the built site to "The map, highlighted" (Dec 2026).

The repo holds only built Astro output, so this script edits the HTML in place.
Run it on main's pages: it asserts that every pattern it replaces is found, and it
refuses to run twice. Article text is edited on main only; to bring an edit in:

    git merge --no-commit origin/main
    git checkout origin/main -- $(git ls-tree -r --name-only origin/main | grep '\\.html$') \\
        article-manifest.json apple-touch-icon.png icon-192.png icon-32.png sitemap.xml
    python3 tools/restyle.py && python3 tools/make_icons.py && python3 tools/check_text.py

    python3 tools/restyle.py            # from the repo root

Inputs: data/state-status.json (official-source statuses), article-manifest.json,
articles/*/index.html. Output: rewritten HTML files and article-manifest.json.
"""
import glob, html, json, re, sys

ROOT = '.'
OVERVIEW = 'psychedelic-legal-status-by-state-a-plain-english-overview'
MARK = '<link rel="stylesheet" href="/assets/site.css'
CSS_LINK = '<link rel="stylesheet" href="/assets/site.css?v=20261211">'
OLD_FONTS = ('https://fonts.googleapis.com/css2?family=Brygada+1918:ital,wght@0,400..600;1,400'
             '&family=Gentium+Book+Plus:ital,wght@0,400;0,700;1,400&family=Spline+Sans:wght@400..600'
             '&family=Spline+Sans+Mono:wght@400..600&display=swap')
NEW_FONTS = ('https://fonts.googleapis.com/css2?family=Archivo:wdth,wght@62..125,100..900'
             '&family=Source+Serif+4:ital,opsz,wght@0,8..60,400..700;1,8..60,400..700'
             '&family=Spline+Sans+Mono:wght@400..600&display=swap')
OLD_ICON = ("<rect width='16' height='16' fill='%23faf8f3'/><text y='12' x='2' font-size='12' "
            "fill='%232f5d44' font-family='monospace'>§</text>")
NEW_ICON = ("<rect width='16' height='16' fill='%231F3D2B'/><rect x='3' y='2' width='10' height='12' "
            "fill='%23F2D14B'/><text y='12' x='4.5' font-size='11' font-weight='700' fill='%2316140F' "
            "font-family='sans-serif'>§</text>")
ICONS = ('<link rel="icon" href="/favicon.ico" sizes="32x32"><link rel="icon" href="/favicon.svg" type="image/svg+xml">'
         '<link rel="manifest" href="/site.webmanifest"><meta name="theme-color" content="#1F3D2B">')
CID = 'data-astro-cid-5hce7sga'
PITCH = ('<aside class="pitch" aria-labelledby="pitch-title"><div class="pitch-in">'
         '<h2 id="pitch-title">Need your rules in plain English?</h2>'
         '<p>I&#39;m RN Collins, a neuroscientist and law student. I turn statutes into pages that businesses and service centers, clinics and practices, workplaces and advocacy groups can act on.</p>'
         '<p>This library is one example. I also build guides, explainers and small tools.</p>'
         '<p>Reading at home? <a href="https://github.com/rn-collins/law-communication-library/issues" target="_blank" rel="noopener">Tell me the question this library didn&#39;t answer.</a></p>'
         '<p class="pitch-links"><a class="pitch-cta" href="https://rn-selected-work.vercel.app/" target="_blank" rel="noopener">See what I&#39;ve built ↗</a> '
         '<a class="pitch-dm" href="https://www.linkedin.com/in/rn-collins/" target="_blank" rel="noopener">Message me on LinkedIn</a></p>'
         '</div></aside>')
OLD_HEADER = (f'<header class="site-header" {CID}> <div class="wrap" {CID}> <a class="brand" href="/" {CID}> '
              f'<span class="mark" {CID}>§</span> <span class="name" {CID}>The Psychedelic Law Library</span> </a> '
              f'<nav {CID}> <a href="/#sections" {CID}>Browse</a> '
              f'<a href="/articles/do-i-need-a-lawyer-for-my-psychedelic-question" {CID}>Do I need a lawyer?</a> '
              f'<a href="/articles/psychedelic-law-101-what-is-actually-legal-in-the-us" {CID}>Start here</a> </nav> </div> </header>')
NEW_HEADER = (f'<header class="site-header" {CID}> <div class="wrap" {CID}> '
              f'<a class="brand" href="/" aria-label="The Psychedelic Law Library, home" {CID}> '
              f'<span class="mark" aria-hidden="true" {CID}>§</span> '
              f'<span class="name" {CID}><span class="the">The </span>Psychedelic <span class="ll">Law Library</span></span> </a> '
              f'<nav aria-label="Main" {CID}> <a class="nav-wide" href="/#map" {CID}>State map</a> '
              f'<a href="/#sections" {CID}>Browse</a> '
              f'<a class="nav-wide" href="/articles/psychedelic-law-101-what-is-actually-legal-in-the-us" {CID}>Start here</a> '
              f'<a class="nav-wide" href="/articles/do-i-need-a-lawyer-for-my-psychedelic-question" {CID}>Do I need a lawyer?</a> '
              f'</nav> </div> </header>')
NOTICE_OLD = ('<div style="background:#FFF8E7;border-left:4px solid #B8842A;padding:12px 16px;font-size:13px;'
              'color:#5A4000;border-radius:0 4px 4px 0;"><strong>Note:</strong> This is a plain-English reference, '
              'not legal advice, and does not create an attorney-client relationship. Consult a licensed attorney '
              'for guidance on your specific situation.</div>')
NOTICE_NEW = ('<div class="notice-bar" role="note"><div class="in"><strong>Note:</strong> This is a plain-English '
              'reference, not legal advice, and does not create an attorney-client relationship. Consult a licensed '
              'attorney for guidance on your specific situation.</div></div>')
RECORD_OLD = ('<aside aria-label="Article record" style="max-width:1180px;margin:0 auto;padding:12px 24px;'
              'background:#eef4ef;border-bottom:1px solid #cad9ce;color:#294636;font:13px/1.5 system-ui,sans-serif">')
RECORD_NEW = '<aside aria-label="Article record" class="record-bar">'
GH = ('<p><a href="https://github.com/rn-collins/law-communication-library" target="_blank" '
      'rel="noopener noreferrer">View source on GitHub ↗</a></p>')
FOOT_OLD = f'</div> {GH}</footer>'
FOOT_NEW = (f'<a class="foot-src" href="https://github.com/rn-collins/law-communication-library" target="_blank" '
            f'rel="noopener noreferrer">Source on GitHub</a> </div></footer>')
MORE_OLD = ('<div style="text-align:center;padding:.75rem 1rem;font-size:.7rem;border-top:1px solid rgba(0,0,0,.1);'
            'margin-top:{}">See all tools and projects at <a href="https://rn-selected-work.vercel.app/work" '
            'target="_blank" rel="noopener" style="color:#1B7A68;text-decoration:none">RN Selected Work</a>.</div>')
MORE_NEW = ('<div class="more-line">See all tools and projects at <a href="https://rn-selected-work.vercel.app/" '
            'target="_blank" rel="noopener">RN Selected Work</a>.</div>')

STATES = {"AL": "Alabama", "AK": "Alaska", "AZ": "Arizona", "AR": "Arkansas", "CA": "California", "CO": "Colorado",
          "CT": "Connecticut", "DE": "Delaware", "FL": "Florida", "GA": "Georgia", "HI": "Hawaiʻi", "ID": "Idaho",
          "IL": "Illinois", "IN": "Indiana", "IA": "Iowa", "KS": "Kansas", "KY": "Kentucky", "LA": "Louisiana",
          "ME": "Maine", "MD": "Maryland", "MA": "Massachusetts", "MI": "Michigan", "MN": "Minnesota",
          "MS": "Mississippi", "MO": "Missouri", "MT": "Montana", "NE": "Nebraska", "NV": "Nevada",
          "NH": "New Hampshire", "NJ": "New Jersey", "NM": "New Mexico", "NY": "New York", "NC": "North Carolina",
          "ND": "North Dakota", "OH": "Ohio", "OK": "Oklahoma", "OR": "Oregon", "PA": "Pennsylvania",
          "RI": "Rhode Island", "SC": "South Carolina", "SD": "South Dakota", "TN": "Tennessee", "TX": "Texas",
          "UT": "Utah", "VT": "Vermont", "VA": "Virginia", "WA": "Washington", "WV": "West Virginia",
          "WI": "Wisconsin", "WY": "Wyoming"}
# tile grid (row, col) on a 12 x 8 grid
GRID = {"AK": (0, 0), "ME": (0, 11), "VT": (1, 10), "NH": (1, 11),
        "WA": (2, 1), "ID": (2, 2), "MT": (2, 3), "ND": (2, 4), "MN": (2, 5), "IL": (2, 6), "WI": (2, 7),
        "MI": (2, 8), "NY": (2, 9), "RI": (2, 10), "MA": (2, 11),
        "OR": (3, 1), "NV": (3, 2), "WY": (3, 3), "SD": (3, 4), "IA": (3, 5), "IN": (3, 6), "OH": (3, 7),
        "PA": (3, 8), "NJ": (3, 9), "CT": (3, 10),
        "CA": (4, 1), "UT": (4, 2), "CO": (4, 3), "NE": (4, 4), "MO": (4, 5), "KY": (4, 6), "WV": (4, 7),
        "VA": (4, 8), "MD": (4, 9), "DE": (4, 10),
        "AZ": (5, 2), "NM": (5, 3), "KS": (5, 4), "AR": (5, 5), "TN": (5, 6), "NC": (5, 7), "SC": (5, 8),
        "OK": (6, 4), "LA": (6, 5), "MS": (6, 6), "AL": (6, 7), "GA": (6, 8),
        "HI": (7, 0), "TX": (7, 4), "FL": (7, 9)}
assert len(GRID) == 50 and set(GRID) == set(STATES)


def sub1(s, old, new, label, path, count=1):
    n = s.count(old)
    if n != count:
        sys.exit(f'{path}: expected {count} x {label}, found {n}')
    return s.replace(old, new)


def coverage(manifest):
    """Articles that mention each state, ranked: state in title first, then by mention count."""
    cov = {k: [] for k in STATES}
    for a in manifest['articles']:
        s = open(f"articles/{a['slug']}/index.html", encoding='utf-8').read()
        m = re.search(r'<div class="prose[^>]*>(.*?)<nav class="doc-nav', s, re.S)
        body = html.unescape(re.sub('<[^>]+>', ' ', m.group(1)))
        for k, name in STATES.items():
            pat = r'\bHawai(?:ʻ|\')?i\b' if k == 'HI' else r'\b' + re.escape(name) + r'\b'
            if k == 'WA':
                pat = r'\bWashington\b(?!,? D\.?C)'
            n = len(re.findall(pat, body))
            if n:
                in_title = bool(re.search(pat, a['title']))
                cov[k].append((in_title, n, a['title'], a['slug']))
    for k in cov:
        cov[k].sort(key=lambda x: (not x[0], -x[1], x[2]))
    return cov


def esc(t):
    return html.escape(t, quote=True)


def build_home_blocks(status, cov):
    states_out = {}
    for k, name in STATES.items():
        st = status['states'].get(k)
        arts = [{'t': t, 's': s} for _, _, t, s in cov[k][:6]]
        states_out[k] = {'name': name, 'status': st['status'] if st else 'unreviewed',
                         'text': st['text'] if st else '', 'sources': st['sources'] if st else [],
                         'arts': arts, 'total': len(cov[k])}
    labels = status['statuses']

    # tiles
    tiles = []
    for k in sorted(GRID, key=lambda x: GRID[x]):
        r, c = GRID[k]
        d = states_out[k]
        tiles.append(f'<li style="grid-row:{r + 1};grid-column:{c + 1};--d:{r + c}"><a class="tile s-{d["status"]}" '
                     f'href="#st-{k}" data-st="{k}" aria-label="{esc(d["name"])}: {esc(labels[d["status"]]["label"])}">'
                     f'<span>{k}</span></a></li>')
    legend = ''.join(f'<li><i class="k-{key}" aria-hidden="true"></i>{esc(v["label"])}</li>'
                     for key, v in labels.items())
    fed = status['federal']
    fed_src = ' · '.join(f'<a href="{esc(s["url"])}" target="_blank" rel="noopener">{esc(s["name"])}</a>'
                         for s in fed['sources'])

    cfr = fed['sources'][0]
    hero = f'''<section class="home-hero" aria-labelledby="hero-title"><div class="wrap">
<div class="hero-copy">
<p class="eyebrow">Plain-English US psychedelic law · 143 articles</p>
<h1 id="hero-title">Wait, is this <mark>actually</mark> legal?</h1>
<p class="lede">143 plain-English answers for clients, facilitators, clinicians, businesses and researchers. Read them before you call a lawyer, not instead of one.</p>
<p class="fact">Oregon and Colorado license psilocybin services under state law. New Mexico&#39;s medical program is in law and being set up. {esc(fed["text"])} <a href="/articles/what-legal-decriminalized-regulated-and-approved-actually-mean">What legal, decriminalized, regulated and approved mean</a></p>
<div class="actions"><a class="hbtn primary" href="/articles/psychedelic-law-101-what-is-actually-legal-in-the-us">Start with the basics</a><a class="hbtn ghost" href="#find">Search 143 articles</a></div>
</div>
<div class="map-wrap" id="map">
<h2 id="map-title">Pick a state</h2>
<ul class="tilemap" aria-labelledby="map-title">{''.join(tiles)}</ul>
<ul class="legend" aria-label="Map key">{legend}</ul>
<p class="legend-fed">Federal Schedule I applies in all 50 states.</p>
<div class="state-panel" id="state-panel" aria-live="polite"><p class="fed-answer">Everywhere in the US, federal law lists psilocybin in Schedule&nbsp;I.</p><p class="src">Source: <a href="{esc(cfr["url"])}" target="_blank" rel="noopener">{esc(cfr["name"])}</a></p><p class="cue">Pick a state on the map to see what its own law says.</p></div>
<figure class="hero-scan"><img src="/img/scans/csa-1970-strip.jpg" width="931" height="118" alt="Scan of the 1970 Controlled Substances Act, Schedule I, items 14 to 17, with item 15, Psilocybin, and item 16, Psilocyn, highlighted in yellow."><figcaption>Schedule I(c), Controlled Substances Act, 84 Stat. 1249 (1970). Scan: GPO, public domain.</figcaption></figure>
</div>
</div></section>
<section class="home-record" aria-label="Library record"><div class="wrap"><strong>143 articles</strong> · Reviewed Aug 2026 · Map checked {esc(status["reviewed_label"])} · Not legal advice · <a href="/sources.html">Sources and corrections</a></div></section>'''

    # text twin
    def src_line(srcs):
        return ' · '.join(f'<a href="{esc(s["url"])}" target="_blank" rel="noopener">{esc(s["name"])}</a> (read {esc(s["read"])})'
                          for s in srcs)

    def art_list(d):
        if not d['arts']:
            return '<p class="src">No article yet.</p>'
        return '<ul class="arts">' + ''.join(f'<li><a href="/articles/{a["s"]}">{esc(a["t"])}</a></li>' for a in d['arts']) + '</ul>'

    groups = []
    for key in ('licensed', 'medical-setup'):
        items = [k for k in STATES if states_out[k]['status'] == key]
        body = ''.join(f'<div class="st" id="st-{k}"><h4>{esc(states_out[k]["name"])}</h4><div><p>{esc(states_out[k]["text"])}</p>'
                       f'<p class="src">Official source: {src_line(states_out[k]["sources"])}</p>'
                       f'<p class="fed-here"><strong>Federal law still lists psilocybin in Schedule I here.</strong> <a href="{esc(fed["sources"][0]["url"])}" target="_blank" rel="noopener">{esc(fed["sources"][0]["name"])}</a></p></div>'
                       f'<div><p class="src">Articles that cover it:</p>{art_list(states_out[k])}</div></div>' for k in items)
        groups.append(f'<div class="group"><h3>{esc(labels[key]["label"])} ({len(items)})</h3>{body}</div>')
    items = [k for k in sorted(STATES, key=lambda x: STATES[x]) if states_out[k]['status'] == 'unreviewed']
    lis = []
    for k in items:
        d = states_out[k]
        others = [a for a in d['arts'] if a['s'] != OVERVIEW][:3]
        arts = ''.join(f'<br><a href="/articles/{a["s"]}">{esc(a["t"])}</a>' for a in others)
        lis.append(f'<li id="st-{k}"><b>{esc(d["name"])}</b> <span class="n">· {d["total"]} article{"s" if d["total"] != 1 else ""}</span>{arts}</li>')
    groups.append(f'<div class="group"><h3>{esc(labels["unreviewed"]["label"])} ({len(items)})</h3><p class="src">We have not yet checked these states&#39; own law against official sources, so the map gives them no state status. Federal law lists psilocybin in Schedule I in each of them (<a href="{esc(fed["sources"][0]["url"])}" target="_blank" rel="noopener">21 CFR 1308.11</a>). Each one appears in <a href="/articles/{OVERVIEW}">Psychedelic legal status by state</a>; other articles that mention a state are listed with it.</p>'
                  f'<details class="more-states"><summary>Show all {len(items)} states</summary><ul class="compact">{"".join(lis)}</ul></details></div>')
    twin = (f'<section class="wrap" id="states" aria-labelledby="states-title"><div class="band-head" data-astro-cid-j7pv25f6>'
            f'<h2 id="states-title" data-astro-cid-j7pv25f6>Every state, in words</h2>'
            f'<p data-astro-cid-j7pv25f6>The map as a list. Each status links to the official text it was read in. Federal: {esc(fed["text"])} ({fed_src}).</p></div>'
            f'<div class="states-twin">{"".join(groups)}</div></section>')

    scans = '''<section class="scans" aria-labelledby="scans-title"><div class="wrap"><div class="band-head" data-astro-cid-j7pv25f6><h2 id="scans-title" data-astro-cid-j7pv25f6>Read the law itself</h2><p data-astro-cid-j7pv25f6>Every status on the map points to official text. Here are two of them, highlighted, with a hand-coloured plate of the liberty cap mushroom.</p></div>
<div class="grid">
<figure><img src="/img/scans/csa-1970-schedule-i-psilocybin.jpg" width="1028" height="722" loading="lazy" alt="Scan of the 1970 Controlled Substances Act, Schedule I, part (c), hallucinogenic substances: a numbered list from 3,4-methylenedioxy amphetamine to tetrahydrocannabinols, with items 15, Psilocybin, and 16, Psilocyn, highlighted in yellow."><figcaption><b>Federal.</b> Controlled Substances Act, Pub. L. 91-513, 84 Stat. 1249 (1970), Schedule I(c). Scan: U.S. Government Publishing Office, <a href="https://www.govinfo.gov/content/pkg/STATUTE-84/pdf/STATUTE-84-Pg1236.pdf" target="_blank" rel="noopener">govinfo.gov</a>. Public domain (17 U.S.C. 105). Highlight added.</figcaption></figure>
<figure><img src="/img/scans/colorado-sb23-290-healing-center.jpg" width="1361" height="428" loading="lazy" alt="Page 3 of Colorado Senate Bill 23-290 as signed, with definition 8 highlighted: Healing center means a facility where an entity is licensed by the state licensing authority pursuant to article 50 of title 44 that permits a facilitator to provide and supervise natural medicine services for a participant."><figcaption><b>Colorado.</b> Senate Bill 23-290 as signed, page 3, adding C.R.S. 12-170-104(8). Source: Colorado General Assembly, <a href="https://content.leg.colorado.gov/sites/default/files/2023a_290_signed.pdf" target="_blank" rel="noopener">leg.colorado.gov</a>. Official legislative text; edicts of government carry no copyright (Georgia v. Public.Resource.Org, 2020). Highlight added.</figcaption></figure>
<figure class="plate"><img src="/img/archive/sowerby-plate-248-psilocybe-semilanceata.jpg" width="720" height="1191" loading="lazy" alt="Hand-coloured engraving of small mushrooms with tan to orange caps on long thin stems, drawn from several angles, with one cut lengthwise. A handwritten note at the bottom marks figures 1, 2 and 3 as Agaricus semilanceatus."><figcaption><b>The mushroom.</b> James Sowerby, <i>Coloured Figures of English Fungi or Mushrooms</i> (London, 1797 to 1809), plate 248. A handwritten note on the scan marks figures 1 to 3 as <i>Agaricus semilanceatus</i>, the liberty cap, now <i>Psilocybe semilanceata</i>; the other figures are <i>Agaricus semiglobatus</i>. Scan: New York Botanical Garden, LuEsther T. Mertz Library, via the <a href="https://archive.org/details/colouredfigureso00sowe" target="_blank" rel="noopener">Internet Archive</a> and <a href="https://commons.wikimedia.org/wiki/File:Coloured_Figures_of_English_Fungi_or_Mushrooms_-_t._248.jpg" target="_blank" rel="noopener">Wikimedia Commons</a>. Public domain.</figcaption></figure>
</div></div></section>'''

    data = json.dumps({'labels': {k: v['label'] for k, v in labels.items()}, 'states': states_out, 'fed': fed['sources'][0],
                       'reviewed': status['reviewed_label']}, ensure_ascii=False).replace('</', '<\\/')
    script = '<script type="application/json" id="state-data">' + data + '</script><script src="/assets/map.js" defer></script>'
    return hero, twin, scans, script


GH_ISSUES = 'https://github.com/rn-collins/law-communication-library/issues'
FIG_FED = ('<figure class="in-scan"><img src="/img/scans/csa-1970-schedule-i-psilocybin.jpg" width="1028" height="722" loading="lazy" '
           'alt="Scan of the 1970 Controlled Substances Act, Schedule I, part (c), hallucinogenic substances, with items 15, Psilocybin, and 16, Psilocyn, highlighted in yellow.">'
           '<figcaption>The federal list itself: Schedule I(c), Controlled Substances Act, 84 Stat. 1249 (1970). Scan: GPO, '
           '<a href="https://www.govinfo.gov/content/pkg/STATUTE-84/pdf/STATUTE-84-Pg1236.pdf" target="_blank" rel="noopener">govinfo.gov</a>. Public domain. Highlight added.</figcaption></figure>')
FIG_CO = ('<figure class="in-scan"><img src="/img/scans/colorado-sb23-290-healing-center.jpg" width="1361" height="428" loading="lazy" '
          'alt="Page 3 of Colorado Senate Bill 23-290 as signed, with the definition of healing center highlighted in yellow.">'
          '<figcaption>Colorado&#39;s definition of a healing center: SB 23-290 as signed, page 3, C.R.S. 12-170-104(8). Source: '
          '<a href="https://content.leg.colorado.gov/sites/default/files/2023a_290_signed.pdf" target="_blank" rel="noopener">leg.colorado.gov</a>. Highlight added.</figcaption></figure>')
def plain(h):
    return re.sub(r'\s+', ' ', html.unescape(re.sub('<[^>]+>', '', h))).strip()


PICKS = json.load(open('data/pull-quotes.json'))
PLACED = []      # (ordinal, slug, section, quote, kind), written to the report


def insert_after_source(body, needle, block, slug):
    """Put block directly after the one top-level paragraph that contains needle, word for word."""
    hits = [m for m in re.finditer(r'<p>.*?</p>', body, re.S) if needle in plain(m.group(0))]
    if len(hits) != 1:
        sys.exit(f'{slug}: {len(hits)} source paragraphs for: {needle}')
    at = hits[0]
    heads = re.findall(r'<h[23][^>]*>(.*?)</h[23]>', body[:at.start()], re.S)
    return body[:at.end()] + '\n' + block + body[at.end():], plain(heads[-1]) if heads else '(opening)', plain(at.group(0))


def hand_picks(body, slug, number):
    n = 0
    jobs = [(q, f'<aside class="pull" aria-hidden="true"><p>{html.escape(q)}</p></aside>', 'quote') for q in PICKS['quotes'].get(slug, [])]
    sc = PICKS['scans'].get(slug)
    if sc:
        jobs.append((sc['after'], {'federal': FIG_FED, 'colorado': FIG_CO}[sc['scan']], 'scan ' + sc['scan']))
    for needle, block, kind in jobs:
        body, section, para = insert_after_source(body, needle, block, slug)
        PLACED.append((number, slug, section, needle, kind, para))
        n += 1
    return body, n


def article_meta(s, f):
    m = re.search(r'<aside aria-label="Article record" style="[^"]*">(.*?)</aside>', s)
    if not m:
        sys.exit(f'{f}: record bar not found')
    inner = m.group(1)
    inner = sub1(inner, '<a href="https://www.instagram.com/rn_collins/" target="_blank" rel="noopener">Report a correction on Instagram</a>',
                 f'<a href="{GH_ISSUES}" target="_blank" rel="noopener">Report a correction on GitHub</a>', 'correction link', f)
    fr = re.search(r'<p class="freshness-note"[^>]*>Last reviewed: ([^&]+?) &middot; Psychedelic law changes quickly &mdash; verify current status before relying on this page\.</p>\s*', s)
    if not fr:
        sys.exit(f'{f}: freshness note not found')
    date = fr.group(1).strip()
    seen = re.search(r'Reviewed (<time.*?) · ', inner).group(1)
    if ' updated ' in date:
        # a dated section update: the record bar must already say the same thing as the note
        if plain(seen) != date:
            sys.exit(f'{f}: record bar says "{plain(seen)}", note says "{date}"')
        marked = re.sub(r', ([^<>]+ updated <time[^>]*>[^<]*</time>)', r', <span class="upd">\1</span>', seen)
        if marked == seen:
            sys.exit(f'{f}: section update not marked')
        inner = inner.replace(seen, marked, 1)
    elif date != 'August 2026':
        iso = {'August 29, 2026': '2026-08-29'}.get(date, '2026-08')
        inner = sub1(inner, 'Reviewed <time datetime="2026-08">August 2026</time>', f'Reviewed <time datetime="{iso}">{date}</time>', 'date', f)
    s = s.replace(m.group(0), '', 1)
    s = s.replace(fr.group(0), '', 1)
    s = s.replace(NOTICE_OLD + ' ', '').replace(NOTICE_OLD, '')
    inner = re.sub(r'(<strong>LCL-[^<]+</strong> · )', r'<span class="wide">\1</span>', inner, count=1)
    inner = sub1(inner, 'Published and owned by RN Collins · ', '<span class="wide">Published and owned by RN Collins · </span>', 'owner', f)
    box = (f'<aside class="meta-box" aria-label="Article record"><p class="rec">{inner}</p>'
           '<details class="note"><summary>Not legal advice. Check current law.</summary><p>This is a plain-English reference and does not create an attorney-client '
           'relationship. Consult a licensed attorney for guidance on your specific situation. Psychedelic law changes quickly; verify '
           'current status before relying on this page.</p></details></aside>')
    hm = re.search(r'<header class="doc-head"[^>]*>.*?</header>', s, re.S)
    s = s[:hm.end()] + ' ' + box + s[hm.end():]
    pm = re.search(r'(<div class="prose" data-astro-cid-xw3clhsd>)(.*?)(</div> <nav class="doc-nav")', s, re.S)
    if not pm:
        sys.exit(f'{f}: prose not found')
    body, n = hand_picks(pm.group(2), f.split('/')[-2], re.search(r'LCL-(\w+)', box).group(1))
    s = s[:pm.start(2)] + body + s[pm.end(2):]
    return s, n


CARD = 'https://law-communication-library.vercel.app/og-card.png'
CARD_ALT_OLD = 'The Psychedelic Law Library. The law is a patchwork. This is the map. 143 plain-English articles, made by RN Collins.'
CARD_ALT = ('Wait, is this actually legal? The word actually is highlighted in yellow. Below it, an enlarged scan of Schedule I from the 1970 federal drug law shows item 15, Psilocybin, and item 16, Psilocyn, both highlighted. '
            'The Psychedelic Law Library: US psychedelic law, explained in plain English, by RN Collins.')


def card_meta(s, path):
    """Home, sources and 404 share og-card.png (tools/make_card.py). Articles keep their own images."""
    s = sub1(s, f'<meta property="og:image:alt" content="{CARD_ALT_OLD}">', f'<meta property="og:image:alt" content="{CARD_ALT}">', 'og alt', path)
    s = s.replace(f'<meta name="twitter:image:alt" content="{CARD_ALT_OLD}">', '')
    tw = f'<meta name="twitter:image" content="{CARD}">'
    return sub1(s, tw, tw + '<meta name="twitter:image:width" content="1200"><meta name="twitter:image:height" content="630">'
                f'<meta name="twitter:image:alt" content="{CARD_ALT}">', 'twitter image', path)


def restyle_common(s, path):
    s = sub1(s, OLD_FONTS, NEW_FONTS, 'font url', path)
    s = s.replace('--serif: "Brygada 1918", Georgia, serif;--read: "Gentium Book Plus", Georgia, serif;'
                  '--sans: "Spline Sans", -apple-system, BlinkMacSystemFont, "Segoe UI", Helvetica, sans-serif;',
                  '--serif: "Archivo", system-ui, sans-serif;--read: "Source Serif 4", Georgia, serif;'
                  '--sans: "Archivo", -apple-system, BlinkMacSystemFont, "Segoe UI", Helvetica, sans-serif;')
    s = re.sub(r'<link rel="icon" href="data:image/svg\+xml,[^"]*">', '', s)
    s = re.sub(r'<link rel="icon" type="image/png" sizes="(?:192x192|32x32)" href="/icon-(?:192|32)\.png">', '', s)
    s = sub1(s, '<link rel="apple-touch-icon" sizes="180x180" href="/apple-touch-icon.png">',
             '<link rel="apple-touch-icon" sizes="180x180" href="/apple-touch-icon.png">' + ICONS, 'apple icon', path)
    s = sub1(s, '</head>', CSS_LINK + '</head>', '</head>', path)
    return s


def main():
    files = sorted(f for f in glob.glob('**/*.html', recursive=True) if not f.startswith(('node_modules', '.git')))
    if any(MARK in open(f, encoding='utf-8').read() for f in files):
        sys.exit('already restyled: run on a clean checkout')
    status = json.load(open('data/state-status.json', encoding='utf-8'))
    status['reviewed_label'] = 'Dec 11, 2026'
    manifest = json.load(open('article-manifest.json', encoding='utf-8'))

    # 1. "§" item becomes 143 (manifest first, so coverage and pages agree)
    for a in manifest['articles']:
        if a['ordinal'] == 999:
            a['ordinal'], a['id'] = 143, 'LCL-143'
    json.dump(manifest, open('article-manifest.json', 'w', encoding='utf-8'), indent=2, ensure_ascii=False)
    open('article-manifest.json', 'a').write('\n')

    cov = coverage(manifest)
    n = 0
    enriched = {}
    for f in files:
        s = open(f, encoding='utf-8').read()
        s = restyle_common(s, f)
        if f in ('sources.html', '404.html'):
            s = s.replace('"Brygada 1918",Georgia,serif', '"Archivo",system-ui,sans-serif')
            s = s.replace('"Spline Sans",system-ui,sans-serif', '"Archivo",system-ui,sans-serif')
            s = s.replace('"Spline Sans",-apple-system', '"Archivo",-apple-system')
            s = s.replace('#faf8f3', '#F7F4EA').replace('#2f5d44', '#1F3D2B').replace('#285a3d', '#1F3D2B').replace('#20402f', '#142A1D')
            s = s.replace('"ordinal":999', '"ordinal":143').replace('LCL-999', 'LCL-143')
            s = s.replace(MORE_OLD.format('1rem'), MORE_NEW)
            if f == '404.html':
                s = sub1(s, MORE_NEW, '<p class="src-404"><a href="https://github.com/rn-collins/law-communication-library" target="_blank" rel="noopener noreferrer">Source on GitHub</a></p>' + MORE_NEW, '404 more', f)
            s = s.replace('<footer>© RN Collins', '<footer>© <a href="https://rn-selected-work.vercel.app/" target="_blank" rel="noopener">RN Collins</a>')
            if f == 'sources.html':
                s = sub1(s, '<body><header>', '<body>' + NEW_HEADER + '<header class="page-head">', 'sources body', f)
                s = s.replace(GH, '<p><a href="https://github.com/rn-collins/law-communication-library" target="_blank" rel="noopener noreferrer">Source on GitHub</a></p>')
        else:
            s = sub1(s, OLD_HEADER, NEW_HEADER, 'header', f)
            s = sub1(s, FOOT_OLD, FOOT_NEW, 'footer', f)
            s = sub1(s, f'<span class="foot-mid" {CID}>Made by RN Collins</span>',
                     f'<span class="foot-mid" {CID}>Made by <a href="https://rn-selected-work.vercel.app/" target="_blank" rel="noopener">RN Collins</a></span>', 'maker', f)
            s = s.replace(MORE_OLD.format('1rem'), MORE_NEW).replace(MORE_OLD.format('2rem'), MORE_NEW)
            if f != 'index.html':
                s, k = article_meta(s, f)
                if f.endswith('common-myths-in-psychedelic-law/index.html'):
                    # the one text change: 16 headings opened with a closing quote mark
                    s, fixed = re.subn('(<h2 id="[^"]*">)\u201d', '\\1\u201c', s)
                    if fixed not in (0, 16):
                        sys.exit(f'{f}: {fixed} opening quote marks fixed, expected 16, or 0 once main has them')
                enriched[k] = enriched.get(k, 0) + 1
        if f in ('index.html', 'sources.html', '404.html'):
            s = card_meta(s, f)
        s = s.replace('"jobTitle": "AI Educator & Consultant"', '"jobTitle": "Neuroscientist and law student"')
        if f.endswith('how-does-drug-rescheduling-work-and-what-would-it-mean-for-psychedelics/index.html'):
            s = sub1(s, '<span class="doc-num" data-astro-cid-xw3clhsd>§</span>', '<span class="doc-num" data-astro-cid-xw3clhsd>143</span>', 'doc-num', f)
            s = sub1(s, 'LCL-999', 'LCL-143', 'record id', f)
        if f == 'index.html':
            s = home(s, status, cov)
        if f == 'sources.html':
            s = sub1(s, '<footer>', PITCH + '<footer>', 'sources pitch', f)
            s = sub1(s, '<a href="https://www.instagram.com/rn_collins/" target="_blank" rel="noopener">Report a correction on Instagram</a>',
                     f'<a href="{GH_ISSUES}" target="_blank" rel="noopener">Report a correction on GitHub</a>', 'sources correction', f)
            s = sub1(s, 'message RN Collins on <a href="https://www.instagram.com/rn_collins/" target="_blank" rel="noopener">Instagram</a> with',
                     f'open an issue on <a href="{GH_ISSUES}" target="_blank" rel="noopener">GitHub</a> with', 'sources intro', f)
        elif f == '404.html':
            s = sub1(s, '<p class="src-404">', PITCH + '<p class="src-404">', '404 pitch', f)
        else:
            s = sub1(s, '</main> <footer', PITCH + '</main> <footer', 'pitch', f)
        if '>Source on GitHub<' not in s:
            sys.exit(f'{f}: no Source on GitHub link')
        if 'rn-selected-work.vercel.app/work' in s:
            sys.exit(f'{f}: /work link left')
        open(f, 'w', encoding='utf-8').write(s)
        n += 1
    json.dump(PLACED, open('tools/_placed.json', 'w'), ensure_ascii=False, indent=1)
    missing = (set(PICKS['quotes']) | set(PICKS['scans'])) - {x[1] for x in PLACED}
    if missing:
        sys.exit(f'picks with no article: {missing}')
    print(f'restyled {n} pages; article inserts per page: {dict(sorted(enriched.items()))}')


def home(s, status, cov):
    f = 'index.html'
    hero, twin, scans, script = build_home_blocks(status, cov)
    s, k = re.subn(r'<div style="text-align:center;padding:\.75rem 1rem;[^"]*">\s*See all tools.*?</div>', MORE_NEW, s, count=1, flags=re.S)
    if k != 1:
        sys.exit('home more-line not found')
    # remove the two bars above the hero (merged into one record line under it)
    s = sub1(s, NOTICE_OLD + ' ', '', 'home notice', f)
    s = re.sub(r'<section class="wrap" aria-label="Library record".*?</section>', '', s, count=1, flags=re.S)
    # hero
    m = re.search(r'<section class="hero" data-astro-cid-j7pv25f6>.*?</aside> </div> </section>', s, re.S)
    if not m:
        sys.exit('home hero not found')
    s = s[:m.start()] + hero + s[m.end():]
    # 8th path fills the empty grid cell
    s = sub1(s, '</a> </div> </section>  <section class="wrap" id="find"',
             '</a><a class="path start-here" href="/articles/psychedelic-law-101-what-is-actually-legal-in-the-us" data-astro-cid-j7pv25f6> '
             '<span class="path-num" data-astro-cid-j7pv25f6>08</span> <span class="path-text" data-astro-cid-j7pv25f6> '
             '<span class="path-who" data-astro-cid-j7pv25f6>Not sure? Start here</span> '
             '<span class="path-sub" data-astro-cid-j7pv25f6>Psychedelic law 101</span> </span> '
             '<span class="path-arrow" data-astro-cid-j7pv25f6>→</span> </a> </div> </section> ' + twin + scans +
             '  <section class="wrap" id="find"', 'paths end', f)
    # the index folds by section: native disclosure, so it works without JavaScript
    def fold(m):
        n = m.group(3).count('class="row"')
        title = re.sub(r'<[^>]+>', '', m.group(2)).strip()
        return (f'{m.group(1)}<details class="sec-fold"><summary><h3 class="sec-title" data-astro-cid-j7pv25f6>{title}</h3>'
                f'<span class="sec-n">{n} article{"s" if n != 1 else ""}</span></summary> {m.group(3)}</details> </div>')
    s, k = re.subn(r'(<div class="sec" data-section="[^"]*" data-astro-cid-j7pv25f6>) (<h3 class="sec-title".*?</h3>) (<ul class="sec-list".*?</ul>) </div>', fold, s, flags=re.S)
    if k != 14:
        sys.exit(f'index sections folded: {k}, expected 14')
    # "§" row becomes 143
    s = sub1(s, 'row-num" data-astro-cid-j7pv25f6>§<', 'row-num" data-astro-cid-j7pv25f6>143<', 'row §', f)
    s = sub1(s, '"n":999', '"n":143', 'js 999', f)
    # related tools move inside main, above the footer
    m = re.search(r'\n<div style="max-width:var\(--maxw\);margin:3rem auto 0;padding:0 1rem">.*?\n</div>\n(?=<div class="more-line">)', s, re.S)
    if not m:
        sys.exit('related tools block not found')
    block = m.group(0).strip().replace('<div style="max-width:var(--maxw);margin:3rem auto 0;padding:0 1rem">',
                                         '<section class="related-tools" aria-label="Related tools">', 1)
    block = block[:block.rfind('</div>')] + '</section>'
    s = s[:m.start()] + '\n' + s[m.end():]
    s = sub1(s, '</main> <footer', block + ' </main> <footer', 'main end', f)
    s = sub1(s, '</body>', script + '</body>', 'body end', f)
    if '/work' in s.replace('rn-selected-work', ''):
        pass
    assert 'rn-selected-work.vercel.app/work' not in s
    # share metadata
    s = sub1(s, '<meta name="twitter:card" content="summary">', '<meta name="twitter:card" content="summary_large_image">', 'twitter card', f)
    s = sub1(s, '<meta property="og:title" content="The Psychedelic Law Library">',
             '<meta property="og:title" content="Wait, is this actually legal? The Psychedelic Law Library">', 'og:title', f)
    s = sub1(s, '<meta name="twitter:title" content="The Psychedelic Law Library">',
             '<meta name="twitter:title" content="Wait, is this actually legal? The Psychedelic Law Library">', 'tw title', f)
    return s


if __name__ == '__main__':
    main()
