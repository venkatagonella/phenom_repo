# RX WBR — slide review kickoff (Dec 2026)

Paste this file into a new Claude Code or Cursor chat, opened at the root of the Phenom Product Copilot repo, and add one line saying which slides you own (e.g. "I own slides 08–11"). The assistant then works through the steps below with you.

---

**Context for the assistant.** I'm reviewing my slides in the RX WBR deck (`01_product-os/mbr/rx/`). Most slides now run on real data for Dec 2025 – Nov 2026 plus the last 6 weeks. My job is not to rebuild them, but to **understand them**: explain every trend, break it down by customer, and find where the data could mislead. Read these first and keep to them:

- `01_product-os/mbr/rx/README.md`: how the deck works, data rules
- `01_product-os/mbr/rx/definitions.md`: shared definitions and open checks
- `01_product-os/mbr/rx/pipeline/README.md`: the shared Snowflake tables and how to refresh
- `01_product-os/knowledge/recruiter-hub/data-context.md`: sources, gaps, query patterns
- my slides: `slides/NN-*/slide.md` (definition and owner notes), `query.sql`, `data.json`

## What to do, per slide

1. **Read the slide.** Open the built deck (`python3 01_product-os/mbr/rx/build.py`, then `dist/rx-wbr.html`), and restate the headline, the trend over 12 months and the latest weeks in two lines.
2. **Break it down by customer.** Which 5–10 accounts drive the level and the change? Is the trend broad (most accounts move) or driven by a few large ones? Use the shared tables, where possible, rather than the raw ones: they query in seconds.
3. **Explain the trend.** For each big move, find the reason: a large customer going live or churning, a new feature or workflow, a data or tracking change, a definition effect (see the known gaps). Say how sure you are.
4. **Find where it misleads.** Check the slide against the gaps below. Note anything that looks too good, too flat or too sudden.
5. **Write it down** in your slide's `slide.md` → **Owner notes**: 3–5 findings, each with the number, the reason and a confidence level, plus open questions with an owner. Fix the Data source panel if the definition text is wrong.

## Shared tables (Snowflake, `CID.KPI_SCHEMA`, role `ANALYTICS_USERS`, warehouse `CID_FLASH`)

| Table | One row per | Slides |
|---|---|---|
| `RX_MBR_NS_ACTIONS` | day × account × job × recruiter (candidates moved by key action) | 02, 03 |
| `RX_MBR_NS_OPEN_JOBS` | period end × open job × registered recruiter | 02, 03 |
| `RX_MBR_NS_STATUS` | day × account (status changes by actor) | 15 |
| `RX_MBR_PROFILE_PAGE_VIEWS` | profile page view, US | 08–11 |
| `RX_MBR_PROFILE_EDITS` | day × account × candidate × person | 11 |

Join `OMNI_PROD.CORE.ACCOUNTS` on `REFNUM` for the customer name, tier, industry and ATS. Slides 04–07 use slide 04's own pull (`slides/04-active-accounts/refresh.py`). Example, profile action rate per account last month:

```sql
SELECT a.ACCOUNT_NAME, a.TIER, COUNT(*) AS page_views, ROUND(100 * AVG(p.ACTED), 1) AS action_rate_pct
FROM CID.KPI_SCHEMA.RX_MBR_PROFILE_PAGE_VIEWS p
JOIN OMNI_PROD.CORE.ACCOUNTS a ON a.REFNUM = p.REFNUM
WHERE p.DAY >= '2026-11-01' AND p.DAY < '2026-12-01'
GROUP BY 1, 2 HAVING COUNT(*) >= 500 ORDER BY page_views DESC;
```

The chat's Snowflake tool stops after 120 seconds: keep queries on the shared tables, or run longer ones as a script (see `pipeline/`).

## Known gaps: check these before you trust a trend

| Gap | Effect | Slides |
|---|---|---|
| **Hiring teams have no history.** `RB_JOBS_HIRING_TEAM` holds today's teams only; the ATS sync keeps rewriting them, people who left a team are gone, and later additions fail the date filter. Many jobs have no recruiter on the team at all (only about 35% of hiring-team recruiters are registered in Phenom; open jobs with a recruiter added by month end: 66% in Nov 2025 vs 86% in Nov 2026). | Counts based on hiring teams **rise over the year partly by construction**; older months are understated. Registered recruiters 16.0K → 19.8K and working 22% → 35% on slide 02 are partly this. The latest weeks and months are reliable. | 02, 03, 04, 05, 06, 07 |
| **Roles are today's state.** CRM roles have no dates; Service Hub roles are a snapshot. | Someone who got access in October also counts as registered in March. | 02, 04, 05, 07 |
| **Profile slides are US only.** Only US page views carry the candidate. | Not a global number; international customers are missing. | 08–11 |
| **Short views.** 23% of profile views last under 5 seconds and almost never lead to an action. | The action rate is about 30%, or about 39% without them. | 08 |
| **Slide 09 is approximate.** Profile users per account ÷ slide 05's active users per account; subsidiaries roll up to the paying account. | A few non-US users in the denominator. | 09 |
| **Slide 10 approximation.** The data ends a view after 30 minutes idle; the agreed rule is 10. Actions over 10 minutes are dropped until the query changes. The interview dialog counts every scheduling step as a click. | Use the median seconds; read clicks with care. April 2026 runs high for every action (likely tracking). | 10 |
| **The edited field is not logged.** Hand edits are recorded without the field; only work experience has its own event. | The agreed four-field rule (name, contact, education, work experience) cannot be applied yet. A few accounts drive most corrections (account median ≈ 0.45% vs 1.65% overall). | 11 |
| **Phenom Hire shows 100% made in Phenom Dec – Aug.** No synced rows in those months, then 96%. | Possibly missing ATS-sync data for Phenom Hire tenants in older months. | 15 |
| **`SYSTEM` = ATS sync is inferred**, and 2-way integrations may echo a Phenom change back as a sync. | Synced share could be overstated; to confirm with Integration Experience. | 15 |
| **Customer type changed.** Phenom Hire = runs Phenom Hire as its ATS (28 customers), not the RX-2000 subscription (49). | Older notes and slides that use RX-2000 are not comparable. | all with the split |
| **Slide 02 weekly window.** Weekly points use the 4 weeks up to the Sunday (so the ≥25-a-month bar applies); every other weekly number is that week alone. | Don't compare slide 02 weeks with other slides' weeks. | 02 |
| **Single accounts can swing a segment**, e.g. Logistics active open jobs 32% → 16% (Aug → Nov) and IT services dipping in May on slide 03. | Check accounts before reading a segment trend. | 03, and every industry or tier table |
| **No last year yet.** Last-year lines show "-". | No year-on-year reads. | all |

## Rules

- **No customer names in git.** Committed files use account IDs or refnums only. Customer names come from Snowflake at build time (README → Data rules). Keep customer-level analysis in your personal folder (`02_personal-os/outputs/`), and in owner notes refer to accounts by refnum.
- **No recruiter emails** in committed files.
- Edit only your own slides' folders. Work on your own branch from `main` and open a pull request into `main`; definitions and layout go through the deck lead.
- Snowflake writes (new tables) only under `CID.KPI_SCHEMA.RX_MBR_*`, and only after asking the deck lead.
