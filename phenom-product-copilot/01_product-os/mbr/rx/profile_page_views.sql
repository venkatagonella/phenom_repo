-- Profile page views — shared base for slides 08 (action rate), 09 (usage) and 10 (effort)
-- One row per profile page view, US customers only, one day per run. Replace {DAY} (YYYY-MM-DD) and {NEXT_DAY}.
--
-- Source: CID.RAW_SCHEMA.FACT_CRM_OVERALL_ACTIONS (REGION_SKEY = 1 = US; SOURCE = 'PSON_EVENTS' = clickstream).
-- It is the only table where a profile view carries the candidate, so the whole slide comes from it. No other joins
-- (the activity table and video screens are not needed: every action below is a profile-page event here).
--
-- Page view
--   starts  at a profile view (ACTION_TYPE = 'profile_viewed'): the full profile ('Profile Viewed') or the side panel
--           ('Open lead detail panel'); view_kind says which. Repeated view events of the same candidate in a row
--           (the page fires several) stay one page view.
--   ends    at the first later event that carries another candidate (another profile, an action on someone else),
--           after 30 minutes without any event, or at the end of the session.
-- Action taken = ≥1 meaningful action inside the page view. Actions with a candidate must be on the viewed candidate;
--   actions without one (interview invite, some forwards) count because they happen on that page.
--   Hiring status change      ACTION_TYPE = 'hiring_status_change'  (bulk status change from a list is not counted)
--   Recruiter-initiated apply ACTION_TYPE = 'assigned_to_job'
--   Forward profile           ACTION_TYPE = 'profile_forward'
--   1:1 email                 ACTION_TYPE = 'emails_sent'
--   1:1 SMS                   'Send SMS' / 'Send SMS Reply' from the SMS dialog or inbox (not bulk SMS, not campaigns)
--   Screening invite          'OnDemand Video Assessment' / 'Invite to Video Assessment'
--   Interview invite          'Invite For Interview Flow' / 'Click Send Invite'
-- Clicks (slide 10) = events after the view up to and including the first action, without system telemetry,
--   page-load events and the events the page fires on its own when it opens. First cut: review before slide 10 goes live.
-- Customers only (OMNI_PROD.CORE.ACCOUNTS.ACCOUNT_STATUS = 'Customer'). Phenom staff out. Person = lower-cased email.
-- Events of the next day are read only to close page views that run past midnight.

