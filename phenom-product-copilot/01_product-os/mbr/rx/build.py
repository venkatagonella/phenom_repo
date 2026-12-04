#!/usr/bin/env python3
"""Build the RX WBR deck: deck.json + slides/NN-<slug>/{slide.md,data.json} -> dist/rx-wbr.html
Also writes dist/rx-wbr-share-<date>.html: one self-contained file (chart libraries and fonts inlined)
to send around or open offline.

    python3 01_product-os/mbr/rx/build.py                  # key slides only (what we present)
    python3 01_product-os/mbr/rx/build.py --with-backlog   # also add backlog/ as a "To Be Discussed" section
    python3 01_product-os/mbr/rx/build.py --check          # validate only, write nothing

Slide order = deck.json "slides". Folder names start with the slide number (01-, 02-, …) and must match that order.
slide.md   front matter (title, section, owner, status, tag) + "## Question" + "## Data source panel"
data.json  chart and tables in the deck's format (see README.md)
"""
import base64, hashlib, json, os, re, sys, urllib.request
from datetime import date

HERE = os.path.dirname(os.path.abspath(__file__))
STATUSES = {'draft', 'live', 'parked'}
BACKLOG_SECTION = 'To Be Discussed'


def read_md(path):
    text = open(path, encoding='utf-8').read()
    m = re.match(r'^---\n(.*?)\n---\n(.*)$', text, re.S)
    if not m:
        raise ValueError('slide.md is missing its front matter (--- ... ---)')
    meta = {}
    for line in m.group(1).splitlines():
        if ':' in line:
            k, v = line.split(':', 1)
            meta[k.strip()] = v.strip()
    sections, cur = {}, None
    for line in m.group(2).splitlines():
        h = re.match(r'^##\s+(.*)$', line)
        if h:
            cur = h.group(1).strip(); sections[cur] = []
        elif cur:
            sections[cur].append(line)
    return meta, {k: '\n'.join(v).strip() for k, v in sections.items()}


def panel_text(raw):
    lines = [l for l in raw.splitlines() if not l.startswith('Shown when someone clicks')]
    return ' '.join(l.strip() for l in lines if l.strip())


def load(folder, label, errors):
    try:
        meta, body = read_md(os.path.join(folder, 'slide.md'))
        data = json.load(open(os.path.join(folder, 'data.json'), encoding='utf-8'))
    except Exception as e:  # noqa: BLE001 — report every broken slide, then stop
        errors.append(f'{label}: {e}'); return None
    for k in ('title', 'section', 'owner', 'status'):
        if not meta.get(k):
            errors.append(f'{label}: slide.md front matter needs "{k}"')
    if meta.get('status') and meta['status'] not in STATUSES:
        errors.append(f'{label}: status must be one of {sorted(STATUSES)}')
    return meta, body, data


def make_slide(n, meta, body, data, section, sec_no, parked=False):
    slide = dict(data)
    slide.update({'id': n, 'title': meta['title'], 'section': f'Section {sec_no} — {section}', 'sectionShort': section,
                  'question': body.get('Question', ''), 'notes': panel_text(body.get('Data source panel', '')),
                  'owner': meta.get('owner', 'TBD')})
    if meta.get('tag'):
        slide['sectionTag'] = meta['tag']
    if parked:
        slide['isTbd'] = True
    return slide


