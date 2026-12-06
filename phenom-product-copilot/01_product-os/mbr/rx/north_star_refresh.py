#!/usr/bin/env python3
"""Rebuild data.json for slides 02 (recruiters working their jobs), 03 (active open jobs) and 15 (status changes in Phenom)
from the local SQLite store filled by the daily pull (north_star_actions.sql, north_star_open_jobs.sql).

    python3 pipeline/download.py --north-star-only
    python3 north_star_refresh.py 02_personal-os/outputs/mbr-rx/data/rx-north-star.sqlite

Tables: actions, status, open_jobs, accounts: local copies of CID.KPI_SCHEMA.RX_MBR_NS_* written by pipeline/download.py. Only counts and percentages are written: no emails,
no account names. Last 12 complete months and the last 6 complete weeks; last year is not pulled (shown as -).
Windows (definitions.md §1, §5):
  slide 02  threshold window: trailing 4 weeks ending on the Sunday (weeks), the calendar month (months)
  slide 03, 15  period: the week alone (Mon–Sun), the calendar month
"""
import json, os, sqlite3, sys
from datetime import date, timedelta

HERE = os.path.dirname(os.path.abspath(__file__))
BARS = [1, 5, 10, 25, 50]
BAR = 25            # working recruiter = ≥25 candidates moved on own open jobs
TOP_INDUSTRIES = 5
SHORT = {'Information Technology & Services': 'IT services', 'Pharmaceuticals, Biotech & Life Sciences': 'Pharma / life sciences',
         'Transportation/Logistics/Supply Chain': 'Logistics'}


def short(industry):
    """Short row label: 'Manufacturing (Aerospace, …)' → 'Manufacturing'."""
    return SHORT.get(industry, industry.split(' (')[0])


def periods(db):
    ends = sorted(r[0] for r in db.execute('SELECT DISTINCT period_end FROM open_jobs'))
    weeks = [e for e in ends if date.fromisoformat(e).weekday() == 6][-6:]
    months = [e for e in ends if (date.fromisoformat(e) + timedelta(days=1)).day == 1][-12:]
    return weeks, months


def windows(end, kind, slide):
    e = date.fromisoformat(end)
    if kind == 'month':
        return e.replace(day=1).isoformat(), end
    return (e - timedelta(days=27 if slide == 2 else 6)).isoformat(), end


def pct(a, b):
    return round(100 * a / b, 1) if b else None


def k(v):
    return round(v / 1000, 1)


def slide02(db, end, kind):
    start, end_ = windows(end, kind, 2)
    rows = db.execute('''
        WITH reg AS (SELECT DISTINCT refnum, job_id, registered_email AS email FROM open_jobs
                     WHERE period_end = ? AND registered_email IS NOT NULL)
        SELECT r.refnum, r.email, COALESCE(SUM(a.candidates_moved), 0),
               COUNT(DISTINCT CASE WHEN a.candidates_moved > 0 THEN a.day END)
        FROM reg r LEFT JOIN actions a ON a.refnum = r.refnum AND a.job_id = r.job_id AND a.email = r.email
             AND a.day BETWEEN ? AND ?
        GROUP BY 1, 2''', (end, start, end_)).fetchall()
    return rows   # (refnum, email, candidates_moved, active_days)


def slide03(db, end, kind):
    start, end_ = windows(end, kind, 3)
    return db.execute('''
        WITH jobs AS (SELECT DISTINCT refnum, job_id FROM open_jobs WHERE period_end = ?),
        worked AS (SELECT refnum, job_id, MAX(c_status > 0) st, MAX(c_reject > 0) rj,
                          MAX(c_interview > 0 OR c_screening_invite > 0) inv, MAX(c_screening_eval > 0) ev
                   FROM actions WHERE day BETWEEN ? AND ? AND candidates_moved > 0 GROUP BY 1, 2)
        SELECT j.refnum, w.job_id IS NOT NULL, COALESCE(w.st, 0), COALESCE(w.rj, 0), COALESCE(w.inv, 0), COALESCE(w.ev, 0)
        FROM jobs j LEFT JOIN worked w ON w.refnum = j.refnum AND w.job_id = j.job_id''', (end, start, end_)).fetchall()


def slide15(db, end, kind):
    start, end_ = windows(end, kind, 15)
    return db.execute('''
        SELECT s.refnum, SUM(s_synced), SUM(s_automation), SUM(s_manual), SUM(s_bulk), SUM(s_reject), SUM(s_hm)
        FROM status s JOIN accounts a ON a.refnum = s.refnum
        WHERE s.day BETWEEN ? AND ? GROUP BY 1''', (start, end_)).fetchall()


def series(fn, weeks, months):
    return {'weeks': [fn(e, 'week') for e in weeks], 'months': [fn(e, 'month') for e in months]}


