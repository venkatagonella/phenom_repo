# RX WBR — shared definitions

Every slide uses these definitions. A slide's `slide.md` repeats the ones it needs in its Data source panel (viewers see that text) and links here. Change a definition only in this file, through the deck lead, then update the slides that use it.

Sources and query patterns: `01_product-os/knowledge/recruiter-hub/data-context.md`. Event lists: `01_product-os/knowledge/recruiter-hub/crm-clickstream-events.md`.

Decided 2026-12-04 unless marked. Where the data lives (shared tables `CID.KPI_SCHEMA.RX_MBR_*`) and how to load it: `pipeline/README.md`.

## 1. Periods

| Term | Definition |
|---|---|
| Week | ISO week, Monday to Sunday. Measurement date = the Sunday. |
| Month | Calendar month. Measurement date = the last day. |
| Shown | Last 6 complete weeks and last 12 complete months, this year vs the same period last year. |
| Period window | Every measure, with or without a threshold, counts activity **in that week alone** (Monday–Sunday) for a weekly point and **in the calendar month** for a monthly point (decided 2026-12-04; replaces the trailing-4-week rule). Weekly numbers are therefore lower than monthly ones and the two should not be compared directly. Exceptions: open job (§3) always looks at the 4 weeks before the measurement date; the working-recruiter bar on slide 02 (§4 step 4) uses the 4 weeks up to the Sunday for weekly points, so the same ≥25-a-month bar applies. |

## 2. Customers and accounts

