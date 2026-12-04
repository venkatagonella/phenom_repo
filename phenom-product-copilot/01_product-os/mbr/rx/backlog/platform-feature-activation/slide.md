---
title: Platform Feature Activation
section: Backlog
owner: TBD
status: parked
---

## Question

Across the core jobs-to-be-done, how many entitled customers have the product actively working in their hiring process?

## Data source panel

Shown when someone clicks **Data source** on the slide: definition, source tables, filters, caveats.

Framed by job-to-be-done — each JTBD rolls up the product usage / activities that satisfy it: • Talent Engagement = messaging (1:1 + campaigns), nurture flows, CRM outreach • Sourcing = Sourcing Agent, talent search, talent rediscovery • Screening = screening solution & screening questions • Assessment = assessment integrations • Interviewing = interview scheduling & interview intelligence • Offer Management = offer creation & approval. DATA GAP: Reliable entitlement data is not yet queryable at scale in Snowflake — denominators are approximated by "customers with ≥1 event from a qualifying product" as an entitlement proxy. Kept deliberately separate from pipeline-stage coverage (Slide 7), which measures hiring decisions via HS changes across ALL customers; this measures whether purchased capabilities are actually live. Talent Engagement and Interviewing lead activation; Assessment and Sourcing have the most headroom.

## Owner notes

Not shown on the slide. Data status, open questions, who to ask.

- Data: mock (prototype values). Replace `data.json` from `query.sql` once the query runs.
- Open questions: 
