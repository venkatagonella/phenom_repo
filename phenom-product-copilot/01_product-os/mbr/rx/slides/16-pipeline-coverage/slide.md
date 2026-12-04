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

Shown when someone clicks **Data source** on the slide: definition, source tables, filters, caveats.

Full-pipeline job = a job with ≥1 candidate who reached Offer or Hired in the period, where that job has hiring status changes made in Phenom (not synced from the ATS) in every stage: Applied → Screening → Interview → Offer / Hired. Denominator = jobs with ≥1 candidate reaching Offer or Hired in the period, so jobs still early in the funnel are not counted as failures. Stage rows = share of those jobs with a Phenom-made status change in that stage (they overlap, so they do not sum). Stage mapping uses the standard hiring pipeline; customers on the old pipeline need a status-to-stage map. All values mock.

## Owner notes

Not shown on the slide. Data status, open questions, who to ask.

- Data: mock (prototype values). Replace `data.json` from `query.sql` once the query runs.
- Open questions: 