| Term | Definition | Source |
|---|---|---|
| Customer | `ACCOUNT_STATUS = 'Customer'` with a `REFNUM` | `OMNI_PROD.CORE.ACCOUNTS` |
| Account with CRM bought | Customer with CRM seats bought in the reporting month (below) | `CORE.ACCOUNTS`, `REVENUE.PRODUCT_RENEWAL_ACV_MONTHLY` |
| Live account | Account with CRM bought that has **ever** used CRM in production, on or before the measurement date: first day with `CRM_ACTIVE_USERS > 0` in the pre-calculated daily table (history from 2020), or any CRM activity in the slide's own clickstream pull (catches ~13 accounts missing from that table). The support live date is not used. | `OMNI_PROD.PRODUCT.CRM_ACTIVE_USER_RATE_DAILY` (users only, not its license column), clickstream |
| Account's jobs and users | Everything under the account's refnum plus the refnums of its Salesforce child and grandchild accounts that have no CRM seats of their own (a subsidiary that pays is its own account) | `CORE.ACCOUNTS.REFNUM`, `SALESFORCE_SCHEMA.ACCOUNT.PARENT_ID` |
| CRM seats bought | `QUANTITY` of `RX-4001` (CRM User Licenses) + `RX-CRM-4035` (CRM Franchise User Licenses) with `RENEWAL_ACV > 0` in the reporting month | `REVENUE.PRODUCT_RENEWAL_ACV_MONTHLY` |
| Customer type | **Phenom Hire** = customer whose ATS on the account is Phenom Hire (`CORE.ACCOUNTS.ATS = 'Phenom Hire'`; 21 customers with a refnum in Nov 2026, 28 counting 7 customer records without a refnum, which have no usage data; the ATS field is today's value, not history); otherwise **Phenom x ATS**. Changed 2026-12-05 from the `RX-2000` subscription: 49 customers had it, but 31 of them still run another ATS, and 3 customers on Phenom Hire have no `RX-2000` (10 counting records without a refnum). Customers that bought Phenom Hire but still run another ATS count as Phenom x ATS. **Exception: the Revenue slide** keeps the subscription split (Phenom Hire = `RX-2000` with `RENEWAL_ACV > 0`; 49 customers in Nov 2026), because it reports what customers pay for; its data.json sets `"customerType": "sku"`. Every slide that shows the split carries the same info pop-up (build.py `CUSTOMER_TYPE_INFO`); a slide refreshed on the new split sets `"customerType": "ats"` in its data.json. | `OMNI_PROD.CORE.ACCOUNTS` |
| Tier | Elite, Enterprise, Strategic Majors, Majors, as at the period end | `CORE.ACCOUNT_HISTORY_DAILY.TIER` |

Do **not** use `CRM_LICENSES` from `OMNI_PROD.PRODUCT.CRM_ACTIVE_USER_RATE_DAILY` or `OMNI_PROD.CHI.*` (the Customer Success "active user rate"). On 2026-11-30 it was exactly 2–5× the seats bought for about 220 of 529 accounts (101k vs 41k in total), most likely because multi-year contracts are counted once per contract year. Customers without CRM seats have no row there at all (50 customers), so that rate is empty for them.

## 3. Jobs

| Term | Definition |
|---|---|
| Open job | Job with ≥5 applications in the 4 weeks before the measurement date. An application without `APPLICATION_ID` (some tenants, e.g. LabCorp, P&G, BAE) counts by candidate + job (fixed 2026-12-05) |
| Key action | **North Star set (lean v1, decided 2026-12-05)**, made by a person in Phenom on a job: hiring status change, reject, recruiter-initiated apply, interview request sent (`RB_RECRUITER_ACTIVITY` `CHANGEDJOBSTATUS`, `REJECTEDPROFILE`, `JOBAPPLIEDBYRECRUITER`, `SCHEDULEDINTERVIEW`), screening invite sent by a recruiter (`RB_VIDEO_SCREENS`, `ORIGINATOR = 'recruiter'`) and screening evaluation made in the CRM (`RB_VIDEO_ASSESSMENT_EVALUATE_INFO`, `ORIGINATOR = 'crm'`). Not counted: job edits, notes, email, SMS, tags, logins, views; changes by the ATS sync (`RECRUITER_NAME = 'SYSTEM'`), automations or implicit rows; hiring managers. A row without an email gets it from the user profile via the user ID. |
| Candidates moved | Distinct candidates with ≥1 key action, per account × job × person × day; summed over the days of the window |
| Active open job | Open job with ≥1 key action in the period (that week alone, or the calendar month) |

## 4. Recruiter funnel

Each step is a subset of the one above. Recruiting roles only; hiring managers and Phenom staff (`%phenom%` emails) are out. A person is counted once per account (lower-cased email).

| Step | Term | Definition | Source |
|---|---|---|---|
| 1 | Hiring-team recruiter | On the hiring team of ≥1 open job, synced from the ATS or set in Phenom | `CID.RAW_SCHEMA.RB_JOBS_HIRING_TEAM` |
| 2 | Registered recruiter | Hiring-team recruiter with **any role in the CRM section** of Service Hub (whatever the role is called), not disabled | `CID.RAW_SCHEMA.DIM_SERVICEHUB_USERS_PRODUCTS_ROLES` (`PRODUCT_TYPE = 'candidate-app'`), plus CRM roles in `RB_CRM_USER_PROFILE` for tenants that table does not cover |
| 3 | Active recruiter | Registered recruiter with ≥1 business action in the period (catalog §1; not system events, logins or page loads) | `CID.RAW_SCHEMA.BEACON_CLICK_STREAM_DATA`, `CRM_EVENTS` |
| 4 | Working recruiter | Registered recruiter with **≥25 candidates moved on their own open jobs** (§3) in the calendar month, or in the 4 weeks up to the Sunday for a weekly point (decided 2026-12-05; replaces ≥10 key actions). Slide 02 also shows the bars ≥1 / ≥5 / ≥10 / ≥50 and ≥8 active days | `CID.KPI_SCHEMA.RX_MBR_NS_ACTIONS` + `RX_MBR_NS_OPEN_JOBS` (built from the sources in §3) |

**Adoption base (decided 2026-12-05):** adoption ratios (account adoption on 04, active ÷ registered on 05) divide by registered recruiters who also did ≥1 business action in the 365 days up to the measurement date (`registered_then` in slide 04's refresh). Reason: roles are today's state, so role-only registered counts people in old months who only got access later; the test showed account adoption Dec 2025 → Nov 2026 at +7.3 pts on this base against +11.2 pts role-only, and flat (+1.3 pts) from Feb. Registered recruiters with no CRM use in 12 months are shown as their own row. Coverage (07) keeps role-only registered. Role assignment dates are not usable: `RB_CRM_USER_PROFILE.CREATED_DATE` stops in Oct 2024 and Service Hub has no deactivation dates.

Why registered recruiters are the denominator for adoption: a customer that bought CRM for 20 of its 500 recruiters has a coverage gap, not an adoption problem. Coverage is shown on its own (License Coverage) and does not pull down the adoption slides.

Logging in once is not part of "registered". Whether a registered recruiter uses Phenom is measured by steps 3 and 4. (`FIRST_LOGIN_DATE` is also unreliable: empty for about a third of users active in Nov 2026.)

How to build the steps (tested 2026-12-04, slide 04 `query.sql`):
- Step 1: `ROLE IN ('Recruiter','Sourcer')`, added to the team on or before the measurement date. **History limit (checked 2026-12-05):** `RB_JOBS_HIRING_TEAM` holds today's teams only, with no removal date, and the ATS sync keeps rewriting them even on closed jobs (of 265K jobs open in Nov 2025 and quiet since Mar 2026, 96% of recruiter rows were rewritten after the job went quiet, and 9% of the jobs got a recruiter "added" weeks later, almost all by the ATS). People who left a team are gone, and later additions fail the date filter, so step 1 is understated for past periods, more so the further back: open jobs with a recruiter added by month end were 66% in Nov 2025 against 86% in Nov 2026 (79% and 87% counting today's team). Absolute hiring-team counts therefore drift up over the months (Mar → Nov 2026: +33% against +8% open jobs and +10% Customer Success active users). Ratios with hiring-team people on both sides (coverage, active ÷ registered, return rate) are less affected. Every slide that uses step 1 says so; the latest weeks and months are reliable. A daily hiring-team snapshot would fix it (later, §6).
- Step 2 (changed 2026-12-04): any role in the CRM section of Service Hub counts. Two sources, because neither is complete: (a) `DIM_SERVICEHUB_USERS_PRODUCTS_ROLES` with `PRODUCT_TYPE = 'candidate-app'` and `ENABLED` (matches the Service Hub screen, but whole tenants are missing, e.g. GSK, Bechtel, Corning, BMO in Nov 2026); (b) any role of type "Candidate App" in `RB_CRM_USER_PROFILE.CURRENT_ROLES` (else `ROLES`, JSON strings), unless (a) lists the person as disabled. The old rule (only roles flagged in `ROLE_TO_LICENSE_MAPPING.CRM_LICENSE_FLAG`) missed customer-specific roles: in Nov 2026, 729 people working in CRM had none of the flagged roles, e.g. Roche's "Talent Acquisition Partner" (258), Interview Scheduling, Insights Dashboard User, event roles and custom roles not in the mapping at all. Match people **on email only**: the same person often sits under a different (sub-tenant) refnum in the profile than in jobs or clickstream.
- Step 3: match clickstream activity to the person on email.

Nov 2026 for orientation: 56,430 hiring-team recruiters on open jobs at accounts with CRM bought, 19,712 registered (34.9%), 15,227 active (77.2% of registered).

## 5. Which slide uses what

| Slide | Calculation | Window |
|---|---|---|
| 02 North Star — Adoption | Working recruiters ÷ registered recruiters | Period |
| 03 North Star — Impact | Active open jobs ÷ open jobs | Period |
| 04 Active Accounts | Bought → live (ever used) → **active** (≥1 active recruiter in the period) → **adopted** (50%+ of its registered recruiters who used CRM in the last 12 months active). Headline = account adoption = adopted ÷ live accounts. Secondary rows: the recruiter funnel and seat use = active recruiters ÷ CRM seats bought. | Period |
| 05 Active Users | Headline = **active CRM users**: any CRM role (step 2's role rule, without the hiring-team step) + ≥1 business action at the account in the period; does not depend on hiring teams, close to Customer Success's CRM active users. Split: active recruiters on an open job's hiring team (step 3) and other active CRM users (one generic row, no role split). Secondary: active ÷ registered recruiters who used CRM in the last 12 months, by tier. | Period |
| 06 Recruiter Retention | Return rate = of the active recruiters in the period before, the share active again in this period (week: last week → this week; month: last month → this month). Base = active recruiters (step 3) at accounts with CRM bought; returning needs ≥1 business action, not a place on an open job's hiring team. | Period |
| 07 License Coverage | Registered recruiters ÷ hiring-team recruiters. Secondary rows: accounts by coverage band (each account once) and how much of the gap sits in the 10 largest-gap accounts. | Period |
| 08 Profile Action Rate | Profile page views with ≥1 meaningful action on the open candidate **in the same page view** ÷ profile page views. Page view = full profile or side panel, until another candidate, 30 minutes idle or session end. Actions: status change, recruiter-initiated apply, forward, 1:1 email or SMS, screening or interview invite (bulk from a list not counted). **US only** (the only region where a view carries the candidate) | Period |
| 09 Profile Usage | Active CRM users (slide 05) who opened ≥1 profile ÷ active CRM users; of those, the share acting on a profile (slide 08 rule). Approximate for now: profile users per account ÷ the account's active users from slide 05 | Period |
| 10 Profile Effort | Median seconds from opening a profile to the first of the top 5 key actions (status change, apply, forward, email, interview invite); view ends after 10 minutes idle (decided 2026-12-05; the data still uses 30 minutes, so actions over 10 minutes are dropped until the query changes). Clicks as a reference table | Period |
| 11 Profile Corrections | Unique viewed profiles with ≥1 **hand edit by a person** in the period ÷ unique profiles viewed (US). Edit = `PROFILE_EDIT` / `CRM_EDIT_CANDIDATE`, plus saved work-experience edits; not ATS sync, automation, fastTrack, merges. The edited field is not logged, so the agreed four core fields cannot be separated; only work experience can | Period |
| 15 Status Changes in Phenom | Headline = Phenom x ATS: status changes made in Phenom ÷ all status changes on applications, ignoring the first status of a new application (previous status empty or Lead). Made in Phenom = manual + bulk (≥5 by one person in a minute) + reject (`REJECTEDPROFILE` by a person) + automation + hiring managers (`RB_HRM_ACTIVITIES_OF` changes not already in the activity table). Synced = `RECRUITER_NAME = 'SYSTEM'` | Period (week alone / month) |

## 6. Open checks

| Check | Why it matters | Owner |
|---|---|---|
| ~~The ATS sync keeps hiring-team members who have no Phenom account~~ Answered 2026-12-04: yes, it does (only 35% of hiring-team recruiters are registered). Still to confirm: how many of the rest are ATS emails that differ from the person's Phenom email | Unmatched emails make coverage look lower than it is | Integration Experience |
| `RB_JOBS_HIRING_TEAM.ROLE` values: `Recruiter`, `Sourcer`, `Hiring Manager`, `Interviewer` (no coordinator role exists) | Defines step 1 | — |
| `DIM_SERVICEHUB_USERS_PRODUCTS_ROLES` is a snapshot (last update 2026-11-07 when checked) | Users given a CRM role after the last update count as not registered until it refreshes | Talent Analytics |
| ~~Jobs and hiring teams can sit under a sub-tenant refnum~~ Handled 2026-12-04: an account's refnums = its own + those of its Salesforce child and grandchild accounts (`SALESFORCE_SCHEMA.ACCOUNT.PARENT_ID`) that have no CRM seats of their own; a child that pays is its own account. Example: Genentech (GENEUS) jobs count under Roche | Subsidiaries without seats (e.g. Genentech under Roche) were left out, so accounts looked live but not active | — |
| `SYSTEM` in `RB_RECRUITER_ACTIVITY` is the ATS sync | Keeps sync changes out of key actions | Integration Experience |
| Hiring-team history: `RB_JOBS_HIRING_TEAM` has no history and is rewritten by the ATS sync (§4 step 1). A daily snapshot table would make past periods exact; parked as a later improvement (2026-12-05) | Hiring-team counts for older periods are understated | Talent Analytics |
| Profile edits do not record the field (`ACTION_VALUE` empty on `PROFILE_EDIT`; clickstream "Save Candidate Edit Profile" has no candidate) | Slide 11 cannot apply the four-core-field rule | CRM Profile engineering |
| Slide 15: Phenom Hire shows exactly 100% made in Phenom Dec 2025 – Aug 2026 (no synced rows), 96% in Nov | Possible missing ATS-sync data for Phenom Hire tenants in older months | — |
| 2-way integrations may echo a Phenom status change back as a SYSTEM change | Would double-count slide 15 changes | Integration Experience |
