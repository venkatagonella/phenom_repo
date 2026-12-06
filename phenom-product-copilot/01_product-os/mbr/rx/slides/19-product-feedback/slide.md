---
title: Product Feedback
section: Quality & Support
owner: Sebastian Niewöhner
status: draft
---

## Question

How much product feedback do customers raise, and how much of it is still open today?

## Data source panel

Shown when someone clicks **Data source** on the slide. `### ` headings make it the structured pop-up (build.py `md_html`); rules every slide shares live in `intro.md`.

### What this slide shows

How much product feedback customers raise for CRM Core and Profile, and how much of it is still open today.

> **Feedback tickets created** (the chart) = Product Feedback tickets created in the period; the second line shows how many of them are still open today

### How a feedback ticket is counted

1. **Created** — Jira CUSP ticket with issue type Product Feedback and Product Experience : Product = Recruiter Experience (RX), CRM - Core or CRM - Profile, counted in the week or month it was created.
2. **Status today** — The ticket's status on the refresh date. Closed = Done, Duplicate, Reviewed – Not in Roadmap, Potential Future Enhancement, Invalid Product Feedback. Open = To Do, IN Triage, Clarifications Required, PM Final Review, Prioritise to Backlog, Post to Community.
3. **Still open today** — Created tickets whose status today is not closed (not in Jira's Done category).

### Rows on this slide

| Row | How it is calculated |
|---|---|
| Tickets created | Step 1 |
| Still open today | Step 3 |
| % still open today | Still open today ÷ tickets created |
| Not answered yet | Status today To Do, IN Triage or PM Final Review |
| Waiting for customer | Status today Clarifications Required |
| On roadmap | Status today Prioritise to Backlog or In Progress |
| Delivered | Status today Done |
| Future consideration | Status today Potential Future Enhancement |
| Community vote | Status today Post to Community |
| Declined | Status today Reviewed – Not in Roadmap |
| Invalid or duplicate | Status today Invalid Product Feedback or Duplicate |
| Feedback by feature area | Tickets created in each quarter by the category and sub-category the SR triage agent proposed (same set as Defects and Service Requests); a product in brackets means the agent placed the ticket in another product |

### Period and groups

- **Week** = ISO week, Monday to Sunday, last 6 complete weeks; **month** = calendar month, last 12 complete months. A ticket counts in the period it was created.
- **Core / Profile** chips = Product Experience : Product CRM - Core or CRM - Profile.
- **Current status of the tickets created** groups the tickets created in each week or month by their status today.
- **Feature area** shows the 12 months as four quarters (Dec–Feb to Sep–Nov).

### Read with care

- **"Still open" is today's status.** It is read on the refresh date, so a refresh on another day changes the numbers for every past week and month.
- **Answered is not the same as closed.** Prioritise to Backlog and Post to Community count as open: the customer has an answer, but nothing is delivered yet.
- **Feature areas are proposals.** The SR triage agent sets them on the RX - Service Request Analysis sheet; they stay proposed until a PM reviews them.
- **Ticket numbers open their tickets.** Click a count to see the tickets behind it (key, summary, customer, status, created). This works in the deck owner's copy, which holds the ticket details; copies built without them show plain numbers.

### Sources

| Source | Used for | Table |
|---|---|---|
| Jira (Atlassian) | Feedback tickets, status, product | project `CUSP`, issue type Product Feedback |
| RX - Service Request Analysis sheet | Feature areas (SR triage agent); summary and customer in the ticket list where Jira lacked them | Google Sheet |

## Owner notes

Not shown on the slide. Data status, open questions, who to ask.

- Data: live, refreshed 2026-12-04 (Dec 2025 – Nov 2026, W43–W48). Refresh: run the JQL in query.sql through the Atlassian MCP, save the pages in your personal vault, then `python3 01_product-os/mbr/rx/feedback_refresh.py <raw-dir> --asof <today>`.
- Open today, last 12 months: Core 150 of 220 (100 still in To Do, 21 Clarifications Required, 17 Prioritise to Backlog, 8 Post to Community); Profile 106 of 148 (25 IN Triage, 22 Post to Community, 20 Clarifications Required, 20 Prioritise to Backlog, 17 PM Final Review).
- "Prioritise to Backlog" and "Post to Community" count as open: they are answered but not delivered. Decide whether to split "answered" from "not yet answered".
- Clickable numbers (2026-12-05): every number on the slide opens the tickets behind it (key linked to Jira, summary, customer, status, created). The keys and ticket details go only to the local overlay `02_personal-os/outputs/mbr-rx/local/19-product-feedback.json` (customer names), written by `feedback_refresh.py`; summaries and clients came from the triage sheet rows (`--details triage-2026-12/feedback/new_rows.json`) because the saved pages lacked them. Next refresh: add `summary`, `customfield_11213` to the JQL fields (query.sql) and drop `--details`.
- Feature-area themes: 368 tickets labelled 2026-12-04 (status proposed, 33 flagged for PM review). Refresh with `feedback_refresh.py <raw-dir> --asof <today> --labels <feedback_labels.json>`.
