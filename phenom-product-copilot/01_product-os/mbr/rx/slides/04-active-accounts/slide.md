---
title: Active Accounts
section: Adoption (Platform)
owner: TBD
status: draft
---

## Question

How many live customers use Phenom, and how widely across their recruiters?

## Data source panel

Shown when someone clicks **Data source** on the slide. `### ` headings make it the structured pop-up (build.py `md_html`); rules every slide shares live in `intro.md`.

### What this slide shows

How many accounts that bought CRM actually use it, and how widely across their recruiters.

> **Account adoption** (the chart) = adopted accounts ÷ live accounts

### How we count accounts

1. **Bought** — CRM seats bought in the month (RX-4001 + RX-CRM-4035, renewal value above zero).
2. **Live** — Has used CRM in production at least once by the measurement date.
3. **Active** — At least one active recruiter in the period.
4. **Adopted** — At least half of its registered recruiters who used CRM in the last 12 months were active in the period.

### Rows on this slide

| Row | How it is calculated |
|---|---|
| Total accounts (SKU) | Step 1: accounts with CRM seats bought in the month |
| Live, active, adopted accounts | Steps 2–4 |
| Live (% of bought) | Live ÷ total accounts |
| Active (% of live) | Active ÷ live accounts |
| Account adoption (% of live) | Adopted ÷ live accounts |
| Hiring-team recruiters | Recruiter or Sourcer on the hiring team of at least one open job (5+ applications in 4 weeks) |
| Registered recruiters | Hiring-team recruiters with any role in the CRM section of Service Hub |
| ↳ Used CRM in the last 12 months | Registered recruiters with at least one business action in the 12 months up to the period end: the base for adoption |
| ↳ No CRM use in the last 12 months | Registered recruiters with no business action in those 12 months |
| Active recruiters | Registered recruiters with at least one business action in the period |
| Active ÷ registered (%) | Active ÷ registered recruiters who used CRM in the last 12 months |
| CRM seats bought | Seats of RX-4001 + RX-CRM-4035 bought in the month |
| Seat use (%) | Active recruiters ÷ CRM seats bought |
| Live accounts by share of registered recruiters active | Each live account in one band: no registered recruiters, under 25%, 25–49%, 50–74%, 75%+ active; the last two together are the adopted accounts |
| By customer type, by tier | Account adoption for each group |
| Live accounts not active — why | Live accounts without an active recruiter, each once under the first reason that applies: no CRM activity at all (really inactive); CRM in use but no jobs in Phenom (CRM only, or jobs under an account we do not link); jobs but no recruiter on the hiring teams; recruiters on the teams but none with CRM access; recruiters with access but none active |

### Period and groups

- **Week** = that week alone (Mon–Sun); **month** = the calendar month. Weekly values are lower than monthly ones.
- **Customer type** on this slide still uses the old split: Phenom Hire = bought RX-2000 in the month. It moves to the ATS on the account with the next refresh.
- **Tier** at the end of the period.

### Read with care

- **Adoption counts only recruiters who used CRM in the last 12 months.** Roles are today's, so without this rule people given access later would pull older months down. Hiring teams are still today's state, so recruiter counts are understated further back.
- **Accounts with no registered recruiters count as not adopted.** The last table shows why each inactive account is inactive; many use CRM without the job pipeline, or their jobs are not linked to the account yet.
- **Seat use counts only active recruiters on open-job hiring teams.** About 24K licensed users were active in Nov in total.
- **Registered is matched on email.** A recruiter whose ATS email differs from their Phenom login counts as not registered. Service Hub roles were last updated on 7 Nov 2026.
- **Last year is not pulled yet** (shown as -).

### Sources

| Source | Used for | Table |
|---|---|---|
| Salesforce subscriptions | Accounts with CRM bought, seats, customer type | `OMNI_PROD.REVENUE.PRODUCT_RENEWAL_ACV_MONTHLY` |
| Accounts | Customers, tier | `OMNI_PROD.CORE.ACCOUNTS`, `ACCOUNT_HISTORY_DAILY` |
| Salesforce accounts | Subsidiaries under their parent | `CID.SALESFORCE_SCHEMA.ACCOUNT` |
| Daily CRM active users | Live date | `OMNI_PROD.PRODUCT.CRM_ACTIVE_USER_RATE_DAILY` |
| Applications | Open jobs | `CID.RAW_SCHEMA.RB_APPLICATIONS` |
| Hiring teams | Hiring-team recruiters | `CID.RAW_SCHEMA.RB_JOBS_HIRING_TEAM` |
| Service Hub roles | Registered recruiters | `DIM_SERVICEHUB_USERS_PRODUCTS_ROLES`, `RB_CRM_USER_PROFILE` |
| CRM clickstream | Active recruiters, live date | `CID.RAW_SCHEMA.BEACON_CLICK_STREAM_DATA` (CRM events) |

## Owner notes

Not shown on the slide. Data status, open questions, who to ask.

