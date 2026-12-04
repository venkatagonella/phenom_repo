---
title: License Coverage
section: Adoption (Platform)
owner: TBD
status: draft
---

## Question

Of the recruiters on the hiring team of an open job, how many can actually work in Phenom?

## Data source panel

Shown when someone clicks **Data source** on the slide: definition, source tables, filters, caveats.

License coverage = registered recruiters ÷ hiring-team recruiters. Hiring-team recruiter = on the hiring team of ≥1 open job (from the ATS sync or set in Phenom). Registered recruiter = hiring-team recruiter with a Phenom user account (Service Hub) whose role counts as a CRM seat. Logging in is not required; usage is measured on Active Users and North Star — Adoption. Open job = ≥5 applications in the 4 weeks before the measurement date. Recruiting roles only; hiring managers out. A low number means hiring work is happening without a Phenom seat, so those jobs cannot be worked in Phenom (coverage gap, possible upsell). DATA CHECK: the ATS sync must keep hiring-team members who have no Phenom account (e.g. email only); if it drops them, coverage always reads 100%. Confirm with Integration Experience. All values mock. Shared definitions: mbr/rx/definitions.md.

## Owner notes

Not shown on the slide. Data status, open questions, who to ask.

- Data: mock (prototype values). Replace `data.json` from `query.sql` once the query runs.
- Open questions: 
- Definition changed 2026-12-04: registered = licensed CRM role, no longer "logged in at least once".
