---
title: Profile / Application Split — Metric Outlook
section: Backlog
owner: TBD
status: parked
---

## Question

Once Profile and Application are separate surfaces, how do we measure quality and engagement without double-counting or losing comparability?

## Data source panel

Shown when someone clicks **Data source** on the slide: definition, source tables, filters, caveats.

PROFILE REVAMP CONTEXT — MVP ships a Profile/Application mode switcher on one page; this outlook assumes full split (sibling pages or equivalent) where actions are unambiguously attributed to a surface and job entity. Until then, Slides 15–17 definitions remain in force. When split customers ramp: (1) keep headline KPIs profile-deduped for YoY comparability, (2) add surface-mix breakdown rows as secondary tables, (3) segment WBR by feature flag until cohort is large enough. Hybrid items (notes visible in both modes) store job_entity_id at write time — Profile mode shows all notes with job label; Application mode filters to selected job. Contactability divergence (different email on application vs profile) becomes a measurable data-quality signal, not a bug.

## Owner notes

Not shown on the slide. Data status, open questions, who to ask.

- Data: mock (prototype values). Replace `data.json` from `query.sql` once the query runs.
- Open questions: 
