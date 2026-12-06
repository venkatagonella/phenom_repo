-- Data: the shared Snowflake tables (pipeline/README.md). In the queries below
--   actions   = CID.KPI_SCHEMA.RX_MBR_NS_ACTIONS   (columns: day, refnum, job_id, user_email AS email, candidates_moved, c_*)
--   open_jobs = CID.KPI_SCHEMA.RX_MBR_NS_OPEN_JOBS (period_end, refnum, job_id, applications_4w, registered_email)
-- Run them on those tables, or on the local copies pipeline/download.py writes (same names). data.json is written by
-- ../../north_star_refresh.py, which implements exactly these windows.
-- North Star — Impact (slide 03): active open jobs
-- Same bases as slide 02 (one pull feeds both):
--   actions   ← ../../north_star_actions.sql (one statement per month)
--   open_jobs ← ../../north_star_open_jobs.sql (one run per period end)
-- Open job        = ≥5 applications in the 4 weeks ending on the measurement date (same as every slide).
-- Active open job = open job with ≥1 candidate moved by a person in Phenom in the period (any person, not only the
--                   hiring team; rows without a resolved email count too).
-- Period          = the week alone (Mon–Sun) for weekly points, the calendar month for monthly points (decided
--                   2026-12-05: no trailing window). A month gives a job four times as long, so weekly values sit
--                   lower; the slide's subheadline and table note say so.
--
-- Parameters per point: :period_end, :period_start (Monday of the week, or the first of the month).

WITH jobs AS (
  SELECT DISTINCT refnum, job_id FROM open_jobs WHERE period_end = :period_end
),
worked AS (
  SELECT refnum, job_id,
         MAX(IFF(c_status > 0, 1, 0))                                   AS any_status,
         MAX(IFF(c_reject > 0, 1, 0))                                   AS any_reject,
         MAX(IFF(c_interview > 0 OR c_screening_invite > 0, 1, 0))      AS any_invite,
         MAX(IFF(c_screening_eval > 0, 1, 0))                           AS any_eval
  FROM actions
  WHERE day BETWEEN :period_start AND :period_end AND candidates_moved > 0
  GROUP BY 1, 2
)
SELECT
  :period_end                                                    AS period_end,
  ROUND(COUNT(*) / 1000.0, 1)                                    AS open_jobs_k,     -- "Open jobs (K)"
  ROUND(COUNT(w.job_id) / 1000.0, 1)                             AS active_k,        -- "Active (K)"
  ROUND(100.0 * COUNT(w.job_id) / COUNT(*), 1)                   AS active_pct,      -- "Active (%)", headline
  ROUND(100.0 * COALESCE(SUM(w.any_status), 0) / COUNT(*), 1)    AS status_pct,      -- "— status change (%)"
  ROUND(100.0 * COALESCE(SUM(w.any_reject), 0) / COUNT(*), 1)    AS reject_pct,      -- "— reject (%)"
  ROUND(100.0 * COALESCE(SUM(w.any_invite), 0) / COUNT(*), 1)    AS invite_pct,      -- "— invite (%)"
  ROUND(100.0 * COALESCE(SUM(w.any_eval), 0) / COUNT(*), 1)      AS evaluation_pct   -- "— evaluation (%)"
FROM jobs j
LEFT JOIN worked w ON w.refnum = j.refnum AND w.job_id = j.job_id;
-- Customer type and industry rows: join refnum to OMNI_PROD (definitions.md §2, §6) and group the same SELECT.
