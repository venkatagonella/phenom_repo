---
title: Profile Data Quality
section: Backlog
owner: TBD
status: parked
---

## Question

Is the recently active candidate pool rich and contactable enough for recruiters to use today?

## Data source panel

Shown when someone clicks **Data source** on the slide: definition, source tables, filters, caveats.

DEFINITIONS — Two profile counts, do not mix them: (1) All profiles in CRM = every candidate profile ever stored (historical applicants, sourced leads, ATS imports). Context row only — NOT used as the % denominator. (2) Profiles active in last 12 months = profiles a recruiter could plausibly use now: at least one of — applied or sourced in last 12 months, linked to a job with activity in last 6 months, viewed by a recruiter in last 90 days, or any hiring status change in last 12 months. Excludes long-dormant records with no recent touch. This is NOT the same as "created in last 12 months" — a profile from 2019 counts if a recruiter viewed it last month. All % rows and the chart use "Profiles active in last 12 months" as denominator so we do not punish customers for historical ATS backfill. Freshness = share of active profiles with any field update or recruiter touch in last 90 days. FUTURE: Slide 18 — Profile/Application split adds surface attribution; contactability headline stays profile-scoped. DATA GAP: Active-profile view requires Snowflake join across apply, job-link, view, and HS events.

## Owner notes

Not shown on the slide. Data status, open questions, who to ask.

- Data: mock (prototype values). Replace `data.json` from `query.sql` once the query runs.
- Open questions: 
