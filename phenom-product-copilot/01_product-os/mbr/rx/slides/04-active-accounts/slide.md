---
title: Active Accounts
section: Adoption (Platform)
owner: TBD
status: draft
---

## Question

How many live customers use Phenom, and how widely across their recruiters?

## Data source panel

Shown when someone clicks **Data source** on the slide: definition, source tables, filters, caveats.

Broadly adopted accounts = live CRM accounts where active recruiters are ≥50% of registered recruiters ÷ live CRM accounts. Active account = live CRM account with ≥1 active recruiter. Live CRM account = customer with CRM seats bought (RX-4001 + RX-CRM-4035, ACV > 0) in the month and a support live date on or before the measurement date. Registered recruiter = on the hiring team of ≥1 open job (≥5 applications in 4 weeks) and has a Phenom user account with a CRM-licensed role. Active recruiter = registered recruiter with ≥1 business action (logins, views and page loads do not count). Weekly points use the trailing 4 weeks, monthly points the calendar month. Seat use = active recruiters ÷ CRM seats bought (Salesforce subscriptions, not the Customer Success license count). Live accounts with no open job in the window are shown as their own row. Customer type: Phenom Hire = RX-2000 subscription, else Phenom x ATS. Tier at period end. All values mock. Shared definitions: mbr/rx/definitions.md.

## Owner notes

Not shown on the slide. Data status, open questions, who to ask.

- Data: mock (prototype values). Replace `data.json` from `query.sql` once the query runs.
- Open questions: 
- Definition changed 2026-12-04: user-based (was ≥5 active open jobs, which overlapped North Star — Impact).
- Do not use CRM_LICENSES from OMNI_PROD.PRODUCT.CRM_ACTIVE_USER_RATE_DAILY / CHI: 2–5× the seats bought for ~220 accounts (definitions.md §2).
