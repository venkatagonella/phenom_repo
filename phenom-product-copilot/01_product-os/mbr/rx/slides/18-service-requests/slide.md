---
title: Service Requests
section: Quality & Support
owner: Sebastian Niewöhner
status: draft
---

## Question

How many service requests do customers raise, how many need product engineering, and what are they about?

## Data source panel

ServiceNow service requests: cases with request type Service Request or No-Cost MSR, component CRM - Core (Core) or CRM - Profile Service (Profile), by month created; ServiceNow No-Cost MSR shows the no-cost MSR part. Managed Service Request, Change Request and Feature Request are not counted. Jira service requests: SUP tickets with Type of Issue/Request = Service Request and Product Experience : Product = CRM - Core / CRM - Profile, by month created; this includes tickets raised without a ServiceNow service request. % handled by product engineering = ServiceNow service requests linked to a SUP ticket. Raised during implementation = linked to a ticket in a customer implementation project in Jira. Jira categories are the Phenom standard Ticket Classification set at triage. ServiceNow request type is the subcategory Support sets on every service request. Last 12 complete months.

## Owner notes

Not shown on the slide. Data status, open questions, who to ask.

- Data: live, refreshed 2026-12-04 (Dec 2025 – Nov 2026). Refresh monthly: sections 1 and 3 of query.sql in Snowflake, section 2 through the Atlassian MCP, then `support_refresh.py sr <raw-folder>` (raw folder stays in your personal vault).
- Jira has more service requests than ServiceNow service requests linked to SUP. Checked 2026-12-04: 98% of Jira service requests do come from a customer ServiceNow case, just not one counted on this slide. Core 764 = 337 SN Service Request in CRM - Core, 215 SN No-Cost MSR, 133 SN Service Request under another component, 64 other SN types (Defect, Feature Request, Product Feedback, Consultation), 15 no SN case (hypercare, internal). Profile 1037 = 506 / 285 / 169 / 62 / 15. Decided 2026-12-04: No-Cost MSR is counted in the ServiceNow line and shown as its own row.
- Code Issues on a service request (Core 95, Profile 238) contradicts the SR triage rulebook (a code fix = Bug-Customer): candidates for re-typing as defects.
- Feature-area table is still sample data until the PM triage exists; the SR triage agent's level 1 / level 2 on the "RX - Service Request Analysis" sheet is the likely source.
