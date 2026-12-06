# RX (Recruiter Experience / CRM) — data context for the MBR

Checked against Snowflake on 2026-12-04; shared RX MBR tables and the learnings from loading a full year added 2026-12-05 (§5, §7, §8). Use this file to pick the source for any RX metric, then build the query. **Start with the shared tables `CID.KPI_SCHEMA.RX_MBR_*` (§5) for North Star, profile and status-change questions: they are already one row per day and query in seconds.** Event-level detail: [crm-clickstream-events.md](crm-clickstream-events.md). Applications, jobs, hiring pipeline basics: `knowledge/platform/core-entities.md` and `cross-pod-join-patterns.md`.

Four layers hold RX data:

| Layer | Where | What it answers | Freshness |
|---|---|---|---|
| **A. Customer and commercial** | `OMNI_PROD` (curated from Salesforce, ServiceNow, Jira, Gong) | Who the customer is, segment, ACV, licenses, renewal, health, support, feedback | Daily |
| **B. Clickstream** | `CID.RAW_SCHEMA.BEACON_CLICK_STREAM_DATA` | What users click in the CRM UI: who was active, which features, how often | Live |
| **C. Product database** | `CID.RAW_SCHEMA.RB_*` views (CRM's own records) | What actually changed: status changes, notes, projects, assignments, messages, automations, users and roles | Live |
| **D. Pre-aggregated** | `CID.KPI_SCHEMA.RX_WBR_*`, `OMNI_PROD.PRODUCT.CRM_ACTIVE_USER_RATE_DAILY`, `OMNI_PROD.CHI.*` | Ready-made weekly and daily KPIs (Looker dashboards read these) | Mixed, see §5 |

## 0. Which source for which question

| Question | Use | Not |
|---|---|---|
| Customer list, tier, region, industry, ATS, journey stage | `OMNI_PROD.CORE.ACCOUNTS` | `RAW_SCHEMA.DIM_CUSTOMER_INFO_SF_LOOKER` (frozen since 2025-08) |
| Segment as it was at a past month end | `OMNI_PROD.CORE.ACCOUNT_HISTORY_DAILY` (`IS_MONTH_SNAPSHOT`) | today's `ACCOUNTS` |
| Phenom Hire vs Phenom x ATS | `CORE.ACCOUNTS.ATS = 'Phenom Hire'` (28 customers, decided 2026-12-05: who runs Phenom Hire as their ATS). Revenue questions only: active `RX-2000` subscription (49) | The WBR's 12-refnum list; Salesforce `PHENOM_HIRE_CUSTOMER_C` (empty) |
| Revenue, licenses bought, add-ons | `OMNI_PROD.REVENUE.PRODUCT_RENEWAL_ACV_MONTHLY` (+ `PRODUCT_CATALOG.PRODUCTS`) | — |
| Active users, feature adoption, clicks | Clickstream, excluding system events | `RX_WBR_SUMMARY_DATA` IDs 21/27 (count any event, stale) |
| Did a recruiter change a status, add a note, assign a job, send a message | `RB_RECRUITER_ACTIVITY`, `RB_NOTES_LIST`, `RB_JOB_ACTIVITIES` | Clickstream alone (no candidate ID) |
| Status changes made in Phenom vs synced from the ATS vs automation | `CID.KPI_SCHEMA.RX_MBR_NS_STATUS` (per day × account, already split); raw: `RB_RECRUITER_ACTIVITY` (`ACTION_TYPE = 'CHANGEDJOBSTATUS'`, split by `RECRUITER_NAME` / `REQUEST_SOURCE`) | — |
| Key actions per recruiter and job, open jobs, working recruiters | `CID.KPI_SCHEMA.RX_MBR_NS_ACTIONS`, `RX_MBR_NS_OPEN_JOBS` | Day-by-day scans of `RB_RECRUITER_ACTIVITY` |
| Profile views and what followed on the same page; profile edits | `CID.KPI_SCHEMA.RX_MBR_PROFILE_PAGE_VIEWS`, `RX_MBR_PROFILE_EDITS` (US) | Plain clickstream (no candidate) |
| Open jobs, applications, hires, funnel | `RB_APPLICATIONS_DETAILS`, `RB_JOBS` (see core-entities) | `CHI_CV_DAILY.OPEN_JOBS` (definition unclear) |
| Who is a recruiter, role, persona, last login | `RB_CRM_USER_PROFILE` + `ROLE_TO_LICENSE_MAPPING` | — |
| Support tickets, CSAT, SLA | `OMNI_PROD.SUPPORT.SUPPORT_CASES` (+ `SUPPORT_CASE_ISSUES` for Jira links) | — |
| Product feedback (CUSP) | `OMNI_PROD.PRODUCT.PRODUCT_FEEDBACK` | — |
| Account health | `OMNI_PROD.CHI.CHI_SUMMARY_DAILY`, `CHI_CV_DAILY`, `CHI_AM_DAILY` | — |

## 1. Join keys

| Key | Lives in | Joins to | Notes |
|---|---|---|---|
| `REFNUM` | Every `RB_*` view, clickstream, KPI tables | `OMNI_PROD.CORE.ACCOUNTS.REFNUM`, `CID.SALESFORCE_SCHEMA.ACCOUNT.REFNUM_C` | 574 of 783 OMNI customers have a REFNUM. 432 of 457 refnums active in clickstream on 2026-12-02 map to an OMNI customer; the rest are subsidiaries, churned, or no account. |
| `ACCOUNT_ID` | All `OMNI_PROD` tables | `CORE.ACCOUNTS.ACCOUNT_ID` | Salesforce account ID. Bridge to product data via `CORE.ACCOUNTS.REFNUM`. |
| `EMAIL` (lower-cased) | Clickstream, `RB_CRM_USER_PROFILE(S)`, `RB_RECRUITER_ACTIVITY.RECRUITER_EMAIL`, `RB_JOBS_HIRING_TEAM.EMAIL_ID` | User identity across layers B and C | Exclude `%phenom%` (internal users). |
| `RECRUITER_USER_ID` | `RB_RECRUITER_ACTIVITY`, `RB_NOTES_LIST`, `RB_PROJECT_ACTIVITIES`, `RB_JOB_ACTIVITIES`, `RB_CRM_USER_PROFILE` | `RB_JOBS_HIRING_TEAM.ID` | Not in clickstream; bridge with email. |
| `JOB_ID` | Clickstream (some events), `RB_*` job and application tables | `RB_JOBS.JOB_ID` | Customer-scoped: always join on `REFNUM` + `JOB_ID`. |
| Candidate: `CANDIDATE_ID` / `USER_ID` | `RB_RECRUITER_ACTIVITY.CANDIDATE_ID`, `RB_NOTES_LIST.USER_ID`, `RB_APPLICATIONS_DETAILS.USER_ID` | Same hash-style ID | **Not in clickstream.** `UID` in clickstream is a per-user browser ID, not a candidate. |

## 2. Layer A — customer and commercial (`OMNI_PROD`)

Curated tables refreshed daily. Prefer them over raw `CID.SALESFORCE_SCHEMA` (1,331 tables) and over `DIM_CUSTOMER_INFO_SF_LOOKER`.

| Table | Grain | Useful columns |
|---|---|---|
| `CORE.ACCOUNTS` | Account (32k; 783 `ACCOUNT_STATUS = 'Customer'`) | `REFNUM`, `ACCOUNT_STATUS`, `ACCOUNT_SUBSTATUS` (On track to renew / At Risk / Projected to Churn), `TIER` (Majors, Enterprise, Elite, Strategic Majors), `REGION` (NA, INTL, India), `INDUSTRY`, `ATS`, `CX_ONLY_CUSTOMER`, `CUSTOMER_JOURNEY_STAGE` (Nurture, Implementation, Enablement, Early Adoption), `ACCOUNT_MANAGER_HEALTH`, `CVM_SENTIMENT`, `ACCOUNT_ACV`, `MAIN_RENEWAL_DATE`, `SUPPORT_LIVE_DATE`, `NUMBER_OF_EMPLOYEES`, owner/CVM/implementation manager names |
| `CORE.ACCOUNT_HISTORY_DAILY` | Account × day | Same segment fields with `_LAST_UPDATED_AT`; `IS_WEEK_SNAPSHOT`, `IS_MONTH_SNAPSHOT` for period-end segmentation |
| `CORE.CONTACTS` | Customer contact | Level, title, HR function, reference contact flags |
| `CORE.CALENDAR_DATES` | Day | Week and month snapshot flags |
| `REVENUE.PRODUCT_RENEWAL_ACV_MONTHLY` | Month × account × SKU | `RENEWAL_ACV`, `PRIOR_RENEWAL_ACV`, `QUANTITY` (licenses), churn/exit flags, `PRODUCT_GROUP_CHANGE_TYPE` and movement columns (new, upsell, downsell, churn), pending renewals. Revenue slide source. |
| `REVENUE.SUBSCRIPTIONS`, `REVENUE.CONTRACTS` | Subscription segment / contract | Start/end dates, quantity, ACV |
| `PRODUCT_CATALOG.PRODUCTS` | SKU | `EXPERIENCE`, `PRODUCT_GROUP`, reporting SKU mapping |
| `SALES.OPPORTUNITIES`, `SALES.OPPORTUNITY_PRODUCTS` | Opportunity (+ line) | Stage, type, ACV, close date, competitor, `CLOSED_LOST_REASON`, `AT_RISK_REASON`, `PREVIOUS_CRM`, `ALL_RECRUITERS_HAVE_CRM_SEATS` |
| `SUPPORT.SUPPORT_CASES` (+ `_ISSUES`, `_CSAT`, `_ESCALATIONS`, `_COMMENTS`) | ServiceNow case | Product, sub-product, classification, SLA breach, CSAT, `REQUIRED_A_DEVELOPER`, linked Jira |
| `PRODUCT.PRODUCT_FEEDBACK` | CUSP ticket | `PRODUCT_EXPERIENCE_PRODUCT`, status, created/updated, account |
| `CHI.CHI_SUMMARY_DAILY`, `CHI_CV_DAILY`, `CHI_AM_DAILY`, `CHI_GCC_DAILY` | Account × day | Customer health index and its parts (CRM active user rate, sentiment, QBR recency, value plan, AM engagement) |
| `IMPLEMENTATION.*`, `VALUE.*`, `BACK_TO_HEALTH.*` | Project / plan | Go-live and health of implementations, value plans, back-to-health plans |

**RX SKUs that matter** (November 2026, accounts with ACV): `RX-4001` CRM User Licenses (529 accounts, 44,933 licenses), `RX-CRM-4008` Automated Scheduling for CRM (303), `RX-2000` Phenom Hire (51), `RX-CRM-4033` X+ Screening (143), `RX-2001` Scheduling & Structured Interviews (63), `RX-CRM-4115` Interview Intelligence (61), `RX-CRM-4112` Intelligent Sourcing (57), SMS / WhatsApp / email blocks, voice screening agents `RX-2013…2021`.

**Phenom Hire flag — three sources disagree:** active `RX-2000` subscription: 51 accounts; `CORE.ACCOUNTS.ATS = 'Phenom Hire'`: 28 customers; the WBR list `KPI_SCHEMA.RX_WBR_PHENOM_HIRE_FLAG_REFNUMS`: 12 refnums. Use `RX-2000` with ACV > 0 in the reporting month and report the ATS-field mismatch until Sales Ops cleans it.

## 3. Layer B — clickstream

`CID.RAW_SCHEMA.BEACON_CLICK_STREAM_DATA` is a view over four regional tables (US, IR, CA, MB). Always filter `TIME_STAMP` to a day or week: wider scans time out on the default warehouse.

| `PHENOM_REFNUM` | Product | Events / 2 days (Dec 2026) | Users |
|---|---|---|---|
| `CRM_EVENTS` | RX – CRM (recruiters) | 23.1M | 18,170 |
| `HRM_UI_EVENTS` | MX – Hiring Manager | 3.0M | 35,337 |
| `PIPELINE_UI_EVENTS` | Pipeline | 104k | 1,876 |
| `AUTOMATION_ENGINE_UI_EVENTS` | Automation Engine | 745 | 0 (no email captured) |
| `TRACK_UI_EVENT` | Career site (candidates) | 622M | — |
| Others | CMS, Analytics, ERM, Interview Intelligence, HRIT, Flow Studio, Discovery, QA Hub | small | — |

Columns: `REFNUM`, `EMAIL`, `TIME_STAMP`, `PT_SESSION` (session ID), `CATEGORY` (module), `TYPE` (event), `PAGE`, `JOB_ID` (some events), `UID` (per-user browser ID), `PRODUCT`, `DEVICE_TYPE`, geo (`COUNTRY`, `CITY`), `DATA_JSON` (only newer AI / II events).

What is captured (`CRM_EVENTS`, one weekday ≈ 7.5M events, 14,700 users) — full list in [crm-clickstream-events.md](crm-clickstream-events.md):

| Area | Main categories → event types |
|---|---|
| Profile | `Candidate` (Profile Viewed, tab changes), `Active Lead` (Open lead detail panel), `Candidate Profile Page Attachments Module`, `Candidate Edit Profile`, `Merge Candidate Profiles`, `Fit Score` (thumbs up/down), `Candidate Talent Signal`, `Download Profile` |
| Pipeline | `Hiring Status` (Change Hiring Status), `Bulk Status Change` (Apply Bulk Status Change), `Stage change`, `Apply candidate to job` (recruiter-initiated apply), `Assign Job To Candidates`, `Add existing candidate to job` |
| Jobs | `Jobs` (Create/Edit Job), `Job Detail Panel`, `Job team` (update hiring team), `Job Status`, `Close Job`, `Job matching criteria`, requisition-template creation |
| Collaboration | `Notes` (Add/Edit/Delete Note), `Tags`, `Forward candidate profile` / `Review Candidates` (Forward Profile), `Follow candidate`, `Task edit panel` (only task signal anywhere) |
| Communication | `Transaction emails`, `Send Email Dialog`, `SMS`, `Send SMS`, `Send Bulk SMS`, `SMS Inbox`, `Omnichannel Inbox`, `FEATURE_OMNICHANNEL_INBOX_SMS/WHATSAPP`, `INLINE_EMAIL_GENERATION` (AI drafting) |
| Scheduling and screening | `Invite For Interview Flow`, `Edit Interview`, `Cancel Interview`, `Feature My/All Interviews`, `Scheduling Home`, `OnDemand Video Assessment`, `Invite to Candidate Assessment` |
| Sourcing and AI | `Global Search`, `Advanced filter v2`, `Spotlights`, `Discover` / `Candidate Rediscover` / `Employee Rediscover` (add to job / dismiss), `Xplus Source`, `Job Page Sourcing`, `Project AI Sourcing`, `Job xplus intake agent insights` |
| Lists, projects, campaigns | `Lists`, `Projects`, `Assign Project To Candidates`, `Campaigns`, `Create Campaign`, `Drip campaign` |
| Offers, events, automations | `Send Offer`, `Offer Operations`, `Events`, `Create New Event`, `Create Automation Recipe`, `Automation Recipe` |

Rules for clickstream metrics:
- **Exclude system and session events** (Keycloak, ODVA cookies, page-load performance, idle timeouts, …; list in the catalog §3). They fire for every logged-in user, about 11% of events.
- **Errors are quality signals, not activity**: `Error Notification` (384 distinct messages), `Api got failed`, `On Load Hs Sync` failures, LinkedIn sync failures.
- No candidate ID on core events, so "view → action on the same candidate" cannot be built from clickstream alone; use session (`PT_SESSION`) + time order, or Layer C.

## 4. Layer C — product database (`CID.RAW_SCHEMA.RB_*`)

Views over the CRM's production stores (US + IR regions), near real time. Large: filter on the date column and, where you can, `REFNUM`.

| View | Grain | What it holds | Key columns |
|---|---|---|---|
| `RB_RECRUITER_ACTIVITY` | One recruiter or system action | Status changes, rejections, email/SMS sent and replies, notes, tags, attachments, recruiter-initiated apply, assessments, consent/opt-outs, forwards | `ACTION_TYPE`, `RECRUITER_USER_ID`, `RECRUITER_NAME`, `RECRUITER_EMAIL`, `CANDIDATE_ID`, `JOB_ID`, `PREVIOUS_STATUS`/`CURRENT_STATUS`, `REQUEST_SOURCE` (`automation`, `CRM-UI`, `fastTrack`, …), `RECIPE_NAME`, `APP_SOURCE`, `CREATED_DATE` |
| `RB_APPLICATIONS_DETAILS` | One status change per application | Pipeline history, rejection reason, source channel | see core-entities |
| `RB_JOBS`, `RB_JOBS_HIRING_TEAM`, `RB_JOBS_HIRING_TEAM_PERSONAS`, `RB_JOBS_ASSIGNED` | Job / job × person | Job master, hiring team (recruiter, HM, interviewer), assignment source | `ROLE`, `SOURCE` |
| `RB_JOB_ACTIVITIES` | Job change event | Recruiter assign/unassign, hiring-team updates, job notes; `SOURCE` says who did it (`CRM-UI`, `CRM`, `WORKDAY`, `SUCCESSFACTORS`, `Hiring Manager Dashboard`, `HRM_*`) | `ACTION_TYPE`, `SOURCE`, `RECRUITER_USER_ID` |
| `RB_NOTES_LIST` (+ `RB_FEATURE_NOTES_LIST` for job notes) | Note | Candidate notes, HM feedback replies, forward-profile notes, logged texts/emails | `NOTE_TYPE`, `RECRUITER_USER_ID`, `USER_ID` (candidate), `JOB_ID`, `AS_PRIVATE` |
| `RB_PROJECTS`, `RB_PROJECT_ACTIVITIES`, `RB_CANDIDATE_PROJECT_ASSOCIATION`, `RB_PROJECTS_HIRING_TEAM` | Project / event / candidate in project | Project creation, status, stage moves, candidates added | `PROJECT_STATUS`, `ACTION_TYPE`, `CURRENT_STAGE`, `RECIPE_NAME` |
| `RB_CANDIDATE_TAGS`, `RB_TAGS`, `RB_FOLLOW_CANDIDATES`, `RB_SAVED_FILTER`, `RB_CANDIDATES_LIST` | Tag / follow / saved search / list | Organisation features | `RECRUITER_USER_ID` |
| `RB_CRM_CANDIDATES_TO_JOB` | Candidate × job recommendation | AI matches: added to job, dismissed, seen, fit scores | `ADDED_TO_JOB`, `DISMISSED`, `SEEN`, `ARYA_SCORE_*` |
| `RB_SMS_CONVERSATIONS`, `RB_CRM_EMAIL_CAMPAIGNS` (+ `_TRANSACTIONS`, `_TRIGGERED`), `RB_SINGLE_EMAIL_TRANSACTION` | Message / campaign | Delivery, opens, clicks, applies per campaign | `DELIVERED`, `OPEN`, `CLICK`, `APPLICANT` |
| `RB_CRM_USAGE_ANALYTICS` | Usage event | Automation emails and forwards, campaign runs (`SOURCE` = Automation / Direct) | `RECRUITER_FEATURE_ACTION` |
| `RB_RECIPE_LIST` | Automation recipe | Trigger, action, enabled, last run | `TRIGGER_ENTITY`, `TRIGGER_ACTION_TYPE`, `IS_ENABLE`, `LAST_RUN` |
| `RB_CRM_USER_PROFILE` | CRM user (233k rows, 103k emails, 881 refnums) | Roles, persona answer, first/last login | `EMAIL`, `REFNUM`, `ROLES`, `CURRENT_ROLES`, `USER_ONBOARDING_RESPONSE_DESCRIBE_JOB_ROLE_ID`, `LAST_LOGIN_TIME`, `FIRST_LOGIN_DATE` |
| `ROLE_TO_LICENSE_MAPPING` | Role name | `CRM_LICENSE_FLAG` (72 of 234 roles count as a CRM seat) | Join on role name from `ROLES` |
| `RB_DIM_USERS` | Platform user | Active flag, org | `USER_ID`, `EMAIL`, `IS_ACTIVE` |
| `RB_HIRING_STATUS_MAPPING`, `RB_HSI_HIRING_STATUS_SUMMARY`, `RB_ATS_INFO` | Tenant | Phenom ↔ ATS status mapping, hiring-status-integration runs (success/failure), ATS type | — |
| `RB_TENANT_CONFIGURATIONS`, `RB_TDP_ACTIVE_TENANTS` | Tenant setting | Feature flags and config values | `CONFIG_SETTING`, `CONFIG_VALUE` |

Volumes on one weekday (2026-12-02) in `RB_RECRUITER_ACTIVITY`: `CHANGEDJOBSTATUS` 4.4M (220k flagged `REQUEST_SOURCE = 'automation'`), `ATTACHMENTADDED` 2.9M, `TAGADD` 2.3M, `SENDEMAIL_ANALYTICS` 2.0M, automated `SENDEMAIL` 574k, `SENDSMS` 312k, `REJECTEDPROFILE` 267k, `NOTEADDED` 190k, `JOBAPPLIEDBYRECRUITER` 42k, `INTERVIEW_FEEDBACK` 2.4k. Most volume is system or automation, so always split by actor (§7 recipe 15).

Not found anywhere in Layer C: **tasks** (only the clickstream `Task edit panel` events) and **which profile field was corrected**: `PROFILE_EDIT` / `CRM_EDIT_CANDIDATE` (about 2–3k a day by people) carry the candidate but `ACTION_VALUE` is empty, and the clickstream "Save Candidate Edit Profile" (about 1.6k a day) has no candidate ID. Only work experience has its own event (`FACT_CRM_OVERALL_ACTIONS` 'Feature work experience edit' / 'Save edited work experience fields', with candidate). `ADDITIONAL_FIELDS_EDIT` is mostly automation and fastTrack. No audit or history table for profile fields exists in `RAW_SCHEMA` (checked 2026-12-05).

Other facts learned loading a full year (2026-12-05):
- `RB_RECRUITER_ACTIVITY` is a view over four regional tables, about 12.9B rows, **unclustered**: a one-day filter still scans most of it (one day ≈ 6 min on CID_FLASH, one month ≈ 6.5 min, `CREATED_DATE_KEY` does not help). Put the day on every row and query a month at a time.
- The first status of a new application is logged as a `SYSTEM` `CHANGEDJOBSTATUS` with `PREVIOUS_STATUS` empty or `Lead…` ("Lead > Applicant", "Lead > Not Reviewed"): new applications landing, not status changes. 21% of SYSTEM rows for Phenom x ATS, 87% for Phenom Hire.
- Rejections are their own event (`REJECTEDPROFILE`, about 90–100k a day by people), not a `CHANGEDJOBSTATUS`; count them separately so nothing is double-counted.
- Hiring-manager status changes from the Hiring Manager solution sit in `RB_HRM_ACTIVITIES_OF` (`CHANGE_CANDIDATE_JOB_STATUS`, `SOURCE = 'HRM'`); about half are not in `RB_RECRUITER_ACTIVITY` at all (match on refnum, job, candidate within 2 minutes).
- No bulk flag on the activity row: ≥5 changes by one person in the same minute is the bulk signature used (about 40% of person changes).
- Some activity rows have only `RECRUITER_USER_ID`, no email (notably `JOBAPPLIEDBYRECRUITER`): resolve the email via `RB_CRM_USER_PROFILE.RECRUITER_USER_ID`.
- Screening: invites in `RB_VIDEO_SCREENS` (`ORIGINATOR` recruiter / automation / hvh automation / hiring manager), evaluations in `RB_VIDEO_ASSESSMENT_EVALUATE_INFO` (`ORIGINATOR` crm / hrm); both small and fast.
- `RB_APPLICATION_HISTORY` is not a full status log (about 38k rows a day vs 4.4M status changes, no actor); `RB_HSI_HIRING_STATUS_SUMMARY` only has ATS sync run totals.

`RB_SERVICEHUB_USER_LOGINS` has no rows for the last 30 days: do not use it for logins; use `RB_CRM_USER_PROFILE.LAST_LOGIN_TIME` or clickstream sessions.

### Modeled CRM facts (`RAW_SCHEMA.FACT_CRM_*`, 17 views)

| View | What | Status (2026-12-04) |
|---|---|---|
| `FACT_CRM_OVERALL_ACTIONS` | Clickstream plus automation events, modeled. **Carries `CANDIDATE_ID`** on Profile Viewed, Change Hiring Status, Bulk Status Change, Open Candidate Profile Page and Fit Score, plus `JOB_ID`, `RECRUITER_EMAIL`, `HIRING_PREVIOUS/CURRENT_STATUS`, `SOURCE` (`Automation` vs UI). `ACTION_TYPE` groups events: `profile_viewed` (Profile Viewed + Open lead detail panel), `hiring_status_change`, `assigned_to_job`, `profile_forward`, `emails_sent`, `submit_campaign`. No candidate on the interview invite ('Invite For Interview Flow' / 'Click Send Invite') or on 'Save Candidate Edit Profile'. | Live, but **US and CA regions only** (`REGION_SKEY` 1 and 3); IR and MB are missing, about 85% of profile views in a European-hours sample. Use it for candidate-level recipes (profile action rate) on US/CA customers, and say so on the slide. |
| `FACT_CRM_OVERALL_ACTION_SUMMARY` | Recruiter × day, about 80 metric columns (logins, profile views, status changes incl. automation, notes, AI discoveries, fit-score feedback) | Stale: last day 2025-06-27. |
| `FACT_CRM_LOGIN_INFO`, `FACT_CRM_HIRING_SUMMARY` (candidate × job: hired date, time to hire, source), `FACT_CRM_PROJECT_ACTIVITIES`, `FACT_CRM_FITSCORE*`, `FACT_CRM_CAMPAIGN_*` | As named | Freshness not checked (queries queued out). Check before use. |
| `FACT_APM_HSI_SYNC`, `FACT_APM_JOB_SYNC_SUMMARY` | ATS status and job sync runs | Dead since 2023. Use `RB_HSI_HIRING_STATUS_SUMMARY` instead. |

Full inventory of CID schemas and `RB_*` / `FACT_*` view families, and the scheduling / interview join chain: colleague's CID database map (not yet in the shared repo). It points ACV questions to `KPI_SCHEMA.ACCOUNT_ACV_SUMMARY`, `CUSTOMER_SKU_ACV` and `DIM_CUSTOMER_INFO_SF_LOOKER`. The first two were one-off loads (Oct 2026) and the third is frozen since 2025-08, so keep `OMNI_PROD.REVENUE` for ACV.

## 5. Layer D — pre-aggregated tables

| Table | What | Status (2026-12-04) |
|---|---|---|
| `OMNI_PROD.PRODUCT.CRM_ACTIVE_USER_RATE_DAILY` | Account × day: `CRM_ACTIVE_USERS`, `CRM_LICENSES`, `CRM_ACTIVE_USER_RATE`, `CRM_ACTIVE_DAYS` | Fresh (to today), 778 accounts. Likely a rolling 30-day window (same as Looker view `ACTIVE_USER_RATE_HISTORY_ROLLING_30`). `CRM_LICENSES` summed to 105k on 2026-11-30 vs 44.9k `RX-4001` licenses: confirm both definitions with Product Ops before using it on a slide. |
| `OMNI_PROD.CHI.CHI_CV_DAILY` | Health inputs incl. active user rate and `OPEN_JOBS*` | Fresh; `OPEN_JOBS` sums to 5.7M on 2026-11-30, so it is not "open reqs". Don't use for the North Star. |
| `CID.KPI_SCHEMA.RX_WBR_SUMMARY_DATA` | RX WBR (Looker dashboards 2293 and 2319) | Stale: users/customers/active jobs to week of 2026-10-19, action counts to week of 2026-08-10. Details below. |
| `CID.KPI_SCHEMA.RX_EVENTS_WBR_*` | Events product WBR | Fresh weekly (task-loaded); not core CRM. |
| `CID.KPI_SCHEMA.RX_HIRING_FUNNEL_RAW_DATA` | Job × funnel counts and stage durations | Last loaded 2026-07-13. |

### Shared RX MBR tables (`CID.KPI_SCHEMA.RX_MBR_*`, since 2026-12-05)

Built from the raw layers by the RX MBR pipeline (`mbr/rx/pipeline/`, SQL in `mbr/rx/`), Dec 2025 onwards, one row per day. Readable by `ANALYTICS_USERS`. Recruiter emails kept (lower-cased); join customer fields from `OMNI_PROD.CORE.ACCOUNTS` on `REFNUM`. How to top them up: `mbr/rx/pipeline/README.md`.

| Table | Grain | Built from | Used by |
|---|---|---|---|
| `RX_MBR_PROFILE_PAGE_VIEWS` | One profile page view (US): view kind (full profile / side panel), seconds open, whether and which key action followed in the same page view, clicks and seconds to it | `FACT_CRM_OVERALL_ACTIONS` (`profile_page_views.sql`) | Slides 08–11 |
| `RX_MBR_PROFILE_EDITS` | Day × account × candidate × person × source (`profile_edit` / `work_experience`), with edit count | `RB_RECRUITER_ACTIVITY` + `FACT_CRM_OVERALL_ACTIONS` (`profile_corrections.sql`) | Slide 11 |
| `RX_MBR_NS_ACTIONS` | Day × account × job × person: candidates moved by the six North Star key actions (`c_status`, `c_reject`, `c_apply`, `c_interview`, `c_screening_invite`, `c_screening_eval`) | `RB_RECRUITER_ACTIVITY`, `RB_VIDEO_SCREENS`, `RB_VIDEO_ASSESSMENT_EVALUATE_INFO` (`north_star_actions.sql`) | Slides 02, 03 |
| `RX_MBR_NS_STATUS` | Day × account: status changes synced / automation / manual / bulk / reject / hiring managers, first status of new applications excluded | Same + `RB_HRM_ACTIVITIES_OF` | Slide 15 |
| `RX_MBR_NS_OPEN_JOBS` | Period end (Sundays, month ends) × open job × registered recruiter (NULL = none) | `RB_APPLICATIONS`, `RB_JOBS_HIRING_TEAM`, CRM roles (`north_star_open_jobs.sql`) | Slides 02, 03 |
| `RX_MBR_LOAD_LOG` | Table × loaded day / month / period | — | Pipeline |

Example: profile action rate by month and customer type.

```sql
SELECT DATE_TRUNC('month', p.DAY) AS month, IFF(a.ATS = 'Phenom Hire', 'Phenom Hire', 'Phenom x ATS') AS customer_type,
       COUNT(*) AS page_views, ROUND(100 * AVG(p.ACTED), 1) AS action_rate_pct
FROM CID.KPI_SCHEMA.RX_MBR_PROFILE_PAGE_VIEWS p
JOIN OMNI_PROD.CORE.ACCOUNTS a ON a.REFNUM = p.REFNUM
GROUP BY 1, 2 ORDER BY 1, 2;
```

### RX WBR table (`RX_WBR_SUMMARY_DATA`) in short

- Loaded manually by `KPI_SCHEMA.SP_RX_WBR_WEEKLY_LOAD` (read with `GET_DDL('procedure','CID.KPI_SCHEMA.SP_RX_WBR_WEEKLY_LOAD(DATE, DATE, VARCHAR)')`).
- Event mapping in `KPI_SCHEMA.RX_WBR_ACTION_DEFINITION` (`ID, ACTION, TYPE, CATEGORY, FREQUENCY`).
- Metric IDs (weekly/monthly): active customers 21/24, returning 22/25, non-returning 23/26, active users 27/30, returning users 28/31 (active this week and the 5 prior), non-returning 29/32, active jobs 70/71, action counts 1–10 and 34–46 (monthly 11–20, 57–69).
- Active customers/users count **any** CRM event with a session, so logins and page loads count. Rows for IDs 21–32 have no account (`REFNUM` holds the metric name).
- Joins a customer table frozen since 2025-08-19, so 53 accounts active in the week of 19 Oct 2026 (12%) are missing.
- `PERSONA` = onboarding answer; "Others" (no answer) was 61% of active users.
- `PHENOM_HIRE_FLAG` is not set by the load, and uses the 12-refnum list.
- Look-alikes to ignore: `RAW_SCHEMA.RX_WBR_SUMMARY_DATA`, `KPI_SCHEMA.RX_WBR_SUMMARY_DATA_AUTO`, `RAW_SCHEMA.*_USERS_RX_WBR_SUMMARY_DATA`.

### Looker dashboards

[2293](https://phenom.cloud.looker.com/dashboards/2293) (Customer Name, Phenom Hire Flag, Year, Week) and [2319](https://phenom.cloud.looker.com/dashboards/2319) (Persona, Week Number, Year) both read `RX_WBR_SUMMARY_DATA`, inferred from the filters; the LookML was not readable. Looker's own derived tables sit in `CID.LOOKER_SCHEMA` as `LR$<hash>_<view>`; the hash changes on rebuild, so never query them by name.

## 6. Segments for every slide

| Breakdown | Source | Rule |
|---|---|---|
| Customer type | `CORE.ACCOUNTS.ATS` | Phenom Hire = `ATS = 'Phenom Hire'`; else Phenom x ATS (changed 2026-12-05; the Revenue slide keeps `RX-2000` with `RENEWAL_ACV > 0`) |
| Tier | `ACCOUNT_HISTORY_DAILY.TIER` at month end | Elite, Enterprise, Strategic Majors, Majors |
| Industry (top 5) | `ACCOUNT_HISTORY_DAILY.INDUSTRY` | Values are not normalised (e.g. "Non Profit" vs "Non-Profit Organization Management"); group before ranking |
| Region | `CORE.ACCOUNTS.REGION` | NA, INTL, India |
| ATS | `CORE.ACCOUNTS.ATS` | Workday 293, SuccessFactors 86, UKG 37, Taleo 23, … |
| Health / risk | `ACCOUNT_SUBSTATUS`, `ACCOUNT_MANAGER_HEALTH`, `CHI_SUMMARY_DAILY.CHI_COLOR` | — |
| Persona | `RB_CRM_USER_PROFILE` onboarding role, or `ROLES` | Onboarding answer missing for most users; roles are customer-named (e.g. "<Customer> Recruiter"), so map with keywords (recruiter, sourcer, coordinator, admin, hiring manager) |
| Licensed recruiter | `ROLES` × `ROLE_TO_LICENSE_MAPPING.CRM_LICENSE_FLAG` | — |

## 7. Recipes for the RX MBR slides

Each recipe names the sources and the logic. "Validate" marks steps not yet run end to end.

| # | Slide | Recipe |
|---|---|---|
| 01 | Revenue | `PRODUCT_RENEWAL_ACV_MONTHLY`, RX product groups (current `query.sql`). |
| 02 | Recruiters working their jobs | **Built (2026-12-05).** Registered recruiters (Recruiter / Sourcer on the hiring team of an open job, any CRM role, email match) from `RX_MBR_NS_OPEN_JOBS`; working = ≥25 candidates moved on their own open jobs in the month (4 weeks for weekly points) from `RX_MBR_NS_ACTIONS`. Nov 2026: 35.1% of 19.8K. Logic: `mbr/rx/north_star_refresh.py`. |
| 03 | Active open jobs | **Built.** Open jobs per period end from `RX_MBR_NS_OPEN_JOBS`; active = ≥1 candidate moved in that week alone / month (`RX_MBR_NS_ACTIONS`, any person). Nov 2026: 26.7% of 332K. |
| 04 | Active accounts | Customers (`CORE.ACCOUNTS`) with ≥5 active open jobs (recipe 03). |
| 05 | Active users | Clickstream `CRM_EVENTS`, distinct email with ≥1 business event (catalog §1, not passive views), customers only; segments from §6. Cross-check against `CRM_ACTIVE_USER_RATE_DAILY`. |
| 06 | Recruiter retention | Monthly active users (recipe 05) present in each of the last 3 months; or reuse WBR IDs 28/31 logic on fresh data. |
| 07 | License coverage | Hiring-team recruiters of open jobs (`RB_JOBS_HIRING_TEAM`) matched by email to `RB_CRM_USER_PROFILE` with a licensed role and `FIRST_LOGIN_DATE` not null. Check whether the ATS sync keeps hiring-team members without a Phenom account. |
| 08 | Profile action rate | **Built.** Candidate-level page views from `FACT_CRM_OVERALL_ACTIONS` (US): a page view runs from a profile view until another candidate, 30 min idle or session end; acted = a key action on that candidate in the same page view (`RX_MBR_PROFILE_PAGE_VIEWS.ACTED`). Nov 2026: 29.8% (full profile 33%, side panel 13%); 23% of views last under 5 s with almost no action. |
| 09 | Profile usage | **Built, approximate.** Profile users per account (`RX_MBR_PROFILE_PAGE_VIEWS`) ÷ slide 05 active CRM users per account. Nov 2026: 88.5% monthly, about 85% weekly. Exact version needs person-level active users. |
| 10 | Profile effort | **Built.** Median seconds from profile open to the first top-5 key action (`SECONDS_TO_ACTION`, first action in status / apply / forward / email / interview, ≤10 min). About 30–34 s; clicks as reference (the interview dialog counts each scheduling step). |
| 11 | Profile corrections | **Built.** Viewed profiles with ≥1 hand edit by a person in the period (`RX_MBR_PROFILE_EDITS` joined to page views on refnum + candidate) ÷ viewed profiles. Nov 2026: 1.65%. The field is not logged (see §4), so only work experience vs other. Merges out. |
| 12 | Notes | `RB_NOTES_LIST` recruiter note types (exclude HM replies `HIRING_MANAGER_*`, logged `Sent Text` / `Sent Email`, `FORWARD_PROFILE`); job notes from `RB_FEATURE_NOTES_LIST` / `RB_JOB_ACTIVITIES ADD_NOTE`. |
| 13 | Projects | `RB_PROJECTS` (created, status), `RB_PROJECT_ACTIVITIES` (stage moves), `RB_CANDIDATE_PROJECT_ASSOCIATION` (candidates; join to applications on `USER_ID` for "moved to job"). |
| 14 | Tasks | Clickstream only (`Task edit panel`, `Generative AI Notes / check for task`). No task table. |
| 15 | Status changes in Phenom | **Built.** `RX_MBR_NS_STATUS`: synced (`SYSTEM`, minus hiring-manager changes logged as SYSTEM) vs made in Phenom = manual + bulk (same-minute ≥5) + reject + automation + hiring managers; first status of new applications ignored. Phenom x ATS Nov 2026: 16.4% made in Phenom. Confirm with Integration Experience that SYSTEM = ATS sync and that 2-way integrations do not echo Phenom changes. |
| 16 | Pipeline coverage | Recipe 15 per stage, mapped via `RB_APPLICATIONS_DETAILS.HIRING_STATUS_VALUE`. |
| 17–19 | Defects, SRs, feedback | Jira, `OMNI_PROD.SUPPORT.SUPPORT_CASES`, `OMNI_PROD.PRODUCT.PRODUCT_FEEDBACK`. |

Extra angles the data supports: AI adoption (Fit Score feedback, Discover / Rediscover add-to-job rate from `RB_CRM_CANDIDATES_TO_JOB`, inline email generation, X+ Source), automation share of work (`REQUEST_SOURCE = 'automation'`, `RB_CRM_USAGE_ANALYTICS`), hiring-manager engagement (`HRM_UI_EVENTS`, HM note replies), UI error rate (catalog §2), and usage vs health/renewal risk (join active users to `ACCOUNT_SUBSTATUS` and CHI).

## 8. Gaps and checks before a number goes on a slide

1. Clickstream has no candidate ID on core events. `FACT_CRM_OVERALL_ACTIONS` has it, but only for US and CA customers; the profile slides (08–11) are therefore US only.
2. The Phenom Hire flag differs by source (51 / 28 / 12); the usage slides use the ATS field (28).
3. `CRM_LICENSES` (OMNI) ≠ `RX-4001` quantity; agree the license definition.
4. Persona is missing for most users; use roles.
5. `SYSTEM` as the ATS-sync actor in `RB_RECRUITER_ACTIVITY` is inferred.
6. Industry labels need grouping.
7. Warehouses: `CID_FLASH` is **adaptive** (each statement runs at X-Small speed, `query_throughput_multiplier` 2, several statements run side by side); `CID` is a plain X-Small. A bigger single query does not get faster; run several statements in parallel instead (the pipeline uses 3). The chat's Snowflake client cancels after 120 s, so loads over more than a day run from scripts with a longer statement timeout (`mbr/rx/pipeline/`). `ANALYTICS_USERS` can create tables and tasks in `CID.KPI_SCHEMA` (prefix RX MBR objects `RX_MBR_`) and owns `SNOWFLAKE_LEARNING_DB` (a shared sandbox). Personal `USER$<name>` databases take temporary tables only and cannot be shared.

## 9. Query patterns

Active users and accounts per week, live tier, Phenom Hire split. The same logic ran for one week earlier in this session with the Salesforce account join; this exact version (OMNI join, system events excluded) timed out in the queue and is not yet run:

```sql
WITH ph AS (
  SELECT DISTINCT a.REFNUM
  FROM OMNI_PROD.REVENUE.PRODUCT_RENEWAL_ACV_MONTHLY r
  JOIN OMNI_PROD.CORE.ACCOUNTS a ON a.ACCOUNT_ID = r.ACCOUNT_ID
  WHERE r.SKU = 'RX-2000' AND r.RENEWAL_ACV > 0 AND r.REPORTING_MONTH = '2026-11-01'
)
SELECT DATE_TRUNC('WEEK', b.TIME_STAMP)::DATE AS week_start,
       IFF(ph.REFNUM IS NOT NULL, 'Phenom Hire', 'Phenom x ATS') AS customer_type,
       a.TIER,
       COUNT(DISTINCT LOWER(b.EMAIL)) AS active_users,
       COUNT(DISTINCT b.REFNUM)       AS active_accounts
FROM CID.RAW_SCHEMA.BEACON_CLICK_STREAM_DATA b
JOIN OMNI_PROD.CORE.ACCOUNTS a ON a.REFNUM = b.REFNUM AND a.ACCOUNT_STATUS = 'Customer'
LEFT JOIN ph ON ph.REFNUM = b.REFNUM
WHERE b.PHENOM_REFNUM = 'CRM_EVENTS'
  AND b.PT_SESSION IS NOT NULL
  AND b.EMAIL NOT ILIKE '%phenom%'
  AND b.CATEGORY NOT IN ('Check and get ODVA cookies','Tenant','Keycloak initialization time',
      'Checking Installed Extensions','On system reboot','MFE_RUNTIME_METRIC','Page Load Performance',
      'angular-module','On system route change triggered','AUTH_ALERT_SHOWN','IDEALTIME_ABOUT_REACH',
      'IDEALTIME_REACHED','MANUAL_RELOGIN_LOGOUT','Logout','MANUAL_CONTINUE',
      'User requested for refresh token','MAXTIME_REACHED','MANUAL_SINGOUT','MAXTIME_ABOUT_REACH',
      'MFE_FEATURE','Request Body','Converting field value from string to number')
  AND b.TIME_STAMP >= '2026-10-19' AND b.TIME_STAMP < '2026-10-26'
GROUP BY 1, 2, 3;
```

Status changes by actor (ran for 2026-12-02 08:00–12:00 UTC: system 477,515 (91%), recruiters in Phenom 26,336 by 1,542 users (5%), automation 21,942 (4%)):

```sql
SELECT CASE WHEN RECRUITER_NAME = 'SYSTEM' THEN 'System / ATS sync'
            WHEN REQUEST_SOURCE = 'automation' OR LOWER(RECRUITER_NAME) = 'automation' THEN 'Automation'
            ELSE 'Recruiter in Phenom' END AS actor,
       COUNT(*) AS status_changes,
       COUNT(DISTINCT RECRUITER_USER_ID) AS users
FROM CID.RAW_SCHEMA.RB_RECRUITER_ACTIVITY
WHERE ACTION_TYPE = 'CHANGEDJOBSTATUS'
  AND CREATED_DATE >= '2026-12-02' AND CREATED_DATE < '2026-12-03'
GROUP BY 1;
```

Account-level active user rate at month end (ran: November 2026, all tiers, 23,769 active users on 101,098 licenses; Elite 15,664 / 66,350):

```sql
SELECT d.CALENDAR_DATE, a.TIER, SUM(d.CRM_ACTIVE_USERS) AS active_users, SUM(d.CRM_LICENSES) AS licenses
FROM OMNI_PROD.PRODUCT.CRM_ACTIVE_USER_RATE_DAILY d
JOIN OMNI_PROD.CORE.ACCOUNTS a ON a.ACCOUNT_ID = d.ACCOUNT_ID AND a.ACCOUNT_STATUS = 'Customer'
WHERE d.CALENDAR_DATE = LAST_DAY(d.CALENDAR_DATE)
  AND d.CALENDAR_DATE >= '2025-12-01'
GROUP BY 1, 2;
```
