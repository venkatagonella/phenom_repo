-- Data: page_views = CID.KPI_SCHEMA.RX_MBR_PROFILE_PAGE_VIEWS (user_email = email), loaded by pipeline/load_profile.py
-- from ../../profile_page_views.sql; data.json is written by ../../profile_refresh.py (pipeline/README.md).
-- Profile Usage (slide 09) — US only. Live, approximate: data.json uses account-level active users (see slide.md); this is the exact person-level version.
-- Base: ../../profile_page_views.sql (rows = page_views) + the active users of slide 05 (active_users: email, refnum, period).
--
-- Profile usage   = active users who opened ≥1 profile in the period ÷ active users (same active users as slide 05:
--                   ≥1 business action in the period; opening a profile alone does not make someone active).
-- Acting on profiles = profile users with ≥1 meaningful action during a profile page view ÷ profile users
--                   (the slide 08 flag; an action from a list or in bulk does not count).
-- People are unique per period, so weeks and months are separate runs (a month is not the sum of its weeks).
-- Persona / hiring managers: from the CRM role, as on slide 05.

WITH profile_users AS (
  SELECT email, refnum, MAX(acted) AS acted_on_profile
  FROM page_views
  WHERE view_ts >= :period_start AND view_ts < :period_end
  GROUP BY 1, 2
)
SELECT
  COUNT(*)                                                         AS active_users,
  COUNT(p.email)                                                   AS profile_users,
  ROUND(100.0 * COUNT(p.email) / NULLIF(COUNT(*), 0), 1)           AS profile_usage_pct,
  COUNT_IF(p.acted_on_profile = 1)                                 AS acting_users,
  ROUND(100.0 * COUNT_IF(p.acted_on_profile = 1) / NULLIF(COUNT(p.email), 0), 1) AS acting_pct
FROM active_users a
LEFT JOIN profile_users p ON p.email = a.email AND p.refnum = a.refnum
WHERE a.period_start = :period_start;
