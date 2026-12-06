#!/usr/bin/env python3
"""Refresh slide 04 (Active Accounts) from Snowflake into a local SQLite file, then rebuild data.json.

    python3 refresh.py                      # this year: last 6 complete weeks + last 12 complete months
    python3 refresh.py --year py            # the same periods last year
    python3 refresh.py --year both
    python3 refresh.py --through 2026-11-30 # last complete day to count (default: yesterday)
    python3 refresh.py --force              # re-pull periods already in the local file
    python3 refresh.py --json-only          # rebuild data.json from the local file, no Snowflake

Definitions: ../../definitions.md. SQL steps explained in query.sql (same logic).

Login: browser SSO (Okta) with the account, user, warehouse and role saved by the copilot MCP setup
(~/.copilot/tokens.json). One browser login per run.

Local file (account-level rows = customer data, keep it out of git):
    <repo>/02_personal-os/outputs/mbr-rx/rx-mbr.sqlite     (override with RX_MBR_DB=/path/file.sqlite)
Tables: rx04_account_period (one row per account per period), rx04_runs (log).
Only totals go into data.json.
"""
import argparse, json, os, sqlite3, sys, time
from datetime import date, datetime, timedelta

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, '..', '..', '..', '..', '..'))
DB = os.environ.get('RX_MBR_DB', os.path.join(REPO, '02_personal-os', 'outputs', 'mbr-rx', 'rx-mbr.sqlite'))
TMP = 'RX04'  # temp table prefix
# customer overlay (committed in mbr/rx/overlays/, merged into the built deck): account lists behind the inactive-accounts table
LOCAL = os.environ.get('RX_MBR_OVERLAYS', os.path.join(HERE, '..', '..', 'overlays'))
LOOKBACK_DAYS = 365  # registered_then: CRM use in the year up to the period end

EXCLUDED_CATEGORIES = [
    # system and session telemetry
    'Check and get ODVA cookies', 'Tenant', 'Keycloak initialization time', 'Checking Installed Extensions', 'On system reboot',
    'MFE_RUNTIME_METRIC', 'Page Load Performance', 'angular-module', 'On system route change triggered', 'AUTH_ALERT_SHOWN',
    'IDEALTIME_ABOUT_REACH', 'IDEALTIME_REACHED', 'MANUAL_RELOGIN_LOGOUT', 'Logout', 'MANUAL_CONTINUE',
    'User requested for refresh token', 'MAXTIME_REACHED', 'MANUAL_SINGOUT', 'MAXTIME_ABOUT_REACH', 'MFE_FEATURE', 'Request Body',
    'Converting field value from string to number',
    # errors
    'On Load Hs Sync', 'LINKEDIN_SYNC_STATUS_API_CALL', 'Api got failed', 'Error Notification',
    # passive views
    'Recent Activity', 'Candidate', 'Spotlights', 'Metrics', 'Candidate Talent Signal', 'Global Search', 'Job Detail Panel',
]
TIERS = ['Elite', 'Enterprise', 'Strategic Majors', 'Majors']
# Shown under every table built on hiring teams (slides 04, 05, 07). Snowflake keeps only today's hiring teams.
HT_HISTORY_NOTE = ('Hiring teams are today\'s state (the ATS keeps rewriting them, even on closed jobs), '
                   'so hiring-team counts for older months are understated, more so the further back')
# Same caveat behind the (i) of every row that counts hiring-team people (table notes are hidden in the deck)
HT_HISTORY_INFO = (' Older months are understated, more so the further back: Snowflake keeps only today\'s hiring teams, '
                   'and the ATS keeps rewriting them, even on closed jobs. The latest weeks and months are reliable.')

# Plain-language explanation behind the (i) icon next to a table row label
ROW_INFO = {
    'Total accounts (SKU)': 'Customers paying for CRM in this month: they have CRM user seats (SKU RX-4001 or RX-CRM-4035) with a renewal value above zero.',
    'Live accounts': 'Of the total accounts, those that have used CRM in production at least once, at any time up to this date. Once live, an account stays live.',
    'Live (% of bought)': 'Live accounts ÷ total accounts (SKU).',
    'Active accounts': 'Live accounts with at least one active recruiter in the period: that week (Mon–Sun) for a week, the calendar month for a month.',
    'Active (% of live)': 'Active accounts ÷ live accounts.',
    'Adopted accounts (50%+ active)': 'Live accounts where at least half of their registered recruiters were active in the period (that week for a week, the calendar month for a month). Example: 40 registered recruiters, 20 or more active.',
    'Account adoption (% of live)': 'Adopted accounts ÷ live accounts. This is the number on the chart.',
    'Hiring-team recruiters': 'People with the Recruiter or Sourcer role on the hiring team of at least one open job (5+ applications in the last 4 weeks), whether synced from the ATS or set in Phenom. Hiring managers and Phenom staff are left out; each person counts once per account.',
    'Registered recruiters': 'Hiring-team recruiters who are enabled Service Hub users with any role in the CRM section (matched on email). These are the people who can work their jobs in Phenom.',
    'Active recruiters': 'Registered recruiters who did at least one real action in Phenom in the period, such as moving a candidate or sending a message. Logins, page views and ATS sync changes do not count.',
    'Active ÷ registered (%)': 'Share of registered recruiters who were active in the period.',
    'CRM seats bought': 'CRM user seats customers pay for this month (quantity of SKU RX-4001 + RX-CRM-4035), from the subscription data, not the Customer Success license count.',
    'Seat use: active ÷ seats (%)': 'Active recruiters ÷ CRM seats bought: how much of what customers pay for is used. Counts only active recruiters on open-job hiring teams, so total seat use is somewhat higher.',
}
USED, UNUSED = '↳ Used CRM in the last 12 months', '↳ No CRM use in the last 12 months'
ROW_INFO[USED] = ('Registered recruiters who did at least one real action in Phenom in the 12 months up to the end of the period. '
                  'This is the base for adoption: today\'s roles applied to old months would count people who only got access later.')
