#!/usr/bin/env python3
"""Refresh slide 06 (Recruiter Retention) from Snowflake into the local SQLite file, then rebuild data.json.

    python3 refresh.py                # this year: last 6 complete weeks + last 12 complete months
    python3 refresh.py --year py      # the same periods last year
    python3 refresh.py --json-only    # rebuild data.json from the local file, no Snowflake
    python3 refresh.py --force        # re-pull periods already in the local file

Definitions: ../../definitions.md (§4 recruiter funnel). Same building blocks, login and local file as
slide 04 (../04-active-accounts/refresh.py, imported here):
- Active recruiter = registered recruiter (on the hiring team of an open job, enabled Service Hub user
  with any CRM role) with ≥1 business action in the window. Sub-accounts without seats roll up to the parent.
- Return rate for a period = of the recruiters active in the period before it, the share with ≥1
  business action again in this period. Month: last month → this month. Week: last week → this week
  (Mon–Sun). The latest period always has a value.
Table: rx06_account_period (one row per account per period; account-level, keep it out of git).
"""
import argparse, importlib.util, json, os, sys, time
from datetime import date, datetime, timedelta

HERE = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location('rx04', os.path.join(HERE, '..', '04-active-accounts', 'refresh.py'))
rx04 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(rx04)
T = 'RX06'

ROW_INFO = {
    'Active recruiters (base)': 'Registered recruiters with at least one real action in Phenom in the period before (last week for a week, last month for a month). The starting group.',
    'Returned this period': 'Of the starting group, those who did at least one real action in Phenom again in this period.',
    'Did not return': 'Of the starting group, those with no real action in this period.',
    'Return rate (%)': 'Returned ÷ starting group. This is the number on the chart.',
}


def period_rows(weeks, months):
    """(key, label, mdate, window start, base mdate, base window start)"""
    out = []
    for w in weeks:
        out.append((rx04.week_key(w), f'W{w.isocalendar()[1]}', w, w - timedelta(days=6), w - timedelta(days=7), w - timedelta(days=13)))  # last week → this week
    for m in months:
        s = m.replace(day=1)
        b = s - timedelta(days=1)
        out.append((rx04.month_key(m), m.strftime('%b'), m, s, b, b.replace(day=1)))
    return out


def open_db():
    con = rx04.open_db()
    con.execute("""CREATE TABLE IF NOT EXISTS rx06_account_period (
        period TEXT, account_id TEXT, tier TEXT, customer_type TEXT, base_active INTEGER, returned INTEGER,
        pulled_at TEXT, PRIMARY KEY (period, account_id))""")
    return con


def have_periods(con):
    return {r[0] for r in con.execute('SELECT DISTINCT period FROM rx06_account_period')}


