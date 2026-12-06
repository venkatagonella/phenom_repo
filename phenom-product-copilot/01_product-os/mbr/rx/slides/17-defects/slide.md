---
title: Defects
section: Quality & Support
owner: Sebastian Niewöhner
status: draft
---

## Question

How many defects do customers raise, how many reach engineering, and what causes them?

## Data source panel

Shown when someone clicks **Data source** on the slide. `### ` headings make it the structured pop-up (build.py `md_html`); rules every slide shares live in `intro.md`.

### What this slide shows

How many defects customers raise each month for CRM Core and Profile, how many reach product engineering, and what causes them.

> **Defect volume** (the chart) = ServiceNow defects and Jira defects created per month

### How a defect is counted

1. **Customer** — Raises a case with Support in ServiceNow.
2. **ServiceNow defect** — Case with request type Defect, product experience Recruiter Experience (RX), component CRM - Core or CRM - Profile Service.
3. **Linked ticket** — Support links the case to Jira when others must act: a SUP ticket for product engineering, or a ticket on the customer's implementation (onboarding) project. Cases without a link were solved by Support and are not shown.
4. **Jira defect** — SUP ticket with Type of Issue/Request = Bug-Customer and product CRM - Core or CRM - Profile. Counted on its own, so it also includes tickets raised without a ServiceNow case.

### Rows on this slide

| Row | How it is calculated |
|---|---|
| ServiceNow defects | Step 2, by month created |
| Jira defects | Step 4, by month created |
| % handled by product engineering | ServiceNow defects linked to a SUP ticket ÷ ServiceNow defects |
| Raised during implementation | ServiceNow defects linked to a ticket in a customer implementation project in Jira |
| % raised during implementation | Raised during implementation ÷ ServiceNow defects |
| Jira defects by category | Jira defects by the Phenom standard Ticket Classification (category and sub-category) set at triage; Not classified = no classification yet |
| Defects by feature area | Jira defects by the category and sub-category the SR triage agent proposed; a product in brackets means the agent placed the ticket in another product; Not labelled yet = Jira defects without a label |

### Period and groups

- **Month** = the calendar month the case or ticket was created. The slide shows the last 12 complete months; there is no weekly view and no last-year comparison.
- **Core / Profile** chips: Core = ServiceNow component CRM - Core and Jira product CRM - Core; Profile = CRM - Profile Service and CRM - Profile. CRM - Automation and Automation Engine are never included.
- **Feature area** covers Sep–Nov only, one column per month.

### Read with care

- **ServiceNow and Jira are two separate counts.** Jira defects include tickets raised without a ServiceNow case, so the two lines do not match and the percentages use ServiceNow defects only.
- **ServiceNow component and Jira product do not always agree.** In Aug–Sep, Profile has more Jira defects than linked ServiceNow defects.
- **Feature areas are proposals.** The SR triage agent sets them on the RX - Service Request Analysis sheet; they stay proposed until a PM reviews them.
- **Jira numbers open their tickets.** Click one to see the tickets behind it (key, summary, status, created; customer only when the ticket has one, which is rare on SUP). ServiceNow numbers are not clickable. This works in the deck owner's copy, which holds the ticket details; copies built without them show plain numbers.

### Sources

| Source | Used for | Table |
|---|---|---|
| ServiceNow cases | ServiceNow defects | `FIVETRAN_DB.SERVICENOW.SN_CUSTOMERSERVICE_CASE` |
| ServiceNow to Jira links | Handled by product engineering, raised during implementation | `FIVETRAN_DB.SERVICENOW.SN_CUSTOMERSERVICE_JIRA_TASK` |
| Jira (Atlassian) | Jira defects, Ticket Classification | project `SUP` |
| Jira copy in Snowflake | Summary and status in the ticket list | `SPX_DB.JIRA_REPLICA_V2` |
| RX - Service Request Analysis sheet | Feature areas (SR triage agent) | Google Sheet |

## Owner notes

Not shown on the slide. Data status, open questions, who to ask.

- Data: live, refreshed 2026-12-04 (Dec 2025 – Nov 2026). Refresh monthly: section 1 of query.sql in Snowflake, section 2 through the Atlassian MCP, then `support_refresh.py defects <raw-folder>` (raw folder stays in your personal vault).
- Clickable numbers (2026-12-05): the Jira numbers (volume row, Jira by category, feature area) open the tickets behind them (key linked to Jira, summary, status, created; customer only where the ticket has one, which is rare on SUP). Keys and details live only in the local overlay `02_personal-os/outputs/mbr-rx/local/17-defects.json`, written by `support_refresh.py`; summary and status come from Snowflake's Jira copy (`SPX_DB.JIRA_REPLICA_V2`), cached in `<raw-dir>/ticket_details.json`. Pass `--details <sheet rows>` for customer names. ServiceNow numbers are not clickable.
- Feature-area table: Sep–Nov 2026 only, from the SR triage agent's category / sub-category per Jira ticket on the "RX - Service Request Analysis" sheet (status proposed until a PM reviews them). Refresh with `support_refresh.py <kind> <raw-dir> --labels <labels.json>`; without --labels the table falls back to sample data.
- SLA row removed until we agree a definition (proposal: engineering resolution time on SUP tickets).
- ServiceNow component and Jira product do not always agree (Profile has more Jira than linked ServiceNow defects in Aug–Sep).
