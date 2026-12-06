---
title: North Star — Impact
section: North Star
owner: TBD
status: draft
---

## Question

How many open jobs are actively worked in Phenom? Weeks show open jobs touched in that week, months open jobs touched in that month, so weekly values sit lower than monthly ones.

## Data source panel

Shown when someone clicks **Data source** on the slide: definition, source tables, filters, caveats.

Active open jobs = open jobs with ≥1 candidate moved by a person in Phenom in the period ÷ open jobs. Open job = ≥5 applications in the 4 weeks before the measurement date (end of the week or month). Period = the week alone (Mon–Sun) for weekly points, the calendar month for monthly points; a month gives a job four times as long, so weekly values sit lower than monthly ones. Key actions = hiring status change, reject, recruiter-initiated apply, interview request, screening invite and screening evaluation, made by a person in Phenom on a job; ATS sync, automations, interview status updates, notes, email and SMS do not count. Candidates moved = each candidate counts once per job, person and day across these actions (a bulk action counts every candidate in it). Any person counts, not only the job's hiring team. Action rows show the share of open jobs with that kind of action; they overlap, so they do not sum. Pairs with Recruiters Working Their Jobs. Last year not pulled (shown as -). Goal 50%. Shared definitions: mbr/rx/definitions.md.

## Owner notes

Not shown on the slide. Data status, open questions, who to ask.

- Data: live since 2026-12-05, 12 months (Dec 2025 – Nov 2026) and weeks W43–W48 from the shared Snowflake tables. Nov 2026: 26.7% of 332K open jobs active (weeks about 15%). To check: Logistics active falls 32% → 16% (Aug → Nov) and IT services dips in May (23% vs 38%); likely one large account.
- Refresh (how we pull it): `pipeline/load_north_star.py` tops up `CID.KPI_SCHEMA.RX_MBR_NS_ACTIONS`, `RX_MBR_NS_STATUS` and `RX_MBR_NS_OPEN_JOBS` (one statement per month on CID_FLASH), `pipeline/download.py --north-star-only` copies them locally, `../../north_star_refresh.py <data>/rx-north-star.sqlite` writes data.json for 02, 03 and 15 together. Steps and table details: `../../pipeline/README.md`.
- Open questions: 
