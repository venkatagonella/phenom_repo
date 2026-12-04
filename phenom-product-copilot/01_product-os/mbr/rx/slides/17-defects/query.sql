-- Defects (RX) — Owner: Sebastian Niewöhner
-- Two sources, one window: the last 12 complete months (e.g. Dec 2025 – Nov 2026).
--   ServiceNow (Snowflake)  every defect a customer raised, and where it went (Support / implementation project / engineering)
--   Jira SUP (Atlassian)    defects that reached engineering, with the Phenom standard Ticket Classification
-- Pods: Core = SN component 'CRM - Core' / Jira product 'CRM - Core'
--       Profile = SN component 'CRM - Profile Service' / Jira product 'CRM - Profile'
-- Never include CRM - Automation / Automation Engine.
-- Same funnel as the Service Request analysis: 01_product-os/skills/service-request-analysis/sql-templates.md

-- ── 1. ServiceNow: defects per month and where they went → servicenow_monthly.json ──
--   sn            all ServiceNow cases with request type 'Defect'
--   sup           linked to a SUP ticket = handled by product engineering
--   impl          linked to a ticket in a customer implementation project = raised during implementation
--                 (every non-SUP Jira project these cases link to is an implementation / onboarding board,
--                 mostly named "IMP: <customer>"; checked 2026-12-04, no case was linked to both)
--   support_only  no Jira link (solved by Support); not shown on the slide
WITH links AS (
  SELECT U_CASE_NUMBER_VALUE AS CASE_SYS_ID,
         MAX(IFF(U_JIRA_KEY ILIKE '%SUP-%', 1, 0)) AS has_sup,
         MAX(IFF(NULLIF(U_JIRA_KEY, '') IS NOT NULL AND U_JIRA_KEY NOT ILIKE '%SUP-%', 1, 0)) AS has_impl
  FROM FIVETRAN_DB.SERVICENOW.SN_CUSTOMERSERVICE_JIRA_TASK
  WHERE COALESCE(_FIVETRAN_DELETED, FALSE) = FALSE
  GROUP BY 1
)
SELECT c.U_COMPONENT,
       TO_CHAR(DATE_TRUNC('month', c.SYS_CREATED_ON), 'YYYY-MM') AS mo,
       COUNT(DISTINCT c.SYS_ID) AS sn,
       COUNT(DISTINCT IFF(j.has_sup = 1, c.SYS_ID, NULL)) AS sup,
       COUNT(DISTINCT IFF(j.has_impl = 1, c.SYS_ID, NULL)) AS impl,
       COUNT(DISTINCT IFF(COALESCE(j.has_sup, 0) = 0 AND COALESCE(j.has_impl, 0) = 0, c.SYS_ID, NULL)) AS support_only
FROM FIVETRAN_DB.SERVICENOW.SN_CUSTOMERSERVICE_CASE c
LEFT JOIN links j ON c.SYS_ID = j.CASE_SYS_ID
WHERE c.U_PRODUCT_EXPERIENCE = 'Recruiter Experience (RX)'
  AND c.U_REQUEST_TYPE = 'Defect'
  AND c.U_COMPONENT IN ('CRM - Core', 'CRM - Profile Service')
  AND COALESCE(c._FIVETRAN_DELETED, FALSE) = FALSE
  AND c.SYS_CREATED_ON >= '2025-12-01' AND c.SYS_CREATED_ON < '2026-12-01'   -- shift each month
GROUP BY 1, 2
ORDER BY 1, 2;

-- ── 2. Jira SUP: defects created per month + Ticket Classification (not in Snowflake) ──
-- Snowflake's Jira copies do not carry Ticket Classification (customfield_18695) or Product Experience : Product,
-- so pull these through the Atlassian MCP (searchJiraIssuesUsingJql, cloudId abbe3ee2-54f7-4096-a7a0-62a220d87814),
-- maxResults 100, fields ["created", "customfield_18695"], one run per pod, following nextPageToken:
--
--   project = SUP AND "Product Experience : Product" = "CRM - Core"
--     AND "Type of Issue/Request" = "Bug-Customer"
--     AND created >= "2025-12-01" AND created < "2026-12-01" ORDER BY created ASC
--
--   (same with "CRM - Profile")
--
-- Save the pages as core_p1.json … / profile_p1.json … next to servicenow_monthly.json, then:
--   python3 01_product-os/mbr/rx/support_refresh.py defects <that folder>