def row(label, s, hl=False, fmt=None, info=None):
    r = {'label': label, 'highlight': hl, 'weeks': s['weeks'], 'months': s['months']}
    if fmt:
        r['fmt'] = fmt
    if info:
        r['info'] = info
    return r


def update(folder, fields, tables):
    path = os.path.join(HERE, 'slides', folder, 'data.json')
    data = json.load(open(path, encoding='utf-8'))
    data.update(fields)
    data['wmTables'] = tables
    json.dump(data, open(path, 'w', encoding='utf-8'), indent=1, ensure_ascii=False)


def main(path):
    db = sqlite3.connect(path)
    db.execute('CREATE INDEX IF NOT EXISTS actions_key ON actions(refnum, job_id, email, day)')
    db.execute('CREATE INDEX IF NOT EXISTS status_day ON status(day)')
    weeks, months = periods(db)
    acct = {r[0]: {'type': r[1], 'industry': r[2] or 'Unknown', 'tier': r[3]} for r in db.execute(
        'SELECT refnum, customer_type, industry, tier FROM accounts')}
    common = {
        'weekLabels': [f"W{date.fromisoformat(e).isocalendar()[1]}" for e in weeks],
        'monthLabels': [date.fromisoformat(e).strftime('%b') for e in months],
        'cyLabel': f"{date.fromisoformat(months[0]).strftime('%b %Y')} – {date.fromisoformat(months[-1]).strftime('%b %Y')}",
        'pyLabel': 'Last year (not pulled)', 'py': {'weeks': [None] * len(weeks), 'months': [None] * len(months)},
        'gap': False, 'customerType': 'ats',
    }
    nulls = lambda: {'weeks': [None] * len(weeks), 'months': [None] * len(months)}

    # ── slide 02 ──
    cache = {(e, kd): slide02(db, e, kd) for kd, es in (('week', weeks), ('month', months)) for e in es}
    def s2(sel, val):
        return series(lambda e, kd: val([r for r in cache[(e, kd)] if sel(r)]), weeks, months)
    working = lambda rs: pct(sum(1 for r in rs if r[2] >= BAR), len(rs))
    allr = lambda r: True
    ind_rank = sorted({acct.get(r[0], {}).get('industry', 'Unknown') for r in cache[(months[-1], 'month')]},
                      key=lambda i: -sum(1 for r in cache[(months[-1], 'month')] if acct.get(r[0], {}).get('industry') == i))
    ind_rank = [i for i in ind_rank if i != 'Unknown'][:TOP_INDUSTRIES]
    update('02-north-star-adoption', {**common, 'cy': s2(allr, working)}, [
        {'title': 'Recruiters working their jobs', 'note': f'Working = ≥{BAR} candidates moved on own open jobs · week = trailing 4 weeks, month = calendar month', 'rows': [
            row('Registered recruiters (K)', s2(allr, lambda rs: k(len(rs)))),
            row(f'Working, ≥{BAR} candidates (K)', s2(allr, lambda rs: k(sum(1 for r in rs if r[2] >= BAR)))),
            row('Working (%)', s2(allr, working), hl=True, fmt='%')]},
        {'title': 'How much registered recruiters work their jobs', 'note': '% of registered recruiters · candidates moved on own open jobs · rows overlap', 'rows':
            [row(f'≥{b} candidate{"s" if b > 1 else ""}', s2(allr, lambda rs, b=b: pct(sum(1 for r in rs if r[2] >= b), len(rs))), hl=(b == BAR), fmt='%') for b in BARS]
            + [row('≥8 active days', s2(allr, lambda rs: pct(sum(1 for r in rs if r[3] >= 8), len(rs))), fmt='%')]},
        {'title': 'By customer type', 'note': '', 'rows': [
            row(t, s2(lambda r, t=t: acct.get(r[0], {}).get('type') == t, working), fmt='%') for t in ('Phenom x ATS', 'Phenom Hire')]},
        {'title': f'By industry — top {TOP_INDUSTRIES}', 'note': 'Industry from the account · top 5 by registered recruiters in the last month', 'rows': [
            row(short(i), s2(lambda r, i=i: acct.get(r[0], {}).get('industry') == i, working), fmt='%') for i in ind_rank]},
    ])

    # ── slide 03 ──
    cache3 = {(e, kd): slide03(db, e, kd) for kd, es in (('week', weeks), ('month', months)) for e in es}
    def s3(sel, val):
        return series(lambda e, kd: val([r for r in cache3[(e, kd)] if sel(r)]), weeks, months)
    active = lambda rs: pct(sum(r[1] for r in rs), len(rs))
    ind3 = sorted({acct.get(r[0], {}).get('industry', 'Unknown') for r in cache3[(months[-1], 'month')]},
                  key=lambda i: -sum(1 for r in cache3[(months[-1], 'month')] if acct.get(r[0], {}).get('industry') == i))
    ind3 = [i for i in ind3 if i != 'Unknown'][:TOP_INDUSTRIES]
    update('03-north-star-impact', {**common, 'cy': s3(allr, active)}, [
        {'title': 'Active open jobs', 'note': 'Week = touched in that week · Month = touched in that month · open job = ≥5 applications in the 4 weeks before · action rows overlap', 'rows': [
            row('Open jobs (K)', s3(allr, lambda rs: k(len(rs)))),
            row('Active (K)', s3(allr, lambda rs: k(sum(r[1] for r in rs)))),
            row('Active (%)', s3(allr, active), hl=True, fmt='%'),
            row('— status change (%)', s3(allr, lambda rs: pct(sum(r[2] for r in rs), len(rs))), fmt='%'),
            row('— reject (%)', s3(allr, lambda rs: pct(sum(r[3] for r in rs), len(rs))), fmt='%'),
            row('— invite (%)', s3(allr, lambda rs: pct(sum(r[4] for r in rs), len(rs))), fmt='%'),
            row('— evaluation (%)', s3(allr, lambda rs: pct(sum(r[5] for r in rs), len(rs))), fmt='%')]},
        {'title': 'By customer type', 'note': '', 'rows': [
            row(t, s3(lambda r, t=t: acct.get(r[0], {}).get('type') == t, active), fmt='%') for t in ('Phenom x ATS', 'Phenom Hire')]},
        {'title': f'By industry — top {TOP_INDUSTRIES}', 'note': 'Industry from the account · top 5 by open jobs in the last month', 'rows': [
            row(short(i), s3(lambda r, i=i: acct.get(r[0], {}).get('industry') == i, active), fmt='%') for i in ind3]},
    ])

    # ── slide 15 ──
    cache15 = {(e, kd): slide15(db, e, kd) for kd, es in (('week', weeks), ('month', months)) for e in es}
    def tot(rs):
        z = [0] * 6
        for r in rs:
            z = [a + (b or 0) for a, b in zip(z, r[1:])]
        syn, aut, man, bulk, rej, hm = z
        made = aut + man + bulk + rej + hm
        return {'all': made + syn, 'synced': syn, 'made': made, 'aut': aut, 'man': man, 'bulk': bulk, 'rej': rej, 'hm': hm}
    def s15(sel, val):
        return series(lambda e, kd: val(tot([r for r in cache15[(e, kd)] if sel(r)])), weeks, months)
    xats = lambda r: acct.get(r[0], {}).get('type') == 'Phenom x ATS'
    made_pct = lambda t: pct(t['made'], t['all'])
    share = lambda key: (lambda t: pct(t[key], t['all']))
    update('15-status-changes-in-phenom', {**common, 'cy': s15(xats, made_pct),
                                           'metricLabel': 'Status changes made in Phenom — Phenom x ATS (%)'}, [
        {'title': 'Hiring status changes — Phenom x ATS', 'note': 'First status of a new application not counted · rows under Made in Phenom are % of all changes and sum to it', 'rows': [
            row('All status changes (M)', s15(xats, lambda t: round(t['all'] / 1e6, 2))),
            row('Synced from the ATS (M)', s15(xats, lambda t: round(t['synced'] / 1e6, 2))),
            row('Made in Phenom (M)', s15(xats, lambda t: round(t['made'] / 1e6, 2))),
            row('Made in Phenom (%)', s15(xats, made_pct), hl=True, fmt='%'),
            row('— manual (%)', s15(xats, share('man')), fmt='%'),
            row('— bulk (%)', s15(xats, share('bulk')), fmt='%', info='A person changing 5 or more applications in the same minute.'),
            row('— reject (%)', s15(xats, share('rej')), fmt='%', info='Rejections made in Phenom (logged as their own event, not as a status change).'),
            row('— automation (%)', s15(xats, share('aut')), fmt='%'),
            row('— hiring managers (%)', s15(xats, share('hm')), fmt='%', info='Status changes made by hiring managers in the Phenom Hiring Manager solution.')]},
        {'title': 'By customer type', 'note': 'Made in Phenom (%)', 'rows': [
            row(t, s15(lambda r, t=t: acct.get(r[0], {}).get('type') == t, made_pct), fmt='%') for t in ('Phenom x ATS', 'Phenom Hire')]},
        {'title': 'By tier — Phenom x ATS', 'note': 'Made in Phenom (%) · tier at the end of the last month', 'rows': [
            row(t, s15(lambda r, t=t: xats(r) and acct.get(r[0], {}).get('tier') == t, made_pct), fmt='%')
            for t in ('Elite', 'Enterprise', 'Strategic Majors', 'Majors')]},
    ])
    print(f'slides 02, 03, 15 updated: weeks {common["weekLabels"]}, months {common["monthLabels"][0]}–{common["monthLabels"][-1]}')


if __name__ == '__main__':
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    main(sys.argv[1])
