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

Made in Phenom = hiring status changes made in Phenom ÷ all hiring status changes on applications, for Phenom x ATS customers (headline); Phenom Hire is shown as its own row. The first status a new application gets (e.g. Lead > Applicant, Lead > Not Reviewed) is not counted. Synced from the ATS = changes made by the ATS sync (actor SYSTEM). Made in Phenom = manual (a person, one at a time) + bulk (a person changing 5 or more applications in the same minute) + reject (rejections made in Phenom, logged as their own event) + automation + hiring managers (changes in the Phenom Hiring Manager solution not already in the activity log). These rows are % of all changes and sum to Made in Phenom. Week = Mon–Sun, month = calendar month. Last year not pulled (shown as -). Sources: RB_RECRUITER_ACTIVITY, RB_HRM_ACTIVITIES_OF, OMNI_PROD. Open check with Integration Experience: a 2-way integration may echo a Phenom change back as a sync. Shared definitions: mbr/rx/definitions.md.

## Owner notes

Not shown on the slide. Data status, open questions, who to ask.

- Data: live since 2026-12-05, 12 months (Dec 2025 – Nov 2026) and weeks W43–W48 from the shared Snowflake tables. Nov 2026: 16.4% of Phenom x ATS status changes made in Phenom (11.6% in Dec 2025); automation share rose 0.6% → 3.3%. To check: Phenom Hire shows 100.0% Dec–Aug (no synced rows), then 96%. Mahendra's earlier query (`all queries/15`) is replaced by the `row_type = 'status'` rows of `../../north_star_actions.sql`.
- Refresh (how we pull it): `pipeline/load_north_star.py` tops up `CID.KPI_SCHEMA.RX_MBR_NS_ACTIONS`, `RX_MBR_NS_STATUS` and `RX_MBR_NS_OPEN_JOBS` (one statement per month on CID_FLASH), `pipeline/download.py --north-star-only` copies them locally, `../../north_star_refresh.py <data>/rx-north-star.sqlite` writes data.json for 02, 03 and 15 together. Steps and table details: `../../pipeline/README.md`.
- Decided 2026-12-05: headline = Phenom x ATS customers only (Phenom Hire as its own row); rejections made in Phenom (REJECTEDPROFILE by a person) count, shown as their own "in Phenom — reject" row; the first status of a new application (from empty or a Lead status) is ignored completely; hiring-manager status changes in the Hiring Manager solution count as made in Phenom (own row); customer type from the ATS on the account. Pull: row_type 'status' in ../../north_star_actions.sql.
- Found 2026-12-05 (one-hour samples, 18 Nov): (a) SYSTEM is not only the ATS sync: "Lead > Applicant / New / Not Reviewed" rows are new applications landing (21% of SYSTEM rows for x ATS, 87% for Hire) and should be excluded as they are not status changes. (b) Hiring-manager status changes from the Hiring Manager solution are logged in `RB_HRM_ACTIVITIES_OF` (CHANGE_CANDIDATE_JOB_STATUS, SOURCE = HRM), about half of them are not in `RB_RECRUITER_ACTIVITY` at all; add them as a "by hiring managers" row. (c) The RX-2000 flag marks 49 accounts but only 18 of them run Phenom Hire as their ATS (CORE.ACCOUNTS.ATS); with ATS = 'Phenom Hire' and new applications excluded, Hire is 93% made in Phenom (the rest is AI CV-screening steps, also Phenom). (d) `RB_APPLICATION_HISTORY` is not a full status log (about 38K rows a day vs 4.4M status-change rows, no actor); `RB_HSI_HIRING_STATUS_SUMMARY` only has ATS sync run totals.
- To fix in the next pull: (1) Phenom rejections (REJECTEDPROFILE, ~98K a day by people) are not counted as status changes; decide whether a reject is a status change. (2) Dec 2024 / Jan 2025 (6.2%, 1.0%) and Dec 2025 Phenom Hire (70.4%) look like load gaps; check before showing last year. (3) The bulk split applies the US/CA clickstream share to all regions; a same-minute signature in the activity table (≥5 changes by one person in a minute) gives a lower bulk share (~21% vs ~55% of person changes in a 30-min sample) — check. (4) 2-way integrations may echo a Phenom change back as a SYSTEM change, counting it twice; ask Integration Experience.
- Open questions: confirm with Integration Experience that SYSTEM is the ATS sync for both 1-way and 2-way customers. The activity row has no bulk flag; bulk is the share of hiring-status events whose feature is Bulk Status Change. 
