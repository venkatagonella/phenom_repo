-- Data: the shared Snowflake tables (pipeline/README.md). In the queries below
--   actions   = CID.KPI_SCHEMA.RX_MBR_NS_ACTIONS   (columns: day, refnum, job_id, user_email AS email, candidates_moved, c_*)
--   open_jobs = CID.KPI_SCHEMA.RX_MBR_NS_OPEN_JOBS (period_end, refnum, job_id, applications_4w, registered_email)
-- Run them on those tables, or on the local copies pipeline/download.py writes (same names). data.json is written by
-- ../../north_star_refresh.py, which implements exactly these windows.
-- North Star — Adoption (slide 02): recruiters working their jobs
-- Bases (one pull feeds slides 02 and 03):
--   actions   ← ../../north_star_actions.sql, one statement per month   (day, refnum, job_id, email, candidates_moved, c_*)
--   open_jobs ← ../../north_star_open_jobs.sql, one run per period end (period_end, refnum, job_id, registered_email)
-- Definition: slide.md → Data source panel and definitions.md.
--   Registered recruiter = Recruiter or Sourcer on the hiring team of ≥1 open job with a CRM-licensed role (email match).
--   Working recruiter    = registered recruiter with ≥25 candidates moved on their own open jobs in the threshold window.
--   Threshold window     = trailing 4 weeks ending on the Sunday for weekly points, the calendar month for monthly points.
--   Person               = account × lower-cased email.
-- November 2026 check (local pull, 2026-12-05): 19,801 registered · ≥25: 36.2% · ≥1: 53.6% · ≥8 active days: 31.5%.
--   Nikhil's logic on the same data: 15,439 registered, 29.9% (account + email match, 2 actions, raw rows).
--
-- Parameters per point: :period_end, :window_start (period_end − 27 days for weeks, first of the month for months).

WITH registered AS (
  SELECT DISTINCT refnum, job_id, registered_email AS email
  FROM open_jobs
  WHERE period_end = :period_end AND registered_email IS NOT NULL
),
person AS (
  SELECT r.refnum, r.email,
         COALESCE(SUM(a.candidates_moved), 0)                    AS candidates_moved,
         COUNT(DISTINCT IFF(a.candidates_moved > 0, a.day, NULL)) AS active_days
  FROM registered r
  LEFT JOIN actions a
    ON a.refnum = r.refnum AND a.job_id = r.job_id AND a.email = r.email
   AND a.day BETWEEN :window_start AND :period_end
  GROUP BY 1, 2
)
SELECT
  :period_end                                                        AS period_end,
  COUNT(*)                                                           AS registered,
  COUNT_IF(candidates_moved >= 25)                                   AS working,
  ROUND(100.0 * COUNT_IF(candidates_moved >= 25) / COUNT(*), 1)      AS working_pct,   -- headline
  -- breakdown table "How much registered recruiters work their jobs" (% of registered)
  ROUND(100.0 * COUNT_IF(candidates_moved >= 1)  / COUNT(*), 1)      AS pct_1,
  ROUND(100.0 * COUNT_IF(candidates_moved >= 5)  / COUNT(*), 1)      AS pct_5,
  ROUND(100.0 * COUNT_IF(candidates_moved >= 10) / COUNT(*), 1)      AS pct_10,
  ROUND(100.0 * COUNT_IF(candidates_moved >= 25) / COUNT(*), 1)      AS pct_25,
  ROUND(100.0 * COUNT_IF(candidates_moved >= 50) / COUNT(*), 1)      AS pct_50,
  ROUND(100.0 * COUNT_IF(active_days >= 8)       / COUNT(*), 1)      AS pct_8_active_days
FROM person;
-- Customer type and industry rows: join refnum to OMNI_PROD (definitions.md §2, §6) and group the same SELECT.
