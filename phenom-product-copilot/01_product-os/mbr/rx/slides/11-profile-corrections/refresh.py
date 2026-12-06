#!/usr/bin/env python3
"""Refresh slide 11 (Profile Corrections) from the shared Snowflake tables, then rewrite data.json.

    python3 refresh.py

Reads CID.KPI_SCHEMA.RX_MBR_PROFILE_PAGE_VIEWS (profiles viewed, US) and RX_MBR_PROFILE_EDITS (hand edits, built by
../../profile_corrections.sql). One query returns a row per period × account; only totals go into data.json.
Login: browser SSO via ../04-active-accounts/refresh.py connect().
"""
import json, os, statistics, sys
from datetime import date, timedelta

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '04-active-accounts'))
import refresh as r04  # noqa: E402

LAST_SUN = date(2026, 11, 29)
WEEKS = [(f'W{(LAST_SUN - timedelta(days=7 * i)).isocalendar()[1]}', LAST_SUN - timedelta(days=7 * i + 6), LAST_SUN - timedelta(days=7 * i))
         for i in range(5, -1, -1)]
MONTHS, d = [], date(2025, 12, 1)
while d <= date(2026, 11, 1):
    MONTHS.append((d.strftime('%b'), d, r04.month_end(d))); d = r04.month_end(d) + timedelta(days=1)
MIN_VIEWED = 200   # accounts in the spread table

SQL = """
WITH p AS (SELECT column1 k, column2::DATE s, column3::DATE e FROM VALUES {vals}),
v AS (SELECT p.k, pv.REFNUM, pv.CANDIDATE_ID FROM CID.KPI_SCHEMA.RX_MBR_PROFILE_PAGE_VIEWS pv
      JOIN p ON pv.DAY BETWEEN p.s AND p.e GROUP BY 1, 2, 3),
ed AS (SELECT p.k, e.REFNUM, e.CANDIDATE_ID, MAX(IFF(e.SOURCE = 'work_experience', 1, 0)) we, SUM(e.EDITS) n
       FROM CID.KPI_SCHEMA.RX_MBR_PROFILE_EDITS e JOIN p ON e.DAY BETWEEN p.s AND p.e GROUP BY 1, 2, 3)
SELECT v.k, v.REFNUM, IFF(ANY_VALUE(a.ATS) = 'Phenom Hire', 'Phenom Hire', 'Phenom x ATS') ctype,
  COUNT(*) viewed, COUNT(ed.CANDIDATE_ID) corrected, COALESCE(SUM(ed.we), 0) we, COALESCE(SUM(ed.n), 0) edits
FROM v LEFT JOIN ed ON ed.k = v.k AND ed.REFNUM = v.REFNUM AND ed.CANDIDATE_ID = v.CANDIDATE_ID
LEFT JOIN OMNI_PROD.CORE.ACCOUNTS a ON a.REFNUM = v.REFNUM
GROUP BY 1, 2"""


