#!/usr/bin/env python3
"""Build the RX WBR deck: deck.json + slides/NN-<slug>/{slide.md,data.json} -> dist/rx-wbr.html
Also writes dist/rx-wbr-share-<date>.html: one self-contained file (chart libraries and fonts inlined)
to send around or open offline.

    python3 01_product-os/mbr/rx/build.py                  # key slides only (what we present)
    python3 01_product-os/mbr/rx/build.py --with-backlog   # also add backlog/ as a "To Be Discussed" section
    python3 01_product-os/mbr/rx/build.py --check          # validate only, write nothing

Slide order = deck.json "slides". Folder names start with the slide number (01-, 02-, …) and must match that order.
slide.md   front matter (title, section, owner, status, tag) + "## Question" + "## Data source panel"
           (plain text, or "### " sections → the structured pop-up; see md_html)
intro.md   the "Read me first" page shown before slide 1 (rules every slide follows)
data.json  chart and tables in the deck's format (see README.md)

Overlays: data.json keeps placeholders; real customer-level tables sit in overlay files whose keys replace the
same keys of that slide's data.json in the built deck.
  overlays/<slide folder>.json   committed customer overlay (account names, tiers, account lists; decided
                                 2026-12-05 that the team may see them). Written by the slide's refresh script.
  <LOCAL>/<slide folder>.json    personal overlay, applied last (ticket details for 17-19). LOCAL = $RX_MBR_LOCAL,
                                 else <repo>/02_personal-os/outputs/mbr-rx/local/ (gitignored). dist/ is gitignored too.
Customer names never go to git: overlays carry "acct:<Salesforce account ID>" and the build swaps in the name from
<LOCAL>/account-names.json, fetched from OMNI_PROD.CORE.ACCOUNTS (one small query, browser SSO) when missing, older
than 7 days, or with --refresh-names. --no-names (or no Snowflake access) shows the account ID instead.
"""
import base64, hashlib, html, json, os, re, sys, time, urllib.request
from datetime import date

HERE = os.path.dirname(os.path.abspath(__file__))
STATUSES = {'draft', 'live', 'parked'}
BACKLOG_SECTION = 'To Be Discussed'
OVERLAYS = os.path.join(HERE, 'overlays')
LOCAL = os.environ.get('RX_MBR_LOCAL', os.path.join(HERE, '..', '..', '..', '02_personal-os', 'outputs', 'mbr-rx', 'local'))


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


def md_inline(t):
    t = html.escape(t, quote=False)
    t = re.sub(r'`([^`]+)`', r'<code>\1</code>', t)
    t = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', t)
    return re.sub(r'\[([^\]]+)\]\((https?://[^)\s]+)\)', r'<a href="\2" target="_blank" rel="noopener">\1</a>', t)


def md_html(text, top=2):
    """Small markdown subset for the intro page (intro.md) and structured Data source pop-ups.
    '#' * top = section, '#' * (top + 1) = card (cards in a row form a grid); paragraphs, '- ' lists,
    '1. **Term** — text' steps (shown as a chain), '> ' callouts, | tables |, **bold**, `code`, [link](https://…)."""
    out, buf = [], {'p': [], 'q': [], 'ul': [], 'ol': [], 'tbl': []}
    state = {'sec': False, 'cards': False, 'card': False}

    def flush():
        if buf['p']: out.append('<p>' + md_inline(' '.join(buf['p'])) + '</p>')
        if buf['q']: out.append('<div class="md-callout">' + md_inline(' '.join(buf['q'])) + '</div>')
        if buf['ul']: out.append('<ul>' + ''.join(f'<li>{md_inline(x)}</li>' for x in buf['ul']) + '</ul>')
        if buf['ol']:
            items = []
            for x in buf['ol']:
                m = re.match(r'^\*\*(.+?)\*\*\s*[—–-]\s*(.*)$', x)
                items.append(f'<li><b>{md_inline(m.group(1))}</b><span>{md_inline(m.group(2))}</span></li>' if m
                             else f'<li><span>{md_inline(x)}</span></li>')
            out.append('<ol class="md-steps">' + ''.join(items) + '</ol>')
        if buf['tbl']:
            rows = [[c.strip() for c in r.strip().strip('|').split('|')] for r in buf['tbl']
                    if not re.match(r'^\|?[\s:|-]+$', r.strip())]
            head, rest = rows[0], rows[1:]
            out.append('<div class="md-tbl"><table class="tbl"><thead><tr>' + ''.join(f'<th>{md_inline(c)}</th>' for c in head)
                       + '</tr></thead><tbody>' + ''.join('<tr>' + ''.join(f'<td>{md_inline(c)}</td>' for c in r) + '</tr>' for r in rest)
                       + '</tbody></table></div>')
        for v in buf.values():
            v.clear()

    def close(*levels):
        for lv, tag in (('card', '</div>'), ('cards', '</div>'), ('sec', '</section>')):
            if lv in levels and state[lv]:
                out.append(tag); state[lv] = False

    for line in text.splitlines():
        s = line.strip()
        h = re.match(r'^(#+)\s+(.*)$', s)
        if h and len(h.group(1)) == top:
            flush(); close('card', 'cards', 'sec')
            out.append(f'<section class="md-sec"><h2>{md_inline(h.group(2))}</h2>'); state['sec'] = True
        elif h and len(h.group(1)) == top + 1:
            flush(); close('card')
            if not state['cards']:
                out.append('<div class="md-cards">'); state['cards'] = True
            out.append(f'<div class="md-card"><h3>{md_inline(h.group(2))}</h3>'); state['card'] = True
        elif not s:
            flush()
        elif s.startswith('|'):
            buf['tbl'].append(s)
        elif s.startswith('> '):
            if state['card']:   # a callout after cards sits below the grid
                flush(); close('card', 'cards')
            buf['q'].append(s[2:])
        elif s.startswith('- '):
            buf['ul'].append(s[2:])
        elif re.match(r'^\d+\.\s', s):
            buf['ol'].append(re.sub(r'^\d+\.\s+', '', s))
        else:
            if state['cards'] and not state['card']:
                close('cards')
            buf['p'].append(s)
    flush(); close('card', 'cards', 'sec')
    return ''.join(out)


