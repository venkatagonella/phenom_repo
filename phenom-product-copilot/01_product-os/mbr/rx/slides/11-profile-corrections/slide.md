---
title: Profile Corrections
section: Adoption (Profile)
owner: TBD
status: draft
---

## Question

How often do recruiters have to fix a candidate profile by hand before they can use it?

## Data source panel

Shown when someone clicks **Data source** on the slide: definition, source tables, filters, caveats.

Profile corrections = unique viewed profiles where a user manually edited a core profile field (name, contact details, education, work experience) or fixed a duplicate in the period ÷ unique profiles viewed in the period. Lower is better; the aim is close to zero, because the platform should deliver profiles recruiters can use without retyping. Not counted: notes, tags, attachments and skills (collaboration or enrichment, not correction), and edits made by integrations or automations. Corrections by field sum to 100%. Goal ≤2% is a prototype aim. All values mock; the team already captures field-edit events (field edits were 14.7% of profile edits in the 25 Nov extract). Top 10 customers = most profiles corrected by hand in the latest complete month; vs Oct = change in correction rate (red = more corrections). Customer names are placeholders on mock values.

## Owner notes

Not shown on the slide. Data status, open questions, who to ask.

- Data: mock (prototype values). Replace `data.json` from `query.sql` once the query runs.
- Open questions: 
