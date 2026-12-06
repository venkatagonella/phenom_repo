#!/usr/bin/env python3
"""Rebuild slide 07 (License Coverage) data.json from the local slide 04 file. No Snowflake.

    python3 build_data.py                 # rebuild data.json (+ the local top/bottom 5 file)
    python3 build_data.py --fetch-names   # first refresh account names from Snowflake (one small query)

Slide 04's refresh.py pulls one row per account per period (hiring-team recruiters, registered
recruiters, seats, tier, customer type) into the local SQLite file. License coverage uses the same
rows, so refresh slide 04 first (`python3 ../04-active-accounts/refresh.py`, `--year py` for last
year), then run this. Definitions: ../../definitions.md (§4 recruiter funnel, §5 slide 07).
Only totals go into data.json; the account-level file stays local. The top/bottom 5 customers have real
names only in <LOCAL>/07-license-coverage.json (personal vault, see build.py "Local overlay");
data.json keeps placeholders (Customer A, …) so names never reach git.
"""
import argparse, importlib.util, json, os, sqlite3
from datetime import date, timedelta

HERE = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location('rx04', os.path.join(HERE, '..', '04-active-accounts', 'refresh.py'))
rx04 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(rx04)

MIN_HT = 100  # top/bottom 5 only among accounts with at least this many hiring-team recruiters
LOCAL = os.environ.get('RX_MBR_OVERLAYS', os.path.join(HERE, '..', '..', 'overlays'))   # committed customer overlay

ROW_INFO = {
    'Hiring-team recruiters': 'People with the Recruiter or Sourcer role on the hiring team of at least one open job (5+ applications in the last 4 weeks), whether synced from the ATS or set in Phenom. Accounts with CRM bought only; hiring managers and Phenom staff are left out; each person counts once per account.',
    'Registered recruiters': 'Hiring-team recruiters who are enabled Service Hub users with any role in the CRM section (matched on email). These are the people who can work their jobs in Phenom.',
    'Not registered (gap)': 'Hiring-team recruiters without any CRM role in Service Hub. Their jobs are worked outside Phenom.',
    'License coverage (%)': 'Registered recruiters ÷ hiring-team recruiters. This is the number on the chart.',
    'Accounts with open jobs': 'Accounts with CRM bought that have at least one hiring-team recruiter on an open job in the period.',
    '75%+ covered': 'Accounts where at least 3 in 4 hiring-team recruiters are registered.',
    '50–75% covered': 'Accounts where half to three quarters of hiring-team recruiters are registered.',
    '25–50% covered': 'Accounts where a quarter to half of hiring-team recruiters are registered.',
    'Under 25% covered': 'Accounts where fewer than 1 in 4 hiring-team recruiters are registered. Usually CRM was bought for one team while the ATS sync brings in every recruiter.',
    'Accounts 75%+ covered (%)': 'Accounts 75%+ covered ÷ accounts with open jobs. Counts every account once, however large.',
}
for _k in ('Hiring-team recruiters', 'Registered recruiters', 'Not registered (gap)'):
    ROW_INFO[_k] += rx04.HT_HISTORY_INFO


def pct(a, b):
    return round(100 * a / b, 1) if a is not None and b else None


def fetch_names(con):
    """Account names for the local top/bottom 5 file (never written to data.json)."""
    sf, cur, _ = rx04.connect()
    try:
        cur.execute('SELECT ACCOUNT_ID, ACCOUNT_NAME FROM OMNI_PROD.CORE.ACCOUNTS WHERE ACCOUNT_ID IS NOT NULL')
        rows = cur.fetchall()
    finally:
        sf.close()
    con.execute('CREATE TABLE IF NOT EXISTS account_names (account_id TEXT PRIMARY KEY, name TEXT)')
    con.executemany('INSERT OR REPLACE INTO account_names VALUES (?,?)', rows)
    con.commit()
    print(f'Saved {len(rows)} account names.')