ROW_INFO[UNUSED] = 'Registered recruiters with no real action in Phenom in the 12 months up to the end of the period: given access but not using it, or no longer working there.'
ROW_INFO['Active ÷ registered (%)'] = 'Active recruiters ÷ registered recruiters who used CRM in the last 12 months.'
ROW_INFO['Adopted accounts (50%+ active)'] = ('Live accounts where at least half of their registered recruiters who used CRM in the last 12 months were active in the period '
                                              '(that week for a week, the calendar month for a month). Example: 40 such recruiters, 20 or more active.')
for _k in ('Hiring-team recruiters', 'Registered recruiters', 'Active recruiters', USED, UNUSED):
    ROW_INFO[_k] += HT_HISTORY_INFO

# Live accounts by share of their registered recruiters active in the period (idea 3, 2026-12-05)
BANDS = [('No registered recruiters', 'COALESCE(registered_then, registered) = 0'),
         ('Under 25% active', 'RT > 0 AND active < 0.25 * RT'),
         ('25–49% active', 'RT > 0 AND active >= 0.25 * RT AND active < 0.5 * RT'),
         ('50–74% active', 'RT > 0 AND active >= 0.5 * RT AND active < 0.75 * RT'),
         ('75%+ active', 'RT > 0 AND active >= 0.75 * RT')]
# Live accounts that are not active (no active recruiter in the period), by first matching reason (2026-12-05)
NOT_ACTIVE = [
    ('No CRM activity at all', 'all_active = 0'),
    ('CRM in use, no jobs in Phenom', 'all_active > 0 AND open_jobs = 0'),
    ('Jobs in Phenom, no recruiter on the hiring teams', 'all_active > 0 AND open_jobs > 0 AND ht_recruiters = 0'),
    ('Recruiters on hiring teams, none with CRM access', 'all_active > 0 AND open_jobs > 0 AND ht_recruiters > 0 AND registered = 0'),
    ('Recruiters with CRM access, none active', 'all_active > 0 AND open_jobs > 0 AND ht_recruiters > 0 AND registered > 0'),
]
NOT_ACTIVE_INFO = {
    'Live accounts not active': 'Live accounts with no active recruiter in the period (live accounts − active accounts). The rows below split them by the first reason that applies.',
    'No CRM activity at all': 'Nobody at the account did a real action in CRM in the period: really inactive.',
    'CRM in use, no jobs in Phenom': 'People work in CRM (sourcing, messaging, events, campaigns), but we see no open job with applications under the account: CRM is used without the job pipeline, or the jobs sit under an account we do not link yet.',
    'Jobs in Phenom, no recruiter on the hiring teams': 'Open jobs exist and CRM is in use, but no Recruiter or Sourcer is on any of their hiring teams: hiring teams are not sent by the ATS or not set in Phenom.',
    'Recruiters on hiring teams, none with CRM access': 'Recruiters are on the hiring teams, but none of them has a CRM role in Service Hub: they work the jobs in the ATS.',
    'Recruiters with CRM access, none active': 'Recruiters with CRM access are on the hiring teams, but none of them acted in the period; other people at the account did.',
}
BAND_INFO = {
    'No registered recruiters': 'Live accounts with no registered recruiter on an open job\'s hiring team who used CRM in the last 12 months, so no adoption share. Mostly accounts whose jobs we cannot see: no open jobs under their refnums in our data.',
    'Under 25% active': 'Live accounts where fewer than a quarter of their registered recruiters were active in the period.',
    '25–49% active': 'Live accounts where a quarter to just under half of their registered recruiters were active.',
    '50–74% active': 'Live accounts where half to just under three quarters of their registered recruiters were active. Counts as adopted.',
    '75%+ active': 'Live accounts where at least three quarters of their registered recruiters were active. Counts as adopted.',
}


# ── periods ───────────────────────────────────────────────────────────────────

def month_end(d):
    return (d.replace(day=28) + timedelta(days=4)).replace(day=1) - timedelta(days=1)


