"""Shared helpers for the RX MBR pipeline scripts: Snowflake session per thread, load log, date ranges.

Login: browser SSO with the account, user and role saved by the copilot MCP setup (~/.copilot/tokens.json),
via slides/04-active-accounts/refresh.py connect(). Role ANALYTICS_USERS, warehouse CID_FLASH.
"""
import os, sys, threading, time
from concurrent.futures import ThreadPoolExecutor
from datetime import date, timedelta

RX = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
sys.path.insert(0, os.path.join(RX, 'slides', '04-active-accounts'))
import refresh as r04  # noqa: E402

S = 'CID.KPI_SCHEMA'
WAREHOUSE = os.environ.get('RX_WAREHOUSE', 'CID_FLASH')
# CID_FLASH is an adaptive warehouse: each query runs at X-Small speed, several run side by side.
WORKERS = int(os.environ.get('RX_WORKERS', '3'))
_local = threading.local()
T0 = time.time()


def sql_file(name):
    return open(os.path.join(RX, name), encoding='utf-8').read()


def connect():
    con, cur, _ = r04.connect()
    cur.execute('USE ROLE ANALYTICS_USERS')
    cur.execute(f'USE WAREHOUSE {WAREHOUSE}')
    cur.execute('ALTER SESSION SET STATEMENT_TIMEOUT_IN_SECONDS = 3600')
    _local.con, _local.cur = con, cur


def ex(sql):
    """Run one statement on this thread's session; reconnect once or twice if the session dropped."""
    if not getattr(_local, 'cur', None):
        connect()
    for attempt in range(3):
        try:
            return _local.cur.execute(sql)
        except Exception as e:  # noqa: BLE001
            if attempt == 2 or 'terminated' not in str(e).lower() and 'session' not in str(e).lower():
                raise
            print(f'  reconnecting after: {str(e)[:120]}', flush=True)
            time.sleep(5); connect()


def loaded(table):
    return {r[0] for r in ex(f"SELECT PERIOD FROM {S}.RX_MBR_LOAD_LOG WHERE TABLE_NAME = '{table}'").fetchall()}


def log(table, period, rows, t):
    ex(f"DELETE FROM {S}.RX_MBR_LOAD_LOG WHERE TABLE_NAME = '{table}' AND PERIOD = '{period}'")
    ex(f"INSERT INTO {S}.RX_MBR_LOAD_LOG (TABLE_NAME, PERIOD, ROWS_LOADED, SECONDS) "
       f"VALUES ('{table}', '{period}', {rows}, {time.time() - t:.0f})")


def say(msg):
    print(f'[{(time.time() - T0) / 60:.1f} min] {msg}', flush=True)


def month_end(d):
    return (d.replace(day=28) + timedelta(days=4)).replace(day=1) - timedelta(days=1)


def months(first, last):
    """(key 'YYYY-MM', first day, day after the range) per calendar month between two dates, newest first."""
    out, d = [], first.replace(day=1)
    while d <= last:
        nxt = month_end(d) + timedelta(days=1)
        out.append((d.strftime('%Y-%m'), max(d, first).isoformat(), min(nxt, last + timedelta(days=1)).isoformat()))
        d = nxt
    return out[::-1]


def days(first, last):
    return [(last - timedelta(days=i)).isoformat() for i in range((last - first).days + 1)]


def parse_range(argv, default_first):
    """--from YYYY-MM-DD --to YYYY-MM-DD (default: default_first .. yesterday); --force reloads logged periods."""
    get = lambda k, d: date.fromisoformat(argv[argv.index(k) + 1]) if k in argv else d
    return get('--from', default_first), get('--to', date.today() - timedelta(days=1)), '--force' in argv


def run_parallel(jobs):
    errors = []
    def one(j):
        try:
            j()
        except Exception as e:  # noqa: BLE001 — keep going; a rerun picks up what failed
            errors.append(str(e)[:200]); say(f'FAILED: {str(e)[:200]}')
    with ThreadPoolExecutor(WORKERS) as pool:
        list(pool.map(one, jobs))
    say(f'done, {len(errors)} failed')
    return errors
