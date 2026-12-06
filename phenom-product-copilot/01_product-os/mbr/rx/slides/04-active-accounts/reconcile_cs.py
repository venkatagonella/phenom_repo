#!/usr/bin/env python3
"""Compare Customer Success's CRM active users with this deck's numbers, per account, for one month.

    python3 reconcile_cs.py                 # last complete month
    python3 reconcile_cs.py --month 2026-11

Customer Success: OMNI_PROD.PRODUCT.CRM_ACTIVE_USER_RATE_DAILY.CRM_ACTIVE_USERS on the last day of the
month (their rolling-30-day count). This deck, same month, same account refnums (own + subsidiaries
without seats, see definitions.md §2):
  any_event      people with any CRM event (incl. logins, page loads, views)
  business       people with ≥1 business action (definitions.md §4 step 3, without the funnel)
  business_crm   ... who also have a CRM role in Service Hub (registered, but on any job or none)
  deck_active    active recruiters as shown on slides 04/05 (on an open job's hiring team as well)
Writes account-level results to the personal vault only (customer data, never git):
  <repo>/02_personal-os/outputs/mbr-rx/reconcile-cs-<month>.md and .csv
"""
import argparse, csv, os, sqlite3
from datetime import date, timedelta

import importlib.util
HERE = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location('rx04', os.path.join(HERE, 'refresh.py'))
rx04 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(rx04)
OUT = os.path.join(rx04.REPO, '02_personal-os', 'outputs', 'mbr-rx')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--month', help='YYYY-MM (default: last complete month)')
    a = ap.parse_args()
    first = (date(int(a.month[:4]), int(a.month[5:]), 1) if a.month
             else (date.today().replace(day=1) - timedelta(days=1)).replace(day=1))
    last = rx04.month_end(first)
    key = rx04.month_key(last)
    sf, cur, schema = rx04.connect()
    try:
        rx04.run(cur, rx04.PROF_SQL.format(t=f'{schema}.REC_PROF'), 'registered users')
        rx04.run(cur, rx04.REFMAP_SQL.format(t=f'{schema}.REC_REFMAP'), 'sub-account map')
        cur = rx04.run(cur, f"""
            WITH ev AS (SELECT DISTINCT REFNUM, LOWER(EMAIL) EMAIL,
                               IFF(CATEGORY IS NOT NULL AND CATEGORY NOT IN ({rx04.sql_list(rx04.EXCLUDED_CATEGORIES)})
                                   AND NOT (CATEGORY = 'Discovery' AND TYPE = 'Action Get Job Recommendation List'), 1, 0) BIZ
                        FROM CID.RAW_SCHEMA.BEACON_CLICK_STREAM_DATA
                        WHERE PHENOM_REFNUM = 'CRM_EVENTS' AND PT_SESSION IS NOT NULL AND EMAIL NOT ILIKE '%phenom%' AND EMAIL <> ''
                          AND TIME_STAMP >= '{first}' AND TIME_STAMP < '{last + timedelta(days=1)}'),
            seats AS (SELECT ACCOUNT_ID FROM OMNI_PROD.REVENUE.PRODUCT_RENEWAL_ACV_MONTHLY
                      WHERE RENEWAL_ACV > 0 AND REPORTING_MONTH = '{first}' GROUP BY 1
                      HAVING SUM(IFF(SKU IN ('RX-4001','RX-CRM-4035'), QUANTITY, 0)) > 0),
            b AS (SELECT '{key}' PERIOD, a.ACCOUNT_ID FROM seats s JOIN OMNI_PROD.CORE.ACCOUNTS a
                  ON a.ACCOUNT_ID = s.ACCOUNT_ID AND a.ACCOUNT_STATUS = 'Customer' AND a.REFNUM IS NOT NULL),
            {rx04.BREF_CTE.format(refmap=f'{schema}.REC_REFMAP')},
            u AS (SELECT br.ACCOUNT_ID, ev.EMAIL, MAX(ev.BIZ) BIZ FROM ev JOIN bref br ON br.REFNUM = ev.REFNUM GROUP BY 1,2),
            cs AS (SELECT ACCOUNT_ID, CRM_ACTIVE_USERS FROM OMNI_PROD.PRODUCT.CRM_ACTIVE_USER_RATE_DAILY WHERE CALENDAR_DATE = '{last}')
            SELECT b.ACCOUNT_ID, COALESCE(cs.CRM_ACTIVE_USERS, 0), COUNT(DISTINCT u.EMAIL),
                   COUNT(DISTINCT IFF(u.BIZ = 1, u.EMAIL, NULL)),
                   COUNT(DISTINCT IFF(u.BIZ = 1 AND p.EMAIL IS NOT NULL, u.EMAIL, NULL))
            FROM b LEFT JOIN u ON u.ACCOUNT_ID = b.ACCOUNT_ID LEFT JOIN {schema}.REC_PROF p ON p.EMAIL = u.EMAIL
            LEFT JOIN cs ON cs.ACCOUNT_ID = b.ACCOUNT_ID GROUP BY 1, 2""", 'per-account counts')
        rows = cur.fetchall()
    finally:
        sf.close()

    con = sqlite3.connect(rx04.DB)
    deck = {r[0]: r[1:] for r in con.execute(
        'SELECT account_id, tier, ht_recruiters, registered, active FROM rx04_account_period WHERE period = ?', (key,))}
    names = dict(con.execute('SELECT account_id, name FROM account_names')) if con.execute(
        "SELECT COUNT(*) FROM sqlite_master WHERE name = 'account_names'").fetchone()[0] else {}
    out = []
    for acc, cs, anyev, biz, bizcrm in rows:
        tier, ht, reg, act = deck.get(acc, (None, 0, 0, 0))
        out.append({'account': names.get(acc, acc), 'tier': tier or '-', 'cs_active': cs, 'any_event': anyev,
                    'business': biz, 'business_crm': bizcrm, 'hiring_team': ht, 'registered': reg, 'deck_active': act,
                    'gap_cs_vs_deck': cs - act})
    out.sort(key=lambda r: -r['gap_cs_vs_deck'])
    os.makedirs(OUT, exist_ok=True)
    base = os.path.join(OUT, f'reconcile-cs-{first:%Y-%m}')
    with open(base + '.csv', 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(out[0]))
        w.writeheader(); w.writerows(out)
    tot = {k: sum(r[k] for r in out) for k in ('cs_active', 'any_event', 'business', 'business_crm', 'deck_active')}
    cols = ['account', 'tier', 'cs_active', 'any_event', 'business', 'business_crm', 'hiring_team', 'registered', 'deck_active']
    with open(base + '.md', 'w') as f:
        f.write(f'# Customer Success vs deck — active users, {first:%B %Y}\n\n')
        f.write('Customer Success = CRM_ACTIVE_USERS on the last day of the month (rolling 30 days). '
                'any_event = anyone with any CRM event; business = ≥1 business action; business_crm = and a CRM role; '
                'deck_active = also on an open job\'s hiring team (slides 04/05).\n\n')
        f.write('Totals: ' + ', '.join(f'{k} {v:,}' for k, v in tot.items()) + f' ({len(out)} accounts)\n\n')
        f.write('## 40 accounts with the largest gap (Customer Success − deck)\n\n')
        f.write('| ' + ' | '.join(cols) + ' |\n|' + '---|' * len(cols) + '\n')
        for r in out[:40]:
            f.write('| ' + ' | '.join(f'{r[c]:,}' if isinstance(r[c], int) else str(r[c]) for c in cols) + ' |\n')
    print('Totals:', tot)
    print(f'→ {base}.md / .csv (local only)')


if __name__ == '__main__':
    main()
