#!/usr/bin/env python3
"""Rebuild slide 05 (Active Users) data.json from the local slide 04 file. No Snowflake.

    python3 build_data.py

Slide 04's refresh.py pulls one row per account per period (registered and active recruiters, tier,
customer type) into the local SQLite file; this slide reads the same rows. Refresh slide 04 first
(`python3 ../04-active-accounts/refresh.py`, `--year py` for last year). Account names for the top /
bottom 5 come from `python3 ../07-license-coverage/build_data.py --fetch-names`.
Definitions: ../../definitions.md (§1 periods, §4 recruiter funnel, §5 slide 05).
data.json keeps Customer A–E placeholders; the real top/bottom 5 go to <LOCAL>/05-active-users.json
(personal vault, merged into the built deck only; see build.py "Local overlay").
"""
import importlib.util, json, os, sqlite3
from datetime import date

HERE = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location('rx04', os.path.join(HERE, '..', '04-active-accounts', 'refresh.py'))
rx04 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(rx04)
LOCAL = os.environ.get('RX_MBR_OVERLAYS', os.path.join(HERE, '..', '..', 'overlays'))   # committed customer overlay
PODS = {'All': ('', ()), 'Phenom x ATS': ('AND customer_type = ?', ('Phenom x ATS',)),
        'Phenom Hire': ('AND customer_type = ?', ('Phenom Hire',))}

ALL, HT, OTHER = 'All active CRM users', '↳ Active recruiters on a hiring team', '↳ Other active CRM users'
ROW_INFO = {
    ALL: 'People with any role in the CRM section of Service Hub who did at least one real action in Phenom in the period, such as moving a candidate or sending a message: that week (Mon–Sun) for a week, the calendar month for a month. Logins, page views and ATS sync changes do not count. Accounts with CRM bought only; each person counts once per account. This is the number on the chart and is close to what Customer Success reports.',
    HT: 'Of the active CRM users, those with the Recruiter or Sourcer role on the hiring team of at least one open job (5+ applications in the last 4 weeks).',
    OTHER: 'Active CRM users who are on no open job\'s hiring team, for example people sourcing, working pipelines or events, or leading a team.',
    'Registered recruiters': 'People with the Recruiter or Sourcer role on the hiring team of at least one open job who have any role in the CRM section of Service Hub (matched on email).',
    'Active recruiters': 'Registered recruiters with at least one real action in Phenom in the period (same as the hiring-team row above).',
    'Active ÷ registered (%)': 'Active recruiters ÷ registered recruiters who used CRM in the last 12 months (same base as account adoption on Active Accounts).',
}
ROW_INFO[rx04.USED] = rx04.ROW_INFO[rx04.USED].replace(rx04.HT_HISTORY_INFO, '')
for _k in (HT, OTHER, 'Registered recruiters', 'Active recruiters', rx04.USED):
    ROW_INFO[_k] += rx04.HT_HISTORY_INFO
ROW_INFO[OTHER] = ROW_INFO[OTHER].replace('Older months are understated', 'The split for older months leans to this row')


def pct(a, b):
    return round(100 * a / b, 1) if a is not None and b else None