def periods_cy(through):
    """Last 6 complete ISO weeks and 12 complete months on or before `through`."""
    last_sunday = through - timedelta(days=(through.isoweekday() % 7))
    weeks = [last_sunday - timedelta(weeks=i) for i in range(5, -1, -1)]
    last_me = through if month_end(through) == through else through.replace(day=1) - timedelta(days=1)
    months, d = [], last_me
    for _ in range(12):
        months.insert(0, d)
        d = d.replace(day=1) - timedelta(days=1)
    return weeks, months


def periods_py(weeks, months):
    pw = []
    for w in weeks:
        y, n, _ = w.isocalendar()
        try:
            pw.append(date.fromisocalendar(y - 1, n, 7))
        except ValueError:  # week 53
            pw.append(w - timedelta(weeks=52))
    pm = [month_end(date(m.year - 1, m.month, 1)) for m in months]
    return pw, pm


def week_key(d):
    y, n, _ = d.isocalendar()
    return f'W{y}-{n:02d}'


def month_key(d):
    return f'M{d.year}-{d.month:02d}'


def period_rows(weeks, months):
    """(key, label, measurement date, window start, reporting month)"""
    out = []
    for w in weeks:
        out.append((week_key(w), f'W{w.isocalendar()[1]}', w, w - timedelta(days=6), w.replace(day=1)))  # that week alone, Mon–Sun
    for m in months:
        out.append((month_key(m), m.strftime('%b'), m, m.replace(day=1), m.replace(day=1)))
    return out


# ── local file ────────────────────────────────────────────────────────────────

def open_db():
    os.makedirs(os.path.dirname(DB), exist_ok=True)
    con = sqlite3.connect(DB)
    con.execute("""CREATE TABLE IF NOT EXISTS rx04_account_period (
        period TEXT, mdate TEXT, account_id TEXT, tier TEXT, customer_type TEXT, seats REAL,
        live INTEGER, open_jobs INTEGER, ht_recruiters INTEGER, registered INTEGER, active INTEGER,
        pulled_at TEXT, PRIMARY KEY (period, account_id))""")
    cols = [c[1] for c in con.execute('PRAGMA table_info(rx04_account_period)')]
    if 'all_active' not in cols:
        # all active CRM users: any CRM role + ≥1 business action at the account, on a hiring team or not (slide 05)
        con.execute('ALTER TABLE rx04_account_period ADD COLUMN all_active INTEGER')
    if 'registered_then' not in cols:
        # registered recruiters who also used CRM in the 365 days up to the measurement date (history check, 2026-12-05)
        con.execute('ALTER TABLE rx04_account_period ADD COLUMN registered_then INTEGER')
    con.execute("CREATE TABLE IF NOT EXISTS rx04_runs (run_at TEXT, periods TEXT, rows INTEGER, seconds REAL)")
    return con


def have_periods(con):
    return {r[0] for r in con.execute('SELECT DISTINCT period FROM rx04_account_period')}


# ── Snowflake ─────────────────────────────────────────────────────────────────

def connect():
    import snowflake.connector
    meta = json.load(open(os.path.expanduser('~/.copilot/tokens.json')))['snowflake']['metadata']
    con = snowflake.connector.connect(
        account=meta['account'], user=meta['user'], authenticator='externalbrowser',
        warehouse=meta.get('warehouse'), role=meta.get('role'), client_store_temporary_credential=True,
        session_parameters={'STATEMENT_TIMEOUT_IN_SECONDS': 900})
    cur = con.cursor()
    db = cur.execute('SELECT CURRENT_USER()').fetchone()[0]
    return con, cur, f'"USER${db}".PUBLIC'

# Registered = any role in the CRM section ("Candidate App"), whatever it is called. Two sources, because the
# Service Hub table (DIM_SERVICEHUB_USERS_PRODUCTS_ROLES, product "candidate-app") does not cover every tenant:
# enabled there, or a CRM role in RB_CRM_USER_PROFILE unless Service Hub lists the user as disabled.
PROF_SQL = """CREATE OR REPLACE TEMPORARY TABLE {t} AS
    WITH sh AS (SELECT LOWER(TRIM(EMAIL_ID)) EMAIL, BOOLOR_AGG(ENABLED) ANY_ENABLED
                FROM CID.RAW_SCHEMA.DIM_SERVICEHUB_USERS_PRODUCTS_ROLES
                WHERE PRODUCT_TYPE = 'candidate-app' AND NULLIF(TRIM(ROLE), '') IS NOT NULL AND EMAIL_ID IS NOT NULL GROUP BY 1),
    prof AS (SELECT DISTINCT LOWER(TRIM(p.EMAIL)) EMAIL
             FROM CID.RAW_SCHEMA.RB_CRM_USER_PROFILE p,
                  LATERAL FLATTEN(input => IFF(ARRAY_SIZE(p.CURRENT_ROLES) > 0, p.CURRENT_ROLES, p.ROLES)) f
             WHERE p.EMAIL IS NOT NULL
               AND COALESCE(TRY_PARSE_JSON(f.value::STRING):type::STRING, 'Candidate App') = 'Candidate App'
               AND NULLIF(TRIM(COALESCE(TRY_PARSE_JSON(f.value::STRING):value::STRING, f.value::STRING)), '') IS NOT NULL)
    SELECT EMAIL FROM sh WHERE ANY_ENABLED AND EMAIL NOT ILIKE '%phenom%'
    UNION
    SELECT prof.EMAIL FROM prof LEFT JOIN sh ON sh.EMAIL = prof.EMAIL
    WHERE COALESCE(sh.ANY_ENABLED, TRUE) AND prof.EMAIL NOT ILIKE '%phenom%'"""

