---
title: Active Users
section: Adoption (Platform)
owner: TBD
status: draft
---

## Question

How many recruiters log in to Phenom and actually do something?

## Data source panel

Shown when someone clicks **Data source** on the slide: definition, source tables, filters, caveats.

Active recruiter = registered recruiter with ≥1 business action in the period (logins, views and page loads alone do not count). Registered recruiter = on the hiring team of ≥1 open job (≥5 applications in 4 weeks) and has a Phenom user account with a CRM-licensed role. Rate = active ÷ registered recruiters. Secondary row: recruiters with a CRM seat and ≥1 business action who are on no open job's hiring team (e.g. sourcers working leads). Unique people per period, so weekly counts are lower than monthly. Hiring managers out of v1. All values mock. Chips filter the whole slide: All, Phenom x ATS (Phenom CRM with an external ATS, 1-way or 2-way) or Phenom Hire. Persona and tier rows sum to active recruiters; persona definitions (recruiter = actions across jobs, sourcer = mainly messaging and lead adds) to be agreed before the pull. Top / bottom 5 = largest absolute change in active recruiters, latest complete month vs the month before; customer names are placeholders on mock values. Shared definitions: mbr/rx/definitions.md.

## Owner notes

Not shown on the slide. Data status, open questions, who to ask.

- Data: mock (prototype values). Replace `data.json` from `query.sql` once the query runs.
- Open questions: 
- Definition changed 2026-12-04: active recruiters are counted among registered recruiters (shared funnel, definitions.md §4).
