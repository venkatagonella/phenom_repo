---
title: Revenue
section: Go to Market
owner: Sebastian Niewöhner
status: draft
---

## Question

How much recurring RX revenue do we hold, and how is it moving?

## Data source panel

Shown when someone clicks **Data source** on the slide. `### ` headings make it the structured pop-up (build.py `md_html`); rules every slide shares live in `intro.md`.

### What this slide shows

How much recurring revenue customers pay for RX, and how it moves from month to month.

> **Total renewal ACV — RX** (the chart) = sum of renewal ACV on all RX subscription lines live at month end

### How we count RX revenue

RX = CRM core (CRM user licenses, CRM module, Executive CRM) plus CRM add-ons (departmentalization, Gopher licenses, CRM API, vendor management, recruiter-initiated apply). A line is live when its renewal value is above zero at month end, the SKU has not been exited and the product group has not churned. Messaging volumes and Phenom Hire are shown on their own rows and are not in the RX total. Scheduling, Screening, Interview Intelligence, sourcing, agents, assessments and integrations are out of scope.

### Rows on this slide

| Row | How it is calculated |
|---|---|
| Total ACV | Renewal ACV of RX lines live at month end (the chart) |
| Average ACV | Total ACV ÷ paying accounts |
| Paying accounts | Accounts with at least one live RX line |
| New business, upsell, downsell, churn accounts | Accounts with that movement on an RX line in the month. Churn = the account churned; downsell = any other drop |
| Net change in paying accounts | Paying accounts this month − last month |
| New business, upsell, downsell, churn ACV | ACV change from that movement in the month |
| Other change (not classified) | Part of the month's ACV change that is none of the four movements |
| Net ACV change | Total ACV this month − last month = the four movements + other change |
| More licenses, add-on added, price increase at renewal (customers and ACV) | Upsell split: more licenses; a new add-on; higher ACV at renewal with the same or fewer licenses |
| Total upsell ACV | The three upsell ACV rows added up (= Upsell ACV) |
| 1–25 licenses to 1,000+ | Customers by the CRM User Licenses (RX-4001) they hold at month end |
| Customers with CRM user licenses, CRM user licenses | Customers with live RX-4001 lines, and the licenses they hold |
| Healthcare, Retail, IT & Services, Manufacturing, Finserv, All other industries | Total ACV by the industry on the Salesforce account; top 5 in the latest month |
| Messaging volumes ACV, Phenom Hire ACV | Renewal ACV of the message volume SKUs (email, SMS, short code, WhatsApp) and of Phenom Hire (RX-2000), live at month end; not in the RX total |

### Period and groups

- **Month** only: the last 12 complete months, against the same months a year earlier on the chart. No weeks on this slide.
- **Customer type** on this slide is by subscription, on purpose: Phenom Hire = the RX-2000 SKU with renewal value above zero, shown as its own row. Revenue reports what customers pay for; the usage slides split by ATS.
- **Industry** comes from the Salesforce account. No tier split on this slide.

### Read with care

- **A customer can sit in more than one upsell row.** The three upsell ACV rows still add up to Upsell ACV.
- **License tiers count CRM User Licenses only.** Franchise licenses (RX-CRM-4035) are in the revenue but not in the tiers.
- **Same table as Looker.** Revenue Intelligence → Total Renewal ACV reads the same table; compare only with the same RX SKU list.
- **No goal is set yet** (decided 4 Dec 2026).

### Sources

| Source | Used for | Table |
|---|---|---|
| Salesforce subscriptions | RX, messaging and Phenom Hire ACV, movements, CRM user licenses | `OMNI_PROD.REVENUE.PRODUCT_RENEWAL_ACV_MONTHLY` |
| Salesforce accounts | Industry | `CID.SALESFORCE_SCHEMA.ACCOUNT` |

## Owner notes

Not shown on the slide. Data status, open questions, who to ask.

- Data: live from Snowflake, run 2026-12-04 (last complete month Nov 2026).
- Monthly refresh: run every section of query.sql (1 totals · 2 movement · 3 industry · 4 license tiers · 5 upsell breakdown), move the 12-month window one month forward, and update all tables in data.json, including the upsell breakdown.
- Source: OMNI_PROD.REVENUE.PRODUCT_RENEWAL_ACV_MONTHLY (same as Looker Revenue Intelligence → Total Renewal ACV), joined to CID.SALESFORCE_SCHEMA.ACCOUNT for industry / tier / region. Data from Feb 2024.
- No goal for now (decided 2026-12-04). Monthly grain only.
- Decided 2026-12-04: RX = CRM core + add-ons; messaging volumes and Phenom Hire as separate rows; rolling 12 complete months.
- Open questions: none.
