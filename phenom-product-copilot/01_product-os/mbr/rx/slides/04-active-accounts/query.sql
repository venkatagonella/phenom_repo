-- Active Accounts (slide 04)
-- Definitions: mbr/rx/definitions.md (§2 accounts, §4 recruiter funnel, §5 slide 04).
-- Normally run through refresh.py (same SQL, one session, saves to a local SQLite file, rebuilds data.json).
-- The steps below are the readable version with the first pull's dates. refresh.py is the current logic and has
-- moved on since: registered = any CRM role (PROF_SQL), subsidiaries roll up (REFMAP_SQL, BREF_CTE), single weeks,
-- and an ALL_ACTIVE count per account for slide 05 (CRM role + business action, hiring team or not).
--
-- How to run: the shared warehouse cancels statements after 120 s, so the work is split into
-- temporary tables in your personal database (personal databases accept TEMPORARY tables only,
-- and they live for one session). In the copilot MCP, first run:
--   ALTER SESSION SET STATEMENT_TIMEOUT_IN_SECONDS = 900;
-- then steps 1–6 in order in the same session. Replace USER$<YOU> with your personal database.
-- To add periods: extend the VALUES lists in steps 2 and 5 and the date range in steps 1 and 2.

-- 1. Business activity per person per day (clickstream; system, error and passive view events excluded).
--    Run in chunks of ~3 weeks of TIME_STAMP. Oct 1 – Nov 30 2026 = 606,895 rows.
CREATE TEMPORARY TABLE "USER$<YOU>".PUBLIC.RX04_ACTIVE_DAILY (DAY DATE, REFNUM VARCHAR, EMAIL VARCHAR);
INSERT INTO "USER$<YOU>".PUBLIC.RX04_ACTIVE_DAILY
SELECT DISTINCT TO_DATE(TIME_STAMP), REFNUM, LOWER(EMAIL)
FROM CID.RAW_SCHEMA.BEACON_CLICK_STREAM_DATA
WHERE PHENOM_REFNUM = 'CRM_EVENTS' AND PT_SESSION IS NOT NULL AND EMAIL NOT ILIKE '%phenom%' AND EMAIL <> ''
  AND TIME_STAMP >= '2026-10-01' AND TIME_STAMP < '2026-10-24'          -- chunk
  AND CATEGORY IS NOT NULL
  AND CATEGORY NOT IN (
    -- system and session telemetry
    'Check and get ODVA cookies','Tenant','Keycloak initialization time','Checking Installed Extensions','On system reboot',
    'MFE_RUNTIME_METRIC','Page Load Performance','angular-module','On system route change triggered','AUTH_ALERT_SHOWN',
    'IDEALTIME_ABOUT_REACH','IDEALTIME_REACHED','MANUAL_RELOGIN_LOGOUT','Logout','MANUAL_CONTINUE',
    'User requested for refresh token','MAXTIME_REACHED','MANUAL_SINGOUT','MAXTIME_ABOUT_REACH','MFE_FEATURE','Request Body',
    'Converting field value from string to number',
    -- errors
    'On Load Hs Sync','LINKEDIN_SYNC_STATUS_API_CALL','Api got failed','Error Notification',
    -- passive views
    'Recent Activity','Candidate','Spotlights','Metrics','Candidate Talent Signal','Global Search','Job Detail Panel')
  AND NOT (CATEGORY = 'Discovery' AND TYPE = 'Action Get Job Recommendation List');

-- 2. Open jobs per measurement date (≥5 applications in the 28 days up to the date).
CREATE TEMPORARY TABLE "USER$<YOU>".PUBLIC.RX04_OPEN_JOBS AS
WITH m AS (
  SELECT column1 AS PERIOD, column2::DATE AS MDATE
  FROM VALUES ('W47','2026-11-22'),('W48','2026-11-29'),('Oct','2026-10-31'),('Nov','2026-11-30')
), a AS (
  SELECT DISTINCT REFNUM, JOB_ID, APPLICATION_ID, TO_DATE(APPLIED_DATE) AS D
  FROM CID.RAW_SCHEMA.RB_APPLICATIONS
  WHERE APPLIED_DATE >= '2026-10-03' AND APPLIED_DATE < '2026-12-01' AND JOB_ID IS NOT NULL AND JOB_ID <> ''
)
SELECT m.PERIOD, m.MDATE, a.REFNUM, a.JOB_ID, COUNT(DISTINCT a.APPLICATION_ID) AS APPS
FROM a JOIN m ON a.D > DATEADD(day, -28, m.MDATE) AND a.D <= m.MDATE
GROUP BY 1, 2, 3, 4
HAVING COUNT(DISTINCT a.APPLICATION_ID) >= 5;

