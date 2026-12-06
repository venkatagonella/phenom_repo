---
title: Read me first
question: The rules every slide follows. Each slide's Data source button adds what is specific to that slide.
---

## Who we count

### Accounts
Customers with **CRM seats bought** in the month (renewal value above zero), on either SKU:

- **RX-4001** CRM User Licenses
- **RX-CRM-4035** CRM Franchise User Licenses

**Subsidiaries count as one account with their parent** in Salesforce (Genentech under Roche), unless they buy CRM seats of their own.

### Live accounts
Accounts that have used CRM in production at least once, up to the measurement date. Once live, always live.

### People
Customer users only: Phenom staff are left out. Each person counts once per account, matched on email.

## Customer type and tier

### Revenue slide: by subscription
**Phenom Hire** = customers paying for the Phenom Hire SKU (RX-2000, renewal value above zero; 49 in Nov 2026). Revenue reports what customers pay for.

### All other slides: by ATS
**Phenom Hire** = the ATS on the account is Phenom Hire (21 customers in Nov 2026). **Phenom x ATS** = every other customer, including the 31 that pay for Phenom Hire but still run another ATS.

### Tier
Elite, Enterprise, Strategic Majors or Majors, at the end of the period.

> Still split by subscription (RX-2000) until their next refresh: Active Accounts, Active Users, Recruiter Retention, License Coverage. The (i) next to "Phenom Hire vs Phenom x ATS" on each slide says which split it uses.

## Periods

### Week
ISO week, Monday to Sunday. Counts activity in that week alone.

### Month
Calendar month. Counts activity in that month.

### What we show
The last 6 complete weeks and 12 complete months, against the same period last year. Do not compare a week with a month: fewer people are active in one week than in a whole month.

## Jobs

### Open job
5+ applications in the 4 weeks before the measurement date, for weeks and months alike.

### Key action
A person in Phenom creates or edits a job, assigns the hiring team, changes the job status, adds a candidate to a job or moves a candidate forward. Logins, views, notes, email, SMS, ATS sync changes and automations do not count.

### Active open job
Open job with at least one key action in the period.

## Recruiters, in four steps

1. **Hiring-team recruiter** — Recruiter or Sourcer on the hiring team of at least one open job, from the ATS or set in Phenom.
2. **Registered recruiter** — Also has any role in the CRM section of Service Hub.
3. **Active recruiter** — Also did at least one business action in the period, such as moving a candidate or sending a message.
4. **Working recruiter** — 10+ key actions on their own open jobs in the period.

Each step is part of the one before. Adoption slides divide by **registered recruiters who used CRM in the last 12 months**: a customer that bought CRM for 20 of its 500 recruiters has a coverage gap (License Coverage), not an adoption problem, and people given access only later do not pull older months down.

**Active CRM user** (Active Users): anyone with a CRM role and a business action in the period, on a hiring team or not.

## Read with care

- **Older months are approximate.** User roles are today's, and Snowflake keeps only today's hiring teams, so hiring-team counts are understated further back. Adoption ratios correct for the roles part (see Recruiters); the latest weeks and months are reliable.
- **Last year is not pulled yet** on most adoption slides (shown as -).
- **Seats are seats bought.** They come from the Salesforce subscriptions. The Customer Success license count is 2–5× too high for about 220 accounts, so we do not use it.

## Main sources

| What | Where |
|---|---|
| Accounts, ATS, tier | `OMNI_PROD.CORE.ACCOUNTS`, `ACCOUNT_HISTORY_DAILY` |
| Seats bought, revenue | `OMNI_PROD.REVENUE.PRODUCT_RENEWAL_ACV_MONTHLY` |
| Subsidiaries | Salesforce parent accounts |
| Applications, open jobs | `CID.RAW_SCHEMA.RB_APPLICATIONS` |
| Hiring teams | `CID.RAW_SCHEMA.RB_JOBS_HIRING_TEAM` |
| CRM roles | Service Hub user roles (`DIM_SERVICEHUB_USERS_PRODUCTS_ROLES`, `RB_CRM_USER_PROFILE`) |
| Actions | CRM clickstream, recruiter and job activity |
| Defects, service requests, feedback | Jira (SUP, CUSP) and ServiceNow |

Full definitions and the history of changes: `mbr/rx/definitions.md`.