def pull(cur, schema, prows):
    vals = ','.join(f"('{k}','{m}','{w}','{bm}','{bw}')" for k, _, m, w, bm, bw in prows)
    bmonths = rx04.sql_list(sorted({str(p[4].replace(day=1)) for p in prows}))
    rx04.load_activity(cur, schema, min(p[5] for p in prows), max(p[2] for p in prows))
    act = f'{schema}.{rx04.TMP}_ACTIVE_DAILY'
    rx04.run(cur, f"""CREATE OR REPLACE TEMPORARY TABLE {schema}.{T}_OPEN_JOBS AS
        WITH m AS (SELECT column1 PERIOD, column4::DATE BMDATE FROM VALUES {vals}),
        a AS (SELECT DISTINCT REFNUM, JOB_ID, APPLICATION_ID, TO_DATE(APPLIED_DATE) D FROM CID.RAW_SCHEMA.RB_APPLICATIONS
              WHERE APPLIED_DATE >= '{min(p[4] for p in prows) - timedelta(days=28)}' AND APPLIED_DATE < '{max(p[4] for p in prows) + timedelta(days=1)}'
                AND JOB_ID IS NOT NULL AND JOB_ID <> '')
        SELECT m.PERIOD, m.BMDATE, a.REFNUM, a.JOB_ID FROM a JOIN m ON a.D > DATEADD(day, -28, m.BMDATE) AND a.D <= m.BMDATE
        GROUP BY 1,2,3,4 HAVING COUNT(DISTINCT a.APPLICATION_ID) >= 5""", 'open jobs (base)')
    rx04.run(cur, f"""CREATE OR REPLACE TEMPORARY TABLE {schema}.{T}_HT AS
        SELECT DISTINCT o.PERIOD, o.REFNUM, LOWER(TRIM(h.EMAIL_ID)) EMAIL
        FROM {schema}.{T}_OPEN_JOBS o JOIN CID.RAW_SCHEMA.RB_JOBS_HIRING_TEAM h ON h.REFNUM = o.REFNUM AND h.JOB_ID = o.JOB_ID
        WHERE h.ROLE IN ('Recruiter','Sourcer') AND TO_DATE(h.CREATED_DATE) <= o.BMDATE
          AND h.EMAIL_ID IS NOT NULL AND h.EMAIL_ID <> '' AND h.EMAIL_ID NOT ILIKE '%phenom%'""", 'hiring teams (base)')
    rx04.run(cur, rx04.PROF_SQL.format(t=f'{schema}.{T}_PROF'), 'registered users')
    rx04.run(cur, rx04.REFMAP_SQL.format(t=f'{schema}.{T}_REFMAP'), 'sub-account map')
    cur = rx04.run(cur, f"""
        WITH m AS (SELECT column1 PERIOD, column2::DATE MDATE, column3::DATE WSTART, column4::DATE BMDATE, column5::DATE BWSTART,
                          DATE_TRUNC(month, column4::DATE) BRMONTH FROM VALUES {vals}),
        seats AS (SELECT REPORTING_MONTH, ACCOUNT_ID, BOOLOR_AGG(SKU = 'RX-2000') PHENOM_HIRE
                  FROM OMNI_PROD.REVENUE.PRODUCT_RENEWAL_ACV_MONTHLY
                  WHERE RENEWAL_ACV > 0 AND REPORTING_MONTH IN ({bmonths}) GROUP BY 1,2
                  HAVING SUM(IFF(SKU IN ('RX-4001','RX-CRM-4035'), QUANTITY, 0)) > 0),
        b AS (SELECT m.PERIOD, a.ACCOUNT_ID, a.REFNUM, s.PHENOM_HIRE, COALESCE(hd.TIER, a.TIER) TIER
              FROM m JOIN seats s ON s.REPORTING_MONTH = m.BRMONTH
              JOIN OMNI_PROD.CORE.ACCOUNTS a ON a.ACCOUNT_ID = s.ACCOUNT_ID AND a.ACCOUNT_STATUS = 'Customer' AND a.REFNUM IS NOT NULL
              LEFT JOIN OMNI_PROD.CORE.ACCOUNT_HISTORY_DAILY hd ON hd.ACCOUNT_ID = a.ACCOUNT_ID AND hd.SNAPSHOT_DATE = m.BMDATE),
        {rx04.BREF_CTE.format(refmap=f'{schema}.{T}_REFMAP')},
        prev AS (SELECT DISTINCT m.PERIOD, d.EMAIL FROM {act} d JOIN m ON d.DAY BETWEEN m.BWSTART AND m.BMDATE),
        curr AS (SELECT DISTINCT m.PERIOD, d.EMAIL FROM {act} d JOIN m ON d.DAY BETWEEN m.WSTART AND m.MDATE),
        base AS (SELECT DISTINCT h.PERIOD, br.ACCOUNT_ID, h.EMAIL
                 FROM {schema}.{T}_HT h JOIN bref br ON br.PERIOD = h.PERIOD AND br.REFNUM = h.REFNUM
                 JOIN {schema}.{T}_PROF p ON p.EMAIL = h.EMAIL
                 JOIN prev ON prev.PERIOD = h.PERIOD AND prev.EMAIL = h.EMAIL),
        ret AS (SELECT base.PERIOD, base.ACCOUNT_ID, base.EMAIL, IFF(curr.EMAIL IS NOT NULL, 1, 0) R
                FROM base LEFT JOIN curr ON curr.PERIOD = base.PERIOD AND curr.EMAIL = base.EMAIL),
        r AS (SELECT PERIOD, ACCOUNT_ID, COUNT(*) N, SUM(R) RET FROM ret GROUP BY 1,2)
        SELECT b.PERIOD, b.ACCOUNT_ID, b.TIER, IFF(b.PHENOM_HIRE, 'Phenom Hire', 'Phenom x ATS'), COALESCE(r.N, 0), COALESCE(r.RET, 0)
        FROM b LEFT JOIN r ON r.PERIOD = b.PERIOD AND r.ACCOUNT_ID = b.ACCOUNT_ID""", 'account rows')
    return cur.fetchall()