RANK_COLS = [{'label': 'Customer'}, {'label': 'Tier'}, {'label': 'Customer type'},
             {'label': 'Hiring-team recruiters'}, {'label': 'Registered'}, {'label': 'Coverage', 'fmt': 'pct'},
             {'label': 'Active recruiters'}, {'label': 'CRM seats bought'}]


def rank_tables(con, period, label, names):
    """Top and bottom 5 accounts by coverage in the latest month, among accounts with MIN_HT+ hiring-team recruiters."""
    rows = con.execute("""SELECT p.account_id, 'acct:' || p.account_id, COALESCE(p.tier, '-'), p.customer_type,   -- name resolved by build.py
            p.ht_recruiters, p.registered, ROUND(100.0 * p.registered / p.ht_recruiters, 1), p.active, CAST(p.seats AS INT)
        FROM rx04_account_period p LEFT JOIN account_names n ON n.account_id = p.account_id
        WHERE p.period = ? AND p.ht_recruiters >= ?""", (period, MIN_HT)).fetchall() if names else []
    top = sorted(rows, key=lambda r: (-r[6], -r[4]))[:5]
    bottom = sorted(rows, key=lambda r: (r[6], -r[4]))[:5]
    def table(title, rs, real):
        if real:
            body = [list(r[1:]) for r in rs]
        else:  # placeholders for git: no names, no account-level numbers
            body = [[f'Customer {chr(65 + i)}', '-', '-', None, None, None, None, None] for i in range(5)]
        return {'title': title, 'columns': RANK_COLS, 'rows': body}
    t = (f'Top 5 customers — highest license coverage · {label} (accounts with {MIN_HT}+ hiring-team recruiters)',
         f'Bottom 5 customers — lowest license coverage · {label} (accounts with {MIN_HT}+ hiring-team recruiters)')
    return ([table(t[0], top, False), table(t[1], bottom, False)],
            [table(t[0], top, True), table(t[1], bottom, True)] if rows else None)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--fetch-names', action='store_true')
    a = ap.parse_args()
    con = sqlite3.connect(rx04.DB)
    if a.fetch_names:
        fetch_names(con)
    names = con.execute("SELECT COUNT(*) FROM sqlite_master WHERE name = 'account_names'").fetchone()[0] > 0
    have = {r[0] for r in con.execute('SELECT DISTINCT period FROM rx04_account_period')}
    # this year = the latest 6 weeks and 12 months in the file; last year = the same periods a year earlier
    wk = sorted(p for p in have if p.startswith('W'))[-6:]
    mo = sorted(p for p in have if p.startswith('M'))[-12:]
    to_date = lambda k: (date.fromisocalendar(int(k[1:5]), int(k[6:]), 7) if k[0] == 'W'
                         else rx04.month_end(date(int(k[1:5]), int(k[6:]), 1)))
    weeks, months = [to_date(k) for k in wk], [to_date(k) for k in mo]
    cy = rx04.period_rows(weeks, months)
    py = rx04.period_rows(*rx04.periods_py(weeks, months))

    def agg(key, where='', params=()):
        if key not in have:
            return None
        return con.execute(f"""SELECT SUM(ht_recruiters), SUM(registered) FROM rx04_account_period
            WHERE period = ? AND ht_recruiters > 0 {where}""", (key, *params)).fetchone()

    def bands(key):
        if key not in have:
            return None
        rows = con.execute("""SELECT ht_recruiters, registered FROM rx04_account_period
            WHERE period = ? AND ht_recruiters > 0""", (key,)).fetchall()
        b = [0, 0, 0, 0]
        for ht, reg in rows:
            c = reg / ht
            b[0 if c >= .75 else 1 if c >= .5 else 2 if c >= .25 else 3] += 1
        return {'n': len(rows), 'b': b}

    def row(label, fn, fmt=None, hl=False):
        r = {'label': label,
             'weeks': [fn(p[0]) for p in cy if p[0].startswith('W')],
             'months': [fn(p[0]) for p in cy if p[0].startswith('M')]}
        if fmt: r['fmt'] = fmt
        if hl: r['highlight'] = True
        if label in ROW_INFO: r['info'] = ROW_INFO[label]
        return r

    def on(f, where='', params=()):
        return lambda k: (lambda a: None if a is None or a[0] is None else f(a))(agg(k, where, params))

    def band(f):
        return lambda k: (lambda x: None if x is None else f(x))(bands(k))

    cov = on(lambda a: pct(a[1], a[0]))
    path = os.path.join(HERE, 'data.json')
    d = json.load(open(path))
    d['gap'] = False
    d['metricLabel'] = 'License coverage — hiring-team recruiters with a CRM seat (%)'
    d['yMin'], d['yMax'] = 25, 50
    d['cyLabel'], d['pyLabel'] = 'This year', 'Last year'
    d['weekLabels'] = [p[1] for p in cy if p[0].startswith('W')]
    d['monthLabels'] = [p[1] for p in cy if p[0].startswith('M')]
    d['cy'] = {'weeks': [cov(p[0]) for p in cy if p[0].startswith('W')],
               'months': [cov(p[0]) for p in cy if p[0].startswith('M')]}
    d['py'] = {'weeks': [cov(p[0]) for p in py if p[0].startswith('W')],
               'months': [cov(p[0]) for p in py if p[0].startswith('M')]}
    d['periodLabel'] = f"Complete periods through {d['weekLabels'][-1]} / {d['monthLabels'][-1]} · as of {date.today()}"
    d['wmTables'] = [
        {'title': 'License coverage',
         'note': 'Accounts with CRM bought · open job = 5+ applications in 4 weeks · registered = any CRM role in Service Hub · ' + rx04.HT_HISTORY_NOTE,
         'rows': [row('Hiring-team recruiters', on(lambda a: a[0])),
                  row('Registered recruiters', on(lambda a: a[1])),
                  row('Not registered (gap)', on(lambda a: a[0] - a[1])),
                  row('License coverage (%)', cov, '%', True)]},
        {'title': 'Accounts by coverage',
         'note': 'Each account counted once',
         'rows': [row('Accounts with open jobs', band(lambda x: x['n'])),
                  row('75%+ covered', band(lambda x: x['b'][0])),
                  row('50–75% covered', band(lambda x: x['b'][1])),
                  row('25–50% covered', band(lambda x: x['b'][2])),
                  row('Under 25% covered', band(lambda x: x['b'][3])),
                  row('Accounts 75%+ covered (%)', band(lambda x: pct(x['b'][0], x['n'])), '%', True)]},
        {'title': 'By customer type — license coverage (%)', 'note': 'Phenom Hire = RX-2000 subscription in the month',
         'rows': [row(t, on(lambda a: pct(a[1], a[0]), 'AND customer_type = ?', (t,)), '%') for t in ('Phenom x ATS', 'Phenom Hire')]},
        {'title': 'By tier — license coverage (%)', 'note': 'Tier at the measurement date',
         'rows': [row(t, on(lambda a: pct(a[1], a[0]), 'AND tier = ?', (t,)), '%') for t in rx04.TIERS]},
    ]
    placeholder, real = rank_tables(con, mo[-1], d['monthLabels'][-1], names)
    d['rankTables'] = placeholder
    with open(path, 'w') as f:
        json.dump(d, f, indent=1, ensure_ascii=False)
        f.write('\n')
    if real:
        os.makedirs(LOCAL, exist_ok=True)
        with open(os.path.join(LOCAL, os.path.basename(HERE) + '.json'), 'w') as f:
            json.dump({'rankTables': real}, f, indent=1, ensure_ascii=False)
        print(f'Top/bottom 5 with names → {LOCAL} (customer overlay, committed)')
    else:
        print('No account names yet: run with --fetch-names for the top/bottom 5.')
    print('License coverage (%)  weeks', d['cy']['weeks'], ' months', d['cy']['months'])


if __name__ == '__main__':
    main()
