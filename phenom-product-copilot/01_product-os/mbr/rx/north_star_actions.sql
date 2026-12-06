-- Daily activity base for slides 02 and 03 (North Star) and 15 (status changes in Phenom)
-- One run per date range: replace {DAY} (first day) and {NEXT_DAY} (day after the last day), YYYY-MM-DD. Every row
-- carries its day, so one run can cover a day or a whole month (a month is much cheaper than 30 single days: the
-- activity table is unclustered, so each run scans most of it). Two kinds of rows come back (row_type):
--
-- row_type = 'action'  one row per day × account × job × person, for slides 02 and 03
--   Key actions (lean v1, decided 2026-12-05), made by a person in Phenom on a job:
--     RB_RECRUITER_ACTIVITY  CHANGEDJOBSTATUS (hiring status change), REJECTEDPROFILE (reject),
--                            JOBAPPLIEDBYRECRUITER (recruiter-initiated apply), SCHEDULEDINTERVIEW (interview request sent)
--     RB_VIDEO_SCREENS       screening invite sent by a recruiter (ORIGINATOR = 'recruiter'; automation and hiring managers out)
--     RB_VIDEO_ASSESSMENT_EVALUATE_INFO  screening evaluation made in the CRM (ORIGINATOR = 'crm'; hiring managers out)
--   Not counted: interview status updates (candidate or system), the job activity table, notes, email, SMS, tags,
--     ATS sync (RECRUITER_NAME = 'SYSTEM'), automations, implicit rows.
--   candidates_moved = distinct candidates per account × job × person × day across the six actions.
--   Person = lower-cased email; rows without an email get it from the user profile via the user ID. Rows whose person
--     cannot be resolved keep email = NULL: they still count for slide 03 (the job was worked), not for slide 02.
--
-- row_type = 'status'  one row per day × account, for slide 15 (decided 2026-12-05)
--   Counts hiring status changes on applications (on a job). The first status a new application gets
--   (previous status empty or a Lead status, e.g. "Lead > Applicant", "Lead > Not Reviewed") is ignored completely.
--   s_synced      CHANGEDJOBSTATUS with RECRUITER_NAME = 'SYSTEM' (ATS sync), minus hiring-manager changes logged as SYSTEM
--   s_automation  CHANGEDJOBSTATUS by an automation (REQUEST_SOURCE or actor 'automation')
--   s_manual      CHANGEDJOBSTATUS by a person, not part of a bulk action
--   s_bulk        CHANGEDJOBSTATUS by a person who changed ≥5 applications in the same minute (no bulk flag exists on the row)
--   s_reject      REJECTEDPROFILE by a person (rejects are logged as their own event, not as a status change)
--   s_hm          status changes by hiring managers in the Hiring Manager solution (RB_HRM_ACTIVITIES_OF,
--                 CHANGE_CANDIDATE_JOB_STATUS, SOURCE = 'HRM') that are not already in the activity table as a person or
--                 automation change (same account, job and candidate within 2 minutes)
--   Made in Phenom = s_automation + s_manual + s_bulk + s_reject + s_hm. All changes = Made in Phenom + s_synced.

WITH uid_email AS (
  SELECT RECRUITER_USER_ID AS uid, ANY_VALUE(LOWER(TRIM(EMAIL))) AS email
  FROM CID.RAW_SCHEMA.RB_CRM_USER_PROFILE
  WHERE RECRUITER_USER_ID IS NOT NULL AND EMAIL IS NOT NULL
  GROUP BY 1
),
ra_all AS (
  SELECT r.REFNUM AS refnum, r.JOB_ID AS job_id, r.CANDIDATE_ID AS candidate_id, r.CREATED_DATE AS ts,
    LOWER(TRIM(r.RECRUITER_EMAIL)) AS email, r.RECRUITER_USER_ID AS uid, r.ACTION_TYPE AS action_type,
    CASE WHEN COALESCE(r.RECRUITER_NAME, '') = 'SYSTEM' THEN 'system'
         WHEN LOWER(COALESCE(r.REQUEST_SOURCE, '')) = 'automation' OR LOWER(COALESCE(r.RECRUITER_NAME, '')) = 'automation' THEN 'automation'
         WHEN COALESCE(r.IMPLICIT, FALSE) THEN 'implicit'
         ELSE 'person' END AS actor,
    IFF(COALESCE(r.PREVIOUS_STATUS, '') = '' OR r.PREVIOUS_STATUS ILIKE 'Lead%', 1, 0) AS is_initial,
    TO_DATE(r.CREATED_DATE) AS day
  FROM CID.RAW_SCHEMA.RB_RECRUITER_ACTIVITY r
  WHERE r.CREATED_DATE >= '{DAY}' AND r.CREATED_DATE < '{NEXT_DAY}'
    AND r.ACTION_TYPE IN ('CHANGEDJOBSTATUS', 'REJECTEDPROFILE', 'JOBAPPLIEDBYRECRUITER', 'SCHEDULEDINTERVIEW')
    AND r.JOB_ID IS NOT NULL
),

