# RX WBR — shared definitions

Every slide uses these definitions. A slide's `slide.md` repeats the ones it needs in its Data source panel (viewers see that text) and links here. Change a definition only in this file, through the deck lead, then update the slides that use it.

Sources and query patterns: `01_product-os/knowledge/recruiter-hub/data-context.md`. Event lists: `01_product-os/knowledge/recruiter-hub/crm-clickstream-events.md`.

Decided 2026-12-04 unless marked.

## 1. Periods

| Term | Definition |
|---|---|
| Week | ISO week, Monday to Sunday. Measurement date = the Sunday. |
| Month | Calendar month. Measurement date = the last day. |
| Shown | Last 6 complete weeks and last 12 complete months, this year vs the same period last year. |
| Threshold window | Any rule with a threshold per person or per account (≥25 key actions, ≥50% of registered recruiters) uses the **trailing 4 weeks** ending on the measurement date for weekly points, and the calendar month for monthly points. The bar then means the same thing in both views. |

## 2. Customers and accounts

| Term | Definition | Source |
|---|---|---|
| Customer | `ACCOUNT_STATUS = 'Customer'` with a `REFNUM` | `OMNI_PROD.CORE.ACCOUNTS` |
| Live CRM account | Customer with CRM seats bought in the reporting month (below) and `SUPPORT_LIVE_DATE` on or before the measurement date (no live date = counted as live) | `CORE.ACCOUNTS`, `REVENUE.PRODUCT_RENEWAL_ACV_MONTHLY` |
| CRM seats bought | `QUANTITY` of `RX-4001` (CRM User Licenses) + `RX-CRM-4035` (CRM Franchise User Licenses) with `RENEWAL_ACV > 0` in the reporting month | `REVENUE.PRODUCT_RENEWAL_ACV_MONTHLY` |
| Customer type | **Phenom Hire** = `RX-2000` with `RENEWAL_ACV > 0` in the month; otherwise **Phenom x ATS** | `REVENUE.PRODUCT_RENEWAL_ACV_MONTHLY` |
| Tier | Elite, Enterprise, Strategic Majors, Majors, as at the period end | `CORE.ACCOUNT_HISTORY_DAILY.TIER` |

Do **not** use `CRM_LICENSES` from `OMNI_PROD.PRODUCT.CRM_ACTIVE_USER_RATE_DAILY` or `OMNI_PROD.CHI.*` (the Customer Success "active user rate"). On 2026-11-30 it was exactly 2–5× the seats bought for about 220 of 529 accounts (101k vs 41k in total), most likely because multi-year contracts are counted once per contract year. Customers without CRM seats have no row there at all (50 customers), so that rate is empty for them.

## 3. Jobs

| Term | Definition |
|---|---|
| Open job | Job with ≥5 applications in the 4 weeks before the measurement date |
| Key action | A job action (create or edit the job, assign the hiring team, update the job status, add a candidate to the job) or a candidate move through the funnel (hiring status change, application move, recruiter-initiated apply, screening or interview invite) made by a person in Phenom. Logins, views, notes, email and SMS do not count. Changes made by the ATS sync or by automations do not count. |
| Active open job | Open job with ≥1 key action in the period |

## 4. Recruiter funnel

Each step is a subset of the one above. Recruiting roles only; hiring managers and Phenom staff (`%phenom%` emails) are out. A person is counted once per account (lower-cased email).

| Step | Term | Definition | Source |
|---|---|---|---|
| 1 | Hiring-team recruiter | On the hiring team of ≥1 open job, synced from the ATS or set in Phenom | `CID.RAW_SCHEMA.RB_JOBS_HIRING_TEAM` |
| 2 | Registered recruiter | Hiring-team recruiter with a Phenom user account (Service Hub) whose role counts as a CRM seat | `RB_CRM_USER_PROFILE` × `ROLE_TO_LICENSE_MAPPING.CRM_LICENSE_FLAG` |
| 3 | Active recruiter | Registered recruiter with ≥1 business action in the period (catalog §1; not system events, logins or page loads) | `CID.RAW_SCHEMA.BEACON_CLICK_STREAM_DATA`, `CRM_EVENTS` |
| 4 | Working recruiter | Registered recruiter with **≥25 key actions on their own open jobs** in the threshold window | `RB_RECRUITER_ACTIVITY`, `RB_JOB_ACTIVITIES`, clickstream job events |

Why registered recruiters are the denominator for adoption: a customer that bought CRM for 20 of its 500 recruiters has a coverage gap, not an adoption problem. Coverage is shown on its own (License Coverage) and does not pull down the adoption slides.

Logging in once is not part of "registered". Whether a registered recruiter uses Phenom is measured by steps 3 and 4.

## 5. Which slide uses what

| Slide | Calculation | Window |
|---|---|---|
| 02 North Star — Adoption | Working recruiters ÷ registered recruiters | Threshold window |
| 03 North Star — Impact | Active open jobs ÷ open jobs | Period |
| 04 Active Accounts | **Active account** = live CRM account with ≥1 active recruiter. **Broadly adopted** = active recruiters ≥50% of its registered recruiters. Headline = broadly adopted ÷ live CRM accounts. Secondary row: seat use = active recruiters ÷ CRM seats bought. Live accounts with no open job in the window are shown as their own row, not dropped. | Threshold window |
| 05 Active Users | Count of active recruiters; rate = active ÷ registered recruiters. Secondary row: recruiters with a CRM seat and ≥1 business action who are on no open job's hiring team (e.g. sourcers working leads). | Period |
| 07 License Coverage | Registered recruiters ÷ hiring-team recruiters | Period |

## 6. Open checks

| Check | Why it matters | Owner |
|---|---|---|
| The ATS sync keeps hiring-team members who have no Phenom account (e.g. email only) | If it drops them, step 1 = step 2 and License Coverage always reads 100% | Integration Experience |
| Exact `RB_JOBS_HIRING_TEAM.ROLE` values that count as recruiting roles (recruiter, sourcer, coordinator) | Defines step 1 | TBD |
| `ROLE_TO_LICENSE_MAPPING` is complete (72 of 234 roles flagged as a CRM seat) | Defines step 2 | TBD |
| 46 of 526 accounts with CRM seats (Nov 2026) have no `SUPPORT_LIVE_DATE` | Counted as live for now, so accounts still in implementation may be among them | Customer Success / Sales Ops |
| `SYSTEM` in `RB_RECRUITER_ACTIVITY` is the ATS sync | Keeps sync changes out of key actions | Integration Experience |
