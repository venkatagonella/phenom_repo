---
title: ATS → CRM Integration Health
section: Backlog
owner: TBD
status: parked
---

## Question

Is data flowing reliably from the ATS into CRM — and how fresh is it?

## Data source panel

Shown when someone clicks **Data source** on the slide: definition, source tables, filters, caveats.

DATA GAP: Event processing logs likely exist, but P50/P95 latency may require additional instrumentation. Dropped or lagging events mean recruiters see stale candidate status, lose trust in the platform, and revert to the ATS — so this is a platform-health signal that directly drives (or undermines) adoption. P95 latency is the experience metric to watch. Workday is the strongest integration; Oracle/Taleo has the most headroom.

## Owner notes

Not shown on the slide. Data status, open questions, who to ask.

- Data: mock (prototype values). Replace `data.json` from `query.sql` once the query runs.
- Open questions: 