-- ── slides 02 and 03: key actions per account × job × person ───────────────
ra AS (
  SELECT refnum, job_id, email, uid, candidate_id,
    CASE action_type WHEN 'CHANGEDJOBSTATUS' THEN 'status' WHEN 'REJECTEDPROFILE' THEN 'reject'
                     WHEN 'JOBAPPLIEDBYRECRUITER' THEN 'apply' WHEN 'SCHEDULEDINTERVIEW' THEN 'interview' END AS action,
    day
  FROM ra_all
  WHERE actor = 'person'
),
screening AS (
  SELECT s.REFNUM, s.INTERVIEWDETAILS_ENTITYVALUE, LOWER(TRIM(s.RECRUITERDETAILS_RECRUITEREMAIL)), s.RECRUITERDETAILS_RECRUITERUSERID,
    s.VIDEOSCREENCANDIDATE_CANDIDATEID, 'screening_invite', TO_DATE(s.DATE_CREATED)
  FROM CID.RAW_SCHEMA.RB_VIDEO_SCREENS s
  WHERE s.DATE_CREATED >= '{DAY}' AND s.DATE_CREATED < '{NEXT_DAY}'
    AND s.ORIGINATOR = 'recruiter' AND s.INTERVIEWDETAILS_ENTITYVALUE IS NOT NULL
  UNION ALL
  SELECT e.REFNUM, s.INTERVIEWDETAILS_ENTITYVALUE, NULL, e.RECRUITER_USER_ID, s.VIDEOSCREENCANDIDATE_CANDIDATEID, 'screening_eval', TO_DATE(e.EVALUATED_DATE)
  FROM CID.RAW_SCHEMA.RB_VIDEO_ASSESSMENT_EVALUATE_INFO e
  JOIN CID.RAW_SCHEMA.RB_VIDEO_SCREENS s ON s.VIDEO_SCREEN_ID = e.VIDEO_SCREEN_ID AND s.REFNUM = e.REFNUM
  WHERE e.EVALUATED_DATE >= '{DAY}' AND e.EVALUATED_DATE < '{NEXT_DAY}'
    AND e.ORIGINATOR = 'crm' AND s.INTERVIEWDETAILS_ENTITYVALUE IS NOT NULL
),
acts AS (
  SELECT a.refnum, a.job_id, COALESCE(NULLIF(a.email, ''), u.email) AS email, a.candidate_id, a.action, a.day
  FROM (SELECT * FROM ra UNION ALL SELECT * FROM screening) a
  LEFT JOIN uid_email u ON u.uid = a.uid AND NULLIF(a.email, '') IS NULL
  WHERE COALESCE(NULLIF(a.email, ''), u.email, '') NOT ILIKE '%phenom%'
),
action_rows AS (
  SELECT day, refnum, job_id, email,
    COUNT(DISTINCT candidate_id)                                          AS candidates_moved,
    COUNT(DISTINCT IFF(action = 'status', candidate_id, NULL))            AS c_status,
    COUNT(DISTINCT IFF(action = 'reject', candidate_id, NULL))            AS c_reject,
    COUNT(DISTINCT IFF(action = 'apply', candidate_id, NULL))             AS c_apply,
    COUNT(DISTINCT IFF(action = 'interview', candidate_id, NULL))         AS c_interview,
    COUNT(DISTINCT IFF(action = 'screening_invite', candidate_id, NULL))  AS c_screening_invite,
    COUNT(DISTINCT IFF(action = 'screening_eval', candidate_id, NULL))    AS c_screening_eval,
    COUNT(*)                                                              AS raw_rows
  FROM acts
  GROUP BY 1, 2, 3, 4
),