# Refnums that belong to an account: its own, plus those of its Salesforce child and grandchild accounts.
REFMAP_SQL = """CREATE OR REPLACE TEMPORARY TABLE {t} AS
    WITH sf AS (SELECT ID, PARENT_ID, NULLIF(TRIM(REFNUM_C), '') REFNUM FROM CID.SALESFORCE_SCHEMA.ACCOUNT)
    SELECT ACCOUNT_ID, REFNUM, ACCOUNT_ID CHILD_ID, 0 LVL FROM OMNI_PROD.CORE.ACCOUNTS WHERE REFNUM IS NOT NULL
    UNION SELECT c.PARENT_ID, c.REFNUM, c.ID, 1 FROM sf c WHERE c.PARENT_ID IS NOT NULL AND c.REFNUM IS NOT NULL
    UNION SELECT p.PARENT_ID, c.REFNUM, c.ID, 2 FROM sf c JOIN sf p ON p.ID = c.PARENT_ID
          WHERE p.PARENT_ID IS NOT NULL AND c.REFNUM IS NOT NULL"""

# Per period: each refnum goes to one account with CRM bought -- its own if it pays, else the nearest paying parent.
BREF_CTE = """bref AS (SELECT b.PERIOD, b.ACCOUNT_ID, rm.REFNUM
              FROM b JOIN {refmap} rm ON rm.ACCOUNT_ID = b.ACCOUNT_ID
              LEFT JOIN b b2 ON b2.PERIOD = b.PERIOD AND b2.ACCOUNT_ID = rm.CHILD_ID AND rm.LVL > 0
              WHERE b2.ACCOUNT_ID IS NULL
              QUALIFY ROW_NUMBER() OVER (PARTITION BY b.PERIOD, rm.REFNUM ORDER BY rm.LVL) = 1)"""


def run(cur, sql, label, retries=1):
    for attempt in range(retries + 1):
        t = time.time()
        try:
            cur.execute(sql)
            print(f'  {label}: {time.time() - t:.0f}s', flush=True)
            return cur
        except Exception as e:  # noqa: BLE001
            if attempt == retries:
                raise
            print(f'  {label}: failed ({str(e)[:80]}), retrying', flush=True)


def sql_list(values):
    return ','.join("'" + v.replace("'", "''") + "'" for v in values)


def load_activity(cur, schema, start, end):
    """Business activity per person per day, one calendar month per statement (halves on failure)."""
    run(cur, f'CREATE OR REPLACE TEMPORARY TABLE {schema}.{TMP}_ACTIVE_DAILY (DAY DATE, REFNUM VARCHAR, EMAIL VARCHAR)', 'activity table')
    chunks, d = [], start.replace(day=1)
    while d <= end:
        nxt = month_end(d) + timedelta(days=1)
        chunks.append((max(d, start), min(nxt, end + timedelta(days=1))))
        d = nxt
    while chunks:
        a, b = chunks.pop(0)
        sql = f"""INSERT INTO {schema}.{TMP}_ACTIVE_DAILY
            SELECT DISTINCT TO_DATE(TIME_STAMP), REFNUM, LOWER(EMAIL)
            FROM CID.RAW_SCHEMA.BEACON_CLICK_STREAM_DATA
            WHERE PHENOM_REFNUM = 'CRM_EVENTS' AND PT_SESSION IS NOT NULL AND EMAIL NOT ILIKE '%phenom%' AND EMAIL <> ''
              AND TIME_STAMP >= '{a}' AND TIME_STAMP < '{b}'
              AND CATEGORY IS NOT NULL AND CATEGORY NOT IN ({sql_list(EXCLUDED_CATEGORIES)})
              AND NOT (CATEGORY = 'Discovery' AND TYPE = 'Action Get Job Recommendation List')"""
        try:
            run(cur, sql, f'activity {a} → {b - timedelta(days=1)}', retries=0)
        except Exception:  # noqa: BLE001
            if (b - a).days <= 4:
                raise
            mid = a + (b - a) / 2
            print(f'  splitting {a} → {b}', flush=True)
            chunks[:0] = [(a, mid), (mid, b)]


