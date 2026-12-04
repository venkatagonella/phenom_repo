---
title: Defects
section: Quality & Support
owner: Sebastian Niewöhner
status: draft
---

## Question

How many defects do customers raise, how many reach engineering, and what causes them?

## Data source panel

ServiceNow defects: cases with request type Defect, component CRM - Core (Core) or CRM - Profile Service (Profile), by month created. Jira defects: SUP tickets with Type of Issue/Request = Bug-Customer and Product Experience : Product = CRM - Core / CRM - Profile, by month created; this includes tickets raised without a ServiceNow case. % handled by product engineering = ServiceNow defects linked to a SUP ticket. Raised during implementation = ServiceNow defects linked to a ticket in a customer implementation project in Jira (customer still in onboarding or UAT). Categories are the Phenom standard Ticket Classification set in Jira at triage; Not classified = not triaged yet. Last 12 complete months.

## Owner notes

Not shown on the slide. Data status, open questions, who to ask.

- Data: live, refreshed 2026-12-04 (Dec 2025 – Nov 2026). Refresh monthly: section 1 of query.sql in Snowflake, section 2 through the Atlassian MCP, then `support_refresh.py defects <raw-folder>` (raw folder stays in your personal vault).
- Feature-area table is still sample data (weights split of the Jira total) until the PM triage of the last 3 months exists.
- SLA row removed until we agree a definition (proposal: engineering resolution time on SUP tickets).
- ServiceNow component and Jira product do not always agree (Profile has more Jira than linked ServiceNow defects in Aug–Sep).
