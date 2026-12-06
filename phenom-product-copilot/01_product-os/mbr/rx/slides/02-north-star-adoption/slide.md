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

Recruiters working their jobs = working recruiters ÷ registered recruiters. Registered recruiter = Recruiter or Sourcer on the hiring team of ≥1 open job with a CRM-licensed role in Phenom (matched on email). Working recruiter = registered recruiter with ≥25 candidates moved on their own open jobs in the window: the trailing 4 weeks for weekly points, the calendar month for monthly points. Open job = ≥5 applications in the 4 weeks before the measurement date. Key actions = hiring status change, reject, recruiter-initiated apply, interview request, screening invite and screening evaluation, made by a person in Phenom on a job; ATS sync, automations, interview status updates, notes, email and SMS do not count. Candidates moved = each candidate counts once per job, person and day across these actions (a bulk action counts every candidate in it). The breakdown table shows the share of registered recruiters at other bars (≥1, ≥5, ≥10, ≥25, ≥50 candidates) and with ≥8 active days. Hiring managers and Phenom staff out. Hiring teams are today's state, so older months are approximate. Last year not pulled (shown as -). Goal 70% to be re-set for the ≥25 bar. Sources: RB_RECRUITER_ACTIVITY, RB_VIDEO_SCREENS, RB_VIDEO_ASSESSMENT_EVALUATE_INFO, RB_APPLICATIONS, RB_JOBS_HIRING_TEAM, RB_CRM_USER_PROFILE, OMNI_PROD. Shared definitions: mbr/rx/definitions.md.

## Owner notes

Not shown on the slide. Data status, open questions, who to ask.

- Data: live since 2026-12-05, 12 months (Dec 2025 – Nov 2026) and weeks W43–W48 from the shared Snowflake tables. Read with care: registered recruiters grow 16.0K → 19.8K and working 22% → 35% over the year; hiring teams are today's state, so older months are understated. Nov 2026: 35.1% working (6.9K of 19.8K).
- Refresh (how we pull it): `pipeline/load_north_star.py` tops up `CID.KPI_SCHEMA.RX_MBR_NS_ACTIONS`, `RX_MBR_NS_STATUS` and `RX_MBR_NS_OPEN_JOBS` (one statement per month on CID_FLASH), `pipeline/download.py --north-star-only` copies them locally, `../../north_star_refresh.py <data>/rx-north-star.sqlite` writes data.json for 02, 03 and 15 together. Steps and table details: `../../pipeline/README.md`.
- Open questions: 
- Definition changed 2026-12-04: ≥25 key actions (was ≥5) and denominator = registered recruiters (was all hiring-team recruiters). The mock values and the core team export (53.8% → 54.8%) used the old definition and are no longer comparable.
