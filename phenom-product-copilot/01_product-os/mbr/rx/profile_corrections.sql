-- Profile corrections — shared base for slide 11. Replace {DAY} (first day) and {NEXT_DAY} (day after the last day).
-- One row per day × account × candidate × person × source. Loaded into CID.KPI_SCHEMA.RX_MBR_PROFILE_EDITS, one
-- month per run (the activity table is unclustered, so a month costs about as much as a day).
--
-- Correction = a hand edit of a candidate's profile fields by a named person (definition 2026-12-05):
--   source 'profile_edit'     RB_RECRUITER_ACTIVITY PROFILE_EDIT / CRM_EDIT_CANDIDATE (saved edit, all regions)
--   source 'work_experience'  FACT_CRM_OVERALL_ACTIONS 'Feature work experience edit' / 'Save edited work experience
--                             fields' (clickstream, US only, the only field that has its own event)
-- Which field was edited is not recorded (ACTION_VALUE is empty on PROFILE_EDIT; the clickstream "Save Candidate Edit
-- Profile" has no candidate), so the four-core-field rule cannot be applied yet. Work experience is the one field
-- that can be told apart.
-- Not counted: ATS sync (SYSTEM), automations, fastTrack, implicit rows, duplicate merges, notes, tags, skills,
-- Phenom staff. The slide joins these rows to the profile page views (same account and candidate, same period).

SELECT TO_DATE(a.CREATED_DATE) AS day, a.REFNUM AS refnum, a.CANDIDATE_ID AS candidate_id,
  LOWER(TRIM(a.RECRUITER_EMAIL)) AS user_email, 'profile_edit' AS source, COUNT(*) AS edits
FROM CID.RAW_SCHEMA.RB_RECRUITER_ACTIVITY a
WHERE a.CREATED_DATE >= '{DAY}' AND a.CREATED_DATE < '{NEXT_DAY}'
  AND a.ACTION_TYPE IN ('PROFILE_EDIT', 'CRM_EDIT_CANDIDATE')
  AND a.CANDIDATE_ID IS NOT NULL
  AND COALESCE(a.RECRUITER_NAME, '') <> 'SYSTEM'
  AND LOWER(COALESCE(a.RECRUITER_NAME, '')) <> 'automation'
  AND LOWER(COALESCE(a.REQUEST_SOURCE, '')) NOT IN ('automation', 'fasttrack')
  AND NOT COALESCE(a.IMPLICIT, FALSE)
  AND COALESCE(a.RECRUITER_EMAIL, '') NOT ILIKE '%phenom%'
GROUP BY 1, 2, 3, 4
UNION ALL
SELECT TO_DATE(f.EVENT_DATETIME), f.REFNUM, f.CANDIDATE_ID, LOWER(TRIM(f.RECRUITER_EMAIL)), 'work_experience', COUNT(*)
FROM CID.RAW_SCHEMA.FACT_CRM_OVERALL_ACTIONS f
WHERE f.EVENT_DATETIME >= '{DAY}' AND f.EVENT_DATETIME < '{NEXT_DAY}'
  AND f.SOURCE = 'PSON_EVENTS' AND f.REGION_SKEY = 1
  AND f.RECRUITER_FEATURE = 'Feature work experience edit'
  AND f.RECRUITER_FEATURE_ACTION = 'Save edited work experience fields'
  AND f.CANDIDATE_ID IS NOT NULL
  AND f.RECRUITER_EMAIL IS NOT NULL AND f.RECRUITER_EMAIL NOT ILIKE '%phenom%'
GROUP BY 1, 2, 3, 4