def main():
    con = sqlite3.connect(rx04.DB)
    have = {r[0] for r in con.execute('SELECT DISTINCT period FROM rx04_account_period')}
    wk = sorted(p for p in have if p.startswith('W'))[-6:]
    mo = sorted(p for p in have if p.startswith('M'))[-12:]
    to_date = lambda k: (date.fromisocalendar(int(k[1:5]), int(k[6:]), 7) if k[0] == 'W'
                         else rx04.month_end(date(int(k[1:5]), int(k[6:]), 1)))
    weeks, months = [to_date(k) for k in wk], [to_date(k) for k in mo]
    cy = rx04.period_rows(weeks, months)
    py = rx04.period_rows(*rx04.periods_py(weeks, months))
    names_ok = con.execute("SELECT COUNT(*) FROM sqlite_master WHERE name = 'account_names'").fetchone()[0] > 0
    week_labels = [p[1] for p in cy if p[0].startswith('W')]
    month_labels = [p[1] for p in cy if p[0].startswith('M')]

    def agg(key, where='', params=()):
        if key not in have:
            return None
        return con.execute(f"SELECT SUM(registered), SUM(active), SUM(all_active), SUM(COALESCE(registered_then, registered)) FROM rx04_account_period WHERE period = ? {where}",
                           (key, *params)).fetchone()

    def pod(where, params, real):
        def on(f, w2='', p2=()):
            return lambda k: (lambda a: None if a is None or a[0] is None else f(a))(agg(k, where + ' ' + w2, params + p2))

        def row(label, fn, fmt=None, hl=False):
            r = {'label': label, 'weeks': [fn(p[0]) for p in cy if p[0].startswith('W')],
                 'months': [fn(p[0]) for p in cy if p[0].startswith('M')]}
            if fmt: r['fmt'] = fmt
            if hl: r['highlight'] = True
            if label in ROW_INFO: r['info'] = ROW_INFO[label]
            return r

        k_all = on(lambda a: None if a[2] is None else round(a[2] / 1000, 1))
        out = {
            'cy': {'weeks': [k_all(p[0]) for p in cy if p[0].startswith('W')],
                   'months': [k_all(p[0]) for p in cy if p[0].startswith('M')]},
            'py': {'weeks': [k_all(p[0]) for p in py if p[0].startswith('W')],
                   'months': [k_all(p[0]) for p in py if p[0].startswith('M')]},
            'wmTables': [
                {'title': 'Active CRM users',
                 'note': 'Week = that week (Mon–Sun) · month = calendar month · people are unique in the period, so a month is not the sum of its weeks · '
                         + rx04.HT_HISTORY_NOTE + '; the total does not depend on hiring teams',
                 'rows': [row(ALL, on(lambda a: a[2]), hl=True),
                          row(HT, on(lambda a: a[1])),
                          row(OTHER, on(lambda a: None if a[2] is None else a[2] - a[1]))]},
                {'title': 'Hiring-team recruiters', 'note': 'Registered = Recruiter or Sourcer on an open job\'s hiring team with any CRM role in Service Hub',
                 'rows': [row('Registered recruiters', on(lambda a: a[0])),
                          row(rx04.USED, on(lambda a: a[3])),
                          row('Active recruiters', on(lambda a: a[1])),
                          row('Active ÷ registered (%)', on(lambda a: pct(a[1], a[3])), '%', hl=True)]},
                {'title': 'By tier — active ÷ registered recruiters (%)', 'note': 'Tier at the end of the period',
                 'rows': [row(t, on(lambda a: pct(a[1], a[3]), 'AND tier = ?', (t,)), '%') for t in rx04.TIERS]},
            ],
        }
        # top / bottom 5: largest change in active CRM users, last complete month vs the month before
        m1, m0 = mo[-1], mo[-2]
        l1, l0 = month_labels[-1], month_labels[-2]
        rows = con.execute(f"""SELECT 'acct:' || a.account_id, COALESCE(a.tier, '-'), b.all_active, a.all_active   -- name resolved by build.py
            FROM rx04_account_period a JOIN rx04_account_period b ON b.account_id = a.account_id AND b.period = ?
            LEFT JOIN account_names n ON n.account_id = a.account_id
            WHERE a.period = ? {where.replace('customer_type', 'a.customer_type')}""", (m0, m1, *params)).fetchall() if names_ok else []
        rows = [(nm, t, o, n, n - o, pct(n - o, o)) for nm, t, o, n in rows]
        cols = [{'label': 'Customer'}, {'label': 'Tier'}, {'label': f'Active CRM users · {l0}'},
                {'label': f'Active CRM users · {l1}'}, {'label': 'Change', 'fmt': '+'}, {'label': 'Change (%)', 'fmt': '%'}]
        top = sorted(rows, key=lambda r: -r[4])[:5]
        bottom = sorted(rows, key=lambda r: r[4])[:5]
        ph = [[f'Customer {chr(65 + i)}', '-', None, None, None, None] for i in range(5)]
        out['rankTables'] = [
            {'title': f'Top 5 customers — growth in active CRM users, {l0} → {l1}', 'columns': cols,
             'rows': [list(r) for r in top] if real else ph},
            {'title': f'Bottom 5 customers — decline in active CRM users, {l0} → {l1}', 'columns': cols,
             'rows': [list(r) for r in bottom] if real else ph},
        ]
        return out

    path = os.path.join(HERE, 'data.json')
    d = json.load(open(path))
    d.update({'gap': False, 'chartType': 'weeks-months', 'chartUnit': 'K', 'metricLabel': 'Active CRM users (K)',
              'periodLabel': f'Complete periods through {week_labels[-1]} / {month_labels[-1]} · as of {date.today()}',
              'weekLabels': week_labels, 'monthLabels': month_labels, 'cyLabel': 'This year', 'pyLabel': 'Last year'})
    d['pods'] = {name: pod(w, p, False) for name, (w, p) in PODS.items()}
    d.update({k: d['pods']['All'][k] for k in ('cy', 'py', 'wmTables', 'rankTables')})
    with open(path, 'w') as f:
        json.dump(d, f, indent=1, ensure_ascii=False)
        f.write('\n')
    if names_ok:
        real = {name: pod(w, p, True) for name, (w, p) in PODS.items()}
        os.makedirs(LOCAL, exist_ok=True)
        with open(os.path.join(LOCAL, os.path.basename(HERE) + '.json'), 'w') as f:
            json.dump({'pods': real, 'rankTables': real['All']['rankTables']}, f, indent=1, ensure_ascii=False)
        print(f'Top/bottom 5 with names → {LOCAL} (customer overlay, committed)')
    print('Active CRM users (K)  weeks', d['cy']['weeks'], ' months', d['cy']['months'])


if __name__ == '__main__':
    main()
