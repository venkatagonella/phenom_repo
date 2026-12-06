---
title: Profile Usage
section: Adoption (Profile)
owner: TBD
status: draft
---

## Question

How many active users work with candidate profiles — and how many take a meaningful action on them?

## Data source panel

Shown when someone clicks **Data source** on the slide. `### ` headings make it the structured pop-up (build.py `md_html`); rules every slide shares live in `intro.md`.

### What this slide shows

How many active users open candidate profiles, and how many of them act on the candidate from the profile.

> **Profile usage** (the chart) = active users who opened ≥1 profile ÷ active users

### How we count profile users

1. **Active user** — Same as the Active Users slide: any role in the CRM section of Service Hub and at least one business action in the period. Opening a profile alone does not make someone active.
2. **Profile user** — Active user who opened at least one candidate profile in the period, as the full profile or the side panel.
3. **Acts on a profile** — Profile user with at least one meaningful action on the open candidate during a profile page view (the slide 08 rule).

Meaningful actions: hiring status change, recruiter-initiated apply, forward profile, 1:1 email or SMS, screening or interview invite. Not counted: profile edits, tags, notes, passive views, and actions taken from a list or in bulk.

### Rows on this slide

| Row | How it is calculated |
|---|---|
| Active users (K) | Step 1 |
| Profile users — opened ≥1 profile (K) | Step 2 |
| Profile usage (%) | Profile users ÷ active users |
| Users with a meaningful profile action (K) | Step 3 |
| — of profile users (%) | Users with a meaningful profile action ÷ profile users |
| By customer type | Profile usage for Phenom x ATS and Phenom Hire customers |

### Period and groups

- **Week** = that week alone (Mon–Sun); **month** = the calendar month. People are unique in the period, so a month is not the sum of its weeks (see Read me first).
- Last 6 weeks and 12 months; last year not pulled (shown as -).
- **US customers only**, the only region where a profile view carries the candidate.

### Read with care

- **Approximate for now.** Profile users are counted per account and divided by that account's active users from the Active Users slide. Subsidiaries roll up to the paying account there, so a few non-US users sit in the denominator, and someone who only opens profiles counts as a profile user without being active (capped at 100% per period). An exact, person-level version follows.
- **Persona rows come later.** They need the CRM role mapping.
- **US only for now.** Other regions will be added once their page views carry the candidate.

### Sources

| Source | Used for | Table |
|---|---|---|
| CRM actions (clickstream) | Profile views, page views, meaningful actions | `CID.RAW_SCHEMA.FACT_CRM_OVERALL_ACTIONS` (US, `PSON_EVENTS`) |
| Accounts | Customers only | `OMNI_PROD.CORE.ACCOUNTS` |
| Service Hub roles | Active users (CRM role), persona | `DIM_SERVICEHUB_USERS_PRODUCTS_ROLES`, `RB_CRM_USER_PROFILE` |
| CRM clickstream | Active users (business actions) | `CID.RAW_SCHEMA.BEACON_CLICK_STREAM_DATA` (CRM events) |

## Owner notes

Not shown on the slide. Data status, open questions, who to ask.

- Data: live but approximate since 2026-12-05: profile users per account from `RX_MBR_PROFILE_PAGE_VIEWS` ÷ slide 05's active CRM users per account (`rx04_account_period` in the local file slide 04's `refresh.py` fills; pass it as the third argument of `profile_refresh.py`). Mock goal (90%) and persona table dropped. Exact person-level version: active users per person (US refnums) still to load into Snowflake.
- Refresh (how we pull it): `pipeline/load_profile.py` tops up `CID.KPI_SCHEMA.RX_MBR_PROFILE_PAGE_VIEWS` (one statement per day), `pipeline/download.py --profile-only` copies it locally, `../../profile_refresh.py` writes data.json for 08, 09 and 10 together. Steps and table details: `../../pipeline/README.md`.
- First read: monthly usage drifts down 94% (Dec) → 88% (Nov) as active users grow faster than profile users; about 64–66% of profile users act on a profile.
- Open questions: 
