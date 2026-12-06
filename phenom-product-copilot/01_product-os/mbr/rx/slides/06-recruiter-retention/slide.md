---
title: Recruiter Retention
section: Adoption (Platform)
owner: TBD
status: draft
---

## Question

Of the recruiters active in Phenom, how many come back the next period?

## Data source panel

Shown when someone clicks **Data source** on the slide. `### ` headings make it the structured pop-up (build.py `md_html`); rules every slide shares live in `intro.md`.

### What this slide shows

Of the recruiters active in Phenom in one period, how many come back in the next.

> **Return rate** (the chart) = returned this period ÷ active recruiters in the period before

### How we count returning recruiters

1. **Hiring-team recruiter** — Recruiter or Sourcer on the hiring team of at least one open job at the end of the period before.
2. **Registered** — Also has any role in the CRM section of Service Hub, matched on email.
3. **Active (base)** — Also did at least one business action in the period before.
4. **Returned** — Did at least one business action again in this period. A place on an open job's hiring team is not needed again.

### Rows on this slide

| Row | How it is calculated |
|---|---|
| Active recruiters (base) | Step 3: the starting group |
| Returned this period | Step 4 |
| Did not return | Base − returned |
| Return rate (%) | Returned ÷ base (the chart) |
| By customer type — return rate (%) | Return rate for Phenom x ATS and Phenom Hire |
| By tier — return rate (%) | Return rate for each tier |

### Period and groups

- **Week** = last week → this week (Mon–Sun); **month** = last month → this month.
- **Accounts** with CRM bought in the month of the period before.
- **Customer type** on this slide still uses the old split: Phenom Hire = bought RX-2000 in the month. It moves to the ATS on the account with the next refresh.
- **Tier** at the end of the period before.

### Read with care

- **Older months are approximate, the rate less so.** Hiring teams and roles are today's state, so the base is understated further back. Returned and base drop together.
- **Holiday weeks dip.** W48 was Thanksgiving week.
- **No goal yet.** The old 80% goal was set for a session-based definition and is dropped until the deck lead resets it.
- **Last year is not pulled yet** (shown as -).

### Sources

| Source | Used for | Table |
|---|---|---|
| Salesforce subscriptions | Accounts with CRM bought, customer type | `OMNI_PROD.REVENUE.PRODUCT_RENEWAL_ACV_MONTHLY` |
| Accounts | Customers, tier | `OMNI_PROD.CORE.ACCOUNTS`, `ACCOUNT_HISTORY_DAILY` |
| Salesforce accounts | Subsidiaries under their parent | `CID.SALESFORCE_SCHEMA.ACCOUNT` |
| Applications | Open jobs | `CID.RAW_SCHEMA.RB_APPLICATIONS` |
| Hiring teams | Hiring-team recruiters | `CID.RAW_SCHEMA.RB_JOBS_HIRING_TEAM` |
| Service Hub roles | Registered recruiters | `DIM_SERVICEHUB_USERS_PRODUCTS_ROLES`, `RB_CRM_USER_PROFILE` |
| CRM clickstream | Business actions, both periods | `CID.RAW_SCHEMA.BEACON_CLICK_STREAM_DATA` (CRM events) |

## Owner notes

Not shown on the slide. Data status, open questions, who to ask.

- Data: `python3 refresh.py` (this folder) pulls from Snowflake into the same local SQLite file as slide 04 (table `rx06_account_period`, account-level, never committed) and rebuilds data.json; it only pulls missing periods. `--year py` for last year, `--json-only` to rebuild without Snowflake.
- Replaced 2026-12-04: the previous draft (Rama) used `KPI_SCHEMA.RECRUITER_METRICS` / `RX_WBR_SUMMARY_DATA.ACTIVE_USERS` (any session = active, all users, no CRM-bought filter), a Feb–Nov window, 2-way / 1-way HSI segments, and had no person lists after mid-August, so Jul–Nov were blank. Its SQL, pulls and previous data.json / slide.md are in `02_personal-os/outputs/mbr-rx/rama-2026-12-04/06-recruiter-retention/`.
- Goal: the old 80% goal was set for the session-based definition and is dropped until the deck lead resets it on this one.
- Result (2026-12-04 pull): return rate 91.9% in Nov (of 15,898 active in Oct, 14,603 active again); weekly 90–91%, W48 87.3% (Thanksgiving week). Phenom Hire 94.9%, Phenom x ATS 91.6% in Nov.
