---
title: Status Changes in Phenom
section: System of Record
owner: TBD
status: draft
---

## Question

How much of the hiring-status work happens in Phenom, and how much is only synced from the ATS?

## Data source panel

Shown when someone clicks **Data source** on the slide: definition, source tables, filters, caveats.

Made in Phenom = hiring status changes on post-apply applications performed in Phenom (manually, in bulk, or by an automation) ÷ all hiring status changes recorded in Phenom in the period, including changes synced in from the ATS. Lead (pre-apply) status changes are excluded. Phenom Hire is 100% by definition, since Phenom is their ATS. Manual / bulk / automation rows split the made-in-Phenom share and sum to it. DATA CHECK: the event log must tag the source of each change (Phenom user, bulk, automation, ATS sync); confirm with Integration Experience for 1-way vs 2-way customers. All values mock.

## Owner notes

Not shown on the slide. Data status, open questions, who to ask.

- Data: mock (prototype values). Replace `data.json` from `query.sql` once the query runs.
- Open questions: 