-- 3. Hiring-team recruiters of those open jobs (recruiter and sourcer roles; added on or before the date).
CREATE TEMPORARY TABLE "USER$<YOU>".PUBLIC.RX04_HT AS
SELECT DISTINCT o.PERIOD, o.REFNUM, LOWER(TRIM(h.EMAIL_ID)) AS EMAIL
FROM "USER$<YOU>".PUBLIC.RX04_OPEN_JOBS o
JOIN CID.RAW_SCHEMA.RB_JOBS_HIRING_TEAM h ON h.REFNUM = o.REFNUM AND h.JOB_ID = o.JOB_ID
WHERE h.ROLE IN ('Recruiter','Sourcer') AND TO_DATE(h.CREATED_DATE) <= o.MDATE
  AND h.EMAIL_ID IS NOT NULL AND h.EMAIL_ID <> '' AND h.EMAIL_ID NOT ILIKE '%phenom%';

-- 4. Registered = Phenom user with a CRM-licensed role. Roles are JSON strings ({"value": "<role>", ...});
--    match on the role value. Matched on email only: the same person often sits under a different
--    (sub-tenant) refnum in the user profile than in the job or clickstream data.
CREATE TEMPORARY TABLE "USER$<YOU>".PUBLIC.RX04_PROF AS
WITH p AS (
  SELECT LOWER(TRIM(EMAIL)) EMAIL, IFF(ARRAY_SIZE(CURRENT_ROLES) > 0, CURRENT_ROLES, ROLES) R
  FROM CID.RAW_SCHEMA.RB_CRM_USER_PROFILE WHERE EMAIL IS NOT NULL AND EMAIL NOT ILIKE '%phenom%'
), g AS (
  SELECT p.EMAIL, COALESCE(TRY_PARSE_JSON(f.value::STRING):value::STRING, f.value::STRING) AS ROLE
  FROM p, LATERAL FLATTEN(input => p.R, outer => TRUE) f
)
SELECT g.EMAIL, BOOLOR_AGG(COALESCE(m.CRM_LICENSE_FLAG, FALSE)) AS MAPPED_LICENSED
FROM g LEFT JOIN CID.RAW_SCHEMA.ROLE_TO_LICENSE_MAPPING m ON m.ROLE = g.ROLE
GROUP BY 1;

-- 5a. First day each account ever used CRM (pre-calculated daily active users, history from 2020).
CREATE TEMPORARY TABLE "USER$<YOU>".PUBLIC.RX04_FIRST_USE AS
SELECT ACCOUNT_ID, MIN(CALENDAR_DATE) FIRST_ACTIVE_DATE
FROM OMNI_PROD.PRODUCT.CRM_ACTIVE_USER_RATE_DAILY
WHERE CRM_ACTIVE_USERS > 0
GROUP BY 1;