-- ── slide 15: hiring status changes per account ────────────────────────────
sc AS (
  SELECT ra_all.*,
    COUNT(*) OVER (PARTITION BY refnum, COALESCE(email, uid), DATE_TRUNC('minute', ts)) AS same_minute
  FROM ra_all
  WHERE is_initial = 0 AND actor <> 'implicit'
    AND (action_type = 'CHANGEDJOBSTATUS' OR (action_type = 'REJECTEDPROFILE' AND actor = 'person'))
),
hm AS (
  SELECT h.REFNUM AS refnum, h.JOB_ID AS job_id, h.USER_ID AS candidate_id, h.CREATED_DATE AS ts, TO_DATE(h.CREATED_DATE) AS day,
    MAX(IFF(s.actor IN ('person', 'automation'), 1, 0)) AS in_activity,
    MAX(IFF(s.actor = 'system', 1, 0)) AS as_system
  FROM CID.RAW_SCHEMA.RB_HRM_ACTIVITIES_OF h
  LEFT JOIN sc s ON s.action_type = 'CHANGEDJOBSTATUS' AND s.refnum = h.REFNUM AND s.job_id = h.JOB_ID
   AND s.candidate_id = h.USER_ID AND ABS(DATEDIFF('second', s.ts, h.CREATED_DATE)) <= 120
  WHERE h.CREATED_DATE >= '{DAY}' AND h.CREATED_DATE < '{NEXT_DAY}'
    AND h.ACTION_TYPE = 'CHANGE_CANDIDATE_JOB_STATUS' AND h.SOURCE = 'HRM'
  GROUP BY 1, 2, 3, 4, 5
),
status_rows AS (
  SELECT day, refnum,
    SUM(s_synced) - SUM(hm_as_system) AS s_synced, SUM(s_automation) AS s_automation, SUM(s_manual) AS s_manual,
    SUM(s_bulk) AS s_bulk, SUM(s_reject) AS s_reject, SUM(s_hm) AS s_hm
  FROM (
    SELECT day, refnum,
      COUNT_IF(action_type = 'CHANGEDJOBSTATUS' AND actor = 'system')                        AS s_synced,
      COUNT_IF(action_type = 'CHANGEDJOBSTATUS' AND actor = 'automation')                    AS s_automation,
      COUNT_IF(action_type = 'CHANGEDJOBSTATUS' AND actor = 'person' AND same_minute < 5)    AS s_manual,
      COUNT_IF(action_type = 'CHANGEDJOBSTATUS' AND actor = 'person' AND same_minute >= 5)   AS s_bulk,
      COUNT_IF(action_type = 'REJECTEDPROFILE')                                              AS s_reject,
      0 AS s_hm, 0 AS hm_as_system
    FROM sc GROUP BY 1, 2
    UNION ALL
    SELECT day, refnum, 0, 0, 0, 0, 0, COUNT_IF(in_activity = 0), COUNT_IF(in_activity = 0 AND as_system = 1)
    FROM hm GROUP BY 1, 2
  )
  GROUP BY 1, 2
)

SELECT 'action' AS row_type, day, refnum, job_id, email,
  candidates_moved, c_status, c_reject, c_apply, c_interview, c_screening_invite, c_screening_eval, raw_rows,
  NULL AS s_synced, NULL AS s_automation, NULL AS s_manual, NULL AS s_bulk, NULL AS s_reject, NULL AS s_hm
FROM action_rows
UNION ALL
SELECT 'status', day, refnum, NULL, NULL,
  NULL, NULL, NULL, NULL, NULL, NULL, NULL, NULL,
  s_synced, s_automation, s_manual, s_bulk, s_reject, s_hm
FROM status_rows
