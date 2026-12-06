#!/usr/bin/env python3
"""Load North Star (slides 02, 03) and status changes (slide 15) into Snowflake. Nothing is downloaded.

    python3 load_north_star.py                                  # 1 Dec 2025 .. yesterday, skips what is loaded
    python3 load_north_star.py --from 2026-12-01 --to 2026-12-07 [--force]

Actions: ../north_star_actions.sql, one query per calendar month (each row carries its day; a month costs about as
much as one day because RB_RECRUITER_ACTIVITY is unclustered), into RX_MBR_NS_ACTIONS ('action' rows) and
RX_MBR_NS_STATUS ('status' rows). Open jobs: ../north_star_open_jobs.sql for every Sunday and month end in the range,
into RX_MBR_NS_OPEN_JOBS. A month or period end is replaced as a whole and logged in RX_MBR_LOAD_LOG
(RX_MBR_NS_MONTH, RX_MBR_NS_OPEN_JOBS); a partial month is reloaded on every run until it is complete.
Full year: about 40 minutes with 3 at a time.
"""
import sys, time
from datetime import date, timedelta
import sf

ACTIONS, OPEN = sf.sql_file('north_star_actions.sql'), sf.sql_file('north_star_open_jobs.sql')
first, last, force = sf.parse_range(sys.argv, date(2025, 12, 1))
S = sf.S


def load_month(key, d0, d1):
    t = time.time()
    tmp = f"{S}.RX_MBR_TMP_NS_{key.replace('-', '_')}"
    sf.ex(f"CREATE OR REPLACE TEMPORARY TABLE {tmp} AS {ACTIONS.replace('{DAY}', d0).replace('{NEXT_DAY}', d1)}")
    q = time.time() - t
    sf.ex('BEGIN')
    sf.ex(f"DELETE FROM {S}.RX_MBR_NS_ACTIONS WHERE DAY >= '{d0}' AND DAY < '{d1}'")
    sf.ex(f"DELETE FROM {S}.RX_MBR_NS_STATUS WHERE DAY >= '{d0}' AND DAY < '{d1}'")
    a = sf.ex(f"""INSERT INTO {S}.RX_MBR_NS_ACTIONS (DAY, REFNUM, JOB_ID, USER_EMAIL, CANDIDATES_MOVED, C_STATUS, C_REJECT,
        C_APPLY, C_INTERVIEW, C_SCREENING_INVITE, C_SCREENING_EVAL, RAW_ROWS)
        SELECT day::DATE, refnum, job_id, email, candidates_moved, c_status, c_reject, c_apply, c_interview,
               c_screening_invite, c_screening_eval, raw_rows FROM {tmp} WHERE row_type = 'action'""").fetchone()[0]
    s = sf.ex(f"""INSERT INTO {S}.RX_MBR_NS_STATUS (DAY, REFNUM, S_SYNCED, S_AUTOMATION, S_MANUAL, S_BULK, S_REJECT, S_HM)
        SELECT day::DATE, refnum, s_synced, s_automation, s_manual, s_bulk, s_reject, s_hm
        FROM {tmp} WHERE row_type = 'status'""").fetchone()[0]
    complete = date.fromisoformat(d1) > sf.month_end(date.fromisoformat(d0))
    if complete:
        sf.log('RX_MBR_NS_MONTH', key, a + s, t)
    sf.ex('COMMIT')
    sf.ex(f'DROP TABLE IF EXISTS {tmp}')
    sf.say(f'{key} ({d0} – {d1}): {a} action rows, {s} status rows (query {q:.0f}s, total {time.time() - t:.0f}s)')


def load_period(p):
    t, nxt = time.time(), (date.fromisoformat(p) + timedelta(days=1)).isoformat()
    sf.ex('BEGIN')
    sf.ex(f"DELETE FROM {S}.RX_MBR_NS_OPEN_JOBS WHERE PERIOD_END = '{p}'")
    n = sf.ex(f"""INSERT INTO {S}.RX_MBR_NS_OPEN_JOBS (PERIOD_END, REFNUM, JOB_ID, APPLICATIONS_4W, REGISTERED_EMAIL)
        SELECT period_end::DATE, refnum, job_id, applications_4w, registered_email
        FROM ({OPEN.replace('{PERIOD_END}', p).replace('{NEXT_DAY}', nxt)})""").fetchone()[0]
    sf.log('RX_MBR_NS_OPEN_JOBS', p, n, t)
    sf.ex('COMMIT')
    sf.say(f'open jobs {p}: {n} rows ({time.time() - t:.0f}s)')


if __name__ == '__main__':
    have_m, have_p = sf.loaded('RX_MBR_NS_MONTH'), sf.loaded('RX_MBR_NS_OPEN_JOBS')
    jobs = [lambda m=m: load_month(*m) for m in sf.months(first, last) if force or m[0] not in have_m]
    ends = [d for d in sf.days(first, last) if date.fromisoformat(d).weekday() == 6
            or sf.month_end(date.fromisoformat(d)).isoformat() == d]
    jobs += [lambda p=p: load_period(p) for p in ends if force or p not in have_p]
    sf.say(f'{len(jobs)} jobs, {sf.WORKERS} at a time on {sf.WAREHOUSE}')
    sf.run_parallel(jobs)
