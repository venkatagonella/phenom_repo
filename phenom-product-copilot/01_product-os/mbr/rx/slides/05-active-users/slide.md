---
title: Active Users
section: Adoption (Platform)
owner: TBD
status: draft
---

## Question

How many people actually work in Phenom, and how many of them are recruiters working open jobs?

## Data source panel

Shown when someone clicks **Data source** on the slide. `### ` headings make it the structured pop-up (build.py `md_html`); rules every slide shares live in `intro.md`.

### What this slide shows

How many people do real work in Phenom CRM, and how many of them are recruiters working open jobs.

> **Active CRM users** (the chart) = people with a CRM role and at least one business action at the account in the period

### How we count active CRM users

1. **CRM role** — Any role in the CRM section of Service Hub, not disabled, matched on email.
2. **Active CRM user** — Also did at least one business action at the account in the period. Logins, views, page loads and ATS sync changes do not count.
3. **Active recruiter on a hiring team** — Also a Recruiter or Sourcer on the hiring team of at least one open job (5+ applications in 4 weeks).

Everyone else is an **other active CRM user**: on no open job's hiring team, for example people sourcing, working pipelines or events, or leading a team.

### Rows on this slide

| Row | How it is calculated |
|---|---|
| All active CRM users | Steps 1–2 (the chart) |
| ↳ Active recruiters on a hiring team | Step 3 |
| ↳ Other active CRM users | All active CRM users − active recruiters on a hiring team |
| Registered recruiters | Recruiter or Sourcer on an open job's hiring team with any CRM role in Service Hub |
| ↳ Used CRM in the last 12 months | Registered recruiters with at least one business action in the 12 months up to the period end: the base for adoption |
| Active recruiters | Registered recruiters with at least one business action in the period (same as step 3) |
| Active ÷ registered (%) | Active ÷ registered recruiters who used CRM in the last 12 months (same base as account adoption) |
| By tier — active ÷ registered recruiters (%) | The same ratio for each tier |
| Top 5 / Bottom 5 customers | Largest growth / decline in active CRM users, last complete month against the month before. Names show only in the deck built locally |

### Period and groups

- **Week** = that week alone (Mon–Sun); **month** = the calendar month. People are unique in the period, so a month is not the sum of its weeks.
- **Chips** (All, Phenom x ATS, Phenom Hire) filter the whole slide.
- **Customer type** on this slide still uses the old split: Phenom Hire = bought RX-2000 in the month. It moves to the ATS on the account with the next refresh.
- **Tier** at the end of the period.

### Read with care

- **The total does not depend on hiring teams; the split does.** Hiring teams are today's state, so for older months the split leans to "other active CRM users". The latest weeks and months are reliable.
- **Older months are somewhat low.** CRM roles are today's, so people who have since lost their role are missing: Mar → Nov rose 20% here against 10% at Customer Success.
- **Close to Customer Success's CRM active users.** They count anyone with a CRM event in a rolling 30 days.
- **Last year is not pulled yet** (shown as -).

### Sources

| Source | Used for | Table |
|---|---|---|
| Salesforce subscriptions | Accounts with CRM bought, customer type | `OMNI_PROD.REVENUE.PRODUCT_RENEWAL_ACV_MONTHLY` |
| Accounts | Customers, tier | `OMNI_PROD.CORE.ACCOUNTS`, `ACCOUNT_HISTORY_DAILY` |
| Salesforce accounts | Subsidiaries under their parent | `CID.SALESFORCE_SCHEMA.ACCOUNT` |
| Applications | Open jobs | `CID.RAW_SCHEMA.RB_APPLICATIONS` |
| Hiring teams | Hiring-team recruiters | `CID.RAW_SCHEMA.RB_JOBS_HIRING_TEAM` |
| Service Hub roles | CRM role, registered recruiters | `DIM_SERVICEHUB_USERS_PRODUCTS_ROLES`, `RB_CRM_USER_PROFILE` |
| CRM clickstream | Business actions | `CID.RAW_SCHEMA.BEACON_CLICK_STREAM_DATA` (CRM events) |

## Owner notes

Not shown on the slide. Data status, open questions, who to ask.

- Data: `python3 build_data.py` (this folder) rebuilds data.json from the local file slide 04's `refresh.py` fills (no Snowflake call). Top/bottom 5 in the committed overlay `../../overlays/05-active-users.json` with account IDs only; `build.py` swaps in the names locally; data.json keeps placeholders.
- Replaced 2026-12-04: Rama's version (moved to `02_personal-os/outputs/mbr-rx/rama-2026-12-04/05-active-users/`) counted anyone with an action in `FACT_CRM_OVERALL_ACTIONS` × `RX_WBR_ACTION_DEFINITION` (includes profile views), all users minus hiring-manager personas, on the old CUSTOMER_SKU_ACV CRM list matched by account name; 25.1K in Nov. Persona breakdown dropped: 18K of 25K people had no usable persona. User-level tier replaced by account tier.
- Changed 2026-12-05: headline = all active CRM users (any CRM role + business action), split into active recruiters on a hiring team and one generic "other" row (no role split: Service Hub role names are too inconsistent). Reason: hiring teams have no history in Snowflake, so the hiring-team count drifts up over the months (Mar → Nov 2026: hiring-team recruiters +33%, open jobs +8%, Customer Success active users +10%); the total does not depend on hiring teams. `all_active` comes from slide 04's `refresh.py` (column in `rx04_account_period`).
- Definition changed 2026-12-04: active recruiters are counted among registered recruiters (shared funnel, definitions.md §4); weeks are single weeks.
- Result (2026-12-05 pull): 23,955 active CRM users in Nov (Customer Success 23,770 on 30 Nov): 15,552 active recruiters on a hiring team (72.5% of 21,442 registered) + 8,403 others. Weeks W43–W47 19.2–19.5K, W48 18.0K (Thanksgiving week). Months Dec 2025 → Nov 2026: 16.8K → 24.0K; the total also uses today's CRM roles, so older months are somewhat low (Mar → Nov +20% here against +10% at Customer Success).
