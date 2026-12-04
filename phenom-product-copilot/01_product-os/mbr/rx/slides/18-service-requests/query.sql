-- Service Requests (RX) — Owner: Sebastian Niewöhner
-- Same structure as 17-defects, one window: the last 12 complete months (e.g. Dec 2025 – Nov 2026).
--   ServiceNow (Snowflake)  every service request a customer raised, where it went, and Support's request type
--   Jira SUP (Atlassian)    service requests that reached product engineering, with the Phenom standard Ticket Classification
-- Pods: Core = SN component 'CRM - Core' / Jira product 'CRM - Core'
--       Profile = SN component 'CRM - Profile Service' / Jira product 'CRM - Profile'
-- ServiceNow request types 'Service Request' + 'No-Cost MSR' (decided 2026-12-04: no-cost MSRs are configuration
-- work of the same kind, and about a quarter of Jira service requests come from them). 'Managed Service Request',
-- 'Change Request', 'Consultation' and 'Feature Request' are not counted.
-- Never include CRM - Automation / Automation Engine.
-- Same funnel as the Service Request analysis: 01_product-os/skills/service-request-analysis/sql-templates.md

-- ── 1. ServiceNow: service requests per month and where they went → servicenow_monthly.json (sn, msr, sup, impl) ──
--   sup   linked to a SUP ticket = handled by product engineering
--   impl  linked to a ticket in a customer implementation project = raised during implementation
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
       COUNT(DISTINCT IFF(c.U_REQUEST_TYPE = 'No-Cost MSR', c.SYS_ID, NULL)) AS msr,
       COUNT(DISTINCT IFF(j.has_sup = 1, c.SYS_ID, NULL)) AS sup,
       COUNT(DISTINCT IFF(j.has_impl = 1, c.SYS_ID, NULL)) AS impl
FROM FIVETRAN_DB.SERVICENOW.SN_CUSTOMERSERVICE_CASE c
LEFT JOIN links j ON c.SYS_ID = j.CASE_SYS_ID
WHERE c.U_PRODUCT_EXPERIENCE = 'Recruiter Experience (RX)'
  AND c.U_REQUEST_TYPE IN ('Service Request', 'No-Cost MSR')
  AND c.U_COMPONENT IN ('CRM - Core', 'CRM - Profile Service')
  AND COALESCE(c._FIVETRAN_DELETED, FALSE) = FALSE
  AND c.SYS_CREATED_ON >= '2025-12-01' AND c.SYS_CREATED_ON < '2026-12-01'   -- shift each month
GROUP BY 1, 2
ORDER BY 1, 2;

-- ── 2. Jira SUP: service requests created per month + Ticket Classification (not in Snowflake) ──
-- Atlassian MCP searchJiraIssuesUsingJql (cloudId abbe3ee2-54f7-4096-a7a0-62a220d87814), maxResults 100,
-- fields ["created", "customfield_18695"], one run per pod, following nextPageToken:
--
--   project = SUP AND "Product Experience : Product" = "CRM - Core"
--     AND "Type of Issue/Request" = "Service Request"
--     AND created >= "2025-12-01" AND created < "2026-12-01" ORDER BY created ASC
--
--   (same with "CRM - Profile")

-- ── 3. ServiceNow request type (Support's own SR subcategory, U_REQUEST_CATEGORY) → servicenow_monthly.json requestTypes ──
-- Values are partly slugs; normalised here. Definitions: knowledge/service-request-analysis/_shared/sn-request-category.md
SELECT c.U_COMPONENT,
       TO_CHAR(DATE_TRUNC('month', c.SYS_CREATED_ON), 'YYYY-MM') AS mo,
       CASE WHEN c.U_REQUEST_TYPE = 'No-Cost MSR' THEN 'No-Cost MSR' ELSE
       CASE LOWER(REPLACE(TRIM(c.U_REQUEST_CATEGORY), ' ', '_'))
         WHEN 'functionality_clarification' THEN 'Functionality clarification'
         WHEN 'feature_clarification' THEN 'Feature clarification'
         WHEN 'adoption' THEN 'Adoption (how-to)'
         WHEN 'admin_task' THEN 'Admin / EIS task'
         WHEN 'eis_task' THEN 'Admin / EIS task'
         WHEN 'issue_question' THEN 'Issue / question (not specified)'
         WHEN 'problem_management' THEN 'Problem management'
         ELSE 'Other / blank' END END AS req_type,
       COUNT(DISTINCT c.SYS_ID) AS cases
FROM FIVETRAN_DB.SERVICENOW.SN_CUSTOMERSERVICE_CASE c
WHERE c.U_PRODUCT_EXPERIENCE = 'Recruiter Experience (RX)'
  AND c.U_REQUEST_TYPE IN ('Service Request', 'No-Cost MSR')
  AND c.U_COMPONENT IN ('CRM - Core', 'CRM - Profile Service')
  AND COALESCE(c._FIVETRAN_DELETED, FALSE) = FALSE
  AND c.SYS_CREATED_ON >= '2025-12-01' AND c.SYS_CREATED_ON < '2026-12-01'
GROUP BY 1, 2, 3
ORDER BY 1, 3, 2;

-- Save the Jira pages as core_p1.json … / profile_p1.json … next to servicenow_monthly.json, then:
--   python3 01_product-os/mbr/rx/support_refresh.py sr <that folder>
