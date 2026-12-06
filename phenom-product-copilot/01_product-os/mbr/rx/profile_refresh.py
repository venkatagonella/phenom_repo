#!/usr/bin/env python3
"""Rebuild data.json for slides 08 (action rate), 09 (profile usage) and 10 (effort) from the local working copy of
the shared profile table (CID.KPI_SCHEMA.RX_MBR_PROFILE_PAGE_VIEWS, one row per profile page view, US only).

    python3 pipeline/download.py
    D=02_personal-os/outputs/mbr-rx/data
    python3 profile_refresh.py $D/rx-profile.sqlite $D/rx-north-star.sqlite [02_personal-os/outputs/mbr-rx/rx-mbr.sqlite]

Second file: any store with the accounts table (refnum, account_id, customer_type), written by pipeline/download.py.
Third file (slide 09 only): slide 05's account-level active users (rx04_account_period, filled by
slides/04-active-accounts/refresh.py). Only counts and percentages are written: no emails, no account names.
Last 12 complete months and the last 6 complete weeks (Mon–Sun); last year is not pulled (shown as -).
"""
import json, os, sqlite3, statistics, sys
from datetime import date, timedelta

HERE = os.path.dirname(os.path.abspath(__file__))
ACTIONS = [('status', 'Hiring status change'), ('interview', 'Interview invite'), ('sms', '1:1 SMS'), ('email', '1:1 email'),
           ('apply', 'Recruiter-initiated apply'), ('forward', 'Forward profile'), ('screening', 'Screening invite')]
LEN_BANDS = ['Under 5 s', '5–30 s', '30 s–2 min', '2–10 min', '10 min or more']
RD_BANDS = ['Under 20 a day', '20–99 a day', '100–299 a day', '300 or more a day']
MIN_VIEWS = 200     # accounts in the spread table need this many views in the period


def build_cube(db):
    """One aggregate row per day × account × view kind × page-length band × profiles-a-day band."""
    db.executescript(f'''
        DROP TABLE IF EXISTS temp.rd;
        CREATE TEMP TABLE rd AS SELECT day, recruiter_id, COUNT(*) AS n FROM page_views GROUP BY 1, 2;
        CREATE INDEX temp.rd_k ON rd(day, recruiter_id);
        DROP TABLE IF EXISTS temp.cube;
        CREATE TEMP TABLE cube AS
        SELECT p.day, p.refnum, p.view_kind,
               CASE WHEN p.page_seconds < 5 THEN 0 WHEN p.page_seconds < 30 THEN 1 WHEN p.page_seconds < 120 THEN 2
                    WHEN p.page_seconds < 600 THEN 3 ELSE 4 END AS len_band,
               CASE WHEN r.n < 20 THEN 0 WHEN r.n < 100 THEN 1 WHEN r.n < 300 THEN 2 ELSE 3 END AS rd_band,
               COUNT(*) AS views, SUM(p.acted) AS acted,
               {', '.join(f'SUM(p.a_{a}) AS a_{a}' for a, _ in ACTIONS)}
        FROM page_views p JOIN rd r ON r.day = p.day AND r.recruiter_id = p.recruiter_id
        GROUP BY 1, 2, 3, 4, 5;
        CREATE INDEX temp.cube_day ON cube(day);''')


def periods():
    last_sun = date(2026, 11, 29)
    weeks = [(last_sun - timedelta(days=7 * i + 6), last_sun - timedelta(days=7 * i)) for i in range(5, -1, -1)]
    months = []
    for i in range(12):
        y, m = (2025, 12) if i == 0 else (2026, i)
        start = date(y, m, 1)
        end = (date(y + (m == 12), m % 12 + 1, 1) - timedelta(days=1))
        months.append((start, end))
    return weeks, months


