#!/usr/bin/env python3
"""Copy the shared Snowflake tables into local SQLite working files for the refresh scripts.

    python3 download.py [--north-star-only | --profile-only]

Writes to $RX_MBR_DATA, else 02_personal-os/outputs/mbr-rx/data/ (gitignored; recruiter emails stay off git):
  rx-north-star.sqlite  actions, status, open_jobs, accounts  -> ../north_star_refresh.py (slides 02, 03, 15)
  rx-profile.sqlite     page_views                             -> ../profile_refresh.py (slides 08, 09, 10)
Slide 11 reads Snowflake directly (slides/11-profile-corrections/refresh.py). About 3 + 4 minutes.
"""
import os, sqlite3, sys, time
import sf

DATA = os.environ.get('RX_MBR_DATA', os.path.join(sf.RX, '..', '..', '..', '02_personal-os', 'outputs', 'mbr-rx', 'data'))
S = sf.S
NORTH_STAR = {
    'actions': (f'SELECT DAY::STRING, REFNUM, JOB_ID, USER_EMAIL, CANDIDATES_MOVED, C_STATUS, C_REJECT, C_APPLY, C_INTERVIEW, '
                f'C_SCREENING_INVITE, C_SCREENING_EVAL, RAW_ROWS FROM {S}.RX_MBR_NS_ACTIONS',
                'day TEXT, refnum TEXT, job_id TEXT, email TEXT, candidates_moved INTEGER, c_status INTEGER, c_reject INTEGER, '
                'c_apply INTEGER, c_interview INTEGER, c_screening_invite INTEGER, c_screening_eval INTEGER, raw_rows INTEGER'),
    'status': (f'SELECT DAY::STRING, REFNUM, S_SYNCED, S_AUTOMATION, S_MANUAL, S_BULK, S_REJECT, S_HM FROM {S}.RX_MBR_NS_STATUS',
               'day TEXT, refnum TEXT, s_synced INTEGER, s_automation INTEGER, s_manual INTEGER, s_bulk INTEGER, '
               's_reject INTEGER, s_hm INTEGER'),
    'open_jobs': (f'SELECT PERIOD_END::STRING, REFNUM, JOB_ID, APPLICATIONS_4W, REGISTERED_EMAIL FROM {S}.RX_MBR_NS_OPEN_JOBS',
                  'period_end TEXT, refnum TEXT, job_id TEXT, applications_4w INTEGER, registered_email TEXT'),
    # customer type from the ATS on the account (definitions.md §2); tier at the last month end
    'accounts': ("""SELECT a.REFNUM, ANY_VALUE(a.ACCOUNT_ID), ANY_VALUE(a.ATS),
                      IFF(ANY_VALUE(a.ATS) = 'Phenom Hire', 'Phenom Hire', 'Phenom x ATS'), ANY_VALUE(a.INDUSTRY), ANY_VALUE(h.TIER),
                      MAX(IFF(r.SKU = 'RX-2000' AND r.RENEWAL_ACV > 0, 1, 0))
                 FROM OMNI_PROD.CORE.ACCOUNTS a
                 LEFT JOIN OMNI_PROD.CORE.ACCOUNT_HISTORY_DAILY h ON h.ACCOUNT_ID = a.ACCOUNT_ID AND h.IS_MONTH_SNAPSHOT
                      AND h.SNAPSHOT_DATE = LAST_DAY(DATEADD(month, -1, CURRENT_DATE()))
                 LEFT JOIN OMNI_PROD.REVENUE.PRODUCT_RENEWAL_ACV_MONTHLY r ON r.ACCOUNT_ID = a.ACCOUNT_ID
                      AND r.REPORTING_MONTH = DATE_TRUNC('month', DATEADD(month, -1, CURRENT_DATE()))
                 WHERE a.ACCOUNT_STATUS = 'Customer' AND a.REFNUM IS NOT NULL GROUP BY 1""",
                 'refnum TEXT PRIMARY KEY, account_id TEXT, ats TEXT, customer_type TEXT, industry TEXT, tier TEXT, rx2000 INTEGER'),
}
PROFILE = {
    # recruiter_id / candidate_id hold the email and candidate ID as text (profile_refresh.py only counts and joins them)
    'page_views': (f"""SELECT DAY::STRING, REFNUM, USER_EMAIL, CANDIDATE_ID, VIEW_TS::STRING, VIEW_KIND, PAGE_SECONDS, ACTED,
                       A_STATUS, A_APPLY, A_FORWARD, A_EMAIL, A_SMS, A_SCREENING, A_INTERVIEW, FIRST_ACTION, CLICKS_TO_ACTION,
                       SECONDS_TO_ACTION FROM {S}.RX_MBR_PROFILE_PAGE_VIEWS""",
                   'day TEXT, refnum TEXT, recruiter_id TEXT, candidate_id TEXT, view_ts TEXT, view_kind TEXT, page_seconds INTEGER, '
                   'acted INTEGER, a_status INTEGER, a_apply INTEGER, a_forward INTEGER, a_email INTEGER, a_sms INTEGER, '
                   'a_screening INTEGER, a_interview INTEGER, first_action TEXT, clicks_to_action INTEGER, seconds_to_action INTEGER'),
}


