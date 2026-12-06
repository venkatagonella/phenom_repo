---
title: Profile Action Rate
section: Adoption (Profile)
owner: TBD
status: draft
---

## Question

When someone opens a profile, how often does it lead to a meaningful action?

## Data source panel

Shown when someone clicks **Data source** on the slide: definition, source tables, filters, caveats.

Profile action rate = profile page views with ≥1 meaningful action on that candidate during the same page view ÷ profile page views. A page view starts when the recruiter opens a profile, either the full profile page or the side panel, and ends when they open another candidate, after 30 minutes without activity, or when the session ends. Meaningful actions: hiring status change, recruiter-initiated apply, forward profile, 1:1 email or SMS, invite to screening or interview. Not counted: bulk actions from a list, profile edits, tags and notes (collaboration — parked). Customers only, Phenom staff excluded. US only for now (the only region where page views carry the candidate). Week = Mon–Sun, month = calendar month. Last year not pulled (shown as -). Source: FACT_CRM_OVERALL_ACTIONS (clickstream).

## Owner notes

Not shown on the slide. Data status, open questions, who to ask.

- Data: live since 2026-12-05, 1 Dec 2025 – 4 Dec 2026 (23.2M page views), loaded from the first local pull into `RX_MBR_PROFILE_PAGE_VIEWS`; W47 (29.9%) matches the validated week. The mock goal (45%) and the mock lead vs applicant and persona tables were dropped; the "active profile" filter of the old definition is not applied.
- Refresh (how we pull it): `pipeline/load_profile.py` tops up `CID.KPI_SCHEMA.RX_MBR_PROFILE_PAGE_VIEWS` (one statement per day), `pipeline/download.py --profile-only` copies it locally, `../../profile_refresh.py` writes data.json for 08, 09 and 10 together. Steps and table details: `../../pipeline/README.md`.
- First findings: rate flat at 30–31% all year. 1:1 SMS share falling (6.7% of views in Dec → 4.6% in Nov). 23% of views last under 5 s with almost no action (0.4%); without them the rate would be about 39%. Recruiters opening 300+ profiles a day act on 12%, 3% of views. Phenom Hire customers act more (34–40%) than Phenom x ATS (29–31%).
- Definition changed 2026-12-05: action must happen in the same page view (was: within 24 hours); US only for now.
- Source: `CID.RAW_SCHEMA.FACT_CRM_OVERALL_ACTIONS` (`REGION_SKEY = 1`) has the view (Profile Viewed, Open Candidate Profile Page) and the action events (Change Hiring Status, Invite to Video Assessment, …) with `CANDIDATE_ID`, `PT_SESSION` and time, so one table covers it.
- Decided 2026-12-05: the side panel (Open lead detail panel) counts as a profile view; headline = full profile + side panel, with both as rows. Heavy viewers (300+ views a day) stay in. Interview invites (no candidate id on the event) are credited to the open profile. Breakdowns: page length, profiles opened per recruiter per day (persona proxy), spread across accounts.
- First read, US week 16–22 Nov 2026: 518.5K page views, 29.9% with an action (full profile 33.4%, side panel 12.9%).
- Open questions: 
