---
title: Tasks
section: Adoption (Key Capabilities)
owner: TBD
status: draft
tag: Later
---

## Question

Are recruiters using tasks to track their follow-ups?

## Data source panel

Shown when someone clicks **Data source** on the slide. `### ` headings make it the structured pop-up (build.py `md_html`); rules every slide shares live in `intro.md`.

### What this slide shows

How many active recruiters use tasks to track their follow-ups. Not available yet: every number on this slide is mock.

> **Task adoption** (the chart) = active recruiters who created at least one task ÷ active recruiters

### How we count tasks

A recruiter counts when they create at least one task in the period. Active recruiter is step 3 in **Read me first**. Tasks are an early feature, so the goal is 10%.

### Rows on this slide

| Row | How it is calculated |
|---|---|
| Phenom x ATS, Phenom Hire | Task adoption for each customer type |
| By industry — top 5 | Task adoption for each of the five industries shown |

### Period and groups

- **Week** = that week alone (Mon–Sun); **month** = the calendar month.
- **Customer type** on this slide still uses the old split: Phenom Hire = bought RX-2000 in the month. It moves to the ATS on the account with the first real refresh.
- **Industry**: the top 5 industries. How industry is assigned is not decided yet.

### Read with care

- **All values are mock.** They are prototype numbers, last year included, until the Tasks query is built.
- **The definition comes from the CRM Core MBR sample.** It may change when the query is built.

### Sources

| Source | Used for | Table |
|---|---|---|
| Not chosen yet | Tasks created | — (`query.sql` is still a placeholder) |
| CRM clickstream (shared definition) | Active recruiters | `CID.RAW_SCHEMA.BEACON_CLICK_STREAM_DATA` |
| Accounts (shared definition) | Customer type | `OMNI_PROD.CORE.ACCOUNTS` |

## Owner notes

Not shown on the slide. Data status, open questions, who to ask.

- Data: mock (prototype values). Replace `data.json` from `query.sql` once the query runs.
- Open questions: 