def pull(cur, schema, prows):
    vals = ','.join(f"('{k}','{m}','{w}','{r}')" for k, _, m, w, r in prows)
    first = min(p[3] for p in prows)
    last = max(p[2] for p in prows)
    months = sql_list(sorted({str(p[4]) for p in prows}))
    # activity from a year before the first period: "registered then" needs CRM use in the 365 days up to each period end
    load_activity(cur, schema, first - timedelta(days=LOOKBACK_DAYS), last)
    run(cur, f"""CREATE OR REPLACE TEMPORARY TABLE {schema}.{TMP}_OPEN_JOBS AS
        WITH m AS (SELECT column1 PERIOD, column2::DATE MDATE FROM VALUES {vals}),
        -- an application without APPLICATION_ID (14 tenants in Nov 2026, e.g. LabCorp, P&G, BAE) counts by candidate + job
        a AS (SELECT DISTINCT REFNUM, JOB_ID,
                     COALESCE(NULLIF(TRIM(APPLICATION_ID), ''), 'U:' || NULLIF(TRIM(USER_ID), ''), 'S:' || JOBSEEKER_ACTIVITY_OBJECT_ID) APPLICATION_ID,
                     TO_DATE(APPLIED_DATE) D FROM CID.RAW_SCHEMA.RB_APPLICATIONS
              WHERE APPLIED_DATE >= '{min(p[2] for p in prows) - timedelta(days=28)}' AND APPLIED_DATE < '{last + timedelta(days=1)}'
                AND JOB_ID IS NOT NULL AND JOB_ID <> '')
        SELECT m.PERIOD, m.MDATE, a.REFNUM, a.JOB_ID FROM a JOIN m ON a.D > DATEADD(day, -28, m.MDATE) AND a.D <= m.MDATE
        GROUP BY 1,2,3,4 HAVING COUNT(DISTINCT a.APPLICATION_ID) >= 5""", 'open jobs')
    run(cur, f"""CREATE OR REPLACE TEMPORARY TABLE {schema}.{TMP}_HT AS
        SELECT DISTINCT o.PERIOD, o.REFNUM, LOWER(TRIM(h.EMAIL_ID)) EMAIL
        FROM {schema}.{TMP}_OPEN_JOBS o JOIN CID.RAW_SCHEMA.RB_JOBS_HIRING_TEAM h ON h.REFNUM = o.REFNUM AND h.JOB_ID = o.JOB_ID
        WHERE h.ROLE IN ('Recruiter','Sourcer') AND TO_DATE(h.CREATED_DATE) <= o.MDATE
          AND h.EMAIL_ID IS NOT NULL AND h.EMAIL_ID <> '' AND h.EMAIL_ID NOT ILIKE '%phenom%'""", 'hiring teams')
    run(cur, PROF_SQL.format(t=f'{schema}.{TMP}_PROF'), 'registered users')
    run(cur, REFMAP_SQL.format(t=f'{schema}.{TMP}_REFMAP'), 'sub-account map')
    run(cur, f"""CREATE OR REPLACE TEMPORARY TABLE {schema}.{TMP}_FIRST_USE AS
        SELECT ACCOUNT_ID, MIN(CALENDAR_DATE) FIRST_ACTIVE_DATE FROM OMNI_PROD.PRODUCT.CRM_ACTIVE_USER_RATE_DAILY
        WHERE CRM_ACTIVE_USERS > 0 GROUP BY 1""", 'first use')
    cur = run(cur, f"""
        WITH m AS (SELECT column1 PERIOD, column2::DATE MDATE, column3::DATE WSTART, column4::DATE RMONTH FROM VALUES {vals}),
        seats AS (SELECT REPORTING_MONTH, ACCOUNT_ID, SUM(IFF(SKU IN ('RX-4001','RX-CRM-4035'), QUANTITY, 0)) SEATS,
                         BOOLOR_AGG(SKU = 'RX-2000') PHENOM_HIRE
                  FROM OMNI_PROD.REVENUE.PRODUCT_RENEWAL_ACV_MONTHLY
                  WHERE RENEWAL_ACV > 0 AND REPORTING_MONTH IN ({months}) GROUP BY 1,2),
        b AS (SELECT m.PERIOD, m.MDATE, a.ACCOUNT_ID, s.SEATS, s.PHENOM_HIRE, COALESCE(hd.TIER, a.TIER) TIER, fu.FIRST_ACTIVE_DATE
              FROM m JOIN seats s ON s.REPORTING_MONTH = m.RMONTH AND s.SEATS > 0
              JOIN OMNI_PROD.CORE.ACCOUNTS a ON a.ACCOUNT_ID = s.ACCOUNT_ID AND a.ACCOUNT_STATUS = 'Customer' AND a.REFNUM IS NOT NULL
              LEFT JOIN OMNI_PROD.CORE.ACCOUNT_HISTORY_DAILY hd ON hd.ACCOUNT_ID = a.ACCOUNT_ID AND hd.SNAPSHOT_DATE = m.MDATE
              LEFT JOIN {schema}.{TMP}_FIRST_USE fu ON fu.ACCOUNT_ID = a.ACCOUNT_ID),
        {BREF_CTE.format(refmap=f'{schema}.{TMP}_REFMAP')},
        ht AS (SELECT h.PERIOD, br.ACCOUNT_ID, h.EMAIL, p.EMAIL IS NOT NULL REG
               FROM {schema}.{TMP}_HT h JOIN bref br ON br.PERIOD = h.PERIOD AND br.REFNUM = h.REFNUM
               LEFT JOIN {schema}.{TMP}_PROF p ON p.EMAIL = h.EMAIL),
        act AS (SELECT DISTINCT m.PERIOD, d.EMAIL FROM {schema}.{TMP}_ACTIVE_DAILY d JOIN m ON d.DAY BETWEEN m.WSTART AND m.MDATE),
        anyact AS (SELECT DISTINCT m.PERIOD, br.ACCOUNT_ID FROM {schema}.{TMP}_ACTIVE_DAILY d JOIN m ON d.DAY <= m.MDATE AND d.DAY >= '{first}'
                   JOIN bref br ON br.PERIOD = m.PERIOD AND br.REFNUM = d.REFNUM),
        -- registered recruiters who used CRM in the 365 days up to the period end ("had access then")
        seen AS (SELECT DISTINCT h.PERIOD, h.EMAIL FROM (SELECT DISTINCT PERIOD, EMAIL FROM ht WHERE REG) h
                 JOIN m ON m.PERIOD = h.PERIOD
                 JOIN {schema}.{TMP}_ACTIVE_DAILY d ON d.EMAIL = h.EMAIL AND d.DAY > DATEADD(day, -{LOOKBACK_DAYS}, m.MDATE) AND d.DAY <= m.MDATE),
        r AS (SELECT ht.PERIOD, ht.ACCOUNT_ID, COUNT(DISTINCT ht.EMAIL) HT, COUNT(DISTINCT IFF(ht.REG, ht.EMAIL, NULL)) REG,
                     COUNT(DISTINCT IFF(ht.REG AND act.EMAIL IS NOT NULL, ht.EMAIL, NULL)) ACT,
                     COUNT(DISTINCT IFF(ht.REG AND s.EMAIL IS NOT NULL, ht.EMAIL, NULL)) REG_THEN
              FROM ht LEFT JOIN act ON act.PERIOD = ht.PERIOD AND act.EMAIL = ht.EMAIL
              LEFT JOIN seen s ON s.PERIOD = ht.PERIOD AND s.EMAIL = ht.EMAIL GROUP BY 1,2),
        oj AS (SELECT o.PERIOD, br.ACCOUNT_ID, COUNT(*) N FROM {schema}.{TMP}_OPEN_JOBS o
               JOIN bref br ON br.PERIOD = o.PERIOD AND br.REFNUM = o.REFNUM GROUP BY 1,2),
        -- all active CRM users: CRM role + business action at the account's refnums, plus the active hiring-team
        -- recruiters (so the hiring-team count is always a subset of this one)
        allu AS (SELECT m.PERIOD, br.ACCOUNT_ID, d.EMAIL FROM {schema}.{TMP}_ACTIVE_DAILY d
                 JOIN m ON d.DAY BETWEEN m.WSTART AND m.MDATE
                 JOIN bref br ON br.PERIOD = m.PERIOD AND br.REFNUM = d.REFNUM
                 JOIN {schema}.{TMP}_PROF p ON p.EMAIL = d.EMAIL
                 UNION
                 SELECT ht.PERIOD, ht.ACCOUNT_ID, ht.EMAIL FROM ht JOIN act ON act.PERIOD = ht.PERIOD AND act.EMAIL = ht.EMAIL
                 WHERE ht.REG),
        alla AS (SELECT PERIOD, ACCOUNT_ID, COUNT(*) N FROM allu GROUP BY 1,2)
        SELECT b.PERIOD, b.MDATE::STRING, b.ACCOUNT_ID, b.TIER, IFF(b.PHENOM_HIRE, 'Phenom Hire', 'Phenom x ATS'), b.SEATS,
               IFF(COALESCE(b.FIRST_ACTIVE_DATE <= b.MDATE, FALSE) OR aa.ACCOUNT_ID IS NOT NULL OR COALESCE(r.ACT, 0) > 0, 1, 0),
               COALESCE(oj.N, 0), COALESCE(r.HT, 0), COALESCE(r.REG, 0), COALESCE(r.ACT, 0), COALESCE(al.N, 0), COALESCE(r.REG_THEN, 0)
        FROM b LEFT JOIN r ON r.PERIOD = b.PERIOD AND r.ACCOUNT_ID = b.ACCOUNT_ID
        LEFT JOIN oj ON oj.PERIOD = b.PERIOD AND oj.ACCOUNT_ID = b.ACCOUNT_ID
        LEFT JOIN anyact aa ON aa.PERIOD = b.PERIOD AND aa.ACCOUNT_ID = b.ACCOUNT_ID
        LEFT JOIN alla al ON al.PERIOD = b.PERIOD AND al.ACCOUNT_ID = b.ACCOUNT_ID""", 'account rows')
    return cur.fetchall()


