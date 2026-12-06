#!/usr/bin/env python3
"""Load the profile tables (slides 08-11) into Snowflake. Nothing is downloaded.

    python3 load_profile.py                                     # 1 Dec 2025 .. yesterday, skips what is loaded
    python3 load_profile.py --from 2026-12-01 --to 2026-12-07 [--force] [--views-only | --edits-only]

Page views: ../profile_page_views.sql, one query per day (its page logic is per day; about 30-60 s on CID_FLASH),
into RX_MBR_PROFILE_PAGE_VIEWS, logged per day ('YYYY-MM-DD'). The first year was loaded from a local pull
(2026-12-05), so months are logged as 'YYYY-MM'; both count as loaded.
Edits: ../profile_corrections.sql, one query per month, into RX_MBR_PROFILE_EDITS (logged 'YYYY-MM' when complete).
"""
import sys, time
from datetime import date, timedelta
import sf

VIEWS, EDITS = sf.sql_file('profile_page_views.sql'), sf.sql_file('profile_corrections.sql')
first, last, force = sf.parse_range(sys.argv, date(2025, 12, 1))
S = sf.S
COLS = ('DAY, REFNUM, USER_EMAIL, CANDIDATE_ID, VIEW_TS, VIEW_KIND, PAGE_SECONDS, ACTED, A_STATUS, A_APPLY, A_FORWARD, '
        'A_EMAIL, A_SMS, A_SCREENING, A_INTERVIEW, FIRST_ACTION, CLICKS_TO_ACTION, SECONDS_TO_ACTION')


def load_day(d):
    t = time.time()
    nxt = (date.fromisoformat(d) + timedelta(days=1)).isoformat()
    sf.ex('BEGIN')
    sf.ex(f"DELETE FROM {S}.RX_MBR_PROFILE_PAGE_VIEWS WHERE DAY = '{d}'")
    n = sf.ex(f"""INSERT INTO {S}.RX_MBR_PROFILE_PAGE_VIEWS ({COLS})
        SELECT day::DATE, refnum, email, candidate_id, CONVERT_TIMEZONE('UTC', view_ts)::TIMESTAMP_NTZ, view_kind,
               page_seconds, acted, a_status, a_apply, a_forward, a_email, a_sms, a_screening, a_interview,
               first_action, clicks_to_action, seconds_to_action
        FROM ({VIEWS.replace('{DAY}', d).replace('{NEXT_DAY}', nxt)}) WHERE day = '{d}'""").fetchone()[0]
    sf.log('RX_MBR_PROFILE_PAGE_VIEWS', d, n, t)
    sf.ex('COMMIT')
    sf.say(f'page views {d}: {n} rows ({time.time() - t:.0f}s)')


def load_edits(key, d0, d1):
    t = time.time()
    sf.ex('BEGIN')
    sf.ex(f"DELETE FROM {S}.RX_MBR_PROFILE_EDITS WHERE DAY >= '{d0}' AND DAY < '{d1}'")
    n = sf.ex(f"INSERT INTO {S}.RX_MBR_PROFILE_EDITS (DAY, REFNUM, CANDIDATE_ID, USER_EMAIL, SOURCE, EDITS) "
              f"SELECT * FROM ({EDITS.replace('{DAY}', d0).replace('{NEXT_DAY}', d1)})").fetchone()[0]
    if date.fromisoformat(d1) > sf.month_end(date.fromisoformat(d0)):
        sf.log('RX_MBR_PROFILE_EDITS', key, n, t)
    sf.ex('COMMIT')
    sf.say(f'edits {key} ({d0} – {d1}): {n} rows ({time.time() - t:.0f}s)')


if __name__ == '__main__':
    jobs = []
    if '--edits-only' not in sys.argv:
        have = sf.loaded('RX_MBR_PROFILE_PAGE_VIEWS')
        jobs += [lambda d=d: load_day(d) for d in sf.days(first, last) if force or (d not in have and d[:7] not in have)]
    if '--views-only' not in sys.argv:
        have = sf.loaded('RX_MBR_PROFILE_EDITS')
        jobs += [lambda m=m: load_edits(*m) for m in sf.months(first, last) if force or m[0] not in have]
    sf.say(f'{len(jobs)} jobs, {sf.WORKERS} at a time on {sf.WAREHOUSE}')
    sf.run_parallel(jobs)
