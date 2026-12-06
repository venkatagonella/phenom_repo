---
title: Notes
section: Adoption (Key Capabilities)
owner: TBD
status: draft
tag: Later
---

## Question

How many active recruiters use notes to capture and share context?

## Data source panel

Shown when someone clicks **Data source** on the slide. `### ` headings make it the structured pop-up (build.py `md_html`); rules every slide shares live in `intro.md`.

### What this slide shows

How many active recruiters write notes on candidates and jobs. Not available yet: every number on this slide is mock.

> **Notes usage** (the chart) = active recruiters who created or updated at least one note ÷ active recruiters

### How we count notes

A note counts when an active recruiter creates or updates it in the period, on a candidate profile or on a job. Email and SMS do not count. Active recruiter is step 3 in **Read me first**. Goal: 40%.

### Rows on this slide

| Row | How it is calculated |
|---|---|
| Notes usage — any note (%) | Active recruiters with at least one note on a profile or a job ÷ active recruiters |
| — profile notes (%), — job notes (%) | The same, counting only notes on a candidate profile, or only notes on a job |
| Open jobs with a job note (%) | Open jobs with at least one job note in the period ÷ open jobs |
| By industry — top 5 | Notes usage for each of the five industries shown |

### Period and groups

- **Week** = that week alone (Mon–Sun); **month** = the calendar month. Open jobs use the shared rule (5+ applications in the 4 weeks before).
- **Industry**: the top 5 industries. How industry is assigned is not decided yet.

### Read with care

- **All values are mock.** They are prototype numbers, last year included, until the Notes query is built.
- **Profile and job notes do not add up to the total.** A recruiter who writes both kinds counts once in "any note".
- **The definition comes from the CRM Core MBR sample.** It may change when the query is built.

### Sources

| Source | Used for | Table |
|---|---|---|
| Not chosen yet | Notes created or updated | — (`query.sql` is still a placeholder) |
| CRM clickstream (shared definition) | Active recruiters | `CID.RAW_SCHEMA.BEACON_CLICK_STREAM_DATA` |
| Applications (shared definition) | Open jobs | `CID.RAW_SCHEMA.RB_APPLICATIONS` |

## Owner notes

Not shown on the slide. Data status, open questions, who to ask.

- Data: mock (prototype values). Replace `data.json` from `query.sql` once the query runs.
- Open questions: 
