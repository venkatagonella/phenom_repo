---
title: Profile Effort — Top 5 Actions
section: Adoption (Profile)
owner: TBD
status: draft
---

## Question

How long does it take from opening a profile to the first key action?

## Data source panel

Shown when someone clicks **Data source** on the slide. `### ` headings make it the structured pop-up (build.py `md_html`); rules every slide shares live in `intro.md`.

### What this slide shows

How long a recruiter needs from opening a candidate profile to the first of the top 5 key actions on it.

> **Time to the first key action** (the chart) = median seconds from profile open to the first top-5 key action, over all profile views that reached one

### How we count the time

1. **Profile view starts** — The recruiter opens a candidate profile, as the full profile or the side panel.
2. **First key action** — The first of the top 5 actions on that candidate in the same profile view. Time and clicks are counted up to this action.
3. **Profile view ends** — At the first event on another candidate, after 10 minutes without any event, or at the end of the session. A view that ends without a top-5 action is left out.

### Rows on this slide

| Row | How it is calculated |
|---|---|
| Key actions completed from a profile (M) | Profile views that reached one of the top 5 actions |
| Median time to the first key action (s) | Headline: median over all those profile views, so each action weighs by its volume |
| Hiring status change, recruiter-initiated apply, forward profile, 1:1 email to candidate, invite to interview | Median seconds when that was the first key action; the share in brackets is its part of the top 5 |
| Clicks to the first key action | For reference: average clicks up to the first key action, in total and per action. System telemetry, page loads and events the page fires on its own do not count. |

### Period and groups

- **Week** = that week alone (Mon–Sun); **month** = the calendar month. Last 6 weeks and 12 months; last year not pulled (shown as -).
- **Top 5 actions** only. Swap in invite to screening if it outranks interview invites in volume.
- **US customers only**, the only region where a profile view carries the candidate.

### Read with care

- **Close approximation for now.** The data still ends a view after 30 minutes without activity and records the first action of any kind. Until the query changes, the slide uses views whose first action is a top-5 action and leaves out actions more than 10 minutes after the open (5% of them).
- **"Key action" here means a profile action.** It is not the job-level key action on the Read me first page.
- **Views end after 10 minutes without activity.** Longer gaps would make time and clicks explode; a recruiter rarely stays on one profile longer.
- **No goal yet.** The old goal (4 clicks) does not apply to time.

### Sources

| Source | Used for | Table |
|---|---|---|
| CRM actions (clickstream) | Profile views, key actions, time, clicks | `CID.RAW_SCHEMA.FACT_CRM_OVERALL_ACTIONS` (US, `PSON_EVENTS`) |
| Accounts | Customers only | `OMNI_PROD.CORE.ACCOUNTS` |

## Owner notes

Not shown on the slide. Data status, open questions, who to ask.

- Data: live, approximate, since 2026-12-05 from `RX_MBR_PROFILE_PAGE_VIEWS`. Until `../../profile_page_views.sql` has the 10-minute cut-off: first action must be a top-5 action; actions over 600 s after the open dropped (5.1% in Nov). Headline about 30–34 s; status change 23–27 s, interview invite 73–87 s. Clicks: the interview dialog counts every scheduling step (about 38 clicks); April 2026 runs high on clicks for every action (likely tracking).
- Refresh (how we pull it): `pipeline/load_profile.py` tops up `CID.KPI_SCHEMA.RX_MBR_PROFILE_PAGE_VIEWS` (one statement per day), `pipeline/download.py --profile-only` copies it locally, `../../profile_refresh.py` writes data.json for 08, 09 and 10 together. Steps and table details: `../../pipeline/README.md`.
- Decided 2026-12-05: headline = median seconds from profile open to the first key action, top 5 actions only (was average clicks over every profile action, incl. SMS and screening invites); a profile view ends after 10 minutes without activity (was 30). Clicks stay as a reference table. Mock data reshaped to match.
- To do in the query (`query.sql`, `../../profile_page_views.sql`, both have pending edits from another thread): set the idle cut-off to 10 minutes, restrict the headline to the top 5 actions, output median seconds.
- Open questions: goal for the time headline. 