def main():
    keys = [(f'w{i}', s, e) for i, (_, s, e) in enumerate(WEEKS)] + [(f'm{i}', s, e) for i, (_, s, e) in enumerate(MONTHS)]
    con, cur, _ = r04.connect()
    cur.execute('USE ROLE ANALYTICS_USERS'); cur.execute('USE WAREHOUSE CID_FLASH')
    rows = cur.execute(SQL.format(vals=','.join(f"('{k}','{s}','{e}')" for k, s, e in keys))).fetchall()
    con.close()
    by = {}
    for k, ref, ctype, viewed, corr, we, edits in rows:
        by.setdefault(k, []).append((ref, ctype, viewed, corr, we, edits))

    pct = lambda a, b: round(100 * a / b, 2) if b else None
    def tot(k, sel=lambda r: True):
        rs = [r for r in by.get(k, []) if sel(r)]
        return [sum(r[i] for r in rs) for i in range(2, 6)]   # viewed, corrected, we, edits
    def series(fn):
        return {'weeks': [fn(f'w{i}') for i in range(len(WEEKS))], 'months': [fn(f'm{i}') for i in range(len(MONTHS))]}
    def row(label, s, hl=False, fmt=None, info=None):
        r = {'label': label, 'highlight': hl, 'weeks': s['weeks'], 'months': s['months']}
        if fmt: r['fmt'] = fmt
        if info: r['info'] = info
        return r
    rate = lambda sel=lambda r: True: series(lambda k: (lambda t: pct(t[1], t[0]))(tot(k, sel)))
    def spread(q):
        def f(k):
            rs = [r[3] / r[2] for r in by.get(k, []) if r[2] >= MIN_VIEWED]
            return round(100 * statistics.quantiles(rs, n=4)[q], 2) if len(rs) >= 4 else None
        return series(f)

    path = os.path.join(HERE, 'data.json')
    old = json.load(open(path, encoding='utf-8'))
    data = {
        'lowerIsBetter': True, 'gap': False, 'isNew': old.get('isNew', True), 'chartType': 'weeks-months', 'chartUnit': '%',
        'metricLabel': 'Viewed profiles corrected by hand (%)',
        'weekLabels': [w[0] for w in WEEKS], 'monthLabels': [m[0] for m in MONTHS],
        'cyLabel': 'Dec 2025 – Nov 2026', 'pyLabel': 'Last year (not pulled)',
        'periodLabel': 'Complete periods through W48 / Nov · US only', 'customerType': 'ats',
        'cy': rate(), 'py': {'weeks': [None] * len(WEEKS), 'months': [None] * len(MONTHS)},
        'wmTables': [
            {'title': 'Profile corrections', 'note': 'Unique profiles per account · a correction is a hand edit of the profile by a person in the same period', 'rows': [
                row('Profiles viewed (K)', series(lambda k: round(tot(k)[0] / 1000, 1))),
                row('Corrected by hand (K)', series(lambda k: round(tot(k)[1] / 1000, 1))),
                row('Corrected (%) of viewed', rate(), hl=True, fmt='%'),
                row('Edits per corrected profile', series(lambda k: (lambda t: round(t[3] / t[1], 1) if t[1] else None)(tot(k))))]},
            {'title': 'What was corrected (% of corrected profiles)', 'note': 'Only work experience has its own event; which other field was edited is not recorded yet', 'rows': [
                row('Work experience', series(lambda k: (lambda t: pct(t[2], t[1]))(tot(k))), fmt='%',
                    info='Profiles where a person saved an edit of the work experience fields.'),
                row('Other profile fields', series(lambda k: (lambda t: pct(t[1] - t[2], t[1]))(tot(k))), fmt='%',
                    info='Profiles edited by hand without a work-experience edit. The data does not say which field (name, contact details, education or other).')]},
            {'title': 'By customer type — corrected (%) of viewed', 'note': '', 'rows': [
                row(t, rate(lambda r, t=t: r[1] == t), fmt='%') for t in ('Phenom x ATS', 'Phenom Hire')]},
            {'title': 'Spread across accounts', 'note': f'Corrected (%) of viewed, accounts with ≥{MIN_VIEWED} viewed profiles in the period', 'rows': [
                row('Accounts', series(lambda k: sum(1 for r in by.get(k, []) if r[2] >= MIN_VIEWED))),
                row('Lower quartile (%)', spread(0), fmt='%'), row('Median (%)', spread(1), fmt='%'),
                row('Upper quartile (%)', spread(2), fmt='%')]},
        ]}
    json.dump(data, open(path, 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
    print('slide 11 updated:', data['cy'])
    for t in data['wmTables']:
        print('##', t['title'])
        for r in t['rows']:
            print(f"  {r['label'][:40]:40}", r['weeks'], '|', r['months'])


if __name__ == '__main__':
    main()
