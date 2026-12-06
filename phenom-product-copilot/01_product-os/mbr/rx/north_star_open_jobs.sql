-- North Star open jobs and registered recruiters — shared base for slides 02 and 03
-- One row per open job × hiring-team recruiter at one measurement date. Replace {PERIOD_END} (a Sunday for weeks,
-- the last day of the month for months) and {NEXT_DAY} (PERIOD_END + 1 day). About 1–2 min per date on CID.
-- Jobs with no registered recruiter still appear once (email = NULL) so slide 03 has every open job.
--
-- Open job          = ≥5 distinct applications in the 4 weeks ending on PERIOD_END, at a customer account.
-- Hiring-team recruiter = RB_JOBS_HIRING_TEAM ROLE in ('Recruiter', 'Sourcer'), added on or before PERIOD_END, no Phenom staff.
-- Registered        = that person has a CRM-licensed role (ROLE_TO_LICENSE_MAPPING.CRM_LICENSE_FLAG; hiring-manager roles out),
--                     matched on email only (the profile often sits under a sub-tenant account).
-- Customer type, tier and industry are joined later from OMNI_PROD (definitions.md §2).
-- Hiring teams are today's state (Snowflake keeps no history), so older dates are approximate.

WITH cust AS (
  SELECT REFNUM FROM OMNI_PROD.CORE.ACCOUNTS WHERE ACCOUNT_STATUS = 'Customer' AND REFNUM IS NOT NULL
),
open_jobs AS (
  SELECT a.REFNUM AS refnum, a.JOB_ID AS job_id, COUNT(DISTINCT a.APPLICATION_ID) AS applications_4w
  FROM CID.RAW_SCHEMA.RB_APPLICATIONS a
  JOIN cust c ON c.REFNUM = a.REFNUM
  WHERE a.APPLIED_DATE >= DATEADD('day', -27, '{PERIOD_END}'::DATE) AND a.APPLIED_DATE < '{NEXT_DAY}'
    AND a.JOB_ID IS NOT NULL
  GROUP BY 1, 2
  HAVING COUNT(DISTINCT a.APPLICATION_ID) >= 5
),
licensed AS (
  SELECT DISTINCT LOWER(TRIM(p.EMAIL)) AS email
  FROM CID.RAW_SCHEMA.RB_CRM_USER_PROFILE p,
       LATERAL FLATTEN(INPUT => COALESCE(p.CURRENT_ROLES, p.ROLES)) f
  JOIN CID.RAW_SCHEMA.ROLE_TO_LICENSE_MAPPING m
    ON LOWER(TRIM(m.ROLE)) = LOWER(TRIM(PARSE_JSON(f.VALUE::STRING):value::STRING)) AND m.CRM_LICENSE_FLAG
  WHERE p.EMAIL IS NOT NULL AND p.EMAIL NOT ILIKE '%phenom%'
    AND LOWER(TRIM(PARSE_JSON(f.VALUE::STRING):value::STRING)) NOT ILIKE '%hiring manager%'
),
team AS (
  SELECT DISTINCT o.refnum, o.job_id, LOWER(TRIM(h.EMAIL_ID)) AS email
  FROM open_jobs o
  JOIN CID.RAW_SCHEMA.RB_JOBS_HIRING_TEAM h ON h.REFNUM = o.refnum AND h.JOB_ID = o.job_id
  JOIN licensed l ON l.email = LOWER(TRIM(h.EMAIL_ID))
  WHERE h.ROLE IN ('Recruiter', 'Sourcer') AND h.EMAIL_ID NOT ILIKE '%phenom%' AND h.CREATED_DATE < '{NEXT_DAY}'
)
SELECT '{PERIOD_END}' AS period_end, o.refnum, o.job_id, o.applications_4w, t.email AS registered_email
FROM open_jobs o
LEFT JOIN team t ON t.refnum = o.refnum AND t.job_id = o.job_id
