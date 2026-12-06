-- Data: page_views = CID.KPI_SCHEMA.RX_MBR_PROFILE_PAGE_VIEWS (user_email = email), loaded by pipeline/load_profile.py
-- from ../../profile_page_views.sql; data.json is written by ../../profile_refresh.py (pipeline/README.md).
-- Profile Action Rate (slide 08) — US only
-- Base: ../../profile_page_views.sql, one day per statement; its rows are page_views below.
-- Definition: slide.md → Data source panel. Rate = page views with ≥1 meaningful action in the same page view ÷ page views.
--
-- Validated week 16–22 Nov 2026 (US, 297 accounts, 8,651 recruiters): 518.5K page views, 29.9% with an action
--   (full profile 33.4%, side panel 12.9%). Hiring status change 20.4%, 1:1 SMS 4.8%, interview invite 4.5%,
--   1:1 email 3.4%, recruiter-initiated apply 1.1%, forward 0.7%, screening invite 0.6%.
--
-- data.json mapping (per month; this year and last year):
--   headline                  ← acted_pct (full profile + side panel)
--   table "Profile views and actions" ← views_k, acted_k, acted_pct, one row per action (pct of views; rows overlap)
--   secondary table           ← acted_pct by view_kind

SELECT
  DATE_TRUNC('month', view_ts::DATE)             AS month,
  ROUND(COUNT(*) / 1000.0, 1)                    AS views_k,
  ROUND(SUM(acted) / 1000.0, 1)                  AS acted_k,
  ROUND(100.0 * SUM(acted) / COUNT(*), 1)        AS acted_pct,
  ROUND(100.0 * SUM(a_status) / COUNT(*), 1)     AS status_pct,
  ROUND(100.0 * SUM(a_apply) / COUNT(*), 1)      AS apply_pct,
  ROUND(100.0 * SUM(a_forward) / COUNT(*), 1)    AS forward_pct,
  ROUND(100.0 * SUM(a_email) / COUNT(*), 1)      AS email_pct,
  ROUND(100.0 * SUM(a_sms) / COUNT(*), 1)        AS sms_pct,
  ROUND(100.0 * SUM(a_screening) / COUNT(*), 1)  AS screening_pct,
  ROUND(100.0 * SUM(a_interview) / COUNT(*), 1)  AS interview_pct,
  ROUND(100.0 * SUM(IFF(view_kind = 'Full profile', acted, 0)) / NULLIF(COUNT_IF(view_kind = 'Full profile'), 0), 1) AS full_profile_pct,
  ROUND(100.0 * SUM(IFF(view_kind = 'Side panel', acted, 0)) / NULLIF(COUNT_IF(view_kind = 'Side panel'), 0), 1)     AS side_panel_pct
FROM page_views
GROUP BY 1
ORDER BY 1;

-- Breakdown tables (per month). Bands are fixed so months compare.
-- 1. By how long the page was open: short views are click-throughs (week 16–22 Nov: 23% under 5 s, 0.4% acted).
SELECT DATE_TRUNC('month', view_ts::DATE) AS month,
  CASE WHEN page_seconds < 5 THEN '1 under 5 s' WHEN page_seconds < 30 THEN '2 5–30 s'
       WHEN page_seconds < 120 THEN '3 30 s–2 min' WHEN page_seconds < 600 THEN '4 2–10 min' ELSE '5 10 min or more' END AS band,
  COUNT(*) AS views, ROUND(100.0 * SUM(acted) / COUNT(*), 1) AS acted_pct
FROM page_views GROUP BY 1, 2 ORDER BY 1, 2;

-- 2. By how many profiles the recruiter opened that day (a working-style proxy until personas come from CRM roles).
SELECT DATE_TRUNC('month', p.view_ts::DATE) AS month,
  CASE WHEN d.n < 20 THEN '1 under 20 a day' WHEN d.n < 100 THEN '2 20–99 a day'
       WHEN d.n < 300 THEN '3 100–299 a day' ELSE '4 300 or more a day' END AS band,
  COUNT(*) AS views, COUNT(DISTINCT p.email) AS recruiters, ROUND(100.0 * SUM(p.acted) / COUNT(*), 1) AS acted_pct
FROM page_views p
JOIN (SELECT email, day, COUNT(*) AS n FROM page_views GROUP BY 1, 2) d ON d.email = p.email AND d.day = p.day
GROUP BY 1, 2 ORDER BY 1, 2;

-- 3. Spread across accounts (accounts with ≥200 views in the month): week 16–22 Nov p25 21.0%, median 29.9%, p75 41.7%.
SELECT month, COUNT(*) AS accounts,
  ROUND(100 * PERCENTILE_CONT(0.25) WITHIN GROUP (ORDER BY rate), 1) AS p25_pct,
  ROUND(100 * MEDIAN(rate), 1) AS median_pct,
  ROUND(100 * PERCENTILE_CONT(0.75) WITHIN GROUP (ORDER BY rate), 1) AS p75_pct
FROM (SELECT DATE_TRUNC('month', view_ts::DATE) AS month, refnum, SUM(acted) / COUNT(*) AS rate
      FROM page_views GROUP BY 1, 2 HAVING COUNT(*) >= 200)
GROUP BY 1 ORDER BY 1;
