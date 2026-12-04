---
title: North Star — Adoption
section: North Star
owner: TBD
status: draft
---

## Question

Of the recruiters with a Phenom seat on open jobs, how many actually work those jobs in Phenom?

## Data source panel

Shown when someone clicks **Data source** on the slide: definition, source tables, filters, caveats.

Recruiters working their jobs = working recruiters ÷ registered recruiters. Registered recruiter = on the hiring team of ≥1 open job and has a Phenom user account with a CRM-licensed role. Working recruiter = registered recruiter with ≥25 key actions on their own open jobs (trailing 4 weeks for weekly points, calendar month for monthly). Open job = ≥5 applications in the 4 weeks before the measurement date. Key actions = job actions (create or edit the job, assign the hiring team, update job status, add a candidate to the job) and candidate moves (hiring status change, application move, recruiter-initiated apply, screening or interview invite) made by a person in Phenom; logins, views, notes, email, SMS, ATS sync and automations do not count. Hiring-team recruiters without a Phenom seat are out (see License Coverage). Hiring managers out. Goal 70% (to be re-set for the ≥25 bar). Action rows overlap, so they do not sum. All values mock. Shared definitions: mbr/rx/definitions.md.

## Owner notes

Not shown on the slide. Data status, open questions, who to ask.

- Data: mock (prototype values). Replace `data.json` from `query.sql` once the query runs.
- Open questions: 
- Definition changed 2026-12-04: ≥25 key actions (was ≥5) and denominator = registered recruiters (was all hiring-team recruiters). The mock values and the core team export (53.8% → 54.8%) used the old definition and are no longer comparable.