def data_source(body):
    """'## Data source panel' with '### ' headings → structured pop-up (dsHtml); plain text → notes (old style)."""
    raw = body.get('Data source panel', '')
    if re.search(r'^###\s', raw, re.M):
        lines = [l for l in raw.splitlines() if not l.startswith('Shown when someone clicks')]
        return {'dsHtml': md_html('\n'.join(lines), top=3)}
    return {'notes': panel_text(raw)}


def intro_slide():
    """intro.md (front matter title + question, then '## ' sections) → the "Read me first" page before slide 1."""
    path = os.path.join(HERE, 'intro.md')
    if not os.path.exists(path):
        return None
    m = re.match(r'^---\n(.*?)\n---\n(.*)$', open(path, encoding='utf-8').read(), re.S)
    meta = dict(l.split(':', 1) for l in m.group(1).splitlines() if ':' in l)
    meta = {k.strip(): v.strip() for k, v in meta.items()}
    return {'id': 'i', 'title': meta.get('title', 'Read me first'), 'section': 'Introduction', 'sectionShort': 'Introduction',
            'question': meta.get('question', ''), 'chartType': 'intro', 'introHtml': md_html(m.group(2), top=2)}


def load(folder, label, errors):
    try:
        meta, body = read_md(os.path.join(folder, 'slide.md'))
        data = json.load(open(os.path.join(folder, 'data.json'), encoding='utf-8'))
    except Exception as e:  # noqa: BLE001 — report every broken slide, then stop
        errors.append(f'{label}: {e}'); return None
    for base in (OVERLAYS, LOCAL):   # committed customer overlay first, personal overlay last
        overlay = os.path.join(base, os.path.basename(os.path.normpath(folder)) + '.json')
        if os.path.exists(overlay):
            data.update(json.load(open(overlay, encoding='utf-8')))
    for k in ('title', 'section', 'owner', 'status'):
        if not meta.get(k):
            errors.append(f'{label}: slide.md front matter needs "{k}"')
    if meta.get('status') and meta['status'] not in STATUSES:
        errors.append(f'{label}: status must be one of {sorted(STATUSES)}')
    return meta, body, data


# Customer type (definitions.md §2): one explanation on every slide that shows it, so nobody reads "Phenom Hire" differently.
# A slide's data.json sets "customerType": "ats" once it has been refreshed on the ATS-based split.
CUSTOMER_TYPE_INFO = {
    'ats': ('Phenom Hire = customers that run Phenom Hire as their ATS (ATS on the account = Phenom Hire; 28 in Nov 2026). '
            'Phenom x ATS = every other customer. 31 customers bought Phenom Hire (RX-2000) but still run another ATS; '
            'they count as Phenom x ATS because their hiring still runs through that ATS.'),
    'sku': ('Revenue view: Phenom Hire = customers paying for Phenom Hire (SKU RX-2000, renewal value above zero; 49 in Nov 2026). '
            'This slide reports what customers pay for, so it uses the subscription. The usage slides split by the ATS on the '
            'account instead (28 customers run Phenom Hire as their ATS).'),
    'old': ('Not refreshed yet: this slide still uses the old split, Phenom Hire = bought Phenom Hire (RX-2000) in the month '
            '(49 customers in Nov 2026). 31 of them still run another ATS, so the Phenom Hire numbers mix real Phenom Hire '
            'customers with Phenom x ATS customers. The next refresh moves to the ATS on the account (28 customers run Phenom Hire).'),
}
ROW_INFO = {
    'ats': {'Phenom Hire': 'Runs Phenom Hire as its ATS (ATS on the account).',
            'Phenom x ATS': 'Runs another ATS, including customers that bought Phenom Hire but still use their old ATS.'},
    'old': {'Phenom Hire': 'Old split: bought Phenom Hire (RX-2000), including 31 customers that still run another ATS.',
            'Phenom x ATS': 'Old split: did not buy Phenom Hire (RX-2000).'},
    'sku': {},
}


