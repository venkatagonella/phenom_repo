-- Data: page_views = CID.KPI_SCHEMA.RX_MBR_PROFILE_PAGE_VIEWS (user_email = email), loaded by pipeline/load_profile.py
-- from ../../profile_page_views.sql; data.json is written by ../../profile_refresh.py (pipeline/README.md).
-- Profile Effort — Top 5 Actions (slide 10) — US only. The headline is now median seconds to the first top-5 action
-- (slide.md); profile_refresh.py slide10() implements it. The clicks query below is the reference table.
-- Base: ../../profile_page_views.sql (rows = page_views).
--
-- Effort = clicks from opening the profile to the first meaningful action in the same page view.
-- Clicks exclude system telemetry, page loads and the events the page fires on its own (list in the base query;
-- review it before this slide goes live). Headline = average over page views with an action, weighted by volume.
-- Week 16–22 Nov 2026 first read (one day, 18 Nov): median 3 clicks, mean 7.9, median 37 seconds to the action.
--
-- data.json mapping: headline ← avg_clicks; table rows ← per first_action (actions, avg_clicks, median_seconds).

SELECT
  DATE_TRUNC('month', view_ts::DATE)          AS month,
  first_action,
  COUNT(*)                                    AS actions,
  ROUND(AVG(clicks_to_action), 1)             AS avg_clicks,
  MEDIAN(clicks_to_action)                    AS median_clicks,
  MEDIAN(seconds_to_action)                   AS median_seconds
FROM page_views
WHERE acted = 1
GROUP BY GROUPING SETS ((1, 2), (1))
ORDER BY 1, 3 DESC;
