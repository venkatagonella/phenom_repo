---
title: HS Stickiness — CRM as Decision Engine
section: Backlog
owner: TBD
status: parked
---

## Question

Are hiring decisions being made IN the platform, or is the ATS still the source of truth?

## Data source panel

Shown when someone clicks **Data source** on the slide: definition, source tables, filters, caveats.

DATA GAP (P0): Requires tagging each HS change event by origination source (CRM-initiated vs ATS webhook) — an engineering enhancement to add a source field on the HS event log. This is the cleanest single "system of record" signal: a rising CRM-initiated rate means recruiters are making decisions in Phenom rather than watching the ATS. Phenom Hire approaches 100% (the ATS is Phenom); 2-way customers grow as bidirectional sync builds recruiter confidence to act in-platform; 1-way customers lag because the ATS remains their decision tool.

## Owner notes

Not shown on the slide. Data status, open questions, who to ask.

- Data: mock (prototype values). Replace `data.json` from `query.sql` once the query runs.
- Open questions: 