- Data: `python3 refresh.py` (this folder) pulls from Snowflake into a local SQLite file in the personal vault (`02_personal-os/outputs/mbr-rx/rx-mbr.sqlite`, account-level, never committed) and rebuilds data.json; it only pulls missing periods. Slides 05 and 07 read the same rows. Re-pulled 2026-12-04 with the CRM-role rule and sub-account roll-up (W43–W48 as single weeks, Dec 2025–Nov 2026). Next: `--year py`. `reconcile_cs.py` compares these numbers with Customer Success's active users per account (output to the personal vault only).
- Trend check: account adoption rose from 60.6% (Dec 2025) to 72.7% (Nov 2026) and hiring-team recruiters from 39k to 56k. Part of this may come from today's roles being applied to old months and from hiring-team rows that are never removed; sanity-check one early month before presenting the trend.
- Result (Nov 2026): 520 accounts with CRM bought; 499 live (96.0%); 415 active (83.2% of live); 355 adopted, 50%+ active (71.1% of live). Registered recruiters 21,443 of 56,530 hiring-team recruiters (37.9%, the License Coverage number); active recruiters 15,557 = 72.6% of registered, 38.6% of 40,338 seats bought. Week 48: adoption 57.1% (single week; Thanksgiving week, the other weeks 60–62%).
- Fixed 2026-12-04: registered now counts any CRM-section role in Service Hub (Roche's "Talent Acquisition Partner" was missed: 2 → 300 registered) and subsidiaries without seats roll up to their Salesforce parent (Genentech jobs under Roche). Still open: some accounts with Customer Success active users have no recruiter on an open job in our data (e.g. 4 Elite accounts); see reconcile_cs.py.
- Live source: OMNI_PROD.PRODUCT.CRM_ACTIVE_USER_RATE_DAILY (first day with CRM_ACTIVE_USERS > 0) found 485; 13 more came from the clickstream pull only (account ID not in that table).
- Check: registered is matched on email only. ATS emails that differ from the Phenom login email count as not registered. The Service Hub roles table was last updated 2026-11-07.
- Seat use counts only active recruiters on open-job hiring teams; about 24k licensed users were active in Nov in total.
- History check 2026-12-05 ("registered then" = CRM role and CRM use in the 365 days up to the period end; column `registered_then`, not on the slide): account adoption Dec 2025 → Nov 2026 is 68.8% → 76.1% (+7.3 pts) against 59.9% → 71.1% (+11.2 pts) today, so about a third of the rise comes from today's roles. Feb → Nov it is 74.8% → 76.1% (+1.3) against 65.7% → 71.1% (+5.4). Active ÷ registered then is flat at 83–84% from Feb. The Dec–Jan low may be holidays; last year would show it. Decided the same day: the slide uses it (adoption base = registered recruiters who used CRM in the last 12 months; rows ↳ used / ↳ no use). Slide 05's active ÷ registered uses the same base; License Coverage (07) keeps role-only registered, because coverage is about access.
- Bands added 2026-12-05: in Nov, 64 of 498 live accounts have no registered recruiter on an open job's hiring team and count as not adopted; among the other 434, 81.6% are adopted. The growth sits in the 75%+ band (195 → 272).
- Open-job fix 2026-12-05: applications without `APPLICATION_ID` (14 tenants in Nov, e.g. LabCorp, P&G, BAE) were counted as one application per job, so their jobs never reached 5 applications. They now count by candidate + job (`USER_ID`, else `JOBSEEKER_ACTIVITY_OBJECT_ID`). Nov: open jobs 331K → 344K, hiring-team recruiters 56.5K → 57.3K, live accounts without a registered recruiter 64 → 59, account adoption 76.1% → 76.5%. `north_star_open_jobs.sql` (another thread) still has the old rule.
- Inactive accounts table added 2026-12-05. Nov: 79 live accounts not active = 36 no CRM activity at all, 21 CRM in use without jobs in Phenom, 8 jobs without recruiters on hiring teams, 4 recruiters without CRM access, 10 recruiters with access but none active. Example: Hilton still pays for 2,001 CRM seats, but its applications stopped reaching Phenom in June 2026 (about 210K a month before) and active users fell from 75–88 to about 20; flagged for the account team.
- Clickable numbers (2026-12-05): each count in "Live accounts not active — why" opens the accounts behind it (customer, tier, CRM seats, active CRM users, open jobs, hiring-team and registered recruiters for that period). The lists live in the committed overlay `../../overlays/04-active-accounts.json` with account IDs only (`acct:<ID>`), written by `refresh.py`; `build.py` swaps in the names locally (README → Data rules); data.json carries no account IDs.
- Open questions: 
- Definition changed 2026-12-04: user-based (was ≥5 active open jobs, which overlapped North Star — Impact).
- Do not use CRM_LICENSES from OMNI_PROD.PRODUCT.CRM_ACTIVE_USER_RATE_DAILY / CHI: 2–5× the seats bought for ~220 accounts (definitions.md §2).