# ── data.json ─────────────────────────────────────────────────────────────────

def pct(a, b):
    return round(100 * a / b, 1) if a is not None and b else None


def build_json(con, cy_rows, py_rows):
    path = os.path.join(HERE, 'data.json')
    d = json.load(open(path))
    have = have_periods(con)
    weeks = [p for p in cy_rows if p[0].startswith('W')]
    months = [p for p in cy_rows if p[0].startswith('M')]

    def agg(key, where='', params=()):
        if key not in have:
            return None
        # adoption base = registered recruiters who used CRM in the 365 days up to the period end (decided 2026-12-05)
        return con.execute(f"""SELECT COUNT(*) bought, SUM(live) live, SUM(live AND active >= 1) active,
            SUM(live AND COALESCE(registered_then, registered) > 0 AND active >= 0.5 * COALESCE(registered_then, registered)) broad,
            SUM(ht_recruiters) ht, SUM(registered) reg, SUM(active) act, SUM(seats) seats,
            SUM(COALESCE(registered_then, registered)) reg_used, SUM(registered - COALESCE(registered_then, registered)) reg_unused
            FROM rx04_account_period WHERE period = ? {where}""", (key, *params)).fetchone()

    def series(fn, where='', params=()):
        w = [fn(agg(p[0], where, params)) for p in weeks]
        m = [fn(agg(p[0], where, params)) for p in months]
        return w, m

    def row(label, fn, fmt=None, hl=False, where='', params=()):
        w, m = series(fn, where, params)
        r = {'label': label, 'weeks': w, 'months': m}
        if fmt: r['fmt'] = fmt
        if hl: r['highlight'] = True
        if label in ROW_INFO: r['info'] = ROW_INFO[label]
        return r

    def band_row(label, cond, hl=False):
        # live accounts in one band of active ÷ registered recruiters
        cond = cond.replace('RT', 'COALESCE(registered_then, registered)')
        f = lambda k: con.execute(f"SELECT SUM(live AND {cond}) FROM rx04_account_period WHERE period = ?", (k,)).fetchone()[0] if k in have else None
        r = {'label': label, 'weeks': [f(p_[0]) for p_ in weeks], 'months': [f(p_[0]) for p_ in months]}
        if label in BAND_INFO: r['info'] = BAND_INFO[label]
        return r

    def not_active_row(label, cond, hl=False):
        f = lambda k: con.execute(f"SELECT SUM(live AND active = 0 AND {cond}) FROM rx04_account_period WHERE period = ?", (k,)).fetchone()[0] if k in have else None
        r = {'label': label, 'weeks': [f(p_[0]) for p_ in weeks], 'months': [f(p_[0]) for p_ in months]}
        if hl: r['highlight'] = True
        if label in NOT_ACTIVE_INFO: r['info'] = NOT_ACTIVE_INFO[label]
        return r

    g = lambda i: (lambda a: None if a is None else a[i])
    p = lambda i, j: (lambda a: None if a is None else pct(a[i], a[j]))
    headline = p(3, 1)

    py_w = [headline(agg(k)) for k, *_ in [x for x in py_rows if x[0].startswith('W')]]
    py_m = [headline(agg(k)) for k, *_ in [x for x in py_rows if x[0].startswith('M')]]
    cy_w, cy_m = series(headline)
    d['weekLabels'] = [p_[1] for p_ in weeks]
    d['monthLabels'] = [p_[1] for p_ in months]
    d['cy'] = {'weeks': cy_w, 'months': cy_m}
    d['py'] = {'weeks': py_w, 'months': py_m}
    filled = [p_[1] for p_ in cy_rows if p_[0] in have]
    d['periodLabel'] = f"Complete periods through {weeks[-1][1]} / {months[-1][1]} · as of {date.today()}" + \
        ('' if len(filled) == len(cy_rows) else f" · pulled: {', '.join(filled)}")
    d['gap'] = False
    d['wmTables'] = [
        {'title': 'Account adoption',
         'note': 'Live = any CRM use since go-live · Active = ≥1 active recruiter in the period (week = that week, month = calendar month) · Adopted = 50%+ of registered recruiters active',
         'rows': [row('Total accounts (SKU)', g(0)), row('Live accounts', g(1)), row('Live (% of bought)', p(1, 0), '%'),
                  row('Active accounts', g(2)), row('Active (% of live)', p(2, 1), '%'),
                  row('Adopted accounts (50%+ active)', g(3)), row('Account adoption (% of live)', headline, '%', True)]},
        {'title': 'Recruiters and seats',
         'note': 'Registered = hiring-team recruiter with any CRM role in Service Hub · Seats = CRM user + franchise licenses bought · ' + HT_HISTORY_NOTE,
         'rows': [row('Hiring-team recruiters', g(4)), row('Registered recruiters', g(5)),
                  row(USED, g(8)), row(UNUSED, g(9)), row('Active recruiters', g(6)),
                  row('Active ÷ registered (%)', p(6, 8), '%'), row('CRM seats bought', lambda a: None if a is None else int(a[7] or 0)),
                  row('Seat use: active ÷ seats (%)', p(6, 7), '%')]},
        {'title': 'Live accounts by share of registered recruiters active',
         'note': 'Each live account once · share of registered recruiters who used CRM in the last 12 months · 50–74% + 75%+ = adopted accounts',
         'rows': [band_row(*b) for b in BANDS]},
        {'title': 'By customer type — account adoption (% of live)', 'note': 'Phenom Hire = RX-2000 subscription in the month',
         'rows': [row(t, headline, '%', where='AND customer_type = ?', params=(t,)) for t in ('Phenom x ATS', 'Phenom Hire')]},
        {'title': 'By tier — account adoption (% of live)', 'note': 'Tier at the measurement date',
         'rows': [row(t, headline, '%', where='AND tier = ?', params=(t,)) for t in TIERS]},
        {'title': 'Live accounts not active — why',
         'note': 'Each live account without an active recruiter once, by the first reason that applies',
         'rows': [not_active_row('Live accounts not active', 'active = 0', True)] + [not_active_row(*x) for x in NOT_ACTIVE]},
    ]
    with open(path, 'w') as f:
        json.dump(d, f, indent=1, ensure_ascii=False)
        f.write('\n')
    write_overlay(con, d, weeks, months)
    return cy_w, cy_m, py_w, py_m