def build_json(con, cy_rows, py_rows):
    path = os.path.join(HERE, 'data.json')
    have = have_periods(con)
    weeks = [p for p in cy_rows if p[0].startswith('W')]
    months = [p for p in cy_rows if p[0].startswith('M')]

    def agg(key, where='', params=()):
        if key not in have:
            return None
        return con.execute(f"SELECT SUM(base_active), SUM(returned) FROM rx06_account_period WHERE period = ? {where}",
                           (key, *params)).fetchone()

    def row(label, fn, fmt=None, hl=False, where='', params=()):
        r = {'label': label, 'weeks': [fn(agg(p[0], where, params)) for p in weeks],
             'months': [fn(agg(p[0], where, params)) for p in months]}
        if fmt: r['fmt'] = fmt
        if hl: r['highlight'] = True
        if label in ROW_INFO: r['info'] = ROW_INFO[label]
        return r

    rate = lambda a: None if a is None else rx04.pct(a[1], a[0])
    val = lambda i: (lambda a: None if a is None else a[i])
    series = lambda rows: [rate(agg(p[0])) for p in rows]
    d = {
        'gap': False, 'isNew': True, 'chartType': 'weeks-months', 'chartUnit': '%',
        'metricLabel': 'Recruiter return rate — active again the next period (%)',
        'periodLabel': f"Complete periods through {weeks[-1][1]} / {months[-1][1]} · as of {date.today()}",
        'weekLabels': [p[1] for p in weeks], 'monthLabels': [p[1] for p in months],
        'cyLabel': 'This year', 'pyLabel': 'Last year',
        'cy': {'weeks': series(weeks), 'months': series(months)},
        'py': {'weeks': series([p for p in py_rows if p[0].startswith('W')]),
               'months': series([p for p in py_rows if p[0].startswith('M')])},
        'zoomY': True,
        'wmTables': [
            {'title': 'Recruiter return',
             'note': 'Week = last week → this week · month = last month → this month · registered recruiters at accounts with CRM bought',
             'rows': [row('Active recruiters (base)', val(0)), row('Returned this period', val(1)),
                      row('Did not return', lambda a: None if a is None else a[0] - a[1]),
                      row('Return rate (%)', rate, '%', True)]},
            {'title': 'By customer type — return rate (%)', 'note': 'Phenom Hire = RX-2000 subscription in the month',
             'rows': [row(t, rate, '%', where='AND customer_type = ?', params=(t,)) for t in ('Phenom x ATS', 'Phenom Hire')]},
            {'title': 'By tier — return rate (%)', 'note': 'Tier at the end of the period before',
             'rows': [row(t, rate, '%', where='AND tier = ?', params=(t,)) for t in rx04.TIERS]},
        ],
    }
    with open(path, 'w') as f:
        json.dump(d, f, indent=1, ensure_ascii=False)
        f.write('\n')
    return d


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--year', choices=['cy', 'py', 'both'], default='cy')
    ap.add_argument('--through', type=lambda s: datetime.strptime(s, '%Y-%m-%d').date(), default=date.today() - timedelta(days=1))
    ap.add_argument('--force', action='store_true')
    ap.add_argument('--json-only', action='store_true')
    a = ap.parse_args()

    weeks, months = rx04.periods_cy(a.through)
    cy_rows = period_rows(weeks, months)
    py_rows = period_rows(*rx04.periods_py(weeks, months))
    con = open_db()
    if not a.json_only:
        wanted = (cy_rows if a.year in ('cy', 'both') else []) + (py_rows if a.year in ('py', 'both') else [])
        todo = [p for p in wanted if a.force or p[0] not in have_periods(con)]
        if not todo:
            print('All periods already in the local file (use --force to re-pull).')
        else:
            print(f'Pulling {len(todo)} periods: {", ".join(p[0] for p in todo)}', flush=True)
            t0 = time.time()
            sf, cur, schema = rx04.connect()
            try:
                rows = pull(cur, schema, todo)
            finally:
                sf.close()
            now = datetime.now().isoformat(timespec='seconds')
            keys = [p[0] for p in todo]
            con.execute(f"DELETE FROM rx06_account_period WHERE period IN ({','.join('?' * len(keys))})", keys)
            con.executemany('INSERT INTO rx06_account_period VALUES (?,?,?,?,?,?,?)', [tuple(r) + (now,) for r in rows])
            con.commit()
            print(f'Saved {len(rows)} account rows in {time.time() - t0:.0f}s → {rx04.DB}')
    d = build_json(con, cy_rows, py_rows)
    print('Return rate (%)  weeks', d['cy']['weeks'], ' months', d['cy']['months'])
    print('data.json updated.')


if __name__ == '__main__':
    sys.exit(main())