def build(check_only=False, with_backlog=False):
    deck = json.load(open(os.path.join(HERE, 'deck.json'), encoding='utf-8'))
    sec_index = {name: i for i, name in enumerate(deck['sections'])}
    out, errors = [], []
    on_disk = sorted(d for d in os.listdir(os.path.join(HERE, 'slides')) if not d.startswith('.'))
    if on_disk != sorted(deck['slides']):
        errors.append(f'slides/ folders and deck.json "slides" differ: '
                      f'only on disk {sorted(set(on_disk) - set(deck["slides"]))}, '
                      f'only in deck.json {sorted(set(deck["slides"]) - set(on_disk))}')
    for n, folder in enumerate(deck['slides'], start=1):
        if not folder.startswith(f'{n:02d}-'):
            errors.append(f'{folder}: is slide {n} in deck.json, so the folder should start with "{n:02d}-"')
        r = load(os.path.join(HERE, 'slides', folder), folder, errors)
        if not r: continue
        meta, body, data = r
        sec = meta.get('section', '')
        if sec not in sec_index:
            errors.append(f'{folder}: section "{sec}" is not listed in deck.json sections'); continue
        out.append(make_slide(n, meta, body, data, sec, sec_index[sec]))
    if with_backlog:
        for folder in deck.get('backlog', []):
            r = load(os.path.join(HERE, 'backlog', folder), f'backlog/{folder}', errors)
            if r:
                out.append(make_slide(len(out) + 1, *r, BACKLOG_SECTION, len(deck['sections']), parked=True))
    if errors:
        print('Build failed:\n  ' + '\n  '.join(errors)); sys.exit(1)
    if check_only:
        print(f'OK — {len(out)} slides'); return
    shell = open(os.path.join(HERE, 'shell.html'), encoding='utf-8').read()
    marker = '/*__SLIDES__*/[]'
    assert marker in shell, 'shell.html lost its /*__SLIDES__*/ marker'
    html = shell.replace(marker, json.dumps(out, ensure_ascii=False))
    os.makedirs(os.path.join(HERE, 'dist'), exist_ok=True)
    path = os.path.join(HERE, 'dist', 'rx-wbr.html')
    open(path, 'w', encoding='utf-8').write(html)
    print(f'Built {len(out)} slides -> {os.path.relpath(path)}')
    try:
        share = os.path.join(HERE, 'dist', f'rx-wbr-share-{date.today().isoformat()}.html')
        open(share, 'w', encoding='utf-8').write(standalone(html))
        print(f'Shareable copy (works offline, one file) -> {os.path.relpath(share)}')
    except Exception as e:  # noqa: BLE001 — the normal build already succeeded
        print(f'Shareable copy skipped: {e}')


# ---- shareable copy: inline the chart libraries and fonts so the file works anywhere ----
CACHE = os.path.join(HERE, 'dist', '.cache')
UA = 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120 Safari/537.36'


def fetch(url, binary=False):
    """Download once, then reuse dist/.cache so later builds work offline."""
    os.makedirs(CACHE, exist_ok=True)
    key = os.path.join(CACHE, hashlib.sha1(url.encode()).hexdigest())
    if not os.path.exists(key):
        req = urllib.request.Request(url, headers={'User-Agent': UA})
        with urllib.request.urlopen(req, timeout=30) as r:
            open(key, 'wb').write(r.read())
    data = open(key, 'rb').read()
    return data if binary else data.decode('utf-8')


def standalone(html):
    def inline_script(m):
        src = m.group(1)
        if 'supabase' in src:   # comments are off; no need to ship the client
            return ''
        return '<script>' + fetch(src).replace('</script', '<\\/script') + '</script>'
    html = re.sub(r'<script src="(https://[^"]+)"[^>]*></script>', inline_script, html)

    def inline_css(m):
        css = fetch(m.group(1))
        # keep latin + latin-ext faces, embed each font file as base64
        blocks = re.findall(r'/\*\s*([\w-]+)\s*\*/\s*(@font-face\s*{[^}]*})', css)
        keep = [b for subset, b in blocks if subset in ('latin', 'latin-ext')] or re.findall(r'@font-face\s*{[^}]*}', css)
        def embed(fm):
            b64 = base64.b64encode(fetch(fm.group(1), binary=True)).decode()
            return f'url(data:font/woff2;base64,{b64})'
        return '<style>' + '\n'.join(re.sub(r'url\((https://[^)]+\.woff2)\)', embed, b) for b in keep) + '</style>'
    html = re.sub(r'<link href="(https://fonts\.googleapis\.com/[^"]+)" rel="stylesheet">', inline_css, html)
    return html


if __name__ == '__main__':
    build(check_only='--check' in sys.argv, with_backlog='--with-backlog' in sys.argv)