def fetch_into(db, name, sql, ncols):
    cur = sf.ex(sql)
    marks, n = ','.join('?' * ncols), 0
    while True:
        rows = cur.fetchmany(200_000)
        if not rows:
            return n
        db.executemany(f'INSERT INTO {name} VALUES ({marks})', rows)
        n += len(rows)


def copy(path, tables, indexes):
    """Big tables go month by month (a 23M-row result can time out mid-download); each month retried up to 3 times."""
    db = sqlite3.connect(path)
    db.execute('PRAGMA journal_mode = WAL')
    for name, (sql, cols) in tables.items():
        t = time.time()
        db.execute(f'DROP TABLE IF EXISTS {name}')
        db.execute(f'CREATE TABLE {name} ({cols})')
        ncols, n = len(cols.split(',')), 0
        day_col = 'PERIOD_END' if name == 'open_jobs' else 'DAY' if name != 'accounts' else None
        if day_col is None:
            n = fetch_into(db, name, sql, ncols)
        else:
            base = sql.split(' FROM ')[-1]
            lo, hi = sf.ex(f'SELECT MIN({day_col}), MAX({day_col}) FROM {base}').fetchone()
            for key, d0, d1 in sf.months(lo, hi)[::-1]:
                for attempt in range(3):
                    try:
                        db.execute('SAVEPOINT m')
                        n += fetch_into(db, name, f"{sql} WHERE {day_col} >= '{d0}' AND {day_col} < '{d1}'", ncols)
                        db.execute('RELEASE m')
                        break
                    except Exception as e:  # noqa: BLE001 — network hiccup while fetching result chunks
                        db.execute('ROLLBACK TO m'); db.execute('RELEASE m')
                        if attempt == 2:
                            raise
                        sf.say(f'  {name} {key}: retry after {str(e)[:80]}')
        db.commit()
        sf.say(f'{os.path.basename(path)} {name}: {n} rows ({time.time() - t:.0f}s)')
    for ix in indexes:
        db.execute(ix)
    db.commit()
    db.close()


if __name__ == '__main__':
    os.makedirs(DATA, exist_ok=True)
    if '--profile-only' not in sys.argv:
        copy(os.path.join(DATA, 'rx-north-star.sqlite'), NORTH_STAR,
             ['CREATE INDEX IF NOT EXISTS actions_day ON actions(day)', 'CREATE INDEX IF NOT EXISTS open_jobs_period ON open_jobs(period_end)'])
    if '--north-star-only' not in sys.argv:
        copy(os.path.join(DATA, 'rx-profile.sqlite'), PROFILE, ['CREATE INDEX IF NOT EXISTS page_views_day ON page_views(day)'])