-- 5b. One row per account with CRM bought per period.
CREATE TEMPORARY TABLE "USER$<YOU>".PUBLIC.RX04_ACCT AS
WITH m AS (
  SELECT column1 PERIOD, column2::DATE MDATE, column3::DATE WSTART, column4::DATE RMONTH
  FROM VALUES ('W47','2026-11-22','2026-10-26','2026-11-01'),('W48','2026-11-29','2026-11-02','2026-11-01'),
              ('Oct','2026-10-31','2026-10-01','2026-10-01'),('Nov','2026-11-30','2026-11-01','2026-11-01')
), seats AS (
  SELECT REPORTING_MONTH, ACCOUNT_ID,
         SUM(IFF(SKU IN ('RX-4001','RX-CRM-4035'), QUANTITY, 0)) SEATS,
         BOOLOR_AGG(SKU = 'RX-2000') PHENOM_HIRE
  FROM OMNI_PROD.REVENUE.PRODUCT_RENEWAL_ACV_MONTHLY
  WHERE RENEWAL_ACV > 0 AND REPORTING_MONTH IN ('2026-10-01','2026-11-01')
  GROUP BY 1, 2
), live AS (   -- all accounts with CRM bought; LIVE flag computed below
  SELECT m.PERIOD, m.MDATE, a.ACCOUNT_ID, a.REFNUM, s.SEATS, s.PHENOM_HIRE, COALESCE(hd.TIER, a.TIER) TIER, fu.FIRST_ACTIVE_DATE
  FROM m
  JOIN seats s ON s.REPORTING_MONTH = m.RMONTH AND s.SEATS > 0
  JOIN OMNI_PROD.CORE.ACCOUNTS a ON a.ACCOUNT_ID = s.ACCOUNT_ID AND a.ACCOUNT_STATUS = 'Customer' AND a.REFNUM IS NOT NULL
  LEFT JOIN OMNI_PROD.CORE.ACCOUNT_HISTORY_DAILY hd ON hd.ACCOUNT_ID = a.ACCOUNT_ID AND hd.SNAPSHOT_DATE = m.MDATE
  LEFT JOIN "USER$<YOU>".PUBLIC.RX04_FIRST_USE fu ON fu.ACCOUNT_ID = a.ACCOUNT_ID
), anyact AS (  -- accounts missing from the pre-calculated table but seen in this pull
  SELECT DISTINCT m.PERIOD, d.REFNUM FROM "USER$<YOU>".PUBLIC.RX04_ACTIVE_DAILY d JOIN m ON d.DAY <= m.MDATE
), ht AS (
  SELECT h.PERIOD, h.REFNUM, h.EMAIL, COALESCE(p.MAPPED_LICENSED, FALSE) REG
  FROM "USER$<YOU>".PUBLIC.RX04_HT h
  LEFT JOIN "USER$<YOU>".PUBLIC.RX04_PROF p ON p.EMAIL = h.EMAIL
), act AS (
  SELECT DISTINCT m.PERIOD, d.EMAIL
  FROM "USER$<YOU>".PUBLIC.RX04_ACTIVE_DAILY d JOIN m ON d.DAY BETWEEN m.WSTART AND m.MDATE
), r AS (
  SELECT ht.PERIOD, ht.REFNUM,
         COUNT(DISTINCT ht.EMAIL) HT_RECRUITERS,
         COUNT(DISTINCT IFF(ht.REG, ht.EMAIL, NULL)) REGISTERED,
         COUNT(DISTINCT IFF(ht.REG AND act.EMAIL IS NOT NULL, ht.EMAIL, NULL)) ACTIVE
  FROM ht LEFT JOIN act ON act.PERIOD = ht.PERIOD AND act.EMAIL = ht.EMAIL
  GROUP BY 1, 2
), oj AS (
  SELECT PERIOD, REFNUM, COUNT(*) OPEN_JOBS FROM "USER$<YOU>".PUBLIC.RX04_OPEN_JOBS GROUP BY 1, 2
)
SELECT l.PERIOD, l.ACCOUNT_ID, l.TIER, IFF(l.PHENOM_HIRE, 'Phenom Hire', 'Phenom x ATS') CUSTOMER_TYPE, l.SEATS,
       (COALESCE(l.FIRST_ACTIVE_DATE <= l.MDATE, FALSE) OR aa.REFNUM IS NOT NULL OR COALESCE(r.ACTIVE, 0) > 0) AS LIVE,
       COALESCE(oj.OPEN_JOBS, 0) OPEN_JOBS, COALESCE(r.HT_RECRUITERS, 0) HT_RECRUITERS,
       COALESCE(r.REGISTERED, 0) REGISTERED, COALESCE(r.ACTIVE, 0) ACTIVE
FROM live l
LEFT JOIN r  ON r.PERIOD = l.PERIOD AND r.REFNUM = l.REFNUM
LEFT JOIN oj ON oj.PERIOD = l.PERIOD AND oj.REFNUM = l.REFNUM
LEFT JOIN anyact aa ON aa.PERIOD = l.PERIOD AND aa.REFNUM = l.REFNUM;

-- 6. Slide numbers (All, then GROUP BY CUSTOMER_TYPE and TIER the same way; percentages ÷ live).
SELECT PERIOD,
       COUNT(*)                                                  AS accounts_with_crm_bought,
       COUNT_IF(LIVE)                                            AS live_accounts,
       COUNT_IF(ACTIVE >= 1)                                     AS active_accounts,
       COUNT_IF(REGISTERED > 0 AND ACTIVE >= 0.5 * REGISTERED)   AS broadly_adopted,
       SUM(HT_RECRUITERS) AS hiring_team_recruiters, SUM(REGISTERED) AS registered,
       SUM(ACTIVE) AS active_recruiters, SUM(SEATS) AS seats
FROM "USER$<YOU>".PUBLIC.RX04_ACCT
GROUP BY 1;
