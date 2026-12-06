---
title: Profile Corrections
section: Adoption (Profile)
owner: TBD
status: draft
---

## Question

How often do recruiters have to fix a candidate profile by hand before they can use it?

## Data source panel

Shown when someone clicks **Data source** on the slide. `### ` headings make it the structured pop-up (build.py `md_html`); rules every slide shares live in `intro.md`.

### What this slide shows

How often recruiters have to fix a candidate profile by hand. Lower is better: the platform should deliver profiles recruiters can use without retyping.

> **Corrected (%) of viewed** (the chart) = unique viewed profiles corrected by hand in the period ÷ unique profiles viewed in the period

### How we count corrections

A profile counts as corrected when a person saved a hand edit of the candidate's profile in the same period it was viewed. Not counted: edits by the ATS sync, automations or fastTrack, duplicate merges, notes, tags and skills, and Phenom staff.

### Rows on this slide

| Row | How it is calculated |
|---|---|
| Profiles viewed (K) | Unique profiles viewed in the period (per account, full profile or side panel) |
| Corrected by hand (K) | Viewed profiles with at least one hand edit in the period |
| Corrected (%) of viewed | Corrected ÷ viewed |
| Edits per corrected profile | Saved hand edits ÷ corrected profiles |
| What was corrected: work experience, other profile fields | Share of corrected profiles with a work-experience edit, and without one; the two add up to 100% |
| By customer type | Corrected (%) for Phenom x ATS and Phenom Hire customers |
| Spread across accounts | Lower quartile, median and upper quartile of the account rates (accounts with 200+ viewed profiles) |

### Period and groups

- **Week** = that week alone (Mon–Sun); **month** = the calendar month (see Read me first). Profiles are unique in the period, so a month is not the sum of its weeks.
- Last 6 weeks and 12 months; last year not pulled (shown as -).
- **US customers only**, the only region where a profile view carries the candidate.

### Read with care

- **The edited field is not recorded.** A hand edit is logged without saying which field changed, so the agreed four core fields (name, contact details, education, work experience) cannot be separated yet. Only work experience has its own event. Product follow-up: log the edited field on the profile edit event.
- **No goal yet.** The aim is close to zero.

### Sources

| Source | Used for | Table |
|---|---|---|
| Recruiter activity | Hand edits of the profile (PROFILE_EDIT, CRM_EDIT_CANDIDATE) | `CID.RAW_SCHEMA.RB_RECRUITER_ACTIVITY` |
| CRM actions (clickstream) | Work-experience edits, profile views | `CID.RAW_SCHEMA.FACT_CRM_OVERALL_ACTIONS` (US, `PSON_EVENTS`) |
| Shared tables | Loaded copies used by this slide | `CID.KPI_SCHEMA.RX_MBR_PROFILE_EDITS`, `RX_MBR_PROFILE_PAGE_VIEWS` |

## Owner notes

Not shown on the slide. Data status, open questions, who to ask.

- Data: live, refreshed 2026-12-05 by `refresh.py` from `CID.KPI_SCHEMA.RX_MBR_PROFILE_EDITS` (built by `../../profile_corrections.sql`) and `RX_MBR_PROFILE_PAGE_VIEWS`. The team member's query (all queries/11) did not work: ACTION_VALUE is empty on PROFILE_EDIT, so its field split put every edit into "Other", and the clickstream save event has no candidate, so it never joined. Mock goal (≤2%) and top-10 customers table dropped for now.
- Refresh (how we pull it): `pipeline/load_profile.py --edits-only` tops up `CID.KPI_SCHEMA.RX_MBR_PROFILE_EDITS` (one statement per month, from `../../profile_corrections.sql`), then `python3 refresh.py` in this folder reads Snowflake directly and writes data.json (no local copy needed). First read: 1.65% corrected in Nov 2026 (1.9–2.1% until Sep); account median only about 0.45%, so a few accounts drive most corrections; work experience is 3–6% of corrected profiles.
- Decided 2026-12-05: correction = any hand edit by a person (the four-field rule cannot be measured yet); field table = work experience vs other profile fields.
- Decided 2026-12-05: corrections = hand edits to name, contact details, education and work experience only; duplicate merges and other fields are out. Mock rows "Duplicate / merge fix" and "Other profile fields" removed, shares rescaled.
- Open questions: 