def main(path, accounts_path):
    db = sqlite3.connect(path)
    db.execute('ATTACH ? AS ns', (accounts_path,))
    build_cube(db)
    types = dict(db.execute('SELECT refnum, customer_type FROM ns.accounts'))
    weeks, months = periods()

    def agg(start, end, where='1=1'):
        cols = 'SUM(views), SUM(acted), ' + ', '.join(f'SUM(a_{a})' for a, _ in ACTIONS)
        r = db.execute(f'SELECT {cols} FROM cube WHERE day BETWEEN ? AND ? AND {where}', (start.isoformat(), end.isoformat())).fetchone()
        return [v or 0 for v in r]

    pct = lambda a, b: round(100 * a / b, 1) if b else None
    def series(fn):
        return {'weeks': [fn(s, e) for s, e in weeks], 'months': [fn(s, e) for s, e in months]}
    def row(label, s, hl=False, fmt=None, info=None):
        r = {'label': label, 'highlight': hl, 'weeks': s['weeks'], 'months': s['months']}
        if fmt: r['fmt'] = fmt
        if info: r['info'] = info
        return r
    rate = lambda where='1=1': series(lambda s, e: (lambda t: pct(t[1], t[0]))(agg(s, e, where)))

    def type_where(t):
        refs = [r for r, ty in types.items() if ty == t]
        return 'refnum IN (' + ','.join(f"'{r}'" for r in refs) + ')' if refs else '0'

    def spread(q):
        def f(s, e):
            rs = [a / v for v, a in db.execute('SELECT SUM(views), SUM(acted) FROM cube WHERE day BETWEEN ? AND ? GROUP BY refnum '
                                               'HAVING SUM(views) >= ?', (s.isoformat(), e.isoformat(), MIN_VIEWS))]
            if len(rs) < 4: return None
            return round(100 * statistics.quantiles(rs, n=4)[q], 1)
        return series(f)

    accts = series(lambda s, e: db.execute('SELECT COUNT(*) FROM (SELECT refnum FROM cube WHERE day BETWEEN ? AND ? GROUP BY refnum '
                                           'HAVING SUM(views) >= ?)', (s.isoformat(), e.isoformat(), MIN_VIEWS)).fetchone()[0])
    last = agg(*months[-1])
    share = lambda where: pct(agg(*months[-1], where)[0], last[0])

    tables = [
        {'title': 'Profile views and actions', 'note': 'An action counts when it happens in the same page view · action rows are % of all views and overlap, so they do not sum', 'rows': [
            row('Profile page views (K)', series(lambda s, e: round(agg(s, e)[0] / 1000, 1))),
            row('With an action (K)', series(lambda s, e: round(agg(s, e)[1] / 1000, 1))),
            row('Profile action rate (%)', rate(), hl=True, fmt='%'),
            row('— full profile (%)', rate("view_kind = 'Full profile'"), fmt='%', info='Action rate of views of the full profile page.'),
            row('— side panel (%)', rate("view_kind = 'Side panel'"), fmt='%', info='Action rate of views in the side panel (lead detail panel).'),
        ] + [row(f'{label} (% of views)', series(lambda s, e, i=i: (lambda t: pct(t[2 + i], t[0]))(agg(s, e))), fmt='%')
             for i, (_, label) in enumerate(ACTIONS)]},
        {'title': 'By how long the page was open', 'note': 'Profile action rate (%) · share of views in the last month in brackets · short views are mostly click-throughs', 'rows': [
            row(f'{b} ({share(f"len_band = {i}"):.0f}%)', rate(f'len_band = {i}'), fmt='%') for i, b in enumerate(LEN_BANDS)]},
        {'title': 'By profiles opened per recruiter per day', 'note': 'Profile action rate (%) · share of views in the last month in brackets · a working-style proxy until personas come from CRM roles', 'rows': [
            row(f'{b} ({share(f"rd_band = {i}"):.0f}%)', rate(f'rd_band = {i}'), fmt='%') for i, b in enumerate(RD_BANDS)]},
        {'title': 'By customer type', 'note': 'Profile action rate (%)', 'rows': [
            row(t, rate(type_where(t)), fmt='%') for t in ('Phenom x ATS', 'Phenom Hire')]},
        {'title': 'Spread across accounts', 'note': f'Profile action rate (%) of accounts with ≥{MIN_VIEWS} views in the period', 'rows': [
            row('Accounts', accts),
            row('Lower quartile (%)', spread(0), fmt='%'),
            row('Median (%)', spread(1), fmt='%'),
            row('Upper quartile (%)', spread(2), fmt='%')]},
    ]
    folder = os.path.join(HERE, 'slides', '08-profile-action-rate')
    old = json.load(open(os.path.join(folder, 'data.json'), encoding='utf-8'))
    data = {
        'gap': False, 'isNew': old.get('isNew', True), 'chartType': 'weeks-months', 'chartUnit': '%',
        'metricLabel': 'Profile action rate — page views with an action in the same page view (%)',
        'weekLabels': [f'W{e.isocalendar()[1]}' for _, e in weeks], 'monthLabels': [s.strftime('%b') for s, _ in months],
        'cyLabel': 'Dec 2025 – Nov 2026', 'pyLabel': 'Last year (not pulled)',
        'periodLabel': 'Complete periods through W48 / Nov · US only',
        'customerType': 'ats',
        'cy': rate(), 'py': {'weeks': [None] * 6, 'months': [None] * 12}, 'wmTables': tables,
    }
    json.dump(data, open(os.path.join(folder, 'data.json'), 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
    print('slide 08 updated:', data['cy'])

    common = {k: data[k] for k in ('weekLabels', 'monthLabels', 'cyLabel', 'pyLabel', 'periodLabel', 'py', 'customerType', 'gap', 'isNew')}
    slide10(db, weeks, months, common, series, row, pct)
    if len(sys.argv) > 3:
        slide09(db, sys.argv[3], weeks, months, common, series, row, pct, types)


EFFORT = [('status', 'Hiring status change'), ('apply', 'Recruiter-initiated apply'), ('forward', 'Forward profile'),
          ('email', '1:1 email'), ('interview', 'Interview invite')]   # top 5 key actions (decided 2026-12-05)
IDLE = 600   # a profile view ends after 10 minutes without activity (decided 2026-12-05)


def slide10(db, weeks, months, common, series, row, pct):
    """Median seconds from opening the profile to the first top-5 key action; clicks as a reference.
    Approximation until profile_page_views.sql has the 10-minute cut-off and the first top-5 action: views whose
    first action is a top-5 action, actions more than 10 minutes after the open left out."""
    keys = [a for a, _ in EFFORT]
    cache = {}
    def get(s, e):
        if (s, e) not in cache:
            by = {}
            for a, c, sec in db.execute(f"SELECT first_action, clicks_to_action, seconds_to_action FROM page_views "
                                        f"WHERE acted = 1 AND day BETWEEN ? AND ? AND seconds_to_action <= {IDLE} "
                                        f"AND first_action IN ({','.join(repr(k) for k in keys)})", (s.isoformat(), e.isoformat())):
                by.setdefault(a, []).append((c, sec))
            cache[(s, e)] = by
        return cache[(s, e)]
    allv = lambda by: [v for vs in by.values() for v in vs]
    avg = lambda vs: round(sum(c for c, _ in vs) / len(vs), 1) if vs else None
    med = lambda vs, i: round(statistics.median(v[i] for v in vs)) if vs else None
    last = get(*months[-1])
    tot = len(allv(last))
    share = lambda a: round(100 * len(last.get(a, [])) / tot) if tot else 0
    data = {**common, 'chartType': 'weeks-months', 'chartUnit': 's',
            'metricLabel': 'Time from opening a profile to the first key action (median seconds)',
            'cy': series(lambda s, e: med(allv(get(s, e)), 1)),
            'wmTables': [
                {'title': 'Time to the first key action', 'note': 'Top 5 key actions · median seconds from profile open · share of the top 5 in the last month in brackets', 'rows': [
                    row('Key actions from a profile (K)', series(lambda s, e: round(len(allv(get(s, e))) / 1000, 1))),
                    row('Median time to the first key action (s)', series(lambda s, e: med(allv(get(s, e)), 1)), hl=True)] + [
                    row(f'— {label} ({share(a)}%)', series(lambda s, e, a=a: med(get(s, e).get(a, []), 1))) for a, label in EFFORT]},
                {'title': 'Clicks to the first key action (reference)', 'note': 'Average clicks · the interview invite is a multi-step dialog, so its clicks pull the average up', 'rows': [
                    row('All top 5 actions', series(lambda s, e: avg(allv(get(s, e))))),
                    row('Median clicks', series(lambda s, e: med(allv(get(s, e)), 0)), info='Half of the key actions take this many clicks or fewer.')] + [
                    row(f'— {label}', series(lambda s, e, a=a: avg(get(s, e).get(a, [])))) for a, label in EFFORT]},
            ]}
    json.dump(data, open(os.path.join(HERE, 'slides', '10-profile-effort-top-5-actions', 'data.json'), 'w', encoding='utf-8'),
              indent=1, ensure_ascii=False)
    print('slide 10 updated:', data['cy'])


def slide09(db, mbr_path, weeks, months, common, series, row, pct, types):
    """Approximate: profile users per account ÷ slide 05 active users of the same accounts (account-level counts)."""
    db.execute('ATTACH ? AS m', (mbr_path,))
    acct = dict(db.execute('SELECT refnum, account_id FROM ns.accounts'))
    key = lambda s, e, kind: f'W{e.isocalendar()[0]}-{e.isocalendar()[1]:02d}' if kind == 'w' else f'M{s.year}-{s.month:02d}'
    cache = {}
    def get(s, e, kind, t=None):
        k = (s, e, t)
        if k not in cache:
            per = {}
            for ref, users, acting in db.execute('SELECT refnum, COUNT(DISTINCT recruiter_id), COUNT(DISTINCT CASE WHEN acted = 1 '
                                                 'THEN recruiter_id END) FROM page_views WHERE day BETWEEN ? AND ? GROUP BY 1',
                                                 (s.isoformat(), e.isoformat())):
                if t and types.get(ref) != t:
                    continue
                a = acct.get(ref)
                if a:
                    u, c = per.get(a, (0, 0)); per[a] = (u + users, c + acting)
            active = dict(db.execute('SELECT account_id, all_active FROM m.rx04_account_period WHERE period = ?', (key(s, e, kind),)))
            ids = [a for a in per if a in active]
            cache[k] = (sum(active[a] for a in ids), sum(per[a][0] for a in ids), sum(per[a][1] for a in ids))
        return cache[k]
    def ser(fn, t=None):
        return {'weeks': [fn(*get(s, e, 'w', t)) for s, e in weeks], 'months': [fn(*get(s, e, 'm', t)) for s, e in months]}
    usage = lambda act, users, acting: pct(min(users, act), act)
    data = {**common, 'chartType': 'weeks-months', 'chartUnit': '%',
            'metricLabel': 'Profile usage — active users who opened a profile (%)',
            'cy': ser(usage),
            'wmTables': [
                {'title': 'Profile usage', 'note': 'US accounts with profile views · approximate: profile users per account ÷ the account\'s active CRM users from the Active Users slide', 'rows': [
                    row('Active CRM users (K)', ser(lambda a, u, c: round(a / 1000, 1)),
                        info='Active CRM users of the US accounts with profile views (Active Users slide). Subsidiaries roll up to the paying account, so a few non-US users are included.'),
                    row('Profile users — opened ≥1 profile (K)', ser(lambda a, u, c: round(u / 1000, 1))),
                    row('Profile usage (%)', ser(usage), hl=True, fmt='%'),
                    row('Users with a key action on a profile (K)', ser(lambda a, u, c: round(c / 1000, 1))),
                    row('— of profile users (%)', ser(lambda a, u, c: pct(c, u)), fmt='%')]},
                {'title': 'By customer type — profile usage (%)', 'note': '', 'rows': [
                    row(t, ser(usage, t), fmt='%') for t in ('Phenom x ATS', 'Phenom Hire')]},
            ]}
    json.dump(data, open(os.path.join(HERE, 'slides', '09-profile-usage', 'data.json'), 'w', encoding='utf-8'),
              indent=1, ensure_ascii=False)
    print('slide 09 updated:', data['cy'], [get(s, e, 'm') for s, e in months[-2:]])


if __name__ == '__main__':
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2])
