---
title: License Coverage
section: Adoption (Platform)
owner: TBD
status: draft
---

## Question

Of the recruiters on the hiring team of an open job, how many can actually work in Phenom?

## Data source panel

Shown when someone clicks **Data source** on the slide. `### ` headings make it the structured pop-up (build.py `md_html`); rules every slide shares live in `intro.md`.

### What this slide shows

Of the recruiters on an open job's hiring team, how many have a CRM role and can work their jobs in Phenom.

> **License coverage** (the chart) = registered recruiters ÷ hiring-team recruiters

### How we count coverage

1. **Hiring-team recruiter** — Recruiter or Sourcer on the hiring team of at least one open job, from the ATS sync or set in Phenom.
2. **Registered recruiter** — Also an enabled Service Hub user with any role in the CRM section, matched on email. Logging in is not required.

A low number means hiring work happens without a Phenom seat (a coverage gap, possibly an upsell), not low adoption. Use is measured on Active Accounts, Active Users and North Star — Adoption.

### Rows on this slide

| Row | How it is calculated |
|---|---|
| Hiring-team recruiters | Step 1 |
| Registered recruiters | Step 2 |
| Not registered (gap) | Hiring-team − registered recruiters |
| License coverage (%) | Registered ÷ hiring-team recruiters (the chart) |
| Accounts with open jobs | Accounts with CRM bought and at least one hiring-team recruiter on an open job |
| 75%+ covered, 50–75% covered, 25–50% covered, Under 25% covered | Accounts by their own coverage; each account counted once |
| Accounts 75%+ covered (%) | Accounts 75%+ covered ÷ accounts with open jobs |
| By customer type, by tier | License coverage for each group |
| Top 5 / Bottom 5 customers | Highest / lowest coverage in the latest month, among accounts with 100+ hiring-team recruiters; also shows active recruiters and CRM seats bought. Names show only in the deck built locally |

### Period and groups

- **Week** and **month** = the state at the measurement date (the Sunday, or the last day of the month). Nothing here counts activity, so a week and a month give similar values.
- **Customer type** on this slide still uses the old split: Phenom Hire = bought RX-2000 in the month. It moves to the ATS on the account with the next refresh.
- **Tier** at the measurement date.

### Read with care

- **Older months are approximate.** Hiring teams and roles are today's state, so counts are understated further back. Coverage is less affected, because hiring-team and registered recruiters drop together.
- **Registered is matched on email.** A recruiter whose ATS email differs from their Phenom login counts as not registered. Service Hub roles were last updated on 7 Nov 2026.
- **The gap is concentrated.** Accounts under 25% covered hold most of it; usually CRM was bought for one team while the ATS sync puts every recruiter on hiring teams.
- **Last year is not pulled yet** (shown as -).

### Sources

| Source | Used for | Table |
|---|---|---|
| Salesforce subscriptions | Accounts with CRM bought, seats, customer type | `OMNI_PROD.REVENUE.PRODUCT_RENEWAL_ACV_MONTHLY` |
| Accounts | Customers, tier | `OMNI_PROD.CORE.ACCOUNTS`, `ACCOUNT_HISTORY_DAILY` |
| Salesforce accounts | Subsidiaries under their parent | `CID.SALESFORCE_SCHEMA.ACCOUNT` |
| Applications | Open jobs | `CID.RAW_SCHEMA.RB_APPLICATIONS` |
| Hiring teams | Hiring-team recruiters | `CID.RAW_SCHEMA.RB_JOBS_HIRING_TEAM` |
| Service Hub roles | Registered recruiters | `DIM_SERVICEHUB_USERS_PRODUCTS_ROLES`, `RB_CRM_USER_PROFILE` |
| CRM clickstream | Active recruiters (top and bottom 5) | `CID.RAW_SCHEMA.BEACON_CLICK_STREAM_DATA` (CRM events) |

## Owner notes

Not shown on the slide. Data status, open questions, who to ask.

- Data: `python3 build_data.py` (this folder) rebuilds data.json from the local file slide 04's `refresh.py` fills (same account × period rows; no Snowflake call). SQL: `../04-active-accounts/query.sql`. For last year run `python3 ../04-active-accounts/refresh.py --year py` first. Built 2026-12-04 for W43–W48 and Dec 2025–Nov 2026.
- Result (Nov 2026): 56,530 hiring-team recruiters, 21,443 registered, coverage 37.9% (Dec 2025: 39.2%). 35,087 not registered. Re-pulled 2026-12-04 with the CRM-role rule (any CRM role in Service Hub) and sub-account roll-up; before that it read 34.9%.
- The gap is concentrated: 46 of 443 accounts are under 25% covered and hold 81% of the gap; the 10 largest-gap accounts hold 68% (23,968). Without those 10 accounts coverage is 64.2%. 305 accounts (69%) are 75%+ covered.
- Pattern: low-coverage accounts bought CRM for one team while the ATS sync puts every recruiter on hiring teams. That is a scope or upsell question for Account Management, not an adoption problem. Phenom Hire is 71.9% covered, Phenom x ATS 36.6%.
- Trend check: coverage fell from 40.6% to 34.9% because hiring-team recruiters grew 44% (39k to 56k) and registered 24%. Most of the growth is at accounts already live in Dec (same accounts: 41.0% to 33.0%), led by the largest-gap accounts. Confirm with Integration Experience whether hiring-team rows are removed when people leave a team; if not, the growth is partly an artifact. Today's roles applied to old months also make early months approximate.
- 80 accounts with CRM bought have no hiring-team recruiter on an open job under their own refnum (see the sub-tenant check in definitions.md §6); they are not in the denominator.
- Customers: top/bottom 5 in the committed overlay `../../overlays/07-license-coverage.json` (built by `build_data.py`) with account IDs only; `build.py` swaps in the names locally from `OMNI_PROD.CORE.ACCOUNTS`. data.json keeps Customer A–E placeholders.
- Roche was in the first bottom 5 by mistake (role "Talent Acquisition Partner" not counted, Genentech jobs missing); fixed 2026-12-04, Roche is now ~87% covered. Check any bottom-5 account against Customer Success (reconcile_cs.py in slide 04) before sharing.
- Previous draft (another thread, 2026-12-04) used "account + logged in once", Recruiter role only and the CUSTOMER_SKU_ACV CRM module list: 35.8% in W48. Replaced to follow definitions.md (licensed role, no login). Its files (SQL, pulls, previous data.json and slide.md) are all moved to `02_personal-os/outputs/mbr-rx/rama-2026-12-04/07-license-coverage/`.
- Definition changed 2026-12-04: registered = licensed CRM role, no longer "logged in at least once".
