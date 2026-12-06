---
title: Service Requests
section: Quality & Support
owner: Sebastian Niewöhner
status: draft
---

## Question

How many service requests do customers raise, how many need product engineering, and what are they about?

## Data source panel

Shown when someone clicks **Data source** on the slide. `### ` headings make it the structured pop-up (build.py `md_html`); rules every slide shares live in `intro.md`.

### What this slide shows

How many service requests customers raise each month for CRM Core and Profile, how many need product engineering, and what they are about.

> **Service request volume** (the chart) = ServiceNow service requests and Jira service requests created per month

### How a service request is counted

1. **Customer** — Raises a case with Support in ServiceNow.
2. **ServiceNow service request** — Case with request type Service Request or No-Cost MSR, product experience Recruiter Experience (RX), component CRM - Core or CRM - Profile Service. Managed Service Request, Change Request, Consultation and Feature Request are not counted.
3. **Linked ticket** — Support links the case to Jira when others must act: a SUP ticket for product engineering, or a ticket on the customer's implementation (onboarding) project. Cases without a link were solved by Support and are not shown.
4. **Jira service request** — SUP ticket with Type of Issue/Request = Service Request and product CRM - Core or CRM - Profile. Counted on its own, so it also includes tickets whose ServiceNow case is not counted in step 2.

### Rows on this slide

| Row | How it is calculated |
|---|---|
| ServiceNow service requests | Step 2, by month created (No-Cost MSR included) |
| ServiceNow No-Cost MSR | The No-Cost MSR part of ServiceNow service requests |
| Jira service requests | Step 4, by month created |
| % handled by product engineering | ServiceNow service requests linked to a SUP ticket ÷ ServiceNow service requests |
| Raised during implementation | ServiceNow service requests linked to a ticket in a customer implementation project in Jira |
| % raised during implementation | Raised during implementation ÷ ServiceNow service requests |
| Jira service requests by category | Jira service requests by the Phenom standard Ticket Classification (category and sub-category) set at triage; Not classified = no classification yet |
| ServiceNow service requests by type | The request type Support sets on every service request (Functionality clarification, Adoption (how-to) …); No-Cost MSR is its own type; Other / blank = any other value or none |
| Service requests by feature area | Jira service requests by the category and sub-category the SR triage agent proposed; a product in brackets means the agent placed the ticket in another product; Not labelled yet = Jira service requests without a label |

### Period and groups

- **Month** = the calendar month the case or ticket was created. The slide shows the last 12 complete months; there is no weekly view and no last-year comparison.
- **Core / Profile** chips: Core = ServiceNow component CRM - Core and Jira product CRM - Core; Profile = CRM - Profile Service and CRM - Profile. CRM - Automation and Automation Engine are never included.
- **Feature area** covers Sep–Nov only, one column per month.

### Read with care

- **Jira has more service requests than ServiceNow sends to SUP.** A check on 4 Dec 2026 found that 98% of Jira service requests do come from a customer ServiceNow case, often one with another request type or component, so it is not counted here.
- **Some service requests look like defects.** Under the triage rules a code fix is a defect (Bug-Customer), so Jira service requests classified as Code Issues are candidates for re-typing.
- **Feature areas are proposals.** The SR triage agent sets them on the RX - Service Request Analysis sheet; they stay proposed until a PM reviews them.
- **Jira numbers open their tickets.** Click one to see the tickets behind it (key, summary, status, created; customer only when the ticket has one, which is rare on SUP). ServiceNow numbers are not clickable. This works in the deck owner's copy, which holds the ticket details; copies built without them show plain numbers.

### Sources

| Source | Used for | Table |
|---|---|---|
| ServiceNow cases | ServiceNow service requests, No-Cost MSR, request type | `FIVETRAN_DB.SERVICENOW.SN_CUSTOMERSERVICE_CASE` |
| ServiceNow to Jira links | Handled by product engineering, raised during implementation | `FIVETRAN_DB.SERVICENOW.SN_CUSTOMERSERVICE_JIRA_TASK` |
| Jira (Atlassian) | Jira service requests, Ticket Classification | project `SUP` |
| Jira copy in Snowflake | Summary and status in the ticket list | `SPX_DB.JIRA_REPLICA_V2` |
| RX - Service Request Analysis sheet | Feature areas (SR triage agent) | Google Sheet |

## Owner notes

Not shown on the slide. Data status, open questions, who to ask.

- Data: live, refreshed 2026-12-04 (Dec 2025 – Nov 2026). Refresh monthly: sections 1 and 3 of query.sql in Snowflake, section 2 through the Atlassian MCP, then `support_refresh.py sr <raw-folder>` (raw folder stays in your personal vault).
- Jira has more service requests than ServiceNow service requests linked to SUP. Checked 2026-12-04: 98% of Jira service requests do come from a customer ServiceNow case, just not one counted on this slide. Core 764 = 337 SN Service Request in CRM - Core, 215 SN No-Cost MSR, 133 SN Service Request under another component, 64 other SN types (Defect, Feature Request, Product Feedback, Consultation), 15 no SN case (hypercare, internal). Profile 1037 = 506 / 285 / 169 / 62 / 15. Decided 2026-12-04: No-Cost MSR is counted in the ServiceNow line and shown as its own row.
- Code Issues on a service request (Core 95, Profile 238) contradicts the SR triage rulebook (a code fix = Bug-Customer): candidates for re-typing as defects.
- Clickable numbers (2026-12-05): the Jira numbers (volume row, Jira by category, feature area) open the tickets behind them (key linked to Jira, summary, status, created; customer only where the ticket has one, which is rare on SUP). Keys and details live only in the local overlay `02_personal-os/outputs/mbr-rx/local/18-service-requests.json`, written by `support_refresh.py`; summary and status come from Snowflake's Jira copy (`SPX_DB.JIRA_REPLICA_V2`), cached in `<raw-dir>/ticket_details.json`. Pass `--details <sheet rows>` for customer names. ServiceNow numbers are not clickable.
- Feature-area table: Sep–Nov 2026 only, from the SR triage agent's category / sub-category per Jira ticket on the "RX - Service Request Analysis" sheet (status proposed until a PM reviews them). Refresh with `support_refresh.py <kind> <raw-dir> --labels <labels.json>`; without --labels the table falls back to sample data.