WITH ev AS (
  SELECT
    LOWER(TRIM(f.RECRUITER_EMAIL)) AS email,
    f.REFNUM AS refnum,
    f.PT_SESSION AS session_id,
    f.EVENT_DATETIME AS ts,
    f.CANDIDATE_ID AS candidate_id,
    f.JOB_ID AS job_id,
    IFF(f.ACTION_TYPE = 'profile_viewed' AND f.CANDIDATE_ID IS NOT NULL, 1, 0) AS is_view,
    IFF(f.RECRUITER_FEATURE_ACTION = 'Profile Viewed', 'Full profile', 'Side panel') AS view_kind,
    CASE
      WHEN f.ACTION_TYPE = 'hiring_status_change' AND f.RECRUITER_FEATURE_ACTION = 'Change Hiring Status' THEN 'status'
      WHEN f.ACTION_TYPE = 'assigned_to_job' THEN 'apply'
      WHEN f.ACTION_TYPE = 'profile_forward' THEN 'forward'
      WHEN f.ACTION_TYPE = 'emails_sent' THEN 'email'
      WHEN f.RECRUITER_FEATURE_ACTION IN ('Send SMS', 'Send SMS Reply')
       AND f.RECRUITER_FEATURE IN ('SMS', 'SMS Inbox', 'FEATURE_OMNICHANNEL_INBOX_SMS', 'MESSAGING_EVERYWHERE_SMS') THEN 'sms'
      WHEN f.RECRUITER_FEATURE = 'OnDemand Video Assessment' AND f.RECRUITER_FEATURE_ACTION = 'Invite to Video Assessment' THEN 'screening'
      WHEN f.RECRUITER_FEATURE = 'Invite For Interview Flow' AND f.RECRUITER_FEATURE_ACTION = 'Click Send Invite' THEN 'interview'
    END AS action,
    IFF(
      COALESCE(f.RECRUITER_FEATURE, 'null') IN ('null', '', 'Check and get ODVA cookies', 'Tenant', 'Keycloak initialization time',
        'Checking Installed Extensions', 'On system reboot', 'MFE_RUNTIME_METRIC', 'MFE_FEATURE', 'Page Load Performance',
        'angular-module', 'On system route change triggered', 'AUTH_ALERT_SHOWN', 'IDEALTIME_ABOUT_REACH', 'IDEALTIME_REACHED',
        'MAXTIME_ABOUT_REACH', 'MAXTIME_REACHED', 'MANUAL_RELOGIN_LOGOUT', 'MANUAL_CONTINUE', 'MANUAL_SINGOUT', 'Logout',
        'User requested for refresh token', 'Request Body', 'Converting field value from string to number', 'On Load Hs Sync',
        'LINKEDIN_SYNC_STATUS_API_CALL', 'Api got failed', 'Error Notification', 'Recent Activity', 'Metrics', 'Switch Persona',
        'Discovery', 'Candidate Talent Signal')
      OR f.RECRUITER_FEATURE_ACTION ILIKE '%load%'
      OR f.RECRUITER_FEATURE_ACTION IN ('Candidate Details', 'Change tab to summary', 'Get Matching Skills')
      OR f.ACTION_TYPE = 'profile_viewed', 0, 1) AS is_click
  FROM CID.RAW_SCHEMA.FACT_CRM_OVERALL_ACTIONS f
  JOIN OMNI_PROD.CORE.ACCOUNTS a ON a.REFNUM = f.REFNUM AND a.ACCOUNT_STATUS = 'Customer'
  WHERE f.EVENT_DATETIME >= '{DAY}' AND f.EVENT_DATETIME < DATEADD('hour', 2, '{NEXT_DAY}'::TIMESTAMP_NTZ)
    AND f.REGION_SKEY = 1
    AND f.SOURCE = 'PSON_EVENTS'
    AND f.PT_SESSION IS NOT NULL
    AND f.RECRUITER_EMAIL IS NOT NULL
    AND f.RECRUITER_EMAIL NOT ILIKE '%phenom%'
),
seq AS (
  SELECT ev.*,
    DATEDIFF('second', LAG(ts) OVER (PARTITION BY email, session_id ORDER BY ts), ts) AS gap_s,
    -- candidate of the latest profile view before this event (this one included)
    LAST_VALUE(IFF(is_view = 1, candidate_id, NULL)) IGNORE NULLS
      OVER (PARTITION BY email, session_id ORDER BY ts ROWS BETWEEN UNBOUNDED PRECEDING AND 1 PRECEDING) AS prev_view_cand
  FROM ev
),
starts AS (
  -- A page view starts at a view of a candidate other than the one already open, or after 30 idle minutes.
  SELECT seq.*,
    IFF(is_view = 1 AND (prev_view_cand IS NULL OR prev_view_cand <> candidate_id OR gap_s > 1800), 1, 0) AS is_start
  FROM seq
),
paged AS (
  SELECT starts.*,
    SUM(is_start) OVER (PARTITION BY email, session_id ORDER BY ts ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW) AS page_no
  FROM starts
),
in_page AS (
  SELECT paged.*,
    FIRST_VALUE(candidate_id) OVER (PARTITION BY email, session_id, page_no ORDER BY ts) AS page_cand,
    FIRST_VALUE(ts) OVER (PARTITION BY email, session_id, page_no ORDER BY ts) AS page_ts
  FROM paged
  WHERE page_no > 0
),
broken AS (
  -- The page view ends at the first event on another candidate or after a 30-minute gap.
  SELECT in_page.*,
    MAX(IFF(is_start = 0 AND ((candidate_id IS NOT NULL AND candidate_id <> page_cand) OR gap_s > 1800), 1, 0))
      OVER (PARTITION BY email, session_id, page_no ORDER BY ts ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW) AS left_page
  FROM in_page
),
kept AS (
  SELECT broken.*,
    MIN(IFF(action IS NOT NULL, ts, NULL)) OVER (PARTITION BY email, session_id, page_no) AS first_action_ts
  FROM broken
  WHERE left_page = 0
)
SELECT
  TO_DATE(MIN(page_ts))::STRING AS day,
  ANY_VALUE(refnum) AS refnum,
  email,
  session_id,
  page_no,
  ANY_VALUE(page_cand) AS candidate_id,
  MIN(page_ts) AS view_ts,
  MAX(IFF(is_start = 1, view_kind, NULL)) AS view_kind,
  DATEDIFF('second', MIN(page_ts), MAX(ts)) AS page_seconds,
  IFF(MAX(first_action_ts) IS NOT NULL, 1, 0) AS acted,
  MAX(IFF(action = 'status', 1, 0)) AS a_status,
  MAX(IFF(action = 'apply', 1, 0)) AS a_apply,
  MAX(IFF(action = 'forward', 1, 0)) AS a_forward,
  MAX(IFF(action = 'email', 1, 0)) AS a_email,
  MAX(IFF(action = 'sms', 1, 0)) AS a_sms,
  MAX(IFF(action = 'screening', 1, 0)) AS a_screening,
  MAX(IFF(action = 'interview', 1, 0)) AS a_interview,
  MIN_BY(action, IFF(action IS NOT NULL, ts, NULL)) AS first_action,
  SUM(IFF(is_click = 1 AND ts > page_ts AND ts <= first_action_ts, 1, 0)) AS clicks_to_action,
  DATEDIFF('second', MIN(page_ts), MAX(first_action_ts)) AS seconds_to_action
FROM kept
WHERE (candidate_id IS NULL OR candidate_id = page_cand)
GROUP BY email, session_id, page_no
HAVING MIN(page_ts) < '{NEXT_DAY}'