def write_overlay(con, d, weeks, months):
    """Clickable numbers in 'Live accounts not active — why': the accounts behind each count, local only."""
    has_names = con.execute("SELECT COUNT(*) FROM sqlite_master WHERE name = 'account_names'").fetchone()[0]
    names = dict(con.execute('SELECT account_id, name FROM account_names')) if has_names else {}
    tables = json.loads(json.dumps(d['wmTables']))
    t = next(x for x in tables if x['title'].startswith('Live accounts not active'))
    conds = dict([('Live accounts not active', 'active = 0')] + NOT_ACTIVE)

    def ids_of(k, c):
        return [r[0] for r in con.execute(
            f'SELECT account_id FROM rx04_account_period WHERE period = ? AND live AND active = 0 AND {c}', (k,))]
    for r in t['rows']:
        r['keysWeeks'] = [ids_of(p_[0], conds[r['label']]) for p_ in weeks]
        r['keysMonths'] = [ids_of(p_[0], conds[r['label']]) for p_ in months]
    stats, accounts = {}, {}
    for p_ in weeks + months:
        rows = con.execute('SELECT account_id, tier, seats, all_active, open_jobs, ht_recruiters, registered '
                           'FROM rx04_account_period WHERE period = ? AND live AND active = 0', (p_[0],)).fetchall()
        stats[p_[1]] = {a: [int(se or 0), aa, oj, ht, rg] for a, _, se, aa, oj, ht, rg in rows}
        for a, tier, *_ in rows:
            accounts[a] = [f'acct:{a}', tier or '-']   # build.py swaps in the name locally; no names in git
    os.makedirs(LOCAL, exist_ok=True)
    with open(os.path.join(LOCAL, os.path.basename(HERE) + '.json'), 'w') as f:
        json.dump({'wmTables': tables, 'accounts': accounts, 'acctStats': stats}, f, ensure_ascii=False)


