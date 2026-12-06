---
title: Pipeline Coverage
section: System of Record
owner: TBD
status: draft
tag: Later
---

## Question

For how many jobs is the whole hiring pipeline, from application to offer or hire, run in Phenom?

## Data source panel

Shown when someone clicks **Data source** on the slide. `### ` headings make it the structured pop-up (build.py `md_html`); rules every slide shares live in `intro.md`.

### What this slide shows

For how many jobs the whole hiring pipeline, from application to offer or hire, is run in Phenom. Not available yet: every number on this slide is mock.

> **Pipeline coverage** (the chart) = full-pipeline jobs ÷ jobs that reached offer or hire

### How we count jobs

1. **Reached offer or hire** — Job with at least one candidate who reached Offer or Hired in the period.
2. **Full pipeline** — That job also has a hiring status change made in Phenom in every stage: Applied, Screening, Interview, Offer / Hired. Changes synced from the ATS do not count.

### Rows on this slide

| Row | How it is calculated |
|---|---|
| Jobs that reached offer or hire (K) | Step 1, in thousands |
| Full-pipeline jobs (K) | Step 2, in thousands |
| Full-pipeline jobs (%) | Full-pipeline jobs ÷ jobs that reached offer or hire |
| — screening, — interview, — offer or hire moved in Phenom (%) | Jobs that reached offer or hire with a Phenom-made status change in that stage ÷ jobs that reached offer or hire |
| Phenom x ATS, Phenom Hire | Pipeline coverage for each customer type |
| Elite, Enterprise, Strategic Majors, Majors | Pipeline coverage for each tier |

### Period and groups

- **Week** = that week alone (Mon–Sun); **month** = the calendar month.
- **Customer type** on this slide still uses the old split: Phenom Hire = bought RX-2000 in the month. It moves to the ATS on the account with the first real refresh.
- **Tier** at the end of the period.

### Read with care

- **All values are mock.** They are prototype numbers, last year included, until the query is built.
- **Only jobs that reached offer or hire count.** Jobs still early in the funnel are left out, so they do not count as failures.
- **Stage rows overlap.** A job can have Phenom-made changes in several stages, so the rows do not add up.
- **Stages come from the standard hiring pipeline.** Customers on the old pipeline need a map from their statuses to these stages.

### Sources

| Source | Used for | Table |
|---|---|---|
| Not chosen yet | Hiring status changes made in Phenom, by stage | — (`query.sql` is still a placeholder) |
| Accounts (shared definition) | Customer type, tier | `OMNI_PROD.CORE.ACCOUNTS`, `ACCOUNT_HISTORY_DAILY` |

## Owner notes

Not shown on the slide. Data status, open questions, who to ask.

- Data: mock (prototype values). Replace `data.json` from `query.sql` once the query runs.
- Open questions: 
