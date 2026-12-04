---
title: Platform-Driven Time-to-Hire
section: Backlog
owner: TBD
status: parked
---

## Question

For jobs managed in CRM, how long from req open to hire — and does deeper platform use compress it?

## Data source panel

Shown when someone clicks **Data source** on the slide: definition, source tables, filters, caveats.

DATA GAP (P0): Requires req-creation and hire-event timestamps in Snowflake linked to the CRM job, plus a per-job coverage-depth score (computable from existing HS data). Feasible for Phenom Hire customers first, then expand. Global average TTH is unreliable (a Zone 1 hourly role and a Zone 5 executive role differ by months), so the honest North Star signal is the platform delta WITHIN each Job Zone: deeper platform coverage compresses hiring time regardless of role type. Customer-level "hyper-cell" drill-down (TTH per account / category) is a Phase 2 deep-dive for CS.

## Owner notes

Not shown on the slide. Data status, open questions, who to ask.

- Data: mock (prototype values). Replace `data.json` from `query.sql` once the query runs.
- Open questions: 