# ── main ──────────────────────────────────────────────────────────────────────

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--year', choices=['cy', 'py', 'both'], default='cy')
    ap.add_argument('--through', type=lambda s: datetime.strptime(s, '%Y-%m-%d').date(), default=date.today() - timedelta(days=1))
    ap.add_argument('--force', action='store_true')
    ap.add_argument('--json-only', action='store_true')
    a = ap.parse_args()

    weeks, months = periods_cy(a.through)
    cy_rows = period_rows(weeks, months)
    py_rows = period_rows(*periods_py(weeks, months))
    con = open_db()

    if not a.json_only:
        wanted = (cy_rows if a.year in ('cy', 'both') else []) + (py_rows if a.year in ('py', 'both') else [])
        todo = [p for p in wanted if a.force or p[0] not in have_periods(con)]
        if not todo:
            print('All periods already in the local file (use --force to re-pull).')
        else:
            print(f'Pulling {len(todo)} periods: {", ".join(p[0] for p in todo)}', flush=True)
            t0 = time.time()
            sf, cur, schema = connect()
            try:
                rows = pull(cur, schema, todo)
            finally:
                sf.close()
            now = datetime.now().isoformat(timespec='seconds')
            keys = [p[0] for p in todo]
            con.execute(f"DELETE FROM rx04_account_period WHERE period IN ({','.join('?' * len(keys))})", keys)
            con.executemany("""INSERT INTO rx04_account_period (period, mdate, account_id, tier, customer_type, seats, live,
                open_jobs, ht_recruiters, registered, active, all_active, registered_then, pulled_at) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
                [tuple(r) + (now,) for r in rows])
            con.execute('INSERT INTO rx04_runs VALUES (?,?,?,?)', (now, ','.join(keys), len(rows), time.time() - t0))
            con.commit()
            print(f'Saved {len(rows)} account rows in {time.time() - t0:.0f}s → {DB}')

    cy_w, cy_m, py_w, py_m = build_json(con, cy_rows, py_rows)
    fmt = lambda xs: ' '.join('-' if x is None else f'{x}' for x in xs)
    print('Account adoption (% of live)')
    print(f'  weeks  {" ".join(p[1] for p in cy_rows[:6])}:  CY {fmt(cy_w)} | PY {fmt(py_w)}')
    print(f'  months {months[0]:%b %Y}–{months[-1]:%b %Y}:  CY {fmt(cy_m)}')
    print(f'                          PY {fmt(py_m)}')
    print('data.json updated.')


if __name__ == '__main__':
    sys.exit(main())