def add_customer_type_info(slide):
    if 'Phenom Hire' not in json.dumps(slide, ensure_ascii=False):
        return
    kind = slide.get('customerType') if slide.get('customerType') in ('ats', 'sku') else 'old'
    slide.setdefault('customerTypeInfo', CUSTOMER_TYPE_INFO[kind])

    def walk(x):
        if isinstance(x, dict):
            if x.get('label') in ROW_INFO[kind] and not x.get('info'):
                x['info'] = ROW_INFO[kind][x['label']]
            for v in x.values():
                walk(v)
        elif isinstance(x, list):
            for v in x:
                walk(v)
    walk(slide)


def account_names(refresh=False, skip=False):
    """{account_id: name} from a local cache of OMNI_PROD.CORE.ACCOUNTS (personal folder, never committed)."""
    path = os.path.join(LOCAL, 'account-names.json')
    fresh = os.path.exists(path) and (time.time() - os.path.getmtime(path)) < 7 * 86400
    if not skip and (refresh or not fresh):
        try:
            sys.path.insert(0, os.path.join(HERE, 'slides', '04-active-accounts'))
            import refresh as r04
            con, cur, _ = r04.connect()
            try:
                rows = cur.execute('SELECT ACCOUNT_ID, ACCOUNT_NAME FROM OMNI_PROD.CORE.ACCOUNTS WHERE ACCOUNT_ID IS NOT NULL').fetchall()
            finally:
                con.close()
            os.makedirs(LOCAL, exist_ok=True)
            json.dump(dict(rows), open(path, 'w', encoding='utf-8'), ensure_ascii=False)
            print(f'Account names refreshed ({len(rows)}) -> {os.path.relpath(path)}')
        except Exception as e:  # noqa: BLE001 — no Snowflake access: keep the old list, or show IDs
            print(f'Account names not refreshed ({str(e)[:80]}); using {"the cached list" if os.path.exists(path) else "account IDs"}')
    if skip:
        return {}
    return json.load(open(path, encoding='utf-8')) if os.path.exists(path) else {}


def resolve_accounts(x, names):
    """Replace every "acct:<ID>" string with the account name (or the ID when the name is unknown)."""
    if isinstance(x, str):
        return names.get(x[5:], x[5:]) if x.startswith('acct:') else x
    if isinstance(x, list):
        return [resolve_accounts(v, names) for v in x]
    if isinstance(x, dict):
        return {k: resolve_accounts(v, names) for k, v in x.items()}
    return x


def make_slide(n, meta, body, data, section, sec_no, parked=False):
    slide = json.loads(json.dumps(data))   # deep copy: row info is added below
    slide.update({'id': n, 'title': meta['title'], 'section': f'Section {sec_no} — {section}', 'sectionShort': section,
                  'question': body.get('Question', ''), **data_source(body),
                  'owner': meta.get('owner', 'TBD')})
    if meta.get('tag'):
        slide['sectionTag'] = meta['tag']
    if parked:
        slide['isTbd'] = True
    add_customer_type_info(slide)
    return slide


def build(check_only=False, with_backlog=False):
    deck = json.load(open(os.path.join(HERE, 'deck.json'), encoding='utf-8'))
    sec_index = {name: i for i, name in enumerate(deck['sections'])}
    out, errors = [], []
    intro = intro_slide()
    if intro:
        out.append(intro)
    on_disk = sorted(d for d in os.listdir(os.path.join(HERE, 'slides')) if not d.startswith('.'))
    if on_disk != sorted(deck['slides']):
        errors.append(f'slides/ folders and deck.json "slides" differ: '
                      f'only on disk {sorted(set(on_disk) - set(deck["slides"]))}, '
                      f'only in deck.json {sorted(set(deck["slides"]) - set(on_disk))}')
    num, prev = 0, None
    for n, folder in enumerate(deck['slides'], start=1):
        # A variant (e.g. 02-north-star-adoption_nikhil) sits right after its slide and keeps its number.
        if not (prev and '_' in folder and folder.split('_')[0] == prev):
            num += 1
            prev = folder
        if not folder.startswith(f'{num:02d}-'):
            errors.append(f'{folder}: is slide {num} in deck.json, so the folder should start with "{num:02d}-"')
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
                out.append(make_slide(len(out) + (0 if intro else 1), *r, BACKLOG_SECTION, len(deck['sections']), parked=True))
    if errors:
        print('Build failed:\n  ' + '\n  '.join(errors)); sys.exit(1)
    if check_only:
        print(f'OK — {len(out)} slides'); return
    if '"acct:' in json.dumps(out):
        names = account_names(refresh='--refresh-names' in sys.argv, skip='--no-names' in sys.argv)
        out = resolve_accounts(out, names)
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
