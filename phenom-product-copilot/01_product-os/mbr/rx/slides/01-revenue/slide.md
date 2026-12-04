---
title: Revenue
section: Go to Market
owner: Sebastian Niewöhner
status: draft
---

## Question

How much recurring RX revenue do we hold, and how is it moving?

## Data source panel

Shown when someone clicks **Data source** on the slide: definition, source tables, filters, caveats.

Renewal ACV of RX subscription lines active at month end, from OMNI_PROD.REVENUE.PRODUCT_RENEWAL_ACV_MONTHLY (same as Looker Revenue Intelligence → Total Renewal ACV); industry from the Salesforce account. RX = CRM core (CRM user licenses, CRM module, Executive CRM) + CRM add-ons (departmentalization, Gopher licenses, CRM API, vendor management, recruiter-initiated apply). Messaging volume SKUs and Phenom Hire are shown separately and are not in the RX total. Scheduling, Screening, Interview Intelligence, sourcing, agents, assessments and integrations are out of scope. Movement per month: new business, upsell, downsell, churn (account churned) — they sum to the month-over-month change in total ACV. Last 12 complete months vs the same months a year earlier. Upsell is split into more licenses, add-on added, and price increase at renewal (same or fewer licenses). License tiers count CRM User Licenses (RX-4001) per customer at month end: 1–25, 26–50, 51–99, 100–250, 251–1,000, 1,000+.

## Owner notes

Not shown on the slide. Data status, open questions, who to ask.

- Data: live from Snowflake, run 2026-12-04 (last complete month Nov 2026).
- Monthly refresh: run every section of query.sql (1 totals · 2 movement · 3 industry · 4 license tiers · 5 upsell breakdown), move the 12-month window one month forward, and update all tables in data.json, including the upsell breakdown.
- Source: OMNI_PROD.REVENUE.PRODUCT_RENEWAL_ACV_MONTHLY (same as Looker Revenue Intelligence → Total Renewal ACV), joined to CID.SALESFORCE_SCHEMA.ACCOUNT for industry / tier / region. Data from Feb 2024.
- No goal for now (decided 2026-12-04). Monthly grain only.
- Decided 2026-12-04: RX = CRM core + add-ons; messaging volumes and Phenom Hire as separate rows; rolling 12 complete months.
- Open questions: none.
