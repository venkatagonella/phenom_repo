---
title: Projects
section: Adoption (Key Capabilities)
owner: TBD
status: draft
tag: Later
---

## Question

Do recruiters use projects to build talent pools — and do those pools turn into hiring work?

## Data source panel

Shown when someone clicks **Data source** on the slide. `### ` headings make it the structured pop-up (build.py `md_html`); rules every slide shares live in `intro.md`.

### What this slide shows

Whether recruiters build talent pools in projects and whether those pools turn into hiring work. Not available yet: every number on this slide is mock.

> **Project create adoption** (the chart) = active recruiters who created at least one project ÷ active recruiters

### How we count projects

1. **Created** — Active recruiter created at least one project in the period. Goal: 40%.
2. **Moved to a job** — Project created in the period with at least one candidate moved onto a job. Goal: 25%.
3. **Closed** — Project open at the start of the period that was closed or archived. Goal: 20%.

### Rows on this slide

| Row | How it is calculated |
|---|---|
| Create adoption (%) | Active recruiters who created at least one project ÷ active recruiters |
| Move to job (%) | Projects created in the period with at least one candidate moved onto a job ÷ projects created in the period |
| Project closure (%) | Projects closed or archived ÷ projects open at the start of the period |
| LinkedIn CRM Connect fill (%) | Projects created in the period with at least one candidate added via LinkedIn CRM Connect ÷ projects created in the period (goal 20%) |
| Create adoption by industry — top 5 | Create adoption for each of the five industries shown |

### Period and groups

- **Week** = that week alone (Mon–Sun); **month** = the calendar month.
- **Industry**: the top 5 industries. How industry is assigned is not decided yet.

### Read with care

- **All values are mock.** They are prototype numbers, last year included, until the Projects query is built.
- **Only the first row counts recruiters.** The other three count projects, so they are not steps of the same funnel.
- **The definitions come from the CRM Core MBR sample.** They may change when the query is built.

### Sources

| Source | Used for | Table |
|---|---|---|
| Not chosen yet | Projects, candidates added and moved | — (`query.sql` is still a placeholder) |
| CRM clickstream (shared definition) | Active recruiters | `CID.RAW_SCHEMA.BEACON_CLICK_STREAM_DATA` |

## Owner notes

Not shown on the slide. Data status, open questions, who to ask.

- Data: mock (prototype values). Replace `data.json` from `query.sql` once the query runs.
- Open questions: 
